"""
nlp/themes.py
Extraction de thèmes métier via LDA (Latent Dirichlet Allocation).
"""

from __future__ import annotations

import numpy as np
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

# ── Mapping mots-clés → catégorie métier ────────────────────────────────────
_CATEGORIES: list[tuple[list[str], str]] = [
    (["livraison", "délai", "rapide", "retard", "colis", "expédition", "transport", "réception"], "Livraison"),
    (["prix", "cher", "coût", "tarif", "remise", "promotion", "économique", "offre"],              "Prix"),
    (["qualité", "produit", "défaut", "matière", "résistant", "solide", "fragile", "cassé"],       "Qualité produit"),
    (["service", "client", "réponse", "assistance", "support", "conseil", "remboursement"],        "Service client"),
    (["application", "interface", "bug", "erreur", "lent", "crash", "mise", "jour"],               "Application / UX"),
]


def _nommer_theme(mots_cles: list[str]) -> str:
    """Associe une liste de mots-clés à la catégorie métier la plus proche."""
    scores: dict[str, int] = {}
    for keywords, categorie in _CATEGORIES:
        scores[categorie] = sum(1 for m in mots_cles if m in keywords)

    meilleur = max(scores, key=scores.get)
    if scores[meilleur] == 0:
        return "Autre"
    return meilleur


def extraire_themes(
    liste_textes: list[str],
    nb_themes: int = 5,
    nb_mots_par_theme: int = 10,
) -> list[dict]:
    """
    Extrait les thèmes principaux d'une collection de textes via LDA.

    Parameters
    ----------
    liste_textes : list[str]
        Textes déjà nettoyés.
    nb_themes : int
        Nombre de thèmes à extraire (défaut : 5).
    nb_mots_par_theme : int
        Nombre de mots-clés retournés par thème (défaut : 10).

    Returns
    -------
    list[dict]
        Chaque dict contient :
        - ``id``        : numéro du thème
        - ``mots_cles`` : liste des mots les plus représentatifs
        - ``categorie`` : catégorie métier associée
        - ``poids``     : poids moyen du thème dans le corpus
    """
    # Filtrer les textes vides
    textes_valides = [t for t in liste_textes if isinstance(t, str) and t.strip()]

    if len(textes_valides) < nb_themes:
        return [
            {"id": 0, "mots_cles": [], "categorie": "Données insuffisantes", "poids": 0.0}
        ]

    # Vectorisation bag-of-words
    vectorizer = CountVectorizer(
        max_features=5000,
        min_df=2,
        max_df=0.95,
        ngram_range=(1, 2),
    )
    X = vectorizer.fit_transform(textes_valides)
    vocab = vectorizer.get_feature_names_out()

    # LDA
    lda = LatentDirichletAllocation(
        n_components=nb_themes,
        random_state=42,
        max_iter=15,
        learning_method="online",
    )
    lda.fit(X)

    # Poids moyen de chaque thème
    doc_topics = lda.transform(X)
    poids_moyens = doc_topics.mean(axis=0)

    themes: list[dict] = []
    for idx, (composante, poids) in enumerate(zip(lda.components_, poids_moyens)):
        top_indices = composante.argsort()[: -nb_mots_par_theme - 1 : -1]
        mots_cles   = [vocab[i] for i in top_indices]
        categorie   = _nommer_theme(mots_cles)

        themes.append(
            {
                "id":        idx + 1,
                "mots_cles": mots_cles,
                "categorie": categorie,
                "poids":     round(float(poids), 4),
            }
        )

    # Tri par poids décroissant
    themes.sort(key=lambda t: t["poids"], reverse=True)
    return themes
