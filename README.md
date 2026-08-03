# Habitia — AI-Powered Residential Society Management Platform

**Team:** CosTan  
**Team Code:** Team-054  
**Program:** IITM Online BS Degree Program  
**Repository:** `MAY2026-Team-054`

Habitia is a role-aware residential society management platform. It brings
society administration, finance, gate security, complaints, community
communication, operations, and AI assistance into one clean product experience.

The project is now wired as a backend-backed Vue + Flask application. The
frontend still preserves the original polished role-aware UX, but auth,
finance, security, complaints, community, operations, onboarding, and AI flows
call the Flask JWT API.

## Current Frontend Direction

Canonical V1 stack:

- Vue 3
- Vite
- Vite PWA plugin
- Pinia
- Vue Router
- Tokenized CSS
- Lucide Vue icons
- Optional Vue-safe GSAP / Reactbits-inspired motion

Reference only:

- The React/TanStack/shadcn prototype branch is useful for visual ideas.
- Reactbits can inspire micro-interactions, but the V1 app remains Vue.
- React-only components should not be pasted into the Vue frontend.

## Roles

Habitia supports five demo roles:

| Role | Main Workflows |
| --- | --- |
| Resident | Pay dues, pre-approve visitors, raise complaints, read notices, vote in polls, use AI assistant |
| Society Secretary | Manage announcements, complaints, staff, utility readings, work progress, reports |
| Treasurer | Track collections, record expenses, scan receipts, forecast cash flow, generate reports |
| Security Guard | Verify visitor OTPs, allow entry, log walk-ins, manage couriers |
| Committee Member | Review finances, polls, work progress, forecasts, reports |

## Demo Login Behavior

The app uses real email/password login against `/api/v1/auth/login`. The login
screen shows seeded demo cards for reviewer convenience; clicking a card fills
the form, but submit still calls the backend.

All seeded accounts use password `Habitia@123`:

| Email | Role |
| --- | --- |
| `resident@habitia.test` | Resident |
| `secretary@habitia.test` | Society Secretary |
| `treasurer@habitia.test` | Treasurer |
| `security@habitia.test` | Security Guard |
| `committee@habitia.test` | Committee Member |

## Feature Scope

| Epic | Scope |
| --- | --- |
| Finance | Expense records, financial dashboard, online maintenance payment demo |
| Security | OTP visitor verification, visitor pre-approval, courier tracking |
| Complaints | Raise, resolve, route, and track complaints |
| Community | Announcements, documents, polls, and voting |
| Operations | Staff attendance, utility meters, maintenance work progress |
| AI | Chatbot, receipt scanner, cash forecast, reports, MoM summary, smart routing demo |

## Release Evidence

- Final release notes: [docs/release-notes.md](docs/release-notes.md)
- Screenshot index: [docs/screenshots/README.md](docs/screenshots/README.md)
- Responsive/accessibility QA: [docs/responsive-accessibility-checklist.md](docs/responsive-accessibility-checklist.md)

## Branches In Use

Existing useful branches:

- `main`: integration branch.
- `prototype/lovable-react`: React/TanStack prototype for design reference only.
- `security-visitor-workflows`: visitor, pre-approval, and courier workflows.
- `complaint-management`: complaint creation, routing, and status management.
- `community-hub`: announcements, documents, polls, and voting.
- `operations-management`: staff, utility, and work-progress flows.
- `ai-demo-flows`: assistant, receipt, forecast, reports, and MoM simulation.
- `motion-polish`: route, modal, status, and reduced-motion polish.
- `responsive-accessibility-qa`: responsive and accessibility fixes plus QA proof.
- `release-screenshots-report`: screenshot inventory and release notes.

## Build History Policy

The repo should have many meaningful commits and branches, but the history must
remain truthful. We will not fabricate or backdate Git commits. Timeline intent
belongs in the sprint docs, Gantt chart, Scrum notes, issues, and reports; Git
commits should represent real work performed on the branch.

Commit style examples:

- `docs: capture Habitia product context`
- `docs: define Habitia frontend design system`
- `feat: add Vue frontend baseline`
- `ui: add Habitia design tokens`
- `ui: replace emoji navigation icons`
- `feat: polish resident payment flow`
- `qa: verify role navigation`

## Local Development

Run the backend on `5001`, then the frontend on `5173`.

Backend:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
PORT=5001 flask --app run seed
PORT=5001 python run.py
```

Frontend:

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
npm run build
```

`VITE_API_BASE_URL` defaults to `http://127.0.0.1:5001/api/v1`.

PWA behavior:

- Production builds generate `manifest.webmanifest`, `sw.js`, and Workbox
  precache assets through `vite-plugin-pwa`.
- App icons and the offline fallback live in `frontend/public/`.
- Use `npm run build && npm run preview` from `frontend/`, then inspect Chrome
  or Edge DevTools → Application to verify installability, manifest metadata,
  service worker registration, and offline navigation.

AI behavior:

- `/ai/finance/forecast` works without `GEMINI_API_KEY`.
- Chat, receipt scan, financial summary, and MoM return a clean unavailable
  state when `GEMINI_API_KEY` is absent.

PR merge order for the integration train: #16, #17, #18, #19, then PR5. Rebase
each next PR on `origin/main` after the previous PR merges, push
`--force-with-lease`, and confirm the diff only contains that PR's work.

## Design Sources Of Truth

- `PRODUCT.md`: users, purpose, product principles, accessibility goals.
- `DESIGN.md`: visual system, tokens, layout, icon, motion, and Reactbits boundary.

Read both before changing frontend UI.
