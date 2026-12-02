"""Beginner-friendly Streamlit interface for the teleportation simulator."""

from io import BytesIO
import json
from pathlib import Path
from random import Random

import streamlit as st

dependency_error = None
try:
    import matplotlib
    import numpy as np
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter

    import teleportation as qt

    matplotlib.use("Agg")
except (ImportError, OSError) as error:
    dependency_error = str(error)


INPUTS = {
    "zero": ("Zero state |0⟩", "Measuring this state in the usual 0–1 basis gives 0."),
    "one": ("One state |1⟩", "Measuring this state in the usual 0–1 basis gives 1."),
    "plus": (
        "Plus state |+⟩",
        "Measuring this state in the usual 0–1 basis gives 0 or 1 with equal probability.",
    ),
    "minus": (
        "Minus state |−⟩",
        "This state also gives equal 0 and 1 probabilities, but its relative phase differs "
        "from the plus state.",
    ),
    "circular_plus": (
        "Circular plus |+i⟩",
        "A 0–1 measurement gives either result equally. Its relative phase is +90°.",
    ),
    "circular_minus": (
        "Circular minus |−i⟩",
        "A 0–1 measurement gives either result equally. Its relative phase is −90°.",
    ),
}
NOISE_DESCRIPTIONS = {
    "Depolarizing": "Mixes the shared pair with a completely mixed state.",
    "Bit flip": "Applies X, which exchanges |0⟩ and |1⟩, with probability set by the slider.",
    "Phase flip": "Applies Z, which changes relative phase, with probability set by the slider.",
    "Amplitude damping": "Models relaxation from |1⟩ toward |0⟩ on Bob’s share of the pair.",
}
EXAMPLE_RESULTS = ("alice_measurement", "example_result", "sample_counts")
MITIGATION_RESULTS = ("sampled_extrapolation", "mitigation_sweep")
NOISE_RESULTS = ("noise_comparison", *MITIGATION_RESULTS)
NOISY_MESSAGE_RESULTS = ("noisy_message_result", "mitigated_message_result", "message_accuracy_estimate")
MESSAGE_RESULTS = ("message_result", *NOISY_MESSAGE_RESULTS)
NORMAL_MODE = "Normal teleportation"
NOISY_MODE = "Teleportation with noise"
MITIGATION_MODE = "Teleportation with noise mitigation"
ZNE = "Zero-noise extrapolation"
READOUT = "Readout calibration"
SAMPLE_SHOTS = 1024
SURFACE = "#17232C"
TEXT = "#E7EFF4"
ACCENT = "#62D5C7"
INPUT_COLOR = "#8EA8F4"
GRID = "#2E4350"
AXIS = "#8299A6"


def clear_results(*keys):
    for key in keys:
        st.session_state.pop(key, None)


def keep_hidden_widgets(*keys):
    # Re-save values before Streamlit cleans up the widgets hidden by a mode switch.
    for key in keys:
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]


def next_seed():
    if "simulation_rng" not in st.session_state:
        st.session_state.simulation_rng = Random(qt.SEED)
    return st.session_state.simulation_rng.randrange(2**32)


def run_task(key, loading, operation, *args, **kwargs):
    clear_results(key)
    with st.spinner(loading):
        try:
            st.session_state[key] = operation(*args, **kwargs)
        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"The local simulation could not finish. {error}")


@st.cache_data(show_spinner=False)
def circuit_image(state):
    from matplotlib import pyplot as plt

    style = {
        "name": "iqp-dark",
        "backgroundcolor": SURFACE,
        "textcolor": TEXT,
        "linecolor": TEXT,
        "creglinecolor": AXIS,
        "displaycolor": {
            "h": (INPUT_COLOR, "#10171D"),
            "cx": (INPUT_COLOR, "#10171D"),
            "target": (SURFACE, SURFACE),
            "x": (ACCENT, "#10171D"),
            "z": (ACCENT, "#10171D"),
        },
    }
    diagram = qt.build_circuit(state).draw(
        output="mpl", style=style, fold=-1, cregbundle=False, initial_state=True
    )
    try:
        image = BytesIO()
        diagram.savefig(image, format="png", dpi=180, bbox_inches="tight", pad_inches=0.12)
        return image.getvalue()
    finally:
        plt.close(diagram)


