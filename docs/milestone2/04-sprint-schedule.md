# Sprint Schedule & Gantt Chart — Habitia

## Project Scheduling Tools

| Tool | Purpose |
|------|---------|
| **GitHub Projects** | Kanban board for sprint task tracking |
| **GitHub Milestones** | Sprint grouping and due dates |
| **GitHub Issues** | Individual task tracking with labels |
| **Google Sheets** | Gantt chart for timeline visualization |
| **Google Calendar** | Scrum meeting scheduling |

## Sprint Overview

The project is divided into **2 sprints** of 2–3 weeks each, plus a final buffer week.

| Sprint | Duration | Focus | User Stories |
|--------|----------|-------|--------------|
| **Sprint 1** | 22 Jul – 2 Aug (12 days) | API Development & Backend | All core epics (1–5) |
| **Sprint 2** | 2 Aug – 12 Aug (10 days) | AI Features, Testing, Integration | Epic 6 + Testing |
| **Buffer** | 12 Aug – 23 Aug | Final fixes, report, submission | All |

---

## Detailed Sprint Plan

### Sprint 1 — API Development & Backend (22 Jul – 2 Aug)

**Goal:** Build all REST APIs for core epics 1–5, write test cases, create Swagger YAML.

| Task | Assigned To | User Stories | Estimated Hours | Start | End |
|------|-------------|--------------|-----------------|-------|-----|
| **Epic 1: Finance API** | | | | | |
| 1.1 Expense CRUD endpoints | Aditya Kumar | 1.1 | 6 | 22 Jul | 24 Jul |
| 1.2 Financial dashboard API | S Ramakrishnan | 1.2 | 4 | 24 Jul | 25 Jul |
| 1.3 Maintenance payment endpoint | Aditya Kumar | 1.3 | 6 | 25 Jul | 27 Jul |
| **Epic 2: Security API** | | | | | |
| 2.1 Visitor OTP verification | S Ramakrishnan | 2.1 | 5 | 27 Jul | 28 Jul |
| 2.2 Pre-approval endpoints | S Ramakrishnan | 2.2 | 4 | 28 Jul | 29 Jul |
| 2.3 Courier tracking endpoints | S Ramakrishnan | 2.3 | 3 | 29 Jul | 30 Jul |
| **Epic 3: Complaints API** | | | | | |
| 3.1 Complaint CRUD + status | Aditya Kumar | 3.1, 3.2, 3.3 | 6 | 27 Jul | 29 Jul |
| **Epic 4: Community API** | | | | | |
| 4.1 Announcements endpoints | Aditya Kumar | 4.1 | 3 | 30 Jul | 31 Jul |
| 4.2 Documents repository endpoint | Aditya Kumar | 4.2 | 2 | 31 Jul | 1 Aug |
| 4.3 Polls & voting endpoints | S Ramakrishnan | 4.3 | 4 | 30 Jul | 1 Aug |
| **Epic 5: Operations API** | | | | | |
| 5.1 Staff management endpoints | Aditya Kumar | 5.1 | 3 | 1 Aug | 2 Aug |
| 5.2 Meter reading endpoints | S Ramakrishnan | 5.2 | 2 | 1 Aug | 2 Aug |
| 5.3 Work tracking endpoints | S Ramakrishnan | 5.3 | 2 | 1 Aug | 2 Aug |
| **Cross-cutting** | | | | | |
| Swagger/OpenAPI YAML generation | Chinmoy Das | All | 4 | 30 Jul | 2 Aug |
| Test cases for Finance APIs | Abhijay Sharma | 1.1–1.3 | 4 | 28 Jul | 30 Jul |
| Test cases for Security APIs | Abhijay Sharma | 2.1–2.3 | 3 | 30 Jul | 1 Aug |
| Test cases for Complaints APIs | Chinmoy Das | 3.1–3.3 | 3 | 30 Jul | 1 Aug |
| Test cases for Community APIs | Chinmoy Das | 4.1–4.3 | 3 | 1 Aug | 2 Aug |
| Test cases for Operations APIs | Abhijay Sharma | 5.1–5.3 | 3 | 1 Aug | 2 Aug |

### Sprint 2 — AI Features, Testing, Integration (2 Aug – 12 Aug)

**Goal:** Build AI endpoints (Epic 6), integrate frontend with backend, run comprehensive tests, get user feedback.

