from fpdf import FPDF
import os

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=20)
pdf.add_page()

ORANGE   = (232, 114, 10)
DARK     = (44,  26,   6)
MUTED    = (120, 80,  40)
BG_LIGHT = (245, 239, 228)
GREEN    = (0,  154,  68)
RED      = (192,   0,   0)
BLUE     = (30,   80, 180)

def header_band(pdf, title):
    pdf.set_fill_color(*ORANGE)
    pdf.rect(0, pdf.get_y(), 210, 14, "F")
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(255, 255, 255)
    pdf.set_x(10)
    pdf.cell(0, 14, title, ln=True)
    pdf.set_text_color(*DARK)
    pdf.ln(3)

def section(pdf, title, color=None):
    c = color or ORANGE
    pdf.set_fill_color(*c)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(255, 255, 255)
    pdf.set_x(10)
    pdf.cell(190, 8, "  " + title, ln=True, fill=True)
    pdf.set_text_color(*DARK)
    pdf.ln(2)

def body(pdf, txt, indent=12):
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*DARK)
    pdf.set_x(indent)
    pdf.multi_cell(190 - (indent - 10), 6, txt)
    pdf.ln(1)

def bullet(pdf, label, value, color=None):
    pdf.set_x(16)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*(color or ORANGE))
    pdf.cell(50, 6, label, ln=False)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*DARK)
    pdf.multi_cell(140, 6, value)

# ── PAGE DE TITRE ─────────────────────────────────────────────────────────────
pdf.set_fill_color(*ORANGE)
pdf.rect(0, 0, 210, 44, "F")
pdf.set_font("Helvetica", "B", 18)
pdf.set_text_color(255, 255, 255)
pdf.set_xy(10, 9)
pdf.cell(0, 10, "SentimentCI  -  Analyse des Avis Clients", ln=True)
pdf.set_font("Helvetica", "", 12)
pdf.set_xy(10, 24)
pdf.cell(0, 8, "Reponse a l'Architecture et aux Technologies Proposees", ln=True)
pdf.set_font("Helvetica", "I", 9)
pdf.set_xy(10, 36)
pdf.cell(0, 6, "Master 2 NLP & Machine Learning  -  Cote d'Ivoire  -  2025", ln=True)
pdf.set_text_color(*DARK)
pdf.set_xy(10, 52)

# ═══════════════════════════════════════════════════════════════════════════════
# 1.5  ARCHITECTURE PROPOSEE
# ═══════════════════════════════════════════════════════════════════════════════
header_band(pdf, "1.5  Architecture Proposee  -  Etat de realisation")

body(pdf,
    "L'architecture proposee comprend six modules fonctionnels. "
    "Le tableau ci-dessous montre comment chacun a ete concretement implemente "
    "dans l'application SentimentCI.")
pdf.ln(2)

# En-tete tableau
pdf.set_fill_color(*ORANGE)
pdf.set_font("Helvetica", "B", 9)
pdf.set_text_color(255, 255, 255)
pdf.set_x(10)
for col, w in [("Module propose", 52), ("Statut", 24), ("Realisation concrete", 114)]:
    pdf.cell(w, 8, col, border=1, fill=True, align="C")
pdf.ln()
pdf.set_text_color(*DARK)

