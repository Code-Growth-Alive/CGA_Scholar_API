# CGA Scholar: Backend Specification, Version 1

Scope: **backend only** (REST API + business rules + PDF/Excel generation). Frontend is specified separately and consumes the OpenAPI contract defined here.

Sources merged: `specs.md` (product vision) and the *Cahier des charges CGA Scholar* (contract with Complexe Scolaire l'Amitié). Where they conflict, the decision taken is stated in section 12.

---

## 1. Vision and scope

### 1.1 Product vision
A multi-tenant (SaaS) school management ERP. Version 1 delivers three pillars; later versions add modules, and a **feature-based subscription system** is the long-term billing model. V1 prepares for it (section 5.3) but does not bill anyone.

### 1.2 The three pillars of V1

1. **Financial management**
   - Student payments (tuition and other fees), installments, partial payments
   - Other income, expenses (outcomes), bank deposits
   - Staff salaries, salary advances, payslips
   - Tracking of each student's payment status (solvency) with filters
2. **Lists and assignments**
   - Generation of student lists per class, teacher and staff lists, and their assignments (teacher ↔ class/subject)
3. **Attendance tracking and direct evaluation**
   - Daily teacher attendance per section, with reports and statistics available directly through API views and filters

### 1.3 Out of scope for V1
Student grades and report cards, timetables, stock, pedagogical management, student attendance (tables may exist but are inactive), online payments, subscription billing/invoicing, frontend, offline sync logic (the API only needs to be idempotent and accept batched attendance lines).

---

## 2. Technology stack

| Layer | Choice |
|---|---|
| Language / framework | Python 3.12, Django 5.x, Django REST Framework |
| API docs | `drf-spectacular` (OpenAPI 3 + Swagger UI), published from sprint 1 |
| Database | **MySQL 8** (production target), SQLite for local development and fast tests only |
| Auth | JWT (`djangorestframework-simplejwt`: short access + refresh with rotation/blacklist), Argon2 password hashing |
| PDF | WeasyPrint (HTML/CSS → PDF) so rendering is identical on any machine |
| Excel | `openpyxl` (import and export) |
| QR code | `qrcode` (receipt verification, low priority) |
| Background jobs | Celery + Redis, or cron + management commands for V1 (backups, exports) |
| Filtering | `django-filter` |
| Tests | `pytest-django`, `factory_boy` |
| Deployment | Docker, HTTPS, daily encrypted backup with off-server copy |

SQLite caveat: row locking (`select_for_update`) is a no-op on SQLite, so concurrency tests (receipt numbering) must run against MySQL in CI. See section 12.

---

## 3. Project structure (Django apps)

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
  documents/       PDF generation, printed-piece tracking (duplicata)
  reports/         dashboard and aggregated report views
```

Business rules live in `services.py` modules (not in views or serializers). Views only validate, call services, and serialize.

---

## 4. Roles and permissions

| Role | Attendance | Fees and cash | Payroll | Reports / dashboard |
|---|---|---|---|---|
| Promoter (Promoteur) | Read | Read, all boxes; approve outflows | Read; approve | Full |
| Director (Directeur) | Read; unlock sessions | Read, all boxes; approve discounts, cancellations, outflows; set exchange rates and fee scales | Manage, approve | Full |
| Supervisor (Proviseur) | Create session, mark, validate | Student import and records | None | Attendance reports |
| Cashier, primary | None | Own box only (primary): payments, income, outflows, closure | None | Own box balance |
| Cashier, secondary | None | Own box only (secondary) | None | Own box balance |
| Accountant (optional, V1.1) | None | Read all | Prepare payslips | Financial reports |
| CGA admin | Config, support | Config, support, **no financial entry** | Config only | Audit log |

Rules:
- Permissions are enforced server-side on every route; the matrix above is covered by automated tests.
- A cashier is bound to exactly one cash box; every financial query is filtered by that box server-side. A primary cashier requesting the secondary box gets **403**.
- Teacher self-service login is **not** in V1 (see section 12, question 1).

---

## 5. Data model

All tables carry: `id`, `school_id` (tenant), `created_at`, `created_by`, `updated_at`. Every queryset is filtered by the authenticated user's school through a shared base manager and viewset mixin.

### 5.1 Core and academic structure

| Entity | Key fields | Notes |
|---|---|---|
| `school` | legal_name, logo, address, phone, approval_number, active_currencies | Print header |
| `user` | username, password_hash, role, cash_box_id (nullable), is_active, failed_attempts, locked_until | |
| `school_year` | label, start, end, is_active | Only one active per school |
| `section` | code (KINDERGARTEN, PRIMARY, SECONDARY), label | Links classes and cash box |
| `school_class` | section_id, level, option, label | e.g. "3e Commerciale et gestion" |
| `calendar_day` | date, type (HOLIDAY, VACATION), label | Non-working days |

### 5.2 People

| Entity | Key fields | Notes |
|---|---|---|
| `staff` | last_name, middle_name, first_name, sex, phone, employee_number, staff_type (TEACHER, ADMIN, SUPPORT), section_id (nullable = both), hire_date, is_active, photo | Teachers are staff with type TEACHER |
| `assignment` | staff_id, class_id, subject (nullable), school_year_id | Unique per (staff, class, subject, year) |
| `student` | student_number, last_name, middle_name, first_name, sex, birth_date, class_id, guardian_name, guardian_phone, is_active | Never deleted if payments exist |
| `student_class_history` | student_id, class_id, school_year_id | Transfers and year-to-year tracking |

### 5.3 SaaS and subscription groundwork

| Entity | Key fields | Notes |
|---|---|---|
| `feature` | code (ATTENDANCE, FEES, TREASURY, PAYROLL, ...), label | |
| `plan` | code, label | Set of features |
| `school_subscription` | school_id, plan_id, starts_on, ends_on, extra_features | |

A `HasFeature("PAYROLL")` permission class gates module routes. V1 seeds one plan with all three pillars enabled; no billing logic.

### 5.4 Attendance

| Entity | Key fields | Notes |
|---|---|---|
| `attendance_session` | section_id, date, status (OPEN, VALIDATED), opened_by, validated_at | Unique (section, date) |
| `attendance_line` | session_id, staff_id, status (PRESENT, ABSENT, LATE), arrival_time, reason | |
| `attendance_correction` | line_id, old_status, new_status, reason, corrected_by | Post-validation corrections only |

### 5.5 Fees

| Entity | Key fields | Notes |
|---|---|---|
| `fee_item` | label, section_id, is_active | Tuition, registration, operating fees |
| `fee_scale` | fee_item_id, class_id, school_year_id, amount, currency | |
| `installment` | fee_scale_id, rank, due_date, amount | |
| `student_debt` | student_id, fee_item_id, school_year_id, amount_due, currency, discount_amount, discount_reason, discount_approved_by | Generated from the scale |

### 5.6 Treasury

| Entity | Key fields | Notes |
|---|---|---|
| `cash_box` | code, section_id, label | Exactly 2 for the pilot school |
| `transaction` | cash_box_id, type, number, date, amount (DECIMAL 14,2), currency, exchange_rate, method, reference, reason, counterparty, student_id, fee_item_id, category_id, payroll_ref (nullable), status, reversal_of_id, idempotency_key, approved_by | **Append-only** |
| `expense_category` | label, section_id | Includes SALARY, ADVANCE, BANK_FEES, etc. |
| `attachment` | transaction_id, file | Receipt photo/PDF |
| `cash_closure` | cash_box_id, date, theoretical_balance, counted_balance, gap, per currency | |
| `exchange_rate` | date, source_currency, target_currency, rate, set_by | |

Transaction types: `STUDENT_PAYMENT`, `OTHER_INCOME`, `EXPENSE`, `BANK_DEPOSIT`, `SALARY_PAYMENT`, `SALARY_ADVANCE`.
Statuses: `PENDING_APPROVAL`, `POSTED`, `REVERSED`, `REJECTED`.
Payment methods: `CASH` (priority), `BANK`, `MOBILE_MONEY` (reference mandatory for the last two).

### 5.7 Payroll

| Entity | Key fields | Notes |
|---|---|---|
| `salary_contract` | staff_id, base_amount, currency, start_date, end_date | One active per staff |
| `salary_advance` | staff_id, amount, currency, date, transaction_id, recovery_plan (installments or full next payslip), remaining | Linked to a cash outflow |
| `advance_recovery` | advance_id, payslip_id, amount | |
| `payslip` | staff_id, period (YYYY-MM), gross, deductions, advance_recovered, net, currency, status (DRAFT, APPROVED, PAID), number, transaction_id | Immutable once APPROVED |
| `payslip_line` | payslip_id, label, type (EARNING, DEDUCTION), amount | Allowances, bonuses, deductions |

### 5.8 Cross-cutting

| Entity | Key fields | Notes |
|---|---|---|
| `printed_piece` | transaction_id or payslip_id, type, print_count, last_printed_at | Duplicata tracking |
| `audit_log` | user, action, entity, entity_id, before, after, ip, timestamp | Never editable or deletable |
| `sequence_counter` | cash_box_id or scope, year, last_value | Gap-free numbering |

---

## 6. Business rules

### 6.1 Money
- All amounts are `DecimalField(14, 2)`. Never floats.
- USD and CDF are stored and totalled **separately**; they are only combined with an explicit exchange rate.
- A fee scale has a reference currency. A payment keeps its own currency and the exchange rate used (entered by the Director for the day), stored on the transaction.
- Remaining balance can never go negative: an overpayment is rejected, or allocated to the next fee item (school setting `OVERPAYMENT_POLICY`).

### 6.2 Fees and solvency
- On opening a school year, `POST /school-years/{id}/generate-debts` creates one `student_debt` per student per fee item from the scale. It is idempotent (never duplicates).
- Discounts and exemptions require a reason and Director approval.
- Solvency status per student (computed, filterable, and also per fee item):
  - `PAID` (remaining = 0)
  - `PARTIAL` (0 < paid < due)
  - `UNPAID` (paid = 0)
  - `OVERDUE` flag when an installment due date has passed with an unpaid portion
- A cashier only sees and charges students of their own section.
- Payment cancellation is by **reversal** (counter-entry linked to the original): reason + Director approval; the receipt is marked CANCELLED. No physical deletion.

### 6.3 Treasury
- Each cash box has its own numbering and its own balances per currency. Format: `REC-P-2026-000123` (receipt), `BIN-` (income voucher), `BOUT-` (outflow voucher), `PAY-` (payslip), with section letter and year.
- Numbers are allocated **inside the same DB transaction** as the operation, using a locked counter row (`select_for_update`). No gap, no duplicate under concurrent requests.
- No operation can be posted on the other section's box.
- An outflow cannot exceed the available balance of that box in that currency.
- Outflows above a configurable threshold stay `PENDING_APPROVAL` until the Director or Promoter approves.
- Posted transactions are immutable. A reprint is allowed for authorized roles and is stamped DUPLICATA and logged.
- Daily closure (recommended): cashier enters the physical count, system computes the gap vs. theoretical balance.
- Payment endpoints accept an `Idempotency-Key` header: a retry or double click returns the original result instead of creating a second receipt.

### 6.4 Payroll
- A payslip is generated per staff member per month from the active salary contract plus manual lines (bonuses, deductions).
- **Salary advance**: recorded as a cash outflow (type `SALARY_ADVANCE`), approved per the threshold rule, and creates a `salary_advance` with a remaining balance.
- When the payslip is generated, outstanding advances are recovered according to the recovery plan: `advance_recovered` is a deduction, never exceeds net pay, and the unrecovered remainder carries to the next month.
- Net pay = gross − deductions − advance recovered.
- Payslip workflow: `DRAFT` → `APPROVED` (Director) → `PAID` (creates a `SALARY_PAYMENT` transaction on the correct cash box). Approved payslips are immutable; corrections go through a reversal.
- Salary and payslip data is readable only by Director, Promoter, and the staff member's own record (future). Cashiers can post the payment but cannot read the salary grid.

### 6.5 Attendance
- One session per section per day, created in one call, date defaults to today. No session on holidays/vacations unless an override flag is given.
- On creation, lines are generated for all **active** staff of type TEACHER in that section (a teacher assigned to both sections appears in both).
- Bulk endpoint "mark all present", then per-line corrections. Late requires `arrival_time`; absent may have a reason (illness, permission, other).
- Validating locks the session. After that, only a Director can unlock or correct, with a reason, and every change is logged in `attendance_correction` and the audit log. A Supervisor cannot delete a validated session.
- Attendance rate = (days present + days late) ÷ session days in the period. Late days are also reported separately.
- Inactive staff do not appear in new sessions but remain in history.
- The lines endpoint accepts batched, idempotent updates so a client can replay locally stored ticks after a network drop.

### 6.6 Lists and assignments
- Student list per class (and per section/year), staff list (by type, section, status), and assignment list (teacher ↔ classes/subjects, per class or per teacher).
- Every list: filterable and searchable via API, exportable to **PDF** and **Excel**.
- Student import from the Excel template: validated as a whole, **all-or-nothing** (no silent partial import), with a line-by-line error report. Target: 500 students in under 30 seconds.

---

## 7. API (`/api/v1`)

Conventions: JSON UTF-8, ISO 8601 dates, pagination with `page` and `page_size`, errors as `{code, message, fields}`, OpenAPI at `/api/v1/docs`. All list endpoints support `django-filter` filters, `search`, and `ordering`.

### Auth and users
`POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /me`
`CRUD /users`, `POST /users/{id}/reset-password` (admin)

### Settings
`/school`, `/school-years`, `/sections`, `/classes`, `/calendar`, `/exchange-rates`, `/expense-categories`, `/settings` (thresholds, overpayment policy)

### People
`CRUD /staff`, `CRUD /staff/{id}/assignments`, `GET /assignments?class=&teacher=&year=`
`CRUD /students`, `POST /students/import`, `GET /students/import-template`
`GET /lists/students?class=&section=&year=` (+ `.pdf`, `.xlsx`)
`GET /lists/staff?type=&section=&active=` (+ `.pdf`, `.xlsx`)

### Attendance
`POST /attendance/sessions`, `GET /attendance/sessions/{id}`
`PUT /attendance/sessions/{id}/lines` (batch), `POST /attendance/sessions/{id}/mark-all-present`
`POST /attendance/sessions/{id}/validate`, `POST /attendance/sessions/{id}/unlock` (Director)
`GET /reports/attendance?staff=&class=&section=&from=&to=&group_by=week|month|year`

### Fees
`CRUD /fee-items`, `CRUD /fee-scales`, `POST /school-years/{id}/generate-debts`
`POST /debts/{id}/discount` (+ approval)
`GET /students/{id}/situation`
`GET /reports/solvency?class=&status=&fee_item=&from=&to=`, `GET /reports/unpaid` (+ `.pdf`)

### Treasury
`POST /cash-boxes/{id}/transactions` (header `Idempotency-Key`)
`GET /cash-boxes/{id}/journal?from=&to=&type=&currency=`
`POST /transactions/{id}/approve`, `POST /transactions/{id}/reverse`
`POST /cash-boxes/{id}/closure`
`GET /cash-boxes/{id}/balance-sheet?period=`, `GET /reports/balance-sheet/consolidated` (direction)

### Payroll
`CRUD /salary-contracts`
`POST /salary-advances`, `GET /salary-advances?staff=&status=`
`POST /payslips/generate?period=YYYY-MM`, `GET /payslips?staff=&period=&status=`
`POST /payslips/{id}/approve`, `POST /payslips/{id}/pay`

### Documents (PDF, server-generated)
`GET /transactions/{id}/receipt.pdf`, `/voucher.pdf`, `GET /payslips/{id}/payslip.pdf`, `GET /reports/{type}.pdf` (reprints stamped DUPLICATA)

### Dashboard and audit
`GET /dashboard?section=&period=` (billing, collection rate, solvency counts per class, cash balances per currency, attendance rate, most absent staff)
`GET /audit` (admin, promoter)

---

## 8. Printed documents (server-side PDF)

| Document | Format | Essential content |
|---|---|---|
| Payment receipt | A5 (80 mm ticket optional) | Header and logo, number, date, student and class, reason, amount in digits **and French words**, remaining balance, cashier, stamp/signature area, QR (optional) |
| Income voucher | A5 | Number, date, payer, reason, amount (digits and words), cash box, signature |
| Outflow voucher | A5 | Number, date, beneficiary, reason, amount, cash box, signatures of cashier, beneficiary, approver |
| Payslip | A5/A4 | Employee, period, earnings, deductions, advance recovered, net (digits and words), signatures |
| Daily attendance sheet | A4 | Section, date, teachers with status, supervisor signature |
| Periodic attendance report | A4 | Period, per-teacher present/absent/late/rate |
| Solvency / unpaid list | A4 | Per class: due, paid, remaining, status, totals |
| Cash journal and balance sheet | A4 | Period, operations, opening/closing balances per currency |
| Student, staff, and assignment lists | A4 | Filtered list |

Requirements:
- Configurable header per school; "DUPLICATA" on reprints; "ANNULÉ" on reversed pieces.
- Amount-in-words function in French, correct for both currencies ("mille deux cent cinquante dollars américains", "cent mille francs congolais"), with mandatory unit tests (including 0, 1, 21, 71, 80, 81, 91, 100, 200, 1 000, 1 000 000 and cents).
- Interface language and printed pieces are in French; dates DD/MM/YYYY.
- Receipt generation under 2 seconds.

---

## 9. Non-functional requirements

| Area | Requirement |
|---|---|
| Authentication | Min. 8-char passwords, Argon2, lockout after 5 failures, session expiry after 30 min inactivity (short access token), admin-driven reset |
| Authorization | Server-side checks on every route; role matrix covered by automated tests |
| Multi-tenancy | Tenant filter enforced in a base manager; tests prove school A cannot read school B |
| Audit | Logs for login, validation, reversal, reprint, unlock, fee scale and exchange rate changes, discounts, payroll approvals; never editable |
| Integrity | Append-only transactions; DB transactions around numbering and balance checks; DB constraints for uniqueness (session per section/day, receipt numbers) |
| Security | HTTPS only, no secrets in source (env variables), encrypted backups |
| Backup | Daily automatic backup, off-server copy, restore tested before go-live then quarterly; max data loss 24 h |
| Performance | Main list endpoints < 1 s server time; sized for 2 000 students and 100 staff per school; lightweight payloads (slow 3G clients) |
| Availability | Target 99 % excluding school-side network/power outages |
| Data protection | Minimum necessary personal data; legal review of DRC digital data rules |
| Documentation | Always-current OpenAPI, installation guide, short API usage guide |

---

## 10. Testing and acceptance criteria

Mandatory automated tests:
- Amount in words (both currencies, edge cases)
- Solvency calculation and fee generation idempotency
- Attendance rate calculation
- Payslip net calculation and advance recovery (including carry-over)
- Receipt numbering: **no gap and no duplicate** across 100 simultaneous payments from two cashiers (run on MySQL)
- Permissions matrix, cash box isolation (primary cashier → 403 on secondary box), tenant isolation
- Idempotency-Key behaviour
- Immutability: no update or delete on posted transactions, validated sessions, approved payslips

Acceptance (recette):
1. Primary cashier cannot see or modify anything in the secondary box, and vice versa.
2. A partial payment then the balance moves a student from PARTIAL to PAID, and the receipt shows the correct amount in words for both currencies.
3. Receipt numbering has no gap after 100 concurrent payments.
4. A validated attendance session cannot be edited by the Supervisor; the Director's correction is logged.
5. Import of 500 students completes in under 30 s with a readable error report.
6. Dashboard totals match each cash box balance sheet and the collection report.
7. A salary advance is recovered correctly across payslips, and net pay is never negative.
8. A backup is restored successfully on a clean server.

---

## 11. Backend delivery plan

| Phase | Content | Deliverable |
|---|---|---|
| 1 | Project setup, Docker, CI, tenancy base, auth and roles, audit log, school/year/section/class/calendar, OpenAPI | Documented API skeleton |
| 2 | Staff, assignments, students, Excel import, lists + PDF/Excel export | Pillar 2 complete |
| 3 | Attendance sessions, lines, validation/unlock, reports | Pillar 3 complete |
| 4 | Fee items, scales, debts, solvency, cash boxes, transactions, numbering, receipts, reversal, closure | Student finance operational |
| 5 | Other income, expenses, thresholds, journal, balance sheets, dashboard | Treasury complete |
| 6 | Salary contracts, advances, payslips, salary payments, payslip PDF | Pillar 1 complete |
| 7 | Feature-flag skeleton, hardening, load and concurrency tests, backup/restore test, docs | Release candidate |

Cut first if time is short: QR code, daily closure, attachments, 80 mm ticket format.

---

## 12. Decisions taken and open questions

**Decisions applied in this document (change them if wrong):**
- **Database**: the vision file says "MySQL" and "SQLite in production"; the contract says PostgreSQL. This spec uses **MySQL 8 in production**, SQLite for development only, because SQLite is unsafe for concurrent, gap-free receipt numbering. If SQLite in production is a hard constraint (e.g. single-school offline install), numbering must use a single-writer queue and the 100-concurrent-payments criterion must be re-validated.
- **Stack**: the contract proposes Puppeteer/BullMQ (Node). Replaced by WeasyPrint and Celery/cron to stay fully Python.
- **Payroll** is in V1 (vision file) although the contract excludes "paie". A written amendment and separate quote are required with the client.
- **Payments** are cash-first; bank and mobile money are supported but require a reference.

**Open questions:**
1. Who encodes teacher attendance? The vision file says the teacher encodes it; the contract says the Supervisor does. V1 implements Supervisor entry. Teacher self-declaration (own login, validated by Supervisor) could be added in V1.1.
2. Is the pilot school's section structure fixed at primary/secondary (2 boxes), with kindergarten billed to primary?
3. Payroll details: fixed monthly salary only, or hourly/per-class pay for part-time teachers? Which deductions (taxes, social contributions) are required, if any?
4. Salary advances: maximum amount (e.g. % of salary), recovery policy default?
5. Overpayment policy: reject or allocate to the next fee item?
6. Outflow approval threshold values per currency.
7. Which staff may read salary data besides Director and Promoter?
8. Legal validation of data-protection obligations in the DRC.