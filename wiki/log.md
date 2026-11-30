# Log

Append-only. Newest at the bottom. Format: `## [YYYY-MM-DD] <type> | <title>`.

## [2026-11-19] plan | Phase 1 scope and approach approved
Read the PRD. The user chose: Phase 1 first, AI later through the OpenAI API, English-only UI, a new
cloud Supabase project. Plan approved: FastAPI + static frontend + Supabase with RLS.
Pages: [overview](overview.md), [decisions](decisions.md).

## [2026-11-19] infra | Supabase dev project created
New organisation `interior-design-platform` with project `interior-design-dev` (eu-central-1),
created with the Supabase CLI. Email confirmation switched off for development.
Pages: [architecture](architecture.md), [open-items](open-items.md).

## [2026-11-19] build | Phase 1 scaffold
Backend routes and geometry schemas, database schema with RLS, 2D plan editor, wizard and pages.
Commit `dd2cb52`. Pages: [architecture](architecture.md).

## [2026-11-19] design | UI aligned to the Stitch design system
The user asked mid-build to use the Stitch project "AI Interior Design Platform". Wizard and editor
follow its two matching screens; other pages follow its design system. Later-phase widgets left out.
Pages: [design](design.md).

## [2026-11-19] build | Dev Supabase wired, shared HTTP pool, E2E journeys, README
Integration tests against the real dev project, two browser journeys, run instructions.
Commit `c592463`. Pages: [testing](testing.md).

## [2026-11-19] security | Code review and security review, findings fixed
Independent code-review and security-review agents. No critical or high security finding. Fixed:
save-dialog bugs, keyboard placement, undo no-ops, vendored supabase-js with CSP, body-size cap for
chunked uploads, per-account quotas, one-owner unique index, suspended-studio writes, sequence grants.
Commit `f4ed029`. Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-19] test | Phase 1 verified
Backend 41 passed (unit, integration, 2 browser E2E). Frontend 13 passed. Dev project left with no
test users or rows. Not tested: real touch devices, browsers other than Chromium.
Pages: [testing](testing.md).

## [2026-11-19] infra | GitHub repository created and made public
`main` and `dev` pushed to `github.com/JonathanZouari/OwnDesign`, default branch `main`. History
scanned for keys before pushing: none. Made public at the user's request.
Pages: [decisions](decisions.md).

## [2026-11-19] docs | CLAUDE.md and this wiki added
Working rules (plan first, Fable 5.2, E2E + regression + edge tests, security review at every stage,
commit per finished piece of code, subagents for specialist work) and the wiki seeded from Phase 1.
Model pinned in `.claude/settings.json`.
Pages: all.

## [2026-11-19] design | All Stitch screens pulled and compared with the app
The Stitch project had grown to eight screens; only two had been pulled. All eight (HTML and a
preview each) and two generated images are now in `design/stitch/`. Wizard and canvas were unchanged
in Stitch. The Stitch PRD document is a shortened copy of the repository PRD with nothing new.
Commit `c01e476`. Pages: [design](design.md).

## [2026-11-19] plan | Integrate the two Phase 1 screens, keep four as reference
Approved by the user: build the client portal and the studio dashboard now with real data only; keep
branding, dossier, AI consultant and renderings as design references until their phases.
Pages: [decisions](decisions.md), [open-items](open-items.md).

## [2026-11-19] build | Studio activity endpoint
`GET /v1/studios/{id}/audit`: latest 10 audit events, members only, read under RLS, metadata limited
to `version_no` and `author_role`. Test written first. Commit `faec162`.
Pages: [architecture](architecture.md).

## [2026-11-19] build | Client portal and studio dashboard rebuilt from Stitch
Built by the `ux-ui-designer` subagent. Portal: guest or account access, wizard or blank canvas,
invite greeting. Dashboard: metrics, project cards with plan thumbnails, search, invites, recent
activity. Code review (no critical or high) led to: a confirmation before a blank canvas replaces a
draft, previews loaded as cards come into view instead of for the first 12 only, invites shown from
the create response, and a fix for sidebar icons clipped by a descendant selector (wizard and editor
were affected too). Commit `173e359`. Pages: [design](design.md), [overview](overview.md).

## [2026-11-19] test | Portal and dashboard verified
Backend 43 passed, including 3 browser journeys; frontend 17 passed. New edge tests found a real
bug before commit: a long unbroken studio name widened the portal on a phone. Fixed in CSS.
Pages: [testing](testing.md).

