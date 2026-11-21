# CGA Scholar: Spécification backend, version 1

Portée: **backend uniquement** (API REST + règles métier + exports Excel). Le rendu PDF est préparé par le frontend à partir des données et de la configuration documentaire exposées par l'API. Le frontend est spécifié séparément et consomme le contrat OpenAPI défini ici.

Sources fusionnées: `specs.md` (vision produit) et le *Cahier des charges CGA Scholar* (contrat avec Complexe Scolaire l'Amitié). En cas de conflit, la décision retenue est indiquée en section 12.

---

## 1. Vision et périmètre

### 1.1 Vision produit
Un ERP de gestion scolaire multi-locataire (SaaS). La version 1 livre trois piliers; les versions suivantes ajoutent des modules, et un **système d'abonnement par fonctionnalité** est le modèle de facturation à long terme. V1 le prépare (section 5.3) mais ne facture personne.

### 1.2 Les trois piliers de V1

1. **Gestion financière**
   - Paiements des élèves (frais de scolarité et autres rubriques), échéances, paiements partiels
   - Autres recettes, dépenses (sorties), versements bancaires
   - Salaires du personnel, avances sur salaire, fiches de paie
   - Suivi du statut de paiement de chaque élève (solvabilité) avec filtres
2. **Listes et affectations**
   - Génération des listes d'élèves par classe, listes d'enseignants et de personnel, et leurs affectations (enseignant ↔ classe/matière)
3. **Suivi de présence et évaluation directe**
   - Présence quotidienne des enseignants par section, avec rapports et statistiques disponibles directement via les vues API et les filtres

### 1.3 Hors périmètre de V1
Notes des élèves et bulletins, emplois du temps, stocks, gestion pédagogique, présences des élèves (les tables peuvent exister mais sont inactives), paiements en ligne, facturation/émission de factures d'abonnement, frontend, logique de synchronisation hors ligne (l'API doit seulement être idempotente et accepter les lignes de présence regroupées).

---

## 2. Pile technologique

| Couche | Choix |
|---|---|
| Langage / framework | Python 3.12, Django 5.x, Django REST Framework |
| Doc API | `drf-spectacular` (OpenAPI 3 + Swagger UI), publié dès le sprint 1 |
| Base de données | **MySQL 8** (cible de production), SQLite pour le développement local et les tests rapides uniquement |
| Auth | JWT (`djangorestframework-simplejwt`: access court + refresh avec rotation/blacklist), hachage de mot de passe Argon2 |
| PDF | Préparé côté frontend (HTML/CSS) à partir des données JSON et de `SchoolSettings` |
| Excel | `openpyxl` (import et export) |
| Code QR | `qrcode` (vérification des reçus, priorité faible) |
| Tâches d'arrière-plan | Celery + Redis, ou cron + commandes de gestion pour V1 (sauvegardes, exports) |
| Filtrage | `django-filter` |
| Tests | `pytest-django`, `factory_boy` |
| Déploiement | Docker, HTTPS, sauvegarde quotidienne chiffrée avec copie hors serveur |

Avertissement SQLite: le verrouillage des lignes (`select_for_update`) est sans effet sur SQLite, les tests de concurrence (numérotation des reçus) doivent donc s'exécuter contre MySQL en CI. Voir section 12.

---

## 3. Structure du projet (applications Django)

```
config/            settings (base, dev, prod), urls, wsgi
apps/
  core/            base models, tenant scoping, permissions, audit, utils (amount in words, numbering)
  accounts/        users, roles, auth, lockout
  tenants/         school (etablissement), subscription plan/feature flags
  academics/       school_year, section, class, calendar (holidays, vacations)
  people/          staff (teachers, admin, support), assignments, students, import/export
  attendance/      teacher attendance sessions and lines, reports
  fees/            fee items, fee scales, installments, student debts, discounts, solvency
  treasury/        cash boxes, transactions, closures, exchange rates
  payroll/         salary contracts, advances, payslips, salary payments
  documents/       printed-piece tracking (duplicata), configuration documentaire
  reports/         dashboard and aggregated report views
```

