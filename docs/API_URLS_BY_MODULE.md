# URLs API par Module - Carte Référence Rapide

**Base Production :** `https://api.codegrowthalive.com`  
**Base Locale :** `http://localhost:8000`  
**Préfixe API :** `/api`

---

## 🔐 Authentification (Core)

```
POST   /api/auth/register/              Inscription
POST   /api/auth/signup/                Alias inscription
POST   /api/auth/login/                 Connexion
POST   /api/auth/refresh/               Renouveler token
POST   /api/auth/verify/                Vérifier token
POST   /api/auth/logout/                Déconnexion
POST   /api/auth/change-password/       Changer mot de passe
POST   /api/auth/forgot-password/       Demander reset
POST   /api/auth/reset-password/        Confirmer reset
GET    /api/me/                         Profil utilisateur
POST   /api/me/active-school/           Sélectionner établissement
DELETE /api/me/active-school/           Désélectionner établissement
```

---

## 🎓 Académique

### Directions
```
GET    /api/directions/                 Lister
POST   /api/directions/                 Créer
GET    /api/directions/{id}/            Consulter
PUT    /api/directions/{id}/            Remplacer
PATCH  /api/directions/{id}/            Modifier
DELETE /api/directions/{id}/            Supprimer
```

### Classes
```
GET    /api/classes/                    Lister
POST   /api/classes/                    Créer
GET    /api/classes/{id}/               Consulter
PUT    /api/classes/{id}/               Remplacer
PATCH  /api/classes/{id}/               Modifier
DELETE /api/classes/{id}/               Supprimer
```

### Personnel (`staff`)
```
GET    /api/staff/                      Lister
POST   /api/staff/                      Créer
GET    /api/staff/{id}/                 Consulter
PUT    /api/staff/{id}/                 Remplacer
PATCH  /api/staff/{id}/                 Modifier
DELETE /api/staff/{id}/                 Supprimer
```

### Élèves (`students`)
```
GET    /api/students/                   Lister
POST   /api/students/                   Créer
GET    /api/students/{id}/              Consulter
PUT    /api/students/{id}/              Remplacer
PATCH  /api/students/{id}/              Modifier
DELETE /api/students/{id}/              Supprimer
```

### Affectations Élève-Classe
```
GET    /api/student-class-histories/    Lister
POST   /api/student-class-histories/    Créer
GET    /api/student-class-histories/{id}/  Consulter
PUT    /api/student-class-histories/{id}/  Remplacer
PATCH  /api/student-class-histories/{id}/  Modifier
DELETE /api/student-class-histories/{id}/  Supprimer
```

### Affectations Pédagogiques
```
GET    /api/assignments/                Lister
POST   /api/assignments/                Créer
GET    /api/assignments/{id}/           Consulter
PUT    /api/assignments/{id}/           Remplacer
PATCH  /api/assignments/{id}/           Modifier
DELETE /api/assignments/{id}/           Supprimer
```

### Vues Caissier
```
GET    /api/cashier/students/           Lister élèves payants
GET    /api/cashier/students/{id}/      Consulter élève
GET    /api/cashier/classes/            Lister classes
GET    /api/cashier/classes/{id}/       Consulter classe
```

---

## 📋 Présence (Attendance)

### Sessions
```
GET    /api/attendance/sessions/        Lister
POST   /api/attendance/sessions/        Créer
GET    /api/attendance/sessions/{id}/   Consulter
PUT    /api/attendance/sessions/{id}/   Remplacer
PATCH  /api/attendance/sessions/{id}/   Modifier
DELETE /api/attendance/sessions/{id}/   Supprimer
```

### Lignes de Présence
```
GET    /api/attendance/lines/           Lister
POST   /api/attendance/lines/           Créer
GET    /api/attendance/lines/{id}/      Consulter
PUT    /api/attendance/lines/{id}/      Remplacer
PATCH  /api/attendance/lines/{id}/      Modifier
DELETE /api/attendance/lines/{id}/      Supprimer
```

### Corrections
```
GET    /api/attendance/corrections/     Lister
POST   /api/attendance/corrections/     Créer
GET    /api/attendance/corrections/{id}/  Consulter
PUT    /api/attendance/corrections/{id}/  Remplacer
PATCH  /api/attendance/corrections/{id}/  Modifier
DELETE /api/attendance/corrections/{id}/  Supprimer
```

### Rapports
```
GET    /api/attendance/reports/         Rapports présence
```

---

## 💰 Frais (Fees)

### Rubriques de Frais
```
GET    /api/fee-items/                  Lister
POST   /api/fee-items/                  Créer
GET    /api/fee-items/{id}/             Consulter
PUT    /api/fee-items/{id}/             Remplacer
PATCH  /api/fee-items/{id}/             Modifier
DELETE /api/fee-items/{id}/             Supprimer
```

### Barèmes
```
GET    /api/fee-scales/                 Lister
POST   /api/fee-scales/                 Créer
GET    /api/fee-scales/{id}/            Consulter
PUT    /api/fee-scales/{id}/            Remplacer
PATCH  /api/fee-scales/{id}/            Modifier
DELETE /api/fee-scales/{id}/            Supprimer
```

