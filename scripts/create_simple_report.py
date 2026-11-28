"""Preserve supplied cover; add an understandable project report and real plots."""
from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.section import WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]
REF=Path('/Users/rks/Desktop/Project report format.docx')
OUT=ROOT/'output/report/Quantum Teleportation and Communication Report.docx'
before=hashlib.sha256(REF.read_bytes()).hexdigest()
doc=Document(REF); body=doc._element.body
for el in list(body)[24:]:
 if el.tag!=qn('w:sectPr'):body.remove(el)
# Change only the placeholder text; keep every run and its formatting.
title=body[6]; texts=title.findall('.//'+qn('w:t'))
texts[0].text='Quantum Teleportation and Communication'
for t in texts[1:]:t.text=''
section=doc.add_section(WD_SECTION_START.NEW_PAGE)
section.top_margin=section.bottom_margin=Inches(.8)
section.left_margin=section.right_margin=Inches(.9)
for el in list(section._sectPr):
 if el.tag==qn('w:pgBorders'):section._sectPr.remove(el)
# Independent styles leave the inherited cover styles untouched.
for name,size,bold in [('Report Body',12,False),('Report Heading',17,True),('Report Subheading',13,True),('Report Caption',10,False)]:
 s=doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
 s.font.name='Times New Roman';s.font.size=Pt(size);s.font.bold=bold;s.font.color.rgb=RGBColor(0,0,0)
 s.paragraph_format.line_spacing=1.2
 s.paragraph_format.space_after=Pt(9)
 if 'Heading' in name or 'Subheading' in name:s.paragraph_format.keep_with_next=True
 if name=='Report Heading':s.paragraph_format.space_after=Pt(16)
 if name=='Report Caption':s.font.italic=True

def p(text):return doc.add_paragraph(text,'Report Body')
def h(text):return doc.add_paragraph(text,'Report Heading')
def sub(text):return doc.add_paragraph(text,'Report Subheading')
def page(title):doc.add_page_break();h(title)
def bullet(text):p('• '+text)
def pic(name,caption):
 para=doc.add_paragraph();para.paragraph_format.keep_with_next=True
 para.add_run().add_picture(str(ROOT/'output/report/graphs'/name),width=Inches(6.35))
 doc.add_paragraph(caption,'Report Caption')

h('Project overview')
p('Quantum teleportation transfers the state of a quantum system from one place to another using shared entanglement and an ordinary classical message. This project demonstrates the process with a local computer simulation. The state of a photon’s polarization is represented by a qubit, and the sender and receiver are called Alice and Bob.')
p('The project answers three questions: can the ideal protocol reproduce the input state, how does noise reduce the quality of the transfer, and can measurement-error mitigation improve a noisy estimate? The results show accurate ideal teleportation, reduced fidelity under depolarizing noise, and useful but limited improvement from measurement calibration.')
p('The application was developed in Python using Qiskit and Qiskit Aer for quantum simulation, Streamlit for the interface, and Plotly for interactive state displays. The graphs in this report were created with Matplotlib from the project’s saved simulation results.')
sub('What this report covers')
for text in ['Motivation and background','Literature survey','Objectives and methodology','Results with three simple graphs','Main findings and conclusions','Future scope and references']:bullet(text)
sub('Three useful terms')
p('Qubit: a quantum unit of information. In this project, horizontal and vertical photon polarization represent its two basic states.')
p('Entanglement: a joint quantum relationship between two qubits that provides the shared resource for teleportation.')
p('Fidelity: a measure of how closely Bob’s final state matches Alice’s original state. A fidelity of 1, or 100%, means a perfect match within the model.')
p('The simulation transfers state information. It does not move matter, and it does not send a usable message faster than light. Bob still needs Alice’s classical message before completing the protocol.')

