# Habitia — Frontend

AI-Powered Residential Society Management Platform · **Team-054 (CosTan)**

A mobile-first, responsive Vue 3 single-page application implementing the Habitia user journeys against the Flask JWT backend. Pinia still owns view state and field mapping, but the primary path is backend-backed auth, finance, security, complaints, community, operations, onboarding, and AI.

## Tech stack
- **Vue 3** (`<script setup>` SFCs)
- **Vue Router 4** — role-guarded routes, lazy-loaded views
- **Pinia** — auth/session state + backend-backed view adapters
- **Vite 6** — dev server & build
- **vite-plugin-pwa** — generated manifest, service worker, install metadata, and offline fallback
- **@lucide/vue** — consistent product icons
- **GSAP** — restrained motion for role entry and later stateful flows
- Plain CSS with design tokens (no UI framework) — mobile-first, then PC.

## Run it

Start the backend first — the login screen authenticates against the real API, so an unseeded backend means no account can log in:

```bash
cd ../backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
flask --app run seed   # creates + seeds the database (run once)
python run.py          # → http://localhost:5000
```

Then start the frontend in a second terminal:

```bash
cd frontend
npm ci
npm run dev      # http://localhost:5173
npm run build    # production build → dist/
npm run preview  # preview the build
npm run test:e2e # Playwright smoke tests on port 5174; requires backend + seeded DB
```

No `.env` is needed: `VITE_API_BASE_URL` defaults to `http://127.0.0.1:5000/api/v1`, which is where `python run.py` serves. Only copy `.env.example` if the backend runs somewhere else:

```bash
cp .env.example .env   # then edit VITE_API_BASE_URL
```

If the backend has to use a different port, keep the two in sync — `PORT=5050 python run.py` requires `VITE_API_BASE_URL=http://127.0.0.1:5050/api/v1`. A mismatch here shows up as a login button that spins and a `Failed to fetch` in the browser console.

## PWA support

Production builds are installable as a Progressive Web App:

- `vite-plugin-pwa` emits `manifest.webmanifest` and `sw.js` during `npm run build`.
- The manifest uses Habitia name/description metadata, standalone display mode,
  theme/background colors, and 192×192 / 512×512 PNG icons from `public/icons/`.
- Static JS/CSS/HTML/icon assets are precached; images/fonts use a cache-first
  runtime strategy, while scripts/styles use stale-while-revalidate.
- `public/offline.html` is the fallback for offline navigation after the first
  successful visit.

To verify locally:

```bash
npm run build
npm run preview
```

Open the preview URL in Chrome or Edge, then check DevTools → Application for
the manifest, service worker, cached assets, and installability. Toggle
offline mode in DevTools and reload a route to confirm the offline fallback.

Seeded reviewers can click a demo card to fill the login form, then submit real backend credentials. All seeded accounts use password `Habitia@123`:

| Email | Role |
|---|---|
| `resident@habitia.test` | Resident |
| `secretary@habitia.test` | Society Secretary |
| `treasurer@habitia.test` | Cashier/Treasurer |
| `security@habitia.test` | Security Guard |
| `committee@habitia.test` | Committee Member |

## Responsive design
- **Mobile first**: bottom tab-bar for primary actions + a slide-out drawer for the full menu.
- **Desktop (≥ 900px)**: persistent left sidebar with grouped navigation; bottom bar hidden.
- Layouts use fluid grids, safe-area insets, and `viewport-fit=cover` for notched devices.

## Roles
Society Secretary · Cashier/Treasurer · Security Guard · Resident · Committee Member.
Navigation and dashboards adapt per role (`src/config/roles.js`).

## Requirement traceability (Epics → screens)

| Epic | User stories | Screen(s) |
|------|--------------|-----------|
| 1 — Financial Management | 1.1 Record expenses · 1.2 Financial dashboard · 1.3 Online payment | `finance/ExpensesView`, `finance/FinanceDashboard`, `finance/PayMaintenanceView` |
| 2 — Security & Visitors | 2.1 OTP verification · 2.2 Visitor pre-approval · 2.3 Courier tracking | `security/VisitorsView`, `security/PreApproveView`, `security/CourierView` |
| 3 — Complaint Management | 3.1 Raise · 3.2 Resolve · 3.3 Track | `complaints/ComplaintsView` |
| 4 — Community Communication | 4.1 Announcements · 4.2 Documents · 4.3 Voting | `community/AnnouncementsView`, `community/DocumentsView`, `community/PollsView` |
| 5 — Society Operations | 5.1 Staff · 5.2 Utility meters · 5.3 Work tracking | `operations/StaffView`, `operations/UtilityView`, `operations/WorkProgressView` |
| 6 — AI-Powered Features | 6.1 Chatbot · 6.2 Receipt scanner · 6.3 Forecast · 6.4 Auto-categorize · 6.5 Reports · 6.6 MoM · 6.7 Smart routing · 6.8 Fraud flag | `ai/ChatbotView`, `ai/ReceiptScannerView`, `ai/ForecastView`, `ai/ReportsView` (+ flagging in Expenses, routing in Complaints) |

AI features call backend endpoints:

- Forecast uses `/ai/finance/forecast` and works without a Gemini key.
- Chat, receipt scan, financial summary, and MoM call Gemini through the backend when `GEMINI_API_KEY` is configured.
- Without `GEMINI_API_KEY`, those model-backed views show a clean `AI unavailable` state instead of fake success.

## PR train

The frontend/backend integration was split into stacked PRs against `main`:

1. `integration/01-auth-api-foundation`
2. `integration/02-finance-billing-dashboard`
3. `integration/03-security-complaints`
4. `integration/04-community-operations-admin`
5. `integration/05-ai-e2e-hardening`

Merge strictly in order. After each merge, rebase the next branch on `origin/main`, push `--force-with-lease`, and confirm the PR diff only contains that branch's feature work.

## Release evidence
- Root release notes: `../docs/release-notes.md`
- Screenshot index: `../docs/screenshots/README.md`
- Responsive/accessibility QA: `../docs/responsive-accessibility-checklist.md`

## Structure
```
src/
  config/roles.js       role + navigation definitions
  stores/auth.js        JWT session + backend profile
  stores/data.js        backend adapters + view-facing mappings
  components/           AppLayout, IconSymbol, StatCard, PageHeader, AppModal
  views/                LoginView, DashboardView, finance/, security/,
                        complaints/, community/, operations/, ai/
tests/e2e/              Playwright smoke coverage across desktop and mobile
```
