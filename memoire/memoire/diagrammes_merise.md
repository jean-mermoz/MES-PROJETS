# Méthode Merise — SentimentCI
> Modèles Merise complets pour l'application d'analyse de sentiment des avis clients  
> Mémoire Master 2 — Université de Côte d'Ivoire

---

# 1. MCD — Modèle Conceptuel des Données

## Entités et propriétés métier

| Entité | Propriétés métier |
|---|---|
| **UTILISATEUR** | identifiant, nom, adresse email, mot de passe, rôle, statut onboarding, date création |
| **ORGANISATION** | identifiant, nom, slug, plan souscrit, code invitation, quota analyses, nb analyses mois, paramètres alertes email, config SMTP, date création |
| **ANALYSE** | identifiant, date analyse, source données, total avis, nb positifs, nb négatifs, nb neutres, score satisfaction |
| **AVIS** | identifiant, texte avis, sentiment classifié, score confiance, source saisie, produit concerné, région, date analyse |
| **ANNOTATION** | identifiant, texte, label annotation, source, date |
| **NOTIFICATION** | identifiant, type, titre, message, statut lecture, date création |
| **CLE_API** | identifiant, nom, empreinte clé, préfixe, statut activité, nb requêtes, date création, date dernière utilisation |
| **INTEGRATION** | identifiant, plateforme, nom intégration, statut activité, jeton webhook, nb avis reçus, date dernière synchro, configuration |

## Associations et cardinalités Merise

| Association | Entité A | Card. A | Card. B | Entité B | Signification |
|---|---|---|---|---|---|
| **APPARTIENT_A** | UTILISATEUR | (0,1) | (1,n) | ORGANISATION | Un utilisateur appartient à au plus une organisation principale |
| **POSSEDE** | ORGANISATION | (1,1) | (1,n) | UTILISATEUR | Une organisation a un propriétaire (owner) |
| **EST_MEMBRE** | UTILISATEUR | (0,n) | (1,n) | ORGANISATION | Un utilisateur peut être membre de plusieurs organisations (table de jonction : rôle) |
| **EFFECTUE** | ORGANISATION | (1,n) | (0,n) | ANALYSE | Une organisation effectue plusieurs analyses |
| **CONTIENT** | ANALYSE | (0,n) | (1,1) | AVIS | Un avis appartient à exactement une analyse |
| **SOUMET** | ORGANISATION | (0,n) | (1,1) | AVIS | Un avis est soumis dans le contexte d'une organisation |
| **PRODUIT** | ORGANISATION | (0,n) | (1,1) | ANNOTATION | Une annotation est produite dans une organisation |
| **RECOIT** | UTILISATEUR | (0,n) | (1,1) | NOTIFICATION | Une notification est destinée à un utilisateur |
| **GENERE** | ORGANISATION | (0,n) | (1,1) | NOTIFICATION | Les notifications sont générées pour une organisation |
| **DETIENT** | UTILISATEUR | (0,n) | (1,1) | CLE_API | Une clé API est détenue par un utilisateur |
| **GERE_CLE** | ORGANISATION | (0,n) | (1,1) | CLE_API | Une clé API est rattachée à une organisation |
| **CONFIGURE** | ORGANISATION | (0,n) | (1,1) | INTEGRATION | Une organisation configure ses intégrations |

## Code PlantUML — MCD

