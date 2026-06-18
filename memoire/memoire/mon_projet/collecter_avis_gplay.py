"""
Collecte d'avis Google Play depuis des applications ivoiriennes.
Produit deux fichiers :
  - avis_bruts.csv       : toutes les données (note, date, app, texte)
  - nouchi_nouveaux.csv  : format texte,label prêt à fusionner avec nouchi_dataset.csv
"""

import csv
import os
import sys
import time
import re
from datetime import datetime

# Force UTF-8 sur la sortie console Windows
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from google_play_scraper import reviews, Sort

# ---------------------------------------------------------------------------
# Applications ivoiriennes / africaines ciblées
# ---------------------------------------------------------------------------
APPS = [
    # Finance mobile
    {"id": "com.orange.orangemoney.ci",     "nom": "Orange Money CI"},
    {"id": "com.wave.mobileapp",            "nom": "Wave"},
    {"id": "com.mtn.momo",                  "nom": "MTN MoMo"},
    {"id": "com.moov.africa",               "nom": "Moov Money"},
    {"id": "com.cinetpay.app",              "nom": "CinetPay"},
    # E-commerce / livraison
    {"id": "com.jumia.android",             "nom": "Jumia"},
    {"id": "com.glovo",                     "nom": "Glovo CI"},
    # Transport / mobilité
    {"id": "com.yango.driver",              "nom": "Yango"},
    {"id": "africa.gg.zem",                 "nom": "Zem"},
    # Télécom
    {"id": "com.orange.ci.myorange",        "nom": "Mon Orange CI"},
    {"id": "com.mtn.ci.myapp",              "nom": "Mon MTN CI"},
    # Banques CI
    {"id": "com.bicici.mobile",             "nom": "BICICI Mobile"},
    {"id": "ci.sgbci.mobile",               "nom": "SGBCI Mobile"},
    {"id": "com.ecobank.mobile",            "nom": "Ecobank Mobile"},
]

# Nombre max d'avis à collecter par application
AVIS_PAR_APP = 200

