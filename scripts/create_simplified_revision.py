"""Simplify the report while preserving its existing cover and source file."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'output/report/Quantum Teleportation and Communication Report.docx'
OUT=ROOT/'output/report/Quantum Teleportation and Communication Simplified Report.docx'
TMP=ROOT/'tmp/report_revision';TMP.mkdir(parents=True,exist_ok=True)
source_hash=hashlib.sha256(SRC.read_bytes()).hexdigest()
doc=Document(SRC);body=doc._element.body
cover=[e.xml for e in list(body)[:25]]
for e in list(body)[25:]:
 if e.tag!=qn('w:sectPr'):body.remove(e)
def p(t):return doc.add_paragraph(t,'Report Body')
def h(t):return doc.add_paragraph(t,'Report Heading')
def sub(t):
 para=doc.add_paragraph(t,'Report Subheading');para.paragraph_format.space_before=Pt(9);para.paragraph_format.space_after=Pt(7);return para
def page(t):doc.add_page_break();h(t)
def pic(name,caption,new=False):
 folder=ROOT/('output/report/simple_revision/graphs' if new else 'output/report/graphs')
 para=doc.add_paragraph();para.paragraph_format.keep_with_next=True
 para.add_run().add_picture(str(folder/name),width=Inches(6.35))
 doc.add_paragraph(caption,'Report Caption')

h('Project overview and motivation')
p('We use a computer simulation to show how quantum teleportation works. Alice is the sender and Bob is the receiver. The goal is to make Bob’s qubit have the same quantum state as Alice’s starting qubit. We then add noise and check how much the result changes.')
p('The ideal simulation transfers all six tested states correctly. Noise can reduce the match between input and output. Calibrating measurement errors can improve the reported measurement value, but it does not repair the damaged quantum state.')
sub('Why we are doing this project')
p('Quantum communication needs reliable ways to transfer quantum information. Real devices make mistakes, so an ideal demonstration is only the starting point. This project lets us change one error setting at a time and see its effect on a normal laptop.')
p('A real photon experiment needs special optical equipment. Here, a qubit represents the polarization of a photon: horizontal, vertical, diagonal or circular. We study the logic of teleportation without building that optical equipment.')
sub('Three words used throughout the report')
p('Qubit: the basic unit of quantum information. Measuring it in the usual zero–one basis gives either 0 or 1. Its state also contains information about how these outcomes combine.')
p('Entanglement: a shared quantum relationship between two qubits. Alice and Bob use one entangled pair as the resource for teleportation.')
p('Fidelity: a score showing how closely Bob’s output state matches the input. A score of 1, or 100%, means a perfect match in this model. It is not a photon detection rate.')
sub('What teleportation means here')
p('We transfer a quantum state, not a physical object. Alice must send Bob two ordinary bits, so the method cannot send a usable message faster than light. Alice’s original state is consumed by her measurement; the process does not create an extra copy.')
p('The report explains the protocol, gives exact steps for adding noise in the app, and uses eight simple graphs to show the results. Five graphs add comparisons beyond the original report.')

page('Literature survey')
sub('The original idea')
p('Bennett and colleagues introduced quantum teleportation in 1993 [1]. They showed how a shared entangled pair and two ordinary bits allow Bob to reconstruct an unknown input state. This is the basic procedure used in our circuit.')
sub('A photon experiment')
p('Bouwmeester and colleagues demonstrated photonic teleportation in 1997 [2]. They used photon polarization, optical components and detector coincidences. Their work connects the abstract protocol to a laboratory experiment.')
p('Our simulation uses a three-qubit gate circuit. It includes all four possible outcomes of Alice’s Bell measurement. The cited optical experiment selected a particular outcome using its detector arrangement, so our program is not an exact model of that apparatus.')
sub('Ways to improve noisy estimates')
p('Temme, Bravyi and Gambetta studied error mitigation in 2017 [3]. One idea is to measure a quantity at several noise levels and estimate what it would be at zero noise. This is called zero-noise extrapolation.')
p('Bravyi and colleagues studied measurement-error mitigation [4]. The idea is to test a detector on known inputs, estimate its mistakes, and use those estimates to adjust later measurement statistics.')
sub('What we take from these studies')
p('We implement the standard teleportation steps and compare ideal and noisy results. We also use detector calibration to study whether a measurement estimate becomes more accurate. The app includes zero-noise extrapolation as a further experiment.')
p('This is an educational simulation, not a claim of a new teleportation protocol. Our contribution is an interactive way to connect circuit steps, noise settings and visible results. Improvements are checked against a known simulation target and repeated trials.')
p('The graphs in this report are our simulation results. They are not measurements copied from a physical photon experiment. Interference visibility and state fidelity are different quantities and are not treated as interchangeable.')

page('Objectives and method')
sub('What we want to achieve')
for t in ['1. Build and run the three-qubit teleportation circuit.','2. Test horizontal, vertical, diagonal and circular input states.','3. Add controlled noise and compare Bob’s output with the input.','4. Test whether detector calibration improves measurement estimates.','5. Present the process and results in a clear interactive app.']:p(t)
sub('What the three qubits do')
p('q0 holds Alice’s input state. q1 belongs to Alice and q2 belongs to Bob. We first entangle q1 and q2 so that Alice and Bob share the resource needed for teleportation.')
sub('The six steps in the circuit')
for t in ['1. Prepare the chosen input on q0.','2. Create the entangled pair on q1 and q2 using H and controlled-NOT gates. H creates a superposition; controlled-NOT links the qubits.','3. Apply a controlled-NOT from q0 to q1, then H on q0. These gates prepare Alice’s two qubits for the Bell measurement.','4. Measure q0 and q1. Call the two results m0 and m1.','5. Send both bits to Bob. Apply X to q2 if m1 is 1, then Z if m0 is 1. X swaps 0 and 1; Z changes their relative phase.','6. Compare Bob’s corrected state with the original input and calculate fidelity.']:p(t)
p('Python and Qiskit build the circuit. Qiskit Aer runs it, and Streamlit shows the controls and results. The program performs the measurements and corrections; it does not simply assign Alice’s state to Bob. Matplotlib creates the report graphs.')

page('How to add noise in the app')
p('Adding noise means selecting an error model and inserting its effect at a chosen point in the simulated circuit. No extra hardware is needed. Start with the following experiment so that only the noise strength changes.')
sub('Run a clean baseline first')
for t in ['1. Open the project app and select “Quantum noise laboratory” in the navigation. If the app is stopped, run .venv/bin/python -m streamlit run app.py from the project folder, then open http://localhost:8501.','2. In the sidebar, set “Input polarization” to horizontal, shown as |0⟩ · H. Set “Simulation shots” to 4096 and “Random seed” to 42.','3. Set “Noise channel” to “Depolarizing” and “Application location” to “Quantum communication channel”.','4. Set “Channel strength p” to 0.00. Click “Run noisy teleportation”. Record “State fidelity”; it should be approximately 1.000000.']:p(t)
sub('Add noise and compare')
for t in ['5. Change only “Channel strength p” to 0.30. Click “Run noisy teleportation” again. Moving the slider alone does not update an already saved run.','6. Record the new fidelity. For this model and location, expect 0.850000. “P(Bob = 0)” should be 0.8500 for the horizontal input.','7. Repeat at p = 0.10, 0.20, 0.40 and 0.50. Write down the strength and fidelity each time. Keep the input, location and noise type fixed.','8. Under “Channel-response experiment”, set “Sweep points” to 11 and click “Calculate all four noise curves”. Use “Export data · CSV” to save the results. This button sweeps all four noise types, not only the selected type.']:p(t)
p('For depolarizing noise in this location, the expected fidelity values are 1.00, 0.95, 0.90, 0.85, 0.80 and 0.75 at p = 0.00, 0.10, 0.20, 0.30, 0.40 and 0.50 respectively. These are exact state calculations within the model.')

page('What changes when we add noise')
sub('What the software actually does')
p('The controls create a NoiseSpec containing the noise type, strength and location. The circuit builder inserts the corresponding quantum channel at that location. A channel is a rule describing how an error changes a quantum state. Qiskit Aer then runs the noisy circuit and Bob’s normal correction steps.')
p('For our main experiment, the channel acts once on Bob’s qubit q2, just after the entangled pair is created. At p = 0 the channel has no effect. Depolarizing noise mixes the state with a completely random state; p = 1 means complete mixing under this app’s definition.')
sub('The four noise choices')
p('Bit flip: sometimes exchanges 0 and 1. Phase flip: changes the relative phase, which matters for diagonal and circular states even when zero–one probabilities look unchanged.')
p('Depolarizing: removes the state’s preferred direction by mixing it with a random state. Amplitude damping: models relaxation from 1 toward 0 at the location where it is applied. It does not model a photon disappearing.')
sub('The four location choices')
p('Quantum communication channel: one noise operation on Bob’s q2 after entanglement. Bell-pair preparation: separate noise operations on q1 and q2 after entanglement.')
p('Local quantum gates: noise after the H and controlled-NOT gates on their participating qubits, and after corrections that are executed. Measurement operations: quantum noise on Alice’s q0 and q1 just before their ideal measurement. This is different from a detector reporting the wrong classical bit.')
p('The same strength at different locations can mean different numbers of noise operations. Compare locations carefully; equal p does not mean equal total disturbance.')
sub('Keep noise strength and shots separate')
p('Changing p changes the quantum-noise model. Changing shots changes how many measurements are sampled. More shots usually reduce sampling variation, but do not remove the chosen quantum noise. The displayed exact state fidelity does not fluctuate with shots.')

page('Ideal teleportation results')
p('We first run the protocol without noise. We test six polarization states, including states that differ in phase as well as measurement probabilities.')
p('Every tested state reaches 100% fidelity within numerical rounding. This checks that the ideal teleportation circuit and Bob’s corrections work for these inputs.')
pic('ideal.png','Figure 1. Exact ideal fidelity for six inputs. Source: results/ideal.csv. The values describe state agreement in a simulator.')
sub('How to read this graph')
p('The horizontal axis lists the input states. The vertical axis gives fidelity as a percentage. All six bars reach 100%, so Bob’s final state matches the input in each test.')
sub('What we learn')
p('Alice’s measurement result can be random while the corrected output is still right. Her two bits tell Bob which correction to apply. They do not tell him the full description of the unknown input state.')
p('A perfect simulated result is the baseline for later comparisons. It does not imply that real optical hardware would achieve 100% fidelity.')

page('Increasing depolarizing noise')
p('Next, we increase the strength of one depolarizing channel on Bob’s share of the entangled pair. The saved sweep uses the circular-plus input. All other settings in this comparison stay fixed.')
pic('noise.png','Figure 2. Exact fidelity falls as depolarizing strength increases. Source: results/noise_sweep.csv. Six points are displayed from the saved sweep.')
sub('How to read this graph')
p('The horizontal axis is the noise strength. The vertical axis is fidelity. At 0% strength, fidelity is 100%. At 20% strength it is 90%, and at 40% it is 80%. At the maximum strength it reaches 50%.')
sub('A simple numerical example')
p('For this channel and location, fidelity = 1 − p/2. When p = 0.30, fidelity = 0.85. A strength of 0.30 therefore does not mean that 30% of complete teleportation attempts failed.')
p('At maximum depolarizing strength, the output is fully mixed and has no preferred direction. Its fidelity with a pure target is 50%. This value is not a photon-loss percentage.')

page('Phase flip and the input state')
p('We apply phase-flip noise with p = 0.30 at the quantum communication channel. Only the input state changes. This asks whether the same error setting affects every state equally.')
pic('phase_states.png','Figure 3. Phase-flip noise at p = 0.30. Source: results/state_dependence.csv. One channel acts on Bob’s share of the entangled pair.',True)
sub('How to read this graph')
p('Horizontal and vertical inputs still reach 100% fidelity. Diagonal, anti-diagonal and both circular inputs reach 70%.')
sub('Why the bars are different')
p('Horizontal and vertical states are unchanged as physical states by this phase flip. The other inputs depend on the relative phase between their components, so the error can change the state that Bob receives.')
sub('Try it in the app')
p('Select “Phase flip”, keep p = 0.30 and the communication-channel location, and run with horizontal input. Then select diagonal input and run again. Expect the fidelity to change from about 1.00 to 0.70.')
p('The lesson is that a good result for one input does not prove the channel is harmless for every input.')

page('Bit flip and the input state')
p('Now keep the same strength and location, but change the noise type to bit flip. The graph is calculated by running the project’s exact teleportation model for each input.')
pic('bit_states.png','Figure 4. Bit-flip noise at p = 0.30. Source: simple_revision/graphs/bit_states.csv. Each bar is an exact calculated fidelity.',True)
sub('How to read this graph')
p('Diagonal and anti-diagonal inputs have 100% fidelity. Horizontal, vertical and circular inputs have 70% fidelity.')
sub('Why this differs from phase flip')
p('A bit flip exchanges the zero and one components. That leaves diagonal and anti-diagonal inputs physically unchanged, apart from an irrelevant overall phase where applicable. It changes the other tested states.')
sub('Try it in the app')
p('Select “Bit flip” at p = 0.30. Run first with horizontal input and then with diagonal input. Keep the communication-channel location. Expect about 0.70 and 1.00 fidelity respectively.')
p('Together, the phase-flip and bit-flip graphs show why we need several test states. Noise can preserve one kind of state while damaging another.')

page('Comparing the four noise types')
p('For this comparison, use the circular-plus input and one noise channel on Bob’s resource qubit. Set p = 0.30 for every channel.')
pic('channel_comparison.png','Figure 5. Four channels with circular-plus input at p = 0.30. Source: simple_revision/graphs/channel_comparison.csv.',True)
sub('What the values show')
p('Bit flip and phase flip both give 70.0% fidelity. Depolarizing noise gives 85.0%. Amplitude damping gives about 91.8% for this particular experiment.')
sub('What the comparison means')
p('The models change a state in different ways, so the same numerical setting does not produce the same fidelity. This graph does not prove that amplitude damping is always the least harmful noise.')
p('The damping channel here acts on one half of the entangled pair. It should not be interpreted as simply applying relaxation directly to Alice’s original input.')
sub('Try it in the app')
p('Choose the circular-plus input, set p = 0.30 and keep the communication-channel location. Run once for each noise type. Record the fidelity after every run and compare it with the bars.')

page('What Bob would measure')
p('Fidelity compares complete states. Measurement probabilities answer a more concrete question: if Bob measures 0 or 1, how often should each result occur? Here the input is horizontal.')
pic('output_probabilities.png','Figure 6. Bob’s exact zero–one probabilities before and after depolarizing noise at p = 0.30. Source: simple_revision/graphs/output_probabilities.csv.',True)
sub('How to read this graph')
p('Without noise, Bob obtains 0 with probability 100% and 1 with probability 0%. With the chosen noise, these probabilities become 85% and 15%.')
p('For 1000 repeated measurements, we would expect roughly 850 zeros and 150 ones. Actual counts fluctuate from run to run. The bars show calculated probabilities, not a particular sampled set of 1000 measurements.')
sub('Why we still need fidelity')
p('Matching zero–one probabilities alone does not prove two quantum states are identical. A phase error can change a state without changing those probabilities. This is why the earlier tests also include diagonal and circular states.')
p('In the app, compare “P(Bob = 0)” for horizontal input at p = 0.00 and p = 0.30. The expected values are 1.0000 and 0.8500.')

page('Correcting detector measurement errors')
p('A detector can report the wrong bit even after the quantum circuit has finished. To calibrate it, we measure known zero and one inputs and estimate how often each is confused with the other. We then use these rates to adjust later measurement statistics.')
pic('mitigation.png','Figure 7. One saved readout-calibration run. Source: results/summary.json. Error bars show one estimated standard error, including calibration uncertainty for the adjusted value.')
sub('Understanding the numbers')
p('This experiment uses horizontal input, depolarizing strength 0.15, 4096 measurement shots and 8192 calibration shots for each known input. The simulated detector mistakes 0 for 1 with probability 0.12 and 1 for 0 with probability 0.18.')
p('The plotted Z value means probability of 0 minus probability of 1. The correct value for this noisy state is 0.850. Before calibration the estimate is 0.653; after adjustment it is 0.846, much closer to the target.')
sub('What improves and what stays noisy')
p('The measurement estimate improves. The quantum state itself still contains depolarizing noise. Its ideal, noise-free Z value would be 1.000, so correcting the detector should not be described as fully removing the quantum noise.')

page('Checking the result across repeated trials')
p('One good run is not enough to judge a measurement method. We therefore examine 12 saved trials of the same detector-calibration experiment, using different random seeds.')
pic('repeated_mitigation.png','Figure 8. Absolute error before and after readout mitigation in 12 trials. Source: results/readout_trials.csv. Lower values mean a more accurate estimate.',True)
sub('How to read this graph')
p('Each point is one trial. Absolute error is the distance between the measured estimate and the correct noisy-state target of 0.850. The adjusted estimate has lower error in all 12 displayed trials.')
p('The average error decreases from about 0.195 before mitigation to about 0.0086 after mitigation. The points vary because each trial uses a finite set of measurement and calibration samples.')
sub('Does mitigation always help')
p('No. In a separate experiment with smaller detector bias, only 9 of 20 trials improved. Calibration can increase uncertainty enough to outweigh its benefit. A separate nonlinear zero-noise-extrapolation example also became worse in all 12 recorded trials.')
p('We should report both successful and unsuccessful settings. These graphs support improvement in the displayed experiment, not a guarantee for every input, noise level or device.')

page('Main findings and conclusions')
sub('What we found')
p('1. Ideal teleportation works in the implemented model. All six tested inputs have fidelity equal to 1 within numerical precision.')
p('2. Adding depolarizing noise reduces fidelity. With one communication-channel operation at p = 0.30, fidelity is 0.85. More shots do not change this exact state value.')
p('3. The input matters. At p = 0.30, phase flip preserves horizontal and vertical states, while bit flip preserves diagonal and anti-diagonal states. Other tested inputs are affected.')
p('4. The type of noise matters. For circular-plus input at the same p = 0.30 setting, the four channels produce different fidelities. Their parameters do not represent identical physical disturbances.')
p('5. Detector calibration can improve a measurement estimate. The selected estimate changes from 0.653 to 0.846 against a noisy-state target of 0.850. The 12-trial comparison supports this benefit for the selected settings.')
sub('Conclusion')
p('We have built a simulation that prepares a state, shares entanglement, measures Alice’s qubits, sends two classical bits and applies Bob’s corrections. The ideal output matches the input. Adding a chosen noise channel lets us see how imperfections affect that transfer.')
p('The practical procedure is simple: run a baseline at p = 0, change one noise setting, run again, record fidelity, and compare. Calibration is a separate step that can improve measured statistics. It should not be confused with repairing the state itself.')
sub('Limitations')
p('These are computer-simulation results. The model does not include a complete optical setup, photon loss, detector timing or changing environmental conditions. Exact state information is available to the simulator; a real experiment would need extra measurements to estimate it.')

page('Future scope and references')
sub('Future scope')
p('We can extend the project by estimating Bob’s state from measurements in several bases, comparing mitigation methods with the same total number of shots, and testing changing detector error rates. A separate loss outcome would be needed to model missing photons.')
p('A later version could compare these predictions with a real quantum device or a more detailed photon experiment. Actual quantum error correction would require extra qubits, an encoding scheme and a recovery procedure.')
sub('References')
refs=[
'[1] Bennett, C. H., et al. (1993). Teleporting an unknown quantum state via dual classical and Einstein–Podolsky–Rosen channels. Physical Review Letters, 70, 1895–1899. doi:10.1103/PhysRevLett.70.1895.',
'[2] Bouwmeester, D., et al. (1997). Experimental quantum teleportation. Nature, 390, 575–579. doi:10.1038/37539.',
'[3] Temme, K., Bravyi, S., and Gambetta, J. M. (2017). Error Mitigation for Short-Depth Quantum Circuits. Physical Review Letters, 119, 180509. https://arxiv.org/abs/1612.02058.',
'[4] Bravyi, S., et al. (2021). Mitigating measurement errors in multi-qubit experiments. Physical Review A, 103, 042605. https://arxiv.org/abs/2006.14044.',
'[5] IBM Quantum. Classical feedforward and control flow. https://quantum.cloud.ibm.com/docs/en/qiskit/classical-feedforward-and-control-flow.',
'[6] Qiskit Aer. Simulators tutorial. https://qiskit.github.io/qiskit-aer/tutorials/1_aersimulator.html.'
]
for t in refs:
 para=p(t);para.paragraph_format.line_spacing=1.05;para.paragraph_format.space_after=Pt(7)
 for r in para.runs:r.font.size=Pt(10.5)
sub('Reproducing the graphs')
p('The three original graphs are produced by scripts/simple_report_graphs.py. The five additional graphs are produced by scripts/expanded_report_graphs.py using the project Python environment. New figure data and PNG files are saved in output/report/simple_revision/graphs. No physical hardware data are used.')
assert [e.xml for e in list(body)[:25]]==cover
raw=TMP/'generated.docx';doc.save(raw)
mutable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','word/styles.xml'}
with ZipFile(SRC) as a,ZipFile(raw) as b,ZipFile(OUT,'w',ZIP_DEFLATED) as out:
 for name in a.namelist():out.writestr(name,b.read(name) if name in mutable else a.read(name))
 for name in b.namelist():
  if name not in a.namelist():out.writestr(name,b.read(name))
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==source_hash
print(OUT)
