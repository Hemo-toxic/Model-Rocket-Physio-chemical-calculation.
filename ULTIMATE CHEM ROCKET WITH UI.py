# prototype7_ui_conference_final.py
import streamlit as st
import numpy as np
from scipy.integrate import trapezoid
from scipy.optimize import minimize

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Mission Control – Rocket Simulator", layout="wide")

# ---------------- STYLING ----------------
st.markdown("""
<style>
/* FULL BLACK BACKGROUND */
body, [data-testid="stAppViewContainer"] {background-color: #000000; color: #00ffff; font-family: 'Roboto Mono', monospace;}

/* SIDEBAR DARK */
[data-testid="stSidebar"] {background-color:#000000 !important; color:#00ffff !important; border-right:1px solid #111 !important;}

/* Sidebar headers & labels */
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] label {
    color:#00ffff !important; font-weight:bold;
}

/* Sidebar inputs */
.stTextInput>div>input, .stTextArea>div>textarea, .stNumberInput>div>input {
    background-color:#111 !important;
    color:#00ffcc !important;
    border:1px solid #333 !important;
}

/* Placeholder text */
.stTextInput>div>input::placeholder, .stTextArea>div>textarea::placeholder, .stNumberInput>div>input::placeholder {
    color:#555 !important;
}

/* Metric cards */
.metric-card {
    padding: 24px; 
    border-radius: 16px; 
    background:#111; 
    border:2px solid #00ffcc; 
    text-align:center; 
    margin-bottom:20px;
    box-shadow: 0 0 20px #00ffcc33;
    transition: transform 0.2s, box-shadow 0.3s;
}
.metric-card:hover {
    transform: scale(1.05);
    box-shadow: 0 0 35px #00ffcc55;
}
.metric-value {
    font-size:36px; 
    color:#00ffff; 
    font-weight:bold;
}
.metric-label {
    font-size:14px; 
    color:#888888;
}

/* Section headers */
.section-header {
    color:#00ffff; 
    border-bottom:1px solid #111; 
    padding-bottom:6px; 
    margin-top:30px; 
    margin-bottom:12px; 
    font-weight:bold;
}

/* Footer small text */
.footer-text {
    text-align:center; 
    font-size:12px; 
    color:#555;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("<h1 style='text-align:center;'>🚀 MISSION CONTROL: ROCKET SIMULATOR</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#888;'>High-fidelity telemetry and fuel diagnostics</p>", unsafe_allow_html=True)

# ---------------- SIDEBAR INPUT ----------------
st.sidebar.markdown("### ⚙️ Input Console")
thrusts_input = st.sidebar.text_area("Thrust readings (N)", "0.15, 0.20, 0.27, 0.30, 0.32, 0.38")
thrusts = [float(x.strip()) for x in thrusts_input.split(",")]
bt = st.sidebar.number_input("Burn time (s)", min_value=0.001, value=0.624)

# ---------------- ORIGINAL CALCULATION CODE ----------------
'''prototype 7'''
gunpowder_mass = 9e-3
g0 = 9.80665

# Basic checks
if bt <= 0: raise ValueError("Burn time must be > 0") #bt=0.624s
if len(thrusts) < 2: raise ValueError("Need at least two thrust samples")

# Performance
time = np.linspace(0.0, bt, len(thrusts))
I = trapezoid(thrusts, time)
T_avg = I / bt
MFR = gunpowder_mass / bt
Ve = T_avg / MFR
Isp = Ve / g0

# Stoichiometry
m_total = gunpowder_mass
m_gas_exp = I / Ve
M_KNO3 = 0.1011; M_S = 0.0321; M_C = 0.0120
stoich = {'KNO3':10.0,'S':3.0,'C':8.0}
G_moles_per_set = 10.0; M_gas_avg = 0.03

def gas_mass_estimate(x):
    f_K,f_S,f_C=x
    m_K=f_K*m_total; m_S=f_S*m_total; m_C=f_C*m_total
    n_K=m_K/M_KNO3; n_S=m_S/M_S; n_C=m_C/M_C
    sets_by_K=n_K/stoich['KNO3']; sets_by_S=n_S/stoich['S']; sets_by_C=n_C/stoich['C']
    n_sets=min(sets_by_K, sets_by_S, sets_by_C)
    return max(n_sets,0.0)*G_moles_per_set*M_gas_avg

def objective(x):
    if np.any(x<0) or abs(np.sum(x)-1.0)>1e-6: return 1e6
    return (gas_mass_estimate(x)-m_gas_exp)**2

x0=np.array([0.75,0.10,0.15])
bounds=[(0.0,1.0)]*3
cons=({'type':'eq','fun':lambda x: np.sum(x)-1.0})

try:
    result=minimize(objective,x0,method='SLSQP',bounds=bounds,constraints=cons,options={'ftol':1e-12})
    success=result.success
except:
    success=False; result=None

if not success:
    best_val=1e9; best_x=None
    step=0.01
    fracs=np.arange(0.0,1.0+1e-9,step)
    for fK in fracs:
        for fS in fracs:
            fC=1.0-fK-fS
            if fC<0 or fC>1: continue
            x=np.array([fK,fS,fC])
            val=objective(x)
            if val<best_val: best_val=val; best_x=x.copy()
    result=type('R',(),{'x':best_x,'success':True}) if best_x is not None else None

if result is not None and result.success:
    x_opt=result.x

# ---------------- DISPLAY METRICS ----------------
st.markdown("<div class='section-header'>🛰️ Engine Telemetry</div>", unsafe_allow_html=True)
col1,col2,col3,col4=st.columns(4)
col1.markdown(f"<div class='metric-card'><div class='metric-value'>{max(thrusts):.2f}</div><div class='metric-label'>Peak Thrust (N)</div></div>",unsafe_allow_html=True)
col2.markdown(f"<div class='metric-card'><div class='metric-value'>{I:.4f}</div><div class='metric-label'>Impulse (Ns)</div></div>",unsafe_allow_html=True)
col3.markdown(f"<div class='metric-card'><div class='metric-value'>{Ve:.3f}</div><div class='metric-label'>Exhaust Velocity Ve (m/s)</div></div>",unsafe_allow_html=True)
col4.markdown(f"<div class='metric-card'><div class='metric-value'>{Isp:.2f}</div><div class='metric-label'>Specific Impulse Isp (s)</div></div>",unsafe_allow_html=True)

st.markdown("<div class='section-header'>🧪 Fuel Stoichiometry</div>", unsafe_allow_html=True)
if 'x_opt' in locals():
    colA,colB,colC=st.columns(3)
    colA.markdown(f"<div class='metric-card'><div class='metric-value'>{x_opt[0]*100:.2f}%</div><div class='metric-label'>KNO₃</div></div>",unsafe_allow_html=True)
    colB.markdown(f"<div class='metric-card'><div class='metric-value'>{x_opt[1]*100:.2f}%</div><div class='metric-label'>Sulfur</div></div>",unsafe_allow_html=True)
    colC.markdown(f"<div class='metric-card'><div class='metric-value'>{x_opt[2]*100:.2f}%</div><div class='metric-label'>Carbon</div></div>",unsafe_allow_html=True)

st.markdown("<div class='footer-text'>All telemetry & fuel diagnostics – Mission Control Lab Grade UI</div>", unsafe_allow_html=True)
