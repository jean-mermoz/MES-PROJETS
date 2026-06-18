# -*- coding: utf-8 -*-
from fpdf import FPDF
from datetime import date

def clean(text):
    """Remplace les caracteres non-latin-1 par des equivalents ASCII."""
    text = text.replace("—", "-").replace("–", "-")
    text = text.replace("’", "'").replace("‘", "'")
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("…", "...").replace("²", "2")
    text = text.replace("→", "->").replace("×", "x")
    return text.encode("latin-1", errors="replace").decode("latin-1")

ORANGE = (232, 114, 10)
VERT   = (26, 102, 53)
GRIS_B = (110, 110, 110)
BLANC  = (255, 255, 255)
NOIR   = (30, 30, 30)
ROUGE  = (139, 26, 26)
BLEU   = (26, 74, 122)
VIOLET = (90, 50, 150)
BBLEU  = (20, 100, 160)

SECTIONS = [
    {
        "titre": "1. Module de Collecte - API / Scraping controle",
        "couleur": BLEU,
        "technologies": [
            (
                "FastAPI (Python)",
                "Framework backend principal. Expose les endpoints REST de collecte : /analyser, /analyser-csv, /scraper-url. Gere l'authentification JWT, le CORS et la documentation Swagger automatique."
            ),
            (
                "BeautifulSoup4",
                "Bibliotheque Python de parsing HTML/XML. Extrait le contenu textuel des pages web ciblees (sites e-commerce, forums ivoiriens) a partir du code source HTML."
            ),
            (
                "Requests",
                "Librairie HTTP Python qui effectue les requetes GET/POST vers les URLs cibles, avec gestion des en-tetes (User-Agent) et des timeouts pour eviter les blocages."
            ),
            (
                "Pandas",
                "Lecture et nettoyage des fichiers CSV uploades via /analyser-csv. Detection automatique du separateur (virgule/point-virgule) et de la colonne de texte."
            ),
        ],
    },
    {
        "titre": "2. Module de Pretraitement NLP",
        "couleur": VERT,
        "technologies": [
            (
                "Pipeline NLP personnalise (nlp/nettoyage.py)",
                "Module maison qui enchaine : suppression de la ponctuation, mise en minuscules, elimination des stopwords francais, racinisation (stemming) et normalisation des accents ivoiriens."
            ),
            (
                "NLTK + Regex (re)",
                "Tokenisation et suppression des stopwords. Les expressions regulieres nettoient les URLs, mentions (@user), hashtags et caracteres speciaux avant vectorisation."
            ),
            (
                "Scikit-learn - TfidfVectorizer",
                "Vectorisation TF-IDF (Term Frequency-Inverse Document Frequency) avec n-grammes (1,2) et max_features=10 000. Transforme le texte nettoye en matrice numerique pour le classifieur."
            ),
        ],
    },
    {
        "titre": "3. Module de Classification des Sentiments",
        "couleur": ORANGE,
        "technologies": [
            (
                "LinearSVC + CalibratedClassifierCV (Scikit-learn)",
                "Modele principal : SVM lineaire avec class_weight='balanced' pour corriger le desequilibre de classes (Neutre sous-represente). Encapsule dans CalibratedClassifierCV pour obtenir des probabilites calibrees. Meilleur classique : F1=65,22%, Accuracy=81,77%."
            ),
            (
                "Logistic Regression (Scikit-learn)",
                "Modele de reference lineaire. Rapide (0,28 s/inference), interpretable. F1=62,37%, Accuracy=77,26%. Utile comme baseline pour valider que le SVM apporte un gain reel."
            ),
            (
                "Random Forest (Scikit-learn)",
                "Ensemble de 200 arbres de decision. F1=64,57%, Accuracy=80,44%. Plus robuste aux outliers mais plus lent (6,4 s/inference) - moins adapte a un usage temps reel."
            ),
            (
                "DistilCamemBERT (Hugging Face Transformers)",
                "Modele Transformer pre-entraine sur le francais (camembert-base distille). Fine-tune sur 300 exemples. F1=38,51%, Accuracy=54,33% - limite par la taille du corpus de fine-tuning (< 100 exemples/classe). Demontre la superiorite du SVM sur corpus reduit."
            ),
            (
                "Regles post-modele (logique metier Python)",
                "Couche de post-traitement qui corrige les cas ambigus : emojis positifs/negatifs, detection de majuscules (colere), points d'exclamation multiples, score d'urgence pour tri des avis critiques."
            ),
        ],
    },
    {
        "titre": "4. Module d'Extraction de Themes",
        "couleur": ROUGE,
        "technologies": [
            (
                "LDA - Latent Dirichlet Allocation (Scikit-learn)",
                "Modele probabiliste non supervise. Extrait les themes latents des avis negatifs. Parametres : 5 themes, 8 mots-cles/theme, max_iter=15, methode online. Accessible via GET /themes-negatifs."
            ),
            (
                "CountVectorizer (Scikit-learn)",
                "Vectorisation bag-of-words en entree du LDA : max_features=5 000, min_df=2 (filtre les mots rares), ngram_range=(1,2) pour capturer les expressions bi-grammes."
            ),
            (
                "Categorisation metier personnalisee (nlp/themes.py)",
                "Associe chaque theme LDA a une categorie business par correspondance de mots-cles : Livraison, Prix, Qualite produit, Service client, Application/UX ou Autre. Aide le decideur a prioriser les actions correctives."
            ),
        ],
    },
    {
        "titre": "5. Base de Donnees Centralisee",
        "couleur": VIOLET,
        "technologies": [
            (
                "SQLite (developpement)",
                "Base de donnees embarquee, sans serveur. Fichier sentimentci.db stocke localement. Aucune configuration requise - ideal pour le developpement et les demonstrations."
            ),
            (
                "PostgreSQL (production)",
                "SGBD relationnel robuste supportant la concurrence multi-utilisateurs (SQLite bloque sur les ecritures simultanees). Active par la variable d'environnement DATABASE_URL."
            ),
            (
                "SQLAlchemy ORM",
                "Couche d'abstraction qui permet de basculer entre SQLite et PostgreSQL sans modifier le code metier. Gere sessions, transactions et relations entre tables."
            ),
            (
                "Tables principales",
                "Avis (texte, sentiment, score_confiance, source, produit, region, date) | Annotations (donnees d'entrainement annotees manuellement, utilisees pour le reentrainement) | Analyses (agregats mensuels pour l'evolution temporelle) | Users (comptes avec hash bcrypt + tokens JWT)."
            ),
        ],
    },
    {
        "titre": "6. Interface Web - Dashboard",
        "couleur": BBLEU,
        "technologies": [
            (
                "React 18 + Vite",
                "Framework frontend JavaScript (SPA). Vite assure la compilation rapide et le hot-module replacement. Routage cote client, composants reutilisables, hooks React (useState, useEffect, useCallback)."
            ),
            (
                "Recharts",
                "Bibliotheque de visualisation basee sur D3.js (equivalent Chart.js). Graphiques interactifs : camembert (repartition sentiments), barres (comparaison modeles), radar (metriques), courbes (evolution temporelle)."
            ),
            (
                "Axios",
                "Client HTTP qui communique avec le backend FastAPI. Intercepteurs configures pour injecter le token JWT (Authorization: Bearer) dans chaque requete et afficher un indicateur de chargement global."
            ),
            (
                "Lucide React",
                "Librairie d'icones SVG vectorielles : indicateurs d'alerte, boutons d'action, badges de sentiment, navigation."
            ),
            (
                "openpyxl + fpdf2",
                "openpyxl : export Excel (.xlsx) avec colonnes auto-dimensionnees. fpdf2 : generation de rapports PDF temoins (en-tete orange, metriques, alertes, statistiques globales)."
            ),
        ],
    },
    {
        "titre": "1.6 Technologies Proposees - Recapitulatif",
        "couleur": NOIR,
        "technologies": [
            (
                "Backend",
                "FastAPI (Python 3.14) - framework ASGI haute performance. Serveur : Uvicorn avec --reload en dev. Auth : JWT (python-jose) + hachage bcrypt. Documentation Swagger auto-generee sur /docs."
            ),
            (
                "Frontend",
                "React 18 + Vite - SPA responsive. Recharts pour la visualisation (equivalent Chart.js / D3.js). Axios pour les appels API. Lucide React pour les icones."
            ),
            (
                "Base de donnees",
                "SQLite (dev) / PostgreSQL (prod) via SQLAlchemy ORM. Bascule transparente par DATABASE_URL. Schema : 4 tables (Avis, Analyses, Annotations, Users)."
            ),
            (
                "NLP - Methodes classiques",
                "TF-IDF (TfidfVectorizer, ngrams 1-2, 10k features) + LinearSVC avec class_weight='balanced'. Meilleur modele : F1=65,22%, Accuracy=81,77%, temps=0,32s/avis."
            ),
            (
                "NLP - Methodes avancees",
                "DistilCamemBERT (Hugging Face Transformers) - fine-tuning sur corpus francais ivoirien. Limite a 300 exemples par contrainte GPU - a renforcer avec davantage de donnees annotees."
            ),
            (
                "Extraction de themes",
                "LDA (Latent Dirichlet Allocation, Scikit-learn) - 5 themes, categories metier automatiques. Integre dans le Dashboard via l'endpoint GET /themes-negatifs."
            ),
            (
                "Visualisation",
                "Recharts (React) - graphiques interactifs. fpdf2 - rapports PDF exportables. openpyxl - export Excel (.xlsx) jusqu'a 5 000 avis."
            ),
            (
                "Deploiement",
                "Uvicorn (ASGI). Compatible Docker + PostgreSQL via DATABASE_URL. Fichier .env.example fourni. Bascule SQLite -> PostgreSQL sans changement de code applicatif."
            ),
        ],
    },
]


