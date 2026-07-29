# API Mismatch Showcase — Negative Path Verification

Team 054 (CosTan) — Habitia Sprint 1

## Summary
All 199 automated tests pass. No actual mismatches (expected ≠ actual) were found.
The table below documents deliberately tested negative paths — cases where the
system correctly rejects invalid, unauthorized, or conflicting requests.

## Negative Path Cases

| Case ID | Endpoint | Invalid Input | Expected Rejection | Actual Response | Status |
|---|---|---|---|---|---|
| NEG-AUTH-001 | POST /auth/login | Wrong password | 401 AUTHENTICATION_ERROR | 401 returned | CORRECTLY REJECTED |
| NEG-AUTH-002 | POST /auth/login | Unknown email | 401 AUTHENTICATION_ERROR | 401 returned | CORRECTLY REJECTED |
| NEG-AUTH-003 | POST /auth/login | Missing fields | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-AUTH-004 | POST /auth/login | Malformed email | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-AUTH-005 | GET /auth/me | Missing token | 401 AUTHENTICATION_ERROR | 401 returned | CORRECTLY REJECTED |
| NEG-AUTH-006 | GET /auth/me | Invalid garbage token | 401 AUTHENTICATION_ERROR | 401 returned | CORRECTLY REJECTED |
| NEG-FIN-001 | POST /expenses | Unauthorized role (Resident) | 403 AUTHORIZATION_ERROR | 403 returned | CORRECTLY REJECTED |
| NEG-FIN-002 | POST /expenses | Unknown category ID | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-FIN-003 | POST /expenses | Negative amount | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-FIN-004 | GET /finance/dashboard | Unauthorized role (Resident) | 403 AUTHORIZATION_ERROR | 403 returned | CORRECTLY REJECTED |
| NEG-FIN-005 | POST /bills/{id}/pay | Bill already paid | 409 CONFLICT | 409 returned | CORRECTLY REJECTED |
| NEG-FIN-006 | POST /bills/{id}/pay | Another resident's bill ID | 404 NOT_FOUND | 404 returned | CORRECTLY REJECTED |
| NEG-FIN-007 | POST /bills/{id}/pay | Invalid payment method | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-SEC-001 | POST /visitor-passes/{id}/verify-otp | Incorrect OTP code | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-SEC-002 | POST /visitor-passes/{id}/verify-otp | Already verified pass | 409 CONFLICT | 409 returned | CORRECTLY REJECTED |
| NEG-SEC-003 | POST /visitor-passes/{id}/verify-otp | Nonexistent pass ID | 404 NOT_FOUND | 404 returned | CORRECTLY REJECTED |
| NEG-SEC-004 | POST /visitor-passes/{id}/verify-otp | Unauthorized role (Resident) | 403 AUTHORIZATION_ERROR | 403 returned | CORRECTLY REJECTED |
| NEG-SEC-005 | POST /couriers | Unknown flat number | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-SEC-006 | PATCH /couriers/{id}/collect | Already collected courier | 409 CONFLICT | 409 returned | CORRECTLY REJECTED |
| NEG-SEC-007 | POST /visitor-passes/walk-in | Unauthorized role (Resident) | 403 AUTHORIZATION_ERROR | 403 returned | CORRECTLY REJECTED |
| NEG-SEC-008 | PATCH /visitor-passes/{id}/mark-inside| Unverified visitor pass | 409 CONFLICT | 409 returned | CORRECTLY REJECTED |
| NEG-CMP-001 | POST /complaints | Unknown category ID | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-CMP-002 | POST /complaints | Unauthorized role (Treasurer) | 403 AUTHORIZATION_ERROR | 403 returned | CORRECTLY REJECTED |
| NEG-CMP-003 | GET /complaints/{id} | Another resident's complaint | 404 NOT_FOUND | 404 returned | CORRECTLY REJECTED |
| NEG-CMP-004 | PATCH /complaints/{id} | Unauthorized role (Resident) | 403 AUTHORIZATION_ERROR | 403 returned | CORRECTLY REJECTED |
| NEG-CMP-005 | PATCH /complaints/{id} | Invalid status value | 400 VALIDATION_ERROR | 400 returned | CORRECTLY REJECTED |
| NEG-CMP-006 | PATCH /complaints/{id} | Nonexistent complaint ID | 404 NOT_FOUND | 404 returned | CORRECTLY REJECTED |
