# Rôles, permissions et approbations

Ce document décrit le contrôle d'accès de B-Shule : les types
d'utilisateurs, les permissions qu'ils portent, le périmètre de données de
chacun et le circuit d'approbation du promoteur. Il s'adresse aux
développeurs du frontend et aux administrateurs de la plateforme.

Toutes les règles sont appliquées par le serveur. Le frontend peut masquer
des boutons à partir de `GET /api/me/` (champ `permissions`), mais ce masquage
ne remplace jamais les contrôles de l'API.

## 1. Principe

- Chaque utilisateur a un **rôle** (type d'utilisateur), global (`User.role`)
  ou propre à un établissement (`Membership.role`). Le rôle de l'adhésion à
  l'établissement actif l'emporte.
- Chaque rôle porte une **liste de permissions** issue du catalogue
  (`GET /api/permissions/`). Les vues vérifient une permission, jamais un nom
  de rôle.
- Les rôles sont stockés en base (`RoleDefinition`) et se gèrent depuis
  l'administration : `GET/POST/PATCH/DELETE /api/roles/`. On peut créer des
  types d'utilisateurs personnalisés (par exemple « Secrétaire » avec
  `students.view` et `enrollments.manage`).
- Les **rôles système** sont créés par la migration `saas.0012` et par
  `python manage.py sync_roles`. Ils peuvent être modifiés mais pas supprimés ;
  `POST /api/roles/{code}/reset/` (ou `sync_roles --reset`) rétablit leurs
  permissions par défaut.
- Chaque établissement peut **adapter un rôle** ou **créer ses propres types
  d'utilisateurs** : `/api/schools/{id}/roles/` (voir section 3). La
  définition de l'établissement remplace alors la définition globale pour ses
  seuls membres.
- Un rôle désactivé (`is_active=false`) ne donne plus aucune permission.
- Tout membre du personnel d'un établissement lit les **données de
  référence** de cet établissement, quel que soit son rôle (voir section 4).
- L'administrateur de plateforme (`cga_admin` ou superutilisateur) a toutes les
  permissions.

## 2. Rôles système

| Code | Libellé | Rôle métier |
|---|---|---|
| `cga_admin` | Administrateur | Administration de la plateforme ; seul à créer, modifier, désactiver les comptes et à gérer les types d'utilisateurs. |
| `promoter` | Promoteur | Lecture globale de l'établissement, paramètres généraux, informations et logo de l'établissement, approbation des opérations sensibles et des décaissements. |
| `supervisor` | Proviseur | Lecture seule sur les comptes ; suivi de la ponctualité du personnel ; ouverture, validation (verrouillage) et déverrouillage des séances journalières ; gestion des élèves, des inscriptions et des affectations. |
| `director` | Directeur | Lecture seule **limitée à sa direction** ; corrections de présence. Aucune donnée financière. |
| `prefect` | Préfet | Demandes de sortie (dépenses), soumises au promoteur ; catégories de dépenses. |
| `cashier` | Caissier / Percepteur | Perception des frais (entrées) et **sortie d'argent** des dépenses validées par le promoteur, sur **sa caisse** ; consultation des élèves, classes, sections, années scolaires, frais et taux de change. |
| `accountant` | Comptable | Consultation des élèves et des finances ; écritures limitées aux entrées ; rapports financiers. |

### Permissions par défaut

« Lecture » désigne l'ensemble des permissions `*.view` correspondantes.

