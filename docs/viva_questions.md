# Viva questions and answers

## 1. What does quantum teleportation transfer?

It transfers a quantum state to another system using shared entanglement, a joint measurement, and classical communication. It does not transfer matter.

## 2. Why can we not simply measure and send the unknown amplitudes?

A single unknown qubit does not reveal its full state under measurement. Arbitrary state estimation needs repeated identically prepared systems.

## 3. Does this violate the no-cloning theorem?

No. Alice's original state is consumed by her Bell measurement, leaving no second freely available copy.

## 4. What are the three qubits?

q0 is the input polarization qubit; q1 and q2 are Alice's and Bob's halves of a shared entangled resource.

## 5. How is the Bell pair prepared?

Apply H to q1 and CX from q1 to q2, starting from |00⟩. The result is (|00⟩+|11⟩)/√2.

## 6. What does Alice measure?

After CX(q0,q1) and H(q0), she measures both qubits in the computational basis. These gates transform Bell-basis discrimination into Z-basis measurements.

## 7. How are the correction bits mapped?

m1 from q1 controls X on Bob; m0 from q0 controls Z. The program executes X first, then Z.

## 8. Why does gate order not spoil the 11 branch?

XZ and ZX differ by a global minus sign. Global phase does not change density matrices or observable probabilities.

## 9. Why are two classical bits necessary?

There are four equally likely ideal Bell outcomes. Two bits tell Bob which Pauli correction to perform.

## 10. Can teleportation send a faster-than-light message?

No. Without the classical record, Bob sees the outcome-averaged state and cannot extract Alice's unknown input.

## 11. How do qubits represent photon polarization?

Horizontal and vertical form the computational basis. Their coherent superpositions describe diagonal, anti-diagonal, and circular polarization under a chosen convention.

## 12. Is the program an optical laboratory simulation?

It is a gate-based abstraction. It does not simulate beam-splitter modes, wave packets, multi-pair creation, or real detector efficiencies.

## 13. What is a density matrix?

It represents pure states and statistical mixtures. Valid density matrices are Hermitian, positive semidefinite, and have trace one.

## 14. How is fidelity defined here?

For pure input |ψ⟩, F=⟨ψ|ρout|ψ⟩. It is the squared pure-state overlap when the output is also pure.

## 15. What is state purity?

Tr(ρ²). It equals one for a pure qubit and one half for a completely mixed qubit.

## 16. How do you compute the Bloch vector for a mixed state?

Use x=Tr(ρX), y=Tr(ρY), z=Tr(ρZ). Do not rescale the vector to length one.

## 17. How does bit-flip noise work?

Apply X with probability p and identity otherwise. X eigenstates are unchanged as density matrices; other states can be damaged.

## 18. How does phase-flip noise differ?

It applies Z stochastically. Computational basis states keep their populations and density matrices, while relative coherence can change.

## 19. What is the depolarizing parameter convention?

E(ρ)=(1−p)ρ+pI/2. This differs from defining p as the total probability of a nonidentity Pauli error.

## 20. Is amplitude damping the same as photon loss?

No. This model relaxes |1⟩ toward |0⟩ within a two-level space. Photon loss requires a vacuum/erasure outcome outside the polarization qubit.

## 21. Why does the location of noise matter?

A channel on an entangled resource is transformed by Bell measurements and feed-forward. A premeasurement error can change the correction record, while a local gate error can affect several stages.

## 22. Are teleportation's X/Z corrections error mitigation?

They are part of the noiseless protocol's feed-forward, not quantum error correction or noise mitigation by themselves.

## 23. What does readout mitigation calibrate?

The conditional distribution of reported outcomes for prepared basis states. Its matrix corrects estimated probabilities under a stable detector model.

## 24. Why can corrected probabilities be negative?

Matrix inversion acts on finite noisy counts and can produce quasi-probabilities outside [0,1]. Clipping would introduce additional bias, so the app labels and retains them.

## 25. Does readout mitigation restore Bob's damaged qubit?

No. It improves an estimate of a measurement quantity. The physical output density matrix remains unchanged.

## 26. What does zero-noise extrapolation estimate?

A zero-noise observable from runs at scaled noise strengths. The app fits a linear model to actual sampled observable values.

## 27. Why might mitigation fail?

Finite calibration counts, amplified sampling variance, model mismatch, drift, and nonlinear extrapolation bias can produce a worse estimate.

## 28. What uncertainties are displayed?

Readout uses a bootstrap over calibration and measurement counts. ZNE propagates independent binomial sampling errors through its fit weights; model bias is reported as a limitation.

## 29. What is the significance of the 2/3 benchmark?

It is an average limit for single-copy uniformly unknown pure-qubit measure-and-prepare transmission without shared entanglement. It does not constrain a chosen input state's fidelity by itself.

## 30. Are visibility and fidelity the same?

No. Visibility is contrast in a specified interference or coincidence measurement. Converting it to state fidelity requires additional assumptions.

## 31. What was wrong with interpreting 57% to 66% as an improvement?

The likely source paper's table gives those values for different polarizations, both after background subtraction. That table does not establish a before/after change.

## 32. How do you establish that the plots are genuine?

Every point is produced by the simulation or a documented measurement estimator. Exported CSVs and the generation script permit independent recalculation; tests compare graph data against analytical cases.

## 33. Why do shots not change exact fidelity?

The exact branch sum is deterministic. Shots change sampled counts and estimated observables, which have statistical variation.

## 34. How would you extend the project?

Add explicit optical loss modes, detector drift, tomography with physical reconstruction, extra-qubit error-correction experiments, and real hardware validation with device-specific noise.