```plantuml
@startuml MCD_SentimentCI
skinparam entity {
  BackgroundColor #F0F8FF
  BorderColor #2C3E50
  FontSize 12
}
skinparam linetype ortho

entity UTILISATEUR {
  * identifiant
  --
  nom
  adresse_email
  mot_de_passe
  rôle
  statut_onboarding
  date_création
}

entity ORGANISATION {
  * identifiant
  --
  nom
  slug
  plan_souscrit
  code_invitation
  quota_analyses
  nb_analyses_mois
  paramètres_alerte_email
  seuil_alerte
  config_SMTP
  date_création
}

entity ANALYSE {
  * identifiant
  --
  date_analyse
  source_données
  total_avis
  nb_positifs
  nb_négatifs
  nb_neutres
  score_satisfaction
}

entity AVIS {
  * identifiant
  --
  texte_avis
  sentiment_classifié
  score_confiance
  source_saisie
  produit_concerné
  région
  date_analyse
}

entity ANNOTATION {
  * identifiant
  --
  texte
  label_annotation
  source
  date
}

entity NOTIFICATION {
  * identifiant
  --
  type
  titre
  message
  statut_lecture
  date_création
}

entity CLE_API {
  * identifiant
  --
  nom
  empreinte_clé
  préfixe
  statut_activité
  nb_requêtes
  date_création
  date_dernière_utilisation
}

entity INTEGRATION {
  * identifiant
  --
  plateforme
  nom_intégration
  statut_activité
  jeton_webhook
  nb_avis_reçus
  date_dernière_synchro
  configuration_JSON
}

UTILISATEUR }o--|| ORGANISATION : "appartient_à\n(0,1)-(1,n)"
ORGANISATION ||--o{ UTILISATEUR : "possède (owner)\n(1,1)-(1,n)"
UTILISATEUR }o--o{ ORGANISATION : "est_membre\n(0,n)-(1,n)"
ORGANISATION ||--o{ ANALYSE : "effectue\n(1,n)-(0,n)"
ANALYSE ||--o{ AVIS : "contient\n(1,1)-(0,n)"
ORGANISATION ||--o{ AVIS : "soumet\n(1,1)-(0,n)"
ORGANISATION ||--o{ ANNOTATION : "produit\n(1,1)-(0,n)"
UTILISATEUR ||--o{ NOTIFICATION : "reçoit\n(1,1)-(0,n)"
ORGANISATION ||--o{ NOTIFICATION : "génère\n(1,1)-(0,n)"
UTILISATEUR ||--o{ CLE_API : "détient\n(1,1)-(0,n)"
ORGANISATION ||--o{ CLE_API : "gère_clé\n(1,1)-(0,n)"
ORGANISATION ||--o{ INTEGRATION : "configure\n(1,1)-(0,n)"

@enduml
```

---

# 2. MLD — Modèle Logique des Données

## Tables et attributs (notation Merise)

```
users(**id**, nom, email, hashed_password, role, onboarding_done, created_at, #org_id→organisations.id)

organisations(**id**, nom, slug, plan, #owner_id→users.id, invite_code, max_analyses,
              nb_analyses_mois, created_at, alerte_email, seuil_alerte,
              smtp_host, smtp_port, smtp_user, smtp_password)

membres_org(**id**, #org_id→organisations.id, #user_id→users.id, role, created_at)

analyses(**id**, #org_id→organisations.id, date, source, total, positifs,
         negatifs, neutres, satisfaction, notes)

avis(**id**, #org_id→organisations.id, #analyse_id→analyses.id, texte,
     sentiment, score_confiance, source, produit, region, date_analyse)

annotations(**id**, #org_id→organisations.id, date, texte, label, source)

notifications(**id**, #org_id→organisations.id, #user_id→users.id,
              type, titre, message, lu, created_at)

api_keys(**id**, #org_id→organisations.id, #user_id→users.id,
         nom, key_hash, key_prefix, actif, nb_requetes,
         created_at, derniere_utilisation)

integrations(**id**, #org_id→organisations.id, platform, nom, actif,
             webhook_token, nb_avis_recus, derniere_synchro, config, created_at)
```

**Légende :**  
- **Gras** = Clé primaire (PK)  
- `#` = Clé étrangère (FK)  
- Contraintes UNIQUE : `email`, `slug`, `invite_code`, `key_hash`, `webhook_token`

## Code PlantUML — MLD

