# Documentation API

## Bases
- Préfixe : `/api/` (les anciens liens `/api/v1/...` redirigent).
- Schéma : `/api/schema/`, Swagger `/api/docs/`, ReDoc `/api/redoc/`.
- Authentification : `Authorization: Bearer <access>` ou session. Login `/api/auth/login/`, refresh `/api/auth/refresh/`.
- Erreurs : `{ "detail": "..." }` ou `{ "champ": ["message"] }` ; `403` pour un refus métier/rôle, `404` pour un objet hors périmètre.
- Filtres : `django-filter` (`?school=`, `?status=`, ...) et `search_fields` (`?search=`).
- École active : en-tête `X-School-ID` ou `?active_school=` > session `cga_active_school_id` > membership principal > unique école accessible. `?school=` reste un filtre de liste ; un choix explicite illustre ou non autorisé renvoie `403`.

## Données de simulation
- Jeu complet : `python3 manage.py seed_demo --reset` (idempotent ; mot de passe commun `password@2026`). Détails dans `docs/DEMO_DATA.md`.
- Comptes utiles : `directeur@cgascholar.local` (imports, finances, paie), `caissier@cgascholar.local` (paiements), `comptable@cgascholar.local` (approbations), `admin@cgascholar.local` (plateforme, `?school=1`).
- Exemples de fichiers prêts à importer : `docs/examples/csv/students.csv`, `docs/examples/csv/staff.csv`, `docs/examples/csv/debts.csv`.
- Les exemples `students.csv` et `staff.csv` utilisent des identifiants `sim_*` et des e-mails `@example.test` pour ne pas entrer en conflit avec le seed.
- `debts.csv` référence les matricules du seed (`ELV-2026-00001` …) et l'année `2027-2028`. Créez cette année avant l'import, ou remplacez-la par une année ouverte existante.

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "directeur@cgascholar.local", "password": "password@2026"}' | jq -r .access)

