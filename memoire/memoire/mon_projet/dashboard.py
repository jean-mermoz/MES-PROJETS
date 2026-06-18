"""
dashboard.py
Interface Streamlit — SentimentCI
Design system : couleurs du drapeau de Côte d'Ivoire
"""

from __future__ import annotations

import json
import os
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT         = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(ROOT, "Training_Data_Google_Play_re.csv")
sys.path.insert(0, ROOT)

# ══════════════════════════════════════════════════════════════════════════════
# CONFIG PAGE
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="SentimentCI · Plateforme IA",
    page_icon="🇨🇮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
# PALETTE CÔTE D'IVOIRE
# ══════════════════════════════════════════════════════════════════════════════
CI_ORANGE  = "#F77F00"
CI_GREEN   = "#009A44"
CI_WHITE   = "#FFFFFF"
CI_DARK    = "#160E06"
CI_ORANGE2 = "#FF9A2E"
CI_GREEN2  = "#00C958"
CI_BG      = "#EEEAE3"
CI_CARD    = "#FFFFFF"
CI_BORDER  = "#E4D8C8"
CI_TEXT    = "#1A1108"
CI_MUTED   = "#7A6A58"

# ══════════════════════════════════════════════════════════════════════════════
# CSS GLOBAL
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&display=swap');

/* ── BASE ─────────────────────────────────────────────────────────────────── */
html,body{{font-family:'Plus Jakarta Sans',sans-serif!important;color:{CI_TEXT}!important;background:{CI_BG}!important;}}
*{{font-family:'Plus Jakarta Sans',sans-serif!important;}}
#MainMenu,footer,header{{visibility:hidden;}}
[data-testid="stDecoration"]{{display:none;}}
.stApp{{background:{CI_BG}!important;}}
.main .block-container{{padding:0 2.5rem 3rem;max-width:1500px;}}

