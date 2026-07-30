# Habitia Backend — Sprint 1 (Milestone 3)

**Team 054 (CosTan)** — AI-Powered Residential Society Management Platform.

This is the Flask REST API covering Sprint 1 scope: **Epic 1 (Financial
Management)**, **Epic 2 (Security & Visitor Management)**, and **Epic 3
(Complaint & Work Management)**, plus the auth/RBAC foundation and a
rule-based prototype of Story 6.7 (Smart Complaint Routing). See
[`docs/user_feedback_and_next_sprint.md`](docs/user_feedback_and_next_sprint.md)
for what's planned in Sprint 2.

## Tech stack

| Layer | Choice |
|---|---|
| Framework | Flask 3 |
| ORM | Flask-SQLAlchemy |
| Auth | Flask-JWT-Extended (JWT, role claim embedded at login) |
| Validation | marshmallow |
| Database | SQLite (dev/test) — swap `DATABASE_URL` for Postgres in production, no code changes needed |
| Testing | pytest + pytest-cov |
| API docs | OpenAPI 3.0 (`docs/openapi.yaml`), Swagger-compatible |

## Project layout

```
app/
  config.py          Environment-based config (development/testing/production)
  extensions.py       db / jwt / cors singletons
  models/             SQLAlchemy models — one file per ER-diagram cluster
  schemas/            marshmallow request validation, one file per epic
  services/           Business logic (kept out of routes — unit-testable, reusable)
  routes/             Flask blueprints — thin: parse -> call service -> respond
  utils/              Error envelope, success envelope, RBAC decorator, pagination
  seed.py             Demo data matching the Milestone 2 frontend mock store
tests/                pytest suite, one file per epic, 48 tests
docs/
  openapi.yaml            Swagger-compatible API spec, every endpoint mapped to its user story
  test_case_matrix.md      Test cases in [API / Inputs / Expected / Actual / Result] format
  pytest_run_output.txt   Raw output of the last full test run (unedited)
  user_feedback_and_next_sprint.md
run.py               Dev server entry point + CLI commands (seed, init-db)
```

## Setup

### 1. Clone and enter the backend folder
```bash
git clone <your-repo-url>
cd habitia/backend      # adjust to wherever this folder lands in the monorepo
```

### 2. Create a virtual environment
**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```
**Windows**
```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
# edit .env if you want non-default secrets; defaults work fine for local dev
```

### 5. Create and seed the database
```bash
flask --app run seed
```
This drops and recreates all tables, then loads demo data: 5 role-login
accounts, 2 flats, 2 residents, sample maintenance bills/expenses, and one
pre-routed complaint. **Demo login password for every seeded account:
`Habitia@123`** (dev-only — never reuse in a real deployment).

| Email | Role |
|---|---|
| `secretary@habitia.test` | secretary |
| `treasurer@habitia.test` | treasurer |
| `security@habitia.test` | security |
| `resident@habitia.test` | resident (Anita Sharma, flat B-1204) |
| `karan.mehta@habitia.test` | resident (Karan Mehta, flat A-0902) |
| `committee@habitia.test` | committee |

### 6. Run the dev server
```bash
python run.py
```
API is now live at `http://localhost:5000`. Try:
```bash
curl http://localhost:5000/api/v1/health
```

### 7. Try it end-to-end
```bash
# Log in
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"resident@habitia.test","password":"Habitia@123"}'

# Use the returned access_token
curl http://localhost:5000/api/v1/bills/my \
  -H "Authorization: Bearer <token>"
```

## Going live with real data (instead of seeded demo data)

`flask seed` is for local development and demos only — it wipes the
database and fills it with fictional data (Green Valley Heights, Anita
Sharma, etc.). There was, until now, no way to create *real* accounts,
flats, or society details at all — only the seed script could. That gap
is now closed:

### 1. Bootstrap the very first real account

You can't create a real secretary account through the API before any
account exists to authenticate the request — that's what this command is
for. Run it once, against an empty database:

```bash
flask --app run bootstrap \
  --society-name "Your Society's Real Name" \
  --secretary-name "Your Name" \
  --secretary-email "you@example.com"
```

This prints a random temporary password **once** — it isn't stored in
plaintext anywhere, and can't be retrieved again, so copy it immediately.

