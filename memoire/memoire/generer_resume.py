"""
Génère le résumé complet de SentimentCI en PDF.
Usage : python generer_resume.py
"""
from fpdf import FPDF
import os

OUT = os.path.join(os.path.dirname(__file__), "SentimentCI_Resume_Complet.pdf")

ORANGE  = (232, 114,  10)
GREEN   = ( 26, 102,  53)
DARK    = ( 20,  20,  30)
MUTED   = (110, 110, 120)
LIGHT   = (248, 247, 244)
WHITE   = (255, 255, 255)
PURPLE  = (124,  58, 237)
BORDER  = (220, 215, 200)


def safe(txt):
    """Remplace les caractères hors latin-1 par des équivalents ASCII."""
    replacements = {
        "—": "--", "–": "-", "•": "*",
        "’": "'",  "‘": "'", "“": '"', "”": '"',
        "·": ".",  "●": "*", "→": "->","✓": "OK",
        "×": "x",  "é": "e","è": "e", "ê": "e",
        "ë": "e",  "à": "a","â": "a", "ä": "a",
        "î": "i",  "ï": "i","ô": "o", "ù": "u",
        "û": "u",  "ü": "u","ç": "c", "ñ": "n",
        "É": "E",  "È": "E","À": "A", "Â": "A",
        "Î": "I",  "Ô": "O","Û": "U", "Ç": "C",
    }
    for k, v in replacements.items():
        txt = txt.replace(k, v)
    result = ""
    for ch in txt:
        try:
            ch.encode("latin-1")
            result += ch
        except UnicodeEncodeError:
            result += "?"
    return result


class PDF(FPDF):
    def header(self):
        self.set_fill_color(*ORANGE); self.rect(0, 0, 70,  3, "F")
        self.set_fill_color(*WHITE);  self.rect(70, 0, 70,  3, "F")
        self.set_fill_color(*GREEN);  self.rect(140, 0, 70, 3, "F")
        self.set_fill_color(*DARK)
        self.rect(0, 3, 210, 14, "F")
        self.set_y(5)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*ORANGE)
        self.cell(0, 8, "SentimentCI", align="L", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(0, 5)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*WHITE)
        self.cell(0, 8, "Application d'Analyse des Avis Clients -- Master 2", align="R")
        self.ln(10)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f"SentimentCI  *  Memoire Master 2  |  Page {self.page_no()}", align="C")

    def titre_section(self, txt, couleur=ORANGE):
        self.ln(4)
        self.set_fill_color(*couleur)
        self.rect(self.get_x(), self.get_y(), 4, 7, "F")
        self.set_x(self.get_x() + 6)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*DARK)
        self.cell(0, 7, safe(txt), new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def sous_titre(self, txt):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*ORANGE)
        self.cell(0, 6, safe(txt), new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def para(self, txt, couleur=DARK):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*couleur)
        self.multi_cell(0, 5, safe(txt))
        self.ln(1)

    def puce(self, txt, couleur=DARK):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*couleur)
        self.multi_cell(0, 5, safe(f"   *  {txt}"))

    def kpi_box(self, valeur, label, couleur=ORANGE):
        x, y = self.get_x(), self.get_y()
        w = 56
        self.set_fill_color(*couleur)
        self.set_draw_color(*BORDER)
        self.rect(x, y, w, 20, "FD")
        self.set_xy(x, y + 2)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*WHITE)
        self.cell(w, 8, safe(str(valeur)), align="C")
        self.set_xy(x, y + 11)
        self.set_font("Helvetica", "", 8)
        self.cell(w, 6, safe(label), align="C")
        self.set_xy(x + w + 4, y)

    def ligne_tableau(self, cols, widths, header=False, alt=False):
        fill_col = DARK if header else (LIGHT if alt else WHITE)
        self.set_fill_color(*fill_col)
        self.set_draw_color(*BORDER)
        h = 7
        for txt, w in zip(cols, widths):
            self.set_font("Helvetica", "B" if header else "", 8)
            self.set_text_color(*WHITE if header else DARK)
            self.cell(w, h, safe(str(txt)), border=1, fill=True)
        self.ln()


# ─────────────────────────────────────────────────────────────────────────────
pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.set_margins(15, 22, 15)
pdf.add_page()

# ══════════════════════════════════════════════════════════════════════════════
# PAGE DE GARDE
# ══════════════════════════════════════════════════════════════════════════════
pdf.set_fill_color(*DARK)
pdf.rect(0, 17, 210, 80, "F")

pdf.set_xy(15, 32)
pdf.set_font("Helvetica", "B", 28)
pdf.set_text_color(*ORANGE)
pdf.cell(0, 14, "SentimentCI", new_x="LMARGIN", new_y="NEXT")