## [2026-11-19] security | Review of the portal, dashboard and activity endpoint
`security-review` run on the three local commits before pushing. No finding. Checked: endpoint
authorization and RLS, response contents, plan geometry drawn as SVG in another user's browser,
text-only DOM building, the blank-canvas flow, the content security policy on both pages.
Noted, not fixed: audit event ids are sequential across studios.
Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-19] docs | Workflow order corrected in CLAUDE.md
The `security-review` skill reviews local commits against `origin/main`, so the rule is now: commit,
review, then push. Pages: [security](security.md).

## [2026-11-23] build | Phase 2: brief, finishes, images, moodboard, AI consultant
Backend: three-plus migrations (tables, asset quota trigger, atomic consultant reservation), endpoints for
brief, finishes, assets, moodboard and consultant, tests first. Frontend: `design.html`, `consultant.html`
built by a general-purpose agent from the design system. Commits `90763ab`, `2c7278f`, `8a5bcc2`, `797dcec`,
`5466898`, `f50c0bb`. Pages: [overview](overview.md), [architecture](architecture.md), [decisions](decisions.md),
[design](design.md), [open-items](open-items.md).

## [2026-11-23] security | Review of the Phase 2 backend
Several findings fixed (suspended studios, upload race, consultant cap and context injection); see
[security](security.md).

## [2026-11-23] test | Phase 2 verified
Backend 94 passed, frontend 31 passed. Pages: [testing](testing.md).

## [2026-11-23] security | Review of the Phase 2 frontend
No exploitable finding. Two hardening notes recorded in [open-items](open-items.md). Pages: [security](security.md).

## [2026-11-26] build | Phone version (branch feature/mobile)
Touch: items are placed on lift, two fingers pan and zoom. CSS: dynamic viewport height, safe areas, 44 px
targets, 16 px inputs, hover only on hover devices, visible tabs and sign in/out, landscape editor, stacked
project table, sticky chat composer (removed the same day, see the next entry). Commits `8381605` to the test commit on `feature/mobile`. Frontend 35
passed. Pages checked at 360, 390, 740x360 and 1280 px in Chrome emulation (signed-in pages with stubbed API
data). The backend suite and browser journeys, including the new phone journey, were NOT run: no
`backend/.env` or `uv` on this machine. Pages: [design](design.md), [testing](testing.md),
[open-items](open-items.md).

## [2026-11-26] build | Phone review fixes
Removed the sticky chat composer (it hid replies). Landscape top bar keeps the home link and sign out on
screen. The wizard disclaimer shows in landscape again. Simplified the tab tap-size rules. Extended the phone
journey; it has still not been run (no `backend/.env` or `uv`). Checked in Chrome emulation with stubbed API data.

## [2026-11-26] test | Phone version verified against a real project
Backend 101 passed (browser journeys, including the phone journey, on alternate ports), frontend 35 passed.
No code changes. Pages: [testing](testing.md).

## [2026-11-26] design | Gigi look across the site
Branch `feature/gigi-design`: 13 public pages in the Gigi template's layout with Atelier text (commit `6e9db96`),
and the app screens restyled through the tokens in `frontend/css/app.css`, with a photo beside the sign-in form.
Backend 103 passed (including two new public-page browser tests, on alternate ports), frontend 35 passed.
Pages checked at 1280 and 360 px in Chrome; not checked on a real phone. Pages: [design](design.md),
[decisions](decisions.md), [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] build | Review fixes for the public pages
Hidden duplicate hover labels from screen readers, one `h1` per page, shared header, menu and footer in
`site.js`, loading screen decided before first paint (`intro.js`), the moving line pauses on hover or tap,
About says three steps. Backend 103 passed, frontend 35 passed; after a last CSS fix the browser journeys in
`test_e2e.py` passed again. Still open: the placeholder contact address ([open-items](open-items.md)).

## [2026-11-26] plan | Tests in GitHub Actions
Plan approved by the user: everything runs in CI, a separate Supabase key for CI, report only.
Pages: [decisions](decisions.md).

## [2026-11-26] security | Review of the CI plan and workflow
Security-reviewer agent on the plan (2 high: branch-limited environment, separate key; both adopted), then
security-reviewer and code-reviewer agents on the file (no critical, high or medium security finding; four small
fixes applied), then `security-review` on the commits: no finding. Pages: [security](security.md),
[open-items](open-items.md).