| Permission | Admin | Promoteur | Proviseur | Directeur | Préfet | Caissier | Comptable |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| `school.view`, `school_years.view`, `directions.view` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `school.edit` (infos et logo) | ✓ | ✓ | | | | | |
| `settings.manage` (paramètres généraux) | ✓ | ✓ | | | | | |
| `school_years.manage` | ✓ | ✓ | | | | | |
| `users.view` | ✓ | ✓ | ✓ | | | | |
| `users.manage`, `roles.manage` | ✓ | | | | | | |
| Lecture scolaire (classes, élèves, inscriptions, personnel, affectations) | ✓ | ✓ | ✓ | ✓ | | élèves, classes, inscriptions | élèves, classes, inscriptions |
| `students.manage`, `enrollments.manage`, `assignments.manage` | ✓ | | ✓ | | | | |
| `directions.manage`, `classes.manage` | ✓ | ✓ | | | | | |
| `attendance.view` | ✓ | ✓ | ✓ | ✓ | | | |
| `attendance.manage`, `attendance.lock` | ✓ | | ✓ | | | | |
| `attendance.correct` | ✓ | | ✓ | ✓ | | | |
| `fees.view`, `debts.view` | ✓ | ✓ | | | | ✓ | ✓ |
| `fees.manage`, `debts.discount` | ✓ | ✓ | | | | | |
| `finance.inflow` (entrées) | ✓ | | | | | ✓ | ✓ |
| `finance.outflow` (demandes de sortie) | ✓ | | | | ✓ | | |
| `finance.disburse` (sortie d'argent) | ✓ | | | | | ✓ | |
| `transactions.view` (toutes les opérations) | ✓ | ✓ | | | | | ✓ |
| `cashboxes.view` | ✓ | ✓ | | | ✓ | ✓ | ✓ |
| `exchange_rates.view` | ✓ | ✓ | | | ✓ | ✓ | ✓ |
| `exchange_rates.manage`, `cashboxes.manage` | ✓ | ✓ | | | | | |
| `expense_categories.view` | ✓ | ✓ | | | ✓ | ✓ | ✓ |
| `expense_categories.manage` | ✓ | ✓ | | | ✓ | | |
| `cash_closures.manage` | ✓ | | | | | ✓ | ✓ |
| `finance.reports` | ✓ | ✓ | | | ✓ | | ✓ |
| `approvals.decide` | ✓ | ✓ | | | | | |
| `payroll.view` / `payroll.manage` | ✓ | ✓ / ✓ | | | | | ✓ / — |
| `audit.view` | ✓ | ✓ | | | | | |
| `bulk.import` | ✓ | ✓ | | | | | |
| `sync.use` | ✓ | ✓ | ✓ | | | ✓ | |

La source exacte est `core/rbac.py` (`SYSTEM_ROLES`). Les valeurs en base
font foi : un administrateur peut les avoir modifiées, globalement ou pour un
établissement. Quel que soit le tableau, tout membre du personnel lit les
données de référence (établissement, sections, années, classes). Les
données financières restent liées aux rôles financiers.

### Convention des permissions

- `<domaine>.view` autorise la lecture (liste, détail, actions de consultation).
- `<domaine>.manage` autorise la création, la modification et la suppression.
- Certaines actions demandent une permission dédiée (`attendance.lock`,
  `debts.discount`, `approvals.decide`, `finance.inflow`, `finance.outflow`,
  `finance.disburse`).
- Un utilisateur ne peut attribuer un rôle que s'il possède lui-même toutes
  les permissions de ce rôle ; le rôle `cga_admin` n'est attribuable que par
  l'administrateur.

## 3. Rôles et permissions par établissement

L'ordre de résolution des permissions d'un compte dans un établissement est :

1. la définition du rôle propre à l'établissement, si elle existe ;
2. sinon la définition globale (`/api/roles/`) ;
3. sinon les valeurs par défaut du code.

| Route | Usage |
|---|---|
| `GET /api/schools/{id}/roles/` | Rôles applicables dans l'établissement. Chaque rôle indique `scope` : `global` (définition commune), `override` (rôle commun adapté pour l'établissement) ou `school` (rôle propre à l'établissement), ainsi que `default_permissions` (définition globale) et `users_count`. |
| `GET /api/schools/{id}/roles/{code}/` | Détail d'un rôle dans l'établissement. |
| `PATCH /api/schools/{id}/roles/{code}/` | Adapte `name`, `description`, `permissions` ou `is_active` pour cet établissement seulement. La première modification crée l'adaptation à partir de la définition globale. |
| `POST /api/schools/{id}/roles/` | Crée un type d'utilisateur propre à l'établissement (`code`, `name`, `permissions`). Un code déjà utilisé par un rôle commun est refusé : on l'adapte avec `PATCH`. |
| `POST /api/schools/{id}/roles/{code}/reset/` | Supprime l'adaptation et revient à la définition globale. |
| `DELETE /api/schools/{id}/roles/{code}/` | Même effet pour un rôle commun ; supprime un rôle propre à l'établissement s'il n'est attribué à personne. |

Le rôle d'un compte dans un établissement se choisit dans son affiliation :
`POST`/`PATCH /api/schools/{id}/memberships/` avec `role`. Un rôle propre à un
établissement n'est attribuable que dans cet établissement.

Règles d'accès :

- Lecture : `users.view` ou `roles.manage` dans l'établissement.
- Écriture : `roles.manage` dans l'établissement. Par défaut, seul
  l'administrateur l'a. Il peut déléguer la gestion des rôles d'un
  établissement en ajoutant `roles.manage` au rôle Promoteur **de cet
  établissement**.
- Hors administrateur, on ne peut ajouter à un rôle que des permissions que
  l'on possède soi-même (retirer est toujours possible), ni retirer
  `roles.manage` à son propre rôle.
- Le rôle `cga_admin` ne s'adapte pas par établissement.
- Les définitions globales (`/api/roles/`) restent réservées à
  l'administrateur.
- Chaque modification est inscrite au journal d'audit (`role_create`,
  `role_update`, `role_reset`, `role_delete`).