# Dossier de sortie
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Mots-clés nouchi / français ivoirien pour filtrer les avis intéressants
# ---------------------------------------------------------------------------
NOUCHI_PATTERNS = re.compile(
    r"\b(gâté|enjaillé|carrés?|forts?|doux|béton|waouh|galère|fatigue|"
    r"on\s+est\s+ensemble|je\s+valide|c.est\s+propre|c.est\s+chic|"
    r"ça\s+chauffe|y\s+a\s+problème|c.est\s+pas\s+fort|même|hein|"
    r"là\s+bas|les\s+gens\s+là|eux\s+là|vraiment\s+deh|"
    r"franchement|gbê|dja|wari|mouvement|go\s+là|"
    r"c.est\s+grave|trop\s+fort|trop\s+bien|c.est\s+lent\s+là|"
    r"ça\s+saoule|ça\s+énerve|sérieux\s+là|vraiment\s+là)\b",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Étiquetage automatique par note étoiles
# ---------------------------------------------------------------------------
def note_vers_label(note: int) -> str:
    if note >= 4:
        return "Positif"
    if note == 3:
        return "Neutre"
    return "Négatif"


def nettoyer_texte(texte: str) -> str:
    texte = texte.strip()
    # Supprime les sauts de ligne multiples
    texte = re.sub(r"\n+", " ", texte)
    # Supprime les espaces multiples
    texte = re.sub(r"\s{2,}", " ", texte)
    return texte


# ---------------------------------------------------------------------------
# Collecte principale
# ---------------------------------------------------------------------------
def collecter():
    bruts = []
    nouchi = []
    vus = set()

    for app in APPS:
        print(f"\n[{app['nom']}] Collecte en cours...")
        try:
            result, _ = reviews(
                app["id"],
                lang="fr",
                country="ci",
                sort=Sort.NEWEST,
                count=AVIS_PAR_APP,
            )
        except Exception as e:
            # Certaines apps n'ont pas de version CI — on essaie sans pays
            print(f"  ↳ Version CI introuvable, tentative globale... ({e})")
            try:
                result, _ = reviews(
                    app["id"],
                    lang="fr",
                    country="fr",
                    sort=Sort.NEWEST,
                    count=AVIS_PAR_APP,
                )
            except Exception as e2:
                print(f"  ✗ Échec total : {e2}")
                continue

        collectes = 0
        for r in result:
            texte = nettoyer_texte(r.get("content", ""))
            if not texte or len(texte) < 10:
                continue
            if texte in vus:
                continue
            vus.add(texte)

            note = r.get("score", 3)
            label = note_vers_label(note)
            date = r.get("at", datetime.now()).strftime("%Y-%m-%d") if r.get("at") else ""

            bruts.append({
                "app": app["nom"],
                "note": note,
                "label": label,
                "date": date,
                "texte": texte,
            })

            # On garde dans le dataset nouchi :
            # - tous les avis qui contiennent du nouchi détecté
            # - ou un échantillon équilibré des autres
            if NOUCHI_PATTERNS.search(texte):
                nouchi.append({"texte": texte, "label": label, "source": "gplay_nouchi"})
            else:
                # On prend quand même un avis sur 3 pour enrichir le dataset général
                if collectes % 3 == 0:
                    nouchi.append({"texte": texte, "label": label, "source": "gplay_fr"})

            collectes += 1

        print(f"  ✓ {collectes} avis collectés ({len([x for x in nouchi if x.get('source','').startswith('gplay')])} retenus)")
        time.sleep(1.5)  # Pause entre chaque app pour éviter le rate-limiting

    return bruts, nouchi


# ---------------------------------------------------------------------------
# Sauvegarde
# ---------------------------------------------------------------------------
def sauvegarder(bruts, nouchi):
    # Fichier brut complet
    path_bruts = os.path.join(OUTPUT_DIR, "avis_bruts.csv")
    with open(path_bruts, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["app", "note", "label", "date", "texte"])
        writer.writeheader()
        writer.writerows(bruts)
    print(f"\n✓ {len(bruts)} avis bruts → {path_bruts}")

    # Dataset pour entraînement (format nouchi_dataset.csv)
    path_nouchi = os.path.join(OUTPUT_DIR, "nouchi_nouveaux.csv")
    with open(path_nouchi, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["texte", "label"])
        writer.writeheader()
        for row in nouchi:
            writer.writerow({"texte": row["texte"], "label": row["label"]})
    print(f"✓ {len(nouchi)} avis pour dataset → {path_nouchi}")

    # Statistiques
    from collections import Counter
    stats_label = Counter(r["label"] for r in nouchi)
    stats_nouchi = sum(1 for r in nouchi if r.get("source") == "gplay_nouchi")
    print(f"\n--- Distribution ---")
    for label, count in sorted(stats_label.items()):
        print(f"  {label:10s}: {count}")
    print(f"  Avis avec nouchi détecté : {stats_nouchi}")


def fusionner_avec_existant():
    """Fusionne nouchi_nouveaux.csv avec nouchi_dataset.csv existant."""
    path_existant = os.path.join(OUTPUT_DIR, "nouchi_dataset.csv")
    path_nouveaux = os.path.join(OUTPUT_DIR, "nouchi_nouveaux.csv")
    path_fusionne = os.path.join(OUTPUT_DIR, "nouchi_dataset_enrichi.csv")

    if not os.path.exists(path_nouveaux):
        print("Aucun fichier nouchi_nouveaux.csv trouvé.")
        return

    lignes_existantes = set()
    existant = []
    if os.path.exists(path_existant):
        with open(path_existant, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                t = row.get("texte", "").strip()
                if t and t not in lignes_existantes:
                    existant.append({"texte": t, "label": row.get("label", "")})
                    lignes_existantes.add(t)

    nouveaux = []
    with open(path_nouveaux, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            t = row.get("texte", "").strip()
            if t and t not in lignes_existantes:
                nouveaux.append({"texte": t, "label": row.get("label", "")})
                lignes_existantes.add(t)

    total = existant + nouveaux
    with open(path_fusionne, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["texte", "label"])
        writer.writeheader()
        writer.writerows(total)

    print(f"\n✓ Dataset fusionné : {len(existant)} existants + {len(nouveaux)} nouveaux = {len(total)} total")
    print(f"  → {path_fusionne}")


# ---------------------------------------------------------------------------
# Point d'entrée
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("SentimentCI — Collecte avis Google Play ivoiriens")
    print("=" * 60)

    bruts, nouchi = collecter()

    if not bruts:
        print("\n⚠ Aucun avis collecté. Vérifiez votre connexion internet.")
    else:
        sauvegarder(bruts, nouchi)
        fusionner_avec_existant()
        print("\nTerminé. Vérifiez nouchi_dataset_enrichi.csv avant de relancer l'entraînement.")
