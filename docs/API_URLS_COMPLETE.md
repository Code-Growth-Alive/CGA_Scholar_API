# URLs API Complète - CGA Scholar

## Vue d'ensemble

**Serveur de production :** `https://api.codegrowthalive.com`  
**Préfixe API :** `/api`  
**Documentation Swagger :** `https://api.codegrowthalive.com/api/docs/`  
**Schéma OpenAPI :** `https://api.codegrowthalive.com/api/schema/`  
**ReDoc :** `https://api.codegrowthalive.com/api/redoc/`  

**Développement local :** `http://localhost:8000/api/`

---

## 1. Authentification (`auth/`)

Toutes les routes sauf `/register/`, `/signup/`, `/login/`, `/forgot-password/`, `/reset-password/` nécessitent un JWT Bearer token.

| Méthode | URL | Description | Accès |
|---------|-----|-------------|-------|
| POST | `/api/auth/register/` | Inscription utilisateur | Public (rate-limited) |
| POST | `/api/auth/signup/` | Alias pour `/register/` | Public |
| POST | `/api/auth/login/` | Connexion | Public (rate-limited) |
| POST | `/api/auth/refresh/` | Renouveler le token | Avec `refresh` token |
| POST | `/api/auth/verify/` | Vérifier un token | Token en body |
| POST | `/api/auth/logout/` | Déconnexion | Authentifié |
| POST | `/api/auth/change-password/` | Changer mot de passe | Authentifié |
| POST | `/api/auth/forgot-password/` | Demander réinitialisation | Public (réponse non révélatrice) |
| POST | `/api/auth/reset-password/` | Confirmer réinitialisation | Avec `uid` et `token` |
| GET | `/api/me/` | Profil utilisateur | Authentifié |
| POST | `/api/me/active-school/` | Sélectionner établissement | Authentifié |
| DELETE | `/api/me/active-school/` | Effacer la sélection | Authentifié |

---

## 2. Académique (`academic/`)

### Directions (`directions/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/directions/` | Lister les directions | `page`, `page_size`, `school`, `search` |
| POST | `/api/directions/` | Créer une direction | — |
| GET | `/api/directions/{id}/` | Consulter une direction | — |
| PUT | `/api/directions/{id}/` | Remplacer une direction | — |
| PATCH | `/api/directions/{id}/` | Modifier une direction | — |
| DELETE | `/api/directions/{id}/` | Supprimer une direction | — |

### Classes (`classes/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/classes/` | Lister les classes | `page`, `page_size`, `direction`, `school`, `search` |
| POST | `/api/classes/` | Créer une classe | — |
| GET | `/api/classes/{id}/` | Consulter une classe | — |
| PUT | `/api/classes/{id}/` | Remplacer une classe | — |
| PATCH | `/api/classes/{id}/` | Modifier une classe | — |
| DELETE | `/api/classes/{id}/` | Supprimer une classe | — |

### Personnel (`staff/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/staff/` | Lister le personnel | `page`, `page_size`, `direction`, `school`, `staff_type`, `search` |
| POST | `/api/staff/` | Créer un agent | — |
| GET | `/api/staff/{id}/` | Consulter un agent | — |
| PUT | `/api/staff/{id}/` | Remplacer un agent | — |
| PATCH | `/api/staff/{id}/` | Modifier un agent | — |
| DELETE | `/api/staff/{id}/` | Supprimer un agent | — |

### Élèves (`students/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/students/` | Lister les élèves | `page`, `page_size`, `direction`, `school`, `search` |
| POST | `/api/students/` | Créer un élève | — |
| GET | `/api/students/{id}/` | Consulter un élève | — |
| PUT | `/api/students/{id}/` | Remplacer un élève | — |
| PATCH | `/api/students/{id}/` | Modifier un élève | — |
| DELETE | `/api/students/{id}/` | Supprimer un élève | — |

### Historique élève-classe (`student-class-histories/`)

| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/student-class-histories/` | Lister les affectations |
| POST | `/api/student-class-histories/` | Créer une affectation |
| GET | `/api/student-class-histories/{id}/` | Consulter une affectation |
| PUT | `/api/student-class-histories/{id}/` | Remplacer une affectation |
| PATCH | `/api/student-class-histories/{id}/` | Modifier une affectation |
| DELETE | `/api/student-class-histories/{id}/` | Supprimer une affectation |

### Affectations pédagogiques (`assignments/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/assignments/` | Lister les affectations | `page`, `page_size`, `staff`, `school_class`, `school_year`, `subject`, `search` |
| POST | `/api/assignments/` | Créer une affectation | — |
| GET | `/api/assignments/{id}/` | Consulter une affectation | — |
| PUT | `/api/assignments/{id}/` | Remplacer une affectation | — |
| PATCH | `/api/assignments/{id}/` | Modifier une affectation | — |
| DELETE | `/api/assignments/{id}/` | Supprimer une affectation | — |

### Vues caissier (`cashier/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/cashier/students/` | Lister les élèves payants | `page`, `page_size`, `direction`, `school`, `search` |
| GET | `/api/cashier/students/{id}/` | Consulter un élève | — |
| GET | `/api/cashier/classes/` | Lister les classes (vue caissier) | `page`, `page_size`, `direction`, `school`, `search` |
| GET | `/api/cashier/classes/{id}/` | Consulter une classe | — |

---

## 3. Présence (`attendance/`)

### Sessions de présence (`attendance/sessions/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/attendance/sessions/` | Lister les sessions | `page`, `page_size`, `direction`, `school`, `school_year`, `search`, `ordering` |
| POST | `/api/attendance/sessions/` | Créer une session | — |
| GET | `/api/attendance/sessions/{id}/` | Consulter une session | — |
| PUT | `/api/attendance/sessions/{id}/` | Remplacer une session | — |
| PATCH | `/api/attendance/sessions/{id}/` | Modifier une session | — |
| DELETE | `/api/attendance/sessions/{id}/` | Supprimer une session | — |

### Lignes de présence (`attendance/lines/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/attendance/lines/` | Lister les lignes | `page`, `page_size`, `session`, `student`, `search`, `status` |
| POST | `/api/attendance/lines/` | Créer une ligne | — |
| GET | `/api/attendance/lines/{id}/` | Consulter une ligne | — |
| PUT | `/api/attendance/lines/{id}/` | Remplacer une ligne | — |
| PATCH | `/api/attendance/lines/{id}/` | Modifier une ligne | — |
| DELETE | `/api/attendance/lines/{id}/` | Supprimer une ligne | — |

### Corrections de présence (`attendance/corrections/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/attendance/corrections/` | Lister les corrections | `page`, `page_size`, `line`, `search`, `status` |
| POST | `/api/attendance/corrections/` | Créer une correction | — |
| GET | `/api/attendance/corrections/{id}/` | Consulter une correction | — |
| PUT | `/api/attendance/corrections/{id}/` | Remplacer une correction | — |
| PATCH | `/api/attendance/corrections/{id}/` | Modifier une correction | — |
| DELETE | `/api/attendance/corrections/{id}/` | Supprimer une correction | — |

### Rapports (`attendance/reports/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/attendance/reports/` | Rapports de présence | `group_by` (week/day/session), `start_date`, `end_date`, `school_year` |

---

## 4. Frais (`fees/`)

### Rubriques de frais (`fee-items/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/fee-items/` | Lister les rubriques | `page`, `page_size`, `school`, `search` |
| POST | `/api/fee-items/` | Créer une rubrique | — |
| GET | `/api/fee-items/{id}/` | Consulter une rubrique | — |
| PUT | `/api/fee-items/{id}/` | Remplacer une rubrique | — |
| PATCH | `/api/fee-items/{id}/` | Modifier une rubrique | — |
| DELETE | `/api/fee-items/{id}/` | Supprimer une rubrique | — |

### Barèmes (`fee-scales/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/fee-scales/` | Lister les barèmes | `page`, `page_size`, `direction`, `fee_item`, `school_year`, `school`, `search` |
| POST | `/api/fee-scales/` | Créer un barème | — |
| GET | `/api/fee-scales/{id}/` | Consulter un barème | — |
| PUT | `/api/fee-scales/{id}/` | Remplacer un barème | — |
| PATCH | `/api/fee-scales/{id}/` | Modifier un barème | — |
| DELETE | `/api/fee-scales/{id}/` | Supprimer un barème | — |

### Échéances (`installments/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/installments/` | Lister les échéances | `page`, `page_size`, `fee_scale`, `school`, `search` |
| POST | `/api/installments/` | Créer une échéance | — |
| GET | `/api/installments/{id}/` | Consulter une échéance | — |
| PUT | `/api/installments/{id}/` | Remplacer une échéance | — |
| PATCH | `/api/installments/{id}/` | Modifier une échéance | — |
| DELETE | `/api/installments/{id}/` | Supprimer une échéance | — |

### Dettes élèves (`debts/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/debts/` | Lister les dettes | `page`, `page_size`, `student`, `school_year`, `outstanding`, `search` |
| POST | `/api/debts/` | Créer une dette | — |
| GET | `/api/debts/{id}/` | Consulter une dette | — |
| PUT | `/api/debts/{id}/` | Remplacer une dette | — |
| PATCH | `/api/debts/{id}/` | Modifier une dette | — |
| DELETE | `/api/debts/{id}/` | Supprimer une dette | — |

---

## 5. Trésorerie (`treasury/`)

### Caisses (`cash-boxes/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/cash-boxes/` | Lister les caisses | `page`, `page_size`, `direction`, `school`, `search` |
| POST | `/api/cash-boxes/` | Créer une caisse | — |
| GET | `/api/cash-boxes/{id}/` | Consulter une caisse | — |
| PUT | `/api/cash-boxes/{id}/` | Remplacer une caisse | — |
| PATCH | `/api/cash-boxes/{id}/` | Modifier une caisse | — |
| DELETE | `/api/cash-boxes/{id}/` | Supprimer une caisse | — |
| GET | `/api/cash-boxes/{id}/journal/` | Journal de la caisse | `page`, `page_size`, `start_date`, `end_date`, `school_year` |
| GET | `/api/cash-boxes/{id}/balance/` | Solde de la caisse | — |

### Transactions (`transactions/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/transactions/` | Lister les transactions | `page`, `page_size`, `cash_box`, `school`, `transaction_type`, `status`, `search` |
| POST | `/api/transactions/` | Créer une transaction | — |
| GET | `/api/transactions/{id}/` | Consulter une transaction | — |
| PUT | `/api/transactions/{id}/` | Remplacer une transaction | — |
| PATCH | `/api/transactions/{id}/` | Modifier une transaction | — |
| DELETE | `/api/transactions/{id}/` | Supprimer une transaction | — |
| POST | `/api/transactions/{id}/approve/` | Approuver une sortie | — |
| POST | `/api/transactions/{id}/reject/` | Rejeter une sortie | Raison en body |

### Affectations financières (`allocations/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/allocations/` | Lister les affectations | `page`, `page_size`, `source`, `bucket`, `status`, `school`, `search` |
| POST | `/api/allocations/` | Créer une affectation | — |
| GET | `/api/allocations/{id}/` | Consulter une affectation | — |
| PUT | `/api/allocations/{id}/` | Remplacer une affectation | — |
| PATCH | `/api/allocations/{id}/` | Modifier une affectation | — |
| DELETE | `/api/allocations/{id}/` | Supprimer une affectation | — |

### Clôtures de caisse (`cash-closures/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/cash-closures/` | Lister les clôtures | `page`, `page_size`, `cash_box`, `school_year`, `school`, `search` |
| POST | `/api/cash-closures/` | Créer une clôture | — |
| GET | `/api/cash-closures/{id}/` | Consulter une clôture | — |

### Taux de change (`exchange-rates/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/exchange-rates/` | Lister les taux | `page`, `page_size`, `school`, `search` |
| POST | `/api/exchange-rates/` | Créer un taux | — |
| GET | `/api/exchange-rates/{id}/` | Consulter un taux | — |
| PUT | `/api/exchange-rates/{id}/` | Remplacer un taux | — |
| PATCH | `/api/exchange-rates/{id}/` | Modifier un taux | — |
| DELETE | `/api/exchange-rates/{id}/` | Supprimer un taux | — |

### Catégories de dépenses (`expense-categories/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/expense-categories/` | Lister les catégories | `page`, `page_size`, `school`, `search` |
| POST | `/api/expense-categories/` | Créer une catégorie | — |
| GET | `/api/expense-categories/{id}/` | Consulter une catégorie | — |
| PUT | `/api/expense-categories/{id}/` | Remplacer une catégorie | — |
| PATCH | `/api/expense-categories/{id}/` | Modifier une catégorie | — |
| DELETE | `/api/expense-categories/{id}/` | Supprimer une catégorie | — |

---

## 6. Paie (`payroll/`)

### Contrats de salaire (`salary-contracts/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/salary-contracts/` | Lister les contrats | `page`, `page_size`, `staff`, `school`, `search` |
| POST | `/api/salary-contracts/` | Créer un contrat | — |
| GET | `/api/salary-contracts/{id}/` | Consulter un contrat | — |
| PUT | `/api/salary-contracts/{id}/` | Remplacer un contrat | — |
| PATCH | `/api/salary-contracts/{id}/` | Modifier un contrat | — |
| DELETE | `/api/salary-contracts/{id}/` | Supprimer un contrat | — |

### Fiches de paie (`payslips/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/payslips/` | Lister les fiches | `page`, `page_size`, `staff`, `period`, `school_year`, `school`, `status`, `search` |
| POST | `/api/payslips/` | Créer une fiche | — |
| GET | `/api/payslips/{id}/` | Consulter une fiche | — |
| PUT | `/api/payslips/{id}/` | Remplacer une fiche | — |
| PATCH | `/api/payslips/{id}/` | Modifier une fiche | — |
| DELETE | `/api/payslips/{id}/` | Supprimer une fiche | — |
| POST | `/api/payslips/{id}/approve/` | Approuver une fiche | — |
| POST | `/api/payslips/{id}/reject/` | Rejeter une fiche | — |

### Lignes de paie (`payslip-lines/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/payslip-lines/` | Lister les lignes | `page`, `page_size`, `payslip`, `search` |
| POST | `/api/payslip-lines/` | Créer une ligne | — |
| GET | `/api/payslip-lines/{id}/` | Consulter une ligne | — |
| PUT | `/api/payslip-lines/{id}/` | Remplacer une ligne | — |
| PATCH | `/api/payslip-lines/{id}/` | Modifier une ligne | — |
| DELETE | `/api/payslip-lines/{id}/` | Supprimer une ligne | — |

### Avances de salaire (`salary-advances/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/salary-advances/` | Lister les avances | `page`, `page_size`, `staff`, `school`, `search` |
| POST | `/api/salary-advances/` | Créer une avance | — |
| GET | `/api/salary-advances/{id}/` | Consulter une avance | — |
| PUT | `/api/salary-advances/{id}/` | Remplacer une avance | — |
| PATCH | `/api/salary-advances/{id}/` | Modifier une avance | — |
| DELETE | `/api/salary-advances/{id}/` | Supprimer une avance | — |

---

## 7. SaaS (`saas/`)

### Écoles (`schools/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/schools/` | Lister les écoles | `page`, `page_size`, `active`, `search` |
| POST | `/api/schools/` | Créer une école | — |
| GET | `/api/schools/{id}/` | Consulter une école | — |
| PUT | `/api/schools/{id}/` | Remplacer une école | — |
| PATCH | `/api/schools/{id}/` | Modifier une école | — |
| DELETE | `/api/schools/{id}/` | Supprimer une école | — |
| POST | `/api/schools/{id}/setup/` | Initialiser une école | Sections, année scolaire, propriétaire |
| POST | `/api/schools/{id}/activate/` | Activer une école | — |
| POST | `/api/schools/{id}/deactivate/` | Désactiver une école | — |
| PATCH | `/api/schools/{id}/owner/` | Changer le propriétaire | — |
| DELETE | `/api/schools/{id}/owner/` | Retirer le propriétaire | — |

### Années scolaires (`school-years/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/school-years/` | Lister les années | `page`, `page_size`, `school`, `search` |
| POST | `/api/school-years/` | Créer une année | — |
| GET | `/api/school-years/{id}/` | Consulter une année | — |
| PUT | `/api/school-years/{id}/` | Remplacer une année | — |
| PATCH | `/api/school-years/{id}/` | Modifier une année | — |
| DELETE | `/api/school-years/{id}/` | Supprimer une année | — |
| POST | `/api/school-years/{id}/activate/` | Activer une année | — |
| POST | `/api/school-years/{id}/copy-fee-scales/` | Copier barèmes | `from_year`, `augmentation_pct` |

### Paramètres scolaires (`school-settings/`)

| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/school-settings/` | Lister les paramétrages |
| POST | `/api/school-settings/` | Créer des paramètres |
| GET | `/api/school-settings/{id}/` | Consulter des paramètres |
| PUT | `/api/school-settings/{id}/` | Remplacer des paramètres |
| PATCH | `/api/school-settings/{id}/` | Modifier des paramètres |

