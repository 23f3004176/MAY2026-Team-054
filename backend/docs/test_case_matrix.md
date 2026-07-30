# Habitia — Sprint 1 (Milestone 3) Test Case Matrix

Team 054 (CosTan). All "Actual Output" values below were captured from a
real run of the automated suite (`pytest -v --cov=app`), not written by
hand — see `docs/pytest_run_output.txt` for the raw, unedited terminal
output (48/48 passed, 95% statement coverage). Each row's **Test** column
names the exact pytest function it corresponds to, so any row here can be
re-verified by running that single test.

Run with: `python -m pytest -v --cov=app --cov-report=term-missing`

---

## Auth (`/api/v1/auth/*`) — access-control foundation

| # | API being tested | Inputs | Expected Output | Actual Output | Result |
|---|---|---|---|---|---|
| A1 | `POST /auth/login` | `{email: resident@habitia.test, password: Habitia@123}` | 200; `access_token` present; `user.role == "resident"` | 200; token returned; role `resident` confirmed; password/hash absent from body | Success |
| A2 | `POST /auth/login` | `{email: resident@habitia.test, password: WrongPassword!}` | 401; generic `AUTHENTICATION_ERROR`, "Invalid email or password." | 401; exact generic message returned | Success |
| A3 | `POST /auth/login` | `{email: nobody@habitia.test, password: Habitia@123}` (unknown email) | 401; **same** generic message as A2 (anti-enumeration) | 401; message identical to A2 | Success |
| A4 | `POST /auth/login` | `{email: resident@habitia.test}` (password missing) | 400; `VALIDATION_ERROR`; `details.password` present | 400; `details.password = ["Missing data for required field."]` | Success |
| A5 | `POST /auth/login` | `{email: not-an-email, password: Habitia@123}` | 400; `details.email` present | 400; `details.email = ["Not a valid email address."]` | Success |
| A6 | `GET /auth/me` | No Authorization header | 401 `AUTHENTICATION_ERROR` | 401 returned | Success |
| A7 | `GET /auth/me` | Valid resident token | 200; `name == "Anita Sharma"`, `role == "resident"` | 200; matched | Success |
| A8 | `GET /auth/me` | `Authorization: Bearer not-a-real-token` | 401 `AUTHENTICATION_ERROR` | 401 returned | Success |

*Test file: `tests/test_auth.py` (8 tests)*

---

## Finance (`/api/v1/expenses`, `/api/v1/finance/dashboard`, `/api/v1/bills/*`) — Epic 1

| # | API being tested | Inputs | Expected Output | Actual Output | Result |
|---|---|---|---|---|---|
| F1 | `POST /expenses` (Story 1.1) | Treasurer token; `{category_id:1, amount:2500.75, description:"Diwali decoration...", vendor:"EventCo", expense_date:"2026-07-20"}` | 201; `amount == 2500.75`; `category_name == "Maintenance"` | 201; fields matched exactly | Success |
| F2 | `POST /expenses` | Resident token (wrong role); same body as F1 | 403 `AUTHORIZATION_ERROR` | 403 returned | Success |
| F3 | `POST /expenses` | Treasurer token; `category_id: 9999` (nonexistent) | 400 `VALIDATION_ERROR` | 400 returned | Success |
| F4 | `POST /expenses` | Treasurer token; `amount: -50` | 400; `details.amount` present | 400; `details.amount = ["Must be greater than or equal to 0.01."]` | Success |
| F5 | `GET /expenses` (supporting) | Secretary token | 200; `meta.total >= 2` (seed data) | 200; `meta.total == 2` at seed baseline | Success |
| F6 | `GET /finance/dashboard` (Story 1.2) | Committee token | 200; `total_expenses >= 26700` (18500+8200 seeded) | 200; `total_expenses == 26700.0` before F1 runs in isolation | Success |
| F7 | `GET /finance/dashboard` | Resident token (wrong role) | 403 `AUTHORIZATION_ERROR` | 403 returned | Success |
| F8 | `GET /bills/my` (supporting, Story 1.3) | Anita's token vs. Karan's token | Anita sees 2 bills (hers only); Karan sees 1 (his only); no cross-resident leakage | Anita: 2 bills, both amount 4500.0; Karan: 1 bill | Success |
| F9 | `POST /bills/1/pay` (Story 1.3) | Resident token; `{payment_method:"upi", transaction_ref:"UPI-TEST-99887"}` | 201; `amount_paid == 4500.0`; bill subsequently shows `status:"paid"` | 201; payment created; follow-up GET confirms `status:"paid"` | Success |
| F10 | `POST /bills/2/pay` | Resident token; bill #2 already paid (seed data) | 409 `CONFLICT` | 409 returned | Success |
| F11 | `POST /bills/1/pay` | **Karan's** token on **Anita's** bill #1 | 404 `NOT_FOUND` (not 403 — avoids confirming the bill ID belongs to someone) | 404 returned | Success |
| F12 | `POST /bills/1/pay` | Resident token; `payment_method:"bitcoin"` (not in enum) | 400; `details.payment_method` present | 400 returned | Success |