/* ── CORRECTION TEXTE TRANSPARENT — tous les widgets Streamlit ───────────── */
:root{{--text-color:{CI_TEXT};--secondary-background-color:#fff;}}
[data-baseweb]{{color:{CI_TEXT}!important;}}
[data-baseweb] *{{color:{CI_TEXT}!important;}}
[data-baseweb="select"] *{{color:{CI_TEXT}!important;}}
[data-baseweb="radio"] *{{color:{CI_TEXT}!important;}}
[data-baseweb="checkbox"] *{{color:{CI_TEXT}!important;}}
[data-baseweb="input"] *{{color:{CI_TEXT}!important;}}
[data-baseweb="textarea"] *{{color:{CI_TEXT}!important;}}
[data-baseweb="menu"] *{{color:{CI_TEXT}!important;}}
[data-baseweb="list"] *{{color:{CI_TEXT}!important;}}
[data-testid="stWidgetLabel"] *{{color:{CI_TEXT}!important;}}
[data-testid="stSelectbox"] *{{color:{CI_TEXT}!important;}}
[data-testid="stRadio"] *{{color:{CI_TEXT}!important;}}
[data-testid="stCheckbox"] *{{color:{CI_TEXT}!important;}}
[data-testid="stSlider"] *{{color:{CI_TEXT}!important;}}
[data-testid="stFileUploader"] *{{color:{CI_TEXT}!important;}}
[data-testid="stNumberInput"] *{{color:{CI_TEXT}!important;}}
[data-testid="stTextInput"] *{{color:{CI_TEXT}!important;}}
[data-testid="stTextArea"] *{{color:{CI_TEXT}!important;}}
[data-testid="stMarkdownContainer"] *{{color:{CI_TEXT}!important;}}
[data-testid="stMetricLabel"]{{color:{CI_MUTED}!important;}}
[data-testid="stMetricValue"]{{color:{CI_TEXT}!important;}}
div[class*="StreamlitMarkdown"] *{{color:{CI_TEXT}!important;}}
p,span,label,li,h1,h2,h3,h4,h5,h6,div{{color:{CI_TEXT};}}
/* ── INPUTS / WIDGETS fonds blancs ───────────────────────────────────────── */
.stTextInput input{{color:{CI_TEXT}!important;background:#FDFAF5!important;border:2px solid {CI_BORDER}!important;border-radius:12px!important;}}
.stNumberInput input{{color:{CI_TEXT}!important;background:#FDFAF5!important;}}
[data-testid="stTabs"] button{{color:{CI_TEXT}!important;font-weight:700!important;}}
[data-testid="stTabs"] [aria-selected="true"]{{color:{CI_ORANGE}!important;border-bottom:3px solid {CI_ORANGE}!important;}}
[data-testid="stTab"]{{color:{CI_TEXT}!important;}}
.stDataFrame{{color:{CI_TEXT}!important;}}
.stDataFrame td,th{{color:{CI_TEXT}!important;}}
div[data-testid="stExpander"]{{background:#fff!important;border:1.5px solid {CI_BORDER}!important;border-radius:14px!important;}}
div[data-testid="stExpander"] *{{color:{CI_TEXT}!important;}}
[data-testid="stMetric"]{{background:#fff!important;border:1.5px solid {CI_BORDER}!important;border-radius:16px!important;padding:16px!important;}}
.stMarkdown *{{color:{CI_TEXT}!important;}}

/* ── SIDEBAR ──────────────────────────────────────────────────────────────── */
[data-testid="stSidebar"]{{
    background:linear-gradient(180deg,#1A0F06 0%,#231508 55%,{CI_DARK} 100%)!important;
    border-right:none!important;
    box-shadow:6px 0 40px rgba(0,0,0,.5)!important;
}}
[data-testid="stSidebar"]>div{{background:transparent!important;}}
[data-testid="stSidebar"]::before{{
    content:'';display:block;height:4px;
    background:linear-gradient(90deg,{CI_ORANGE} 33.3%,#fff 33.3% 66.6%,{CI_GREEN} 66.6%);
    position:sticky;top:0;z-index:999;
}}
[data-testid="stSidebar"] *{{color:#F0E4D0!important;}}
[data-testid="stSidebar"] hr{{border-color:rgba(247,127,0,.2)!important;margin:8px 0!important;}}
[data-testid="stSidebar"] .stRadio label{{
    padding:12px 18px!important;border-radius:12px!important;font-weight:600!important;
    font-size:.88rem!important;transition:all .22s!important;cursor:pointer!important;
    border:1px solid transparent!important;display:block!important;margin-bottom:3px!important;
}}
[data-testid="stSidebar"] .stRadio label:hover{{
    background:rgba(247,127,0,.18)!important;border-color:rgba(247,127,0,.35)!important;
    color:#FFAC50!important;padding-left:24px!important;
}}
[data-testid="stSidebar"] [data-baseweb] *{{color:#F0E4D0!important;}}

/* ── HEADER ───────────────────────────────────────────────────────────────── */
.ci-header{{
    background:linear-gradient(135deg,#E07000 0%,{CI_ORANGE} 30%,{CI_ORANGE2} 55%,#00864A 80%,{CI_GREEN} 100%);
    padding:38px 52px;border-radius:28px;margin:28px 0 36px;
    position:relative;overflow:hidden;
    box-shadow:0 20px 64px rgba(247,127,0,.35),0 4px 16px rgba(0,0,0,.12);
}}
.ci-header::before{{content:'';position:absolute;top:-90px;right:-90px;width:300px;height:300px;background:rgba(255,255,255,.09);border-radius:50%;}}
.ci-header::after{{content:'';position:absolute;bottom:-70px;left:38%;width:220px;height:220px;background:rgba(0,0,0,.08);border-radius:50%;}}
.ci-header h1{{color:#fff!important;font-size:2.2rem!important;font-weight:900!important;margin:0 0 10px!important;text-shadow:0 3px 18px rgba(0,0,0,.22);letter-spacing:-.6px;}}
.ci-header p{{color:rgba(255,255,255,.92)!important;font-size:1rem!important;margin:0!important;font-weight:500;line-height:1.5;}}
.ci-header .badge{{
    display:inline-block;background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.45);
    border-radius:999px;padding:5px 18px;font-size:.68rem;font-weight:800;color:#fff!important;
    margin-bottom:14px;letter-spacing:.14em;text-transform:uppercase;
    backdrop-filter:blur(6px);
}}

/* ── SECTION TITLE ────────────────────────────────────────────────────────── */
.sec{{font-size:.82rem;font-weight:900;color:{CI_TEXT}!important;margin:34px 0 18px;display:flex;align-items:center;gap:12px;text-transform:uppercase;letter-spacing:.1em;}}
.sec .dot{{width:12px;height:12px;background:linear-gradient(135deg,{CI_ORANGE},{CI_GREEN});border-radius:50%;flex-shrink:0;box-shadow:0 2px 8px rgba(247,127,0,.45);}}
.sec::after{{content:'';flex:1;height:2px;background:linear-gradient(90deg,rgba(247,127,0,.3),transparent);margin-left:8px;}}

/* ── KPI CARDS ────────────────────────────────────────────────────────────── */
.kpi{{
    background:#fff;border-radius:22px;padding:28px 24px 22px;
    box-shadow:0 2px 6px rgba(26,17,8,.04),0 10px 36px rgba(26,17,8,.09);
    border:1.5px solid {CI_BORDER};position:relative;overflow:hidden;
    transition:transform .25s cubic-bezier(.34,1.56,.64,1),box-shadow .25s;
}}
.kpi::before{{content:'';position:absolute;top:0;left:0;right:0;height:5px;}}
.kpi.o::before{{background:linear-gradient(90deg,{CI_ORANGE},{CI_ORANGE2});}}
.kpi.g::before{{background:linear-gradient(90deg,{CI_GREEN},{CI_GREEN2});}}
.kpi.r::before{{background:linear-gradient(90deg,#DC2626,#F87171);}}
.kpi.a::before{{background:linear-gradient(90deg,#D97706,#FCD34D);}}
.kpi::after{{content:'';position:absolute;top:-40px;right:-40px;width:120px;height:120px;border-radius:50%;opacity:.06;}}
.kpi.o::after{{background:{CI_ORANGE};}}
.kpi.g::after{{background:{CI_GREEN};}}
.kpi.r::after{{background:#DC2626;}}
.kpi.a::after{{background:#D97706;}}
.kpi:hover{{transform:translateY(-5px) scale(1.01);box-shadow:0 16px 48px rgba(247,127,0,.18);}}
.kpi-ico{{width:52px;height:52px;border-radius:15px;display:flex;align-items:center;justify-content:center;font-size:1.5rem;margin-bottom:18px;}}
.kpi-val{{font-size:2.6rem;font-weight:900;line-height:1;margin-bottom:5px;letter-spacing:-1.5px;color:{CI_TEXT}!important;}}
.kpi-lbl{{font-size:.72rem;font-weight:800;text-transform:uppercase;letter-spacing:.12em;color:{CI_MUTED}!important;}}
.kpi-sub{{font-size:.78rem;color:{CI_MUTED}!important;margin-top:6px;}}

/* ── CHART CARDS ──────────────────────────────────────────────────────────── */
.cc{{
    background:#fff;border-radius:22px;padding:26px;
    box-shadow:0 2px 6px rgba(26,17,8,.04),0 10px 36px rgba(26,17,8,.08);
    border:1.5px solid {CI_BORDER};height:100%;
}}
.cc h4{{font-size:.8rem!important;font-weight:900!important;color:{CI_TEXT}!important;margin:0 0 4px!important;text-transform:uppercase;letter-spacing:.09em;}}
.cc p{{font-size:.74rem!important;color:{CI_MUTED}!important;margin:0 0 16px!important;}}

/* ── TEXTAREA ─────────────────────────────────────────────────────────────── */
.stTextArea textarea{{
    border-radius:16px!important;border:2px solid {CI_BORDER}!important;
    background:#FDFAF5!important;font-size:.97rem!important;padding:18px!important;
    color:{CI_TEXT}!important;transition:all .2s!important;line-height:1.6!important;
}}
.stTextArea textarea:focus{{border-color:{CI_ORANGE}!important;box-shadow:0 0 0 4px rgba(247,127,0,.14)!important;}}
.stTextArea textarea::placeholder{{color:#B0A090!important;}}

/* ── BUTTONS ──────────────────────────────────────────────────────────────── */
.stButton>button{{
    border-radius:14px!important;font-weight:800!important;font-size:.93rem!important;
    padding:14px 28px!important;letter-spacing:.02em!important;transition:all .22s!important;
    border:2px solid {CI_BORDER}!important;background:#fff!important;color:{CI_TEXT}!important;
}}
.stButton>button:hover{{border-color:{CI_ORANGE}!important;color:{CI_ORANGE}!important;}}
.stButton>button[kind="primary"]{{
    background:linear-gradient(135deg,{CI_ORANGE},{CI_ORANGE2})!important;
    color:#fff!important;border:none!important;
    box-shadow:0 5px 22px rgba(247,127,0,.48)!important;
}}
.stButton>button[kind="primary"]:hover{{transform:translateY(-2px)!important;box-shadow:0 10px 36px rgba(247,127,0,.65)!important;}}
.stDownloadButton>button{{
    border-radius:14px!important;font-weight:800!important;
    background:linear-gradient(135deg,{CI_GREEN},{CI_GREEN2})!important;
    color:#fff!important;border:none!important;padding:14px 28px!important;
    box-shadow:0 5px 22px rgba(0,154,68,.4)!important;transition:all .22s!important;font-size:.93rem!important;
}}
.stDownloadButton>button:hover{{transform:translateY(-2px)!important;box-shadow:0 10px 36px rgba(0,154,68,.55)!important;}}

/* ── FILE UPLOADER ────────────────────────────────────────────────────────── */
[data-testid="stFileUploader"]{{background:#FDFAF5!important;border:2px dashed #D4C4A8!important;border-radius:18px!important;transition:all .2s!important;}}
[data-testid="stFileUploader"]:hover{{border-color:{CI_ORANGE}!important;background:#FFF8F0!important;}}
[data-testid="stFileUploader"]>div{{background:#FDFAF5!important;border-radius:16px!important;}}
[data-testid="stFileUploader"]>div>div{{background:#FDFAF5!important;}}
[data-testid="stFileUploader"] section{{background:#FDFAF5!important;border-radius:16px!important;border:none!important;}}
[data-testid="stFileUploader"] section>div{{background:#FDFAF5!important;}}
[data-testid="stFileUploader"] section button{{background:#fff!important;border:1.5px solid {CI_BORDER}!important;border-radius:10px!important;color:{CI_TEXT}!important;}}
[data-testid="stFileUploaderDropzone"]{{background:#FDFAF5!important;border:none!important;}}
[data-testid="stFileUploaderDropzone"] *{{background:transparent!important;color:{CI_TEXT}!important;}}
[data-baseweb="file-uploader"]{{background:#FDFAF5!important;border:none!important;}}
[data-baseweb="file-uploader"] *{{background:transparent!important;color:{CI_TEXT}!important;}}

/* ── SELECTBOX ────────────────────────────────────────────────────────────── */
[data-testid="stSelectbox"]>div>div{{
    border-radius:14px!important;border:2px solid {CI_BORDER}!important;background:#FDFAF5!important;
}}

/* ── DROPDOWN LIST (liste déroulante) ────────────────────────────────────── */
[data-baseweb="popover"]{{background:#fff!important;border-radius:14px!important;border:1.5px solid {CI_BORDER}!important;box-shadow:0 8px 32px rgba(26,17,8,.14)!important;overflow:hidden!important;}}
[data-baseweb="popover"] *{{background:#fff!important;color:{CI_TEXT}!important;}}
ul[data-baseweb="menu"]{{background:#fff!important;border-radius:14px!important;padding:6px!important;}}
ul[data-baseweb="menu"] li{{background:#fff!important;color:{CI_TEXT}!important;border-radius:10px!important;padding:10px 14px!important;}}
ul[data-baseweb="menu"] li:hover{{background:{CI_BG}!important;color:{CI_ORANGE}!important;}}
[data-baseweb="menu"]{{background:#fff!important;}}
[data-baseweb="menu"] *{{background:#fff!important;color:{CI_TEXT}!important;}}
[role="listbox"]{{background:#fff!important;border-radius:14px!important;border:1.5px solid {CI_BORDER}!important;box-shadow:0 8px 32px rgba(26,17,8,.14)!important;}}
[role="listbox"] *{{background:#fff!important;color:{CI_TEXT}!important;}}
[role="option"]{{background:#fff!important;color:{CI_TEXT}!important;border-radius:10px!important;}}
[role="option"]:hover,[role="option"][aria-selected="true"]{{background:#FFF8F0!important;color:{CI_ORANGE}!important;}}

/* ── DATAFRAME ────────────────────────────────────────────────────────────── */
[data-testid="stDataFrame"]{{border-radius:16px!important;overflow:hidden!important;border:1.5px solid {CI_BORDER}!important;}}

/* ── PROGRESS ─────────────────────────────────────────────────────────────── */
[data-testid="stProgress"]>div>div>div>div{{background:linear-gradient(90deg,{CI_ORANGE},{CI_GREEN})!important;border-radius:999px!important;}}
[data-testid="stProgress"]>div>div>div{{background:#E4D8C8!important;border-radius:999px!important;height:8px!important;}}

/* ── ALERTS ───────────────────────────────────────────────────────────────── */
.stAlert{{border-radius:16px!important;border:none!important;}}
.stSuccess *{{color:#14532d!important;}}
.stInfo *{{color:#1e3a5f!important;}}
.stWarning *{{color:#78350f!important;}}
.stError *{{color:#7f1d1d!important;}}

/* ── SCROLLBAR ────────────────────────────────────────────────────────────── */
::-webkit-scrollbar{{width:6px;height:6px;}}
::-webkit-scrollbar-thumb{{background:linear-gradient(180deg,{CI_ORANGE},{CI_GREEN});border-radius:999px;}}
::-webkit-scrollbar-track{{background:#E4D8C8;}}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# IMPORTS MODULES (avec gestion gracieuse des erreurs)
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_resource(show_spinner=False)
def _charger_modele_pred():
    try:
        from modeles.prediction import predire_un_avis, predire_fichier_csv
        # Test de chargement
        predire_un_avis("test")
        return predire_un_avis, predire_fichier_csv, True
    except Exception as e:
        return None, None, str(e)

predire_un_avis, predire_fichier_csv, _modele_ok = _charger_modele_pred()
MODELE_DISPO = _modele_ok is True

# ══════════════════════════════════════════════════════════════════════════════
# UTILITAIRES
# ══════════════════════════════════════════════════════════════════════════════
MOTS_VIDES = {
    "le","la","les","de","du","des","un","une","et","en","à","au","aux",
    "ce","se","sa","son","ses","je","tu","il","elle","nous","vous","ils",
    "que","qui","ne","pas","plus","par","sur","pour","dans","avec","est",
    "sont","était","ont","the","is","it","in","of","and","a","to","was",
    "very","i","my","me","but","not","as","be","so","its","this",
}

CI_PLT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Plus Jakarta Sans", color=CI_TEXT),
    margin=dict(t=20, b=20, l=20, r=20),
)

def normaliser(label):
    s = str(label).lower().strip()
    if s in ("positif","positive","pos","1","2"):            return "Positif"
    if s in ("negatif","négatif","negative","neg","-1","0"): return "Negatif"
    return "Neutre"

def mots_freq(textes, n=10):
    from collections import Counter
    mots = []
    for t in textes:
        if pd.isna(t): continue
        for w in str(t).lower().split():
            w2 = w.strip(".,!?;:\"'()[]")
            if w2 not in MOTS_VIDES and len(w2) > 2:
                mots.append(w2)
    return Counter(mots).most_common(n)

def kpi_html(cls, bg_ico, ico, val, lbl, sub=""):
    return f"""<div class="kpi {cls}">
        <div class="kpi-ico" style="background:{bg_ico};">{ico}</div>
        <div class="kpi-val">{val}</div>
        <div class="kpi-lbl">{lbl}</div>
        {"<div class='kpi-sub'>"+sub+"</div>" if sub else ""}
    </div>"""

def bar_row(label, val, total, color):
    pct = val/total*100 if total else 0
    return f"""<div style="margin-bottom:12px;">
        <div style="display:flex;justify-content:space-between;margin-bottom:5px;font-size:.85rem;font-weight:700;color:{CI_TEXT};">
            <span>{label}</span><span style="color:{color};">{val:,} ({pct:.1f}%)</span>
        </div>
        <div style="background:#F3E8D4;border-radius:999px;height:9px;">
            <div style="width:{pct:.1f}%;height:9px;border-radius:999px;background:{color};"></div>
        </div></div>"""

def stat_card(ico, val, lbl, color):
    return f"""<div style="background:{CI_CARD};border-radius:16px;padding:20px 22px;
        border:1.5px solid {CI_BORDER};box-shadow:0 2px 12px rgba(28,17,7,.06);text-align:center;">
        <div style="font-size:1.8rem;margin-bottom:8px;">{ico}</div>
        <div style="font-size:1.8rem;font-weight:900;color:{color};line-height:1;">{val}</div>
        <div style="font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:{CI_MUTED};margin-top:4px;">{lbl}</div>
    </div>"""

def section(ico, titre):
    st.markdown(f'<div class="sec"><span class="dot"></span>{ico}&nbsp;{titre}</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
for k in ("resultats_csv","stats","themes_csv","colonne_avis","df_csv_brut","evol","idx_avis","mode_analyse"):
    if k not in st.session_state:
        st.session_state[k] = None

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div style="padding:28px 22px 12px;">
        <div style="display:flex;align-items:center;gap:16px;margin-bottom:20px;">
            <div style="width:56px;height:56px;flex-shrink:0;
                background:linear-gradient(135deg,{CI_ORANGE} 0%,{CI_ORANGE2} 50%,{CI_GREEN} 100%);
                border-radius:18px;display:flex;align-items:center;justify-content:center;font-size:1.7rem;
                box-shadow:0 8px 24px rgba(247,127,0,.5),0 2px 8px rgba(0,0,0,.3);">🇨🇮</div>
            <div>
                <div style="font-size:1.25rem;font-weight:900;color:#F5E8D5!important;
                    letter-spacing:-.4px;line-height:1.2;">SentimentCI</div>
                <div style="font-size:.6rem;color:#9A7A5A!important;font-weight:700;
                    text-transform:uppercase;letter-spacing:.16em;margin-top:3px;">Plateforme IA · NLP & ML</div>
            </div>
        </div>
        <div style="height:4px;border-radius:999px;
            background:linear-gradient(90deg,{CI_ORANGE} 33.3%,rgba(255,255,255,.7) 33.3% 66.6%,{CI_GREEN} 66.6%);
            box-shadow:0 2px 10px rgba(247,127,0,.3);margin-bottom:8px;"></div>
    </div>
    <div style="padding:0 22px;margin-bottom:4px;">
        <span style="font-size:.6rem;text-transform:uppercase;letter-spacing:.18em;
            color:#5A3820!important;font-weight:900;">Navigation</span>
    </div>""", unsafe_allow_html=True)

    page = st.radio("nav", [
        "✦   Analyse manuelle",
        "⊞   Analyse CSV",
        "◈   Comparaison modèles",
        "◉   Rapport stratégique",
        "▲   Évolution temporelle",
    ], label_visibility="collapsed")

    st.markdown(f"""
    <div style="padding:0 16px;margin-top:16px;">
        <div style="height:1px;background:rgba(247,127,0,.18);margin-bottom:16px;"></div>
        {"" if not MODELE_DISPO else f'''<div style="background:rgba(0,154,68,.18);border:1px solid rgba(0,201,88,.35);
            border-radius:14px;padding:14px 16px;margin-bottom:12px;">
            <div style="display:flex;align-items:center;gap:10px;">
                <div style="width:9px;height:9px;border-radius:50%;background:{CI_GREEN};
                    box-shadow:0 0 10px {CI_GREEN2};flex-shrink:0;"></div>
                <div>
                    <div style="font-size:.82rem;font-weight:800;color:#5BFFAB!important;">Modèle opérationnel</div>
                    <div style="font-size:.66rem;color:#4A9968!important;margin-top:1px;">ML · TF-IDF · NLP actif</div>
                </div>
            </div></div>'''}
        {"" if MODELE_DISPO else f'''<div style="background:rgba(220,38,38,.18);border:1px solid rgba(248,113,113,.35);
            border-radius:14px;padding:14px 16px;margin-bottom:12px;">
            <div style="font-size:.82rem;font-weight:800;color:#FCA5A5!important;">⚙️ Modèle non entraîné</div>
            <div style="font-size:.66rem;color:#F87171!important;margin-top:4px;line-height:1.5;">
                python modeles/entrainement.py</div>
        </div>'''}
        <div style="text-align:center;padding-top:8px;">
            <div style="display:inline-flex;align-items:center;gap:8px;background:rgba(247,127,0,.1);
                border-radius:999px;padding:6px 14px;border:1px solid rgba(247,127,0,.2);">
                <span style="font-size:.9rem;">🎓</span>
                <span style="font-size:.62rem;color:#8A6040!important;font-weight:700;line-height:1.5;">
                    Master 2 · NLP & ML<br>
                    <span style="color:#6A4828!important;">Côte d'Ivoire · 2025</span>
                </span>
            </div>
        </div>
    </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — ANALYSE MANUELLE
# ══════════════════════════════════════════════════════════════════════════════
if page == "✦   Analyse manuelle":
    st.markdown(f"""<div class="ci-header">
        <div class="badge">🔍 Analyse en temps réel</div>
        <h1>Analyse Manuelle d'un Avis Client</h1>
        <p>Saisissez n'importe quel avis pour obtenir en un clic sa classification de sentiment, son indice de confiance et le sauvegarder en base de données.</p>
    </div>""", unsafe_allow_html=True)

    col_in, col_guide = st.columns([3, 1], gap="large")

    with col_in:
        st.markdown(f"""<div style="background:#fff;border-radius:22px;padding:30px;
            border:1.5px solid {CI_BORDER};box-shadow:0 4px 24px rgba(26,17,8,.08);">
            <p style="font-weight:900;color:{CI_TEXT};margin:0 0 14px;font-size:.82rem;
               text-transform:uppercase;letter-spacing:.1em;display:flex;align-items:center;gap:8px;">
               <span style="display:inline-block;width:10px;height:10px;border-radius:50%;
                   background:linear-gradient(135deg,{CI_ORANGE},{CI_GREEN});"></span>
               Texte de l'avis à analyser
            </p></div>""", unsafe_allow_html=True)
        avis_texte = st.text_area("avis", placeholder="Rédigez ou collez ici l'avis à analyser…\n\nEx: La livraison était très rapide et le produit correspond parfaitement à la description.", height=170, label_visibility="collapsed", key="textarea_manuel")
        c1b, c2b = st.columns(2)
        with c1b:
            btn_analyser = st.button("🚀  Analyser le sentiment", use_container_width=True, type="primary")
        with c2b:
            sauvegarder = st.checkbox("💾  Sauvegarder en BDD", value=True)

    with col_guide:
        st.markdown(f"""<div style="background:#fff;border-radius:22px;padding:26px;
            border:1.5px solid {CI_BORDER};box-shadow:0 4px 24px rgba(26,17,8,.08);">
            <p style="font-weight:900;color:{CI_TEXT}!important;margin:0 0 18px;font-size:.78rem;
               text-transform:uppercase;letter-spacing:.12em;">Résultats possibles</p>
            <div style="padding:14px 16px;background:linear-gradient(135deg,#F0FDF4,#F5FFF8);
                border-radius:14px;margin-bottom:10px;border:1.5px solid #BBF7D0;
                box-shadow:0 2px 8px rgba(0,154,68,.1);">
                <div style="display:flex;align-items:center;gap:12px;">
                    <span style="font-size:1.8rem;line-height:1;">😊</span>
                    <div><div style="font-weight:900;color:{CI_GREEN}!important;font-size:.92rem;">Positif</div>
                    <div style="color:{CI_MUTED}!important;font-size:.73rem;margin-top:2px;">Avis enthousiaste</div></div>
                </div>
            </div>
            <div style="padding:14px 16px;background:linear-gradient(135deg,#FFF0F0,#FFF5F5);
                border-radius:14px;margin-bottom:10px;border:1.5px solid #FECACA;
                box-shadow:0 2px 8px rgba(220,38,38,.08);">
                <div style="display:flex;align-items:center;gap:12px;">
                    <span style="font-size:1.8rem;line-height:1;">😠</span>
                    <div><div style="font-weight:900;color:#DC2626!important;font-size:.92rem;">Négatif</div>
                    <div style="color:{CI_MUTED}!important;font-size:.73rem;margin-top:2px;">Avis défavorable</div></div>
                </div>
            </div>
            <div style="padding:14px 16px;background:linear-gradient(135deg,#FFF3E0,#FFF8F0);
                border-radius:14px;border:1.5px solid #FFD4A4;
                box-shadow:0 2px 8px rgba(247,127,0,.08);">
                <div style="display:flex;align-items:center;gap:12px;">
                    <span style="font-size:1.8rem;line-height:1;">😐</span>
                    <div><div style="font-weight:900;color:{CI_ORANGE}!important;font-size:.92rem;">Neutre</div>
                    <div style="color:{CI_MUTED}!important;font-size:.73rem;margin-top:2px;">Avis mitigé</div></div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

    if btn_analyser:
        if not avis_texte.strip():
            st.warning("Veuillez saisir un avis avant de lancer l'analyse.")
        elif not MODELE_DISPO:
            st.error("Modèle non disponible. Lancez : `python modeles/entrainement.py`")
        else:
            with st.spinner("Analyse en cours…"):
                res = predire_un_avis(avis_texte)

            label = normaliser(res["sentiment"])
            conf  = res.get("score_confiance")
            CFG = {
                "Positif": {"ico":"😊","color":CI_GREEN, "bg":"#F0FDF4","border":CI_GREEN},
                "Negatif": {"ico":"😠","color":"#DC2626","bg":"#FFF0F0","border":"#DC2626"},
                "Neutre":  {"ico":"😐","color":CI_ORANGE,"bg":"#FFF3E0","border":CI_ORANGE},
            }.get(label, {"ico":"😐","color":CI_GREEN,"bg":"#F0FDF4","border":CI_GREEN})

            section("📊", "Résultat de l'analyse")

            # ── Carte résultat ML ─────────────────────────────────────────
            c_r1, c_r2 = st.columns(2, gap="large")
            with c_r1:
                st.markdown(f"""<div style="background:{CFG['bg']};border:2px solid {CFG['border']};
                    border-radius:20px;padding:28px 30px;
                    box-shadow:0 8px 28px {CFG['color']}28;height:100%;">
                    <div style="font-size:.68rem;font-weight:800;text-transform:uppercase;
                        letter-spacing:.12em;color:{CI_MUTED}!important;margin-bottom:14px;
                        display:flex;align-items:center;gap:8px;">
                        <span style="background:linear-gradient(135deg,{CI_ORANGE},{CI_GREEN});
                            color:#fff;border-radius:999px;padding:2px 10px;font-size:.62rem;">ML</span>
                        Modèle Machine Learning
                    </div>
                    <div style="display:flex;align-items:center;gap:18px;margin-bottom:16px;">
                        <span style="font-size:3.5rem;line-height:1;">{CFG['ico']}</span>
                        <div style="font-size:2.2rem;font-weight:900;color:{CFG['color']}!important;
                            letter-spacing:-.5px;">{label}</div>
                    </div>
                    {"" if not conf else f'''<div style="margin-top:4px;">
                        <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
                            <span style="font-size:.7rem;font-weight:700;color:{CI_MUTED}!important;">Confiance</span>
                            <span style="font-size:.9rem;font-weight:900;color:{CFG['color']}!important;">{conf:.1f}%</span>
                        </div>
                        <div style="background:#E4D8C8;border-radius:999px;height:9px;overflow:hidden;">
                            <div style="width:{conf:.0f}%;height:9px;border-radius:999px;
                                background:{CFG['color']};"></div>
                        </div></div>'''}
                </div>""", unsafe_allow_html=True)

            with c_r2:
                st.markdown(f"""<div style="background:#F5F3FF;border:2px solid #C4B5FD;
                    border-radius:20px;padding:28px 30px;
                    box-shadow:0 8px 28px rgba(139,92,246,.15);height:100%;">
                    <div style="font-size:.68rem;font-weight:800;text-transform:uppercase;
                        letter-spacing:.12em;color:#7C3AED!important;margin-bottom:14px;
                        display:flex;align-items:center;gap:8px;">
                        <span style="background:linear-gradient(135deg,#7C3AED,#A78BFA);
                            color:#fff;border-radius:999px;padding:2px 10px;font-size:.62rem;">BERT</span>
                        CamemBERT · Transformers
                    </div>
                    <div style="display:flex;align-items:center;gap:12px;color:#6D28D9!important;
                        font-size:.88rem;font-weight:600;">
                        <span style="font-size:1.5rem;">🤖</span>
                        Cliquez sur le bouton ci-dessous pour analyser avec CamemBERT
                    </div>
                </div>""", unsafe_allow_html=True)

            if sauvegarder:
                try:
                    from database.db import sauvegarder_avis as _sav
                    _sav(avis_texte, label, conf, "dashboard")
                    st.success("✅ Avis sauvegardé en base de données.")
                except Exception as e:
                    st.warning(f"Sauvegarde BDD : {e}")

            # ── Bouton CamemBERT ──────────────────────────────────────────
            st.markdown("<br>", unsafe_allow_html=True)
            section("🤖", "Analyse avec CamemBERT (Transformers)")
            st.markdown(f"""<div style="background:#F5F3FF;border:1.5px solid #C4B5FD;border-radius:16px;
                padding:16px 20px;margin-bottom:16px;display:flex;align-items:center;gap:14px;">
                <span style="font-size:1.8rem;">🧠</span>
                <div>
                    <div style="font-weight:800;color:#7C3AED!important;font-size:.9rem;">
                        Modèle : cmarkea/distilcamembert-base-sentiment</div>
                    <div style="font-size:.76rem;color:#8B5CF6!important;margin-top:2px;">
                        Transformers · Fine-tuné sur des avis FR · Chargement ~5s au premier lancement</div>
                </div>
            </div>""", unsafe_allow_html=True)

            btn_bert = st.button("🤖  Analyser avec CamemBERT", use_container_width=True)
            if btn_bert:
                with st.spinner("Chargement CamemBERT et analyse en cours…"):
                    try:
                        from ia_avancee.bert_sentiment import predire_bert
                        res_bert = predire_bert(avis_texte)
                        lbl_bert  = res_bert["sentiment"]
                        conf_bert = res_bert["confiance"]
                        CFG_B = {
                            "Positif": {"ico":"😊","color":CI_ORANGE},
                            "Negatif": {"ico":"😠","color":"#DC2626"},
                            "Neutre":  {"ico":"😐","color":CI_GREEN},
                        }.get(lbl_bert, {"ico":"😐","color":CI_GREEN})

                        accord = "✅ Accord" if lbl_bert == label else "⚡ Désaccord"
                        accord_color = CI_GREEN if lbl_bert == label else CI_ORANGE

                        cb1, cb2, cb3 = st.columns(3, gap="medium")
                        cb1.markdown(f"""<div style="background:#fff;border-radius:18px;padding:22px;
                            border:2px solid #C4B5FD;box-shadow:0 4px 18px rgba(139,92,246,.12);text-align:center;">
                            <div style="font-size:.68rem;font-weight:800;text-transform:uppercase;
                                letter-spacing:.1em;color:#8B5CF6!important;margin-bottom:10px;">CamemBERT</div>
                            <div style="font-size:2.8rem;line-height:1;margin-bottom:8px;">{CFG_B['ico']}</div>
                            <div style="font-size:1.5rem;font-weight:900;color:{CFG_B['color']}!important;">{lbl_bert}</div>
                        </div>""", unsafe_allow_html=True)
                        cb2.markdown(f"""<div style="background:#fff;border-radius:18px;padding:22px;
                            border:1.5px solid {CI_BORDER};text-align:center;">
                            <div style="font-size:.68rem;font-weight:800;text-transform:uppercase;
                                letter-spacing:.1em;color:{CI_MUTED}!important;margin-bottom:10px;">Confiance BERT</div>
                            <div style="font-size:2.4rem;font-weight:900;color:#7C3AED!important;
                                line-height:1;letter-spacing:-1px;">{conf_bert:.1f}<span style="font-size:1rem;">%</span></div>
                            <div style="background:#E4D8C8;border-radius:999px;height:8px;margin-top:12px;overflow:hidden;">
                                <div style="width:{conf_bert:.0f}%;height:8px;border-radius:999px;
                                    background:linear-gradient(90deg,#7C3AED,#A78BFA);"></div>
                            </div>
                        </div>""", unsafe_allow_html=True)
                        cb3.markdown(f"""<div style="background:#fff;border-radius:18px;padding:22px;
                            border:1.5px solid {CI_BORDER};text-align:center;">
                            <div style="font-size:.68rem;font-weight:800;text-transform:uppercase;
                                letter-spacing:.1em;color:{CI_MUTED}!important;margin-bottom:10px;">ML vs BERT</div>
                            <div style="font-size:1.6rem;font-weight:900;color:{accord_color}!important;
                                margin-bottom:6px;">{accord}</div>
                            <div style="font-size:.75rem;color:{CI_MUTED}!important;">
                                ML : <b style="color:{CFG['color']};">{label}</b>
                                &nbsp;·&nbsp;
                                BERT : <b style="color:{CFG_B['color']};">{lbl_bert}</b>
                            </div>
                        </div>""", unsafe_allow_html=True)
                    except Exception as e:
                        st.error(f"Erreur CamemBERT : {e}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — ANALYSE CSV
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⊞   Analyse CSV":
    st.markdown(f"""<div class="ci-header">
        <div class="badge">📂 Traitement en masse</div>
        <h1>Analyse par Fichier CSV</h1>
        <p>Importez votre fichier d'avis pour une analyse complète : sentiment, thèmes LDA et recommandations</p>
    </div>""", unsafe_allow_html=True)

    if not MODELE_DISPO:
        st.error("Modèle non disponible. Lancez : `python modeles/entrainement.py`")
        st.stop()

    col_up, col_tip = st.columns([3, 1], gap="large")
    with col_up:
        fichier = st.file_uploader("Importer un fichier CSV", type=["csv"])
    with col_tip:
        st.markdown(f"""<div style="background:#FFF8F0;border:1.5px solid #FFD4A3;border-radius:14px;padding:16px 18px;margin-top:28px;">
            <p style="font-weight:800;color:{CI_ORANGE};margin:0 0 6px;font-size:.82rem;">💡 Format attendu</p>
            <p style="color:{CI_MUTED};font-size:.78rem;margin:0;line-height:1.6;">CSV avec une colonne de textes.<br>Encodage <b>UTF-8</b> recommandé.</p>
        </div>""", unsafe_allow_html=True)

    if fichier:
        try:
            if st.session_state.get("df_csv_brut") is not None and st.session_state["resultats_csv"] is not None:
                df_brut = st.session_state["df_csv_brut"]
            else:
                df_brut = pd.read_csv(fichier)
            st.success(f"✅ Fichier chargé — **{len(df_brut):,} lignes** · **{len(df_brut.columns)} colonnes**")

            # ── Sélection intelligente de la colonne texte ────────────────
            _EXCLUSIONS = {"id","url","image","img","photo","avatar","link","href","uid","uuid","key","hash","token"}
            def _est_colonne_texte(nom: str) -> bool:
                n = nom.lower()
                if any(n == ex or n.endswith(ex) or n.endswith("_" + ex) for ex in _EXCLUSIONS):
                    return False
                mots_cles = ["content","text","avis","review","comment","message","body","description","feedback"]
                return any(k == n or n.startswith(k) or n.endswith(k) for k in mots_cles)
            cols_texte_prioritaires = [c for c in df_brut.columns if _est_colonne_texte(c)]
            idx_default = df_brut.columns.tolist().index(cols_texte_prioritaires[0]) if cols_texte_prioritaires else 0

            col_sel, col_mode = st.columns([2, 1], gap="large")
            with col_sel:
                colonne = st.selectbox("Colonne contenant les avis", df_brut.columns.tolist(), index=idx_default)
            with col_mode:
                mode_analyse = st.radio("Mode d'analyse", ["⚡ En groupe", "🔍 Avis par avis"], horizontal=True)

            # ── Aperçu de la colonne sélectionnée ────────────────────────
            apercu = df_brut[colonne].dropna().astype(str).head(3).tolist()
            st.markdown(f"""<div style="background:#FFF8F0;border:1px solid #FFD4A3;border-radius:12px;
                padding:12px 16px;margin-bottom:12px;">
                <p style="font-weight:700;color:{CI_ORANGE};font-size:.78rem;margin:0 0 8px;
                   text-transform:uppercase;letter-spacing:.06em;">Aperçu de la colonne sélectionnée</p>
                {"".join(f'<p style="font-size:.82rem;color:{CI_TEXT};margin:3px 0;padding:4px 8px;background:#fff;border-radius:6px;border-left:3px solid {CI_ORANGE};">· {v[:120]}{"…" if len(v)>120 else ""}</p>' for v in apercu)}
            </div>""", unsafe_allow_html=True)

            lancer = st.button("🚀  Lancer l'analyse", use_container_width=True, type="primary")

            if lancer:
                import pickle
                from nlp.nettoyage import nettoyer_texte

                vect_path = os.path.join(ROOT, "vectorizer.pkl")
                mod_path  = os.path.join(ROOT, "modele_sentiment.pkl")
                with open(vect_path, "rb") as f: _vec = pickle.load(f)
                with open(mod_path,  "rb") as f: _mod = pickle.load(f)

                df_a = df_brut.copy().dropna(subset=[colonne]).reset_index(drop=True)
                df_a[colonne] = df_a[colonne].astype(str)

                barre = st.progress(0, text="Nettoyage NLP en cours…")
                propres = [nettoyer_texte(t) for t in df_a[colonne]]
                barre.progress(40, text="Vectorisation TF-IDF…")
                vects = _vec.transform(propres)
                barre.progress(65, text="Prédiction des sentiments…")
                preds = _mod.predict(vects)
                df_a["Sentiment"] = [normaliser(p) for p in preds]
                if hasattr(_mod, "predict_proba"):
                    pr = _mod.predict_proba(vects)
                    df_a["Confiance (%)"] = (pr.max(axis=1)*100).round(1)
                barre.progress(85, text="Extraction des thèmes LDA…")
                try:
                    from nlp.themes import extraire_themes
                    themes = extraire_themes(propres, nb_themes=5)
                except Exception:
                    themes = []
                barre.progress(100, text="Analyse terminée !")

                counts = df_a["Sentiment"].value_counts()
                total  = len(df_a)
                pos    = int(counts.get("Positif", 0))
                neg    = int(counts.get("Negatif", 0))
                neu    = int(counts.get("Neutre",  0))
                sat    = pos/total*100 if total else 0.0

                st.session_state.update({
                    "resultats_csv": df_a, "colonne_avis": colonne,
                    "themes_csv": themes, "df_csv_brut": df_brut,
                    "idx_avis": 0,
                    "stats": {"total":total,"positifs":pos,"negatifs":neg,"neutres":neu,"satisfaction":sat},
                    "mode_analyse": mode_analyse,
                })

            if st.session_state["resultats_csv"] is not None:
                df_res  = st.session_state["resultats_csv"]
                s       = st.session_state["stats"]
                col_av  = st.session_state["colonne_avis"]
                themes  = st.session_state["themes_csv"] or []
                sat     = s["satisfaction"]
                total   = s["total"]
                sat_c   = CI_GREEN if sat>=70 else (CI_ORANGE if sat>=50 else "#DC2626")

                # ══ NOTE distribution ══════════════════════════════════════
                if s["positifs"] / total > 0.6:
                    st.markdown(f"""<div style="background:#FFF8F0;border:1px solid #FFD4A3;border-radius:12px;
                        padding:12px 18px;margin-bottom:8px;display:flex;gap:12px;align-items:center;">
                        <span style="font-size:1.4rem;">ℹ️</span>
                        <p style="font-size:.82rem;color:{CI_TEXT};margin:0;line-height:1.6;">
                        <b>Pourquoi autant de positifs ?</b> Les avis Google Play sont naturellement majoritairement positifs
                        (les utilisateurs satisfaits notent 4-5★). C'est le reflet réel des données, pas un bug du modèle.
                        </p></div>""", unsafe_allow_html=True)

                # ══ MODE AVIS PAR AVIS ══════════════════════════════════════
                _mode = st.session_state.get("mode_analyse", mode_analyse)
                if _mode == "🔍 Avis par avis":
                    section("🔍", f"Navigation avis par avis — {total:,} avis analysés")
                    idx = st.session_state.get("idx_avis", 0) or 0
                    idx = max(0, min(idx, total - 1))

                    # ── Barre de navigation ──────────────────────────────
                    st.markdown(f"""<div style="background:#fff;border-radius:18px;padding:18px 22px;
                        border:1.5px solid {CI_BORDER};box-shadow:0 2px 12px rgba(26,17,8,.06);
                        margin-bottom:4px;">
                        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
                            <span style="font-size:.72rem;font-weight:800;text-transform:uppercase;
                                letter-spacing:.1em;color:{CI_MUTED};">Naviguer dans les avis</span>
                            <span style="background:linear-gradient(135deg,{CI_ORANGE},{CI_GREEN});
                                color:#fff;border-radius:999px;padding:4px 14px;font-size:.75rem;font-weight:800;">
                                {idx+1} / {total:,}
                            </span>
                        </div>""", unsafe_allow_html=True)

                    nav1, nav2, nav3, nav4, nav5 = st.columns([1,1,4,1,1])
                    with nav1:
                        if st.button("⏮", use_container_width=True, help="Premier avis", key="nav_first"):
                            st.session_state["idx_avis"] = 0
                    with nav2:
                        if st.button("◀", use_container_width=True, help="Avis précédent", key="nav_prev"):
                            st.session_state["idx_avis"] = max(0, idx - 1)
                    with nav3:
                        new_idx = st.slider("", 1, total, idx+1, label_visibility="collapsed", key="slider_avis") - 1
                        if new_idx != idx:
                            st.session_state["idx_avis"] = new_idx
                    with nav4:
                        if st.button("▶", use_container_width=True, help="Avis suivant", key="nav_next"):
                            st.session_state["idx_avis"] = min(total - 1, idx + 1)
                    with nav5:
                        if st.button("⏭", use_container_width=True, help="Dernier avis", key="nav_last"):
                            st.session_state["idx_avis"] = total - 1

                    # ── Carte de l'avis ──────────────────────────────────
                    # Relire idx depuis session_state (mis à jour par les boutons ci-dessus)
                    idx = st.session_state.get("idx_avis", 0) or 0
                    idx = max(0, min(idx, total - 1))
                    row = df_res.iloc[idx]
                    lbl = row["Sentiment"]
                    conf = row.get("Confiance (%)", None)
                    CFG2 = {
                        "Positif": {"ico":"😊","color":CI_GREEN, "bg":"linear-gradient(135deg,#F0FDF4,#F5FFF8)","border":CI_GREEN},
                        "Negatif": {"ico":"😠","color":"#DC2626","bg":"linear-gradient(135deg,#FFF0F0,#FFF5F5)","border":"#DC2626"},
                        "Neutre":  {"ico":"😐","color":CI_ORANGE,"bg":"linear-gradient(135deg,#FFF3E0,#FFF8F0)","border":CI_ORANGE},
                    }.get(lbl, {"ico":"😐","color":CI_GREEN,"bg":"linear-gradient(135deg,#F0FDF4,#F5FFF8)","border":CI_GREEN})

                    st.markdown("<br>", unsafe_allow_html=True)
                    ca, cb = st.columns([3, 2], gap="large")
                    with ca:
                        texte_avis = str(row[col_av])
                        st.markdown(f"""<div style="background:#fff;border-radius:20px;padding:28px 30px;
                            border:1.5px solid {CI_BORDER};box-shadow:0 4px 20px rgba(26,17,8,.07);height:100%;">
                            <div style="display:flex;align-items:center;gap:10px;margin-bottom:16px;">
                                <div style="width:4px;height:28px;border-radius:4px;
                                    background:linear-gradient(180deg,{CI_ORANGE},{CI_GREEN});"></div>
                                <span style="font-size:.72rem;font-weight:800;text-transform:uppercase;
                                    letter-spacing:.1em;color:{CI_MUTED};">Texte de l'avis</span>
                            </div>
                            <p style="font-size:.98rem;color:{CI_TEXT}!important;line-height:1.75;margin:0;
                               font-style:italic;">&ldquo;{texte_avis[:400]}{"…" if len(texte_avis)>400 else ""}&rdquo;</p>
                        </div>""", unsafe_allow_html=True)
                    with cb:
                        conf_bar = f"""<div style="margin-top:16px;">
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                                <span style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                                    letter-spacing:.08em;color:{CI_MUTED}!important;">Confiance</span>
                                <span style="font-size:1rem;font-weight:900;color:{CFG2['color']}!important;">{round(conf,1)}%</span>
                            </div>
                            <div style="background:#E4D8C8;border-radius:999px;height:10px;overflow:hidden;">
                                <div style="width:{round(conf)}%;height:10px;border-radius:999px;
                                    background:{CFG2['color']};transition:width .4s;"></div>
                            </div></div>""" if conf is not None else ""
                        st.markdown(f"""<div style="background:{CFG2['bg']};border-radius:20px;padding:30px 24px;
                            border:2px solid {CFG2['border']}55;box-shadow:0 8px 28px {CFG2['color']}20;
                            text-align:center;height:100%;">
                            <div style="font-size:3.5rem;line-height:1;margin-bottom:14px;">{CFG2['ico']}</div>
                            <div style="font-size:1.7rem;font-weight:900;color:{CFG2['color']}!important;
                                letter-spacing:-.5px;margin-bottom:6px;">{lbl}</div>
                            <div style="font-size:.7rem;font-weight:800;text-transform:uppercase;
                                letter-spacing:.1em;color:{CI_MUTED}!important;">Sentiment prédit</div>
                            {conf_bar}
                        </div>""", unsafe_allow_html=True)

                    # Autres colonnes disponibles
                    autres_cols = [c for c in df_res.columns if c not in [col_av, "Sentiment", "Confiance (%)"]]
                    if autres_cols:
                        st.markdown("<br>", unsafe_allow_html=True)
                        with st.expander("📋 Autres informations de cet avis"):
                            cols_info = st.columns(min(len(autres_cols[:6]), 3))
                            for i, col_info in enumerate(autres_cols[:6]):
                                val = row.get(col_info, "—")
                                cols_info[i % 3].markdown(f"""<div style="background:#fff;border-radius:12px;
                                    padding:12px 14px;border:1px solid {CI_BORDER};margin-bottom:8px;">
                                    <div style="font-size:.68rem;font-weight:800;text-transform:uppercase;
                                        color:{CI_MUTED}!important;letter-spacing:.08em;margin-bottom:4px;">{col_info}</div>
                                    <div style="font-size:.88rem;color:{CI_TEXT}!important;font-weight:600;">{str(val)[:80]}</div>
                                </div>""", unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    section("📊", "Résumé global")

                section("📊", "Tableau de bord des résultats")
                c1,c2,c3,c4 = st.columns(4, gap="medium")
                c1.markdown(kpi_html("o","#FFF3E0","📋",f"{total:,}","Total analysés"), unsafe_allow_html=True)
                c2.markdown(kpi_html("g","#F0FDF4","😊",f"{s['positifs']:,}","Positifs",f"{s['positifs']/total*100:.1f}% du total"), unsafe_allow_html=True)
                c3.markdown(kpi_html("r","#FFF0F0","😠",f"{s['negatifs']:,}","Négatifs",f"{s['negatifs']/total*100:.1f}% du total"), unsafe_allow_html=True)
                c4.markdown(kpi_html("o","#FFF3E0","😐",f"{s['neutres']:,}","Neutres",f"{s['neutres']/total*100:.1f}% du total"), unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                col_sat, col_bars = st.columns([1,2], gap="large")
                with col_sat:
                    st.markdown(f"""<div style="background:{CI_CARD};border-radius:18px;padding:26px;border:1.5px solid {CI_BORDER};text-align:center;box-shadow:0 4px 20px rgba(28,17,7,.07);">
                        <div style="font-size:.7rem;font-weight:800;text-transform:uppercase;letter-spacing:.1em;color:{CI_MUTED};margin-bottom:12px;">Score de satisfaction</div>
                        <div style="font-size:3.8rem;font-weight:900;color:{sat_c};line-height:1;letter-spacing:-2px;">{sat:.1f}<span style="font-size:1.6rem;">%</span></div>
                        <div style="margin:14px 0 6px;background:#F3E8D4;border-radius:999px;height:12px;overflow:hidden;">
                            <div style="width:{sat:.1f}%;height:12px;border-radius:999px;background:linear-gradient(90deg,{CI_ORANGE},{CI_GREEN});"></div>
                        </div>
                        <div style="font-size:.85rem;font-weight:800;color:{sat_c};">{"Excellente" if sat>=70 else ("Correcte" if sat>=50 else "Critique")}</div>
                    </div>""", unsafe_allow_html=True)
                with col_bars:
                    st.markdown(f"""<div style="background:{CI_CARD};border-radius:18px;padding:26px;border:1.5px solid {CI_BORDER};box-shadow:0 4px 20px rgba(28,17,7,.06);">
                        <p style="font-weight:800;font-size:.82rem;text-transform:uppercase;letter-spacing:.07em;color:{CI_TEXT};margin:0 0 18px;">Répartition détaillée</p>
                        {bar_row("😊  Positifs",s['positifs'],total,CI_GREEN)}
                        {bar_row("😠  Négatifs",s['negatifs'],total,"#DC2626")}
                        {bar_row("😐  Neutres", s['neutres'], total,CI_ORANGE)}
                    </div>""", unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                section("📈", "Visualisations")

                cg1, cg2 = st.columns(2, gap="large")
                with cg1:
                    st.markdown('<div style="font-size:.8rem;font-weight:900;color:'+CI_TEXT+';text-transform:uppercase;letter-spacing:.09em;margin-bottom:8px;">Répartition des sentiments</div>', unsafe_allow_html=True)
                    fig_p = go.Figure(go.Pie(
                        labels=["Positif","Negatif","Neutre"],
                        values=[s["positifs"],s["negatifs"],s["neutres"]],
                        marker=dict(colors=[CI_GREEN,"#DC2626",CI_ORANGE],line=dict(color="#FFF",width=3)),
                        textinfo="percent+label", textfont=dict(size=13),
                        hole=0.5, hovertemplate="<b>%{label}</b><br>%{value:,} avis · %{percent}<extra></extra>",
                    ))
                    fig_p.add_annotation(text=f"<b>{total:,}</b><br>avis",x=0.5,y=0.5,showarrow=False,font=dict(size=14,color=CI_TEXT))
                    fig_p.update_layout(**CI_PLT, showlegend=True,
                        legend=dict(orientation="h",yanchor="bottom",y=-0.18,xanchor="center",x=0.5))
                    st.plotly_chart(fig_p, use_container_width=True)

                with cg2:
                    neg_txt = df_res[df_res["Sentiment"]=="Negatif"][col_av]
                    if len(neg_txt) == 0:
                        st.info("Aucun avis négatif détecté.")
                    else:
                        mots = mots_freq(neg_txt, 10)
                        if mots:
                            dm = pd.DataFrame(mots, columns=["Mot","Fréquence"])
                            fig_b = go.Figure(go.Bar(
                                x=dm["Fréquence"], y=dm["Mot"], orientation="h",
                                marker=dict(color=dm["Fréquence"],colorscale=[[0,"#FFDBA4"],[0.5,CI_ORANGE],[1,"#C05000"]],showscale=False),
                                hovertemplate="<b>%{y}</b> : %{x}<extra></extra>",
                            ))
                            fig_b.update_layout(**CI_PLT,
                                yaxis=dict(autorange="reversed",tickfont=dict(size=12),gridcolor="#F3E8D4"),
                                xaxis=dict(title="Occurrences",gridcolor="#F3E8D4"),bargap=0.35)
                            st.plotly_chart(fig_b, use_container_width=True)

                # ── Nuage de mots (treemap interactif) ───────────────────
                st.markdown("<br>", unsafe_allow_html=True)
                section("☁️", "Nuage de mots interactif par sentiment")
                _sentiment_wc = st.radio("Sentiment à visualiser", ["Positif", "Negatif", "Neutre"], horizontal=True, key="wc_sent")
                _clr_wc = {
                    "Positif": [[0,"#D1FAE5"],[0.4,CI_GREEN],[1,"#064E3B"]],
                    "Negatif": [[0,"#FEE2E2"],[0.4,"#EF4444"],[1,"#7F1D1D"]],
                    "Neutre":  [[0,"#FFE8C4"],[0.4,CI_ORANGE],[1,"#7C2D00"]],
                }[_sentiment_wc]
                _txt_wc = df_res[df_res["Sentiment"]==_sentiment_wc][col_av]
                if len(_txt_wc) == 0:
                    st.info(f"Aucun avis {_sentiment_wc} détecté.")
                else:
                    _mots_wc = mots_freq(_txt_wc, 40)
                    if _mots_wc:
                        _df_wc = pd.DataFrame(_mots_wc, columns=["Mot","Freq"])
                        # Treemap plotly = nuage de mots premium
                        fig_wc = go.Figure(go.Treemap(
                            labels=_df_wc["Mot"],
                            values=_df_wc["Freq"],
                            parents=[""] * len(_df_wc),
                            textinfo="label+value",
                            hovertemplate="<b>%{label}</b><br>%{value} occurrences<extra></extra>",
                            marker=dict(
                                colors=_df_wc["Freq"],
                                colorscale=_clr_wc,
                                showscale=False,
                                line=dict(width=2, color="#fff"),
                            ),
                            textfont=dict(size=14, family="Plus Jakarta Sans"),
                        ))
                        fig_wc.update_layout(**{**CI_PLT, "margin": dict(t=10,b=10,l=10,r=10)}, height=380)
                        st.plotly_chart(fig_wc, use_container_width=True)

                # ── Thèmes LDA ────────────────────────────────────────────
                if themes:
                    section("🔍", "Thèmes extraits (LDA)")
                    cols_t = st.columns(min(len(themes), 5), gap="medium")
                    for i, (t, col_t) in enumerate(zip(themes[:5], cols_t)):
                        col_t.markdown(f"""<div style="background:{CI_CARD};border-radius:16px;padding:18px;
                            border:1.5px solid {CI_BORDER};box-shadow:0 2px 12px rgba(28,17,7,.06);height:100%;">
                            <div style="display:inline-block;background:linear-gradient(135deg,{CI_ORANGE},{CI_GREEN});
                                color:#fff;border-radius:999px;padding:3px 12px;font-size:.7rem;font-weight:800;margin-bottom:10px;">
                                Thème {t['id']}
                            </div>
                            <div style="font-weight:800;color:{CI_TEXT};font-size:.9rem;margin-bottom:6px;">{t['categorie']}</div>
                            <div style="font-size:.75rem;color:{CI_MUTED};line-height:1.7;">{' · '.join(t['mots_cles'][:6])}</div>
                        </div>""", unsafe_allow_html=True)

                    # ── Sentiment par thème ───────────────────────────────
                    st.markdown("<br>", unsafe_allow_html=True)
                    section("🎨", "Sentiment par thème")
                    try:
                        from sklearn.decomposition import LatentDirichletAllocation
                        from sklearn.feature_extraction.text import CountVectorizer as _CV2
                        from nlp.nettoyage import nettoyer_texte as _ntt
                        _propres2 = [_ntt(str(t2)) for t2 in df_res[col_av]]
                        _cv2 = _CV2(max_features=3000, min_df=2, max_df=0.95)
                        _X2  = _cv2.fit_transform([p for p in _propres2 if p.strip()] or ["texte"])
                        _lda2 = LatentDirichletAllocation(n_components=min(5,len(themes)), random_state=42, max_iter=10, learning_method="online")
                        _lda2.fit(_X2)
                        _valid_idx = [i for i, p in enumerate(_propres2) if p.strip()]
                        _doc_topics = _lda2.transform(_cv2.transform([_propres2[i] for i in _valid_idx]))
                        _assigned = _doc_topics.argmax(axis=1)
                        _sents = df_res["Sentiment"].iloc[_valid_idx].values

                        _theme_names = [themes[i]["categorie"] if i < len(themes) else f"Thème {i+1}" for i in range(min(5,len(themes)))]
                        _rows_t = []
                        for _ti, _tn in enumerate(_theme_names):
                            _mask = _assigned == _ti
                            _n_tot = int(_mask.sum())
                            if _n_tot == 0: continue
                            _sents_t = _sents[_mask]
                            _rows_t.append({
                                "Thème": _tn,
                                "Positif": int((_sents_t=="Positif").sum()),
                                "Negatif": int((_sents_t=="Negatif").sum()),
                                "Neutre":  int((_sents_t=="Neutre").sum()),
                                "Total":   _n_tot,
                            })
                        if _rows_t:
                            _df_t = pd.DataFrame(_rows_t)
                            fig_th = go.Figure()
                            for _sc, _color, _lbl in [("Positif",CI_GREEN,"Positifs"),("Negatif","#DC2626","Négatifs"),("Neutre",CI_ORANGE,"Neutres")]:
                                fig_th.add_trace(go.Bar(
                                    name=_lbl, x=_df_t["Thème"], y=_df_t[_sc],
                                    marker_color=_color,
                                    hovertemplate=f"<b>%{{x}}</b><br>{_lbl}: %{{y}}<extra></extra>",
                                ))
                            fig_th.update_layout(**CI_PLT, barmode="stack", height=360,
                                yaxis=dict(title="Nombre d'avis", gridcolor="#F3E8D4"),
                                xaxis=dict(gridcolor="rgba(0,0,0,0)"),
                                legend=dict(orientation="h", yanchor="bottom", y=-0.28, xanchor="center", x=0.5),
                                bargap=0.28)
                            st.markdown('<p style="font-size:.8rem;font-weight:900;color:#1A1108;text-transform:uppercase;letter-spacing:.09em;margin-bottom:8px;">Distribution des sentiments par thème</p>', unsafe_allow_html=True)
                            st.plotly_chart(fig_th, use_container_width=True)
                    except Exception as _e_th:
                        st.info(f"Sentiment par thème : {_e_th}")

                section("📋", "Tableau des résultats")
                cf, _ = st.columns([1, 2])
                with cf:
                    filtre = st.selectbox("Filtrer par sentiment",["Tous","Positif","Negatif","Neutre"])
                df_aff = df_res if filtre=="Tous" else df_res[df_res["Sentiment"]==filtre]
                st.markdown(f'<p style="font-size:.8rem;color:{CI_MUTED};margin-bottom:8px;"><b>{len(df_aff):,}</b> avis affichés</p>', unsafe_allow_html=True)
                st.dataframe(df_aff, use_container_width=True, height=280)
                # ── Afficher tous les avis par catégorie ─────────────────────
                st.markdown("<br>", unsafe_allow_html=True)
                section("📂", "Tous les avis par catégorie")
                _tab_pos, _tab_neg, _tab_neu = st.tabs([
                    f"😊 Positifs ({s['positifs']:,})",
                    f"😠 Négatifs ({s['negatifs']:,})",
                    f"😐 Neutres ({s['neutres']:,})",
                ])
                _cols_afficher = [col_av, "Sentiment"] + (["Confiance (%)"] if "Confiance (%)" in df_res.columns else [])
                with _tab_pos:
                    _df_pos = df_res[df_res["Sentiment"]=="Positif"][_cols_afficher].reset_index(drop=True)
                    if len(_df_pos) == 0:
                        st.info("Aucun avis positif.")
                    else:
                        st.markdown(f'<p style="font-size:.8rem;color:{CI_MUTED};"><b>{len(_df_pos):,}</b> avis positifs</p>', unsafe_allow_html=True)
                        st.dataframe(_df_pos, use_container_width=True, height=min(400, 40+len(_df_pos)*35))
                        st.download_button("⬇️ Télécharger les avis positifs",
                            _df_pos.to_csv(index=False).encode("utf-8"),
                            "avis_positifs.csv", "text/csv", key="dl_pos")
                with _tab_neg:
                    _df_neg = df_res[df_res["Sentiment"]=="Negatif"][_cols_afficher].reset_index(drop=True)
                    if len(_df_neg) == 0:
                        st.info("Aucun avis négatif.")
                    else:
                        st.markdown(f'<p style="font-size:.8rem;color:{CI_MUTED};"><b>{len(_df_neg):,}</b> avis négatifs</p>', unsafe_allow_html=True)
                        st.dataframe(_df_neg, use_container_width=True, height=min(400, 40+len(_df_neg)*35))
                        st.download_button("⬇️ Télécharger les avis négatifs",
                            _df_neg.to_csv(index=False).encode("utf-8"),
                            "avis_negatifs.csv", "text/csv", key="dl_neg")
                with _tab_neu:
                    _df_neu = df_res[df_res["Sentiment"]=="Neutre"][_cols_afficher].reset_index(drop=True)
                    if len(_df_neu) == 0:
                        st.info("Aucun avis neutre.")
                    else:
                        st.markdown(f'<p style="font-size:.8rem;color:{CI_MUTED};"><b>{len(_df_neu):,}</b> avis neutres</p>', unsafe_allow_html=True)
                        st.dataframe(_df_neu, use_container_width=True, height=min(400, 40+len(_df_neu)*35))
                        st.download_button("⬇️ Télécharger les avis neutres",
                            _df_neu.to_csv(index=False).encode("utf-8"),
                            "avis_neutres.csv", "text/csv", key="dl_neu")

                st.markdown("<br>", unsafe_allow_html=True)
                st.download_button("⬇️  Télécharger les résultats (CSV)",
                    df_res.to_csv(index=False).encode("utf-8"),
                    "resultats_sentiments.csv","text/csv",use_container_width=True)

        except Exception as e:
            st.error(f"Erreur : {e}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — COMPARAISON MODÈLES
# ══════════════════════════════════════════════════════════════════════════════
elif page == "◈   Comparaison modèles":
    st.markdown(f"""<div class="ci-header">
        <div class="badge">🏆 Benchmark ML</div>
        <h1>Comparaison des Modèles</h1>
        <p>Performances comparées des algorithmes entraînés sur le dataset</p>
    </div>""", unsafe_allow_html=True)

    results_path  = os.path.join(ROOT, "resultats_modeles.json")
    bert_path     = os.path.join(ROOT, "bert_resultats.json")
    feat_imp_path = os.path.join(ROOT, "feature_importance.json")
    cv_path       = os.path.join(ROOT, "cv_scores.json")

    if not os.path.exists(results_path):
        st.markdown(f"""<div style="background:{CI_CARD};border:2px dashed #FFD4A3;border-radius:20px;padding:60px 40px;text-align:center;">
            <span style="font-size:3rem;">⚙️</span>
            <h3 style="color:{CI_TEXT};margin:16px 0 8px;">Aucun résultat disponible</h3>
            <p style="color:{CI_MUTED};">Lancez l'entraînement : <code>python modeles/entrainement.py</code></p>
        </div>""", unsafe_allow_html=True)
    else:
        with open(results_path, encoding="utf-8") as f:
            data = json.load(f)

        modeles_data = [d for d in data if "nom" in d]
        meilleur = next((d.get("meilleur_modele","") for d in data if "meilleur_modele" in d), "")

        # ── Tableau avec CV si disponible ────────────────────────────────
        section("📊", "Tableau des performances")
        cv_data = {}
        if os.path.exists(cv_path):
            with open(cv_path, encoding="utf-8") as f:
                cv_raw = json.load(f)
            cv_data = {r["nom"]: r for r in cv_raw if "nom" in r}

        rows_perf = []
        for d in modeles_data:
            row = {
                "Modèle":    d["nom"],
                "Accuracy":  f"{d['accuracy']*100:.2f}%",
                "Precision": f"{d['precision']*100:.2f}%",
                "Recall":    f"{d['recall']*100:.2f}%",
                "F1-score":  f"{d['f1_score']*100:.2f}%",
                "Durée (s)": d["duree_sec"],
                "Statut":    "🏆 Meilleur" if d["nom"]==meilleur else "",
            }
            if d["nom"] in cv_data:
                cv = cv_data[d["nom"]]
                row["CV F1 moyen"] = f"{cv.get('cv_f1_mean',0)*100:.2f}%"
                row["CV ± std"]    = f"±{cv.get('cv_f1_std',0)*100:.2f}%"
            rows_perf.append(row)
        df_perf = pd.DataFrame(rows_perf)
        st.dataframe(df_perf, use_container_width=True, hide_index=True)

        section("📈", "Comparaison F1-score")
        noms = [d["nom"] for d in modeles_data]
        f1s  = [d["f1_score"]*100 for d in modeles_data]
        fig_f1 = go.Figure()
        colors = [CI_ORANGE if n==meilleur else "#FFD4A3" for n in noms]
        fig_f1.add_trace(go.Bar(
            x=noms, y=f1s,
            marker=dict(color=colors, line=dict(color="#FFF",width=2)),
            text=[f"{v:.1f}%" for v in f1s], textposition="outside",
            hovertemplate="<b>%{x}</b><br>F1 : %{y:.2f}%<extra></extra>",
        ))
        fig_f1.add_hline(y=max(f1s), line_dash="dot", line_color=CI_GREEN,
                          annotation_text="Meilleur", annotation_position="right")
        fig_f1.update_layout(**CI_PLT, yaxis=dict(range=[0,105],gridcolor="#F3E8D4"),
                               xaxis=dict(gridcolor="rgba(0,0,0,0)"),bargap=0.35,
                               height=360)
        st.plotly_chart(fig_f1, use_container_width=True)

        # ── Radar chart ──────────────────────────────────────────────────
        section("◉", "Graphique radar")
        cats = ["Accuracy","Precision","Recall","F1-score"]
        fig_r = go.Figure()
        palette      = [CI_ORANGE, CI_GREEN, "#8B5CF6"]
        fill_palette = ["rgba(247,127,0,0.12)", "rgba(0,154,68,0.12)", "rgba(139,92,246,0.12)"]
        for i, d in enumerate(modeles_data):
            vals = [d["accuracy"]*100, d["precision"]*100, d["recall"]*100, d["f1_score"]*100]
            vals_c = vals + [vals[0]]
            fig_r.add_trace(go.Scatterpolar(
                r=vals_c, theta=cats+[cats[0]],
                fill="toself", name=d["nom"],
                line_color=palette[i % len(palette)],
                fillcolor=fill_palette[i % len(fill_palette)],
            ))
        fig_r.update_layout(**CI_PLT, polar=dict(
            radialaxis=dict(visible=True,range=[0,100],gridcolor="#F3E8D4"),
            angularaxis=dict(gridcolor="#F3E8D4"),
        ), showlegend=True, height=400)
        st.plotly_chart(fig_r, use_container_width=True)

        # ── Matrices de confusion ─────────────────────────────────────────
        section("🔢", "Matrices de confusion")
        st.markdown(f"""<div style="font-size:.82rem;color:{CI_MUTED};margin-bottom:16px;">
            Chaque cellule montre le nombre d'avis prédits.
            La diagonale = prédictions correctes.</div>""", unsafe_allow_html=True)
        _CM_LABELS = ["Negatif", "Neutre", "Positif"]
        modeles_avec_cm = [d for d in modeles_data if "matrice_conf" in d]
        if modeles_avec_cm:
            cm_cols = st.columns(len(modeles_avec_cm), gap="large")
            for idx_m, (d, col_cm) in enumerate(zip(modeles_avec_cm, cm_cols)):
                with col_cm:
                    cm = d["matrice_conf"]
                    import numpy as _np
                    cm_arr = _np.array(cm)
                    # Normalisation pour la couleur (%) mais afficher valeurs brutes
                    row_sums = cm_arr.sum(axis=1, keepdims=True)
                    cm_pct   = (cm_arr / row_sums.clip(1) * 100).round(1)
                    # Texte annoté : valeur + %
                    annot_text = [[f"<b>{cm[r][c]}</b><br>{cm_pct[r][c]:.0f}%"
                                   for c in range(3)] for r in range(3)]
                    fig_cm = go.Figure(go.Heatmap(
                        z=cm_pct.tolist(),
                        x=_CM_LABELS, y=_CM_LABELS,
                        text=annot_text, texttemplate="%{text}",
                        colorscale=[[0,"#FFF3E0"],[0.5,CI_ORANGE],[1,"#7C2D00"]],
                        showscale=False,
                        hovertemplate="Réel: <b>%{y}</b><br>Prédit: <b>%{x}</b><br>%{z:.1f}%<extra></extra>",
                    ))
                    fig_cm.update_layout(**{**CI_PLT, "margin": dict(t=48, b=30, l=50, r=10)},
                        title=dict(text=f"<b>{d['nom']}</b>{'  🏆' if d['nom']==meilleur else ''}",
                                   font=dict(size=12, color=CI_TEXT), x=0.5),
                        xaxis=dict(title="Prédit", side="bottom", tickfont=dict(size=11)),
                        yaxis=dict(title="Réel",   tickfont=dict(size=11)),
                        height=300,
                    )
                    st.plotly_chart(fig_cm, use_container_width=True)

        # ── Cross-validation ──────────────────────────────────────────────
        if cv_data:
            section("📉", "Validation croisée (5-fold, F1-macro)")
            st.markdown(f"""<div style="font-size:.82rem;color:{CI_MUTED};margin-bottom:16px;">
                Robustesse des modèles testée sur 5 sous-ensembles distincts du jeu d'entraînement.
                Un faible écart-type indique un modèle stable.</div>""", unsafe_allow_html=True)
            _CV_COLORS     = [CI_ORANGE,              CI_GREEN,              "#8B5CF6"]
            _CV_FILL_RGBA  = ["rgba(247,127,0,0.13)", "rgba(0,154,68,0.13)", "rgba(139,92,246,0.13)"]
            fig_cv = go.Figure()
            for i, d in enumerate(modeles_data):
                cv = cv_data.get(d["nom"])
                if not cv or "cv_f1_scores" not in cv: continue
                scores = [s * 100 for s in cv["cv_f1_scores"]]
                mean_v = cv["cv_f1_mean"] * 100
                std_v  = cv["cv_f1_std"]  * 100
                clr      = _CV_COLORS[i % 3]
                clr_fill = _CV_FILL_RGBA[i % 3]
                fig_cv.add_trace(go.Box(
                    y=scores, name=d["nom"],
                    marker=dict(color=clr, size=8, line=dict(color="#fff", width=2)),
                    line=dict(color=clr, width=2.5),
                    fillcolor=clr_fill,
                    boxmean="sd",
                    hovertemplate=f"<b>{d['nom']}</b><br>F1: %{{y:.2f}}%<extra></extra>",
                ))
                # Annotation mean ± std
                fig_cv.add_annotation(
                    x=d["nom"], y=max(scores) + 3,
                    text=f"<b>{mean_v:.1f}% ±{std_v:.1f}</b>",
                    showarrow=False, font=dict(size=11, color=clr),
                )
            fig_cv.update_layout(**CI_PLT, height=360,
                yaxis=dict(title="F1-score macro (%)", gridcolor="#F3E8D4", range=[0, 110]),
                xaxis=dict(gridcolor="rgba(0,0,0,0)"),
                showlegend=False)
            st.plotly_chart(fig_cv, use_container_width=True)

        # ── Feature importance ────────────────────────────────────────────
        if os.path.exists(feat_imp_path):
            with open(feat_imp_path, encoding="utf-8") as _f:
                feat_imp = json.load(_f)
            if feat_imp:
                section("🔑", "Mots les plus influents par modèle")
                st.markdown(f"""<div style="font-size:.82rem;color:{CI_MUTED};margin-bottom:16px;">
                    Les mots avec le score le plus élevé poussent le modèle à prédire la classe correspondante.</div>""",
                    unsafe_allow_html=True)
                # Tabs par modèle
                noms_fi = [n for n in feat_imp if feat_imp[n] and "erreur" not in feat_imp[n]]
                if noms_fi:
                    tabs_fi = st.tabs(noms_fi)
                    for tab_fi, nom_fi in zip(tabs_fi, noms_fi):
                        with tab_fi:
                            entry = feat_imp[nom_fi]
                            if "global" in entry:
                                # RandomForest — importance globale
                                items = entry["global"][:20]
                                fig_fi = go.Figure(go.Bar(
                                    y=[i["mot"] for i in items],
                                    x=[i["score"] for i in items],
                                    orientation="h",
                                    marker=dict(
                                        color=[i["score"] for i in items],
                                        colorscale=[[0,"#FFD4A3"],[0.5,CI_ORANGE],[1,"#7C2D00"]],
                                        showscale=False,
                                    ),
                                    hovertemplate="<b>%{y}</b> : %{x:.4f}<extra></extra>",
                                ))
                                fig_fi.update_layout(**CI_PLT, height=420,
                                    xaxis=dict(title="Importance", gridcolor="#F3E8D4"),
                                    yaxis=dict(autorange="reversed", tickfont=dict(size=11), gridcolor="rgba(0,0,0,0)"),
                                    bargap=0.25)
                                st.plotly_chart(fig_fi, use_container_width=True)
                            else:
                                # LogisticRegression / SVM — par classe
                                fi_cls    = ["Positif",              "Negatif",             "Neutre"]
                                fi_colors = [CI_GREEN,               "#DC2626",             CI_ORANGE]
                                fi_rgba   = ["rgba(0,154,68,0.80)",  "rgba(220,38,38,0.80)","rgba(247,127,0,0.80)"]
                                fi_cols = st.columns(len([c for c in fi_cls if c in entry]), gap="medium")
                                for fi_c, (cls, color, rgba_c) in enumerate(zip(fi_cls, fi_colors, fi_rgba)):
                                    if cls not in entry: continue
                                    items = entry[cls]["top_positif"][:15]
                                    with fi_cols[fi_c]:
                                        fig_fi2 = go.Figure(go.Bar(
                                            y=[i["mot"] for i in items],
                                            x=[i["score"] for i in items],
                                            orientation="h",
                                            marker=dict(color=rgba_c),
                                            hovertemplate="<b>%{y}</b> : %{x:.4f}<extra></extra>",
                                        ))
                                        fig_fi2.update_layout(**{**CI_PLT, "margin": dict(t=40, b=20, l=10, r=10)},
                                            height=380,
                                            title=dict(text=f"<b>{cls}</b>", x=0.5, font=dict(color=color, size=13)),
                                            xaxis=dict(gridcolor="#F3E8D4", tickfont=dict(size=9)),
                                            yaxis=dict(autorange="reversed", tickfont=dict(size=10)),
                                            bargap=0.28)
                                        st.plotly_chart(fig_fi2, use_container_width=True)

        # ── CamemBERT ────────────────────────────────────────────────────
        section("🤖", "CamemBERT · Modèle Transformers (IA avancée)")
        st.markdown(f"""<div style="background:linear-gradient(135deg,#F5F3FF,#EDE9FE);
            border:1.5px solid #C4B5FD;border-radius:18px;padding:20px 24px;margin-bottom:16px;
            display:flex;align-items:center;gap:16px;">
            <span style="font-size:2rem;">🧠</span>
            <div>
                <div style="font-weight:900;color:#7C3AED!important;font-size:.95rem;">
                    cmarkea/distilcamembert-base-sentiment</div>
                <div style="font-size:.76rem;color:#8B5CF6!important;margin-top:3px;">
                    Modèle BERT fine-tuné sur des avis en français · Inférence CPU · HuggingFace Transformers</div>
            </div>
        </div>""", unsafe_allow_html=True)

        if os.path.exists(bert_path):
            with open(bert_path, encoding="utf-8") as f:
                bert = json.load(f)

            bc1,bc2,bc3,bc4 = st.columns(4, gap="medium")
            bc1.markdown(stat_card("🎯",f"{bert.get('accuracy',0)*100:.1f}%","Accuracy",CI_ORANGE), unsafe_allow_html=True)
            bc2.markdown(stat_card("📐",f"{bert.get('f1_score',0)*100:.1f}%","F1-score","#7C3AED"), unsafe_allow_html=True)
            bc3.markdown(stat_card("📏",f"{bert.get('precision',0)*100:.1f}%","Precision",CI_GREEN), unsafe_allow_html=True)
            bc4.markdown(stat_card("🔢",str(bert.get("nb_exemples","—")),"Exemples testés",CI_MUTED), unsafe_allow_html=True)

            # Comparaison graphique ML vs BERT
            st.markdown("<br>", unsafe_allow_html=True)
            ml_best = next((d for d in modeles_data if d["nom"]==meilleur), modeles_data[0] if modeles_data else None)
            if ml_best and bert.get("f1_score"):
                fig_cmp = go.Figure()
                categories = ["Accuracy","F1-score","Precision","Recall"]
                ml_vals  = [ml_best["accuracy"]*100, ml_best["f1_score"]*100,
                            ml_best["precision"]*100, ml_best["recall"]*100]
                bert_vals = [bert.get("accuracy",0)*100, bert.get("f1_score",0)*100,
                             bert.get("precision",0)*100, bert.get("recall",0)*100]
                fig_cmp.add_trace(go.Bar(name=f"ML ({meilleur})", x=categories, y=ml_vals,
                    marker_color=CI_ORANGE, text=[f"{v:.1f}%" for v in ml_vals], textposition="outside"))
                fig_cmp.add_trace(go.Bar(name="CamemBERT", x=categories, y=bert_vals,
                    marker_color="#8B5CF6", text=[f"{v:.1f}%" for v in bert_vals], textposition="outside"))
                fig_cmp.update_layout(**CI_PLT, barmode="group", height=360,
                    yaxis=dict(range=[0,110], gridcolor="#F3E8D4"),
                    xaxis=dict(gridcolor="rgba(0,0,0,0)"),
                    legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
                    bargap=0.2, bargroupgap=0.08)
                st.plotly_chart(fig_cmp, use_container_width=True)
        else:
            col_btn, col_info = st.columns([1, 2], gap="large")
            with col_btn:
                nb_eval = st.number_input("Nombre d'exemples à évaluer", min_value=50, max_value=500, value=200, step=50)
                btn_eval = st.button("▶  Lancer l'évaluation CamemBERT", type="primary", use_container_width=True)
            with col_info:
                st.markdown(f"""<div style="background:#FDFAF5;border:1px solid {CI_BORDER};border-radius:14px;
                    padding:16px 20px;margin-top:4px;">
                    <div style="font-weight:800;color:{CI_TEXT}!important;font-size:.85rem;margin-bottom:8px;">
                        Informations</div>
                    <div style="font-size:.8rem;color:{CI_MUTED}!important;line-height:1.7;">
                        L'évaluation analyse <b>{nb_eval if 'nb_eval' in dir() else 200}</b> avis du dataset.<br>
                        Durée estimée : <b>2–5 minutes</b> (CPU).<br>
                        Résultats sauvegardés dans <code>bert_resultats.json</code>.
                    </div>
                </div>""", unsafe_allow_html=True)

            if btn_eval:
                with st.spinner(f"Évaluation CamemBERT sur {nb_eval} exemples… (patience, c'est du deep learning !)"):
                    try:
                        from ia_avancee.bert_sentiment import evaluer_sur_dataset
                        resultats_bert = evaluer_sur_dataset(DATASET_PATH, limite=int(nb_eval))
                        st.success(f"✅ Évaluation terminée ! F1-score : {resultats_bert.get('f1_score',0)*100:.1f}%")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erreur : {e}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — RAPPORT STRATÉGIQUE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "◉   Rapport stratégique":
    st.markdown(f"""<div class="ci-header">
        <div class="badge">📋 Synthèse & Recommandations</div>
        <h1>Rapport Stratégique Complet</h1>
        <p>Score de satisfaction, recommandations automatiques et historique des avis analysés</p>
    </div>""", unsafe_allow_html=True)

    if st.session_state["stats"] is None:
        st.markdown(f"""<div style="background:{CI_CARD};border:2px dashed #FFD4A3;border-radius:22px;padding:70px 40px;text-align:center;">
            <span style="font-size:3.5rem;">📂</span>
            <h3 style="color:{CI_TEXT};margin:18px 0 10px;">Aucune donnée disponible</h3>
            <p style="color:{CI_MUTED};">Rendez-vous sur <b>Analyse CSV</b> pour importer vos données.</p>
        </div>""", unsafe_allow_html=True)
    else:
        s   = st.session_state["stats"]
        sat = s["satisfaction"]
        tot = s["total"]
        sat_c = CI_GREEN if sat>=70 else (CI_ORANGE if sat>=50 else "#DC2626")

        # ── Jauge satisfaction ───────────────────────────────────────────
        section("🎯", "Score de satisfaction global")
        cg, cs = st.columns([1, 2], gap="large")
        with cg:
            fig_g = go.Figure(go.Indicator(
                mode="gauge+number", value=sat,
                number={"suffix":"%","font":{"size":38,"color":sat_c,"family":"Plus Jakarta Sans"}},
                gauge={
                    "axis":{"range":[0,100],"tickfont":{"size":11}},
                    "bar":{"color":sat_c,"thickness":.3},
                    "bgcolor":"#F3E8D4","borderwidth":0,
                    "steps":[{"range":[0,50],"color":"#FEE2E2"},{"range":[50,70],"color":"#FFF3E0"},{"range":[70,100],"color":"#DCFCE7"}],
                    "threshold":{"line":{"color":sat_c,"width":5},"thickness":.85,"value":sat},
                },
            ))
            fig_g.update_layout(height=260,margin=dict(t=30,b=10,l=30,r=30),paper_bgcolor="rgba(0,0,0,0)",font=dict(family="Plus Jakarta Sans"))
            label_sat = "Excellente" if sat>=70 else ("Correcte" if sat>=50 else "Critique")
            st.plotly_chart(fig_g, use_container_width=True)
            st.markdown(f'<p style="text-align:center;font-weight:900;color:{sat_c};font-size:1.05rem;margin:-4px 0 12px;">{"🏆" if sat>=70 else ("⚠️" if sat>=50 else "🚨")} {label_sat}</p>', unsafe_allow_html=True)

        with cs:
            section("📊", "Résumé statistique")
            r1,r2 = st.columns(2)
            r1.markdown(kpi_html("o","#FFF3E0","📋",f"{tot:,}","Total analysés"), unsafe_allow_html=True)
            r2.markdown(kpi_html("g","#F0FDF4","😊",f"{s['positifs']:,}","Positifs",f"{s['positifs']/tot*100:.1f}%"), unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            r3,r4 = st.columns(2)
            r3.markdown(kpi_html("r","#FFF0F0","😠",f"{s['negatifs']:,}","Négatifs",f"{s['negatifs']/tot*100:.1f}%"), unsafe_allow_html=True)
            r4.markdown(kpi_html("o","#FFF3E0","😐",f"{s['neutres']:,}","Neutres",f"{s['neutres']/tot*100:.1f}%"), unsafe_allow_html=True)

        # ── Recommandations ──────────────────────────────────────────────
        section("💡", "Recommandations stratégiques automatiques")
        try:
            from business.recommandations import generer_recommandations
            themes = st.session_state.get("themes_csv") or []
            rapport = generer_recommandations(s, themes)
            for rec in rapport["recommandations"]:
                bg  = "#FFF0F0" if "CRITIQUE" in rec["priorite"] else ("#FFF8F0" if "IMPORTANT" in rec["priorite"] else "#F0FDF4")
                bc  = "#DC2626" if "CRITIQUE" in rec["priorite"] else (CI_ORANGE if "IMPORTANT" in rec["priorite"] else CI_GREEN)
                st.markdown(f"""<div style="background:{bg};border:1.5px solid {bc}44;border-radius:16px;
                    padding:22px 26px;margin-bottom:12px;display:flex;gap:18px;align-items:flex-start;
                    box-shadow:0 2px 12px rgba(0,0,0,.05);">
                    <div><div style="font-size:.72rem;font-weight:800;color:{bc};text-transform:uppercase;
                        letter-spacing:.08em;margin-bottom:6px;">{rec['priorite']} · {rec['theme']}</div>
                    <div style="font-size:.9rem;color:{CI_TEXT};line-height:1.6;">{rec['action']}</div></div>
                </div>""", unsafe_allow_html=True)
        except Exception as e:
            st.warning(f"Recommandations : {e}")

        # ── Alerte ───────────────────────────────────────────────────────
        section("🚨", "Niveau d'alerte")
        try:
            from alerts.alertes import verifier_alertes
            alerte = verifier_alertes(s)
            st.markdown(f"""<div style="background:{alerte['couleur']}18;border:2px solid {alerte['couleur']}44;
                border-radius:16px;padding:22px 26px;box-shadow:0 4px 16px {alerte['couleur']}18;">
                <div style="display:flex;align-items:center;gap:14px;margin-bottom:12px;">
                    <span style="font-size:2rem;">{alerte['icone']}</span>
                    <div style="font-size:1.1rem;font-weight:900;color:{alerte['couleur']};">{alerte['badge']}</div>
                </div>
                <div style="font-size:.92rem;color:{CI_TEXT};line-height:1.7;">{alerte['message']}</div>
                <ul style="margin:12px 0 0 18px;padding:0;">
                    {"".join(f"<li style='font-size:.88rem;color:{CI_TEXT};margin-bottom:5px;'>{a}</li>" for a in alerte['actions'])}
                </ul>
            </div>""", unsafe_allow_html=True)
        except Exception as e:
            st.warning(f"Alertes : {e}")

        # ── Historique BDD ───────────────────────────────────────────────
        section("🗄️", "Historique des avis (base de données)")
        try:
            from database.db import get_historique
            hist = get_historique(limite=50)
            if hist:
                df_hist = pd.DataFrame(hist)
                st.dataframe(df_hist, use_container_width=True, height=240)
            else:
                st.info("Aucun avis enregistré en base. Utilisez la page Analyse manuelle avec sauvegarde activée.")
        except Exception as e:
            st.info(f"Base de données : {e}")

        # ── Téléchargement ───────────────────────────────────────────────
        section("⬇️", "Exporter le rapport")
        reco_txt = "Critique" if sat<50 else ("À améliorer" if sat<=70 else "Bonne performance")
        df_rapport = pd.DataFrame({
            "Indicateur": ["Total","Positifs","Négatifs","Neutres","Taux positifs (%)","Taux négatifs (%)","Satisfaction (%)","Recommandation"],
            "Valeur":     [tot,s["positifs"],s["negatifs"],s["neutres"],
                          round(s["positifs"]/tot*100,2),round(s["negatifs"]/tot*100,2),round(sat,2),reco_txt],
        })
        exp_c1, exp_c2 = st.columns(2, gap="large")
        with exp_c1:
            st.download_button("⬇️  Télécharger le rapport (CSV)",
                df_rapport.to_csv(index=False).encode("utf-8"),
                "rapport_sentimentci.csv","text/csv",use_container_width=True)
        with exp_c2:
            # Rapport HTML complet imprimable / exportable en PDF via Ctrl+P
            _date_rapport = pd.Timestamp.now().strftime("%d/%m/%Y à %H:%M")
            _themes_html  = ""
            if st.session_state.get("themes_csv"):
                _trows = "".join(f"<tr><td>{t['id']}</td><td>{t['categorie']}</td><td>{', '.join(t['mots_cles'][:5])}</td></tr>"
                                 for t in st.session_state["themes_csv"][:5])
                _themes_html = f"""<h2>Thèmes LDA identifiés</h2>
                <table><thead><tr><th>#</th><th>Catégorie</th><th>Mots-clés</th></tr></thead>
                <tbody>{_trows}</tbody></table>"""
            _html_report = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8">
<title>Rapport SentimentCI</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;700;900&display=swap');
  body{{font-family:'Plus Jakarta Sans',sans-serif;margin:0;padding:32px 40px;color:#1A1108;background:#fff;}}
  h1{{font-size:2rem;color:#F77F00;margin-bottom:4px;}}
  h2{{font-size:1.15rem;color:#1A1108;border-bottom:3px solid #F77F00;padding-bottom:6px;margin-top:32px;}}
  .meta{{font-size:.85rem;color:#7A6A58;margin-bottom:28px;}}
  .kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:20px 0;}}
  .kpi{{border:2px solid #E4D8C8;border-radius:12px;padding:16px;text-align:center;}}
  .kpi .val{{font-size:2rem;font-weight:900;color:#F77F00;}}
  .kpi .lbl{{font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:#7A6A58;margin-top:4px;}}
  .sat{{font-size:3rem;font-weight:900;color:{"#009A44" if sat>=70 else ("#F77F00" if sat>=50 else "#DC2626")};}}
  table{{width:100%;border-collapse:collapse;margin-top:12px;font-size:.88rem;}}
  th{{background:#F77F00;color:#fff;padding:10px 14px;text-align:left;}}
  td{{padding:9px 14px;border-bottom:1px solid #E4D8C8;}}
  tr:nth-child(even){{background:#FDFAF5;}}
  .badge{{display:inline-block;background:#F77F00;color:#fff;border-radius:999px;
          padding:3px 14px;font-size:.72rem;font-weight:900;letter-spacing:.1em;}}
  .footer{{margin-top:40px;font-size:.75rem;color:#7A6A58;border-top:1px solid #E4D8C8;padding-top:16px;}}
  @media print{{body{{padding:16px 24px;}} button{{display:none;}}}}
</style></head><body>
<div class="badge">🇨🇮 SENTIMENTCI</div>
<h1>Rapport Stratégique d'Analyse des Avis</h1>
<p class="meta">Généré le {_date_rapport} · Master 2 NLP & ML · Côte d'Ivoire</p>

<h2>Score de Satisfaction Global</h2>
<div style="text-align:center;padding:24px 0;">
  <div class="sat">{sat:.1f}%</div>
  <div style="font-size:1.1rem;font-weight:700;color:{"#009A44" if sat>=70 else ("#F77F00" if sat>=50 else "#DC2626")};">
    {"Excellente" if sat>=70 else ("Correcte" if sat>=50 else "Critique")}
  </div>
</div>

<h2>Indicateurs Clés</h2>
<div class="kpis">
  <div class="kpi"><div class="val">{tot:,}</div><div class="lbl">Total analysés</div></div>
  <div class="kpi"><div class="val" style="color:#F77F00;">{s['positifs']:,}</div><div class="lbl">Positifs ({s['positifs']/tot*100:.1f}%)</div></div>
  <div class="kpi"><div class="val" style="color:#DC2626;">{s['negatifs']:,}</div><div class="lbl">Négatifs ({s['negatifs']/tot*100:.1f}%)</div></div>
  <div class="kpi"><div class="val" style="color:#009A44;">{s['neutres']:,}</div><div class="lbl">Neutres ({s['neutres']/tot*100:.1f}%)</div></div>
</div>

<h2>Tableau de Synthèse</h2>
<table>
  <thead><tr><th>Indicateur</th><th>Valeur</th></tr></thead>
  <tbody>
    {"".join(f"<tr><td>{r['Indicateur']}</td><td>{r['Valeur']}</td></tr>" for _,r in df_rapport.iterrows())}
  </tbody>
</table>

{_themes_html}

<div class="footer">
  SentimentCI · Plateforme IA d'Analyse des Avis Clients · NLP + Machine Learning<br>
  Rapport généré automatiquement — {_date_rapport}
</div>
</body></html>"""
            st.download_button(
                "📄  Télécharger le rapport (HTML/PDF)",
                _html_report.encode("utf-8"),
                "rapport_sentimentci.html",
                "text/html",
                use_container_width=True,
            )
        st.markdown(f"""<div style="background:#FFF8F0;border:1px solid #FFD4A3;border-radius:12px;
            padding:12px 18px;margin-top:8px;font-size:.8rem;color:{CI_MUTED};">
            💡 <b>Astuce PDF :</b> Ouvrez le fichier HTML dans votre navigateur puis faites
            <b>Ctrl+P → Enregistrer en PDF</b> pour obtenir un rapport PDF imprimable.
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — ÉVOLUTION TEMPORELLE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "▲   Évolution temporelle":
    st.markdown(f"""<div class="ci-header">
        <div class="badge">📅 Analyse dans le temps</div>
        <h1>Évolution Temporelle des Sentiments</h1>
        <p>Courbes d'évolution, détection de pics négatifs et analyse par périodes</p>
    </div>""", unsafe_allow_html=True)

    df_res = st.session_state.get("resultats_csv")

    if df_res is None:
        st.markdown(f"""<div style="background:{CI_CARD};border:2px dashed #FFD4A3;border-radius:22px;padding:70px 40px;text-align:center;">
            <span style="font-size:3.5rem;">📅</span>
            <h3 style="color:{CI_TEXT};margin:18px 0 10px;">Données manquantes</h3>
            <p style="color:{CI_MUTED};">Analysez d'abord un fichier CSV via la page <b>Analyse CSV</b>.</p>
        </div>""", unsafe_allow_html=True)
        st.stop()

    # Sélection colonne date — df_res contient déjà toutes les colonnes originales
    cols_date = [c for c in df_res.columns
                 if any(k in c.lower() for k in ["date","time","at","heure","jour","created","repliedat"])]
    autres_cols = [c for c in df_res.columns if c not in cols_date]

    if not cols_date:
        st.warning("Aucune colonne de date détectée automatiquement. Sélectionnez-en une manuellement.")

    col_d1, col_d2 = st.columns([2, 1], gap="large")
    with col_d1:
        col_date = st.selectbox("Colonne contenant les dates",
                                cols_date + autres_cols,
                                index=0 if cols_date else 0)
    with col_d2:
        granularite = st.selectbox("Granularité", ["Mois", "Semaine", "Jour"])
        map_gran = {"Mois": "par_mois", "Semaine": "par_semaine", "Jour": "par_jour"}

    if st.button("📅  Analyser l'évolution", type="primary", use_container_width=True):
        try:
            from analytics.evolution_sentiments import analyser_evolution
            with st.spinner("Analyse temporelle en cours…"):
                # df_res a déjà toutes les colonnes originales (reset_index au moment de l'analyse CSV)
                evol = analyser_evolution(df_res.copy(), col_date)
            st.session_state["evol"] = evol
            st.session_state["col_date_evol"] = col_date
            st.session_state["gran_evol"] = map_gran[granularite]
        except Exception as e:
            st.error(f"Erreur analyse temporelle : {e}")

    evol = st.session_state.get("evol")
    if evol:
        col_date  = st.session_state.get("col_date_evol", "at")
        gran_key  = st.session_state.get("gran_evol", "par_mois")
        section("📈", f"Évolution des sentiments ({['Jour','Semaine','Mois'][['par_jour','par_semaine','par_mois'].index(gran_key)]})")
        st.markdown(f"""<div style="display:flex;gap:20px;margin-bottom:12px;flex-wrap:wrap;">
            <div style="display:flex;align-items:center;gap:8px;">
                <div style="width:28px;height:4px;border-radius:2px;background:{CI_GREEN};"></div>
                <span style="font-size:.82rem;font-weight:700;color:{CI_TEXT};">😊 Positifs</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
                <div style="width:28px;height:4px;border-radius:2px;background:#DC2626;"></div>
                <span style="font-size:.82rem;font-weight:700;color:{CI_TEXT};">😠 Négatifs</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
                <div style="width:28px;height:4px;border-radius:2px;background:{CI_ORANGE};"></div>
                <span style="font-size:.82rem;font-weight:700;color:{CI_TEXT};">😐 Neutres</span>
            </div>
        </div>""", unsafe_allow_html=True)
        df_m = evol[gran_key]
        if not df_m.empty and col_date in df_m.columns:
            fig_ev = go.Figure()
            for col_s, color, nom in [("Positif",CI_GREEN,"Positifs"),("Negatif","#DC2626","Négatifs"),("Neutre",CI_ORANGE,"Neutres")]:
                if col_s in df_m.columns:
                    fig_ev.add_trace(go.Scatter(
                        x=df_m[col_date], y=df_m[col_s],
                        mode="lines+markers", name=nom,
                        line=dict(color=color, width=3),
                        marker=dict(size=7, color=color),
                        hovertemplate=f"<b>{nom}</b><br>%{{x}}<br>%{{y}} avis<extra></extra>",
                    ))
            fig_ev.update_layout(**CI_PLT, xaxis=dict(gridcolor="#F3E8D4"),
                yaxis=dict(gridcolor="#F3E8D4",title="Nombre d'avis"),
                showlegend=True, height=380,
                legend=dict(orientation="h",yanchor="bottom",y=-0.2,xanchor="center",x=0.5))
            st.plotly_chart(fig_ev, use_container_width=True)

        # ── Score satisfaction mensuel ───────────────────────────────────
        if "satisfaction" in df_m.columns and col_date in df_m.columns:
            section("📊", "Score de satisfaction mensuel")
            fig_sat = go.Figure(go.Bar(
                x=df_m[col_date], y=df_m["satisfaction"],
                marker=dict(
                    color=df_m["satisfaction"],
                    colorscale=[[0,"#DC2626"],[0.5,CI_ORANGE],[1,CI_GREEN]],
                    showscale=False,
                    line=dict(color="#FFF",width=1),
                ),
                hovertemplate="<b>%{x}</b><br>Satisfaction : %{y:.1f}%<extra></extra>",
            ))
            fig_sat.add_hline(y=70, line_dash="dot", line_color=CI_GREEN,
                              annotation_text="Objectif 70%", annotation_position="right")
            fig_sat.add_hline(y=50, line_dash="dot", line_color=CI_ORANGE,
                              annotation_text="Seuil 50%", annotation_position="right")
            fig_sat.update_layout(**CI_PLT, yaxis=dict(range=[0,105],gridcolor="#F3E8D4",title="Satisfaction (%)"),
                                   xaxis=dict(gridcolor="rgba(0,0,0,0)"), height=340, bargap=0.3)
            st.plotly_chart(fig_sat, use_container_width=True)

        # ── Pics négatifs ────────────────────────────────────────────────
        pics = evol.get("pics_negatifs", [])
        if pics:
            section("⚠️", f"Pics de sentiments négatifs détectés ({len(pics)})")
            df_pics = pd.DataFrame(pics)
            st.dataframe(df_pics, use_container_width=True, hide_index=True)
        else:
            st.success("✅ Aucun pic négatif anormal détecté sur la période analysée.")

        # ── Satisfaction moyenne globale ─────────────────────────────────
        sat_m = evol["satisfaction_moyenne"]
        sat_c2 = CI_GREEN if sat_m>=70 else (CI_ORANGE if sat_m>=50 else "#DC2626")
        st.markdown(f"""<div style="margin-top:24px;background:{CI_CARD};border-radius:16px;padding:22px 28px;
            border:1.5px solid {CI_BORDER};box-shadow:0 4px 16px rgba(28,17,7,.06);
            display:flex;align-items:center;gap:20px;">
            <span style="font-size:2.5rem;">📊</span>
            <div><div style="font-size:.75rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em;color:{CI_MUTED};">Satisfaction moyenne sur la période</div>
            <div style="font-size:2.2rem;font-weight:900;color:{sat_c2};line-height:1.1;margin-top:4px;">{sat_m:.1f}%</div></div>
        </div>""", unsafe_allow_html=True)
