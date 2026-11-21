# Seeddata Détaillés - CGA Scholar

## Configuration

**Base URL locale :** `http://localhost:8000/api`  
**Base URL production :** `https://api.codegrowthalive.com/api`  
**Mot de passe demo :** `password@2026`

---

## 1. Génération du Seeddata

```bash
# Générer les données de démonstration
python manage.py seed_demo

# Réinitialiser complètement (supprime puis recréer)
python manage.py seed_demo --reset
```

---

## 2. Comptes Utilisateurs

Après `seed_demo`, les 15 comptes suivants existent avec le mot de passe `password@2026` :

### Administrateurs

| Username | Email | Rôle | Type | Direction | Fonction |
|----------|-------|------|------|-----------|----------|
| `admin` | admin@cgascholar.local | CGA_ADMIN | Superuser | — | Admin plateforme |
| `promoteur` | promoteur@cgascholar.local | PROMOTER | ADMIN | Toutes | Promoteur école |
| `directeur` | directeur@cgascholar.local | DIRECTOR | ADMIN | Toutes | Directeur |
| `proviseur` | proviseur@cgascholar.local | SUPERVISOR | ADMIN | SECONDARY | Proviseur |
| `caissier` | caissier@cgascholar.local | CASHIER | ADMIN | PRIMARY | Caisse Primaire |
| `caissier2` | caissier2@cgascholar.local | CASHIER | ADMIN | SECONDARY | Caisse Secondaire |
| `comptable` | comptable@cgascholar.local | ACCOUNTANT | ADMIN | Toutes | Comptabilité |

### Enseignants

| Username | Email | Rôle | Type | Direction |
|----------|-------|------|------|-----------|
| `enseignant1` | enseignant1@cgascholar.local | — | TEACHER | PRIMARY |
| `enseignant2` | enseignant2@cgascholar.local | — | TEACHER | Toutes |
| `enseignant3` | enseignant3@cgascholar.local | — | TEACHER | SECONDARY |

### Élèves

| Username | Email | Matricule | Classe | Direction |
|----------|-------|-----------|--------|-----------|
| `eleve1` | eleve1@cgascholar.local | ELV-2026-00001 | 1re Primaire | PRIMARY |
| `eleve2` | eleve2@cgascholar.local | ELV-2026-00002 | 1re Primaire | PRIMARY |
| `eleve3` | eleve3@cgascholar.local | ELV-2026-00003 | 6e Secondaire | SECONDARY |
| `eleve4` | eleve4@cgascholar.local | ELV-2026-00004 | 6e Secondaire | SECONDARY |
| `eleve5` | eleve5@cgascholar.local | ELV-2026-00005 | 3e Commerciale | SECONDARY |

---

## 3. Exemples de Requêtes API

### 3.1 Authentification

#### Connexion avec username

```bash
curl -X POST "http://localhost:8000/api/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "directeur",
    "password": "password@2026"
  }'
```

**Réponse (200) :**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 2,
    "username": "directeur",
    "email": "directeur@cgascholar.local",
    "first_name": "Alice",
    "last_name": "Kabila",
    "role": "DIRECTOR",
    "phone": null,
    "is_active": true,
    "is_staff": false,
    "is_superuser": false
  }
}
```

#### Connexion avec email

```bash
curl -X POST "http://localhost:8000/api/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "directeur@cgascholar.local",
    "password": "password@2026"
  }'
```

### 3.2 Récupérer le Profil Utilisateur

```bash
TOKEN="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."

