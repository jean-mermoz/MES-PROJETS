# Diagrammes UML — SentimentCI
> Mémoire Master 2 — Analyse de Sentiment des Avis Clients — Côte d'Ivoire

---

## 1. Diagramme de Classes

```plantuml
@startuml DiagrammeClasses_SentimentCI
skinparam classBackgroundColor #FFF8F0
skinparam classBorderColor #C0392B
skinparam arrowColor #2C3E50
skinparam fontName Arial
skinparam fontSize 12

package "Couche API" {
    class AnalyseController {
        +analyser(texte: str, modele: str) : dict
        +analyserLot(textes: list, modele: str) : list
        +analyserCSV(fichier, colonne: str) : list
        +analyserScraping(url: str) : list
    }
}

package "Couche Cascade (Routage IA)" {
    class CascadeRouter {
        -SEUIL_CASCADE : float = 65.0
        -NOUCHI_TRIGGERS : list
        +predire(texte: str) : dict
        -contientNouchi(texte: str) : bool
    }
}

package "Couche Modèles ML / IA" {
    class SVMPredictor {
        -modele : LinearSVC
        -vectorizer : TfidfVectorizer
        -MODEL_PATH : str
        -VECT_PATH : str
        +predireUnAvis(texte: str) : dict
        +predireFichierCSV(chemin: str) : DataFrame
        -chargerModeles() : void
        -corrigerSentiment(texte: str, sentiment: str, confiance: float) : tuple
    }

    class CamemBERTPredictor {
        -modele_nom : str = "cmarkea/distilcamembert-base-sentiment"
        -tokenizer : AutoTokenizer
        -model : AutoModelForSequenceClassification
        +predireBert(texte: str) : dict
        +predireBatchBert(textes: list, batch_size: int) : list
        -chargerPipeline() : void
        -inferrer(texte: str) : dict
        -normaliserLabel(label: str) : str
    }

    class AfroXLMRPredictor {
        -modele_nom : str = "Davlan/afro-xlmr-base"
        -LOCAL_MODEL : str
        -tokenizer : AutoTokenizer
        -model : AutoModelForSequenceClassification
        +predireAfro(texte: str) : dict
        +predireBatchAfro(textes: list, batch_size: int) : list
        -chargerPipeline() : void
        -inferrer(texte: str) : dict
        -corrigerNouchi(texte: str, sentiment: str, confiance: float) : tuple
        -normaliserLabel(label: str) : str
    }
}

package "Couche NLP" {
    class PipelineNLP {
        +nettoyerTexte(texte: str) : str
        -supprimerStopwords(texte: str) : str
        -lemmatiser(texte: str) : str
        -normaliserAccents(texte: str) : str
    }
}

package "Couche Données" {
    class Avis {
        +id : int
        +texte : str
        +sentiment : str
        +confiance : float
        +source : str
        +modele_utilise : str
        +date_analyse : datetime
        +org_id : int
    }

    class Organisation {
        +id : int
        +nom : str
        +plan : str
        +nb_analyses_mois : int
        +max_analyses : int
    }

    class Annotation {
        +id : int
        +texte : str
        +label : str
        +date : datetime
    }
}

' Relations
AnalyseController --> CascadeRouter : utilise
CascadeRouter --> SVMPredictor : "niveau 1 (rapide)"
CascadeRouter --> CamemBERTPredictor : "niveau 2 (ambiguïté FR)"
CascadeRouter --> AfroXLMRPredictor : "niveau 3 (nouchi/CI)"
SVMPredictor --> PipelineNLP : nettoie le texte
AnalyseController --> Avis : crée et sauvegarde
Avis "n" --> "1" Organisation : appartient à
Annotation "n" --> "1" Organisation : appartient à

@enduml
```

---

## 2. Diagramme d'Activité — Cascade de Prédiction

```plantuml
@startuml DiagrammeActivite_Cascade
skinparam backgroundColor #FFFDF8
skinparam activityBackgroundColor #FFF0E0
skinparam activityBorderColor #C0392B
skinparam arrowColor #2C3E50
skinparam fontName Arial

start

:Réception du texte (avis client);

:Nettoyage NLP\n(stopwords, lemmatisation, normalisation);

if (Expressions nouchi / argot ivoirien détectées ?) then (OUI)
    :Prédiction AfroXLMR\n(modèle multilingue africain);
    :Application règles nouchi\n(gâté, enjaillé, ça fatigue...);
    :Retourner résultat AfroXLMR;
    stop
else (NON)
    :Prédiction SVM\n(LinearSVC + TF-IDF);
    :Application règles linguistiques\n(négation, signaux forts, délai respecté...);
endif

if (Confiance SVM ≥ 65% ?) then (OUI)
    :Retourner résultat SVM;
    stop
else (NON — cas ambigu)
    :Prédiction CamemBERT\n(Transformers, syntaxe complexe);
    if (Confiance CamemBERT > Confiance SVM ?) then (OUI)
        :Meilleur résultat = CamemBERT;
    else (NON)
        :Garder résultat SVM;
    endif

    :Prédiction AfroXLMR\n(argot CI, code-switching);
    if (Confiance AfroXLMR > Meilleur résultat ?) then (OUI)
        :Meilleur résultat = AfroXLMR;
    else (NON)
        :Garder meilleur résultat actuel;
    endif

    :Retourner meilleur résultat\n(sentiment + confiance + modèle utilisé);
    stop
endif

@enduml
```