```plantuml
@startuml MLD_SentimentCI
skinparam class {
  BackgroundColor #FFFDE7
  BorderColor #F57F17
  HeaderBackgroundColor #F57F17
  HeaderFontColor white
  FontSize 11
}
skinparam linetype ortho
hide methods
hide stereotypes

class users {
  <u>id</u> : INTEGER PK
  ..
  nom : VARCHAR
  email : VARCHAR UNIQUE
  hashed_password : VARCHAR
  role : ENUM(user,admin)
  onboarding_done : BOOLEAN
  created_at : DATETIME
  org_id : INTEGER FK
}

class organisations {
  <u>id</u> : INTEGER PK
  ..
  nom : VARCHAR
  slug : VARCHAR UNIQUE
  plan : ENUM(gratuit,pro,entreprise)
  owner_id : INTEGER FK
  invite_code : VARCHAR UNIQUE
  max_analyses : INTEGER
  nb_analyses_mois : INTEGER
  alerte_email : VARCHAR
  seuil_alerte : INTEGER
  smtp_host : VARCHAR
  smtp_port : INTEGER
  smtp_user : VARCHAR
  smtp_password : VARCHAR
  created_at : DATETIME
}

class membres_org {
  <u>id</u> : INTEGER PK
  ..
  org_id : INTEGER FK
  user_id : INTEGER FK
  role : ENUM(owner,admin,membre)
  created_at : DATETIME
}

class analyses {
  <u>id</u> : INTEGER PK
  ..
  org_id : INTEGER FK
  date : DATETIME
  source : VARCHAR
  total : INTEGER
  positifs : INTEGER
  negatifs : INTEGER
  neutres : INTEGER
  satisfaction : FLOAT
  notes : TEXT
}

class avis {
  <u>id</u> : INTEGER PK
  ..
  org_id : INTEGER FK
  analyse_id : INTEGER FK
  texte : TEXT
  sentiment : ENUM(Positif,Négatif,Neutre)
  score_confiance : FLOAT
  source : ENUM(manuel,csv,url,lot)
  produit : VARCHAR
  region : VARCHAR
  date_analyse : DATETIME
}

class annotations {
  <u>id</u> : INTEGER PK
  ..
  org_id : INTEGER FK
  date : DATETIME
  texte : TEXT
  label : VARCHAR
  source : VARCHAR
}

class notifications {
  <u>id</u> : INTEGER PK
  ..
  org_id : INTEGER FK
  user_id : INTEGER FK
  type : ENUM(alerte,info,succes,avertissement)
  titre : VARCHAR
  message : TEXT
  lu : BOOLEAN
  created_at : DATETIME
}

class api_keys {
  <u>id</u> : INTEGER PK
  ..
  org_id : INTEGER FK
  user_id : INTEGER FK
  nom : VARCHAR
  key_hash : VARCHAR UNIQUE
  key_prefix : VARCHAR
  actif : BOOLEAN
  nb_requetes : INTEGER
  created_at : DATETIME
  derniere_utilisation : DATETIME
}

class integrations {
  <u>id</u> : INTEGER PK
  ..
  org_id : INTEGER FK
  platform : ENUM(google,whatsapp,facebook,instagram,custom)
  nom : VARCHAR
  actif : BOOLEAN
  webhook_token : VARCHAR UNIQUE
  nb_avis_recus : INTEGER
  derniere_synchro : DATETIME
  config : JSON
  created_at : DATETIME
}

organisations "1" --> "0..*" users : "owner_id"
users "0..*" --> "0..1" organisations : "org_id"
membres_org "0..*" --> "1" organisations : "org_id"
membres_org "0..*" --> "1" users : "user_id"
analyses "0..*" --> "1" organisations : "org_id"
avis "0..*" --> "1" analyses : "analyse_id"
avis "0..*" --> "1" organisations : "org_id"
annotations "0..*" --> "1" organisations : "org_id"
notifications "0..*" --> "1" organisations : "org_id"
notifications "0..*" --> "1" users : "user_id"
api_keys "0..*" --> "1" organisations : "org_id"
api_keys "0..*" --> "1" users : "user_id"
integrations "0..*" --> "1" organisations : "org_id"

@enduml
```

---

# 3. MCT — Modèle Conceptuel des Traitements

## Tableau des processus métier

