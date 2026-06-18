from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable, PageBreak, Flowable)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER

ORANGE = colors.HexColor("#E8720A")
VERT   = colors.HexColor("#009A44")
DARK   = colors.HexColor("#1A1A2E")
BLEU   = colors.HexColor("#1A4A7A")
ROUGE  = colors.HexColor("#8B1A1A")
VIOLA  = colors.HexColor("#7C3AED")
MARRON = colors.HexColor("#B45309")
GRIS1  = colors.HexColor("#F5F5F5")
GRIS2  = colors.HexColor("#EBEBEB")
BLANC  = colors.white

def P(txt, **kw):
    kw.setdefault("fontName", "Helvetica")
    kw.setdefault("fontSize", 9)
    kw.setdefault("textColor", DARK)
    kw.setdefault("leading", 13)
    return Paragraph(txt, ParagraphStyle("_", **kw))

def titre_section(txt):
    return [
        Paragraph(txt, ParagraphStyle("s", fontName="Helvetica-Bold", fontSize=13,
            textColor=ORANGE, spaceBefore=12, spaceAfter=4)),
        HRFlowable(width="100%", thickness=1.5, color=ORANGE),
        Spacer(1, 0.25*cm),
    ]

W = A4[0] - 3*cm   # ~510 pt

# ══════════════════════════════════════════════════════════════
# DIAGRAMME ER — Flowable dessiné sur canvas
# ══════════════════════════════════════════════════════════════
class ERDiagram(Flowable):
    """Dessine le schéma entité-relation avec flèches de relation."""
    DW = 510
    DH = 360

    def __init__(self):
        Flowable.__init__(self)
        self.width  = self.DW
        self.height = self.DH

    # ── Boîte entité ─────────────────────────────────────────────
    def _box(self, c, x, y, w, h, title, col, fields):
        HDR = 16
        # fond header
        c.setFillColor(col)
        c.rect(x, y + h - HDR, w, HDR, fill=1, stroke=0)
        # fond body
        c.setFillColor(colors.HexColor("#F8F8F8"))
        c.rect(x, y, w, h - HDR, fill=1, stroke=0)
        # bordure
        c.setStrokeColor(col)
        c.setLineWidth(1.1)
        c.rect(x, y, w, h, fill=0, stroke=1)
        # titre header
        c.setFillColor(BLANC)
        c.setFont("Helvetica-Bold", 6.5)
        c.drawCentredString(x + w / 2, y + h - HDR + 4, title)
        # champs
        c.setFillColor(DARK)
        c.setFont("Helvetica", 6)
        fy = y + h - HDR - 9
        for line in fields:
            if fy < y + 2:
                break
            c.drawString(x + 4, fy, line)
            fy -= 9

    # ── Tête de flèche vers le haut ──────────────────────────────
    def _arrow_up(self, c, x, y):
        s = 4
        c.setStrokeColor(colors.HexColor("#888888"))
        c.setLineWidth(0.8)
        c.line(x, y, x - s/2, y - s)
        c.line(x, y, x + s/2, y - s)

    # ── Tête de flèche vers la droite ────────────────────────────
    def _arrow_right(self, c, x, y):
        s = 4
        c.setStrokeColor(colors.HexColor("#888888"))
        c.setLineWidth(0.8)
        c.line(x, y, x - s, y + s/2)
        c.line(x, y, x - s, y - s/2)

    def draw(self):
        c = self.canv
        LC = colors.HexColor("#AAAAAA")   # couleur des lignes de relation

        # ── Positions des boîtes (x, y=bas, w, h) ───────────────
        # Rangée 1 : ORGANISATION (centrée en haut)
        OX, OY, OW, OH = 155, 268, 200, 82   # cx=255, bot=268, top=350
        # Rangée 2
        UX, UY, UW, UH =   5, 152, 118, 78   # USER    cx=64,  top=230
        MX, MY, MW, MH = 138, 152, 132, 70   # MEMBRES cx=204, top=222
        AX, AY, AW, AH = 285, 152, 118, 82   # AVIS    cx=344, top=234
        # Rangée 3
        NX, NY, NW, NH =   5,  25, 115, 78   # ANALYSE  cx=62,  top=103
        FX, FY, FW, FH = 135,  25, 115, 72   # NOTIF    cx=192, top=97
        KX, KY, KW, KH = 265,  25, 108, 68   # API_KEY  cx=319, top=93
        IX, IY, IW, IH = 388,  25, 118, 72   # INTEG    cx=447, top=97

        # Y des bus (lignes horizontales entre rangées)
        BUS1    = 244   # entre ORG-bot(268) et row2-tops(222-234)
        BUS2    = 116   # entre row2-bots(152) et row3-tops(93-103)
        TRUNK_X = 1     # tronc vertical gauche (hors des boîtes)

        # Centres X de chaque entité
        org_cx = OX + OW // 2   # 255
        usr_cx = UX + UW // 2   # 64
        mem_cx = MX + MW // 2   # 204
        avi_cx = AX + AW // 2   # 344
        ana_cx = NX + NW // 2   # 62
        nof_cx = FX + FW // 2   # 192
        apk_cx = KX + KW // 2   # 319
        int_cx = IX + IW // 2   # 447

        # ── Tracé des lignes (AVANT les boîtes) ──────────────────
        c.setStrokeColor(LC)
        c.setLineWidth(0.85)

        # Tronc ORG → BUS1
        c.line(org_cx, OY, org_cx, BUS1)

        # BUS1 horizontal (tronc gauche → AVIS)
        c.line(TRUNK_X, BUS1, avi_cx, BUS1)

        # BUS1 → chaque entité rangée 2
        for cx, ty in [(usr_cx, UY+UH), (mem_cx, MY+MH), (avi_cx, AY+AH)]:
            c.line(cx, BUS1, cx, ty)
            self._arrow_up(c, cx, ty)

        # Tronc gauche BUS1 → BUS2
        c.line(TRUNK_X, BUS1, TRUNK_X, BUS2)

        # BUS2 horizontal (tronc gauche → INTEG)
        c.line(TRUNK_X, BUS2, int_cx, BUS2)

        # BUS2 → chaque entité rangée 3
        for cx, ty in [(ana_cx, NY+NH), (nof_cx, FY+FH), (apk_cx, KY+KH), (int_cx, IY+IH)]:
            c.line(cx, BUS2, cx, ty)
            self._arrow_up(c, cx, ty)

        # USER ↔ MEMBRES_ORG : lien latéral en pointillés (N:N)
        lat_y  = UY + UH // 2   # mi-hauteur rangée 2  ≈ 191
        c.setDash(3, 2)
        c.line(UX + UW, lat_y, MX, lat_y)
        self._arrow_right(c, MX, lat_y)
        c.setDash()

        # ANALYSE (rangée 3) ← AVIS (rangée 2) : FK analyse_id
        # Chemin : bord gauche d'AVIS → descend → va à gauche → ANALYSE droit
        mid_y_link = (AY + BUS2) // 2 + 5   # ~135, dans le gap rows 2-3
        c.setDash(4, 2)
        c.setStrokeColor(colors.HexColor("#009A44"))
        c.line(AX, AY + AH//2, AX - 8, AY + AH//2)   # sortir gauche d'AVIS
        c.line(AX - 8, AY + AH//2, AX - 8, mid_y_link)  # descendre
        c.line(AX - 8, mid_y_link, NX + NW, mid_y_link)  # aller à gauche
        self._arrow_right(c, NX + NW, mid_y_link)       # flèche vers ANALYSE
        c.setDash()
        c.setStrokeColor(LC)

        # ── Étiquettes de cardinalité ─────────────────────────────
        c.setFont("Helvetica-Bold", 5.5)

        # "1" côté ORG sur le tronc
        c.setFillColor(DARK)
        c.drawCentredString(org_cx + 6, (OY + BUS1) // 2, "1")

        # "N" à l'arrivée sur chaque entité rangée 2
        for cx, ty, col in [(usr_cx, UY+UH, BLEU), (mem_cx, MY+MH, VIOLA), (avi_cx, AY+AH, VERT)]:
            c.setFillColor(col)
            c.drawString(cx + 3, ty - 8, "N")

        # "1" côté BUS1 sur tronc gauche
        c.setFillColor(DARK)
        c.drawString(TRUNK_X + 2, BUS1 - 10, "1")

        # "N" à l'arrivée sur chaque entité rangée 3
        for cx, ty, col in [(ana_cx, NY+NH, ORANGE), (nof_cx, FY+FH, VIOLA),
                            (apk_cx, KY+KH, ROUGE), (int_cx, IY+IH, MARRON)]:
            c.setFillColor(col)
            c.drawString(cx + 3, ty - 8, "N")

        # "N:N" sur la ligne pointillée USER↔MEMBRES
        c.setFillColor(VIOLA)
        c.drawCentredString((UX+UW + MX) // 2, lat_y + 2, "N:N")

        # "1:N" sur la ligne AVIS→ANALYSE
        c.setFillColor(VERT)
        c.drawString(AX - 30, mid_y_link + 2, "1:N")

        # ── Boîtes dessinées PAR-DESSUS les lignes ───────────────
        self._box(c, OX, OY, OW, OH, "ORGANISATION", DARK, [
            "PK  id               INTEGER",
            "    nom / slug / plan  STRING",
            "    invite_code        STRING  (unique)",
            "    max_analyses / seuil_alerte",
            "FK  owner_id  ->  users.id",
        ])
        self._box(c, UX, UY, UW, UH, "USER", BLEU, [
            "PK  id               INTEGER",
            "    nom / email       STRING",
            "    hashed_password",
            "    role (user/admin)",
            "FK  org_id  ->  organisations.id",
        ])
        self._box(c, MX, MY, MW, MH, "MEMBRES_ORG (pivot)", VIOLA, [
            "PK  id               INTEGER",
            "FK  org_id  ->  organisations.id",
            "FK  user_id  ->  users.id",
            "    role (owner/admin/membre)",
        ])
        self._box(c, AX, AY, AW, AH, "AVIS", VERT, [
            "PK  id               INTEGER",
            "FK  org_id  ->  organisations.id",
            "FK  analyse_id  ->  analyses.id",
            "    texte / sentiment",
            "    score_confiance / source",
        ])
        self._box(c, NX, NY, NW, NH, "ANALYSE", ORANGE, [
            "PK  id               INTEGER",
            "FK  org_id  ->  organisations.id",
            "    date / total",
            "    positifs / negatifs / neutres",
        ])
        self._box(c, FX, FY, FW, FH, "NOTIFICATION", VIOLA, [
            "PK  id               INTEGER",
            "FK  org_id  ->  organisations.id",
            "    type / titre / message",
            "    lu  (0 ou 1)",
        ])
        self._box(c, KX, KY, KW, KH, "API_KEY", ROUGE, [
            "PK  id               INTEGER",
            "FK  org_id  ->  organisations.id",
            "    nom / cle  STRING",
            "    active  (0 ou 1)",
        ])
        self._box(c, IX, IY, IW, IH, "INTEGRATION", MARRON, [
            "PK  id               INTEGER",
            "FK  org_id  ->  organisations.id",
            "    platform / nom",
            "    webhook_token  (unique)",
        ])

        # ── Légende en bas à droite ───────────────────────────────
        c.setStrokeColor(colors.HexColor("#CCCCCC"))
        c.setFillColor(colors.HexColor("#FAFAFA"))
        c.rect(330, 2, 178, 20, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#555555"))
        c.setFont("Helvetica", 5.5)
        c.drawString(333, 13, "Ligne pleine = 1:N (ORG vers entite)")
        c.drawString(333, 5,  "Pointilles  = N:N (pivot) ou FK transversale")


# ══════════════════════════════════════════════════════════════
doc = SimpleDocTemplate("architecture_sentimentci_v2.pdf", pagesize=A4,
    rightMargin=1.5*cm, leftMargin=1.5*cm, topMargin=1.5*cm, bottomMargin=1.5*cm)
story = []

# ── BANDEAU TITRE ─────────────────────────────────────────────
ht = Table([[
    P("SENTIMENTCI", fontName="Helvetica-Bold", fontSize=22, textColor=BLANC, alignment=TA_CENTER),
],[
    P("Plateforme Intelligente d'Analyse des Avis Clients", fontSize=11, textColor=colors.HexColor("#FFD580"), alignment=TA_CENTER),
],[
    P("Architecture · Base de Données · Cardinalités", fontName="Helvetica-Bold", fontSize=14, textColor=BLANC, alignment=TA_CENTER),
],[
    P("Master 2 · NLP &amp; Machine Learning · Côte d'Ivoire · 2025", fontSize=9, textColor=colors.HexColor("#BBBBBB"), alignment=TA_CENTER),
]], colWidths=[W])
ht.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(0,-1), DARK),
    ("TOPPADDING",   (0,0),(0,-1), 8),
    ("BOTTOMPADDING",(0,0),(0,-1), 8),
    ("LINEBELOW",    (0,0),(0,0),  2, ORANGE),
]))
story.append(ht)
story.append(Spacer(1, 0.5*cm))

# ── 1. VUE D'ENSEMBLE ─────────────────────────────────────────
story += titre_section("1.  Vue d'ensemble — Pipeline en 4 étapes")
story.append(P("SentimentCI analyse automatiquement le sentiment des avis clients en français. "
    "L'architecture suit un pipeline linéaire : collecte → nettoyage → ML → affichage."))
story.append(Spacer(1, 0.25*cm))

col = W / 4
vue = Table([
    [P("① COLLECTE", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("② PIPELINE NLP", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("③ ML LAYER", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("④ PRÉSENTATION", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER)],
    [P("• Saisie manuelle\n• Fichier CSV\n• API Webhook\n  Google/WA/FB"),
     P("• Nettoyage texte\n• Stopwords FR+EN\n• Lemmatisation spaCy\n• TF-IDF vectorisation"),
     P("• Régression Log.\n• SVM Linéaire ★\n• Random Forest\n• CamemBERT (HF)"),
     P("• Dashboard React\n• Graphiques Plotly\n• Alertes email\n• Rapports PDF")],
    [P("Texte brut", alignment=TA_CENTER),
     P("Texte → chiffres", alignment=TA_CENTER),
     P("Sentiment + %", alignment=TA_CENTER),
     P("KPIs + Notifs", alignment=TA_CENTER)],
], colWidths=[col]*4)
vue.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(3,0), DARK),
    ("BACKGROUND",   (0,1),(3,1), GRIS1),
    ("BACKGROUND",   (0,2),(3,2), GRIS2),
    ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#CCCCCC")),
    ("TOPPADDING",   (0,0),(-1,-1), 7),
    ("BOTTOMPADDING",(0,0),(-1,-1), 7),
    ("LEFTPADDING",  (0,0),(-1,-1), 6),
    ("VALIGN",       (0,0),(-1,-1), "TOP"),
    ("LINEBELOW",    (0,0),(3,0), 2, ORANGE),
]))
story.append(vue)
story.append(Spacer(1, 0.4*cm))

