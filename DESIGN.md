# Design

## Style Prompt

Habitia is a calm, premium product interface for residential society operations.
It should feel trustworthy enough for payments, gate access, complaints, and
financial reports, while remaining friendly enough for residents using it on a
phone. The visual system should be clean, civic, and task-focused: restrained
color, crisp icons, high readability, useful motion, and clear role-aware
navigation.

Physical scene: a resident checks dues on a phone in the evening, a guard verifies
visitors at a busy gate, and a secretary reviews complaints and finances on a
laptop during office hours. The UI should reduce effort in all three contexts.

## Register

product

Design serves the task. Habitia is not a marketing site, portfolio, or animation
showcase. Familiar product patterns are a strength when they make the user faster.

## Design Preflight

The creative direction was selected with deterministic gpt-taste-style RNG for
future high-polish surfaces:

```text
seed=117
hero=Cinematic Center; font=Cabinet Grotesk
components=Horizontal Accordions, Inline Typography Images, Feedback/Testimonial Carousel
gsap=Image Scale & Fade Scroll, Scrubbing Text Reveals
```

How to apply this in V1:

- Use the cinematic center idea only for the login/role-entry screen.
- Use Cabinet Grotesk or a close sans fallback for large brand moments; use a
  stable sans stack for dense product UI.
- Do not force marketing-page AIDA structure into dashboard screens.
- Horizontal accordions, inline imagery, and testimonial carousel are optional
  later showcase patterns, not required for the core app.
- GSAP or Reactbits-inspired motion must support state, progress, or onboarding.
  It must not block task flow.

## Color Strategy

Use a restrained product palette. Accent color is for primary actions, active
navigation, focus, selected states, and important semantic signals.

Implemented tokens (`frontend/src/assets/styles.css`):

| Token | Value | Role |
| --- | --- | --- |
| `--c-bg` | `oklch(0.985 0.006 250)` | App background |
| `--c-surface` | `oklch(1 0 0)` | Cards, panels, dialogs |
| `--c-surface-muted` | `oklch(0.965 0.008 250)` | Sidebar, subtle panels |
| `--c-text` | `oklch(0.18 0.035 255)` | Primary text |
| `--c-text-soft` | `oklch(0.43 0.035 255)` | Secondary text |
| `--c-text-faint` | `oklch(0.58 0.025 255)` | Metadata |
| `--c-border` | `oklch(0.9 0.012 250)` | Dividers and control borders |
| `--c-primary` | `oklch(0.42 0.09 190)` | Civic teal primary |
| `--c-primary-dark` | `oklch(0.34 0.08 195)` | Primary hover/pressed |
| `--c-primary-soft` | `oklch(0.94 0.04 190)` | Selected/hover backgrounds |
| `--c-accent` | `oklch(0.62 0.13 70)` | Warm ochre accent |
| `--c-success` | `oklch(0.52 0.13 150)` | Success states |
| `--c-warn` | `oklch(0.58 0.13 72)` | Warnings and due items |
| `--c-danger` | `oklch(0.56 0.2 28)` | Errors and destructive states |
| `--c-info` | `oklch(0.5 0.12 230)` | Informational states |
| `--c-ring` | `oklch(0.52 0.1 190)` | Focus outline |

Each semantic colour has a `-soft` companion (`--c-success-soft`, `--c-danger-soft`,
…) for tinted backgrounds — status strips and badges pair the two.

Radii come from a four-step scale, not literal pixels: `--radius-sm` (10px),
`--radius` (14px), `--radius-lg` (16px), `--radius-pill` (999px).

Shared components live in the same file rather than being restyled per view:

| Class | Use |
| --- | --- |
| `.notice-strip` + `.error` / `.success` / `.info` / `.warn` | One-line status strip; the tone class is required |
| `.notice-strip.inline` | Short inline confirmation pill inside a row of controls |
| `.success-panel` | Centred "action landed" block: icon tile, heading, one line of detail |
| `.eyebrow` | Small label above a section heading |
| `.ai-prose` | Rendered Markdown from AI replies and summaries |

Avoid:

- AI purple/pink gradients.
- Beige/cream body backgrounds.
- Gray text that fails contrast.
- Color-only status communication.
- One-off raw hex values inside individual screens.

## Typography

Primary direction:

- Brand/display: Cabinet Grotesk if available, otherwise Satoshi, Geist, or
  system sans.