page('Motivation and background')
sub('Why the topic matters')
p('Quantum communication studies how information stored in quantum systems can be transferred reliably. A photon is useful for this purpose because its polarization can carry quantum information. However, unwanted interactions and imperfect operations can change the state during communication.')
p('Ordinary digital information can be read and copied repeatedly. An unknown quantum state cannot be handled in the same way. A measurement gives a limited outcome and can disturb the state. The no-cloning theorem also rules out a universal method for making a perfect extra copy of an arbitrary unknown state.')
p('Teleportation offers a different procedure. Alice and Bob first share an entangled pair. Alice then makes a joint measurement involving her input qubit and her half of the pair. She sends two ordinary bits to Bob, who uses them to choose a correction. His qubit then reproduces the original state in the ideal case [1].')
sub('Motivation for this project')
p('A real photonic experiment requires specialized sources, optical components and detectors. A simulation makes the logical protocol accessible on a normal laptop and allows each operation to be inspected. It also makes it possible to change the noise strength while keeping the rest of the experiment fixed.')
p('The project connects linear algebra with a practical quantum-information example. Quantum states are represented by vectors or matrices, and gates change those states through matrix operations. The report concentrates on the purpose and observable effect of these operations rather than lengthy mathematical derivations.')
sub('Problem statement')
p('Develop and study a three-qubit teleportation simulation that reproduces an input polarization state at Bob’s side, measures how noise affects the result, and examines whether selected estimation methods improve measurement accuracy.')
sub('Scope')
p('The model treats polarization as an ideal two-level quantum system. It does not reproduce an entire optical laboratory. Photon loss, beam-splitter wave interference, detector timing and multiple-photon production are not included. Results therefore describe the implemented gate-based model, not the measured performance of an optical device.')

page('Literature survey')
sub('The original teleportation proposal')
p('Bennett and colleagues proposed quantum teleportation in 1993 [1]. Their protocol uses a shared entangled pair, Alice’s joint measurement, and two classical bits. This work provides the basic sequence implemented in the project. Bob’s correction depends on the measurement bits and does not require knowledge of the unknown state’s amplitudes.')
sub('Experimental photonic teleportation')
p('Bouwmeester and colleagues reported an experimental demonstration involving photon polarization in 1997 [2]. The experiment used entangled photons, optical interference and coincidence detection. It provides an important experimental connection to the polarization states studied here.')
p('There is a practical difference between the two settings. The ideal gate circuit in this project distinguishes all four Bell-measurement outcomes. The cited optical experiment identifies a selected outcome through detector coincidences. The simulation therefore illustrates the logical protocol without reproducing the full optical arrangement.')
sub('Noise and error mitigation')
p('Later error-mitigation research studies ways to improve estimates obtained from imperfect quantum experiments. Temme, Bravyi and Gambetta describe methods that include extrapolating measured quantities toward lower noise [3]. Bravyi and colleagues study correction of measurement statistics using detector calibration [4].')
p('These studies motivate two tools in the application: readout calibration and zero-noise extrapolation. Readout calibration estimates how often the detector confuses zero and one. Zero-noise extrapolation combines measurements at several noise levels. Both improve estimates under suitable conditions; neither guarantees restoration of a damaged unknown quantum state.')
sub('How this project builds on the literature')
p('The project provides a small, reproducible environment for comparing ideal transfer, noisy transfer and mitigated measurement estimates. Its focus is educational and simulation based. Earlier experiments already studied imperfections, so the research gap is not the absence of previous noise studies.')
p('Experimental visibility and state fidelity must also be distinguished. Visibility describes contrast in an interference measurement, while fidelity describes agreement between states. The reported 57% and 66% values in the likely source are for different input polarizations; they are not used here as a verified before-and-after improvement or as simulation results [2].')