# ── 2. PERFORMANCES ML ────────────────────────────────────────
story += titre_section("2.  Performances des Modèles ML (résultats réels)")
ml = Table([
    [P("Modèle", fontName="Helvetica-Bold", textColor=BLANC),
     P("Librairie", fontName="Helvetica-Bold", textColor=BLANC),
     P("F1-Score", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("Précision", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("Temps", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER)],
    [P("Régression Logistique"),  P("scikit-learn"), P("62,37 %", alignment=TA_CENTER), P("77,26 %", alignment=TA_CENTER), P("0,28 s", alignment=TA_CENTER)],
    [P("SVM Linéaire  ★ MEILLEUR", fontName="Helvetica-Bold", textColor=VERT),
     P("scikit-learn"),
     P("65,22 %", fontName="Helvetica-Bold", textColor=VERT, alignment=TA_CENTER),
     P("81,77 %", fontName="Helvetica-Bold", textColor=VERT, alignment=TA_CENTER),
     P("0,32 s", alignment=TA_CENTER)],
    [P("Random Forest"),          P("scikit-learn"), P("64,57 %", alignment=TA_CENTER), P("80,44 %", alignment=TA_CENTER), P("6,4 s",  alignment=TA_CENTER)],
    [P("CamemBERT (DistilBERT)"), P("HuggingFace"),  P("38,51 %", alignment=TA_CENTER), P("54,33 %", alignment=TA_CENTER), P("—",     alignment=TA_CENTER)],
], colWidths=[5.5*cm, 3.5*cm, 2.5*cm, 2.5*cm, 2*cm])
ml.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,0), DARK),
    ("BACKGROUND",   (0,2),(-1,2), colors.HexColor("#E8F8EF")),
    ("ROWBACKGROUNDS",(0,1),(-1,-1), [GRIS1, colors.HexColor("#E8F8EF"), GRIS1, GRIS1]),
    ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#CCCCCC")),
    ("TOPPADDING",   (0,0),(-1,-1), 7),
    ("BOTTOMPADDING",(0,0),(-1,-1), 7),
    ("LEFTPADDING",  (0,0),(-1,-1), 8),
    ("LINEBELOW",    (0,0),(-1,0), 2, ORANGE),
    ("BOX",          (0,2),(-1,2), 1.5, VERT),
    ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
]))
story.append(ml)
story.append(Spacer(1,0.15*cm))
story.append(P("★ SVM sélectionné automatiquement (meilleur F1 macro sur 20% de données test). "
    "CamemBERT entraîné sur 300 exemples seulement → performances inférieures.",
    fontSize=8, textColor=colors.HexColor("#666666"), fontName="Helvetica-Oblique"))

