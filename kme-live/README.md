# KME Accounting live mode (Supabase)

The Accounting page (`/salary-expense-calculator/`) is one HTML file. By default it is a demo: sign-in and data stay in the browser.

To keep the books on a server with real accounts:

1. Use the same Supabase project as the other KME apps. In the SQL editor run `supabase/migrations/0001_profiles.sql` (if you have not), then `supabase/migrations/0002_books.sql`.
2. Add users in Authentication; make the first Owner with `update public.profiles set role = 'Owner' where email = 'you@example.com';`.
3. Edit `/kme-config.js` and fill in `url` (Project URL) and `anonKey` (the anon / publishable key, which is public by design). **Never put a service_role key in this file.** Commit and let Pages redeploy.

In live mode: everyone signed in can read the books; only the Owner can save; saves carry a version number so two people cannot overwrite each other (the second is told to reload); nothing is kept in the browser after sign-out; annual totals for KME BI are saved in `books_summary`.

`kme-live.js` is built from `kme-live.src.ts`:

```bash
npx esbuild kme-live/kme-live.src.ts --bundle --format=iife --global-name=KmeLive --minify --outfile=kme-live.js
```

Run it somewhere `@supabase/supabase-js` is installed (for example inside a clone of the CRM repo, with `NODE_PATH` pointing at its `node_modules`).

Tests: `supabase/tests/policies.check.mjs` runs the migrations on a local Postgres (needs `@electric-sql/pglite`). Not yet tested against a real Supabase project.
