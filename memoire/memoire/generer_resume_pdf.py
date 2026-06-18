"""
Genere un PDF de resume du projet SentimentCI.
"""
from fpdf import FPDF, XPos, YPos
from datetime import datetime

class PDF(FPDF):
    def header(self):
        self.set_fill_color(247, 127, 0)
        self.rect(0, 0, 210, 16, "F")
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 3)
        self.cell(0, 10, "SentimentCI - Resume complet du projet",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(40, 40, 40)
        self.ln(6)

    def footer(self):
        self.set_y(-13)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"SentimentCI  Master 2 NLP & ML  Page {self.page_no()}", align="C")

    def titre_section(self, texte):
        self.ln(3)
        self.set_fill_color(247, 127, 0)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 8, f"  {texte}",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        self.set_text_color(40, 40, 40)
        self.ln(2)

    def sous_titre(self, texte):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(180, 80, 0)
        self.cell(0, 7, texte, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(40, 40, 40)

    def texte(self, contenu, indent=4):
        self.set_font("Helvetica", "", 9.5)
        self.set_x(self.get_x() + indent)
        self.multi_cell(0, 6, contenu)
        self.set_x(10)

    def puce(self, contenu):
        self.set_font("Helvetica", "", 9.5)
        self.set_x(14)
        self.multi_cell(0, 6, f"- {contenu}")
        self.set_x(10)

    def tableau(self, headers, rows, col_widths):
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(245, 220, 180)
        for h, w in zip(headers, col_widths):
            self.cell(w, 7, h, border=1, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 9)
        for i, row in enumerate(rows):
            if i % 2 == 0:
                self.set_fill_color(255, 248, 240)
            else:
                self.set_fill_color(255, 255, 255)
            for val, w in zip(row, col_widths):
                self.cell(w, 6, str(val), border=1, fill=True)
            self.ln()
        self.ln(2)


pdf = PDF()
pdf.set_margins(10, 20, 10)
pdf.set_auto_page_break(auto=True, margin=18)
pdf.add_page()

# ── Intro ──────────────────────────────────────────────────────────────────────
pdf.set_font("Helvetica", "B", 12)
pdf.cell(0, 8, "Qu'est-ce que SentimentCI ?", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("Helvetica", "", 9.5)
pdf.multi_cell(0, 6,
    "SentimentCI est une plateforme web complete d'analyse de sentiment developpee dans le cadre d'un "
    "memoire de fin d'etudes Master 2 en NLP & Machine Learning. Elle permet d'analyser automatiquement "
    "les avis clients en les classant en Positif, Negatif ou Neutre, avec une interface moderne et "
    "des outils d'aide a la decision pour les entreprises en Cote d'Ivoire."
)
pdf.ln(3)
pdf.set_font("Helvetica", "", 9.5)
pdf.multi_cell(0, 6,
    "Le projet est compose de deux grandes parties :\n"
    "  1. Un backend Python (FastAPI) qui contient les modeles ML, la base de donnees et l'API REST.\n"
    "  2. Un frontend React (Vite) qui offre l'interface utilisateur moderne accessible depuis un navigateur."
)

# ── Section 1 : Ce qu'on a construit ──────────────────────────────────────────
pdf.titre_section("1. Ce que nous avons construit")

pdf.sous_titre("Backend - API FastAPI (Python)")
pdf.texte("Le backend est le moteur de l'application. Il tourne sur http://localhost:8004 et expose des routes HTTP utilisees par le frontend.")
pdf.ln(1)

routes = [
    ("POST /auth/register",      "Creer un compte utilisateur"),
    ("POST /auth/login",         "Se connecter et obtenir un token JWT"),
    ("POST /analyser",           "Analyser un seul avis texte"),
    ("POST /analyser-lot",       "Analyser une liste d'avis en une fois"),
    ("POST /analyser-csv",       "Uploader un fichier CSV et analyser tous les avis"),
    ("POST /scraper-url",        "Scraper une page web et analyser les avis trouves"),
    ("GET /statistiques",        "Voir les stats globales (total, positifs, negatifs...)"),
    ("GET /comparaison-modeles", "Voir les performances de chaque modele ML"),
    ("GET /evolution",           "Voir l'evolution mensuelle des sentiments"),
    ("GET /rapport/pdf",         "Telecharger un rapport PDF automatique"),
    ("POST /annoter",            "Annoter manuellement un avis avec un label"),
]
pdf.tableau(
    ["Route API", "Description"],
    routes,
    [70, 115]
)

pdf.sous_titre("Frontend - Interface React (Vite)")
pdf.texte("Le frontend tourne sur http://localhost:5173. Il contient 11 pages accessibles via un menu lateral.")
pdf.ln(1)

pages = [
    ("Dashboard",            "Vue d'ensemble : KPIs, satisfaction, repartition des sentiments"),
    ("Analyse manuelle",     "Taper un avis et voir le resultat instantanement"),
    ("Analyse en lot",       "Coller plusieurs avis et les analyser tous"),
    ("Analyse CSV",          "Uploader un fichier CSV, obtenir les resultats + breakdown"),
    ("Analyse par scraping", "Entrer une URL, l'app recupere et analyse les avis"),
    ("Produit / Region",     "Stats filtrees par produit et par region geographique"),
    ("Comparaison modeles",  "Tableau des 4 modeles ML avec leurs metriques"),
    ("Evolution temporelle", "Graphique de l'evolution des sentiments dans le temps"),
    ("Rapport",              "Generer et telecharger le rapport PDF strategique"),
    ("Connexion / Inscription", "Authentification securisee (JWT)"),
]
pdf.tableau(
    ["Page", "Ce qu'elle fait"],
    pages,
    [52, 133]
)

# ── Section 2 : Les modeles ML ─────────────────────────────────────────────────
pdf.titre_section("2. Les modeles de Machine Learning")

pdf.texte(
    "Quatre modeles ont ete entraines et compares sur un dataset d'avis en francais "
    "(contexte ivoirien). Le meilleur modele est automatiquement selectionne pour les predictions en production."
)
pdf.ln(1)

pdf.tableau(
    ["Modele", "Accuracy", "F1-Score", "Temps", "Note"],
    [
        ("Regression Logistique", "77.3%", "62.4%", "0.28s", "Simple et rapide"),
        ("SVM Lineaire",          "81.8%", "65.2%", "0.32s", "Meilleur classique"),
        ("Random Forest",         "80.4%", "64.6%", "6.40s", "Lent mais robuste"),
        ("BERT DistilCamemBERT",  "54.3%", "38.5%", "  -",   "300 exemples seulement"),
    ],
    [52, 25, 25, 22, 61]
)

pdf.texte(
    "Le SVM Lineaire est le modele retenu en production car il offre le meilleur equilibre "
    "precision / vitesse. BERT montre des resultats plus faibles ici car il n'a ete entraine "
    "que sur 300 exemples - il necessite un dataset beaucoup plus grand pour performer."
)

# ── Section 3 : La base de donnees ────────────────────────────────────────────
pdf.titre_section("3. La base de donnees")

pdf.texte(
    "L'application utilise SQLite (fichier local) par defaut, compatible PostgreSQL en production. "
    "Quatre tables principales sont utilisees :"
)
pdf.ln(1)
pdf.puce("Avis : stocke chaque texte analyse avec son sentiment, sa source, la date, le produit et la region.")
pdf.puce("Analyses : enregistre chaque session d'analyse (nombre de positifs / negatifs / neutres).")
pdf.puce("Annotations : stocke les labels manuels saisis par les utilisateurs pour valider ou corriger le modele.")
pdf.puce("Users : gere les comptes utilisateurs avec mots de passe hasches (bcrypt) et tokens JWT.")

# ── Section 4 : Architecture technique ────────────────────────────────────────
pdf.titre_section("4. Architecture technique simplifiee")

pdf.texte("Voici comment les differentes parties de l'application communiquent :")
pdf.ln(2)

pdf.set_font("Courier", "", 9)
schema = [
    "  +---------------------+        +--------------------------+",
    "  |   Navigateur web    |<------>|  Frontend React (5173)   |",
    "  +---------------------+        +------------+-------------+",
    "                                              |  appels HTTP",
    "                                 +------------v-------------+",
    "                                 |  Backend FastAPI (8004)  |",
    "                                 |  - Routes API REST       |",
    "                                 |  - Modeles ML (SVM...)   |",
    "                                 |  - Scraping web          |",
    "                                 +------------+-------------+",
    "                                              |",
    "                                 +------------v-------------+",
    "                                 |  Base de donnees SQLite  |",
    "                                 |  (avis, analyses, users) |",
    "                                 +--------------------------+",
]
for line in schema:
    pdf.set_x(10)
    pdf.cell(0, 5, line, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(3)

# ── Section 5 : Ce qu'on peut faire avec ──────────────────────────────────────
pdf.titre_section("5. Ce qu'on peut faire avec l'application")

cas = [
    ("Analyser un avis client",
     "Taper n'importe quel texte en francais et obtenir instantanement Positif / Negatif / Neutre avec un score de confiance."),
    ("Traiter des fichiers CSV",
     "Uploader un CSV avec une colonne de textes : tous les avis sont analyses, avec un tableau recapitulatif et breakdown par produit/region."),
    ("Scraper un site web",
     "Entrer une URL (page d'avis, forum, site e-commerce) : l'app extrait automatiquement les textes et les analyse."),
    ("Suivre les tendances",
     "La page Evolution temporelle montre comment le sentiment evolue mois par mois."),
    ("Comparer les modeles",
     "Un tableau interactif compare les 4 modeles ML sur accuracy, F1, precision, rappel."),
    ("Telecharger un rapport",
     "Un clic genere un PDF professionnel avec les KPIs, recommandations strategiques et performance des modeles."),
    ("Annoter des donnees",
     "Les utilisateurs peuvent corriger le modele en annotant manuellement des avis, ce qui enrichit le dataset."),
]

for titre, desc in cas:
    pdf.sous_titre(f"-> {titre}")
    pdf.texte(desc)
    pdf.ln(1)

# ── Section 6 : Stack technique ───────────────────────────────────────────────
pdf.titre_section("6. Technologies utilisees")

pdf.tableau(
    ["Categorie", "Technologie", "Role"],
    [
        ("Frontend",     "React + Vite",               "Interface utilisateur"),
        ("Frontend",     "Axios",                      "Appels HTTP vers l'API"),
        ("Backend",      "FastAPI (Python)",            "API REST et logique metier"),
        ("Backend",      "Uvicorn",                    "Serveur web ASGI"),
        ("ML",           "scikit-learn",               "Modeles SVM, RF, Regression"),
        ("ML",           "Transformers (HuggingFace)", "Modele BERT"),
        ("NLP",          "NLTK / spaCy",               "Nettoyage et pretraitement"),
        ("Base donnees", "SQLite / SQLAlchemy",        "Stockage des avis et stats"),
        ("Securite",     "JWT + bcrypt",               "Authentification utilisateurs"),
        ("PDF",          "fpdf2",                      "Generation de rapports"),
        ("Scraping",     "BeautifulSoup + requests",   "Extraction d'avis web"),
    ],
    [35, 55, 95]
)

# ── Conclusion ─────────────────────────────────────────────────────────────────
pdf.titre_section("Conclusion")
pdf.texte(
    "SentimentCI est une application complete de bout en bout : de l'entrainement des modeles ML "
    "jusqu'a l'interface utilisateur moderne, en passant par une API robuste, un systeme d'authentification, "
    "un scraper web, et des outils de reporting. "
    "Elle repond a un besoin concret : permettre aux entreprises et organisations ivoiriennes "
    "de comprendre automatiquement ce que leurs clients pensent de leurs produits et services."
)
pdf.ln(3)
pdf.set_font("Helvetica", "I", 8.5)
pdf.set_text_color(150, 100, 40)
pdf.cell(0, 6,
    f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')} - Memoire Master 2 NLP & ML, Cote d'Ivoire 2025",
    align="C"
)

# ── Sauvegarde ─────────────────────────────────────────────────────────────────
output_path = r"C:\Users\JUNIOR\Desktop\memoire\Resume_SentimentCI.pdf"
pdf.output(output_path)
print(f"PDF genere : {output_path}")