| Task | Assigned To | User Stories | Estimated Hours | Start | End |
|------|-------------|--------------|-----------------|-------|-----|
| **Epic 6: AI API** | | | | | |
| 6.1 AI Chatbot endpoint | S Ramakrishnan | 6.1 | 8 | 2 Aug | 5 Aug |
| 6.2 Receipt scanner endpoint | S Ramakrishnan | 6.2 | 6 | 5 Aug | 7 Aug |
| 6.3 Cash flow forecast endpoint | Aditya Kumar | 6.3 | 6 | 5 Aug | 7 Aug |
| 6.4 Expense categorization (AI) | Aditya Kumar | 6.4, 6.8 | 5 | 7 Aug | 9 Aug |
| 6.5 Report generation endpoint | S Ramakrishnan | 6.5, 6.6 | 6 | 7 Aug | 10 Aug |
| 6.6 Smart complaint routing | Aditya Kumar | 6.7 | 3 | 9 Aug | 10 Aug |
| **Integration** | | | | | |
| Frontend-backend integration | S Ramakrishnan | All | 8 | 10 Aug | 12 Aug |
| **Testing** | | | | | |
| Pytest suite for AI APIs | Abhijay Sharma | 6.1–6.8 | 5 | 9 Aug | 11 Aug |
| End-to-end integration tests | Chinmoy Das | All | 5 | 10 Aug | 12 Aug |
| User acceptance testing | Chinmoy Das | All | 4 | 11 Aug | 12 Aug |
| **Documentation** | | | | | |
| API documentation (YAML final) | Chinmoy Das | All | 3 | 11 Aug | 12 Aug |
| User feedback collection | Chinmoy Das | All | 3 | 12 Aug | 12 Aug |

### Buffer / Final Week (12 Aug – 23 Aug)

| Task | Assigned To | Hours | Start | End |
|------|-------------|-------|-------|-----|
| Bug fixes & performance tuning | All | 8 | 12 Aug | 15 Aug |
| Final project report compilation | Muktavali Rao | 6 | 15 Aug | 18 Aug |
| Video presentation recording | Chinmoy Das | 3 | 18 Aug | 20 Aug |
| Zip deliverables & submission | Muktavali Rao | 2 | 20 Aug | 23 Aug |

---

## Gantt Chart

```mermaid
gantt
    title Habitia Project Schedule (Sprints 1–2)
    dateFormat  YYYY-MM-DD
    axisFormat  %d %b

    section Sprint 1 (22 Jul – 2 Aug)
    Epic 1 : Finance API           :s1_fin, 2026-07-22, 6d
    Epic 2 : Security API          :s1_sec, 2026-07-27, 4d
    Epic 3 : Complaints API        :s1_cmp, 2026-07-27, 3d
    Epic 4 : Community API         :s1_com, 2026-07-30, 3d
    Epic 5 : Operations API        :s1_ops, 2026-08-01, 2d
    Swagger YAML Generation        :s1_swg, 2026-07-30, 4d
    Test Cases (Finance + Security):s1_t1, 2026-07-28, 5d
    Test Cases (Complaints+Comm+Ops):s1_t2, 2026-07-30, 4d

    section Sprint 2 (2 Aug – 12 Aug)
    Epic 6 : AI Chatbot            :s2_chat, 2026-08-02, 4d
    Epic 6 : Receipt Scanner       :s2_scan, 2026-08-05, 3d
    Epic 6 : Cash Forecast         :s2_fcst, 2026-08-05, 3d
    Epic 6 : AI Categorization     :s2_cat, 2026-08-07, 3d
    Epic 6 : Reports & MoM         :s2_rpt, 2026-08-07, 4d
    Epic 6 : Smart Routing         :s2_route, 2026-08-09, 2d
    Frontend-Backend Integration   :s2_int, 2026-08-10, 3d
    Pytest Suite (AI)              :s2_py, 2026-08-09, 3d
    E2E Tests + UAT                :s2_e2e, 2026-08-10, 3d
    User Feedback & Docs           :s2_doc, 2026-08-11, 2d

    section Buffer (12 Aug – 23 Aug)
    Bug Fixes & Performance        :buf_fix, 2026-08-12, 4d
    Final Report                   :buf_rpt, 2026-08-15, 4d
    Video + Presentation           :buf_vid, 2026-08-18, 3d
    Submission Prep                :buf_sub, 2026-08-20, 4d
```

## Scrum Ceremonies Schedule

| Ceremony | Day & Time | Duration | Tool |
|----------|-----------|----------|------|
| **Daily Standup** | Mon–Sat, 10:00 AM | 15 min | Google Meet |
| **Sprint Planning** | First day of each sprint, 10:00 AM | 90 min | Google Meet |
| **Sprint Review** | Last day of each sprint, 3:00 PM | 60 min | Google Meet |
| **Sprint Retrospective** | Last day of each sprint, 4:00 PM | 45 min | Google Meet |
| **Backlog Grooming** | Every Wednesday, 3:00 PM | 30 min | Google Meet |

## Task Estimation Approach

- Tasks estimated in **hours** using team consensus (Planning Poker style)
- Complexity assessed based on: API endpoints count, business logic depth, AI integration effort
- Each task includes time for: coding, testing, documentation

## Team Work Allocation

| Team Member | Sprint 1 Focus | Sprint 2 Focus |
|-------------|---------------|---------------|
| Muktavali Rao | Scrum, Code Review | Report, QA oversight |
| S Ramakrishnan | Security, Community APIs | AI Chatbot, Scanner, Reports |
| Chinmoy Das | YAML, Test cases | E2E tests, User feedback |
| Aditya Kumar | Finance, Complaints, Ops APIs | Forecast, Categorization |
| Abhijay Sharma | Test cases (Core) | Pytest suite, Bug fixes |
