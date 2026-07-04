import streamlit as st
from data.demo_data import (
    generate_ei, generate_actions, generate_nearmiss,
    generate_planning, compute_fatigue_scores, generate_rca, POLES
)
from modules import upras, nearmiss, fatigue, predictor, rca

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Quality Suite — UPRAS",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0A0A0F;
    color: #F0F0F5;
}
.stApp { background-color: #0A0A0F; }
section[data-testid="stSidebar"] { background-color: #14141C; border-right: 1px solid #2A2A3E; }
.stTabs [data-baseweb="tab-list"] { background-color: #14141C; border-radius: 8px; padding: 4px; }
.stTabs [data-baseweb="tab"] { color: #6B7280; border-radius: 6px; }
.stTabs [aria-selected="true"] { background-color: #1E1E2E; color: #F0F0F5; }
.stDataFrame { background-color: #14141C; }
div[data-testid="stMetricValue"] { color: #00C896; font-size: 1.8rem; font-weight: 700; }
.stButton button { background-color: #00C896; color: #0A0A0F; border: none;
                   border-radius: 8px; font-weight: 600; }
.stButton button:hover { background-color: #00A87E; }
.stSelectbox label, .stMultiSelect label, .stSlider label { color: #6B7280; }
</style>
""", unsafe_allow_html=True)

# ── Load data (cached) ────────────────────────────────────────────────────────
@st.cache_data
def load_all():
    ei_df      = generate_ei()
    actions_df = generate_actions(ei_df)
    nm_df      = generate_nearmiss()
    planning   = generate_planning()
    fat_df     = compute_fatigue_scores(planning)
    rca_df     = generate_rca(ei_df)
    return ei_df, actions_df, nm_df, fat_df, rca_df

ei_df, actions_df, nm_df, fat_df, rca_df = load_all()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:20px 0 8px;'>
      <div style='font-size:2rem;'>🏥</div>
      <div style='color:#00C896;font-size:1.2rem;font-weight:700;'>Quality Suite</div>
      <div style='color:#6B7280;font-size:0.75rem;'>UPRAS — Aviation-Grade Safety</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#2A2A3E;'>", unsafe_allow_html=True)

    module = st.radio(
        "Module",
        options=[
            "📋 Tableau de bord UPRAS",
            "🔔 Near-Miss & Checklist",
            "😴 Staff Fatigue Monitor",
            "🎯 Risk Predictor",
            "🔍 RCA Assistant",
        ],
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color:#2A2A3E;'>", unsafe_allow_html=True)

    st.markdown("<p style='color:#6B7280;font-size:0.75rem;text-transform:uppercase;letter-spacing:1px;'>Filtres</p>",
                unsafe_allow_html=True)

    pole_filtre = st.multiselect("Pôles", POLES, default=POLES)
    if not pole_filtre:
        pole_filtre = POLES

    mois_uniques = sorted(ei_df["mois"].unique().tolist())
    mois_range = st.select_slider(
        "Période",
        options=mois_uniques,
        value=(mois_uniques[0], mois_uniques[-1])
    )

    st.markdown("<hr style='border-color:#2A2A3E;'>", unsafe_allow_html=True)

    st.markdown("""
    <div style='color:#6B7280;font-size:0.7rem;line-height:1.8;'>
      <div style='margin-bottom:4px;'>Données simulées 2025</div>
      <div>Construite par <strong style='color:#00C896;'>Gisèle Metouck</strong></div>
      <div>AI PM — CHU Rouen (2025)</div>
    </div>
    """, unsafe_allow_html=True)

# ── Routing ───────────────────────────────────────────────────────────────────
if module == "📋 Tableau de bord UPRAS":
    upras.render(ei_df, actions_df, pole_filtre, mois_range)

elif module == "🔔 Near-Miss & Checklist":
    nearmiss.render(nm_df, ei_df, pole_filtre, mois_range)

elif module == "😴 Staff Fatigue Monitor":
    fatigue.render(fat_df, ei_df, pole_filtre, mois_range)

elif module == "🎯 Risk Predictor":
    predictor.render(ei_df, fat_df, nm_df, pole_filtre, mois_range)

elif module == "🔍 RCA Assistant":
    rca.render(rca_df, ei_df, pole_filtre, mois_range)