def show_steps(state):
    st.subheader("Understand the teleportation steps")
    st.html("""
        <style>
        .teleportation-diagram {
            display: grid; grid-template-columns: 1fr auto 1fr; align-items: center;
            gap: clamp(0.45rem, 2vw, 1rem); margin: 0.25rem 0 1rem;
        }
        .teleportation-diagram .party {
            padding: 0.75rem; border: 1px solid #3b5260; border-radius: 0.6rem;
            background: #17232c; color: #e7eff4; align-self: stretch;
        }
        .teleportation-diagram .link {
            text-align: center; color: #62d5c7; line-height: 1.2;
        }
        .teleportation-diagram .arrow { display: block; font-size: 1.8rem; }
        </style>
        <div class="teleportation-diagram" role="group"
             aria-label="Alice holds q0 and q1. Bob holds q2. Alice sends two ordinary bits to Bob.">
          <div class="party"><strong>Alice</strong><br>Input q0<br>Shared qubit q1</div>
          <div class="link" aria-hidden="true"><span class="arrow">⟶</span>Two ordinary bits</div>
          <div class="party"><strong>Bob</strong><br>Shared qubit q2</div>
        </div>
    """)
    st.markdown(
        """
1. **Prepare the input.** Put the selected state on Alice’s input qubit q0.
2. **Create the shared pair.** Connect q1 and q2 through entanglement, a quantum link
   across the two qubits that supplies the shared resource for teleportation.
   Alice keeps q1 and Bob keeps q2.
3. **Prepare Alice’s measurement.** Apply two gates (operations on qubits) so
   Alice’s measurements give Bob the information he needs for his correction.
4. **Measure Alice’s qubits.** Alice measures q0 and q1. Each result is either 0 or 1.
5. **Send the results.** Alice sends both measurement bits to Bob using an ordinary
   communication channel.
6. **Correct Bob’s qubit.** Bob uses Alice’s bits to select a correction. In the ideal
   case, his final state matches Alice’s original input.
        """
    )
    expander = st.expander("View the simple quantum circuit", key="circuit", on_change="rerun")
    if expander.open:
        with expander:
            show_circuit(state)


def show_circuit(state):
    with st.spinner("Drawing the quantum circuit…"):
        try:
            st.image(circuit_image(state), width="stretch")
        except Exception as error:
            st.error(f"The circuit drawing could not load. {error}")
    st.caption(
        "Top to bottom, q0 and q1 belong to Alice and q2 belongs to Bob. "
        "The classical wires c₀ and c₁ carry m0 and m1, respectively."
    )
    st.markdown(
        "- **H** helps create or examine a superposition.\n"
        "- **Controlled-NOT** flips its target when the control is 1.\n"
        "- **X** exchanges 0 and 1. **Z** and **S** change the relative phase."
    )


def chart_axes():
    figure = Figure(figsize=(6.2, 3.05), layout="constrained", facecolor=SURFACE)
    axes = figure.subplots()
    axes.set_facecolor(SURFACE)
    axes.set_axisbelow(True)
    axes.grid(axis="y", color=GRID)
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(AXIS)
    axes.tick_params(color=AXIS, labelcolor=TEXT)
    axes.xaxis.label.set_color(TEXT)
    axes.yaxis.label.set_color(TEXT)
    axes.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    return figure, axes


def show_bloch(state, output, *, caption):
    vector = qt.input_vector(state)
    alice = qt.bloch_vector(qt.DensityMatrix(np.outer(vector, vector.conj())))
    bob = qt.bloch_vector(output)
    st.markdown("**Alice and Bob on the Bloch sphere**")
    st.caption(caption)
    template = Path(__file__).with_name("bloch_sphere.html").read_text(encoding="utf-8")
    st.iframe(template.replace("__BLOCH_VECTORS__", json.dumps([alice, bob])), height=375)
    st.caption(
        "A point on the surface is a pure state. A point inside represents a mixed state. "
        "The center is completely mixed."
    )


