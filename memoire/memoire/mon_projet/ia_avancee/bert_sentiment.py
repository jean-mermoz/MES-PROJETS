"""
ia_avancee/bert_sentiment.py
Intégration CamemBERT pour l'analyse de sentiment en français.

Mode implémenté : inférence avec CamemBERT pré-entraîné (pipeline zero-shot /
classification directe via un modèle fine-tuné public sur HuggingFace).
Cela permet de démontrer l'intégration Transformers sans fine-tuning complet
qui nécessiterait plusieurs heures de calcul GPU.

Modèle utilisé : tblard/tf-allocine  (BERT fine-tuné sur AlloCiné — FR)
Alternative    : cmarkea/distilcamembert-base-sentiment
"""

from __future__ import annotations

import json
import os
import warnings

warnings.filterwarnings("ignore")

ROOT         = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_PATH = os.path.join(ROOT, "bert_resultats.json")

# ── Mapping labels modèle → nos labels ──────────────────────────────────────
# cmarkea/distilcamembert-base-sentiment retourne : "1 star","2 stars","3 stars","4 stars","5 stars"
_LABEL_MAP = {
    "POSITIVE":  "Positif",
    "NEGATIVE":  "Negatif",
    "LABEL_0":   "Negatif",
    "LABEL_1":   "Positif",
    "5 STARS":   "Positif",
    "4 STARS":   "Positif",
    "3 STARS":   "Neutre",
    "2 STARS":   "Negatif",
    "1 STAR":    "Negatif",
    "POSITIF":   "Positif",
    "NEGATIF":   "Negatif",
    "NEUTRE":    "Neutre",
}


def _normaliser_label(label: str) -> str:
    return _LABEL_MAP.get(label.strip().upper(), "Neutre")


# ── Chargement paresseux du modèle (API directe, sans pipeline HF) ───────────
_tokenizer = None
_model = None
_modele_nom = "cmarkea/distilcamembert-base-sentiment"


def _charger_pipeline():
    global _tokenizer, _model
    if _tokenizer is not None:
        return

    try:
        import torch
        from transformers import AutoTokenizer, AutoModelForSequenceClassification
        print(f"Chargement de {_modele_nom}...")
        _tokenizer = AutoTokenizer.from_pretrained(_modele_nom)
        _model = AutoModelForSequenceClassification.from_pretrained(_modele_nom)
        _model.eval()
        print("Modele CamemBERT charge.")
    except Exception as e:
        raise RuntimeError(
            f"Impossible de charger le modèle Transformers : {e}\n"
            "Installez : pip install transformers torch\n"
            "Connexion internet requise pour le premier téléchargement."
        ) from e


def _inferrer(texte: str) -> dict:
    import torch
    with torch.no_grad():
        inputs = _tokenizer(texte, return_tensors="pt", truncation=True, max_length=512)
        logits = _model(**inputs).logits
        scores = torch.softmax(logits, dim=-1)[0]
        pred_idx = scores.argmax().item()
        label = _model.config.id2label[pred_idx]
        score = scores[pred_idx].item()
    return {"label": label, "score": score}


def predire_bert(texte: str) -> dict:
    """
    Prédit le sentiment d'un texte avec CamemBERT.

    Parameters
    ----------
    texte : str

    Returns
    -------
    dict
        ``sentiment``, ``confiance``, ``modele``
    """
    _charger_pipeline()
    result = _inferrer(texte)
    return {
        "sentiment":  _normaliser_label(result["label"]),
        "confiance":  round(result["score"] * 100, 2),
        "modele":     _modele_nom,
    }


def predire_batch_bert(textes: list[str], batch_size: int = 16) -> list[dict]:
    """
    Prédit le sentiment pour une liste de textes (traitement par lots).

    Parameters
    ----------
    textes : list[str]
    batch_size : int

    Returns
    -------
    list[dict]
    """
    import torch
    _charger_pipeline()
    resultats = []
    for i in range(0, len(textes), batch_size):
        batch = textes[i:i + batch_size]
        with torch.no_grad():
            inputs = _tokenizer(
                batch, return_tensors="pt", truncation=True,
                max_length=512, padding=True
            )
            logits = _model(**inputs).logits
            scores = torch.softmax(logits, dim=-1)
            for j in range(len(batch)):
                pred_idx = scores[j].argmax().item()
                label = _model.config.id2label[pred_idx]
                score = scores[j][pred_idx].item()
                resultats.append({
                    "sentiment": _normaliser_label(label),
                    "confiance": round(score * 100, 2),
                    "modele":    _modele_nom,
                })
    return resultats


def evaluer_sur_dataset(chemin_csv: str, colonne_texte: str = "content",
                         colonne_label: str = "label", limite: int = 500) -> dict:
    """
    Évalue le modèle CamemBERT sur un sous-ensemble du dataset.

    Parameters
    ----------
    chemin_csv : str
    colonne_texte : str
    colonne_label : str
    limite : int
        Nombre max d'exemples (pour limiter le temps de calcul).

    Returns
    -------
    dict
        Métriques d'évaluation + fichier JSON généré.
    """
    import pandas as pd
    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

    df = pd.read_csv(chemin_csv).dropna(subset=[colonne_texte]).head(limite)
    textes = df[colonne_texte].astype(str).tolist()

    print(f"Prediction BERT sur {len(textes)} exemples...")
    preds = predire_batch_bert(textes)
    df["pred_bert"] = [p["sentiment"] for p in preds]

    metriques: dict = {"modele": _modele_nom, "nb_exemples": len(textes)}

    if colonne_label in df.columns:
        y_true = df[colonne_label].tolist()
        y_pred = df["pred_bert"].tolist()
        metriques.update({
            "accuracy":  round(accuracy_score(y_true, y_pred), 4),
            "precision": round(precision_score(y_true, y_pred, average="macro", zero_division=0), 4),
            "recall":    round(recall_score(y_true, y_pred, average="macro", zero_division=0), 4),
            "f1_score":  round(f1_score(y_true, y_pred, average="macro", zero_division=0), 4),
        })
        print(f"   Accuracy  : {metriques['accuracy']}")
        print(f"   F1-score  : {metriques['f1_score']}")

    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(metriques, f, ensure_ascii=False, indent=2)
    print(f"Resultats BERT -> {RESULTS_PATH}")

    return metriques


if __name__ == "__main__":
    import sys
    csv = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "Training_Data_Google_Play_re.csv")
    evaluer_sur_dataset(csv)
