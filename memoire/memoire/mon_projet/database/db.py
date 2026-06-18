"""
database/db.py — Couche d'accès aux données SentimentCI
Supporte PostgreSQL (DATABASE_URL env) ou SQLite (fallback).
Inclut : Organisation, MembreOrg, Notification, ApiKey + migration automatique.
"""
from __future__ import annotations

import os
import secrets
import hashlib
from datetime import datetime

from sqlalchemy import (
    Column, DateTime, Float, ForeignKey, Integer, String, Text, create_engine, text
)
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_DATABASE_URL = os.environ.get("DATABASE_URL")
if _DATABASE_URL:
    if _DATABASE_URL.startswith("postgres://"):
        _DATABASE_URL = _DATABASE_URL.replace("postgres://", "postgresql://", 1)
    DB_URL = _DATABASE_URL
    engine = create_engine(DB_URL, pool_pre_ping=True)
else:
    DB_PATH = os.path.join(ROOT, "sentimentci.db")
    DB_URL  = f"sqlite:///{DB_PATH}"
    engine  = create_engine(DB_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


class Base(DeclarativeBase):
    pass


class Organisation(Base):
    __tablename__ = "organisations"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    nom              = Column(String,  nullable=False)
    slug             = Column(String,  unique=True, nullable=False)
    plan             = Column(String,  default="gratuit")   # gratuit | pro | entreprise
    owner_id         = Column(Integer, ForeignKey("users.id"), nullable=False)
    invite_code      = Column(String,  unique=True, nullable=False)
    max_analyses     = Column(Integer, default=500)
    nb_analyses_mois = Column(Integer, default=0)
    created_at       = Column(DateTime, default=datetime.utcnow)
    # Configuration alertes email
    alerte_email     = Column(String,  nullable=True)   # destinataire des alertes
    seuil_alerte     = Column(Integer, default=60)      # % satisfaction seuil d'alerte
    smtp_host        = Column(String,  nullable=True)
    smtp_port        = Column(Integer, default=587)
    smtp_user        = Column(String,  nullable=True)
    smtp_password    = Column(String,  nullable=True)


class User(Base):
    __tablename__ = "users"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    nom              = Column(String,  nullable=False)
    email            = Column(String,  nullable=False, unique=True)
    hashed_password  = Column(String,  nullable=False)
    role             = Column(String,  default="user")
    org_id           = Column(Integer, ForeignKey("organisations.id"), nullable=True)
    onboarding_done  = Column(Integer, default=0)
    created_at       = Column(DateTime, default=datetime.utcnow)


class MembreOrg(Base):
    __tablename__ = "membres_org"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    org_id     = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    user_id    = Column(Integer, ForeignKey("users.id"),         nullable=False)
    role       = Column(String,  default="membre")   # owner | admin | membre
    created_at = Column(DateTime, default=datetime.utcnow)


class Analyse(Base):
    __tablename__ = "analyses"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    org_id       = Column(Integer, ForeignKey("organisations.id"), nullable=True)
    date         = Column(String,  nullable=True)
    source       = Column(String,  nullable=True)
    total        = Column(Integer, default=0)
    positifs     = Column(Integer, default=0)
    negatifs     = Column(Integer, default=0)
    neutres      = Column(Integer, default=0)
    satisfaction = Column(Float,   default=0.0)
    notes        = Column(Text,    nullable=True)


class Avis(Base):
    __tablename__ = "avis"

    id              = Column(Integer, primary_key=True, autoincrement=True)
    org_id          = Column(Integer, ForeignKey("organisations.id"), nullable=True)
    analyse_id      = Column(Integer, ForeignKey("analyses.id"),      nullable=True)
    texte           = Column(Text,    nullable=False)
    sentiment       = Column(String,  nullable=False)
    score_confiance = Column(Float,   nullable=True)
    source          = Column(String,  default="manuel")
    produit         = Column(String,  nullable=True)
    region          = Column(String,  nullable=True)
    date_analyse    = Column(DateTime, default=datetime.utcnow)


class Annotation(Base):
    __tablename__ = "annotations"

    id     = Column(Integer, primary_key=True, autoincrement=True)
    org_id = Column(Integer, ForeignKey("organisations.id"), nullable=True)
    date   = Column(String,  nullable=True)
    texte  = Column(Text,    nullable=False)
    label  = Column(String,  nullable=False)
    source = Column(String,  nullable=True)


class Notification(Base):
    __tablename__ = "notifications"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    org_id     = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    user_id    = Column(Integer, ForeignKey("users.id"),         nullable=True)
    type       = Column(String,  nullable=False)   # alerte | info | succes | avertissement
    titre      = Column(String,  nullable=False)
    message    = Column(Text,    nullable=True)
    lu         = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class ApiKey(Base):
    __tablename__ = "api_keys"

    id                   = Column(Integer, primary_key=True, autoincrement=True)
    org_id               = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    user_id              = Column(Integer, ForeignKey("users.id"),         nullable=False)
    nom                  = Column(String,  nullable=False)
    key_hash             = Column(String,  nullable=False, unique=True)
    key_prefix           = Column(String,  nullable=False)
    actif                = Column(Integer, default=1)
    nb_requetes          = Column(Integer, default=0)
    created_at           = Column(DateTime, default=datetime.utcnow)
    derniere_utilisation = Column(DateTime, nullable=True)


class Integration(Base):
    __tablename__ = "integrations"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    org_id           = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    platform         = Column(String,  nullable=False)   # google | whatsapp | facebook | instagram | custom
    nom              = Column(String,  nullable=False)
    actif            = Column(Integer, default=1)
    webhook_token    = Column(String,  unique=True, nullable=False)
    nb_avis_recus    = Column(Integer, default=0)
    derniere_synchro = Column(DateTime, nullable=True)
    config           = Column(Text,    nullable=True)  # JSON config optionnel
    created_at       = Column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(bind=engine)


# ── Migration automatique ────────────────────────────────────────────────────────
def migrate_db():
    """Ajoute les colonnes manquantes sur les tables existantes (idempotent)."""
    colonnes = [
        ("users",         "org_id",          "INTEGER"),
        ("users",         "onboarding_done", "INTEGER DEFAULT 0"),
        ("avis",          "org_id",          "INTEGER"),
        ("analyses",      "org_id",          "INTEGER"),
        ("annotations",   "org_id",          "INTEGER"),
        ("organisations", "alerte_email",    "TEXT"),
        ("organisations", "seuil_alerte",    "INTEGER DEFAULT 60"),
        ("organisations", "smtp_host",       "TEXT"),
        ("organisations", "smtp_port",       "INTEGER DEFAULT 587"),
        ("organisations", "smtp_user",       "TEXT"),
        ("organisations", "smtp_password",   "TEXT"),
    ]
    with engine.connect() as conn:
        for table, col, col_type in colonnes:
            try:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}"))
                conn.commit()
            except Exception:
                pass  # colonne déjà présente