curl -X GET "http://localhost:8000/api/me/" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "id": 2,
  "username": "directeur",
  "email": "directeur@cgascholar.local",
  "first_name": "Alice",
  "last_name": "Kabila",
  "role": "DIRECTOR",
  "phone": null,
  "sexe": null,
  "address": null,
  "is_active": true,
  "schools": [
    {
      "id": 1,
      "school": {
        "id": 1,
        "name": "École Démo CGA",
        "is_active": true
      },
      "direction": null,
      "cash_box": null,
      "is_primary": true
    }
  ]
}
```

### 3.3 Lister les Directions

```bash
curl -X GET "http://localhost:8000/api/directions/?school=1" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "code": "PRIMARY",
      "name": "Primaire",
      "school": 1,
      "is_active": true,
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    },
    {
      "id": 2,
      "code": "SECONDARY",
      "name": "Secondaire",
      "school": 1,
      "is_active": true,
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    }
  ]
}
```

### 3.4 Lister les Élèves

```bash
curl -X GET "http://localhost:8000/api/students/?school=1&page=1&page_size=10" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "matricule": "ELV-2026-00001",
      "first_name": "Emma",
      "last_name": "Nsimba",
      "sexe": "female",
      "date_of_birth": "2015-03-15",
      "phone": null,
      "email": "eleve1@cgascholar.local",
      "address": null,
      "parent_name": null,
      "parent_phone": null,
      "school": 1,
      "is_active": true,
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    },
    {
      "id": 2,
      "matricule": "ELV-2026-00002",
      "first_name": "David",
      "last_name": "Lukusa",
      "sexe": "male",
      "date_of_birth": "2015-05-22",
      "phone": null,
      "email": "eleve2@cgascholar.local",
      "address": null,
      "parent_name": null,
      "parent_phone": null,
      "school": 1,
      "is_active": true,
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    }
  ]
}
```

### 3.5 Lister les Classes

```bash
curl -X GET "http://localhost:8000/api/classes/?school=1" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "1re Primaire",
      "level": "1",
      "specialty": null,
      "direction": 1,
      "school": 1,
      "is_active": true,
      "student_count": 2,
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    },
    {
      "id": 2,
      "name": "6e Secondaire",
      "level": "6",
      "specialty": null,
      "direction": 2,
      "school": 1,
      "is_active": true,
      "student_count": 2,
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    },
    {
      "id": 3,
      "name": "3e Commerciale",
      "level": "3",
      "specialty": "Commerciale et gestion",
      "direction": 2,
      "school": 1,
      "is_active": true,
      "student_count": 1,
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    }
  ]
}
```

### 3.6 Lister les Dettes

```bash
curl -X GET "http://localhost:8000/api/debts/?school=1&outstanding=true" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "count": 15,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "student": 1,
      "student_name": "Emma Nsimba",
      "fee_item": 1,
      "fee_item_name": "Frais de scolarité",
      "amount": "300.00",
      "currency": "USD",
      "paid_amount": "0.00",
      "outstanding_amount": "300.00",
      "school_year": 1,
      "status": "UNPAID",
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    }
  ]
}
```

### 3.7 Lister les Transactions

```bash
curl -X GET "http://localhost:8000/api/transactions/?cash_box=1" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "cash_box": 1,
      "transaction_type": "INCOME",
      "reference": "PAY-ELEVE-00001",
      "description": "Paiement Frais de scolarité",
      "amount": "300.00",
      "currency": "USD",
      "status": "POSTED",
      "is_reversal": false,
      "reversal_of": null,
      "created_at": "2026-11-21T10:30:00Z",
      "posted_at": "2026-11-21T10:30:00Z",
      "posted_by": {
        "id": 4,
        "username": "caissier",
        "first_name": "Rose",
        "last_name": "Mbala"
      }
    }
  ]
}
```

### 3.8 Lister les Fiches de Paie

```bash
curl -X GET "http://localhost:8000/api/payslips/?school=1&period=2026-10" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "staff": 7,
      "staff_name": "Jean Kanku",
      "period": "2026-10",
      "school_year": 1,
      "status": "DRAFT",
      "gross_salary": "400.00",
      "deductions": "0.00",
      "net_salary": "400.00",
      "currency": "USD",
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    }
  ]
}
```

### 3.9 Lister les Sessions de Présence

```bash
curl -X GET "http://localhost:8000/api/attendance/sessions/?school_year=1" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "count": 20,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "school_class": 1,
      "school_class_name": "1re Primaire",
      "direction": 1,
      "direction_name": "Primaire",
      "school_year": 1,
      "date": "2026-09-28",
      "created_by": {
        "id": 7,
        "username": "enseignant1",
        "first_name": "Jean",
        "last_name": "Kanku"
      },
      "created_at": "2026-11-21T10:00:00Z",
      "updated_at": "2026-11-21T10:00:00Z"
    }
  ]
}
```

### 3.10 Rapport de Présence

```bash
curl -X GET "http://localhost:8000/api/attendance/reports/?group_by=week&school_year=1" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "summary": {
    "total_sessions": 20,
    "total_attendances": 40,
    "present_count": 24,
    "absent_count": 10,
    "late_count": 6
  },
  "by_week": [
    {
      "week": "2026-W40",
      "sessions": 2,
      "attendances": 4,
      "present": 2,
      "absent": 1,
      "late": 1,
      "attendance_rate": "50.0%"
    }
  ]
}
```

### 3.11 Dashboard Super Admin

```bash
# Doit être exécuté avec le compte 'admin'
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password@2026"}' | jq -r .access)