Les règles métier vivent dans les modules `services.py` (pas dans les vues ni les sérialiseurs). Les vues valident seulement, appellent les services et sérialisent.

---

## 4. Rôles et permissions

| Rôle | Présence | Frais et caisse | Paie | Rapports / tableau de bord |
|---|---|---|---|---|
| Promoteur (Promoteur) | Lecture | Lecture, toutes les caisses; approuver les sorties | Lecture; approuver | Complet |
| Directeur (Directeur) | Lecture; déverrouiller les sessions | Lecture, toutes les caisses; approuver les remises, les annulations, les sorties; fixer les taux de change et les barèmes de frais | Gérer, approuver | Complet |
| Proviseur (Proviseur) | Créer session, pointer, valider | Import et dossiers des élèves | Aucun | Rapports de présence |
| Caissier (Caissier) | Aucun | Propriété seulement (caisse de sa direction): paiements, recettes, sorties, clôture | Aucun | Solde de la propre caisse |
| Comptable (facultatif, V1.1) | Aucun | Lecture de tout | Préparer les fiches de paie | Rapports financiers |
| Admin CGA | Config, support | Config, support, **aucune écriture financière** | Config seulement | Journal d'audit |

Règles:
- Les permissions sont appliquées côté serveur sur chaque route; la matrice ci-dessus est couverte par des tests automatisés.
- Un caissier est lié à exactement une caisse (relation un-à-un), donc à une seule direction; chaque requête financière est filtrée par cette caisse côté serveur. Un même caissier ne peut jamais être rattaché à deux directions.
- L'authentification en libre-service de l'enseignant **n'est pas** dans V1 (voir section 12, question 1).

### 4.1 Implémentation de l'isolation

Le périmètre d'un compte est porté par `saas.UserSchoolMembership` :

| Champ | Usage |
|---|---|
| `user` + `school` | rattachement tenant, unique |
| `direction` | restriction académique optionnelle |
| `cash_box` | restriction opérationnelle du caissier |
| `is_primary` | établissement sélectionné par défaut à la connexion |

Les viewsets filtrent les relations directes et indirectes par établissement.
`cga_admin` et les superutilisateurs peuvent traverser les tenants. Les
champs de workflow (`status`, `approved_by`, `validated_by`, `opened_by`,
`reversal_of`) ne sont pas acceptés dans les écritures ordinaires; les actions
d'approbation, de rejet, de validation et de contre-passation les modifient.

---

## 5. Modèle de données

Toutes les tables portent: `id`, `school_id` (locataire), `created_at`, `created_by`, `updated_at`. Chaque queryset est filtrée par l'école de l'utilisateur authentifié via un manager de base partagé et un mixin de viewset.

### 5.1 Noyau et structure académique

| Entité | Champs clés | Notes |
|---|---|---|
| `school` | legal_name, logo, address, phone, approval_number, active_currencies | En-tête d'impression |
| `user` | username, password_hash, role (nullable), is_active, failed_attempts, locked_until | Le caissier est rattaché à sa caisse |
| `school_year` | label, start, end, is_active | Une seule active par école |
| `section` | code (KINDERGARTEN, PRIMARY, SECONDARY), label | Lie les classes et la caisse |
| `school_class` | section_id, level, option, label | ex. "3e Commerciale et gestion" |
| `calendar_day` | date, type (HOLIDAY, VACATION), label | Jours non ouvrés |

### 5.2 Personnes