# ── Dépendance FastAPI ─────────────────────────────────────────────────────────
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Helpers Organisation ────────────────────────────────────────────────────────
def _gen_slug(nom: str) -> str:
    import re
    base = re.sub(r"[^a-z0-9]+", "-", nom.lower().strip()).strip("-")[:40]
    suffix = secrets.token_hex(3)
    return f"{base}-{suffix}"


def creer_organisation(nom: str, owner_id: int, plan: str = "gratuit") -> Organisation:
    with SessionLocal() as db:
        slug        = _gen_slug(nom)
        invite_code = secrets.token_urlsafe(6).upper()
        org = Organisation(
            nom=nom, slug=slug, plan=plan,
            owner_id=owner_id, invite_code=invite_code,
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        # Ajouter le créateur comme owner dans membres_org
        membre = MembreOrg(org_id=org.id, user_id=owner_id, role="owner")
        db.add(membre)
        db.commit()
        db.refresh(org)   # refresh after final commit so attributes are loaded
        db.expunge(org)   # detach with loaded data so callers can access attrs post-session
        return org


def get_organisation(org_id: int) -> Organisation | None:
    with SessionLocal() as db:
        return db.query(Organisation).filter(Organisation.id == org_id).first()


def get_org_by_invite(invite_code: str) -> Organisation | None:
    with SessionLocal() as db:
        return db.query(Organisation).filter(
            Organisation.invite_code == invite_code.upper().strip()
        ).first()


def get_membres_org(org_id: int) -> list[dict]:
    with SessionLocal() as db:
        rows = (
            db.query(MembreOrg, User)
            .join(User, MembreOrg.user_id == User.id)
            .filter(MembreOrg.org_id == org_id)
            .all()
        )
        return [
            {
                "id": m.id,
                "user_id": u.id,
                "nom": u.nom,
                "email": u.email,
                "role": m.role,
                "created_at": str(m.created_at)[:10] if m.created_at else None,
            }
            for m, u in rows
        ]


def rejoindre_organisation(invite_code: str, user_id: int) -> Organisation | None:
    org = get_org_by_invite(invite_code)
    if not org:
        return None
    with SessionLocal() as db:
        # Vérifier si déjà membre
        existing = db.query(MembreOrg).filter(
            MembreOrg.org_id == org.id,
            MembreOrg.user_id == user_id,
        ).first()
        if existing:
            return org
        membre = MembreOrg(org_id=org.id, user_id=user_id, role="membre")
        db.add(membre)
        # Mettre à jour l'org_id du user
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.org_id = org.id
        db.commit()
    return org


def set_user_onboarding(user_id: int):
    with SessionLocal() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.onboarding_done = 1
            db.commit()


def update_org_role(org_id: int, user_id: int, new_role: str):
    with SessionLocal() as db:
        m = db.query(MembreOrg).filter(
            MembreOrg.org_id == org_id,
            MembreOrg.user_id == user_id,
        ).first()
        if m:
            m.role = new_role
            db.commit()


def remove_membre(org_id: int, user_id: int):
    with SessionLocal() as db:
        db.query(MembreOrg).filter(
            MembreOrg.org_id == org_id,
            MembreOrg.user_id == user_id,
        ).delete()
        db.commit()


# ── Helpers Utilisateurs ──────────────────────────────────────────────────────
def creer_user(nom: str, email: str, hashed_password: str, role: str = "user") -> User:
    with SessionLocal() as db:
        user = User(nom=nom, email=email, hashed_password=hashed_password, role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


def get_user_by_email(email: str) -> User | None:
    with SessionLocal() as db:
        return db.query(User).filter(User.email == email).first()


def get_user_by_id(user_id: int) -> User | None:
    with SessionLocal() as db:
        return db.query(User).filter(User.id == user_id).first()


def update_user(user_id: int, nom: str | None = None, email: str | None = None, hashed_password: str | None = None):
    with SessionLocal() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            if nom is not None:
                user.nom = nom
            if email is not None:
                user.email = email
            if hashed_password is not None:
                user.hashed_password = hashed_password
            db.commit()
            db.refresh(user)
            return user
    return None


def set_user_org(user_id: int, org_id: int):
    with SessionLocal() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.org_id = org_id
            db.commit()


# ── Helpers API Keys ──────────────────────────────────────────────────────────
def creer_api_key(org_id: int, user_id: int, nom: str) -> dict:
    raw_key   = f"sci_{secrets.token_urlsafe(32)}"
    key_hash  = hashlib.sha256(raw_key.encode()).hexdigest()
    key_prefix = raw_key[:12]
    with SessionLocal() as db:
        ak = ApiKey(
            org_id=org_id, user_id=user_id, nom=nom,
            key_hash=key_hash, key_prefix=key_prefix,
        )
        db.add(ak)
        db.commit()
        db.refresh(ak)
        return {"id": ak.id, "nom": ak.nom, "raw_key": raw_key,
                "key_prefix": key_prefix, "created_at": str(ak.created_at)[:10]}


def get_api_keys(org_id: int) -> list[dict]:
    with SessionLocal() as db:
        rows = db.query(ApiKey).filter(ApiKey.org_id == org_id, ApiKey.actif == 1).all()
        return [
            {
                "id": r.id,
                "nom": r.nom,
                "key_prefix": r.key_prefix,
                "nb_requetes": r.nb_requetes,
                "created_at": str(r.created_at)[:10] if r.created_at else None,
                "derniere_utilisation": str(r.derniere_utilisation)[:10] if r.derniere_utilisation else None,
            }
            for r in rows
        ]


def verifier_api_key(raw_key: str) -> dict | None:
    """Vérifie une clé API et retourne les infos org/user si valide."""
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    with SessionLocal() as db:
        ak = db.query(ApiKey).filter(ApiKey.key_hash == key_hash, ApiKey.actif == 1).first()
        if not ak:
            return None
        ak.nb_requetes += 1
        ak.derniere_utilisation = datetime.utcnow()
        db.commit()
        org = db.query(Organisation).filter(Organisation.id == ak.org_id).first()
        user = db.query(User).filter(User.id == ak.user_id).first()
        return {
            "org_id": ak.org_id,
            "user_id": ak.user_id,
            "nom": user.nom if user else "",
            "email": user.email if user else "",
            "role": "membre",
            "org_role": "admin",
            "sub": str(ak.user_id),
            "plan": org.plan if org else "gratuit",
        }


def supprimer_api_key(key_id: int, org_id: int):
    with SessionLocal() as db:
        ak = db.query(ApiKey).filter(ApiKey.id == key_id, ApiKey.org_id == org_id).first()
        if ak:
            ak.actif = 0
            db.commit()


# ── Helpers Notifications ─────────────────────────────────────────────────────
def creer_notification(org_id: int, type: str, titre: str, message: str = "", user_id: int | None = None):
    with SessionLocal() as db:
        notif = Notification(
            org_id=org_id, user_id=user_id,
            type=type, titre=titre, message=message,
        )
        db.add(notif)
        db.commit()


def get_notifications(org_id: int, user_id: int | None = None, limit: int = 30) -> list[dict]:
    with SessionLocal() as db:
        q = db.query(Notification).filter(Notification.org_id == org_id)
        rows = q.order_by(Notification.id.desc()).limit(limit).all()
        return [
            {
                "id": r.id,
                "type": r.type,
                "titre": r.titre,
                "message": r.message,
                "lu": bool(r.lu),
                "created_at": str(r.created_at)[:16] if r.created_at else None,
            }
            for r in rows
        ]


def marquer_lu(notif_id: int, org_id: int):
    with SessionLocal() as db:
        n = db.query(Notification).filter(Notification.id == notif_id, Notification.org_id == org_id).first()
        if n:
            n.lu = 1
            db.commit()


def marquer_tout_lu(org_id: int):
    with SessionLocal() as db:
        db.query(Notification).filter(Notification.org_id == org_id, Notification.lu == 0).update({"lu": 1})
        db.commit()


def nb_non_lues(org_id: int) -> int:
    with SessionLocal() as db:
        return db.query(Notification).filter(Notification.org_id == org_id, Notification.lu == 0).count()


# ── Helpers Données (org-aware) ───────────────────────────────────────────────
def get_statistiques(org_id: int | None = None) -> dict:
    with SessionLocal() as db:
        from sqlalchemy import func
        q = db.query(
            func.sum(Analyse.total),
            func.sum(Analyse.positifs),
            func.sum(Analyse.negatifs),
            func.sum(Analyse.neutres),
            func.count(Analyse.id),
        )
        if org_id is not None:
            q = q.filter(Analyse.org_id == org_id)
        row = q.one()
        total    = int(row[0] or 0)
        positifs = int(row[1] or 0)
        negatifs = int(row[2] or 0)
        neutres  = int(row[3] or 0)
        nb       = int(row[4] or 0)
        t        = positifs + negatifs + neutres
    return {
        "total": t, "positifs": positifs, "negatifs": negatifs, "neutres": neutres,
        "satisfaction": round(positifs / t * 100, 1) if t else 0.0,
        "nb_analyses": nb,
    }


def get_evolution(debut: str | None = None, fin: str | None = None, org_id: int | None = None) -> list[dict]:
    with SessionLocal() as db:
        from sqlalchemy import func
        q = (
            db.query(
                func.substr(Analyse.date, 1, 7).label("mois"),
                func.sum(Analyse.positifs).label("positifs"),
                func.sum(Analyse.negatifs).label("negatifs"),
                func.sum(Analyse.neutres).label("neutres"),
                func.sum(Analyse.total).label("total"),
            )
            .filter(Analyse.date.isnot(None))
        )
        if org_id is not None:
            q = q.filter(Analyse.org_id == org_id)
        if debut:
            q = q.filter(Analyse.date >= debut + "-01")
        if fin:
            q = q.filter(Analyse.date <= fin + "-31")
        rows = q.group_by("mois").order_by("mois").all()
    return [
        {
            "mois": r.mois,
            "positifs": int(r.positifs or 0),
            "negatifs": int(r.negatifs or 0),
            "neutres":  int(r.neutres  or 0),
            "total":    int(r.total    or 0),
            "satisfaction": round(int(r.positifs or 0) / int(r.total or 1) * 100, 1),
        }
        for r in rows
    ]


def sauvegarder_avis(
    texte: str,
    sentiment: str,
    score_confiance: float | None = None,
    source: str = "manuel",
    produit: str | None = None,
    region: str | None = None,
    org_id: int | None = None,
) -> Avis:
    with SessionLocal() as db:
        avis = Avis(
            texte=texte, sentiment=sentiment,
            score_confiance=score_confiance, source=source,
            produit=produit, region=region, org_id=org_id,
        )
        db.add(avis)
        db.commit()
        db.refresh(avis)
        return avis


def sauvegarder_analyse(stats: dict, source: str = "api", org_id: int | None = None) -> Analyse:
    with SessionLocal() as db:
        analyse = Analyse(
            date=datetime.utcnow().strftime("%Y-%m-%d"),
            source=source,
            total=stats.get("total", 0),
            positifs=stats.get("positifs", 0),
            negatifs=stats.get("negatifs", 0),
            neutres=stats.get("neutres", 0),
            satisfaction=stats.get("satisfaction", 0.0),
            org_id=org_id,
        )
        db.add(analyse)
        db.commit()
        db.refresh(analyse)
        return analyse


def sauvegarder_annotation(
    texte: str,
    label: str,
    note: int | None = None,
    source: str = "annotation_manuelle",
    org_id: int | None = None,
) -> dict:
    with SessionLocal() as db:
        annot = Annotation(
            date=datetime.utcnow().strftime("%Y-%m-%d"),
            texte=texte, label=label, source=source, org_id=org_id,
        )
        db.add(annot)
        avis = Avis(
            texte=texte, sentiment=label, source=source,
            score_confiance=100.0, date_analyse=datetime.utcnow(), org_id=org_id,
        )
        db.add(avis)
        db.commit()
        db.refresh(annot)
        return {"annotation_id": annot.id, "label": label}


def get_annotations(limit: int = 200, org_id: int | None = None) -> list[dict]:
    with SessionLocal() as db:
        q = db.query(Annotation)
        if org_id is not None:
            q = q.filter(Annotation.org_id == org_id)
        rows = q.order_by(Annotation.id.desc()).limit(limit).all()
        return [
            {"id": r.id, "texte": r.texte, "label": r.label, "source": r.source, "date": r.date}
            for r in rows
        ]


# ── Helpers Intégrations ──────────────────────────────────────────────────────
def get_integrations(org_id: int) -> list[dict]:
    with SessionLocal() as db:
        rows = db.query(Integration).filter(
            Integration.org_id == org_id, Integration.actif == 1
        ).all()
        return [_integration_to_dict(r) for r in rows]


def _integration_to_dict(r: Integration) -> dict:
    return {
        "id":               r.id,
        "platform":         r.platform,
        "nom":              r.nom,
        "actif":            bool(r.actif),
        "webhook_token":    r.webhook_token,
        "nb_avis_recus":    r.nb_avis_recus or 0,
        "derniere_synchro": str(r.derniere_synchro)[:16] if r.derniere_synchro else None,
        "created_at":       str(r.created_at)[:10] if r.created_at else None,
    }


def creer_integration(org_id: int, platform: str, nom: str) -> dict:
    token = secrets.token_urlsafe(32)
    with SessionLocal() as db:
        integ = Integration(
            org_id=org_id, platform=platform, nom=nom,
            webhook_token=token,
        )
        db.add(integ)
        db.commit()
        db.refresh(integ)
        return _integration_to_dict(integ)


def get_integration_by_token(token: str) -> Integration | None:
    with SessionLocal() as db:
        return db.query(Integration).filter(
            Integration.webhook_token == token, Integration.actif == 1
        ).first()


def enregistrer_webhook_avis(token: str, nb: int):
    with SessionLocal() as db:
        integ = db.query(Integration).filter(Integration.webhook_token == token).first()
        if integ:
            integ.nb_avis_recus = (integ.nb_avis_recus or 0) + nb
            integ.derniere_synchro = datetime.utcnow()
            db.commit()


def supprimer_integration(integ_id: int, org_id: int):
    with SessionLocal() as db:
        integ = db.query(Integration).filter(
            Integration.id == integ_id, Integration.org_id == org_id
        ).first()
        if integ:
            integ.actif = 0
            db.commit()


# ── Helpers Config alertes & Quota ───────────────────────────────────────────
def get_org_email_config(org_id: int) -> dict:
    with SessionLocal() as db:
        org = db.query(Organisation).filter(Organisation.id == org_id).first()
        if not org:
            return {}
        return {
            "alerte_email":  org.alerte_email,
            "seuil_alerte":  org.seuil_alerte if org.seuil_alerte is not None else 60,
            "smtp_host":     org.smtp_host or "smtp.gmail.com",
            "smtp_port":     org.smtp_port if org.smtp_port is not None else 587,
            "smtp_user":     org.smtp_user,
            "smtp_password": org.smtp_password,
            "nb_analyses_mois": org.nb_analyses_mois or 0,
            "max_analyses":     org.max_analyses or 500,
            "plan":             org.plan or "gratuit",
        }


def update_organisation(org_id: int, nom: str):
    with SessionLocal() as db:
        org = db.query(Organisation).filter(Organisation.id == org_id).first()
        if org:
            org.nom = nom.strip()
            db.commit()


def update_org_email_config(org_id: int, **kwargs):
    with SessionLocal() as db:
        org = db.query(Organisation).filter(Organisation.id == org_id).first()
        if org:
            for k, v in kwargs.items():
                if hasattr(org, k):
                    setattr(org, k, v)
            db.commit()


def check_quota(org_id: int, count: int = 1) -> dict:
    """Retourne {'ok': bool, 'used': int, 'max': int, 'remaining': int, 'plan': str}."""
    with SessionLocal() as db:
        org = db.query(Organisation).filter(Organisation.id == org_id).first()
        if not org:
            return {"ok": True, "used": 0, "max": 500, "remaining": 500, "plan": "gratuit"}
        used      = org.nb_analyses_mois or 0
        max_      = org.max_analyses or 500
        remaining = max(0, max_ - used)
        return {
            "ok":       used < max_,   # bloqué seulement si quota ÉPUISÉ, pas si le lot est trop grand
            "used":     used,
            "max":      max_,
            "remaining": remaining,
            "plan":     org.plan or "gratuit",
            # conservé pour rétro-compatibilité avec le frontend
            "batch_ok": (used + count) <= max_,
            "batch_count": count,
        }


def increment_quota(org_id: int, count: int = 1):
    with SessionLocal() as db:
        org = db.query(Organisation).filter(Organisation.id == org_id).first()
        if org:
            org.nb_analyses_mois = (org.nb_analyses_mois or 0) + count
            db.commit()


_STOP_WORDS_FR = {
    "le","la","les","de","du","des","un","une","et","en","à","au","aux",
    "je","tu","il","elle","nous","vous","ils","elles","mon","ma","mes",
    "son","sa","ses","ce","cet","cette","ces","se","si","que","qui","quoi",
    "dont","où","mais","ou","donc","or","ni","car","ne","pas","plus","très",
    "aussi","avec","sur","sous","par","pour","dans","est","sont","était",
    "être","avoir","a","ont","ai","été","fait","bien","tout","trop","ça",
    "y","on","me","te","lui","leur","leurs","qu","j","l","d","s","m","n","c",
    "même","encore","peu","quand","comme","cela","non","vraiment","assez",
    "alors","puis","ainsi","après","avant","entre","sans","contre","depuis",
    "pendant","toujours","jamais","peut","faut","doit","va","vais","vient",
    "faire","fait","dire","voir","aller","avoir","être","tout","tous","autre",
    "autres","cette","cela","ceux","celle","rien","plus","moins","mieux",
    "merci","bonjour","bonsoir","oui","non","ok","bon","bien","déjà","encore",
}


def get_top_keywords(org_id: int | None = None, limit: int = 15) -> list[dict]:
    """Mots les plus fréquents dans les avis (hors stop-words français)."""
    import re
    from collections import Counter
    with SessionLocal() as db:
        q = db.query(Avis.texte)
        if org_id is not None:
            q = q.filter(Avis.org_id == org_id)
        rows = q.all()
    counter: Counter = Counter()
    for (texte,) in rows:
        if not texte:
            continue
        words = re.findall(r'\b[a-zàâäéèêëîïôùûüç]{3,}\b', texte.lower())
        for w in words:
            if w not in _STOP_WORDS_FR:
                counter[w] += 1
    return [{"mot": mot, "count": cnt} for mot, cnt in counter.most_common(limit)]