### 2. Log in and set a real password

```bash
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"you@example.com","password":"<the printed temp password>"}'
```

The response's `user.must_change_password` will be `true`. Change it:

```bash
curl -X POST http://localhost:5000/api/v1/auth/change-password \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{"current_password":"<temp password>","new_password":"<your real password>"}'
```

### 3. Configure your real society, flats, and people

All secretary-only, all real:

```bash
# Society details
curl -X PATCH http://localhost:5000/api/v1/society -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Your Society Ltd","address":"Real address","total_blocks":3}'

# Add a real flat
curl -X POST http://localhost:5000/api/v1/flats -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"flat_number":"A-101","block_name":"A","floor_no":1}'

# Create a real resident account for that flat
curl -X POST http://localhost:5000/api/v1/users -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Real Resident Name","email":"resident@realdomain.com","role":"resident","flat_id":1}'
```
The user-creation response includes a one-time `temporary_password` —
share it with that person out of band (they'll be forced to change it on
first login, same as the secretary was).

Repeat for treasurer/security/committee accounts (no `flat_id` needed for
non-resident roles), and for every real flat.

### What this does and doesn't give you

- **Does:** every one of the 6 epics' data now reflects your real society
  the moment you create it through these endpoints — real bills, real
  complaints, real visitor logs, all scoped correctly by real RBAC.
- **Doesn't (yet):** an admin *UI* for steps 3 — today this is API-only
  (curl/Postman). A "Manage Flats" / "Manage Users" screen for the
  secretary role is the natural next addition; see
  `docs/user_feedback_and_next_sprint.md`.
- **Historical data** (past expenses, past bills, past complaints) has no
  bulk-import endpoint. For a mid-year go-live, you'd enter recent history
  through the normal create endpoints (`POST /expenses`, etc.) — there's
  no bulk-CSV-upload capability yet.

### Verifying everything works, end to end

```bash
python scripts/audit_features.py
```
Exercises every endpoint across every epic with the appropriate role and
prints a clean PASS/FAIL report (41 checks, all passing as of this
submission) — a good sanity check after any change, real deployment or
otherwise.

## Running the tests

```bash
python -m pytest -v --cov=app --cov-report=term-missing
```
48 tests, ~95% statement coverage on `app/`. See
[`docs/pytest_run_output.txt`](docs/pytest_run_output.txt) for the last
captured run and [`docs/test_case_matrix.md`](docs/test_case_matrix.md)
for the same results in the milestone's required table format.

## API documentation

[`docs/openapi.yaml`](docs/openapi.yaml) is Swagger/OpenAPI 3.0.3 compatible
— paste it into [editor.swagger.io](https://editor.swagger.io) or run
locally:
```bash
pip install swagger-ui-py   # optional, any Swagger UI works
```
Every operation has an `x-user-story` field mapping it to its Milestone 1
SMART user story (e.g. `"1.1"`, `"2.2"`), so grading can cross-reference
directly.

## Design notes / scope decisions

- **Role model:** a user has exactly one role (`secretary | treasurer |
  security | resident | committee`), matching both the ER diagram and the
  frontend's `src/config/roles.js`. A committee member is not
  automatically also a resident in this schema — consistent with how the
  Milestone 2 ER diagram modelled it.
- **`ComplaintAssignment.assigned_staff_id`** exists (per the submitted ER
  diagram) but isn't populated by any Sprint 1 endpoint — Staff Management
  is Epic 5, out of this sprint's scope. Only vendor assignment (via the
  Story 6.7 routing prototype) is active.
- **Smart complaint routing** (`app/services/routing_service.py`) is a
  deliberately simple, auditable rule (category → vendor service_type),
  mirroring the frontend prototype's existing routing table. It's a
  placeholder for a real classifier in Sprint 2 — see the docstring in
  that file for the upgrade path.
- **OTP visibility:** the OTP code is returned only in the visitor-pass
  *creation* response (for the resident to relay to their guest). No other
  endpoint — including the security guard's list view — ever returns it,
  or the verification step would be meaningless.

## What's next (Sprint 2 / Milestone 4)

See [`docs/user_feedback_and_next_sprint.md`](docs/user_feedback_and_next_sprint.md).