story.append(PageBreak())

# ── 3. SCHEMA BASE DE DONNEES ─────────────────────────────────
story += titre_section("3.  Schéma de la Base de Données — Diagramme Entité-Relation")
story.append(P(
    "Toutes les entités sont reliées à <b>ORGANISATION</b> (multi-tenant). "
    "Les flèches pleines montrent les relations <b>1:N</b> (une org → plusieurs enregistrements). "
    "La ligne pointillée montre la relation <b>N:N</b> User↔Org via la table pivot MEMBRES_ORG, "
    "et la FK transversale AVIS→ANALYSE."))
story.append(Spacer(1, 0.3*cm))
story.append(ERDiagram())
story.append(Spacer(1, 0.1*cm))
story.append(P(
    "PK = Clé Primaire   |   FK = Clé Étrangère   |   -> = pointe vers   |   "
    "1:N = un-à-plusieurs   |   N:N = plusieurs-à-plusieurs (table pivot)",
    fontSize=7.5, textColor=colors.HexColor("#666666"), fontName="Helvetica-Oblique", alignment=TA_CENTER))

# ── 4. CARDINALITES ───────────────────────────────────────────
story.append(Spacer(1, 0.4*cm))
story += titre_section("4.  Tableau des Cardinalités")

card = Table([
    [P("RELATION", fontName="Helvetica-Bold", textColor=BLANC),
     P("CARDINALITÉ", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("SIGNIFICATION", fontName="Helvetica-Bold", textColor=BLANC)],
    [P("Organisation  →  User"),
     P("1 ──── N", fontName="Helvetica-Bold", alignment=TA_CENTER),
     P("Une organisation possède <b>PLUSIEURS</b> utilisateurs")],
    [P("User  →  Organisation"),
     P("N ──── 1", fontName="Helvetica-Bold", alignment=TA_CENTER),
     P("Un utilisateur appartient à <b>UNE SEULE</b> organisation")],
    [P("Organisation  →  MembreOrg", fontName="Helvetica-Bold", textColor=VIOLA),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=VIOLA, alignment=TA_CENTER),
     P("Table pivot Many-to-Many : une org a N membres")],
    [P("User  →  MembreOrg", fontName="Helvetica-Bold", textColor=VIOLA),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=VIOLA, alignment=TA_CENTER),
     P("Un user peut avoir N rôles (owner, admin, membre)")],
    [P("Organisation  →  Avis"),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=VERT, alignment=TA_CENTER),
     P("Une organisation a <b>PLUSIEURS</b> avis analysés")],
    [P("Analyse  →  Avis"),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=VERT, alignment=TA_CENTER),
     P("Un lot CSV contient <b>PLUSIEURS</b> avis individuels")],
    [P("Organisation  →  Analyse"),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=ORANGE, alignment=TA_CENTER),
     P("Une organisation fait <b>PLUSIEURS</b> sessions d'analyse")],
    [P("Organisation  →  Notification"),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=VIOLA, alignment=TA_CENTER),
     P("Une organisation reçoit <b>PLUSIEURS</b> notifications")],
    [P("Organisation  →  ApiKey"),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=ROUGE, alignment=TA_CENTER),
     P("Une organisation crée <b>PLUSIEURS</b> clés API")],
    [P("Organisation  →  Integration"),
     P("1 ──── N", fontName="Helvetica-Bold", textColor=MARRON, alignment=TA_CENTER),
     P("Une organisation connecte <b>PLUSIEURS</b> plateformes")],
], colWidths=[5.2*cm, 3.2*cm, 9*cm])