def show_probabilities(state, result):
    st.markdown("**Input and Bob’s output measurement probabilities**")
    figure, axes = chart_axes()
    positions = np.arange(2)
    axes.bar(positions - 0.17, abs(qt.input_vector(state)) ** 2, 0.34, label="Input",
             color=INPUT_COLOR)
    axes.bar(positions + 0.17, result.probabilities, 0.34, label="Bob’s output", color=ACCENT)
    axes.set(xticks=positions, xticklabels=["Result 0", "Result 1"], ylabel="Probability",
             ylim=(0, 1), yticks=np.linspace(0, 1, 5))
    axes.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncols=2,
                frameon=False, labelcolor=TEXT)
    st.pyplot(figure)
    st.caption(
        "This graph shows what a 0–1 measurement would produce. Different states can have "
        "matching bars. The fidelity score checks the complete state."
    )


def finish_example(state, measurement):
    corrected_bob = qt.complete_teleportation(measurement)
    return qt.state_match(state, corrected_bob), qt.simulate_exact(state)


def show_example(state):
    st.subheader("Run the protocol")
    if st.button("Run teleportation", key="run_example", type="primary"):
        clear_results(*EXAMPLE_RESULTS)
        run_task("alice_measurement", "Measuring Alice’s qubits…", qt.measure_alice, state,
                 seed=next_seed())

    measurement = st.session_state.get("alice_measurement")
    st.markdown(
        "| Alice result m0 m1 | Bob’s action |\n| --- | --- |\n"
        + "\n".join(
            f"| **{bits}** | **{action} ← sampled outcome** |"
            if measurement and bits == measurement.bits.label
            else f"| {bits} | {action} |"
            for bits, action in qt.CORRECTIONS.items()
        )
    )
    if measurement is None:
        return

    st.subheader("One example run")
    st.write(f"**Selected input** · {INPUTS[state][0]}")
    st.write(f"**Alice’s result (m0 m1)** · `{measurement.bits.label}`")
    st.write(f"**Bob’s required correction** · {measurement.bits.correction}")
    st.markdown("**Alice → two classical bits → Bob**")
    st.caption(
        "Alice sends two ordinary bits. These bits tell Bob which correction to apply. "
        "They do not contain a full description of the input quantum state."
    )
    st.caption(
        "Alice’s result can change from run to run. The corresponding correction allows Bob "
        "to obtain the same ideal output state."
    )

    if "example_result" not in st.session_state:
        st.info("Bob is waiting for Alice’s correction information.")
        st.caption(
            "Without the bits, Bob’s state averaged over Alice’s possible outcomes is completely "
            "mixed. Measurements on his qubit alone cannot reveal which input Alice chose."
        )
        st.caption("The exchange is simulated locally.")
        if st.button("Send bits and complete teleportation", key="send_bits"):
            run_task("example_result", "Sending the bits and applying Bob’s correction…",
                     finish_example, state, measurement)
            if "example_result" in st.session_state:
                st.rerun()
        return

    fidelity, exact = st.session_state.example_result
    st.success("Bob received the simulated bits and completed the correction step.")
    st.metric("State match (fidelity)", f"{fidelity:.1%}")
    st.caption("100% means Bob’s complete output state matches the selected input in this simulation.")
    show_probabilities(state, exact)
    show_bloch(state, exact.output, caption="Bob’s state after applying Alice’s correction bits.")

    if st.button("Sample Bob’s measurements", key="sample_bob"):
        run_task("sample_counts", "Sampling Bob’s measurements…", qt.sample_bob, state,
                 shots=SAMPLE_SHOTS, seed=next_seed())
    if "sample_counts" in st.session_state:
        st.markdown("**Sampled measurements from 1024 repetitions**")
        st.table([
            {"Outcome": str(bit), "Number of measurements": count,
             "Observed percentage": f"{count / SAMPLE_SHOTS:.1%}"}
            for bit, count in enumerate(st.session_state.sample_counts)
        ])
        st.caption(
            "Repeated measurements fluctuate around the calculated probabilities. "
            "These fluctuations are different from the quantum noise setting."
        )


def noise_strengths(selected):
    return sorted({step / 10 for step in range(11)} | {selected})


def sweep_noise(state, strengths, noise_type):
    return [qt.simulate_exact(state, strength, noise_type=noise_type).fidelity
            for strength in strengths]


