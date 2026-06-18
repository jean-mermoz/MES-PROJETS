from modeles.prediction import predire_un_avis

cas = [
    "Le delai de livraison a ete respecte.",
    "Je n ai rencontre aucun probleme majeur.",
    "Pas de probleme avec la commande.",
    "Sans aucun probleme, tres satisfait.",
    "Livraison rapide, rien a redire.",
]
for t in cas:
    r = predire_un_avis(t)
    print(f"{r['sentiment']:10} ({r['score_confiance']}%) — {t}")
