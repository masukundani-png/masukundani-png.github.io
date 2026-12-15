# Test strategy

- Unit tests live beside source modules and run with Vitest.
- Database RLS tests live in `supabase/tests/` and use pgTAP.
- Run `supabase start`, `supabase db reset`, then `supabase test db`.
- The Phase 0 test proves employee self-scope and denial of colleague/tenant data, compensation, candidate and audit records, plus role self-promotion denial.
- Extend tests to cover all sensitive tables, manager scopes, document storage policies, leave decision self-approval, immutable ledgers, organisation RPC and billing events.
- Tests require a disposable local Supabase database. Do not run fixture SQL against production.
