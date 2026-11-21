# Audit Technique — CGA Scholar

## Périmètre
Audit du dépôt tel qu'existant avant modifications : backend Django REST API, modèles multi-établissements, gestion financière, pointage, frais scolaires, paie et abonnements SaaS. Aucun frontend, PWA ou service worker n'existe dans le dépôt.

## Stack constatée
- Django >=5.0, Django REST Framework, SimpleJWT (access + refresh + blacklist), `django-filter`, `drf-spectacular`. Les documents PDF sont préparés par le frontend.
- Base de données : SQLite (`db.sqlite3`) ; fichiers statiques/media servis par Django en `DEBUG`.
- Authentification : JWT + session ; permission globale `IsAuthenticated`.
- 84 tests de base, tous verts (`python manage.py test`).

## Constats principaux
| Domaine | Avant | Après |
|---|---|---|
| Multi-tenant | Filtrage par `school` présent mais incomplet sur les actions de création/mise à jour ; risque de wrote-cross-tenant | `SchoolScopedViewSetMixin` fail-closed, résolution FK récursive, contrôle de tous les payloads |
| Rôles | Attributions de rôles accessibles aux directeurs ; caissiers pouvaient configurer frais/caisses | Garde `RoleAssignmentGuard`, `CashierReadOnly`, `CashierWriteRestriction`, listes blanches resserrées |
| Finance | Transactions sans répartition comptable ; reversals écrasaient des données ; pas de rapport de rapprochement | Règles d'affectation paramétrables, écritures `Allocation` append-only, extournes audités, rapport `/finance/revenue-allocation/` |
| Idempotence | `idempotency_key` simple, non unique, uniquement dans le corps | Contrainte unique par école, clé dans corps ou header `Idempotency-Key`, retour de l'original |
| Sync / hors-ligne | Aucun endpoint, aucun modèle, aucun idempotency global | App `sync` : change log, lots idempotents, conflits explicites, devices, statut |
| Import en masse | Aucun | App `bulk` : CSV, aperçu, correction ligne, commit partiel, historique |
| Sécurité HTTP | Headers de sécurité absents | `SecurityHeadersMiddleware`, cookies durcis, throttles dédiés |
| Documentation | 2 documents internes | 7 documents de référence ajoutés |

## Décision d'architecture
Multi-tenant à base partagée avec isolation applicative stricte par `school_id`, évolution future vers un modèle hybride (base partagée pour le contrôle plane, bases dédiées optionnelles pour les gros clients). Voir `SYSTEM_ARCHITECTURE.md`.

## Risques résiduels
- SQLite reste inadapté à une mise en production multi-utilisateurs : migrer vers PostgreSQL.
- Gunicorn, WhiteNoise et le pilote PostgreSQL sont fournis ; le reverse proxy TLS et la CI restent à configurer chez l'hébergeur.
- CSP enforce par défaut en production (`SECURITY_CSP_REPORT_ONLY=False`) ; ajuster les directives selon le frontend.
- Aucun frontend : la politique offline-first est décrite pour le futur client, pas encore implémentée.