rows = [
    (
        "Collecte (API/Scraping)",
        "Realise", GREEN,
        "Endpoint POST /scraper-url : scraping multi-pages avec BeautifulSoup, "
        "detection auto du selecteur CSS, pagination, filtrage contenus parasites "
        "(RGPD, pub, nav). Supporte Amazon, Jumia CI, Trustpilot, Google Reviews."
    ),
    (
        "Pretraitement NLP",
        "Realise", GREEN,
        "Pipeline nlp/nettoyage.py : tokenisation, suppression stopwords NLTK, "
        "lemmatisation, normalisation accents. Champ texte_nettoye expose dans "
        "chaque reponse API."
    ),
    (
        "Classification Sentiments",
        "Realise", GREEN,
        "SVM lineaire + TF-IDF (F1=65.2%, Acc=81.8%) via modeles/prediction.py. "
        "Couche de correction post-modele : 48 regles linguistiques (negation, "
        "structures neutres, signaux forts) pour corriger les erreurs de classe."
    ),
    (
        "Extraction de Themes",
        "Prevu", (200, 130, 0),
        "LDA implemente dans nlp/themes.py et app.py (Streamlit). "
        "Non encore expose dans l'API REST ni dans l'interface React. "
        "A integrer dans une prochaine version."
    ),
    (
        "Base de Donnees",
        "Realise", GREEN,
        "SQLite (dev) / PostgreSQL (prod) via SQLAlchemy ORM. "
        "Tables : Avis, Analyse, Annotation, User. Sauvegarde automatique "
        "de chaque analyse (dashboard, evolution, breakdowns produit/region)."
    ),
    (
        "Interface Web (Dashboard)",
        "Realise", GREEN,
        "Frontend React 19 + Vite (port 5173). 9 pages fonctionnelles : "
        "Dashboard, Analyse manuelle, Analyse en lot, CSV, Scraping URL, "
        "Produit & Region, Evolution temporelle, Comparaison modeles, Rapport PDF."
    ),
]

for module, statut, color, detail in rows:
    pdf.set_fill_color(*BG_LIGHT)
    pdf.set_x(10)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(*color)
    y0 = pdf.get_y()
    pdf.cell(52, 7, module, border="LTB", fill=True)
    pdf.set_fill_color(*color)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(24, 7, statut, border="TB", fill=True, align="C")
    pdf.set_fill_color(*BG_LIGHT)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(*DARK)
    pdf.multi_cell(114, 7, detail, border="RTB", fill=True)

pdf.ln(4)

# ═══════════════════════════════════════════════════════════════════════════════
# 1.6  TECHNOLOGIES PROPOSEES
# ═══════════════════════════════════════════════════════════════════════════════
header_band(pdf, "1.6  Technologies Proposees  -  Choix retenus et justifications")

# Backend
section(pdf, "Backend")
bullet(pdf, "Propose :", "Spring Boot (Java) ou FastAPI / Django (Python)")
bullet(pdf, "Retenu :", "FastAPI (Python) - ecosysteme NLP/ML natif, compatibilite directe "
       "avec scikit-learn, transformers, pandas. 10 endpoints REST documentes (/docs).", GREEN)
body(pdf,
    "Endpoints implementes : /analyser, /analyser-lot, /analyser-csv, /scraper-url, "
    "/statistiques, /evolution, /annoter, /annotations, /statistiques/par-produit, "
    "/statistiques/par-region, /rapport/pdf. Authentification JWT (register/login).")

# Frontend
section(pdf, "Frontend")
bullet(pdf, "Propose :", "React / Angular")
bullet(pdf, "Retenu :", "React 19 + Vite - HMR, bundling optimise, ecosysteme riche "
       "(lucide-react, recharts, axios).", GREEN)
body(pdf,
    "SPA avec 9 pages, theme graphique Cote d'Ivoire (orange #E8720A, vert #009A44). "
    "Corrections DOM appliquees contre les injections d'extensions navigateur "
    "(attribut translate=no, key props sur rendus conditionnels).")

# Base de donnees
section(pdf, "Base de donnees")
bullet(pdf, "Propose :", "PostgreSQL ou MongoDB")
bullet(pdf, "Retenu :", "SQLite (dev) / PostgreSQL (prod) via SQLAlchemy ORM", GREEN)
body(pdf,
    "Bascule automatique via la variable DATABASE_URL. 4 tables relationnelles. "
    "Breakdowns par produit et par region calcules avec des requetes SQL groupees.")

# NLP
section(pdf, "NLP - Classification")
bullet(pdf, "Propose :", "TF-IDF + SVM / Logistic Regression  +  BERT / CamemBERT")
bullet(pdf, "Retenu :", "TF-IDF + SVM lineaire (production) + BERT evalue (recherche)", GREEN)
pdf.ln(2)

