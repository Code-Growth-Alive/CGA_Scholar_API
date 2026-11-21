# Guide des Endpoints API Détaillé - CGA Scholar

## Table des matières

1. [Authentification](#authentification)
2. [Académique](#académique)
3. [Présence](#présence)
4. [Frais](#frais)
5. [Trésorerie](#trésorerie)
6. [Paie](#paie)
7. [SaaS & Admin](#saas--admin)

---

## Authentification

### POST /api/auth/login/

**Description :** Connexion utilisateur  
**Accès :** Public (rate-limited)  
**Content-Type :** `application/json`

**Paramètres du corps :**
```json
{
  "username": "string (alternatif: email)",
  "email": "string (optionnel si username fourni)",
  "password": "string"
}
```

**Réponse (200) :**
```json
{
  "access": "string (JWT token)",
  "refresh": "string (refresh token)",
  "user": {
    "id": "integer",
    "username": "string",
    "email": "string",
    "first_name": "string",
    "last_name": "string",
    "role": "string (PROMOTER|DIRECTOR|SUPERVISOR|CASHIER|ACCOUNTANT|CGA_ADMIN|null)",
    "phone": "string|null",
    "is_active": "boolean",
    "is_staff": "boolean",
    "is_superuser": "boolean"
  }
}
```

**Erreurs :**
- `400` : Identifiants invalides ou manquants
- `429` : Rate limit dépassé
- `401` : Authentification échouée

---

### POST /api/auth/register/

**Description :** Inscription nouvel utilisateur  
**Accès :** Public  
**Content-Type :** `application/json`

**Paramètres du corps :**
```json
{
  "username": "string (unique, 3-150 chars)",
  "email": "string (unique)",
  "password": "string (min 8 chars, complexe)",
  "password_confirm": "string (doit correspondre à password)"
}
```

**Réponse (201) :**
```json
{
  "id": "integer",
  "username": "string",
  "email": "string",
  "is_active": "boolean (par défaut false)",
  "created_at": "datetime"
}
```

**Erreurs :**
- `400` : Données invalides ou utilisateur existe
- `400` : Mots de passe ne correspondent pas

---

### GET /api/me/

**Description :** Profil de l'utilisateur authentifié  
**Accès :** Authentifié  
**Headers :** `Authorization: Bearer <token>`

**Réponse (200) :**
```json
{
  "id": "integer",
  "username": "string",
  "email": "string",
  "first_name": "string",
  "last_name": "string",
  "role": "string|null",
  "phone": "string|null",
  "sexe": "string|null (male|female|other)",
  "address": "string|null",
  "is_active": "boolean",
  "schools": [
    {
      "id": "integer (membership ID)",
      "school": {
        "id": "integer",
        "name": "string",
        "is_active": "boolean"
      },
      "direction": {
        "id": "integer",
        "code": "string",
        "name": "string"
      } | null,
      "cash_box": {
        "id": "integer",
        "code": "string",
        "name": "string"
      } | null,
      "is_primary": "boolean"
    }
  ]
}
```

---

### POST /api/auth/forgot-password/

**Description :** Demander réinitialisation mot de passe  
**Accès :** Public (réponse non révélatrice)

**Paramètres du corps :**
```json
{
  "email": "string"
}
```

**Réponse (200) :**
```json
{
  "detail": "Email d'instruction envoyé si compte existe"
}
```

**Note :** En `DEBUG=True`, inclut `uid` et `token` pour test local

---

### POST /api/auth/reset-password/

**Description :** Confirmer réinitialisation avec token  
**Accès :** Public

**Paramètres du corps :**
```json
{
  "uid": "string",
  "token": "string",
  "new_password": "string",
  "new_password_confirm": "string"
}
```

**Réponse (200) :**
```json
{
  "detail": "Mot de passe réinitialisé avec succès"
}
```

---

## Académique

### GET /api/directions/

**Description :** Lister les directions  
**Paramètres query :**
- `page` (integer, optionnel)
- `page_size` (integer, optionnel, défaut 10)
- `school` (integer, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "next": "string|null",
  "previous": "string|null",
  "results": [
    {
      "id": "integer",
      "code": "string (PRIMARY|SECONDARY|...)",
      "name": "string",
      "school": "integer",
      "is_active": "boolean",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### POST /api/directions/

**Description :** Créer une direction  
**Content-Type :** `application/json`

**Paramètres du corps :**
```json
{
  "code": "string (unique par école)",
  "name": "string",
  "school": "integer",
  "is_active": "boolean (optionnel, défaut true)"
}
```

**Réponse (201) :**
```json
{
  "id": "integer",
  "code": "string",
  "name": "string",
  "school": "integer",
  "is_active": "boolean",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

---

### GET /api/classes/

**Description :** Lister les classes  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `direction` (integer, optionnel)
- `school` (integer, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "name": "string",
      "level": "string (1-6, etc)",
      "specialty": "string|null",
      "direction": "integer",
      "school": "integer",
      "is_active": "boolean",
      "student_count": "integer",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### GET /api/students/

**Description :** Lister les élèves  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `direction` (integer, optionnel)
- `school` (integer, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "matricule": "string (unique par école)",
      "first_name": "string",
      "last_name": "string",
      "sexe": "string (male|female|other)",
      "date_of_birth": "date|null",
      "phone": "string|null",
      "email": "string|null",
      "address": "string|null",
      "parent_name": "string|null",
      "parent_phone": "string|null",
      "school": "integer",
      "is_active": "boolean",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### POST /api/assignments/

**Description :** Créer une affectation pédagogique  
**Content-Type :** `application/json`

**Paramètres du corps :**
```json
{
  "staff": "integer (ID du personnel)",
  "school_class": "integer (ID de la classe)",
  "school_year": "integer (ID de l'année)",
  "subject": "string (optionnel)",
  "hours_per_week": "decimal|null"
}
```

**Réponse (201) :**
```json
{
  "id": "integer",
  "staff": "integer",
  "staff_name": "string",
  "school_class": "integer",
  "class_name": "string",
  "school_year": "integer",
  "subject": "string|null",
  "hours_per_week": "decimal|null",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

---

## Présence

### GET /api/attendance/sessions/

**Description :** Lister les sessions de présence  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `direction` (integer, optionnel)
- `school` (integer, optionnel)
- `school_year` (integer, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "school_class": "integer",
      "school_class_name": "string",
      "direction": "integer",
      "direction_name": "string",
      "school_year": "integer",
      "date": "date",
      "created_by": {
        "id": "integer",
        "username": "string",
        "first_name": "string",
        "last_name": "string"
      },
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### POST /api/attendance/lines/

**Description :** Enregistrer une présence  
**Content-Type :** `application/json`

**Paramètres du corps :**
```json
{
  "session": "integer (ID session)",
  "student": "integer (ID élève)",
  "status": "string (PRESENT|ABSENT|LATE|JUSTIFIED)",
  "notes": "string|null"
}
```

**Réponse (201) :**
```json
{
  "id": "integer",
  "session": "integer",
  "student": "integer",
  "student_name": "string",
  "status": "string",
  "notes": "string|null",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

---

### GET /api/attendance/reports/

**Description :** Rapports de présence  
**Paramètres query :**
- `group_by` (string: week|day|session)
- `start_date` (date, optionnel)
- `end_date` (date, optionnel)
- `school_year` (integer, optionnel)

**Réponse (200) :**
```json
{
  "summary": {
    "total_sessions": "integer",
    "total_attendances": "integer",
    "present_count": "integer",
    "absent_count": "integer",
    "late_count": "integer",
    "justified_count": "integer",
    "attendance_rate": "string (%)"
  },
  "by_week": [
    {
      "week": "string (2026-W40)",
      "sessions": "integer",
      "attendances": "integer",
      "present": "integer",
      "absent": "integer",
      "late": "integer",
      "attendance_rate": "string (%)"
    }
  ]
}
```

---

## Frais

### GET /api/debts/

**Description :** Lister les dettes élèves  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `student` (integer, optionnel)
- `school_year` (integer, optionnel)
- `outstanding` (boolean, optionnel) — uniquement impayées
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "student": "integer",
      "student_name": "string",
      "fee_item": "integer",
      "fee_item_name": "string",
      "amount": "decimal (string)",
      "currency": "string (USD|CDF)",
      "paid_amount": "decimal (string)",
      "outstanding_amount": "decimal (string)",
      "school_year": "integer",
      "status": "string (UNPAID|PARTIAL|PAID)",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### GET /api/fee-scales/

**Description :** Lister les barèmes  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `direction` (integer, optionnel)
- `fee_item` (integer, optionnel)
- `school_year` (integer, optionnel)
- `school` (integer, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "fee_item": "integer",
      "fee_item_name": "string",
      "direction": "integer",
      "direction_name": "string",
      "school_year": "integer",
      "amount": "decimal (string)",
      "currency": "string (USD|CDF)",
      "is_active": "boolean",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

## Trésorerie

### GET /api/cash-boxes/

**Description :** Lister les caisses  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `direction` (integer, optionnel)
- `school` (integer, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "code": "string",
      "name": "string",
      "direction": "integer",
      "direction_name": "string",
      "school": "integer",
      "currency": "string (USD|CDF)",
      "is_active": "boolean",
      "current_balance": "decimal (string)",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### GET /api/cash-boxes/{id}/balance/

**Description :** Solde d'une caisse  

**Réponse (200) :**
```json
{
  "cash_box": "integer",
  "code": "string",
  "name": "string",
  "currency": "string",
  "balance": "decimal (string)",
  "last_updated": "datetime"
}
```

---

### GET /api/transactions/

**Description :** Lister les transactions  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `cash_box` (integer, optionnel)
- `school` (integer, optionnel)
- `transaction_type` (string: INCOME|EXPENSE, optionnel)
- `status` (string: DRAFT|POSTED|REJECTED, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "cash_box": "integer",
      "transaction_type": "string (INCOME|EXPENSE)",
      "reference": "string",
      "description": "string",
      "amount": "decimal (string)",
      "currency": "string (USD|CDF)",
      "status": "string (DRAFT|POSTED|REJECTED)",
      "is_reversal": "boolean",
      "reversal_of": "integer|null",
      "created_at": "datetime",
      "posted_at": "datetime|null",
      "posted_by": {
        "id": "integer",
        "username": "string",
        "first_name": "string",
        "last_name": "string"
      } | null
    }
  ]
}
```

---

### POST /api/transactions/{id}/approve/

**Description :** Approuver une sortie (expense)  

**Réponse (200) :**
```json
{
  "id": "integer",
  "status": "string (POSTED)",
  "posted_at": "datetime",
  "posted_by": {
    "id": "integer",
    "username": "string"
  }
}
```

---

### POST /api/transactions/{id}/reject/

**Description :** Rejeter une sortie  

**Paramètres du corps :**
```json
{
  "reason": "string"
}
```

**Réponse (200) :**
```json
{
  "id": "integer",
  "status": "string (REJECTED)",
  "rejection_reason": "string"
}
```

---

## Paie

### GET /api/payslips/

**Description :** Lister les fiches de paie  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `staff` (integer, optionnel)
- `period` (string YYYY-MM, optionnel)
- `school_year` (integer, optionnel)
- `school` (integer, optionnel)
- `status` (string: DRAFT|APPROVED|REJECTED, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "staff": "integer",
      "staff_name": "string",
      "period": "string (YYYY-MM)",
      "school_year": "integer",
      "status": "string (DRAFT|APPROVED|REJECTED)",
      "gross_salary": "decimal (string)",
      "deductions": "decimal (string)",
      "net_salary": "decimal (string)",
      "currency": "string (USD|CDF)",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### POST /api/payslips/

**Description :** Créer une fiche de paie  

**Paramètres du corps :**
```json
{
  "staff": "integer",
  "period": "string (YYYY-MM)",
  "school_year": "integer",
  "gross_salary": "decimal",
  "deductions": "decimal (optionnel, défaut 0)",
  "currency": "string (USD|CDF)"
}
```

**Réponse (201) :**
```json
{
  "id": "integer",
  "staff": "integer",
  "staff_name": "string",
  "period": "string",
  "school_year": "integer",
  "status": "string (DRAFT)",
  "gross_salary": "decimal (string)",
  "deductions": "decimal (string)",
  "net_salary": "decimal (string)",
  "currency": "string",
  "created_at": "datetime"
}
```

---

### POST /api/payslips/{id}/approve/

**Description :** Approuver une fiche de paie  

**Réponse (200) :**
```json
{
  "id": "integer",
  "status": "string (APPROVED)",
  "approved_at": "datetime"
}
```

---

## SaaS & Admin

### GET /api/schools/

**Description :** Lister les écoles  
**Accès :** Admin CGA ou propriétaire  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `active` (boolean, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "name": "string",
      "legal_name": "string|null",
      "logo": "string (URL)|null",
      "address": "string|null",
      "phone": "string|null",
      "email": "string|null",
      "website": "string|null",
      "approval_number": "string|null",
      "active_currencies": ["string"],
      "owner": "integer|null",
      "owner_name": "string|null",
      "is_active": "boolean",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

---

### POST /api/schools/{id}/setup/

**Description :** Initialiser une école en une transaction  
**Accès :** Admin CGA  

**Paramètres du corps :**
```json
{
  "sections": [
    {
      "code": "string (PRIMARY|SECONDARY|...)",
      "name": "string"
    }
  ],
  "school_year_name": "string (ex: 2026-2027)",
  "start_date": "date (YYYY-MM-DD)",
  "end_date": "date (YYYY-MM-DD)",
  "owner": "integer (ID utilisateur)"
}
```

**Réponse (200) :**
```json
{
  "school": {
    "id": "integer",
    "name": "string",
    "is_active": "boolean",
    "owner": "integer"
  },
  "directions": [
    {
      "id": "integer",
      "code": "string",
      "name": "string"
    }
  ],
  "school_year": {
    "id": "integer",
    "name": "string",
    "start_date": "date",
    "end_date": "date",
    "is_active": "boolean"
  },
  "cash_box": {
    "id": "integer",
    "code": "string",
    "name": "string"
  }
}
```

---

### GET /api/dashboard/super-admin/

**Description :** Dashboard synthèse plateforme  
**Accès :** Admin CGA (superuser)  
**Paramètres query :**
- `school` (integer, optionnel)
- `days` (integer 1-365, optionnel, défaut 30)

**Réponse (200) :**
```json
{
  "schools": {
    "total": "integer",
    "active": "integer",
    "inactive": "integer"
  },
  "users": {
    "total": "integer",
    "active": "integer",
    "locked": "integer"
  },
  "academic": {
    "directions": "integer",
    "classes": "integer",
    "students": "integer",
    "staff": "integer"
  },
  "subscriptions": {
    "total": "integer",
    "active": "integer",
    "expired": "integer"
  },
  "attendance": {
    "sessions": "integer",
    "attendances": "integer",
    "present": "integer",
    "absent": "integer",
    "late": "integer"
  },
  "fees": {
    "debts": "integer",
    "paid": "decimal (string)",
    "outstanding": "decimal (string)",
    "currency": "string"
  },
  "treasury": {
    "income": "decimal (string)",
    "expenses": "decimal (string)",
    "balance": "decimal (string)",
    "currency": "string"
  },
  "payroll": {
    "payslips": "integer",
    "total_amount": "decimal (string)",
    "currency": "string"
  }
}
```

---

### GET /api/subscriptions/

**Description :** Lister les abonnements  
**Paramètres query :**
- `page`, `page_size` (pagination)
- `plan` (integer, optionnel)
- `school` (integer, optionnel)
- `search` (string, optionnel)

**Réponse (200) :**
```json
{
  "count": "integer",
  "results": [
    {
      "id": "integer",
      "school": "integer",
      "school_name": "string",
      "plan": "integer",
      "plan_name": "string",
      "start_date": "date",
      "end_date": "date",
      "is_active": "boolean",
      "extra_features": "object|null",
      "created_at": "datetime",
      "updated_at": "datetime"
    }
  ]
}
```

