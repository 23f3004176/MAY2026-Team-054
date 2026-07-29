# Sprint 1 — User Feedback & Sprint 2 Plan

Team 054 (CosTan) — Habitia.

> **Important:** the feedback table below is a **template**, not filled-in
> data. The sprint guide requires *real* feedback from a *real* demo to
> actual end users (the same personas interviewed in Milestone 1 are a
> good first call — Shantanu the secretary persona, a treasurer, a
> security guard, a resident). Fill in the table after you run the demo
> script below. Submitting fabricated feedback would undermine the point
> of the exercise (and the evaluators can generally tell) — this scaffold
> exists to make running the *real* session fast, not to replace it.

## Suggested demo script (~15–20 minutes per persona)

1. Log in as the persona's role using the seeded demo accounts (see
   backend `README.md`).
2. Walk through the 1–2 endpoints most relevant to their persona via
   Postman or `curl` (a simple script or Postman collection hitting each
   Sprint 1 endpoint is enough — you don't need the frontend wired up yet,
   since integration is Sprint 2).
3. Ask open-ended questions, same spirit as the Milestone 1 interview
   guidance — don't ask "would you like feature X", ask about their actual
   experience of the flow:
   - "Walk me through what you'd expect to happen after logging that
     complaint — did anything surprise you?"
   - "Is there anything you'd want to know that isn't showing up here?"
   - "Would you trust this OTP flow at the gate? What would make you
     more/less confident in it?"
4. Note pain points verbatim where possible; don't paraphrase into
   feature requests on their behalf.

## Feedback log (fill in after each session)

| Persona / Role | Feature demoed | What they said | Pain point / concern raised | Action for Sprint 2 |
|---|---|---|---|---|
| _(e.g. Society Secretary)_ | Financial dashboard | | | |
| _(e.g. Security Guard)_ | OTP visitor verification | | | |
| _(e.g. Resident)_ | Raise complaint + track status | | | |
| _(e.g. Treasurer)_ | Record expense | | | |

## Sprint 2 (Milestone 4) plan

Scoped from the epics/stories **not** touched in Sprint 1, plus whatever
the feedback log above surfaces. Proposed allocation, consistent with the
sprint schedule submitted in Milestone 2:

| Priority | Item | Notes |
|---|---|---|
| 1 | Frontend ↔ backend integration | Wire the existing Vue 3 mock-data store to these real endpoints; response envelope (`{success, data, meta}`) was designed with this in mind |
| 2 | Epic 4 — Community Engagement (Announcements, Documents, Polls) | New epic, 3 stories |
| 3 | Epic 5 — Staff & Operations (Staff Management, Utility Meters, Work Progress) | Populates `assigned_staff_id` left unused in Sprint 1's `ComplaintAssignment` |
| 4 | Epic 6 remainder — AI-Powered Features (Chatbot, Receipt Scanner, Forecasting, Reports) | Story 6.7 (routing) already prototyped in Sprint 1; upgrade path documented in `app/services/routing_service.py` |
| 5 | Feedback-driven fixes | Populate from the log above once real sessions are run |

## Notes on what Sprint 1 deliberately deferred

- **GenAI API integration** (Story 6.1–6.8 broadly) — none of Sprint 1's
  endpoints call an external GenAI API. The routing logic in
  `routing_service.py` is a plain rule-based lookup, explicitly labelled
  as a prototype standing in for a future classifier/LLM call.
- **Staff Management (Epic 5)** — `ComplaintAssignment.assigned_staff_id`
  exists in the schema (matches the Milestone 2 ER diagram) but nothing
  writes to it yet; only vendor assignment is active.
- **Pagination beyond `/expenses`** — other list endpoints (`/complaints`,
  `/couriers`, `/visitor-passes`) return full result sets for now, since
  demo data volumes are small; add `page`/`per_page` consistently once
  real usage volume argues for it.