| # | Processus | Événement déclencheur | Synchronisation | Opération | Résultat |
|---|---|---|---|---|---|
| 1 | **Inscription utilisateur** | Soumission formulaire inscription | ET (données valides + email unique) | Valider données, hacher mot de passe, créer compte, initialiser profil | Compte créé, session ouverte, redirection onboarding |
| 2 | **Création / Rejoindre organisation** | Choix utilisateur (créer ou rejoindre via code) | OU (création nouvelle org / code invitation valide) | Créer organisation OU rattacher utilisateur à org existante, assigner rôle, enregistrer membership | Organisation créée ou utilisateur rattaché, dashboard accessible |
| 3 | **Soumission et analyse de sentiment** | Soumission d'avis (manuel, CSV, URL, lot, webhook) | ET (avis reçus + modèle NLP disponible + quota non atteint) | Prétraiter texte, inférer sentiment, calculer score confiance, persister avis | Avis classifié et stocké, analyse mise à jour |
| 4 | **Agrégation et calcul métriques** | Analyse complétée OU seuil avis atteint | ET (analyse terminée + données suffisantes) | Calculer NPS, satisfaction, score réputation, répartition sentiments, tendances | Métriques dashboard rafraîchis, rapport mis à jour |
| 5 | **Génération recommandations IA** | Analyse complétée avec résultats | ET (métriques calculées + règles métier disponibles) | Appliquer règles métier sur patterns de sentiment, identifier axes d'amélioration, formuler recommandations | Recommandations affichées dans le dashboard |
| 6 | **Détection seuil et envoi notification** | Variation du score satisfaction | ET (score < seuil_alerte + alerte_email activée) | Comparer score au seuil, préparer alerte, envoyer email SMTP, créer notification en base | Notification enregistrée, email envoyé à l'owner/admin |
| 7 | **Export rapport** | Demande d'export utilisateur | ET (données disponibles + format sélectionné) | Collecter données période, formatter (PDF/CSV/Excel), générer fichier | Fichier rapport téléchargé |
| 8 | **Gestion des membres** | Action admin (inviter / modifier rôle / retirer) | OU (invitation / modification / suppression) | Valider droits admin, envoyer invitation OU modifier membres_org OU supprimer membership | Membre ajouté/modifié/supprimé, notification envoyée |
| 9 | **Authentification** | Soumission credentials de connexion | ET (email reconnu + mot de passe correct) | Vérifier email en base, valider hash, générer token JWT | Session ouverte, token retourné, redirection dashboard |
| 10 | **Gestion clé API** | Demande création / révocation clé API | OU (création / révocation) | Générer clé aléatoire, hacher, stocker préfixe OU désactiver clé | Clé créée (affichée une seule fois) OU clé révoquée |
| 11 | **Synchronisation intégration webhook** | Appel webhook entrant (Google, WhatsApp, Facebook…) | ET (token webhook valide + org active + quota non atteint) | Authentifier webhook, extraire avis, déclencher pipeline NLP | Avis intégrés, compteur mis à jour, synchro horodatée |

## Code PlantUML — MCT