| Entité | Champs clés | Notes |
|---|---|---|
| `staff` | last_name, middle_name, first_name, sex, phone, employee_number, staff_type (TEACHER, ADMIN, SUPPORT), section_id (nullable = les deux), hire_date, is_active, photo | Les enseignants sont du personnel de type TEACHER |
| `assignment` | staff_id, class_id, subject (nullable), school_year_id | Unique par (staff, class, subject, year) |
| `student` | student_number, last_name, middle_name, first_name, sex, birth_date, class_id, guardian_name, guardian_phone, is_active | Jamais supprimé si des paiements existent |
| `student_class_history` | student_id, class_id, school_year_id | Transferts et suivi d'année en année |

### 5.3 Socle SaaS et abonnement

| Entité | Champs clés | Notes |
|---|---|---|
| `feature` | code (ATTENDANCE, FEES, TREASURY, PAYROLL, ...), label | |
| `plan` | code, label | Ensemble de fonctionnalités |
| `school_subscription` | school_id, plan_id, starts_on, ends_on, extra_features | |

Une classe de permission `HasFeature("PAYROLL")` contrôle les routes du module. V1 pré-remplit un plan avec les trois piliers activés; aucune logique de facturation.

### 5.4 Présence

| Entité | Champs clés | Notes |
|---|---|---|
| `attendance_session` | section_id, date, status (OPEN, VALIDATED), opened_by, validated_at | Unique (section, date) |
| `attendance_line` | session_id, staff_id, status (PRESENT, ABSENT, LATE), arrival_time, reason | |
| `attendance_correction` | line_id, old_status, new_status, reason, corrected_by | Corrections post-validation uniquement |

### 5.5 Frais

| Entité | Champs clés | Notes |
|---|---|---|
| `fee_item` | label, section_id, is_active | Scolarité, inscription, frais de fonctionnement |
| `fee_scale` | fee_item_id, class_id, school_year_id, amount, currency | |
| `installment` | fee_scale_id, rank, due_date, amount | |
| `student_debt` | student_id, fee_item_id, school_year_id, amount_due, currency, discount_amount, discount_reason, discount_approved_by | Générée à partir du barème |

### 5.6 Trésorerie

| Entité | Champs clés | Notes |
|---|---|---|
| `cash_box` | code, section_id, label | Exactement 2 pour l'école pilote |
| `transaction` | cash_box_id, type, number, date, amount (DECIMAL 14,2), currency, exchange_rate, method, reference, reason, counterparty, student_id, fee_item_id, category_id, payroll_ref (nullable), status, reversal_of_id, idempotency_key, approved_by | **Append-only** |
| `expense_category` | label, section_id | Comprend SALARY, ADVANCE, BANK_FEES, etc. |
| `attachment` | transaction_id, file | Photo/PDF du reçu |
| `cash_closure` | cash_box_id, date, theoretical_balance, counted_balance, gap, par devise | |
| `exchange_rate` | date, source_currency, target_currency, rate, set_by | |

Types de transaction: `STUDENT_PAYMENT`, `OTHER_INCOME`, `EXPENSE`, `BANK_DEPOSIT`, `SALARY_PAYMENT`, `SALARY_ADVANCE`.
Statuts: `PENDING_APPROVAL`, `POSTED`, `REVERSED`, `REJECTED`.
Modes de paiement: `CASH` (prioritaire), `BANK`, `MOBILE_MONEY` (référence obligatoire pour les deux derniers).

### 5.7 Paie

| Entité | Champs clés | Notes |
|---|---|---|
| `salary_contract` | staff_id, base_amount, currency, start_date, end_date | Un actif par membre du personnel |
| `salary_advance` | staff_id, amount, currency, date, transaction_id, recovery_plan (échéances ou fiche de paie suivante entière), remaining | Lié à une sortie de caisse |
| `advance_recovery` | advance_id, payslip_id, amount | |
| `payslip` | staff_id, period (YYYY-MM), gross, deductions, advance_recovered, net, currency, status (DRAFT, APPROVED, PAID), number, transaction_id | Immuable une fois APPROVED |
| `payslip_line` | payslip_id, label, type (EARNING, DEDUCTION), amount | Indemnités, primes, retenues |