class PDF(FPDF):
    def header(self):
        self.set_fill_color(*ORANGE)
        self.rect(0, 0, 210, 16, "F")
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*BLANC)
        self.set_xy(10, 4)
        self.cell(100, 8, "SentimentCI - Architecture & Technologies", align="L")
        self.set_xy(0, 4)
        self.cell(200, 8, "Master 2 NLP/ML - " + date.today().strftime("%d/%m/%Y"), align="R")
        self.ln(14)

    def footer(self):
        self.set_y(-12)
        self.set_fill_color(*ORANGE)
        self.rect(0, 285, 210, 12, "F")
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*BLANC)
        self.cell(0, 8, "SentimentCI - Page " + str(self.page_no()), align="C")

    def section_header(self, titre, couleur):
        self.set_fill_color(*couleur)
        self.set_text_color(*BLANC)
        self.set_font("Helvetica", "B", 11)
        self.set_x(10)
        self.cell(190, 9, "  " + clean(titre), fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def tech_row(self, nom, description, couleur):
        self.set_x(12)
        x, y = self.get_x(), self.get_y()
        self.set_fill_color(*couleur)
        self.ellipse(x, y + 2, 3, 3, "F")
        self.set_x(17)
        self.set_text_color(*couleur)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 6, clean(nom), new_x="LMARGIN", new_y="NEXT")
        self.set_x(17)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*NOIR)
        self.multi_cell(183, 5, clean(description))
        self.ln(2)


pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=18)
pdf.add_page()

pdf.set_font("Helvetica", "B", 18)
pdf.set_text_color(*ORANGE)
pdf.cell(0, 12, "Architecture & Technologies", new_x="LMARGIN", new_y="NEXT", align="C")
pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(*GRIS_B)
pdf.cell(0, 7, "Plateforme SentimentCI - Analyse des avis clients en Cote d'Ivoire", new_x="LMARGIN", new_y="NEXT", align="C")
pdf.ln(6)

pdf.set_fill_color(*ORANGE)
pdf.rect(10, pdf.get_y(), 190, 1.5, "F")
pdf.ln(8)

for section in SECTIONS:
    pdf.section_header(section["titre"], section["couleur"])
    for nom, desc in section["technologies"]:
        pdf.tech_row(nom, desc, section["couleur"])
    pdf.ln(4)

sortie = r"C:\Users\JUNIOR\Desktop\memoire\SentimentCI_Architecture_Technologies.pdf"
pdf.output(sortie)
print("PDF genere : " + sortie)