---

## 3. Diagramme de Séquence — Analyse d'un Avis

```plantuml
@startuml DiagrammeSequence_Analyse
skinparam backgroundColor #FFFDF8
skinparam sequenceArrowColor #2C3E50
skinparam sequenceLifeLineBorderColor #C0392B
skinparam sequenceParticipantBackgroundColor #FFF0E0
skinparam fontName Arial

actor Utilisateur
participant "Frontend\n(React)" as FE
participant "API REST\n(FastAPI)" as API
participant "CascadeRouter" as CR
participant "SVM\n+ Règles NLP" as SVM
participant "CamemBERT" as BERT
participant "AfroXLMR" as AFRO
database "Base de\nDonnées" as DB

Utilisateur -> FE : Saisit un avis et clique "Analyser"
FE -> API : POST /analyser\n{texte, modele: "auto"}

API -> CR : predire(texte)

CR -> CR : contientNouchi(texte) ?

alt Nouchi détecté
    CR -> AFRO : predireAfro(texte)
    AFRO -> AFRO : corrigerNouchi()
    AFRO --> CR : {sentiment, confiance, modele: "afro"}
    CR --> API : résultat AfroXLMR

else Pas de nouchi
    CR -> SVM : predireUnAvis(texte)
    SVM -> SVM : nettoyerTexte()
    SVM -> SVM : corrigerSentiment()
    SVM --> CR : {sentiment, confiance, modele: "ml"}

    alt Confiance SVM ≥ 65%
        CR --> API : résultat SVM direct

    else Confiance SVM < 65%
        CR -> BERT : predireBert(texte)
        BERT --> CR : {sentiment, confiance_bert, modele: "bert"}

        CR -> AFRO : predireAfro(texte)
        AFRO --> CR : {sentiment, confiance_afro, modele: "afro"}

        CR -> CR : Sélectionner meilleure confiance\n(SVM vs BERT vs AfroXLMR)
        CR --> API : meilleur résultat
    end
end

API -> DB : sauvegarderAvis(texte, sentiment, confiance, modele)
DB --> API : OK

API --> FE : {sentiment, confiance, modele_utilise, texte_nettoye}
FE --> Utilisateur : Affiche résultat\n(badge sentiment + barre confiance)

@enduml
```

---

## 4. Architecture Mise à Jour

```
┌─────────────────────────────────────────────────────────────────────┐
│                     SENTIMENTCI PLATFORM v3.0                       │
├──────────────┬──────────────┬─────────────────────┬─────────────────┤
│  Collecte    │  Pipeline    │  Couche IA Cascade  │  Présentation   │
│  données     │  NLP         │                     │                 │
│              │              │  ┌──────────────┐   │  Dashboard      │
│  CSV upload  │  nettoyage   │  │ CascadeRouter│   │  React + Vite   │
│  API REST    │  stopwords   │  └──────┬───────┘   │                 │
│  Scraping    │  lemmatisation│        │            │  API FastAPI    │
│  Webhook     │  normalisation│  ┌─────▼──────┐    │  port 8004      │
│              │              │  │    SVM      │    │                 │
│              │              │  │ (niveau 1)  │    │  SQLite DB      │
│              │              │  └─────┬───────┘    │                 │
│              │              │        │ < 65%       │  Alertes email  │
│              │              │  ┌─────▼──────┐    │                 │
│              │              │  │ CamemBERT  │    │                 │
│              │              │  │ (niveau 2) │    │                 │
│              │              │  └─────┬───────┘    │                 │
│              │              │        │ nouchi/CI   │                 │
│              │              │  ┌─────▼──────┐    │                 │
│              │              │  │ AfroXLMR   │    │                 │
│              │              │  │ (niveau 3) │    │                 │
│              │              │  └────────────┘    │                 │
└──────────────┴──────────────┴─────────────────────┴─────────────────┘
```
