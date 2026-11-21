# Architecture du système

## Résumé exécutif

CGA Scholar est actuellement un backend Django/DRF multi-établissements. Le
dépôt ne comprend pas de frontend web ou mobile, de PWA, de service worker ni
de client offline. L'API, son contrat de synchronisation, les contrôles
d'accès et les données de l'application sont présents ; le client utilisateur
reste à développer.

L'architecture actuelle utilise une base partagée et l'isolation des écoles
dans la couche applicative. SQLite est la configuration par défaut. La
configuration non-SQLite du projet est préparée pour MySQL via PyMySQL ; elle
ne représente pas une abstraction vérifiée pour tous les moteurs Django.

## Architecture déployée

```mermaid
flowchart TB
  Browser[Client HTTP / application frontend à développer] -->|HTTPS via proxy| Passenger[Passenger WSGI]
  Passenger --> Django[Django et middleware]
  Django --> DRF[API REST et schéma OpenAPI]
  DRF --> Auth[JWT, session, permissions et périmètre école]
  Auth --> Views[ViewSets et vues API]
  Views --> Services[Services métier : finance, sync, imports]
  Services --> Database[(Base relationnelle partagée)]
  Services --> Audit[Journal d'audit]
  DRF --> Static[WhiteNoise pour les ressources statiques]
```

Le proxy TLS et sa configuration dépendent de l'hébergeur. `passenger_wsgi.py`
expose l'application WSGI. Les migrations sont appliquées par la commande de
release lorsqu'elle est exécutée par la plateforme ; elles ne sont pas
automatiquement exécutées à chaque requête.

## Couches logicielles

1. **Client** — absent du dépôt. Le contrat frontend est décrit dans
   [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md) et le guide
   [`FRONTEND_INTEGRATION.md`](FRONTEND_INTEGRATION.md).
2. **API** — Django REST Framework, ViewSets, actions métier et routes
   `/api/`. OpenAPI est publié sur `/api/schema/`, Swagger UI sur
   `/api/docs/` et ReDoc sur `/api/redoc/`.
3. **Sécurité** — JWT et authentification de session, permissions de rôle,
   sélection du périmètre école, throttling, en-têtes HTTP et middleware de
   corrélation des requêtes.
4. **Domaine** — applications SaaS, académique, présence, frais, trésorerie,
   paie, synchronisation et imports CSV.
5. **Persistance** — modèles Django, migrations, contraintes d'unicité,
   journaux et base partagée.

## Multi-établissements

`UserSchoolMembership` définit l'appartenance et le rôle opérationnel dans une
école. `accessible_school_ids()` détermine les établissements accessibles.
`SchoolScopedViewSetMixin` filtre les vues qui l'utilisent et valide les
écritures configurées ; les modèles hors périmètre sont généralement absents
du queryset et renvoient `404`.

Ces garanties sont principalement applicatives, et non une politique RLS ou
une contrainte composite uniforme au niveau de la base. Les routes et services
qui ne passent pas par le mixin doivent appliquer leurs propres contrôles. Les
détails du modèle, des limites et des contraintes sont dans
[`DATABASE_ARCHITECTURE.md`](DATABASE_ARCHITECTURE.md).

L'établissement actif peut être sélectionné par `X-School-ID`, `active_school`,
la session, le membership principal ou l'unique membership accessible. Le
paramètre `school` d'une liste est un filtre de données et ne confère pas
d'accès à une autre école.

## Matrice synthétique des rôles

`cga_admin` et les superutilisateurs contournent les rôles d'application sur
les routes prévues pour les utilisateurs authentifiés ; certaines actions de
plateforme exigent explicitement l'administrateur de plateforme. Les droits
restent limités par l'école et parfois par la méthode HTTP.

