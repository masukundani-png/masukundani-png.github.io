# System Architecture

## Architecture style
Modular monolith with a React SPA and Supabase-managed backend services. Keep business domains separated in code; do not introduce microservices until there is a demonstrated operational need.

## Logical components
1. Web client: React, TypeScript, React Router.
2. Domain services: validation, orchestration and UI-facing data access.
3. Identity: Supabase Auth.
4. Data: PostgreSQL with RLS, constraints and transactions.
5. Files: private Supabase Storage buckets and storage RLS.
6. Server operations: Edge Functions for privileged workflows, invitations, billing webhooks and audit writes.
7. Integrations: email, payment provider, calendar and future payroll providers.

## Tenant model
- `organisations` is the tenant root.
- `organisation_members` maps authenticated users to organisations and roles.
- Tenant-owned rows contain `organisation_id`.
- Enforce tenant boundaries in RLS and composite foreign keys.
- Never trust an organisation ID supplied by the browser without verifying membership.
- A user can be a member of multiple organisations.

## Domain boundaries
- Identity & tenancy
- Organisation administration
- Employee records
- Leave and approvals
- Attendance
- Documents
- Recruitment
- Performance
- Reporting
- Billing

## Data design
Use UUID primary keys, timestamptz for event timestamps, date for civil dates, numeric for leave quantities and money in integer cents where appropriate. Record policy versions and effective dates. Use append-only ledgers for leave balances and audit events.

## Deployment topology
- Vercel: frontend hosting and preview deployments.
- Supabase: managed Postgres, Auth, Storage and Edge Functions.
- GitHub Actions: typecheck, test and build.
- Separate development, staging and production Supabase projects.
