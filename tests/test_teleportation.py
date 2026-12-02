import unittest
from pathlib import Path

import numpy as np
from streamlit.testing.v1 import AppTest

import teleportation as qt

ATOL = 1e-10
COMPLEX_STATE = np.array([0.5, 0.5 + 0.5j]) / np.sqrt(0.75)


class TeleportationTests(unittest.TestCase):
    def test_ideal_outputs_and_probabilities(self):
        for state in (*qt.STATE_VECTORS, COMPLEX_STATE):
            with self.subTest(state=state):
                vector = qt.input_vector(state)
                result = qt.simulate_exact(state)
                self.assertAlmostEqual(result.fidelity, 1.0)
                np.testing.assert_allclose(result.output.data, np.outer(vector, vector.conj()), atol=ATOL)
                np.testing.assert_allclose(result.probabilities, abs(vector) ** 2, atol=ATOL)
                self.assertAlmostEqual(sum(result.probabilities), 1.0)

    def test_exact_branches_and_bobs_state_without_the_bits(self):
        result = qt.simulate_exact(COMPLEX_STATE)
        vector = qt.input_vector(COMPLEX_STATE)
        expected = np.outer(vector, vector.conj())
        self.assertEqual([branch.bits.label for branch in result.branches], ["00", "01", "10", "11"])
        before_message = np.zeros((2, 2), dtype=complex)
        for branch in result.branches:
            self.assertAlmostEqual(branch.probability, 0.25)
            np.testing.assert_allclose(branch.bob_after.data, expected, atol=ATOL)
            before_message += branch.probability * branch.bob_before.data
        np.testing.assert_allclose(before_message, np.eye(2) / 2, atol=ATOL)

    def test_dynamic_circuit_corrects_every_outcome(self):
        circuit = qt.build_circuit(COMPLEX_STATE)
        circuit.save_density_matrix([2], conditional=True)
        simulated = qt.run_circuits(circuit, shots=128).data(0)["density_matrix"]
        self.assertEqual(set(simulated), {"0x0", "0x1", "0x2", "0x3"})
        for output in simulated.values():
            np.testing.assert_allclose(
                output.data, np.outer(COMPLEX_STATE, COMPLEX_STATE.conj()), atol=ATOL
            )

    def test_staged_run_keeps_the_original_sampled_branch(self):
        measurement = qt.measure_alice(COMPLEX_STATE, seed=2)
        result = qt.simulate_exact(COMPLEX_STATE)
        expected = next(branch for branch in result.branches if branch.bits == measurement.bits)
        np.testing.assert_allclose(measurement.bob_before.data, expected.bob_before.data, atol=ATOL)
        corrected = qt.complete_teleportation(measurement)
        np.testing.assert_allclose(corrected.data, expected.bob_after.data, atol=ATOL)

    def test_noise_convention_and_location(self):
        for state in qt.STATE_VECTORS:
            with self.subTest(state=state):
                clean = qt.simulate_exact(state, 0)
                noisy = qt.simulate_exact(state, 0.30)
                mixed = qt.simulate_exact(state, 1.0)
                self.assertAlmostEqual(clean.fidelity, 1.0)
                self.assertAlmostEqual(noisy.fidelity, 0.85)
                self.assertAlmostEqual(mixed.fidelity, 0.50)
                np.testing.assert_allclose(noisy.output.data, 0.70 * clean.output.data + 0.30 * np.eye(2) / 2,
                                           atol=ATOL)
                np.testing.assert_allclose(mixed.output.data, np.eye(2) / 2, atol=ATOL)
                self.assertAlmostEqual(sum(noisy.probabilities), 1.0)

        circuit = qt.build_circuit("zero", 0.30)
        self.assertEqual([item.operation.name for item in circuit.data[:5]],
                         ["h", "cx", "kraus", "cx", "h"])
        self.assertEqual(circuit.find_bit(circuit.data[2].qubits[0]).index, 2)
        strengths = np.linspace(0, 1, 11)
        scores = [qt.simulate_exact("minus", strength).fidelity for strength in strengths]
        np.testing.assert_allclose(scores, 1 - strengths / 2, atol=ATOL)

    def test_sampling_and_classical_bit_order(self):
        self.assertEqual(qt.sample_bob("one"), (0, 1024))
        counts = qt.sample_bob("plus", shots=73)
        self.assertEqual(sum(counts), 73)
        self.assertGreater(min(counts), 0)
        for memory, display, correction in (
            ("100", "00", "No correction"),
            ("110", "01", "Apply X"),
            ("101", "10", "Apply Z"),
            ("111", "11", "Apply X, then Z"),
        ):
            bits, bob = qt.decode_memory(memory)
            self.assertEqual((bits.label, bits.correction, bob), (display, correction, 1))

    def test_zero_noise_extrapolation(self):
        for state in (*qt.STATE_VECTORS, COMPLEX_STATE):
            with self.subTest(state=state):
                result = qt.extrapolate_zero_noise(state, 0.30)
                self.assertAlmostEqual(result.raw_fidelity, 0.85)
                self.assertAlmostEqual(result.half_strength_fidelity, 0.925)
                self.assertAlmostEqual(result.estimated_fidelity, 1.0)
                self.assertAlmostEqual(result.estimated_fidelity, result.ideal_fidelity)
        full_noise = qt.extrapolate_zero_noise("plus", 1.0)
        self.assertAlmostEqual(full_noise.raw_fidelity, 0.50)
        self.assertAlmostEqual(full_noise.estimated_fidelity, 1.0)
        with self.assertRaises(ValueError):
            qt.extrapolate_zero_noise("plus", 0.0)

    def test_sampled_extrapolation_uses_the_noisy_counts(self):
        shots = qt.ZNE_SHOTS
        options = {"shots": shots, "noise_type": "Depolarizing", "seed": 42}
        half, raw = qt.sample_fidelity_counts("plus", [0.15, 0.30], **options)
        result = qt.extrapolate_zero_noise_sweep("plus", [0.30], **options)[0]
        self.assertAlmostEqual(result.half_strength_fidelity, half[0] / shots)
        self.assertAlmostEqual(result.raw_fidelity, raw[0] / shots)
        self.assertAlmostEqual(result.estimated_fidelity, (2 * half[0] - raw[0]) / shots)
        self.assertNotAlmostEqual(result.estimated_fidelity, 1.0)
        self.assertGreater(result.standard_error, 0.0)

    def test_quantum_channels_distinguish_input_states(self):
        cases = (
            ("Depolarizing", "plus", 0.85),
            ("Bit flip", "zero", 0.70),
            ("Bit flip", "plus", 1.0),
            ("Phase flip", "zero", 1.0),
            ("Phase flip", "plus", 0.70),
            ("Amplitude damping", "zero", 0.85),
            ("Amplitude damping", "circular_plus", (1 + np.sqrt(0.7)) / 2),
        )
        for noise_type, state, fidelity in cases:
            with self.subTest(noise_type=noise_type, state=state):
                ideal = qt.simulate_exact(state, 0.0, noise_type=noise_type)
                noisy = qt.simulate_exact(state, 0.30, noise_type=noise_type)
                self.assertAlmostEqual(ideal.fidelity, 1.0)
                self.assertAlmostEqual(noisy.fidelity, fidelity)
                circuit = qt.build_circuit(state, 0.30, noise_type=noise_type)
                circuit.save_density_matrix([qt.BOB])
                output = qt.run_circuits(circuit, shots=4096).data(0)["density_matrix"]
                self.assertAlmostEqual(qt.state_match(state, output), fidelity, delta=0.02)

    def test_readout_calibration_adjusts_measurement_of_complex_state(self):
        result = qt.mitigate_readout("circular_minus", 0.15)
        expected = np.array([[0.88, 0.18], [0.12, 0.82]])
        np.testing.assert_allclose(result.calibration, expected, atol=0.02)
        self.assertAlmostEqual(result.noisy_reference, 0.925)
        self.assertLess(result.raw_fidelity, 0.85)
        self.assertAlmostEqual(result.adjusted_fidelity, result.noisy_reference, delta=0.025)


