"""
Génération du rapport de documentation complet — SentimentCI
"""
from fpdf import FPDF
from datetime import datetime
import os

OUT = os.path.join(os.path.dirname(__file__), "Documentation_SentimentCI.pdf")

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=18)
        self.add_page()

    # ── Couleurs ──────────────────────────────────────────────────────
    ORANGE  = (232, 114, 10)
    VERT    = (0, 154, 68)
    DARK    = (26, 13, 0)
    GRIS    = (110, 80, 50)
    BG_CARD = (253, 248, 240)
    BG_LIGHT= (245, 239, 228)
    BLANC   = (255, 255, 255)
    ROUGE   = (192, 0, 0)

    def header(self):
        # Bandeau drapeau CI
        self.set_fill_color(*self.ORANGE)
        self.rect(0, 0, 70, 3, "F")
        self.set_fill_color(*self.BLANC)
        self.rect(70, 0, 70, 3, "F")
        self.set_fill_color(*self.VERT)
        self.rect(140, 0, 70, 3, "F")
        # Ligne orange fine en haut
        self.set_fill_color(*self.ORANGE)
        self.rect(0, 3, 210, 1, "F")
        self.ln(2)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*self.GRIS)
        self.cell(0, 5, f"SentimentCI — Documentation Technique | Master 2 NLP & ML — Côte d'Ivoire 2025", align="C")
        self.set_font("Helvetica", "", 8)
        self.set_xy(0, -14)
        self.cell(0, 5, f"Page {self.page_no()}", align="R", ln=True)

    # ── Helpers ───────────────────────────────────────────────────────
    def titre_section(self, numero, texte):
        self.ln(6)
        self.set_fill_color(*self.ORANGE)
        self.rect(10, self.get_y(), 3, 8, "F")
        self.set_x(15)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*self.DARK)
        self.cell(0, 8, f"{numero}. {texte}", ln=True)
        self.set_draw_color(*self.ORANGE)
        self.set_line_width(0.4)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def sous_titre(self, texte, couleur=None):
        self.ln(3)
        c = couleur or self.ORANGE
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*c)
        self.cell(0, 6, texte, ln=True)
        self.set_text_color(*self.DARK)
        self.ln(1)

    def corps(self, texte, indent=0):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*self.DARK)
        self.set_x(10 + indent)
        self.multi_cell(190 - indent, 5.5, texte)
        self.ln(1)

    def puce(self, texte, ok=True):
        self.set_x(16)
        couleur = self.VERT if ok else self.ROUGE
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*couleur)
        self.cell(8, 5.5, "●")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*self.DARK)
        self.multi_cell(182, 5.5, texte)

    def badge(self, texte, couleur=None):
        c = couleur or self.ORANGE
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*c)
        self.set_fill_color(c[0], c[1], c[2], )
        self.set_draw_color(*c)
        self.set_line_width(0.3)
        x, y = self.get_x(), self.get_y()
        w = self.get_string_width(texte) + 8
        self.rect(x, y+1, w, 6, "D")
        self.set_xy(x+1, y)
        self.cell(w, 8, texte)
        self.set_x(x + w + 4)

    def tableau_ligne(self, cols, widths, header=False, alt=False):
        if header:
            self.set_fill_color(*self.ORANGE)
            self.set_text_color(*self.BLANC)
            self.set_font("Helvetica", "B", 9)
        elif alt:
            self.set_fill_color(*self.BG_LIGHT)
            self.set_text_color(*self.DARK)
            self.set_font("Helvetica", "", 9)
        else:
            self.set_fill_color(*self.BLANC)
            self.set_text_color(*self.DARK)
            self.set_font("Helvetica", "", 9)
        self.set_draw_color(220, 200, 170)
        self.set_line_width(0.2)
        self.set_x(10)
        for i, (col, w) in enumerate(zip(cols, widths)):
            self.cell(w, 7, str(col), border=1, fill=True)
        self.ln()

    def carte_info(self, titre, contenu):
        self.ln(2)
        y = self.get_y()
        self.set_fill_color(*self.BG_CARD)
        self.set_draw_color(*self.ORANGE)
        self.set_line_width(0.3)
        # calcul hauteur approximative
        self.rect(10, y, 190, 5 + len(contenu.split('\n'))*5.5 + 6, "FD")
        self.set_fill_color(*self.ORANGE)
        self.rect(10, y, 3, 5 + len(contenu.split('\n'))*5.5 + 6, "F")
        self.set_xy(16, y + 3)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*self.ORANGE)
        self.cell(0, 5, titre, ln=True)
        self.set_x(16)
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(*self.DARK)
        self.multi_cell(182, 5.5, contenu)
        self.ln(3)


# ══════════════════════════════════════════════════════════════════════
#  PAGE DE COUVERTURE
# ══════════════════════════════════════════════════════════════════════
pdf = PDF()
pdf.set_margins(10, 6, 10)

# Fond dégradé (simulation)
pdf.set_fill_color(253, 246, 236)
pdf.rect(0, 0, 210, 297, "F")

# Bandes décoratives
pdf.set_fill_color(*PDF.ORANGE)
pdf.rect(0, 0, 210, 4, "F")
pdf.set_fill_color(*PDF.VERT)
pdf.rect(0, 293, 210, 4, "F")