page('Objectives and methodology')
sub('Project objectives')
for text in ['Implement the standard teleportation protocol with three simulated qubits.','Represent horizontal, vertical, diagonal and circular polarization states.','Show the quantum circuit and compare Alice’s input with Bob’s output.','Introduce controlled noise and calculate the resulting fidelity.','Evaluate measurement-error mitigation and explain its limitations.','Present results in an interactive dashboard and simple graphs.']:bullet(text)
sub('The three qubits')
p('q0 represents Alice’s input photon polarization. q1 is Alice’s half of the entangled pair. q2 is Bob’s half of that pair. The input state is selected for testing, but Bob’s correction rule uses only Alice’s two measurement bits.')
sub('Step by step procedure')
for text in ['1. Prepare the chosen input state on q0.','2. Create an entangled pair between q1 and q2 using a Hadamard gate and a controlled-NOT gate.','3. Apply the teleportation gates to q0 and q1 so Alice can perform a Bell measurement.','4. Measure q0 and q1 to obtain two classical outcomes, m0 and m1.','5. Send the two bits to Bob. If m1 is 1, apply X; if m0 is 1, apply Z.','6. Compare Bob’s corrected output with the original input and calculate fidelity.']:p(text)
p('X exchanges the basic zero and one states; Z changes their relative phase. These corrections complete the teleportation protocol. They are not, by themselves, a general method for removing quantum noise.')

page('Simulation and experimental approach')
sub('Software implementation')
p('Qiskit constructs the actual quantum circuits. Qiskit Aer executes the measurements and conditional corrections. The program does not simply copy Alice’s input array into Bob’s output. An independent calculation over all measurement branches provides the exact output state for comparison.')
p('Streamlit provides controls for input states, noise strength, measurement shots and repeated trials. Interactive Bloch spheres display how states change. A pure state lies on the sphere’s surface, while a mixed state lies inside. Matplotlib produces the static graphs included in this report.')
sub('Noise models')
p('Bit-flip noise sometimes exchanges zero and one. Phase-flip noise changes their relative phase. Depolarizing noise progressively mixes the state with a completely random qubit state. Amplitude damping models relaxation from one toward zero; it is not the same as losing a photon.')
p('The simple noise graph uses one depolarizing channel on Bob’s half of the entangled pair, immediately after the pair is created. A noise strength of zero leaves the resource unchanged; a strength of one completely mixes Bob’s resource qubit under this chosen definition. Other operations remain ideal for this comparison.')
sub('Three experiments used in this report')
p('Experiment 1 tests ideal teleportation for six standard polarization states. Experiment 2 increases depolarizing noise and calculates the output fidelity. Experiment 3 adds detector readout errors, calibrates them, and compares a measurement estimate before and after mitigation.')
sub('Understanding exact results and measured estimates')
p('Fidelity in the first two experiments is calculated from the simulated output state. It is an exact model quantity and does not fluctuate with the number of measurement shots. The third experiment uses finite measurement counts and therefore has sampling uncertainty. A shot means one repeated execution and measurement of the circuit.')
p('The selected readout example uses 4096 measurement shots, 8192 shots for each calibration input, and random seed 42. Repeating an experiment with a new seed can change its measured estimate. All results are saved as tables so the figures can be reproduced.')

page('Results of ideal teleportation')
p('The first experiment tests horizontal, vertical, diagonal, anti-diagonal, and two circular polarization states. These include states with different populations and relative phases, so they test more than the transfer of a single zero or one value.')
p('All six inputs have fidelity equal to 1 within numerical precision. Bob’s final state therefore matches Alice’s original state in the ideal simulation. The small floating-point differences from exactly 1 are calculation rounding, not measured laboratory errors.')
pic('ideal.png','Figure 1. Ideal teleportation fidelity for six input polarization states. Source: results/ideal.csv. The graph shows calculated state fidelity, not a percentage of successful photon detections.')
sub('What the graph tells us')
p('All bars reach 100%. The result supports the correctness of the circuit under ideal conditions. The same correction procedure works for all selected inputs because the correction is determined by Alice’s measurement outcome.')
p('The project also tests arbitrary normalized complex input states and all four Bell-outcome corrections. Together, these checks provide stronger evidence than a single successful example. They do not establish that a real optical experiment would achieve the same performance.')
sub('A simple observation')
p('Teleportation can reproduce the original state even though Alice’s measurement produces a random result. The shared entanglement and the correct classical feed-forward make each branch lead to the required output.')