class MessageTests(unittest.TestCase):
    def test_message_decoding_uses_the_selected_basis(self):
        for state in qt.STATE_VECTORS:
            with self.subTest(state=state):
                self.assertEqual(qt.send_message("Hi", encoding_state=state).received_bytes, b"Hi")
        for state in ("plus", "minus", "circular_plus", "circular_minus"):
            result = qt.send_message("Hi", 1.0, noise_type="Phase flip", encoding_state=state)
            self.assertEqual(result.incorrect_bits, 16)

    def test_ascii_roundtrip_and_invalid_input(self):
        self.assertEqual(qt.encode_ascii("Hi"), "0100100001101001")
        self.assertEqual(qt.bits_to_bytes(qt.encode_ascii("\x00 A")), b"\x00 A")
        self.assertEqual(qt.display_bytes(b"H\x00\x7f\xfe!"), r"H\x00\x7F\xFE!")
        for invalid in ("", "123456789", "café"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                qt.encode_ascii(invalid)

    def test_noiseless_message_and_correction_bits(self):
        message = " Hi 012!"
        result = qt.send_message(message)
        self.assertEqual(result.received_bytes, message.encode("ascii"))
        self.assertEqual(result.sent_binary, result.received_binary)
        self.assertEqual(result.incorrect_bits, 0)
        self.assertEqual(result.accuracy, 1.0)
        self.assertEqual(len(result.bits), 8 * len(message))
        self.assertEqual(sum(len(bit.alice.label) for bit in result.bits), 16 * len(message))

    def test_received_bits_are_measured_in_the_corrected_circuit(self):
        message = "A"
        seed = 6
        sent = qt.encode_ascii(message)
        circuits = [qt.build_circuit("zero" if bit == "0" else "one", 1.0, measure_bob=True)
                    for bit in sent]
        raw = qt.run_circuits(circuits, shots=1, seed=seed, memory=True)
        result = qt.send_message(message, 1.0, seed=seed)
        for index, row in enumerate(result.bits):
            memory = raw.get_memory(index)[0]
            self.assertEqual(str(row.received), memory[0])
            self.assertEqual(row.alice.label, memory[1:][::-1])

    def test_short_noisy_message_can_arrive_correctly_or_with_errors(self):
        errors = [qt.send_message("A", 0.30, seed=seed).incorrect_bits for seed in range(12)]
        self.assertIn(0, errors)
        self.assertGreater(max(errors), 0)

    def test_message_noise_and_accuracy_estimates(self):
        flipped = qt.send_message("Hi", 1.0, noise_type="Bit flip")
        phase = qt.send_message("Hi", 1.0, noise_type="Phase flip")
        self.assertEqual(flipped.incorrect_bits, 16)
        self.assertEqual(phase.received_bytes, b"Hi")
        raw, estimate = qt.extrapolate_message_accuracy(flipped, 1.0, noise_type="Bit flip")
        self.assertAlmostEqual(raw, 0.0)
        self.assertAlmostEqual(estimate, 1.0)
        self.assertEqual(flipped.incorrect_bits, 16)

        detector = qt.send_message("Hi!", readout_error=True)
        self.assertGreater(detector.incorrect_bits, 0)
        received = detector.received_bytes
        self.assertGreater(qt.adjust_message_readout(detector), detector.accuracy)
        self.assertEqual(detector.received_bytes, received)


class AppTests(unittest.TestCase):
    def setUp(self):
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        self.app = AppTest.from_file(str(app_path), default_timeout=20).run()
        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

    def test_example_waits_for_classical_bits_and_clears_when_input_changes(self):
        app = self.app
        self.assertEqual(app.selectbox(key="input_state").value, "plus")
        app.button(key="run_example").click().run()
        self.assertEqual(app.info[0].value, "Bob is waiting for Alice’s correction information.")
        self.assertFalse(app.metric)
        app.button(key="send_bits").click().run()
        self.assertFalse(app.error)
        self.assertEqual(app.metric[0].value, "100.0%")
        self.assertFalse(app.info)
        app.button(key="sample_bob").click().run()
        self.assertEqual(sum(app.session_state["sample_counts"]), 1024)
        app.run()
        self.assertEqual(app.metric[0].value, "100.0%")
        app.selectbox(key="input_state").set_value("minus").run()
        self.assertFalse(app.metric)
        self.assertNotIn("alice_measurement", app.session_state)
        self.assertNotIn("sample_counts", app.session_state)

    def test_noise_results_clear_when_settings_change(self):
        app = self.app
        self.assertFalse(app.sidebar.slider)
        app.sidebar.radio(key="teleportation_mode").set_value("Teleportation with noise").run()
        app.button(key="run_comparison").click().run()
        self.assertEqual([metric.value for metric in app.metric], ["85.0%", "100.0%", "15.0"])
        self.assertEqual(len(app.get("imgs")), 1)
        self.assertEqual(len(app.session_state["noise_comparison"][0]), 11)
        self.assertFalse(app.error)
        app.sidebar.slider(key="noise_strength").set_value(1.0).run()
        self.assertFalse(app.metric)
        self.assertFalse(app.get("imgs"))
        self.assertNotIn("noise_comparison", app.session_state)
        app.button(key="run_comparison").click().run()
        self.assertEqual(app.metric[0].value, "50.0%")
        app.sidebar.selectbox(key="input_state").set_value("one").run()
        app.sidebar.selectbox(key="noise_type").set_value("Bit flip").run()
        app.sidebar.slider(key="noise_strength").set_value(0.0).run()
        app.button(key="run_comparison").click().run()
        self.assertEqual(app.metric[0].value, "100.0%")
        self.assertIn("Fidelity at zero noise", [heading.value for heading in app.subheader])
        self.assertEqual(len(app.get("imgs")), 1)
        self.assertFalse(app.checkbox(key="show_full_noise_sweep").value)
        app.checkbox(key="show_full_noise_sweep").check().run()
        self.assertIn("Fidelity across noise strengths", [heading.value for heading in app.subheader])
        self.assertEqual(app.metric[0].value, "100.0%")
        self.assertAlmostEqual(app.session_state["noise_comparison"][0][-1], 0.0)
        self.assertEqual(len(app.get("imgs")), 1)

    def test_bit_and_phase_flip_graphs_show_sensitive_inputs(self):
        app = self.app
        app.sidebar.radio(key="teleportation_mode").set_value("Teleportation with noise").run()
        app.sidebar.selectbox(key="noise_type").set_value("Bit flip").run()
        app.sidebar.slider(key="noise_strength").set_value(0.35).run()
        app.button(key="run_comparison").click().run()
        self.assertEqual(app.metric[0].value, "100.0%")
        self.assertIn("bit flip", app.info[0].value)
        scores, probe = app.session_state["noise_comparison"]
        self.assertEqual(len(scores), 12)
        self.assertAlmostEqual(probe[4], 0.65)
        self.assertAlmostEqual(probe[-1], 0)
        self.assertEqual(len(app.get("imgs")), 1)

        app.sidebar.selectbox(key="input_state").set_value("zero").run()
        app.button(key="run_comparison").click().run()
        self.assertEqual(app.metric[0].value, "65.0%")
        app.sidebar.selectbox(key="noise_type").set_value("Phase flip").run()
        app.button(key="run_comparison").click().run()
        self.assertEqual(app.metric[0].value, "100.0%")
        self.assertIn("phase flip", app.info[0].value)
        self.assertAlmostEqual(app.session_state["noise_comparison"][1][4], 0.65)

    def test_message_results_clear_when_message_or_noise_changes(self):
        app = self.app
        app.button(key="send_message").click().run()
        self.assertEqual([metric.value for metric in app.metric], ["0 of 16", "100.0%"])
        self.assertEqual(app.session_state["message_result"].received_bytes, b"Hi")
        app.run()
        self.assertEqual(app.session_state["message_result"].received_bytes, b"Hi")
        app.text_input(key="message").set_value("A").run()
        self.assertFalse(app.metric)
        app.button(key="send_message").click().run()
        app.checkbox(key="message_noise").check().run()
        self.assertFalse(app.metric)
        app.button(key="send_message").click().run()
        self.assertIn("message_result", app.session_state)
        app.slider(key="message_strength").set_value(0.85).run()
        self.assertNotIn("message_result", app.session_state)
        self.assertFalse(app.error)

    def test_mitigation_uses_current_input_and_noise(self):
        app = self.app
        app.sidebar.radio(key="teleportation_mode").set_value("Teleportation with noise mitigation").run()
        app.button(key="run_mitigation").click().run()
        self.assertFalse(app.error)
        points = app.session_state["sampled_extrapolation"]
        selected = points[3]
        self.assertEqual([metric.value for metric in app.metric], [
            f"{selected.raw_fidelity:.1%}", f"{selected.estimated_fidelity:.1%}", "100.0%",
        ])
        self.assertGreater(selected.standard_error, 0.0)
        self.assertAlmostEqual(selected.raw_fidelity, 0.85, delta=0.03)
        self.assertEqual(len(app.get("imgs")), 1)
        app.button(key="run_mitigation").click().run()
        resampled = app.session_state["sampled_extrapolation"][3]
        self.assertNotEqual(selected.estimated_fidelity, resampled.estimated_fidelity)
        self.assertAlmostEqual(resampled.estimated_fidelity, 1.0, delta=0.04)
        app.sidebar.slider(key="noise_strength").set_value(1.0).run()
        self.assertNotIn("sampled_extrapolation", app.session_state)
        self.assertFalse(app.get("imgs"))
        app.button(key="run_mitigation").click().run()
        final = app.session_state["sampled_extrapolation"][-1]
        self.assertAlmostEqual(final.raw_fidelity, 0.50, delta=0.04)
        self.assertEqual(app.metric[0].value, f"{final.raw_fidelity:.1%}")
        app.selectbox(key="input_state").set_value("minus").run()
        self.assertNotIn("sampled_extrapolation", app.session_state)
        app.sidebar.slider(key="noise_strength").set_value(0.0).run()
        self.assertTrue(app.button(key="run_mitigation").proto.disabled)
        app.sidebar.selectbox(key="mitigation_type").set_value("Readout calibration").run()
        self.assertFalse(app.button(key="run_mitigation").proto.disabled)
        app.button(key="run_mitigation").click().run()
        self.assertEqual(app.metric[2].value, "100.0%")
        self.assertEqual(app.metric[2].label, "Noisy state reference")
        points = app.session_state["mitigation_sweep"]
        self.assertAlmostEqual(points[-1].noisy_reference, 0.50)
        self.assertFalse(np.isclose(points[-1].raw_fidelity, points[-1].adjusted_fidelity))
        np.testing.assert_allclose(points[0].calibration, points[-1].calibration)
        self.assertEqual(len(app.get("imgs")), 1)

    def test_sidebar_modes_preserve_settings_and_show_their_own_controls(self):
        app = self.app
        mode_key = "teleportation_mode"
        self.assertEqual(app.sidebar.radio(key=mode_key).options, [
            "Normal teleportation", "Teleportation with noise", "Teleportation with noise mitigation",
        ])
        self.assertEqual(app.sidebar.radio(key=mode_key).value, "Normal teleportation")
        self.assertIn("run_example", {button.key for button in app.button})
        app.text_input(key="message").set_value("Test").run()
        app.button(key="send_message").click().run()

        app.sidebar.radio(key=mode_key).set_value("Teleportation with noise").run()
        self.assertEqual({button.key for button in app.button},
                         {"run_comparison", "send_message"})
        self.assertEqual(app.sidebar.selectbox(key="noise_type").options, list(qt.NOISE_TYPES))
        app.sidebar.slider(key="noise_strength").set_value(0.60).run()
        app.button(key="run_comparison").click().run()
        self.assertEqual(app.metric[0].value, "70.0%")

        app.sidebar.radio(key=mode_key).set_value("Teleportation with noise mitigation").run()
        self.assertEqual(app.sidebar.slider(key="noise_strength").value, 0.60)
        self.assertEqual({button.key for button in app.button}, {"run_mitigation", "send_message"})
        self.assertFalse(app.metric)

        app.sidebar.radio(key=mode_key).set_value("Normal teleportation").run()
        self.assertFalse(app.sidebar.slider)
        self.assertEqual(app.text_input(key="message").value, "Test")
        self.assertEqual(app.session_state["message_result"].received_bytes, b"Test")
        self.assertEqual(app.metric[1].value, "100.0%")
        app.sidebar.radio(key=mode_key).set_value("Teleportation with noise").run()
        self.assertEqual(app.sidebar.slider(key="noise_strength").value, 0.60)
        self.assertEqual(app.metric[0].value, "70.0%")
        self.assertFalse(app.error)

    def test_noise_type_and_mitigation_apply_to_messages(self):
        app = self.app
        app.sidebar.radio(key="teleportation_mode").set_value("Teleportation with noise").run()
        app.sidebar.selectbox(key="input_state").set_value("circular_plus").run()
        app.sidebar.selectbox(key="noise_type").set_value("Bit flip").run()
        app.sidebar.slider(key="noise_strength").set_value(1.0).run()
        app.button(key="run_comparison").click().run()
        self.assertEqual(app.metric[0].value, "0.0%")
        app.button(key="send_message").click().run()
        self.assertEqual(app.session_state["noisy_message_result"].incorrect_bits, 16)
        app.sidebar.selectbox(key="noise_type").set_value("Phase flip").run()
        self.assertNotIn("noisy_message_result", app.session_state)
        self.assertFalse(app.metric)
        app.button(key="send_message").click().run()
        self.assertEqual(app.session_state["noisy_message_result"].incorrect_bits, 16)
        app.sidebar.selectbox(key="input_state").set_value("zero").run()
        self.assertNotIn("noisy_message_result", app.session_state)
        app.button(key="send_message").click().run()
        self.assertEqual(app.session_state["noisy_message_result"].received_bytes, b"Hi")

        app.sidebar.radio(key="teleportation_mode").set_value("Teleportation with noise mitigation").run()
        app.sidebar.selectbox(key="noise_type").set_value("Bit flip").run()
        app.button(key="send_message").click().run()
        self.assertEqual(app.session_state["mitigated_message_result"].incorrect_bits, 16)
        self.assertAlmostEqual(app.session_state["message_accuracy_estimate"][1], 1.0)
        message_metrics = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(message_metrics["Expected accuracy with noise"], "0.0%")
        self.assertEqual(message_metrics["Estimated accuracy at zero noise"], "100.0%")
        self.assertIn("Message corrupted", app.warning[0].value)
        app.sidebar.selectbox(key="mitigation_type").set_value("Readout calibration").run()
        self.assertNotIn("message_accuracy_estimate", app.session_state)
        app.button(key="send_message").click().run()
        self.assertIsInstance(app.session_state["message_accuracy_estimate"], float)
        message_metrics = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(message_metrics["Observed accuracy with detector noise"],
                         message_metrics["Observed bit accuracy"])
        self.assertFalse(app.error)


if __name__ == "__main__":
    unittest.main()
