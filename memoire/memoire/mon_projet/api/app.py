"""
api/app.py — SentimentCI API REST (FastAPI) v3.0
Lancement : uvicorn api.app:app --reload --port 8000
"""
from __future__ import annotations
import asyncio, logging, math, os, re, smtplib, sys, json
from datetime import timedelta, timezone, datetime as _dt
from email.mime.text import MIMEText

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("sentimentci")

from sqlalchemy import Integer
from jose import JWTError, jwt
import bcrypt as _bcrypt

SECRET_KEY = os.environ.get("SECRET_KEY", "sentimentci-secret-2025-change-in-prod")
ALGORITHM  = "HS256"
TOKEN_EXPIRE_MINUTES = 60 * 24  # 24h


def hash_password(password: str) -> str:
    return _bcrypt.hashpw(password.encode("utf-8"), _bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def create_token(data: dict) -> str:
    payload = data.copy()
    payload["exp"] = _dt.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


from typing import List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    x_api_key: Optional[str] = Header(default=None),
) -> dict:
    # Authentification par clé API
    if x_api_key:
        from database.db import verifier_api_key
        payload = verifier_api_key(x_api_key)
        if not payload:
            raise HTTPException(401, "Clé API invalide ou désactivée.")
        return payload
    # Authentification JWT
    if not credentials:
        raise HTTPException(401, "Token manquant. Connectez-vous d'abord.")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(401, "Token invalide ou expiré. Reconnectez-vous.")


def get_current_user_opt(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    x_api_key: Optional[str] = Header(default=None),
) -> dict | None:
    try:
        return get_current_user(credentials, x_api_key)
    except HTTPException:
        return None


import pandas as pd
import io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Chemins modèles
MODEL_PATH = os.path.join(ROOT, "modele_sentiment.pkl")
VECT_PATH  = os.path.join(ROOT, "vectorizer.pkl")

from modeles.prediction import predire_un_avis
from database.db import (
    migrate_db,
    get_statistiques as db_stats,
    get_evolution as db_evolution,
    sauvegarder_avis,
    sauvegarder_analyse,
    sauvegarder_annotation,
    get_annotations,
    creer_user,
    get_user_by_email,
    get_user_by_id,
    update_user,
    creer_organisation,
    get_organisation,
    get_org_by_invite,
    get_membres_org,
    rejoindre_organisation,
    set_user_onboarding,
    set_user_org,
    update_org_role,
    remove_membre,
    creer_api_key,
    get_api_keys,
    supprimer_api_key,
    creer_notification,
    get_notifications,
    marquer_lu,
    marquer_tout_lu,
    nb_non_lues,
    get_integrations,
    creer_integration,
    supprimer_integration,
    get_integration_by_token,
    enregistrer_webhook_avis,
    get_org_email_config,
    update_org_email_config,
    update_organisation,
    check_quota,
    increment_quota,
    get_top_keywords,
)

app = FastAPI(
    title="SentimentCI API",
    description="Plateforme intelligente d'analyse des avis clients — Côte d'Ivoire",
    version="3.0.0",
    docs_url="/docs",
)


@app.on_event("startup")
def _precharger_modeles():
    """Précharge tous les modèles au démarrage pour éviter les incohérences au premier appel."""
    try:
        from modeles.prediction import _charger_modeles
        _charger_modeles()
        logger.info("SVM charge.")
    except Exception as e:
        logger.warning("SVM non charge au startup : %s", e)
    if _bert_disponible():
        try:
            from ia_avancee.bert_sentiment import _charger_pipeline as _bert_load
            _bert_load()
            logger.info("CamemBERT precharge.")
        except Exception as e:
            logger.warning("CamemBERT non precharge : %s", e)
    if _afro_disponible():
        try:
            from ia_avancee.afro_sentiment import _charger_pipeline as _afro_load
            _afro_load()
            logger.info("AfroXLMR precharge.")
        except Exception as e:
            logger.warning("AfroXLMR non precharge : %s", e)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    migrate_db()
    logger.info("Migration DB effectuée.")


# ── Helpers ───────────────────────────────────────────────────────────────────
def normaliser(label: str) -> str:
    s = str(label).lower().strip()
    if s in ("positif", "positive", "pos", "1", "2"):       return "Positif"
    if s in ("negatif", "négatif", "negative", "neg", "-1", "0"): return "Négatif"
    return "Neutre"


def calc_stats(sentiments: list[str]) -> dict:
    total = len(sentiments)
    pos   = sentiments.count("Positif")
    neg   = sentiments.count("Négatif")
    neu   = sentiments.count("Neutre")
    return {
        "total": total, "positifs": pos, "negatifs": neg, "neutres": neu,
        "satisfaction": round(pos / total * 100, 1) if total else 0.0,
    }


def _org_id(user: dict) -> int | None:
    v = user.get("org_id")
    return int(v) if v is not None else None


# ── Chargement paresseux CamemBERT ───────────────────────────────────────────
_bert_ok = None  # None = non testé, True = dispo, False = absent

def _bert_disponible() -> bool:
    global _bert_ok
    if _bert_ok is None:
        try:
            import torch  # noqa: F401  — teste le chargement réel de PyTorch
            from ia_avancee.bert_sentiment import predire_bert  # noqa: F401
            _bert_ok = True
        except Exception as e:
            logger.warning("CamemBERT indisponible : %s", e)
            _bert_ok = False
    return _bert_ok


# ── Chargement paresseux AfroXLMR ────────────────────────────────────────────
_afro_ok = None  # None = non testé, True = dispo, False = absent

def _afro_disponible() -> bool:
    global _afro_ok
    if _afro_ok is None:
        try:
            import torch  # noqa: F401
            from ia_avancee.afro_sentiment import predire_afro  # noqa: F401
            _afro_ok = True
        except Exception as e:
            logger.warning("AfroXLMR indisponible : %s", e)
            _afro_ok = False
    return _afro_ok


# ── Routage en cascade : SVM → CamemBERT → AfroXLMR ─────────────────────────
SEUIL_CASCADE = 65.0  # % — confiance SVM minimale avant escalade vers IA avancée

# Expressions nouchi/ivoiriennes qui déclenchent AfroXLMR en priorité
_NOUCHI_TRIGGERS = [
    r"\bgat(e|e)(e)?s?\b", r"\benjaille?(e)?s?\b",
    r"\bca\s+(fatigue|nerve|soule?)\b", r"\bc.est\s+gal[ee]re\b",
    r"\by\s+(a\s+)?(un\s+)?probl[ee]me\b", r"\bon\s+est\s+ensemble\b",
    r"\bc.est\s+pas\s+fort\b", r"\bca\s+chauffe\b",
    r"\bils?\s+sont\s+forts?\b", r"\bca\s+d[ee]chire\b",
    r"\bwa[oa]u[wh]?\b", r"\bca\s+vaut\s+pas\b",
]


def _contient_nouchi(texte: str) -> bool:
    t = (texte.lower()
         .replace("é", "e").replace("è", "e").replace("ê", "e")
         .replace("à", "a").replace("â", "a").replace("ô", "o")
         .replace("î", "i").replace("û", "u").replace("ç", "c"))
    return any(re.search(p, t) for p in _NOUCHI_TRIGGERS)


def _predire_cascade(texte: str) -> dict:
    """Cascade complète : SVM + CamemBERT tournent toujours ensemble.

    Logique de décision :
    - Nouchi détecté → AfroXLMR en priorité
    - SVM et CamemBERT s'accordent → résultat fiable (confiance = max des deux)
    - SVM et CamemBERT divergent → CamemBERT gagne (lit la phrase entière)
    - CamemBERT indisponible → SVM seul
    """

    # Étape 0 : nouchi/argot CI détecté → AfroXLMR en priorité
    if _afro_disponible() and _contient_nouchi(texte):
        try:
            from ia_avancee.afro_sentiment import predire_afro
            ra = predire_afro(texte)
            return {
                "sentiment":       normaliser(ra["sentiment"]),
                "score_confiance": ra["confiance"],
                "texte_nettoye":   texte,
                "modele_utilise":  "afro",
            }
        except Exception as e:
            logger.warning("AfroXLMR nouchi échoué, fallback SVM : %s", e)

    # Étape 1 : SVM (toujours)
    try:
        r_svm = predire_un_avis(texte)
    except FileNotFoundError:
        raise
    except Exception:
        return {"sentiment": "Neutre", "score_confiance": None,
                "texte_nettoye": texte, "modele_utilise": "ml"}

    sent_svm = normaliser(r_svm["sentiment"])
    conf_svm = r_svm.get("score_confiance") or 0

    # Étape 2 : CamemBERT (toujours, si disponible)
    if _bert_disponible():
        try:
            from ia_avancee.bert_sentiment import predire_bert
            rb      = predire_bert(texte)
            sent_bert = normaliser(rb["sentiment"])
            conf_bert = rb.get("confiance") or 0

            if sent_svm == sent_bert:
                # Accord → résultat fiable, on prend la confiance la plus haute
                return {
                    "sentiment":       sent_svm,
                    "score_confiance": max(conf_svm, conf_bert),
                    "texte_nettoye":   r_svm.get("texte_nettoye", ""),
                    "modele_utilise":  "cascade",
                }
            else:
                # Désaccord — arbitrage :
                # Si BERT a une faible confiance (<50%) ET que le SVM a des règles
                # linguistiques fortes (conf ≥ 70%), on préfère SVM corrigé.
                # Sinon BERT gagne (meilleure compréhension du contexte).
                svm_fort = conf_svm >= 70
                bert_faible = conf_bert < 50
                if svm_fort and bert_faible:
                    return {
                        "sentiment":       sent_svm,
                        "score_confiance": conf_svm,
                        "texte_nettoye":   r_svm.get("texte_nettoye", ""),
                        "modele_utilise":  "ml",
                    }
                return {
                    "sentiment":       sent_bert,
                    "score_confiance": conf_bert,
                    "texte_nettoye":   r_svm.get("texte_nettoye", ""),
                    "modele_utilise":  "bert",
                }
        except Exception as e:
            logger.warning("Cascade CamemBERT échoué, SVM seul : %s", e)

    # CamemBERT indisponible → SVM seul
    return {**r_svm, "modele_utilise": "ml"}


# ── Schémas ───────────────────────────────────────────────────────────────────
class RequeteAnalyse(BaseModel):
    texte: str
    source: str = "api"
    modele: str = "auto"   # "auto" (ML) | "bert" (CamemBERT) | "afro" (AfroXLMR)


class RequeteLot(BaseModel):
    textes: List[str]
    source: str = "lot"
    modele: str = "auto"   # "auto" (ML) | "bert" (CamemBERT) | "afro" (AfroXLMR)


class ResultatAvis(BaseModel):
    texte: str
    sentiment: str
    confiance: Optional[float]


class ReponseLot(BaseModel):
    resultats: List[ResultatAvis]
    statistiques: dict


class RegisterBody(BaseModel):
    nom: str
    email: str
    password: str
    nom_organisation: Optional[str] = None


class LoginBody(BaseModel):
    email: str
    password: str


class OrgBody(BaseModel):
    nom: str


class UpdateOrgBody(BaseModel):
    nom: str


class JoinOrgBody(BaseModel):
    invite_code: str


class UpdateCompteBody(BaseModel):
    nom: Optional[str] = None
    email: Optional[str] = None


class ChangePasswordBody(BaseModel):
    ancien_mot_de_passe: str
    nouveau_mot_de_passe: str


class UpdateRoleBody(BaseModel):
    role: str


class CreateApiKeyBody(BaseModel):
    nom: str


