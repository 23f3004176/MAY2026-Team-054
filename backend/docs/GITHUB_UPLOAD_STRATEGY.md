# Habitia Backend — 8-PR GitHub Upload Guide

**Repo:** `github.com/23f3004176/MAY2026-Team-054`  
**Executor:** Aditya Kumar (`23f3004176`)  
**Code Reviewer:** Muktavali Rao (`23f1001172`) or Abhijay Sharma (`23f3002675`)

---

## The Speed Trick

Since the entire `backend/` directory is **brand new** (doesn't exist in main), all 8 branches add **non-overlapping files**. This means:

1. Create ALL 8 branches from `main` in one sitting
2. Push ALL 8 branches
3. Create ALL 8 PRs on GitHub
4. Assign code reviewer to ALL 8 at once
5. Reviewer approves them in order
6. **Merge in order** (PR1 then PR2 then PR3 ... then PR8)

**No merge conflicts** because each PR adds different files to `backend/`.

---

## Step 0: One-Time Setup

```bash
# Clone the repo (if not already cloned)
git clone https://github.com/23f3004176/MAY2026-Team-054.git
cd MAY2026-Team-054
git checkout main
git pull origin main

# Copy the entire extracted backend into backend/ folder
# (from your habitia-backend zip into MAY2026-Team-054/backend/)
# Use Windows Explorer or:
# xcopy /E /I "d:\antigravity - habitia\habitia-backend\habitia-backend" "backend"
```

> **IMPORTANT:** Before any git add, make sure `backend/.gitignore` exists with:
> ```
> instance/
> __pycache__/
> *.pyc
> .env
> *.db
> venv/
> .pytest_cache/
> htmlcov/
> ```

---

## PR 1 of 8 — Backend Foundation and Config

**Branch:** `feat/backend-foundation`

```bash
git checkout main
git checkout -b feat/backend-foundation

git add backend/requirements.txt
git add backend/run.py
git add backend/pytest.ini
git add backend/.env.example
git add backend/.gitignore
git add backend/app/__init__.py
git add backend/app/config.py
git add backend/app/extensions.py
git add backend/app/utils/__init__.py
git add backend/app/utils/context.py
git add backend/app/utils/decorators.py
git add backend/app/utils/errors.py
git add backend/app/utils/responses.py

git commit -m "feat(backend): project setup, config, and utility layer

- Flask 3 app factory with environment-based config
- JWT auth infrastructure (Flask-JWT-Extended)
- RBAC decorator, error envelope, and response helpers
- requirements.txt with all dependencies
- Dev server entry point (run.py)"

git push -u origin feat/backend-foundation
```

**GitHub PR:**
- **Title:** `feat(backend): Project Foundation and Configuration`
- **Description:**
  ```
  ## Summary
  Sets up the Flask 3 backend project structure with app factory, config,
  JWT infrastructure, RBAC decorators, and standardized error/response utilities.

  ## Files
  - backend/app/__init__.py - App factory
  - backend/app/config.py - Dev/test/prod config
  - backend/app/utils/ - Error handling, auth decorators, response helpers
  - backend/requirements.txt, run.py, pytest.ini, .env.example

  ## How to verify
  cd backend && pip install -r requirements.txt && python run.py
  ```
- **Reviewer:** Assign to `23f1001172` (Muktavali Rao)
- **Merge:** Can merge immediately (no dependencies)

---

## PR 2 of 8 — Database Models

**Branch:** `feat/backend-models`

```bash
git checkout main
git checkout -b feat/backend-models

git add backend/app/models/__init__.py
git add backend/app/models/base.py
git add backend/app/models/society.py
git add backend/app/models/user.py
git add backend/app/models/finance.py
git add backend/app/models/security.py
git add backend/app/models/complaints.py
git add backend/app/models/community.py
git add backend/app/models/operations.py

git commit -m "feat(backend): SQLAlchemy models for all 6 epics

- Society and Flat (core)
- User, Role, and ResidentProfile (auth)
- Expense, MaintenanceBill, Payment (Epic 1)
- Visitor, VisitorPass, VisitorOTP, Courier (Epic 2)
- Complaint, ComplaintCategory, Vendor, ComplaintAssignment (Epic 3)
- Announcement, Document, Poll, PollOption, PollVote (Epic 4)
- StaffMember, UtilityMeterReading, WorkItem (Epic 5)"

git push -u origin feat/backend-models
```

**GitHub PR:**
- **Title:** `feat(backend): Database Models - All 6 Epics`
- **Description:**
  ```
  ## Summary
  Complete SQLAlchemy model layer covering all 6 epics from Milestone 1.
  Models are grouped by domain (one file per epic cluster).

  ## Models added
  - Core: Society, Flat
  - Auth: Role, User, ResidentProfile
  - Epic 1: ExpenseCategory, Expense, MaintenanceBill, Payment
  - Epic 2: Visitor, VisitorPass, VisitorOTP, Courier
  - Epic 3: ComplaintCategory, Vendor, Complaint, ComplaintAssignment, ComplaintUpdate
  - Epic 4: Announcement, Document, Poll, PollOption, PollVote
  - Epic 5: StaffMember, UtilityMeterReading, WorkItem
  ```
- **Reviewer:** Assign to `23f1001172`
- **Merge:** After PR 1

---

## PR 3 of 8 — Auth and Schemas

**Branch:** `feat/backend-auth`

```bash
git checkout main
git checkout -b feat/backend-auth

git add backend/app/schemas/__init__.py
git add backend/app/schemas/auth.py
git add backend/app/schemas/onboarding.py
git add backend/app/services/__init__.py
git add backend/app/services/auth_service.py
git add backend/app/routes/__init__.py
git add backend/app/routes/auth.py
git add backend/tests/conftest.py
git add backend/tests/test_auth.py

git commit -m "feat(backend): authentication module with JWT login and RBAC

- Login, profile, change-password, forgot/reset-password endpoints
- marshmallow schemas for request validation
- Auth service with bcrypt password hashing
- Anti-enumeration design (same error for wrong email vs wrong password)
- 8 automated tests covering positive and negative paths"

git push -u origin feat/backend-auth
```

**GitHub PR:**
- **Title:** `feat(backend): Authentication - Login, JWT, and RBAC`
- **Description:**
  ```
  ## Summary
  Complete auth module: login -> JWT -> role-gated access.

  ## Endpoints
  - POST /api/v1/auth/login
  - GET/PATCH /api/v1/auth/me
  - POST /api/v1/auth/change-password
  - POST /api/v1/auth/forgot-password, /reset-password

  ## Tests: 8 (all passing)
  - Login success, wrong password, unknown email, missing fields, bad email format
  - Profile access with/without token
  ```
- **Reviewer:** Assign to `23f3002675` (Abhijay Sharma)
- **Merge:** After PR 2

---

## PR 4 of 8 — Epic 1: Financial Management

**Branch:** `feat/backend-finance`

```bash
git checkout main
git checkout -b feat/backend-finance

git add backend/app/schemas/finance.py
git add backend/app/services/finance_service.py
git add backend/app/services/cache_service.py
git add backend/app/routes/finance.py
git add backend/tests/test_finance.py

git commit -m "feat(backend): Epic 1 - expenses, dashboard, bill payment

- CRUD for society expenses (role-restricted to treasurer)
- Cached financial dashboard (Redis-backed)
- Maintenance bill listing (resident-scoped, no cross-resident leakage)
- Bill payment with idempotency (409 on double-pay)
- 15 automated tests including role checks and edge cases"

git push -u origin feat/backend-finance
```

**GitHub PR:**
- **Title:** `feat(backend): Epic 1 - Financial Management`
- **Description:**
  ```
  ## User Stories
  - Story 1.1: Record society expenses
  - Story 1.2: View financial dashboard
  - Story 1.3: Pay maintenance bills online

  ## Endpoints
  - POST/GET/PATCH/DELETE /api/v1/expenses
  - GET /api/v1/finance/dashboard (cached)
  - GET /api/v1/bills/my, GET /api/v1/bills/all
  - POST /api/v1/bills/{id}/pay, POST /api/v1/bills/generate

  ## Tests: 15 passing
  ```
- **Reviewer:** Assign to `23f1001172`
- **Merge:** After PR 3

---

## PR 5 of 8 — Epic 2: Security and Visitor Management

**Branch:** `feat/backend-security`

```bash
git checkout main
git checkout -b feat/backend-security

git add backend/app/schemas/security.py
git add backend/app/services/security_service.py
git add backend/app/routes/security.py
git add backend/tests/test_security.py

git commit -m "feat(backend): Epic 2 - OTP visitor verification, courier tracking

- Pre-approve visitors with auto-generated OTP
- OTP verification at gate (single-use for single-visit, reusable for recurring)
- Walk-in visitor logging
- Courier tracking with collection confirmation
- 24 automated tests including cross-flat isolation and conflict detection"

git push -u origin feat/backend-security
```

**GitHub PR:**
- **Title:** `feat(backend): Epic 2 - Security and Visitor Management`
- **Description:**
  ```
  ## User Stories
  - Story 2.1: OTP-based visitor verification at gate
  - Story 2.2: Pre-approve visitors with pass generation
  - Story 2.3: Courier tracking and collection

  ## Endpoints
  - POST/GET /api/v1/visitor-passes
  - POST /api/v1/visitor-passes/{id}/verify-otp
  - PATCH /api/v1/visitor-passes/{id}/mark-inside
  - POST /api/v1/visitor-passes/walk-in
  - POST/GET /api/v1/couriers, PATCH /couriers/{id}/collect

  ## Tests: 24 passing
  ```
- **Reviewer:** Assign to `23f3002675`
- **Merge:** After PR 4

---

## PR 6 of 8 — Epic 3: Complaints and Vendors

**Branch:** `feat/backend-complaints`

```bash
git checkout main
git checkout -b feat/backend-complaints

git add backend/app/schemas/complaints.py
git add backend/app/schemas/vendors.py
git add backend/app/services/complaint_service.py
git add backend/app/services/routing_service.py
git add backend/app/services/vendor_service.py
git add backend/app/routes/complaints.py
git add backend/app/routes/vendors.py
git add backend/app/routes/meta.py
git add backend/tests/test_complaints.py
git add backend/tests/test_vendors_and_bills.py
git add backend/tests/test_meta.py

git commit -m "feat(backend): Epic 3 - complaints with auto-routing, vendor management

- Raise complaints with rule-based auto-routing to vendors (Story 6.7 prototype)
- Complaint lifecycle: open -> in-progress -> resolved -> closed
- Vendor CRUD for secretary/treasurer
- Meta endpoints for category lookups
- Cross-resident isolation (resident sees only own complaints)
- 14 complaint tests + 16 vendor/bill tests + 3 meta tests"

git push -u origin feat/backend-complaints
```

**GitHub PR:**
- **Title:** `feat(backend): Epic 3 - Complaints and Vendor Management`
- **Description:**
  ```
  ## User Stories
  - Story 3.1: Raise complaints with auto-routing
  - Story 3.2: Track and resolve complaints
  - Story 3.3: View complaints with filters
  - Story 6.7: Smart complaint routing (rule-based prototype)

  ## Endpoints
  - POST/GET /api/v1/complaints, GET/PATCH /complaints/{id}
  - POST/GET/PATCH/DELETE /api/v1/vendors
  - GET/POST /api/v1/meta/expense-categories
  - GET/POST /api/v1/meta/complaint-categories

  ## Tests: 33 passing
  ```
- **Reviewer:** Assign to `23f1001172`
- **Merge:** After PR 5

---

## PR 7 of 8 — Epics 4 and 5: Community and Operations

**Branch:** `feat/backend-community-ops`

```bash
git checkout main
git checkout -b feat/backend-community-ops

git add backend/app/schemas/community.py
git add backend/app/schemas/operations.py
git add backend/app/services/community_service.py
git add backend/app/services/operations_service.py
git add backend/app/routes/community.py
git add backend/app/routes/operations.py
git add backend/tests/test_community.py
git add backend/tests/test_operations.py

git commit -m "feat(backend): Epics 4 and 5 - community engagement and society operations

Epic 4: Announcements (CRUD), documents (multipart upload/download),
polls (per-user voting with PollVote table)
Epic 5: Staff management with attendance toggle, utility meter readings,
work item tracking with progress percentage
- 25+ automated tests"

git push -u origin feat/backend-community-ops
```

**GitHub PR:**
- **Title:** `feat(backend): Epics 4 and 5 - Community and Operations`
- **Description:**
  ```
  ## User Stories
  - Story 4.1: Announcements (CRUD, secretary/committee)
  - Story 4.2: Document management (upload, download, categorize)
  - Story 4.3: Community polls (per-user vote enforcement)
  - Story 5.1: Staff management and attendance toggle
  - Story 5.2: Utility meter readings
  - Story 5.3: Work item tracking with progress

  ## Endpoints: 28 operations across announcements, documents, polls, staff, utility-readings, work-items

  ## Tests: 25+ passing
  ```
- **Reviewer:** Assign to `23f3002675`
- **Merge:** After PR 6

---

## PR 8 of 8 — Epic 6 (AI) + Onboarding + Tasks + DevOps + Docs

**Branch:** `feat/backend-ai-devops-docs`

```bash
git checkout main
git checkout -b feat/backend-ai-devops-docs

# AI
git add backend/app/schemas/ai.py
git add backend/app/services/ai_service.py
git add backend/app/services/ai_client.py
git add backend/app/services/rate_limit_service.py
git add backend/app/routes/ai.py
git add backend/tests/test_ai.py

# Onboarding
git add backend/app/services/onboarding_service.py
git add backend/app/services/email_service.py
git add backend/app/routes/onboarding.py
git add backend/tests/test_onboarding.py

# Background tasks
git add backend/app/celery_app.py
git add backend/app/redis_client.py
git add backend/app/tasks/__init__.py
git add backend/app/tasks/email_tasks.py
git add backend/app/tasks/scheduled_tasks.py
git add backend/app/services/scheduled_task_service.py
git add backend/tests/test_tasks_and_cache.py

# Seed and Bootstrap
git add backend/app/seed.py
git add backend/app/bootstrap.py

# CRUD completions test
git add backend/tests/test_crud_completions.py

# Docker
git add backend/Dockerfile
git add backend/docker-compose.yml
git add backend/.dockerignore

# Documentation
git add backend/README.md
git add backend/SPRINT1_PLAN.md
git add backend/GITHUB_WORKFLOW.md
git add backend/docs/
git add backend/scripts/

# CI/CD (at repo root, not inside backend/)
git add .github/workflows/ci.yml
git add .github/PULL_REQUEST_TEMPLATE.md
git add .github/ISSUE_TEMPLATE/

git commit -m "feat(backend): Epic 6 AI features, onboarding, tasks, Docker, and docs

- AI chatbot (Gemini, rate-limited), receipt scanner (vision API),
  financial forecast (linear regression), report and MoM generation
- Admin onboarding (society, flats, users with welcome email)
- Celery/Redis background tasks (emails, monthly billing, pass expiry)
- Dockerfile + docker-compose (backend, Postgres, Redis, workers)
- Full documentation: OpenAPI spec, test matrix (199 tests), M3 report
- CI/CD workflow, PR template, issue templates
- Audit script for end-to-end smoke testing"

git push -u origin feat/backend-ai-devops-docs
```

**GitHub PR:**
- **Title:** `feat(backend): Epic 6 AI, Onboarding, Background Tasks, Docker and Documentation`
- **Description:**
  ```
  ## Summary
  Final PR - adds AI-powered features (Epic 6), admin onboarding,
  background task infrastructure, Docker setup, CI/CD, and all documentation.

  ## Highlights
  - AI chatbot, receipt scanner (vision), financial forecast (regression)
  - Celery + Redis for async emails, scheduled billing, pass expiry
  - Admin onboarding: create society, flats, users (with welcome email)
  - Docker: Dockerfile + docker-compose (backend, Postgres, Redis, worker, beat)
  - CI: GitHub Actions running pytest + OpenAPI validation
  - Docs: OpenAPI spec, test matrix (199 tests), M3 report

  ## Tests: 50+ (AI, onboarding, tasks/cache, CRUD completions)
  ## Total project: 199 tests, ~94% coverage, ~72 API endpoints
  ```
- **Reviewer:** Assign to `23f1001172`
- **Merge:** After PR 7

---

## Cheat Sheet: The Complete Workflow

### Phase A: Create all 8 branches and push (30 min)

```bash
cd MAY2026-Team-054
git checkout main && git pull origin main

# Copy your backend files to backend/ first!
# Then run all 8 branch-creation blocks above.
# Between each block, return to main:
#   git checkout main
```

### Phase B: Create all 8 PRs on GitHub (15 min)

Go to github.com -> your repo -> Pull Requests -> New Pull Request for each branch.
Use the titles and descriptions from above.

### Phase C: Assign reviewer to ALL 8 PRs at once (2 min)

- PRs 1, 2, 4, 6, 8 -> assign **Muktavali Rao** (`23f1001172`)
- PRs 3, 5, 7 -> assign **Abhijay Sharma** (`23f3002675`)

(Alternating keeps both reviewers busy)

### Phase D: Merge in order (reviewer approves, you merge)

| Order | PR | Branch | Merge after |
|-------|-----|--------|-------------|
| 1st | PR 1 | feat/backend-foundation | merge first |
| 2nd | PR 2 | feat/backend-models | PR 1 |
| 3rd | PR 3 | feat/backend-auth | PR 2 |
| 4th | PR 4 | feat/backend-finance | PR 3 |
| 5th | PR 5 | feat/backend-security | PR 4 |
| 6th | PR 6 | feat/backend-complaints | PR 5 |
| 7th | PR 7 | feat/backend-community-ops | PR 6 |
| 8th | PR 8 | feat/backend-ai-devops-docs | PR 7 |

### Phase E: Cleanup (2 min)

After all 8 are merged, delete the feature branches:
```bash
git checkout main
git pull origin main
git branch -d feat/backend-foundation feat/backend-models feat/backend-auth feat/backend-finance feat/backend-security feat/backend-complaints feat/backend-community-ops feat/backend-ai-devops-docs
```

---

## Important Notes

1. **Every git checkout -b must start from main** - this ensures no dependencies between branches (since all files are new).

2. **If a PR shows merge conflicts** after merging the one before it, do:
   ```bash
   git checkout feat/backend-XXXX
   git merge main
   # Resolve any conflicts (unlikely since files don't overlap)
   git push
   ```

3. **Delete branches after merge** - GitHub has a "Delete branch" button on merged PRs. Click it.

4. **Don't forget the .github/ files** in PR 8 - they live at repo root, not inside backend/.
