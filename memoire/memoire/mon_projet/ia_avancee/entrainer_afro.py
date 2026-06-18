"""
ia_avancee/entrainer_afro.py
Fine-tuning de Davlan/afro-xlmr-base sur le dataset Google Play FR.
Sauvegarde le modele dans mon_projet/models/afro_xlmr_sentiment/

Usage : python ia_avancee/entrainer_afro.py
"""
from __future__ import annotations

import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT          = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_OUT     = os.path.join(ROOT, "models", "afro_xlmr_sentiment")
BASE_MODEL    = "Davlan/afro-xlmr-base"
DATASET_PATH  = os.path.join(ROOT, "Training_Data_Google_Play_re.csv")
NOUCHI_PATH   = os.path.join(ROOT, "nouchi_dataset_enrichi.csv")
CUSTOM_PATH   = os.path.join(ROOT, "custom_train_dataset.csv")
NOUCHI_WEIGHT = 8  # chaque exemple nouchi/custom est répété N fois

LABELS   = ["Negatif", "Neutre", "Positif"]
LABEL2ID = {l: i for i, l in enumerate(LABELS)}
ID2LABEL = {i: l for i, l in enumerate(LABELS)}

MAX_PER_CLASS = 1200
EPOCHS        = 3
BATCH_SIZE    = 8
MAX_LEN       = 128
LR            = 2e-5


def score_to_label(score: float) -> str:
    s = int(score)
    if s <= 2:  return "Negatif"
    if s == 3:  return "Neutre"
    return "Positif"