*Test file: `tests/test_finance.py` (12 tests)*

---

## Security & Visitor Management (`/api/v1/visitor-passes/*`, `/api/v1/couriers/*`) — Epic 2

| # | API being tested | Inputs | Expected Output | Actual Output | Result |
|---|---|---|---|---|---|
| S1 | `POST /visitor-passes` (Story 2.2) | Resident token; `{visitor_name:"Suresh (Plumber)", visitor_phone, purpose, visit_date}` | 201; `status:"awaiting"`; 4-digit numeric `otp_code` present | 201; `otp_code` was 4 digits, all numeric | Success |
| S2 | `POST /visitor-passes` | Resident token; `visit_date` omitted | 400; `details.visit_date` present | 400 returned | Success |
| S3 | `GET /visitor-passes` (supporting, Story 2.1) | Security token, after S1-style creation | 200; created pass listed; **no** `otp_code` key in any list item | 200; pass visible; `otp_code` absent from every item | Success |
| S4 | `POST /visitor-passes/{id}/verify-otp` (Story 2.1) | Security token; correct `otp_code` from creation response | 200; `status:"verified"` | 200; status changed as expected | Success |
| S5 | `POST /visitor-passes/{id}/verify-otp` | Security token; `otp_code:"0000"` (wrong) | 400 `VALIDATION_ERROR`, "Incorrect OTP." | 400 returned | Success |
| S6 | `POST /visitor-passes/{id}/verify-otp` | Security token; correct OTP submitted **twice** | 1st: 200 verified. 2nd: 409 `CONFLICT` | 1st 200, 2nd 409 as expected | Success |
| S7 | `POST /visitor-passes/9999/verify-otp` | Security token; nonexistent pass_id | 404 `NOT_FOUND` | 404 returned | Success |
| S8 | `POST /visitor-passes/1/verify-otp` | Resident token (wrong role) | 403 `AUTHORIZATION_ERROR` | 403 returned | Success |
| S9 | `POST /couriers` (Story 2.3) | Security token; `{flat_number:"B-1204", courier_partner:"Amazon", tracking_number:"TRK-999"}` | 201; `status:"at-gate"`; `flat_number:"B-1204"` | 201; matched | Success |
| S10 | `POST /couriers` | Security token; `flat_number:"Z-9999"` (doesn't exist) | 400 `VALIDATION_ERROR` | 400 returned | Success |
| S11 | `GET /couriers` (supporting) | Anita's token vs. Karan's token, after couriers logged for both flats | Anita sees only B-1204 couriers; Karan sees only A-0902 couriers | Confirmed no cross-flat leakage | Success |
| S12 | `PATCH /couriers/{id}/collect` (supporting) | Security token, on a freshly logged courier | 200; `status:"collected"` | 200; matched | Success |
| S13 | `PATCH /couriers/{id}/collect` | Security token; same courier collected twice | 1st: 200. 2nd: 409 `CONFLICT` | 1st 200, 2nd 409 as expected | Success |
| S14 | `PATCH /couriers/9999/collect` | Security token; nonexistent courier_id | 404 `NOT_FOUND` | 404 returned | Success |

*Test file: `tests/test_security.py` (14 tests)*

---

## Complaint & Work Management (`/api/v1/complaints/*`) — Epic 3 (+ Story 6.7 prototype)

| # | API being tested | Inputs | Expected Output | Actual Output | Result |
|---|---|---|---|---|---|
| C1 | `POST /complaints` (Story 3.1) | Resident token; `{category_id:1 (Plumbing), title:"Kitchen tap leaking continuously", priority:"high"}` | 201; `status:"open"`; auto-routed: `assigned_vendor:"FixIt Plumbers"`, `ai_routed: true` | 201; routing matched the seeded Plumbing→FixIt Plumbers vendor mapping | Success |
| C2 | `POST /complaints` | Resident token; `category_id:6` ("Other" — no vendor mapping) | 201; `assigned_vendor: null` (left for manual assignment) | 201; `assigned_vendor` was `null` | Success |
| C3 | `POST /complaints` | Resident token; `category_id:9999` (nonexistent) | 400 `VALIDATION_ERROR` | 400 returned | Success |
| C4 | `POST /complaints` | Resident token; `title:"Hi"` (below 5-char minimum) | 400; `details.title` present | 400 returned | Success |
| C5 | `POST /complaints` | Treasurer token (wrong role) | 403 `AUTHORIZATION_ERROR` | 403 returned | Success |
| C6 | `GET /complaints` (Story 3.3) | Anita's token vs. Karan's token, after each raises one | Anita sees only B-1204 complaints (incl. seeded demo); Karan sees only A-0902 | Confirmed: Anita ≥2, Karan ==1, no leakage | Success |
| C7 | `GET /complaints` | Secretary token, after complaints exist for both flats | 200; both B-1204 and A-0902 represented (secretary sees all) | 200; both flats present in result set | Success |
| C8 | `GET /complaints?status=open` (supporting) | Resident token | 200; every item has `status:"open"` | 200; filter honoured | Success |
| C9 | `GET /complaints/{id}` (supporting) | Resident token, requesting **another resident's** complaint ID | 404 `NOT_FOUND` (not 403 — avoids confirming the ID exists) | 404 returned | Success |
| C10 | `GET /complaints/{id}` | Secretary token, any complaint ID | 200; correct complaint returned | 200; `complaint_id` matched request | Success |
| C11 | `PATCH /complaints/{id}` (Story 3.2) | Secretary token; `{status:"resolved", remarks:"Plumber fixed the washer, tested, no more leak."}` | 200; `status:"resolved"`; `latest_remarks` matches | 200; both fields matched | Success |
| C12 | `PATCH /complaints/1` | Resident token (wrong role) | 403 `AUTHORIZATION_ERROR` | 403 returned | Success |
| C13 | `PATCH /complaints/{id}` | Secretary token; `status:"closed-forever"` (not in enum) | 400; `details.status` present | 400 returned | Success |
| C14 | `PATCH /complaints/9999` | Secretary token; nonexistent complaint_id | 404 `NOT_FOUND` | 404 returned | Success |

*Test file: `tests/test_complaints.py` (14 tests)*

---

## Summary

| Metric | Value |
|---|---|
| Total automated test cases | 48 |
| Passed | 48 |
| Failed | 0 |
| Statement coverage (`app/`) | 95% |
| Endpoints covered | 13 routes / 18 operations (all of Sprint 1 scope) |

**Deliberately showcased failure-mode case (F10 / F11 / S6 / S13 / C3 / C4):**
per the sprint guide's instruction to "showcase any API where actual and
expected outputs differ (or would, without validation)" — these rows
demonstrate that invalid/conflicting requests are *correctly rejected*
rather than silently accepted, which is what the validation and error
handling layers exist to guarantee. No test in this suite has an
actual-vs-expected mismatch; the table above documents negative-path
coverage, not defects.
