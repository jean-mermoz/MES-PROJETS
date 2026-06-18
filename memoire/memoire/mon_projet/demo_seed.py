"""
demo_seed.py — Crée un compte démo complet pour SentimentCI
Usage : python demo_seed.py
Compte créé : demo@sentimentci.ci / Demo1234!
"""
import sys, os, requests, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BASE = "http://localhost:8004"

DEMO_EMAIL    = "demo@sentimentci.ci"
DEMO_PASSWORD = "Demo1234!"
DEMO_NOM      = "Utilisateur Demo"
DEMO_ORG      = "Boutique Demo CI"

AVIS_DEMO = [
    # Positifs
    "Livraison très rapide, je suis vraiment satisfait du service !",
    "Produit de très bonne qualité, je recommande vivement cette boutique.",
    "Excellent rapport qualité-prix, commande bien emballée et livrée à temps.",
    "Service client réactif et professionnel, je reviendrai sans hésiter.",
    "Très bon produit, conforme à la description. Expédition rapide.",
    "Parfait ! Produit reçu en bon état, vendeur sérieux et rapide.",
    "Je suis très contente de mon achat, qualité irréprochable.",
    "Commande reçue rapidement, emballage soigné. Très satisfait.",
    "Produit exact comme sur la photo, livraison en 2 jours. Top !",
    "Excellent ! Je recommande cette boutique à tous mes amis.",
    "Très belle qualité, le produit dépasse mes attentes.",
    "Service impeccable, je suis cliente fidèle depuis 2 ans.",
    "Produit bien reçu, correspond parfaitement à la description.",
    "Livraison express, produit en parfait état. Merci !",
    "Super boutique, prix compétitifs et qualité au rendez-vous.",
    "Mon enfant adore le produit, c'est un cadeau parfait.",
    "Très bonne expérience d'achat, je recommande sans réserve.",
    "Produit solide et bien finit, je suis satisfait à 100%.",
    "Excellent service après-vente, problème résolu en 24h.",
    "Commande bien emballée, produit conforme. Très bien.",
    # Négatifs
    "Délai de livraison beaucoup trop long, 3 semaines d'attente !",
    "Produit cassé à la réception, très déçu de cet achat.",
    "Mauvaise qualité, le produit s'est détérioré après 2 semaines.",
    "Service client inexistant, impossible de les joindre par téléphone.",
    "Prix trop cher pour une qualité aussi médiocre, je ne recommande pas.",
    "Produit non conforme à la description, arnaque totale !",
    "Retard de livraison sans aucune explication, inadmissible.",
    "Très déçu, le produit ne correspond pas aux photos.",
    "Emballage abîmé, produit endommagé, remboursement refusé.",
    "Qualité très mauvaise, ça ne vaut vraiment pas le prix demandé.",
    # Neutres
    "Produit correct, rien d'exceptionnel mais fait le travail.",
    "Livraison dans les délais, produit moyen pour le prix.",
    "Commande reçue, produit conforme mais sans plus.",
    "Acceptable, je m'attendais à mieux pour ce tarif.",
    "Produit basique mais fonctionnel, livraison normale.",
]


def creer_ou_login():
    # Tentative d'inscription
    r = requests.post(f"{BASE}/auth/register", json={
        "nom": DEMO_NOM,
        "email": DEMO_EMAIL,
        "password": DEMO_PASSWORD,
    })
    if r.status_code == 200:
        data = r.json()
        print(f"  Compte cree : {DEMO_EMAIL}")
        token = data.get("access_token") or data.get("token")
        user  = data.get("user") or {}
        # Si l'inscription crée aussi l'org automatiquement
        if data.get("organisation"):
            user["org_id"] = data["organisation"].get("id")
        return token, user

    # Déjà existant → login
    r = requests.post(f"{BASE}/auth/login", json={
        "email": DEMO_EMAIL,
        "password": DEMO_PASSWORD,
    })
    if r.status_code != 200:
        print(f"ERREUR login : {r.text}")
        sys.exit(1)
    data = r.json()
    print(f"  Compte existant reconnecte : {DEMO_EMAIL}")
    token = data.get("access_token") or data.get("token")
    return token, data.get("user") or {}


