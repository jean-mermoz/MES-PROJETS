from modeles.prediction import predire_un_avis
from ia_avancee.afro_sentiment import predire_afro

cas = [
    ("Produit gate a l arrivee.",         "Negatif",  "SVM/Afro"),
    ("On m a vendu reve seulement.",       "Negatif",  "SVM"),
    ("Le produit chauffe trop vite.",      "Negatif",  "SVM"),
    ("C est frais, je vais revenir.",      "Positif",  "SVM"),
    ("On sent le serieux derriere.",       "Positif",  "SVM"),
    ("Ca vaut son prix.",                  "Positif",  "SVM"),
]

print(f"{'Texte':<40} {'Attendu':>10} {'Obtenu':>10} {'OK':>4}")
print("-" * 70)
for texte, attendu, modele in cas:
    r = predire_un_avis(texte)
    obtenu = r["sentiment"]
    ok = "OK" if attendu.lower() in obtenu.lower() else "ERREUR"
    print(f"{texte:<40} {attendu:>10} {obtenu:>10} {ok:>4}  ({r['score_confiance']}%)")
