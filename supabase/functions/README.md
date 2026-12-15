# Edge Functions to implement

Recommended functions:
- create-organisation
- invite-member
- decide-leave-request
- adjust-leave-balance
- create-document-signed-url
- send-notification
- billing-webhook

All functions must validate the JWT, verify active organisation membership and permission, validate input, apply transactional business logic and write audit events where appropriate. Billing webhook must verify provider signature and enforce idempotency.
