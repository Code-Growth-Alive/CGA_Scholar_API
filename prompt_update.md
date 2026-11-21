## Role and mission

Act as a Senior Software Architect, Full-Stack Engineer, Database Architect, Cybersecurity Specialist, and DevOps Engineer.

Your mission is to perform a comprehensive technical audit of the existing application, identify architectural weaknesses, and implement the requested improvements.

**Important:** Do not rebuild the application from scratch. First understand the existing codebase, its architecture, technology stack, database models, APIs, authentication mechanisms, permissions, and frontend structure.

All modifications must remain consistent with the existing development conventions and business logic.

---

# 1. Financial management: Global revenue allocation

Improve the financial management module, particularly the management of the school's global revenue.

Among the school's global revenue categories are school fees (frais scolaires).

The financial allocation rules require:

- 60% of school fee revenue to cover personnel salaries.
- 40% to cover the remaining operational and institutional expenses.

### Requirements

1. Every school fee payment must be correctly recorded.
2. Automatically calculate the 60% and 40% allocation.
3. Display both allocations separately in a dedicated financial table.
4. Each revenue category must display:
   - Category name.
   - Total amount received.
   - Amount allocated.
   - Amount already spent.
   - Remaining balance.
   - Associated bank/cash account.
5. Every financial category must indicate the actual amount held in its associated account.
6. Provide a clear financial overview for authorized administrators.

### Suggested financial table

| Revenue category | Total collected |    Personnel (60%) |   Operations (40%) | Account balance |
| ---------------- | --------------: | -----------------: | -----------------: | --------------: |
| School fees      |               X |                  X |                  X |               X |
| Other revenues   |               X | According to rules | According to rules |               X |

Do not apply the 60/40 allocation indiscriminately to other revenue categories. Make the allocation configurable according to the applicable business rules.

### Accounting integrity

- Prevent duplicate allocation.
- Ensure that allocation transactions are atomic.
- Maintain a complete transaction history.
- Never overwrite previous financial transactions.
- Support reconciliation between collected revenue, allocated funds, expenses, and actual account balances.
- Define how refunds, reversals, and corrections affect the allocation.

---

# 2. Multi-school database architecture

Investigate the best architecture for managing multiple schools.

The main architectural question is:

Should every school have its own independent database or should all schools share a common database with strict tenant isolation?

use this approach: **Shared database, multi-tenant architecture**

- All schools use the same database.
- Every school-specific record contains a school/tenant identifier.
- Strict tenant-level access restrictions.
- Easier centralized maintenance and deployment.

**Option C — Hybrid architecture**

- Shared infrastructure with the possibility of dedicated databases for selected institutions.

### Expected deliverables

1. Evaluate scalability, security, cost, maintenance, performance, and offline synchronization.
2. Recommend the most appropriate architecture for the existing application.
3. Explain how tenant isolation will be enforced at the database, API, and application levels.
4. Identify which models and tables need a school identifier.
5. Ensure that users from one school cannot access another school's data.
6. Explain how a school can be migrated to an independent database in the future if necessary.

Do not make this decision based on assumptions. Inspect the current architecture and justify the recommendation.

---

# 3. Synchronization API

Review and improve the synchronization API.

The application should support reliable data exchange between local/offline environments and the central server.

### Requirements

- Create or improve synchronization endpoints.
- Support upload and download of changes.
- Handle synchronization conflicts.
- Prevent duplicate records.
- Implement idempotent synchronization requests.
- Track synchronization status and timestamps.
- Handle interrupted connections.
- Support retry mechanisms.
- Ensure synchronization respects school-level data isolation.
- Support incremental synchronization instead of downloading the entire database every time.

Consider:

- Unique identifiers generated on the client.
- Version numbers or updated_at timestamps.
- Change tracking and synchronization queues.
- Conflict resolution strategies.
- Transaction integrity.

Document the synchronization API, including endpoints, request payloads, responses, authentication, and error handling.

---

# 4. Role-based access control (RBAC)

Review the current permissions and restrictions assigned to every user role.

Some restrictions must be adjusted.

### Specific example: Cashier

The cashier must be able to:

- View registered students.
- View classes.
- Search for students.
- Access the information necessary to identify the student.
- Select the appropriate class/student before registering a payment.
- Record school fee payments.
- Consult payment records within their authorized scope.

The cashier must not automatically receive access to unrelated administrative functions, sensitive financial reports, salary management, or system configuration.

### Requirements

1. Audit all existing roles and permissions.
2. Identify unnecessary restrictions.
3. Identify excessive permissions.
4. Adjust permissions according to actual operational responsibilities.
5. Implement permissions consistently on both frontend and backend.
6. Never rely exclusively on frontend restrictions.
7. Ensure school-level isolation.
8. Provide a clear permission matrix.

