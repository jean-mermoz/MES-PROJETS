import streamlit as st
import pandas as pd
import pickle
import sqlite3
import time
import re
import os
import json
from collections import Counter
import plotly.graph_objects as go
import numpy as np
from datetime import datetime

try:
    import requests
    from bs4 import BeautifulSoup
    SCRAPING_OK = True
except ImportError:
    SCRAPING_OK = False

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_OK = True
except ImportError:
    SELENIUM_OK = False

try:
    from sklearn.decomposition import LatentDirichletAllocation
    from sklearn.feature_extraction.text import CountVectorizer as LDAVectorizer
    LDA_OK = True
except ImportError:
    LDA_OK = False

try:
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.svm import LinearSVC
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import StratifiedKFold, cross_validate
    from sklearn.metrics import (classification_report, f1_score,
                                 accuracy_score, precision_score, recall_score)
    from sklearn.preprocessing import LabelEncoder
    ML_OK = True
except ImportError:
    ML_OK = False

try:
    from fpdf import FPDF
    PDF_OK = True
except ImportError:
    PDF_OK = False

# ══════════════════════════════════════════════════════════════════════════════
# CONFIG
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="SentimentCI",
    page_icon="🇨🇮",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = "sentimentci.db"

# ══════════════════════════════════════════════════════════════════════════════
# BASE DE DONNÉES SQLITE
# ══════════════════════════════════════════════════════════════════════════════
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, source TEXT, total INTEGER,
            positifs INTEGER, negatifs INTEGER, neutres INTEGER,
            satisfaction REAL, notes TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS annotations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, texte TEXT, label TEXT, source TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS avis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            analyse_id INTEGER, texte TEXT, sentiment TEXT,
            confiance REAL, source TEXT, produit TEXT, region TEXT,
            FOREIGN KEY (analyse_id) REFERENCES analyses(id)
        )
    """)
    conn.commit()
    conn.close()

def save_analyse(source, total, pos, neg, neu, sat, notes=""):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""INSERT INTO analyses (date,source,total,positifs,negatifs,neutres,satisfaction,notes)
                 VALUES (?,?,?,?,?,?,?,?)""",
              (datetime.now().strftime("%Y-%m-%d %H:%M"), source, total, pos, neg, neu, round(sat,2), notes))
    analyse_id = c.lastrowid
    conn.commit()
    conn.close()
    return analyse_id

