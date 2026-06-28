# Database Design — Habitia

## Overview

Habitia uses a **relational database (PostgreSQL)** with 16 tables organized by epic. The schema is normalized to 3NF with appropriate foreign key relationships.

## Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ expenses : "records"
    users ||--o{ maintenance_dues : "pays"
    users ||--o{ visitors : "approves"
    users ||--o{ pre_approvals : "creates"
    users ||--o{ complaints : "raises"
    users ||--o{ announcements : "publishes"
    users ||--o{ documents : "uploads"
    users ||--o{ polls : "creates"
    users ||--o{ staff : "manages"
    users ||--o{ meter_readings : "records"
    users ||--o{ work_items : "assigns"
    users ||--o{ notifications : "receives"
    users ||--o{ chatbot_logs : "queries"

    flats ||--o{ users : "resides"
    flats ||--o{ visitors : "receives"
    flats ||--o{ couriers : "gets"
    flats ||--o{ complaints : "associated"

    polls ||--o{ poll_options : "has"
    poll_options ||--o{ poll_votes : "receives"
    users ||--o{ poll_votes : "casts"

    users {
        int id PK
        varchar name
        varchar email UK
        varchar phone
        varchar role
        int flat_id FK
        varchar password_hash
        timestamp created_at
    }
    flats {
        int id PK
        varchar block
        varchar flat_number
        varchar owner_name
        boolean occupied
    }
    expenses {
        int id PK
        date date
        varchar title
        varchar category
        varchar vendor
        decimal amount
        text receipt_url
        boolean ai_categorized
        boolean flagged
        int recorded_by FK
    }
    maintenance_dues {
        int id PK
        int resident_id FK
        varchar month
        decimal amount
        varchar status
        date due_date
        date paid_on
        varchar payment_method
        varchar transaction_ref
    }
    visitors {
        int id PK
        varchar name
        int flat_id FK
        varchar purpose
        varchar otp
        varchar status
        timestamp entry_time
        timestamp exit_time
        boolean pre_approved
        int approved_by FK
    }
    pre_approvals {
        int id PK
        int resident_id FK
        varchar name
        varchar purpose
        date valid_until
        boolean recurring
        varchar code
    }
    couriers {
        int id PK
        varchar company
        int flat_id FK
        varchar status
        timestamp logged_at
        timestamp collected_at
        int collected_by FK
    }
    complaints {
        int id PK
        varchar title
        varchar category
        int flat_id FK
        int resident_id FK
        varchar status
        varchar priority
        varchar assignee
        text remarks
        boolean ai_routed
        timestamp created_at
        timestamp updated_at
    }
    announcements {
        int id PK
        varchar title
        text body
        date date
        boolean pinned
        int author_id FK
    }
    documents {
        int id PK
        varchar name
        varchar type
        varchar size
        date date
        varchar category
        text file_url
        int uploaded_by FK
    }
    polls {
        int id PK
        text question
        date closes
        varchar status
        int created_by FK
    }
    poll_options {
        int id PK
        int poll_id FK
        varchar text
        int votes
    }
    poll_votes {
        int id PK
        int poll_id FK
        int option_id FK
        int user_id FK
        timestamp voted_at
    }
    staff {
        int id PK
        varchar name
        varchar role
        varchar shift
        boolean present
        varchar phone
        int managed_by FK
    }
    meter_readings {
        int id PK
        varchar block
        varchar unit
        decimal previous
        decimal current
        varchar month
        int recorded_by FK
    }
    work_items {
        int id PK
        varchar title
        varchar vendor
        int progress
        date due
        varchar status
        int assigned_by FK
    }
    chatbot_logs {
        int id PK
        int user_id FK
        text query
        text response
        varchar category
    }
    notifications {
        int id PK
        int user_id FK
        varchar type
        varchar title
        text body
        boolean read
    }
```

## Table Details by Epic

### Epic 1: Finance

**expenses** — Society expenditure records
| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | Auto-increment |
| date | DATE | Transaction date |
| title | VARCHAR(200) | Expense description |
| category | VARCHAR(50) | e.g., Maintenance, Salaries, Utilities |
| vendor | VARCHAR(100) | Vendor name |
| amount | DECIMAL(12,2) | Currency amount |
| receipt_url | TEXT | Link to scanned receipt |
| ai_categorized | BOOLEAN | Whether AI auto-tagged the category |
| flagged | BOOLEAN | Suspicious transaction flag |
| recorded_by | INT FK → users.id | Treasurer who recorded |

**maintenance_dues** — Monthly maintenance billing
| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| resident_id | INT FK → users.id | Resident being billed |
| month | VARCHAR(20) | e.g., "Jun 2026" |
| amount | DECIMAL(10,2) | |
| status | VARCHAR(20) | pending / paid |
| due_date | DATE | |
| paid_on | DATE | Null until paid |
| payment_method | VARCHAR(20) | UPI / Card / Cash |

### Epic 2: Security

**visitors** — Visitor entry records
| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| name | VARCHAR(100) | Visitor name |
| flat_id | INT FK → flats.id | Destination flat |
| purpose | VARCHAR(100) | Delivery, Guest, Service |
| otp | VARCHAR(10) | Verification code |
| status | VARCHAR(20) | awaiting / verified / inside / exited |
| pre_approved | BOOLEAN | Was this pre-approved? |

**pre_approvals** — Resident-authorized visitor passes
**couriers** — Delivery package records

### Epic 3: Complaints

**complaints** — Issue tracking
| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| title | VARCHAR(200) | |
| category | VARCHAR(50) | Plumbing, Electrical, Lift, etc. |
| flat_id | INT FK → flats.id | Location |
| resident_id | INT FK → users.id | Reporter |
| status | VARCHAR(30) | open / in-progress / resolved |
| priority | VARCHAR(20) | low / medium / high |
| assignee | VARCHAR(100) | Vendor name |
| ai_routed | BOOLEAN | Was routing AI-driven? |

### Epic 4: Community

**announcements, documents, polls, poll_options, poll_votes**

### Epic 5: Operations

**staff, meter_readings, work_items**

### Epic 6: AI

**chatbot_logs** — Chat history
**notifications** — Push/in-app alerts

## Indexing Strategy

| Table | Index | Reason |
|-------|-------|--------|
| expenses | (date DESC) | Chronological listing |
| expenses | (category) | Category filter |
| expenses | (flagged) | Fraud detection queries |
| maintenance_dues | (resident_id, status) | Per-resident due lookup |
| maintenance_dues | (due_date) | Overdue reminders |
| visitors | (flat_id, status) | Flat visitor history |
| visitors | (status) | Active visitor dashboard |
| complaints | (resident_id) | Per-resident complaints |
| complaints | (status, priority) | Priority queue |
| announcements | (pinned DESC, date DESC) | Pinned + chronological |
| polls | (status) | Open vs closed polls |
| work_items | (status) | In-progress tracking |

## Design Decisions

1. **Flats separate from Users** — A flat may have multiple residents; residents may change.
2. **Soft deletes not used** — All records are permanent for audit trail; status fields handle "deletion".
3. **JSON not used** — Normalized tables with foreign keys for referential integrity.
4. **Timestamp everywhere** — `created_at` and `updated_at` for audit trail.
5. **Chat history separate** — `chatbot_logs` keeps all AI interactions for improvement.
