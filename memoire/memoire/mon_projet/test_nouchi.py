import sys
sys.path.insert(0, '.')
from ia_avancee.afro_sentiment import predire_afro

tests = [
    ("C'est gâté, je valide.",              "Positif"),
    ("Franchement c'était enjaillé.",        "Positif"),
    ("Les gens là sont carrés.",             "Positif"),
    ("Y a rien à dire, c'est propre.",       "Positif"),
    ("Ça chauffe ! Très bon travail.",       "Positif"),
    ("Eux là, ils sont forts même.",         "Positif"),
    ("Ça fatigue vraiment ce service.",      "Négatif"),
    ("Y a problème là c'est inacceptable.",  "Négatif"),
    ("C'est pas fort du tout.",              "Négatif"),
    ("Pas mal, mais peut mieux faire.",      "Neutre"),
    ("Bon accueil mais service un peu lent.","Neutre"),
]

print(f"{'Attendu':12} {'Résultat':12} {'Conf':6}  Texte")
print("-" * 80)
ok = 0
for texte, attendu in tests:
    r = predire_afro(texte)
    correct = "OK" if r["sentiment"] == attendu else "XX"
    if r["sentiment"] == attendu: ok += 1
    print(f"{attendu:12} {r['sentiment']:12} {r['confiance']:5.1f}%  {correct}  {texte}")

print(f"\nScore : {ok}/{len(tests)}")
