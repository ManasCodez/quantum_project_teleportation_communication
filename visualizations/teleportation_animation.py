"""Conceptual protocol diagram driven by actual saved simulation stages."""
import streamlit as st
import streamlit.components.v1 as components
import time
from core.teleportation import STAGES, stage_bob
from core.metrics import fidelity


def communication_scene(result, stage, speed=1):
    measured = stage >= 4
    m0, m1 = result.outcome
    bit_text = f"{m0} {m1}" if stage >= 5 else "two classical bits"
    bob = "Verified" if stage >= 7 else "Corrected" if stage >= 6 else "Awaiting feed-forward"
    caption = STAGES[stage]
    markup = f'''<!doctype html><html><head><style>
    *{{box-sizing:border-box}}body{{margin:0;font-family:Arial,sans-serif;color:#e6edf7;background:#0d1629}}
    .lab{{border:1px solid #263653;border-radius:18px;padding:26px;position:relative;height:265px;overflow:hidden}}
    .row{{display:flex;align-items:center;justify-content:space-between;gap:16px}}
    .station{{width:25%;padding:18px;border-radius:12px;background:#15233c;border:1px solid #35466d}}
    h2{{font-size:19px;margin:0 0 9px}}p{{font-size:12px;color:#a8b7d1;line-height:1.5}}
    .orb{{display:inline-grid;place-items:center;width:37px;height:37px;border-radius:50%;background:#143e52;border:1px solid #56e4dc;color:#56e4dc;box-shadow:0 0 24px #56e4dc30;margin:7px}}
    .pair{{flex:1;text-align:center;color:#ac92ff;font-size:12px}}
    .link{{height:2px;background:linear-gradient(90deg,#56e4dc,#a58aff);position:relative;margin:20px 0}}
    .pulse{{position:absolute;top:-4px;width:10px;height:10px;background:#a58aff;border-radius:50%;animation:travel {max(.3, 2/speed):.2f}s linear infinite;animation-play-state:{'running' if stage in (2,3) else 'paused'};opacity:{1 if stage>=2 else .15}}}
    .classical{{border-top:2px dashed #ffb568;margin:18px 0 8px;padding-top:10px;color:#ffb568;opacity:{1 if stage>=5 else .35}}}
    .footer{{font-size:12px;color:#8194b4;position:absolute;bottom:17px;left:26px}}
    @keyframes travel{{from{{left:0}}to{{left:98%}}}}
    </style></head><body><div class="lab"><div class="row">
    <div class="station"><h2>ALICE</h2><span class="orb">q0</span><span class="orb">q1</span><p>{'Bell outcome: '+str(m0)+' '+str(m1) if measured else 'Polarization input + entangled resource'}</p></div>
    <div class="pair">SHARED ENTANGLEMENT<div class="link"><span class="pulse"></span></div>
    <div class="classical">{bit_text} &rarr;</div><span style="color:#8b9dbb">{caption}</span></div>
    <div class="station"><h2>BOB</h2><span class="orb" style="border-color:#ac92ff;color:#ac92ff">q2</span><p>{bob}</p></div>
    </div><div class="footer">Conceptual information flow. No moving matter or faster-than-light message.</div></div></body></html>'''
    if hasattr(st, 'iframe'):
        st.iframe(markup, height=280)
    else:
        components.html(markup, height=280)


def animation_controls():
    st.session_state.setdefault("animation_playing", False)
    st.session_state.setdefault("animation_speed", 1.)
    columns = st.columns(5)
    if columns[0].button("▶ Play", width="stretch"):
        st.session_state.animation_playing = True
        st.session_state.animation_last_tick = time.monotonic()
        if st.session_state.stage == 7:
            st.session_state.stage = 0
    if columns[1].button("Ⅱ Pause", width="stretch"):
        st.session_state.animation_playing = False
    if columns[2].button("← Previous", width="stretch"):
        st.session_state.stage = max(0, st.session_state.stage-1)
        st.session_state.animation_playing = False
    if columns[3].button("Next →", width="stretch"):
        st.session_state.stage = min(7, st.session_state.stage+1)
        st.session_state.animation_playing = False
    if columns[4].button("↺ Restart", width="stretch"):
        st.session_state.stage = 0
        st.session_state.animation_playing = False
    st.slider("Animation speed", .5, 3., key="animation_speed", step=.5)


def animated_result(result):
    # Fragment ticks allow other controls and pause to remain responsive.
    interval = 1.5/st.session_state.animation_speed if st.session_state.animation_playing else None

    @st.fragment(run_every=interval)
    def frame():
        if st.session_state.animation_playing:
            now = time.monotonic()
            last = st.session_state.get("animation_last_tick", now)
            if now-last >= 1.5/st.session_state.animation_speed:
                st.session_state.animation_last_tick = now
                if st.session_state.stage < 7:
                    st.session_state.stage += 1
                else:
                    st.session_state.animation_playing = False
                st.rerun(scope="app")
        stage = st.session_state.stage
        communication_scene(result, stage, st.session_state.animation_speed)
        st.progress(stage/7, text=f"{stage}/7 · {STAGES[stage]}")
        if stage >= 4:
            branch = stage_bob(result, stage)
            st.caption(f"Selected measured branch m0 m1 = {result.outcome[0]} {result.outcome[1]} · Bob's current branch fidelity: {fidelity(result.state, branch):.5f}")
    frame()