## [2026-11-26] infra | CI workflow and the `ci` environment
`.github/workflows/ci.yml` with jobs `frontend`, `backend`, `backend-unit`; GitHub environment `ci` limited to
`dev` and `main`, holding the Supabase URL and publishable key. Found on the way: `test_consultant.py` imported
`app.main` at module level, so the suite crashed instead of skipping without settings; fixed. Commits `0150113`,
`dff701b`. Pages: [testing](testing.md), [security](security.md), [decisions](decisions.md).

## [2026-11-26] test | CI verified, except the full backend run
Local: backend 100 passed, frontend 31 passed. Clean clone without settings: 22 passed, 78 skipped. On GitHub:
red check on a pull request with a failing test, refusal of a branch outside the environment's rule, failure on a
missing secret, all as intended. The temporary pull request #25 was closed and its branch deleted. Open: a
green `backend` run, waiting for the CI secret key. Pages: [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] docs | Plan export specification added
The plan export feature specification (PNG, PDF and DXF downloads of a saved plan version, with a
conceptual-plan notice and a studio activity event) added as a raw source at `specs/plan-export.md`.
Technical validation (section 10 of the spec) comes before implementation. Pages: [index](index.md).

## [2026-11-26] docs | Pull request #9 merged: plan export specification
A document only (`specs/plan-export.md`, 145 lines), read in full: no code, no secrets. Its "confirmed product
decisions" are the contributor's; the index line now says so. Conflict in this log resolved by keeping both
sides. Frontend 31 passed; the backend suite was not run for a document. Commits `3a7a741`, `b63440f`.
Pages: [index](index.md).

## [2026-11-26] build | Studio branding preview
`branding.html`: logo upload (PNG, JPG, WebP, 2 MB), four colour presets, custom primary, background and
text colours with a contrast check, live preview. Browser only, nothing saved. Frontend 39 passed; manual
check in Chrome. Backend integration and browser journeys not run (Supabase not configured).
Pages: [overview](overview.md), [design](design.md), [open-items](open-items.md).

## [2026-11-26] build | Pull request #8 merged: studio branding preview
Browser-only preview page (`frontend/branding.html`); nothing saved or sent. Static read, then code-reviewer and
security-reviewer agents: no critical or high finding; nine files, no network, storage or dynamic code; CSP as on
the other pages. One medium note on the contrast check and smaller ones are in [open-items](open-items.md); the
contributor's code was not changed. On the merged tree: backend 100 passed, frontend 39 passed. No browser journey
for the page yet. Commits `2552d1d` (merge) and the two that follow it. Pages: [open-items](open-items.md).

The six entries that follow came with pull request #14 and describe work in the contributor's fork. "The user"
in them was the contributor's own user, and the Supabase project and test run were theirs, not this project's.

## [2026-11-26] decision | 3D walkthrough chosen (in the contributor's fork)
The contributor chose a first-person walkthrough, against PRD 3.3. Pages: [decisions](decisions.md),
[open-items](open-items.md).

## [2026-11-26] build | 3D walkthrough in the plan editor
Tests first for the geometry. Commits `5b50e33`, `3a688e3`, `ed51665`. Pages: [overview](overview.md),
[architecture](architecture.md).

## [2026-11-26] security | Review of the walkthrough, and a code review
No security finding. Code review: sharp-angle walls could be crossed, oversized plans froze the tab, Ctrl+S
did not save in 3D. Fixed in `ff3c9bf`, which also fixes the new browser journey (the page's policy blocks
`wait_for_function`). Pages: [security](security.md).

## [2026-11-26] infra | The contributor's own Supabase project
Created by the contributor for their fork, migrations and auth settings applied. Not this project's database.

## [2026-11-26] test | Walkthrough verified (in the contributor's fork)
Backend 100 passed, frontend 49 passed, as reported by the contributor. Pages: [testing](testing.md).

## [2026-11-26] docs | Walkthrough sent as a pull request
No write access to the repository, so the work goes from a fork to `dev` as a pull request. The local
commits were re-authored before publishing, and the hashes above updated. Pages: [log](log.md).

