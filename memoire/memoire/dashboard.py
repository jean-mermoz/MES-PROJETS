import streamlit as st
import pandas as pd
import pickle
from collections import Counter
import plotly.graph_objects as go

# ══════════════════════════════════════════════════════════════════════════════
# CONFIG
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="SentimentCI · Analyse des Avis Clients",
    page_icon="🇨🇮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
# PALETTE CÔTE D'IVOIRE
# Orange #F77F00 | Blanc #FFFFFF | Vert #009A44
# ══════════════════════════════════════════════════════════════════════════════
CI_ORANGE  = "#F77F00"
CI_GREEN   = "#009A44"
CI_WHITE   = "#FFFFFF"
CI_DARK    = "#1C1107"      # Fond sidebar (très sombre chaud)
CI_ORANGE2 = "#FF9A2E"      # Orange clair
CI_GREEN2  = "#00C958"      # Vert clair
CI_BG      = "#FFF8F0"      # Fond principal (blanc ivoire)
CI_CARD    = "#FFFFFF"
CI_BORDER  = "#FFE4C4"
CI_TEXT    = "#1C1107"
CI_MUTED   = "#8C7B6B"

st.markdown(f"""
<style>
/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&display=swap');

html, body, [class*="css"], * {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}}

/* ── Masquer UI Streamlit ── */
#MainMenu, footer, header {{ visibility: hidden; }}
[data-testid="stDecoration"] {{ display: none; }}

/* ── Fond principal ── */
.stApp {{
    background: {CI_BG};
}}
.main .block-container {{
    padding: 0 2.5rem 3rem 2.5rem;
    max-width: 1500px;
}}

/* ══════════════════════ SIDEBAR ══════════════════════ */
[data-testid="stSidebar"] {{
    background: {CI_DARK} !important;
    border-right: none !important;
    box-shadow: 4px 0 24px rgba(0,0,0,0.3);
}}
[data-testid="stSidebar"] > div {{
    background: transparent !important;
}}
/* Bande tricolore en haut de la sidebar */
[data-testid="stSidebar"]::before {{
    content: '';
    display: block;
    height: 5px;
    background: linear-gradient(90deg, {CI_ORANGE} 33.3%, {CI_WHITE} 33.3% 66.6%, {CI_GREEN} 66.6%);
    position: sticky;
    top: 0;
    z-index: 999;
}}
[data-testid="stSidebar"] * {{ color: #F5EDE0 !important; }}
[data-testid="stSidebar"] hr {{
    border-color: rgba(247,127,0,0.25) !important;
    margin: 12px 0 !important;
}}
/* Boutons radio navigation */
[data-testid="stSidebar"] .stRadio [role="radiogroup"] {{
    gap: 4px !important;
    display: flex !important;
    flex-direction: column !important;
}}
[data-testid="stSidebar"] .stRadio label {{
    padding: 12px 18px !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
    border: 1px solid transparent !important;
    display: flex !important;
    align-items: center !important;
    gap: 10px !important;
}}
[data-testid="stSidebar"] .stRadio label:hover {{
    background: rgba(247,127,0,0.15) !important;
    border-color: rgba(247,127,0,0.3) !important;
    color: {CI_ORANGE2} !important;
}}
[data-testid="stSidebar"] .stRadio label[data-checked="true"] {{
    background: linear-gradient(135deg, rgba(247,127,0,0.25), rgba(0,154,68,0.15)) !important;
    border-color: {CI_ORANGE} !important;
    color: {CI_ORANGE2} !important;
}}

/* ══════════════════════ PAGE HEADER ══════════════════════ */
.ci-header {{
    background: linear-gradient(135deg, {CI_ORANGE} 0%, #FF9A2E 40%, {CI_GREEN} 100%);
    padding: 36px 44px;
    border-radius: 24px;
    margin: 24px 0 32px 0;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 48px rgba(247,127,0,0.30);
}}
.ci-header::before {{
    content: '';
    position: absolute; top: -60px; right: -60px;
    width: 220px; height: 220px;
    background: rgba(255,255,255,0.10);
    border-radius: 50%;
}}
.ci-header::after {{
    content: '';
    position: absolute; bottom: -80px; right: 80px;
    width: 160px; height: 160px;
    background: rgba(0,0,0,0.06);
    border-radius: 50%;
}}
.ci-header h1 {{
    color: #fff !important;
    font-size: 2.1rem !important;
    font-weight: 900 !important;
    margin: 0 0 8px 0 !important;
    text-shadow: 0 2px 12px rgba(0,0,0,0.15);
    letter-spacing: -0.5px;
}}
.ci-header p {{
    color: rgba(255,255,255,0.88) !important;
    font-size: 1rem !important;
    margin: 0 !important;
    font-weight: 500;
}}
.ci-header .badge {{
    display: inline-block;
    background: rgba(255,255,255,0.22);
    border: 1px solid rgba(255,255,255,0.4);
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 0.75rem;
    font-weight: 700;
    color: #fff;
    margin-bottom: 12px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    backdrop-filter: blur(8px);
}}

/* ══════════════════════ KPI CARDS ══════════════════════ */
.kpi-card {{
    background: {CI_CARD};
    border-radius: 20px;
    padding: 26px 24px 22px 24px;
    box-shadow: 0 2px 8px rgba(28,17,7,0.07), 0 8px 32px rgba(28,17,7,0.05);
    border: 1.5px solid {CI_BORDER};
    position: relative;
    overflow: hidden;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
    height: 100%;
}}
.kpi-card::before {{
    content: '';
    position: absolute; top:0; left:0; right:0;
    height: 4px;
}}
.kpi-card.orange::before {{ background: linear-gradient(90deg,{CI_ORANGE},{CI_ORANGE2}); }}
.kpi-card.green::before  {{ background: linear-gradient(90deg,{CI_GREEN},{CI_GREEN2}); }}
.kpi-card.red::before    {{ background: linear-gradient(90deg,#E53E3E,#FC8181); }}
.kpi-card.amber::before  {{ background: linear-gradient(90deg,#D97706,#FBBF24); }}
.kpi-card:hover {{
    transform: translateY(-4px);
    box-shadow: 0 8px 32px rgba(247,127,0,0.14), 0 2px 8px rgba(0,0,0,0.06);
}}
.kpi-icon-wrap {{
    width: 52px; height: 52px;
    border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.5rem;
    margin-bottom: 16px;
}}
.kpi-value {{
    font-size: 2.5rem;
    font-weight: 900;
    line-height: 1;
    margin-bottom: 5px;
    letter-spacing: -1px;
    color: {CI_TEXT} !important;
}}
.kpi-label {{
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: {CI_MUTED};
}}
.kpi-sub {{
    font-size: 0.8rem;
    color: {CI_MUTED};
    margin-top: 6px;
    font-weight: 500;
}}

/* ══════════════════════ SECTION TITLE ══════════════════════ */
.section-title {{
    font-size: 1rem;
    font-weight: 800;
    color: {CI_TEXT};
    margin: 32px 0 16px 0;
    display: flex;
    align-items: center;
    gap: 10px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}}
.section-title .dot {{
    width: 10px; height: 10px;
    background: linear-gradient(135deg,{CI_ORANGE},{CI_GREEN});
    border-radius: 50%;
    flex-shrink: 0;
}}
.section-title::after {{
    content: '';
    flex: 1;
    height: 1.5px;
    background: linear-gradient(90deg,{CI_BORDER},transparent);
    margin-left: 8px;
}}

/* ══════════════════════ CHART CARD ══════════════════════ */
.chart-card {{
    background: {CI_CARD};
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(28,17,7,0.06), 0 8px 32px rgba(28,17,7,0.04);
    border: 1.5px solid {CI_BORDER};
    height: 100%;
}}
.chart-card h4 {{
    font-size: 0.9rem !important;
    font-weight: 800 !important;
    color: {CI_TEXT} !important;
    margin: 0 0 4px 0 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}}
.chart-card p {{
    font-size: 0.78rem !important;
    color: {CI_MUTED} !important;
    margin: 0 0 16px 0 !important;
}}

/* ══════════════════════ TEXTAREA ══════════════════════ */
.stTextArea textarea {{
    border-radius: 14px !important;
    border: 2px solid {CI_BORDER} !important;
    background: #FFFDF9 !important;
    font-size: 0.97rem !important;
    padding: 16px !important;
    color: {CI_TEXT} !important;
    transition: all 0.2s !important;
    box-shadow: 0 2px 8px rgba(247,127,0,0.05) !important;
}}
.stTextArea textarea:focus {{
    border-color: {CI_ORANGE} !important;
    box-shadow: 0 0 0 4px rgba(247,127,0,0.12) !important;
}}

/* ══════════════════════ BUTTONS ══════════════════════ */
.stButton > button {{
    border-radius: 14px !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    padding: 13px 28px !important;
    border: none !important;
    letter-spacing: 0.02em !important;
    transition: all 0.2s ease !important;
}}
.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, {CI_ORANGE} 0%, #FF9A2E 100%) !important;
    color: white !important;
    box-shadow: 0 4px 18px rgba(247,127,0,0.45) !important;
}}
.stButton > button[kind="primary"]:hover {{
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(247,127,0,0.55) !important;
}}
.stButton > button[kind="primary"]:active {{
    transform: translateY(0px) !important;
}}

/* ══════════════════════ DOWNLOAD BUTTON ══════════════════════ */
.stDownloadButton > button {{
    border-radius: 14px !important;
    font-weight: 700 !important;
    background: linear-gradient(135deg, {CI_GREEN} 0%, {CI_GREEN2} 100%) !important;
    color: white !important;
    border: none !important;
    padding: 13px 28px !important;
    box-shadow: 0 4px 18px rgba(0,154,68,0.35) !important;
    transition: all 0.2s ease !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.02em !important;
}}
.stDownloadButton > button:hover {{
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(0,154,68,0.45) !important;
}}

/* ══════════════════════ FILE UPLOADER ══════════════════════ */
[data-testid="stFileUploader"] {{
    background: #FFFDF9 !important;
    border: 2px dashed #FFD4A3 !important;
    border-radius: 18px !important;
    transition: border-color 0.2s !important;
}}
[data-testid="stFileUploader"]:hover {{
    border-color: {CI_ORANGE} !important;
}}
[data-testid="stFileUploaderDropzone"] {{
    background: transparent !important;
}}

/* ══════════════════════ SELECTBOX ══════════════════════ */
[data-testid="stSelectbox"] > div > div {{
    border-radius: 14px !important;
    border: 2px solid {CI_BORDER} !important;
    background: #FFFDF9 !important;
    transition: border-color 0.2s !important;
}}
[data-testid="stSelectbox"] > div > div:focus-within {{
    border-color: {CI_ORANGE} !important;
}}

/* ══════════════════════ DATAFRAME ══════════════════════ */
[data-testid="stDataFrame"] {{
    border-radius: 16px !important;
    overflow: hidden !important;
    border: 1.5px solid {CI_BORDER} !important;
    box-shadow: 0 2px 12px rgba(28,17,7,0.06) !important;
}}

/* ══════════════════════ PROGRESS ══════════════════════ */
[data-testid="stProgress"] > div > div > div > div {{
    background: linear-gradient(90deg, {CI_ORANGE}, {CI_GREEN}) !important;
    border-radius: 999px !important;
}}
[data-testid="stProgress"] > div > div > div {{
    background: #FFE4C4 !important;
    border-radius: 999px !important;
}}

/* ══════════════════════ SPINNER ══════════════════════ */
[data-testid="stSpinner"] {{ color: {CI_ORANGE} !important; }}

/* ══════════════════════ ALERTS ══════════════════════ */
.stAlert {{ border-radius: 14px !important; border: none !important; }}

/* ══════════════════════ RESULT CARD ══════════════════════ */
.result-card {{
    background: {CI_CARD};
    border-radius: 20px;
    padding: 30px 32px;
    box-shadow: 0 4px 24px rgba(28,17,7,0.08);
    border: 1.5px solid {CI_BORDER};
}}

/* ══════════════════════ RECO BOX ══════════════════════ */
.reco-box {{
    border-radius: 18px;
    padding: 26px 30px;
    display: flex; gap: 20px; align-items: flex-start;
    box-shadow: 0 2px 16px rgba(0,0,0,0.06);
    border: 1.5px solid transparent;
}}
.reco-icon {{ font-size: 2.5rem; flex-shrink: 0; }}
.reco-content h3 {{ margin: 0 0 12px 0; font-size: 1rem; font-weight: 800; }}
.reco-content ul {{ margin: 0; padding-left: 18px; }}
.reco-content li {{ margin-bottom: 7px; font-size: 0.9rem; line-height: 1.5; color: {CI_TEXT}; }}

/* ══════════════════════ FLAG STRIP ══════════════════════ */
.flag-strip {{
    height: 6px;
    border-radius: 999px;
    background: linear-gradient(90deg, {CI_ORANGE} 33.3%, {CI_WHITE} 33.3% 66.6%, {CI_GREEN} 66.6%);
    margin-bottom: 6px;
    box-shadow: 0 2px 8px rgba(247,127,0,0.2);
}}

/* ══════════════════════ SATISFACTION METER ══════════════════════ */
.sat-wrapper {{
    background: {CI_CARD};
    border-radius: 20px;
    padding: 28px;
    border: 1.5px solid {CI_BORDER};
    box-shadow: 0 4px 24px rgba(28,17,7,0.07);
    text-align: center;
}}

/* ══════════════════════ STAT BAR ══════════════════════ */
.stat-bar-row {{
    margin-bottom: 14px;
}}
.stat-bar-header {{
    display: flex; justify-content: space-between;
    margin-bottom: 6px;
    font-size: 0.85rem; font-weight: 700; color: {CI_TEXT};
}}
.stat-bar-bg {{
    background: #F3E8D4; border-radius: 999px; height: 9px;
}}
.stat-bar-fill {{
    height: 9px; border-radius: 999px; transition: width 0.8s ease;
}}

/* ══════════════════════ EMPTY STATE ══════════════════════ */
.empty-state {{
    background: {CI_CARD};
    border: 2px dashed #FFD4A3;
    border-radius: 24px;
    padding: 70px 40px;
    text-align: center;
}}

/* ══════════════════════ TEXTE PRINCIPAL ══════════════════════ */
/* Forcer le noir sur le fond clair de la zone principale */
.main .block-container {{ color: {CI_TEXT} !important; }}
.stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown div,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {{
    color: {CI_TEXT} !important;
}}
/* Selectbox, file uploader, success/info textes */
[data-testid="stSelectbox"] label,
[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] span,
.stSuccess, .stInfo, .stWarning, .stError {{ color: {CI_TEXT} !important; }}
/* Rétablir blanc sur header et sidebar */
.ci-header *, .ci-header h1, .ci-header p, .ci-header .badge {{ color: #ffffff !important; }}
[data-testid="stSidebar"] * {{ color: #F5EDE0 !important; }}
.stButton > button[kind="primary"], .stButton > button[kind="primary"] * {{ color: white !important; }}
.stDownloadButton > button, .stDownloadButton > button * {{ color: white !important; }}

/* ══════════════════════ SCROLLBAR ══════════════════════ */
::-webkit-scrollbar {{ width: 6px; }}
::-webkit-scrollbar-track {{ background: {CI_BG}; }}
::-webkit-scrollbar-thumb {{
    background: linear-gradient({CI_ORANGE}, {CI_GREEN});
    border-radius: 999px;
}}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MODÈLE
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_resource
def charger_modele():
    try:
        with open("modele_sentiment.pkl", "rb") as f:
            modele = pickle.load(f)
        with open("vectorizer.pkl", "rb") as f:
            vectorizer = pickle.load(f)
        return modele, vectorizer
    except FileNotFoundError:
        return None, None

modele, vectorizer = charger_modele()

for key in ("resultats_csv", "stats", "colonne_avis"):
    if key not in st.session_state:
        st.session_state[key] = None


# ══════════════════════════════════════════════════════════════════════════════
# UTILITAIRES
# ══════════════════════════════════════════════════════════════════════════════
MOTS_VIDES = {
    "le","la","les","de","du","des","un","une","et","en","à","au","aux",
    "ce","se","sa","son","ses","mon","ma","mes","je","tu","il","elle",
    "nous","vous","ils","elles","on","que","qui","ne","pas","plus","par",
    "sur","pour","dans","avec","est","sont","était","ont","avoir","être",
    "the","is","it","in","of","and","a","to","that","was","very","i",
    "my","me","but","not","as","be","so","its","this",
}

def normaliser_label(label):
    s = str(label).lower().strip()
    if s in ("positif","positive","pos","1","2"):           return "Positif"
    if s in ("negatif","négatif","negative","neg","-1","0"): return "Négatif"
    return "Neutre"

def analyser_avis(texte):
    if not modele or not vectorizer: return None, None
    vec  = vectorizer.transform([texte])
    pred = modele.predict(vec)[0]
    conf = max(modele.predict_proba(vec)[0]) * 100 if hasattr(modele, "predict_proba") else None
    return pred, conf

def mots_frequents(textes, n=10):
    mots = []
    for t in textes:
        if pd.isna(t): continue
        for w in str(t).lower().split():
            w2 = w.strip(".,!?;:\"'()[]")
            if w2 not in MOTS_VIDES and len(w2) > 2:
                mots.append(w2)
    return Counter(mots).most_common(n)

def kpi(accent_class, icon_bg, icon, value, label, sub=""):
    return f"""
    <div class="kpi-card {accent_class}">
        <div class="kpi-icon-wrap" style="background:{icon_bg};">
            <span>{icon}</span>
        </div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-label">{label}</div>
        {"<div class='kpi-sub'>"+sub+"</div>" if sub else ""}
    </div>"""

def bar_row(label, val, total, color):
    pct = val / total * 100 if total else 0
    return f"""
    <div class="stat-bar-row">
        <div class="stat-bar-header">
            <span>{label}</span>
            <span style="color:{color};">{val:,} &nbsp;({pct:.1f}%)</span>
        </div>
        <div class="stat-bar-bg">
            <div class="stat-bar-fill" style="width:{pct:.1f}%; background:{color};"></div>
        </div>
    </div>"""


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div style="padding:28px 20px 8px 20px;">
        <!-- Logo -->
        <div style="display:flex; align-items:center; gap:14px; margin-bottom:6px;">
            <div style="
                width:54px; height:54px; flex-shrink:0;
                background:linear-gradient(135deg,{CI_ORANGE},{CI_GREEN});
                border-radius:16px;
                display:flex; align-items:center; justify-content:center;
                font-size:1.6rem;
                box-shadow:0 6px 20px rgba(247,127,0,0.45);
            ">🇨🇮</div>
            <div>
                <div style="font-size:1.25rem; font-weight:900; color:#F5EDE0 !important;
                            letter-spacing:-0.3px; line-height:1.1;">SentimentCI</div>
                <div style="font-size:0.7rem; color:#A0856A !important; font-weight:600;
                            text-transform:uppercase; letter-spacing:0.12em;">Analyse · Avis Clients</div>
            </div>
        </div>
        <!-- Bande drapeau -->
        <div style="margin:18px 0 6px 0;">
            <div class="flag-strip"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="padding:0 20px 6px 20px;">
        <p style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.14em;
                  color:#5A4030 !important; font-weight:800; margin-bottom:8px;">Menu principal</p>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "nav",
        ["✦   Analyse manuelle", "⊞   Analyse CSV", "◈   Rapport"],
        label_visibility="collapsed",
    )

    st.markdown("<div style='padding:0 20px;'>", unsafe_allow_html=True)
    st.divider()
    st.markdown("</div>", unsafe_allow_html=True)

    if modele is not None:
        st.markdown(f"""
        <div style="margin:0 16px 16px 16px;
                    background:rgba(0,154,68,0.15);
                    border:1px solid rgba(0,154,68,0.4);
                    border-radius:14px; padding:14px 16px;">
            <div style="display:flex; align-items:center; gap:10px;">
                <div style="width:8px;height:8px;border-radius:50%;
                            background:{CI_GREEN};
                            box-shadow:0 0 8px {CI_GREEN};flex-shrink:0;"></div>
                <div>
                    <div style="font-size:0.82rem;font-weight:800;color:{CI_GREEN2} !important;">Modèle opérationnel</div>
                    <div style="font-size:0.7rem;color:#6EBF8B !important;margin-top:2px;">
                        Régression Logistique · TF-IDF
                    </div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="margin:0 16px 16px 16px;
                    background:rgba(229,62,62,0.15);
                    border:1px solid rgba(229,62,62,0.4);
                    border-radius:14px; padding:14px 16px;">
            <div style="font-size:0.82rem;font-weight:800;color:#FC8181 !important;">❌ Modèle introuvable</div>
            <div style="font-size:0.7rem;color:#FCA5A5 !important;margin-top:4px;">
                Vérifiez les fichiers .pkl
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div style="position:absolute; bottom:24px; left:0; right:0;
                padding:0 20px; text-align:center;">
        <div style="height:1px; background:rgba(247,127,0,0.2); margin-bottom:16px;"></div>
        <p style="font-size:0.7rem; color:#5A4030 !important; line-height:1.6;">
            Master 2 · Analyse Commerciale<br>
            <span style="color:#7A6050 !important;">Côte d'Ivoire · 2025</span>
        </p>
    </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — ANALYSE MANUELLE
# ══════════════════════════════════════════════════════════════════════════════
if page == "✦   Analyse manuelle":

    st.markdown(f"""
    <div class="ci-header">
        <div class="badge">🔍 Analyse en temps réel</div>
        <h1>Analyse Manuelle d'un Avis</h1>
        <p>Collez ou rédigez un avis client et obtenez une classification instantanée du sentiment</p>
    </div>""", unsafe_allow_html=True)

    if modele is None:
        st.error("Modèle introuvable — vérifiez que `modele_sentiment.pkl` et `vectorizer.pkl` sont dans le dossier.")
    else:
        col_left, col_right = st.columns([3, 1], gap="large")

        with col_left:
            st.markdown(f"""
            <div class="result-card" style="margin-bottom:0;">
                <p style="font-weight:800; color:{CI_TEXT}; margin:0 0 12px 0; font-size:0.9rem;
                           text-transform:uppercase; letter-spacing:0.07em;">
                    ✍️ Saisie de l'avis client
                </p>
            """, unsafe_allow_html=True)
            avis = st.text_area(
                "avis",
                placeholder="Rédigez ou collez ici l'avis client à analyser…\n\nEx: La livraison était rapide et le produit correspond exactement à la description. Je recommande vraiment !",
                height=190,
                label_visibility="collapsed",
            )
            btn = st.button("🚀  Analyser le sentiment", width='stretch', type="primary")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_right:
            st.markdown(f"""
            <div style="background:{CI_CARD}; border-radius:20px; padding:22px;
                        border:1.5px solid {CI_BORDER};
                        box-shadow:0 4px 20px rgba(247,127,0,0.08);">
                <p style="font-weight:800; color:{CI_TEXT}; margin:0 0 16px 0;
                           font-size:0.82rem; text-transform:uppercase; letter-spacing:0.07em;">
                    Légende des sentiments
                </p>
                <div style="display:flex;align-items:center;gap:12px;padding:12px 14px;
                            background:#FFF3E0;border-radius:12px;margin-bottom:10px;
                            border:1px solid #FFDBA4;">
                    <span style="font-size:1.6rem;">😊</span>
                    <div>
                        <div style="font-weight:800;color:{CI_ORANGE};font-size:0.9rem;">Positif</div>
                        <div style="color:{CI_MUTED};font-size:0.75rem;">Avis favorable</div>
                    </div>
                </div>
                <div style="display:flex;align-items:center;gap:12px;padding:12px 14px;
                            background:#FFF0F0;border-radius:12px;margin-bottom:10px;
                            border:1px solid #FECACA;">
                    <span style="font-size:1.6rem;">😠</span>
                    <div>
                        <div style="font-weight:800;color:#DC2626;font-size:0.9rem;">Négatif</div>
                        <div style="color:{CI_MUTED};font-size:0.75rem;">Avis défavorable</div>
                    </div>
                </div>
                <div style="display:flex;align-items:center;gap:12px;padding:12px 14px;
                            background:#F0FDF4;border-radius:12px;
                            border:1px solid #BBF7D0;">
                    <span style="font-size:1.6rem;">😐</span>
                    <div>
                        <div style="font-weight:800;color:{CI_GREEN};font-size:0.9rem;">Neutre</div>
                        <div style="color:{CI_MUTED};font-size:0.75rem;">Avis mitigé</div>
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

        if btn:
            if not avis.strip():
                st.warning("Veuillez saisir un avis avant de lancer l'analyse.")
            else:
                with st.spinner("Analyse du sentiment en cours…"):
                    prediction, confiance = analyser_avis(avis)

                if prediction is None:
                    st.error("Erreur lors de l'analyse. Vérifiez le modèle.")
                else:
                    label = normaliser_label(prediction)
                    CFG = {
                        "Positif": {"icon":"😊","emoji":"✅","color":CI_ORANGE, "bg":"#FFF3E0","border":CI_ORANGE,"bar":f"{CI_ORANGE},{CI_ORANGE2}"},
                        "Négatif": {"icon":"😠","emoji":"❌","color":"#DC2626","bg":"#FFF0F0","border":"#DC2626","bar":"#DC2626,#FC8181"},
                        "Neutre":  {"icon":"😐","emoji":"➖","color":CI_GREEN, "bg":"#F0FDF4","border":CI_GREEN, "bar":f"{CI_GREEN},{CI_GREEN2}"},
                    }[label]

                    st.markdown(f"""
                    <div class="section-title">
                        <span class="dot"></span>Résultat de l'analyse
                    </div>""", unsafe_allow_html=True)

                    col_r1, col_r2 = st.columns(2, gap="large")
                    with col_r1:
                        st.markdown(f"""
                        <div style="
                            background:{CFG['bg']};
                            border:2px solid {CFG['border']};
                            border-radius:20px; padding:30px 32px;
                            display:flex; align-items:center; gap:22px;
                            box-shadow:0 8px 32px {CFG['color']}28;
                        ">
                            <span style="font-size:4rem; filter:drop-shadow(0 4px 8px {CFG['color']}44);">
                                {CFG['icon']}
                            </span>
                            <div>
                                <div style="font-size:0.72rem;font-weight:800;text-transform:uppercase;
                                            letter-spacing:0.1em;color:{CI_MUTED};margin-bottom:6px;">
                                    Sentiment détecté
                                </div>
                                <div style="font-size:2.2rem;font-weight:900;color:{CFG['color']};
                                            line-height:1;letter-spacing:-0.5px;">{label}</div>
                            </div>
                        </div>""", unsafe_allow_html=True)

                    with col_r2:
                        if confiance is not None:
                            st.markdown(f"""
                            <div style="
                                background:{CI_CARD};
                                border:1.5px solid {CI_BORDER};
                                border-radius:20px; padding:30px 32px;
                                box-shadow:0 4px 20px rgba(28,17,7,0.07);
                            ">
                                <div style="font-size:0.72rem;font-weight:800;text-transform:uppercase;
                                            letter-spacing:0.1em;color:{CI_MUTED};margin-bottom:10px;">
                                    Indice de confiance
                                </div>
                                <div style="display:flex;align-items:baseline;gap:4px;margin-bottom:16px;">
                                    <span style="font-size:3rem;font-weight:900;color:{CI_TEXT};
                                                 line-height:1;letter-spacing:-1px;">{confiance:.1f}</span>
                                    <span style="font-size:1.4rem;font-weight:700;color:{CI_MUTED};">%</span>
                                </div>
                                <div style="background:#F3E8D4;border-radius:999px;height:10px;overflow:hidden;">
                                    <div style="width:{confiance:.0f}%;height:10px;border-radius:999px;
                                                background:linear-gradient(90deg,{CFG['bar']});
                                                transition:width 1s ease;"></div>
                                </div>
                                <div style="display:flex;justify-content:space-between;
                                            margin-top:6px;font-size:0.72rem;color:{CI_MUTED};font-weight:600;">
                                    <span>0%</span><span>50%</span><span>100%</span>
                                </div>
                            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — ANALYSE CSV
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⊞   Analyse CSV":

    st.markdown(f"""
    <div class="ci-header">
        <div class="badge">📂 Traitement en masse</div>
        <h1>Analyse par Fichier CSV</h1>
        <p>Importez votre fichier d'avis clients pour obtenir une analyse complète en quelques secondes</p>
    </div>""", unsafe_allow_html=True)

    if modele is None:
        st.error("Modèle introuvable — vérifiez la présence des fichiers PKL.")
    else:
        col_up, col_tip = st.columns([3, 1], gap="large")
        with col_up:
            fichier = st.file_uploader("Importer un fichier CSV", type=["csv"])
        with col_tip:
            st.markdown(f"""
            <div style="background:#FFF8F0;border:1.5px solid #FFD4A3;
                        border-radius:16px;padding:18px 20px;margin-top:28px;">
                <p style="font-weight:800;color:{CI_ORANGE};margin:0 0 8px 0;font-size:0.85rem;">
                    💡 Format attendu
                </p>
                <p style="color:{CI_MUTED};font-size:0.8rem;margin:0;line-height:1.6;">
                    CSV avec une colonne de textes.<br>
                    Encodage <strong>UTF-8</strong> recommandé.
                </p>
            </div>""", unsafe_allow_html=True)

        if fichier is not None:
            try:
                df = pd.read_csv(fichier)
                st.success(f"✅  Fichier chargé — **{len(df):,} lignes** · **{len(df.columns)} colonnes**")

                col_sel, col_btn = st.columns([2, 1], gap="large")
                with col_sel:
                    colonne = st.selectbox("Colonne contenant les avis", df.columns.tolist())
                with col_btn:
                    st.markdown("<div style='margin-top:28px;'>", unsafe_allow_html=True)
                    lancer = st.button("🚀  Lancer l'analyse complète", width='stretch', type="primary")
                    st.markdown("</div>", unsafe_allow_html=True)

                if lancer:
                    with st.spinner("Analyse en cours, veuillez patienter…"):
                        df_a = df.copy().dropna(subset=[colonne])
                        df_a[colonne] = df_a[colonne].astype(str)
                        preds = modele.predict(vectorizer.transform(df_a[colonne]))
                        df_a["Sentiment"] = [normaliser_label(p) for p in preds]
                        if hasattr(modele, "predict_proba"):
                            pr = modele.predict_proba(vectorizer.transform(df_a[colonne]))
                            df_a["Confiance (%)"] = (pr.max(axis=1) * 100).round(1)

                    counts = df_a["Sentiment"].value_counts()
                    total  = len(df_a)
                    pos    = int(counts.get("Positif", 0))
                    neg    = int(counts.get("Négatif", 0))
                    neu    = int(counts.get("Neutre",  0))
                    sat    = pos / total * 100 if total else 0.0

                    st.session_state.update({
                        "resultats_csv": df_a, "colonne_avis": colonne,
                        "stats": {"total":total,"positifs":pos,"negatifs":neg,"neutres":neu,"satisfaction":sat},
                    })

            except Exception as e:
                st.error(f"Erreur lors du traitement : {e}")

        if st.session_state["resultats_csv"] is not None:
            df_res = st.session_state["resultats_csv"]
            s      = st.session_state["stats"]
            col_av = st.session_state["colonne_avis"]
            sat    = s["satisfaction"]
            total  = s["total"]

            st.markdown(f"""<div class="section-title">
                <span class="dot"></span>Tableau de bord des résultats
            </div>""", unsafe_allow_html=True)

            c1, c2, c3, c4 = st.columns(4, gap="medium")
            c1.markdown(kpi("orange","#FFF3E0","📋",f"{total:,}","Total analysés"), unsafe_allow_html=True)
            c2.markdown(kpi("green", "#F0FDF4","😊",f"{s['positifs']:,}","Avis positifs", f"{s['positifs']/total*100:.1f}% du total"), unsafe_allow_html=True)
            c3.markdown(kpi("red",   "#FFF0F0","😠",f"{s['negatifs']:,}","Avis négatifs", f"{s['negatifs']/total*100:.1f}% du total"), unsafe_allow_html=True)
            c4.markdown(kpi("amber", "#FFFBEB","😐",f"{s['neutres']:,}","Avis neutres",  f"{s['neutres']/total*100:.1f}% du total"), unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Satisfaction + Barres
            sat_color = CI_GREEN if sat>=70 else (CI_ORANGE if sat>=50 else "#DC2626")
            sat_label = "Excellente" if sat>=70 else ("Correcte" if sat>=50 else "Critique")

            col_sat, col_bars = st.columns([1, 2], gap="large")
            with col_sat:
                st.markdown(f"""
                <div class="sat-wrapper">
                    <div style="font-size:0.72rem;font-weight:800;text-transform:uppercase;
                                letter-spacing:0.1em;color:{CI_MUTED};margin-bottom:14px;">
                        Score de satisfaction
                    </div>
                    <div style="font-size:4rem;font-weight:900;color:{sat_color};
                                line-height:1;letter-spacing:-2px;">
                        {sat:.1f}<span style="font-size:1.8rem;">%</span>
                    </div>
                    <div style="margin:14px 0 6px 0;background:#F3E8D4;
                                border-radius:999px;height:12px;overflow:hidden;">
                        <div style="width:{sat:.1f}%;height:12px;border-radius:999px;
                                    background:linear-gradient(90deg,{CI_ORANGE},{CI_GREEN});"></div>
                    </div>
                    <div style="font-size:0.85rem;font-weight:800;color:{sat_color};
                                margin-top:8px;">{sat_label}</div>
                </div>""", unsafe_allow_html=True)

            with col_bars:
                st.markdown(f"""
                <div style="background:{CI_CARD};border-radius:20px;padding:26px 28px;
                            border:1.5px solid {CI_BORDER};height:100%;
                            box-shadow:0 4px 20px rgba(28,17,7,0.06);">
                    <p style="font-weight:800;font-size:0.82rem;text-transform:uppercase;
                              letter-spacing:0.07em;color:{CI_TEXT};margin:0 0 20px 0;">
                        Répartition détaillée
                    </p>
                    {bar_row("😊  Positifs", s['positifs'], total, CI_ORANGE)}
                    {bar_row("😠  Négatifs", s['negatifs'], total, "#DC2626")}
                    {bar_row("😐  Neutres",  s['neutres'],  total, CI_GREEN)}
                </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"""<div class="section-title">
                <span class="dot"></span>Visualisations
            </div>""", unsafe_allow_html=True)

            cg1, cg2 = st.columns(2, gap="large")

            with cg1:
                st.markdown(f"""
                <div class="chart-card">
                    <h4>Répartition des sentiments</h4>
                    <p>Distribution en pourcentage</p>
                """, unsafe_allow_html=True)
                fig_pie = go.Figure(go.Pie(
                    labels=["Positif","Négatif","Neutre"],
                    values=[s["positifs"],s["negatifs"],s["neutres"]],
                    marker=dict(
                        colors=[CI_ORANGE,"#DC2626",CI_GREEN],
                        line=dict(color="#FFFFFF", width=3),
                    ),
                    textinfo="percent+label",
                    textfont=dict(size=13, family="Plus Jakarta Sans", color="#1C1107"),
                    insidetextfont=dict(size=13, family="Plus Jakarta Sans", color="#FFFFFF"),
                    outsidetextfont=dict(size=13, family="Plus Jakarta Sans", color="#1C1107"),
                    hole=0.5,
                    hovertemplate="<b>%{label}</b><br>%{value:,} avis · %{percent}<extra></extra>",
                ))
                fig_pie.add_annotation(
                    text=f"<b>{total:,}</b><br><span style='font-size:10px'>avis</span>",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=15, color=CI_TEXT, family="Plus Jakarta Sans"),
                )
                fig_pie.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Plus Jakarta Sans", color=CI_TEXT),
                    margin=dict(t=10,b=10,l=10,r=10),
                    showlegend=True,
                    legend=dict(orientation="h",yanchor="bottom",y=-0.18,xanchor="center",x=0.5,
                                font=dict(size=12, color="#1C1107")),
                )
                st.plotly_chart(fig_pie, width='stretch')
                st.markdown("</div>", unsafe_allow_html=True)

            with cg2:
                st.markdown(f"""
                <div class="chart-card">
                    <h4>Top 10 mots — Avis négatifs</h4>
                    <p>Termes les plus fréquents dans les retours négatifs</p>
                """, unsafe_allow_html=True)
                avis_neg = df_res[df_res["Sentiment"] == "Négatif"][col_av]
                if len(avis_neg) == 0:
                    st.info("Aucun avis négatif dans ce fichier.")
                else:
                    mots = mots_frequents(avis_neg, n=10)
                    if mots:
                        df_m = pd.DataFrame(mots, columns=["Mot","Fréquence"])
                        fig_bar = go.Figure(go.Bar(
                            x=df_m["Fréquence"], y=df_m["Mot"],
                            orientation="h",
                            marker=dict(
                                color=df_m["Fréquence"],
                                colorscale=[[0,"#FFDBA4"],[0.5,CI_ORANGE],[1,"#C05000"]],
                                showscale=False,
                                line=dict(color="rgba(0,0,0,0)"),
                            ),
                            hovertemplate="<b>%{y}</b> : %{x} occurrences<extra></extra>",
                        ))
                        fig_bar.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(family="Plus Jakarta Sans", color=CI_TEXT),
                            margin=dict(t=5,b=10,l=10,r=20),
                            yaxis=dict(autorange="reversed", tickfont=dict(size=12, color="#1C1107"), gridcolor="#F3E8D4"),
                            xaxis=dict(title="Occurrences", tickfont=dict(size=11, color="#1C1107"), gridcolor="#F3E8D4"),
                            bargap=0.35,
                        )
                        st.plotly_chart(fig_bar, width='stretch')
                    else:
                        st.info("Pas assez de données.")
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(f"""<div class="section-title" style="margin-top:28px;">
                <span class="dot"></span>Tableau des résultats
            </div>""", unsafe_allow_html=True)

            col_f, _ = st.columns([1, 2])
            with col_f:
                filtre = st.selectbox("Filtrer par sentiment",
                                      ["Tous","Positif","Négatif","Neutre"])
            df_aff = df_res if filtre == "Tous" else df_res[df_res["Sentiment"] == filtre]
            st.markdown(f"<p style='font-size:0.8rem;color:{CI_MUTED};margin-bottom:8px;'>"
                        f"<b>{len(df_aff):,}</b> avis affichés</p>", unsafe_allow_html=True)
            st.dataframe(df_aff, width='stretch', height=280)

            st.markdown("<br>", unsafe_allow_html=True)
            st.download_button(
                label="⬇️  Télécharger les résultats complets (CSV)",
                data=df_res.to_csv(index=False).encode("utf-8"),
                file_name="resultats_sentiments.csv",
                mime="text/csv",
                width='stretch',
            )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — RAPPORT
# ══════════════════════════════════════════════════════════════════════════════
elif page == "◈   Rapport":

    st.markdown(f"""
    <div class="ci-header">
        <div class="badge">📋 Synthèse & Recommandations</div>
        <h1>Rapport d'Analyse Complet</h1>
        <p>Vue d'ensemble des résultats et recommandations stratégiques personnalisées</p>
    </div>""", unsafe_allow_html=True)

    if st.session_state["stats"] is None:
        st.markdown(f"""
        <div class="empty-state">
            <span style="font-size:3.5rem;">📂</span>
            <h3 style="color:{CI_TEXT};margin:18px 0 10px 0;font-size:1.3rem;">
                Aucune donnée disponible
            </h3>
            <p style="color:{CI_MUTED};font-size:0.95rem;">
                Rendez-vous sur la page <strong>Analyse CSV</strong> pour importer vos données.
            </p>
        </div>""", unsafe_allow_html=True)
    else:
        s     = st.session_state["stats"]
        sat   = s["satisfaction"]
        total = s["total"]

        sat_color = CI_GREEN if sat>=70 else (CI_ORANGE if sat>=50 else "#DC2626")
        sat_bg    = "#F0FDF4" if sat>=70 else ("#FFF8F0" if sat>=50 else "#FFF0F0")
        sat_border= CI_GREEN  if sat>=70 else (CI_ORANGE if sat>=50 else "#DC2626")
        sat_label = "Excellente" if sat>=70 else ("Correcte" if sat>=50 else "Critique")
        sat_icon  = "🏆" if sat>=70 else ("📈" if sat>=50 else "🚨")

        st.markdown(f"""<div class="section-title">
            <span class="dot"></span>Score de satisfaction global
        </div>""", unsafe_allow_html=True)

        col_g, col_stat = st.columns([1, 2], gap="large")

        with col_g:
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=sat,
                number={"suffix":"%","font":{"size":38,"color":sat_color,
                                             "family":"Plus Jakarta Sans"}},
                gauge={
                    "axis":{"range":[0,100],"tickwidth":1,"tickcolor":"#C0A882",
                            "tickfont":{"size":11,"family":"Plus Jakarta Sans","color":"#1C1107"}},
                    "bar":{"color":sat_color,"thickness":0.3},
                    "bgcolor":"#F3E8D4",
                    "borderwidth":0,
                    "steps":[
                        {"range":[0,50], "color":"#FEE2E2"},
                        {"range":[50,70],"color":"#FFF3E0"},
                        {"range":[70,100],"color":"#DCFCE7"},
                    ],
                    "threshold":{
                        "line":{"color":sat_color,"width":5},
                        "thickness":0.85,"value":sat,
                    },
                },
            ))
            fig_gauge.update_layout(
                height=270,
                margin=dict(t=30,b=10,l=30,r=30),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Plus Jakarta Sans", color="#1C1107"),
            )
            st.markdown(f"""
            <div style="background:{sat_bg};border-radius:20px;
                        border:2px solid {sat_border}44;padding:10px 10px 0 10px;">
            """, unsafe_allow_html=True)
            st.plotly_chart(fig_gauge, width='stretch')
            st.markdown(f"""
                <p style="text-align:center;font-weight:900;color:{sat_color};
                           font-size:1.1rem;margin:-4px 0 14px 0;">
                    {sat_icon}  {sat_label}
                </p>
            </div>""", unsafe_allow_html=True)

        with col_stat:
            st.markdown(f"""<div class="section-title" style="margin-top:0;">
                <span class="dot"></span>Résumé statistique
            </div>""", unsafe_allow_html=True)
            r1c1, r1c2 = st.columns(2)
            r1c1.markdown(kpi("orange","#FFF3E0","📋",f"{total:,}","Total analysés"), unsafe_allow_html=True)
            r1c2.markdown(kpi("green","#F0FDF4","😊",f"{s['positifs']:,}",
                              "Positifs", f"{s['positifs']/total*100:.1f}% du total"), unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            r2c1, r2c2 = st.columns(2)
            r2c1.markdown(kpi("red","#FFF0F0","😠",f"{s['negatifs']:,}",
                              "Négatifs", f"{s['negatifs']/total*100:.1f}% du total"), unsafe_allow_html=True)
            r2c2.markdown(kpi("amber","#FFFBEB","😐",f"{s['neutres']:,}",
                              "Neutres", f"{s['neutres']/total*100:.1f}% du total"), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""<div class="section-title">
            <span class="dot"></span>Recommandations stratégiques
        </div>""", unsafe_allow_html=True)

        if sat < 50:
            reco_txt = "ALERTE : Taux de satisfaction critique, action immédiate requise"
            st.markdown(f"""
            <div class="reco-box" style="background:#FFF0F0;border-color:#FECACA;">
                <div class="reco-icon">🚨</div>
                <div class="reco-content">
                    <h3 style="color:#DC2626;">ALERTE — Taux de satisfaction critique, action immédiate requise</h3>
                    <ul>
                        <li>Identifier et traiter en priorité les causes profondes des avis négatifs</li>
                        <li>Mettre en place un dispositif de gestion des réclamations clients</li>
                        <li>Déclencher un audit qualité complet du produit ou service concerné</li>
                        <li>Contacter directement les clients insatisfaits pour recueillir des retours détaillés</li>
                        <li>Fixer des objectifs de satisfaction à court terme avec des KPI mesurables</li>
                    </ul>
                </div>
            </div>""", unsafe_allow_html=True)
        elif sat <= 70:
            reco_txt = "Satisfaction moyenne, des améliorations sont nécessaires"
            st.markdown(f"""
            <div class="reco-box" style="background:#FFF8F0;border-color:#FFDBA4;">
                <div class="reco-icon">⚠️</div>
                <div class="reco-content">
                    <h3 style="color:{CI_ORANGE};">Satisfaction moyenne — Des améliorations sont nécessaires</h3>
                    <ul>
                        <li>Analyser en détail les avis négatifs et neutres pour cibler les axes d'amélioration</li>
                        <li>Valoriser et consolider les points forts identifiés dans les avis positifs</li>
                        <li>Mettre en place un suivi mensuel de la satisfaction client</li>
                        <li>Former les équipes en contact client sur les points de friction identifiés</li>
                        <li>Tester des actions correctives ciblées sur les problèmes les plus cités</li>
                    </ul>
                </div>
            </div>""", unsafe_allow_html=True)
        else:
            reco_txt = "Bonne satisfaction client, continuer sur cette lancée"
            st.markdown(f"""
            <div class="reco-box" style="background:#F0FDF4;border-color:#BBF7D0;">
                <div class="reco-icon">🏆</div>
                <div class="reco-content">
                    <h3 style="color:{CI_GREEN};">Bonne satisfaction client — Continuer sur cette lancée</h3>
                    <ul>
                        <li>Maintenir les standards de qualité actuels et documenter les bonnes pratiques</li>
                        <li>Partager et valoriser les résultats auprès de toutes les équipes</li>
                        <li>Analyser les avis négatifs restants pour anticiper les dégradations futures</li>
                        <li>Capitaliser sur les points forts dans la communication et le marketing</li>
                        <li>Fixer un objectif de progression vers 85%+ de satisfaction</li>
                    </ul>
                </div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""<div class="section-title">
            <span class="dot"></span>Exporter le rapport
        </div>""", unsafe_allow_html=True)

        df_rapport = pd.DataFrame({
            "Indicateur": [
                "Total d'avis analysés","Avis positifs","Avis négatifs","Avis neutres",
                "Taux de positifs (%)","Taux de négatifs (%)","Taux de neutres (%)",
                "Score de satisfaction (%)","Recommandation",
            ],
            "Valeur": [
                total, s["positifs"], s["negatifs"], s["neutres"],
                round(s["positifs"]/total*100,2), round(s["negatifs"]/total*100,2),
                round(s["neutres"]/total*100,2),  round(sat,2), reco_txt,
            ],
        })
        st.download_button(
            label="⬇️  Télécharger le rapport complet (CSV)",
            data=df_rapport.to_csv(index=False).encode("utf-8"),
            file_name="rapport_satisfaction_clients.csv",
            mime="text/csv",
            width='stretch',
        )
