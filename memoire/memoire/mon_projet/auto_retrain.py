"""
auto_retrain.py
Pipeline complet : collecte Google Play → fusion dataset → réentraînement SVM.

Usage :
    python auto_retrain.py                  # collecte + réentraîne
    python auto_retrain.py --sans-collecte  # réentraîne sans recollecte
    python auto_retrain.py --redemarrer-api # redémarre l'API après entraînement (port 8004)
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.abspath(__file__))
PYTHON = sys.executable

DATASET_PRINCIPAL = os.path.join(ROOT, "Training_Data_Google_Play_re.csv")
AVIS_BRUTS        = os.path.join(ROOT, "avis_bruts.csv")
DATASET_BACKUP    = os.path.join(ROOT, "Training_Data_Google_Play_re.backup.csv")


# ── Étape 1 : collecte ───────────────────────────────────────────────────────

def collecter():
    print("\n" + "="*60)
    print("  ÉTAPE 1 — Collecte Google Play")
    print("="*60)
    script = os.path.join(ROOT, "collecter_avis_gplay.py")
    ret = subprocess.run([PYTHON, script], cwd=ROOT)
    if ret.returncode != 0:
        print("\n⚠  La collecte a échoué ou a été interrompue.")
        print("   → On continue avec les données existantes.")
    else:
        print("\n✅  Collecte terminée.")


# ── Étape 2 : fusion dans le dataset principal ───────────────────────────────

def fusionner():
    print("\n" + "="*60)
    print("  ÉTAPE 2 — Fusion dans le dataset principal")
    print("="*60)

    if not os.path.exists(AVIS_BRUTS):
        print("   Aucun fichier avis_bruts.csv trouvé — fusion ignorée.")
        return

    # Sauvegarde avant modification
    if os.path.exists(DATASET_PRINCIPAL):
        df_existant = pd.read_csv(DATASET_PRINCIPAL)
        df_existant.to_csv(DATASET_BACKUP, index=False, encoding="utf-8")
        print(f"   💾  Backup → {DATASET_BACKUP}")
        textes_existants = set(df_existant["content"].dropna().str.strip().tolist())
    else:
        df_existant = pd.DataFrame(columns=["content", "score"])
        textes_existants = set()

    # Lecture des nouveaux avis (colonnes : app, note, label, date, texte)
    df_nouveaux = pd.read_csv(AVIS_BRUTS)
    df_nouveaux["texte"] = df_nouveaux["texte"].astype(str).str.strip()
    df_nouveaux = df_nouveaux[df_nouveaux["texte"].str.len() >= 5]

    # Dédoublonnage
    df_nouveaux = df_nouveaux[~df_nouveaux["texte"].isin(textes_existants)]

    if df_nouveaux.empty:
        print("   Aucun nouvel avis à ajouter (tous déjà présents).")
        return

    # ── Pseudo-étiquetage : le modèle lit le texte et décide le label ──────────
    # On n'utilise PAS les étoiles : certains utilisateurs ne comprennent pas
    # leur signification et mettent 1 étoile avec un texte positif (ou inverse).
    # Le modèle SVM déjà entraîné prédit depuis le texte réel, avec un seuil
    # de confiance à 70% — en dessous, l'avis est ignoré plutôt que mal étiqueté.
    print("   🤖  Pseudo-étiquetage par le modèle (lecture du texte, pas des étoiles)...")
    sys.path.insert(0, ROOT)
    from modeles.prediction import predire_un_avis

    SEUIL_CONFIANCE = 70.0
    retenus = []
    ignores = 0

    for _, row in df_nouveaux.iterrows():
        texte = row["texte"]
        res = predire_un_avis(texte)
        confiance = res.get("score_confiance") or 0
        if confiance >= SEUIL_CONFIANCE:
            # Convertit le label texte en score numérique pour compatibilité dataset
            label_texte = res["sentiment"]
            score = 5 if "positif" in label_texte.lower() else (3 if "neutre" in label_texte.lower() else 1)
            retenus.append({"content": texte, "score": score})
        else:
            ignores += 1

    print(f"   ✅  {len(retenus):,} avis retenus (confiance ≥ {SEUIL_CONFIANCE}%)")
    print(f"   ⏭   {ignores:,} avis ignorés (modèle hésitant — mieux vaut ne pas les inclure)")

    if not retenus:
        print("   Aucun avis retenu après filtrage — fusion annulée.")
        return

    df_retenus = pd.DataFrame(retenus)
    dist = df_retenus["score"].map({5: "Positif", 3: "Neutre", 1: "Négatif"}).value_counts().to_dict()

    df_fusion = pd.concat([df_existant, df_retenus], ignore_index=True)
    df_fusion.to_csv(DATASET_PRINCIPAL, index=False, encoding="utf-8")

    print(f"   Distribution ajoutée : {dist}")
    print(f"   Total dataset : {len(df_fusion):,} avis")


# ── Étape 3 : réentraînement ─────────────────────────────────────────────────

def entrainer():
    print("\n" + "="*60)
    print("  ÉTAPE 3 — Réentraînement du modèle SVM")
    print("="*60)
    script = os.path.join(ROOT, "modeles", "entrainement.py")
    ret = subprocess.run([PYTHON, script], cwd=ROOT)
    if ret.returncode != 0:
        print("\n❌  L'entraînement a échoué.")
        print("   → Restauration du backup du dataset...")
        if os.path.exists(DATASET_BACKUP):
            import shutil
            shutil.copy(DATASET_BACKUP, DATASET_PRINCIPAL)
            print("   ✅  Dataset restauré.")
        sys.exit(1)
    print("\n✅  Modèle réentraîné et sauvegardé.")


# ── Étape 4 (optionnelle) : redémarrer l'API ────────────────────────────────

def redemarrer_api():
    print("\n" + "="*60)
    print("  ÉTAPE 4 — Redémarrage de l'API (port 8004)")
    print("="*60)
    import signal

    # Tue le processus uvicorn qui écoute sur 8004
    try:
        result = subprocess.run(
            ["netstat", "-ano"],
            capture_output=True, text=True
        )
        pid = None
        for line in result.stdout.splitlines():
            if ":8004" in line and "LISTENING" in line:
                pid = int(line.strip().split()[-1])
                break

        if pid:
            subprocess.run(["taskkill", "/F", "/PID", str(pid)], check=False)
            print(f"   ✅  Ancien processus uvicorn (PID {pid}) arrêté.")
            time.sleep(2)
        else:
            print("   ℹ  Aucun processus uvicorn trouvé sur 8004.")
    except Exception as e:
        print(f"   ⚠  Impossible d'arrêter l'ancien processus : {e}")

    # Relance
    api_dir = os.path.join(ROOT)
    subprocess.Popen(
        [PYTHON, "-m", "uvicorn", "api.app:app", "--reload", "--port", "8004"],
        cwd=api_dir,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0,
    )
    time.sleep(4)
    print("   ✅  API redémarrée sur http://localhost:8004")
    print("   ℹ  Le nouveau modèle est maintenant actif.")


# ── Rapport final ─────────────────────────────────────────────────────────────

def rapport():
    import json
    results_path = os.path.join(ROOT, "resultats_modeles.json")
    if not os.path.exists(results_path):
        return
    with open(results_path, encoding="utf-8") as f:
        data = json.load(f)
    print("\n" + "="*60)
    print("  RAPPORT — Performances du nouveau modèle")
    print("="*60)
    for entry in data:
        if "meilleur_modele" in entry:
            print(f"  🏆  Meilleur modèle : {entry['meilleur_modele']}")
        elif "nom" in entry:
            print(f"  {entry['nom']:<25} F1={entry.get('f1_score','?')}  Accuracy={entry.get('accuracy','?')}")


# ── Point d'entrée ────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="SentimentCI — Pipeline auto-réentraînement")
    parser.add_argument("--sans-collecte",   action="store_true", help="Ignore la collecte Google Play")
    parser.add_argument("--redemarrer-api",  action="store_true", help="Redémarre l'API après entraînement")
    args = parser.parse_args()

    debut = time.time()
    print("\n" + "="*60)
    print("  SentimentCI — Pipeline Auto-Réentraînement")
    print("="*60)

    if not args.sans_collecte:
        collecter()

    fusionner()
    entrainer()
    rapport()

    if args.redemarrer_api:
        redemarrer_api()
    else:
        print("\n💡  Pour activer le nouveau modèle maintenant :")
        print("    → Relancez l'API : python -m uvicorn api.app:app --reload --port 8004")
        print("    → Ou utilisez : python auto_retrain.py --redemarrer-api")

    duree = round(time.time() - debut, 1)
    print(f"\n✅  Pipeline terminé en {duree}s\n")


if __name__ == "__main__":
    main()