def compare_noise(state, strengths, noise_type, probe_state):
    scores = sweep_noise(state, strengths, noise_type)
    probe_scores = sweep_noise(probe_state, strengths, noise_type) if probe_state else None
    return scores, probe_scores


def show_fidelity_graph(strengths, selected, raw, reference, comparison=None, *,
                        raw_label="Noisy fidelity", reference_label="Ideal reference",
                        comparison_label="Mitigated estimate", show_sweep=True, errors=None):
    figure, axes = chart_axes()
    lower = 0.0
    upper = 1.04
    if show_sweep:
        axes.axvline(selected, color=AXIS, linestyle=":", linewidth=1.2)
        axes.plot(strengths, raw, color=INPUT_COLOR, marker="o", markersize=6,
                  markerfacecolor=SURFACE, linewidth=2, label=raw_label)
        axes.plot(strengths, reference, color=TEXT, linestyle="--", linewidth=1.25,
                  label=reference_label)
        if comparison is not None:
            axes.plot(strengths, comparison, color=ACCENT, marker="D", markersize=3.5,
                      linewidth=1.7, label=comparison_label)
            upper = max(upper, max(comparison) + 0.04)
        if errors is not None:
            estimate = np.asarray(comparison)
            limits = (estimate - errors, estimate + errors)
            axes.fill_between(strengths, *limits, color=ACCENT, alpha=0.18)
            lower = min(0, float(np.min(limits[0])))
            upper = max(upper, float(np.max(limits[1])) + 0.04)
        axes.set(xlabel="Noise strength", xlim=(-0.03, 1.03), xticks=np.linspace(0, 1, 6))
    else:
        index = strengths.index(selected)
        axes.axhline(reference[index], color=TEXT, linestyle="--", linewidth=1.25,
                     label=reference_label)
        axes.scatter([selected], [raw[index]], color=INPUT_COLOR, zorder=3, label="Selected run")
        axes.set(xlabel="Selected noise strength", xticks=[selected], xticklabels=[f"{selected:.2f}"])
    axes.set(ylabel="Fidelity", ylim=(lower, upper), yticks=np.arange(0, upper, 0.2))
    axes.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncols=3, fontsize=9,
                frameon=False, labelcolor=TEXT)
    st.pyplot(figure)
    if show_sweep:
        st.caption(
            "The raw curve uses a separate simulation at each noise strength on the horizontal "
            f"axis. The dotted vertical line marks your selected setting of {selected:.2f}."
        )
        if errors is not None:
            st.caption("The shaded band spans one estimated sampling standard error on each side.")
    else:
        st.caption("At zero noise, the selected run matches the flat 100% ideal reference.")


def show_mitigation(state, strength, noise_type, method):
    st.header(MITIGATION_MODE)
    st.caption(f"{INPUTS[state][0]} · {noise_type} · Noise strength {strength:.2f}")
    if method == READOUT:
        show_readout_mitigation(state, strength, noise_type)
    else:
        show_extrapolation(state, strength, noise_type)
    if any(key in st.session_state for key in MITIGATION_RESULTS):
        output = qt.simulate_exact(state, strength, noise_type=noise_type).output
        show_bloch(
            state, output,
            caption="Bob’s physical state before readout. Mitigation adjusts the reported estimate.",
        )


def show_mitigation_accuracy(strengths, selected, raw, estimates, references, reference_label):
    before = np.round(100 * np.abs(np.asarray(raw) - references), 1)
    after = np.round(100 * np.abs(np.asarray(estimates) - references), 1)
    index = strengths.index(selected)
    if after[index] < before[index]:
        verdict = "With mitigation is more accurate"
    elif after[index] > before[index]:
        verdict = "Without mitigation is more accurate"
    else:
        verdict = "Both are equally accurate at the displayed precision"
    st.write(
        f"**{verdict}.** Compared with the {reference_label}, "
        f"the absolute error went from **{before[index]:.1f}** to "
        f"**{after[index]:.1f} percentage points**."
    )
    improved = np.count_nonzero(after < before)
    worsened = np.count_nonzero(after > before)
    total = len(strengths)
    tied = total - improved - worsened
    st.caption(
        f"Across {total} plotted strengths, with mitigation was better in "
        f"{improved} ({improved / total:.1%}), without mitigation was better in "
        f"{worsened} ({worsened / total:.1%}), and {tied} ({tied / total:.1%}) tied."
    )