### Plans (`plans/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/plans/` | Lister les forfaits | `page`, `page_size`, `search` |
| POST | `/api/plans/` | Créer un forfait | — |
| GET | `/api/plans/{id}/` | Consulter un forfait | — |
| PUT | `/api/plans/{id}/` | Remplacer un forfait | — |
| PATCH | `/api/plans/{id}/` | Modifier un forfait | — |
| DELETE | `/api/plans/{id}/` | Supprimer un forfait | — |

### Abonnements (`subscriptions/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/subscriptions/` | Lister les abonnements | `page`, `page_size`, `plan`, `school`, `search` |
| POST | `/api/subscriptions/` | Créer un abonnement | — |
| GET | `/api/subscriptions/{id}/` | Consulter un abonnement | — |
| PUT | `/api/subscriptions/{id}/` | Remplacer un abonnement | — |
| PATCH | `/api/subscriptions/{id}/` | Modifier un abonnement | — |
| DELETE | `/api/subscriptions/{id}/` | Supprimer un abonnement | — |

### Adhésions aux écoles (`memberships/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/memberships/` | Lister les adhésions | `page`, `page_size`, `school`, `user`, `search` |
| POST | `/api/memberships/` | Créer une adhésion | — |
| GET | `/api/memberships/{id}/` | Consulter une adhésion | — |
| PUT | `/api/memberships/{id}/` | Remplacer une adhésion | — |
| PATCH | `/api/memberships/{id}/` | Modifier une adhésion | — |
| DELETE | `/api/memberships/{id}/` | Supprimer une adhésion | — |

