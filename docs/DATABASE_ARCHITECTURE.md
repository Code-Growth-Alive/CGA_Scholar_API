# Architecture de la base de données

## Portée et principes

B-Shule utilise une base relationnelle commune à plusieurs établissements. Les modèles métier sont généralement rattachés à une école par une clé étrangère `school`, directement ou par l'intermédiaire d'un modèle parent. Les modèles partagés, comme `User`, et les modèles techniques, comme `SequenceCounter`, ne suivent pas tous cette convention.

Le périmètre d'accès à une école est appliqué principalement par la couche applicative. Ce document décrit les relations et garanties présentes dans le code ; il ne constitue pas une garantie d'isolation imposée uniformément par le moteur de base de données.

## Modèle relationnel

Le diagramme montre les relations principales. Il ne représente ni toutes les colonnes ni toutes les relations optionnelles. `o|` indique une relation facultative ; les libellés de liens correspondent aux clés étrangères des modèles.

```mermaid
erDiagram
  SCHOOL ||--o{ SCHOOL_YEAR : owns
  SCHOOL ||--o{ DIRECTION : has
  SCHOOL ||--o{ STUDENT : enrolls
  SCHOOL ||--o{ FEE_ITEM : defines
  SCHOOL ||--o{ CASH_BOX : operates
  SCHOOL ||--o{ USER_SCHOOL_MEMBERSHIP : grants
  USER ||--o{ USER_SCHOOL_MEMBERSHIP : has

  DIRECTION ||--o{ CLASS : contains
  STUDENT ||--o{ STUDENT_CLASS_HISTORY : has
  CLASS ||--o{ STUDENT_CLASS_HISTORY : records
  SCHOOL_YEAR ||--o{ STUDENT_CLASS_HISTORY : covers

  STUDENT ||--o{ STUDENT_DEBT : owes
  FEE_ITEM ||--o{ STUDENT_DEBT : defines
  SCHOOL_YEAR ||--o{ STUDENT_DEBT : applies_to
  STUDENT o|--o{ TRANSACTION : payer
  FEE_ITEM o|--o{ TRANSACTION : concerns
  CASH_BOX ||--o{ TRANSACTION : records
  TRANSACTION o|--o{ TRANSACTION : reversal_of
  EXCHANGE_RATE o|--o{ TRANSACTION : exchange_rate

  TRANSACTION ||--o{ ALLOCATION : source
  ALLOCATION_RULE ||--o{ ALLOCATION : applies
  ALLOCATION_RULE ||--o{ ALLOCATION_RULE_LINE : contains
  ALLOCATION_RULE_LINE o|--o{ ALLOCATION : line
  CASH_BOX ||--o{ ALLOCATION : records
  ALLOCATION o|--o{ ALLOCATION : reversal_of

  SCHOOL ||--o{ SYNC_DEVICE : registers
  SCHOOL ||--o{ SYNC_CHANGE : emits
  SCHOOL ||--o{ SYNC_BATCH : receives
  SCHOOL ||--o{ SYNC_APPLIED_UUID : records
  SYNC_DEVICE o|--o{ SYNC_BATCH : identifies
  SYNC_BATCH ||--o{ SYNC_INBOUND_RECORD : contains

  SCHOOL ||--o{ BULK_IMPORT_JOB : owns
  BULK_IMPORT_JOB ||--o{ BULK_IMPORT_ROW : contains
```

### Lecture du modèle financier

`StudentDebt` n'a pas de clé étrangère directe vers `Transaction`. Le montant payé est la somme des `applied_amount` des paiements comptabilisés correspondant à l'élève, à la rubrique et à la période de l'année scolaire, dont `applied_currency` est la devise de la dette. Un paiement dans une autre devise est ainsi converti, au taux enregistré, avant d'être imputé. Le lien illustré entre un élève ou une rubrique et une transaction est facultatif du côté de la transaction.

Les relations `reversal_of` sont autoréférentielles : une transaction peut référencer la transaction qu'elle extourne, et une affectation peut référencer l'affectation qu'elle extourne. Elles ne représentent pas un lien direct entre une transaction et une affectation.

## Isolation par établissement

