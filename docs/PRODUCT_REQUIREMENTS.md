# Product Requirements Document (PRD)

## Product vision
PeopleHub HR helps South African SMEs and growing organisations manage core people operations in one secure workspace.

## Customer segments
- Small businesses with 5–30 employees
- Growing businesses with 31–100 employees
- Mid-market organisations with 101+ employees

## Personas
- Owner: wants visibility, control and predictable subscription costs.
- HR administrator: maintains employee records and HR processes.
- Line manager: approves leave and manages team workflows.
- Employee: self-services leave, documents and profile updates.
- Platform operator: manages tenants, plans, support and service health.

## Functional scope
### Organisation and identity
- Sign up, verify email, create organisation.
- Invite users and accept invitations.
- Support multiple organisation memberships.
- Switch active organisation.
- Manage roles and granular permissions.

### Employee records
- Employee directory, filters, search and pagination.
- Personal and employment details.
- Department, position and manager assignment.
- Contract and employment history.
- Status changes and termination workflow.
- Controlled access to sensitive personal data.

### Leave
- Configurable leave types and policy versions.
- Accrual and entitlement ledger.
- Working-day calculation with organisation work schedule and public holidays.
- Leave request, cancellation and approval workflow.
- Multi-step approvals where configured.
- Prevent invalid overlapping requests.
- Audit every balance adjustment and decision.

### Attendance
- Clock in/out and correction requests.
- Timesheet period and submission.
- Manager approval.
- Configurable work schedules.
- Do not assume biometric or geolocation collection.

### Documents
- Private employee file store.
- Document categories, expiry dates and version history.
- Access logging, retention and deletion controls.

### Recruitment
- Vacancy management, candidate records, applications and interview stages.
- Restrict candidate data to authorised recruiters.

### Performance
- Review cycles, goals, employee self-review, manager review and sign-off.

### Reporting
- Headcount, movement, leave utilisation, attendance, vacancies and review completion.
- Exports must be permission-checked and logged.

### Commercial
- Plan catalogue, trial, subscription state, employee usage limits.
- Billing provider integration behind a provider-neutral interface.
- Failed payment and grace-period handling.
- Customer cancellation and data export/retention workflow.

## Non-functional requirements
- Tenant isolation by database policies.
- Responsive, accessible interface.
- Auditable sensitive actions.
- Backups and tested restore process.
- Monitoring, error reporting and incident response.
- Clear privacy notices and retention controls.
- No reliance on frontend-only authorisation.

## Out of scope for initial release
- Payroll calculation and SARS submissions.
- Biometric attendance.
- Automated legal advice.
- Automated disciplinary decisions.
- AI decisions affecting hiring or employee performance.
