# Data Dictionary and Domain Model

All tenant-owned tables must include `organisation_id`, unless there is a documented reason not to.

| Domain | Tables | Important fields / notes |
|---|---|---|
| Tenant | organisations | name, registration_number, country_code, timezone, status |
| Identity | profiles, organisation_members | auth user mapping, role, membership status |
| Access | roles, permissions, role_permissions | organisation-scoped granular access |
| Structure | departments, positions | department hierarchy, job positions |
| People | employees | employee_number, names, contact, department, manager, status |
| Employment | employment_contracts, employment_history | effective dates, contract type, changes |
| Leave | leave_types, leave_policies, leave_policy_versions | configurable rules and effective dates |
| Leave | leave_balances, leave_transactions | ledger-based balance accounting |
| Leave | leave_requests, approval_steps | requests, decisions, workflow order |
| Attendance | work_schedules, public_holidays, attendance_records, timesheets | timezone-aware events and working-day logic |
| Documents | employee_documents, document_versions | private storage path, metadata, expiry |
| Recruitment | vacancies, candidates, applications, interviews | restrict access to recruitment roles |
| Performance | review_cycles, performance_reviews, performance_goals | structured review workflow |
| Platform | plans, subscriptions, billing_events | plan entitlements and provider references |
| Operations | notifications, audit_logs | delivery status and append-only audit history |

## Design constraints
- Composite uniqueness on `(organisation_id, id)` for referenced tenant records.
- Composite foreign keys prevent cross-tenant references.
- Do not store file bytes in relational tables.
- Store only payment provider identifiers and non-sensitive billing metadata; never store card data.
- Keep identity data separate from employment data where useful for access control.
- Record effective dates for contracts and policy versions.
