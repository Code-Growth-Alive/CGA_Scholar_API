# Specs — API REST

## 1. Architecture Générale

### Base URL
```
http://localhost:8000/api/
```

### Authentication
- JWT (JSON Web Token)
- Login: `POST /api/auth/login/`
- Refresh: `POST /api/auth/refresh/`
- Header: `Authorization: Bearer <token>`

### Format de réponse
```json
// Succès (list)
{
    "count": 120,
    "next": "http://localhost:8000/api/schools/?page=2",
    "previous": null,
    "results": [...]
}

// Succès (detail)
{
    "id": 1,
    "name": "Institut Lumière",
    ...
}

// Erreur
{
    "detail": "Vous n'avez pas la permission d'effectuer cette action."
}
```

### Pagination
```json
{
    "count": 120,
    "next": "...",
    "previous": "...",
    "results": [...]
}
```
Par défaut: 20 objets par page.

---

## 2. Endpoints par module

### 2.1 Auth

| Méthode | Endpoint                | Body                                        | Réponse         |
|---------|-------------------------|---------------------------------------------|-----------------|
| POST    | `/auth/login/`          | `{ "email": "...", "password": "..." }`     | `{ "access": "...", "refresh": "...", "user": {...} }` |
| POST    | `/auth/refresh/`        | `{ "refresh": "..." }`                      | `{ "access": "..." }` |
| GET     | `/auth/me/`             | —                                           | User object     |
| PUT     | `/auth/me/`             | `{ "first_name": "...", ... }`              | User object     |

### 2.2 Schools

| Méthode | Endpoint                  | Body/Params                      | Rôle requis    |
|---------|---------------------------|----------------------------------|----------------|
| GET     | `/schools/`               | ?is_active=true                  | Promoteur      |
| POST    | `/schools/`               | `{ name, address, logo, ... }`   | Promoteur      |
| GET     | `/schools/{id}/`          | —                                | Promoteur      |
| PUT     | `/schools/{id}/`          | `{ ... }`                        | Promoteur      |
| DELETE  | `/schools/{id}/`          | —                                | Promoteur      |

### 2.3 School Years

| Méthode | Endpoint                         | Body/Params                   | Rôle requis    |
|---------|----------------------------------|-------------------------------|----------------|
| GET     | `/school-years/`                 | ?school=1&is_active=true      | Directeur+     |
| POST    | `/school-years/`                 | `{ name, start_date, ... }`   | Directeur+     |
| PUT     | `/school-years/{id}/`            | `{ ... }`                     | Directeur+     |

### 2.4 Classes

| Méthode | Endpoint                  | Body/Params                      | Rôle requis    |
|---------|---------------------------|----------------------------------|----------------|
| GET     | `/classes/`               | ?school_year=1&school_type=primaire | Proviseur+  |
| POST    | `/classes/`               | `{ name, school_year, ... }`     | Proviseur      |
| GET     | `/classes/{id}/`          | —                                | Proviseur+     |
| PUT     | `/classes/{id}/`          | `{ ... }`                        | Proviseur      |
| DELETE  | `/classes/{id}/`          | —                                | Proviseur      |

### 2.5 Teachers

| Méthode | Endpoint                  | Body/Params                      | Rôle requis    |
|---------|---------------------------|----------------------------------|----------------|
| GET     | `/teachers/`              | ?school=1&is_active=true         | Proviseur+     |
| POST    | `/teachers/`              | `{ user, matricule, ... }`       | Proviseur      |
| GET     | `/teachers/{id}/`         | —                                | Proviseur+     |
| PUT     | `/teachers/{id}/`         | `{ ... }`                        | Proviseur      |
| DELETE  | `/teachers/{id}/`         | —                                | Proviseur      |

### 2.6 Teacher Assignments

| Méthode | Endpoint                         | Body/Params                      | Rôle requis    |
|---------|----------------------------------|----------------------------------|----------------|
| GET     | `/teacher-assignments/`          | ?teacher=1&school_year=1         | Proviseur+     |
| POST    | `/teacher-assignments/`          | `{ teacher, school_class, ... }` | Proviseur      |
| DELETE  | `/teacher-assignments/{id}/`     | —                                | Proviseur      |

### 2.7 Students

| Méthode | Endpoint                  | Body/Params                      | Rôle requis    |
|---------|---------------------------|----------------------------------|----------------|
| GET     | `/students/`              | ?school=1&class=1&search=kabongo | Proviseur+     |
| POST    | `/students/`              | `{ first_name, last_name, ... }`| Proviseur      |
| GET     | `/students/{id}/`         | —                                | Proviseur+     |
| PUT     | `/students/{id}/`         | `{ ... }`                        | Proviseur      |
| DELETE  | `/students/{id}/`         | —                                | Proviseur      |
| POST    | `/students/import/`       | CSV/Excel file upload            | Proviseur      |