def creer_ou_recup_org(token, user):
    headers = {"Authorization": f"Bearer {token}"}
    if user.get("org_id"):
        r = requests.get(f"{BASE}/organisations/me", headers=headers)
        org = r.json()
        print(f"  Organisation existante : {org.get('nom')}")
        return org

    r = requests.post(f"{BASE}/organisations", json={"nom": DEMO_ORG}, headers=headers)
    if r.status_code != 200:
        print(f"ERREUR org : {r.text}")
        sys.exit(1)
    org = r.json()
    print(f"  Organisation créée : {org.get('nom')} (code: {org.get('invite_code')})")
    return org


def injecter_avis(token):
    headers = {"Authorization": f"Bearer {token}"}
    # Vérifier s'il y a déjà des avis
    r = requests.get(f"{BASE}/avis", headers=headers, params={"limit": 1})
    if r.status_code == 200 and r.json().get("total", 0) > 0:
        total = r.json()["total"]
        print(f"  {total} avis déjà présents — injection ignorée.")
        return

    print(f"  Injection de {len(AVIS_DEMO)} avis de démonstration…")
    r = requests.post(f"{BASE}/analyser-lot", json={"textes": AVIS_DEMO}, headers=headers)
    if r.status_code == 200:
        res = r.json()
        print(f"  OK : {res.get('total', 0)} avis analysés — "
              f"{res.get('positifs', 0)} positifs, "
              f"{res.get('negatifs', 0)} négatifs, "
              f"{res.get('neutres', 0)} neutres")
    else:
        print(f"  ERREUR injection : {r.status_code} {r.text[:200]}")


def verifier_analytics(token):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BASE}/analytics/avancees", headers=headers)
    if r.status_code == 200:
        d = r.json()
        print(f"  NPS           : {'+' if d['nps'] >= 0 else ''}{d['nps']}")
        print(f"  Réputation    : {d['score_reputation']}/100")
        print(f"  Satisfaction  : {d['satisfaction']}%")
        print(f"  Top mots-clés : {', '.join(k['mot'] for k in d['keywords'][:5])}")
    else:
        print(f"  ERREUR analytics : {r.status_code}")

    r2 = requests.get(f"{BASE}/recommandations", headers=headers)
    if r2.status_code == 200:
        recos = r2.json().get("recommandations", [])
        print(f"  Recommandations: {len(recos)} générées")
        for rec in recos[:3]:
            print(f"    [{rec['priorite'].upper()}] {rec['titre']}")
    else:
        print(f"  ERREUR recommandations : {r2.status_code}")


if __name__ == "__main__":
    print("\n=== SentimentCI — Création du compte démo ===\n")

    print("1. Compte utilisateur")
    token, user = creer_ou_login()

    print("\n2. Organisation")
    org = creer_ou_recup_org(token, user)

    # Re-login pour avoir le token avec org_id
    if not user.get("org_id"):
        r = requests.post(f"{BASE}/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD})
        d     = r.json()
        token = d.get("access_token") or d.get("token")
        user  = d.get("user") or {}

    print("\n3. Injection des avis de démonstration")
    injecter_avis(token)

    print("\n4. Vérification analytics")
    verifier_analytics(token)

    print("\n" + "="*54)
    print("  COMPTE DEMO PRET - SentimentCI")
    print("="*54)
    print(f"  URL          : http://localhost:5173")
    print(f"  Email        : {DEMO_EMAIL}")
    print(f"  Mot de passe : {DEMO_PASSWORD}")
    print("="*54)
    print("\nParcours de demonstration :")
    print(f"  1. Connexion          -> {DEMO_EMAIL}")
    print("  2. Dashboard          -> KPI, NPS, Score reputation")
    print("  3. Analyse manuelle   -> Saisir un avis personnalise")
    print("  4. Recommandations IA -> Plan d'action priorise")
    print("  5. Analytics avancees -> NPS, mots-cles, radar")
    print()