---

## 8. Admin & Dashboard

### Dashboard super administrateur

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/dashboard/super-admin/` | Synthèse plateforme | `school`, `days` |
| GET | `/api/dashboard/super-admin/overview/` | Alias synthèse | `school`, `days` |
| GET | `/api/dashboard/super-admin/schools/` | Détail écoles | `school`, `days` |
| GET | `/api/dashboard/super-admin/users/` | Détail utilisateurs | `school`, `days` |
| GET | `/api/dashboard/super-admin/subscriptions/` | Détail abonnements | `school`, `days` |
| GET | `/api/dashboard/super-admin/activity/` | Audit logs | `school`, `limit` (1-200) |

### Audit

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| GET | `/api/audit/` | Lister les logs | `page`, `page_size`, `user`, `action`, `search` |
| GET | `/api/audit/{id}/` | Consulter un log | — |

---

## 9. Bulks & Sync

### Imports CSV (`bulk/imports/`)

| Méthode | URL | Description | Type |
|---------|-----|-------------|------|
| POST | `/api/bulk/imports/` | Importer données | `multipart/form-data` |
| GET | `/api/bulk/imports/{id}/` | Consulter un import | — |
| POST | `/api/bulk/imports/{id}/preview/` | Aperçu avant commit | — |
| POST | `/api/bulk/imports/{id}/commit/` | Valider l'import | — |
| POST | `/api/bulk/imports/{id}/cancel/` | Annuler l'import | — |

### Synchronisation (`sync/`)

| Méthode | URL | Description | Paramètres |
|---------|-----|-------------|-----------|
| POST | `/api/sync/pull/` | Télécharger les changements | — |
| POST | `/api/sync/push/` | Envoyer les changements | — |

---

## Notes importantes

1. **Authentification :** Inclure `Authorization: Bearer <access_token>` dans les en-têtes
2. **Établissement actif :** Utilisable via `X-School-ID` header ou paramètre `active_school`
3. **Pagination :** `page` et `page_size` disponibles sur toutes les listes
4. **Tri :** `ordering` paramétre (ex: `-created_at`)
5. **Recherche :** `search` paramétre pour la recherche textuelle
6. **Filtres :** Dépendent de la ressource (consultez OpenAPI pour les détails)
7. **Réponses :** Format `application/json` avec schémas définis dans OpenAPI

