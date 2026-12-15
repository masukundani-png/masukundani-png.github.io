# Commercial Model — Initial Hypotheses

Proposed plans for market validation; not validated pricing.

| Plan | Monthly hypothesis | Employee allowance |
|---|---:|---:|
| Starter | R299 | Up to 10 |
| Growth | R699 | Up to 30 |
| Business | R1,499 | Up to 100 |
| Enterprise | Custom | Negotiated |

## Billing requirements
- Monthly and annual billing options.
- Trial period configuration.
- Employee seat/usage count.
- Plan feature entitlements.
- Invoice and VAT metadata.
- Payment provider integration behind an abstraction.
- Webhook signature verification and idempotency.
- Failed payment retries and grace periods.
- Upgrade, downgrade and cancellation.
- Customer export and data retention workflow.

Do not store card numbers or CVV. Use a PCI-compliant payment provider checkout/tokenisation flow.
