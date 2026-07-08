# Habitia — Frontend

AI-Powered Residential Society Management Platform · **Team-054 (CosTan)**

A mobile-first, responsive Vue 3 single-page application implementing the Habitia V1 user journeys. It is frontend-only: all data is served from an in-memory mock store (Pinia), so the app is fully interactive without a backend.

## Tech stack
- **Vue 3** (`<script setup>` SFCs)
- **Vue Router 4** — role-guarded routes, lazy-loaded views
- **Pinia** — auth + mock data stores
- **Vite 6** — dev server & build
- **@lucide/vue** — consistent product icons
- **GSAP** — restrained motion for role entry and later stateful flows
- Plain CSS with design tokens (no UI framework) — mobile-first, then PC.

## Run it
```bash
cd frontend
npm install
npm run dev      # http://localhost:5173
npm run build    # production build → dist/
npm run preview  # preview the build
```

No login password — pick any of the 5 roles on the sign-in screen to explore that role's view.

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

> AI features are **simulated** on the frontend (canned responses, mock OCR/forecast) to demonstrate UX. Wiring them to a real model/backend is future work.

## Release evidence
- Root release notes: `../docs/release-notes.md`
- Screenshot index: `../docs/screenshots/README.md`
- Responsive/accessibility QA: `../docs/responsive-accessibility-checklist.md`

## Structure
```
src/
  config/roles.js       role + navigation definitions
  stores/auth.js        session / role
  stores/data.js        mock data + actions (all epics)
  components/           AppLayout, IconSymbol, StatCard, PageHeader, AppModal
  views/                LoginView, DashboardView, finance/, security/,
                        complaints/, community/, operations/, ai/
```
