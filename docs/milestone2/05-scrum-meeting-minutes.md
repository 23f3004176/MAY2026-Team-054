# Scrum Meetings Schedule & Minutes — Habitia

## Scrum Ceremonies

| Ceremony | Schedule | Duration | Platform |
|----------|----------|----------|----------|
| **Daily Standup** | Mon–Sat, 10:00 AM IST | 15 min | Google Meet |
| **Sprint Planning** | First day of each sprint, 10:00 AM IST | 90 min | Google Meet |
| **Sprint Review** | Last day of each sprint, 3:00 PM IST | 60 min | Google Meet |
| **Sprint Retrospective** | Last day of each sprint, 4:00 PM IST | 45 min | Google Meet |
| **Backlog Refinement** | Every Wednesday, 3:00 PM IST | 30 min | Google Meet |

---

## Meeting 1: Sprint 1 Planning

**Date:** 22 July 2026  
**Time:** 10:00 – 11:30 AM IST  
**Location:** Google Meet  
**Attendees:** Muktavali Rao (SM), S Ramakrishnan, Chinmoy Das, Aditya Kumar, Abhijay Sharma  
**Type:** Sprint Planning  

### Agenda
1. Review Milestone 1 user stories and map to API endpoints
2. Break down Sprint 1 scope (Epics 1–5)
3. Assign tasks and estimate hours
4. Define Definition of Done

### Discussion Summary
- **Muktavali Rao** presented the Sprint 1 goal: "Build all core REST APIs for Epics 1–5 with test cases and Swagger documentation."
- **Aditya Kumar** proposed splitting backend work: he will handle Finance, Complaints, and Operations APIs; Ramakrishnan will handle Security and Community APIs.
- **Chinmoy Das** suggested creating the Swagger/OpenAPI YAML in parallel with development to catch endpoint mismatches early.
- **Abhijay Sharma** emphasized that each API must have at least 3 test cases: happy path, validation error, and edge case.

### Task Allocation

| Task | Owner | Est. Hours |
|------|-------|-----------|
| Expense CRUD + Dashboard API | Aditya Kumar | 10 |
| Maintenance Payment API | Aditya Kumar | 6 |
| Visitor OTP + Pre-approval API | S Ramakrishnan | 9 |
| Courier Tracking API | S Ramakrishnan | 3 |
| Complaint CRUD + Status API | Aditya Kumar | 6 |
| Announcements + Documents API | Aditya Kumar | 5 |
| Polls & Voting API | S Ramakrishnan | 4 |
| Staff + Meters + Work API | S Ramakrishnan / Aditya Kumar | 7 |
| Swagger YAML | Chinmoy Das | 4 |
| Test Cases (all modules) | Chinmoy Das / Abhijay Sharma | 16 |

### Definition of Done
- [ ] API endpoint functional and tested via Postman/curl
- [ ] Input validation and error handling implemented
- [ ] Test cases documented (input, expected output, actual output)
- [ ] Swagger YAML updated
- [ ] Code reviewed by at least 1 other team member

### Decisions
1. All APIs will return standard JSON: `{ "success": bool, "data": ..., "error": string? }`
2. Authentication will use JWT tokens passed via `Authorization: Bearer <token>` header
3. Error codes: 400 (validation), 401 (auth), 404 (not found), 500 (server error)

### Next Meeting
Daily standup: tomorrow at 10:00 AM

---

## Meeting 2: Mid-Sprint Check-in & Review

**Date:** 28 July 2026  
**Time:** 3:00 – 3:30 PM IST  
**Location:** Google Meet  
**Attendees:** Muktavali Rao, S Ramakrishnan, Chinmoy Das, Aditya Kumar, Abhijay Sharma  
**Type:** Backlog Refinement + Progress Check  

### Agenda
1. Review progress against Sprint 1 plan
2. Discuss blockers
3. Refine remaining backlog items

### Progress Update

