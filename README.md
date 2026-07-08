# Habitia — AI-Powered Residential Society Management Platform

**Team:** CosTan  
**Team Code:** Team-054  
**Program:** IITM Online BS Degree Program  
**Repository:** `MAY2026-Team-054`

Habitia is a role-aware residential society management platform. It brings
society administration, finance, gate security, complaints, community
communication, operations, and AI assistance into one clean product experience.

The project is currently focused on building a polished frontend demo with mock
data so reviewers can explore every major workflow without needing a backend.

## Current Frontend Direction

Canonical V1 stack:

- Vue 3
- Vite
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

The V1 frontend uses a role-entry screen instead of a real username/password
login. Reviewers can choose any of the five roles in one click and immediately
enter that role's workspace.

This is intentional for Milestone review:

- No backend is required.
- No real authentication, OTP, payment, or AI service is called.
- Pinia mock data drives each role's dashboard, navigation, forms, and simulated
  workflow states.
- Role cards are keyboard accessible; use Tab to reach the cards, arrow keys to
  move between them, and Enter to open a workspace.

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

The frontend lives under `frontend/`.

Expected commands:

```bash
cd frontend
npm install
npm run dev
npm run build
```

The V1 frontend uses mock Pinia data. No backend is required for demo flow.

## Design Sources Of Truth

- `PRODUCT.md`: users, purpose, product principles, accessibility goals.
- `DESIGN.md`: visual system, tokens, layout, icon, motion, and Reactbits boundary.

Read both before changing frontend UI.