card_s = [
    ("BACKGROUND",   (0,0),(-1,0), DARK),
    ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#CCCCCC")),
    ("TOPPADDING",   (0,0),(-1,-1), 7),
    ("BOTTOMPADDING",(0,0),(-1,-1), 7),
    ("LEFTPADDING",  (0,0),(-1,-1), 8),
    ("LINEBELOW",    (0,0),(-1,0), 2, ORANGE),
    ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
    ("BACKGROUND",   (0,3),(-1,4), colors.HexColor("#F3EEFF")),
]
for i in [1,2,5,6,7,8,9,10]:
    card_s.append(("BACKGROUND", (0,i),(-1,i), GRIS1 if i % 2 == 0 else BLANC))
card.setStyle(TableStyle(card_s))
story.append(card)

story.append(Spacer(1, 0.3*cm))
leg = Table([
    [P("NOTATION", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("LECTURE", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("EXEMPLE CONCRET", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER)],
    [P("1 ──── 1", fontName="Helvetica-Bold", alignment=TA_CENTER),
     P("Un à un"),
     P("Un owner crée UNE organisation")],
    [P("1 ──── N", fontName="Helvetica-Bold", textColor=VERT, alignment=TA_CENTER),
     P("Un à plusieurs  (le plus courant)"),
     P("Une org a PLUSIEURS avis, notifs, clés API...")],
    [P("N ──── N", fontName="Helvetica-Bold", textColor=VIOLA, alignment=TA_CENTER),
     P("Plusieurs à plusieurs → table pivot"),
     P("User <-> Organisation via MEMBRES_ORG")],
], colWidths=[3.5*cm, 5.5*cm, 8.4*cm])
leg.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,0), DARK),
    ("ROWBACKGROUNDS",(0,1),(-1,-1), [GRIS1, BLANC, GRIS1]),
    ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#CCCCCC")),
    ("TOPPADDING",   (0,0),(-1,-1), 7),
    ("BOTTOMPADDING",(0,0),(-1,-1), 7),
    ("LEFTPADDING",  (0,0),(-1,-1), 8),
    ("LINEBELOW",    (0,0),(-1,0), 2, ORANGE),
    ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
]))
story.append(leg)

