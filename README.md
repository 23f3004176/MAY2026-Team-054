<div align="center">

<img src="frontend/public/icons/habitia-icon.svg" width="72" alt="Habitia logo" />

# Habitia

**AI-powered residential society management, for every role that keeps a society running.**

[![CI](https://github.com/23f3004176/MAY2026-Team-054/actions/workflows/ci.yml/badge.svg)](https://github.com/23f3004176/MAY2026-Team-054/actions/workflows/ci.yml)
[![Backend Tests](https://img.shields.io/badge/backend%20tests-205%20passing-brightgreen)](backend/docs/pytest_run_output.txt)
[![Coverage](https://img.shields.io/badge/coverage-94%25-brightgreen)](backend/docs/pytest_run_output.txt)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Vue 3](https://img.shields.io/badge/frontend-Vue%203-42b883)](frontend)
[![Flask 3](https://img.shields.io/badge/backend-Flask%203-000000)](backend)

[Live demo accounts](#demo-accounts) · [Quick start](#quick-start) · [API docs](#api-documentation) · [Screenshots](#screenshots)

</div>

---

## Overview

Habitia replaces the spreadsheets, WhatsApp groups, and paper registers that most residential societies run on with a single role-aware platform. One backend, five role-scoped experiences — **Resident, Society Secretary, Treasurer, Security Guard, and Committee Member** — each with the dashboard and workflows that role actually needs, nothing more.

It's a full-stack build: a **Vue 3** single-page app talks to a **Flask REST API** backed by **PostgreSQL**, with **Redis + Celery** handling background email and scheduled jobs, and **Google Gemini** powering the optional AI features. Every AI-dependent route degrades cleanly instead of breaking when no API key is configured, so the rest of the product is never held hostage by a third-party quota.

Built by **Team 054 (CosTan)** for the IITM BS in Data Science & Applications Software Engineering course.

## Features

| Epic | What it covers |
| --- | --- |
| **Finance** | Maintenance bills, online payments, expense records, treasury ledger, financial dashboard |
| **Security** | OTP-verified visitor entry, visitor pre-approval, walk-in logging, courier handoff tracking |
| **Complaints** | Raise, track, resolve, reassign — with rule-based smart routing to the right vendor |
| **Community** | Announcements, a document repository, and polls with live voting |
| **Operations** | Staff attendance, utility meter readings, maintenance work-progress tracking |
| **AI-powered** | Chat assistant, receipt scanner, cash-flow forecasting, auto-generated financial reports & meeting minutes |
| **Onboarding** | Society setup, real flat/user provisioning, and role-based account bootstrapping (no hardcoded demo data required to go live) |

Five roles, one codebase, RBAC enforced end-to-end — every route on the backend checks role before it checks anything else.

## Screenshots

<table>
<tr>
<td><img src="docs/screenshots/00-login.png" width="280" alt="Login screen" /><br/><sub>Login</sub></td>
<td><img src="docs/screenshots/01-resident-dashboard.png" width="280" alt="Resident dashboard" /><br/><sub>Resident dashboard</sub></td>
<td><img src="docs/screenshots/10-secretary-finance.png" width="280" alt="Secretary finance view" /><br/><sub>Secretary — finance</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/22-security-visitor-gate.png" width="280" alt="Security visitor gate" /><br/><sub>Security — visitor gate</sub></td>
<td><img src="docs/screenshots/08-resident-ai-chatbot.png" width="280" alt="AI chatbot" /><br/><sub>AI assistant</sub></td>
<td><img src="docs/screenshots/20-treasurer-ai-forecast.png" width="280" alt="AI cash forecast" /><br/><sub>AI cash forecast</sub></td>
</tr>
</table>

More in [`docs/screenshots/`](docs/screenshots) — 27 screens across all five roles.

## Tech stack

| Layer | Choices |
| --- | --- |
| **Frontend** | Vue 3 (`<script setup>`), Vue Router, Pinia, Vite 6, vite-plugin-pwa, GSAP, Lucide icons |
| **Backend** | Flask 3, Flask-SQLAlchemy, Flask-JWT-Extended, marshmallow, gunicorn |
| **Data & jobs** | PostgreSQL (SQLite for local dev/tests), Redis, Celery (worker + beat) |
| **AI** | Google Gemini (chat, receipt OCR, report/MoM generation) — feature-partitioned API keys, graceful 503 when unset |
| **Testing** | pytest + pytest-cov (backend), Playwright (frontend e2e smoke) |
| **CI** | GitHub Actions — backend tests, OpenAPI spec validation, frontend build, ruff lint |

## Architecture

```mermaid
flowchart LR
    subgraph Client
        A[Vue 3 SPA<br/>Pinia + Vue Router]
    end
    subgraph API["Flask REST API (JWT + RBAC)"]
        B[10 blueprints<br/>auth · finance · security · complaints<br/>community · operations · onboarding · ai · vendors · meta]
    end
    C[(PostgreSQL)]
    D[(Redis)]
    E[Celery worker + beat]
    F[Google Gemini API]

    A -- HTTPS / JSON --> B
    B --> C
    B --> D
    D --> E
    E -- email / scheduled jobs --> B
    B -. optional, feature-gated .-> F
```

Each backend route is thin by design: parse the request → hand off to a service module → return a standard success/error envelope. Business logic lives in `app/services/`, so it's unit-testable without a request context.

## Demo accounts

Every seeded account shares the password **`Habitia@123`**.

| Role | Email | Try |
| --- | --- | --- |
| Resident | `resident@habitia.test` | Pay dues, pre-approve a visitor, raise a complaint, vote in a poll |
| Society Secretary | `secretary@habitia.test` | Post an announcement, manage staff, review complaints, generate a report |
| Treasurer | `treasurer@habitia.test` | Scan a receipt, log an expense, run a cash-flow forecast |
| Security Guard | `security@habitia.test` | Verify a visitor OTP, log a walk-in, hand off a courier |
| Committee Member | `committee@habitia.test` | Review finances, forecasts, and open polls |

## Quick start

Two supported paths. **Docker** is one command and needs nothing installed but Docker; **manual** needs Python 3.11+ and Node 20+. Both end with a browser at <http://localhost:5173> and a working login — no extra setup steps, no `.env` editing required.

### Docker (recommended)

Requires Docker Desktop / Docker Engine with **Compose v2.24 or newer** (`docker compose version`). Spins up the frontend, backend, Postgres, Redis, and both Celery processes.

```bash
git clone https://github.com/23f3004176/MAY2026-Team-054.git
cd MAY2026-Team-054
docker compose -f backend/docker-compose.yml up --build -d
```

That's the whole thing. On first boot the backend container creates its tables and loads the demo society automatically, so you can log in immediately with the [demo accounts](#demo-accounts) above. The initial `--build` pulls images and installs dependencies — expect **3–5 minutes** before the frontend answers. Watch it finish with:

```bash
docker compose -f backend/docker-compose.yml logs -f backend
# wait for: [init_db] Empty database seeded.  →  then Listening at: http://0.0.0.0:5000
```

| Service | URL |
| --- | --- |
| Frontend | <http://localhost:5173> |
| Backend API | <http://localhost:5000/api/v1> |
| Swagger UI | <http://localhost:5000/api/docs> |
| Health check | <http://localhost:5000/api/v1/health> |

Your data survives restarts (`docker compose ... up -d` / `down`); the seed only runs against an empty database. To wipe and start clean, add `-v`: `docker compose -f backend/docker-compose.yml down -v`.

A `backend/.env` file is **optional** — the stack runs on the defaults in `app/config.py`. Create one (`cp backend/.env.example backend/.env`) only to add a free Gemini key for the AI features or to set real secrets.

> The Compose frontend service runs Vite's dev server (hot reload, convenient for local evaluation) rather than a production static build — see [Production readiness](#production-readiness--honest-assessment) below before deploying it as-is.

### Manual setup

Two terminals. The backend must be seeded **before** the frontend is useful — the login screen talks to the real API, so an unseeded database gives you a login form that rejects every credential.

**Terminal 1 — backend**
```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
flask --app run seed         # creates + seeds the database with demo data (run once)
python run.py                # → http://localhost:5000
```

**Terminal 2 — frontend**
```bash
cd frontend
npm ci
npm run dev                  # → http://localhost:5173
```

Neither `.env` file is required for local development — the defaults already point the frontend at `http://127.0.0.1:5000/api/v1`, where `python run.py` serves. Copy the examples only if you want to change something:

```bash
cp backend/.env.example backend/.env      # Gemini key, secrets, Postgres URL
cp frontend/.env.example frontend/.env    # VITE_API_BASE_URL, if the backend isn't on :5000
```

### Verify it's up

```bash
curl http://localhost:5000/api/v1/health
# {"success":true,"data":{"status":"ok","service":"habitia-backend"}}

curl -X POST http://localhost:5000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"resident@habitia.test","password":"Habitia@123"}'
# {"success":true,"data":{"access_token":"eyJ...","user":{...}}}
```

If health returns `ok` but login fails, the database has no data — see the first row of the table below.

### Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Login says invalid credentials; backend logs show `no such table: user` or `relation "user" does not exist` | Database was never created/seeded. `/health` still returns 200 because it doesn't touch the DB. | Manual: `flask --app run seed`. Docker: `docker compose -f backend/docker-compose.yml exec backend python -m scripts.init_db` |
| Login spins, browser console shows `Failed to fetch` / `ERR_CONNECTION_REFUSED` | Frontend is pointed at the wrong API port. | Ensure the backend is on `:5000` and `frontend/.env` (if you created one) reads `VITE_API_BASE_URL=http://127.0.0.1:5000/api/v1` |
| `docker compose` errors on `env_file` / `required` | Compose older than v2.24. | Upgrade Compose, or just create the file: `cp backend/.env.example backend/.env` |
| `Bind for 0.0.0.0:5000 failed: port is already allocated` (macOS often: AirPlay Receiver) | Port 5000 or 5173 in use. | Free the port, or run the backend elsewhere: `PORT=5050 python run.py` + set `VITE_API_BASE_URL` to match |
| AI screens return `503 AI_UNAVAILABLE` | No `GEMINI_API_KEY` set — by design. | Add a free key from <https://aistudio.google.com> to `backend/.env`; every non-AI feature works without it |
| AI screens return 503 saying none of the configured models are available | Google retires models for **newly-issued** keys. A retired model still shows up in the ListModels catalogue but 404s when called, so this happens even with a valid key. | Set `GEMINI_MODEL=gemini-flash-latest` in `backend/.env`, then recreate the containers: `docker compose -f backend/docker-compose.yml up -d --force-recreate backend celery_worker celery_beat`. The client already falls back through `GEMINI_MODEL_FALLBACKS`, so this only bites if every candidate is retired. |
| Frontend container serves stale code or fails on missing deps | `node_modules` volume is out of sync after a dependency change. | `docker compose -f backend/docker-compose.yml down -v && docker compose -f backend/docker-compose.yml up --build -d` |

### Going live with real society data

`flask seed` is for local demos only — it wipes the database. To bootstrap a real deployment instead of the fictional "Green Valley Heights" dataset, see [`backend/README.md`](backend/README.md#going-live-with-real-data-instead-of-seeded-demo-data) for the one-time `flask bootstrap` command and the onboarding API that follows it.

## Environment variables

Set in `backend/.env` (see `backend/.env.example` for the full annotated list):

| Variable | Required | Purpose |
| --- | --- | --- |
| `SECRET_KEY`, `JWT_SECRET_KEY` | Yes, in production | Flask session / JWT signing |
| `DATABASE_URL` | Recommended | Postgres connection string — falls back to a local SQLite file |
| `GEMINI_API_KEY` (+ per-feature variants) | No | Enables chat, receipt scanning, AI reports; features degrade to a clean `503` without it |
| `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`, `REDIS_URL` | No | Defaults assume local Redis |
| `EMAIL_BACKEND` | No | `console` (default, logs only) or `smtp` for real email delivery |

## Testing

```bash
# Backend — 205 tests, 94% statement coverage
cd backend
python -m pytest -v --cov=app --cov-report=term-missing

# Backend — live endpoint audit against a running server
python scripts/audit_features.py

# Frontend — Playwright e2e smoke suite (needs backend + seeded DB running)
cd frontend
npm run test:e2e
```

GitHub Actions runs the backend suite, validates the OpenAPI spec, builds the frontend, and lints on every push — see [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## API documentation

The full API is documented as OpenAPI 3.0 in [`backend/docs/openapi.yaml`](backend/docs/openapi.yaml) — every operation is tagged with the user story it fulfills. Explore it via:

- Swagger UI at `http://localhost:5000/api/docs` once the backend is running, or
- pasting the spec into [editor.swagger.io](https://editor.swagger.io)

79 documented operations across 52 paths and 10 blueprints (`auth`, `finance`, `security`, `complaints`, `community`, `operations`, `ai`, `onboarding`, `vendors`, `meta`).

## Project structure

```
MAY2026-Team-054/
├── frontend/            Vue 3 SPA
│   ├── src/
│   │   ├── views/         role-specific screens (finance/, security/, complaints/, community/, operations/, ai/)
│   │   ├── stores/         Pinia — auth session + backend data adapters
│   │   ├── components/     AppLayout, StatCard, PageHeader, AppModal, motion primitives
│   │   └── config/roles.js   role → navigation/permission definitions
│   └── tests/e2e/          Playwright smoke tests
├── backend/              Flask REST API
│   ├── app/
│   │   ├── routes/         blueprints — thin, RBAC-guarded
│   │   ├── services/        business logic, unit-tested independent of Flask
│   │   ├── models/          SQLAlchemy models, one file per ER-diagram cluster
│   │   ├── schemas/         marshmallow request validation
│   │   └── tasks/           Celery jobs (email, scheduled)
│   ├── tests/               pytest suite, one file per epic
│   └── docs/                 openapi.yaml, test matrix, audit script output
├── docs/                 Release notes, screenshots, accessibility QA
├── DESIGN.md             Design system & UI principles
└── PRODUCT.md            Product brief, roles, brand voice
```

## Production readiness — honest assessment

Habitia is **substantially more than a classroom prototype**: it has a real JWT + RBAC-secured API, 205 passing backend tests at 94% coverage, a validated OpenAPI spec, containerized services with health checks, graceful AI degradation, anti-enumeration login handling, and hashed (never plaintext) passwords. It is **not** yet a drop-in production deployment without a few standard hardening steps first:

| Area | Current state | Before a real production launch |
| --- | --- | --- |
| Database schema changes | `db.create_all()` / seed drop-and-recreate, no migration history | Add Alembic (Flask-Migrate) so schema changes don't require manual intervention |
| CORS | Wide open (`origins: "*"`) in `app/__init__.py` | Restrict to the deployed frontend's real origin |
| Frontend Docker image | Runs `npm run dev` (Vite dev server) | Build a static bundle (`npm run build`) and serve it via nginx/Caddy behind TLS |
| Login throttling | Rate limiting exists for AI chat only | Extend the existing Redis-backed limiter to `/auth/login` to blunt brute-force attempts |
| Bulk data import | No CSV/bulk-import endpoint for historical bills/expenses | Fine for a fresh society; needed for a mid-year migration |
| Admin UI for onboarding | Real flat/user setup is API-only (curl/Postman) today | A "Manage Flats / Users" screen for the Secretary role |
| Observability | Basic `/health` endpoint only | Structured logging + error tracking (e.g. Sentry) for a live deployment |

None of these are large lifts — the codebase's separation of concerns (routes → services → models) makes each one a contained, incremental change rather than a rewrite. Full scope notes and what's planned next live in [`backend/docs/user_feedback_and_next_sprint.md`](backend/docs/user_feedback_and_next_sprint.md).

## Team

**Team 054 — CosTan**, IITM BS in Data Science & Applications, Software Engineering course.

## License

Released under the [MIT License](LICENSE).
