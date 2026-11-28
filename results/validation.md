# Executed validation

Date: 26 November 2026 (Asia/Kolkata).
Host: Darwin 27.0.0, arm64, Python 3.11.16.
Qiskit 2.2.3; Aer 0.18.4; Streamlit 1.67.0.

## Results

```
........................................................................ [ 84%]
.............                                                            [100%]
85 passed in 27.57s
```

`python -m pip check` reported no broken requirements. All Python files compiled successfully.

Tests cover measured ideal circuits, arbitrary complex inputs, all four Bell corrections, entanglement, normalization, CPTP channels at boundaries, density validity, dynamic/exact agreement for all channel placements, analytical predictions, measured X/Y/Z observables, calibration inversion and uncertainty, measured extrapolation, unchanged physical output under mitigation, Bloch coordinates and mixed-state lengths, gate unitarity, plotted data, repeated noise trials, and all seven pages and major controls.

The UI fixture uses modern navigation explicitly because Streamlit 1.67 AppTest resets its legacy pages-directory detection per test rerun. The application itself uses supported st.navigation/st.Page.

## Execution and artifact checks

- The local Streamlit server started on 127.0.0.1:8517; HTTP health returned 200.
- All reference experiments were regenerated under the pinned Qiskit 2.2.3 environment. CSVs, manifest, summary, and graphs are included.
- Report: 34 pages, approximately 7700 words. Every page rendered with native CoreGraphics; full montage and representative detailed pages visually inspected. No detected overflow or clipping.
- Presentation: 15-slide PDF and 15-slide offline HTML deck. All PDF slides rendered and visually inspected. HTML interaction was not reviewed in a live browser because the browser access host was unavailable.
- The PDFs' page counts and source section/slide counts were checked programmatically.

## Dependency regression found and resolved

Qiskit 2.6.2 in this macOS environment crashed when first imported on a worker thread. Qiskit 2.2.3 resolved a fresh-process threaded-import reproduction and the UI tests. requirements.txt pins that compatible release; a regression test checks worker-thread startup. The circuit still uses current if_test control flow rather than removed c_if APIs.

## Limits

Windows instructions and a launcher are supplied, but Windows execution was not available. No physical hardware, optical apparatus, or full-browser screenshot validation was performed. Application screenshots have not been fabricated. Document previews are build artifacts under tmp/ and are not part of the source distribution.