Exemple : autoriser les directeurs d'un seul établissement à consulter les
comptes.

```bash
curl -X PATCH "$API_BASE_URL/schools/3/roles/director/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"permissions": ["attendance.view", "attendance.correct", "students.view", "classes.view", "users.view"]}'
```

`permissions` remplace la liste entière : partir de la valeur renvoyée par
`GET /api/schools/3/roles/director/`.

## 4. Périmètre des données

### Données de référence

Tout membre du personnel d'un établissement (compte ayant une affiliation
active ou un rôle) peut **lire** les données de référence nécessaires aux
écrans, même si son rôle ne les mentionne pas :

`school.view`, `school_years.view`, `directions.view` (sections),
`classes.view`.

Aucune donnée financière n'en fait partie (taux de change, catégories de
dépenses, rubriques et barèmes de frais) : le Directeur ne voit rien des
finances (retour de test du 07/12/2026). La migration
`saas.0016_director_without_finance` retire aussi ces permissions des
définitions du rôle Directeur déjà enregistrées.

Ces permissions apparaissent dans `GET /api/me/` et ne peuvent pas être
retirées par la configuration d'un rôle. Elles n'autorisent aucune écriture.
Les élèves n'en bénéficient pas.

### Restrictions par affiliation

En plus des permissions, l'API restreint les données visibles :


| Contexte | Restriction |
|---|---|
| Tous | Établissement actif uniquement (`X-School-ID` ou `/me/active-school/`). |
| Adhésion liée à une direction (Directeur) | Classes, élèves, personnel, présences, frais et dettes de **cette direction** ; les enregistrements sans direction (rubriques communes) restent visibles. Une écriture hors de la direction est refusée (`403`). |
| Adhésion liée à une caisse (Caissier) | Opérations et clôtures de **cette caisse** uniquement. |
| Entrées / sorties | Sans `transactions.view`, un compte ne voit que les types qu'il peut saisir : entrées pour `finance.inflow`, sorties pour `finance.outflow`. Avec `finance.disburse`, le percepteur voit aussi les sorties de sa caisse validées, décaissées ou extournées (pas celles en attente ni rejetées). |
| Dossier élève | La partie financière de `GET /students/{id}/record/` n'apparaît qu'avec `debts.view`. |

## 5. Administration des comptes