def show_extrapolation(state, strength, noise_type):
    st.markdown(
        "**Zero-noise extrapolation** measures the same circuit at half and full selected "
        "noise strength. It extends the line through those two measured scores back to zero noise."
    )
    st.caption(
        f"Each noisy point uses {qt.ZNE_SHOTS:,} circuit measurements. "
        "The estimate can vary between runs and overshoot 100%. Physical fidelity ranges from 0% to 100%."
    )
    if noise_type == "Amplitude damping":
        st.caption("Amplitude damping can produce a curved trend that a straight line fits poorly.")
    strengths = noise_strengths(strength)
    if st.button("Run error mitigation", key="run_mitigation", disabled=strength == 0,
                 type="primary"):
        run_task("sampled_extrapolation", "Sampling each noise strength and extrapolating from the counts…",
                 qt.extrapolate_zero_noise_sweep, state, strengths, noise_type=noise_type,
                 shots=qt.ZNE_SHOTS, seed=next_seed())
    if strength == 0:
        st.caption("Choose a noise strength above 0 in the sidebar to try mitigation.")
    if "sampled_extrapolation" not in st.session_state:
        return

    results = st.session_state.sampled_extrapolation
    result = results[strengths.index(strength)]
    raw, estimate, ideal = st.columns(3)
    raw.metric("Without mitigation", f"{result.raw_fidelity:.1%}")
    estimate.metric("With mitigation", f"{result.estimated_fidelity:.1%}")
    ideal.metric("Ideal reference", f"{result.ideal_fidelity:.1%}")
    measured = [point.raw_fidelity for point in results]
    estimates = [point.estimated_fidelity for point in results]
    references = [point.ideal_fidelity for point in results]
    show_mitigation_accuracy(strengths, strength, measured, estimates, references, "ideal reference")
    st.caption(
        f"The two noisy runs used strengths {strength / 2:.3f} and {strength:.3f}. "
        f"The half-strength fidelity was {result.half_strength_fidelity:.1%}. "
        f"The estimated sampling uncertainty is ±{result.standard_error * 100:.1f} percentage points. "
        "The ideal reference was calculated separately."
    )
    st.subheader("Before and after zero-noise extrapolation")
    show_fidelity_graph(
        strengths, strength, measured, references, estimates,
        raw_label="Without mitigation", comparison_label="With mitigation",
        errors=[point.standard_error for point in results],
    )


def show_readout_mitigation(state, strength, noise_type):
    st.markdown(
        "**Readout calibration** measures known 0 and 1 states to learn how often Bob’s "
        "detector reports the wrong result. It uses those rates to adjust the measured fidelity."
    )
    st.caption(
        f"The simulated detector reports a true 0 as 1 with {qt.DETECTOR_ZERO_TO_ONE:.0%} probability "
        f"and a true 1 as 0 with {qt.DETECTOR_ONE_TO_ZERO:.0%} probability. "
        "The reference includes the selected quantum channel and uses ideal measurements."
    )
    strengths = noise_strengths(strength)
    if st.button("Run error mitigation", key="run_mitigation", type="primary"):
        run_task("mitigation_sweep", "Calibrating Bob’s detector and sampling each noise strength…",
                 qt.mitigate_readout_sweep, state, strengths, noise_type=noise_type, seed=next_seed())
    if "mitigation_sweep" not in st.session_state:
        return

    results = st.session_state.mitigation_sweep
    result = results[strengths.index(strength)]
    raw, adjusted, reference = st.columns(3)
    raw.metric("Without mitigation", f"{result.raw_fidelity:.1%}")
    adjusted.metric("With mitigation", f"{result.adjusted_fidelity:.1%}")
    reference.metric("Noisy state reference", f"{result.noisy_reference:.1%}")
    measured = [point.raw_fidelity for point in results]
    estimates = [point.adjusted_fidelity for point in results]
    references = [point.noisy_reference for point in results]
    show_mitigation_accuracy(strengths, strength, measured, estimates, references, "noisy state reference")
    st.caption(
        f"Calibration estimated {result.calibration[1, 0]:.1%} for 0 reported as 1 and "
        f"{result.calibration[0, 1]:.1%} for 1 reported as 0. "
        f"Each noise strength used {qt.READOUT_SHOTS:,} measurement shots."
    )
    st.subheader("Before and after readout calibration")
    show_fidelity_graph(
        strengths, strength, measured, references, estimates,
        raw_label="Without mitigation", reference_label="Noisy state reference",
        comparison_label="With mitigation",
    )