# Tableau modeles
pdf.set_fill_color(*ORANGE)
pdf.set_font("Helvetica", "B", 9)
pdf.set_text_color(255, 255, 255)
pdf.set_x(10)
for col, w in [("Modele", 66), ("F1 Macro", 30), ("Accuracy", 30), ("Temps", 28), ("Role", 36)]:
    pdf.cell(w, 7, col, border=1, fill=True, align="C")
pdf.ln()

modeles = [
    ("Regression Logistique",    "62.4 %", "77.3 %", "0.28 s", "Evalue",     MUTED),
    ("SVM Lineaire (retenu)",    "65.2 %", "81.8 %", "0.32 s", "PRODUCTION", GREEN),
    ("Random Forest",            "64.6 %", "80.4 %", "6.40 s", "Evalue",     MUTED),
    ("BERT DistilCamemBERT",     "38.5 %", "54.3 %", "300 ex.","Recherche",  BLUE),
]
pdf.set_text_color(*DARK)
for nom, f1, acc, t, role, color in modeles:
    pdf.set_fill_color(*BG_LIGHT)
    pdf.set_x(10)
    pdf.set_font("Helvetica", "B" if role == "PRODUCTION" else "", 8.5)
    pdf.cell(66, 6, nom,  border=1, fill=True)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.cell(30, 6, f1,   border=1, fill=True, align="C")
    pdf.cell(30, 6, acc,  border=1, fill=True, align="C")
    pdf.cell(28, 6, t,    border=1, fill=True, align="C")
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(*color)
    pdf.cell(36, 6, role, border=1, fill=True, align="C", ln=True)
    pdf.set_text_color(*DARK)

pdf.ln(3)
body(pdf,
    "Le SVM a ete retenu pour son meilleur equilibre F1/vitesse. Une couche de "
    "correction post-modele (48 regles linguistiques) compense ses limites sur la "
    "classe Neutre : negation ('pas decevant'), structures mitigees ('ni bon ni "
    "mauvais', 'sans plus', 'acceptable'), contrastes ('correct mais un peu lent'). "
    "BERT (F1=38.5%) necessite plusieurs milliers d'exemples pour surpasser le SVM.")

# Themes
section(pdf, "Extraction de themes")
bullet(pdf, "Propose :", "LDA ou BERTopic")
bullet(pdf, "Retenu :", "LDA implemente dans nlp/themes.py - integration API prevue", (200, 130, 0))

# Visualisation
section(pdf, "Visualisation")
bullet(pdf, "Propose :", "Chart.js ou D3.js")
bullet(pdf, "Retenu :", "Recharts (React, base D3) - PieChart, BarChart, LineChart, AreaChart, RadarChart", GREEN)

# Deploiement
section(pdf, "Deploiement")
bullet(pdf, "Propose :", "Docker + serveur Linux ou Cloud")
bullet(pdf, "Retenu :", "Local dev (Vite :5173 + Uvicorn :8004) - pret pour Docker/Nginx en prod", (200, 130, 0))
body(pdf,
    "Architecture containerisable : npm run build + Nginx pour le frontend, "
    "Uvicorn derriere un reverse proxy pour l'API. DATABASE_URL permet de "
    "basculer vers PostgreSQL Cloud sans modification du code.")

# ═══════════════════════════════════════════════════════════════════════════════
# QUESTION : ENTRAINEMENT OU REGLES ?
# ═══════════════════════════════════════════════════════════════════════════════
pdf.add_page()
header_band(pdf, "Question cle : Faut-il forcement reentrainer le modele ?")

body(pdf,
    "Cette question est apparue apres avoir constate que des avis neutres etaient "
    "classes en Negatif ou Positif. Exemples : 'Correct dans l'ensemble, sans plus.', "
    "'Produit acceptable pour le prix.', 'Rien d'exceptionnel, mais pas decevant non plus.'")

section(pdf, "Approche 1 - Regles linguistiques (sans reentrainement)")
body(pdf,
    "On peut corriger une partie significative des erreurs en ajoutant des regles "
    "post-modele sur le texte original. Corrections implementees durant cette session :")