curl -X GET "http://localhost:8000/api/dashboard/super-admin/" \
  -H "Authorization: Bearer $TOKEN"
```

**Réponse (200) :**
```json
{
  "schools": {
    "total": 1,
    "active": 1,
    "inactive": 0
  },
  "users": {
    "total": 15,
    "active": 15,
    "locked": 0
  },
  "academic": {
    "directions": 2,
    "classes": 3,
    "students": 5,
    "staff": 9
  },
  "subscriptions": {
    "total": 1,
    "active": 1,
    "expired": 0
  },
  "attendance": {
    "sessions": 20,
    "attendances": 40,
    "present": 24,
    "absent": 10
  },
  "fees": {
    "debts": 15,
    "paid": "0.00",
    "outstanding": "5250.00",
    "currency": "USD"
  },
  "treasury": {
    "income": "600.00",
    "expenses": "0.00",
    "balance": "600.00",
    "currency": "USD"
  },
  "payroll": {
    "payslips": 3,
    "total_amount": "1250.00",
    "currency": "USD"
  }
}
```

---

## 4. Données Structurées du Seeddata

### École
- **Nom :** École Démo CGA
- **Année scolaire :** 2026-2027 (active)
- **Devise actives :** USD, CDF

### Directions
1. **PRIMARY** - Primaire
2. **SECONDARY** - Secondaire

### Classes
1. 1re Primaire (Direction Primaire, 2 élèves)
2. 6e Secondaire (Direction Secondaire, 2 élèves)
3. 3e Commerciale (Direction Secondaire, 1 élève, spécialité Commerciale et gestion)

### Rubriques de Frais
1. Frais de scolarité (300.00 USD)
2. Frais d'inscription (50.00 USD)
3. Frais de fonctionnement (25.00 USD)

### Barèmes
- 3 rubriques × 3 classes = 9 barèmes
- Chaque rubrique a 3 échéances
- Total : 27 échéances
- Total dettes : 15 (3 rubriques × 5 élèves)

### Caisses
1. **Caisse Primaire** (code: P) - Liée à direction Primaire
2. **Caisse Secondaire** (code: S) - Liée à direction Secondaire

### Transactions
- 2 paiements élèves (300 USD chacun = 600 USD total)
- 1 recette (100 USD)
- 1 dépense (0 USD)

### Affectations Financières
- Règle : Frais scolaires = 60% personnel, 40% fonctionnement
- 2 lignes d'affectation (1 par catégorie)
- 4 affectations (2 par paiement élève)

### Taux de Change
- USD → CDF = 2800

### Contrats de Paie
- enseignant1 : 400 USD
- enseignant2 : 450 USD
- enseignant3 : 400 USD

### Fiches de Paie
- Période : 2026-10
- État : DRAFT (brouillon)
- 3 fiches (une par enseignant)

### Sessions de Présence
- 10 jours ouvrés
- 2 directions
- Total : 20 sessions
- ~40 lignes de présence

---

## 5. Vérification du Seeddata

```bash
# Lancer les tests du seed
python manage.py test saas.tests_seed

# Lancer tous les tests
python manage.py test

# Tests spécifiques
python manage.py test saas.tests_seed.TestSeedDemoCommand.test_seed_idempotent
```

Les tests vérifient :
- ✅ Idempotence du seed
- ✅ Volume des données
- ✅ Tous les 15 comptes avec `password@2026`
- ✅ Relations et memberships
- ✅ Répartition 60/40 des frais
- ✅ Login avec username et email
- ✅ Recherche caissier
- ✅ Reset et protection contre collisions

---

## 6. Isolation et Périmètre

### Pour les administrateurs de plateforme (CGA_ADMIN)
- Accès à `/api/dashboard/super-admin/` et sous-routes
- Accès à `/api/platform/*` pour gestion d'écoles
- Accès à `/api/platform/users/` (max 100)

### Pour les autres rôles
- Filtrage automatique par établissement
- Accès limité via `UserSchoolMembership`
- Caissiers : limités à leur caisse

