"""
ia_avancee/afro_sentiment.py
Intégration AfroXLMR pour l'analyse de sentiment en français ivoirien.

Modele de base : Davlan/afro-xlmr-base (Alabi et al., 2022)
Fine-tuning    : sur dataset Google Play Store FR (avis clients CI)
Sauvegarde     : mon_projet/models/afro_xlmr_sentiment/
"""
from __future__ import annotations

import os
import re
import warnings

warnings.filterwarnings("ignore")

# ── Règles post-correction : nouchi / argot ivoirien ─────────────────────────
# Ces expressions ont un sens OPPOSÉ en français standard vs français CI.
# Ex : "gâté" (FR=abîmé) → (CI=excellent) ; "enjaillé" (CI=super)

_NOUCHI_POSITIF = [
    # "gâté" = excellent, parfait en CI
    r"\bgat(e|é)(e)?s?\b",
    # "enjaillé" = en joie, super, excellent
    r"\benjaille?(e)?s?\b",
    # "je valide" = j'approuve
    r"\bje\s+valide\b",
    # "ils/eux sont forts" = ils sont bons/compétents
    r"\bils?\s+sont\s+forts?\b", r"\beux\s+(la\s+)?ils?\s+sont\s+forts?\b",
    r"\bsont\s+forts?\s+meme\b",
    # "on est ensemble" = solidarité, accord positif
    r"\bon\s+est\s+ensemble\b",
    # "c'était doux" = agréable, smooth
    r"\bc.?etai[ts]\s+doux\b", r"\bc.est\s+doux\b",
    # "ça chauffe" / "c'est chaud" = intense, très bien
    r"\bca\s+chauffe\b", r"\bc.est\s+chaud\b",
    # "c'est propre" = c'est net, bien fait (renforce le sens positif)
    r"\bc.est\s+propre\b", r"\bc.?etai[ts]\s+propre\b",
    # "y a rien à dire" = rien à reprocher → positif
    r"\by\s+(a\s+)?rien\s+(a\s+)?dire\b",
    # "carrés" = sérieux, fiables, compétents
    r"\bcarr(e|é)(e)?s?\b.{0,20}(gens?|personnel|equipe|staff|eux|ils?)\b",
    r"\b(gens?|personnel|equipe|staff|eux|ils?).{0,20}carr(e|é)(e)?s?\b",
    r"\bsont\s+carres?\b",
    # "c'est chic" = élégant, bien
    r"\bc.est\s+chic\b",
    # "ça donne envie de revenir" = très satisfait
    r"\bdonne\s+envie\s+de\s+revenir\b",
    # "c'est du lourd" = c'est de qualité
    r"\bc.est\s+du\s+lourd\b",
    # "ça déchire" = excellent
    r"\bca\s+d[eé]chire\b",
    # "béton" = solide, excellent
    r"\bb[eé]ton\b",
    # "waouw/waw/waouh" = wow positif
    r"\bwa[oa]u[wh]?\b",
    # "on dirait ils connaissent" = ils sont compétents
    r"\bon\s+dirait\s+ils?\s+(connaissent|savent|maitrisent)\b",
]

_NOUCHI_NEGATIF = [
    # "ça fatigue" = c'est épuisant/décevant
    r"\bca\s+(fatigue|nerve|soule?)\b",
    # "c'est galère" = c'est difficile/pénible
    r"\bc.est\s+gal[eè]re\b",
    # "y a problème" = il y a un problème
    r"\by\s+(a\s+)?(un\s+)?probl[eè]me\b",
    # "c'est pas fort" = c'est pas bon
    r"\bc.est\s+pas\s+fort\b",
    # "ça ne vaut pas" = ça ne vaut rien
    r"\bca\s+ne\s+vaut\s+pas\b", r"\bca\s+vaut\s+pas\b",
    # "c'est décourageant" - variante CI
    r"\bd[eé]courag",
    # "gâté" en contexte produit = endommagé (FR standard, pas nouchi)
    r"\b(produit|article|colis|commande)\b.{0,25}\bgat[eé]\b",
    r"\bgat[eé]\b.{0,20}(arriv|livr|transit|recu|ouvert|debal)",
    # "on m'a vendu du rêve" = déçu, trompé
    r"\bvendu\s+(du\s+)?r[eê]ve\b", r"\br[eê]ve\s+seulement\b",
]

_NOUCHI_NEUTRE = [
    # "les gens là sont carrés" seul (sans autres signaux) → positif mais si combiné avec critique → neutre
    r"\bpeut\s+mieux\s+faire\b",
    r"\bun\s+peu\s+(long|lent|cher|compliq)\b",
    r"\bbon\s+accueil.{0,30}(mais|sauf|cependant).{0,30}(lent|long|attente)\b",
]