```plantuml
@startuml MCT_SentimentCI
!theme plain
skinparam ActivityBackgroundColor #E8F5E9
skinparam ActivityBorderColor #2E7D32
skinparam ArrowColor #1B5E20
skinparam ActivityDiamondBackgroundColor #FFF9C4
skinparam ActivityDiamondBorderColor #F9A825
skinparam fontSize 11
skinparam fontName Arial

title MCT — SentimentCI : Processus métier principaux

' ====== PROCESSUS 1 : Inscription ======
|#DDEEFF|Inscription|
start
:Soumission formulaire inscription;
if (Données valides ET email unique ?) then (OUI)
  :Valider données\nHacher mot de passe\nCréer compte utilisateur\nInitialiser profil;
  :Compte créé — Session ouverte\nRedirection onboarding;
else (NON)
  :Erreur de validation;
  stop
endif

' ====== PROCESSUS 2 : Organisation ======
|#FFE0CC|Création / Rejoindre Organisation|
:Choix utilisateur;
if (Créer nouvelle org ?) then (OUI)
  :Créer organisation\nAssigner rôle owner\nGénérer code invitation;
else (code invitation valide ?)
  if (Code valide ?) then (OUI)
    :Rattacher utilisateur\nAssigner rôle membre;
  else (NON)
    :Erreur code invalide;
    stop
  endif
endif
:Dashboard organisation accessible;

' ====== PROCESSUS 3 : Analyse sentiment ======
|#E8F5E9|Analyse de sentiment|
:Soumission avis\n(manuel / CSV / URL / lot / webhook);
if (NLP disponible ET quota non atteint ?) then (OUI)
  :Prétraiter le texte\nInférer sentiment NLP\nCalculer score confiance\nPersister l'avis;
  :Avis classifié (Positif/Négatif/Neutre)\nAnalyse mise à jour;
else (NON)
  :Quota dépassé ou service indisponible;
  stop
endif

' ====== PROCESSUS 4 : Métriques ======
|#FFF3E0|Calcul métriques|
:Analyse complétée / seuil atteint;
if (Données suffisantes ?) then (OUI)
  :Calculer NPS\nScore satisfaction\nScore réputation\nRépartition sentiments\nTendances;
  :Métriques dashboard rafraîchis;
else (NON)
  :Affichage données partielles;
endif

' ====== PROCESSUS 5 : Recommandations ======
|#F3E5F5|Recommandations IA|
:Métriques calculées disponibles;
if (Règles métier applicables ?) then (OUI)
  :Appliquer règles métier\nIdentifier patterns de sentiment\nFormuler recommandations;
  :Recommandations affichées dans le dashboard;
else (NON)
  :Données insuffisantes;
endif

' ====== PROCESSUS 6 : Notification ======
|#FFEBEE|Notification & Alerte|
:Variation score satisfaction détectée;
if (Score < seuil_alerte ET alerte activée ?) then (OUI)
  :Préparer message alerte\nEnvoyer email SMTP\nCréer notification en base;
  :Notification enregistrée\nEmail envoyé owner/admin;
else (NON)
  :Aucune action;
endif

' ====== PROCESSUS 7 : Export ======
|#E0F2F1|Export rapport|
:Demande d'export utilisateur;
if (Données disponibles ET format sélectionné ?) then (OUI)
  :Collecter données période\nFormatter (PDF/CSV/Excel)\nGénérer fichier;
  :Fichier téléchargé;
else (NON)
  :Erreur génération rapport;
endif

' ====== PROCESSUS 8 : Gestion membres ======
|#FFF8E1|Gestion des membres|
:Action admin (inviter/modifier/retirer);
if (Droits admin vérifiés ?) then (OUI)
  if (Inviter ?) then (OUI)
    :Envoyer invitation\nCréer entrée membres_org;
  else if (Modifier rôle ?) then (OUI)
    :Modifier entrée membres_org;
  else (Retirer)
    :Supprimer membership;
  endif
  :Membre mis à jour\nNotification envoyée;
else (NON)
  :Accès refusé;
endif

stop
@enduml
```

---

# 4. MOT — Modèle Organisationnel des Traitements

## Tableau MOT avec acteurs