Do not remove existing security controls without understanding their purpose.

---

# 5. Super-admin API and landing page endpoints

Review the current API architecture and identify missing endpoints related to the super-admin module.

### Super-admin functionalities

Where applicable, implement endpoints for:

- School registration and management.
- School activation and deactivation.
- School subscription or status management, if supported.
- Global user management.
- School-level statistics.
- Global system statistics.
- Monitoring school activity.
- Managing institutional configurations.
- Viewing synchronization status across schools.
- Managing administrative access.

### Landing page

Inspect the existing landing page and determine which backend endpoints are necessary.

Potential functionalities:

- Public school information.
- Product/service presentation.
- Available features.
- Contact and inquiry forms.
- Registration or onboarding requests.
- Public statistics, where appropriate.

Separate public endpoints from authenticated administrative endpoints.

Do not expose sensitive institutional information through public APIs.

---

# 6. Bulk data entry and correction

Implement a bulk encoding/import functionality.

The objective is to allow administrators to enter or import large amounts of data without registering every record individually.

### Requirements

Support bulk entry for relevant entities, such as:

- Students.
- Classes.
- Teachers and personnel.
- School registrations.
- Other appropriate records identified in the existing application.

### Functionalities

1. Import data using CSV and Excel files where appropriate.
2. Provide downloadable import templates.
3. Preview imported records before saving.
4. Validate every row.
5. Highlight errors and missing fields.
6. Identify duplicates.
7. Allow users to edit incorrect information before submission.
8. Allow correction and revalidation of failed rows.
9. Provide a summary of successful and unsuccessful records.
10. Maintain an import history.

### Important

Do not partially insert invalid data without informing the user.

Implement a validation and preview stage before committing records to the database.

For large imports, consider background processing and progress tracking.

---

# 7. Offline-first architecture

This is one of the most important technical requirements.

Research and propose a practical architecture that allows the product to operate reliably without a permanent internet connection.

The application should remain usable when the network is unavailable and synchronize data automatically when connectivity returns.

### First, investigate the existing stack

Determine:

- Whether the application is a web application, PWA, mobile application, or a combination.
- The current frontend framework.
- The backend framework.
- The database technology.
- The authentication architecture.
- Existing caching mechanisms.
- Current synchronization capabilities.

### Expected offline-first functionalities

The system should support, where operationally appropriate:

- Viewing previously synchronized students.
- Viewing classes.
- Recording payments offline.
- Registering students offline.
- Bulk data entry offline.
- Editing locally available records.
- Storing pending transactions.
- Displaying synchronization status.
- Automatically synchronizing when internet connectivity returns.

### Technical architecture to investigate

Evaluate the following technologies according to the existing stack:

- IndexedDB for browser-side persistent storage.
- Service Workers for caching and offline application access.
- Workbox for service worker management where appropriate.
- Background synchronization where supported.
- Local database alternatives for mobile clients.
- REST API or another appropriate synchronization protocol.
- Local transaction queues.
- UUID-based identifiers.
- Conflict detection and resolution.
- Retry and exponential backoff mechanisms.

### Financial data integrity

Offline payments require particular attention.

Implement safeguards against:

- Duplicate payment registration.
- Duplicate synchronization.
- Conflicting payment modifications.
- Unauthorized payment reversals.
- Inconsistent financial balances.

Each offline transaction should have a unique identifier and a traceable synchronization history.

The server must remain authoritative for final financial reconciliation.

### Expected deliverables

Produce:

1. A clear offline-first architecture.
2. A system architecture diagram.
3. A synchronization workflow diagram.
4. A database synchronization strategy.
5. A conflict resolution policy.
6. A security model for offline data.
7. A phased implementation plan.
8. A list of technical limitations and browser/device compatibility considerations.

Do not claim that background synchronization works identically across all browsers. Clearly document platform limitations.

---

# 8. Cybersecurity: HTTP security headers and session protection

This is a priority security correction.

The latest security assessment identified weaknesses in HTTP security configuration.

These weaknesses were not exploited during the test, but they reduce the application's protection against client-side attacks, session hijacking, and clickjacking.

### Security headers to implement

Review and correctly configure:

**1. Content-Security-Policy (CSP)**

- Define trusted content sources.
- Restrict unauthorized scripts.
- Restrict unsafe inline scripts where possible.
- Configure trusted image, style, font, and connection sources.
- Avoid overly permissive wildcard policies.
- Test the policy against existing frontend functionality.

**2. X-Frame-Options**

Configure an appropriate anti-clickjacking policy.

Where possible, use CSP `frame-ancestors` as the modern complementary control.

**3. X-Content-Type-Options**

Set:

`X-Content-Type-Options: nosniff`

