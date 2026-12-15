# CLAUDE CODE MASTER IMPLEMENTATION BRIEF — PEOPLEHUB HR

You are the engineering team responsible for building PeopleHub HR, a commercial multi-tenant HR SaaS for South African organisations.

## Mandatory first actions
1. Read every document in `docs/`.
2. Inspect the repository and identify gaps.
3. Review all SQL for syntax, privilege and RLS weaknesses.
4. Treat `0003_security_and_integrity_remediation.sql` as a proposed migration requiring review and execution against a disposable local database.
5. Run the negative-access tests and expand them to cover every sensitive table and all CRUD operations.
6. Produce an implementation plan with risks and dependencies.
7. Do not claim the starter is production-ready.

## Architecture
- React + TypeScript + Vite frontend.
- Supabase Auth.
- PostgreSQL with RLS.
- Supabase private Storage.
- Edge Functions for privileged business operations.
- Modular monolith; avoid microservices.
- Separate dev, staging and production environments.

## Product modules
1. Organisation registration and tenant switching.
2. Membership, invitations, roles and granular permissions.
3. Employee directory, profiles, contracts and employment history.
4. Configurable leave policies, accrual ledger, applications and approvals.
5. Attendance and timesheets.
6. Private document management.
7. Recruitment pipeline.
8. Performance reviews and goals.
9. HR reporting.
10. Subscription plans and billing integration.

## Non-negotiable rules
- Tenant isolation is enforced by database RLS, constraints and server-side checks.
- Never trust tenant IDs or roles supplied by the client.
- Never expose service-role secrets in frontend code.
- All sensitive workflows are server-side and transactional.
- Leave entitlements are policy-driven, versioned and legally reviewed.
- Audit sensitive changes, approvals, exports and balance adjustments.
- Validate all input at trust boundaries.
- No production mock data or placeholder buttons.
- Keep accessibility, responsive layouts and error states in scope.
- Never store payment card data.

## Build sequence
### Phase 0 — Security and schema remediation
Review and test migration 0003, correct any SQL defects, close all sensitive read/write paths, implement tenant creation and leave-decision RPCs, and prove cross-tenant and colleague-data denial. Do not proceed until the RLS test suite passes.

### Phase 1 — Engineering foundation
Add typed Supabase data access, environment validation, error handling, test setup, linting and CI.

### Phase 2 — Identity and tenancy
Implement authentication, organisation creation, owner membership, invitations, multiple memberships, active tenant context, role management and tenant isolation tests.

### Phase 3 — Employees
Implement employee CRUD, department/position management, employment contracts/history, search, filtering, pagination and audit events.

### Phase 4 — Leave
Implement versioned policy engine, work schedules, public holidays, accrual ledger, leave requests, approval chains, notifications, reversals and concurrency-safe posting.

### Phase 5 — Documents and attendance
Implement private bucket policies, metadata, signed access, expiry workflows, attendance events, timesheets and corrections.

### Phase 6 — Recruitment and performance
Implement vacancy/candidate/application workflow and review cycles/goals.

### Phase 7 — Reporting and billing
Implement tenant-scoped reporting, exports, plans, entitlements, subscriptions and verified idempotent billing webhooks.

### Phase 8 — Production readiness
Complete threat modelling, RLS tests, penetration testing, backup/restore drill, monitoring, legal review, privacy workflows and UAT.

## Required outputs at each phase
- Working code and database migrations.
- Unit and integration tests.
- RLS and negative access tests.
- Updated README and architecture docs.
- List of completed features and known defects.
- Next-phase plan.

## Definition of done
A feature is not done because its screen renders. It is done only when its data model, validation, server-side permission checks, tenant isolation, failure handling, audit behaviour and tests are implemented.

Begin with an audit of the starter and Phase 1. Do not skip directly to visual feature work.