curl http://localhost:8000/api/me/ -H "Authorization: Bearer $TOKEN"
```

## Domaines
| Domaine | Routes principales |
|---|---|
| Auth / compte | `auth/*`, `me/`, `me/active-school/`, `users/`, `platform/users/` |
| Établissements | `schools/`, `schools/{id}/memberships/`, `school-years/`, `settings/`, `subscriptions/`, `plans/`, `features/`, `public/schools/`, `public/plans/` |
| Scolaire | `directions/`, `classes/`, `staff/`, `students/`, `cashier/students/`, `cashier/classes/`, `assignments/` |
| Pointage | `attendance-sessions/`, `attendance-lines/`, `attendance/reports/` |
| Frais | `fee-items/`, `fee-scales/`, `installments/`, `debts/` |
| Finance | `cash-boxes/`, `transactions/`, `allocation-rules/`, `allocations/`, `finance/revenue-allocation/` |
| Paie | `payslips/` |
| Sync | `sync/devices/`, `sync/changes/`, `sync/upload/`, `sync/status/`, `sync/batches/` |
| Import | `bulk/imports/`, `bulk/imports/{id}/`, `bulk/imports/{id}/commit/`, `bulk/imports/{id}/rows/{row}/` |
| Plateforme | `platform/overview/`, `platform/owners/`, `platform/schools/{id}/activate|deactivate|owner|promoter/`, `platform/plans/` |

## Documents
- Le backend n'expose plus de rendu PDF. Le frontend prépare les documents à partir des données JSON et de la configuration `SchoolSettings` (`paper_size`, logo, en-tête, pied de page) fournie par l'API.

## E-mail et notifications
- `User.email` est obligatoire, normalisé en minuscules et unique sans tenir compte de la casse (`unique_user_email_ci`). Les imports sans e-mail reçoivent une adresse placeholder `@users.cgascholar.local`.
- `/api/auth/login/` accepte `email` ou `username` ; `email` est prioritaire et la casse est ignorée.
- `/api/auth/register/` exige un e-mail valide et unique. `/api/auth/forgot-password/` accepte l'e-mail ou le nom d'utilisateur ; le lien de réinitialisation n'est envoyé qu'au compte concerné.
- Notifications e-mail : inscription, verrouillage, changement/réinitialisation de mot de passe, accès et propriétaires, transactions approuvées/rejetées/extournées, fiches de paie approuvées/payées. Destinataires : utilisateur concerné, propriétaire/directeurs de l'école, administrateurs plateforme (sauf lien de réinitialisation).
- En production, configurer `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `DEFAULT_FROM_EMAIL` et `FRONTEND_URL`.

## Multi-établissements et propriétaires
- `GET /api/me/` renvoie `active_school`, `is_platform_admin`, `effective_role` et la liste `schools` (rôle effectif, `is_owner`, périmètre).
- `POST /api/me/active-school/ { "school": <id> }` mémorise l'école courante dans la session ; `DELETE /api/me/active-school/` réinitialise au membership principal.
- Le proviseur (`School.owner`, rôle `director`) gère `GET|POST /api/schools/{id}/memberships/` et `GET|PATCH|DELETE /api/schools/{id}/memberships/{member_id}/`. Il ne peut ni attribuer `cga_admin`, ni modifier un compte administrateur plateforme, ni révoquer son propre accès.
- `GET /api/platform/owners/` liste les écoles affiliées et leur proviseur (`?school=`, `?owner=`, `?is_active=`, `?search=`). `PATCH /api/platform/schools/{id}/owner/ { "owner": <id>|null }` nomme ou délie un proviseur ; `DELETE` équivaut à `null`.
- Le rôle d'une école est porté par `UserSchoolMembership.role` et s'applique dans l'école active ; le rôle global `User.role` reste réservé à la plateforme.

## Idempotence des transactions
`POST /api/transactions/` accepte soit `idempotency_key` dans le corps, soit l'en-tête `Idempotency-Key`. Un retry avec la même clé et la même école renvoie la transaction originale avec `201` au lieu d'en créer une seconde. Contrainte DB : `unique_school_transaction_idempotency`.

## Affectation des recettes
- `GET /api/allocation-rules/` : règles par école ; 60 % `PERSONNEL`, 40 % `OPERATIONS` par défaut.
- `GET /api/allocations/` : ledger en lecture seule, y compris extournes.
- `GET /api/finance/revenue-allocation/?currency=USD` : montants collectés, affectés, dépensés, restants, non affectés et contrôle de rapprochement.

## Protocole de synchronisation
```http
GET /api/sync/changes/?since=0&limit=200&entity=student
→ { "changes": [...], "next_cursor": 123, "has_more": true }

POST /api/sync/upload/
{
  "batch_id": "uuid-du-lot",
  "device_id": "uuid-de-l-appareil",
  "changes": [
    {
      "client_uuid": "uuid-de-la-modification",
      "entity": "student|attendance.line|transaction",
      "operation": "create|update",
      "server_id": 12,
      "base_revision": 3,
      "payload": { "...": "..." }
    }
  ]
}
```
- Entités immuables : `transaction`, `allocation`, `payslip` (aucune `update` acceptée).
- `server_id` + `base_revision` requis pour une modification ; si la révision serveur est supérieure, la ligne est `CONFLICT`.
- Un `batch_id` déjà reçu renvoie son résultat initial avec `200`.
- Les transactions hors-ligne sont forcées en `STUDENT_PAYMENT` et affectées automatiquement.

## Import CSV

### Règles générales
- `POST /api/bulk/imports/` : `multipart/form-data` avec `kind=students|staff|debts` et `file=@rows.csv`.
- Rôles autorisés : `cga_admin`, `promoter`, `director`, `accountant`.
- L'établissement est forcé depuis l'école courante. Un compte multi-écoles ou `cga_admin` doit préciser `school=<id>` dans le corps ou la query string.
- Fichier UTF-8 (BOM accepté), avec ligne d'en-tête obligatoire. Les colonnes inconnues sont conservées dans `raw` mais ignorées. Les numéros de ligne commencent à `2` (l'en-tête est la ligne `1`).
- Réponse : `{ "id", "kind", "filename", "status", "summary": {"VALID", "ERROR", "IMPORTED"}, "rows": [{ "row_number", "raw", "normalized", "errors", "status", "entity_id" }] }`.
- Statuts : `VALIDATED` (aperçu), `COMPLETED` (tout importé), `PARTIAL` (au moins une erreur).
- `GET /api/bulk/imports/` liste les 50 derniers jobs ; `GET /api/bulk/imports/{id}/` renvoie le détail, erreurs ligne par ligne comprises.
- Le commit est partiel : chaque ligne valide est importée dans sa propre transaction ; chaque ligne en erreur conserve son motif. Les lignes déjà `IMPORTED` ne peuvent plus être corrigées.

### Colonnes acceptées

| `kind` | Colonnes obligatoires | Colonnes facultatives | Contraintes |
|---|---|---|---|
| `students` | `username`, `first_name`, `last_name` | `email`, `phone`, `address`, `guardian_name`, `guardian_phone`, `matricule`, `password` | `username` unique globalement ; `matricule` sert au contrôle doublon pendant l'aperçu mais reste généré automatiquement à l'import ; `email` unique insensible à la casse, placeholder `@users.cgascholar.local` si absent ; `password` ≥ 8 caractères. |
| `staff` | `username`, `first_name`, `last_name`, `employee_number` | `email`, `phone`, `address`, `staff_type`, `direction`, `hire_date`, `password`, `role` | `username` et `employee_number` uniques ; `staff_type` = `teacher`, `admin` ou `support` ; `direction` doit être un ID numérique (vide = toutes directions) ; `hire_date` au format `YYYY-MM-DD` ; `role` réservé à `cga_admin`, sinon `teacher` par défaut. |
| `debts` | `student`, `fee_item`, `school_year`, `amount_due` | `currency` (défaut `USD`) | `student` = matricule ou ID ; `fee_item` = libellé insensible à la casse ou ID ; `school_year` = nom insensible à la casse ou ID ; `amount_due` décimal ; doublon `(student, fee_item, school_year)` refusé ; l'année doit être ouverte. |

### Fichiers d'exemple

| Fichier | `kind` | Usage |
|---|---|---|
| `docs/examples/csv/students.csv` | `students` | 3 élèves `sim_student_*` avec e-mail, téléphone, tuteur et mot de passe. |
| `docs/examples/csv/staff.csv` | `staff` | 1 enseignant, 1 administratif, 1 membre de soutien `sim_*`. |
| `docs/examples/csv/debts.csv` | `debts` | 3 dettes sur les élèves du seed, rubriques du seed et année `2027-2028`. |

```bash
BASE=http://localhost:8000/api

# Année cible de debts.csv (à créer une seule fois)
curl -X POST "$BASE/school-years/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"2027-2028","start_date":"2027-09-01","end_date":"2028-06-30","is_active":false}'

# Aperçus
curl -F kind=students -F file=@docs/examples/csv/students.csv \
  "$BASE/bulk/imports/" -H "Authorization: Bearer $TOKEN"
curl -F kind=staff -F file=@docs/examples/csv/staff.csv \
  "$BASE/bulk/imports/" -H "Authorization: Bearer $TOKEN"
curl -F kind=debts -F file=@docs/examples/csv/debts.csv \
  "$BASE/bulk/imports/" -H "Authorization: Bearer $TOKEN"

# Correction d'une ligne en erreur (row_number = ligne CSV, 2 = 1re donnée)
curl -X PATCH "$BASE/bulk/imports/1/rows/3/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"phone":"+243810000999"}'

# Commit après lecture des erreurs
curl -X POST "$BASE/bulk/imports/1/commit/" -H "Authorization: Bearer $TOKEN"
```

Pour un compte `cga_admin`, ajouter `-F school=1` aux aperçus ou `?school=1` à l'URL. Le correctif `PATCH` fusionne les champs fournis avec la ligne brute puis relance la validation.