items_regles = [
    ("Structures 'ni X ni Y'",    "ni bonne ni mauvaise  ->  Neutre"),
    ("Negation d'un negatif",     "pas decevant, pas mal  ->  Neutre (et non Negatif)"),
    ("Acceptable / suffisant",    "acceptable pour le prix  ->  Neutre"),
    ("Peut mieux faire",          "peut encore mieux faire  ->  Neutre"),
    ("Sans plus / bof",           "correct dans l'ensemble, sans plus  ->  Neutre"),
    ("Deplacement de regle",      "'ca fait le travail' retire de POSITIF -> NEUTRE_FORT"),
    ("Logique dominance neutre",  "signaux_neutres >= signaux_negatifs -> bascule Neutre"),
]
for label, val in items_regles:
    pdf.set_x(16)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*ORANGE)
    pdf.cell(64, 6, label + " :", ln=False)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*DARK)
    pdf.cell(0, 6, val, ln=True)

pdf.ln(2)
body(pdf,
    "Resultat apres corrections : les 6 phrases neutres testees (via /analyser-lot) "
    "sont toutes classees Neutre correctement. Les regles sont actives immediatement "
    "sans modifier ni recharger le modele PKL.")

section(pdf, "Approche 2 - Reentrainement (necessaire a terme)")
body(pdf, "Les regles couvrent les cas connus mais ne generalisent pas. "
     "Le reentrainement est indispensable pour :")

limites = [
    "Ameliorer le F1 global (cible : 80%+ contre 65.2% actuel)",
    "Couvrir des formulations imprevues et des argots locaux (francais ivoirien)",
    "Reduire le biais de classe : la classe Neutre est sous-representee",
    "Ameliorer BERT (necessite 2 000+ exemples par classe contre 300 actuellement)",
    "Generaliser sur des domaines produit varies (electronique, alimentaire, mode...)",
]
for l in limites:
    pdf.set_x(18)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*DARK)
    pdf.cell(5, 6, "-", ln=False)
    pdf.multi_cell(175, 6, l)

section(pdf, "Strategie recommandee : approche hybride")
steps = [
    ("Maintenant (fait)",
     "48 regles linguistiques actives. Corrections des cas les plus frequents."),
    ("Court terme (2-4 semaines)",
     "Utiliser la page 'Notation manuelle' pour annoter 300+ nouveaux avis Neutres. "
     "Relancer : python modeles/entrainement.py pour reentrainer le SVM."),
    ("Moyen terme (2-3 mois)",
     "Atteindre 1 000+ exemples par classe. Comparer SVM vs BERT fine-tune. "
     "Evaluer CamemBERT sur un corpus ivoirien elargi."),
    ("Long terme",
     "Pipeline semi-automatique : modele pre-annote, humain corrige, "
     "corrections reentrent automatiquement dans l'entrainement (active learning)."),
]
for titre, desc in steps:
    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*ORANGE)
    pdf.cell(0, 6, titre, ln=True)
    pdf.set_x(20)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*DARK)
    pdf.multi_cell(178, 6, desc)
    pdf.ln(1)

section(pdf, "Conclusion")
body(pdf,
    "Non, il n'est pas indispensable de reentrainer pour corriger les cas connus. "
    "Les regles linguistiques offrent une amelioration immediate et explicable. "
    "Mais le reentrainement reste la seule voie pour une robustesse generalisee. "
    "Les deux approches sont complementaires : les regles corrigent les cas connus, "
    "le reentrainement ameliore la generalisation sur les cas inconnus.")

# Pied de page
pdf.set_y(-18)
pdf.set_font("Helvetica", "I", 8)
pdf.set_text_color(*MUTED)
pdf.cell(0, 5,
    "SentimentCI  -  Application d'analyse des avis clients  |  Master 2 NLP & ML  -  Cote d'Ivoire 2025",
    align="C", ln=True)

out = os.path.join("C:/Users/JUNIOR/Desktop/memoire", "reponse_architecture.pdf")
pdf.output(out)
print("PDF genere :", out)
