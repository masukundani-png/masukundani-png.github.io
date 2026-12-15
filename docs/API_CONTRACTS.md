# API and Service Contracts

The initial client may use Supabase typed queries for low-risk CRUD. Use Edge Functions or trusted server-side services for privileged workflows.

## Conventions
- All tenant operations require authenticated user and verified active membership.
- The active organisation is context, not proof of access.
- Validate all payloads server-side.
- Return structured errors: `code`, `message`, optional `field_errors`.
- Use pagination for lists.
- Use idempotency keys for payment webhooks and other retryable external events.

## Planned service operations

| Operation | Input | Result | Security |
|---|---|---|---|
| create-organisation | name, profile details | organisation + owner membership | Authenticated; transactional |
| invite-member | organisation, email, role | invitation status | Owner/HR admin |
| create-employee | employee fields | employee record | HR permission |
| update-employee | employee ID, patch | updated record | HR permission; audit |
| submit-leave-request | employee, type, dates, reason | pending request | Employee self or authorised HR |
| decide-leave-request | request ID, decision, comment | decision + ledger update | Assigned approver |
| adjust-leave-balance | employee, type, quantity, reason | ledger transaction | HR permission; audit |
| clock-event | event type, timestamp | attendance event | Employee self |
| create-signed-document-url | document ID, purpose | short-lived signed URL | Document permission |
| create-checkout-session | plan ID | provider checkout URL | Organisation owner |
| billing-webhook | signed provider event | processing result | Verified webhook signature |

## Workflow invariants
- A leave request cannot be approved twice.
- Approval and leave ledger posting must be atomic.
- Rejected or cancelled leave must not reduce entitlement.
- A balance adjustment requires a reason and audit record.
- A document download must verify both tenant membership and document-level permission.
- Billing webhooks must be signature-verified and idempotent.