def show_noise(state, strength, noise_type):
    st.header(NOISY_MODE)
    st.markdown(f"**{noise_type}** · {NOISE_DESCRIPTIONS[noise_type]}")
    st.caption(
        f"{INPUTS[state][0]} · Noise strength {strength:.2f}. "
        "The channel acts once on Bob’s qubit immediately after entanglement."
    )
    probe_state = None
    if noise_type == "Bit flip" and state in ("plus", "minus"):
        probe_state = "zero"
        st.info(
            "A bit flip maps |+⟩ and |−⟩ to the same physical states. "
            "The full sweep also shows |0⟩, which a bit flip can turn into |1⟩."
        )
    if noise_type == "Phase flip" and state in ("zero", "one"):
        probe_state = "plus"
        st.info(
            "A phase flip maps |0⟩ and |1⟩ to the same physical states. "
            "The full sweep also shows |+⟩, which a phase flip can turn into |−⟩."
        )

    strengths = noise_strengths(strength)
    if st.button("Run comparison", key="run_comparison", type="primary"):
        run_task("noise_comparison", "Simulating the teleportation circuit at each noise strength…",
                 compare_noise, state, strengths, noise_type, probe_state)
    if "noise_comparison" not in st.session_state:
        return

    scores, probe_scores = st.session_state.noise_comparison
    ideal, noisy = scores[0], scores[strengths.index(strength)]
    noisy_col, ideal_col, reduction_col = st.columns(3)
    noisy_col.metric("Noisy fidelity", f"{noisy:.1%}")
    ideal_col.metric("Ideal reference", f"{ideal:.1%}")
    reduction_col.metric("Reduction (percentage points)", f"{100 * (ideal - noisy):.1f}")
    show_sweep = strength > 0 or st.checkbox("Show the full noise sweep", key="show_full_noise_sweep")
    st.subheader("Fidelity across noise strengths" if show_sweep else "Fidelity at zero noise")
    show_fidelity_graph(
        strengths, strength, scores, [ideal] * len(scores), probe_scores,
        comparison_label=INPUTS[probe_state][0] if probe_state else "", show_sweep=show_sweep,
    )
    output = qt.simulate_exact(state, strength, noise_type=noise_type).output
    show_bloch(state, output, caption="Bob’s corrected state before measurement at the selected noise strength.")


def grouped_bytes(bits):
    return " ".join(bits[index:index + 8] for index in range(0, len(bits), 8))