### Échéances
```
GET    /api/installments/               Lister
POST   /api/installments/               Créer
GET    /api/installments/{id}/          Consulter
PUT    /api/installments/{id}/          Remplacer
PATCH  /api/installments/{id}/          Modifier
DELETE /api/installments/{id}/          Supprimer
```

### Dettes Élèves
```
GET    /api/debts/                      Lister
POST   /api/debts/                      Créer
GET    /api/debts/{id}/                 Consulter
PUT    /api/debts/{id}/                 Remplacer
PATCH  /api/debts/{id}/                 Modifier
DELETE /api/debts/{id}/                 Supprimer
```

---

## 🏦 Trésorerie (Treasury)

### Caisses
```
GET    /api/cash-boxes/                 Lister
POST   /api/cash-boxes/                 Créer
GET    /api/cash-boxes/{id}/            Consulter
PUT    /api/cash-boxes/{id}/            Remplacer
PATCH  /api/cash-boxes/{id}/            Modifier
DELETE /api/cash-boxes/{id}/            Supprimer
GET    /api/cash-boxes/{id}/journal/    Journal caisse
GET    /api/cash-boxes/{id}/balance/    Solde caisse
```

### Transactions
```
GET    /api/transactions/               Lister
POST   /api/transactions/               Créer
GET    /api/transactions/{id}/          Consulter
PUT    /api/transactions/{id}/          Remplacer
PATCH  /api/transactions/{id}/          Modifier
DELETE /api/transactions/{id}/          Supprimer
POST   /api/transactions/{id}/approve/  Approuver
POST   /api/transactions/{id}/reject/   Rejeter
```

### Affectations Financières
```
GET    /api/allocations/                Lister
POST   /api/allocations/                Créer
GET    /api/allocations/{id}/           Consulter
PUT    /api/allocations/{id}/           Remplacer
PATCH  /api/allocations/{id}/           Modifier
DELETE /api/allocations/{id}/           Supprimer
```

### Clôtures de Caisse
```
GET    /api/cash-closures/              Lister
POST   /api/cash-closures/              Créer
GET    /api/cash-closures/{id}/         Consulter
```

### Taux de Change
```
GET    /api/exchange-rates/             Lister
POST   /api/exchange-rates/             Créer
GET    /api/exchange-rates/{id}/        Consulter
PUT    /api/exchange-rates/{id}/        Remplacer
PATCH  /api/exchange-rates/{id}/        Modifier
DELETE /api/exchange-rates/{id}/        Supprimer
```

### Catégories de Dépenses
```
GET    /api/expense-categories/         Lister
POST   /api/expense-categories/         Créer
GET    /api/expense-categories/{id}/    Consulter
PUT    /api/expense-categories/{id}/    Remplacer
PATCH  /api/expense-categories/{id}/    Modifier
DELETE /api/expense-categories/{id}/    Supprimer
```

---

## 💼 Paie (Payroll)

### Contrats de Salaire
```
GET    /api/salary-contracts/           Lister
POST   /api/salary-contracts/           Créer
GET    /api/salary-contracts/{id}/      Consulter
PUT    /api/salary-contracts/{id}/      Remplacer
PATCH  /api/salary-contracts/{id}/      Modifier
DELETE /api/salary-contracts/{id}/      Supprimer
```

### Fiches de Paie
```
GET    /api/payslips/                   Lister
POST   /api/payslips/                   Créer
GET    /api/payslips/{id}/              Consulter
PUT    /api/payslips/{id}/              Remplacer
PATCH  /api/payslips/{id}/              Modifier
DELETE /api/payslips/{id}/              Supprimer
POST   /api/payslips/{id}/approve/      Approuver
POST   /api/payslips/{id}/reject/       Rejeter
```

### Lignes de Paie
```
GET    /api/payslip-lines/              Lister
POST   /api/payslip-lines/              Créer
GET    /api/payslip-lines/{id}/         Consulter
PUT    /api/payslip-lines/{id}/         Remplacer
PATCH  /api/payslip-lines/{id}/         Modifier
DELETE /api/payslip-lines/{id}/         Supprimer
```

### Avances de Salaire
```
GET    /api/salary-advances/            Lister
POST   /api/salary-advances/            Créer
GET    /api/salary-advances/{id}/       Consulter
PUT    /api/salary-advances/{id}/       Remplacer
PATCH  /api/salary-advances/{id}/       Modifier
DELETE /api/salary-advances/{id}/       Supprimer
```

---

## 🏢 SaaS

### Écoles
```
GET    /api/schools/                    Lister
POST   /api/schools/                    Créer
GET    /api/schools/{id}/               Consulter
PUT    /api/schools/{id}/               Remplacer
PATCH  /api/schools/{id}/               Modifier
DELETE /api/schools/{id}/               Supprimer
POST   /api/schools/{id}/setup/         Initialiser
POST   /api/schools/{id}/activate/      Activer
POST   /api/schools/{id}/deactivate/    Désactiver
PATCH  /api/schools/{id}/owner/         Changer propriétaire
DELETE /api/schools/{id}/owner/         Retirer propriétaire
```

