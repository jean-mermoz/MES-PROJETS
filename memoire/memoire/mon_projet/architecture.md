# Architecture — SentimentCI
**Plateforme Intelligente d'Analyse des Avis Clients**
*Master 2 · NLP & Machine Learning · Côte d'Ivoire · 2025*

---

## Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────────┐
│                    SENTIMENTCI PLATFORM                         │
├──────────────┬──────────────┬──────────────┬────────────────────┤
│  Collecte    │  Pipeline    │  ML Layer    │  Présentation      │
│  de données  │  NLP         │              │                    │
│              │              │              │                    │
│  CSV upload  │  nettoyage   │  LR / SVM /  │  Dashboard         │
│  API REST    │  stopwords   │  RandomForest│  Streamlit         │
│  Manuel      │  lemmatisation│  CamemBERT  │  API FastAPI       │
└──────┬───────┴──────┬───────┴──────┬───────┴────────┬───────────┘
       │              │              │                │
       ▼              ▼              ▼                ▼
   Raw text     Clean text     Predictions      Visualisations
                               + confidence     + Alertes
                                                + Recommandations
```

---

## Flux de données

```
Avis client brut
       │
       ▼
┌─────────────────────┐
│  nlp/nettoyage.py   │  → minuscules, URLs, emails, chiffres,
│  Pipeline NLP       │    ponctuation, stopwords FR+EN,
└──────────┬──────────┘    tokenisation, lemmatisation spaCy
           │
           ▼
┌─────────────────────┐
│  TF-IDF Vectorizer  │  → Représentation numérique des textes
│  10 000 features    │    Bigrammes (1,2)
│  ngram (1,2)        │
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     │           │
     ▼           ▼
┌─────────┐  ┌──────────┐
│ Modèle  │  │CamemBERT │
│ ML best │  │(Transfor-│
│ (pkl)   │  │ mers)    │
└────┬────┘  └────┬─────┘
     │             │
     └──────┬──────┘
            │
            ▼
   Sentiment + Confiance
  (Positif / Negatif / Neutre)
            │
     ┌──────┴──────────────────────┐
     │                             │
     ▼                             ▼
┌──────────────┐          ┌────────────────┐
│ database/db  │          │ nlp/themes.py  │
│ SQLite       │          │ LDA → thèmes   │
│ SQLAlchemy   │          │ métier         │
└──────────────┘          └───────┬────────┘
                                  │
                                  ▼
                     ┌────────────────────────┐
                     │ business/              │
                     │ recommandations.py     │
                     │ Règles métier → rapport│
                     └───────────┬────────────┘
                                 │
                                 ▼
                     ┌────────────────────────┐
                     │ alerts/alertes.py      │
                     │ Niveaux : CRITIQUE /   │
                     │ AVERTISSEMENT / NORMAL │
                     └───────────┬────────────┘
                                 │
              ┌──────────────────┴──────────────────┐
              │                                     │
              ▼                                     ▼
   ┌──────────────────┐                  ┌──────────────────┐
   │  dashboard.py    │                  │  api/app.py      │
   │  Streamlit UI    │                  │  FastAPI REST    │
   │  5 pages         │                  │  /analyser       │
   │  Côte d'Ivoire   │                  │  /statistiques   │
   │  design system   │                  │  /historique     │
   └──────────────────┘                  └──────────────────┘
```

---

## Modules détaillés

### 1. Collecte de données
| Source         | Description                              |
|----------------|------------------------------------------|
| CSV upload     | Fichiers d'avis clients (Google Play…)   |
| Saisie manuelle| Zone de texte dans le dashboard          |
| API POST       | Endpoint `/analyser` via HTTP            |

### 2. Pipeline NLP (`nlp/`)
| Étape              | Technologie       |
|--------------------|-------------------|
| Nettoyage texte    | regex, NLTK       |
| Stopwords          | NLTK (FR + EN)    |
| Lemmatisation      | spaCy fr_core_news_sm |
| Extraction thèmes  | LDA (scikit-learn)|

### 3. Machine Learning (`modeles/`)
| Modèle                | Bibliothèque    | Usage              |
|-----------------------|-----------------|--------------------|
| Régression Logistique | scikit-learn    | Baseline rapide    |
| SVM Linéaire          | scikit-learn    | Haute performance  |
| Random Forest         | scikit-learn    | Robustesse         |
| CamemBERT             | HuggingFace     | Modèle avancé FR   |

**Vectorisation** : TF-IDF (10 000 features, bigrammes)

**Sélection** : meilleur F1-score macro sur le jeu de test (20%)

### 4. Base de données (`database/`)
```sql
TABLE avis (
    id              INTEGER PRIMARY KEY,
    texte           TEXT,
    sentiment       VARCHAR,
    score_confiance FLOAT,
    date_analyse    DATETIME,
    source          VARCHAR
)
```
Moteur : **SQLite** via **SQLAlchemy ORM**

### 5. API REST (`api/`)
| Route         | Méthode | Description                    |
|---------------|---------|--------------------------------|
| `/`           | GET     | Message de bienvenue           |
| `/analyser`   | POST    | Analyse un avis texte          |
| `/statistiques`| GET    | Stats globales de la base      |
| `/historique` | GET     | Derniers avis enregistrés      |
| `/docs`       | GET     | Documentation Swagger auto     |

### 6. Dashboard (`dashboard.py`)
| Page                  | Fonctionnalités clés                            |
|-----------------------|--------------------------------------------------|
| Analyse manuelle      | Saisie → sentiment + confiance + sauvegarde BDD |
| Analyse CSV           | Upload → KPIs + camembert + barres + LDA        |
| Comparaison modèles   | Tableau F1 + graphique radar                    |
| Rapport stratégique   | Score + recommandations + historique            |
| Évolution temporelle  | Courbes jour/semaine/mois + pics négatifs       |

---

## Technologies utilisées

| Couche          | Technologie          | Version   |
|-----------------|----------------------|-----------|
| Interface       | Streamlit            | ≥ 1.32    |
| API             | FastAPI + Uvicorn    | ≥ 0.110   |
| ML              | scikit-learn         | ≥ 1.3     |
| NLP avancé      | Transformers (HF)    | ≥ 4.38    |
| NLP classique   | NLTK + spaCy         | ≥ 3.8     |
| Base de données | SQLite + SQLAlchemy  | ≥ 2.0     |
| Visualisation   | Plotly               | ≥ 5.18    |
| Données         | pandas + numpy       | ≥ 2.0     |

---

## Démarrage rapide

```bash
# 1 — Installer les dépendances
pip install -r requirements.txt

# 2 — Télécharger le modèle spaCy
python -m spacy download fr_core_news_sm

# 3 — Placer le dataset dans le dossier racine
#     Training_Data_Google_Play_re.csv

# 4 — Entraîner les modèles
python modeles/entrainement.py

# 5 — Lancer l'API (terminal 1)
cd mon_projet
uvicorn api.app:app --reload --port 8000

# 6 — Lancer le dashboard (terminal 2)
cd mon_projet
streamlit run dashboard.py
```