class EmailConfigBody(BaseModel):
    alerte_email:  Optional[str] = None
    seuil_alerte:  int           = 60
    smtp_host:     str           = "smtp.gmail.com"
    smtp_port:     int           = 587
    smtp_user:     Optional[str] = None
    smtp_password: Optional[str] = None


# ── Helpers quota & email auto ────────────────────────────────────────────────
def _verifier_quota(org_id: int | None, count: int = 1):
    # Quota désactivé en mode test
    return


def _envoyer_email_alerte(org_id: int, stats: dict):
    cfg = get_org_email_config(org_id)
    if not cfg.get("alerte_email") or not cfg.get("smtp_user") or not cfg.get("smtp_password"):
        return
    seuil = cfg.get("seuil_alerte", 60)
    sat   = stats.get("satisfaction", 100)
    if sat >= seuil:
        return
    try:
        from datetime import datetime as _dt
        corps = (
            f"[SentimentCI] Alerte satisfaction — {_dt.now().strftime('%d/%m/%Y %H:%M')}\n\n"
            f"La satisfaction de votre organisation est tombée à {sat:.1f}%\n"
            f"Seuil configuré : {seuil}%\n\n"
            f"Détails :\n"
            f"  Total avis    : {stats['total']}\n"
            f"  Positifs      : {stats['positifs']} ({round(stats['positifs']/(stats['total'] or 1)*100,1)}%)\n"
            f"  Négatifs      : {stats['negatifs']} ({round(stats['negatifs']/(stats['total'] or 1)*100,1)}%)\n"
            f"  Satisfaction  : {sat:.1f}%\n\n"
            "Connectez-vous sur SentimentCI pour analyser la situation."
        )
        msg           = MIMEText(corps, "plain", "utf-8")
        msg["Subject"] = f"[SentimentCI] Alerte satisfaction : {sat:.1f}%"
        msg["From"]    = cfg["smtp_user"]
        msg["To"]      = cfg["alerte_email"]
        host = cfg.get("smtp_host", "smtp.gmail.com")
        port = cfg.get("smtp_port", 587)
        with smtplib.SMTP(host, port, timeout=10) as srv:
            srv.starttls()
            srv.login(cfg["smtp_user"], cfg["smtp_password"])
            srv.send_message(msg)
        creer_notification(org_id, "alerte",
                           f"Email d'alerte envoyé — satisfaction {sat:.1f}%",
                           f"Un email a été envoyé à {cfg['alerte_email']}.")
    except Exception as e:
        logger.warning("Auto-email alerte échoué : %s", e)


# ── Auth ──────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Accueil"])
def accueil():
    return {
        "message": "Bienvenue sur SentimentCI API",
        "version": "3.0.0",
        "docs": "/docs",
    }


@app.post("/auth/register", tags=["Auth"])
def register(body: RegisterBody):
    if not body.nom.strip() or not body.email.strip() or not body.password:
        raise HTTPException(422, "Tous les champs sont requis.")
    if len(body.password) < 6:
        raise HTTPException(422, "Mot de passe trop court (6 caractères minimum).")
    if get_user_by_email(body.email):
        raise HTTPException(409, "Un compte existe déjà avec cet email.")

    hashed = hash_password(body.password)
    user   = creer_user(body.nom.strip(), body.email.strip().lower(), hashed)

    token = create_token({
        "sub": str(user.id), "email": user.email,
        "nom": user.nom, "role": user.role,
        "org_id": None, "org_role": None,
        "onboarding_done": 0,
    })
    return {
        "access_token": token, "token_type": "bearer",
        "user": {
            "id": user.id, "nom": user.nom, "email": user.email,
            "role": user.role, "org_id": None, "onboarding_done": False,
        },
    }


@app.post("/auth/login", tags=["Auth"])
def login(body: LoginBody):
    user = get_user_by_email(body.email.strip().lower())
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(401, "Email ou mot de passe incorrect.")

    org_id   = user.org_id
    org_role = "membre"
    org_data = None
    if org_id:
        from database.db import SessionLocal, MembreOrg
        with SessionLocal() as db:
            m = db.query(MembreOrg).filter(
                MembreOrg.org_id == org_id, MembreOrg.user_id == user.id
            ).first()
            if m:
                org_role = m.role
        org = get_organisation(org_id)
        if org:
            org_data = {"id": org.id, "nom": org.nom, "plan": org.plan, "invite_code": org.invite_code}

    token = create_token({
        "sub": str(user.id), "email": user.email,
        "nom": user.nom, "role": user.role,
        "org_id": org_id, "org_role": org_role,
        "onboarding_done": user.onboarding_done or 0,
    })
    return {
        "access_token": token, "token_type": "bearer",
        "user": {
            "id": user.id, "nom": user.nom, "email": user.email,
            "role": user.role, "org_id": org_id,
            "onboarding_done": bool(user.onboarding_done),
        },
        "organisation": org_data,
    }


@app.get("/auth/me", tags=["Auth"])
def me(current_user: dict = Depends(get_current_user)):
    uid    = int(current_user.get("sub", 0))
    user   = get_user_by_id(uid)
    # Lire org_id depuis la DB (pas le JWT) pour éviter les tokens périmés
    org_id = user.org_id if user else None
    org_role = current_user.get("org_role") if _org_id(current_user) == org_id else None
    org_data = None
    if org_id:
        org = get_organisation(org_id)
        if org:
            org_data = {"id": org.id, "nom": org.nom, "plan": org.plan, "invite_code": org.invite_code}
            if not org_role:
                from database.db import SessionLocal, MembreOrg
                with SessionLocal() as db:
                    m = db.query(MembreOrg).filter(MembreOrg.org_id == org_id, MembreOrg.user_id == uid).first()
                    org_role = m.role if m else "membre"
    return {
        "user": {
            "id": uid, "email": current_user.get("email"),
            "nom": current_user.get("nom"), "role": current_user.get("role"),
            "org_id": org_id, "org_role": org_role,
            "onboarding_done": bool(user.onboarding_done) if user else False,
        },
        "organisation": org_data,
    }


# ── Organisations ─────────────────────────────────────────────────────────────
@app.post("/organisations", tags=["Organisation"])
def creer_org(body: OrgBody, current_user: dict = Depends(get_current_user)):
    uid = int(current_user.get("sub", 0))
    org = creer_organisation(body.nom.strip(), uid)
    set_user_org(uid, org.id)
    creer_notification(org.id, "info", f"Organisation '{org.nom}' créée",
                       f"Code d'invitation : {org.invite_code}")
    token = create_token({
        **current_user,
        "org_id": org.id, "org_role": "owner", "onboarding_done": 0,
    })
    return {
        "organisation": {"id": org.id, "nom": org.nom, "plan": org.plan, "invite_code": org.invite_code},
        "access_token": token,
    }


