# Deployment Guide

## Environments
Maintain separate Supabase projects and Vercel environments for development, staging and production.

## Frontend
1. Push repository to GitHub.
2. Import repository into Vercel.
3. Configure `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY`.
4. Set build command `npm run build`.
5. Set output directory `dist`.
6. Configure domain and HTTPS.
7. Restrict preview deployments if they contain non-public test data.

## Database
1. Review each migration.
2. Apply to development first.
3. Run tests using separate tenant fixtures.
4. Apply to staging.
5. Run smoke tests and restore validation.
6. Apply to production through a controlled release.

## CI
Recommended GitHub Actions checks:
- npm ci
- npm run typecheck
- npm run test
- npm run build
- dependency audit

## Secrets
Store server-side secrets only in the relevant hosting provider's secret manager or Supabase function secrets. Never commit `.env` files or credentials.
