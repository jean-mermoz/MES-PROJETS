"""
alerts/alertes.py
Système d'alertes stratégiques automatiques.
"""

from __future__ import annotations


# Niveaux d'alerte
CRITIQUE     = "CRITIQUE"
AVERTISSEMENT = "AVERTISSEMENT"
NORMAL       = "NORMAL"


def verifier_alertes(statistiques: dict) -> dict:
    """
    Évalue le niveau d'alerte en fonction des statistiques de sentiment.

    Parameters
    ----------
    statistiques : dict
        - ``satisfaction``  : float (%)
        - ``total``         : int
        - ``negatifs``      : int
        - ``positifs``      : int
        - ``neutres``       : int

    Returns
    -------
    dict
        - ``niveau``   : str  (CRITIQUE | AVERTISSEMENT | NORMAL)
        - ``message``  : str
        - ``couleur``  : str  (code hex)
        - ``icone``    : str
        - ``actions``  : list[str]
    """
    sat     = statistiques.get("satisfaction", 0.0)
    total   = statistiques.get("total", 0)
    negatifs= statistiques.get("negatifs", 0)
    pct_neg = (negatifs / total * 100) if total else 0.0

    alertes_supplementaires: list[str] = []

    # Alerte si pic de négatifs récent
    if pct_neg > 60:
        alertes_supplementaires.append(
            f"⚡ Pic de négatifs détecté : {pct_neg:.1f}% des avis sont négatifs."
        )

    if sat < 50:
        return {
            "niveau":  CRITIQUE,
            "message": (
                f"🚨 ALERTE CRITIQUE — Taux de satisfaction : {sat:.1f}%\n"
                "Le seuil minimal acceptable (50%) est dépassé. "
                "Une action corrective immédiate est requise."
            ),
            "couleur": "#DC2626",
            "icone":   "🚨",
            "badge":   "CRITIQUE",
            "actions": [
                "Convoquer une réunion de crise dans les 24h",
                "Identifier les causes racines des avis négatifs",
                "Contacter directement les clients insatisfaits",
                "Communiquer en transparence sur les mesures prises",
                *alertes_supplementaires,
            ],
        }

    if sat <= 70:
        return {
            "niveau":  AVERTISSEMENT,
            "message": (
                f"⚠️ AVERTISSEMENT — Taux de satisfaction : {sat:.1f}%\n"
                "La satisfaction est dans la zone orange (50–70%). "
                "Des améliorations ciblées sont nécessaires."
            ),
            "couleur": "#F77F00",
            "icone":   "⚠️",
            "badge":   "AVERTISSEMENT",
            "actions": [
                "Analyser les retours négatifs et neutres",
                "Mettre en place un plan d'amélioration sur 30 jours",
                "Suivre les indicateurs chaque semaine",
                *alertes_supplementaires,
            ],
        }

    return {
        "niveau":  NORMAL,
        "message": (
            f"✅ NORMAL — Taux de satisfaction : {sat:.1f}%\n"
            "La satisfaction est au-dessus du seuil de 70%. "
            "Continuez sur cette lancée."
        ),
        "couleur": "#009A44",
        "icone":   "✅",
        "badge":   "NORMAL",
        "actions": [
            "Maintenir les bonnes pratiques en place",
            "Partager les résultats positifs avec les équipes",
            "Viser 85%+ de satisfaction sur le prochain trimestre",
        ],
    }
