# Component Design — Habitia

## 1. System Architecture Overview

Habitia follows a **three-tier architecture** with a clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                            │
├─────────────────────────────────────────────────────────────────┤
│  Vue 3 SPA (Mobile-first, responsive)                           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │  Login / │ │ Dashboard│ │  Feature │ │  AI Assistant    │   │
│  │  Auth    │ │ (Role-   │ │  Views   │ │  (Chatbot,       │   │
│  │          │ │  based)  │ │          │ │   Scanner, etc)  │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
│  Vue Router · Pinia Stores · Role Guards · Lazy Loading         │
├─────────────────────────────────────────────────────────────────┤
│                     API GATEWAY LAYER                            │
├─────────────────────────────────────────────────────────────────┤
│  RESTful API (Flask / Flask-RESTful)                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │  Auth    │ │  Finance │ │ Security │ │  Community       │   │
│  │  Router  │ │  Router  │ │ Router   │ │  Router          │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
│  Request Validation · Error Handling · Rate Limiting            │
├─────────────────────────────────────────────────────────────────┤
│                     SERVICE LAYER                                │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │  Auth    │ │  Finance │ │ Security │ │  Community       │   │
│  │  Service │ │  Service │ │ Service  │ │  Service         │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
│  ┌──────────┐ ┌──────────┐ ┌────────────────────────────────┐   │
│  │  Ops     │ │  AI      │ │  Notification Service          │   │
│  │  Service │ │  Service │ │  (Email / In-App / Push)        │   │
│  └──────────┘ └──────────┘ └────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                     DATA LAYER                                   │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────┐                     │
│  │  PostgreSQL /     │  │  Redis Cache     │                     │
│  │  Relational DB    │  │  (Sessions,       │                    │
│  │  (Primary Store)  │  │   Rate Limits)    │                    │
│  └──────────────────┘  └──────────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Component Breakdown

### 2.1 Presentation Layer — Vue 3 SPA

| Component | Description | User Stories |
|-----------|-------------|--------------|
| **LoginView** | Role-selection sign-in (5 roles). No real auth in prototype — demo mode. | — |
| **DashboardView** | Role-adaptive dashboard with stats, quick actions, pinned notices. | 1.2 |
| **Finance Module** | | |
| ├ FinanceDashboard | Collection stats, expense summary, defaulter count. | 1.2 |
| ├ ExpensesView | Record + list society expenses with category filters. | 1.1, 6.4, 6.8 |
| └ PayMaintenanceView | View bills, pay online (simulated), receipt download. | 1.3 |
| **Security Module** | | |
| ├ VisitorsView | OTP verification, visitor entry/exit log. | 2.1 |
| ├ PreApproveView | Resident pre-approves visitors, generates access codes. | 2.2 |
| └ CourierView | Log deliveries, notify residents on collection. | 2.3 |
| **Complaints Module** | | |
| └ ComplaintsView | Raise, track, update complaints with category routing. | 3.1, 3.2, 3.3, 6.7 |
| **Community Module** | | |
| ├ AnnouncementsView | Pinned + chronological society notices. | 4.1 |
| ├ DocumentsView | Downloadable society documents repository. | 4.2 |
| └ PollsView | Create / vote on polls with live results. | 4.3 |
| **Operations Module** | | |
| ├ StaffView | Manage staff attendance, roles, shifts. | 5.1 |
| ├ UtilityView | Record water / electricity meter readings. | 5.2 |
| └ WorkProgressView | Track maintenance work progress. | 5.3 |
| **AI Module** | | |
| ├ ChatbotView | Q&A assistant for society queries. | 6.1 |
| ├ ReceiptScannerView | Upload receipt → auto-extract amount/vendor. | 6.2 |
| ├ ForecastView | Project cash flow 3–6 months out. | 6.3 |
| └ ReportsView | Auto-generated financial + MoM reports. | 6.5, 6.6 |

**Shared Components:**
- `AppLayout.vue` — Responsive shell: sidebar (desktop) / bottom nav (mobile) + top bar
- `StatCard.vue` — Reusable metric card (icon, value, label, tone)
- `PageHeader.vue` — Page title + subtitle
- `AppModal.vue` — Dialog/modal wrapper

### 2.2 API Gateway Layer — Flask RESTful

| API Group | Endpoints | User Stories |
|-----------|-----------|--------------|
| **Auth API** | `POST /api/auth/login`, `POST /api/auth/logout` | — |
| **Finance API** | `GET /api/finance/dashboard`, `GET /api/finance/expenses`, `POST /api/finance/expenses`, `GET /api/finance/dues`, `POST /api/finance/pay` | 1.1, 1.2, 1.3 |
| **Security API** | `GET /api/security/visitors`, `POST /api/security/visitors/verify`, `POST /api/security/preapprove`, `GET/POST /api/security/couriers` | 2.1, 2.2, 2.3 |
| **Complaints API** | `GET/POST /api/complaints`, `PATCH /api/complaints/:id` | 3.1, 3.2, 3.3 |
| **Community API** | `GET/POST /api/announcements`, `GET /api/documents`, `GET/POST /api/polls`, `POST /api/polls/:id/vote` | 4.1, 4.2, 4.3 |
| **Operations API** | `GET/POST /api/staff`, `PATCH /api/staff/:id/attendance`, `GET/PUT /api/meters`, `GET/PUT /api/work` | 5.1, 5.2, 5.3 |
| **AI API** | `POST /api/ai/chat`, `POST /api/ai/scan-receipt`, `GET /api/ai/forecast`, `GET /api/ai/reports` | 6.1–6.8 |

### 2.3 Service Layer — Business Logic

| Service | Responsibility |
|---------|---------------|
| **AuthService** | Role-based authentication, JWT token management, session handling |
| **FinanceService** | Expense CRUD, maintenance collection tracking, defaulter identification, payment processing |
| **SecurityService** | Visitor OTP generation/verification, pre-approval management, courier logging |
| **ComplaintService** | Complaint lifecycle (open → in-progress → resolved), smart routing to vendors |
| **CommunityService** | Announcement publishing, document management, poll/voting engine |
| **OperationsService** | Staff management (attendance, shifts), meter reading recording, work progress tracking |
| **AIService** | Chatbot Q&A (NLP), receipt OCR (text extraction), cash flow forecasting, expense auto-categorization, report generation, MoM summarization, fraud detection |
| **NotificationService** | Push/in-app notifications for complaints, payments, visitor arrivals, announcements |

### 2.4 Data Layer

| Store | Technology | Purpose |
|-------|-----------|---------|
| **Primary Database** | PostgreSQL | All transactional data: users, expenses, complaints, visitors, polls, etc. |
| **Cache** | Redis | Session tokens, rate limiting, frequently accessed dashboard aggregates |
| **File Storage** | Local / S3-compatible | Receipt images, document PDFs, meeting recordings |