pdf.set_x(15)
pdf.set_font("Helvetica", "B", 13)
pdf.set_text_color(*WHITE)
pdf.cell(0, 8, "Application d'Analyse des Avis Clients", new_x="LMARGIN", new_y="NEXT")

pdf.set_x(15)
pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(180, 180, 180)
pdf.cell(0, 7, "pour l'Optimisation Commerciale", new_x="LMARGIN", new_y="NEXT")

pdf.set_x(15)
pdf.ln(6)
pdf.set_font("Helvetica", "", 9)
pdf.set_text_color(*GREEN)
pdf.cell(0, 6, "Memoire de fin d'etudes  *  Master 2  *  NLP & Machine Learning", new_x="LMARGIN", new_y="NEXT")

pdf.set_y(102)
pdf.set_font("Helvetica", "B", 10)
pdf.set_text_color(*DARK)
pdf.cell(0, 7, "Resume complet du projet", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", "", 9)
pdf.set_text_color(*MUTED)
pdf.cell(0, 6, "Architecture  *  Fonctionnalites  *  Technologies  *  Resultats des modeles", new_x="LMARGIN", new_y="NEXT")

pdf.set_y(118)
pdf.set_fill_color(*ORANGE)
pdf.rect(15, pdf.get_y(), 60, 2, "F")
pdf.set_fill_color(*GREEN)
pdf.rect(80, pdf.get_y(), 60, 2, "F")
pdf.ln(10)

pdf.set_font("Helvetica", "B", 9)
pdf.set_text_color(*DARK)
pdf.cell(0, 6, "Couverture du cahier des charges", new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
pdf.kpi_box("~90%",   "Cahier des charges", ORANGE)
pdf.kpi_box("70+",    "Endpoints API REST",  GREEN)
pdf.kpi_box("11",     "Pages React",         PURPLE)
pdf.ln(22)
pdf.kpi_box("4",      "Modeles NLP/ML",             (30, 100, 180))
pdf.kpi_box("81.77%", "Accuracy SVM (meilleur)",     GREEN)
pdf.kpi_box("5",      "Categories LDA",              (180, 30, 100))
pdf.ln(24)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — CONTEXTE & PROBLEMATIQUE
# ══════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("1. Contexte & Problematique")
pdf.para(
    "Avec l'essor du commerce electronique et des plateformes numeriques, les entreprises "
    "recoivent quotidiennement un volume important d'avis clients via les sites web, applications "
    "mobiles, reseaux sociaux et plateformes d'evaluation (Google Reviews, Facebook, Jumia, "
    "Trustpilot, etc.)."
)
pdf.para(
    "Ces avis influencent fortement les decisions d'achat et constituent une source strategique "
    "d'information sur la qualite des produits et services. Leur volume rend cependant difficile "
    "une analyse manuelle efficace."
)

pdf.sous_titre("Problematique")
pdf.para(
    "Comment concevoir une application capable de collecter, analyser et interpreter "
    "automatiquement les avis clients afin de fournir des indicateurs decisionnels permettant "
    "d'optimiser la performance commerciale d'une entreprise ?"
)

pdf.sous_titre("Objectif general")
pdf.para(
    "Developper une application intelligente d'analyse des avis clients integrant un module "
    "d'analyse des sentiments afin de produire des indicateurs strategiques d'aide a la decision "
    "commerciale."
)

pdf.sous_titre("Objectifs specifiques")
for obj in [
    "Mettre en place un module de collecte automatique des avis (scraping + webhooks + CSV).",
    "Concevoir un pipeline NLP : nettoyage, normalisation, tokenisation, stopwords.",
    "Implementer un modele de classification des sentiments (Positif, Negatif, Neutre).",
    "Identifier les themes recurrents (qualite produit, prix, service client).",
    "Developper un tableau de bord decisionnel multi-vues.",
    "Generer automatiquement des rapports analytiques (PDF, Excel).",
]:
    pdf.puce(obj)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — TECHNOLOGIES
# ══════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("2. Technologies utilisees")

tech_data = [
    ("Couche",           "Technologie",                              "Role"),
    ("Frontend",         "React 18 + Vite",                         "Interface utilisateur SPA"),
    ("Visualisation",    "Recharts + Lucide-react",                  "Graphiques & icones"),
    ("Backend",          "FastAPI (Python)",                         "API REST, 70+ endpoints"),
    ("Base de donnees",  "PostgreSQL / SQLite + SQLAlchemy",         "Stockage multi-org, 14 tables"),
    ("NLP classique",    "scikit-learn : TF-IDF, LogReg, SVM, RF",  "Classification sentiments"),
    ("NLP avance",       "HuggingFace : distilcamembert-base",       "BERT zero-shot FR"),
    ("Themes",           "LDA (Latent Dirichlet Allocation)",         "Extraction themes recurrents"),
    ("Pretraitement",    "NLTK (SnowballStemmer, stopwords)",         "Nettoyage & normalisation"),
    ("Authentification", "JWT + API Keys (SHA-256)",                  "Securite & multi-tenant"),
    ("Export",           "fpdf2 (PDF) + openpyxl (Excel)",           "Rapports strategiques"),
    ("Scraping",         "Selenium + CSS selectors",                  "Collecte web automatisee"),
    ("Webhooks",         "FastAPI endpoints + token auth",            "Google, WhatsApp, Facebook"),
]
widths = [45, 70, 70]
for i, row in enumerate(tech_data):
    pdf.ligne_tableau(row, widths, header=(i == 0), alt=(i % 2 == 0 and i > 0))
pdf.ln(4)

pdf.titre_section("3. Architecture du systeme")
pdf.set_font("Courier", "", 8)
pdf.set_text_color(*DARK)
pdf.set_fill_color(*LIGHT)
pdf.rect(15, pdf.get_y(), 180, 48, "FD")
pdf.set_xy(18, pdf.get_y() + 3)

archi = [
    "+----------------------------------------------------------+",
    "|        Frontend React  (port 5173)                       |",
    "|  19 pages * Recharts * Auth JWT * Mobile responsive      |",
    "+------------------------+----------------------------------+",
    "                         |  HTTP REST / JSON",
    "+------------------------v----------------------------------+",
    "|        Backend FastAPI  (port 8004)                      |",
    "|  ~70 endpoints * JWT * API Keys * Quotas * Webhooks      |",
    "+-----+----------------+-------------------+---------------+",
    "      |                |                   |",
    "  SQLite /          NLP/ML             Webhooks",
    "  PostgreSQL        pipeline            Google / WhatsApp /",
    "  (14 tables)       LogReg * SVM * RF   Facebook / Custom",
    "                    BERT * LDA",
]
for line in archi:
    pdf.set_x(18)
    pdf.cell(0, 3.3, line, new_x="LMARGIN", new_y="NEXT")
pdf.ln(4)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — MODULES FONCTIONNELS
# ══════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("4. Modules fonctionnels")

pdf.sous_titre("Module 1 -- Collecte des avis")
for item in [
    "Analyse manuelle : saisie libre d'un avis unique avec resultat instantane.",
    "Analyse en lot : collage de plusieurs avis texte simultanement.",
    "Analyse CSV : import fichier avec colonnes texte, produit, region.",
    "Scraping URL : extraction automatisee depuis Amazon, Google Reviews, Jumia, Trustpilot, Facebook via Selenium.",
    "Webhooks : reception en temps reel depuis Google My Business, WhatsApp Business, Facebook/Instagram ou source custom.",
]:
    pdf.puce(item)
pdf.ln(2)

pdf.sous_titre("Module 2 -- Pretraitement NLP")
pdf.para("Pipeline applique sur chaque texte avant classification :")
for step in [
    "Mise en minuscules.",
    "Suppression URLs, emails, chiffres, ponctuation (conservation des accents FR).",
    "Suppression des stopwords FR+EN (NLTK) avec preservation des negations (pas, jamais, peu...).",
    "Stemmatisation bilingue FR/EN via SnowballStemmer.",
    "Filtrage des tokens de moins de 3 caracteres.",
]:
    pdf.puce(step)
pdf.ln(2)

pdf.sous_titre("Module 3 -- Classification des sentiments")
pdf.para(
    "Trois modeles entraines sur un dataset Google Play (avis en francais), "
    "vectorises par TF-IDF (10 000 features, n-grammes 1-2) :"
)

modeles = [
    ("Modele",                   "Accuracy",  "F1-score", "Temps"),
    ("Regression Logistique",    "77.26%",    "62.37%",   "0.28 s"),
    ("SVM Lineaire (meilleur)",  "81.77%",    "65.22%",   "0.32 s"),
    ("Random Forest",            "80.44%",    "64.57%",   "6.40 s"),
    ("DistilCamemBERT (BERT)",   "54.33%",    "38.51%",   "--"),
]
w2 = [72, 32, 32, 32]
for i, row in enumerate(modeles):
    pdf.ligne_tableau(row, w2, header=(i == 0), alt=(i % 2 == 0 and i > 0))
pdf.ln(2)
pdf.para(
    "Un systeme de 107 regles linguistiques post-modele corrige les predictions "
    "sur des patterns forts (mots tres negatifs, tres positifs, tournures de relativisation)."
)

pdf.add_page()
pdf.titre_section("4. Modules fonctionnels (suite)")

pdf.sous_titre("Module 4 -- Extraction de themes (LDA)")
pdf.para(
    "Identification automatique des themes recurrents dans les avis negatifs "
    "par Latent Dirichlet Allocation (scikit-learn, CountVectorizer 5 000 features) :"
)
themes_data = [
    ("Categorie",          "Mots-cles representatifs"),
    ("Livraison",          "delai, retard, colis, expedition, transport, reception"),
    ("Prix",               "cher, cout, tarif, remise, promotion, offre, economique"),
    ("Qualite produit",    "defaut, matiere, resistant, solide, fragile, casse"),
    ("Service client",     "support, remboursement, conseil, assistance, reponse"),
    ("Application / UX",  "bug, erreur, lent, crash, interface, mise a jour"),
]
w3 = [55, 125]
for i, row in enumerate(themes_data):
    pdf.ligne_tableau(row, w3, header=(i == 0), alt=(i % 2 == 0 and i > 0))
pdf.ln(4)

pdf.sous_titre("Module 5 -- Tableau de bord decisionnel (11 pages React)")
pages_data = [
    ("Page",                   "Contenu principal"),
    ("Dashboard",              "Score satisfaction, repartition Pos/Neg/Neutre, avis urgents"),
    ("Evolution temporelle",   "Courbes jour/semaine/mois, comparaison avant/apres"),
    ("Produit & Region",       "Satisfaction par produit, par region, tableau croise P x R"),
    ("Themes & Tendances",     "Visualisation LDA, mots-cles par theme, theme dominant"),
    ("Analytics avancees",     "Score reputation, NPS, positionnement concurrentiel"),
    ("Recommandations IA",     "6 regles metier contextuelles avec priorite et impact estime"),
    ("Comparaison modeles",    "Radar F1/Accuracy, validation croisee, temps d'inference"),
    ("Rapport strategique",    "KPIs financiers (CLV, CA, risque), export PDF"),
    ("Integrations",           "Gestion webhooks Google / WhatsApp / Facebook / Custom"),
    ("Cles API",               "Generation et gestion des cles API sci_xxx"),
    ("Mon compte",             "Profil, securite, organisation, membres, alertes email"),
]
w4 = [58, 122]
for i, row in enumerate(pages_data):
    pdf.ligne_tableau(row, w4, header=(i == 0), alt=(i % 2 == 0 and i > 0))
pdf.ln(4)

pdf.sous_titre("Module 6 -- Generation de rapports")
for item in [
    "PDF strategique (fpdf2) : 10+ pages avec KPIs, matrice de confusion, top keywords.",
    "Excel (openpyxl) : export complet des avis avec toutes les colonnes.",
    "CSV : export direct depuis l'interface dashboard.",
]:
    pdf.puce(item)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — SAAS & BASE DE DONNEES
# ══════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("5. Fonctionnalites SaaS & Base de donnees")

pdf.sous_titre("Architecture multi-organisation")
for item in [
    "Isolation complete des donnees par org_id sur toutes les tables.",
    "Roles : owner / admin / membre avec permissions enforced cote API.",
    "Invitation par code unique (invite_code) par organisation.",
    "Onboarding wizard 5 etapes a la premiere connexion.",
]:
    pdf.puce(item)
pdf.ln(2)

pdf.sous_titre("Plans & Quotas")
plans = [
    ("Plan",        "Avis/mois",  "Fonctionnalites incluses"),
    ("Gratuit",     "500",        "Analyse, Dashboard, Export CSV"),
    ("Pro",         "5 000",      "+ Webhooks, Alertes email, API Keys"),
    ("Entreprise",  "Illimite",   "+ Support dedie, SLA, multi-admin"),
]
w5 = [38, 32, 110]
for i, row in enumerate(plans):
    pdf.ligne_tableau(row, w5, header=(i == 0), alt=(i % 2 == 0 and i > 0))
pdf.ln(2)
pdf.para("Blocage automatique (erreur HTTP 429) si le quota mensuel est depasse.")

pdf.sous_titre("Systeme d'alertes automatiques")
for item in [
    "CRITIQUE (satisfaction < 50%) : action requise sous 24h, email automatique.",
    "AVERTISSEMENT (50-70%) : plan d'amelioration 30 jours.",
    "NORMAL (> 70%) : maintien des standards, notifications de confirmation.",
    "Configuration SMTP personnalisee par organisation (destinataire, seuil configurable).",
]:
    pdf.puce(item)
pdf.ln(2)

pdf.sous_titre("Base de donnees -- 14 tables")
tables_data = [
    ("Table",           "Contenu"),
    ("organisations",   "Plans, quotas, SMTP, code d'invitation"),
    ("users",           "Authentification, org_id, onboarding_done"),
    ("membres_org",     "Roles (owner/admin/membre), invitations"),
    ("avis",            "Texte, sentiment, confiance, source, produit, region, date"),
    ("analyses",        "Statistiques aggregees par org/date/source"),
    ("annotations",     "Donnees manuellement labellisees"),
    ("notifications",   "Alertes (type, titre, lu/non-lu, date)"),
    ("api_keys",        "Cles hachees SHA-256, prefix, usage tracking"),
    ("integrations",    "Webhooks (platform, token, nb_recus, derniere synchro)"),
]
w6 = [45, 135]
for i, row in enumerate(tables_data):
    pdf.ligne_tableau(row, w6, header=(i == 0), alt=(i % 2 == 0 and i > 0))

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — CONFORMITE & CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("6. Conformite au cahier des charges")

conformite = [
    ("Exigence du cahier des charges",                  "Status",       "Detail"),
    ("Module de collecte (API / Scraping)",              "Couvert",      "Scraping Selenium + Webhooks push"),
    ("Pipeline de pretraitement NLP",                   "Couvert",      "NLTK, stemmatisation, negations"),
    ("Classification sentiments (Pos/Neg/Neutre)",      "Couvert",      "LogReg, SVM, RF + 107 regles"),
    ("Modeles avances (BERT / Transformers)",           "Couvert",      "DistilCamemBERT zero-shot"),
    ("Extraction themes (LDA)",                         "Couvert",      "5 categories metier"),
    ("Score global de satisfaction",                    "Couvert",      "Dashboard KPI principal"),
    ("Repartition des sentiments",                      "Couvert",      "Pie chart + compteurs"),
    ("Evolution temporelle",                            "Couvert",      "Courbes jour/semaine/mois"),
    ("Analyse par produit et region",                   "Couvert",      "Tableaux + graphiques + croise P x R"),
    ("Rapports automatiques",                           "Couvert",      "PDF strategique + Excel"),
    ("Interface web (dashboard)",                       "Couvert",      "11 pages React, mobile responsive"),
    ("Base de donnees centralisee",                     "Couvert",      "PostgreSQL/SQLite, 14 tables"),
    ("Accuracy modele",                                 "81.77%",       "SVM Lineaire (meilleur modele)"),
    ("F1-score classe negative",                        "65.22%",       "SVM Lineaire"),
    ("Temps de traitement moyen",                       "0.28-0.32s",   "Par avis (LogReg & SVM)"),
]
w7 = [73, 28, 79]
for i, row in enumerate(conformite):
    pdf.ligne_tableau(row, w7, header=(i == 0), alt=(i % 2 == 0 and i > 0))
pdf.ln(6)

pdf.titre_section("7. Conclusion", couleur=GREEN)
pdf.para(
    "SentimentCI est une plateforme complete et operationnelle couvrant environ 90% "
    "du cahier des charges du Theme 1. Elle integre l'integralite de la chaine de valeur "
    "NLP/ML : de la collecte des avis jusqu'a la generation de recommandations strategiques "
    "et de rapports PDF."
)
pdf.para(
    "Le pipeline NLP (pretraitement, vectorisation TF-IDF, 3 modeles ML compares, "
    "regles linguistiques post-modele) produit un SVM Lineaire atteignant 81.77% d'accuracy "
    "et 65.22% de F1-score -- performances solides sur un dataset multilingue FR/EN."
)
pdf.para(
    "L'architecture SaaS multi-organisation (JWT, quotas, webhooks, cles API) et le "
    "tableau de bord interactif en 11 pages React demontrent la viabilite d'un deploiement "
    "commercial reel. Les rapports PDF/Excel generes automatiquement repondent directement "
    "au besoin d'aide a la decision pour la direction commerciale."
)

pdf.ln(4)
pdf.set_fill_color(*ORANGE)
pdf.rect(15, pdf.get_y(), 90, 2, "F")
pdf.set_fill_color(*GREEN)
pdf.rect(110, pdf.get_y(), 85, 2, "F")
pdf.ln(6)
pdf.set_font("Helvetica", "I", 9)
pdf.set_text_color(*MUTED)
pdf.cell(0, 6, "SentimentCI  *  Application NLP/ML  *  Memoire Master 2  *  2025", align="C")

pdf.output(OUT)
print(f"PDF genere : {OUT}")