# Grand logo CI
pdf.set_y(40)
pdf.set_font("Helvetica", "B", 60)
pdf.set_text_color(*PDF.ORANGE)
pdf.cell(0, 30, "SentimentCI", align="C", ln=True)

pdf.set_font("Helvetica", "", 16)
pdf.set_text_color(*PDF.GRIS)
pdf.cell(0, 8, "Plateforme intelligente d'analyse des avis clients", align="C", ln=True)
pdf.set_font("Helvetica", "", 13)
pdf.cell(0, 7, "Cote d'Ivoire  |  NLP & Machine Learning", align="C", ln=True)

pdf.ln(12)
# Ligne déco
pdf.set_draw_color(*PDF.ORANGE)
pdf.set_line_width(1)
pdf.line(40, pdf.get_y(), 170, pdf.get_y())
pdf.ln(12)

# Infos document
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(*PDF.DARK)
infos = [
    ("Document", "Documentation Technique Complète"),
    ("Projet",   "Memoire de fin d'etudes Master 2"),
    ("Domaine",  "NLP, Machine Learning, Web Fullstack"),
    ("Email",    "jeanmermozgouraud@gmail.com"),
    ("Date",     datetime.now().strftime("%d %B %Y")),
    ("Version",  "1.0 — Finale"),
]
for label, val in infos:
    pdf.set_x(45)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*PDF.ORANGE)
    pdf.cell(40, 7, label + " :")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*PDF.DARK)
    pdf.cell(0, 7, val, ln=True)

pdf.ln(14)
pdf.set_font("Helvetica", "B", 10)
pdf.set_text_color(*PDF.GRIS)
pdf.cell(0, 6, "Technologies : Python · FastAPI · React · SQLite · TF-IDF · SVM · BERT · Docker", align="C", ln=True)

# Bordure déco bas
pdf.set_y(255)
pdf.set_draw_color(*PDF.ORANGE)
pdf.set_line_width(0.5)
pdf.line(40, pdf.get_y(), 170, pdf.get_y())
pdf.ln(6)
pdf.set_font("Helvetica", "I", 9)
pdf.set_text_color(*PDF.GRIS)
pdf.cell(0, 5, "Document genere automatiquement par le systeme SentimentCI", align="C", ln=True)


# ══════════════════════════════════════════════════════════════════════
#  TABLE DES MATIÈRES
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.set_font("Helvetica", "B", 16)
pdf.set_text_color(*PDF.DARK)
pdf.ln(4)
pdf.cell(0, 10, "Table des matieres", ln=True)
pdf.set_draw_color(*PDF.ORANGE)
pdf.set_line_width(0.5)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(6)

sections = [
    ("1.", "Contexte et Problematique"),
    ("2.", "Objectifs du Projet"),
    ("3.", "Architecture du Systeme"),
    ("4.", "Technologies Utilisees"),
    ("5.", "Module Backend — FastAPI"),
    ("6.", "Module Frontend — React"),
    ("7.", "Pipeline NLP & Machine Learning"),
    ("8.", "Modeles de Classification"),
    ("9.", "Tableau de Bord Decisionnel"),
    ("10.", "Systeme d'Authentification"),
    ("11.", "Fonctionnalites Implementees"),
    ("12.", "Resultats et Performances"),
    ("13.", "Conformite au Cahier des Charges"),
    ("14.", "Perspectives et Limites"),
]
for num, titre in sections:
    pdf.set_x(16)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*PDF.ORANGE)
    pdf.cell(14, 7, num)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*PDF.DARK)
    pdf.cell(0, 7, titre, ln=True)
    pdf.set_draw_color(220, 200, 170)
    pdf.set_line_width(0.1)
    pdf.line(16, pdf.get_y(), 200, pdf.get_y())


# ══════════════════════════════════════════════════════════════════════
#  1. CONTEXTE ET PROBLEMATIQUE
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("1", "Contexte et Problematique")

pdf.corps(
    "Avec l'essor du commerce electronique et des plateformes numeriques, les entreprises "
    "recoivent quotidiennement un volume important d'avis clients via les sites web, "
    "applications mobiles, reseaux sociaux et plateformes d'evaluation (Google Reviews, "
    "Facebook, marketplaces, etc.)."
)
pdf.corps(
    "Ces avis influencent fortement les decisions d'achat et constituent une source strategique "
    "d'information sur la qualite des produits et services. Cependant, leur volume rend difficile "
    "une analyse manuelle efficace et systematique."
)
pdf.corps(
    "L'exploitation intelligente de ces donnees textuelles a travers l'analyse automatique des "
    "sentiments permettrait d'identifier les points forts et faiblesses des produits, d'ameliorer "
    "la strategie commerciale et d'optimiser la satisfaction client."
)

pdf.sous_titre("1.1  Problematique centrale")
pdf.carte_info(
    "Question de recherche",
    "Comment concevoir une application capable de collecter, analyser et interpreter automatiquement "
    "les avis clients afin de fournir des indicateurs decisionnels permettant d'optimiser la "
    "performance commerciale d'une entreprise ?"
)

