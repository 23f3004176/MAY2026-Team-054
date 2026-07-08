# Habitia V1 Frontend Release Notes

Date: 2026-07-09  
Team: Team-054, CosTan  
Scope: Frontend-only V1 demo with mock Pinia data.

## What Is Included

- Role-aware demo login for Resident, Society Secretary, Cashier/Treasurer, Security Guard, and Committee Member.
- Adaptive dashboards with role-specific shortcuts, metrics, alerts, and next actions.
- Finance flows for collections, dues, expenses, payments, receipts, category insights, and export placeholders.
- Security flows for OTP verification, visitor pre-approval, walk-in logging, and courier handoff.
- Complaint management with raise, classify, assign, status, remarks, and smart-routing simulation.
- Community hub for announcements, documents, polls, voting, and governance visibility.
- Operations flows for staff attendance, utility meter updates, and maintenance work progress.
- AI demo flows for assistant chat, receipt extraction, cash forecast, report generation, meeting minutes, smart routing, and anomaly flags.
- Polished navigation, route transitions, status feedback motion, modal transitions, and reduced-motion support.
- Responsive/accessibility fixes and QA evidence.

## Demo Notes

- No backend is required.
- No real authentication, OTP, payment gateway, OCR, or AI service is called.
- The app uses Pinia mock data so every reviewer can explore full workflows locally.
- Start at `/login`, choose any role card, and use the sidebar or mobile bottom navigation to move through the journey.

## Evidence

- Screenshot inventory: [docs/screenshots/README.md](screenshots/README.md)
- Responsive/accessibility QA: [docs/responsive-accessibility-checklist.md](responsive-accessibility-checklist.md)
- Local build command:

```bash
cd frontend
npm run build
```

## Final QA Result

- Production build passes.
- `git diff --check` passes.
- Browser QA sweep passes: 27 screens x 4 viewport widths = 108 route checks, 0 failures.
- Screenshot set contains 27 PNG files at 1440 x 900.

## Known Limits

- V1 is intentionally mock-first.
- Uploaded files, payments, OTP delivery, backend persistence, and model-backed AI are future integration work.
- Export buttons demonstrate expected user flow but do not generate production PDF/XLS files yet.