### 2.8 Attendance Sessions

| Méthode | Endpoint                            | Body/Params                    | Rôle requis    |
|---------|-------------------------------------|--------------------------------|----------------|
| GET     | `/presences/sessions/`              | ?school=1&date=2026-08-20      | Proviseur+     |
| POST    | `/presences/sessions/`              | `{ school, date }`             | Proviseur      |
| GET     | `/presences/sessions/{id}/`         | —                              | Proviseur+     |
| PUT     | `/presences/sessions/{id}/close/`   | —                              | Proviseur      |

### 2.9 Teacher Attendances

| Méthode | Endpoint                                       | Body/Params                              | Rôle requis |
|---------|------------------------------------------------|------------------------------------------|-------------|
| GET     | `/presences/attendances/`                      | ?session=1&teacher=1&status=present      | Proviseur+  |
| POST    | `/presences/sessions/{id}/attendances/bulk/`   | `{ attendances: [{ teacher, status, ... }] }` | Proviseur |
| GET     | `/presences/attendances/{id}/`                 | —                                        | Proviseur+  |

### 2.10 Presence Reports

| Méthode | Endpoint                                    | Params                              | Rôle requis    |
|---------|---------------------------------------------|-------------------------------------|----------------|
| GET     | `/presences/reports/stats/`                 | ?date_start=&date_end=&teacher=     | Proviseur+     |
| GET     | `/presences/reports/teacher/{id}/`          | ?date_start=&date_end=              | Proviseur+     |
| GET     | `/presences/reports/daily/`                 | ?date=2026-08-20                    | Proviseur+     |

### 2.11 Student Payments

| Méthode | Endpoint                        | Body/Params                              | Rôle requis    |
|---------|---------------------------------|------------------------------------------|----------------|
| GET     | `/finance/payments/`            | ?student=1&class=1&date_start=&date_end=| Caissier+      |
| POST    | `/finance/payments/`            | `{ student, amount, motif, ... }`        | Caissier       |
| GET     | `/finance/payments/{id}/`       | —                                        | Caissier+      |
| GET     | `/finance/payments/{id}/receipt/` | — (PDF)                               | Caissier+      |

### 2.12 Other Entries

| Méthode | Endpoint                        | Body/Params                              | Rôle requis    |
|---------|---------------------------------|------------------------------------------|----------------|
| GET     | `/finance/entries/`             | ?date_start=&date_end=&source_type=      | Caissier+      |
| POST    | `/finance/entries/`             | `{ amount, source_name, motif, ... }`    | Caissier       |
| GET     | `/finance/entries/{id}/receipt/`| — (PDF)                                  | Caissier+      |

### 2.13 Expenses

| Méthode | Endpoint                        | Body/Params                              | Rôle requis    |
|---------|---------------------------------|------------------------------------------|----------------|
| GET     | `/finance/expenses/`            | ?category=&date_start=&date_end=         | Caissier+      |
| POST    | `/finance/expenses/`            | `{ amount, beneficiary, motif, ... }`    | Caissier       |
| GET     | `/finance/expenses/{id}/receipt/`| — (PDF)                                 | Caissier+      |

### 2.14 Financial Reports

| Méthode | Endpoint                                    | Params                              | Rôle requis    |
|---------|---------------------------------------------|-------------------------------------|----------------|
| GET     | `/finance/reports/dashboard/`               | ?school=1&date_start=&date_end=     | Directeur+     |
| GET     | `/finance/reports/cashflow/`                | ?cash_register=1&period=month       | Directeur+     |
| GET     | `/finance/reports/balance/{cash_register_id}/`| —                                 | Directeur+     |
| GET     | `/finance/reports/solvency/`                | ?school=1&class=1&status=           | Directeur+     |

---

## 3. Filtres (django-filter)

### Présences
```python
class AttendanceSessionFilter(django_filters.FilterSet):
    date = django_filters.DateFilter()
    date_after = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='date', lookup_expr='lte')
    school = django_filters.NumberFilter(field_name='school__id')
```

### Paiements
```python
class StudentPaymentFilter(django_filters.FilterSet):
    student = django_filters.NumberFilter()
    school_class = django_filters.NumberFilter(field_name='school_class__id')
    date_after = django_filters.DateFilter(field_name='payment_date', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='payment_date', lookup_expr='lte')
    payment_method = django_filters.ChoiceFilter(choices=PAYMENT_METHODS)
    cash_register = django_filters.NumberFilter(field_name='cash_register__id')
```

---

## 4. OpenAPI / Swagger

- URL: `http://localhost:8000/api/docs/` (Swagger UI)
- URL: `http://localhost:8000/api/schema/` (OpenAPI schema YAML)
