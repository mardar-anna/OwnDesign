# Deployment (Railway)

The contributor's own deployment of their fork, set up 2026-11-30. The shared repository has no part in it.

## Layout

One Railway project, `OwnDesign`, with two environments. Each has two services from the fork
`mardar-anna/OwnDesign`.

| Environment | Branch | Supabase project | State on 2026-11-30 |
|---|---|---|---|
| `dev` | `dev` | the development project | both services deployed and checked |
| `production` | `main` | a separate project (migrated) | both services deployed and checked |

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

- **Dev Supabase:** add the dev frontend's `/auth.html` to the allowed redirect URLs.
- **Production:** configure custom SMTP before real users register; verify sign-up, sign-in and saving a plan.

## Automatic deploys

Every service has a deployment trigger on the fork: `dev` services on `dev`, `production` services on `main` (not
waiting for CI). Verified 2026-11-30:
pushing `62f0889` deployed both. Creating the triggers was refused until the Railway GitHub App was installed again
with access to the fork.

## Checked on `production`

First checked at commit `0888ffc`; `8a084bb` (PNG download) deployed later the same day. Health 200; front and sign-in pages 200; `config.example.js` and `.env` 404; `js/config.js`
points at the production backend and project; CORS accepts the production frontend and refuses the `dev` one;
unauthenticated API 401; an unknown studio answers 404, which reads the database with the secret key. Sign-up,
sign-in and the browser journeys were not run.

## Checked on `dev`

Health 200; unauthenticated API 401; CORS allows only the dev frontend; pages and vendor files 200,
`config.example.js` and dotfiles 404; `js/config.js` points at the dev backend. Four browser journeys
(guest, designer, portal, phone) passed against the deployed site.