- Product UI: Satoshi or system sans.
- Numeric values: tabular numbers.

Scale:

- Page title: 24-32px depending on viewport.
- Section title: 18-22px.
- Card title: 15-17px.
- Body: 15-16px.
- Metadata: 12-13px.
- Button labels: 14-15px, 600 weight.

Rules:

- Do not use display fonts in dense labels, table-like rows, buttons, or form
  controls.
- Keep product headings fixed and readable rather than fluidly oversized.
- Use `text-wrap: balance` for page headings.
- Keep body line length around 65-75 characters where prose appears.

## Layout

Core structure:

- Desktop: persistent sidebar, sticky topbar, constrained content area.
- Mobile: sticky topbar, bottom navigation with at most five primary items, and
  drawer for the rest.
- Tablet: content grids become two-column where useful, but navigation remains
  predictable.

Spacing:

- Use a 4/8px rhythm.
- Component gaps: 8, 12, 16px.
- Section gaps: 20, 24, 32px.
- Page gutters: 16px mobile, 24px tablet, 32px desktop.

Cards:

- Use cards for repeated items, dialogs, stat panels, and framed tools.
- Do not put cards inside cards.
- Radius should generally be 12-16px.
- Avoid pairing a 1px border with a large soft shadow. Use either a subtle border
  or a small elevation, not both as decoration.

## Components

Required shared components:

- App shell.
- Sidebar navigation.
- Mobile bottom navigation.
- Drawer.
- Page header.
- Stat card.
- Action card.
- List row.
- Badge.
- Button.
- Icon button.
- Form field.
- Select field.
- Textarea field.
- Dialog.
- Tabs or segmented control.
- Progress bar.
- Chart block.
- Empty state.
- Skeleton state.
- Toast or confirmation strip.

All interactive components need:

- Default state.
- Hover state.
- Focus state.
- Active/pressed state.
- Disabled state.
- Loading state where async/simulated work happens.
- Error or validation state where input is accepted.

## Icons

Use `@lucide/vue` for structural icons.

Do not use emoji as:

- Navigation icons.
- Role icons.
- Stat card icons.
- Empty-state icons.
- Button icons.
- AI/finance/security status icons.

Icon rules:

- One consistent stroke style.
- 18-20px inside dense UI.
- 22-24px for larger cards.
- Icon-only buttons must have accessible labels.
- Icons must not be the only signal for status.

## Motion

Motion should help users understand cause and effect.

Allowed:

- Route fade or short directional transition.
- Drawer/dialog entrance.
- Button press feedback.
- Loading and success transitions.
- Scanner progress animation.
- Chart reveal.
- Toast/confirmation entrance.

Optional later:

- Reactbits-inspired effects adapted to Vue/CSS.
- GSAP for route, chart, and scanner moments.
- HyperFrames or motion-graphics video for a final showcase artifact.

Rules:

- Typical duration: 150-250ms.
- Complex transitions: 400ms max.
- Use transform and opacity.
- Do not animate width/height/top/left for routine UI.
- Respect `prefers-reduced-motion`.
- Content must be visible without waiting for animation.

## Reactbits Boundary

Reactbits is a design inspiration source for V1, not a reason to switch stacks.
The canonical app remains Vue.

Use Reactbits ideas only when they can be translated into Vue-safe patterns:

- Subtle click feedback.
- Animated cards.
- Gentle text reveal.
- Lightweight background treatment.
- Progress/scanner motion.

Do not paste React-only components into the Vue app. If an effect is needed,
rebuild it as Vue/CSS/GSAP with accessible fallbacks.

## Accessibility

Target WCAG AA:

- Body text contrast at least 4.5:1.
- Large text and icons at least 3:1.
- Visible focus rings.
- Skip link to main content.
- Semantic heading order.
- Labels for all form controls.
- `aria-label` for icon-only controls.
- Dialog close controls.
- Touch targets at least 44px.
- Reduced-motion support.
- Status includes text, not color alone.
- Chart summaries for screen readers.

## What Not To Do

- Do not use emoji icons in structural UI.
- Do not use AI-purple/pink gradients.
- Do not make dashboard screens look like landing pages.
- Do not use decorative motion without state meaning.
- Do not create nested card layouts.
- Do not over-round cards beyond 16px.
- Do not use gradient text.
- Do not use decorative CSS grid backgrounds.
- Do not use placeholder-only labels.
- Do not hide important controls in hover-only interactions.