| Domaine | promoter | director | supervisor | cashier | accountant | cga_admin |
|---|---:|---:|---:|---:|---:|---:|
| Élèves, classes, personnel | ✓ | ✓ | ✓ | Consultation limitée | — | ✓ |
| Présences et corrections | ✓ | ✓ | ✓ | — | — | ✓ |
| Paramètres et barèmes de frais | ✓ | ✓ | — | — | ✓ | ✓ |
| Consultation des dettes | ✓ | ✓ | — | Lecture seule | ✓ | ✓ |
| Paiement scolaire en caisse | ✓ | ✓ | — | ✓ (création seulement) | ✓ | ✓ |
| Autres écritures de trésorerie | ✓ | ✓ | — | — | ✓ | ✓ |
| Paie | ✓ | ✓ | — | — | ✓ | ✓ |
| Imports CSV | ✓ | ✓ | — | — | ✓ | ✓ |
| Synchronisation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Administration de plateforme | — | — | — | — | — | ✓ |

Cette matrice est un résumé des `allowed_roles` et restrictions présents dans
les vues, pas une spécification de toutes les actions. Consulter le contrat
OpenAPI et les tests pour une opération précise.

## Flux financiers

### Paiement en ligne

```mermaid
sequenceDiagram
  participant C as Client autorisé
  participant API as API transactions
  participant DB as Base de données
  participant A as Service d'affectation
  C->>API: POST /api/transactions/ + clé d'idempotence optionnelle
  API->>DB: Vérifie le périmètre et attribue le numéro dans la transaction
  API->>DB: Crée la transaction comptabilisée
  API->>A: Affecte la recette selon la règle active
  A->>DB: Crée les écritures d'affectation
  API-->>C: Transaction et écritures
```

La création standard attribue un numéro serveur, crée une transaction
comptabilisée et lance l'affectation en cas de recette et de règle applicable.
Une nouvelle requête avec la même clé et la même école renvoie la transaction
existante. Une extourne crée une écriture liée ; l'originale et ses affectations
changent de statut sans suppression de leur historique.

### Paiement reçu par synchronisation

Les transactions créées hors ligne sont différentes des créations standard :
le serveur force le type `STUDENT_PAYMENT`, leur attribue un numéro, puis les
conserve à l'état `PENDING_APPROVAL`. L'affectation et l'impact final sur le
solde n'interviennent qu'après approbation.

## Flux de synchronisation

```mermaid
sequenceDiagram
  participant Client as Client hors ligne à développer
  participant Changes as GET /api/sync/changes/
  participant Upload as POST /api/sync/upload/
  Client->>Changes: since=curseur de l'école
  Changes-->>Client: changements et next_cursor
  Client->>Client: Applique les changements localement avant d'avancer le curseur
  Client->>Upload: batch_id stable et client_uuid par changement
  Upload-->>Client: résultat du lot et résultat par ligne
```

Le contrat détaillé, les conflits, les retries et les limites de plateforme
sont documentés dans [`OFFLINE_FIRST_ARCHITECTURE.md`](OFFLINE_FIRST_ARCHITECTURE.md).

## Déploiement et exploitation

- SQLite est utilisé si `DB_ENGINE` n'est pas défini. Le chemin MySQL utilise
  `django.db.backends.mysql`, PyMySQL et `utf8mb4`.
- Le verrou `select_for_update()` des compteurs n'assure pas un verrouillage de
  ligne avec SQLite ; vérifier les scénarios de concurrence sur le moteur de
  production.
- Le proxy doit terminer TLS et transmettre le schéma HTTPS correctement.
- Les fichiers `.env` et secrets ne doivent pas être versionnés. Voir
  [`.env.example`](../.env.example).
- Les journaux sont configurés avec rotation et identifiant `X-Request-ID` ;
  les niveaux et destinations dépendent de `LOG_LEVEL`, `LOG_FORMAT` et
  `LOG_DIR`.
- Les sauvegardes, la supervision, le reverse proxy et les déploiements de
  production relèvent de la configuration de l'hébergeur et doivent être testés
  séparément.
