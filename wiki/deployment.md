# Deployment (Railway)

The contributor's own deployment of their fork, set up 2026-11-30. The shared repository has no part in it.

## Layout

One Railway project, `OwnDesign`, with two environments. Each has two services from the fork
`mardar-anna/OwnDesign`.

| Environment | Branch | Supabase project | State on 2026-11-30 |
|---|---|---|---|
| `dev` | `dev` | the development project | both services deployed and checked |
| `production` | `main` | a separate project (migrated) | not deployed |

| Service | Root directory | Build | Variables (names only) |
|---|---|---|---|
| `backend` | `backend` | Railpack, `uvicorn app.main:app`, health `/health` | `ALLOWED_ORIGINS`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SECRET_KEY` |
| `frontend` | `frontend` | `Dockerfile` (Caddy), health `/` | `API_URL`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` |

- `ALLOWED_ORIGINS` and `API_URL` are Railway references to the other service's public domain.
- No `OPENAI_API_KEY`: the consultant answers 503.
- Railway rejects a config file path ("Config as Code is deprecated"), so the values of `backend/railway.json`
  and `frontend/railway.json` are set on the services themselves. Editing those files does not change Railway;
  change the service settings too, or move both to `.railway/railway.ts`.

All services in both environments run in Railway's EU West region (Amsterdam), near the database.

## Still to do

- **Production automatic deploys:** add a deployment trigger for each service when production is connected to `main`.
- **Dev Supabase:** add the dev frontend's `/auth.html` to the allowed redirect URLs.
- **Production:** enter `SUPABASE_SECRET_KEY` on the backend, connect both services to `main`, verify, and configure
  custom SMTP. Done: project created, migrations applied, auth URLs, 8-character minimum and email confirmation set
  from a temporary copy of `supabase/config.toml` (the committed file keeps development values), URL and publishable
  key set on both services.

## Automatic deploys

Both `dev` services have a deployment trigger on the fork's `dev` branch (not waiting for CI). Verified 2026-11-30:
pushing `62f0889` deployed both. Creating the triggers was refused until the Railway GitHub App was installed again
with access to the fork.

## Checked on `dev`

Health 200; unauthenticated API 401; CORS allows only the dev frontend; pages and vendor files 200,
`config.example.js` and dotfiles 404; `js/config.js` points at the dev backend. Four browser journeys
(guest, designer, portal, phone) passed against the deployed site.