page('Effect of noise on teleportation')
p('The second experiment holds the input and channel location fixed while increasing depolarizing noise. The selected input is a circular polarization state, and the channel acts on Bob’s shared resource. The full teleportation protocol is then used to obtain the output.')
pic('noise.png','Figure 2. Fidelity versus depolarizing noise strength. Six points are selected from the calculated sweep in results/noise_sweep.csv. The line joins calculated values for clarity.')
sub('Reading the graph')
p('With no noise, the fidelity is 100%. At 20% noise strength it is 90%; at 40% it is 80%; and at maximum strength it is 50%. The steady decline shows that this channel makes Bob’s reconstructed state less similar to the original.')
p('For this particular depolarizing model and location, the relationship is simple: fidelity equals 1 minus half the noise strength. For example, p = 0.30 gives fidelity 0.85. Here p is the channel parameter, not a measured percentage of complete teleportation failures.')
sub('Why a 50% value occurs')
p('At maximum depolarizing strength, Bob’s output is completely mixed. It has no preferred Bloch direction and its overlap with any chosen pure target is one half. This is a statement about state similarity, not a claim that exactly half the physical photons were lost.')
p('The downward trend is specific to the displayed experiment. Other noise types can affect states differently. For example, phase-flip noise leaves horizontal and vertical states unchanged but can disturb diagonal and circular states. The application allows those comparisons, while this report keeps the graph focused on one easy-to-read case.')

page('Measurement error mitigation results')
p('A detector can sometimes report one when the actual result is zero, or the reverse. Readout calibration estimates these mistakes by measuring known zero and one inputs. The measured confusion probabilities are then used to correct the final measurement statistics.')
p('This example uses horizontal input, depolarizing noise strength 0.15, and a Z measurement. The Z value is the probability of zero minus the probability of one, so it ranges from −1 to +1 for a physical state. The correct value for the noisy output is 0.850; the ideal noise-free value would be 1.000.')
pic('mitigation.png','Figure 3. A measured Z estimate before and after readout mitigation. The dashed line is the noisy-state target. Error bars show one estimated standard error; the corrected error includes finite calibration sampling. Source: results/summary.json.')
sub('Interpretation')
p('The unmitigated estimate is about 0.653. After calibration it is about 0.846, much closer to the target of 0.850. The absolute error falls from about 0.197 to about 0.004 in this selected run. The corrected estimate has greater uncertainty, which is visible in the error bars.')
p('This improvement concerns a measurement estimate. Bob’s underlying noisy state is unchanged. Readout mitigation removes detector bias under the assumed detector model; it does not reverse the depolarizing damage to the qubit.')
p('Mitigation is not always beneficial. In a separate low-bias readout experiment, only 9 of 20 trials improved. The application also includes zero-noise extrapolation, but a nonlinear local-noise example produced worse estimates in all 12 recorded trials. These results show why uncertainty and failure cases must be reported.')

