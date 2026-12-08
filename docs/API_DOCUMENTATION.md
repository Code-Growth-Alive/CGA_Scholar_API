# Documentation de l'API

Ce guide décrit les contrats réellement exposés par le backend. Pour les champs,
types, paramètres et réponses détaillés de chaque opération, consulter le schéma
OpenAPI et Swagger UI. Les clés JSON et les chemins restent en anglais afin de
préserver la compatibilité des clients ; les résumés et descriptions Swagger
sont en français.

## Accès à la documentation et environnements

L'API déployée est hébergée sur `api.b-shule.com`. Son préfixe est
`/api` ; utiliser HTTPS pour toutes les requêtes.

| Ressource | Production | Développement local |
|---|---|---|
| Racine du serveur | `https://api.b-shule.com/` (page d'accueil : logos, version, liens) | `http://localhost:8000/` |
| API | `https://api.b-shule.com/api/` | `http://localhost:8000/api/` |
| Schéma OpenAPI JSON | `https://api.b-shule.com/api/schema/` | `http://localhost:8000/api/schema/` |
| Swagger UI | `https://api.b-shule.com/api/docs/` | `http://localhost:8000/api/docs/` |
| ReDoc | `https://api.b-shule.com/api/redoc/` | `http://localhost:8000/api/redoc/` |

Il n'y a pas d'interface d'administration Django : toute l'administration
(comptes, rôles et permissions, établissements, forfaits, abonnements) se fait
par l'API, avec un compte administrateur de plateforme (`cga_admin`).

Définir l'origine API dans le client plutôt que de concaténer manuellement
l'hôte à chaque route :

```bash
# Production
export API_BASE_URL="https://api.b-shule.com/api"

# Développement local : remplacer la valeur précédente
# export API_BASE_URL="http://localhost:8000/api"
```

Le catalogue des méthodes, paramètres, corps et réponses de chaque opération
est dans [`API_ENDPOINTS.md`](API_ENDPOINTS.md). Le schéma dynamique fait foi
si le catalogue statique et l'API déployée divergent.

Les anciennes URL `/api/v1/...` sont redirigées vers `/api/...`. Le backend ne
fournit pas de frontend ni de rendu PDF ; l'application cliente assemble les
documents à partir des réponses JSON et de `SchoolSettings`.

## Authentification

La plupart des routes exigent un jeton d'accès JWT. Le jeton est renvoyé par
`POST /api/auth/login/` et doit être envoyé dans l'en-tête HTTP :

```http
Authorization: Bearer <access>
```

Le corps de connexion accepte `email` ou `username` avec `password`. Si les deux
identifiants sont fournis, `email` est prioritaire. La réponse contient
`access`, `refresh` et `user`.

```bash
curl -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"email":"<adresse-e-mail>","password":"<mot-de-passe>"}'
```

| Opération | Méthode et route | URL de production | Accès |
|---|---|---|---|
| Inscription | `POST /api/auth/register/` | `https://api.b-shule.com/api/auth/register/` | Public, limité en débit |
| Alias d'inscription | `POST /api/auth/signup/` | `https://api.b-shule.com/api/auth/signup/` | Public |
| Connexion | `POST /api/auth/login/` | `https://api.b-shule.com/api/auth/login/` | Public, limité en débit |
| Renouvellement | `POST /api/auth/refresh/` | `https://api.b-shule.com/api/auth/refresh/` | Avec un jeton `refresh` |
| Vérification | `POST /api/auth/verify/` | `https://api.b-shule.com/api/auth/verify/` | Jeton fourni dans le corps |
| Déconnexion | `POST /api/auth/logout/` | `https://api.b-shule.com/api/auth/logout/` | Authentifié ; révoque le jeton `refresh` fourni |
| Changement de mot de passe | `POST /api/auth/change-password/` | `https://api.b-shule.com/api/auth/change-password/` | Authentifié |
| Demande de réinitialisation | `POST /api/auth/forgot-password/` | `https://api.b-shule.com/api/auth/forgot-password/` | Public, réponse non révélatrice |
| Confirmation de réinitialisation | `POST /api/auth/reset-password/` | `https://api.b-shule.com/api/auth/reset-password/` | Public, avec `uid` et `token` |

En développement, une réponse de réinitialisation peut inclure le jeton si
`DEBUG=True`. Ne pas exposer cette configuration en production.

## Sélection de l'établissement

Un utilisateur peut être membre de plusieurs établissements. Pour les routes
qui utilisent l'établissement actif, la sélection suit cet ordre :

1. En-tête `X-School-ID`.
2. Paramètre `active_school`.
3. Établissement conservé dans la session.
4. Membership actif principal.
5. Seul établissement accessible, si le compte n'en a qu'un.

`GET /api/me/` expose le profil, le rôle effectif, l'établissement actif et les
établissements accessibles. `POST /api/me/active-school/` sélectionne un
établissement ; `DELETE` efface ce choix de session. Une école inactive ou hors
périmètre est refusée.

Le filtre `?school=<id>` sur une liste n'est pas un sélecteur d'établissement :
il filtre les résultats à l'intérieur du périmètre autorisé. Il ne permet pas
d'accéder à une autre école. Les administrateurs de plateforme doivent fournir
un établissement lorsqu'une opération l'exige.

## Conventions de requête et de réponse

- Les routes CRUD utilisent le JSON, sauf les imports qui acceptent un fichier
  `multipart/form-data`.
- Les listes paginées ont la forme `{ "count", "next", "previous", "results" }`.
  Les paramètres sont `page` et `page_size` ; la taille maximale est 100.
- Les filtres disponibles sont propres à chaque ressource et sont indiqués dans
  Swagger. Les paramètres `search` et `ordering` ne sont proposés que par les
  vues qui les configurent.
- Les erreurs de validation sont généralement structurées par champ ; les
  refus métier utilisent souvent `detail`. Les clients doivent accepter les
  deux formes et ne pas dépendre d'un texte d'erreur particulier.

| Code | Signification habituelle |
|---|---|
| `400` | Paramètres, format ou données invalides |
| `401` | Authentification absente, invalide ou expirée |
| `403` | Rôle ou établissement non autorisé |
| `404` | Ressource inexistante ou hors périmètre |
| `409` | Conflit d'état ou opération métier impossible |
| `429` | Limite de requêtes dépassée |

## Routes par domaine

Les opérations standards de liste, détail, création, modification et
suppression sont disponibles uniquement lorsque la vue le permet. Les actions
spécifiques sont listées ici ; Swagger constitue l'inventaire exact des
méthodes permises.

| Domaine | Préfixes et routes principales |
|---|---|
| Profil et authentification | `/auth/*`, `/me/`, `/me/active-school/`, `/me/active-school-year/` |
| Comptes, rôles et approbations | `/users/`, `/roles/`, `/schools/{id}/roles/`, `/permissions/`, `/approval-requests/` |
| Établissements et SaaS | `/schools/`, `/schools/{id}/memberships/`, `/school-years/`, `/settings/`, `/subscriptions/`, `/plans/`, `/features/` |
| Données publiques | `/public/app-info/`, `/public/plans/`, `/public/schools/` |
| Administration plateforme | `/platform/overview/`, `/platform/owners/`, `/platform/users/`, `/platform/plans/`, `/platform/schools/{id}/activate/`, `deactivate/`, `owner/`, `promoter/` |
| Scolaire | `/directions/`, `/classes/`, `/students/`, `/staff/`, `/student-class-histories/`, `/assignments/` |
| Recherche caissier | `/cashier/students/`, `/cashier/classes/` |
| Présence | `/attendance/sessions/`, `/attendance/lines/`, `/attendance/corrections/`, `/attendance/reports/` |
| Frais | `/fee-items/`, `/fee-scales/`, `/installments/`, `/debts/` |
| Trésorerie | `/cash-boxes/`, `/expense-categories/`, `/exchange-rates/`, `/transactions/`, `/attachments/`, `/cash-closures/` |
| Affectations et rapports financiers | `/allocation-rules/`, `/allocations/`, `/finance/revenue-allocation/` |
| Paie | `/salary-contracts/`, `/salary-advances/`, `/payslips/`, `/payslip-lines/` |
| Audit | `/audit/` (lecture seule ; champs lisibles `user_name`, `school_name`, `action_display`, `entity_display`, `entity_repr`, `summary`, `changes`) |
| Synchronisation | `/sync/devices/`, `/sync/changes/`, `/sync/upload/`, `/sync/status/`, `/sync/batches/` |
| Imports CSV | `/bulk/imports/`, `/bulk/imports/{id}/`, `/bulk/imports/{id}/commit/`, `/bulk/imports/{id}/rows/{row_number}/` |

Actions notables :

- Présences : `POST /attendance/sessions/{id}/mark-all-present/`,
  `/validate/` et `/unlock/`.
- Années scolaires : `POST /school-years/{id}/activate/`,
  `/copy-fee-scales/` (`from_year`, `augmentation_pct` ; copie aussi les
  échéances) et `/generate-debts/` ; `GET /school-years/{id}/summary/`.
  `POST /school-years/` accepte `copy_fee_scales_from` pour créer l'année et
  copier les barèmes en une seule opération (tout ou rien).
- Établissements : `PATCH /schools/{id}/` (informations), `POST`/`DELETE
  /schools/{id}/logo/` (logo) ; `POST /schools/{id}/setup/` accepte une liste
  `directors` facultative et signale les directions sans directeur
  (`pending_directors`).
- Paramètres : `GET /settings/current/`. `paper_width_mm` n'est exigée que
  pour `paper_size = "CUSTOM"` ; pour les autres formats, elle est déduite
  du format. L'enregistrement des règles est atomique (tout ou rien).
- Comptes : `GET /users/pending/` ; `POST /users/{id}/approve/`,
  `/activate/`, `/deactivate/` et `/reset-password/`.
- Rôles : `POST /roles/{code}/reset/` (définition globale) ;
  `GET`/`POST /schools/{id}/roles/`, `PATCH`/`DELETE
  /schools/{id}/roles/{code}/` et `POST /schools/{id}/roles/{code}/reset/`
  (rôles et permissions propres à un établissement).
- Approbations : `POST /approval-requests/{id}/approve/`, `/reject/` et
  `/cancel/`.
- Élèves : `GET /students/{id}/record/` (historique des classes, situation
  financière) ; `GET /students/?school_class=<id>`. Les cours, notes et
  horaires sont reportés à la prochaine version.
- Rubriques de frais : `POST /fee-items/{id}/configure-scales/` ;
  `GET /fee-items/?school_class=<id>`.
- Dettes : `POST /debts/{id}/discount/` ; `GET /debts/?outstanding=true`.
- Transactions : `POST /transactions/{id}/approve/`, `/reject/`, `/disburse/`
  et `/reverse/` ; `GET /transactions/?status=APPROVED` (sorties à décaisser) ;
  `GET /transactions/summary/` ; `GET /transactions/?flow=in|out`.
- Taux de change : `GET /exchange-rates/current/`.
- Abonnements : `POST /subscriptions/{id}/renew/`. `end_date` est
  facultative à la création (fin du premier cycle de facturation).
- Paie : `POST /payslips/{id}/approve/` (promoteur) et `/pay/` (percepteur,
  `finance.disburse`, sur sa caisse).
- Caisses : `GET /cash-boxes/{id}/journal/`.

### Année scolaire sélectionnée

Les listes liées à une année (barèmes, dettes, inscriptions, transactions,
présences) sont filtrées par l'année choisie, dans cet
ordre de priorité :

1. paramètre `?school_year=<id>` (ou `?school_year=active`) ;
2. en-tête `X-School-Year-ID` ;
3. choix mémorisé en session par `POST /me/active-school-year/`
   (`{"school_year": <id>}`) ; `DELETE` l'efface.

Sans sélection, toutes les années sont renvoyées. Changer d'année ne modifie
aucune donnée : la caisse et les dossiers des élèves sont conservés. La liste
des élèves n'est filtrée que par le paramètre explicite `?school_year=`.

Le nom d'une année est facultatif à la création : il est déduit des dates
(`2026-2027`). Les variantes `2026/2027` ou `2026 – 2027` sont normalisées.

Le niveau d'une classe est enregistré sans suffixe : `5e`, `5ème` ou `5`
deviennent `5`.

## Permissions et périmètre

Toutes les autorisations sont vérifiées côté serveur ; masquer un bouton dans
le client ne remplace jamais ces contrôles.

L'accès repose sur des **permissions** attachées à chaque type d'utilisateur
(`promoter`, `supervisor`, `director`, `prefect`, `cashier`, `accountant`,
`cga_admin` et les rôles personnalisés). `GET /me/` renvoie la liste
`permissions` du compte dans l'établissement actif : le frontend s'en sert
pour afficher ou masquer les commandes.

En résumé :

| Opération | Permission | Rôles par défaut |
|---|---|---|
| Créer, modifier, désactiver des comptes | `users.manage` | Administrateur |
| Consulter les comptes | `users.view` | Promoteur, Proviseur |
| Informations et logo de l'établissement | `school.edit` | Promoteur |
| Paramètres généraux | `settings.manage` | Promoteur |
| Gestion des élèves et inscriptions | `students.manage`, `enrollments.manage` | Proviseur |
| Verrouillage des séances de présence | `attendance.lock` | Proviseur |
| Corrections de présence | `attendance.correct` | Proviseur, Directeur |
| Entrées (paiements des élèves, recettes) | `finance.inflow` | Caissier, Comptable |
| Demandes de sortie (dépenses) | `finance.outflow` | Préfet |
| Sortie d'argent des dépenses validées | `finance.disburse` | Caissier / Percepteur |
| Approbation des opérations sensibles | `approvals.decide` | Promoteur |

Chaque établissement peut adapter les permissions d'un rôle ou créer ses
propres rôles (`/schools/{id}/roles/`) ; l'adaptation ne s'applique qu'à ses
membres.

Tout membre du personnel lit les données de référence de son établissement
(établissement, sections, années scolaires, classes), quel que soit son rôle.
Les données financières (taux de change, catégories de dépenses, rubriques et
barèmes de frais) restent réservées aux rôles qui en ont la permission : le
Directeur ne voit rien des finances.

Le Directeur ne voit que sa direction et le Caissier que sa caisse. Le
détail complet (catalogue, matrice par rôle, périmètres, circuit
d'approbation) se trouve dans [Rôles et permissions](ROLES_AND_PERMISSIONS.md).

Une route refusée renvoie `403`. Une opération sensible effectuée sans
`approvals.decide` renvoie `202` avec une demande d'approbation au lieu
d'être exécutée.

## Paiements et intégrité financière

### Paiement en ligne

`POST /api/transactions/` crée une transaction comptabilisée. Pour un paiement
de frais, le serveur attribue le numéro et l'affectation de recette selon la
règle active.

Les opérations se répartissent en deux flux :

- **Entrées** (`STUDENT_PAYMENT`, `OTHER_INCOME`) : permission
  `finance.inflow` (Caissier, Comptable). Le caissier n'opère que sur sa
  caisse.
- **Sorties** (`EXPENSE`, `SALARY_ADVANCE`, `SALARY_PAYMENT`,
  `BANK_DEPOSIT`), en trois étapes :
  1. le Préfet (`finance.outflow`) enregistre la demande →
     `PENDING_APPROVAL` ;
  2. le Promoteur la valide (`POST /transactions/{id}/approve/`) →
     `APPROVED`, ou la rejette (`/reject/`) ;
  3. le Percepteur de la caisse effectue la sortie d'argent
     (`POST /transactions/{id}/disburse/`, `finance.disburse`) → `POSTED`.
     Une sortie en espèces ne peut pas dépasser le solde de la caisse.

  Seule l'étape 3 modifie le solde. En mode `threshold` (paramètre
  `outflow_approval_mode`), une sortie sous le seuil (500 USD par défaut)
  passe directement en `APPROVED`. Détails : [Rôles et
  permissions](ROLES_AND_PERMISSIONS.md).

Les transactions ne se modifient ni ne se suppriment (`PUT`, `PATCH` et
`DELETE` renvoient `405`) : on les extourne.

Les identifiants ci-dessous sont illustratifs : utilisez ceux renvoyés par les
routes de l'établissement auquel le compte connecté a accès.

```bash
curl -X POST "$API_BASE_URL/transactions/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: 8bb6f4bd-1f01-4fe2-9b2b-6e9a80bce2ef" \
  -d '{
    "school": 1,
    "cash_box": 1,
    "type": "STUDENT_PAYMENT",
    "student": 12,
    "fee_item": 3,
    "amount": "125.00",
    "currency": "USD",
    "method": "CASH"
  }'
```

La clé d'idempotence peut aussi être envoyée comme `idempotency_key` dans le
corps. Elle est unique par établissement lorsqu'elle est non nulle. Un retry
renvoie la transaction déjà créée avec le statut HTTP `201`; il ne crée pas une
seconde écriture. Les extournes exigent un motif et créent une écriture liée à
l'originale ; elles ne suppriment pas l'historique. Sans `approvals.decide`,
une extourne crée une demande d'approbation (`202`). Une seule demande
d'extourne peut être en attente par pièce : une 2e demande renvoie `409` avec
la demande existante (`approval_request`). Le champ `pending_reversal` de
chaque transaction donne l'identifiant de la demande en attente (`null` sinon).

### Paiement dans une autre devise que la dette

Un paiement d'élève peut être encaissé en CDF sur une dette en USD (ou
l'inverse). Le serveur le convertit au taux du jour (`/exchange-rates/`, taux
direct ou inverse à la date de l'opération) et renseigne :

| Champ | Contenu |
|---|---|
| `applied_amount` | montant imputé sur la dette, dans la devise de la dette |
| `applied_currency` | devise de la dette |
| `applied_rate` | taux appliqué (1 unité payée = `applied_rate` unités de la dette) |
| `exchange_rate` | taux de change utilisé |

La dette (`amount_paid`, `remaining`, `solvency_status`) tient compte du
montant converti. L'argent reste encaissé dans sa devise : solde de la caisse
et affectation des recettes en CDF. Sans taux défini pour la date, le
paiement est refusé (`400`) : enregistrez d'abord le taux du jour.

## Synchronisation hors ligne

Le serveur offre un protocole de synchronisation, mais le dépôt ne contient pas
de client offline-first, de PWA ou de service worker.

### Télécharger les changements

```http
GET /api/sync/changes/?since=0&limit=200
Authorization: Bearer <access>
X-School-ID: 1
```

La réponse contient `changes`, `next_cursor` et `has_more`. Le curseur est
l'identifiant global des changements de l'établissement. `limit` vaut 200 par
défaut et est plafonné à 500. Un client doit persister le curseur par
établissement et avancer après avoir appliqué les changements reçus. Si le
filtre `entity` est utilisé, ne pas réutiliser le curseur filtré pour une
lecture globale : des changements d'autres entités pourraient être ignorés.

### Envoyer un lot

```json
{
  "batch_id": "uuid-stable-du-lot",
  "device_id": "uuid-de-l-appareil",
  "changes": [
    {
      "client_uuid": "uuid-stable-de-la-modification",
      "entity": "student",
      "operation": "create",
      "payload": {
        "username": "eleve-hors-ligne",
        "first_name": "Aline",
        "last_name": "Test"
      }
    }
  ]
}
```

Entités entrantes acceptées : `student`, `attendance.line` et `transaction`.
Les opérations entrantes sont `create` et `update` ; la suppression hors ligne
n'est pas acceptée. Une modification doit fournir `server_id` et
`base_revision`. Si la révision serveur est plus récente que la base locale, la
ligne est retournée en `CONFLICT`.

Chaque réponse de lot contient un résumé et un résultat par ligne :
`APPLIED`, `CONFLICT` ou `REJECTED`. Le premier envoi réussi renvoie `201`.
Un nouvel envoi du même `(school, batch_id)` renvoie le résultat initial avec
`200`. Un `client_uuid` déjà appliqué dans la même école est dédupliqué même
s'il réapparaît dans un autre lot.

Pour une transaction hors ligne, le serveur impose le type
`STUDENT_PAYMENT`, attribue un numéro et crée la transaction en attente
d'approbation (`PENDING_APPROVAL`). Aucune affectation comptable n'est créée
avant son approbation par une route autorisée. Le client ne doit donc ni
calculer les numéros ni considérer un paiement en attente comme comptabilisé.

`SyncInboundRecord` conserve le statut et les détails de traitement, pas le
payload complet. Le client doit garder sa propre outbox jusqu'à confirmation
et traiter explicitement les conflits et rejets.

## Imports CSV

Le service accepte des fichiers CSV UTF-8 (avec ou sans BOM), pas des fichiers
Excel. Le point d'entrée est `POST /api/bulk/imports/` en
`multipart/form-data` avec `kind` et `file`. Il renvoie un aperçu sans créer
immédiatement les entités ; les lignes valides sont importées ensuite par
`POST /api/bulk/imports/{id}/commit/`.

| `kind` | Champs requis | Champs optionnels |
|---|---|---|
| `students` | `username`, `first_name`, `last_name` | `email`, `phone`, `address`, `guardian_name`, `guardian_phone`, `matricule`, `password` |
| `staff` | `username`, `first_name`, `last_name`, `employee_number` | `email`, `phone`, `address`, `staff_type`, `direction`, `hire_date`, `password`, `role` |
| `debts` | `student`, `fee_item`, `school_year`, `amount_due` | `currency` (défaut `USD`) |

Les colonnes inconnues sont conservées dans `raw`, mais ne participent pas à la
validation. Les numéros de ligne commencent à 2, l'en-tête étant la ligne 1.
Les lignes en erreur peuvent être corrigées avec
`PATCH /api/bulk/imports/{id}/rows/{row_number}/`, puis revalidées. Une ligne
déjà importée ne peut plus être corrigée.

Le commit est partiel : chaque ligne est traitée dans sa propre transaction.
Une ligne invalide n'est pas créée et son erreur est conservée ; les autres
lignes valides peuvent être importées. Les années scolaires fermées sont
refusées pour les dettes et les barèmes.

Exemples CSV :

- [`students.csv`](examples/csv/students.csv)
- [`staff.csv`](examples/csv/staff.csv)
- [`debts.csv`](examples/csv/debts.csv)

Le jeu de données de démonstration et ses comptes sont décrits dans
[`DEMO_DATA.md`](DEMO_DATA.md). Les mots de passe de démonstration ne doivent
jamais être utilisés en production.

## Données de documents imprimés

`GET /api/settings/` expose notamment `paper_size`, les dimensions papier,
`show_logo_on_documents`, `document_header` et `document_footer`. Le frontend
est responsable du rendu et de l'export PDF. Les réglages de l'établissement
doivent être utilisés plutôt que des en-têtes ou logos codés en dur.
