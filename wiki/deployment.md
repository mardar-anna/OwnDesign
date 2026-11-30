# Deployment (Railway)

The contributor's own deployment of their fork, set up 2026-11-30. The shared repository has no part in it.

## Layout

One Railway project, `OwnDesign`, with two environments. Each has two services from the fork
`mardar-anna/OwnDesign`.

| Environment | Branch | Supabase project | State on 2026-11-30 |
|---|---|---|---|
| `dev` | `dev` | the development project | both services deployed and checked |
| `production` | `main` | a separate project, still to be created | not deployed |

| Service | Root directory | Build | Variables (names only) |
|---|---|---|---|
| `backend` | `backend` | Railpack, `uvicorn app.main:app`, health `/health` | `ALLOWED_ORIGINS`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SECRET_KEY` |
| `frontend` | `frontend` | `Dockerfile` (Caddy), health `/` | `API_URL`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` |

- `ALLOWED_ORIGINS` and `API_URL` are Railway references to the other service's public domain.
- No `OPENAI_API_KEY`: the consultant answers 503.
- Railway rejects a config file path ("Config as Code is deprecated"), so the values of `backend/railway.json`
  and `frontend/railway.json` are set on the services themselves. Editing those files does not change Railway;
  change the service settings too, or move both to `.railway/railway.ts`.

## Still to do

- **Automatic deploys.** Not working: no service has a deployment trigger, although both `dev` services show the
  fork and the `dev` branch as their source. Creating a trigger through the API fails with "no one in the project
  has access" to the fork. The Railway account needs its GitHub account connected, with the Railway GitHub App
  allowed on the fork; then add a trigger per service and environment.
- **Dev Supabase:** add the dev frontend's `/auth.html` to the allowed redirect URLs.
- **Production:** create its Supabase project, apply `supabase/migrations`, set its auth URLs, enter the five
  Supabase variables in Railway, connect both services to `main`, and verify.

## Checked on `dev`

Health 200; unauthenticated API 401; CORS allows only the dev frontend; pages and vendor files 200,
`config.example.js` and dotfiles 404; `js/config.js` points at the dev backend. Four browser journeys
(guest, designer, portal, phone) passed against the deployed site.