- `SchoolScopedModel` fournit aux modèles concernés une clé étrangère vers `School`, ainsi que les champs d'horodatage et de créateur. D'autres modèles obtiennent leur périmètre par une relation, par exemple `Class` via `Direction`, ou `BulkImportRow` via `BulkImportJob`.
- `SchoolScopedViewSetMixin`, dans `core/views.py`, filtre les résultats des vues qui l'utilisent et valide l'établissement cible lors des écritures.
- `TENANT_FK_PATHS` répertorie les relations que les vues savent résoudre vers une école. La résolution est explicite et limitée aux chemins configurés ; ce n'est pas une résolution récursive générique.
- Certains modèles et services ajoutent leurs propres validations de cohérence. Ces contrôles ne remplacent pas une contrainte relationnelle composite garantissant que toutes les clés étrangères d'une ligne appartiennent à la même école.
- Les contraintes d'unicité ont des périmètres différents selon le modèle. Exemples : l'idempotence d'une transaction est unique par école ; l'identifiant matricule d'un élève et le numéro d'employé du personnel sont globalement uniques.

Les appels directs aux modèles, aux gestionnaires ORM ou aux services ne sont pas automatiquement filtrés par `SchoolScopedViewSetMixin`. Tout nouveau chemin de lecture ou d'écriture doit donc appliquer explicitement les contrôles d'accès et de cohérence nécessaires.

## Ledger financier

### Transactions

- Une transaction comporte une école, une caisse, un type, un montant et une devise. Le modèle vérifie que le montant est positif dans `clean()`, mais cette méthode n'est pas automatiquement exécutée par chaque chemin de sauvegarde ; ce contrôle n'est donc pas une contrainte SQL universelle. Les paiements d'élèves et les autres recettes sont les types d'entrée utilisés pour calculer les soldes ; les autres types sont traités comme des sorties.
- Seules les transactions `POSTED` sont prises en compte dans le solde d'une caisse.
- La méthode `save()` refuse la modification d'une transaction déjà comptabilisée. Le parcours d'extourne constitue une transition contrôlée : il crée une transaction liée par `reversal_of`, puis passe le statut de l'original à `REVERSED`.
- L'idempotence des transactions ayant une clé est appliquée par une contrainte unique conditionnelle sur `(school, idempotency_key)`. Une clé `NULL` n'est pas soumise à cette contrainte.
- Pour un paiement d'élève, `save()` renseigne `applied_amount`, `applied_currency` et `applied_rate` : montant imputé sur la dette, dans la devise de la dette. Si la devise du paiement diffère, il est converti au taux de l'école à la date de l'opération (`exchange_rate`, taux direct ou inverse) ; sans taux, l'enregistrement est refusé. Ces valeurs sont figées : une modification ultérieure du taux ne change pas les paiements passés.
- `exchange_rate` doit appartenir à la même école que la transaction.

### Journal d'audit et approbations

- `AuditLog` est immuable (ni modification ni suppression). `entity_repr` conserve le libellé lisible de l'objet au moment de l'opération, même s'il est supprimé ensuite.
- `ApprovalRequest` porte une contrainte unique conditionnelle `unique_pending_approval_per_entity_action` sur `(entity, entity_id, action)` pour les statuts `PENDING` et les actions `reverse` et `delete` : une seule demande d'extourne ou de suppression en attente par objet, même en cas d'envois simultanés.

### Affectations de recettes

- Une `Allocation` conserve l'affectation d'une recette à une règle, une ligne, une catégorie comptable et une caisse.
- Le modèle interdit la modification par `save()` après création et interdit la suppression. Lors d'une extourne, le service crée une affectation inverse et passe le statut de l'affectation originale à `REVERSED`.
- Les montants des affectations et de leurs extournes sont stockés comme des montants positifs. `is_reversal` et `signed_amount` permettent de distinguer et de calculer le sens de l'extourne.
- `split_amount()` répartit le montant au prorata des pondérations fournies, arrondit au centime et affecte le reliquat d'arrondi à la dernière ligne. Une liste vide ou un total de pondérations non positif ne produit aucune ligne. La fonction ne valide pas individuellement les pondérations ; les lignes créées doivent aussi respecter la contrainte du modèle `Allocation`, qui exige un montant strictement positif.
- La migration `treasury.0006_seed_allocation_rules` crée pour les écoles existantes une règle de frais scolaires avec des pondérations de 60 % pour `PERSONNEL` et 40 % pour `OPERATIONS`. Ce sont des valeurs initiales, pas une constante imposée à toutes les règles.

