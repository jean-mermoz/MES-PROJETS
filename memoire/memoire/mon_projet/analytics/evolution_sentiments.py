"""
analytics/evolution_sentiments.py
Analyse temporelle de l'évolution des sentiments.
"""

from __future__ import annotations

import pandas as pd


def analyser_evolution(df: pd.DataFrame, colonne_date: str) -> dict:
    """
    Analyse l'évolution temporelle des sentiments.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame avec colonnes ``Sentiment`` et la colonne date.
    colonne_date : str
        Nom de la colonne contenant les dates.

    Returns
    -------
    dict
        - ``par_jour``   : DataFrame groupé par jour
        - ``par_semaine``: DataFrame groupé par semaine
        - ``par_mois``   : DataFrame groupé par mois
        - ``satisfaction_moyenne`` : float
        - ``pics_negatifs`` : list[dict] — dates avec pic de négatifs
    """
    df = df.copy()

    # Conversion de la colonne date
    df[colonne_date] = pd.to_datetime(df[colonne_date], errors="coerce")
    df = df.dropna(subset=[colonne_date, "Sentiment"])
    df = df.sort_values(colonne_date)

    if df.empty:
        return {
            "par_jour": pd.DataFrame(),
            "par_semaine": pd.DataFrame(),
            "par_mois": pd.DataFrame(),
            "satisfaction_moyenne": 0.0,
            "pics_negatifs": [],
        }

    def _grouper(freq: str) -> pd.DataFrame:
        grouped = (
            df.groupby([pd.Grouper(key=colonne_date, freq=freq), "Sentiment"])
            .size()
            .unstack(fill_value=0)
            .reset_index()
        )
        # S'assurer que toutes les colonnes existent
        for col in ("Positif", "Negatif", "Neutre"):
            if col not in grouped.columns:
                grouped[col] = 0
        total = grouped[["Positif", "Negatif", "Neutre"]].sum(axis=1)
        grouped["total"] = total
        grouped["satisfaction"] = (grouped["Positif"] / total.replace(0, 1) * 100).round(2)
        return grouped

    par_jour    = _grouper("D")
    par_semaine = _grouper("W")
    par_mois    = _grouper("ME")

    # Score de satisfaction global
    total = len(df)
    positifs = (df["Sentiment"] == "Positif").sum()
    satisfaction_moyenne = round(positifs / total * 100, 2) if total else 0.0

    # Détection pics négatifs (> moyenne + 1 écart-type)
    pics_negatifs = []
    if "Negatif" in par_jour.columns and not par_jour.empty:
        moy = par_jour["Negatif"].mean()
        std = par_jour["Negatif"].std()
        seuil = moy + std
        pics = par_jour[par_jour["Negatif"] > seuil]
        pics_negatifs = [
            {
                "date":    str(row[colonne_date].date()),
                "negatifs": int(row["Negatif"]),
                "total":    int(row["total"]),
            }
            for _, row in pics.iterrows()
        ]

    return {
        "par_jour":              par_jour,
        "par_semaine":           par_semaine,
        "par_mois":              par_mois,
        "satisfaction_moyenne":  satisfaction_moyenne,
        "pics_negatifs":         pics_negatifs,
    }