def show_message(result_key, state, strength=0.0, *, noise_type="Depolarizing", mitigation_type=None):
    st.divider()
    st.subheader("Send a short message using teleportation")
    st.markdown(
        """
1. Convert the message into binary, a sequence of 0s and 1s.
2. Prepare the two message states shown below.
3. Teleport each qubit using a fresh entangled pair.
4. Send Alice’s two correction bits each time.
5. Bob applies the correction, decodes in the matching basis, and converts the measured bits into text.
        """
    )
    st.write(f"**Message encoding** · 0 → {INPUTS[state][0]} · "
             f"1 → {INPUTS[qt.MESSAGE_PARTNERS[state]][0]}")
    st.caption(
        "This message example encodes classical bits as simple quantum states so we can "
        "demonstrate repeated teleportation. General quantum teleportation can also transfer "
        "superposition states. The example does not demonstrate faster communication, "
        "increased classical capacity, encryption, or secure messaging."
    )
    message = st.text_input("Message (up to 8 ASCII characters)", value="Hi",
                            max_chars=qt.MESSAGE_LIMIT, key="message",
                            on_change=clear_results, args=MESSAGE_RESULTS)
    readout = mitigation_type == READOUT
    if result_key == "message_result":
        reset = (result_key,)
        noisy = st.checkbox("Add depolarizing noise", key="message_noise",
                            on_change=clear_results, args=reset)
        if noisy:
            strength = st.slider(
                "Message noise strength", min_value=0.0, max_value=1.0, value=0.30,
                step=0.05, format="%.2f", key="message_strength", on_change=clear_results, args=reset,
            )
            st.caption(
                f"The expected bit error rate is {strength / 2:.1%}. "
                "A short message can still arrive intact by chance."
            )
    else:
        st.caption(f"Each message bit uses {noise_type.lower()} at strength {strength:.2f}.")
        if readout:
            st.caption("Bob’s detector also introduces the readout errors used for calibration.")
        if mitigation_type == ZNE and strength == 0:
            st.caption("A positive noise strength enables the extrapolated accuracy estimate.")
    if st.button("Send message", key="send_message"):
        if mitigation_type is not None:
            clear_results("message_accuracy_estimate")
        run_task(result_key, "Teleporting the message one bit at a time…",
                 qt.send_message, message, strength, noise_type=noise_type, readout_error=readout,
                 seed=next_seed(), encoding_state=state)
        if result_key in st.session_state:
            sent_run = st.session_state[result_key]
            if readout:
                run_task("message_accuracy_estimate", "Calibrating Bob’s detector…",
                         qt.adjust_message_readout, sent_run, seed=next_seed())
            if mitigation_type == ZNE and strength > 0:
                run_task("message_accuracy_estimate", "Estimating noise-free bit accuracy…",
                         qt.extrapolate_message_accuracy, sent_run, strength, noise_type=noise_type,
                         encoding_state=state)
    if result_key not in st.session_state:
        return

    result = st.session_state[result_key]
    with st.expander("Explore the message states"):
        bit = st.radio("Sent bit", sorted(set(result.sent_binary)), horizontal=True,
                       key=f"{result_key}_bloch_bit")
        encoded = state if bit == "0" else qt.MESSAGE_PARTNERS[state]
        output = qt.simulate_exact(encoded, strength, noise_type=noise_type).output
        show_bloch(
            encoded, output,
            caption=f"Alice encoded bit {bit} as {INPUTS[encoded][0]}. Bob’s sphere shows the "
                    "average corrected state before decoding over repeated sends of that bit.",
        )
    sent, received = st.columns(2)
    sent.markdown("**Original message**")
    sent.code(qt.display_bytes(message.encode("ascii")), language=None)
    received.markdown("**Received message**")
    received.code(qt.display_bytes(result.received_bytes), language=None)
    sent.markdown("**Original binary bits**")
    sent.code(grouped_bytes(result.sent_binary), language=None, wrap_lines=True)
    received.markdown("**Received binary bits**")
    received.code(grouped_bytes(result.received_binary), language=None, wrap_lines=True)
    st.caption(r"Nonprintable bytes appear as \xNN, where NN is the byte’s hexadecimal value.")

    total = len(result.bits)
    incorrect, accuracy = st.columns(2)
    incorrect.metric("Incorrect message bits", f"{result.incorrect_bits} of {total}")
    accuracy.metric("Observed bit accuracy", f"{result.accuracy:.1%}")
    if result.incorrect_bits:
        st.warning("Message corrupted. The measured bits decode to a different message.")
    else:
        st.success("Message received exactly.")
    st.caption(
        "Bit accuracy is the percentage of message bits Bob received correctly. "
        "It is different from quantum-state fidelity."
    )
    estimate = st.session_state.get("message_accuracy_estimate")
    if mitigation_type is not None and estimate is not None:
        st.markdown("**Bit accuracy estimates**")
        without, with_mitigation = st.columns(2)
        if mitigation_type == ZNE:
            baseline, adjusted = estimate
            baseline_label = "Expected accuracy with noise"
            adjusted_label = "Estimated accuracy at zero noise"
            detail = (
                "Zero-noise extrapolation uses two circuit results to estimate what accuracy "
                "would be at zero noise."
            )
        else:
            baseline, adjusted = result.accuracy, estimate
            baseline_label = "Observed accuracy with detector noise"
            adjusted_label = "Detector-adjusted accuracy estimate"
            detail = (
                "The baseline is this message’s observed accuracy. "
                "The adjusted estimate accounts for Bob’s detector errors."
            )
        without.metric(baseline_label, f"{baseline:.1%}")
        with_mitigation.metric(adjusted_label, f"{adjusted:.1%}")
        st.caption(
            f"Difference between the displayed values: {100 * (adjusted - baseline):+.1f} percentage points. "
            f"{detail} Message recovery is determined by the measured bits above."
        )
    st.write(
        f"The message used **{total} teleportations**, **{total} fresh entangled pairs**, "
        f"and **{2 * total} classical correction bits**."
    )
    with st.expander("View each teleported bit"):
        st.dataframe([
            {
                "Bit position": index,
                "Sent bit": bit.sent,
                "Alice’s bits (m0 m1)": bit.alice.label,
                "Bob’s correction": bit.alice.correction,
                "Received bit": bit.received,
                "Result": "Correct" if bit.sent == bit.received else "Incorrect",
            }
            for index, bit in enumerate(result.bits, start=1)
        ], hide_index=True)