def _corriger_nouchi(texte: str, sentiment: str, confiance: float | None) -> tuple[str, float | None]:
    """Corrige le sentiment en tenant compte du nouchi et des expressions ivoiriennes."""
    t = texte.lower()
    t_norm = (t.replace("é","e").replace("è","e").replace("ê","e")
               .replace("à","a").replace("â","a").replace("ô","o")
               .replace("î","i").replace("û","u").replace("ç","c")
               .replace("ï","i").replace("ù","u"))

    pos = sum(1 for p in _NOUCHI_POSITIF if re.search(p, t_norm))
    neg = sum(1 for p in _NOUCHI_NEGATIF if re.search(p, t_norm))
    neu = sum(1 for p in _NOUCHI_NEUTRE  if re.search(p, t_norm))

    is_pos = "pos" in sentiment.lower()
    is_neg = "neg" in sentiment.lower() or "nég" in sentiment.lower()
    is_neu = "neu" in sentiment.lower()

    # Négatif contextuel prend priorité même si "gâté" générique est aussi détecté
    if neg >= 1 and neg >= pos and is_pos:
        return "Négatif", max(confiance or 72, 72)
    # Signal nouchi positif fort → corriger si le modèle dit Négatif ou Neutre
    if pos >= 1 and neg == 0 and (is_neg or is_neu):
        return "Positif", max(confiance or 75, 75)
    # Signal neutre nouchi (mixte) → forcer Neutre si modèle dit Positif sans signal positif fort
    if neu >= 1 and pos == 0 and neg == 0 and is_pos:
        return "Neutre", max(confiance or 65, 65)

    return sentiment, confiance

ROOT        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LOCAL_MODEL = os.path.join(ROOT, "models", "afro_xlmr_sentiment")
_BASE_MODEL  = "Davlan/afro-xlmr-base"

_LABEL_MAP = {
    "POSITIVE": "Positif",  "NEGATIVE": "Negatif",  "NEUTRAL": "Neutre",
    "LABEL_0":  "Negatif",  "LABEL_1":  "Neutre",   "LABEL_2": "Positif",
    "POSITIF":  "Positif",  "NEGATIF":  "Negatif",  "NEUTRE":  "Neutre",
}

_tokenizer  = None
_model      = None
_MODELE_NOM = _LOCAL_MODEL  # sera résolu au premier chargement


def _normaliser_label(label: str) -> str:
    return _LABEL_MAP.get(label.strip().upper(), "Neutre")


def _charger_pipeline():
    global _tokenizer, _model, _MODELE_NOM
    if _tokenizer is not None:
        return

    # Priorité : modèle fine-tuné local, sinon base HuggingFace
    chemin = (
        _LOCAL_MODEL
        if os.path.exists(os.path.join(_LOCAL_MODEL, "config.json"))
        else _BASE_MODEL
    )
    _MODELE_NOM = chemin

    try:
        import torch
        from transformers import AutoTokenizer, AutoModelForSequenceClassification

        print(f"Chargement AfroXLMR : {chemin}")
        _tokenizer = AutoTokenizer.from_pretrained(chemin)
        _model     = AutoModelForSequenceClassification.from_pretrained(chemin)
        _model.eval()
        print("AfroXLMR charge.")
    except Exception as e:
        raise RuntimeError(
            f"Impossible de charger AfroXLMR : {e}\n"
            "Assurez-vous que torch et transformers sont installes.\n"
            "Lancez d'abord : python ia_avancee/entrainer_afro.py"
        ) from e


def _inferrer(texte: str) -> dict:
    import torch
    with torch.no_grad():
        inputs   = _tokenizer(texte, return_tensors="pt", truncation=True, max_length=128)
        logits   = _model(**inputs).logits
        scores   = torch.softmax(logits, dim=-1)[0]
        pred_idx = scores.argmax().item()
        label    = _model.config.id2label[pred_idx]
        score    = scores[pred_idx].item()
    return {"label": label, "score": score}


def predire_afro(texte: str) -> dict:
    _charger_pipeline()
    result = _inferrer(texte)
    sentiment = _normaliser_label(result["label"])
    confiance = round(result["score"] * 100, 2)
    sentiment, confiance = _corriger_nouchi(texte, sentiment, confiance)
    return {
        "sentiment": sentiment,
        "confiance": confiance,
        "modele":    _MODELE_NOM,
    }


def predire_batch_afro(textes: list[str], batch_size: int = 16) -> list[dict]:
    import torch
    _charger_pipeline()
    resultats = []
    for i in range(0, len(textes), batch_size):
        batch = textes[i:i + batch_size]
        with torch.no_grad():
            inputs = _tokenizer(
                batch, return_tensors="pt", truncation=True,
                max_length=128, padding=True
            )
            logits = _model(**inputs).logits
            scores = torch.softmax(logits, dim=-1)
            for j in range(len(batch)):
                pred_idx = scores[j].argmax().item()
                label    = _model.config.id2label[pred_idx]
                score    = scores[j][pred_idx].item()
                sentiment = _normaliser_label(label)
                confiance = round(score * 100, 2)
                sentiment, confiance = _corriger_nouchi(batch[j], sentiment, confiance)
                resultats.append({
                    "sentiment": sentiment,
                    "confiance": confiance,
                    "modele":    _MODELE_NOM,
                })
    return resultats
