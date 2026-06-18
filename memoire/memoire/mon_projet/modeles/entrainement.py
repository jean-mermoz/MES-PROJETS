"""
modeles/entrainement.py
Script d'entraînement complet : comparaison de 3 modèles ML, sélection du
meilleur selon le F1-score macro et sauvegarde des artefacts.

Usage :
    python modeles/entrainement.py
"""

from __future__ import annotations

import json
import os
import pickle
import sys
import time
import warnings

# Forcer UTF-8 pour la console Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.base import clone
from sklearn.svm import LinearSVC
from sklearn.feature_extraction.text import TfidfVectorizer

warnings.filterwarnings("ignore")

# Chemin racine du projet (remonte d'un niveau depuis modeles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from nlp.nettoyage import nettoyer_texte

# ── Constantes ────────────────────────────────────────────────────────────────
DATASET_PATH  = os.path.join(ROOT, "Training_Data_Google_Play_re.csv")
MODEL_PATH    = os.path.join(ROOT, "modele_sentiment.pkl")
VECT_PATH     = os.path.join(ROOT, "vectorizer.pkl")
RESULTS_PATH  = os.path.join(ROOT, "resultats_modeles.json")
FEAT_IMP_PATH = os.path.join(ROOT, "feature_importance.json")
CV_PATH       = os.path.join(ROOT, "cv_scores.json")


def _score_vers_label(score: int) -> str:
    if score <= 2:
        return "Negatif"
    if score == 3:
        return "Neutre"
    return "Positif"


def charger_dataset(chemin: str) -> pd.DataFrame:
    print(f"\n📂  Chargement du dataset : {chemin}")
    df = pd.read_csv(chemin)

    # Colonnes flexibles
    col_texte = next((c for c in df.columns if "content" in c.lower() or "text" in c.lower()), None)
    col_score = next((c for c in df.columns if "score" in c.lower() or "rating" in c.lower()), None)

    if col_texte is None or col_score is None:
        raise ValueError(
            f"Colonnes 'content'/'text' ou 'score'/'rating' introuvables.\n"
            f"Colonnes disponibles : {list(df.columns)}"
        )

    df = df[[col_texte, col_score]].rename(columns={col_texte: "texte", col_score: "score"})
    df = df.dropna()
    df["score"]  = pd.to_numeric(df["score"], errors="coerce")
    df = df.dropna(subset=["score"])
    df["score"]  = df["score"].astype(int).clip(1, 5)
    df["label"]  = df["score"].apply(_score_vers_label)

    print(f"   ✅  {len(df):,} avis chargés")
    print(f"   Distribution : {df['label'].value_counts().to_dict()}")
    return df


def preparer_features(df: pd.DataFrame):
    print("\n🔧  Nettoyage NLP en cours…")
    df["texte_propre"] = df["texte"].apply(nettoyer_texte)
    df = df[df["texte_propre"].str.strip() != ""]

    print("📐  Vectorisation TF-IDF (max_features=10 000, ngram 1-2)…")
    vectorizer = TfidfVectorizer(max_features=10_000, ngram_range=(1, 2))
    X = vectorizer.fit_transform(df["texte_propre"])
    y = np.array(df["label"].tolist())
    return X, y, vectorizer


def evaluer_modele(nom: str, clf, X_train, X_test, y_train, y_test) -> dict:
    t0 = time.time()
    clf.fit(X_train, y_train)
    duree = round(time.time() - t0, 2)

    y_pred   = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average="macro", zero_division=0)
    recall    = recall_score(y_test, y_pred, average="macro", zero_division=0)
    f1        = f1_score(y_test, y_pred, average="macro", zero_division=0)
    cm        = confusion_matrix(y_test, y_pred).tolist()

    print(f"\n{'─'*50}")
    print(f"  Modèle : {nom}")
    print(f"{'─'*50}")
    print(f"  Accuracy  : {accuracy:.4f}")
    print(f"  Precision : {precision:.4f}")
    print(f"  Recall    : {recall:.4f}")
    print(f"  F1-score  : {f1:.4f}")
    print(f"  Durée     : {duree}s")
    print(f"\n{classification_report(y_test, y_pred, zero_division=0)}")

    return {
        "nom":           nom,
        "accuracy":      round(accuracy, 4),
        "precision":     round(precision, 4),
        "recall":        round(recall, 4),
        "f1_score":      round(f1, 4),
        "duree_sec":     duree,
        "matrice_conf":  cm,
        "modele_objet":  clf,
    }