| # | Processus | Acteur | Lieu / Poste | Quand | Mode | Durée estimée |
|---|---|---|---|---|---|---|
| 1 | Inscription utilisateur | **Visiteur** | Navigateur web / Mobile | À tout moment (en ligne) | Temps réel, interactif | < 30 secondes |
| 2 | Validation inscription | **Système** (backend) | Serveur API | Immédiatement après soumission | Automatique, temps réel | < 2 secondes |
| 3 | Création organisation | **Utilisateur authentifié** | Navigateur web | Après inscription (onboarding) | Temps réel, interactif | 1–3 minutes |
| 4 | Rejoindre organisation | **Utilisateur authentifié** | Navigateur web | Après inscription, via code | Temps réel, interactif | < 1 minute |
| 5 | Soumission avis manuel | **Utilisateur authentifié** | Interface dashboard | À tout moment | Temps réel, interactif | < 1 minute |
| 6 | Import avis CSV/lot | **Utilisateur authentifié** | Interface dashboard | À la demande | Temps réel (asynchrone si lot important) | 1–10 minutes |
| 7 | Scraping URL | **Système** (service NLP) | Serveur backend | Déclenchement utilisateur | Automatique, asynchrone | 2–15 minutes |
| 8 | Réception webhook | **Système** (API endpoint) | Serveur API | En temps réel (push externe) | Automatique, événementiel | < 3 secondes |
| 9 | Analyse NLP sentiment | **Système** (moteur ML) | Serveur de calcul | Après chaque soumission d'avis | Automatique, temps réel | < 1 seconde / avis |
| 10 | Calcul métriques & NPS | **Système** (backend) | Serveur de calcul | Après chaque analyse complète | Automatique, batch léger | < 5 secondes |
| 11 | Génération recommandations | **Système** (moteur règles) | Serveur backend | Après calcul métriques | Automatique, temps réel | < 2 secondes |
| 12 | Vérification seuil alerte | **Système** (scheduler) | Serveur backend | Périodiquement + après analyse | Automatique, batch | < 1 seconde |
| 13 | Envoi notification email | **Système** (service SMTP) | Serveur email | Déclenchement alerte | Automatique, asynchrone | < 10 secondes |
| 14 | Consultation dashboard | **Utilisateur authentifié** | Navigateur web | À tout moment | Temps réel, interactif | Continu |
| 15 | Export rapport | **Utilisateur authentifié** | Navigateur web | À la demande | Temps réel | 5–30 secondes |
| 16 | Gestion membres (inviter) | **Admin / Owner** | Interface administration | À la demande | Temps réel, interactif | < 2 minutes |
| 17 | Gestion membres (modifier/retirer) | **Admin / Owner** | Interface administration | À la demande | Temps réel, interactif | < 1 minute |
| 18 | Création clé API | **Admin / Owner** | Interface administration | À la demande | Temps réel, interactif | < 1 minute |
| 19 | Révocation clé API | **Admin / Owner** | Interface administration | À la demande | Temps réel, interactif | < 10 secondes |
| 20 | Configuration intégration | **Admin / Owner** | Interface administration | Configuration initiale / modification | Temps réel, interactif | 5–15 minutes |
| 21 | Synchronisation intégration | **Système** (scheduler) | Serveur backend | Périodiquement (cron) ou push | Automatique, batch | Variable |
| 22 | Authentification | **Visiteur / Utilisateur** | Navigateur web / API | À chaque connexion | Temps réel, interactif | < 5 secondes |
| 23 | Configuration SMTP | **Admin / Owner** | Interface administration | Configuration initiale | Temps réel, interactif | 5–10 minutes |

## Code PlantUML — MOT (swimlanes)

