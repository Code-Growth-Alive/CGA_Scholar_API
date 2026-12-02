# Données de démonstration — CGA Scholar

Jeu de données local couvrant les modules SaaS, académique, présence, frais,
trésorerie et paie.

> **Sécurité :** le mot de passe commun `123456789` est public et réservé
> aux environnements de développement ou de test isolés. Ne déployez jamais
> ces comptes sur un serveur accessible, ne réutilisez pas ce mot de passe et
> ne lancez pas `seed_demo` sur l'API de production.

L'API de production est `https://api.codegrowthalive.com/api`. Swagger, le
schéma et ReDoc sont disponibles sur
[`/api/docs/`](https://api.codegrowthalive.com/api/docs/),
[`/api/schema/`](https://api.codegrowthalive.com/api/schema/) et
[`/api/redoc/`](https://api.codegrowthalive.com/api/redoc/). Ces URLs servent
aux intégrations avec de vrais comptes autorisés ; les utilisateurs et données
ci-dessous existent uniquement dans la base locale ou la base de test. Le
[catalogue complet des opérations](API_ENDPOINTS.md) détaille les 255 méthodes
et chemins exposés par le schéma.

## 1. Création / réinitialisation

```bash
# Depuis le dossier contenant manage.py, contre une base locale ou de test
# isolée. Ne jamais viser api.codegrowthalive.com.
python manage.py seed_demo

# Réinitialise l'école de démonstration, puis la recrée
python manage.py seed_demo --reset
```

Depuis le dossier `saas/management/commands`, `python seed_demo.py` lance
également la commande Django et accepte les mêmes options.
Une nouvelle exécution met à jour le mot de passe des comptes de démonstration.
Le seed est idempotent. `--reset` ne supprime pas un compte homonyme qui
appartient à un autre établissement ; si un nom réservé est déjà utilisé hors
du périmètre de démonstration, la commande s'arrête sans modifier ce compte.
Le compte `admin` de démonstration est conservé pendant la réinitialisation.

L'école de démonstration s'appelle **École Démo CGA** (année **2026-2027**).
Les e-mails `@cgascholar.local` sont fictifs et ne reçoivent pas de courriels.

## 2. Comptes

| Utilisateur | Rôle | Type | Direction | Usage |
|---|---|---|---|---|
| `admin` | CGA_ADMIN | superuser | — | Administrateur de la plateforme (via l'API) |
| `promoteur` | PROMOTER | ADMIN | toutes | Promoteur, propriétaire de l'école ; approuve les opérations sensibles |
| `directeur` | DIRECTOR | ADMIN | Primaire | Lecture seule sur sa direction, corrections de présence |
| `proviseur` | SUPERVISOR | ADMIN | toutes | Présences du personnel, verrouillage des séances, gestion pédagogique |
| `prefet` | PREFECT | ADMIN | toutes | Demandes de sortie (dépenses) |
| `caissier` | CASHIER | ADMIN | Primaire | Entrées et sorties d'argent validées sur la caisse Primaire |
| `caissier2` | CASHIER | ADMIN | Secondaire | Entrées et sorties d'argent validées sur la caisse Secondaire |
| `comptable` | ACCOUNTANT | ADMIN | toutes | Comptabilité, entrées et rapports |
| `enseignant1` | — | TEACHER | Primaire | Enseignant |
| `enseignant2` | — | TEACHER | toutes | Enseignant |
| `enseignant3` | — | TEACHER | Secondaire | Enseignant |
| `eleve1` | — | élève | Primaire | Élève 1re Primaire |
| `eleve2` | — | élève | Primaire | Élève 1re Primaire |
| `eleve3` | — | élève | Secondaire | Élève 6e Secondaire |
| `eleve4` | — | élève | Secondaire | Élève 6e Secondaire |
| `eleve5` | — | élève | Secondaire | Élève 3e Commerciale |

Les e-mails suivent le modèle `<utilisateur>@cgascholar.local` (sauf `admin@cgascholar.local`).

Scénarios à vérifier par profil (détail dans [Rôles et permissions](ROLES_AND_PERMISSIONS.md)) :

- `caissier` encaisse un paiement d'élève sur la caisse Primaire ; créer
  une dépense lui est refusé (`403`).
- `prefet` saisit une dépense sur la caisse Primaire : elle reste en
  `PENDING_APPROVAL` ; `promoteur` la valide (`APPROVED`) ; `caissier` la
  décaisse avec `POST /api/transactions/{id}/disburse/` (`POSTED`), et le
  solde de la caisse diminue.
- `proviseur` supprime un élève, ou `comptable` extourne une transaction :
  la réponse est `202` et `promoteur` retrouve la demande dans
  `GET /api/approval-requests/`.
- `directeur` ne voit que la direction Primaire et ne peut rien modifier,
  hormis les corrections de présence.
- `proviseur` valide (verrouille) une séance de présence journalière.
- `promoteur` modifie les informations et le logo de l'école et les
  paramètres généraux.

## 3. Contenu créé

| Donnée | Volume | Détails |
|---|---|---|
| Écoles | 1 | École Démo CGA |
| Année scolaire | 1 | 2026-2027, active |
| Directions | 2 | Primaire, Secondaire |
| Classes | 3 | 1re Primaire, 6e Secondaire, 3e Commerciale |
| Personnel | 10 | 7 administratifs + 3 enseignants |
| Memberships | 10 | Un par membre du personnel ; les caissiers sont liés à leur caisse et direction, le directeur à la direction Primaire |
| Élèves | 5 | Répartis dans les 3 classes |
| Affectations | 5 | Enseignants ↔ classes/matières |
| Rubriques de frais | 4 | Scolarité, inscription, fonctionnement, location de salle (limitée à la 3e Commerciale, direction Secondaire) |
| Barèmes | 10 | 3 rubriques × 3 classes + 1 barème location de salle (USD) |
| Échéances | 27 | 3 échéances par barème |
| Dettes élèves | 16 | Générées depuis les barèmes |
| Rôles système | 7 | Synchronisés depuis `core/rbac.py` |
| Forfaits | 2 | ESSENTIEL (300 USD) et PRO (600 USD) |
| Caisses | 2 | Primaire (`P`), Secondaire (`S`) |
| Transactions | 4 | 2 paiements élèves, 1 recette, 1 dépense |
| Règles d'affectation | 1 | Frais scolaires : 60 % personnel, 40 % fonctionnement |
| Lignes d'affectation | 2 | Une par catégorie comptable |
| Allocations | 4 | Deux par paiement élève ; pas d'affectation automatique des autres recettes |
| Taux de change | 1 | USD → CDF = 2800 |
| Clôtures de caisse | 2 | Une par caisse |
| Contrats de salaire | 3 | 400 / 450 USD |
| Fiches de paie | 3 | Période 2026-10, brouillon |
| Sessions de présence | 20 | 10 jours ouvrés × 2 directions |
| Lignes de présence | ~40 | Présent / absent / en retard |

## 4. Exemples d'API

Ces requêtes utilisent exclusivement le serveur local qui contient les données
seedées. Définir la base URL après le lancement de Django :

```bash
export API_BASE_URL="http://localhost:8000/api"
```

Ne remplacez pas cette valeur par l'hôte de production pour employer les
comptes de démonstration. Sur `https://api.codegrowthalive.com/api`, utilisez
uniquement des identifiants réels autorisés et des identifiants de ressources
renvoyés par cet environnement.

### Connexion

```bash
curl -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username": "directeur", "password": "123456789"}'
```

La connexion accepte aussi l'e-mail :

```bash
curl -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"email": "directeur@cgascholar.local", "password": "123456789"}'
```

### Inscription

```bash
curl -X POST "$API_BASE_URL/auth/register/" \
  -H "Content-Type: application/json" \
  -d '{"username": "nouveau", "email": "nouveau@example.com",
       "password": "password@2026", "password_confirm": "password@2026"}'
```

Le compte est inactif par défaut. Pour l'activer automatiquement :
`REGISTRATION_AUTO_ACTIVATE=True` dans l'environnement.

### Mot de passe oublié / réinitialisation

```bash
curl -X POST "$API_BASE_URL/auth/forgot-password/" \
  -H "Content-Type: application/json" -d '{"email": "directeur@cgascholar.local"}'

curl -X POST "$API_BASE_URL/auth/reset-password/" \
  -H "Content-Type: application/json" \
  -d '{"uid": "<uid>", "token": "<token>",
       "new_password": "password@2026", "new_password_confirm": "password@2026"}'
```

En `DEBUG`, la réponse de `forgot-password` contient `uid` et `token`
(l'e-mail part sur la console). En production, configurez `EMAIL_BACKEND`,
`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`,
`EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `DEFAULT_FROM_EMAIL` et `FRONTEND_URL`.

### Présence

```bash
TOKEN=$(curl -s -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username": "directeur", "password": "123456789"}' | jq -r .access)

curl "$API_BASE_URL/attendance/reports/?group_by=week" \
  -H "Authorization: Bearer $TOKEN"
```

### Tableau de bord super administrateur

Réservé au compte `admin` (rôle `CGA_ADMIN` ou superuser). Toutes les routes
acceptent `?school=<id>` pour restreindre à une école et `?days=<n>` (1–365)
pour la période.

| Méthode | Chemin | Contenu |
|---|---|---|
| GET | `/api/dashboard/super-admin/` | Synthèse plateforme (écoles, comptes, académique, abonnements, présence, frais, trésorerie, paie) |
| GET | `/api/dashboard/super-admin/overview/` | Alias de la synthèse |
| GET | `/api/dashboard/super-admin/schools/` | Détail par école (personnel, élèves, classes, caisses, abonnement, année active) |
| GET | `/api/dashboard/super-admin/users/` | Total, actifs, verrouillés, nouveaux, répartition par rôle |
| GET | `/api/dashboard/super-admin/subscriptions/` | Abonnements par école et par forfait |
| GET | `/api/dashboard/super-admin/activity/` | Dernières entrées du journal d'audit (`?limit=` 1–200) |

```bash
TOKEN=$(curl -s -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "123456789"}' | jq -r .access)

curl "$API_BASE_URL/dashboard/super-admin/" \
  -H "Authorization: Bearer $TOKEN"

curl "$API_BASE_URL/dashboard/super-admin/schools/?school=1" \
  -H "Authorization: Bearer $TOKEN"
```

Un directeur ou un autre rôle reçoit `403`.

## 5. Vérification

```bash
python manage.py test saas.tests_seed
python manage.py test
```

Les tests vérifient l'idempotence du seed, le volume des données et que
**tous les 15 comptes** ont le mot de passe `123456789`. Ils vérifient
également les relations/memberships, la répartition 60/40, le login et la
recherche caissier, le reset et la protection contre les collisions de noms.

## 6. Isolation, années scolaires et trésorerie

Les ressources sont filtrées côté serveur par établissement. Les comptes
`cga_admin` et superutilisateurs ont les privilèges de plateforme. Les autres
comptes utilisent leur
`UserSchoolMembership`, qui peut préciser une direction et une caisse.

```bash
curl "$API_BASE_URL/me/" \
  -H "Authorization: Bearer $TOKEN"
```

La réponse contient `schools` avec `school`, `direction`, `cash_box` et
`is_primary`. Un caissier ne peut consulter ou modifier que les opérations de
sa caisse. Un rôle non autorisé reçoit `403` avant la validation du formulaire.

Une seule année est active par établissement. Une année dont la date de fin
est passée est verrouillée pour les inscriptions, présences, barèmes et dettes.

```bash
# Activer une nouvelle année et désactiver l'ancienne
curl -X POST "$API_BASE_URL/school-years/2/activate/" \
  -H "Authorization: Bearer $TOKEN"

# Copier les barèmes avec une augmentation optionnelle
curl -X POST "$API_BASE_URL/school-years/2/copy-fee-scales/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"from_year": 1, "augmentation_pct": 5}'

# Afficher les impayés, toutes années confondues
curl "$API_BASE_URL/debts/?student=1&outstanding=true" \
  -H "Authorization: Bearer $TOKEN"
```

Les paiements restent rattachés à leur dette et à leur année d'origine. Le
filtre `outstanding=true` compare les paiements comptabilisés dans la même
devise, rubrique et période scolaire.

L'administrateur CGA peut initialiser une école en une transaction :

```bash
curl -X POST "$API_BASE_URL/schools/2/setup/" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"sections": [{"code": "PRIMARY", "name": "Primaire"},
                    {"code": "SECONDARY", "name": "Secondaire"}],
       "school_year_name": "2027-2028",
       "start_date": "2027-09-01", "end_date": "2028-06-30",
       "owner": 4}'
```

La route crée les directions, une caisse, une rubrique de frais, une
catégorie de dépense, les réglages et la première année. Une erreur annule
toute l'initialisation.

```bash
# Journal limité à une année scolaire
curl "$API_BASE_URL/cash-boxes/1/journal/?school_year=1" \
  -H "Authorization: Bearer $TOKEN"

# Rejeter une sortie en attente
curl -X POST "$API_BASE_URL/transactions/12/reject/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"reason": "Pièce justificative manquante"}'
```

Les créations, modifications, approbations, rejets et contre-passations
alimentent `/api/audit/`. Le journal est immuable et restreint à
l'établissement de l'utilisateur.

## 7. Exemples CSV pour simulation

Trois fichiers importables via `POST /api/bulk/imports/` sont fournis :

| Fichier | `kind` | Contenu |
|---|---|---|
| `docs/examples/csv/students.csv` | `students` | 3 élèves `sim_student_*` (e-mails `@example.test`). |
| `docs/examples/csv/staff.csv` | `staff` | 3 agents `sim_*` (enseignant, administratif, soutien). |
| `docs/examples/csv/debts.csv` | `debts` | 3 dettes sur les matricules du seed et l'année `2027-2028`. |

Le format détaillé, les colonnes acceptées et la procédure d'aperçu/correction/commit
sont décrits dans [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md), section
**Import CSV**. Les contrats et parcours destinés au client sont décrits dans
[`FRONTEND_INTEGRATION.md`](FRONTEND_INTEGRATION.md).