### Numérotation

`SequenceCounter.next_value()` attribue un numéro pour un couple `(scope, year)` et utilise `select_for_update()` pour verrouiller le compteur dans une transaction. L'efficacité de ce verrou dépend du moteur de base : SQLite ne fournit pas le verrouillage de ligne utilisé par ce mécanisme. L'absence de trous dépend également du fait que l'allocation du numéro et la création de l'opération soient incluses dans la même transaction.

## Synchronisation hors ligne

- `SyncChange` conserve les changements émis pour les modèles suivis : élèves, classes, personnel, séances et lignes de présence, rubriques et dettes, caisses, transactions, affectations, fiches de paie et années scolaires. Une révision est unique pour un triplet `(school, entity, entity_id)` ; les index facilitent la lecture incrémentale par école et la recherche par entité.
- `SyncBatch.batch_id` est unique par école. Lorsqu'un lot déjà enregistré est soumis de nouveau, l'API renvoie le lot et le résultat initial enregistrés pour cet identifiant.
- `SyncAppliedUuid` conserve les UUID clients déjà traités, avec unicité par `(school, client_uuid)`, afin de dédupliquer une même modification entre plusieurs lots.
- `SyncInboundRecord` conserve, pour chaque UUID d'un lot, le statut `APPLIED`, `CONFLICT` ou `REJECTED`, l'identifiant serveur éventuel et les détails de traitement.
- `SyncInboundRecord` ne conserve pas le payload entrant complet. La conservation du statut et des détails ne garantit donc pas, à elle seule, la récupération d'une charge utile rejetée ou en conflit.

## Imports en masse

`BulkImportJob` représente un travail d'import associé à une école ; `BulkImportRow` conserve le numéro de ligne, les données brutes et normalisées, les erreurs et l'identifiant de l'entité créée. Les lignes sont rattachées au travail, qui porte leur périmètre d'école.

La validation et l'import sont des étapes distinctes. Lors de la finalisation, chaque ligne valide est traitée dans sa propre transaction ; un échec peut donc produire un import partiel plutôt que d'annuler les lignes déjà importées.

## Migrations principales

Les migrations suivantes introduisent les ensembles de données décrits dans cette page :

- `treasury.0005_transaction_allocation_bucket_allocationrule_and_more` : champ d'affectation budgétaire et modèles de règles, lignes et affectations.
- `treasury.0006_seed_allocation_rules` : règles par défaut 60/40 pour les écoles existantes.
- `treasury.0007_transaction_unique_school_transaction_idempotency` : contrainte d'idempotence des transactions par école.
- `treasury.0009_transaction_applied_amount` : montant imputé sur la dette (conversion de devise) et reprise des paiements existants.
- `core.0005_audit_repr_pending_approval_unique` : libellé des entrées d'audit et unicité des demandes d'extourne / de suppression en attente.
- `saas.0016_director_without_finance` : retrait des permissions financières du rôle Directeur.
- `sync.0001_initial` : appareils, journal de changements, lots, enregistrements entrants et UUID appliqués.
- `bulk.0001_initial` : travaux d'import et lignes.

Les migrations sont la source de vérité pour l'évolution du schéma. Cette liste est un repère pour les fonctionnalités couvertes, pas un inventaire exhaustif de toutes les migrations du projet.

## Configuration et évolution

La configuration utilise SQLite par défaut. Bien que le moteur soit paramétrable via `DB_ENGINE`, le chemin non-SQLite installe PyMySQL et configure les options usuelles de MySQL ; cela ne constitue pas un support générique de tous les moteurs Django. Les propriétés de verrouillage, de concurrence et de contraintes doivent être vérifiées sur le moteur effectivement déployé ; le comportement observé avec SQLite ne suffit pas à valider celui de MySQL.

Le partitionnement futur des données par école ou l'utilisation d'une base dédiée par client ne sont pas décrits ici comme des capacités déjà implémentées. Avant une telle évolution, il faudra notamment définir le routage des requêtes, les transactions multi-bases, les migrations, les sauvegardes et la localisation des données. Dans tous les cas, les requêtes applicatives devront conserver un périmètre d'école explicite et vérifié.