def entrainer():
    # 1 – Chargement
    df = charger_dataset(DATASET_PATH)

    # 2 – Features
    X, y, vectorizer = preparer_features(df)

    # 3 – Split 80/20
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\n📊  Train : {X_train.shape[0]:,}  |  Test : {X_test.shape[0]:,}")

    # 4 – Définition des modèles
    # LinearSVC enveloppé dans CalibratedClassifierCV pour obtenir
    # de vraies probabilités via predict_proba (calibration isotonique)
    modeles = [
        ("Régression Logistique",
         LogisticRegression(max_iter=1000, random_state=42, C=1.0, class_weight="balanced")),
        ("SVM Linéaire",
         CalibratedClassifierCV(
             LinearSVC(max_iter=2000, random_state=42, C=1.0, class_weight="balanced"),
             cv=5, method="isotonic"
         )),
        ("Random Forest",
         RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1, class_weight="balanced")),
    ]

    # 5 – Entraînement et évaluation
    resultats = []
    for nom, clf in modeles:
        res = evaluer_modele(nom, clf, X_train, X_test, y_train, y_test)
        resultats.append(res)

    # 6 – Sélection du meilleur modèle
    meilleur = max(resultats, key=lambda r: r["f1_score"])
    print(f"\n🏆  Meilleur modèle : {meilleur['nom']}  (F1 = {meilleur['f1_score']})")

    # 7 – Sauvegarde artefacts
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(meilleur["modele_objet"], f)
    with open(VECT_PATH, "wb") as f:
        pickle.dump(vectorizer, f)
    print(f"💾  Modèle sauvegardé → {MODEL_PATH}")
    print(f"💾  Vectorizer sauvegardé → {VECT_PATH}")

    # 8 – Cross-validation (5 folds, sur données d'entraînement uniquement)
    print("\n🔁  Cross-validation (5-fold, F1-macro) en cours…")
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    vocab = vectorizer.get_feature_names_out()
    cv_data = []
    for nom, clf_orig in modeles:
        print(f"   CV → {nom}…")
        try:
            cv_scores = cross_val_score(
                clone(clf_orig), X_train, y_train,
                cv=skf, scoring="f1_macro", n_jobs=1
            )
            cv_data.append({
                "nom":          nom,
                "cv_f1_scores": [round(s, 4) for s in cv_scores.tolist()],
                "cv_f1_mean":   round(float(cv_scores.mean()), 4),
                "cv_f1_std":    round(float(cv_scores.std()), 4),
            })
            print(f"      F1 moyen : {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
        except Exception as e:
            cv_data.append({"nom": nom, "erreur": str(e)})

    with open(CV_PATH, "w", encoding="utf-8") as f:
        json.dump(cv_data, f, ensure_ascii=False, indent=2)
    print(f"📄  CV → {CV_PATH}")

    # 9 – Feature importance (top 20 mots par classe)
    print("\n🔑  Extraction des features importantes…")
    feat_imp_data = {}
    classes_labels = sorted(set(y_train))

    for res in resultats:
        nom = res["nom"]
        clf = res["modele_objet"]
        entry = {}
        try:
            coef = None
            if hasattr(clf, "coef_"):
                coef = clf.coef_
            elif hasattr(clf, "calibrated_classifiers_"):
                # CalibratedClassifierCV → moyenne des coefs sur les folds
                coefs = [c.estimator.coef_ for c in clf.calibrated_classifiers_]
                coef = np.mean(coefs, axis=0)

            if coef is not None:
                for i, cls in enumerate(clf.classes_):
                    idx_top  = coef[i].argsort()[-20:][::-1]
                    idx_bot  = coef[i].argsort()[:10]
                    entry[cls] = {
                        "top_positif": [
                            {"mot": vocab[j], "score": round(float(coef[i][j]), 4)}
                            for j in idx_top
                        ],
                        "top_negatif": [
                            {"mot": vocab[j], "score": round(float(coef[i][j]), 4)}
                            for j in idx_bot
                        ],
                    }
            elif hasattr(clf, "feature_importances_"):
                fi = clf.feature_importances_
                top_idx = fi.argsort()[-30:][::-1]
                entry["global"] = [
                    {"mot": vocab[j], "score": round(float(fi[j]), 6)}
                    for j in top_idx
                ]
        except Exception as e:
            entry["erreur"] = str(e)

        feat_imp_data[nom] = entry

    with open(FEAT_IMP_PATH, "w", encoding="utf-8") as f:
        json.dump(feat_imp_data, f, ensure_ascii=False, indent=2)
    print(f"📄  Feature importance → {FEAT_IMP_PATH}")

    # 10 – JSON des résultats
    resultats_json = [
        {k: v for k, v in r.items() if k != "modele_objet"}
        for r in resultats
    ]
    resultats_json.append({"meilleur_modele": meilleur["nom"]})

    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(resultats_json, f, ensure_ascii=False, indent=2)
    print(f"📄  Résultats → {RESULTS_PATH}")

    return resultats


if __name__ == "__main__":
    entrainer()