Seul un compte disposant de `users.manage` (par défaut l'administrateur)
gère les comptes. Le promoteur et le proviseur ont la lecture seule.

| Opération | Route |
|---|---|
| Créer un compte et l'affecter | `POST /api/users/` avec `role`, `school`, `direction`, `cash_box` (facultatifs) |
| Modifier | `PATCH /api/users/{id}/` |
| Désactiver / réactiver | `POST /api/users/{id}/deactivate/`, `/activate/` |
| Réinitialiser le mot de passe | `POST /api/users/{id}/reset-password/` (corps vide = mot de passe par défaut) |
| Supprimer | `DELETE /api/users/{id}/` (administrateur de plateforme uniquement) |

**Mot de passe par défaut.** Si aucun mot de passe n'est fourni, le serveur
utilise `DEFAULT_USER_PASSWORD` (variable d'environnement) ou, à défaut, un
mot de passe aléatoire de 12 caractères. Il est renvoyé une seule fois dans
`initial_password`. Le compte porte alors `must_change_password=true` (présent
dans la réponse de connexion et dans `/me/`) : le frontend doit rediriger vers
`POST /api/auth/change-password/`, qui lève l'indicateur.

### Inscription libre et approbation

1. L'utilisateur s'inscrit : `POST /api/auth/register/`. Le compte reste
   inactif tant que `REGISTRATION_AUTO_ACTIVATE=False`.
2. L'administrateur consulte `GET /api/users/pending/`.
3. Il approuve : `POST /api/users/{id}/approve/` avec `role`, `school`,
   `direction`, `cash_box` et, si besoin, `reset_password: true` pour
   attribuer un mot de passe par défaut. L'utilisateur est notifié.

## 6. Circuit d'approbation du promoteur

Lorsqu'un compte sans `approvals.decide` effectue une opération sensible, et
que le paramètre d'établissement `sensitive_actions_require_approval` est actif
(valeur par défaut), l'opération n'est **pas exécutée** : l'API crée une
demande d'approbation et répond **`202 Accepted`** :

```json
{
  "detail": "Opération soumise à l'approbation du promoteur.",
  "approval_request": { "id": 12, "action": "DELETE", "status": "PENDING", "...": "..." }
}
```

Opérations concernées :

| Opération | Action |
|---|---|
| Modification ou suppression d'une rubrique de frais, d'un barème, d'une dette, d'un taux de change | `UPDATE` / `DELETE` |
| Suppression d'un élève ou d'un membre du personnel | `DELETE` |
| Remise sur une dette (`POST /debts/{id}/discount/`) | `DISCOUNT` |
| Extourne d'une transaction (`POST /transactions/{id}/reverse/`) | `REVERSE` |

Un motif peut être joint : `approval_reason` dans le corps d'une
modification, `?reason=` pour une suppression.

| Route | Usage |
|---|---|
| `GET /api/approval-requests/?status=PENDING` | Le promoteur voit les demandes de l'établissement ; les autres comptes voient les leurs. |
| `POST /api/approval-requests/{id}/approve/` | Exécute l'opération. Si elle échoue (donnée supprimée entre-temps, contrainte), la demande passe en `FAILED` avec l'erreur dans `result`. |
| `POST /api/approval-requests/{id}/reject/` | Rejette sans exécuter (`note` facultative). |
| `POST /api/approval-requests/{id}/cancel/` | Le demandeur annule sa demande en attente. |

Statuts : `PENDING`, `APPROVED`, `REJECTED`, `FAILED`, `CANCELLED`. Chaque
étape est inscrite au journal d'audit et notifiée.

Une seule demande d'extourne ou de suppression peut être en attente pour un
même enregistrement (contrainte en base) : une 2e demande renvoie `409` avec
la demande existante, sans nouvel e-mail. Le champ `pending_reversal` d'une
transaction indique l'extourne en attente.

### Sorties d'argent : demande, validation, décaissement

Une sortie (dépense, avance, salaire, dépôt bancaire) passe par trois acteurs :

| Étape | Qui | Route | Statut obtenu |
|---|---|---|---|
| 1. Demande | Préfet (`finance.outflow`) | `POST /api/transactions/` avec `type=EXPENSE`, la caisse et le motif | `PENDING_APPROVAL` (En attente d'approbation) |
| 2. Validation | Promoteur (`approvals.decide`) | `POST /api/transactions/{id}/approve/` | `APPROVED` (Approuvé — à décaisser) |
| 3. Sortie d'argent | Percepteur de la caisse (`finance.disburse`) | `POST /api/transactions/{id}/disburse/` | `POSTED` (Comptabilisé) |

- Le promoteur peut rejeter la demande (`POST /api/transactions/{id}/reject/`
  avec `reason`) tant que l'argent n'est pas sorti (`PENDING_APPROVAL` ou
  `APPROVED`).
- Seule l'étape 3 fait bouger le solde de la caisse et crée les affectations
  comptables.
- Le percepteur ne décaisse que sur sa caisse. Une sortie en espèces
  supérieure au solde de la caisse est refusée (`400`, « Solde insuffisant »).
- Au décaissement, le percepteur peut indiquer `reference` (numéro du bon de
  sortie) et `counterparty` (bénéficiaire). La réponse renseigne
  `disbursed_by` et `disbursed_at`.
- Le percepteur liste les sorties à décaisser avec
  `GET /api/transactions/?status=APPROVED`.
  `GET /api/transactions/summary/` renvoie `awaiting_disbursement` (nombre)
  et `awaiting_disbursement_amounts` (montants par devise).
- Une sortie enregistrée par un compte qui a `approvals.decide` est créée
  directement en `APPROVED` : il reste le décaissement.
- Chaque étape est notifiée : le promoteur à la demande, le préfet et le
  percepteur de la caisse à la validation, le préfet au décaissement.
- Le paiement d'une fiche de paie (`POST /api/payslips/{id}/pay/`) suit la
  même logique : la fiche est validée par le promoteur (`/approve/`), puis le
  percepteur la paie sur sa caisse (`finance.disburse`).

**Mode de validation** (paramètre `outflow_approval_mode`) :

- `always` (par défaut) : toute sortie est validée par le promoteur.
- `threshold` : seule une sortie au-delà du seuil est validée ; en dessous,
  elle est créée directement en `APPROVED` et attend le décaissement.
  - Seuil USD : `outflow_approval_threshold_usd` (500 USD par défaut).
  - Seuil CDF : `outflow_approval_threshold_cdf` ; s'il vaut 0, le seuil USD
    converti au dernier taux USD→CDF s'applique.

## 7. Paramètres réservés au promoteur

`/api/settings/` (`settings.manage`) : mode de validation des sorties et
seuils, exigence d'approbation, répartition des recettes et documents. `GET
/api/settings/current/` renvoie les paramètres de l'établissement actif.

La répartition des frais scolaires se règle avec
`revenue_split_personnel` (par exemple `60` ou `70`) ; la part
fonctionnement (`revenue_split_operations`) en est le complément. La
modification met à jour la règle d'affectation `SCHOOL_FEES` active.

Les informations et le logo de l'établissement relèvent de `school.edit` :
`PATCH /api/schools/{id}/`, `POST`/`DELETE /api/schools/{id}/logo/`.

## 8. Points à clarifier avec le client

Ces choix ont été faits par défaut et sont modifiables sans code depuis
`/api/roles/` (pour tous les établissements) ou `/api/schools/{id}/roles/`
(pour un seul). À confirmer lors de la séance de clarification :

1. **Proviseur** : doit-il gérer les élèves et les inscriptions
   (actuellement oui) ou seulement consulter ? Peut-il déverrouiller une
   séance validée (actuellement oui, avec audit) ?
2. **Directeur** : les corrections de présence doivent-elles être
   validées par le proviseur ?
3. **Préfet** : quelles catégories de sorties lui reviennent (frais de
   fonctionnement uniquement, ou aussi salaires et avances) ? Doit-il voir les
   entrées ?
4. **Caissier / Comptable** : le comptable doit-il pouvoir saisir des sorties
   ou seulement les consulter (actuellement : consultation) ?
5. **Validation des sorties** : toutes les sorties par le promoteur (mode
   actuel) ou seulement au-delà d'un seuil (500 USD) ? Un seuil CDF distinct
   est-il nécessaire ? Le percepteur peut-il décaisser au-delà du solde
   (actuellement refusé pour les espèces) ? Faut-il imprimer un bon de sortie ?
6. **Approbations** : liste des opérations sensibles à confirmer (ajouter la
   modification d'élèves ? la suppression de classes ?).
7. **Répartition des recettes** : 60/40 ou 70/30 ; s'applique-t-elle aux
   seuls frais scolaires ou à toutes les recettes ?
8. **Mot de passe par défaut** : valeur commune (`DEFAULT_USER_PASSWORD`) ou
   mot de passe aléatoire communiqué à l'utilisateur ?
9. **Promoteur** : doit-il pouvoir créer des comptes (actuellement réservé à
   l'administrateur) ? Doit-il gérer lui-même les rôles de son établissement
   (actuellement : sur délégation de l'administrateur) ?

Cours, notes et horaires : reportés à la prochaine version. Le passage de
classe se décide sur une liste de contrôle de fin d'année (à définir avec le
client), puis s'enregistre par une nouvelle inscription
(`POST /api/student-class-histories/`) dans la nouvelle année scolaire.

## 9. Déploiement

```bash
python manage.py migrate        # rôles système (saas.0012) et rôles par établissement (saas.0013)
python manage.py sync_roles     # ajoute les rôles système manquants
python manage.py sync_roles --reset   # rétablit leurs permissions par défaut
```

Les comptes existants ayant le rôle `director` comme propriétaire
d'établissement restent reconnus comme propriétaires. Le nouveau rôle
`director` est en lecture seule : vérifier l'attribution des rôles des
comptes existants après la mise à jour.