pdf.sous_titre("1.2  Contexte geographique")
pdf.corps(
    "Le projet SentimentCI est ancre dans le contexte economique de la Cote d'Ivoire, un marche "
    "en pleine numerisation ou les plateformes e-commerce (Jumia CI, CIShop) connaissent une "
    "croissance rapide. Les couleurs et la symbolique du drapeau ivoirien (orange, blanc, vert) "
    "sont integrees dans l'interface pour ancrer le projet dans son contexte local."
)


# ══════════════════════════════════════════════════════════════════════
#  2. OBJECTIFS
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("2", "Objectifs du Projet")

pdf.sous_titre("2.1  Objectif General")
pdf.corps(
    "Developper une application intelligente d'analyse des avis clients integrant un module "
    "d'analyse des sentiments afin de produire des indicateurs strategiques d'aide a la decision "
    "commerciale."
)

pdf.sous_titre("2.2  Objectifs Specifiques")
objectifs = [
    "Mettre en place un module de collecte automatique des avis clients depuis differentes plateformes numeriques.",
    "Concevoir un pipeline de traitement du langage naturel (nettoyage, normalisation, tokenisation, suppression des mots vides).",
    "Implementer un modele de classification des sentiments en 3 classes : Positif, Negatif, Neutre.",
    "Identifier les themes recurrents (qualite produit, prix, service client) via LDA.",
    "Developper un tableau de bord decisionnel avec score global, repartition, evolution temporelle, analyse par produit et par region.",
    "Generer automatiquement des rapports analytiques PDF pour la direction commerciale.",
    "Implementer un systeme d'authentification securise (inscription, connexion, JWT).",
    "Comparer plusieurs modeles ML (Regression Logistique, SVM, Random Forest, BERT).",
]
for obj in objectifs:
    pdf.puce(obj)


# ══════════════════════════════════════════════════════════════════════
#  3. ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("3", "Architecture du Systeme")

pdf.corps(
    "L'application suit une architecture client-serveur moderne en microservices, avec une separation "
    "claire entre le frontend React et le backend FastAPI. Les modules sont organises de facon "
    "independante pour faciliter la maintenance et l'evolution."
)

pdf.sous_titre("3.1  Schema d'architecture")

