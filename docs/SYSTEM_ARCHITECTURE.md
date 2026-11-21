# Architecture Système

## Vue d'ensemble

```mermaid
flowchart TB
  Client[Client WEB / Mobile hors-ligne] -->|HTTPS| Proxy[Reverse proxy TLS]
  Proxy --> Gunicorn[Gunicorn / Django ASGI]
  Gunicorn --> DRF[DRF ViewSets + permissions]
  DRF --> Services[Services métier]
  Services --> DB[(PostgreSQL recommandé)]
  Services --> Audit[AuditLog immuable]
  Client --> PDF[PDF préparé côté frontend]
  Sync[Sync API] --> DB
  Bulk[Bulk API] --> DB
  Finance[Allocation engine] --> DB
```

## Couches
1. **Présentation** : actuellement inexistante ; le client doit consommer `/api/` et appliquer `OFFLINE_FIRST_ARCHITECTURE.md`.
2. **API** : ViewSets DRF, actions `@action`, schéma OpenAPI `/api/schema/`.
3. **Sécurité** : JWT, `RolePermission`, `IsSuperAdmin`, `CashierReadOnly`, `CashierWriteRestriction`, `SecurityHeadersMiddleware`.
4. **Métier** : `treasury.services`, `core.validation`, `sync.services`, `bulk.services`.
5. **Données** : modèles Django, contraintes d'unicité, index, migrations.

## Contexte locataire
- `accessible_school_ids(user)` retourne `None` pour un admin plateforme, sinon l'ensemble des écoles autorisées via `UserSchoolMembership`, `Staff` ou `Student`.
- `SchoolScopedViewSetMixin` applique le filtrage en lecture et valide la cible en écriture. Si aucune école ne peut être résolue, la requête est refusée (fail-closed).
- Les actions super-admin utilisent `IsSuperAdmin` et `/api/platform/`.

## Matrice des rôles (extrait)
| Action | promoter | director | supervisor | cashier | accountant | cga_admin |
|---|---|---|---|---|---|---|
| CRUD paramètres frais | ✔ | ✔ | ✖ | ✖ | ✔ | ✔ |
| Saisie paiement élève | ✔ | ✔ | ✖ | ✔ | ✔ | ✔ |
| Autres écritures financières | ✔ | ✔ | ✖ | ✖ | ✔ | ✔ |
| Approbation / extourne | ✔ | ✔ | ✖ | ✖ | ✔ | ✔ |
| Pointage | ✔ | ✔ | ✔ | ✖ | ✖ | ✔ |
| Attribution de rôles | ✖ | ✖ | ✖ | ✖ | ✖ | ✔ |
| Administration plateforme | ✖ | ✖ | ✖ | ✖ | ✖ | ✔ |

## Flux financier
```mermaid
sequenceDiagram
  participant C as Caissier
  participant API as TransactionViewSet
  participant S as allocate_transaction
  participant L as Allocation (ledger)
  C->>API: POST /transactions/ + Idempotency-Key
  API->>API: numéro séquentiel + verrou DB
  API->>S: recette POSTED
  S->>L: 60 % PERSONNEL / 40 % OPERATIONS
  API-->>C: transaction + allocations
```

## Flux de synchronisation
```mermaid
sequenceDiagram
  participant M as Client mobile
  participant D as /sync/changes
  participant U as /sync/upload
  M->>D: GET ?since=cursor
  D-->>M: change log incrémental
  M->>U: POST batch_id + changements + client_uuid
  U-->>M: APPLIED / CONFLICT / REJECTED par ligne
```

## Déploiement cible
- TLS obligatoire en amont, `SECURE_SSL_REDIRECT` activable via variables d'environnement.
- Gunicorn/Uvicorn + reverse proxy, base PostgreSQL, sauvegardes chiffrées, observabilité (logs structurés, métriques, alerting).
- SQLite conservé uniquement pour le développement et les tests.