def show_normal(state):
    st.header(NORMAL_MODE)
    st.write(
        "Quantum teleportation transfers a quantum state. Alice and Bob must also exchange "
        "ordinary classical information."
    )
    st.caption("A qubit is the basic unit of quantum information. Choose its input state in the sidebar.")
    st.markdown(f"**{INPUTS[state][0]}**")
    st.write(INPUTS[state][1])
    st.caption(
        "A superposition combines |0⟩ and |1⟩. Relative phase describes how the two parts line up, "
        "for example with the same or opposite signs. Some quantum states have the same 0–1 "
        "measurement probabilities but are still different states. We use a state-match score "
        "to check the complete state."
    )
    show_steps(state)
    st.divider()
    show_example(state)
    show_message("message_result", state)


def main():
    st.set_page_config(page_title="Quantum Teleportation and Communication",
                       initial_sidebar_state="expanded")
    st.title("Quantum Teleportation and Communication")
    if dependency_error:
        st.error(f"A dependency could not load. Run pip install -r requirements.txt. {dependency_error}")
        return

    mode = st.sidebar.radio("Teleportation mode", (NORMAL_MODE, NOISY_MODE, MITIGATION_MODE),
                            key="teleportation_mode")
    st.sidebar.divider()
    state = st.sidebar.selectbox(
        "Qubit to transfer", options=list(INPUTS), index=2, format_func=lambda value: INPUTS[value][0],
        key="input_state", on_change=clear_results, args=EXAMPLE_RESULTS + NOISE_RESULTS + MESSAGE_RESULTS,
    )
    if mode == NORMAL_MODE:
        keep_hidden_widgets("noise_strength", "noise_type", "mitigation_type")
        show_normal(state)
        return

    keep_hidden_widgets("circuit", "message_noise", "message_strength")
    noise_type = st.sidebar.selectbox("Noise type", qt.NOISE_TYPES, key="noise_type",
                                      on_change=clear_results, args=NOISE_RESULTS + NOISY_MESSAGE_RESULTS)
    strength = round(st.sidebar.slider(
        "Noise strength", min_value=0.0, max_value=1.0, value=0.30, step=0.05, format="%.2f",
        key="noise_strength", on_change=clear_results, args=NOISE_RESULTS + NOISY_MESSAGE_RESULTS,
    ), 2)
    if mode == NOISY_MODE:
        keep_hidden_widgets("mitigation_type")
        show_noise(state, strength, noise_type)
        show_message("noisy_message_result", state, strength, noise_type=noise_type)
    else:
        method = st.sidebar.selectbox(
            "Mitigation type", (ZNE, READOUT), key="mitigation_type", on_change=clear_results,
            args=MITIGATION_RESULTS + ("mitigated_message_result", "message_accuracy_estimate"),
        )
        show_mitigation(state, strength, noise_type, method)
        show_message("mitigated_message_result", state, strength, noise_type=noise_type,
                     mitigation_type=method)


if __name__ == "__main__":
    main()
