# Architecture Base de Données

## Modèle relationnel (extrait)

```mermaid
erDiagram
  SCHOOL ||--o{ SCHOOL_YEAR : has
  SCHOOL ||--o{ USER_SCHOOL_MEMBERSHIP : scopes
  USER ||--o{ USER_SCHOOL_MEMBERSHIP : belongs
  SCHOOL ||--o{ STUDENT : has
  SCHOOL ||--o{ DIRECTION : has
  DIRECTION ||--o{ CLASS : has
  STUDENT ||--o{ STUDENT_DEBT : owes
  FEE_ITEM ||--o{ STUDENT_DEBT : defines
  STUDENT_DEBT ||--o{ TRANSACTION : settled_by
  CASH_BOX ||--o{ TRANSACTION : records
  TRANSACTION ||--o{ ALLOCATION : allocated_to
  ALLOCATION_RULE ||--o{ ALLOCATION_RULE_LINE : contains
  ALLOCATION_RULE_LINE ||--o{ ALLOCATION : used_by
  TRANSACTION ||--o{ ALLOCATION : reversal_of
  SCHOOL ||--o{ SYNC_CHANGE : emits
  SCHOOL ||--o{ SYNC_BATCH : receives
  SYNC_BATCH ||--o{ SYNC_INBOUND_RECORD : contains
  SCHOOL ||--o{ BULK_IMPORT_JOB : owns
  BULK_IMPORT_JOB ||--o{ BULK_IMPORT_ROW : contains
```

## Isolation multi-tenant
- Chaque modèle métier porte `school_id` ou une FK vers un objet porteur de `school_id`.
- `TENANT_FK_PATHS` dans `core/views.py` décrit la résolution récursive des clés étrangères.
- `SchoolScopedViewSetMixin` applique le filtre en lecture et valide la cohérence en écriture.
- Les contraintes d'unicité métier sont always scoped par `school` (`unique_school_transaction_idempotency`, unique membership, etc.).

## Ledger financier
- `Transaction` est immuable une fois comptabilisée ; les corrections passent par `reverse()` qui crée une écriture d'extourne.
- `Allocation` est append-only : `save()` refuse toute modification après création et `delete()` est interdit.
- `reverse_allocations()` crée des écritures `is_reversal=True` sans écraser les originaux.
- Les numéros de transaction sont alloués par `SequenceCounter.next_value()` avec verrou (`select_for_update`).
- Répartition：`split_amount()` normalise les pourcentages de la règle et garantit la somme exacte du montant, sans perte ni doublon.

## Synchronisation
- `SyncChange` est un change log incrémental indexé `(school, id)` et `(school, entity, entity_id, revision)`.
- `SyncBatch.batch_id` est unique par école : un retry renvoie le résultat initial.
- `SyncAppliedUuid` empêche qu'un `client_uuid` soit appliqué deux fois entre deux lots.
- `SyncInboundRecord` conserve la décision `APPLIED`, `CONFLICT` ou `REJECTED` : aucune donnée hors-ligne n'est silencieusement supprimée.

## Migrations ajoutées
- `treasury.0005` : champs et modèles d'affectation.
- `treasury.0006` : règle 60/40 pour les écoles existantes.
- `treasury.0007` : contrainte d'idempotence unique par école.
- `sync.0001` : devices, change log, lots et lignes.
- `bulk.0001` : jobs et lignes d'import.

## Évolution
Pour les très gros clients, isoler les données dans une base dédiée tout en gardant le contrôle plane (abonnements, utilisateurs, facturation) dans la base plateforme. Le code applicatif doit continuer à exiger `school_id` dans toutes les requêtes pour rester compatible.
