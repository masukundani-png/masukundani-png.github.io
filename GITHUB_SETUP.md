# GitHub setup

1. Download and extract the ZIP.
2. Create an empty GitHub repository named `peoplehub-hr`.
3. Open a terminal inside the extracted folder.
4. Run:

```bash
git init
git add .
git commit -m "Initial PeopleHub HR advanced package"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/peoplehub-hr.git
git push -u origin main
```

5. Open the repository folder in Claude Code.
6. Start with `docs/CLAUDE_CODE_MASTER_BRIEF.md`.
7. Create a Supabase development project and configure `.env.local`.

Never commit `.env`, API secrets, service-role keys or real employee data.
