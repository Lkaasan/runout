# runout

A sourced reference for albums, artists and the music industry. Every statement is a claim with sources, typed as fact, artist intent, interpretation or trivia. Direction: [plans/reference-pivot/plan.md](plans/reference-pivot/plan.md).

## Quick start
Requires Node >= 22.12, pnpm, uv. Docker is optional (SQLite works for local dev).

```
cp .env.example .env     # for SQLite, set DATABASE_URL=sqlite:///./dev.db
pnpm db                  # only if using Postgres
pnpm setup               # install, migrate, import every album in content/albums
pnpm dev                 # API http://localhost:8000 (docs at /docs), web http://localhost:3000
```

Admin endpoints (`/admin/...`) use HTTP basic auth with `ADMIN_PASSWORD` from `.env` (any username).