page('Main findings and conclusions')
sub('Main findings')
p('First, the implemented ideal protocol reproduces all six selected polarization states with fidelity equal to 1 within numerical precision. The arbitrary-input and correction-branch tests support the correctness of the simulation beyond those six examples.')
p('Second, controlled depolarizing noise reduces teleportation fidelity. At channel strength 0.30, the calculated fidelity is 0.85. Increasing the strength to its maximum gives a completely mixed output with fidelity 0.50 for a pure target.')
p('Third, readout calibration can improve an observable estimate. In the selected example, the estimate moves from 0.653 to 0.846 against a target of 0.850. However, mitigation can amplify statistical fluctuations, and the project contains examples where it makes the estimate worse.')
sub('Conclusion')
p('The project demonstrates that an unknown qubit state can be transferred using an entangled resource, a Bell measurement and two classical bits within the ideal gate model. It also demonstrates why practical communication must account for noise and why improved measurement estimates should not be confused with physical state recovery.')
p('The interactive application helps make the process understandable by displaying the circuit, measured outcomes, corrections and state comparisons. The simple graphs connect these operations to clear numerical observations: ideal agreement, noise-induced degradation and conditional benefits from calibration.')
sub('Limitations')
p('The model uses ideal state preparation and ideal measurement-basis rotations unless a documented noise channel is introduced. It assumes independent, stable errors. It does not model complete optical hardware, photon loss, detector timing, or changing environmental conditions.')
p('The reported results come from local simulation. They are not measurements from a physical quantum computer or optical experiment. The completed project validation recorded 85 passing automated tests; this supports the software checks but does not replace experimental validation.')

page('Future scope and references')
sub('Future scope')
p('A first extension is to estimate the output state from measurements along several directions, rather than reading the full simulated state directly. This would make the verification procedure closer to what an experiment can actually measure.')
p('Further improvements could include detector drift, photon loss with a separate loss outcome, and comparisons under equal measurement budgets. Testing different noise levels and input states would help identify when mitigation is useful and when its uncertainty cost is too large.')
p('A later stage could compare the simulation with real quantum hardware or a more detailed optical model. Genuine quantum error correction would require additional qubits and a separate encoding and recovery experiment.')
sub('References')
refs=[
'[1] Bennett, C. H., et al. (1993). Teleporting an unknown quantum state via dual classical and Einstein–Podolsky–Rosen channels. Physical Review Letters, 70, 1895–1899. doi:10.1103/PhysRevLett.70.1895.',
'[2] Bouwmeester, D., et al. (1997). Experimental quantum teleportation. Nature, 390, 575–579. doi:10.1038/37539. Authors’ text: https://arxiv.org/html/1901.11004v1.',
'[3] Temme, K., Bravyi, S., and Gambetta, J. M. (2017). Error Mitigation for Short-Depth Quantum Circuits. Physical Review Letters, 119, 180509. https://arxiv.org/abs/1612.02058.',
'[4] Bravyi, S., et al. (2021). Mitigating measurement errors in multi-qubit experiments. Physical Review A, 103, 042605. https://arxiv.org/abs/2006.14044.',
'[5] IBM Quantum. Classical feedforward and control flow. https://quantum.cloud.ibm.com/docs/en/qiskit/classical-feedforward-and-control-flow.',
'[6] Qiskit Aer. Simulators tutorial. https://qiskit.github.io/qiskit-aer/tutorials/1_aersimulator.html.'
]
for ref in refs:
 x=p(ref);x.paragraph_format.line_spacing=1.05;x.paragraph_format.space_after=Pt(7)
 for r in x.runs:r.font.size=Pt(10.5)
p('Graph reproduction: run scripts/simple_report_graphs.py using the project’s Python environment. The three plots use the saved ideal, noise-sweep and readout-result data. The graph source and image files accompany the report.')
# Preserve package members the high-level writer need not change.
tmp=ROOT/'tmp/simple_report/generated.docx';doc.save(tmp)
mutable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','word/styles.xml'}
with ZipFile(REF) as src,ZipFile(tmp) as generated,ZipFile(OUT,'w',ZIP_DEFLATED) as dest:
 originals=set(src.namelist())
 for name in src.namelist():dest.writestr(name,generated.read(name) if name in mutable else src.read(name))
 for name in generated.namelist():
  if name not in originals:dest.writestr(name,generated.read(name))
assert before==hashlib.sha256(REF.read_bytes()).hexdigest()
with ZipFile(REF) as a,ZipFile(OUT) as b:
 assert all(a.read(n)==b.read(n) for n in a.namelist() if n not in mutable)
print(OUT)
