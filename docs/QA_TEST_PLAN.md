# QA and Release Test Plan

## Authentication
- Sign up, verify, sign in, sign out, reset password.
- Expired, revoked and suspended sessions.
- Invitation acceptance and expiry.

## Multi-tenancy (critical)
Create Tenant A and Tenant B with separate users and records.
- Tenant A cannot select Tenant B records by UUID.
- Tenant A cannot insert records referencing Tenant B employees.
- Tenant A cannot update/delete Tenant B records.
- Storage URLs and object paths cannot bypass tenant access.
- User with memberships in both tenants can switch context safely.
- Removing membership immediately revokes access.

## Employee module
- Required fields, unique employee number per tenant.
- Valid manager and department references only within same tenant.
- Status transitions and employment history.
- Search, sort, filters and pagination.

## Leave module
- Date validation and overlap detection.
- Working-day calculation, public holidays and part-days.
- Policy version effective on relevant dates.
- Approval chain and permissions.
- Atomic approval plus leave ledger posting.
- Concurrent approval attempts do not double-deduct.
- Cancellation and reversal entries.
- Balance adjustment requires reason and audit event.

## Documents
- Access by authorised role only.
- Signed URL expiry.
- MIME, size and malware checks.
- Expiry notification.
- Retention and deletion controls.

## Billing
- Webhook signature validation.
- Idempotent event handling.
- Plan limit enforcement.
- Grace period and cancellation.

## Release gates
- All critical tests pass.
- No critical/high unresolved security findings.
- Backup restore verified.
- POPIA/legal review completed.
- Customer support and incident procedures documented.