# ── 5. API REST ───────────────────────────────────────────────
story.append(Spacer(1, 0.4*cm))
story += titre_section("5.  API REST — Endpoints principaux")

api = Table([
    [P("ROUTE", fontName="Helvetica-Bold", textColor=BLANC),
     P("MÉTHODE", fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER),
     P("DESCRIPTION", fontName="Helvetica-Bold", textColor=BLANC)],
    [P("/auth/register",          fontName="Courier", fontSize=8), P("POST",    fontName="Helvetica-Bold", textColor=VERT,   alignment=TA_CENTER), P("Inscription d'un utilisateur")],
    [P("/auth/login",             fontName="Courier", fontSize=8), P("POST",    fontName="Helvetica-Bold", textColor=VERT,   alignment=TA_CENTER), P("Connexion → retourne un JWT (token 24h)")],
    [P("/analyser",               fontName="Courier", fontSize=8), P("POST",    fontName="Helvetica-Bold", textColor=VERT,   alignment=TA_CENTER), P("Analyser un avis texte → sentiment + confiance")],
    [P("/analyser-csv",           fontName="Courier", fontSize=8), P("POST",    fontName="Helvetica-Bold", textColor=VERT,   alignment=TA_CENTER), P("Analyser un fichier CSV complet")],
    [P("/statistiques",           fontName="Courier", fontSize=8), P("GET",     fontName="Helvetica-Bold", textColor=BLEU,   alignment=TA_CENTER), P("KPIs globaux de l'organisation")],
    [P("/organisations",          fontName="Courier", fontSize=8), P("POST",    fontName="Helvetica-Bold", textColor=VERT,   alignment=TA_CENTER), P("Créer une organisation")],
    [P("/organisations/rejoindre",fontName="Courier", fontSize=8), P("POST",    fontName="Helvetica-Bold", textColor=VERT,   alignment=TA_CENTER), P("Rejoindre une org via code d'invitation")],
    [P("/notifications",          fontName="Courier", fontSize=8), P("GET",     fontName="Helvetica-Bold", textColor=BLEU,   alignment=TA_CENTER), P("Liste des notifications")],
    [P("/integrations",           fontName="Courier", fontSize=8), P("POST/GET",fontName="Helvetica-Bold", textColor=ORANGE, alignment=TA_CENTER), P("Gérer les webhooks (Google, WhatsApp, FB...)")],
    [P("/rapport/pdf",            fontName="Courier", fontSize=8), P("GET",     fontName="Helvetica-Bold", textColor=BLEU,   alignment=TA_CENTER), P("Télécharger le rapport PDF stratégique")],
], colWidths=[5.5*cm, 2.5*cm, 9.4*cm])