| Team Member | Completed | In Progress | Blockers |
|-------------|-----------|-------------|----------|
| Aditya Kumar | Expense CRUD ✅, Maintenance Payment API ✅ | Complaint CRUD (80%) | None |
| S Ramakrishnan | Visitor OTP ✅, Pre-approval ✅ | Courier API (60%), Polls (40%) | Need clarity on poll vote deduplication |
| Chinmoy Das | Finance test cases ✅, Swagger (partial) | Swagger YAML, Security test cases | Waiting for final API specs |
| Abhijay Sharma | Finance test cases submitted ✅ | Security test cases | None |

### Discussion
- **Issue:** Poll vote deduplication — how to prevent a user from voting twice?
  - **Resolution:** Add a `poll_votes` junction table with a UNIQUE constraint on `(poll_id, user_id)`.
- **Issue:** Swagger YAML is being updated iteratively; final version will be ready by Sprint 1 end.
- **Decision:** Move "Announcements API" finish date to 30 July (one day slip) — manageable.

### Action Items
1. S Ramakrishnan: Add `poll_votes` table to database schema ✓
2. Chinmoy Das: Share partial Swagger YAML by tomorrow for review
3. Aditya Kumar: Complete Complaint API by 29 July

---

## Meeting 3: Sprint 1 Review & Retrospective

**Date:** 2 August 2026  
**Time:** 3:00 – 4:45 PM IST  
**Location:** Google Meet  
**Attendees:** Muktavali Rao, S Ramakrishnan, Chinmoy Das, Aditya Kumar, Abhijay Sharma  
**Type:** Sprint Review + Retrospective  

### Sprint 1 Review — Demo

#### Completed (✓)
- ✅ Expense CRUD API (Aditya)
- ✅ Maintenance Payment API (Aditya)
- ✅ Visitor OTP Verification API (Ramakrishnan)
- ✅ Visitor Pre-approval API (Ramakrishnan)
- ✅ Courier Tracking API (Ramakrishnan)
- ✅ Complaint CRUD + Status API (Aditya)
- ✅ Announcements API (Aditya)
- ✅ Documents Repository API (Aditya)
- ✅ Polls & Voting API (Ramakrishnan)
- ✅ Staff Management API (Aditya)
- ✅ Meter Reading API (Ramakrishnan)
- ✅ Work Tracking API (Ramakrishnan)
- ✅ Swagger YAML (Chinmoy) — all endpoints documented
- ✅ Test Cases — Finance, Security, Complaints, Community, Operations (Chinmoy, Abhijay)

#### Metrics
- **13 APIs created** across 5 epics
- **42 test cases** documented
- **100% of Sprint 1 scope** delivered

### What Went Well (Retrospective)
- Good parallelization: backend devs worked independently on different epics
- Early Swagger creation caught API inconsistencies early
- Test-first approach helped identify edge cases before code freeze

### What Could Be Improved
- Need better upfront API contract agreement before coding starts
- Some test cases had to be rewritten when response format changed
- Communication around schema changes could be faster

### Action Items for Sprint 2
1. Agree on API contracts during Sprint Planning before coding
2. Use a shared Postman collection for real-time API testing
3. Schedule a daily 5-min integration sync between frontend + backend devs

### Sprint 2 Planning (deferred)
Sprint 2 planning scheduled for tomorrow (3 Aug) at 10:00 AM.

---

## Daily Standup Format

Each team member answers:
1. **What did I do yesterday?**
2. **What will I do today?**
3. **Any blockers?**

### Sample Daily Standup (27 Jul 2026)

| Person | Yesterday | Today | Blockers |
|--------|-----------|-------|----------|
| S Ramakrishnan | Finished Visitor OTP API | Start pre-approval + courier APIs | None |
| Aditya Kumar | Completed Expense CRUD + Dashboard | Start Maintenance Payment API | Need Treasurer role spec for payment flow |
| Chinmoy Das | Wrote 6 test cases for Finance APIs | Continue test cases + start Swagger | None |
| Abhijay Sharma | Reviewed Expense API code | Write Security API test cases | Waiting for Security API to stabilize |
| Muktavali Rao | Updated GitHub Project board | Review Complaint API design | None |