**4. Referrer-Policy**

Configure a privacy-conscious referrer policy, such as:

`strict-origin-when-cross-origin`

**5. Permissions-Policy**

Restrict browser features that the application does not require, such as camera, microphone, geolocation, and other sensitive browser capabilities.

Do not disable functionality that the application legitimately requires.

### Session cookie protection

The assessment also identified a missing HttpOnly attribute on the session cookie.

Correct this configuration.

Ensure that the session cookie uses:

- HttpOnly.
- Secure in HTTPS production environments.
- An appropriate SameSite policy.
- An appropriate expiration and session lifecycle.
- Secure session rotation and invalidation where applicable.

Also review CSRF protections, session fixation risks, and authentication handling.

### Additional security audit

Inspect:

- Authentication and authorization.
- API access controls.
- Tenant isolation.
- Input validation.
- SQL injection risks.
- XSS vulnerabilities.
- CSRF protection.
- File upload validation.
- Password storage.
- Sensitive information exposure.
- Rate limiting.
- CORS configuration.
- Debug mode and production configuration.

### Important implementation rules

- Do not introduce a CSP policy that breaks existing application functionality.
- Start with CSP Report-Only if necessary to identify violations.
- Test all headers in the actual production configuration.
- Never expose secrets, credentials, or sensitive configuration values.
- Do not weaken HTTPS or cookie protection to solve compatibility issues.

---

# 9. Testing and quality assurance

Every modification must be accompanied by appropriate tests.

### Backend tests

- Financial allocation calculations.
- Transaction integrity.
- Role permissions.
- Tenant isolation.
- Synchronization endpoints.
- Duplicate prevention.
- Bulk import validation.
- Super-admin authorization.
- Security headers.
- Session cookie attributes.

### Frontend tests

- Cashier workflows.
- Financial dashboard.
- Bulk import and correction.
- Offline data entry.
- Synchronization status.
- Error handling.
- Responsive behavior.

### Integration tests

Test the application under the following scenarios:

1. Normal internet connection.
2. Internet disconnection during data entry.
3. Internet disconnection during synchronization.
4. Reconnection after several hours offline.
5. Duplicate synchronization requests.
6. Two users editing the same record.
7. Two schools operating independently.
8. Unauthorized cross-school API requests.
9. Interrupted bulk imports.
10. Financial reconciliation after offline payments.

---

# 10. Required development workflow

Follow these phases strictly.

## Phase 1 — Codebase discovery

Before modifying anything:

- Inspect the entire project structure.
- Identify the backend and frontend stacks.
- Inspect database models and relationships.
- Inspect existing APIs.
- Inspect authentication and authorization.
- Inspect the financial module.
- Inspect deployment and server configuration.
- Identify existing tests.
- Identify technical debt and architectural weaknesses.

Do not assume the project uses a particular framework.

## Phase 2 — Architecture proposal

Before implementing major structural changes, present:

- Recommended system architecture.
- Database architecture.
- Multi-tenant strategy.
- API architecture.
- Offline-first architecture.
- Synchronization design.
- Security architecture.

Include Mermaid or PlantUML diagrams where appropriate.

## Phase 4 — Implementation

Implement the improvements incrementally.

For each feature:

1. Explain the intended change.
2. Identify the files and models affected.
3. Implement the backend.
4. Implement the frontend.
5. Add migrations when necessary.
6. Add tests.
7. Run existing tests.
8. Fix regressions.
9. Document the change.

Preserve backward compatibility wherever possible.

## Phase 5 — Final technical documentation

Generate or update:

- `TECHNICAL_AUDIT.md`
- `SYSTEM_ARCHITECTURE.md`
- `DATABASE_ARCHITECTURE.md`
- `API_DOCUMENTATION.md`
- `OFFLINE_FIRST_ARCHITECTURE.md`
- `SECURITY_AUDIT.md`
- `IMPLEMENTATION_ROADMAP.md`

Include actual implementation details rather than generic descriptions.

---

# 11. Non-negotiable engineering principles

1. Never rebuild the project unnecessarily.
2. Never delete existing functionalities without authorization.
3. Never make assumptions about business rules without documenting them.
4. Never expose data across schools.
5. Never trust frontend-only authorization.
6. Never compromise financial transaction integrity.
7. Never silently discard offline data.
8. Never introduce breaking database changes without a migration strategy.
9. Never claim a feature is implemented unless it actually works and has been tested.
10. Prefer maintainable, modular, scalable solutions.
11. Follow existing coding standards.
12. Document architectural decisions and trade-offs.

# Final objective

Transform the existing application into a more secure, scalable, multi-school management platform with reliable financial management, improved role permissions, bulk data entry, a robust synchronization API, and an offline-first operating model.