def main():
    import pandas as pd
    import torch
    from torch.utils.data import Dataset, DataLoader
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import f1_score, accuracy_score, classification_report

    print("=" * 60)
    print("  Fine-tuning AfroXLMR pour SentimentCI")
    print("=" * 60)

    # ── 1. Dataset ────────────────────────────────────────────────
    print(f"\n[1/6] Chargement : {DATASET_PATH}")
    df = pd.read_csv(DATASET_PATH)
    col_t = next(c for c in df.columns if "content" in c.lower() or "text" in c.lower())
    col_s = next(c for c in df.columns if "score" in c.lower() or "rating" in c.lower())
    df = df[[col_t, col_s]].rename(columns={col_t: "texte", col_s: "score"}).dropna()
    df["score"]    = pd.to_numeric(df["score"], errors="coerce")
    df             = df.dropna(subset=["score"])
    df["label"]    = df["score"].apply(score_to_label)
    df["label_id"] = df["label"].map(LABEL2ID)

    # Equilibrage des classes
    parts = [
        df[df["label"] == lbl].sample(min(len(df[df["label"] == lbl]), MAX_PER_CLASS), random_state=42)
        for lbl in LABELS
    ]
    df = pd.concat(parts).sample(frac=1, random_state=42).reset_index(drop=True)

    # ── Fusion dataset nouchi CI (répété NOUCHI_WEIGHT fois) ──────
    if os.path.exists(NOUCHI_PATH):
        df_nouchi = pd.read_csv(NOUCHI_PATH)
        df_nouchi = df_nouchi.rename(columns={"texte": "texte", "label": "label"}).dropna()
        # Normalise les labels
        label_map_nouchi = {"Positif": "Positif", "Négatif": "Negatif", "Neutre": "Neutre",
                            "Negatif": "Negatif", "positif": "Positif", "négatif": "Negatif", "neutre": "Neutre"}
        df_nouchi["label"] = df_nouchi["label"].map(label_map_nouchi)
        df_nouchi = df_nouchi.dropna(subset=["label"])
        df_nouchi["label_id"] = df_nouchi["label"].map(LABEL2ID)
        df_nouchi = df_nouchi.dropna(subset=["label_id"])
        df_nouchi["label_id"] = df_nouchi["label_id"].astype(int)
        # Répéter les exemples nouchi pour qu'ils aient du poids
        df_nouchi_rep = pd.concat([df_nouchi] * NOUCHI_WEIGHT, ignore_index=True)
        df = pd.concat([df, df_nouchi_rep], ignore_index=True).sample(frac=1, random_state=42).reset_index(drop=True)
        print(f"    + {len(df_nouchi)} exemples nouchi × {NOUCHI_WEIGHT} = {len(df_nouchi_rep)} ajoutés")

    # ── Fusion dataset custom uploadé depuis l'app ────────────────
    if os.path.exists(CUSTOM_PATH):
        df_custom = pd.read_csv(CUSTOM_PATH)
        df_custom = df_custom.rename(columns={"texte": "texte", "label": "label"}).dropna()
        label_map_c = {"Positif": "Positif", "Négatif": "Negatif", "Neutre": "Neutre",
                       "Negatif": "Negatif", "positif": "Positif", "négatif": "Negatif", "neutre": "Neutre"}
        df_custom["label"] = df_custom["label"].map(label_map_c)
        df_custom = df_custom.dropna(subset=["label"])
        df_custom["label_id"] = df_custom["label"].map(LABEL2ID)
        df_custom = df_custom.dropna(subset=["label_id"])
        df_custom["label_id"] = df_custom["label_id"].astype(int)
        df_custom_rep = pd.concat([df_custom] * NOUCHI_WEIGHT, ignore_index=True)
        df = pd.concat([df, df_custom_rep], ignore_index=True).sample(frac=1, random_state=42).reset_index(drop=True)
        print(f"    + {len(df_custom)} exemples custom × {NOUCHI_WEIGHT} = {len(df_custom_rep)} ajoutés")

    print(f"    {len(df)} exemples total — {df['label'].value_counts().to_dict()}")

    # ── 2. Split 85/15 ────────────────────────────────────────────
    train_df, test_df = train_test_split(
        df, test_size=0.15, random_state=42, stratify=df["label"]
    )
    print(f"    Train : {len(train_df)}  |  Test : {len(test_df)}")

    # ── 3. Tokenizer ──────────────────────────────────────────────
    print(f"\n[2/6] Tokenizer : {BASE_MODEL}")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    class SentimentDS(Dataset):
        def __init__(self, texts, labels):
            self.enc    = tokenizer(
                texts, truncation=True, max_length=MAX_LEN,
                padding="max_length", return_tensors="pt"
            )
            self.labels = torch.tensor(labels, dtype=torch.long)

        def __len__(self):
            return len(self.labels)

        def __getitem__(self, i):
            return {k: v[i] for k, v in self.enc.items()}, self.labels[i]

    train_ds = SentimentDS(train_df["texte"].tolist(), train_df["label_id"].tolist())
    test_ds  = SentimentDS(test_df["texte"].tolist(),  test_df["label_id"].tolist())
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
    test_loader  = DataLoader(test_ds,  batch_size=BATCH_SIZE)

    # ── 4. Modele ─────────────────────────────────────────────────
    print(f"\n[3/6] Chargement modele base : {BASE_MODEL}")
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL,
        num_labels=3,
        id2label=ID2LABEL,
        label2id=LABEL2ID,
        ignore_mismatched_sizes=True,
    )
    model.to("cpu")
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    print(f"    Parametres : {sum(p.numel() for p in model.parameters()):,}")

    # ── 5. Entrainement ───────────────────────────────────────────
    print(f"\n[4/6] Entrainement ({EPOCHS} epochs, batch={BATCH_SIZE}, lr={LR})")
    best_f1 = 0.0
    metrics_history = []

    for epoch in range(EPOCHS):
        model.train()
        total_loss = 0.0
        t0 = time.time()

        for idx, (inputs, labels) in enumerate(train_loader):
            inputs   = {k: v.to("cpu") for k, v in inputs.items()}
            labels   = labels.to("cpu")
            optimizer.zero_grad()
            out      = model(**inputs, labels=labels)
            out.loss.backward()
            optimizer.step()
            total_loss += out.loss.item()

            if (idx + 1) % 30 == 0:
                print(f"    Epoch {epoch+1}/{EPOCHS}  step {idx+1}/{len(train_loader)}"
                      f"  loss={out.loss.item():.4f}")

        # Evaluation
        model.eval()
        all_preds, all_true = [], []
        with torch.no_grad():
            for inputs, labels in test_loader:
                inputs = {k: v.to("cpu") for k, v in inputs.items()}
                preds  = model(**inputs).logits.argmax(dim=-1).numpy()
                all_preds.extend(preds)
                all_true.extend(labels.numpy())

        acc = accuracy_score(all_true, all_preds)
        f1  = f1_score(all_true, all_preds, average="macro", zero_division=0)
        elapsed = time.time() - t0
        print(f"\n  >> Epoch {epoch+1}/{EPOCHS}"
              f"  loss={total_loss/len(train_loader):.4f}"
              f"  acc={acc:.4f}  f1={f1:.4f}  ({elapsed:.0f}s)\n")
        metrics_history.append({"epoch": epoch+1, "loss": round(total_loss/len(train_loader), 4),
                                 "accuracy": round(acc, 4), "f1_macro": round(f1, 4)})
        if f1 > best_f1:
            best_f1 = f1

    # ── 6. Rapport final ──────────────────────────────────────────
    print("\n[5/6] Rapport de classification final :")
    labels_names = [ID2LABEL[i] for i in sorted(ID2LABEL)]
    print(classification_report(all_true, all_preds, target_names=labels_names, zero_division=0))

    # ── 7. Sauvegarde ─────────────────────────────────────────────
    print(f"[6/6] Sauvegarde -> {MODEL_OUT}")
    os.makedirs(MODEL_OUT, exist_ok=True)
    model.save_pretrained(MODEL_OUT)
    tokenizer.save_pretrained(MODEL_OUT)

    final_metrics = {
        "base_model":  BASE_MODEL,
        "accuracy":    round(acc, 4),
        "f1_macro":    round(f1, 4),
        "best_f1":     round(best_f1, 4),
        "nb_train":    len(train_df),
        "nb_test":     len(test_df),
        "epochs":      EPOCHS,
        "history":     metrics_history,
    }
    with open(os.path.join(MODEL_OUT, "metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(final_metrics, fh, ensure_ascii=False, indent=2)

    print("\n" + "=" * 60)
    print(f"  Terminé ! Accuracy={acc:.4f}  F1={f1:.4f}")
    print(f"  Modele -> {MODEL_OUT}")
    print("=" * 60)
    return final_metrics


if __name__ == "__main__":
    main()
