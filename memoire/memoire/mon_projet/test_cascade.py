import urllib.request, json

def tester(texte, label):
    data = json.dumps({"texte": texte, "modele": "auto"}).encode()
    req = urllib.request.Request(
        "http://127.0.0.1:8000/analyser", data=data,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req) as r:
        res = json.loads(r.read())
    print(f"[{label}]")
    print(f"  Texte    : {texte[:60]}")
    print(f"  Sentiment: {res['sentiment']} ({res['confiance']}%)")
    print(f"  Modele   : {res['modele']}")
    print()

tester("Ce produit est nul, je suis tres decu, jamais plus!", "NEGATIF FR")
tester("Livraison rapide, excellent produit, je recommande!", "POSITIF FR")
tester("Ca fatigue vraiment, c est pas fort du tout", "NOUCHI NEG")
tester("Ils sont forts meme, gated franchement!", "NOUCHI POS")
tester("Correct mais un peu long", "NEUTRE")
