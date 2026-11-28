"""Build a 34-page report and offline 15-slide deck from executed evidence."""
import base64
import html
import json
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, Table, TableStyle, Image
from reportlab.pdfgen import canvas
from .report_content import report_sections

ROOT = Path(__file__).resolve().parents[1]
NAVY = colors.HexColor("#11203a")
TEAL = colors.HexColor("#137e85")


def make_report(sections):
    output = ROOT/"output/pdf/college_report.pdf"
    output.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(output), pagesize=A4)
    pdf.setTitle("Quantum Teleportation & Communication - College Project Report")
    pdf.setAuthor("Quantum Teleportation Lab Project")
    width, height = A4
    left, content_width = 53, width-106
    diagnostics = []
    for number, section in enumerate(sections, 1):
        pdf.setFillColor(NAVY); pdf.rect(0,height-13,width,13,fill=1,stroke=0)
        pdf.setFont("Helvetica-Bold",8.5); pdf.setFillColor(TEAL)
        pdf.drawString(left,height-48,section["chapter"])
        heading = Paragraph(html.escape(section["title"]), ParagraphStyle("Title",fontName="Helvetica-Bold",fontSize=23,leading=29,textColor=NAVY))
        _, heading_height = heading.wrap(content_width,100)
        heading.drawOn(pdf,left,height-70-heading_height)
        top = height-86-heading_height
        def flowables(font):
            style = ParagraphStyle("Body",fontName="Helvetica",fontSize=font,leading=font*1.48,
                                   textColor=colors.HexColor("#25334a"),spaceAfter=12,alignment=TA_LEFT)
            items=[]
            for paragraph in section["paragraphs"]:
                items.append(Paragraph(html.escape(paragraph),style))
            if section.get("equation"):
                eq = ParagraphStyle("Equation",parent=style,fontName="Courier",fontSize=10,leading=15,
                    backColor=colors.HexColor("#edf5f6"),borderPadding=12,spaceBefore=8,spaceAfter=16)
                items.append(Paragraph(html.escape(section["equation"]),eq))
            if section.get("table"):
                data = section["table"]
                if data == "ideal":
                    frame=pd.read_csv(ROOT/"results/ideal.csv")
                    names=["H", "V", "D", "A", "+i", "-i"]
                    data=[["Input", "Fidelity", "Purity", "Bloch (x,y,z)"]]+[[name,f"{row.fidelity:.6f}",f"{row.purity:.6f}",f"({row.x:.2f},{row.y:.2f},{row.z:.2f})"] for name,row in zip(names,frame.itertuples())]
                cell_style=ParagraphStyle("Cell",fontName="Helvetica",fontSize=9,leading=13,textColor=NAVY)
                rows=[[Paragraph(html.escape(str(cell)),cell_style) for cell in row] for row in data]
                table=Table(rows,colWidths=[content_width/len(rows[0])]*len(rows[0]),hAlign="LEFT")
                table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dce9ee")),
                    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f0f4f8")]),
                    ("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),9),
                    ("RIGHTPADDING",(0,0),(-1,-1),9),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8)]))
                items.append(table)
            if section.get("image"):
                img=Image(str(ROOT/"results/graphs"/section["image"]))
                scale=min(content_width/img.imageWidth,210/img.imageHeight)
                img.drawWidth=img.imageWidth*scale; img.drawHeight=img.imageHeight*scale
                items.append(img)
            return items
        note_style=ParagraphStyle("Note",fontName="Helvetica",fontSize=9,leading=13,textColor=NAVY)
        note=Paragraph(html.escape(section["note"]),note_style)
        _, note_height=note.wrap(content_width-28,90)
        note_bottom=64
        note_top=note_bottom+note_height+24
        available=top-note_top-16
        chosen=None
        for size in (12,11.5,11,10.5):
            items=flowables(size)
            heights=[item.wrap(content_width,available)[1] for item in items]
            total=sum(heights)+12*(len(items)-1)
            if total<=available:
                chosen=(items,heights,size,total); break
        if chosen is None:
            raise RuntimeError(f"Page {number} overflows: {section['title']} ({total:.1f} > {available:.1f})")
        items,heights,size,total=chosen
        cursor=top
        for item,item_height in zip(items,heights):
            cursor-=item_height
            item.drawOn(pdf,left,cursor)
            cursor-=12
        pdf.setFillColor(colors.HexColor("#edf5f6")); pdf.roundRect(left,note_bottom,content_width,note_height+24,7,fill=1,stroke=0)
        pdf.setFillColor(TEAL); pdf.rect(left,note_bottom,3,note_height+24,fill=1,stroke=0)
        note.drawOn(pdf,left+14,note_bottom+12)
        pdf.setFillColor(colors.HexColor("#718098")); pdf.setFont("Helvetica",8)
        pdf.drawString(left,35,"QUANTUM TELEPORTATION LAB  |  REPRODUCIBLE SIMULATION STUDY")
        pdf.drawRightString(width-left,35,f"{number:02d} / {len(sections):02d}")
        diagnostics.append(dict(page=number,title=section["title"],font_size=size,bottom_of_body=cursor,words=sum(len(p.split()) for p in section["paragraphs"])))
        pdf.showPage()
    pdf.save()
    (ROOT/"results/report_layout.json").write_text(json.dumps(diagnostics,indent=2))
    return output


