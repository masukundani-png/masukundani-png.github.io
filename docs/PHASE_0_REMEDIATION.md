# Phase 0 — Security and schema remediation

## Included
- Migration `0003_security_and_integrity_remediation.sql` replaces the permissive baseline policies.
- Employee records gain `user_id`; manager and department-manager scope helpers are introduced.
- Compensation is separated from general contract metadata.
- Organisation creation is provided through a transactional RPC.
- Leave decisions are handled through a transactional RPC with a self-approval guard.
- Employment history and leave transactions have no client write policies.
- Notifications are recipient-only; audit and billing visibility is restricted.
- Private document storage bucket and baseline storage policies are created.
- Ledger-derived leave balance view is added; legacy leave_balances table is revoked from clients.
- Integrity constraints and updated_at triggers are added.

## Required review before execution
This migration has not been run against a Supabase database in this package-generation environment. Review syntax, existing data compatibility, policy semantics, storage schema availability, extension permissions and function grants. Apply only to a disposable local/dev database first.

## Important limitations to resolve in implementation
- The current role model is a coarse baseline; replace it with granular permission grants before customer launch.
- HR manager access to sensitive performance and contract records needs customer policy decisions.
- Leave approval routing must validate assigned approver/team scope and support multi-step workflow semantics.
- Storage path convention is `{organisation_uuid}/{employee_uuid}/{filename}`; enforce it in upload services and test malformed paths.
- Public holiday rows are global when organisation_id is NULL; only trusted administrators should maintain the global calendar.
- Audit retention and organisation offboarding require a formal retention schedule.
- `employee_compensation` migration copies legacy salary values but does not create a salary history policy; define effective dating and access logging.
- A production billing integration must use verified provider webhooks and server-side plan enforcement.

## Test command
With Supabase CLI installed and Docker available:
```bash
supabase start
supabase db reset
supabase test db
```
