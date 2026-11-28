# Five-minute demonstration script

0:00-0:35 - Open Research Overview. State the question: can shared entanglement, a Bell measurement, and two classical bits transfer an unknown polarization qubit? Explain H/V mapping and that matter is not transported. Enable presentation mode.

0:35-1:10 - Select Custom quantum state; use θ=75°, φ=40°. Open 3D Bloch Sphere and rotate the plot. Apply H and then H to demonstrate a reversible gate transformation. Reset to input.

1:10-2:10 - Open Teleportation Simulator. Use Prepare State, Create Bell Pair, Apply Teleportation Gates, Perform Bell Measurement, Send Classical Bits, Apply Correction, Verify State. Identify q0/q1/q2. Show the actual outcome m0m1 and its matching correction. Inspect the Qiskit circuit. Verify fidelity is one within numerical precision. Use Play/Next to narrate the saved protocol.

2:10-3:00 - Open Quantum Noise Laboratory. Select Depolarizing, Quantum communication channel, p=0.30. Run the circuit. Point out Bob's shorter Bloch vector and lower fidelity. Open noise locations. Calculate the four channel curves and explain that state dependence matters.

3:00-4:10 - Select |0⟩ H and open Error Mitigation Laboratory. Choose Readout calibration, Z, p=0.15, detector errors 0.12/0.18, and 4096 shots. Run. Compare the noisy measured value with its mitigated estimate and the noisy-state readout target. State that mitigation does not repair Bob's qubit. Briefly show ZNE at p=0.15 and its measured scale points; error bars do not include extrapolation-model bias.

4:10-4:40 - Open Comparative Analysis. Run the classical benchmark and explain the uniform-state ensemble and the conditional meaning of 2/3. Export a CSV and chart. Show repeated trials if already saved.

4:40-5:00 - Open Theory & Documentation. Distinguish circuit Bell measurement from probabilistic optical discrimination, and visibility from fidelity. Explain that the notes' 57%-66% interpretation is unverified. End with limitations: ideal preparation, independent channels, no optical loss, and no real hardware validation.
