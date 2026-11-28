# Experimental methodology

## Protocol

The input is a pure, normalized two-amplitude ket. |0⟩ maps to H, |1⟩ to V. RY(θ) followed by RZ(φ) prepares the intended state up to global phase. A Hadamard on q1 and CX(q1,q2) create Φ+. CX(q0,q1), H(q0), and Z-basis measurements give m0 and m1. Bob executes X for m1=1, then Z for m0=1 using Qiskit's `if_test`.

Qiskit orders computational amplitudes as |q2 q1 q0⟩. Projecting the 8×8 premeasurement density matrix onto fixed q0=m0 and q1=m1 leaves a 2×2 block for Bob. Its trace is the branch probability. Normalize, apply the branch corrections, then average with the branch probabilities. The resulting output is an exact ensemble density matrix. Aer separately executes the measured dynamic circuit and records actual sampled Bell outcomes. The displayed branch uses the first shot, not the most convenient outcome.

## Channels and assumptions

All channel strengths range from 0 to 1. Bit flip is (1−p)ρ+pXρX; phase flip replaces X by Z. Depolarization is (1−p)ρ+pI/2. Amplitude damping has K0=diag(1,√(1−p)), K1=√p|0⟩⟨1|. It models two-level relaxation and is not an erasure or photon-loss model.

Locations: one channel on Bob's shared resource after pair generation; independent channels on both resource qubits after pair generation; channels on each affected wire after local H/CX and after executed corrections; or quantum channels just before Alice's two measurements. Local input preparation and Bob's observable basis rotations are ideal. Premeasurement quantum noise is distinct from classical readout confusion. All channels are independent and memoryless; no loss, drift, leakage, multi-photon modes, or detector dead time is modeled.

## Readout mitigation

Prepare |0⟩ and |1⟩ in separate Aer calibration circuits with the same asymmetric detector error model used for Bob's final readout. Columns of A contain P(observed | prepared). Invert A on the measured probability vector. Quasi-probabilities and expectations are not clipped. Reject condition numbers above 100. Bootstrap independent multinomial calibration columns and measurement counts 200 times to estimate standard error and a percentile interval. The correction targets the physical noisy state's observable, not a noise-free state.

## Zero-noise extrapolation

Run complete measured teleportation circuits at p, 2p, 3p, with p≤1/3. Measure the chosen Pauli observable by an ideal basis rotation and Bob readout. Fit E(s)=a+bs with ordinary least squares and report a. Propagate independent binomial measurement errors using the fit's intercept weights. This is simulation-controlled parameter scaling, not hardware folding. Nonlinear circuit/channel dependence introduces model bias that the sampling error bar does not cover. No extrapolated density matrix is asserted.

## Statistical reporting

Exact fidelity F=⟨ψ|ρout|ψ⟩, purity Tr(ρ²), output populations, and Bloch coordinates have no shot variation. Observables and Bell frequencies are sampled. Repeat complete estimation experiments with distinct seeds; report mean, sample standard deviation, and the number of improved trials. Raw and mitigated estimates share data, so their errors are correlated. The dashboard does not assign an independent-error significance to their difference.

For the classical comparison, draw cos(θ) uniformly on [−1,1] and φ uniformly on [0,2π]. Compare average fidelity to 2/3 under the single-copy unknown uniformly distributed pure-qubit measure-and-prepare assumptions. The finite-ensemble standard error measures input sampling. Never use 2/3 as a pass/fail rule for one state.

## Reproduction

Run `python -m pytest -q`, then `python -m scripts.generate_results`. CSV files record the calculated values; results/manifest.json records seed, shots, strengths, locations, and dependency versions. Change inputs and regenerate to test additional hypotheses. Report Windows verification separately from the host used for development.
