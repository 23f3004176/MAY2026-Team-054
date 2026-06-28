# Product

## Register

product

## Users

Habitia serves five residential-society roles with different day-to-day
workflows:

- Residents use the app on mobile to pay dues, pre-approve visitors, raise
  complaints, read announcements, access documents, vote in polls, and ask quick
  society questions.
- Society secretaries use it as an administration console for announcements,
  complaints, staff, utility readings, maintenance work, finances, and reports.
- Treasurers use it to track collections, record expenses, scan receipts,
  forecast cash flow, and generate financial summaries.
- Security guards use it at the gate to verify visitor OTPs, allow entry, log
  walk-ins, and manage courier handoffs.
- Committee members use it for oversight: finances, polls, work progress,
  forecasts, reports, and governance decisions.

Most users are not seeking a decorative experience. They are trying to complete
high-frequency society tasks with less WhatsApp back-and-forth, fewer paper
records, and clearer accountability.

## Product Purpose

Habitia centralizes society administration, finance, security, community
communication, operations, and AI assistance into one role-aware interface. It
replaces fragmented spreadsheets, message groups, phone calls, registers, and
manual follow-ups with a cleaner product workflow.

For V1, success means the frontend can convincingly demonstrate the complete
Milestone scope without a backend:

- Role-based entry and navigation.
- Interactive mock workflows for all core epics.
- A polished mobile-first app shell.
- Clear dashboards for every role.
- Simulated AI features that feel intentional, useful, and explainable.
- Reviewer-ready documentation and screenshots.

## Brand Personality

The brand should feel:

- Trustworthy: suitable for society money, gate access, complaints, and records.
- Calm: residents and admins should not feel overwhelmed.
- Helpful: the UI should guide users through forms, statuses, and next actions.
- Modern: AI and automation should feel like practical assistance, not gimmicks.
- Civic: the product should feel like it belongs to a community, not a generic
  SaaS dashboard.

Voice should be concise, direct, and reassuring. Prefer plain labels like
"Verify visitor", "Pay maintenance", "Raise complaint", and "Generate report".
Avoid clever product copy where a task label would be clearer.

## Anti-references

Habitia should not look or feel like:

- A generic violet SaaS admin template.
- A flashy AI landing page with purple gradients and oversized marketing copy.
- A WhatsApp clone.
- A spreadsheet UI with low hierarchy and cramped controls.
- A student prototype full of emoji icons, inconsistent cards, and placeholder
  copy.
- A dark cyber dashboard that makes society operations feel technical or cold.
- A decorative Reactbits showcase where motion is more important than the task.

Reactbits-style ideas may inspire selected interactions, but the app must remain
a usable Vue product interface. React-only components should not be pasted into
the Vue frontend.

## Design Principles

1. Make each role's next action obvious.
2. Keep the system calm even when the data is urgent.
3. Use status, progress, and confirmation to build trust.
4. Make simulated AI feel practical and reviewable.
5. Prefer consistent product patterns over surprise.
6. Treat mobile as the primary resident and guard experience.

## Accessibility & Inclusion

Target WCAG AA for the V1 frontend:

- Body text contrast should meet at least 4.5:1.
- Large text and data visuals should meet at least 3:1.
- All form fields need visible labels and clear validation feedback.
- Icon-only buttons need accessible names.
- Keyboard navigation must follow visual order.
- Focus states must be visible.
- Touch targets should be at least 44px.
- Status should not rely on color alone.
- Motion must respect `prefers-reduced-motion`.
- Mobile navigation must not hide content under fixed bars.