def make_presentation(summary):
    r,z=summary["readout"],summary["zne"]
    slides=[
        ("Quantum Teleportation & Communication", "Interactive simulation of state transfer, channel noise, and error mitigation", ["A local research laboratory built with Qiskit, Aer, and Streamlit.","Three qubits. Two classical bits. A scientifically testable protocol."], None,
         "Introduce the project and the polarization-qubit abstraction. Add the team's names to this editable slide before presenting."),
        ("The problem: transfer an unknown state", "Measurement and copying are constrained by quantum mechanics", ["One measurement cannot reveal an arbitrary qubit's complex amplitudes.","The no-cloning theorem rules out a universal perfect copier.","Teleportation consumes entanglement and the original state."], None,
         "Explain why sending a measured classical description is insufficient for one unknown input. Source: Bennett et al., https://doi.org/10.1103/PhysRevLett.70.1895"),
        ("A focused simulation research gap", "Isolate noise and estimation effects in an accessible experiment", ["Earlier photonic experiments already faced and investigated imperfections.","This project varies explicit channels and their locations.","The gate abstraction does not reproduce the optical apparatus."], None,
         "Avoid claiming that earlier work ignored noise. Explain the narrow educational scope. Photonic connection: https://arxiv.org/html/1901.11004v1"),
        ("Three research questions", "State transfer, degradation, and estimation", ["Can the measured protocol reconstruct an arbitrary polarization qubit?","How do channel type, strength, and placement affect fidelity?","When do mitigation methods reduce observable-estimation error?"], None,
         "State the questions before presenting results; distinguish state fidelity from estimator error."),
        ("Objectives become measurable checks", "Correctness first; visualization follows the data", ["Validate ideal transfer and every Bell correction branch.","Measure fidelity, purity, populations, and Bloch coordinates.","Compare four channels and two mitigation estimators.","Export reproducible tables, uncertainty, and failure cases."], None,
         "Show how objectives map to automated tests and experiment outputs."),
        ("How teleportation works", "Shared entanglement + Bell measurement + classical feed-forward", ["Prepare q0 and share an entangled q1–q2 pair.","Alice measures m0 and m1 after CX and H.","Bob applies X when m1=1, then Z when m0=1.","The correction uses the bits, never the unknown amplitudes."], None,
         "Use the simulator to show the 00,01,10,11 correction mapping. No usable information arrives before the classical message. https://doi.org/10.1103/PhysRevLett.70.1895"),
        ("Two complementary calculations", "Exact state reference and actual sampled measurement", ["Qiskit evolves a full density matrix and sums projected branches.","Aer executes mid-circuit measurements and if_test corrections.","The two results are cross-checked; exact fidelity has no shot variation."], None,
         "Explain why exact branch enumeration is not direct assignment to Bob. Official API: https://quantum.cloud.ibm.com/docs/en/qiskit/classical-feedforward-and-control-flow"),
        ("Circuit architecture", "q0: input · q1: Alice resource · q2: Bob", ["H + CX creates the Bell pair.","CX + H enables Bell analysis.","Measured classical bits control the final Paulis."], "teleportation_circuit.png",
         "Read the actual generated circuit from left to right. Identify the classical control blocks and distinguish them from quantum error correction."),
        ("A Bloch vector tells the state story", "Pure states lie on the sphere; mixed states lie inside", ["Coordinates are Tr(ρX), Tr(ρY), Tr(ρZ).","Unitary gates rotate the vector while preserving purity.","Noise can shorten the vector; the app never renormalizes it."], None,
         "Switch to the live app, rotate the sphere, and import a noisy Bob state. The geometry is state space, not photon motion."),
        ("Four channels, different responses", "Circular input · one channel on Bob's shared resource", ["Bit flip, phase flip, depolarization, and amplitude damping.","Depolarization convention: E(ρ)=(1−p)ρ+pI/2.","Amplitude damping is two-level relaxation, not photon loss."], "noise_sweep.png",
         "All plotted values are generated by exact protocol simulation. Different placement or input changes the result. Data: results/noise_sweep.csv"),
        ("Mitigation changes an estimate", "The physical output state remains unchanged", [f"Readout: {r['raw']:.4f} → {r['mitigated']:.4f}; noisy-state target 0.8500.",f"ZNE: {z['raw']:.4f} → {z['mitigated']:.4f}; ideal target 1.0000.","Calibration uses measured counts; ZNE uses measured scale points.","Sampling uncertainty and model bias must be assessed separately."], None,
         "Readout bootstrap SE: %.4f; ZNE propagated sampling SE: %.4f. Different targets mean these are not two estimates of the same recovered state. Sources: https://arxiv.org/abs/2006.14044 and https://arxiv.org/abs/1612.02058"%(r['stderr'],z['stderr'])),
        ("Results include failures", "A favorable estimate is not a universal recovery claim", ["Six ideal inputs: fidelity 1 within numerical precision.","Depolarizing p=0.30: uniform-input mean fidelity 0.85.","Low-bias readout improved 9/20 generated trials.","Nonlinear local damping: linear ZNE improved 0/12 trials."], "zne.png",
         "Point to the raw trial CSVs. Readout failure mean error increased; nonlinear ZNE model bias is not captured by its sampling error bars. 2/3 is an ensemble classical benchmark under stated assumptions."),
        ("The optical comparison needs care", "Visibility, fidelity, and Bell discrimination differ", ["A complete ideal gate Bell measurement resolves all outcomes.","The cited optical setup selects coincidence events.","57% and 66% in the likely source concern different polarizations.","The proposed before/after visibility improvement is not verified."], None,
         "The original handwritten notes were not supplied, so attribution remains provisional. Table 1 in https://arxiv.org/html/1901.11004v1 is the supporting primary source. Do not call those literature numbers simulation results."),
        ("Conclusions within the model", "Correct protocol, meaningful noise experiments, honest estimation", ["Teleportation works for arbitrary tested pure input qubits.","Noise response depends on state, channel, and location.","Mitigation can reduce bias and can also worsen error.","No optical apparatus or real hardware has been validated here."], None,
         "Summarize evidence, not stronger claims. The program transfers state information and requires a classical message."),
        ("Next: characterization and realistic channels", "Extend the science before adding more visual complexity", ["Sample tomography and compare physical reconstruction methods.","Study equal shot budgets, detector drift, and extrapolation bias.","Add explicit optical erasure and source/detector models.","Treat extra-qubit error correction and hardware as separate experiments."], None,
         "Finish with the five-minute demo or questions. Full references and reproducibility instructions are in the report and docs/references.md."),
    ]
    sections=[]; outline=["# 15-slide presentation outline", "Open presentation.html locally. Use arrow keys; N toggles notes; F requests full screen. All assets are embedded and work offline."]
    for i,(title,subtitle,bullets,image,notes) in enumerate(slides,1):
        body="".join(f"<li>{html.escape(point)}</li>" for point in bullets)
        img=""
        if image:
            encoded=base64.b64encode((ROOT/"results/graphs"/image).read_bytes()).decode()
            img=f'<img src="data:image/png;base64,{encoded}" alt="{html.escape(subtitle)}">'
        sections.append(f'<section class="slide {"with-image" if image else ""}" id="slide-{i}" aria-label="Slide {i}"><div class="count">{i:02d} / 15</div><h1>{html.escape(title)}</h1><p class="sub">{html.escape(subtitle)}</p><div class="body"><ul>{body}</ul>{img}</div><aside class="notes">{html.escape(notes)}</aside></section>')
        outline.append(f"\n## {i}. {title}\n\n{subtitle}\n\n"+"\n".join("- "+point for point in bullets)+f"\n\nSpeaker notes: {notes}")
    html_deck='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Quantum Teleportation & Communication</title><style>
    *{box-sizing:border-box}body{margin:0;background:#080e1d;color:#e7eef9;font-family:Arial,sans-serif}.slide{display:none;width:100%;height:100vh;padding:7vh 7vw;position:relative;overflow:auto;background:radial-gradient(ellipse at top right,#1c2853 0,transparent 60%)}.slide.active{display:block}.count{font-size:14px;letter-spacing:.2em;color:#56e4dc}h1{font-size:clamp(30px,4vw,62px);letter-spacing:-.04em;max-width:1100px;font-weight:600;line-height:1.1;margin:24px 0}.sub{font-size:clamp(18px,1.7vw,26px);color:#99adcc;margin:0 0 5vh;max-width:1100px}.body{display:grid;align-items:center;gap:4vw}.with-image .body{grid-template-columns:.9fr 1.2fr}.body ul{padding-left:24px;margin:0;max-width:1050px}.body li{font-size:clamp(20px,2vw,30px);line-height:1.4;margin:0 0 22px}.with-image li{font-size:clamp(18px,1.6vw,25px)}li::marker{color:#56e4dc}img{width:100%;max-height:47vh;object-fit:contain;background:white;border-radius:8px}.notes{display:none;background:#1a2842;padding:16px;font-size:16px;line-height:1.5;margin-top:28px;color:#bccbe1}.show-notes .notes{display:block}nav{position:fixed;bottom:16px;right:22px;display:flex;gap:8px;z-index:5}button{border:1px solid #405574;background:#14233b;color:#dce8fa;border-radius:6px;padding:10px 15px;cursor:pointer}button:hover{border-color:#56e4dc}@media(max-width:800px){.with-image .body{grid-template-columns:1fr}.slide{height:auto;min-height:100vh;padding-bottom:85px}.with-image img{max-height:34vh}}@media print{@page{size:landscape;margin:0}.slide,.slide.active{display:block;page-break-after:always;height:100vh;overflow:hidden;print-color-adjust:exact}.notes,nav{display:none!important}h1{font-size:34pt}.body li{font-size:20pt}.with-image li{font-size:18pt}}</style></head><body>'''+"".join(sections)+'''<nav aria-label="Presentation controls"><button onclick="go(-1)">← Previous</button><button onclick="document.body.classList.toggle('show-notes')">Notes</button><button onclick="go(1)">Next →</button></nav><script>
    let index=0;const slides=[...document.querySelectorAll('.slide')];function show(){slides.forEach((s,i)=>s.classList.toggle('active',i===index));location.hash='slide-'+(index+1)}function go(d){index=Math.max(0,Math.min(slides.length-1,index+d));show()}const start=Number(location.hash.replace('#slide-',''))-1;if(Number.isInteger(start)&&start>=0&&start<slides.length)index=start;show();addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();go(1)}if(['ArrowLeft','PageUp'].includes(e.key))go(-1);if(e.key.toLowerCase()==='n')document.body.classList.toggle('show-notes');if(e.key.toLowerCase()==='f')document.documentElement.requestFullscreen?.();if(e.key==='Home'){index=0;show()}if(e.key==='End'){index=14;show()}});</script></body></html>'''
    (ROOT/"docs/presentation.html").write_text(html_deck,encoding="utf-8")
    (ROOT/"docs/presentation_outline.md").write_text("\n\n".join(outline),encoding="utf-8")
    (ROOT/"docs/presentation_slides.json").write_text(json.dumps(slides,ensure_ascii=False,indent=2))
    # A companion slide PDF provides a fully local, printable presentation.
    pdf=canvas.Canvas(str(ROOT/"output/pdf/presentation.pdf"),pagesize=(1280,720))
    pdf.setTitle("Quantum Teleportation & Communication - 15-slide Presentation")
    for index,(title,subtitle,bullets,image,notes) in enumerate(slides,1):
        pdf.setFillColor(colors.HexColor("#080e1d"));pdf.rect(0,0,1280,720,fill=1,stroke=0)
        pdf.setFillColor(colors.HexColor("#56e4dc"));pdf.setFont("Helvetica",13)
        pdf.drawString(72,664,f"{index:02d} / 15")
        p=Paragraph(html.escape(title),ParagraphStyle("SlideTitle",fontName="Helvetica-Bold",fontSize=42,leading=46,textColor=colors.HexColor("#e7eef9")))
        _,h=p.wrap(1136,110);p.drawOn(pdf,72,628-h)
        sub=Paragraph(html.escape(subtitle),ParagraphStyle("SlideSub",fontName="Helvetica",fontSize=21,leading=27,textColor=colors.HexColor("#99adcc")))
        _,sh=sub.wrap(1136,70);sub.drawOn(pdf,72,612-h-sh)
        top=580-h-sh
        bullet_width=490 if image else 1080
        font=23 if image else 28
        for point in bullets:
            bp=Paragraph(html.escape(point),ParagraphStyle("Bullet",fontName="Helvetica",fontSize=font,leading=font*1.35,textColor=colors.HexColor("#e7eef9")))
            _,bh=bp.wrap(bullet_width,400)
            pdf.setFillColor(colors.HexColor("#56e4dc"));pdf.circle(78,top-12,3,fill=1,stroke=0)
            bp.drawOn(pdf,96,top-bh);top-=bh+24
        if top<55:
            raise RuntimeError(f"Slide {index} overflows")
        if image:
            pic=Image(str(ROOT/"results/graphs"/image));factor=min(570/pic.imageWidth,365/pic.imageHeight)
            pic.drawWidth=pic.imageWidth*factor;pic.drawHeight=pic.imageHeight*factor
            pic.drawOn(pdf,634,145+(365-pic.drawHeight)/2)
        pdf.showPage()
    pdf.save()


def main():
    summary=json.loads((ROOT/"results/summary.json").read_text())
    source=ROOT/"docs/report_sections.json"
    sections=report_sections(summary)
    source.write_text(json.dumps(sections,ensure_ascii=False,indent=2))
    report=make_report(sections)
    make_presentation(summary)
    print(f"Built {len(sections)} report pages: {report}")
    print("Built 15-slide offline presentation: docs/presentation.html")


if __name__ == "__main__":
    main()
