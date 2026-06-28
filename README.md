# Habitia — AI-Powered Residential Society Management Platform

**Team:** CosTan · **Team Code:** Team-054 · IITM Online BS Degree Program

Habitia is a centralized Society Administration, Finance, Security and Community
Management platform with AI-powered assistance — built to replace the fragmented
mix of paper records, spreadsheets, WhatsApp groups and phone calls that most
residential societies rely on today.

> 📄 Requirements: *Milestone 1 Deliverable* — users, pain-point research, and the
> SMART user stories that drive the screens below.

---

## 🚧 Frontend prototypes

We have **two frontend prototypes** of the same product, built in different stacks.
Each lives on its own branch with an open **draft PR** for review.

| Prototype | Stack | Location | Branch | PR |
|-----------|-------|----------|--------|-----|
| **Vue frontend** | Vue 3 + Vite + Pinia + Vue Router | [`frontend/`](../../tree/feat/frontend-vue/frontend) | `feat/frontend-vue` | [#1](../../pull/1) |
| **Lovable prototype** | React 19 + TanStack Start + Tailwind/shadcn | [`lovable-prototype/`](../../tree/prototype/lovable-react/lovable-prototype) | `prototype/lovable-react` | [#2](../../pull/2) |

> ℹ️ The Lovable prototype's source folder was named *"Vue Flask Connect"*, but the
> app itself is **React** (TanStack Start). It's included as a point-in-time
> snapshot for design reference.

### View a prototype
```bash
git fetch origin
git checkout feat/frontend-vue        # or: prototype/lovable-react
```

### Run the Vue frontend
```bash
git checkout feat/frontend-vue
cd frontend
npm install
npm run dev          # http://localhost:5173
```

### Run the Lovable prototype
```bash
git checkout prototype/lovable-react
cd lovable-prototype
bun install
bun dev
```

Both are **frontend-only** right now — data comes from an in-memory mock store, so
no backend is required to explore them.

---

## 👥 User roles

Society Secretary · Cashier / Treasurer · Security Guard · Resident · Committee Member.
Navigation and dashboards adapt to the signed-in role.

## 🧩 Feature scope (6 epics)

| Epic | What it covers |
|------|----------------|
| **1 · Financial Management** | Record expenses, financial dashboard, online maintenance payments |
| **2 · Security & Visitors** | OTP visitor verification, visitor pre-approval, courier tracking |
| **3 · Complaint Management** | Raise, resolve and track complaints |
| **4 · Community Communication** | Announcements, document repository, polls & voting |
| **5 · Society Operations** | Staff management, utility meter readings, work-progress tracking |
| **6 · AI-Powered Features** | Chatbot, receipt scanner, cash-flow forecasting, expense categorization, financial reports, MoM summarizer, smart complaint routing, fraud detection |

> AI features are currently **simulated** in the frontend to demonstrate the UX;
> wiring them to a real model/backend is planned future work.

## 👤 Team

| Name | Roll Number | Role |
|------|-------------|------|
| Muktavali Rao | 23f1001172 | Scrum Master, Code Reviewer |
| S Ramakrishnan | 22f3000400 | Frontend Developer, Backend Developer |
| Chinmoy Das | 22f2000481 | Product Manager, Tester |
| Aditya Kumar | 23f3004176 | Backend Developer, Scrum Master |
| Abhijay Sharma | 23f3002675 | Tester, Code Reviewer |