### 5.8 Transversal

| Entité | Champs clés | Notes |
|---|---|---|
| `printed_piece` | transaction_id or payslip_id, type, print_count, last_printed_at | Suivi des duplicatas |
| `audit_log` | user, action, entity, entity_id, before, after, ip, timestamp | Jamais modifiable ni supprimable |
| `sequence_counter` | cash_box_id or scope, year, last_value | Numérotation sans trou |

---

## 6. Règles métier

### 6.1 Argent
- Tous les montants sont en `DecimalField(14, 2)`. Jamais de flottants.
- USD et CDF sont stockés et totalisés **séparément**; ils ne sont combinés qu'avec un taux de change explicite.
- Un barème de frais a une devise de référence. Un paiement conserve sa propre devise et le taux de change utilisé (saisi par le Directeur pour la journée), stocké sur la transaction.
- Le solde restant ne peut jamais passer en négatif: un trop-perçu est rejeté, ou affecté à la rubrique de frais suivante (réglage d'école `OVERPAYMENT_POLICY`).

### 6.2 Frais et solvabilité
- À l'ouverture d'une année scolaire, `POST /school-years/{id}/generate-debts` crée un `student_debt` par élève et par rubrique de frais à partir du barème. C'est idempotent (ne duplique jamais).
- Les remises et exonérations exigent un motif et l'approbation du Directeur.
- Statut de solvabilité par élève (calculé, filtrable, et aussi par rubrique de frais):
  - `PAID` (restant = 0)
  - `PARTIAL` (0 < payé < dû)
  - `UNPAID` (payé = 0)
  - Drapeau `OVERDUE` lorsqu'une échéance est arrivée à échéance avec une portion impayée
- Un caissier ne voit et ne encaisse que les élèves de sa propre section.
- L'annulation d'un paiement se fait par **contre-passation** (contre-écriture liée à l'original): motif + approbation du Directeur; le reçu est marqué CANCELLED. Aucune suppression physique.

### 6.3 Trésorerie
- Chaque caisse a sa propre numérotation et ses propres soldes par devise. Format: `REC-P-2026-000123` (reçu), `BIN-` (bon de recette), `BOUT-` (bon de sortie), `PAY-` (fiche de paie), avec la lettre de section et l'année.
- Les numéros sont attribués **à l'intérieur de la même transaction DB** que l'opération, via une ligne de compteur verrouillée (`select_for_update`). Aucun trou, aucun doublon sous requêtes concurrentes.
- Aucune opération ne peut être passée sur la caisse de l'autre section.
- Une sortie ne peut dépasser le solde disponible de cette caisse dans cette devise.
- Les sorties au-dessus d'un seuil configurable restent `PENDING_APPROVAL` jusqu'à ce que le Directeur ou le Promoteur approuve.
- Les transactions passées sont immuables. Une réimpression est permise pour les rôles autorisés et est estampillée DUPLICATA et journalisée.
- Clôture quotidienne (recommandée): le caissier saisit le comptage physique, le système calcule l'écart par rapport au solde théorique.
- Les points d'entrée de paiement acceptent un en-tête `Idempotency-Key`: une nouvelle tentative ou un double clic renvoie le résultat d'origine au lieu de créer un second reçu.

### 6.4 Paie
- Une fiche de paie est générée par membre du personnel et par mois à partir du contrat de salaire actif plus les lignes manuelles (primes, retenues).
- **Avance sur salaire**: enregistrée comme sortie de caisse (type `SALARY_ADVANCE`), approuvée selon la règle de seuil, et crée un `salary_advance` avec un solde restant.
- Lorsque la fiche de paie est générée, les avances en cours sont récupérées selon le plan de récupération: `advance_recovered` est une retenue, ne dépasse jamais le net, et le reliquat non récupéré est reporté au mois suivant.
- Net = brut − retenues − avance récupérée.
- Cycle de la fiche de paie: `DRAFT` → `APPROVED` (Directeur) → `PAID` (crée une transaction `SALARY_PAYMENT` sur la bonne caisse). Les fiches de paie approuvées sont immuables; les corrections passent par une contre-passation.
- Les données de salaire et de fiche de paie ne sont lisibles que par le Directeur, le Promoteur, et le propre dossier du membre du personnel (futur). Les caissiers peuvent passer le paiement mais ne peuvent pas lire la grille salariale.

### 6.5 Présence
- Une session par section par jour, créée en un seul appel, date par défaut aujourd'hui. Pas de session les jours fériés/vacances sauf si un indicateur de contournement est donné.
- À la création, les lignes sont générées pour tout le personnel **actif** de type TEACHER de cette section (un enseignant affecté aux deux sections apparaît dans les deux).
- Point d'entrée groupé « pointer tous présents », puis corrections ligne par ligne. Le retard exige `arrival_time`; l'absence peut avoir un motif (maladie, permission, autre).
- La validation verrouille la session. Ensuite, seul un Directeur peut déverrouiller ou corriger, avec un motif, et chaque changement est journalisé dans `attendance_correction` et le journal d'audit. Un Proviseur ne peut pas supprimer une session validée.
- Taux de présence = (jours présents + jours en retard) ÷ jours de session de la période. Les jours de retard sont aussi rapportés séparément.
- Le personnel inactif n'apparaît pas dans les nouvelles sessions mais reste dans l'historique.
- Le point d'entrée des lignes accepte des mises à jour groupées et idempotentes afin qu'un client puisse rejouer les pointages stockés localement après une coupure réseau.

### 6.6 Listes et affectations
- Liste d'élèves par classe (et par section/année), liste du personnel (par type, section, statut), et liste des affectations (enseignant ↔ classes/matières, par classe ou par enseignant).
- Chaque liste: filtrable et cherchable via l'API, exportable en **Excel** ; le **PDF** est préparé côté frontend.
- Import CSV en masse via `POST /api/bulk/imports/` (`students`, `staff`, `debts`) : aperçu ligne par ligne, correction, puis commit partiel transactionnel avec rapport d'erreurs. Des exemples importables sont fournis dans `docs/examples/csv/`. Cible: 500 élèves en moins de 30 secondes.

---

## 7. API (`/api`)

Conventions: JSON UTF-8, dates ISO 8601, pagination avec `page` et `page_size`, erreurs sous la forme `{detail}` ou `{champ: [...]}`, OpenAPI à `/api/docs`. Tous les points d'entrée de liste prennent en charge les filtres `django-filter`, `search` et `ordering`.

### Auth et utilisateurs
`POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /me`
`CRUD /users`, `POST /users/{id}/reset-password` (admin)

### Paramètres
`/school`, `/school-years`, `/sections`, `/classes`, `/calendar`, `/exchange-rates`, `/expense-categories`, `/settings` (seuils, politique de trop-perçu)

### Personnes
`CRUD /staff`, `CRUD /staff/{id}/assignments`, `GET /assignments?class=&teacher=&year=`
`CRUD /students`, `POST /bulk/imports` avec `kind=students`
`GET /lists/students?class=&section=&year=` (+ `.xlsx` ; PDF préparé côté frontend)
`GET /lists/staff?type=&section=&active=` (+ `.xlsx` ; PDF préparé côté frontend)

### Présence
`POST /attendance/sessions`, `GET /attendance/sessions/{id}`
`PUT /attendance/sessions/{id}/lines` (groupé), `POST /attendance/sessions/{id}/mark-all-present`
`POST /attendance/sessions/{id}/validate`, `POST /attendance/sessions/{id}/unlock` (Directeur)
`GET /reports/attendance?staff=&class=&section=&from=&to=&group_by=week|month|year`

### Frais
`CRUD /fee-items`, `CRUD /fee-scales`, `POST /school-years/{id}/generate-debts`
`POST /debts/{id}/discount` (+ approbation)
`GET /students/{id}/situation`
`GET /reports/solvency?class=&status=&fee_item=&from=&to=`, `GET /reports/unpaid` (PDF préparé côté frontend)

### Trésorerie
`POST /cash-boxes/{id}/transactions` (en-tête `Idempotency-Key`)
`GET /cash-boxes/{id}/journal?from=&to=&type=&currency=`
`POST /transactions/{id}/approve`, `POST /transactions/{id}/reverse`
`POST /cash-boxes/{id}/closure`
`GET /cash-boxes/{id}/balance-sheet?period=`, `GET /reports/balance-sheet/consolidated` (direction)

### Paie
`CRUD /salary-contracts`
`POST /salary-advances`, `GET /salary-advances?staff=&status=`
`POST /payslips/generate?period=YYYY-MM`, `GET /payslips?staff=&period=&status=`
`POST /payslips/{id}/approve`, `POST /payslips/{id}/pay`

### Documents (mise en forme côté frontend)
Le backend expose les données et `SchoolSettings` ; le frontend prépare reçus, bons, fiches de paie et rapports. Les réimpressions sont estampillées DUPLICATA côté client.

Formats et identité visuelle : chaque école configure `paper_size` (`A4`,
`A5`, `THERMAL_58`, `THERMAL_80` ou `CUSTOM`), ses dimensions en millimètres,
l'affichage du logo, un en-tête et un pied de page via `SchoolSettings`.

### Tableau de bord et audit
`GET /dashboard?section=&period=` (facturation, taux de recouvrement, décomptes de solvabilité par classe, soldes de caisse par devise, taux de présence, personnel le plus absent)
`GET /audit` (admin, promoteur)

---

## 8. Documents imprimés (mise en forme côté frontend)

| Document | Format | Contenu essentiel |
|---|---|---|
| Reçu de paiement | A5 (ticket 80 mm facultatif) | En-tête et logo, numéro, date, élève et classe, motif, montant en chiffres **et en mots français**, solde restant, caissier, zone cachet/signature, QR (facultatif) |
| Bon de recette | A5 | Numéro, date, payeur, motif, montant (chiffres et mots), caisse, signature |
| Bon de sortie | A5 | Numéro, date, bénéficiaire, motif, montant, caisse, signatures du caissier, du bénéficiaire, de l'approbateur |
| Fiche de paie | A5/A4 | Employé, période, gains, retenues, avance récupérée, net (chiffres et mots), signatures |
| Feuille de présence quotidienne | A4 | Section, date, enseignants avec statut, signature du proviseur |
| Rapport de présence périodique | A4 | Période, par enseignant: présent/absent/retard/taux |
| Liste de solvabilité / impayés | A4 | Par classe: dû, payé, restant, statut, totaux |
| Journal de caisse et bilan | A4 | Période, opérations, soldes d'ouverture/clôture par devise |
| Listes d'élèves, de personnel et d'affectations | A4 | Liste filtrée |

Exigences:
- En-tête configurable par école; "DUPLICATA" sur les réimpressions; "ANNULÉ" sur les pièces contre-passées.
- Fonction montant en mots en français, correcte pour les deux devises ("mille deux cent cinquante dollars américains", "cent mille francs congolais"), avec des tests unitaires obligatoires (y compris 0, 1, 21, 71, 80, 81, 91, 100, 200, 1 000, 1 000 000 et les centimes).
- La langue de l'interface et les pièces imprimées sont en français; dates JJ/MM/AAAA.
- Génération d'un reçu en moins de 2 secondes.

---

## 9. Exigences non fonctionnelles

| Domaine | Exigence |
|---|---|
| Authentification | Mots de passe de min. 8 caractères, Argon2, verrouillage après 5 échecs, expiration de session après 30 min d'inactivité (jeton d'accès court), réinitialisation par l'admin |
| Autorisation | Contrôles côté serveur sur chaque route; matrice de rôles couverte par des tests automatisés |
| Multi-locataire | Filtre de locataire appliqué dans un manager de base; les tests prouvent que l'école A ne peut pas lire l'école B |
| Audit | Journaux pour connexion, validation, contre-passation, réimpression, déverrouillage, modifications de barème de frais et de taux de change, remises, approbations de paie; jamais modifiables |
| Intégrité | Transactions append-only; transactions DB autour de la numérotation et des vérifications de solde; contraintes DB pour l'unicité (session par section/jour, numéros de reçu) |
| Sécurité | HTTPS uniquement, aucun secret dans la source (variables d'env), sauvegardes chiffrées |
| Sauvegarde | Sauvegarde automatique quotidienne, copie hors serveur, restauration testée avant la mise en production puis trimestrielle; perte de données maximale 24 h |
| Performance | Points d'entrée de liste principaux < 1 s de temps serveur; dimensionné pour 2 000 élèves et 100 membres du personnel par école; charges utiles légères (clients 3G lents) |
| Disponibilité | Cible 99 % hors pannes réseau/électricité côté école |
| Protection des données | Données personnelles au strict nécessaire; examen juridique des règles sur les données numériques en RDC |
| Documentation | OpenAPI toujours à jour, guide d'installation, court guide d'utilisation de l'API |

---

## 10. Tests et critères d'acceptation

Tests automatisés obligatoires:
- Montant en mots (les deux devises, cas limites)
- Calcul de solvabilité et idempotence de la génération de dettes
- Calcul du taux de présence
- Calcul du net de fiche de paie et récupération d'avance (y compris le report)
- Numérotation des reçus: **aucun trou et aucun doublon** sur 100 paiements simultanés de deux caissiers (exécuté sur MySQL)
- Matrice des permissions, isolation des caisses (un caissier n'accède qu'à la caisse de sa direction), isolation des locataires
- Comportement d'Idempotency-Key
- Immuabilité: aucune mise à jour ni suppression sur les transactions passées, les sessions validées, les fiches de paie approuvées

Recette:
1. Un caissier ne peut voir ni modifier que la caisse de sa direction; un même caissier ne peut jamais être rattaché à deux directions.
2. Un paiement partiel puis le solde fait passer un élève de PARTIAL à PAID, et le reçu affiche le bon montant en mots pour les deux devises.
3. La numérotation des reçus n'a aucun trou après 100 paiements concurrents.
4. Une session de présence validée ne peut pas être modifiée par le Proviseur; la correction du Directeur est journalisée.
5. L'import de 500 élèves se termine en moins de 30 s avec un rapport d'erreur lisible.
6. Les totaux du tableau de bord correspondent au bilan de chaque caisse et au rapport de recouvrement.
7. Une avance sur salaire est récupérée correctement sur les fiches de paie, et le net n'est jamais négatif.
8. Une sauvegarde est restaurée avec succès sur un serveur propre.

---

## 11. Plan de livraison du backend

| Phase | Contenu | Livrable |
|---|---|---|
| 1 | Mise en place du projet, Docker, CI, socle multi-locataire, auth et rôles, journal d'audit, école/année/section/classe/calendrier, OpenAPI | Squelette d'API documenté |
| 2 | Personnel, affectations, élèves, import Excel, listes + export Excel (PDF côté frontend) | Pilier 2 complet |
| 3 | Sessions de présence, lignes, validation/déverrouillage, rapports | Pilier 3 complet |
| 4 | Rubriques de frais, barèmes, dettes, solvabilité, caisses, transactions, numérotation, reçus, contre-passation, clôture | Finances élèves opérationnelles |
| 5 | Autres recettes, dépenses, seuils, journal, bilans, tableau de bord | Trésorerie complète |
| 6 | Contrats de salaire, avances, fiches de paie, paiements de salaire, fiche de paie (PDF côté frontend) | Pilier 1 complet |
| 7 | Squelette de feature-flags, durcissement, tests de charge et de concurrence, test de sauvegarde/restauration, docs | Candidat à la release |

À couper en premier si le temps est court: code QR, clôture quotidienne, pièces jointes, format de ticket 80 mm.

---

## 12. Décisions prises et questions ouvertes

**Décisions appliquées dans ce document (à changer si elles sont erronées):**
- **Base de données**: le fichier de vision dit « MySQL » et « SQLite en production »; le contrat dit PostgreSQL. Cette spécification utilise **MySQL 8 en production**, SQLite pour le développement uniquement, car SQLite n'est pas sûr pour une numérotation des reçus concurrente et sans trou. Si SQLite en production est une contrainte impérative (ex. installation hors ligne mono-école), la numérotation doit utiliser une file à écrivain unique et le critère des 100 paiements concurrents doit être re-validé.
- **Pile**: le contrat propose Puppeteer/BullMQ (Node). Le rendu PDF est finalement préparé par le frontend ; Celery/cron reste réservé aux tâches d'arrière-plan.
- **La paie** est dans V1 (fichier de vision) alors que le contrat exclut la « paie ». Un avenant écrit et un devis séparé sont nécessaires avec le client.
- **Les paiements** sont d'abord en espèces; la banque et le mobile money sont pris en charge mais exigent une référence.

**Questions ouvertes:**
1. Qui saisit la présence des enseignants? Le fichier de vision dit que l'enseignant la saisit; le contrat dit que c'est le Proviseur. V1 implémente la saisie par le Proviseur. L'auto-déclaration de l'enseignant (propre login, validée par le Proviseur) pourrait être ajoutée en V1.1.
2. La structure de sections de l'école pilote est-elle fixée à primaire/secondaire (2 caisses), la maternelle étant facturée au primaire?
3. Détails de la paie: seulement un salaire mensuel fixe, ou un paiement horaire/par classe pour les enseignants à temps partiel? Quelles retenues (impôts, cotisations sociales) sont requises, le cas échéant?
4. Avances sur salaire: montant maximal (ex. % du salaire), politique de récupération par défaut?
5. Politique de trop-perçu: rejeter ou affecter à la rubrique de frais suivante?
6. Valeurs des seuils d'approbation des sorties par devise.
7. Quels membres du personnel peuvent lire les données de salaire en dehors du Directeur et du Promoteur?
8. Validation juridique des obligations de protection des données en RDC.

---

## 13. Contrat API livré — isolation et changement d'année

Routes disponibles :

| Méthode | Route | Règle |
|---|---|---|
| GET | `/api/me/` | Retourne les établissements, directions et caisses du compte |
| POST | `/api/schools/{id}/setup/` | Initialisation atomique, `cga_admin` uniquement |
| POST | `/api/school-years/{id}/activate/` | Active l'année et désactive l'ancienne |
| POST | `/api/school-years/{id}/copy-fee-scales/` | Copie les barèmes avec `from_year` et `augmentation_pct` |
| GET | `/api/debts/?student=&outstanding=true` | Impayés de toutes les années |
| GET | `/api/cash-boxes/{id}/journal/?school_year=` | Journal limité aux dates de l'année |
| POST | `/api/transactions/{id}/reject/` | Rejet motivé d'une sortie en attente |

Une année dont `end_date` est passée est en lecture seule pour les inscriptions,
les présences, les barèmes et les dettes. L'unicité de l'inscription est
conditionnelle : un élève ne peut avoir qu'une inscription ouverte par année,
mais les transferts clôturés restent conservés.

Les réponses paginées acceptent `page_size` avec un plafond de 100. Les actions
de workflow écrivent dans `AuditLog`, qui est immuable et filtré par
établissement. En production, `DJANGO_DEBUG=False` est la valeur par défaut et
`DJANGO_ALLOWED_HOSTS` doit être explicitement configuré.