api_s = [
    ("BACKGROUND",   (0,0),(-1,0), DARK),
    ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#CCCCCC")),
    ("TOPPADDING",   (0,0),(-1,-1), 6),
    ("BOTTOMPADDING",(0,0),(-1,-1), 6),
    ("LEFTPADDING",  (0,0),(-1,-1), 8),
    ("LINEBELOW",    (0,0),(-1,0), 2, ORANGE),
    ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
]
for i in range(1, 11):
    api_s.append(("BACKGROUND", (0,i),(-1,i), GRIS1 if i%2==0 else BLANC))
api.setStyle(TableStyle(api_s))
story.append(api)

# ── PIED DE PAGE ──────────────────────────────────────────────
story.append(Spacer(1, 0.5*cm))
story.append(HRFlowable(width="100%", thickness=1, color=ORANGE))
story.append(Spacer(1, 0.15*cm))
pied = Table([[
    P("SentimentCI - Architecture &amp; Base de Donnees", fontSize=8, textColor=colors.HexColor("#888888")),
    P("Master 2 NLP &amp; ML - Cote d'Ivoire - 2025", fontSize=8, textColor=colors.HexColor("#888888"), alignment=TA_CENTER),
    P("Genere avec ReportLab", fontSize=8, textColor=ORANGE, alignment=TA_CENTER),
]], colWidths=[7*cm, 6*cm, 5*cm])
pied.setStyle(TableStyle([("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),0)]))
story.append(pied)

doc.build(story)
print("PDF genere : architecture_sentimentci.pdf")
