# Données de démonstration — CGA Scholar

Jeu de données de test couvrant les modules SaaS, académique, présence,
frais, trésorerie, paie et biométrie.

> **Mot de passe commun à tous les comptes : `password@2026`**

## 1. Création / réinitialisation

```bash
# Crée (ou complète) le jeu de données — idempotent
python manage.py seed_demo

# Supprime les données de démonstration puis les recrée
python manage.py seed_demo --reset
```

L'école de démonstration s'appelle **École Démo CGA** (année **2026-2027**).

## 2. Comptes

| Utilisateur | Rôle | Type | Direction | Usage |
|---|---|---|---|---|
| `admin` | CGA_ADMIN | superuser | — | Administration Django / plateforme |
| `promoteur` | PROMOTER | ADMIN | toutes | Promoteur |
| `directeur` | DIRECTOR | ADMIN | toutes | Directeur |
| `proviseur` | SUPERVISOR | ADMIN | Secondaire | Ouvre/valide les présences |
| `caissier` | CASHIER | ADMIN | Primaire | Caisse Primaire |
| `caissier2` | CASHIER | ADMIN | Secondaire | Caisse Secondaire |
| `comptable` | ACCOUNTANT | ADMIN | toutes | Comptabilité |
| `enseignant1` | — | TEACHER | Primaire | Enseignant |
| `enseignant2` | — | TEACHER | toutes | Enseignant |
| `enseignant3` | — | TEACHER | Secondaire | Enseignant |
| `eleve1` | — | élève | Primaire | Élève 1re Primaire |
| `eleve2` | — | élève | Primaire | Élève 1re Primaire |
| `eleve3` | — | élève | Secondaire | Élève 6e Secondaire |
| `eleve4` | — | élève | Secondaire | Élève 6e Secondaire |
| `eleve5` | — | élève | Secondaire | Élève 3e Commerciale |

Les e-mails suivent le modèle `<utilisateur>@cgascholar.local` (sauf `admin@cgascholar.local`).

## 3. Contenu créé

| Donnée | Volume | Détails |
|---|---|---|
| Écoles | 1 | École Démo CGA |
| Année scolaire | 1 | 2026-2027, active |
| Directions | 2 | Primaire, Secondaire |
| Classes | 3 | 1re Primaire, 6e Secondaire, 3e Commerciale |
| Personnel | 9 | 6 administratifs + 3 enseignants |
| Élèves | 5 | Répartis dans les 3 classes |
| Affectations | 5 | Enseignants ↔ classes/matières |
| Rubriques de frais | 3 | Scolarité, inscription, fonctionnement |
| Barèmes | 9 | 3 rubriques × 3 classes (USD) |
| Échéances | 27 | 3 échéances par barème |
| Dettes élèves | 15 | Générées depuis les barèmes |
| Caisses | 2 | Primaire (`P`), Secondaire (`S`) |
| Transactions | 4 | 2 paiements élèves, 1 recette, 1 dépense |
| Taux de change | 1 | USD → CDF = 2800 |
| Clôtures de caisse | 2 | Une par caisse |
| Contrats de salaire | 3 | 400 / 450 USD |
| Fiches de paie | 3 | Période 2026-10, brouillon |
| Sessions de présence | 20 | 10 jours ouvrés × 2 directions |
| Lignes de présence | ~40 | Présent / absent / en retard |
| Empreintes (démo) | 3 | Hash factice, mode `BIOMETRIC_DEMO_MODE=True` requis |

## 4. Exemples d'API

### Connexion

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "directeur", "password": "password@2026"}'
```

La connexion accepte aussi l'e-mail :

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "directeur@cgascholar.local", "password": "password@2026"}'
```

### Inscription

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "nouveau", "email": "nouveau@example.com",
       "password": "password@2026", "password_confirm": "password@2026"}'
```

Le compte est inactif par défaut. Pour l'activer automatiquement :
`REGISTRATION_AUTO_ACTIVATE=True` dans l'environnement.

### Mot de passe oublié / réinitialisation

```bash
curl -X POST http://localhost:8000/api/auth/forgot-password/ \
  -H "Content-Type: application/json" -d '{"email": "directeur@cgascholar.local"}'

curl -X POST http://localhost:8000/api/auth/reset-password/ \
  -H "Content-Type: application/json" \
  -d '{"uid": "<uid>", "token": "<token>",
       "new_password": "password@2026", "new_password_confirm": "password@2026"}'
```

En `DEBUG`, la réponse de `forgot-password` contient `uid` et `token`
(l'e-mail part sur la console). En production, configurez `EMAIL_BACKEND`,
`DEFAULT_FROM_EMAIL` et `FRONTEND_URL`.

### Présence

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "directeur", "password": "password@2026"}' | jq -r .access)

curl http://localhost:8000/api/attendance/reports/?group_by=week \
  -H "Authorization: Bearer $TOKEN"
```

### Biométrie (empreinte)

Les gabarits de démonstration sont des hash factices. Le fallback par hash
n'est actif qu'avec `BIOMETRIC_DEMO_MODE=True` :

```bash
BIOMETRIC_DEMO_MODE=True python manage.py runserver
```

Sans ce mode, enrôlez une vraie image avec `enroll/`. Le moteur intégré
(SIFT) fonctionne sans dépendance externe ; NBIS/FingerNet sont détectés
automatiquement s'ils sont installés.

```bash
# Gabarits d'un enseignant (template_data n'est jamais renvoyé)
curl "http://localhost:8000/api/attendance/fingerprints/?staff=<id>" \
  -H "Authorization: Bearer $TOKEN"

# Enrôlement (admin école) avec une image
curl -X POST http://localhost:8000/api/attendance/fingerprints/enroll/ \
  -H "Authorization: Bearer $TOKEN" \
  -F "staff=<id>" -F "image=@empreinte.png"

# Pointage par image
curl -X POST http://localhost:8000/api/attendance/fingerprints/clock-in/ \
  -H "Authorization: Bearer $TOKEN" \
  -F "image=@empreinte.png"

# Pointage par hash (mode démo)
curl -X POST http://localhost:8000/api/attendance/fingerprints/clock-in/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"probe": "{\"hash\": \"<image_hash du gabarit>\"}"}'

# État des moteurs (admin)
curl http://localhost:8000/api/attendance/fingerprints/diagnostics/ \
  -H "Authorization: Bearer $TOKEN"
```

Voir `docs/BIOMETRICS.md` pour le déploiement, le chiffrement et les seuils.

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
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password@2026"}' | jq -r .access)

curl "http://localhost:8000/api/dashboard/super-admin/" \
  -H "Authorization: Bearer $TOKEN"

curl "http://localhost:8000/api/dashboard/super-admin/schools/?school=1" \
  -H "Authorization: Bearer $TOKEN"
```

Un directeur ou un autre rôle reçoit `403`.

## 5. Vérification

```bash
python manage.py test saas.tests_seed
python manage.py test
```

Les tests vérifient l'idempotence du seed, le volume des données et que
**tous les comptes** ont bien le mot de passe `password@2026`.
