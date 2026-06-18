"""
nlp/nettoyage.py
Pipeline NLP complet pour le nettoyage et la normalisation de textes.

Etapes :
    1. Minuscules
    2. Suppression URLs, e-mails, chiffres
    3. Decoupage en phrases (avant suppression ponctuation)
    4. Suppression stopwords FR + EN (NLTK)
    5. Technique NOT_ par phrase (negation scoped)
    6. Stemmatisation NLTK SnowballStemmer (francais + anglais)

Note : spaCy n'est pas utilise car incompatible avec Python 3.14.
"""

from __future__ import annotations

import re

import nltk

nltk.download("stopwords", quiet=True)
nltk.download("punkt",     quiet=True)
nltk.download("punkt_tab", quiet=True)

from nltk.corpus import stopwords
from nltk.stem   import SnowballStemmer

# Stemmers FR + EN
_stemmer_fr = SnowballStemmer("french")
_stemmer_en = SnowballStemmer("english")

# Stopwords FR + EN
_SW_FR = set(stopwords.words("french"))
_SW_EN = set(stopwords.words("english"))
ALL_STOPWORDS = _SW_FR | _SW_EN

# Mots de negation et d'intensite a NE PAS supprimer
_PRESERVE = {
    "pas", "peu", "trop", "ne", "jamais", "non", "sans", "rien",
    "ni", "plus", "beaucoup", "tres", "bien", "mal", "aucun", "aucune",
    "mauvais", "mauvaise", "pire", "pires", "nul", "nulle",
    "insuffisant", "insuffisante", "incomplet", "incomplete",
}

# Declencheurs de negation (vrais prefixes negatifs en francais)
# "pas" est EXCLU : c'est un confirmeur ("ne ... pas"), pas un declencheur isole
_NEGATEURS = {"ne", "jamais", "sans", "aucun", "aucune", "non"}

# Mots qui cloturent la portee de la negation dans la phrase
# "pas" est inclus car il marque la fin de "ne ... pas"
_BRISEURS = {"mais", "cependant", "toutefois", "pourtant", "donc",
             "or", "car", "et", "pas", "plus", "ni"}


def _appliquer_negation(tokens: list) -> list:
    """
    Prefixe les tokens qui suivent un negateur avec "not_".
    Appele PAR PHRASE pour eviter que la negation deborde.

    Exemple : ["ne", "repond", "pas", "attentes"]
           -> ["ne", "not_repond", "pas", "attentes"]
    """
    result = []
    negate = False
    count  = 0
    for t in tokens:
        if t in _NEGATEURS:
            negate = True
            count  = 0
            result.append(t)
        elif negate and t in _BRISEURS:
            negate = False
            result.append(t)
        elif negate and count < 3:
            result.append("not_" + t)
            count += 1
        else:
            negate = False
            result.append(t)
    return result


def _stemmer_mixte(token: str) -> str:
    """
    Applique le stemmer francais en priorite, anglais en fallback.
    Conserve le token original si le stem est trop court (< 3 chars).
    """
    stem_fr = _stemmer_fr.stem(token)
    if len(stem_fr) >= 3:
        return stem_fr
    stem_en = _stemmer_en.stem(token)
    return stem_en if len(stem_en) >= 3 else token


# Regex de nettoyage intra-phrase (lettres latines etendues conservees)
_RE_PONCT = re.compile(r"[^\w\sÀ-ɏ]")
_RE_ESPACES = re.compile(r"\s+")


def nettoyer_texte(texte: str) -> str:
    """
    Nettoie et normalise un texte brut.

    Etapes :
        1. Conversion en minuscules
        2. Suppression des URLs
        3. Suppression des e-mails
        4. Suppression des chiffres
        5. Decoupage en phrases sur . ! ? ; (AVANT suppression ponctuation)
        6. Par phrase : suppression stopwords + NOT_ prefix + stemmatisation

    Parameters
    ----------
    texte : str
        Texte brut a nettoyer.

    Returns
    -------
    str
        Texte normalise pret pour la vectorisation TF-IDF.
    """
    if not isinstance(texte, str) or not texte.strip():
        return ""

    # 1 - Minuscules
    texte = texte.lower()

    # 2 - Suppression URLs
    texte = re.sub(r"https?://\S+|www\.\S+", " ", texte)

    # 3 - Suppression e-mails
    texte = re.sub(r"\S+@\S+\.\S+", " ", texte)

    # 4 - Suppression chiffres isoles
    texte = re.sub(r"\b\d+\b", " ", texte)

    # 5 - Decoupage en phrases SUR la ponctuation (AVANT suppression)
    #     Empeche la negation de deborder d'une phrase sur la suivante
    phrases = re.split(r"[.!?;]", texte)

    tous_tokens = []

    for phrase in phrases:
        # Nettoyage intra-phrase : ponctuation et espaces
        p = _RE_PONCT.sub(" ", phrase)
        p = _RE_ESPACES.sub(" ", p).strip()
        if not p:
            continue

        # 6a - Tokenisation + suppression stopwords
        tokens = [
            t for t in p.split()
            if t in _PRESERVE or (t not in ALL_STOPWORDS and len(t) > 2)
        ]
        if not tokens:
            continue

        # 6b - Technique NOT_ par phrase (portee limitee a la phrase courante)
        tokens = _appliquer_negation(tokens)

        # 6c - Stemmatisation (mots preserves et not_ non stemmes)
        tokens = [
            t if (t in _PRESERVE or t.startswith("not_")) else _stemmer_mixte(t)
            for t in tokens if len(t) > 1
        ]

        tous_tokens.extend(tokens)

    return " ".join(tous_tokens)


def nettoyer_serie(serie) -> list:
    """
    Applique nettoyer_texte sur une serie pandas ou une liste.
    """
    return [nettoyer_texte(str(t)) for t in serie]
