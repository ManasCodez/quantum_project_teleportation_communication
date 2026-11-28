"""Launch with: streamlit run app.py"""
import streamlit as st
from ui import global_controls

st.set_page_config(page_title="Quantum Teleportation Lab", page_icon=":material/science:", layout="wide", initial_sidebar_state="expanded")
st.markdown('''<style>
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important;letter-spacing:-.035em}
h1{font-size:2.7rem!important;font-weight:600!important;padding-top:.1rem!important}
.stMainBlockContainer{padding-top:2.2rem;max-width:1450px}
.eyebrow{color:#56e4dc;font-size:.72rem;letter-spacing:.19em;font-weight:700;margin-bottom:.6rem}
.subtitle{color:#92a4c3;font-size:1.02rem;margin-bottom:1.8rem;max-width:850px;line-height:1.65}
.status-dot{color:#56e4dc}.card{padding:24px;border:1px solid #283753;background:linear-gradient(135deg,#14213a,#0f192c);border-radius:15px;height:190px;margin:9px 0}
.card .number{color:#56e4dc;font-size:.72rem;letter-spacing:.12em}.card h3{font-size:1.2rem;margin:15px 0 8px}.card p{font-size:.86rem;color:#94a7c6;line-height:1.6}
[data-testid="stMetric"]{border:1px solid #283753;background:#111c31;padding:19px;border-radius:13px}
[data-testid="stMetricLabel"]{color:#92a4c3} [data-testid="stMetricValue"]{font-family:'Space Grotesk',sans-serif;color:#e6edf7}
[data-testid="stSidebar"]{border-right:1px solid #22314b}
div.stButton>button{border-radius:9px;border-color:#334461}div.stButton>button[kind="primary"]{background:#56e4dc;color:#081523;border:0;font-weight:700}
[data-testid="stExpander"]{border:1px solid #283753;border-radius:12px}
</style>''', unsafe_allow_html=True)
global_controls()
pages = {
    "EXPLORE": [st.Page("pages/home.py", title="Research overview", icon=":material/science:", default=True),
                st.Page("pages/teleportation_lab.py", title="Teleportation simulator", icon=":material/hub:"),
                st.Page("pages/bloch_visualizer.py", title="3D Bloch sphere", icon=":material/language:")],
    "EXPERIMENT": [st.Page("pages/noise_lab.py", title="Quantum noise laboratory", icon=":material/waves:"),
                   st.Page("pages/mitigation_lab.py", title="Error mitigation laboratory", icon=":material/tune:"),
                   st.Page("pages/analysis.py", title="Comparative analysis", icon=":material/monitoring:")],
    "REFERENCE": [st.Page("pages/theory.py", title="Theory & documentation", icon=":material/menu_book:")],
}
st.navigation(pages).run()