## [2026-11-26] build | Pull request #14 merged: 3D walkthrough in the plan editor
First-person, view-only walkthrough opened from the editor; three.js 0.180.0 vendored. Before any of it ran: the
vendored files compared by SHA-256 with the npm package (identical), the test and editor changes read, then
code-reviewer and security-reviewer agents: no critical or high finding. One medium and four low notes are in
[open-items](open-items.md); the contributor's code was not changed. Six wiki conflicts resolved by keeping both
sides; the contributor's wiki text spoke of "the user", which was re-attributed
([decisions](decisions.md), "From merged pull requests"). On the merged tree: backend 100 passed, frontend 57
passed. Commits `5bb03bf` (merge), `5c86f5b`. Pages: [decisions](decisions.md), [security](security.md),
[testing](testing.md), [open-items](open-items.md).

## [2026-11-26] test | Pull request #19 reviewed, not merged: version comparison
Code-reviewer and security-reviewer agents, then its tests on a trial merge onto `dev`: frontend 63 passed, its
unit and API tests passed, one of its four browser journeys failed (it asserts on text that the stylesheet
uppercases, and a later step cannot pass). Also confirmed in the code: the details panel renders the text "null",
and the comparison and the 3D walkthrough can be open at once. No security finding in the code; the endpoint
reads through RLS. Its wiki recorded "the app is for customers, not internal designers" as the user's decision;
not adopted. A comment on the pull request lists what blocks it; its base was changed from `main` to `dev`.
Nothing of it is on `dev`.

## [2026-11-30] build | dev merged into the Gigi design (branch feature/design)
New branch from `feature/gigi-design` with `dev` at `ac28aff` merged in; both source branches unchanged. Conflicts
in this log and in testing resolved by keeping both sides. Backend 103 passed (on alternate ports), frontend 61
passed. The 3D walkthrough and branding preview were not visually checked with the Gigi look. Not pushed.
Pages: [testing](testing.md).


## [2026-11-30] build | Merge fixes: walkthrough on phones, branding font
Visual check of the merged branch (headless Chrome, 360 to 1280 px) found the 3D walkthrough button hidden on
phones by the phone stylesheet, and `branding.html` not loading the app font. Both fixed, tests first: the phone
journey now opens the walkthrough upright and sideways. Backend 103 passed, frontend 62 passed. Not checked on a
real phone or on signed-in pages by eye. Not pushed. Pages: [testing](testing.md).


## [2026-11-30] security | Review of feature/design, then push to the fork
`security-review` against `origin/main` with one security-reviewer subagent: no high or medium finding. One
hardening note (the Fontshare stylesheet) is in [open-items](open-items.md). The vendored three.js was not
re-checked. The unpublished commits were re-authored with a no-reply address; the merge is `6d4409f`, the fixes
`b1208e7`. `feature/design` pushed to the contributor's fork; no pull request. Pages: [open-items](open-items.md).


## [2026-11-30] docs | Branch feature/gigi-design deleted
Deleted locally and on the contributor's fork at the user's request, after checking that all its commits (last one
`0362170`) are in `feature/design` and finding no open pull request from it. Earlier entries keep the old name.
The Gigi design now lives on `feature/design`. Pages: [log](log.md).


## [2026-11-30] build | feature/design pushed to the fork's dev
At the user's request, a fast-forward of the contributor fork's `dev` to `feature/design`. The shared repository's
`dev` is unchanged and no pull request was opened. Pages: [log](log.md).


## [2026-11-30] docs | Branch feature/mobile deleted
Deleted locally and on the contributor's fork at the user's request, after finding no open pull request from it and
that its last commit (`fca709a`) is in `feature/design`. Earlier entries keep the old name. Pages: [log](log.md).


## [2026-11-30] security | Shared dev (Railway files) merged into feature/design, reviewed
Conflict in this log resolved in date order. Backend 103 passed, frontend 62 passed. A security-reviewer subagent
on the deployment files found no critical, high or medium issue; one low note is in [open-items](open-items.md).


## [2026-11-30] infra | Railway project with dev and production
Plan approved by the user. Project, two services, two environments, four domains and the service settings created;
`dev` deployed from the fork's `dev` branch (commit `2147052`). `production` has only its settings and the two
cross-service variables. Automatic deploys wait for GitHub access. Pages: [deployment](deployment.md),
[index](index.md), [open-items](open-items.md), [security](security.md).

## [2026-11-30] test | Deployed dev verified
Health, CORS, authentication, served files and `config.js` checked; four browser journeys passed against the
deployed site. Pages: [deployment](deployment.md).


