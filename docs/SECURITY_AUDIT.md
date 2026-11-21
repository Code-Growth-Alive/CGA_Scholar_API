# Audit de Sécurité

## Modèle de menaces
| Menace | Contrôle |
|---|---|
| Accès inter-établissements | `accessible_school_ids()` + `SchoolScopedViewSetMixin` fail-closed ; objets hors périmètre renvoyés en `404` |
| Élévation de privilèges | Attribution de rôles réservée à `cga_admin` via `RoleAssignmentGuard` et `UserViewSet` |
| Caissier configurant la comptabilité | `CashierReadOnly`, `CashierWriteRestriction`, listes blanches resserrées |
| Double paiement | Contrainte unique `(school, idempotency_key)`, vérification avant validation DRF, réponse idempotente |
| Altération du ledger | `Allocation` append-only, extournes dédiées, `AuditLog` immuable |
| Rejeu de sync | `SyncBatch.batch_id` unique par école, `SyncAppliedUuid` par `client_uuid` |
| XSS / clickjacking / sniffing | `SecurityHeadersMiddleware`, `X_FRAME_OPTIONS=DENY`, `nosniff`, Permissions-Policy |
| Vol de session | Cookies `HttpOnly`, `Secure`, `SameSite=Lax`,JWT blacklist au logout |
| Force brute | Throttles `login`, `register`, `password_reset`, `sync`, `bulk`, `public` |

## Paramètres appliqués
- `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_SAMESITE`.
- `CSRF_COOKIE_SECURE`, `CSRF_COOKIE_SAMESITE`, `CSRF_TRUSTED_ORIGINS`.
- `SECURE_CONTENT_TYPE_NOSNIFF`, HSTS activé hors `DEBUG`, `SECURE_SSL_REDIRECT` activé par défaut en production.
- CSP enforce par défaut en production ; `SECURITY_CSP_REPORT_ONLY=True` uniquement pour le développement.

## Points de vigilance
- Ajuster `SECURITY_CSP` selon le frontend avant la mise en production.
- `CORS_ALLOWED_ORIGINS` et `CSRF_TRUSTED_ORIGINS` doivent être définis explicitement ; aucune origine sauvage.
- TLS doit être terminé par le reverse proxy ; ne pas exposer Gunicorn en HTTP direct.
- PostgreSQL + RLS peuvent ajouter une deuxième barrière d'isolation, mais ne remplacent pas les contrôles applicatifs.
- Les secrets (JWT, SMTP, DB) doivent venir de variables d'environnement ou d'un gestionnaire de secrets.

## Validation
Tests ajoutés pour : isolation inter-établissements, RBAC caissier, headers HTTP, idempotence, répartition financière, extourne, sync et import en masse.
 Commande : `python manage.py test`.