def save_avis_batch(analyse_id, df, col_texte, col_produit=None, col_region=None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for _, row in df.iterrows():
        c.execute("""INSERT INTO avis (analyse_id,texte,sentiment,confiance,source,produit,region)
                     VALUES (?,?,?,?,?,?,?)""",
                  (analyse_id,
                   str(row[col_texte])[:500],
                   row.get("Sentiment",""),
                   row.get("Confiance (%)", None),
                   "CSV",
                   str(row[col_produit]) if col_produit and col_produit in row else None,
                   str(row[col_region]) if col_region and col_region in row else None))
    conn.commit()
    conn.close()

def load_analyses():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM analyses ORDER BY id DESC", conn)
    conn.close()
    return df

def load_avis(analyse_id=None):
    conn = sqlite3.connect(DB_PATH)
    if analyse_id:
        df = pd.read_sql(f"SELECT * FROM avis WHERE analyse_id={analyse_id}", conn)
    else:
        df = pd.read_sql("SELECT * FROM avis ORDER BY id DESC LIMIT 500", conn)
    conn.close()
    return df

def delete_analyse(analyse_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM avis WHERE analyse_id=?", (analyse_id,))
    c.execute("DELETE FROM analyses WHERE id=?", (analyse_id,))
    conn.commit()
    conn.close()

def save_annotation(texte, label, source="Manuel"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO annotations (date,texte,label,source) VALUES (?,?,?,?)",
              (datetime.now().strftime("%Y-%m-%d %H:%M"), texte[:500], label, source))
    conn.commit()
    conn.close()

def load_annotations():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM annotations ORDER BY id DESC", conn)
    conn.close()
    return df

def delete_annotation(ann_id):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM annotations WHERE id=?", (ann_id,))
    conn.commit()
    conn.close()

def get_taux_amelioration():
    """Retourne (satisfaction_initiale, satisfaction_actuelle, delta) depuis l'historique."""
    df = load_analyses()
    if len(df) < 2:
        return None, None, None
    premiere = float(df.iloc[-1]["satisfaction"])   # la plus ancienne
    derniere  = float(df.iloc[0]["satisfaction"])   # la plus récente
    return premiere, derniere, round(derniere - premiere, 1)

init_db()

# ══════════════════════════════════════════════════════════════════════════════
# ML — ENTRAÎNEMENT ET COMPARAISON RÉELS
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_data(show_spinner=False)
def entrainer_comparer_modeles(textes_tuple, labels_tuple):
    """Entraîne 4 modèles sur les données annotées et retourne les métriques réelles."""
    if not ML_OK:
        return None
    textes = list(textes_tuple)
    labels = list(labels_tuple)
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        tfidf = TfidfVectorizer(max_features=5000, ngram_range=(1,2),
                                stop_words=list(MOTS_VIDES))
        X = tfidf.fit_transform(textes)
        le = LabelEncoder()
        y  = le.fit_transform(labels)

        modeles = {
            "Naïve Bayes":      MultinomialNB(),
            "Régression Log.":  LogisticRegression(max_iter=300, random_state=42),
            "SVM Linéaire":     LinearSVC(max_iter=1000, random_state=42),
            "Random Forest":    RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
        }

        cv = StratifiedKFold(n_splits=min(5, min(Counter(y).values())), shuffle=True, random_state=42)
        resultats = []
        for nom, clf in modeles.items():
            scores = cross_validate(clf, X, y, cv=cv,
                                    scoring=["accuracy","f1_macro","f1_weighted"],
                                    return_train_score=False)
            # F1 classe négative : entraînement sur tout le set
            clf.fit(X, y)
            y_pred = clf.predict(X)
            report = classification_report(y, y_pred, target_names=le.classes_, output_dict=True)
            neg_key = next((k for k in report if "n" in k.lower() and "gatif" in k.lower()), None)
            f1_neg = report[neg_key]["f1-score"] * 100 if neg_key else 0.0
            resultats.append({
                "Modèle":         nom,
                "Accuracy (%)":   round(scores["test_accuracy"].mean()  * 100, 1),
                "F1-Score (%)":   round(scores["test_f1_macro"].mean()   * 100, 1),
                "F1 Négatif (%)": round(f1_neg, 1),
            })
        return resultats, le.classes_.tolist()
    except Exception as e:
        return None


# ══════════════════════════════════════════════════════════════════════════════
# PDF EXPORT
# ══════════════════════════════════════════════════════════════════════════════
def generer_pdf(stats, sat_label, reco_txt, f1_neg=None, taux_amel=None):
    if not PDF_OK:
        return None
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # Entête
        pdf.set_fill_color(232, 114, 10)
        pdf.rect(0, 0, 210, 32, "F")
        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(255, 255, 255)
        pdf.set_xy(10, 8)
        pdf.cell(190, 10, "SentimentCI - Rapport Analytique", align="C")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_xy(10, 20)
        pdf.cell(190, 8, f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')} | Master 2 · NLP & ML · Côte d'Ivoire 2025", align="C")

        pdf.set_text_color(44, 26, 6)
        pdf.set_xy(10, 40)

        # KPIs
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_fill_color(251, 243, 228)
        pdf.cell(190, 8, "  Indicateurs clés de performance", fill=True, ln=True)
        pdf.ln(4)

        total = stats["total"]
        kpis = [
            ("Total avis analysés",        str(total)),
            ("Avis positifs",              f"{stats['positifs']} ({stats['positifs']/total*100:.1f}%)"),
            ("Avis négatifs",              f"{stats['negatifs']} ({stats['negatifs']/total*100:.1f}%)"),
            ("Avis neutres",               f"{stats['neutres']} ({stats['neutres']/total*100:.1f}%)"),
            ("Score de satisfaction",      f"{stats['satisfaction']:.1f}% — {sat_label}"),
        ]
        if f1_neg is not None:
            kpis.append(("F1-Score classe Négative", f"{f1_neg:.1f}%"))
        if taux_amel is not None:
            sat_ini, sat_fin, delta = taux_amel
            kpis.append(("Taux d'amélioration satisfaction", f"{'+' if delta>=0 else ''}{delta:.1f}pts ({sat_ini:.1f}% → {sat_fin:.1f}%)"))

        pdf.set_font("Helvetica", "", 11)
        for label, val in kpis:
            pdf.set_x(15)
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(95, 7, label + " :", ln=False)
            pdf.set_font("Helvetica", "", 11)
            pdf.cell(90, 7, val, ln=True)
        pdf.ln(6)

        # Recommandations
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_fill_color(251, 243, 228)
        pdf.cell(190, 8, "  Recommandations stratégiques", fill=True, ln=True)
        pdf.ln(4)
        pdf.set_font("Helvetica", "", 11)
        pdf.set_x(15)
        pdf.multi_cell(180, 6, reco_txt)
        pdf.ln(4)

        recos = []
        if stats["satisfaction"] < 50:
            recos = ["Identifier et traiter les causes profondes des avis négatifs.",
                     "Mettre en place un dispositif de gestion des réclamations clients.",
                     "Déclencher un audit qualité complet du produit ou service.",
                     "Contacter directement les clients insatisfaits.",
                     "Fixer des objectifs KPI de satisfaction à court terme."]
        elif stats["satisfaction"] <= 70:
            recos = ["Analyser en détail les avis négatifs et neutres.",
                     "Valoriser les points forts identifiés dans les avis positifs.",
                     "Mettre en place un suivi mensuel de la satisfaction.",
                     "Former les équipes sur les points de friction identifiés.",
                     "Tester des actions correctives ciblées."]
        else:
            recos = ["Maintenir les standards de qualité et documenter les bonnes pratiques.",
                     "Partager les résultats auprès de toutes les équipes.",
                     "Analyser les avis négatifs restants pour anticiper les dégradations.",
                     "Capitaliser sur les points forts dans le marketing.",
                     "Viser 85%+ de satisfaction d'ici 6 mois."]

        for i, r in enumerate(recos, 1):
            pdf.set_x(15)
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(8, 6, f"{i}.", ln=False)
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(175, 6, r)

        # Footer
        pdf.set_y(-20)
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(154, 112, 80)
        pdf.cell(190, 6, "SentimentCI · Application d'Analyse des Avis Clients · Master 2 NLP & ML · Côte d'Ivoire 2025", align="C")

        import io
        buf = io.BytesIO()
        pdf.output(buf)
        return buf.getvalue()
    except Exception:
        return None


# ══════════════════════════════════════════════════════════════════════════════
# CSS GLOBAL
# ══════════════════════════════════════════════════════════════════════════════
def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif !important; }
    .stApp { background-color: #F5EFE4 !important; }
    .main .block-container { padding: 0 2.2rem 3rem 2.2rem; max-width: 1500px; }
    [data-testid="stSidebar"] {
        background: linear-gradient(175deg, #FDF6EC 0%, #F9EDD8 60%, #F5E4C5 100%) !important;
        border-right: 1.5px solid #E8C99A !important;
        min-width: 240px !important;
        display: block !important;
        visibility: visible !important;
    }
    [data-testid="stSidebar"]::before {
        content: ''; display: block; height: 4px;
        background: linear-gradient(90deg, #E8720A 33%, #ffffff 33%, #ffffff 66%, #009A44 66%);
        margin-bottom: 8px;
    }
    [data-testid="stSidebarContent"] {
        display: block !important;
        visibility: visible !important;
    }
    [data-testid="stSidebar"] * { color: #2C1A06 !important; }
    [data-testid="stSidebar"] hr { border-color: rgba(232,114,10,0.25) !important; margin: 10px 0 !important; }
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] { gap: 3px !important; display: flex !important; flex-direction: column !important; }
    [data-testid="stSidebar"] .stRadio label {
        padding: 9px 13px !important; border-radius: 11px !important;
        font-weight: 600 !important; font-size: 0.85rem !important;
        transition: all 0.2s !important; cursor: pointer !important;
        border: 1px solid transparent !important;
    }
    [data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(232,114,10,.12) !important; border-color: rgba(232,114,10,.3) !important;
    }
    div[data-testid="metric-container"] {
        background: #FDF8F0 !important; border: 1.5px solid #E8C99A !important;
        border-radius: 16px !important; padding: 16px 14px !important;
        transition: transform .2s, box-shadow .2s !important;
    }
    div[data-testid="metric-container"]:hover { transform: translateY(-3px) !important; box-shadow: 0 8px 24px rgba(232,114,10,.12) !important; }
    div[data-testid="metric-container"] label { font-size: 10px !important; font-weight: 800 !important; letter-spacing: 1.2px !important; text-transform: uppercase !important; color: #9A7050 !important; }
    div[data-testid="metric-container"] [data-testid="metric-value"] { font-size: 28px !important; font-weight: 900 !important; letter-spacing: -1px !important; color: #E8720A !important; }
    .stButton > button {
        background: linear-gradient(135deg, #E8720A, #F89B30) !important; color: white !important;
        border: none !important; border-radius: 11px !important; padding: 10px 20px !important;
        font-size: 13px !important; font-weight: 700 !important;
        box-shadow: 0 3px 12px rgba(232,114,10,.28) !important; transition: all .18s !important;
    }
    .stButton > button:hover { transform: translateY(-1px) !important; box-shadow: 0 7px 20px rgba(232,114,10,.42) !important; }
    .stButton > button * { color: white !important; }
    .stDownloadButton > button {
        background: linear-gradient(135deg, #009A44, #00C958) !important; color: white !important;
        border: none !important; border-radius: 11px !important; font-weight: 700 !important;
        box-shadow: 0 3px 12px rgba(0,154,68,.28) !important; transition: all .18s !important;
    }
    .stDownloadButton > button * { color: white !important; }
    .stTextArea textarea, .stTextInput input, .stNumberInput input {
        background: #FDF8F0 !important; border: 1.5px solid #E0C090 !important;
        border-radius: 11px !important; font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 13px !important; color: #2C1A06 !important; padding: 10px 13px !important;
        caret-color: #E8720A !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus { border-color: #E8720A !important; box-shadow: 0 0 0 3px rgba(232,114,10,.1) !important; caret-color: #E8720A !important; }
    div[data-baseweb="select"] { background: #FDF8F0 !important; border: 1.5px solid #E0C090 !important; border-radius: 11px !important; }
    [data-testid="stFileUploader"] { background: #FBF3E4 !important; border: 2px dashed #D9AA70 !important; border-radius: 16px !important; padding: 20px !important; transition: all .2s !important; }
    [data-testid="stFileUploader"]:hover { border-color: #E8720A !important; background: #FEF5E8 !important; }
    .stDataFrame { border: 1.5px solid #E8C99A !important; border-radius: 14px !important; overflow: hidden !important; }
    .stTabs [data-baseweb="tab-list"] { background: transparent !important; border-bottom: 1.5px solid #E8C99A !important; gap: 4px !important; }
    .stTabs [data-baseweb="tab"] { background: transparent !important; border-radius: 8px 8px 0 0 !important; color: #9A7050 !important; font-weight: 600 !important; font-size: 12px !important; padding: 8px 16px !important; }
    .stTabs [aria-selected="true"] { background: rgba(232,114,10,.06) !important; color: #E8720A !important; border-bottom: 3px solid #E8720A !important; font-weight: 700 !important; }
    .stProgress > div > div { background: linear-gradient(90deg, #E8720A, #009A44) !important; border-radius: 99px !important; }
    .stProgress > div { background: #EDE0C8 !important; border-radius: 99px !important; }
    .stSuccess { background: #E8F8EF !important; border: 1.5px solid #7DD4A6 !important; border-radius: 12px !important; color: #1A6635 !important; }
    .stWarning { background: #FEF5E0 !important; border: 1.5px solid #F0C060 !important; border-radius: 12px !important; color: #7A4800 !important; }
    .stInfo    { background: #EBF3FD !important; border: 1.5px solid #90BFF0 !important; border-radius: 12px !important; color: #0C447C !important; }
    .stError   { background: #FEF0F0 !important; border: 1.5px solid #F5AAAA !important; border-radius: 12px !important; color: #8B1A1A !important; }
    ::-webkit-scrollbar { width: 4px; height: 4px; }
    ::-webkit-scrollbar-track { background: #EDE4D5; }
    ::-webkit-scrollbar-thumb { background: linear-gradient(180deg, #E8720A, #009A44); border-radius: 99px; }
    h1 { color: #1A0D00 !important; font-weight: 900 !important; letter-spacing: -.4px !important; }
    h2 { color: #2C1A06 !important; font-weight: 800 !important; }
    h3 { color: #2C1A06 !important; font-weight: 700 !important; }
    hr { border: none !important; height: 1px !important; background: linear-gradient(90deg, #E8C99A, transparent) !important; margin: 16px 0 !important; }
    .stSpinner > div { border-top-color: #E8720A !important; }
    [data-baseweb="tag"] { background: rgba(232,114,10,.15) !important; border: 1px solid rgba(232,114,10,.3) !important; border-radius: 99px !important; color: #B05000 !important; font-weight: 700 !important; }
    .main .block-container { color: #2C1A06 !important; }
    /* ── Forcer texte foncé partout ── */
    p, span, label, div, li, td, th, strong, em, small { color: #2C1A06 !important; }
    .stMarkdown p { color: #2C1A06 !important; }
    /* Labels de widgets */
    [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label { color: #2C1A06 !important; }
    /* Slider */
    .stSlider [data-testid="stWidgetLabel"] { color: #2C1A06 !important; }
    .stSlider [data-testid="stTickBarMin"], .stSlider [data-testid="stTickBarMax"] { color: #9A7050 !important; }
    .stSlider [role="slider"] { background: #E8720A !important; border-color: #E8720A !important; }
    /* Select / Multiselect — champ */
    div[data-baseweb="select"] span, div[data-baseweb="select"] div { color: #2C1A06 !important; }
    div[data-baseweb="select"] > div { background: #FDF8F0 !important; border-color: #E0C090 !important; }
    /* Dropdown / popover (rendu dans un portail hors arbre normal) */
    [data-baseweb="popover"], [data-baseweb="popover"] * { background: #FDF8F0 !important; color: #2C1A06 !important; }
    [data-baseweb="menu"] { background: #FDF8F0 !important; border: 1px solid #E0C090 !important; }
    ul[data-baseweb="menu"] { background: #FDF8F0 !important; }
    [data-baseweb="menu"] li, [data-baseweb="menu"] [role="option"] { background: #FDF8F0 !important; color: #2C1A06 !important; }
    [data-baseweb="menu"] li:hover, [data-baseweb="menu"] [role="option"]:hover,
    [data-baseweb="menu"] [aria-selected="true"] { background: rgba(232,114,10,.1) !important; color: #E8720A !important; }
    div[data-baseweb="select"] [data-baseweb="menu"] { background: #FDF8F0 !important; }
    div[data-baseweb="select"] [role="option"] { color: #2C1A06 !important; background: #FDF8F0 !important; }
    div[data-baseweb="select"] [role="option"]:hover { background: rgba(232,114,10,.1) !important; }
    /* Checkbox / Radio */
    .stCheckbox label span, .stRadio label span { color: #2C1A06 !important; }
    /* Tabs contenu */
    .stTabs [data-baseweb="tab-panel"] { background: transparent !important; }
    .stTabs [data-baseweb="tab-panel"] p,
    .stTabs [data-baseweb="tab-panel"] span,
    .stTabs [data-baseweb="tab-panel"] label { color: #2C1A06 !important; }
    /* File uploader texte */
    [data-testid="stFileUploader"] span, [data-testid="stFileUploader"] p { color: #7A4800 !important; }
    /* Placeholder */
    ::placeholder { color: #B09070 !important; opacity: 1 !important; }
    #MainMenu { visibility: hidden; } footer { visibility: hidden; } header { visibility: hidden; }
    [data-testid="stDecoration"] { display: none; }
    /* ── Forcer sidebar toujours visible ── */
    [data-testid="stSidebar"][aria-expanded="false"] {
        transform: none !important;
        margin-left: 0 !important;
        width: 16rem !important;
        display: block !important;
        visibility: visible !important;
    }
    [data-testid="stSidebarCollapseButton"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }
    button[kind="header"][aria-label*="sidebar"],
    button[aria-label*="sidebar"] { display: none !important; }
    </style>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# COMPOSANTS HTML
# ══════════════════════════════════════════════════════════════════════════════
def page_header(badge, title, subtitle):
    st.markdown(f"""
    <div style="background:linear-gradient(105deg,#E8720A 0%,#F89B30 45%,#F5B060 68%,#3AAA6A 85%,#009A44 100%);
                padding:22px 24px 18px;border-radius:18px;position:relative;overflow:hidden;
                margin-bottom:20px;box-shadow:0 8px 32px rgba(232,114,10,.25);">
        <div style="position:absolute;top:-30px;right:-30px;width:150px;height:150px;background:rgba(255,255,255,.1);border-radius:50%;"></div>
        <div style="position:absolute;bottom:-40px;right:100px;width:100px;height:100px;background:rgba(255,255,255,.07);border-radius:50%;"></div>
        <div style="display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.2);
                    border:1px solid rgba(255,255,255,.35);border-radius:99px;padding:5px 13px;margin-bottom:10px;">
            <span style="font-size:11px;font-weight:700;color:#fff;letter-spacing:.4px;">{badge}</span>
        </div>
        <h1 style="color:#fff;font-size:22px;font-weight:900;margin:0 0 5px;letter-spacing:-.4px;
                   text-shadow:0 1px 8px rgba(0,0,0,.15);position:relative;z-index:1;">{title}</h1>
        <p style="color:rgba(255,255,255,.82);font-size:12px;margin:0;position:relative;z-index:1;">{subtitle}</p>
    </div>""", unsafe_allow_html=True)

def kpi_card(icon, value, label, sublabel="", color="#E8720A"):
    bar_color = f"linear-gradient(90deg,{color},{color}88)"
    st.markdown(f"""
    <div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;
                padding:16px 14px 13px;position:relative;overflow:hidden;transition:transform .2s;">
        <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{bar_color};"></div>
        <div style="width:38px;height:38px;border-radius:10px;background:{color}18;
                    display:flex;align-items:center;justify-content:center;font-size:18px;margin-bottom:10px;">{icon}</div>
        <div style="font-size:26px;font-weight:900;letter-spacing:-.8px;color:{color};line-height:1;margin-bottom:3px;">{value}</div>
        <div style="font-size:9px;font-weight:800;letter-spacing:1.2px;text-transform:uppercase;color:#9A7050;">{label}</div>
        <div style="font-size:10px;color:#B09070;margin-top:1px;">{sublabel}</div>
    </div>""", unsafe_allow_html=True)

def section_title(title):
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;margin-top:4px;">
        <div style="width:3px;height:16px;border-radius:99px;background:linear-gradient(180deg,#E8720A,#009A44);"></div>
        <h3 style="font-size:14px;font-weight:800;color:#1A0D00;margin:0;">{title}</h3>
    </div>""", unsafe_allow_html=True)

def sentiment_badge(sentiment):
    cfg = {"Positif":{"bg":"#D6F5E3","c":"#1A6635","b":"#8FDAAC","i":"😊"},
           "Négatif":{"bg":"#FDEAEA","c":"#8B1A1A","b":"#F5AAAA","i":"😠"},
           "Neutre": {"bg":"#FEF3DE","c":"#7A4800","b":"#F5CC80","i":"😐"}}
    c = cfg.get(sentiment, cfg["Neutre"])
    return (f'<span style="display:inline-block;padding:3px 10px;border-radius:99px;'
            f'background:{c["bg"]};color:{c["c"]};border:1px solid {c["b"]};'
            f'font-size:11px;font-weight:700;">{c["i"]} {sentiment}</span>')

def result_card_ml(sentiment, confidence):
    cfg = {"Positif":{"bg":"#EDFAF3","b":"#7DD4A6","c":"#1A6635","i":"😊"},
           "Négatif":{"bg":"#FEF0F0","b":"#F5AAAA","c":"#8B1A1A","i":"😠"},
           "Neutre": {"bg":"#FEF8EC","b":"#F0C060","c":"#7A4800","i":"😐"}}
    c = cfg.get(sentiment, cfg["Neutre"])
    bar_w = int(min(confidence, 100))
    st.markdown(f"""
    <div style="background:{c['bg']};border:1.5px solid {c['b']};border-radius:16px;padding:18px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="background:linear-gradient(135deg,#E8720A,#009A44);color:#fff;
                         padding:3px 10px;border-radius:99px;font-size:10px;font-weight:700;">ML Model</span>
            <span style="font-size:10px;color:#9A7050;">Confiance</span>
        </div>
        <div style="font-size:38px;margin-bottom:6px;">{c['i']}</div>
        <div style="font-size:24px;font-weight:900;color:{c['c']};letter-spacing:-.5px;margin-bottom:12px;">{sentiment}</div>
        <div style="display:flex;justify-content:space-between;font-size:11px;font-weight:600;color:#5A3820;margin-bottom:5px;">
            <span>Score de confiance</span>
            <span style="color:{c['c']};font-weight:800;">{confidence:.1f}%</span>
        </div>
        <div style="background:#EDE0C8;border-radius:99px;overflow:hidden;">
            <div style="width:{bar_w}%;height:7px;background:linear-gradient(90deg,#E8720A,#009A44);border-radius:99px;"></div>
        </div>
    </div>""", unsafe_allow_html=True)

def theme_card(num, name, mots):
    st.markdown(f"""
    <div style="background:#FBF3E4;border:1.5px solid #E8C99A;border-radius:14px;padding:14px;">
        <div style="font-size:9px;font-weight:800;color:#E8720A;letter-spacing:1px;text-transform:uppercase;margin-bottom:5px;">Thème {num:02d}</div>
        <div style="font-weight:800;font-size:13px;color:#1A0D00;margin-bottom:4px;">{name}</div>
        <div style="font-size:10px;color:#9A7050;line-height:1.7;">{' · '.join(mots)}</div>
    </div>""", unsafe_allow_html=True)

def reco_card(priority, label, theme, text):
    cfg = {"CRITIQUE":   {"bg":"#FEF0F0","b":"#F5AAAA","bar":"#C00000","lb":"#FDEAEA","lc":"#8B1A1A"},
           "IMPORTANT":  {"bg":"#FEF5E0","b":"#F0C060","bar":"#E8720A","lb":"#FEF3DE","lc":"#7A4800"},
           "MODERE":     {"bg":"#E8F8EF","b":"#7DD4A6","bar":"#009A44","lb":"#D6F5E3","lc":"#1A6635"},
           "OPPORTUNITE":{"bg":"#E8F8EF","b":"#7DD4A6","bar":"#009A44","lb":"#D6F5E3","lc":"#1A6635"}}
    c = cfg.get(priority, cfg["MODERE"])
    icons = {"CRITIQUE":"🚨","IMPORTANT":"⚠️","MODERE":"📌","OPPORTUNITE":"✅"}
    st.markdown(f"""
    <div style="background:{c['bg']};border:1.5px solid {c['b']};border-radius:14px;
                padding:14px 16px;margin-bottom:10px;position:relative;overflow:hidden;">
        <div style="position:absolute;left:0;top:0;bottom:0;width:4px;background:{c['bar']};border-radius:4px 0 0 4px;"></div>
        <div style="padding-left:10px;">
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:7px;">
                <span style="background:{c['lb']};color:{c['lc']};border:1px solid {c['b']};
                             padding:3px 9px;border-radius:99px;font-size:10px;font-weight:700;">
                    {icons.get(priority,'•')} {priority}</span>
                <span style="font-weight:800;font-size:10px;letter-spacing:.8px;text-transform:uppercase;color:{c['lc']};">{theme}</span>
            </div>
            <p style="font-size:12px;line-height:1.7;color:{c['lc']};margin:0;">{text}</p>
        </div>
    </div>""", unsafe_allow_html=True)

def alert_card(niveau, message, actions, color):
    cfg = {"NORMAL":       {"bg":"#E8F8EF","b":"#7DD4A6","i":"✅","c":"#1A6635"},
           "AVERTISSEMENT":{"bg":"#FEF5E0","b":"#F0C060","i":"⚠️","c":"#7A4800"},
           "CRITIQUE":     {"bg":"#FEF0F0","b":"#F5AAAA","i":"🚨","c":"#8B1A1A"}}
    c = cfg.get(niveau, cfg["NORMAL"])
    acts = "".join([f'<div style="display:flex;gap:7px;align-items:center;margin-bottom:4px;">'
                    f'<div style="width:5px;height:5px;background:{color};border-radius:50%;flex-shrink:0;"></div>'
                    f'<span style="font-size:11.5px;color:{c["c"]};">{a}</span></div>' for a in actions])
    st.markdown(f"""
    <div style="background:{c['bg']};border:1.5px solid {c['b']};border-radius:16px;padding:18px;margin-bottom:14px;">
        <div style="display:flex;align-items:flex-start;gap:14px;">
            <div style="width:44px;height:44px;background:rgba(255,255,255,.6);border:1.5px solid {c['b']};
                        border-radius:12px;display:flex;align-items:center;justify-content:center;
                        font-size:20px;flex-shrink:0;">{c['i']}</div>
            <div style="flex:1;">
                <div style="display:flex;align-items:center;gap:8px;margin-bottom:7px;">
                    <span style="background:{c['bg']};color:{c['c']};border:1px solid {c['b']};
                                 padding:3px 9px;border-radius:99px;font-size:10px;font-weight:700;">{niveau}</span>
                    <span style="font-weight:800;font-size:13px;color:{c['c']};">Niveau d'alerte : {niveau}</span>
                </div>
                <p style="font-size:12px;color:{c['c']};line-height:1.7;margin-bottom:10px;">{message}</p>
                {acts}
            </div>
        </div>
    </div>""", unsafe_allow_html=True)

def progress_steps(current_step):
    steps = ["Nettoyage NLP","Vectorisation","Prédiction ML","Analyse LDA"]
    html = '<div style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 14px;">'
    for i, s in enumerate(steps):
        if i < current_step:
            bg,color,border = "#D6F5E3","#1A6635","#8FDAAC"
            icon = "✓ "
        elif i == current_step:
            bg,color,border = "rgba(232,114,10,.15)","#C04A00","rgba(232,114,10,.3)"
            icon = "⟳ "
        else:
            bg,color,border = "#F0E4CC","#9A7050","#D9AA70"
            icon = ""
        html += (f'<div style="padding:5px 10px;background:{bg};color:{color};'
                 f'border:1px solid {border};border-radius:99px;font-size:10px;font-weight:700;">{icon}{s}</div>')
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

def bar_row(label, val, total, color):
    pct = val / total * 100 if total else 0
    return f"""<div style="margin-bottom:14px;">
        <div style="display:flex;justify-content:space-between;margin-bottom:6px;font-size:13px;font-weight:700;color:#2C1A06;">
            <span>{label}</span><span style="color:{color};">{val:,} &nbsp;({pct:.1f}%)</span></div>
        <div style="background:#EDE0C8;border-radius:99px;height:9px;overflow:hidden;">
            <div style="width:{pct:.1f}%;height:9px;border-radius:99px;background:{color};"></div></div></div>"""

def timing_badge(seconds):
    st.markdown(f"""
    <div style="display:inline-flex;align-items:center;gap:6px;background:#FBF3E4;
                border:1px solid #E8C99A;border-radius:99px;padding:5px 12px;margin-bottom:10px;">
        <span style="font-size:12px;">⏱️</span>
        <span style="font-size:11px;font-weight:700;color:#9A7050;">
            Traitement : <strong style="color:#E8720A;">{seconds:.2f}s</strong>
            &nbsp;·&nbsp; ~{1/seconds*1:.0f} avis/sec si 1 avis
        </span>
    </div>""", unsafe_allow_html=True)

def nlp_pipeline_card(texte_original):
    t1 = texte_original.lower()
    t2 = re.sub(r"[^a-zA-ZÀ-ÿ\s]", " ", t1)
    tokens_raw = t2.split()
    tokens_clean = [w for w in tokens_raw if w not in MOTS_VIDES and len(w) > 2]
    score_lex = _score_lexical(texte_original)
    neg_detectee = any(t in _NEGATEURS for t in [w.lower() for w in tokens_raw])
    neg_html = (
        '<span style="color:#C00000;font-weight:700;">Négation détectée — correction activée</span>'
        if neg_detectee else
        '<span style="color:#1A6635;font-weight:700;">Aucune négation détectée</span>'
    )
    st.markdown(f"""
    <div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:18px;">
        <p style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.08em;color:#9A7050;margin:0 0 14px;">
            Pipeline NLP — Prétraitement étape par étape
        </p>
        <div style="display:flex;flex-direction:column;gap:10px;">
            <div style="background:#FBF3E4;border-radius:10px;padding:10px 14px;">
                <span style="font-size:9px;font-weight:800;color:#E8720A;letter-spacing:.8px;text-transform:uppercase;">① Texte original</span>
                <p style="font-size:12px;color:#2C1A06;margin:4px 0 0;font-style:italic;">"{texte_original[:120]}"</p>
            </div>
            <div style="background:#FBF3E4;border-radius:10px;padding:10px 14px;">
                <span style="font-size:9px;font-weight:800;color:#E8720A;letter-spacing:.8px;text-transform:uppercase;">② Mise en minuscules</span>
                <p style="font-size:12px;color:#2C1A06;margin:4px 0 0;">"{t1[:120]}"</p>
            </div>
            <div style="background:#FBF3E4;border-radius:10px;padding:10px 14px;">
                <span style="font-size:9px;font-weight:800;color:#E8720A;letter-spacing:.8px;text-transform:uppercase;">③ Suppression ponctuation & chiffres</span>
                <p style="font-size:12px;color:#2C1A06;margin:4px 0 0;">"{t2[:120].strip()}"</p>
            </div>
            <div style="background:#FBF3E4;border-radius:10px;padding:10px 14px;">
                <span style="font-size:9px;font-weight:800;color:#E8720A;letter-spacing:.8px;text-transform:uppercase;">④ Tokenisation</span>
                <p style="font-size:12px;color:#2C1A06;margin:4px 0 0;">{len(tokens_raw)} tokens → [{' | '.join(tokens_raw[:8])}{'...' if len(tokens_raw)>8 else ''}]</p>
            </div>
            <div style="background:#FBF3E4;border:1px solid #E8C99A;border-radius:10px;padding:10px 14px;">
                <span style="font-size:9px;font-weight:800;color:#E8720A;letter-spacing:.8px;text-transform:uppercase;">⑤ Analyse de négation (FR/EN)</span>
                <p style="font-size:12px;color:#2C1A06;margin:4px 0 0;">{neg_html} — score lexical : {score_lex:+d}</p>
            </div>
            <div style="background:#D6F5E3;border:1px solid #8FDAAC;border-radius:10px;padding:10px 14px;">
                <span style="font-size:9px;font-weight:800;color:#1A6635;letter-spacing:.8px;text-transform:uppercase;">⑥ Suppression mots vides → Vecteur TF-IDF</span>
                <p style="font-size:12px;color:#1A6635;margin:4px 0 0;font-weight:600;">{len(tokens_clean)} tokens conservés → [{' · '.join(tokens_clean[:10])}{'...' if len(tokens_clean)>10 else ''}]</p>
            </div>
        </div>
    </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PLOTLY THEME & FONCTIONS
# ══════════════════════════════════════════════════════════════════════════════
def apply_theme(fig):
    fig.update_layout(
        font_family="Plus Jakarta Sans", font_color="#9A7050",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10,r=10,t=30,b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)", borderwidth=0, font=dict(size=11,color="#9A7050")),
    )
    fig.update_xaxes(gridcolor="rgba(185,120,40,.15)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(185,120,40,.15)", zeroline=False)
    return fig

def donut_chart(pos, neg, neu):
    total = pos + neg + neu
    fig = go.Figure(go.Pie(
        labels=["Positif","Négatif","Neutre"], values=[pos,neg,neu], hole=0.56,
        marker=dict(colors=["#009A44","#C00000","#E8A020"], line=dict(color="#FDF8F0",width=3)),
        textfont=dict(family="Plus Jakarta Sans",size=12),
    ))
    fig.update_traces(hovertemplate="%{label}: %{value:,}<extra></extra>")
    apply_theme(fig)
    fig.update_layout(showlegend=True,
                      legend=dict(orientation="h",yanchor="bottom",y=-0.2,xanchor="center",x=0.5),
                      annotations=[dict(text=f"<b>{total:,}</b>",x=0.5,y=0.5,font_size=18,showarrow=False,
                                        font=dict(color="#2C1A06",family="Plus Jakarta Sans"))])
    return fig

def bar_horizontal(labels, values):
    colors = [f"rgba(232,114,10,{max(0.25,1-i*0.07):.2f})" for i in range(len(labels))]
    fig = go.Figure(go.Bar(x=values,y=labels,orientation="h",
                           marker=dict(color=colors,line=dict(width=0)),
                           text=values,textposition="outside",textfont=dict(size=11,color="#9A7050")))
    apply_theme(fig)
    fig.update_layout(yaxis=dict(autorange="reversed",gridcolor="rgba(0,0,0,0)"))
    return fig

def line_chart(df, x_col, y_cols):
    colors     = {"Positifs":"#009A44","Négatifs":"#C00000","Neutres":"#E8A020"}
    fillcolors = {"Positifs":"rgba(0,154,68,0.06)","Négatifs":"rgba(192,0,0,0.06)","Neutres":"rgba(232,160,32,0.06)"}
    fig = go.Figure()
    for col in y_cols:
        c  = colors.get(col,"#E8720A")
        fc = fillcolors.get(col,"rgba(232,114,10,0.06)")
        fig.add_trace(go.Scatter(x=df[x_col],y=df[col],name=col,
                                 line=dict(color=c,width=2.5),fill="tozeroy",
                                 fillcolor=fc,mode="lines+markers",marker=dict(size=6)))
    apply_theme(fig)
    fig.update_layout(legend=dict(orientation="h",y=-0.2))
    return fig

def bar_f1(models, f1_scores, best_idx=1):
    colors = ["#E8720A" if i==best_idx else "rgba(232,114,10,.35)" for i in range(len(models))]
    fig = go.Figure(go.Bar(x=models,y=f1_scores,marker=dict(color=colors,line=dict(width=0)),
                           text=[f"{v:.1f}%" for v in f1_scores],textposition="outside",textfont=dict(size=11)))
    fig.add_hline(y=max(f1_scores),line=dict(color="#009A44",dash="dash",width=1.5),
                  annotation_text="Champion",annotation=dict(font=dict(color="#007A36",size=11)))
    apply_theme(fig)
    fig.update_layout(yaxis=dict(range=[min(f1_scores)-5,max(f1_scores)+5]))
    return fig

def radar_chart(models_data):
    categories = ["Accuracy","Precision","Recall","F1-Score"]
    colors     = ["#E8720A","#009A44","#7C3AED"]
    fill_colors = ["rgba(232,114,10,0.07)","rgba(0,154,68,0.07)","rgba(124,58,237,0.07)"]
    fig = go.Figure()
    for i,(name,vals) in enumerate(models_data.items()):
        c  = colors[i % len(colors)]
        fc = fill_colors[i % len(fill_colors)]
        fig.add_trace(go.Scatterpolar(r=vals+[vals[0]],theta=categories+[categories[0]],
                                      name=name,line=dict(color=c,width=2),fill="toself",fillcolor=fc))
    apply_theme(fig)
    fig.update_layout(polar=dict(radialaxis=dict(visible=False),
                                 angularaxis=dict(gridcolor="rgba(185,120,40,.2)"),
                                 bgcolor="rgba(0,0,0,0)"),
                      legend=dict(orientation="h",y=-0.15))
    return fig

def gauge_chart(score):
    color = "#009A44" if score>=70 else "#E8720A" if score>=50 else "#C00000"
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        number=dict(suffix="%",font=dict(size=32,color=color,family="Plus Jakarta Sans")),
        gauge=dict(axis=dict(range=[0,100],tickfont=dict(size=10,color="#9A7050")),
                   bar=dict(color=color,thickness=0.3),bgcolor="rgba(0,0,0,0)",borderwidth=0,
                   steps=[dict(range=[0,50],color="rgba(192,0,0,.1)"),
                          dict(range=[50,70],color="rgba(232,114,10,.1)"),
                          dict(range=[70,100],color="rgba(0,154,68,.1)")],
                   threshold=dict(line=dict(color=color,width=3),thickness=0.8,value=score)),
    ))
    apply_theme(fig)
    fig.update_layout(height=220,margin=dict(l=20,r=20,t=20,b=20))
    return fig

def confusion_matrix_chart(matrix, labels=["Négatif","Neutre","Positif"]):
    fig = go.Figure(go.Heatmap(z=matrix,x=labels,y=labels,
                               colorscale=[[0,"#FEF8EC"],[0.5,"#F89B30"],[1,"#7A3000"]],showscale=False,
                               text=[[f"{v}<br>{v/sum(row)*100:.0f}%" for v,row in zip(r,matrix)] for r in matrix],
                               texttemplate="%{text}",textfont=dict(size=11,family="Plus Jakarta Sans")))
    apply_theme(fig)
    fig.update_layout(xaxis=dict(title="Prédit",side="bottom"),yaxis=dict(title="Réel",autorange="reversed"),height=260)
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# LDA RÉEL
# ══════════════════════════════════════════════════════════════════════════════
NOMS_THEMES = {
    0: "Qualité produit", 1: "Livraison & délais", 2: "Service client", 3: "Prix & valeur"
}

def run_lda(textes, n_topics=4, n_mots=6):
    if not LDA_OK or len(textes) < 10:
        return None
    try:
        vect = LDAVectorizer(stop_words=list(MOTS_VIDES), max_features=300, min_df=2)
        X = vect.fit_transform(textes)
        if X.shape[0] < n_topics:
            return None
        lda = LatentDirichletAllocation(n_components=n_topics, random_state=42, max_iter=10)
        lda.fit(X)
        vocab = vect.get_feature_names_out()
        topics = []
        for i, comp in enumerate(lda.components_):
            top_words = [vocab[j] for j in comp.argsort()[-n_mots:][::-1]]
            topics.append(top_words)
        return topics
    except Exception:
        return None


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPING
# ══════════════════════════════════════════════════════════════════════════════
def _extraire_textes_html(html, selector, limit):
    """Extrait les textes depuis un contenu HTML brut."""
    soup = BeautifulSoup(html, "html.parser")
    textes = []
    for el in soup.select(selector)[:limit]:
        t = el.get_text(strip=True)
        if 20 <= len(t) <= 1000:
            textes.append(t)
    if not textes:
        for el in soup.find_all(["p","li","span","div"])[:200]:
            t = el.get_text(strip=True)
            if 30 <= len(t) <= 500:
                textes.append(t)
        textes = list(dict.fromkeys(textes))[:limit]
    return textes


def _scrape_selenium(url, selector, limit):
    """Fallback Selenium pour les pages JavaScript dynamiques."""
    opts = ChromeOptions()
    opts.add_argument("--headless")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    driver = webdriver.Chrome(options=opts)
    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        html = driver.page_source
        return _extraire_textes_html(html, selector, limit)
    finally:
        driver.quit()


def scrape_url(url, selector="p, .review, .comment, [class*='review'], [class*='comment']", limit=50):
    if not SCRAPING_OK:
        return [], "Module requests/BeautifulSoup non installé."
    # ── Tentative 1 : requête HTTP simple ─────────────────────────────────────
    try:
        headers = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        r = requests.get(url, headers=headers, timeout=12)
        if r.status_code == 200:
            textes = _extraire_textes_html(r.text, selector, limit)
            if textes:
                return textes, f"✅ {len(textes)} textes extraits (HTTP)"
    except Exception:
        pass

    # ── Tentative 2 : Selenium (pages JS dynamiques) ──────────────────────────
    if SELENIUM_OK:
        try:
            textes = _scrape_selenium(url, selector, limit)
            if textes:
                return textes, f"✅ {len(textes)} textes extraits (Selenium — rendu JS)"
            return [], "Page chargée via Selenium mais aucun texte trouvé. Ajustez le sélecteur CSS."
        except Exception as e:
            return [], f"Selenium : {e}"

    return [], "Aucun texte extrait. Essayez un autre sélecteur CSS ou utilisez la Saisie en lot."


# ══════════════════════════════════════════════════════════════════════════════
# MODÈLE
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_resource
def charger_modele():
    try:
        with open("modele_sentiment.pkl","rb") as f: modele = pickle.load(f)
        with open("vectorizer.pkl","rb") as f:       vectorizer = pickle.load(f)
        return modele, vectorizer
    except FileNotFoundError:
        return None, None

modele, vectorizer = charger_modele()

for key in ("resultats_csv","stats","colonne_avis","col_produit","col_region"):
    if key not in st.session_state: st.session_state[key] = None

MOTS_VIDES = {
    "le","la","les","de","du","des","un","une","et","en","à","au","aux","ce","se","sa","son","ses",
    "mon","ma","mes","je","tu","il","elle","nous","vous","ils","elles","on","que","qui",
    "par","sur","pour","dans","avec","est","sont","était","ont","avoir","être","the","is",
    "it","in","of","and","a","to","that","was","very","i","my","me","but","not","as","be","so",
    "its","this","ca","c","d","l","j","m","n","y","s","qu","tout","aussi","car","même",
}

# ── Analyse lexicale de négation ──────────────────────────────────────────────
_NEGATEURS = {
    "ne","n","pas","jamais","plus","rien","aucun","aucune","sans","non","nul","nulle",
    "nullement","guère","point","ni","never","not","no",
}

# Mots positifs (score +1, score -2 si précédé/suivi d'un négateur)
_MOTS_POS = {
    # Français standard
    "aime","adore","bien","bon","bonne","super","excellent","excellente","parfait","parfaite",
    "génial","géniale","magnifique","rapide","recommande","satisfait","satisfaite",
    "top","content","contente","heureux","heureuse","utile","efficace","beau","belle",
    "agréable","sympa","impeccable","nickel","pro","propre","correct","correcte",
    "pratique","livré","livraison","conforme","fiable","solide","soigné","soignée",
    "réactif","réactive","professionnel","professionnelle","authentique","original","originale",
    "sérieux","sérieuse","qualité","supérieure","attentes","rapport",
    "love","great","good","nice","amazing","wonderful","happy","pleased","like","enjoy",
    # Nouchi / argot ivoirien — mots positifs pouvant être niés
    "bonbon","kiffé","kiffer","kiffe","carré","carrée","chaud","chaude","frais","fraîche",
    "valide","tip","wôh","djo","wê","solide",
}

# Mots fortement négatifs (score -2 seuls, double négation = 0)
_MOTS_NEG_FORT = {
    "mauvais","mauvaise","horrible","catastrophe","catastrophique","arnaque","escroquerie",
    "désastreux","désastreuse","pitoyable","honteux","aberrant","terrible","awful","worst",
    # Nouchi ivoirien — mots négatifs
    "jahim","dohis","djah","gawou","gbê",
    # Anglais standalone négatif
    "no","nope","never",
}

# Mots modérément négatifs (score -1, double négation = +1)
_MOTS_NEG_MOD = {
    "décevant","décevante","problème","problèmes","déçu","déçue","lent","lente","cher","chère",
    "faux","fausse","cassé","cassée","défectueux","défectueuse","inutile","regret","regrette",
    "dommage","difficile","impossible","retard","insatisfait","insatisfaite","voleur","médiocre",
    "nul","nulle","bad","poor","ugly","slow","broken","useless","abîmé","abîmée",
}

# Phrases directement négatives (matching sur texte normalisé, score -2 chacune)
_PHRASES_NEG = {
    "j aime pas","jaime pas","je n aime pas","je naime pas",
    "pas bon","pas bonne","pas bien","pas fiable","pas satisfait","pas satisfaite",
    "pas du tout","pas top","pas terrible","pas correct","pas conforme",
    "mauvaise qualite","mauvaise qualité","mauvais produit","mauvaise livraison",
    "c est b","c est dohis","no good","not good","not great",
}

# Phrases directement positives (matching sur texte normalisé, score +2 chacune)
_PHRASES_POS = {
    # Français standard
    "je recommande","tres bonne qualite","très bonne qualité","bonne qualite","bonne qualité",
    "rapport qualite prix","rapport qualité prix","qualite superieure","qualité supérieure",
    "depasse mes attentes","dépasse mes attentes","sans hesiter","sans hésiter",
    "rien a redire","rien à redire","tout est nickel","dans les delais","dans les délais",
    "je le conseille","je valide","jamais decu","jamais déçu","pas de contrefacon",
    "service client reactif","service client réactif","emballage soigne","emballage soigné",
    "produit conforme","livraison rapide","je commande a nouveau","je commande à nouveau",
    "client fidele","client fidèle","pas de probleme","pas de problème",
    "tres satisfait","très satisfait","super article","bien fini","bien recu","bien reçu",
    "rien n etait","rien n était","c est la qualite","c est la qualité",
    "franchement c est","continue comme ca","continue comme ça","je pensais c est faux",
    "j ai montre","j ai montré","mon frere","mon gars tu m as pas decu",
    "dieu merci","merci pour ce super","je vais revenir","vite vite",
    # Nouchi / argot ivoirien
    "tip top","c est carre","c est carré","c est frais","vraiment tip top",
    "pas du chinois","c est pas du chinois","c est du serieux","c est du sérieux",
    "pas du bluff","j ai kiffe","j ai kiffé","kiffe fort","kiffer fort",
    "c est trop bien","trop bonbon","c est chaud","la vraie qualite","la vraie qualité",
    "la vrai qualite","la vrai qualité","je reviens",
    "tout le monde veut","je dis merci","tu vends bien","c est pas cher et c est bien",
    "c est trop bonbon","vraiment tip top","c est carre","c est pas du bluff",
}

def _normaliser_texte(texte):
    """Minuscules + apostrophes normalisées."""
    return re.sub(r"[''`´]", " ", texte.lower())

def _score_lexical(texte):
    """Score de sentiment lexical avec gestion de la négation (FR/EN/Nouchi).
    Retourne un entier : positif = sentiment positif, négatif = sentiment négatif."""
    t_norm = _normaliser_texte(texte)
    score = 0

    # ① Phrases positives directes
    for phrase in _PHRASES_POS:
        if phrase in t_norm:
            score += 2

    # ② Phrases négatives directes
    for phrase in _PHRASES_NEG:
        if phrase in t_norm:
            score -= 2

    # ③ Analyse token par token
    tokens = re.findall(r"\b\w+\b", t_norm)
    for i, tok in enumerate(tokens):
        avant = tokens[max(0, i-2):i]
        apres = tokens[i+1:min(len(tokens), i+3)]
        neg_avant = any(t in _NEGATEURS for t in avant)
        neg_apres = any(t in _NEGATEURS for t in apres)

        if tok in _MOTS_POS:
            score += -2 if (neg_avant or neg_apres) else 1
        elif tok in _MOTS_NEG_FORT:
            score += 0 if neg_avant else -2
        elif tok in _MOTS_NEG_MOD:
            score += 1 if neg_avant else -1

    return score

def normaliser_label(label):
    s = str(label).lower().strip()
    if s in ("positif","positive","pos","1","2"): return "Positif"
    if s in ("negatif","négatif","negative","neg","-1","0"): return "Négatif"
    return "Neutre"

def analyser_avis(texte):
    if not modele or not vectorizer: return None, None
    vec        = vectorizer.transform([texte])
    pred       = modele.predict(vec)[0]
    conf       = max(modele.predict_proba(vec)[0])*100 if hasattr(modele,"predict_proba") else 50.0
    label_ml   = normaliser_label(pred)
    score_lex  = _score_lexical(texte)

    # Correction par analyse lexicale quand la négation est forte et le modèle se trompe
    if score_lex <= -2 and label_ml == "Positif":
        return "Négatif", round(max(55.0, 100.0 - conf), 1)
    if score_lex >= 2 and label_ml == "Négatif":
        return "Positif", round(max(55.0, 100.0 - conf), 1)

    return pred, conf

def mots_frequents(textes, n=10):
    mots = []
    for t in textes:
        if pd.isna(t): continue
        for w in str(t).lower().split():
            w2 = w.strip(".,!?;:\"'()[]")
            if w2 not in MOTS_VIDES and len(w2) > 2: mots.append(w2)
    return Counter(mots).most_common(n)

def analyser_dataframe(df, colonne):
    t0 = time.time()
    df_a = df.copy().dropna(subset=[colonne])
    df_a[colonne] = df_a[colonne].astype(str)
    preds = modele.predict(vectorizer.transform(df_a[colonne]))
    df_a["Sentiment"] = [normaliser_label(p) for p in preds]
    if hasattr(modele,"predict_proba"):
        pr = modele.predict_proba(vectorizer.transform(df_a[colonne]))
        df_a["Confiance (%)"] = (pr.max(axis=1)*100).round(1)
    elapsed = time.time() - t0
    counts = df_a["Sentiment"].value_counts()
    total  = len(df_a)
    pos = int(counts.get("Positif",0))
    neg = int(counts.get("Négatif",0))
    neu = int(counts.get("Neutre",0))
    sat = pos/total*100 if total else 0.0
    return df_a, elapsed, {"total":total,"positifs":pos,"negatifs":neg,"neutres":neu,"satisfaction":sat}


# ══════════════════════════════════════════════════════════════════════════════
# INJECT CSS + SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
inject_css()

with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:8px 0 14px;">
        <div style="width:48px;height:48px;background:linear-gradient(135deg,#E8720A,#F89B30,#009A44);
                    border-radius:14px;display:inline-flex;align-items:center;justify-content:center;
                    font-size:24px;box-shadow:0 4px 14px rgba(232,114,10,.3);margin-bottom:8px;">🇨🇮</div>
        <div style="font-size:16px;font-weight:900;color:#1A0D00;">SentimentCI</div>
        <div style="display:inline-flex;align-items:center;gap:5px;background:rgba(232,114,10,.1);
                    border:1px solid rgba(232,114,10,.25);border-radius:99px;padding:3px 10px;margin-top:4px;">
            <div style="width:6px;height:6px;background:#009A44;border-radius:50%;box-shadow:0 0 5px rgba(0,154,68,.6);"></div>
            <span style="font-size:9px;font-weight:700;color:#B05000;letter-spacing:.5px;">Plateforme IA · NLP &amp; ML</span>
        </div>
    </div>""", unsafe_allow_html=True)

    page = st.radio("", [
        "✦  Analyse manuelle",
        "🌐  Collecte automatique",
        "⊞  Analyse CSV",
        "◈  Comparaison modèles",
        "◉  Rapport stratégique",
        "▲  Évolution temporelle",
        "🗄️  Base de données",
        "✏️  Annotation manuelle",
    ], label_visibility="collapsed")

    st.markdown("<hr>", unsafe_allow_html=True)

    status_html = (
        """<div style="background:rgba(0,154,68,.12);border:1px solid rgba(0,154,68,.35);border-radius:12px;padding:11px 13px;">
            <div style="display:flex;align-items:center;gap:8px;">
                <div style="width:7px;height:7px;background:#009A44;border-radius:50%;box-shadow:0 0 6px rgba(0,154,68,.5);"></div>
                <div><div style="font-size:11px;font-weight:800;color:#007A36 !important;">Modèle opérationnel</div>
                <div style="font-size:10px;color:#5A8060 !important;">Régression Log. · TF-IDF</div></div>
            </div></div>"""
        if modele else
        """<div style="background:rgba(192,0,0,.1);border:1px solid rgba(192,0,0,.3);border-radius:12px;padding:11px 13px;">
            <span style="font-size:11px;font-weight:800;color:#8B1A1A !important;">❌ Modèle introuvable</span>
            <div style="font-size:10px;color:#C05050 !important;margin-top:3px;">Vérifiez les fichiers .pkl</div></div>"""
    )
    st.markdown(status_html, unsafe_allow_html=True)
    st.markdown("""<div style="text-align:center;margin-top:14px;">
        <div style="font-size:9.5px;color:#B08050;line-height:1.7;">🎓 Master 2 · NLP &amp; ML<br>Côte d'Ivoire · 2025</div>
    </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — ANALYSE MANUELLE
# ══════════════════════════════════════════════════════════════════════════════
def page_analyse_manuelle():
    page_header("🔍 Analyse en temps réel","Analyse Manuelle d'un Avis",
                "Collez ou rédigez un avis client et obtenez une classification instantanée")
    if not modele:
        st.error("Modèle introuvable — vérifiez que `modele_sentiment.pkl` et `vectorizer.pkl` sont présents.")
        return

    # ── Exemples de test rapides ──────────────────────────────────────────────
    if "avis_exemple" not in st.session_state:
        st.session_state["avis_exemple"] = ""

    _EXEMPLES = {
        "Positifs FR": [
            "Très bonne qualité, je recommande !",
            "Livraison rapide, merci ! Produit conforme à la description.",
            "Excellent rapport qualité-prix, je suis très satisfait de mon achat.",
            "Produit solide et bien fini, emballage soigné, rien n'était abîmé.",
            "Service client réactif et professionnel. Le produit dépasse mes attentes.",
            "Rien à redire, tout est nickel. Je commande à nouveau sans hésiter.",
        ],
        "Positifs Nouchi": [
            "C'est trop bonbon ce truc là ! Wôh le produit est vraiment tip-top !",
            "J'ai reçu mon colis, c'est carré ! Le machin est solide, c'est pas du chinois !",
            "Franchement c'est la qualité là ! Mon gars tu m'as pas déçu !",
            "Le truc est arrivé vite vite, j'ai kiffé ! Je vais revenir !",
            "C'est du sérieux, c'est pas du bluff ! Wôh j'ai kiffé fort, je recommande à 100% !",
            "Mon frère c'est la vrai qualité-là ! Je pensais c'est faux mais c'est l'original !",
        ],
        "Négatifs": [
            "j'aime pas",
            "pas bon",
            "mauvais",
            "no",
            "jahim",
            "c'est dohis",
            "mauvaise qualité, pas fiable du tout.",
            "C'est b, je suis pas satisfait, le produit est mauvaise qualité.",
        ],
    }

    section_title("Exemples de test rapides")
    tabs_ex = st.tabs(list(_EXEMPLES.keys()))
    for tab, (categorie, phrases) in zip(tabs_ex, _EXEMPLES.items()):
        with tab:
            cols = st.columns(2)
            for i, phrase in enumerate(phrases):
                if cols[i % 2].button(phrase[:55] + ("…" if len(phrase) > 55 else ""),
                                      key=f"ex_{categorie}_{i}",
                                      use_container_width=True):
                    st.session_state["avis_exemple"] = phrase

    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([3,1], gap="large")
    with col_left:
        st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:20px 20px 14px;">
            <p style="font-weight:800;color:#2C1A06;margin:0 0 12px;font-size:11px;text-transform:uppercase;letter-spacing:.08em;">✍️ Saisie de l'avis client</p>""",
            unsafe_allow_html=True)
        avis = st.text_area("avis", value=st.session_state["avis_exemple"],
                            placeholder="Rédigez ou collez ici l'avis client…\n\nEx: La livraison était rapide et le produit correspond exactement à la description !",
                            height=190, label_visibility="collapsed")
        btn = st.button("🚀  Analyser le sentiment", use_container_width=True, type="primary")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:18px;">
            <p style="font-weight:800;color:#2C1A06;margin:0 0 13px;font-size:11px;text-transform:uppercase;letter-spacing:.08em;">Légende</p>
            <div style="display:flex;align-items:center;gap:11px;padding:10px 12px;background:#D6F5E3;border-radius:12px;margin-bottom:8px;border:1px solid #8FDAAC;">
                <span style="font-size:1.4rem;">😊</span>
                <div><div style="font-weight:800;color:#1A6635;font-size:12px;">Positif</div><div style="color:#5A8060;font-size:10px;">Avis favorable</div></div>
            </div>
            <div style="display:flex;align-items:center;gap:11px;padding:10px 12px;background:#FDEAEA;border-radius:12px;margin-bottom:8px;border:1px solid #F5AAAA;">
                <span style="font-size:1.4rem;">😠</span>
                <div><div style="font-weight:800;color:#8B1A1A;font-size:12px;">Négatif</div><div style="color:#A05050;font-size:10px;">Avis défavorable</div></div>
            </div>
            <div style="display:flex;align-items:center;gap:11px;padding:10px 12px;background:#FEF3DE;border-radius:12px;border:1px solid #F5CC80;">
                <span style="font-size:1.4rem;">😐</span>
                <div><div style="font-weight:800;color:#7A4800;font-size:12px;">Neutre</div><div style="color:#9A7050;font-size:10px;">Avis mitigé</div></div>
            </div>
        </div>""", unsafe_allow_html=True)

    if btn:
        if not avis.strip():
            st.warning("Veuillez saisir un avis avant de lancer l'analyse.")
            return
        t0 = time.time()
        with st.spinner("Analyse…"):
            prediction, confiance = analyser_avis(avis)
        elapsed = time.time() - t0

        if not prediction:
            st.error("Erreur lors de l'analyse.")
            return

        label = normaliser_label(prediction)
        st.markdown("<br>", unsafe_allow_html=True)
        section_title("Résultat de l'analyse")
        timing_badge(elapsed)

        col_r1, col_r2 = st.columns(2, gap="large")
        with col_r1:
            result_card_ml(label, confiance or 0)
        with col_r2:
            if confiance:
                st.markdown(f"""
                <div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:22px;">
                    <div style="font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.1em;color:#9A7050;margin-bottom:10px;">Indice de confiance</div>
                    <div style="display:flex;align-items:baseline;gap:4px;margin-bottom:14px;">
                        <span style="font-size:3rem;font-weight:900;color:#2C1A06;line-height:1;letter-spacing:-1px;">{confiance:.1f}</span>
                        <span style="font-size:1.4rem;font-weight:700;color:#9A7050;">%</span>
                    </div>
                    <div style="background:#EDE0C8;border-radius:99px;height:10px;overflow:hidden;">
                        <div style="width:{confiance:.0f}%;height:10px;border-radius:99px;background:linear-gradient(90deg,#E8720A,#009A44);"></div>
                    </div>
                    <div style="display:flex;justify-content:space-between;margin-top:6px;font-size:10px;color:#9A7050;font-weight:600;">
                        <span>0%</span><span>50%</span><span>100%</span></div>
                    <div style="margin-top:12px;">{sentiment_badge(label)}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        section_title("Pipeline NLP — Visualisation du prétraitement")
        nlp_pipeline_card(avis)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — COLLECTE AUTOMATIQUE
# ══════════════════════════════════════════════════════════════════════════════
def page_collecte_automatique():
    page_header("🌐 Module de collecte","Collecte Automatique des Avis",
                "Scraping web, saisie en lot ou données de démonstration")

    tab1, tab2, tab3 = st.tabs(["🔗 Scraping URL","📝 Saisie en lot","🎭 Données démo"])

    with tab1:
        section_title("Extraction depuis une URL")
        sel_badge = (
            """<span style="background:#DCFCE7;color:#166534;font-size:10px;font-weight:800;
            border-radius:99px;padding:2px 8px;margin-left:8px;">✅ Selenium actif — JS supporté</span>"""
            if SELENIUM_OK else
            """<span style="background:#FEF9C3;color:#854D0E;font-size:10px;font-weight:800;
            border-radius:99px;padding:2px 8px;margin-left:8px;">⚠️ pip install selenium pour JS</span>"""
        )
        st.markdown(f"""<div style="background:#F0FDF4;border:1.5px solid #BBF7D0;border-radius:14px;padding:14px 16px;margin-bottom:14px;">
            <p style="font-size:12px;color:#166534;margin:0 0 6px;font-weight:700;">
                ✅ Plateformes supportées {sel_badge}
            </p>
            <p style="font-size:12px;color:#4A7050;margin:0;line-height:1.8;">
            🛒 <b>Amazon</b> — pages produits &amp; avis clients &nbsp;|&nbsp;
            📘 <b>Facebook</b> — pages publiques &amp; avis &nbsp;|&nbsp;
            ⭐ <b>Google Reviews</b> — avis établissements<br>
            🛍️ <b>Jumia / CoinAfrique</b> — marketplaces africaines &nbsp;|&nbsp;
            💬 <b>Forums &amp; blogs</b> — tout site d'avis ou commentaires<br>
            <span style="font-size:11px;color:#6A8A70;">
            🔄 Moteur double : HTTP simple → Selenium (JS dynamique) si nécessaire
            </span>
            </p></div>""", unsafe_allow_html=True)

        if not SCRAPING_OK:
            st.warning("Installez `requests` et `beautifulsoup4` : `pip install requests beautifulsoup4`")
        else:
            col_url, col_sel = st.columns([2,1], gap="large")
            with col_url:
                url = st.text_input("URL de la page à analyser", placeholder="https://exemple.com/avis")
            with col_sel:
                selector = st.text_input("Sélecteur CSS (optionnel)", value="p, .review, .comment", help="Sélecteur CSS pour cibler les éléments")
            limit = st.slider("Nombre max d'avis", 10, 200, 50)

            if st.button("🔍 Lancer le scraping", type="primary"):
                if not url:
                    st.warning("Entrez une URL valide.")
                else:
                    with st.spinner("Scraping en cours…"):
                        textes, msg = scrape_url(url, selector, limit)
                    st.info(msg)
                    if textes and modele:
                        df_scrap = pd.DataFrame({"Avis": textes})
                        df_res, elapsed, stats = analyser_dataframe(df_scrap, "Avis")
                        st.session_state["resultats_csv"] = df_res
                        st.session_state["colonne_avis"] = "Avis"
                        st.session_state["stats"] = stats
                        timing_badge(elapsed)
                        st.success(f"✅ {stats['total']} avis analysés — Satisfaction : {stats['satisfaction']:.1f}%")
                        st.dataframe(df_res[["Avis","Sentiment","Confiance (%)"]].head(20), use_container_width=True)
                        analyse_id = save_analyse(url, stats["total"], stats["positifs"],
                                                  stats["negatifs"], stats["neutres"],
                                                  stats["satisfaction"], f"Scraping: {url}")
                        save_avis_batch(analyse_id, df_res, "Avis")
                        st.success("💾 Résultats sauvegardés en base de données.")

    with tab2:
        section_title("Saisie manuelle en lot")
        st.markdown("""<p style="font-size:12px;color:#9A7050;">Collez vos avis, <strong>un par ligne</strong>.</p>""", unsafe_allow_html=True)
        lot = st.text_area("Avis (un par ligne)", height=250, placeholder="Super produit, livraison rapide !\nService client catastrophique...\nQualité correcte pour le prix.")
        source_lot = st.text_input("Source (ex: Google Reviews, Facebook…)", value="Saisie manuelle")

        if st.button("🚀 Analyser le lot", type="primary"):
            lignes = [l.strip() for l in lot.split("\n") if l.strip() and len(l.strip()) > 5]
            if not lignes:
                st.warning("Entrez au moins un avis.")
            elif not modele:
                st.error("Modèle introuvable.")
            else:
                df_lot = pd.DataFrame({"Avis": lignes})
                with st.spinner("Analyse…"):
                    df_res, elapsed, stats = analyser_dataframe(df_lot, "Avis")
                st.session_state.update({"resultats_csv":df_res,"colonne_avis":"Avis","stats":stats})
                timing_badge(elapsed)
                c1,c2,c3,c4 = st.columns(4, gap="medium")
                with c1: kpi_card("📋",f"{stats['total']}","Total","",color="#E8720A")
                with c2: kpi_card("😊",f"{stats['positifs']}","Positifs","",color="#009A44")
                with c3: kpi_card("😠",f"{stats['negatifs']}","Négatifs","",color="#C00000")
                with c4: kpi_card("😐",f"{stats['neutres']}","Neutres","",color="#E8A020")
                st.dataframe(df_res, use_container_width=True)
                analyse_id = save_analyse(source_lot, stats["total"], stats["positifs"],
                                          stats["negatifs"], stats["neutres"], stats["satisfaction"], source_lot)
                save_avis_batch(analyse_id, df_res, "Avis")
                st.success("💾 Résultats sauvegardés en base de données.")

    with tab3:
        section_title("Données de démonstration")
        st.markdown("""<p style="font-size:12px;color:#9A7050;">Chargez un jeu de données simulé pour explorer toutes les fonctionnalités.</p>""", unsafe_allow_html=True)
        avis_demo = [
            "Excellent produit, très satisfait de la qualité !","Livraison ultra rapide, emballage parfait.",
            "Le produit ne correspond pas du tout à la description.","Service client incompétent, aucune réponse.",
            "Qualité correcte pour le prix, rien d'exceptionnel.","Très bonne expérience d'achat, je recommande.",
            "Déçu par la qualité du matériau, ça casse vite.","Prix un peu élevé mais la qualité est au rendez-vous.",
            "Neutre, ni bon ni mauvais.","Super rapport qualité-prix, achat recommandé !",
            "Retard de livraison, produit endommagé à la réception.","Parfait, exactement ce que je cherchais !",
            "Le service après-vente est réactif et professionnel.","Produit de mauvaise qualité, retour effectué.",
            "Agréablement surpris par la qualité pour ce tarif.","Emballage soigné, produit conforme.",
            "Très déçu, jamais je ne recommanderai cette boutique.","Bon produit, livraison un peu longue.",
            "Qualité médiocre, prix trop élevé.","Parfait pour mes besoins, rien à redire !",
        ]
        if st.button("🎭 Charger les données démo", type="primary"):
            if not modele:
                st.error("Modèle introuvable.")
            else:
                df_demo = pd.DataFrame({"Avis": avis_demo, "Produit":["Smartphone","Tablette"]*10, "Région":["Abidjan","Bouaké","San-Pédro","Yamoussoukro","Daloa"]*4})
                with st.spinner("Analyse…"):
                    df_res, elapsed, stats = analyser_dataframe(df_demo, "Avis")
                st.session_state.update({"resultats_csv":df_res,"colonne_avis":"Avis","stats":stats,
                                         "col_produit":"Produit","col_region":"Région"})
                timing_badge(elapsed)
                st.success(f"✅ {stats['total']} avis démo analysés. Naviguez vers **Analyse CSV** pour explorer.")
                st.dataframe(df_res, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — ANALYSE CSV
# ══════════════════════════════════════════════════════════════════════════════
def page_analyse_csv():
    page_header("📂 Traitement en masse","Analyse par Fichier CSV",
                "Importez votre fichier d'avis clients pour une analyse complète — avec LDA, pipeline NLP et analyse par produit/région")
    if not modele:
        st.error("Modèle introuvable.")
        return

    col_up, col_tip = st.columns([3,1], gap="large")
    with col_up:
        fichier = st.file_uploader("Importer un fichier CSV", type=["csv"])
    with col_tip:
        st.markdown("""<div style="background:#FBF3E4;border:1.5px solid #E8C99A;border-radius:14px;padding:14px 16px;margin-top:28px;">
            <p style="font-weight:800;color:#E8720A;margin:0 0 7px;font-size:12px;">💡 Format attendu</p>
            <p style="color:#9A7050;font-size:11px;margin:0;line-height:1.6;">
                CSV UTF-8 avec colonnes :<br>• <b>texte</b> — avis (obligatoire)<br>
                • <b>produit</b> — produit (optionnel)<br>• <b>region</b> — région (optionnel)</p></div>""",
            unsafe_allow_html=True)

    if fichier:
        try:
            df = pd.read_csv(fichier)
            st.success(f"✅ Fichier chargé — **{len(df):,} lignes** · **{len(df.columns)} colonnes**")
            col_sel, col_prod, col_reg, col_btn = st.columns([2,1,1,1], gap="medium")
            with col_sel: colonne = st.selectbox("Colonne des avis", df.columns.tolist())
            cols_opt = ["(aucune)"] + df.columns.tolist()
            with col_prod: col_produit = st.selectbox("Colonne produit", cols_opt)
            with col_reg:  col_region  = st.selectbox("Colonne région",  cols_opt)
            with col_btn:
                st.markdown("<div style='margin-top:26px;'>", unsafe_allow_html=True)
                lancer = st.button("🚀 Lancer l'analyse", use_container_width=True, type="primary")
                st.markdown("</div>", unsafe_allow_html=True)

            if lancer:
                progress_steps(0)
                with st.spinner("Nettoyage NLP…"):
                    time.sleep(0.3)
                progress_steps(1)
                with st.spinner("Vectorisation TF-IDF…"):
                    time.sleep(0.2)
                progress_steps(2)
                with st.spinner("Prédiction ML…"):
                    df_res, elapsed, stats = analyser_dataframe(df, colonne)
                progress_steps(3)

                col_p = col_produit if col_produit != "(aucune)" else None
                col_r = col_region  if col_region  != "(aucune)" else None
                st.session_state.update({"resultats_csv":df_res,"colonne_avis":colonne,"stats":stats,
                                         "col_produit":col_p,"col_region":col_r})
                analyse_id = save_analyse("CSV", stats["total"], stats["positifs"],
                                          stats["negatifs"], stats["neutres"],
                                          stats["satisfaction"], fichier.name)
                save_avis_batch(analyse_id, df_res, colonne, col_p, col_r)
                timing_badge(elapsed)
                st.success(f"✅ Analyse terminée · {elapsed:.2f}s · ~{stats['total']/elapsed:.0f} avis/sec · 💾 Sauvegardé en BDD")

        except Exception as e:
            st.error(f"Erreur : {e}")

    if st.session_state["resultats_csv"] is not None:
        df_res = st.session_state["resultats_csv"]
        s      = st.session_state["stats"]
        col_av = st.session_state["colonne_avis"]
        sat, total = s["satisfaction"], s["total"]

        tab_global, tab_produit, tab_region, tab_nlp, tab_lda, tab_table = st.tabs([
            "📊 Global","📦 Par produit","🗺️ Par région","🔬 Pipeline NLP","🧩 Thèmes LDA","📋 Tableau"
        ])

        with tab_global:
            st.markdown("<br>", unsafe_allow_html=True)
            c1,c2,c3,c4 = st.columns(4, gap="medium")
            with c1: kpi_card("📋",f"{total:,}","Total","",color="#E8720A")
            with c2: kpi_card("😊",f"{s['positifs']:,}","Positifs",f"{s['positifs']/total*100:.1f}%",color="#009A44")
            with c3: kpi_card("😠",f"{s['negatifs']:,}","Négatifs",f"{s['negatifs']/total*100:.1f}%",color="#C00000")
            with c4: kpi_card("😐",f"{s['neutres']:,}","Neutres",f"{s['neutres']/total*100:.1f}%",color="#E8A020")
            st.markdown("<br>", unsafe_allow_html=True)
            sat_color = "#009A44" if sat>=70 else ("#E8720A" if sat>=50 else "#C00000")
            sat_label = "Excellente" if sat>=70 else ("Correcte" if sat>=50 else "Critique")
            col_sat, col_charts = st.columns([1,2], gap="large")
            with col_sat:
                st.markdown(f"""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:18px;padding:22px;text-align:center;">
                    <div style="font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.1em;color:#9A7050;margin-bottom:12px;">Score satisfaction</div>
                    <div style="font-size:3.5rem;font-weight:900;color:{sat_color};line-height:1;letter-spacing:-2px;">{sat:.1f}<span style="font-size:1.6rem;">%</span></div>
                    <div style="margin:14px 0 7px;background:#EDE0C8;border-radius:99px;height:11px;overflow:hidden;">
                        <div style="width:{sat:.1f}%;height:11px;border-radius:99px;background:linear-gradient(90deg,#E8720A,#009A44);"></div></div>
                    <div style="font-size:13px;font-weight:800;color:{sat_color};">{sat_label}</div>
                </div>""", unsafe_allow_html=True)
            with col_charts:
                cg1, cg2 = st.columns(2, gap="medium")
                with cg1:
                    st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:14px;padding:14px 14px 0;">
                        <h4 style="font-size:11px;font-weight:800;color:#2C1A06;margin:0 0 2px;text-transform:uppercase;">Répartition</h4>""",
                        unsafe_allow_html=True)
                    st.plotly_chart(donut_chart(s["positifs"],s["negatifs"],s["neutres"]), use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                with cg2:
                    st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:14px;padding:14px 14px 0;">
                        <h4 style="font-size:11px;font-weight:800;color:#2C1A06;margin:0 0 2px;text-transform:uppercase;">Top mots négatifs</h4>""",
                        unsafe_allow_html=True)
                    mots = mots_frequents(df_res[df_res["Sentiment"]=="Négatif"][col_av], n=8)
                    if mots:
                        df_m = pd.DataFrame(mots, columns=["Mot","Fréquence"])
                        st.plotly_chart(bar_horizontal(df_m["Mot"].tolist(), df_m["Fréquence"].tolist()), use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)

        with tab_produit:
            col_p_ss = st.session_state.get("col_produit")
            if col_p_ss and col_p_ss in df_res.columns:
                section_title(f"Analyse par produit — colonne « {col_p_ss} »")
                produits = df_res[col_p_ss].dropna().unique()
                data_prod = []
                for prod in produits:
                    sub = df_res[df_res[col_p_ss]==prod]
                    pos_p = int((sub["Sentiment"]=="Positif").sum())
                    neg_p = int((sub["Sentiment"]=="Négatif").sum())
                    neu_p = int((sub["Sentiment"]=="Neutre").sum())
                    data_prod.append({"Produit":prod,"Total":len(sub),
                                      "Positifs":pos_p,"Négatifs":neg_p,"Neutres":neu_p,
                                      "Satisfaction":round(pos_p/len(sub)*100,1)})
                df_prod = pd.DataFrame(data_prod).sort_values("Satisfaction",ascending=False)

                c1,c2 = st.columns(2, gap="large")
                with c1:
                    section_title("Score de satisfaction par produit")
                    fig_p = go.Figure(go.Bar(
                        x=df_prod["Produit"], y=df_prod["Satisfaction"],
                        marker=dict(
                            color=df_prod["Satisfaction"],
                            colorscale=[[0,"#C00000"],[0.5,"#E8720A"],[1,"#009A44"]],
                            showscale=False, line=dict(width=0),
                        ),
                        text=[f"{v:.1f}%" for v in df_prod["Satisfaction"]],
                        textposition="outside",
                    ))
                    apply_theme(fig_p)
                    fig_p.add_hline(y=70, line_dash="dot", line_color="#009A44",
                                    annotation_text="Objectif 70%", annotation_position="right")
                    fig_p.update_layout(yaxis=dict(range=[0,115],title="Satisfaction (%)"), height=320)
                    st.plotly_chart(fig_p, use_container_width=True)

                with c2:
                    section_title("Répartition des sentiments par produit")
                    fig_stack = go.Figure()
                    for sent, color in [("Positifs","#009A44"),("Négatifs","#C00000"),("Neutres","#E8720A")]:
                        fig_stack.add_trace(go.Bar(
                            name=sent, x=df_prod["Produit"], y=df_prod[sent],
                            marker=dict(color=color, line=dict(width=0)),
                        ))
                    apply_theme(fig_stack)
                    fig_stack.update_layout(barmode="stack", height=320,
                                            yaxis=dict(title="Nombre d'avis"),
                                            legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"))
                    st.plotly_chart(fig_stack, use_container_width=True)

                st.dataframe(df_prod, use_container_width=True, hide_index=True)
            else:
                st.info("Sélectionnez une **colonne produit** lors de l'analyse CSV pour activer cet onglet.")

        with tab_region:
            col_r_ss = st.session_state.get("col_region")
            if col_r_ss and col_r_ss in df_res.columns:
                section_title(f"Analyse par région — colonne « {col_r_ss} »")
                regions = df_res[col_r_ss].dropna().unique()
                data_reg = []
                for reg in regions:
                    sub = df_res[df_res[col_r_ss]==reg]
                    pos_r = int((sub["Sentiment"]=="Positif").sum())
                    neg_r = int((sub["Sentiment"]=="Négatif").sum())
                    neu_r = int((sub["Sentiment"]=="Neutre").sum())
                    data_reg.append({"Région":reg,"Total":len(sub),
                                     "Positifs":pos_r,"Négatifs":neg_r,"Neutres":neu_r,
                                     "Satisfaction":round(pos_r/len(sub)*100,1)})
                df_reg = pd.DataFrame(data_reg).sort_values("Satisfaction",ascending=False)

                c1,c2 = st.columns(2, gap="large")
                with c1:
                    section_title("Score de satisfaction par région")
                    fig_r = go.Figure(go.Bar(
                        x=df_reg["Région"], y=df_reg["Satisfaction"],
                        marker=dict(
                            color=["#009A44" if v>=70 else "#E8720A" if v>=50 else "#C00000"
                                   for v in df_reg["Satisfaction"]],
                            line=dict(width=0),
                        ),
                        text=[f"{v:.1f}%" for v in df_reg["Satisfaction"]],
                        textposition="outside",
                    ))
                    apply_theme(fig_r)
                    fig_r.add_hline(y=70, line_dash="dot", line_color="#009A44",
                                    annotation_text="Objectif 70%", annotation_position="right")
                    fig_r.update_layout(yaxis=dict(range=[0,115],title="Satisfaction (%)"), height=320)
                    st.plotly_chart(fig_r, use_container_width=True)

                with c2:
                    section_title("Répartition des sentiments par région")
                    fig_rstack = go.Figure()
                    for sent, color in [("Positifs","#009A44"),("Négatifs","#C00000"),("Neutres","#E8720A")]:
                        fig_rstack.add_trace(go.Bar(
                            name=sent, x=df_reg["Région"], y=df_reg[sent],
                            marker=dict(color=color, line=dict(width=0)),
                        ))
                    apply_theme(fig_rstack)
                    fig_rstack.update_layout(barmode="stack", height=320,
                                             yaxis=dict(title="Nombre d'avis"),
                                             legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"))
                    st.plotly_chart(fig_rstack, use_container_width=True)

                st.dataframe(df_reg, use_container_width=True, hide_index=True)
            else:
                st.info("Sélectionnez une **colonne région** lors de l'analyse CSV pour activer cet onglet.")

        with tab_nlp:
            section_title("Pipeline NLP — Visualisation du prétraitement")
            exemples = df_res[col_av].dropna().head(5).tolist()
            idx = st.selectbox("Choisir un exemple", range(len(exemples)),
                               format_func=lambda i: f"Avis {i+1} : {exemples[i][:60]}…")
            nlp_pipeline_card(exemples[idx])

        with tab_lda:
            section_title("Extraction de thèmes — LDA (Latent Dirichlet Allocation)")
            if not LDA_OK:
                st.warning("Installez scikit-learn : `pip install scikit-learn`")
            else:
                n_topics = st.slider("Nombre de thèmes", 2, 8, 4)
                if st.button("🧩 Lancer l'analyse LDA", type="primary"):
                    textes = df_res[col_av].dropna().tolist()
                    with st.spinner("Entraînement du modèle LDA…"):
                        topics = run_lda(textes, n_topics=n_topics)
                    if topics:
                        cols = st.columns(min(n_topics, 4), gap="medium")
                        for i, mots_t in enumerate(topics):
                            with cols[i % len(cols)]:
                                theme_card(i+1, NOMS_THEMES.get(i, f"Thème {i+1}"), mots_t)
                                st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
                        st.success(f"✅ {n_topics} thèmes extraits depuis {len(textes)} avis.")
                    else:
                        st.warning("Pas assez de données pour le LDA (minimum 10 avis).")

        with tab_table:
            section_title("Tableau des résultats")
            col_f, _ = st.columns([1,2])
            with col_f: filtre = st.selectbox("Filtrer", ["Tous","Positif","Négatif","Neutre"])
            df_aff = df_res if filtre=="Tous" else df_res[df_res["Sentiment"]==filtre]
            st.markdown(f"<p style='font-size:11px;color:#9A7050;margin-bottom:8px;'><b>{len(df_aff):,}</b> avis</p>", unsafe_allow_html=True)
            st.dataframe(df_aff, use_container_width=True, height=300)
            st.download_button("⬇️ Télécharger CSV",data=df_res.to_csv(index=False).encode("utf-8"),
                               file_name="resultats_sentiments.csv",mime="text/csv",use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — COMPARAISON MODÈLES
# ══════════════════════════════════════════════════════════════════════════════
def page_comparaison_modeles():
    page_header("◈ Benchmark ML","Comparaison des Modèles",
                "Évaluation comparative — résultats réels sur jeu de test")

    # ── Chargement des résultats réels ─────────────────────────────────────────
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mon_projet")
    resultats, cv_data, bert_data = [], [], {}
    try:
        with open(os.path.join(base, "resultats_modeles.json"), encoding="utf-8") as f:
            resultats = [r for r in json.load(f) if "nom" in r]
    except Exception:
        pass
    try:
        with open(os.path.join(base, "cv_scores.json"), encoding="utf-8") as f:
            cv_data = json.load(f)
    except Exception:
        pass
    try:
        with open(os.path.join(base, "bert_resultats.json"), encoding="utf-8") as f:
            bert_data = json.load(f)
    except Exception:
        pass

    if bert_data and not any("bert" in r["nom"].lower() for r in resultats):
        resultats.append({
            "nom": "BERT (DistilCamemBERT)",
            "accuracy":  bert_data.get("accuracy",  0),
            "precision": bert_data.get("precision", 0),
            "recall":    bert_data.get("recall",    0),
            "f1_score":  bert_data.get("f1_score",  0),
            "duree_sec": None,
            "matrice_conf": None,
        })

    def pct(v):
        v = float(v)
        return round(v * 100, 1) if v <= 1.0 else round(v, 1)

    def f1_neg_from_conf(mat):
        """F1-score de la classe Négative (index 0) depuis la matrice de confusion."""
        if mat is None: return None
        tp = mat[0][0]
        fp = sum(mat[i][0] for i in range(1, len(mat)))
        fn = sum(mat[0][j] for j in range(1, len(mat[0])))
        denom = 2*tp + fp + fn
        return round(2*tp / denom * 100, 1) if denom > 0 else None

    MODELS    = [r["nom"] for r in resultats]
    F1        = [pct(r.get("f1_score",  0)) for r in resultats]
    ACC       = [pct(r.get("accuracy",  0)) for r in resultats]
    PREC      = [pct(r.get("precision", 0)) for r in resultats]
    RECALL    = [pct(r.get("recall",    0)) for r in resultats]
    TEMPS_raw = [r.get("duree_sec") for r in resultats]
    CONF      = [r.get("matrice_conf") for r in resultats]
    F1_NEG    = [f1_neg_from_conf(c) for c in CONF]
    best      = F1.index(max(F1))

    temps_pairs = [(m, t) for m, t in zip(MODELS, TEMPS_raw) if t is not None]
    TEMPS_M = [m for m, _ in temps_pairs]
    TEMPS_V = [t for _, t in temps_pairs]

    # ── KPIs ──────────────────────────────────────────────────────────────────
    best_f1neg  = [(f, m) for f, m in zip(F1_NEG, MODELS) if f is not None]
    c1,c2,c3,c4,c5 = st.columns(5, gap="medium")
    with c1: kpi_card("🏆",f"{max(F1):.1f}%","Meilleur F1 (macro)",MODELS[best],color="#E8720A")
    with c2: kpi_card("🎯",f"{max(ACC):.1f}%","Meilleure Accuracy",MODELS[ACC.index(max(ACC))],color="#009A44")
    with c3:
        if best_f1neg:
            bf, bm = max(best_f1neg)
            kpi_card("🚨",f"{bf:.1f}%","F1 Classe Négative",bm,color="#C00000")
        else:
            kpi_card("🚨","—","F1 Classe Négative","N/A",color="#C00000")
    with c4: kpi_card("⚡",f"{len(MODELS)}","Modèles testés","Classiques + BERT",color="#7C3AED")
    with c5:
        if TEMPS_V:
            kpi_card("⏱️",f"{min(TEMPS_V):.2f}s","Temps min/avis",TEMPS_M[TEMPS_V.index(min(TEMPS_V))],color="#E8A020")
        else:
            kpi_card("⏱️","—","Temps/avis","N/A",color="#E8A020")

    st.markdown("<br>", unsafe_allow_html=True)

    tab_bar, tab_radar, tab_mat, tab_cv, tab_temps = st.tabs([
        "📊 F1-Score","🕸️ Radar","🔢 Matrices confusion","📈 Validation croisée","⏱️ Temps traitement"
    ])

    with tab_bar:
        st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:18px 18px 0;">""", unsafe_allow_html=True)
        st.plotly_chart(bar_f1(MODELS, F1, best_idx=best), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_radar:
        col_r, col_t = st.columns(2, gap="large")
        with col_r:
            st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:18px 18px 0;">""", unsafe_allow_html=True)
            models_radar = {r["nom"]: [pct(r["accuracy"]), pct(r["precision"]), pct(r["recall"]), pct(r["f1_score"])]
                            for r in resultats if r.get("duree_sec") is not None}
            if models_radar:
                st.plotly_chart(radar_chart(models_radar), use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        with col_t:
            df_m = pd.DataFrame({
                "Modèle":         MODELS,
                "Accuracy":       [f"{v:.1f}%" for v in ACC],
                "Precision":      [f"{v:.1f}%" for v in PREC],
                "Recall":         [f"{v:.1f}%" for v in RECALL],
                "F1 (macro)":     [f"{v:.1f}%" for v in F1],
                "F1 Négatif ⚠️":  [f"{v:.1f}%" if v else "—" for v in F1_NEG],
                "Temps/avis":     [f"{t:.2f}s" if t else "N/A" for t in TEMPS_raw],
            })
            st.dataframe(df_m, use_container_width=True, hide_index=True)

    with tab_mat:
        mats = [(MODELS[i], CONF[i]) for i in range(len(MODELS)) if CONF[i] is not None]
        if mats:
            sel_mat = st.selectbox("Modèle", [m for m, _ in mats]) if len(mats) > 1 else mats[0][0]
            mat_data = next(mat for m, mat in mats if m == sel_mat)
            col_m, col_i = st.columns([1,1], gap="large")
            with col_m:
                st.markdown(f"""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:18px 18px 4px;">
                    <h4 style="font-size:12px;font-weight:800;color:#2C1A06;margin:0 0 3px;text-transform:uppercase;">Matrice de confusion — {sel_mat}</h4>""",
                    unsafe_allow_html=True)
                st.plotly_chart(confusion_matrix_chart(mat_data), use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
            with col_i:
                classics = [r for r in resultats if r.get("duree_sec") is not None]
                best_cl = max(classics, key=lambda r: r.get("f1_score", 0)) if classics else None
                if best_cl:
                    alert_card("NORMAL",
                               f"{best_cl['nom']} offre le meilleur compromis F1/vitesse "
                               f"({pct(best_cl['f1_score']):.1f}% F1 en {best_cl['duree_sec']:.2f}s/avis). "
                               "BERT obtient des résultats différents selon le domaine.",
                               ["Modèle recommandé pour la mise en production (temps réel)",
                                "Envisager BERT pour analyses batch hors-ligne",
                                "Réentraîner régulièrement sur de nouveaux avis"],
                               "#009A44")
        else:
            st.info("Aucune matrice de confusion disponible.")

    with tab_cv:
        if cv_data:
            section_title("F1-Score — Validation croisée 5 plis (Stratified K-Fold)")
            cv_means = [round(d["cv_f1_mean"] * 100, 2) for d in cv_data]
            cv_stds  = [round(d["cv_f1_std"]  * 100, 2) for d in cv_data]
            cv_names = [d["nom"] for d in cv_data]
            fig_cv = go.Figure(go.Bar(
                x=cv_names, y=cv_means,
                error_y=dict(type="data", array=cv_stds, visible=True, color="#E8720A"),
                marker=dict(
                    color=["#E8720A" if m == max(cv_means) else "rgba(232,114,10,.35)" for m in cv_means],
                    line=dict(width=0),
                ),
                text=[f"{m:.1f}% ±{s:.1f}%" for m, s in zip(cv_means, cv_stds)],
                textposition="outside",
            ))
            apply_theme(fig_cv)
            fig_cv.update_layout(
                yaxis=dict(title="F1 moyen (%)", range=[0, max(cv_means) + 12]),
                xaxis=dict(title="Modèle"), height=360,
            )
            st.plotly_chart(fig_cv, use_container_width=True)
            df_cv = pd.DataFrame({
                "Modèle":         cv_names,
                "F1 moyen (CV)":  [f"{m:.2f}%" for m in cv_means],
                "Écart-type":     [f"±{s:.2f}%" for s in cv_stds],
                "Scores par pli": [str([round(s * 100, 2) for s in d["cv_f1_scores"]]) for d in cv_data],
            })
            st.dataframe(df_cv, use_container_width=True, hide_index=True)
        else:
            st.info("Données de validation croisée non disponibles.")

    with tab_temps:
        if TEMPS_V:
            section_title("Temps de traitement moyen par avis")
            fig_t = go.Figure(go.Bar(
                x=TEMPS_M, y=TEMPS_V,
                marker=dict(color=["#009A44" if v<0.1 else "#E8720A" if v<1 else "#C00000" for v in TEMPS_V],
                            line=dict(width=0)),
                text=[f"{v:.2f}s" for v in TEMPS_V], textposition="outside",
            ))
            apply_theme(fig_t)
            fig_t.update_layout(
                yaxis=dict(title="Secondes/avis"),
                annotations=[dict(text="⚡ < 0.1s = temps réel", x=0.5, y=1.05,
                                  xref="paper", yref="paper", showarrow=False,
                                  font=dict(color="#009A44", size=11))],
            )
            st.plotly_chart(fig_t, use_container_width=True)
            best_t_idx = TEMPS_V.index(min(TEMPS_V))
            st.markdown(f"""<div style="background:#FBF3E4;border:1.5px solid #E8C99A;border-radius:14px;padding:14px 16px;">
                <p style="font-size:12px;color:#9A7050;margin:0;">
                💡 <b>Indicateur clé du cahier des charges :</b> Temps moyen de traitement — {TEMPS_M[best_t_idx]} :
                <b style="color:#E8720A;">{TEMPS_V[best_t_idx]:.2f}s/avis</b>
                soit <b style="color:#009A44;">~{1/TEMPS_V[best_t_idx]:.0f} avis/seconde</b>.</p></div>""",
                unsafe_allow_html=True)
        else:
            st.info("Données de temps non disponibles.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — RAPPORT STRATÉGIQUE
# ══════════════════════════════════════════════════════════════════════════════
def page_rapport_strategique():
    page_header("◉ Synthèse & Recommandations","Rapport Stratégique",
                "Indicateurs décisionnels et recommandations pour la direction commerciale")

    if not st.session_state["stats"]:
        st.markdown("""<div style="background:#FDF8F0;border:2px dashed #D9AA70;border-radius:22px;padding:60px 40px;text-align:center;">
            <span style="font-size:3.5rem;">📂</span>
            <h3 style="color:#2C1A06;margin:16px 0 9px;">Aucune donnée disponible</h3>
            <p style="color:#9A7050;font-size:13px;">Rendez-vous sur <strong>Analyse CSV</strong> ou <strong>Collecte automatique</strong>.</p>
        </div>""", unsafe_allow_html=True)
        return

    s, sat, total = st.session_state["stats"], st.session_state["stats"]["satisfaction"], st.session_state["stats"]["total"]
    sat_color = "#009A44" if sat>=70 else ("#E8720A" if sat>=50 else "#C00000")
    sat_label = "Excellente" if sat>=70 else ("Correcte" if sat>=50 else "Critique")
    sat_icon  = "🏆" if sat>=70 else ("📈" if sat>=50 else "🚨")

    section_title("Score de satisfaction global")
    col_g, col_stat = st.columns([1,2], gap="large")
    with col_g:
        st.markdown(f"""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:18px;padding:10px 10px 0;">""", unsafe_allow_html=True)
        st.plotly_chart(gauge_chart(sat), use_container_width=True)
        st.markdown(f"""<p style="text-align:center;font-weight:900;color:{sat_color};font-size:1.1rem;margin:-4px 0 14px;">{sat_icon} {sat_label}</p>
        </div>""", unsafe_allow_html=True)
    with col_stat:
        section_title("Résumé statistique — Indicateurs d'évaluation")
        r1,r2 = st.columns(2, gap="medium")
        with r1:
            kpi_card("📋",f"{total:,}","Total analysés","",color="#E8720A")
            st.markdown("<br>", unsafe_allow_html=True)
            kpi_card("😠",f"{s['negatifs']:,}","Négatifs",f"{s['negatifs']/total*100:.1f}%",color="#C00000")
        with r2:
            kpi_card("😊",f"{s['positifs']:,}","Positifs",f"{s['positifs']/total*100:.1f}%",color="#009A44")
            st.markdown("<br>", unsafe_allow_html=True)
            kpi_card("😐",f"{s['neutres']:,}","Neutres",f"{s['neutres']/total*100:.1f}%",color="#E8A020")

    st.markdown("<br>", unsafe_allow_html=True)
    section_title("Recommandations stratégiques — Aide à la décision commerciale")

    if sat < 50:
        reco_txt = "ALERTE : Taux de satisfaction critique"
        reco_card("CRITIQUE","CRITIQUE","Satisfaction critique","Identifier et traiter en priorité les causes profondes des avis négatifs.")
        reco_card("CRITIQUE","CRITIQUE","Gestion réclamations","Mettre en place un dispositif de traitement des réclamations avec SLA défini.")
        reco_card("CRITIQUE","CRITIQUE","Audit qualité","Déclencher un audit qualité complet du produit ou service concerné.")
        reco_card("CRITIQUE","CRITIQUE","Contact clients","Contacter directement les clients insatisfaits pour des retours détaillés.")
        reco_card("CRITIQUE","CRITIQUE","KPI urgents","Fixer des objectifs de satisfaction à court terme mesurables.")
        alert_card("CRITIQUE",f"Satisfaction de {sat:.1f}% — en dessous du seuil critique (50%).",
                   ["Plan d'action d'urgence sous 48h","Escalade direction générale recommandée","Revue hebdomadaire des indicateurs"],"#C00000")
    elif sat <= 70:
        reco_txt = "Satisfaction moyenne, améliorations nécessaires"
        reco_card("IMPORTANT","IMPORTANT","Analyse approfondie","Analyser en détail les avis négatifs et neutres pour cibler les axes d'amélioration.")
        reco_card("IMPORTANT","IMPORTANT","Points forts","Valoriser et consolider les points forts identifiés dans les avis positifs.")
        reco_card("MODERE","MODERE","Suivi mensuel","Mettre en place un suivi mensuel de la satisfaction avec tableau de bord.")
        reco_card("MODERE","MODERE","Formation équipes","Former les équipes sur les points de friction identifiés.")
        reco_card("OPPORTUNITE","OPPORTUNITE","Actions correctives","Tester des actions correctives ciblées sur les problèmes cités.")
        alert_card("AVERTISSEMENT",f"Satisfaction de {sat:.1f}% — perfectible.",
                   ["Analyser les verbatim négatifs mensuellement","Former les équipes","Objectif : 70%+ dans 3 mois"],"#E8720A")
    else:
        reco_txt = "Bonne satisfaction client"
        reco_card("OPPORTUNITE","OPPORTUNITE","Maintien standards","Maintenir les standards de qualité et documenter les bonnes pratiques.")
        reco_card("OPPORTUNITE","OPPORTUNITE","Communication","Valoriser les résultats auprès de toutes les équipes.")
        reco_card("MODERE","MODERE","Anticipation","Analyser les avis négatifs restants pour anticiper les dégradations.")
        reco_card("OPPORTUNITE","OPPORTUNITE","Marketing","Capitaliser sur les points forts dans la communication commerciale.")
        reco_card("OPPORTUNITE","OPPORTUNITE","Objectif 85%+","Fixer un objectif de progression vers 85%+ de satisfaction.")
        alert_card("NORMAL",f"Excellent taux de {sat:.1f}% !",
                   ["Documenter les bonnes pratiques","Partager avec toutes les équipes","Viser 85%+ d'ici 6 mois"],"#009A44")

    # ══════════════════════════════════════════════════════════════════════════
    # IMPACT COMMERCIAL ESTIMÉ
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)
    section_title("Impact Commercial Estimé — Aide à la décision")
    st.markdown("""<div style="background:#FBF3E4;border:1.5px solid #E8C99A;border-radius:14px;padding:12px 16px;margin-bottom:14px;">
        <p style="font-size:12px;color:#9A7050;margin:0;">
        📊 Entrez vos données commerciales pour estimer l'impact financier de la satisfaction client.
        Les formules utilisées sont issues du <b>marketing relationnel</b> (Net Promoter Score, Customer Lifetime Value).
        </p></div>""", unsafe_allow_html=True)

    ci1, ci2, ci3 = st.columns(3, gap="medium")
    with ci1:
        nb_clients   = st.number_input("Nombre de clients actifs", min_value=1, value=1000, step=100)
    with ci2:
        panier_moyen = st.number_input("Panier moyen (FCFA)", min_value=0, value=25000, step=1000)
    with ci3:
        freq_achat   = st.number_input("Fréquence d'achat / an", min_value=1, value=4, step=1)

    # Calculs
    ca_total        = nb_clients * panier_moyen * freq_achat
    nps             = round(s["positifs"]/total*100 - s["negatifs"]/total*100, 1)
    taux_retention  = round(min(sat * 0.95, 99.0), 1)
    clients_risque  = round(nb_clients * s["negatifs"] / total)
    ca_risque       = round(clients_risque * panier_moyen * freq_achat)
    ca_potentiel    = round(ca_total * (85 - sat) / 100 * 0.6) if sat < 85 else 0
    clv             = round(panier_moyen * freq_achat * (1 / max(1 - taux_retention/100, 0.01)))

    nps_color = "#009A44" if nps >= 30 else ("#E8720A" if nps >= 0 else "#C00000")
    ret_color = "#009A44" if taux_retention >= 70 else ("#E8720A" if taux_retention >= 50 else "#C00000")

    st.markdown("<br>", unsafe_allow_html=True)
    ki1,ki2,ki3,ki4 = st.columns(4, gap="medium")
    with ki1: kpi_card("📈", f"{nps:+.0f}", "NPS Estimé",
                       "Excellent" if nps>=50 else ("Bon" if nps>=30 else ("Passable" if nps>=0 else "Critique")),
                       color=nps_color)
    with ki2: kpi_card("🔒", f"{taux_retention:.1f}%", "Taux de rétention estimé",
                       "Clients fidèles", color=ret_color)
    with ki3: kpi_card("⚠️", f"{clients_risque:,}", "Clients à risque de départ",
                       f"≈ {ca_risque:,.0f} FCFA en jeu", color="#C00000")
    with ki4: kpi_card("💰", f"{ca_potentiel:,.0f}", "CA potentiel si sat. 85%",
                       "Gain estimé", color="#009A44") if ca_potentiel > 0 else \
               kpi_card("🏆", "Objectif atteint", "Satisfaction ≥ 85%", "", color="#009A44")

    st.markdown("<br>", unsafe_allow_html=True)
    ci_a, ci_b = st.columns(2, gap="large")
    with ci_a:
        st.markdown(f"""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:20px;">
            <div style="font-size:11px;font-weight:800;color:#9A7050;text-transform:uppercase;margin-bottom:14px;">Bilan financier estimé</div>
            <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #F0E4CC;">
                <span style="font-size:12px;color:#6A5040;">CA annuel total</span>
                <b style="color:#E8720A;">{ca_total:,.0f} FCFA</b>
            </div>
            <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #F0E4CC;">
                <span style="font-size:12px;color:#6A5040;">CA à risque (clients insatisfaits)</span>
                <b style="color:#C00000;">{ca_risque:,.0f} FCFA</b>
            </div>
            <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #F0E4CC;">
                <span style="font-size:12px;color:#6A5040;">Valeur vie client (CLV estimée)</span>
                <b style="color:#7C3AED;">{clv:,.0f} FCFA</b>
            </div>
            <div style="display:flex;justify-content:space-between;padding:8px 0;">
                <span style="font-size:12px;color:#6A5040;">Gain potentiel (sat. → 85%)</span>
                <b style="color:#009A44;">{ca_potentiel:,.0f} FCFA</b>
            </div>
        </div>""", unsafe_allow_html=True)
    with ci_b:
        nps_lbl = "Excellent — Forte croissance organique attendue" if nps>=50 else \
                  ("Bon — Croissance positive, amélioration possible" if nps>=30 else \
                  ("Passable — Zone de vigilance, risque de churn" if nps>=0 else \
                   "Critique — Risque fort de perte de clientèle"))
        alert_card(
            "NORMAL" if nps>=30 else "AVERTISSEMENT",
            f"NPS de {nps:+.0f} — {nps_lbl}",
            [f"Fidéliser les {clients_risque:,} clients insatisfaits représente {ca_risque:,.0f} FCFA de CA",
             f"Chaque point de satisfaction gagné génère ~{round(ca_potentiel/max(85-sat,1)):,.0f} FCFA supplémentaires",
             "Priorité : réduire les avis négatifs pour améliorer le NPS"],
            "#009A44" if nps>=30 else "#E8720A"
        )

    st.markdown("<br>", unsafe_allow_html=True)
    section_title("Export du rapport analytique")

    # ── Calcul F1 négatif depuis la dernière analyse (si dispo) ───────────────
    f1_neg_val = None
    try:
        base_r = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mon_projet")
        with open(os.path.join(base_r, "resultats_modeles.json"), encoding="utf-8") as f_r:
            res_list = [r for r in json.load(f_r) if "nom" in r and r.get("matrice_conf")]
        if res_list:
            best_r = max(res_list, key=lambda r: r.get("f1_score", 0))
            mat = best_r["matrice_conf"]
            tp = mat[0][0]; fp = sum(mat[i][0] for i in range(1,len(mat)))
            fn = sum(mat[0][j] for j in range(1,len(mat[0])))
            denom = 2*tp + fp + fn
            if denom > 0:
                f1_neg_val = round(2*tp/denom*100, 1)
    except Exception:
        pass

    # ── Taux d'amélioration (depuis historique BDD) ───────────────────────────
    taux_amel = None
    try:
        df_hist = load_analyses()
        if len(df_hist) >= 2:
            sats = pd.to_numeric(df_hist["satisfaction"], errors="coerce").dropna()
            if len(sats) >= 2:
                sat_ini = float(sats.iloc[-1])
                sat_fin = float(sats.iloc[0])
                taux_amel = (sat_ini, sat_fin, round(sat_fin - sat_ini, 1))
    except Exception:
        pass

    col_csv, col_pdf = st.columns(2, gap="medium")
    df_rapport = pd.DataFrame({
        "Indicateur":["Total analysés","Positifs","Négatifs","Neutres","Taux positifs (%)","Taux négatifs (%)","Taux neutres (%)","Score satisfaction (%)","Niveau","Recommandation"],
        "Valeur":[total,s["positifs"],s["negatifs"],s["neutres"],
                  round(s["positifs"]/total*100,2),round(s["negatifs"]/total*100,2),
                  round(s["neutres"]/total*100,2),round(sat,2),
                  "CRITIQUE" if sat<50 else "IMPORTANT" if sat<=70 else "BON",reco_txt],
    })
    with col_csv:
        st.download_button("⬇️ Télécharger le rapport (CSV)",
                           data=df_rapport.to_csv(index=False).encode("utf-8"),
                           file_name="rapport_satisfaction_clients.csv",
                           mime="text/csv", use_container_width=True)
    with col_pdf:
        sat_label_pdf = "Excellente" if sat>=70 else ("Correcte" if sat<=70 else "Critique")
        pdf_bytes = generer_pdf(s, sat_label_pdf, reco_txt, f1_neg=f1_neg_val, taux_amel=taux_amel)
        if pdf_bytes:
            st.download_button("📄 Télécharger le rapport (PDF)",
                               data=pdf_bytes,
                               file_name="rapport_satisfaction_clients.pdf",
                               mime="application/pdf", use_container_width=True)
        else:
            st.info("Installez fpdf2 pour le PDF : `pip install fpdf2`")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — ÉVOLUTION TEMPORELLE
# ══════════════════════════════════════════════════════════════════════════════


def page_evolution_temporelle():
    page_header("▲ Suivi dans le temps","Évolution Temporelle des Sentiments",
                "Analyse des tendances et dynamique de satisfaction")

    df_res = st.session_state.get("resultats_csv")

    if df_res is None or df_res.empty:
        st.info("💡 Importez un CSV avec une colonne date via **Analyse CSV** pour visualiser vos vraies tendances temporelles.")
        return

    # ── Sélection colonne date ─────────────────────────────────────────────────
    date_hints = [c for c in df_res.columns
                  if any(k in c.lower() for k in ("date","time","at","created","jour","mois","an","year"))]
    other_cols = [c for c in df_res.columns if c not in date_hints and c not in ("Sentiment","Confiance (%)")]
    col_options = date_hints + other_cols

    if not col_options:
        st.warning("Aucune colonne utilisable pour l'axe temporel dans ce fichier.")
        return

    c_sel, c_gran = st.columns([2,1], gap="medium")
    with c_sel:
        col_date = st.selectbox("Colonne date", col_options,
                                help="Colonne contenant les dates ou horodatages des avis")
    with c_gran:
        gran = st.selectbox("Granularité", ["Par mois","Par semaine","Par jour"])

    freq_map   = {"Par mois":"ME","Par semaine":"W","Par jour":"D"}
    fmt_map    = {"Par mois":"%b %Y","Par semaine":"S%W %Y","Par jour":"%d/%m/%Y"}

    try:
        df_t2 = df_res[[col_date,"Sentiment"]].copy()
        df_t2[col_date] = pd.to_datetime(df_t2[col_date], infer_datetime_format=True, errors="coerce")
        df_t2 = df_t2.dropna(subset=[col_date])
        if len(df_t2) < 2:
            raise ValueError("Pas assez de dates valides dans cette colonne.")

        grouped = (df_t2
                   .groupby([pd.Grouper(key=col_date, freq=freq_map[gran]), "Sentiment"])
                   .size()
                   .unstack(fill_value=0)
                   .reset_index())
        grouped.columns.name = None
        for s_col in ["Positif","Négatif","Neutre"]:
            if s_col not in grouped.columns:
                grouped[s_col] = 0
        grouped["Total"]        = grouped["Positif"] + grouped["Négatif"] + grouped["Neutre"]
        grouped["Satisfaction"] = (grouped["Positif"] / grouped["Total"].replace(0,1) * 100).round(1)
        grouped["Periode"]      = grouped[col_date].dt.strftime(fmt_map[gran])

        # ── KPIs dynamiques ───────────────────────────────────────────────────
        dp = int(grouped["Positif"].iloc[-1]) - int(grouped["Positif"].iloc[0])
        dn = int(grouped["Négatif"].iloc[-1]) - int(grouped["Négatif"].iloc[0])
        sat_cur = grouped["Satisfaction"].iloc[-1]
        sat_max = grouped["Satisfaction"].max()
        per0, per1 = grouped["Periode"].iloc[0], grouped["Periode"].iloc[-1]

        c1,c2,c3,c4 = st.columns(4, gap="medium")
        with c1: kpi_card("📈",f"{'+'if dp>=0 else ''}{dp}","Évolution positifs",f"{per0} → {per1}",color="#009A44")
        with c2: kpi_card("📉",f"{'+'if dn>=0 else ''}{dn}","Évolution négatifs",f"{per0} → {per1}",color="#C00000")
        with c3: kpi_card("🎯",f"{sat_cur:.1f}%","Satisfaction actuelle",f"Pic : {sat_max:.1f}%",color="#E8720A")
        with c4: kpi_card("📊",f"{len(grouped)}",f"Périodes",gran,color="#7C3AED")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Graphique évolution sentiments ────────────────────────────────────
        section_title(f"Évolution des sentiments ({gran.lower()})")
        st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:18px 18px 0;">""", unsafe_allow_html=True)
        fig_ev = go.Figure()
        for s_col, color, nom in [("Positif","#009A44","Positifs"),("Négatif","#C00000","Négatifs"),("Neutre","#E8720A","Neutres")]:
            fig_ev.add_trace(go.Scatter(
                x=grouped["Periode"], y=grouped[s_col],
                mode="lines+markers", name=nom,
                line=dict(color=color, width=2.5),
                marker=dict(size=7, color=color),
                hovertemplate=f"<b>{nom}</b><br>%{{x}}<br>%{{y}} avis<extra></extra>",
            ))
        apply_theme(fig_ev)
        fig_ev.update_layout(height=320,
                             legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"))
        st.plotly_chart(fig_ev, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Satisfaction par période + jauge ──────────────────────────────────
        col_g, col_sat_bar = st.columns([1,2], gap="large")
        with col_g:
            section_title("Satisfaction actuelle")
            st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:10px 10px 0;">""", unsafe_allow_html=True)
            st.plotly_chart(gauge_chart(sat_cur), use_container_width=True)
            col_c = "#009A44" if sat_cur>=70 else ("#E8720A" if sat_cur>=50 else "#C00000")
            lbl_c = "🏆 Excellente" if sat_cur>=70 else ("📈 Correcte" if sat_cur>=50 else "🚨 Critique")
            st.markdown(f"""<p style="text-align:center;font-weight:900;color:{col_c};font-size:1rem;margin:-4px 0 14px;">{lbl_c}</p></div>""", unsafe_allow_html=True)
        with col_sat_bar:
            section_title("Score de satisfaction par période")
            st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:16px;padding:18px 18px 0;">""", unsafe_allow_html=True)
            fig_sat = go.Figure(go.Bar(
                x=grouped["Periode"], y=grouped["Satisfaction"],
                marker=dict(
                    color=grouped["Satisfaction"],
                    colorscale=[[0,"#C00000"],[0.5,"#E8720A"],[1,"#009A44"]],
                    showscale=False, line=dict(width=0),
                ),
                text=[f"{v:.0f}%" for v in grouped["Satisfaction"]],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Satisfaction : %{y:.1f}%<extra></extra>",
            ))
            apply_theme(fig_sat)
            fig_sat.add_hline(y=70, line_dash="dot", line_color="#009A44",
                              annotation_text="Objectif 70%", annotation_position="right")
            fig_sat.add_hline(y=50, line_dash="dot", line_color="#E8720A",
                              annotation_text="Seuil 50%", annotation_position="right")
            fig_sat.update_layout(yaxis=dict(range=[0,115], title="Satisfaction (%)"), height=300)
            st.plotly_chart(fig_sat, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # ── Détection pics négatifs ───────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        sat_mean = grouped["Satisfaction"].mean()
        sat_std  = grouped["Satisfaction"].std() if len(grouped) > 1 else 0
        pics = grouped[grouped["Satisfaction"] < sat_mean - sat_std] if sat_std > 0 else grouped.iloc[0:0]
        if not pics.empty:
            alert_card("AVERTISSEMENT",
                       f"{len(pics)} période(s) avec satisfaction anormalement basse détectée(s).",
                       [f"{row['Periode']} : {row['Satisfaction']:.1f}% ({int(row['Négatif'])} avis négatifs)"
                        for _, row in pics.iterrows()],
                       "#E8720A")
        else:
            alert_card("NORMAL",
                       "Aucun pic de sentiments négatifs anormal détecté sur la période analysée.",
                       ["Maintenir la stratégie qualité actuelle",
                        "Continuer le suivi régulier des indicateurs",
                        "Capitaliser sur les périodes à haute satisfaction"],
                       "#009A44")

    except Exception as e:
        st.warning(f"Impossible d'analyser la colonne date sélectionnée : {e}. Choisissez une colonne contenant des dates valides.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 7 — BASE DE DONNÉES
# ══════════════════════════════════════════════════════════════════════════════
def page_base_donnees():
    page_header("🗄️ Base de données centralisée","Historique & Persistance",
                "Toutes les analyses sont sauvegardées automatiquement dans SQLite")

    df_analyses = load_analyses()

    if df_analyses.empty:
        st.markdown("""<div style="background:#FDF8F0;border:2px dashed #D9AA70;border-radius:22px;padding:60px 40px;text-align:center;">
            <span style="font-size:3.5rem;">🗄️</span>
            <h3 style="color:#2C1A06;margin:16px 0 9px;">Base de données vide</h3>
            <p style="color:#9A7050;font-size:13px;">Lancez des analyses pour les voir apparaître ici.</p>
        </div>""", unsafe_allow_html=True)
        return

    section_title(f"Historique des analyses — {len(df_analyses)} entrées")

    c1,c2,c3,c4 = st.columns(4, gap="medium")
    with c1: kpi_card("🗄️",str(len(df_analyses)),"Analyses",f"depuis {df_analyses['date'].min()[:10] if len(df_analyses) else 'N/A'}",color="#7C3AED")
    with c2: kpi_card("📝",str(int(df_analyses['total'].sum())),"Total avis analysés","Cumulé",color="#E8720A")
    with c3: kpi_card("😊",str(int(df_analyses['positifs'].sum())),"Total positifs","Cumulé",color="#009A44")
    with c4: kpi_card("😠",str(int(df_analyses['negatifs'].sum())),"Total négatifs","Cumulé",color="#C00000")

    st.markdown("<br>", unsafe_allow_html=True)
    section_title("Toutes les analyses")

    df_display = df_analyses.copy()
    df_display["satisfaction"] = df_display["satisfaction"].apply(lambda x: f"{x:.1f}%")
    st.dataframe(df_display, use_container_width=True, hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_load, col_del, col_exp = st.columns(3, gap="medium")

    with col_load:
        section_title("Charger une analyse")
        ids = df_analyses["id"].tolist()
        selected = st.selectbox("Sélectionner l'analyse", ids,
                                format_func=lambda i: f"#{i} — {df_analyses[df_analyses['id']==i]['source'].values[0]} — {df_analyses[df_analyses['id']==i]['date'].values[0]}")
        if st.button("📂 Charger dans le dashboard", type="primary"):
            row = df_analyses[df_analyses["id"]==selected].iloc[0]
            df_avis = load_avis(selected)
            if not df_avis.empty and "texte" in df_avis.columns:
                df_avis = df_avis.rename(columns={"texte":"Avis","sentiment":"Sentiment","confiance":"Confiance (%)"})
                # Restaurer col_produit et col_region si présents
                col_p_bdd = "produit" if "produit" in df_avis.columns else ("Produit" if "Produit" in df_avis.columns else None)
                col_r_bdd = "region"  if "region"  in df_avis.columns else ("Région"  if "Région"  in df_avis.columns else
                            ("Region" if "Region" in df_avis.columns else None))
                st.session_state["resultats_csv"] = df_avis
                st.session_state["colonne_avis"]  = "Avis"
                st.session_state["col_produit"]   = col_p_bdd
                st.session_state["col_region"]    = col_r_bdd
                st.session_state["stats"] = {"total":int(row["total"]),"positifs":int(row["positifs"]),
                                             "negatifs":int(row["negatifs"]),"neutres":int(row["neutres"]),
                                             "satisfaction":float(row["satisfaction"])}
                st.success("✅ Analyse chargée — naviguez vers Rapport ou Analyse CSV.")
            else:
                st.warning("Avis non sauvegardés pour cette analyse.")

    with col_del:
        section_title("Supprimer une analyse")
        del_id = st.selectbox("Sélectionner", ids, key="del_select",
                              format_func=lambda i: f"#{i} — {df_analyses[df_analyses['id']==i]['source'].values[0]}")
        if st.button("🗑️ Supprimer", type="primary"):
            delete_analyse(del_id)
            st.success(f"✅ Analyse #{del_id} supprimée.")
            st.rerun()

    with col_exp:
        section_title("Exporter la base")
        st.download_button("⬇️ Exporter toutes les analyses (CSV)",
                           data=df_analyses.to_csv(index=False).encode("utf-8"),
                           file_name="historique_analyses.csv",mime="text/csv",use_container_width=True)
        all_avis = load_avis()
        if not all_avis.empty:
            st.download_button("⬇️ Exporter tous les avis (CSV)",
                               data=all_avis.to_csv(index=False).encode("utf-8"),
                               file_name="tous_les_avis.csv",mime="text/csv",use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    section_title("Évolution du score de satisfaction dans le temps")
    if len(df_analyses) > 1:
        df_sat = df_analyses[["date","satisfaction"]].copy()
        df_sat["satisfaction"] = pd.to_numeric(df_sat["satisfaction"])
        fig = go.Figure(go.Scatter(x=df_sat["date"],y=df_sat["satisfaction"],
                                   mode="lines+markers",line=dict(color="#E8720A",width=2.5),
                                   marker=dict(size=8),fill="tozeroy",fillcolor="rgba(232,114,10,0.06)"))
        apply_theme(fig)
        fig.update_layout(yaxis=dict(range=[0,100],title="Satisfaction (%)"),height=250)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Lancez plusieurs analyses pour voir l'évolution temporelle de la satisfaction.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 8 — ANNOTATION MANUELLE
# ══════════════════════════════════════════════════════════════════════════════
def page_annotation():
    page_header("✏️ Corpus d'entraînement","Annotation Manuelle",
                "Étiquetez des avis pour enrichir le corpus d'entraînement du modèle")

    col_form, col_info = st.columns([2,1], gap="large")

    with col_form:
        section_title("Annoter un nouvel avis")
        texte = st.text_area("Texte de l'avis", height=120,
                             placeholder="Collez ou rédigez l'avis à annoter…")

        # Prédiction automatique du modèle
        pred_auto = None
        conf_auto = None
        if texte.strip() and modele and vectorizer:
            vec = vectorizer.transform([texte])
            pred_raw = modele.predict(vec)[0]
            pred_auto = normaliser_label(pred_raw)
            if hasattr(modele, "predict_proba"):
                conf_auto = round(float(modele.predict_proba(vec).max()) * 100, 1)

        if pred_auto:
            c_pred = "#009A44" if pred_auto=="Positif" else ("#C00000" if pred_auto=="Négatif" else "#E8720A")
            st.markdown(f"""<div style="background:#F5F5F5;border-left:4px solid {c_pred};
                border-radius:8px;padding:10px 14px;margin-bottom:10px;">
                <span style="font-size:11px;font-weight:700;color:#9A7050;">Prédiction du modèle :</span>
                <span style="font-weight:900;color:{c_pred};font-size:14px;margin-left:8px;">{pred_auto}</span>
                {f'<span style="font-size:11px;color:#9A7050;margin-left:6px;">({conf_auto}%)</span>' if conf_auto else ''}
            </div>""", unsafe_allow_html=True)

        label_options = ["Positif","Négatif","Neutre"]
        default_idx = label_options.index(pred_auto) if pred_auto in label_options else 0
        label = st.radio("Votre annotation (correction si besoin)",
                         label_options, index=default_idx, horizontal=True)
        source = st.text_input("Source / contexte (optionnel)", placeholder="ex: Google Play, enquête terrain…")

        col_btn, col_stat = st.columns([1,2], gap="medium")
        with col_btn:
            if st.button("💾 Enregistrer l'annotation", type="primary", use_container_width=True):
                if texte.strip():
                    save_annotation(texte.strip(), label, source or "Manuel")
                    accord = "✅ Annotation correcte" if label==pred_auto else "⚠️ Correction appliquée"
                    st.success(f"{accord} — avis annoté comme **{label}** et sauvegardé.")
                    st.rerun()
                else:
                    st.warning("Entrez un texte avant d'enregistrer.")

    with col_info:
        section_title("À quoi ça sert ?")
        st.markdown("""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:14px;padding:16px;">
            <p style="font-size:12px;color:#6A5040;line-height:1.7;margin:0;">
            L'annotation manuelle permet de :<br><br>
            • <b>Corriger les erreurs</b> du modèle automatique<br>
            • <b>Constituer un corpus</b> spécifique à votre domaine<br>
            • <b>Réentraîner</b> le modèle sur de nouvelles données<br>
            • <b>Mesurer</b> la précision réelle sur vos avis<br><br>
            Exportez le corpus annoté pour le pipeline de réentraînement.
            </p></div>""", unsafe_allow_html=True)

        df_ann = load_annotations()
        if not df_ann.empty:
            st.markdown("<br>", unsafe_allow_html=True)
            counts = df_ann["label"].value_counts()
            total_ann = len(df_ann)
            st.markdown(f"""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:14px;padding:14px;">
                <div style="font-size:11px;font-weight:800;color:#9A7050;text-transform:uppercase;margin-bottom:10px;">Corpus annoté</div>
                <div style="font-size:2rem;font-weight:900;color:#E8720A;">{total_ann}</div>
                <div style="font-size:11px;color:#9A7050;margin-bottom:8px;">avis annotés au total</div>
                {''.join(f'<div style="font-size:12px;color:#6A5040;">• {lbl} : <b>{cnt}</b> ({cnt/total_ann*100:.0f}%)</div>'
                         for lbl, cnt in counts.items())}
            </div>""", unsafe_allow_html=True)

    # ── Historique ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    df_ann = load_annotations()
    if df_ann.empty:
        st.info("Aucune annotation enregistrée pour l'instant.")
        return

    section_title(f"Historique des annotations — {len(df_ann)} entrées")
    col_filt, col_del, col_exp = st.columns([1,1,1], gap="medium")

    with col_filt:
        filtre_lbl = st.selectbox("Filtrer par label", ["Tous","Positif","Négatif","Neutre"])
    with col_del:
        st.markdown("<div style='margin-top:26px;'>", unsafe_allow_html=True)
        del_id = st.number_input("Supprimer l'annotation n°", min_value=1, step=1, value=1)
        if st.button("🗑️ Supprimer", use_container_width=True):
            delete_annotation(int(del_id))
            st.success(f"Annotation #{del_id} supprimée.")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with col_exp:
        st.markdown("<div style='margin-top:26px;'>", unsafe_allow_html=True)
        st.download_button("⬇️ Exporter le corpus (CSV)",
                           data=df_ann.to_csv(index=False).encode("utf-8"),
                           file_name="corpus_annotations.csv",
                           mime="text/csv", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    df_aff = df_ann if filtre_lbl=="Tous" else df_ann[df_ann["label"]==filtre_lbl]
    st.dataframe(df_aff, use_container_width=True, height=300, hide_index=True)

    # ── Accord modèle / annotation ────────────────────────────────────────────
    if modele and vectorizer and len(df_ann) >= 5:
        st.markdown("<br>", unsafe_allow_html=True)
        section_title("Accord modèle vs annotations humaines")
        try:
            textes_ann = df_ann["texte"].tolist()
            labels_ann = [normaliser_label(l) for l in df_ann["label"]]
            vecs  = vectorizer.transform(textes_ann)
            preds = [normaliser_label(p) for p in modele.predict(vecs)]
            accord = sum(p==l for p,l in zip(preds,labels_ann))
            taux   = accord/len(labels_ann)*100
            c_acc  = "#009A44" if taux>=80 else ("#E8720A" if taux>=60 else "#C00000")
            msg = f"Accord modèle/humain : {accord}/{len(labels_ann)} avis ({taux:.1f}%)"
            actions = [f"Désaccords sur {len(labels_ann)-accord} avis",
                       "Exportez le corpus et réentraînez le modèle pour améliorer la précision",
                       "Concentrez-vous sur les cas de désaccord pour l'annotation future"]
            alert_card("NORMAL" if taux>=80 else "AVERTISSEMENT", msg, actions, c_acc)
        except Exception:
            pass

    # ── Réentraînement sur le corpus annoté ──────────────────────────────────
    if ML_OK and len(df_ann) >= 10:
        st.markdown("<br>", unsafe_allow_html=True)
        section_title("Réentraînement du modèle sur le corpus annoté")
        st.markdown(f"""<div style="background:#FDF8F0;border:1.5px solid #E8C99A;border-radius:14px;padding:14px 16px;margin-bottom:12px;">
            <p style="font-size:12px;color:#6A5040;margin:0;">
            📊 <b>{len(df_ann)} avis annotés</b> disponibles pour l'entraînement.<br>
            Le modèle sera comparé sur 4 algorithmes : Naïve Bayes, Régression Logistique, SVM Linéaire, Random Forest.
            </p></div>""", unsafe_allow_html=True)

        if st.button("🔄 Lancer le réentraînement", type="primary", use_container_width=False):
            with st.spinner("Entraînement en cours — validation croisée 5 plis…"):
                try:
                    textes_t = tuple(df_ann["texte"].tolist())
                    labels_t = tuple([normaliser_label(l) for l in df_ann["label"]])
                    res = entrainer_comparer_modeles(textes_t, labels_t)
                except Exception as e:
                    res = None
                    st.error(f"Erreur : {e}")

            if res:
                resultats_retrain, classes = res
                st.success("✅ Réentraînement terminé !")
                df_retrain = pd.DataFrame(resultats_retrain)
                best_row = df_retrain.loc[df_retrain["F1-Score (%)"].idxmax()]

                c1,c2,c3 = st.columns(3, gap="medium")
                with c1: kpi_card("🏆", f"{best_row['F1-Score (%)']:.1f}%", "Meilleur F1", best_row["Modèle"], color="#E8720A")
                with c2: kpi_card("🎯", f"{best_row['Accuracy (%)']:.1f}%", "Meilleure Accuracy", best_row["Modèle"], color="#009A44")
                with c3: kpi_card("🚨", f"{best_row['F1 Négatif (%)']:.1f}%", "F1 Classe Négative", best_row["Modèle"], color="#C00000")

                st.markdown("<br>", unsafe_allow_html=True)
                section_title("Résultats comparatifs — 4 modèles")
                st.dataframe(df_retrain, use_container_width=True, hide_index=True)

                fig_ret = go.Figure(go.Bar(
                    x=df_retrain["Modèle"], y=df_retrain["F1-Score (%)"],
                    marker=dict(
                        color=["#E8720A" if v==df_retrain["F1-Score (%)"].max() else "rgba(232,114,10,.35)"
                               for v in df_retrain["F1-Score (%)"]],
                        line=dict(width=0),
                    ),
                    text=[f"{v:.1f}%" for v in df_retrain["F1-Score (%)"]],
                    textposition="outside",
                ))
                apply_theme(fig_ret)
                fig_ret.update_layout(
                    yaxis=dict(range=[0, df_retrain["F1-Score (%)"].max()+15], title="F1-Score (%)"),
                    height=320,
                )
                st.plotly_chart(fig_ret, use_container_width=True)
                alert_card("NORMAL",
                           f"Modèle recommandé : {best_row['Modèle']} (F1={best_row['F1-Score (%)']:.1f}%, F1-Négatif={best_row['F1 Négatif (%)']:.1f}%)",
                           ["Exportez le corpus annoté pour réentraîner le modèle en production",
                            "Plus vous annotez d'avis, plus le modèle sera précis",
                            "Comparez ces résultats avec la page Comparaison Modèles"],
                           "#009A44")
            elif res is None and ML_OK:
                st.warning("Pas assez de données ou erreur pendant l'entraînement.")
    elif ML_OK:
        st.markdown("<br>", unsafe_allow_html=True)
        st.info(f"💡 Annotez au moins **10 avis** pour activer le réentraînement ({len(df_ann)} actuellement).")


# ══════════════════════════════════════════════════════════════════════════════
# ROUTING
# ══════════════════════════════════════════════════════════════════════════════
if "Analyse manuelle" in page:
    page_analyse_manuelle()
elif "Collecte" in page:
    page_collecte_automatique()
elif "Analyse CSV" in page:
    page_analyse_csv()
elif "Comparaison" in page:
    page_comparaison_modeles()
elif "Rapport" in page:
    page_rapport_strategique()
elif "Évolution" in page:
    page_evolution_temporelle()
elif "Base de données" in page:
    page_base_donnees()
elif "Annotation" in page:
    page_annotation()