## [2026-11-30] infra | Railway GitHub access for the fork
The user installed the Railway GitHub App and connected the `dev` branch to both `dev` services in the dashboard;
root directories and settings read back unchanged. This commit is the push that tests automatic deploys.
Pages: [log](log.md).


## [2026-11-30] infra | Automatic deploys on dev still blocked
Neither `dev` service had a deployment trigger. Creating both through the API was refused: no one in the Railway
project has access to the fork. This corrects the earlier expectation that the dashboard connection was enough; the
wiki-only test push could not show it, because the watch patterns exclude it. Nothing changed in Railway. Pages:
[deployment](deployment.md).


## [2026-11-30] infra | Trigger creation retried, still refused
After the contributor connected GitHub to Railway, the account lists the GitHub login, but creating both `dev`
triggers fails with the same "no one in the project has access" error. Likely cause, not confirmed: the Railway GitHub
App is not allowed on the fork. No test push of code was made. Pages: [log](log.md).


## [2026-11-30] infra | Third Railway trigger attempt refused
Retried after the contributor saved the Railway GitHub App repository access: both `dev` triggers are refused with
the same error. Community reports suggest reinstalling the app; not tried yet. Nothing changed in Railway. Pages:
[log](log.md).


## [2026-11-30] infra | Automatic deploys on dev working
After the Railway GitHub App was installed with access to all of the contributor's repositories, both `dev` triggers
were created. Pushing `62f0889` (two comment lines) deployed both services; health, front page and `config.js` answered.
Frontend tests 62 passed; backend without browser tests 91 passed. The full backend run had 91 passed, 6 browser
tests failed while another local app held ports 8000 and 5500. No security review (comment and wiki changes only).
Pages: [deployment](deployment.md), [open-items](open-items.md).


## [2026-11-30] infra | Railway services moved to EU West
Approved by the contributor as part of creating production. All four service instances now run in Amsterdam only.
The first `dev` backend change kept the old region beside the new one and that deployment failed; after removing the
old region both `dev` services deployed, `/health` and the front page answered 200. The production Supabase project is
not created yet. Pages: [deployment](deployment.md).


## [2026-11-30] infra | Production database and auth settings
The contributor created the production Supabase project. All 6 migrations applied; the 13 public tables have row-level
security and the same client privileges and policy counts as `dev`. Auth settings pushed (production URLs, minimum
password 8, email confirmation on). Supabase URL and publishable key set in Railway `production`, without deploying.
Pages: [deployment](deployment.md).


## [2026-11-30] infra | Production deployed from main
The contributor added the production secret key. Both services connected to the fork's `main` with a trigger each, and
deployed `0888ffc`. Health, served files, `config.js`, CORS, authentication and a database read checked; sign-up and
browser journeys not run. `main` was not moved. A push to `main` has not yet tested its automatic deploy.
Pages: [deployment](deployment.md), [open-items](open-items.md).


## [2026-11-30] infra | Trial checked, two CI secrets added
Railway is on a trial: 27 days and about 5 USD of credit left. `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` (development
values) added to the fork's `ci` environment. The secret key is still needed before CI can pass and before deploys can
wait for it. The contributor reported that the deployment works, without listing the steps tried. Pages: [log](log.md).


## [2026-11-30] build | Download the plan as a PNG
Plan approved by the contributor; commit `b717e49` on `feature/plan-png-export`. Backend and browser tests 104 passed
(temporary copy on ports 8111 and 5611, deleted afterwards), frontend 65 passed. Security review of this commit: no
high or medium finding (done in the main session). Not merged to `dev`. Pages: [overview](overview.md),
[testing](testing.md).


## [2026-11-30] infra | PNG download released to dev
At the contributor's request the fork's `dev` was fast-forwarded to `464af9e`. Both `dev` services deployed; health
answered 200, and on the deployed site a guest draft downloaded as a PNG on desktop and phone widths. `production`
unchanged. Pages: [overview](overview.md).


## [2026-11-30] infra | PNG download released to production
At the contributor's request the fork's `main` was fast-forwarded to `8a084bb`; its automatic deploy worked for both
`production` services. Health 200, a database read answered, pages 200, and a guest draft downloaded as a PNG at desktop
and phone widths on the live site. Signed-in use was not tested there. Pages: [overview](overview.md),
[deployment](deployment.md).