```plantuml
@startuml MOT_SentimentCI
!theme plain
skinparam backgroundColor #FAFAFA
skinparam ActivityBackgroundColor #FFFFFF
skinparam ActivityBorderColor #37474F
skinparam ArrowColor #37474F
skinparam fontSize 10
skinparam fontName Arial

title MOT — SentimentCI : Modèle Organisationnel des Traitements

|#B3E5FC|Visiteur|
|#C8E6C9|Utilisateur authentifié|
|#FFE082|Admin / Owner|
|#FFCCBC|Système automatique|

|Visiteur|
start
:Accéder à l'application;
:Remplir formulaire inscription\n(nom, email, mot de passe);

|Système automatique|
:Valider données\nHacher mot de passe\nCréer compte en base;
note right : Temps réel < 2s

|Utilisateur authentifié|
:Choisir : Créer OU Rejoindre organisation;

fork
  :Créer une organisation\n(nom, plan, config);
  |Système automatique|
  :Générer slug + code invitation\nCréer entrée organisation\nAssigner rôle owner;
  note right : Automatique < 1s

fork again
  |Utilisateur authentifié|
  :Saisir code invitation;
  |Système automatique|
  :Vérifier code invitation\nRattacher utilisateur\nAssigner rôle membre;
  note right : Automatique < 1s
end fork

|Utilisateur authentifié|
:Accéder au Dashboard;

fork
  :Soumettre avis\n(manuel / CSV / URL / lot);
  |Système automatique|
  :Prétraiter texte NLP\nInférer sentiment\nCalculer score confiance\nPersister avis;
  note right : < 1s / avis\nAsynchrone si lot
  :Calculer métriques\n(NPS, satisfaction, score réputation);
  note right : Batch léger < 5s
  :Appliquer règles métier\nGénérer recommandations;
  note right : Automatique < 2s
  :Vérifier seuil alerte;
  if (Score < seuil ET alerte activée ?) then (OUI)
    :Créer notification\nEnvoyer email SMTP;
    note right : Asynchrone < 10s
    |Utilisateur authentifié|
    :Lire notification dans dashboard;
  else (NON)
    :Aucune action;
  endif

fork again
  |Système automatique|
  :Réception appel webhook\n(Google/WhatsApp/Facebook...);
  note right : Événementiel, temps réel
  :Authentifier token webhook\nExtraire avis\nDéclencher pipeline NLP;

fork again
  |Utilisateur authentifié|
  :Demander export rapport\n(PDF / CSV / Excel);
  |Système automatique|
  :Collecter données période\nFormatter fichier\nGénérer lien téléchargement;
  note right : 5–30s selon volume
  |Utilisateur authentifié|
  :Télécharger rapport;

fork again
  |Admin / Owner|
  :Inviter / Modifier / Retirer membre;
  |Système automatique|
  :Vérifier droits admin\nMàj membres_org\nEnvoyer notification;
  note right : Temps réel < 2s

fork again
  |Admin / Owner|
  :Créer / Révoquer clé API;
  |Système automatique|
  :Générer clé aléatoire\nHacher + stocker préfixe\nOU désactiver clé;
  note right : Temps réel < 1s
  |Admin / Owner|
  :Copier clé (affichage unique);

fork again
  |Admin / Owner|
  :Configurer intégration\n(plateforme, token, config);
  |Système automatique|
  :Valider configuration\nStocke intégration\nActiver endpoint webhook;
  :Synchronisation périodique\n(cron ou push entrant);
  note right : Automatique\ncron ou événementiel

fork again
  |Visiteur|
  :Saisir email + mot de passe;
  |Système automatique|
  :Vérifier email en base\nValider hash mot de passe\nGénérer token JWT;
  note right : Temps réel < 5s
  |Utilisateur authentifié|
  :Accès dashboard accordé;

end fork

stop
@enduml
```

---

## Synthèse des acteurs — Responsabilités MOT

| Acteur | Responsabilités principales | Mode d'action |
|---|---|---|
| **Visiteur** | Inscription, Connexion | Interactif, temps réel |
| **Utilisateur authentifié** | Soumission avis, Consultation dashboard, Export, Lecture notifications | Interactif, temps réel |
| **Admin / Owner** | Gestion membres, Clés API, Intégrations, Config SMTP, Paramètres organisation | Interactif, temps réel |
| **Système automatique** | Pipeline NLP, Calcul métriques, Recommandations, Alertes, Webhooks, Sync intégrations | Automatique — temps réel / batch / événementiel |

---

## Notes méthodologiques Merise

### Passage MCD → MLD

- L'association **EST_MEMBRE** (n,n entre UTILISATEUR et ORGANISATION) est traduite en table de jonction `membres_org` avec attribut propre `role`.
- L'association **APPARTIENT_A** (0,1 côté UTILISATEUR) est traduite par la FK `org_id` dans la table `users`.
- L'association **POSSEDE** (propriétaire) est traduite par `owner_id` dans `organisations`.
- Les associations binaires (1,n) génèrent des FK dans la table du côté (0/1,1).
- Les associations ternaires ou avec attributs propres génèrent des tables intermédiaires.

### Passage MCT → MOT

- Le **MCT** décrit les traitements indépendamment des acteurs et de l'organisation humaine.
- Le **MOT** intègre la dimension organisationnelle : qui exécute quoi, où, quand et à quelle fréquence.
- Le **Système automatique** (moteur NLP, scheduler, service email) est un acteur à part entière dans le MOT de SentimentCI.
- Les traitements automatiques (NLP, métriques, notifications) sont exécutés sans intervention humaine directe.

### Outils pour générer les diagrammes PlantUML

- En ligne : [plantuml.com/plantuml](https://www.plantuml.com/plantuml) ou [plantuml-editor.kkeisuke.com](https://plantuml-editor.kkeisuke.com/)
- VS Code : extension **PlantUML** (jebbs.plantuml)
- IntelliJ / WebStorm : plugin **PlantUML integration**