### Années Scolaires
```
GET    /api/school-years/               Lister
POST   /api/school-years/               Créer
GET    /api/school-years/{id}/          Consulter
PUT    /api/school-years/{id}/          Remplacer
PATCH  /api/school-years/{id}/          Modifier
DELETE /api/school-years/{id}/          Supprimer
POST   /api/school-years/{id}/activate/ Activer
POST   /api/school-years/{id}/copy-fee-scales/ Copier barèmes
```

### Paramètres Scolaires
```
GET    /api/school-settings/            Lister
POST   /api/school-settings/            Créer
GET    /api/school-settings/{id}/       Consulter
PUT    /api/school-settings/{id}/       Remplacer
PATCH  /api/school-settings/{id}/       Modifier
```

### Plans
```
GET    /api/plans/                      Lister
POST   /api/plans/                      Créer
GET    /api/plans/{id}/                 Consulter
PUT    /api/plans/{id}/                 Remplacer
PATCH  /api/plans/{id}/                 Modifier
DELETE /api/plans/{id}/                 Supprimer
```

### Abonnements
```
GET    /api/subscriptions/              Lister
POST   /api/subscriptions/              Créer
GET    /api/subscriptions/{id}/         Consulter
PUT    /api/subscriptions/{id}/         Remplacer
PATCH  /api/subscriptions/{id}/         Modifier
DELETE /api/subscriptions/{id}/         Supprimer
```

### Adhésions
```
GET    /api/memberships/                Lister
POST   /api/memberships/                Créer
GET    /api/memberships/{id}/           Consulter
PUT    /api/memberships/{id}/           Remplacer
PATCH  /api/memberships/{id}/           Modifier
DELETE /api/memberships/{id}/           Supprimer
```

---

## 🔧 Admin & Dashboard

### Dashboard Super Admin (Requires CGA_ADMIN)
```
GET    /api/dashboard/super-admin/      Synthèse plateforme
GET    /api/dashboard/super-admin/overview/  Alias synthèse
GET    /api/dashboard/super-admin/schools/   Détail écoles
GET    /api/dashboard/super-admin/users/     Détail utilisateurs
GET    /api/dashboard/super-admin/subscriptions/  Détail abonnements
GET    /api/dashboard/super-admin/activity/  Audit logs
```

### Audit
```
GET    /api/audit/                      Lister
GET    /api/audit/{id}/                 Consulter
```

---

## 📦 Bulks & Sync

### Imports CSV
```
POST   /api/bulk/imports/               Créer import
GET    /api/bulk/imports/{id}/          Consulter
POST   /api/bulk/imports/{id}/preview/  Aperçu
POST   /api/bulk/imports/{id}/commit/   Valider
POST   /api/bulk/imports/{id}/cancel/   Annuler
```

### Synchronisation
```
POST   /api/sync/pull/                  Télécharger
POST   /api/sync/push/                  Envoyer
```

---

## 🔗 Platform Admin (Requires CGA_ADMIN)

```
GET    /api/platform/overview/          Synthèse plateforme
GET    /api/platform/owners/            Lister écoles & responsables
POST   /api/platform/plans/             Créer forfait
POST   /api/platform/schools/{id}/activate/     Activer école
POST   /api/platform/schools/{id}/deactivate/   Désactiver école
PATCH  /api/platform/schools/{id}/owner/        Changer propriétaire
DELETE /api/platform/schools/{id}/owner/        Retirer propriétaire
POST   /api/platform/schools/{id}/promoter/     Créer promoteur
GET    /api/platform/users/             Lister utilisateurs
```

---

## 📊 Résumé Statistique

| Module | Ressources | Endpoints | Routes |
|--------|-----------|-----------|--------|
| **Core/Auth** | — | 11 | 11 |
| **Academic** | 7 | 7 | 42 |
| **Attendance** | 4 | 4 | 13 |
| **Fees** | 4 | 4 | 20 |
| **Treasury** | 6 | 6 | 23 |
| **Payroll** | 4 | 4 | 20 |
| **SaaS** | 6 | 6 | 29 |
| **Admin** | 2 | 2 | 8 |
| **Bulk** | 1 | 1 | 5 |
| **Sync** | 1 | 1 | 2 |
| **Platform** | 1 | 1 | 7 |
| **TOTAL** | **37** | **39** | **180+** |

---

**Besoin d'exemples ?** Voir [`SEEDDATA_EXAMPLES.md`](SEEDDATA_EXAMPLES.md)  
**Schémas détaillés ?** Voir [`API_ENDPOINTS_DETAILS.md`](API_ENDPOINTS_DETAILS.md)  
**Tous les endpoints ?** Voir [`API_URLS_COMPLETE.md`](API_URLS_COMPLETE.md)

