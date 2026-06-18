"""
business/recommandations.py
Génération de recommandations commerciales basées sur les statistiques
et les thèmes extraits.
"""

from __future__ import annotations


def generer_recommandations(statistiques: dict, themes: list[dict]) -> dict:
    """
    Génère un rapport stratégique à partir des statistiques de sentiment
    et des thèmes LDA détectés.

    Parameters
    ----------
    statistiques : dict
        Doit contenir :
        - ``total``       : int
        - ``positifs``    : int
        - ``negatifs``    : int
        - ``neutres``     : int
        - ``satisfaction``: float (%)
    themes : list[dict]
        Sortie de ``nlp.themes.extraire_themes``.

    Returns
    -------
    dict
        - ``recommandations`` : list[dict]  — chaque reco avec priorité et action
        - ``resume``          : str         — texte de synthèse
        - ``score_global``    : str         — évaluation textuelle
    """
    total       = statistiques.get("total", 1) or 1
    negatifs    = statistiques.get("negatifs", 0)
    satisfaction= statistiques.get("satisfaction", 0.0)
    pct_neg     = negatifs / total * 100

    # Catégories détectées (par ordre de poids)
    categories  = [t["categorie"] for t in themes]

    recommandations: list[dict] = []

    # ── Règle 1 : trop de négatifs + livraison ───────────────────────────────
    if pct_neg > 40 and "Livraison" in categories:
        recommandations.append({
            "priorite": "🚨 CRITIQUE",
            "theme":    "Livraison",
            "action":   (
                "Améliorer la logistique : négocier avec les transporteurs, "
                "renforcer le suivi des colis en temps réel et réduire les délais "
                "de traitement des commandes."
            ),
            "impact":   "Fort",
        })

    # ── Règle 2 : thème prix dominant ───────────────────────────────────────
    if categories and categories[0] == "Prix":
        recommandations.append({
            "priorite": "⚠️  IMPORTANT",
            "theme":    "Prix",
            "action":   (
                "Analyser la compétitivité tarifaire : réaliser une étude de marché, "
                "envisager des promotions ciblées ou des offres groupées pour améliorer "
                "la perception du rapport qualité-prix."
            ),
            "impact":   "Moyen-Fort",
        })

    # ── Règle 3 : qualité produit ────────────────────────────────────────────
    if "Qualité produit" in categories:
        recommandations.append({
            "priorite": "⚠️  IMPORTANT",
            "theme":    "Qualité produit",
            "action":   (
                "Déclencher une alerte au service qualité : auditer les fournisseurs, "
                "renforcer les contrôles à réception et mettre en place un processus "
                "de retour produit simplifié."
            ),
            "impact":   "Fort",
        })

    # ── Règle 4 : service client ─────────────────────────────────────────────
    if "Service client" in categories:
        recommandations.append({
            "priorite": "📌 MODÉRÉ",
            "theme":    "Service client",
            "action":   (
                "Former les équipes de support : améliorer le temps de réponse, "
                "mettre en place une FAQ enrichie et un chatbot pour les questions récurrentes."
            ),
            "impact":   "Moyen",
        })

    # ── Règle 5 : application / UX ──────────────────────────────────────────
    if "Application / UX" in categories:
        recommandations.append({
            "priorite": "📌 MODÉRÉ",
            "theme":    "Application / UX",
            "action":   (
                "Planifier un sprint de correction bugs : prioriser la stabilité, "
                "améliorer les performances de chargement et moderniser l'interface utilisateur."
            ),
            "impact":   "Moyen",
        })

    # ── Règle globale : satisfaction générale ───────────────────────────────
    if satisfaction < 50:
        recommandations.insert(0, {
            "priorite": "🚨 CRITIQUE",
            "theme":    "Satisfaction globale",
            "action":   (
                "Plan d'urgence : convoquer une cellule de crise, identifier les causes "
                "racines en moins de 72h, contacter directement les clients insatisfaits "
                "et communiquer sur les mesures correctives engagées."
            ),
            "impact":   "Très fort",
        })
    elif satisfaction >= 70:
        recommandations.append({
            "priorite": "✅  OPPORTUNITÉ",
            "theme":    "Fidélisation",
            "action":   (
                "Capitaliser sur la satisfaction : lancer un programme de fidélité, "
                "collecter des témoignages clients pour la communication et viser 85%+ "
                "de satisfaction sur le prochain trimestre."
            ),
            "impact":   "Moyen",
        })

    # ── Résumé textuel ───────────────────────────────────────────────────────
    if satisfaction >= 70:
        score_global = "Bonne performance commerciale"
        resume = (
            f"Avec un score de satisfaction de {satisfaction:.1f}%, la performance "
            f"est globalement positive. "
        )
    elif satisfaction >= 50:
        score_global = "Performance commerciale à améliorer"
        resume = (
            f"Le taux de satisfaction de {satisfaction:.1f}% est dans la moyenne. "
            f"Des actions ciblées sont nécessaires pour progresser. "
        )
    else:
        score_global = "Performance commerciale critique"
        resume = (
            f"⚠️ Alerte : le taux de satisfaction de {satisfaction:.1f}% est en dessous "
            f"du seuil acceptable. Une action immédiate est indispensable. "
        )

    themes_cites = ", ".join(dict.fromkeys(t["categorie"] for t in themes[:3]))
    resume += f"Thèmes principaux identifiés : {themes_cites}."

    return {
        "recommandations": recommandations,
        "resume":          resume,
        "score_global":    score_global,
    }