@app.get("/organisations/me", tags=["Organisation"])
def get_mon_org(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(404, "Aucune organisation associée.")
    org = get_organisation(org_id)
    if not org:
        raise HTTPException(404, "Organisation introuvable.")
    membres = get_membres_org(org_id)
    return {
        "id": org.id, "nom": org.nom, "slug": org.slug,
        "plan": org.plan, "invite_code": org.invite_code,
        "owner_id": org.owner_id,
        "nb_analyses_mois": org.nb_analyses_mois,
        "max_analyses": org.max_analyses,
        "membres": membres,
        "created_at": str(org.created_at)[:10] if org.created_at else None,
    }


@app.patch("/organisations/me", tags=["Organisation"])
def update_mon_org(body: UpdateOrgBody, current_user: dict = Depends(get_current_user)):
    org_id   = _org_id(current_user)
    org_role = current_user.get("org_role", "membre")
    if not org_id:
        raise HTTPException(404, "Aucune organisation associée.")
    if org_role not in ("owner", "admin"):
        raise HTTPException(403, "Droits insuffisants.")
    nom = body.nom.strip()
    if not nom:
        raise HTTPException(422, "Le nom de l'organisation ne peut pas être vide.")
    update_organisation(org_id, nom)
    return {"message": "Organisation mise à jour.", "nom": nom}


@app.post("/organisations/rejoindre", tags=["Organisation"])
def rejoindre_org(body: JoinOrgBody, current_user: dict = Depends(get_current_user)):
    uid = int(current_user.get("sub", 0))
    # Vérifier en DB si l'utilisateur appartient déjà à une organisation
    existing_user = get_user_by_id(uid)
    if existing_user and existing_user.org_id:
        raise HTTPException(409, "Vous appartenez déjà à une organisation.")
    org = rejoindre_organisation(body.invite_code, uid)
    if not org:
        raise HTTPException(404, "Code d'invitation invalide.")
    creer_notification(org.id, "info", "Nouveau membre",
                       f"{current_user.get('nom')} a rejoint l'organisation.")
    token = create_token({
        **current_user,
        "org_id": org.id, "org_role": "membre",
    })
    return {
        "organisation": {"id": org.id, "nom": org.nom, "plan": org.plan},
        "access_token": token,
    }


@app.get("/organisations/membres", tags=["Organisation"])
def liste_membres(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(403, "Aucune organisation associée.")
    return {"membres": get_membres_org(org_id)}


@app.patch("/organisations/membres/{user_id}", tags=["Organisation"])
def changer_role(user_id: int, body: UpdateRoleBody, current_user: dict = Depends(get_current_user)):
    org_id   = _org_id(current_user)
    org_role = current_user.get("org_role", "membre")
    if org_role not in ("owner", "admin"):
        raise HTTPException(403, "Droits insuffisants.")
    if body.role not in ("admin", "membre"):
        raise HTTPException(422, "Rôle invalide. Valeurs : admin, membre")
    update_org_role(org_id, user_id, body.role)
    return {"message": "Rôle mis à jour."}


@app.delete("/organisations/membres/{user_id}", tags=["Organisation"])
def retirer_membre(user_id: int, current_user: dict = Depends(get_current_user)):
    org_id   = _org_id(current_user)
    org_role = current_user.get("org_role", "membre")
    if org_role not in ("owner", "admin"):
        raise HTTPException(403, "Droits insuffisants.")
    remove_membre(org_id, user_id)
    return {"message": "Membre retiré."}


@app.post("/organisations/onboarding-done", tags=["Organisation"])
def onboarding_done(current_user: dict = Depends(get_current_user)):
    uid = int(current_user.get("sub", 0))
    set_user_onboarding(uid)
    return {"message": "Onboarding marqué comme terminé."}


@app.get("/organisations/quota", tags=["Organisation"])
def get_quota(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        return {"used": 0, "max": 500, "plan": "gratuit", "ok": True, "remaining": 500}
    return check_quota(org_id)


@app.get("/organisations/config-alertes", tags=["Organisation"])
def get_config_alertes(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(404, "Aucune organisation associée.")
    cfg = get_org_email_config(org_id)
    # Ne jamais renvoyer le mot de passe en clair
    cfg_safe = {k: v for k, v in cfg.items() if k != "smtp_password"}
    cfg_safe["smtp_password_set"] = bool(cfg.get("smtp_password"))
    return cfg_safe


@app.patch("/organisations/config-alertes", tags=["Organisation"])
def save_config_alertes(body: EmailConfigBody, current_user: dict = Depends(get_current_user)):
    org_id   = _org_id(current_user)
    org_role = current_user.get("org_role", "membre")
    if not org_id:
        raise HTTPException(404, "Aucune organisation associée.")
    if org_role not in ("owner", "admin"):
        raise HTTPException(403, "Droits insuffisants (owner ou admin requis).")
    updates = {
        "alerte_email":  body.alerte_email,
        "seuil_alerte":  body.seuil_alerte,
        "smtp_host":     body.smtp_host,
        "smtp_port":     body.smtp_port,
        "smtp_user":     body.smtp_user,
    }
    if body.smtp_password:
        updates["smtp_password"] = body.smtp_password
    update_org_email_config(org_id, **updates)
    return {"message": "Configuration des alertes sauvegardée."}


# ── Compte utilisateur ────────────────────────────────────────────────────────
@app.patch("/compte", tags=["Compte"])
def modifier_compte(body: UpdateCompteBody, current_user: dict = Depends(get_current_user)):
    uid = int(current_user.get("sub", 0))
    if body.email:
        existing = get_user_by_email(body.email.strip().lower())
        if existing and existing.id != uid:
            raise HTTPException(409, "Cet email est déjà utilisé.")
    user = update_user(uid, nom=body.nom, email=body.email.strip().lower() if body.email else None)
    if not user:
        raise HTTPException(404, "Utilisateur introuvable.")
    token = create_token({
        **current_user,
        "nom": user.nom, "email": user.email,
    })
    return {"user": {"nom": user.nom, "email": user.email}, "access_token": token}


@app.post("/compte/changer-mot-de-passe", tags=["Compte"])
def changer_mdp(body: ChangePasswordBody, current_user: dict = Depends(get_current_user)):
    uid  = int(current_user.get("sub", 0))
    user = get_user_by_id(uid)
    if not user or not verify_password(body.ancien_mot_de_passe, user.hashed_password):
        raise HTTPException(401, "Ancien mot de passe incorrect.")
    if len(body.nouveau_mot_de_passe) < 6:
        raise HTTPException(422, "Mot de passe trop court.")
    update_user(uid, hashed_password=hash_password(body.nouveau_mot_de_passe))
    return {"message": "Mot de passe modifié avec succès."}


# ── Clés API ──────────────────────────────────────────────────────────────────
@app.get("/api-keys", tags=["API Keys"])
def liste_api_keys(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(403, "Aucune organisation associée.")
    return {"api_keys": get_api_keys(org_id)}


@app.post("/api-keys", tags=["API Keys"])
def nouvelle_api_key(body: CreateApiKeyBody, current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    uid    = int(current_user.get("sub", 0))
    if not org_id:
        raise HTTPException(403, "Aucune organisation associée.")
    if not body.nom.strip():
        raise HTTPException(422, "Nom requis.")
    result = creer_api_key(org_id, uid, body.nom.strip())
    return result


@app.delete("/api-keys/{key_id}", tags=["API Keys"])
def supprimer_key(key_id: int, current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(403, "Aucune organisation associée.")
    supprimer_api_key(key_id, org_id)
    return {"message": "Clé désactivée."}


# ── Notifications ─────────────────────────────────────────────────────────────
@app.get("/notifications", tags=["Notifications"])
def liste_notifications(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    uid    = int(current_user.get("sub", 0))
    if not org_id:
        return {"notifications": [], "nb_non_lues": 0}
    notifs  = get_notifications(org_id, uid)
    nb      = nb_non_lues(org_id)
    return {"notifications": notifs, "nb_non_lues": nb}


@app.post("/notifications/{notif_id}/lire", tags=["Notifications"])
def lire_notification(notif_id: int, current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if org_id:
        marquer_lu(notif_id, org_id)
    return {"message": "Marquée comme lue."}


@app.post("/notifications/lire-tout", tags=["Notifications"])
def lire_tout(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if org_id:
        marquer_tout_lu(org_id)
    return {"message": "Toutes les notifications marquées comme lues."}


# ── Analyse ───────────────────────────────────────────────────────────────────
@app.get("/modeles/disponibles", tags=["Analyse"])
def modeles_disponibles():
    return {
        "ml":       True,
        "bert":     _bert_disponible(),
        "bert_nom": "cmarkea/distilcamembert-base-sentiment" if _bert_disponible() else None,
        "afro":     _afro_disponible(),
        "afro_nom": "Davlan/afro-xlmr-base (fine-tuné)" if _afro_disponible() else None,
    }


@app.post("/analyser", tags=["Analyse"])
def analyser(req: RequeteAnalyse, current_user: dict = Depends(get_current_user_opt)):
    if not req.texte.strip():
        raise HTTPException(422, "Le texte ne peut pas être vide.")
    org_id = _org_id(current_user) if current_user else None
    _verifier_quota(org_id, 1)

    try:
        r = _predire_cascade(req.texte)
    except FileNotFoundError as e:
        raise HTTPException(503, str(e))
    sentiment      = normaliser(r["sentiment"])
    confiance      = r.get("score_confiance")
    modele_utilise = r.get("modele_utilise", "ml")
    texte_nettoye  = r.get("texte_nettoye", req.texte)

    try:
        sauvegarder_avis(req.texte, sentiment, confiance, req.source, org_id=org_id)
        sauvegarder_analyse(calc_stats([sentiment]), req.source, org_id=org_id)
        if org_id:
            increment_quota(org_id, 1)
    except Exception:
        pass
    if org_id:
        try:
            stats = db_stats(org_id=org_id)
            _envoyer_email_alerte(org_id, stats)
        except Exception:
            pass
    return {
        "texte":        req.texte,
        "sentiment":    sentiment,
        "confiance":    confiance,
        "texte_nettoye": texte_nettoye,
        "modele":       modele_utilise,
    }


@app.post("/analyser-lot", response_model=ReponseLot, tags=["Analyse"])
def analyser_lot(req: RequeteLot, current_user: dict = Depends(get_current_user_opt)):
    if not req.textes:
        raise HTTPException(422, "La liste de textes est vide.")
    org_id    = _org_id(current_user) if current_user else None
    textes_valides = [t for t in req.textes if t.strip()]
    _verifier_quota(org_id, len(textes_valides))
    if org_id:
        q = check_quota(org_id, 1)
        remaining = q.get("remaining", len(textes_valides))
        if remaining < len(textes_valides):
            textes_valides = textes_valides[:remaining]

    resultats = []
    for t in textes_valides:
        try:
            r = _predire_cascade(t)
            resultats.append(ResultatAvis(
                texte=t, sentiment=normaliser(r["sentiment"]),
                confiance=r.get("score_confiance"),
            ))
        except Exception:
            resultats.append(ResultatAvis(texte=t, sentiment="Neutre", confiance=None))
    sentiments = [r.sentiment for r in resultats]
    stats = calc_stats(sentiments)
    try:
        for r in resultats:
            sauvegarder_avis(r.texte, r.sentiment, r.confiance, req.source, org_id=org_id)
        sauvegarder_analyse(stats, req.source, org_id=org_id)
        if org_id:
            increment_quota(org_id, len(resultats))
    except Exception as e:
        logger.warning("Sauvegarde lot BDD échouée : %s", e)
    if org_id:
        try:
            _envoyer_email_alerte(org_id, db_stats(org_id=org_id))
        except Exception:
            pass
    return ReponseLot(resultats=resultats, statistiques=stats)


@app.post("/analyser-csv", tags=["Analyse"])
async def analyser_csv(
    file: UploadFile = File(...),
    colonne: str = Form("texte"),
    modele: str = Form("auto"),
    current_user: dict = Depends(get_current_user_opt),
):
    nom = (file.filename or "").lower()
    if not (nom.endswith(".csv") or nom.endswith(".xlsx") or nom.endswith(".xls")):
        raise HTTPException(400, "Fichier CSV ou Excel (.xlsx/.xls) requis.")
    org_id  = _org_id(current_user) if current_user else None
    contenu = await file.read()
    try:
        if nom.endswith(".xlsx") or nom.endswith(".xls"):
            df = pd.read_excel(io.BytesIO(contenu), engine="openpyxl")
        else:
            df = pd.read_csv(io.BytesIO(contenu), sep=None, engine="python")
    except Exception as e:
        raise HTTPException(400, f"Erreur lecture fichier : {e}")
    if colonne not in df.columns:
        candidates = [c for c in df.columns if any(k in c.lower() for k in ("text", "avis", "content", "review", "comment"))]
        if not candidates:
            raise HTTPException(422, f"Colonne '{colonne}' introuvable. Colonnes : {list(df.columns)}")
        colonne = candidates[0]
    df = df.dropna(subset=[colonne])

    col_produit = next((c for c in df.columns if any(k in c.lower() for k in ("produit", "product", "item", "article"))), None)
    col_region  = next((c for c in df.columns if any(k in c.lower() for k in ("region", "région", "ville", "city", "zone", "pays", "country"))), None)

    use_bert = modele == "bert" and _bert_disponible()
    use_afro = modele == "afro" and _afro_disponible()

    def _predire_rows():
        _res = []
        for _, row in df.iterrows():
            t = str(row[colonne])
            try:
                if use_afro:
                    from ia_avancee.afro_sentiment import predire_afro
                    ra = predire_afro(t)
                    entry = {"texte": t, "sentiment": normaliser(ra["sentiment"]), "confiance": ra["confiance"]}
                elif use_bert:
                    from ia_avancee.bert_sentiment import predire_bert
                    rb = predire_bert(t)
                    entry = {"texte": t, "sentiment": normaliser(rb["sentiment"]), "confiance": rb["confiance"]}
                else:
                    r = _predire_cascade(t)
                    entry = {"texte": t, "sentiment": normaliser(r["sentiment"]), "confiance": r.get("score_confiance")}
            except Exception:
                entry = {"texte": t, "sentiment": "Neutre", "confiance": None}
            if col_produit: entry["produit"] = str(row[col_produit]) if pd.notna(row[col_produit]) else None
            if col_region:  entry["region"]  = str(row[col_region])  if pd.notna(row[col_region])  else None
            _res.append(entry)
        return _res

    resultats = await asyncio.to_thread(_predire_rows)
    sentiments = [r["sentiment"] for r in resultats]
    stats = calc_stats(sentiments)

    par_produit = {}
    if col_produit:
        for r in resultats:
            p = r.get("produit") or "Inconnu"
            par_produit.setdefault(p, []).append(r["sentiment"])
        par_produit = {p: {**calc_stats(s), "produit": p} for p, s in par_produit.items()}

    par_region = {}
    if col_region:
        for r in resultats:
            rg = r.get("region") or "Inconnu"
            par_region.setdefault(rg, []).append(r["sentiment"])
        par_region = {rg: {**calc_stats(s), "region": rg} for rg, s in par_region.items()}

    _verifier_quota(org_id, len(resultats))
    try:
        for r in resultats:
            sauvegarder_avis(r["texte"], r["sentiment"], r.get("confiance"), "csv",
                             r.get("produit"), r.get("region"), org_id=org_id)
        sauvegarder_analyse(stats, "csv", org_id=org_id)
        if org_id:
            increment_quota(org_id, len(resultats))
    except Exception as e:
        logger.warning("Sauvegarde CSV BDD échouée : %s", e)
    if org_id:
        try:
            _envoyer_email_alerte(org_id, db_stats(org_id=org_id))
        except Exception:
            pass
    return {
        "colonnes": list(df.columns),
        "resultats": resultats,
        "statistiques": stats,
        "par_produit": list(par_produit.values()),
        "par_region":  list(par_region.values()),
    }


@app.get("/comparaison-modeles", tags=["Modèles"])
def comparaison_modeles():
    base = os.path.dirname(ROOT)
    paths     = [os.path.join(ROOT, "resultats_modeles.json"),     os.path.join(base, "mon_projet", "resultats_modeles.json")]
    cv_paths  = [os.path.join(ROOT, "cv_scores.json"),             os.path.join(base, "mon_projet", "cv_scores.json")]
    bert_paths= [os.path.join(ROOT, "bert_resultats.json"),        os.path.join(base, "mon_projet", "bert_resultats.json")]

    def load_json(candidates):
        for p in candidates:
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    return json.load(f)
        return None

    resultats = load_json(paths) or []
    cv        = load_json(cv_paths) or []
    bert      = load_json(bert_paths) or {}

    def pct(v):
        v = float(v)
        return round(v * 100, 1) if v <= 1.0 else round(v, 1)

    modeles = [r for r in resultats if "nom" in r]
    if bert and not any("bert" in r["nom"].lower() for r in modeles):
        modeles.append({
            "nom": "BERT (DistilCamemBERT)",
            "accuracy": bert.get("accuracy", 0), "precision": bert.get("precision", 0),
            "recall": bert.get("recall", 0), "f1_score": bert.get("f1_score", 0),
            "duree_sec": None, "matrice_conf": None,
        })

    def f1_neg(mat):
        if not mat: return None
        tp = mat[0][0]; fp = sum(mat[i][0] for i in range(1, len(mat)))
        fn = sum(mat[0][j] for j in range(1, len(mat[0])))
        d  = 2 * tp + fp + fn
        return round(2 * tp / d * 100, 1) if d else None

    return {
        "modeles": [
            {
                "nom": r["nom"],
                "accuracy":   pct(r.get("accuracy", 0)),
                "precision":  pct(r.get("precision", 0)),
                "recall":     pct(r.get("recall", 0)),
                "f1_score":   pct(r.get("f1_score", 0)),
                "f1_negatif": f1_neg(r.get("matrice_conf")),
                "duree_sec":  r.get("duree_sec"),
            }
            for r in modeles
        ],
        "cv_scores": cv,
        "meilleur": max(modeles, key=lambda r: r.get("f1_score", 0))["nom"] if modeles else None,
    }


@app.post("/scraper-url", tags=["Scraping"])
def scraper_url(body: dict, current_user: dict = Depends(get_current_user_opt)):
    import requests as req_lib
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin

    org_id    = _org_id(current_user) if current_user else None
    url       = (body.get("url") or "").strip()
    selector  = body.get("selector", "")
    limit     = min(int(body.get("limit", 50)), 500)
    max_pages = min(int(body.get("max_pages", 3)), 500)
    modele    = body.get("modele", "auto")
    use_bert_s = modele == "bert" and _bert_disponible()
    use_afro_s = modele == "afro" and _afro_disponible()

    if not url:
        raise HTTPException(422, "URL requise.")

    HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
    SELECTORS_AUTO = [
        "[data-hook='review-body']", "[class*='review-text']", "[class*='reviewText']",
        "[class*='review-body']", "[class*='reviewBody']", "[class*='review-content']",
        "[class*='comment-body']", "[class*='comment-content']", "[class*='avis']",
        "[class*='review']:not(div > div > div)", "[class*='comment']:not(nav)",
        ".user-review", "blockquote", "p, .review, .comment",
    ]
    NEXT_TEXTS = ["next", "suivant", "suivante", "›", "»", "→", ">", "page suivante"]
    BRUIT_PATTERNS = [
        r"cookie", r"confidentialit", r"privacy", r"politique de", r"nous utilisons",
        r"accepter", r"refuser", r"consentement", r"rgpd", r"gdpr",
        r"^\d+\s*(avis|reviews?|comment)", r"avis vérifi", r"avis certifi",
        r"^(voir|afficher|lire|charger)\s+(plus|tout|les)", r"^(suivant|précédent|retour)$",
        r"tous droits réservés", r"copyright", r"mentions légales",
        r"^[\d\s\.,€$%]+$", r"^(oui|non|ok|yes|no)$",
        r"inscription|newsletter|abonnez", r"panier|ajouter au panier",
        r"partager|share|tweet|facebook",
    ]
    import re as _re
    BRUIT_RE = _re.compile("|".join(BRUIT_PATTERNS), _re.IGNORECASE)
    BALISES_EXCLUES = {"nav", "header", "footer", "aside", "script", "style",
                       "noscript", "form", "button", "select", "option"}

    def est_parasite(el, t):
        if BRUIT_RE.search(t): return True
        for parent in el.parents:
            if parent.name in BALISES_EXCLUES: return True
            cls = " ".join(parent.get("class", [])).lower()
            if any(k in cls for k in ("cookie", "banner", "modal", "popup", "navbar",
                                       "footer", "header", "sidebar", "breadcrumb",
                                       "pagination", "menu", "nav", "ad-", "advert")):
                return True
        return False

    def extract_texts(soup, used_sel):
        texts = []
        seen  = set()
        def add(el, t):
            t = t.strip()
            if len(t) >= 15 and t not in seen and not est_parasite(el, t):
                seen.add(t); texts.append(t)
        if used_sel:
            try:
                for el in soup.select(used_sel): add(el, el.get_text(" ", strip=True))
            except Exception: pass
        if not texts:
            best_candidates = []
            for sel in SELECTORS_AUTO[:-1]:  # le dernier "p, .review, .comment" est trop générique
                try:
                    candidates = []
                    for el in soup.select(sel):
                        t = el.get_text(" ", strip=True)
                        if len(t) >= 15 and not est_parasite(el, t): candidates.append((el, t))
                    if len(candidates) > len(best_candidates):
                        best_candidates = candidates
                except Exception: continue
            if len(best_candidates) >= 2:
                for el, t in best_candidates: add(el, t)
            if not texts:
                try:
                    for el in soup.select(SELECTORS_AUTO[-1]):
                        t = el.get_text(" ", strip=True)
                        if len(t) >= 15 and not est_parasite(el, t): add(el, t)
                except Exception: pass
        if not texts:
            for el in soup.find_all(["p", "li", "blockquote"]):
                t = el.get_text(" ", strip=True)
                if 20 <= len(t) <= 2000: add(el, t)
        return texts

    def find_next_url(soup, current_url):
        for tag in ("a", "link"):
            el = soup.find(tag, rel=lambda v: v and "next" in (v if isinstance(v, list) else [v]))
            if el and el.get("href"): return urljoin(current_url, el["href"])
        for a in soup.find_all("a", href=True):
            text = a.get_text(strip=True).lower()
            cls  = " ".join(a.get("class", [])).lower()
            aria = (a.get("aria-label") or "").lower()
            combined = text + " " + cls + " " + aria
            if any(p in combined for p in NEXT_TEXTS):
                href = a["href"]
                if href and not href.startswith("#") and "javascript" not in href.lower():
                    return urljoin(current_url, href)
        return None

    textes_vus = set(); textes = []; pages_info = []; current_url = url
    for page_num in range(max_pages):
        if len(textes) >= limit: break
        try:
            resp = req_lib.get(current_url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            resp.encoding = resp.apparent_encoding or "utf-8"
            soup = BeautifulSoup(resp.text, "html.parser")
        except Exception as e:
            if page_num == 0: raise HTTPException(502, f"Erreur scraping : {e}")
            break
        page_texts = extract_texts(soup, selector)
        nouveaux   = [t for t in page_texts if t not in textes_vus]
        for t in nouveaux:
            if len(textes) >= limit: break
            textes_vus.add(t); textes.append(t)
        pages_info.append({"page": page_num + 1, "url": current_url, "extraits": len(nouveaux)})
        next_url = find_next_url(soup, current_url)
        if not next_url or next_url == current_url: break
        current_url = next_url

    if not textes:
        raise HTTPException(404, "Aucun texte trouvé sur cette page.")

    _verifier_quota(org_id, len(textes))
    resultats = []
    for t in textes:
        try:
            if use_afro_s:
                from ia_avancee.afro_sentiment import predire_afro
                ra = predire_afro(t)
                resultats.append({"texte": t, "sentiment": normaliser(ra["sentiment"]), "confiance": ra["confiance"]})
            elif use_bert_s:
                from ia_avancee.bert_sentiment import predire_bert
                rb = predire_bert(t)
                resultats.append({"texte": t, "sentiment": normaliser(rb["sentiment"]), "confiance": rb["confiance"]})
            else:
                r = _predire_cascade(t)
                resultats.append({"texte": t, "sentiment": normaliser(r["sentiment"]), "confiance": r.get("score_confiance")})
        except Exception:
            resultats.append({"texte": t, "sentiment": "Neutre", "confiance": None})

    sentiments = [r["sentiment"] for r in resultats]
    stats = calc_stats(sentiments)
    try:
        for r in resultats:
            sauvegarder_avis(r["texte"], r["sentiment"], r.get("confiance"), "scraping", org_id=org_id)
        sauvegarder_analyse(stats, "scraping", org_id=org_id)
        if org_id:
            increment_quota(org_id, len(resultats))
    except Exception:
        pass
    if org_id:
        try:
            _envoyer_email_alerte(org_id, db_stats(org_id=org_id))
        except Exception:
            pass

    return {"url": url, "nb_pages": len(pages_info), "pages": pages_info,
            "nb_extraits": len(textes), "resultats": resultats, "statistiques": stats}


# ── Statistiques ──────────────────────────────────────────────────────────────
@app.get("/statistiques/par-produit", tags=["Statistiques"])
def stats_par_produit(current_user: dict = Depends(get_current_user_opt)):
    from database.db import SessionLocal, Avis as AvisModel
    from sqlalchemy import func
    org_id = _org_id(current_user) if current_user else None
    try:
        with SessionLocal() as db:
            q = db.query(
                AvisModel.produit,
                func.count(AvisModel.id).label("total"),
                func.sum(func.cast(AvisModel.sentiment == "Positif", Integer)).label("positifs"),
                func.sum(func.cast(AvisModel.sentiment == "Négatif", Integer)).label("negatifs"),
                func.sum(func.cast(AvisModel.sentiment == "Neutre",  Integer)).label("neutres"),
            ).filter(AvisModel.produit.isnot(None), AvisModel.produit != "")
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            rows = q.group_by(AvisModel.produit).order_by(func.count(AvisModel.id).desc()).all()
        return {"par_produit": [
            {"produit": r.produit, "total": r.total,
             "positifs": int(r.positifs or 0), "negatifs": int(r.negatifs or 0), "neutres": int(r.neutres or 0),
             "satisfaction": round(int(r.positifs or 0) / r.total * 100, 1) if r.total else 0.0}
            for r in rows
        ]}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/statistiques/par-region", tags=["Statistiques"])
def stats_par_region(current_user: dict = Depends(get_current_user_opt)):
    from database.db import SessionLocal, Avis as AvisModel
    from sqlalchemy import func
    org_id = _org_id(current_user) if current_user else None
    try:
        with SessionLocal() as db:
            q = db.query(
                AvisModel.region,
                func.count(AvisModel.id).label("total"),
                func.sum(func.cast(AvisModel.sentiment == "Positif", Integer)).label("positifs"),
                func.sum(func.cast(AvisModel.sentiment == "Négatif", Integer)).label("negatifs"),
                func.sum(func.cast(AvisModel.sentiment == "Neutre",  Integer)).label("neutres"),
            ).filter(AvisModel.region.isnot(None), AvisModel.region != "")
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            rows = q.group_by(AvisModel.region).order_by(func.count(AvisModel.id).desc()).all()
        return {"par_region": [
            {"region": r.region, "total": r.total,
             "positifs": int(r.positifs or 0), "negatifs": int(r.negatifs or 0), "neutres": int(r.neutres or 0),
             "satisfaction": round(int(r.positifs or 0) / r.total * 100, 1) if r.total else 0.0}
            for r in rows
        ]}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/statistiques/par-produit-region", tags=["Statistiques"])
def stats_par_produit_region(current_user: dict = Depends(get_current_user_opt)):
    from database.db import SessionLocal, Avis as AvisModel
    from sqlalchemy import func
    org_id = _org_id(current_user) if current_user else None
    try:
        with SessionLocal() as db:
            q = db.query(
                AvisModel.produit,
                AvisModel.region,
                func.count(AvisModel.id).label("total"),
                func.sum(func.cast(AvisModel.sentiment == "Positif", Integer)).label("positifs"),
                func.sum(func.cast(AvisModel.sentiment == "Négatif", Integer)).label("negatifs"),
                func.sum(func.cast(AvisModel.sentiment == "Neutre",  Integer)).label("neutres"),
            ).filter(
                AvisModel.produit.isnot(None), AvisModel.produit != "",
                AvisModel.region.isnot(None),  AvisModel.region  != "",
            )
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            rows = q.group_by(AvisModel.produit, AvisModel.region).all()
        produits = sorted(set(r.produit for r in rows))
        regions  = sorted(set(r.region  for r in rows))
        croise   = [
            {
                "produit":      r.produit,
                "region":       r.region,
                "total":        r.total,
                "positifs":     int(r.positifs or 0),
                "negatifs":     int(r.negatifs or 0),
                "neutres":      int(r.neutres  or 0),
                "satisfaction": round(int(r.positifs or 0) / r.total * 100, 1) if r.total else 0.0,
            }
            for r in rows
        ]
        return {"croise": croise, "produits": produits, "regions": regions}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/statistiques", tags=["Statistiques"])
def statistiques(current_user: dict = Depends(get_current_user_opt)):
    org_id = _org_id(current_user) if current_user else None
    try:
        return db_stats(org_id=org_id)
    except Exception:
        return {"total": 0, "positifs": 0, "negatifs": 0, "neutres": 0, "satisfaction": 0.0, "nb_analyses": 0}


@app.post("/annoter", tags=["Annotation"])
def annoter(body: dict, current_user: dict = Depends(get_current_user)):
    texte  = (body.get("texte") or "").strip()
    label  = (body.get("label") or "").strip()
    note   = body.get("note")
    org_id = _org_id(current_user)
    if not texte:
        raise HTTPException(422, "Le texte est requis.")
    if label not in ("Positif", "Négatif", "Neutre"):
        raise HTTPException(422, "Label invalide. Valeurs : Positif, Négatif, Neutre.")
    try:
        pred         = predire_un_avis(texte)
        sentiment_ml = normaliser(pred["sentiment"])
        confiance_ml = pred["score_confiance"]
    except Exception as e:
        logger.warning("Prédiction ML échouée pour annotation : %s", e)
        sentiment_ml, confiance_ml = None, None
    result = sauvegarder_annotation(texte, label, note, org_id=org_id)
    return {
        "annotation_id": result["annotation_id"],
        "texte": texte, "label_manuel": label, "note_etoiles": note,
        "sentiment_ml": sentiment_ml, "confiance_ml": confiance_ml,
        "concordance": sentiment_ml == label if sentiment_ml else None,
        "message": "Avis annoté et sauvegardé avec succès.",
    }


@app.post("/annoter-lot", tags=["Annotation"])
def annoter_lot(body: dict, current_user: dict = Depends(get_current_user)):
    """Importe plusieurs annotations en une seule requête.
    Body : { "annotations": [{"texte": "...", "label": "Positif|Négatif|Neutre", "note": null}, ...] }
    """
    items  = body.get("annotations") or []
    org_id = _org_id(current_user)
    if not items:
        raise HTTPException(422, "La liste d'annotations est vide.")

    LABELS_OK = {"Positif", "Négatif", "Neutre"}
    saved, skipped = [], []

    for item in items:
        texte = (item.get("texte") or "").strip()
        label = (item.get("label") or "").strip()
        note  = item.get("note")

        if not texte or label not in LABELS_OK:
            skipped.append({"texte": texte[:60], "raison": "texte vide ou label invalide"})
            continue
        try:
            result = sauvegarder_annotation(texte, label, note, org_id=org_id)
            saved.append({"annotation_id": result["annotation_id"], "texte": texte[:60], "label": label})
        except Exception as e:
            skipped.append({"texte": texte[:60], "raison": str(e)})

    return {
        "sauvegardees": len(saved),
        "ignorees":     len(skipped),
        "total":        len(items),
        "details_ignores": skipped,
        "message": f"{len(saved)} annotation(s) enregistrée(s) sur {len(items)}.",
    }


@app.get("/annotations", tags=["Annotation"])
def liste_annotations(limit: int = 200, current_user: dict = Depends(get_current_user_opt)):
    org_id = _org_id(current_user) if current_user else None
    try:
        annots = get_annotations(limit, org_id=org_id)
        return {"annotations": annots, "total": len(annots)}
    except Exception:
        return {"annotations": [], "total": 0}


@app.get("/avis", tags=["Statistiques"])
def liste_avis(
    sentiment: Optional[str] = None, limit: int = 50, page: int = 1,
    current_user: dict = Depends(get_current_user_opt),
):
    from database.db import SessionLocal, Avis as AvisModel
    from sqlalchemy import desc
    org_id = _org_id(current_user) if current_user else None
    skip   = max(0, (page - 1) * limit)
    try:
        with SessionLocal() as db:
            q = db.query(AvisModel).order_by(desc(AvisModel.id))
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            if sentiment and sentiment.lower() != "tous":
                q = q.filter(AvisModel.sentiment.ilike(f"%{sentiment}%"))
            total_count = q.count()
            rows        = q.offset(skip).limit(limit).all()
            return {
                "avis": [
                    {"id": r.id, "texte": r.texte, "sentiment": r.sentiment,
                     "confiance": r.score_confiance, "source": r.source,
                     "date": str(r.date_analyse)[:10] if r.date_analyse else None,
                     "produit": r.produit, "region": r.region}
                    for r in rows
                ],
                "total": total_count, "page": page, "limit": limit,
                "pages": math.ceil(total_count / limit) if limit else 1,
            }
    except Exception as e:
        logger.error("Erreur récupération avis : %s", e)
        return {"avis": [], "total": 0, "page": 1, "limit": limit, "pages": 1}


@app.get("/themes-negatifs", tags=["Analyse"])
def themes_negatifs(limit: int = 500, current_user: dict = Depends(get_current_user_opt)):
    from nlp.nettoyage import nettoyer_texte
    from nlp.themes import extraire_themes
    from database.db import SessionLocal, Avis as AvisModel
    org_id = _org_id(current_user) if current_user else None
    try:
        with SessionLocal() as db:
            q = db.query(AvisModel.texte).filter(AvisModel.sentiment.ilike("%négatif%"))
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            rows = q.limit(limit).all()
        textes = [nettoyer_texte(r.texte) for r in rows if r.texte]
        if len(textes) < 5:
            return {"themes": [], "nb_avis": len(textes), "message": "Pas assez d'avis négatifs (minimum 5)."}
        themes = extraire_themes(textes, nb_themes=5, nb_mots_par_theme=8)
        return {"themes": themes, "nb_avis": len(textes)}
    except Exception as e:
        return {"themes": [], "nb_avis": 0, "message": str(e)}


@app.get("/evolution", tags=["Statistiques"])
def evolution(
    debut: Optional[str] = None, fin: Optional[str] = None,
    current_user: dict = Depends(get_current_user_opt),
):
    org_id = _org_id(current_user) if current_user else None
    try:
        data = db_evolution(debut=debut, fin=fin, org_id=org_id)
        return {"evolution": data, "source": "base_de_donnees"}
    except Exception as e:
        raise HTTPException(500, f"Erreur récupération évolution : {e}")


@app.get("/alertes", tags=["Alertes"])
def detecter_alertes(current_user: dict = Depends(get_current_user_opt)):
    org_id = _org_id(current_user) if current_user else None
    stats  = db_stats(org_id=org_id)
    alertes: list[dict] = []
    total   = stats["total"] or 1
    taux_neg = stats["negatifs"] / total * 100

    if taux_neg > 40:
        alertes.append({"type": "critique", "icone": "alert", "titre": "Taux négatif élevé",
                         "message": f"{taux_neg:.1f}% des avis sont négatifs (seuil critique : 40%)",
                         "valeur": f"{taux_neg:.1f}%"})
    elif taux_neg > 25:
        alertes.append({"type": "attention", "icone": "warning", "titre": "Taux négatif en hausse",
                         "message": f"{taux_neg:.1f}% des avis sont négatifs — à surveiller",
                         "valeur": f"{taux_neg:.1f}%"})

    if stats["satisfaction"] < 50:
        alertes.append({"type": "critique", "icone": "alert", "titre": "Satisfaction critique",
                         "message": f"Score à {stats['satisfaction']:.1f}% — sous le seuil acceptable (50%)",
                         "valeur": f"{stats['satisfaction']:.1f}%"})
    elif stats["satisfaction"] < 70:
        alertes.append({"type": "attention", "icone": "warning", "titre": "Satisfaction modérée",
                         "message": f"Score à {stats['satisfaction']:.1f}% — objectif recommandé : 70%+",
                         "valeur": f"{stats['satisfaction']:.1f}%"})

    try:
        from database.db import SessionLocal, Avis as AvisModel
        from sqlalchemy import func
        with SessionLocal() as db:
            q = db.query(
                AvisModel.produit,
                func.count(AvisModel.id).label("total"),
                func.sum(func.cast(AvisModel.sentiment == "Positif", Integer)).label("positifs"),
                func.sum(func.cast(AvisModel.sentiment == "Négatif", Integer)).label("negatifs"),
            ).filter(AvisModel.produit.isnot(None), AvisModel.produit != "")
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            rows = q.group_by(AvisModel.produit).having(func.count(AvisModel.id) >= 3).all()
        for r in rows:
            sat_p = int(r.positifs or 0) / r.total * 100
            if sat_p < 30:
                alertes.append({"type": "critique", "icone": "package",
                                  "titre": f"Produit critique : {r.produit}",
                                  "message": f"Seulement {sat_p:.0f}% de satisfaction sur {r.total} avis",
                                  "valeur": f"{sat_p:.0f}%"})
    except Exception:
        pass

    try:
        evo = db_evolution(org_id=org_id)
        if len(evo) >= 2:
            chute = evo[-2]["satisfaction"] - evo[-1]["satisfaction"]
            if chute > 10:
                alertes.append({"type": "attention", "icone": "trending-down",
                                  "titre": "Baisse de satisfaction détectée",
                                  "message": f"Chute de {chute:.1f}pts entre {evo[-2]['mois']} et {evo[-1]['mois']}",
                                  "valeur": f"-{chute:.1f}pts"})
    except Exception:
        pass

    if not alertes:
        alertes.append({"type": "ok", "icone": "check", "titre": "Situation normale",
                         "message": "Aucun pic de mécontentement détecté.", "valeur": "OK"})

    return {
        "alertes": alertes,
        "nb_critiques": sum(1 for a in alertes if a["type"] == "critique"),
        "nb_attention": sum(1 for a in alertes if a["type"] == "attention"),
    }


@app.delete("/avis", tags=["Statistiques"])
def supprimer_tous_avis(current_user: dict = Depends(get_current_user)):
    from database.db import SessionLocal, Avis as AvisModel, Analyse as AnalyseModel
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(403, "Organisation requise.")
    try:
        with SessionLocal() as db:
            nb_avis = db.query(AvisModel).filter(AvisModel.org_id == org_id).delete()
            db.query(AnalyseModel).filter(AnalyseModel.org_id == org_id).delete()
            db.commit()
        return {"message": f"{nb_avis} avis supprimé(s) avec succès.", "nb_supprimes": nb_avis}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/avis/urgents", tags=["Statistiques"])
def avis_urgents(limit: int = 30, current_user: dict = Depends(get_current_user_opt)):
    from database.db import SessionLocal, Avis as AvisModel
    from sqlalchemy import desc
    org_id = _org_id(current_user) if current_user else None

    MOTS_URGENTS = [
        "jamais", "arnaque", "honteux", "inadmissible", "scandaleux",
        "horrible", "catastrophe", "catastrophique", "désastreux",
        "inacceptable", "remboursement", "plainte", "tribunal",
        "procès", "escroc", "voleur", "lamentable", "deplorable",
        "abominable", "nul", "nulle",
    ]

    def score_urgence(texte: str) -> int:
        score = 0; t = (texte or "").lower()
        score += t.count("!") * 3
        score += t.count("?!") * 2
        score += sum(5 for m in MOTS_URGENTS if m in t)
        score += sum(1 for c in texte if c.isupper()) // 4
        return score

    try:
        with SessionLocal() as db:
            q = db.query(AvisModel).filter(AvisModel.sentiment == "Négatif").order_by(desc(AvisModel.id))
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            rows = q.limit(300).all()
        scored = []
        for r in rows:
            s = score_urgence(r.texte or "")
            scored.append({
                "id": r.id, "texte": r.texte, "sentiment": r.sentiment,
                "confiance": r.score_confiance, "source": r.source,
                "date": str(r.date_analyse)[:10] if r.date_analyse else None,
                "produit": r.produit, "region": r.region,
                "score_urgence": s,
                "priorite": "haute" if s >= 10 else "moyenne" if s >= 5 else "normale",
            })
        scored.sort(key=lambda x: x["score_urgence"], reverse=True)
        return {"urgents": scored[:limit], "total": len(scored)}
    except Exception:
        return {"urgents": [], "total": 0}


class EmailAlerteBody(BaseModel):
    destinataire: str
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    expediteur: str
    mot_de_passe: str


@app.post("/alertes/envoyer-email", tags=["Alertes"])
def envoyer_alertes_email(body: EmailAlerteBody, current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    stats  = db_stats(org_id=org_id)
    taux_n = stats["negatifs"] / (stats["total"] or 1) * 100
    sat    = stats["satisfaction"]

    lignes = [
        f"Rapport SentimentCI — {__import__('datetime').datetime.now().strftime('%d/%m/%Y %H:%M')}",
        "",
        f"Total avis : {stats['total']}",
        f"Positifs   : {stats['positifs']} ({round(stats['positifs']/(stats['total'] or 1)*100,1)}%)",
        f"Négatifs   : {stats['negatifs']} ({taux_n:.1f}%)",
        f"Satisfaction : {sat:.1f}%",
        "",
    ]
    alertes_actives = []
    if taux_n > 40:     alertes_actives.append(f"[CRITIQUE] Taux négatif élevé : {taux_n:.1f}%")
    elif taux_n > 25:   alertes_actives.append(f"[ATTENTION] Taux négatif en hausse : {taux_n:.1f}%")
    if sat < 50:        alertes_actives.append(f"[CRITIQUE] Satisfaction critique : {sat:.1f}%")
    elif sat < 70:      alertes_actives.append(f"[ATTENTION] Satisfaction modérée : {sat:.1f}%")

    if alertes_actives:
        lignes.append("Alertes :"); lignes.extend(f"  {a}" for a in alertes_actives)
    else:
        lignes.append("Aucune alerte active — situation normale.")

    corps = "\n".join(lignes)
    msg   = MIMEText(corps, "plain", "utf-8")
    msg["Subject"] = f"[SentimentCI] {'Alertes actives' if alertes_actives else 'Situation normale'}"
    msg["From"]    = body.expediteur
    msg["To"]      = body.destinataire

    try:
        with smtplib.SMTP(body.smtp_host, body.smtp_port, timeout=15) as srv:
            srv.starttls()
            srv.login(body.expediteur, body.mot_de_passe)
            srv.send_message(msg)
        return {"statut": "envoyé", "destinataire": body.destinataire, "nb_alertes": len(alertes_actives)}
    except smtplib.SMTPAuthenticationError:
        raise HTTPException(401, "Authentification SMTP échouée.")
    except Exception as e:
        raise HTTPException(502, f"Erreur envoi email : {e}")


@app.post("/reentrain", tags=["Modèles"])
def reentrain(current_user: dict = Depends(get_current_user)):
    import pickle
    import pandas as pd
    import warnings
    warnings.filterwarnings("ignore")

    from sklearn.svm import LinearSVC
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics import f1_score, accuracy_score, classification_report
    from sklearn.model_selection import train_test_split
    from database.db import SessionLocal, Annotation as AnnotModel
    from nlp.nettoyage import nettoyer_texte

    org_id = _org_id(current_user)

    with SessionLocal() as db:
        q = db.query(AnnotModel)
        if org_id is not None:
            q = q.filter(AnnotModel.org_id == org_id)
        annots = q.all()

    nb_annots = len(annots)

    def norm_label(l: str) -> str:
        l = str(l).strip()
        if l in ("Positif", "positive", "pos"):  return "Positif"
        if l in ("Négatif", "Negatif", "neg"):   return "Négatif"
        return "Neutre"

    df_annots = pd.DataFrame([
        {"texte": a.texte, "label": norm_label(a.label)}
        for a in annots if a.texte and a.label
    ])

    dataset_path = os.path.join(ROOT, "Training_Data_Google_Play_re.csv")
    df_orig = pd.read_csv(dataset_path)
    col_t = next((c for c in df_orig.columns if "content" in c.lower() or "text" in c.lower()), None)
    col_s = next((c for c in df_orig.columns if "score"   in c.lower() or "rating" in c.lower()), None)
    df_orig = df_orig[[col_t, col_s]].rename(columns={col_t: "texte", col_s: "score"})
    df_orig = df_orig.dropna()
    df_orig["score"] = pd.to_numeric(df_orig["score"], errors="coerce")
    df_orig = df_orig.dropna(subset=["score"])
    df_orig["score"] = df_orig["score"].astype(int).clip(1, 5)
    df_orig["label"] = df_orig["score"].apply(lambda s: "Négatif" if s <= 2 else "Neutre" if s == 3 else "Positif")
    df_orig = df_orig[["texte", "label"]]

    df_all = pd.concat([df_orig] + [df_annots] * 8, ignore_index=True)
    df_all["texte_propre"] = df_all["texte"].apply(nettoyer_texte)
    df_all = df_all[df_all["texte_propre"].str.strip() != ""]

    classes_present = df_all["label"].unique().tolist()
    if len(classes_present) < 2:
        raise HTTPException(400, "Les annotations ne couvrent pas assez de classes.")

    vectorizer = TfidfVectorizer(max_features=10_000, ngram_range=(1, 2))
    X = vectorizer.fit_transform(df_all["texte_propre"].tolist())
    y = df_all["label"].to_numpy(dtype=str)

    try:
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    except ValueError:
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    base = LinearSVC(max_iter=3000, random_state=42, C=1.0, class_weight="balanced")
    clf  = CalibratedClassifierCV(base, cv=3, method="isotonic")
    clf.fit(X_train, y_train)

    y_pred  = clf.predict(X_test)
    f1_mac  = f1_score(y_test, y_pred, average="macro",    zero_division=0)
    f1_wei  = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    acc     = accuracy_score(y_test, y_pred)
    report  = classification_report(y_test, y_pred, zero_division=0, output_dict=True)

    with open(MODEL_PATH, "wb") as f: pickle.dump(clf, f)
    with open(VECT_PATH,  "wb") as f: pickle.dump(vectorizer, f)

    import modeles.prediction as _pred
    _pred._modele     = clf
    _pred._vectorizer = vectorizer

    par_classe = {}
    for cls in ("Positif", "Négatif", "Neutre"):
        if cls in report:
            par_classe[cls] = {
                "f1":        round(report[cls]["f1-score"]  * 100, 1),
                "precision": round(report[cls]["precision"] * 100, 1),
                "recall":    round(report[cls]["recall"]    * 100, 1),
                "support":   int(report[cls]["support"]),
            }

    return {
        "statut": "success", "nb_annotations": nb_annots,
        "nb_total": int(len(df_all)),
        "f1_macro": round(f1_mac * 100, 1), "f1_weighted": round(f1_wei * 100, 1),
        "accuracy": round(acc * 100, 1), "par_classe": par_classe,
        "message": f"Modèle réentraîné avec {nb_annots} annotations. Rechargé en mémoire.",
    }


# ── Réentraînement AfroXLMR (asynchrone) ─────────────────────────────────────
import threading as _threading

_afro_train_etat = {"en_cours": False, "termine": False, "erreur": None, "metrics": None, "etape": ""}


@app.post("/reentrain-afro/lancer", tags=["Modèles"])
def reentrain_afro_lancer(current_user: dict = Depends(get_current_user)):
    global _afro_train_etat
    if _afro_train_etat["en_cours"]:
        raise HTTPException(409, "Un entraînement AfroXLMR est déjà en cours.")

    def _run():
        global _afro_train_etat, _afro_ok
        _afro_train_etat = {"en_cours": True, "termine": False, "erreur": None, "metrics": None, "etape": "Démarrage..."}
        try:
            import ia_avancee.entrainer_afro as _trainer
            _afro_train_etat["etape"] = "Chargement dataset..."
            metrics = _trainer.main()
            # Recharger le modèle en mémoire
            import ia_avancee.afro_sentiment as _afro_mod
            _afro_mod._tokenizer = None
            _afro_mod._model     = None
            _afro_ok = None
            _afro_train_etat = {"en_cours": False, "termine": True, "erreur": None,
                                 "metrics": metrics, "etape": "Terminé"}
        except Exception as e:
            _afro_train_etat = {"en_cours": False, "termine": False, "erreur": str(e),
                                 "metrics": None, "etape": "Erreur"}

    _threading.Thread(target=_run, daemon=True).start()
    return {"message": "Entraînement AfroXLMR lancé en arrière-plan (~2h sur CPU)."}


@app.get("/reentrain-afro/statut", tags=["Modèles"])
def reentrain_afro_statut(current_user: dict = Depends(get_current_user)):
    return _afro_train_etat


@app.get("/reentrain-afro/csv-info", tags=["Modèles"])
def reentrain_afro_csv_info(current_user: dict = Depends(get_current_user)):
    """Retourne les infos sur les datasets disponibles pour l'entraînement."""
    nouchi_path  = os.path.join(ROOT, "nouchi_dataset.csv")
    google_path  = os.path.join(ROOT, "Training_Data_Google_Play_re.csv")
    custom_path  = os.path.join(ROOT, "custom_train_dataset.csv")

    def _count(path):
        if not os.path.exists(path):
            return 0
        try:
            with open(path, encoding="utf-8") as f:
                return max(0, sum(1 for _ in f) - 1)  # moins l'en-tête
        except Exception:
            return 0

    return {
        "google_play": {"existe": os.path.exists(google_path), "lignes": _count(google_path)},
        "nouchi":      {"existe": os.path.exists(nouchi_path), "lignes": _count(nouchi_path)},
        "custom":      {"existe": os.path.exists(custom_path), "lignes": _count(custom_path)},
    }


@app.post("/reentrain-afro/upload-csv", tags=["Modèles"])
async def reentrain_afro_upload_csv(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """Upload un CSV ou Excel (colonnes : texte, label/score) comme données d'entraînement supplémentaires."""
    nom = (file.filename or "").lower()
    if not (nom.endswith(".csv") or nom.endswith(".xlsx") or nom.endswith(".xls")):
        raise HTTPException(400, "Fichier CSV ou Excel (.xlsx/.xls) requis.")
    contenu = await file.read()
    try:
        if nom.endswith(".xlsx") or nom.endswith(".xls"):
            df = pd.read_excel(io.BytesIO(contenu), engine="openpyxl")
        else:
            df = pd.read_csv(io.BytesIO(contenu), sep=None, engine="python")
    except Exception as e:
        raise HTTPException(400, f"Erreur lecture fichier : {e}")

    # Détection flexible des colonnes texte et label
    TEXT_KEYS  = ("texte","text","avis","content","review","commentaire","comment","description","body","message")
    LABEL_KEYS = ("label","sentiment","classe","category","score","rating","note","étoile","star")
    col_t = next((c for c in df.columns if any(k in c.lower() for k in TEXT_KEYS)), None)
    col_l = next((c for c in df.columns if any(k in c.lower() for k in LABEL_KEYS) and c != col_t), None)
    if not col_t or not col_l:
        raise HTTPException(422, f"Colonnes texte/label requises. Colonnes détectées : {list(df.columns)}")

    df = df[[col_t, col_l]].rename(columns={col_t: "texte", col_l: "label"}).dropna()

    # Normalise les labels (texte ou score numérique 1-5)
    def norm(l):
        s = str(l).strip().lower()
        if s in ("positif","positive","pos"): return "Positif"
        if s in ("negatif","négatif","negative","neg","0","-1"): return "Négatif"
        try:
            n = float(s)
            if n >= 4: return "Positif"
            if n <= 2: return "Négatif"
            return "Neutre"
        except ValueError:
            pass
        return "Neutre"
    df["label"] = df["label"].apply(norm)
    df = df[df["texte"].str.strip() != ""]

    if len(df) < 3:
        raise HTTPException(422, "Le fichier doit contenir au moins 3 exemples valides.")

    custom_path = os.path.join(ROOT, "custom_train_dataset.csv")
    df.to_csv(custom_path, index=False, encoding="utf-8")

    return {
        "message": f"{len(df)} exemples importés et sauvegardés.",
        "lignes": len(df),
        "repartition": df["label"].value_counts().to_dict(),
    }


@app.delete("/reentrain-afro/upload-csv", tags=["Modèles"])
def reentrain_afro_supprimer_csv(current_user: dict = Depends(get_current_user)):
    custom_path = os.path.join(ROOT, "custom_train_dataset.csv")
    if os.path.exists(custom_path):
        os.remove(custom_path)
        return {"message": "Fichier custom supprimé."}
    raise HTTPException(404, "Aucun fichier custom à supprimer.")


@app.get("/export/excel", tags=["Export"])
def exporter_excel(sentiment: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    from database.db import SessionLocal, Avis as AvisModel
    from sqlalchemy import desc
    org_id = _org_id(current_user)
    try:
        with SessionLocal() as db:
            q = db.query(AvisModel).order_by(desc(AvisModel.id))
            if org_id is not None:
                q = q.filter(AvisModel.org_id == org_id)
            if sentiment and sentiment.lower() not in ("tous", "all"):
                q = q.filter(AvisModel.sentiment.ilike(f"%{sentiment}%"))
            rows = q.limit(5000).all()
        data = [
            {"ID": r.id, "Texte": r.texte, "Sentiment": r.sentiment,
             "Confiance (%)": r.score_confiance, "Source": r.source,
             "Date": str(r.date_analyse)[:10] if r.date_analyse else None,
             "Produit": r.produit, "Région": r.region}
            for r in rows
        ]
        df_export = pd.DataFrame(data)
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df_export.to_excel(writer, index=False, sheet_name="Avis clients")
            ws = writer.sheets["Avis clients"]
            for col in ws.columns:
                max_len = max((len(str(cell.value or "")) for cell in col), default=10)
                ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 60)
        buffer.seek(0)
        nom = f"avis_sentimentci_{__import__('datetime').date.today()}.xlsx"
        return StreamingResponse(
            buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{nom}"'},
        )
    except Exception as e:
        logger.error("Erreur export Excel : %s", e)
        raise HTTPException(500, f"Erreur export : {e}")


@app.get("/rapport/pdf", tags=["Rapport"])
def generer_rapport_pdf(current_user: dict = Depends(get_current_user)):
    try:
        from fpdf import FPDF
        from datetime import datetime as dt
    except ImportError:
        raise HTTPException(503, "fpdf2 non installe. pip install fpdf2")

    # Helvetica ne supporte que Latin-1 — on remplace les caracteres hors-plage
    _REMAP = str.maketrans({
        "—": "-", "–": "-", "…": "...",
        "‘": "'", "’": "'", "“": '"', "”": '"',
        "«": '"', "»": '"', "•": "*",
    })
    def _s(text: str) -> str:
        text = text.translate(_REMAP)
        return "".join(c if ord(c) < 256 else "?" for c in text)

    org_id = _org_id(current_user)
    stats  = db_stats(org_id=org_id)
    sat    = stats["satisfaction"]
    total  = stats["total"] or 1

    # Recuperer tous les avis groupes par sentiment
    from database.db import SessionLocal, Avis as AvisModel
    from sqlalchemy import desc
    avis_par_cat: dict[str, list] = {"Positif": [], "Negatif": [], "Neutre": []}
    with SessionLocal() as db:
        q = db.query(AvisModel).order_by(desc(AvisModel.id))
        if org_id is not None:
            q = q.filter(AvisModel.org_id == org_id)
        for row in q.all():
            sent = (row.sentiment or "Neutre").strip()
            # normalise Negatif/Négatif -> Negatif
            if "gatif" in sent or "gé" in sent.lower():
                sent = "Negatif"
            elif "ositif" in sent:
                sent = "Positif"
            else:
                sent = "Neutre"
            avis_par_cat[sent].append(row)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # En-tete
    pdf.set_fill_color(247, 127, 0)
    pdf.rect(0, 0, 210, 18, "F")
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(10, 4)
    pdf.cell(0, 10, "SentimentCI - Rapport Strategique", ln=True)
    pdf.set_text_color(44, 26, 6)
    pdf.set_xy(10, 22)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, f"Genere le {dt.now().strftime('%d/%m/%Y a %H:%M')} | Analyse des avis clients", ln=True)
    pdf.ln(4)

    # Section 1 : Indicateurs
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "1. Indicateurs cles", ln=True)
    pdf.set_font("Helvetica", "", 10)
    kpis = [
        ("Total avis analyses", str(stats["total"])),
        ("Avis positifs",  f"{stats['positifs']} ({stats['positifs']/total*100:.1f}%)"),
        ("Avis negatifs",  f"{stats['negatifs']} ({stats['negatifs']/total*100:.1f}%)"),
        ("Avis neutres",   f"{stats['neutres']}  ({stats['neutres']/total*100:.1f}%)"),
        ("Score de satisfaction", f"{sat:.1f}%"),
        ("Nombre d'analyses enregistrees", str(stats["nb_analyses"])),
    ]
    for label, val in kpis:
        pdf.set_font("Helvetica", "B", 10); pdf.cell(90, 7, _s(label) + " :", border=0)
        pdf.set_font("Helvetica", "", 10);  pdf.cell(0,  7, _s(val), ln=True)

    # Section 2 : Recommandations
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "2. Recommandations strategiques", ln=True)
    pdf.set_font("Helvetica", "", 10)
    if sat < 50:
        recos = ["Identifier et traiter les causes profondes des avis negatifs.",
                 "Mettre en place un dispositif de gestion des reclamations.",
                 "Declencher un audit qualite complet.",
                 "Contacter directement les clients insatisfaits."]
    elif sat <= 70:
        recos = ["Analyser en detail les avis negatifs et neutres.",
                 "Mettre en place un suivi mensuel de la satisfaction.",
                 "Former les equipes sur les points de friction identifies.",
                 "Tester des actions correctives ciblees."]
    else:
        recos = ["Maintenir les standards de qualite actuels.",
                 "Partager les resultats avec toutes les equipes.",
                 "Analyser les avis negatifs restants pour progresser.",
                 "Viser 85%+ de satisfaction d'ici 6 mois."]
    for i, r in enumerate(recos, 1):
        pdf.cell(0, 7, f"  {i}. {r}", ln=True)

    # Section 3 : Avis par categorie
    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "3. Avis clients par categorie", ln=True)

    CATEGORIES = [
        ("Positif",  (34, 139, 34)),   # vert
        ("Negatif",  (200, 50,  50)),  # rouge
        ("Neutre",   (100, 100, 180)), # bleu-gris
    ]
    LABELS = {"Positif": "Positifs", "Negatif": "Negatifs", "Neutre": "Neutres"}

    for cat, couleur in CATEGORIES:
        rows = avis_par_cat[cat]
        pdf.ln(3)
        # Sous-titre colore
        pdf.set_fill_color(*couleur)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, f"  Avis {LABELS[cat]} ({len(rows)})", ln=True, fill=True)
        pdf.set_text_color(30, 30, 30)

        if not rows:
            pdf.set_font("Helvetica", "I", 9)
            pdf.cell(0, 6, "  Aucun avis dans cette categorie.", ln=True)
            continue

        for idx, row in enumerate(rows, 1):
            pdf.set_font("Helvetica", "B", 9)
            date_str = str(row.date_analyse)[:10] if row.date_analyse else "N/A"
            conf_str = f"{row.score_confiance:.0f}%" if row.score_confiance else "N/A"
            src_str  = _s(row.source or "N/A")
            meta = f"#{idx}  |  Date : {date_str}  |  Source : {src_str}  |  Confiance : {conf_str}"
            pdf.cell(0, 6, meta, ln=True)

            pdf.set_font("Helvetica", "", 9)
            texte = _s(row.texte or "")
            # Tronquer si trop long pour la lisibilite
            if len(texte) > 300:
                texte = texte[:297] + "..."
            pdf.multi_cell(0, 5, f"  {texte}")
            pdf.ln(1)

    # Pied de page
    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(154, 112, 80)
    pdf.cell(0, 5, "SentimentCI - Plateforme d'analyse des avis clients", ln=True, align="C")

    buf = io.BytesIO(pdf.output())
    buf.seek(0)
    return StreamingResponse(
        buf, media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=rapport_sentimentci_{dt.now().strftime('%Y%m%d_%H%M')}.pdf"},
    )


# ── Intégrations & Webhooks ──────────────────────────────────────────────────

class CreateIntegrationBody(BaseModel):
    platform: str   # google | whatsapp | facebook | instagram | custom
    nom: str


@app.get("/integrations", tags=["Intégrations"])
def lister_integrations(current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(403, "Organisation requise.")
    return {"integrations": get_integrations(org_id)}


@app.post("/integrations", tags=["Intégrations"])
def creer_integration_route(body: CreateIntegrationBody, current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(403, "Organisation requise.")
    platforms_valides = {"google", "whatsapp", "facebook", "instagram", "custom"}
    if body.platform not in platforms_valides:
        raise HTTPException(422, f"Plateforme invalide. Valeurs : {', '.join(platforms_valides)}")
    integ = creer_integration(org_id, body.platform, body.nom.strip())
    creer_notification(
        org_id, "succes",
        f"Intégration {body.platform.capitalize()} activée",
        f"Le webhook pour «{body.nom}» est prêt. Copiez l'URL depuis la page Intégrations."
    )
    return integ


@app.delete("/integrations/{integ_id}", tags=["Intégrations"])
def supprimer_integration_route(integ_id: int, current_user: dict = Depends(get_current_user)):
    org_id = _org_id(current_user)
    if not org_id:
        raise HTTPException(403, "Organisation requise.")
    supprimer_integration(integ_id, org_id)
    return {"ok": True}


# ── Endpoint webhook public (sans auth JWT) ───────────────────────────────────
class WebhookAvisBody(BaseModel):
    text:     Optional[str] = None
    reviews:  Optional[list] = None
    platform: Optional[str] = "custom"
    rating:   Optional[float] = None
    author:   Optional[str] = None


@app.post("/webhook/{webhook_token}", tags=["Webhooks"])
def recevoir_webhook(webhook_token: str, body: WebhookAvisBody):
    """
    Endpoint public — reçoit des avis depuis une intégration externe.
    Authentification par webhook_token (généré à la création de l'intégration).
    """
    integ = get_integration_by_token(webhook_token)
    if not integ:
        raise HTTPException(404, "Token webhook invalide ou intégration désactivée.")

    # Collecter tous les textes à analyser
    textes: list[str] = []
    if body.reviews:
        for r in body.reviews:
            if isinstance(r, dict):
                t = r.get("text") or r.get("texte") or r.get("comment") or r.get("body") or ""
            else:
                t = str(r)
            if t.strip():
                textes.append(t.strip())
    elif body.text and body.text.strip():
        textes.append(body.text.strip())

    if not textes:
        raise HTTPException(422, "Aucun texte d'avis trouvé dans la requête.")

    sentiments: list[str] = []
    org_id = integ.org_id
    source = f"webhook_{integ.platform}"

    for texte in textes:
        try:
            res = _predire_cascade(texte)
            sentiment = normaliser(res.get("sentiment", "Neutre"))
            confiance = float(res.get("score_confiance") or 0)
        except Exception:
            sentiment, confiance = "Neutre", 0.0
        sauvegarder_avis(texte, sentiment, confiance, source=source, org_id=org_id)
        sentiments.append(sentiment)

    stats = calc_stats(sentiments)
    sauvegarder_analyse(stats, source=source, org_id=org_id)
    enregistrer_webhook_avis(webhook_token, len(textes))

    # Alerte si forte proportion de négatifs
    if stats["total"] >= 3 and stats["negatifs"] / stats["total"] > 0.6:
        creer_notification(
            org_id, "alerte",
            f"Alerte : {stats['negatifs']} avis négatifs via {integ.platform.capitalize()}",
            f"{stats['negatifs']}/{stats['total']} avis négatifs reçus depuis {integ.nom}. "
            f"Score satisfaction : {stats['satisfaction']}%",
        )

    return {
        "ok": True,
        "nb_analyses": len(textes),
        "statistiques": stats,
        "integration": integ.nom,
    }


# ── Analytics avancées (NPS, réputation, keywords) ───────────────────────────
@app.get("/analytics/avancees", tags=["Statistiques"])
def analytics_avancees(current_user: dict = Depends(get_current_user)):
    org_id  = _org_id(current_user)
    stats   = db_stats(org_id)
    total   = stats["total"]
    pos     = stats["positifs"]
    neg     = stats["negatifs"]
    neu     = stats["neutres"]
    sat     = stats["satisfaction"]

    pct_pos = pos / total * 100 if total else 0.0
    pct_neg = neg / total * 100 if total else 0.0
    pct_neu = neu / total * 100 if total else 0.0
    nps     = round(pct_pos - pct_neg, 1)

    # Score réputation 0-100 : satisfaction (70 %) + NPS normalisé (30 %)
    if total == 0:
        score_reputation = 0.0
    else:
        nps_norm         = (nps + 100) / 2   # ramène [-100,+100] → [0,100]
        score_reputation = round(sat * 0.7 + nps_norm * 0.3, 1)

    keywords = get_top_keywords(org_id, limit=20)

    return {
        "nps":              nps,
        "score_reputation": score_reputation,
        "satisfaction":     sat,
        "total":            total,
        "promoteurs":       pos,
        "passifs":          neu,
        "detracteurs":      neg,
        "pct_promoteurs":   round(pct_pos, 1),
        "pct_passifs":      round(pct_neu, 1),
        "pct_detracteurs":  round(pct_neg, 1),
        "keywords":         keywords,
    }


# ── Recommandations IA ────────────────────────────────────────────────────────
@app.get("/recommandations", tags=["Statistiques"])
def get_recommandations_route(current_user: dict = Depends(get_current_user)):
    org_id  = _org_id(current_user)
    stats   = db_stats(org_id)
    total   = stats["total"]
    sat     = stats["satisfaction"]
    pos     = stats["positifs"]
    neg     = stats["negatifs"]
    pct_pos = pos / total * 100 if total else 0.0
    pct_neg = neg / total * 100 if total else 0.0
    nps     = round(pct_pos - pct_neg, 1)

    keywords   = get_top_keywords(org_id, limit=20)
    mots_set   = {k["mot"] for k in keywords[:12]}

    LIVRAISON  = {"livraison","délai","retard","lent","attente","expédition","colis"}
    QUALITE    = {"qualité","défaut","cassé","mauvais","médiocre","abîmé","rouillé"}
    SERVICE    = {"service","accueil","personnel","réponse","contact","support","équipe"}
    PRIX       = {"prix","cher","coût","tarif","facture","montant"}

    recos: list[dict] = []

    # ── Satisfaction ───────────────────────────────────────────────────────────
    if sat < 40:
        recos.append({
            "priorite": "haute",
            "categorie": "Satisfaction critique",
            "titre": "Plan d'urgence — satisfaction client",
            "description": (
                f"Taux de satisfaction critique ({sat:.1f} %). "
                "Lancez immédiatement une enquête rapide auprès de vos clients, "
                "contactez directement les plus mécontents et mettez en place "
                "un plan correctif visible sous 7 jours."
            ),
            "impact": "Élevé", "effort": "Élevé", "delai": "7 jours",
        })
    elif sat < 60:
        recos.append({
            "priorite": "haute",
            "categorie": "Amélioration satisfaction",
            "titre": "Programme de remontée de satisfaction",
            "description": (
                f"Satisfaction de {sat:.1f} % — sous le seuil recommandé de 70 %. "
                "Analysez les avis négatifs par catégorie, identifiez les 3 principaux "
                "irritants et priorisez leur correction dans votre backlog produit."
            ),
            "impact": "Élevé", "effort": "Moyen", "delai": "30 jours",
        })
    elif sat >= 80:
        recos.append({
            "priorite": "normale",
            "categorie": "Capitalisation",
            "titre": "Transformer la satisfaction en croissance",
            "description": (
                f"Excellente satisfaction ({sat:.1f} %). "
                "Convertissez vos clients satisfaits en ambassadeurs : demandez "
                "des témoignages publics, lancez un programme de parrainage et "
                "mettez en avant vos scores sur vos supports marketing."
            ),
            "impact": "Élevé", "effort": "Faible", "delai": "15 jours",
        })

    # ── NPS ────────────────────────────────────────────────────────────────────
    if nps < -20:
        recos.append({
            "priorite": "haute",
            "categorie": "NPS défavorable",
            "titre": "Récupérer les détracteurs",
            "description": (
                f"Votre NPS est de {nps:.0f} (zone rouge). "
                "Les clients mécontents risquent de nuire à votre réputation en ligne. "
                "Contactez-les individuellement, proposez un geste commercial concret "
                "et documentez les résolutions pour améliorer vos process."
            ),
            "impact": "Élevé", "effort": "Élevé", "delai": "14 jours",
        })
    elif 0 <= nps < 20:
        recos.append({
            "priorite": "moyenne",
            "categorie": "NPS neutre",
            "titre": "Faire basculer les passifs en promoteurs",
            "description": (
                f"NPS de {nps:.0f} — zone neutre. Vos clients ne vous recommandent pas spontanément. "
                "Améliorez l'expérience post-achat : suivi personnalisé, offres de fidélité, "
                "surprises positives pour dépasser les attentes."
            ),
            "impact": "Moyen", "effort": "Moyen", "delai": "30 jours",
        })
    elif nps >= 30:
        recos.append({
            "priorite": "normale",
            "categorie": "NPS favorable",
            "titre": "Programme de recommandation clients",
            "description": (
                f"NPS de {nps:.0f} — excellent ! "
                "Mettez en place un programme de parrainage structuré : "
                "récompensez les promoteurs pour chaque nouveau client amené "
                "et créez un cercle vertueux de croissance organique."
            ),
            "impact": "Élevé", "effort": "Moyen", "delai": "30 jours",
        })

    # ── Mots-clés thématiques ──────────────────────────────────────────────────
    if mots_set & LIVRAISON:
        recos.append({
            "priorite": "moyenne",
            "categorie": "Logistique",
            "titre": "Optimiser la chaîne de livraison",
            "description": (
                "Les termes liés à la livraison ressortent fréquemment dans vos avis. "
                "Revoyez vos délais annoncés, proposez un suivi en temps réel, "
                "et communiquez proactivement en cas de retard pour désamorcer la frustration."
            ),
            "impact": "Élevé", "effort": "Moyen", "delai": "30 jours",
        })
    if mots_set & QUALITE:
        recos.append({
            "priorite": "haute",
            "categorie": "Qualité produit",
            "titre": "Renforcer le contrôle qualité",
            "description": (
                "Des problèmes de qualité produit sont détectés dans les avis. "
                "Renforcez les contrôles avant expédition, simplifiez la procédure "
                "de retour/échange et analysez les retours récurrents pour corriger "
                "la source du problème."
            ),
            "impact": "Élevé", "effort": "Élevé", "delai": "14 jours",
        })
    if mots_set & SERVICE:
        recos.append({
            "priorite": "moyenne",
            "categorie": "Service client",
            "titre": "Améliorer la réactivité du support",
            "description": (
                "Le service client est fréquemment mentionné. "
                "Ciblez un délai de réponse < 24 h, créez une FAQ pour les questions récurrentes "
                "et formez vos équipes à l'empathie active et à la résolution au premier contact."
            ),
            "impact": "Moyen", "effort": "Moyen", "delai": "21 jours",
        })
    if mots_set & PRIX:
        recos.append({
            "priorite": "moyenne",
            "categorie": "Politique tarifaire",
            "titre": "Améliorer la perception valeur / prix",
            "description": (
                "Le prix est souvent évoqué. Sans nécessairement baisser les tarifs, "
                "renforcez la communication sur la valeur apportée, créez des offres "
                "groupées attractives et envisagez un programme de fidélité pour "
                "récompenser les clients réguliers."
            ),
            "impact": "Moyen", "effort": "Faible", "delai": "21 jours",
        })

    # ── Volume données ─────────────────────────────────────────────────────────
    if total < 10:
        recos.append({
            "priorite": "moyenne",
            "categorie": "Collecte de données",
            "titre": "Enrichir votre base d'avis",
            "description": (
                f"Seulement {total} avis analysés — les recommandations seront plus précises "
                "avec davantage de données. Importez vos avis via CSV, connectez votre "
                "site via webhook ou utilisez l'analyse en lot pour traiter un historique existant."
            ),
            "impact": "Élevé", "effort": "Faible", "delai": "7 jours",
        })

    # ── Veille continue ────────────────────────────────────────────────────────
    recos.append({
        "priorite": "normale",
        "categorie": "Veille automatique",
        "titre": "Activer les alertes email automatiques",
        "description": (
            "Configurez des alertes pour être notifié dès qu'un lot d'avis négatifs "
            "dépasse votre seuil cible. Paramètres → Organisation → Alertes email. "
            "Une réaction rapide aux crises de satisfaction est un avantage concurrentiel majeur."
        ),
        "impact": "Moyen", "effort": "Faible", "delai": "1 jour",
    })

    ordre = {"haute": 0, "moyenne": 1, "normale": 2}
    recos.sort(key=lambda r: ordre.get(r["priorite"], 3))

    return {
        "recommandations": recos,
        "contexte": {
            "satisfaction": sat,
            "nps": nps,
            "total": total,
            "pct_negatifs": round(pct_neg, 1),
            "pct_positifs": round(pct_pos, 1),
        },
    }
