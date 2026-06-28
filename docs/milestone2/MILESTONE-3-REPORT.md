# Habitia — Milestone 3 (PDF Report)

**Team:** CosTan · **Team Code:** Team-054  
**Project:** Habitia — AI-Powered Residential Society Management Platform  
**Date:** July 2026

---

## Table of Contents

1. [Design of Components](#1-design-of-components)
2. [Class Diagram](#2-class-diagram)
3. [Database Design](#3-database-design)
4. [Sprint Schedule](#4-sprint-schedule)
5. [Scrum Meetings Schedule and Minutes](#5-scrum-meetings-schedule-and-minutes)
6. [Gantt Chart](#6-gantt-chart)
7. [Kanban Board](#7-kanban-board)
8. [Frontend Screenshots](#8-frontend-screenshots)

---

## 1. Design of Components

### System Architecture

Habitia follows a **four-tier architecture**:

```
┌────────────────────────────────────────────────────┐
│ PRESENTATION LAYER (Vue 3 SPA)                     │
│ Login · Dashboard · Finance · Security · Complaints│
│ Community · Operations · AI Features               │
│ Vue Router · Pinia Stores · Role Guards            │
├────────────────────────────────────────────────────┤
│ API GATEWAY LAYER (Flask RESTful)                  │
│ Auth · Finance · Security · Complaints             │
│ Community · Operations · AI                        │
├────────────────────────────────────────────────────┤
│ SERVICE LAYER                                      │
│ AuthService · FinanceService · SecurityService     │
│ ComplaintService · CommunityService · OpsService   │
│ AIService · NotificationService                    │
├────────────────────────────────────────────────────┤
│ DATA LAYER                                         │
│ PostgreSQL (Primary) · Redis (Cache) · File Storage│
└────────────────────────────────────────────────────┘
```

### Component Descriptions

| Layer | Components | Responsibility |
|-------|-----------|---------------|
| **Presentation** | 23 Vue views in 6 modules | Role-based UI, form handling, data visualization |
| **API Gateway** | 7 API groups (Auth, Finance, Security, Complaints, Community, Ops, AI) | Request routing, validation, error handling |
| **Service** | 8 business logic services | Core domain logic, AI integration, notifications |
| **Data** | PostgreSQL + Redis + File Storage | Persistence, caching, file storage |

### API Endpoints by Epic

| Epic | Key Endpoints |
|------|--------------|
| Finance | `GET/POST /api/finance/expenses`, `POST /api/finance/pay`, `GET /api/finance/dashboard` |
| Security | `POST /api/security/visitors/verify`, `POST /api/security/preapprove`, `GET/POST /api/security/couriers` |
| Complaints | `GET/POST /api/complaints`, `PATCH /api/complaints/:id` |
| Community | `GET/POST /api/announcements`, `GET /api/documents`, `GET/POST /api/polls`, `POST /api/polls/:id/vote` |
| Operations | `GET/POST /api/staff`, `GET/PUT /api/meters`, `GET/PUT /api/work` |
| AI | `POST /api/ai/chat`, `POST /api/ai/scan-receipt`, `GET /api/ai/forecast`, `GET /api/ai/reports` |

---

## 2. Class Diagram

### Class Hierarchy

**User** (abstract base)
- Resident (flatNumber, payMaintenance(), raiseComplaint(), preApproveVisitor(), voteInPoll())
- SocietySecretary (postAnnouncement(), manageStaff(), updateComplaint(), viewReports())
- Treasurer (recordExpense(), generateReport(), scanReceipt())
- SecurityGuard (shift, gate, verifyVisitorOTP(), logCourier())
- CommitteeMember (reviewFinances(), voteOnMatters())

### Domain Classes

| Epic | Classes |
|------|---------|
| Finance | Expense, MaintenanceDue, CollectionStats |
| Security | Visitor, PreApproval, Courier |
| Complaints | Complaint |
| Community | Announcement, Document, Poll, PollOption |
| Operations | Staff, MeterReading, WorkItem |

### Key Relationships

- Resident → raises → Complaint (1 to many)
- Resident → creates → PreApproval (1 to many)
- Resident → pays → MaintenanceDue (1 to many)
- Secretary → publishes → Announcement (1 to many)
- Secretary → manages → Staff (1 to many)
- Treasurer → records → Expense (1 to many)
- SecurityGuard → verifies → Visitor (1 to many)
- Poll → contains → PollOption (1 to many)

---

## 3. Database Design

16 tables in PostgreSQL:

| Table | Description | Key Columns |
|-------|-------------|-------------|
| users | All system users | id, name, email, role, flat_id |
| flats | Society flats | id, block, flat_number, occupied |
| expenses | Society expenses | id, date, title, category, amount, flagged |
| maintenance_dues | Monthly bills | id, resident_id, month, amount, status |
| visitors | Visitor entries | id, name, flat_id, otp, status |
| pre_approvals | Visitor passes | id, resident_id, name, valid_until, code |
| couriers | Delivery packages | id, company, flat_id, status |
| complaints | Issue tracking | id, title, category, status, assignee |
| announcements | Society notices | id, title, body, pinned, author_id |
| documents | File repository | id, name, type, category, file_url |
| polls | Community voting | id, question, closes, status |
| poll_options | Poll choices | id, poll_id, text, votes |
| poll_votes | Vote records | id, poll_id, option_id, user_id |
| staff | Employee records | id, name, role, shift, present |
| meter_readings | Utility readings | id, block, unit, previous, current |
| work_items | Maintenance projects | id, title, vendor, progress, due |

Key indexes: `(date DESC)` on expenses, `(resident_id, status)` on dues, `(status)` on visitors and complaints.

---

## 4. Sprint Schedule

### Sprint 1: API Development & Backend (22 Jul – 2 Aug)

Focus: Build all REST APIs for Epics 1–5 with test cases and Swagger YAML.

| Task | Owner | Hours |
|------|-------|-------|
| Expense CRUD + Dashboard API | Aditya Kumar | 10 |
| Maintenance Payment API | Aditya Kumar | 6 |
| Visitor OTP + Pre-approval API | S Ramakrishnan | 9 |
| Courier Tracking API | S Ramakrishnan | 3 |
| Complaint CRUD + Status API | Aditya Kumar | 6 |
| Announcements + Documents API | Aditya Kumar | 5 |
| Polls & Voting API | S Ramakrishnan | 4 |
| Staff + Meters + Work APIs | Both | 7 |
| Swagger YAML | Chinmoy Das | 4 |
| Test Cases (all modules) | Chinmoy Das / Abhijay Sharma | 16 |

### Sprint 2: AI Features & Integration (2 Aug – 12 Aug)

Focus: Epic 6 AI endpoints, frontend-backend integration, comprehensive testing.

| Task | Owner | Hours |
|------|-------|-------|
| AI Chatbot endpoint | S Ramakrishnan | 8 |
| Receipt scanner endpoint | S Ramakrishnan | 6 |
| Cash flow forecast | Aditya Kumar | 6 |
| AI categorization + fraud detection | Aditya Kumar | 8 |
| Report generation + MoM | S Ramakrishnan | 6 |
| Smart complaint routing | Aditya Kumar | 3 |
| Frontend-backend integration | S Ramakrishnan | 8 |
| Pytest suite + E2E tests | Chinmoy / Abhijay | 10 |

---

## 5. Scrum Meetings Schedule and Minutes

### Ceremonies Schedule

| Ceremony | Day & Time | Duration | Platform |
|----------|-----------|----------|----------|
| Daily Standup | Mon–Sat, 10:00 AM | 15 min | Google Meet |
| Sprint Planning | First day of sprint | 90 min | Google Meet |
| Sprint Review | Last day of sprint | 60 min | Google Meet |
| Sprint Retrospective | Last day of sprint | 45 min | Google Meet |

### Meeting 1: Sprint 1 Planning (22 Jul)

- **Attendees:** All 5 team members
- **Decisions:**
  - Aditya handles Finance, Complaints, Operations APIs
  - Ramakrishnan handles Security, Community APIs
  - Standard JSON response format: `{ "success": bool, "data": ..., "error": string? }`
  - JWT authentication via `Authorization: Bearer <token>` header
  - All APIs must have happy path + validation + edge case tests

### Meeting 2: Mid-Sprint Check-in (28 Jul)

- **Progress:** APIs at 70% completion; test cases at 50%
- **Issue:** Poll vote deduplication — resolved with UNIQUE constraint on (poll_id, user_id)
- **Action:** Share partial Swagger YAML for review

### Meeting 3: Sprint 1 Review & Retrospective (2 Aug)

- **Completed:** 13 APIs, 42 test cases, 100% Sprint 1 scope
- **Retro:** Good parallelization; need better upfront API contracts
- **Action Items:** Agree on API contracts before coding in Sprint 2; shared Postman collection

---

## 6. Gantt Chart

```
Sprint 1 (22 Jul – 2 Aug):
  Epic 1: Finance API        ████████████▌
  Epic 2: Security API       ████████▋
  Epic 3: Complaints API     ██████
  Epic 4: Community API      ██████
  Epic 5: Operations API     ████
  Swagger YAML               ████████▋
  Test Cases                 █████████████

Sprint 2 (2 Aug – 12 Aug):
  Epic 6: AI Chatbot         █████████
  Epic 6: Receipt Scanner    ██████▋
  Epic 6: Cash Forecast      ██████▋
  Epic 6: AI Categorization  ██████▋
  Epic 6: Reports & MoM      █████████
  Epic 6: Smart Routing      ████▍
  Frontend-Backend Integration ██████▋
  Pytest Suite + E2E         ██████▋
  User Feedback & Docs       ████▍
```

*(See 04-sprint-schedule.md for the full Mermaid Gantt chart)*

---

## 7. Kanban Board

**Tool:** GitHub Projects  
**Columns:** Backlog → To Do → In Progress → In Review → Done

**Labels:** `epic:finance`, `epic:security`, `epic:complaints`, `epic:community`, `epic:operations`, `epic:ai`, `sprint-1`, `sprint-2`, `test`, `docs`, `bug`

Each task card includes: description, assignee, labels, due date, estimate, checklist.

*(See 06-kanban-board.md for detailed board structure and card template)*

---

## 8. Frontend Screenshots

26 pages captured across all 5 user roles:

| # | Screenshot | Role | Description |
|---|-----------|------|-------------|
| 01 | Login | — | Role-selection sign-in screen |
| 02 | Dashboard | Resident | Home with dues, notices, quick actions |
| 03 | Pay Maintenance | Resident | Online bill payment |
| 04 | Pre-approve Visitors | Resident | Visitor pass management |
| 05 | Complaints | Resident | Raise & track complaints |
| 06 | Announcements | Resident | Society notices |
| 07 | Documents | Resident | Document repository |
| 08 | Polls | Resident | Community voting |
| 09 | AI Chatbot | Resident | AI assistant |
| 10 | Dashboard | Secretary | Admin dashboard |
| 11 | Finance Dashboard | Secretary | Financial overview |
| 12 | Expenses | Secretary | Expense records |
| 13 | Staff Management | Secretary | Staff attendance |
| 14 | Utility Meters | Secretary | Water/electricity readings |
| 15 | Work Progress | Secretary | Maintenance tracking |
| 16 | AI Reports | Secretary | Reports & MoM |
| 17 | Finance Dashboard | Treasurer | Collection stats |
| 18 | Expenses Record | Treasurer | Add expenses |
| 19 | Receipt Scanner | Treasurer | AI receipt OCR |
| 20 | Cash Forecast | Treasurer | AI cash flow projection |
| 21 | Dashboard | Security | Gate dashboard |
| 22 | Visitors | Security | OTP verification |
| 23 | Courier Tracking | Security | Package log |
| 24 | Dashboard | Committee | Oversight dashboard |
| 25 | Finance | Committee | Financial review |
| 26 | Polls | Committee | Voting & decisions |

All screenshots are in `docs/milestone2/screenshots-frontend/` directory.

---

## Frontend Code

The frontend Vue 3 source code is provided in `habitia-frontend.zip` with a README containing setup and run instructions:

```bash
cd frontend
npm install
npm run dev      # http://localhost:5173
npm run build    # Production build
```

No backend required — all data is mock data via Pinia stores. Pick any of 5 roles on the login screen to explore.
