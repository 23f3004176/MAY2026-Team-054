# Kanban Board — Habitia

## Project Management Tool: GitHub Projects

We use **GitHub Projects** with a **Kanban board** for tracking all development tasks. The board provides visibility into task status, ownership, and sprint progress.

## Board Configuration

| Setting | Value |
|---------|-------|
| Tool | GitHub Projects (Classic / Board View) |
| Repository | MAY2026-Team-054 |
| Columns | Backlog, To Do, In Progress, In Review, Done |
| Item Types | Issues (with epic labels) |
| Auto-archive | Closed issues move to "Done" automatically |

---

## Board Columns

### 1. 🔙 Backlog
All user stories and tasks not yet scheduled for any sprint.

**Sample items (Sprint 1):**
- Smart complaint routing (AI)
- AI chatbot integration
- Cash flow forecast model
- User acceptance testing

### 2. 📋 To Do
Tasks approved for the current sprint, not yet started.

**Sample items (Sprint 1 — Start of Sprint):**
- [S1] Expense CRUD endpoint
- [S1] Maintenance Payment endpoint
- [S1] Visitor OTP Verification endpoint
- [S1] Pre-approval CRUD endpoint
- [S1] Courier Tracking endpoint
- [S1] Complaint CRUD + Status endpoint
- [S1] Announcements endpoint
- [S1] Documents endpoint
- [S1] Polls & Voting endpoint
- [S1] Staff management endpoints
- [S1] Meter reading endpoints
- [S1] Work tracking endpoints
- [S1] Swagger/OpenAPI YAML
- [S1] Test cases — Finance
- [S1] Test cases — Security
- [S1] Test cases — Complaints
- [S1] Test cases — Community
- [S1] Test cases — Operations

### 3. 🔨 In Progress
Tasks currently being worked on.

**Sample items (Mid-Sprint 1):**
- [S1] Complaint CRUD endpoint (Aditya) — 80%
- [S1] Polls & Voting endpoint (Ramakrishnan) — 40%
- [S1] Swagger YAML (Chinmoy) — 60%
- [S1] Test cases — Security (Abhijay) — 30%

### 4. 👀 In Review
Tasks completed and submitted for peer review.

**Sample items (Mid-Sprint 1):**
- [S1] Expense CRUD endpoint → reviewed by Abhijay
- [S1] Maintenance Payment endpoint → reviewed by Muktavali
- [S1] Visitor OTP endpoint → reviewed by Aditya

### 5. ✅ Done
Completed and merged tasks.

**Sample items (End of Sprint 1):**
- ✅ [S1] Expense CRUD endpoint
- ✅ [S1] Maintenance Payment endpoint
- ✅ [S1] Visitor OTP Verification endpoint
- ✅ [S1] Pre-approval CRUD endpoint
- ✅ [S1] Courier Tracking endpoint
- ✅ [S1] Complaint CRUD + Status endpoint
- ✅ [S1] Announcements endpoint
- ✅ [S1] Documents endpoint
- ✅ [S1] Polls & Voting endpoint
- ✅ [S1] Staff management endpoints
- ✅ [S1] Meter reading endpoints
- ✅ [S1] Work tracking endpoints
- ✅ [S1] Swagger/OpenAPI YAML
- ✅ [S1] Test cases (all modules)

---

## Labels

| Label | Color | Purpose |
|-------|-------|---------|
| `epic:finance` | 🟢 Green | Epic 1 tasks |
| `epic:security` | 🔵 Blue | Epic 2 tasks |
| `epic:complaints` | 🟠 Orange | Epic 3 tasks |
| `epic:community` | 🟣 Purple | Epic 4 tasks |
| `epic:operations` | 🟡 Yellow | Epic 5 tasks |
| `epic:ai` | 🔴 Red | Epic 6 tasks |
| `sprint-1` | | Sprint 1 tasks |
| `sprint-2` | | Sprint 2 tasks |
| `test` | | Test case tasks |
| `docs` | | Documentation tasks |
| `bug` | | Bug fixes |

---

## Kanban Board Screenshot (Simulated)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ GitHub Projects — MAY2026-Team-054 / Habitia                                │
├──────────┬──────────┬──────────┬──────────┬──────────┬──────────────────────┤
│ 🔙 Backlog│ 📋 To Do │ 🔨 In    │ 👀 In    │ ✅ Done │ Filter: Sprint 1     │
│           │          │ Progress │ Review   │         │                      │
├──────────┼──────────┼──────────┼──────────┼──────────┤                      │
│ Smart     │ Staff    │ Complts │ Expense  │ (empty) │                      │
│ Routing   │ Mgt API  │ API      │ CRUD ✅  │         │                      │
│ (S2)      │ (S1)     │ 80%      │          │         │                      │
│           │          │          │          │         │                      │
│ AI Chat   │ Meters   │ Polls   │ Maint    │         │                      │
│ bot (S2)  │ API (S1) │ API      │ Payment  │         │                      │
│           │          │ 40%      │ ✅       │         │                      │
│           │          │          │          │         │                      │
│ Forecast  │ Work     │ Swagger │ Visitor  │         │                      │
│ (S2)      │ API (S1) │ YAML     │ OTP ✅   │         │                      │
│           │          │ 60%      │          │         │                      │
│           │          │          │          │         │                      │
│ UAT (S2)  │ Test:    │ Test:   │ Pre-     │         │                      │
│           │ Security │ Security│ approval │         │                      │
│           │ (S1)     │ (S1)    │ ✅       │         │                      │
│           │          │ 30%     │          │         │                      │
└──────────┴──────────┴──────────┴──────────┴──────────┴──────────────────────┘
```

## Task Card Template

Each task card on the board contains:

```
─────────────────────────────────────
[S1] Complaint CRUD endpoint
─────────────────────────────────────
📝 Description:
  Build REST API for complaint CRUD:
  GET/POST /api/complaints
  PATCH /api/complaints/:id

👤 Assignee: Aditya Kumar
🏷️ Labels: epic:complaints, sprint-1
📅 Due: 29 Jul 2026
⏱️ Estimate: 6 hours

✅ Checklist:
  [ ] POST /api/complaints — create complaint
  [ ] GET /api/complaints — list with filters
  [ ] GET /api/complaints/:id — single complaint
  [ ] PATCH /api/complaints/:id — update status
  [ ] Input validation
  [ ] Error handling
  [ ] Test cases documented
  [ ] Reviewed by peer
─────────────────────────────────────
```

## How to Access the Board

1. Go to **GitHub Repository**: `github.com/iitm/MAY2026-Team-054`
2. Click **Projects** tab
3. Select **"Habitia — Sprint Board"**
4. Use filters: `label:sprint-1`, `assignee:aditya` etc.