composants = [
    ("Module", "Description", "Port/Chemin"),
    ("Frontend React (Vite)", "Interface utilisateur — SPA monopage", "localhost:5173"),
    ("Backend FastAPI", "API REST — 18 endpoints", "localhost:8004"),
    ("Base de donnees SQLite", "Stockage persistant avis, users, analyses", "sentimentci.db"),
    ("Module NLP", "Nettoyage, tokenisation, vectorisation TF-IDF", "mon_projet/nlp/"),
    ("Module Modeles", "Entrainement, prediction, comparaison ML", "mon_projet/modeles/"),
    ("Module IA Avancee", "BERT DistilCamemBERT", "mon_projet/ia_avancee/"),
    ("Module Analytics", "Evolution temporelle, recommandations", "mon_projet/analytics/"),
    ("Module Scraping", "Collecte automatique via BeautifulSoup", "api endpoint /scraper-url"),
    ("Docker", "Containerisation complete de l'application", "docker-compose.yml"),
]
largeurs = [55, 80, 55]
for i, row in enumerate(composants):
    pdf.tableau_ligne(row, largeurs, header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.sous_titre("3.2  Flux de donnees")
pdf.corps(
    "1. L'utilisateur s'authentifie (JWT) → acces au dashboard\n"
    "2. Saisie d'un avis (manuel / lot / CSV / scraping)\n"
    "3. Envoi vers l'API FastAPI\n"
    "4. Pipeline NLP : nettoyage → tokenisation → vectorisation TF-IDF\n"
    "5. Classification ML → sentiment (Positif / Negatif / Neutre) + score de confiance\n"
    "6. Sauvegarde en base SQLite (table avis)\n"
    "7. Aggregation dans la table analyses\n"
    "8. Restitution dans le dashboard React (graphiques, KPIs, rapports)"
)


# ══════════════════════════════════════════════════════════════════════
#  4. TECHNOLOGIES
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("4", "Technologies Utilisees")

technos = {
    "Backend": [
        ("FastAPI 0.110+",         "Framework API REST Python — haute performance, documentation auto Swagger"),
        ("Uvicorn",                "Serveur ASGI — execution de l'application FastAPI"),
        ("SQLAlchemy 2.0",         "ORM Python — gestion de la base de donnees (SQLite / PostgreSQL)"),
        ("Pydantic 2.0",           "Validation des donnees entrees/sorties de l'API"),
        ("python-jose",            "Generation et verification des tokens JWT"),
        ("bcrypt",                 "Hachage securise des mots de passe"),
        ("python-multipart",       "Gestion des uploads de fichiers CSV"),
        ("fpdf2",                  "Generation de rapports PDF"),
        ("BeautifulSoup4",         "Scraping HTML des pages web (collecte d'avis)"),
        ("requests",               "Client HTTP pour le scraping"),
    ],
    "NLP & Machine Learning": [
        ("scikit-learn",           "Pipeline ML : TF-IDF, SVM, Regression Logistique, Random Forest"),
        ("NLTK",                   "Traitement du langage : tokenisation, stopwords, stemming"),
        ("Transformers (HuggingFace)", "BERT — modele DistilCamemBERT pour l'analyse avancee"),
        ("PyTorch",                "Framework deep learning pour BERT"),
        ("pandas",                 "Manipulation des datasets CSV et DataFrames"),
        ("numpy",                  "Calculs numeriques vectorises"),
        ("LDA (sklearn)",          "Extraction de themes — Latent Dirichlet Allocation"),
    ],
    "Frontend": [
        ("React 19",               "Bibliotheque UI — composants reactifs"),
        ("Vite",                   "Bundler ultra-rapide — dev server et build optimise"),
        ("Recharts",               "Graphiques interactifs : PieChart, BarChart, LineChart"),
        ("Axios",                  "Client HTTP avec intercepteurs pour les appels API"),
    ],
    "Infrastructure": [
        ("Docker",                 "Containerisation — Dockerfile backend et frontend"),
        ("Docker Compose",         "Orchestration multi-conteneurs"),
        ("Nginx",                  "Reverse proxy pour la configuration de production"),
        ("SQLite",                 "Base de donnees embarquee (dev) — PostgreSQL compatible"),
        ("Git",                    "Controle de version du code source"),
    ],
}

for categorie, items in technos.items():
    pdf.sous_titre(f"■  {categorie}", couleur=PDF.ORANGE)
    cols_h = ["Outil / Librairie", "Role dans le projet"]
    pdf.tableau_ligne(cols_h, [60, 130], header=True)
    for i, (outil, role) in enumerate(items):
        pdf.tableau_ligne([outil, role], [60, 130], alt=(i%2==0))
    pdf.ln(3)


# ══════════════════════════════════════════════════════════════════════
#  5. BACKEND FASTAPI
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("5", "Module Backend — FastAPI")

pdf.corps(
    "Le backend est une API REST construite avec FastAPI, exposant 18 endpoints organises par domaine. "
    "Il gere l'authentification JWT, l'analyse NLP, le scraping, la persistence en base et la "
    "generation de rapports PDF."
)

pdf.sous_titre("5.1  Endpoints de l'API")
endpoints = [
    ("Methode", "Endpoint", "Description"),
    ("GET",  "/",                         "Accueil — informations API"),
    ("POST", "/auth/register",            "Inscription utilisateur (nom, email, mdp)"),
    ("POST", "/auth/login",              "Connexion — retourne token JWT"),
    ("POST", "/analyser",               "Analyse d'un avis unique"),
    ("POST", "/analyser-lot",           "Analyse d'un lot de textes"),
    ("POST", "/analyser-csv",           "Upload et analyse d'un fichier CSV"),
    ("POST", "/scraper-url",            "Scraping + analyse d'une URL"),
    ("GET",  "/statistiques",           "Stats globales depuis la base"),
    ("GET",  "/statistiques/par-produit","Breakdown sentiments par produit"),
    ("GET",  "/statistiques/par-region","Breakdown sentiments par region"),
    ("GET",  "/evolution",              "Evolution mensuelle des sentiments"),
    ("GET",  "/comparaison-modeles",    "Resultats comparaison ML (JSON)"),
    ("POST", "/annoter",                "Annotation manuelle d'un avis"),
    ("GET",  "/annotations",            "Liste des annotations manuelles"),
    ("GET",  "/avis",                   "Liste des avis (filtre par sentiment)"),
    ("GET",  "/rapport/pdf",            "Generation et telechargement rapport PDF"),
    ("GET",  "/docs",                   "Documentation interactive Swagger UI"),
]
for i, row in enumerate(endpoints):
    pdf.tableau_ligne(row, [22, 65, 103], header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.sous_titre("5.2  Modele de donnees")
pdf.corps(
    "4 tables SQLAlchemy :\n"
    "• users        — id, nom, email, hashed_password, role, created_at\n"
    "• avis         — id, texte, sentiment, confiance, source, produit, region, date_analyse\n"
    "• analyses     — id, date, source, total, positifs, negatifs, neutres, satisfaction\n"
    "• annotations  — id, date, texte, label, source (pour re-entrainement)"
)

pdf.sous_titre("5.3  Securite")
pdf.puce("Hachage bcrypt des mots de passe (salage automatique, irreversible)")
pdf.puce("Tokens JWT signes HS256 — expiration 24h")
pdf.puce("CORS configure pour autoriser les requetes du frontend React")
pdf.puce("Validation Pydantic sur toutes les entrees utilisateur")


# ══════════════════════════════════════════════════════════════════════
#  6. FRONTEND REACT
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("6", "Module Frontend — React")

pdf.corps(
    "L'interface utilisateur est une Single Page Application (SPA) construite avec React 19 et "
    "Vite. Elle est organisee en pages autonomes accessibles via une sidebar de navigation. "
    "Le design s'inspire des couleurs du drapeau ivoirien (orange, blanc, vert)."
)

pdf.sous_titre("6.1  Pages de l'application")
pages = [
    ("Page", "Route", "Description"),
    ("Login",                "auth",          "Formulaire de connexion avec JWT"),
    ("Register",             "auth",          "Formulaire d'inscription avec validation"),
    ("Dashboard",            "dashboard",     "KPIs globaux, donut chart, tableau recapitulatif cliquable"),
    ("Analyse manuelle",     "manuelle",      "Analyse d'un avis unique avec score de confiance"),
    ("Analyse en lot",       "lot",           "Analyse multiple de textes avec stats globales"),
    ("Analyse CSV",          "csv",           "Upload CSV, detection colonnes, breakdown produit/region"),
    ("Scraping URL",         "scraping",      "Collecte automatique avec presets plateformes"),
    ("Produit & Region",     "produit_region","Breakdown depuis la BDD avec graphiques stacked bar"),
    ("Evolution temporelle", "evolution",     "LineChart mensuel de l'evolution des sentiments"),
    ("Comparaison modeles",  "comparaison",   "Tableau benchmark ML + graphiques radar"),
    ("Rapport strategique",  "rapport",       "Generation PDF telechargeable"),
]
for i, row in enumerate(pages):
    pdf.tableau_ligne(row, [40, 30, 120], header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.sous_titre("6.2  Composants reutilisables")
composants_ui = [
    "KpiCard — carte statistique avec icone, valeur et sous-label colore",
    "SentimentBadge — badge couleur (vert/rouge/orange) avec score de confiance",
    "SectionTitle — titre de section avec style uniforme",
    "Sidebar — navigation laterale avec gestion utilisateur connecte",
    "BearLoading — indicateur de chargement global lors des appels API",
    "PageHeader — en-tete de page avec badge et sous-titre",
    "PanneauDetail — panneau lateral coulissant pour consulter les avis",
]
for c in composants_ui:
    pdf.puce(c)

pdf.sous_titre("6.3  Gestion de l'etat")
pdf.corps(
    "• Etat local React (useState, useEffect) pour chaque page\n"
    "• Persistance auth dans localStorage (token JWT + donnees user)\n"
    "• Intercepteurs Axios pour l'indicateur de chargement global\n"
    "• Rechargement automatique des donnees au montage des composants"
)


# ══════════════════════════════════════════════════════════════════════
#  7. PIPELINE NLP
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("7", "Pipeline NLP & Machine Learning")

pdf.corps(
    "Le pipeline de traitement du langage naturel transforme un texte brut en vecteur numerique "
    "exploitable par les modeles de classification. Il est implementé dans le module mon_projet/nlp/."
)

pdf.sous_titre("7.1  Etapes du pipeline de nettoyage")
etapes = [
    ("Etape", "Operation", "Module"),
    ("1", "Mise en minuscules",                          "nettoyage.py"),
    ("2", "Suppression URLs, mentions, hashtags",        "nettoyage.py"),
    ("3", "Suppression ponctuation et caracteres speciaux", "nettoyage.py"),
    ("4", "Tokenisation (split par mots)",               "nettoyage.py"),
    ("5", "Suppression stopwords FR + EN (NLTK)",        "nettoyage.py"),
    ("6", "Stemming SnowballStemmer (francais)",         "nettoyage.py"),
    ("7", "Vectorisation TF-IDF (max 10 000 features)",  "modeles/entrainement.py"),
    ("8", "Classification ML → label + probabilite",     "modeles/prediction.py"),
]
for i, row in enumerate(etapes):
    pdf.tableau_ligne(row, [10, 115, 55], header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.sous_titre("7.2  Extraction de themes — LDA")
pdf.corps(
    "Le module nlp/themes.py implemente l'extraction de themes via LDA "
    "(Latent Dirichlet Allocation de scikit-learn). Pour un corpus de textes, il retourne "
    "les N themes dominants avec les mots-cles associes et leur poids moyen dans les documents. "
    "Cela permet d'identifier automatiquement les sujets recurrents : qualite produit, "
    "prix, service client, livraison, etc."
)

pdf.sous_titre("7.3  Dataset d'entrainement")
pdf.carte_info(
    "Donnees : Training_Data_Google_Play_re.csv",
    "Source : avis Google Play Store (applications mobiles)\n"
    "Langue : Anglais/Francais\n"
    "Classes : Positif, Negatif, Neutre (3 classes)\n"
    "Preprocessing : pipeline NLP complet applique avant vectorisation"
)


# ══════════════════════════════════════════════════════════════════════
#  8. MODELES ML
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("8", "Modeles de Classification des Sentiments")

pdf.sous_titre("8.1  Resultats de la comparaison")
pdf.corps(
    "4 modeles ont ete entraines, evalues et compares sur les memes donnees de test. "
    "La metrique principale est le F1-Score macro (equilibre entre Precision et Rappel)."
)

modeles = [
    ("Modele",                  "Accuracy", "Precision", "Recall", "F1-Score", "Temps"),
    ("Regression Logistique",   "77.26%",   "63.12%",    "62.04%", "62.37%",   "0.28 s"),
    ("SVM Lineaire (meilleur)", "81.77%",   "65.89%",    "64.61%", "65.22%",   "0.32 s"),
    ("Random Forest",           "80.44%",   "65.23%",    "64.01%", "64.57%",   "6.40 s"),
    ("BERT DistilCamemBERT",    "54.33%",   "39.12%",    "38.01%", "38.51%",   "300 ex."),
]
for i, row in enumerate(modeles):
    pdf.tableau_ligne(row, [52, 22, 24, 22, 24, 22], header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.sous_titre("8.2  Analyse des resultats")
pdf.puce("SVM Lineaire est le meilleur modele classique avec 81.77% d'accuracy et F1=65.22%")
pdf.puce("Regression Logistique offre un bon compromis vitesse/performance (0.28s)")
pdf.puce("Random Forest est plus lent (6.40s) pour un gain marginal vs Regression Logistique")
pdf.puce(
    "BERT sous-performe (F1=38.51%) car entraine sur seulement 300 exemples — necessite "
    "un dataset beaucoup plus grand pour exprimer son potentiel (> 10 000 exemples recommandes)",
    ok=False
)

pdf.sous_titre("8.3  Modele selectionne en production")
pdf.carte_info(
    "SVM Lineaire + TF-IDF — Modele de production",
    "Le SVM Lineaire avec vectorisation TF-IDF a ete selectionne pour la production car il "
    "offre le meilleur equilibre entre performance (F1=65.22%, Accuracy=81.77%), vitesse "
    "de prediction (0.32s) et interpretabilite. Il est serialize via pickle et charge "
    "au demarrage de l'API pour des predictions en temps reel."
)

pdf.sous_titre("8.4  Validation croisee (5 folds)")
pdf.corps(
    "Une validation croisee k-fold (k=5) a ete realisee pour estimer la stabilite des modeles. "
    "Les scores cv_scores.json confirment la robustesse du SVM Lineaire avec une faible variance "
    "entre les folds, indiquant une bonne capacite de generalisation."
)


# ══════════════════════════════════════════════════════════════════════
#  9. TABLEAU DE BORD
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("9", "Tableau de Bord Decisionnel")

pdf.corps(
    "Le tableau de bord est l'interface centrale de l'application. Il presente les indicateurs "
    "strategiques en temps reel depuis la base de donnees et offre une vue interactive et "
    "actionnable des sentiments clients."
)

fonctionnalites_dashboard = [
    ("KPI Global",          "Score de satisfaction (%), total avis, repartition pos/neg/neutre"),
    ("Donut Chart",         "Repartition des sentiments — clic pour afficher les avis correspondants"),
    ("Panneau lateral",     "Consultation des avis filtres avec recherche en temps reel"),
    ("Tableau recapitulatif","Lignes cliquables avec barres de progression par sentiment"),
    ("Statut API",          "Indicateur de connexion backend en temps reel"),
    ("Score satisfaction",  "Jauge color-codee : vert (>=70%), orange (>=50%), rouge (<50%)"),
    ("Evolution temporelle","LineChart mensuel de l'evolution des 3 sentiments"),
    ("Analyse par produit", "Breakdown tabluaire + graphique stacked bar par produit"),
    ("Analyse par region",  "Breakdown tabulaire + graphique stacked bar par zone geographique"),
    ("Comparaison modeles", "Tableau benchmark + graphiques de performance des 4 modeles ML"),
    ("Rapport PDF",         "Generation et telechargement d'un rapport strategique complet"),
]
cols_h = ["Composant", "Description"]
pdf.tableau_ligne(cols_h, [48, 142], header=True)
for i, (comp, desc) in enumerate(fonctionnalites_dashboard):
    pdf.tableau_ligne([comp, desc], [48, 142], alt=(i%2==0))


# ══════════════════════════════════════════════════════════════════════
#  10. AUTHENTIFICATION
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("10", "Systeme d'Authentification")

pdf.corps(
    "Un systeme d'authentification complet a ete implemente pour securiser l'acces a "
    "l'application. Il repose sur les standards modernes JWT (JSON Web Token) et le "
    "hachage bcrypt pour les mots de passe."
)

pdf.sous_titre("10.1  Flux d'authentification")
pdf.corps(
    "1. Inscription : l'utilisateur soumet nom + email + mot de passe\n"
    "2. Le backend valide les donnees et verifie l'unicite de l'email\n"
    "3. Le mot de passe est hache avec bcrypt (salage automatique)\n"
    "4. Un token JWT signe HS256 est genere (expire apres 24h)\n"
    "5. Le token est stocke dans localStorage cote client\n"
    "6. A chaque requete API, le token peut etre transmis dans l'en-tete Authorization\n"
    "7. Deconnexion : suppression du token du localStorage"
)

pdf.sous_titre("10.2  Interface utilisateur")
pdf.puce("Page de connexion : email + mot de passe avec bouton afficher/cacher")
pdf.puce("Page d'inscription : nom, email, mot de passe, confirmation avec validation temps reel")
pdf.puce("Sidebar : affiche le nom, les initiales, le statut connecte (point vert anime)")
pdf.puce("Bouton deconnexion integre dans la sidebar")
pdf.puce("Persistance : reste connecte apres fermeture/rafraichissement du navigateur")
pdf.puce("Redirection automatique : non connecte → page login, connecte → dashboard")

pdf.sous_titre("10.3  Securite implementee")
pdf.carte_info(
    "Mesures de securite",
    "• Hachage bcrypt : irreversible, resistant aux attaques par force brute\n"
    "• JWT HS256 : signe avec cle secrete, expire en 24h\n"
    "• Validation Pydantic : tous les champs sont valides cote serveur\n"
    "• CORS : configure pour n'accepter que les requetes du frontend\n"
    "• Mot de passe minimum 6 caracteres, email unique en base"
)


# ══════════════════════════════════════════════════════════════════════
#  11. FONCTIONNALITES IMPLEMENTEES
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("11", "Fonctionnalites Implementees")

pdf.sous_titre("11.1  Collecte des avis")
methodes_collecte = [
    ("Methode", "Description", "Statut"),
    ("Analyse manuelle",    "Saisie directe d'un avis unique",           "Implemente"),
    ("Analyse en lot",      "Saisie de plusieurs avis separement",        "Implemente"),
    ("Import CSV",          "Upload fichier CSV, detection auto colonnes", "Implemente"),
    ("Scraping URL",        "Extraction automatique depuis n'importe quelle URL HTML", "Implemente"),
    ("Presets plateformes", "Boutons Amazon, Google Reviews, Jumia, Trustpilot, Facebook", "Implemente"),
    ("Pagination scraping", "Suivi automatique des pages suivantes",      "Implemente"),
]
for i, row in enumerate(methodes_collecte):
    pdf.tableau_ligne(row, [40, 100, 50], header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.sous_titre("11.2  Analyse et classification")
pdf.puce("Classification 3 classes : Positif, Negatif, Neutre")
pdf.puce("Score de confiance (probabilite) pour chaque prediction")
pdf.puce("Texte nettoye affiche pour transparence du pipeline NLP")
pdf.puce("Analyse par lot avec statistiques globales immediates")
pdf.puce("Breakdown par produit et par region lors de l'import CSV")

pdf.sous_titre("11.3  Visualisations")
pdf.puce("PieChart / DonutChart de repartition des sentiments")
pdf.puce("BarChart empile par produit et par region")
pdf.puce("LineChart d'evolution temporelle mensuelle")
pdf.puce("Graphique radar/barres de comparaison des modeles ML")
pdf.puce("Jauge de satisfaction avec code couleur")

pdf.sous_titre("11.4  Annotation et re-entrainement")
pdf.puce("Page d'annotation manuelle : avis + label + note etoiles")
pdf.puce("Comparaison prediction ML vs label manuel (concordance)")
pdf.puce("Stockage dans table annotations pour re-entrainement futur")


# ══════════════════════════════════════════════════════════════════════
#  12. PERFORMANCES
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("12", "Resultats et Performances")

pdf.sous_titre("12.1  Metriques de classification")
pdf.corps(
    "Les metriques suivantes ont ete calculees sur un jeu de test isole (20% du dataset) "
    "n'ayant pas participe a l'entrainement, garantissant une evaluation objective."
)

perf = [
    ("Metrique",        "Regression Log.", "SVM Lineaire", "Random Forest", "BERT"),
    ("Accuracy",        "77.26%",          "81.77%",       "80.44%",        "54.33%"),
    ("Precision macro", "63.12%",          "65.89%",       "65.23%",        "39.12%"),
    ("Recall macro",    "62.04%",          "64.61%",       "64.01%",        "38.01%"),
    ("F1-Score macro",  "62.37%",          "65.22%",       "64.57%",        "38.51%"),
    ("Temps prediction","0.28 s",          "0.32 s",       "6.40 s",        "N/A"),
]
for i, row in enumerate(perf):
    pdf.tableau_ligne(row, [44, 36, 34, 36, 30], header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.sous_titre("12.2  Indicateurs techniques")
pdf.puce("Temps de reponse API moyen : < 1 seconde pour une analyse simple")
pdf.puce("Temps de traitement CSV : ~ 2-5 secondes pour 500 avis")
pdf.puce("Scraping : 50 avis extraits en moyenne en 8-15 secondes selon le site")
pdf.puce("Generation rapport PDF : < 2 secondes")
pdf.puce("Demarrage serveur FastAPI : < 3 secondes")

pdf.sous_titre("12.3  Indicateurs metier")
pdf.carte_info(
    "Indicateurs disponibles dans le dashboard",
    "• Score global de satisfaction (% avis positifs)\n"
    "• Repartition des 3 sentiments (absolue et pourcentage)\n"
    "• Evolution mensuelle (tendance haussiere / baissiere)\n"
    "• Top produits par satisfaction\n"
    "• Top regions par satisfaction\n"
    "• Nombre d'analyses enregistrees en base\n"
    "• Recommandations strategiques auto-generees selon niveau de satisfaction"
)


# ══════════════════════════════════════════════════════════════════════
#  13. CONFORMITE CAHIER DES CHARGES
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("13", "Conformite au Cahier des Charges")

conformite = [
    ("Exigence du sujet",                                    "Statut"),
    ("Module de collecte automatique des avis",              "OUI"),
    ("Pipeline NLP (nettoyage, tokenisation, stopwords)",    "OUI"),
    ("Classification sentiments (Positif / Negatif / Neutre)","OUI"),
    ("Methodes classiques TF-IDF + SVM / Regression Log.",   "OUI"),
    ("Methodes avancees BERT / Transformers",                "OUI"),
    ("Extraction de themes LDA ou BERTopic",                 "OUI — LDA"),
    ("Base de donnees centralisee",                          "OUI — SQLite"),
    ("Interface Web React",                                  "OUI"),
    ("Score global de satisfaction",                         "OUI"),
    ("Repartition des sentiments",                           "OUI"),
    ("Evolution temporelle",                                 "OUI"),
    ("Analyse par produit",                                  "OUI"),
    ("Analyse par region",                                   "OUI"),
    ("Generation automatique de rapports",                   "OUI"),
    ("Evaluation Accuracy, Precision, Recall, F1-Score",     "OUI"),
    ("Deploiement Docker",                                   "OUI"),
    ("Backend FastAPI (Python)",                             "OUI"),
    ("Collecte multi-plateformes (Google, Facebook, etc.)",  "OUI — presets + scraping generique"),
    ("Authentification utilisateurs",                        "OUI — JWT + bcrypt"),
]
for i, row in enumerate(conformite):
    pdf.tableau_ligne(row, [150, 40], header=(i==0), alt=(i%2==0 and i>0))

pdf.ln(4)
pdf.corps(
    "Bilan : 19/19 exigences couvertes — le projet respecte integralement le cahier des "
    "charges du Theme 1 avec des fonctionnalites supplementaires (authentification, "
    "scraping multi-pages, annotation, rapport PDF telechargeable)."
)


# ══════════════════════════════════════════════════════════════════════
#  14. PERSPECTIVES ET LIMITES
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("14", "Perspectives et Limites")

pdf.sous_titre("14.1  Limites identifiees")
limites = [
    "BERT sous-performe (F1=38.51%) en raison d'un dataset d'entrainement trop reduit (300 exemples). "
    "Un minimum de 10 000 exemples annotes serait necessaire pour exprimer le potentiel du modele.",

    "La collecte multi-plateformes est basee sur du scraping HTML generique. Les plateformes comme "
    "Facebook ou Instagram bloquent le scraping — des APIs officielles (Google My Business API, "
    "Facebook Graph API) seraient necessaires pour une collecte fiable.",

    "La base SQLite est adaptee au developpement mais necessite une migration vers PostgreSQL "
    "pour une utilisation en production avec un volume important de donnees.",

    "Le modele SVM est entraine sur un dataset principalement anglophone — ses performances "
    "pourraient etre ameliorees avec un dataset specifiquement francophone ivoirien.",
]
for l in limites:
    pdf.puce(l, ok=False)

pdf.sous_titre("14.2  Perspectives d'amelioration")
perspectives = [
    "Integration d'APIs officielles (Google My Business, Facebook Graph API) pour la collecte multi-plateformes.",
    "Fine-tuning de CamemBERT sur un large dataset francophone ivoirien pour ameliorer F1 > 80%.",
    "Ajout d'un module de detection de langue automatique (FR/EN/dialectes locaux).",
    "Implementation d'une API de re-entrainement automatique depuis les annotations manuelles.",
    "Deploiement cloud (Railway, Render, AWS) avec PostgreSQL pour la production.",
    "Ajout d'alertes automatiques (email/SMS) quand le score de satisfaction descend sous un seuil.",
    "Dashboard temps reel avec WebSockets pour les analyses en flux continu.",
    "Application mobile React Native pour la consultation du dashboard sur smartphone.",
    "Analyse de la temporalite (pics d'insatisfaction lies a des evenements specifiques).",
    "Segmentation clients par profil (NPS, CLV) croisee avec l'analyse de sentiment.",
]
for p in perspectives:
    pdf.puce(p)


# ══════════════════════════════════════════════════════════════════════
#  PAGE FINALE
# ══════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.set_fill_color(253, 246, 236)
pdf.rect(0, 0, 210, 297, "F")

pdf.set_y(60)
pdf.set_font("Helvetica", "B", 22)
pdf.set_text_color(*PDF.ORANGE)
pdf.cell(0, 12, "Conclusion", align="C", ln=True)

pdf.ln(8)
pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(*PDF.DARK)
pdf.set_x(25)
pdf.multi_cell(160, 7,
    "Le projet SentimentCI constitue une application complete et fonctionnelle d'analyse "
    "des avis clients, repondant integralement aux exigences du Theme 1 du cahier des charges. "
    "\n\n"
    "La plateforme integre un pipeline NLP complet, quatre modeles de machine learning "
    "evalues et compares, un tableau de bord interactif, un systeme de collecte multi-sources, "
    "une authentification securisee et la generation automatique de rapports strategiques. "
    "\n\n"
    "Le SVM Lineaire avec TF-IDF s'impose comme le meilleur modele classique avec 81.77% "
    "d'accuracy et un F1-Score de 65.22%, offrant le meilleur compromis entre performance "
    "et temps de prediction pour un usage en production. "
    "\n\n"
    "Ce projet demontre la faisabilite technique d'un systeme d'analyse de sentiment "
    "adapte au contexte ivoirien, avec un potentiel d'amelioration significatif via "
    "l'integration de donnees locales et le fine-tuning de modeles BERT multilingues."
)

pdf.set_y(200)
pdf.set_draw_color(*PDF.ORANGE)
pdf.set_line_width(0.5)
pdf.line(40, pdf.get_y(), 170, pdf.get_y())
pdf.ln(10)
pdf.set_font("Helvetica", "B", 10)
pdf.set_text_color(*PDF.GRIS)
pdf.cell(0, 6, f"SentimentCI — Master 2 NLP & ML — Cote d'Ivoire — {datetime.now().year}", align="C", ln=True)
pdf.set_font("Helvetica", "", 9)
pdf.cell(0, 5, "jeanmermozgouraud@gmail.com", align="C", ln=True)

# Sauvegarde
pdf.output(OUT)
print(f"PDF genere : {OUT}")
