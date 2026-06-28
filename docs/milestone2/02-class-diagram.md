# Class Diagram — Habitia

## Overview

The Habitia system consists of **16 core classes** organized across 6 epics. The design follows a clean inheritance hierarchy with `User` as the abstract base class, specialized into 5 concrete role classes.

## Class Hierarchy

### Abstract Base Class

**User** — Abstract base for all system users.
- Fields: `id`, `name`, `email`, `phone`, `role`
- Methods: `login()`, `logout()`

---

### Concrete User Roles (inherits User)

| Class | Role | Key Methods |
|-------|------|-------------|
| **Resident** | Primary beneficiary | `payMaintenance()`, `raiseComplaint()`, `preApproveVisitor()`, `voteInPoll()` |
| **SocietySecretary** | Admin & governance | `postAnnouncement()`, `manageStaff()`, `updateComplaint()`, `viewReports()` |
| **Treasurer** | Financial operations | `recordExpense()`, `generateReport()`, `scanReceipt()` |
| **SecurityGuard** | Access control | `verifyVisitorOTP()`, `logCourier()`, `viewPreApprovals()` |
| **CommitteeMember** | Oversight & governance | `reviewFinances()`, `voteOnMatters()`, `viewReports()` |

---

### Domain Classes by Epic

#### Epic 1: Financial Management
| Class | Description | Key Fields |
|-------|-------------|-----------|
| **Expense** | Society financial transactions | date, title, category, vendor, amount, aiCategorized, flagged |
| **MaintenanceDue** | Monthly maintenance bills | month, amount, status, dueDate, paymentMethod |
| **CollectionStats** | Aggregate collection metrics | collected, expected, defaulters |

#### Epic 2: Security & Visitor Management
| Class | Description | Key Fields |
|-------|-------------|-----------|
| **Visitor** | Person visiting the society | name, flat, purpose, otp, status, preApproved |
| **PreApproval** | Resident pre-approves visitors | name, purpose, validUntil, recurring, code |
| **Courier** | Delivery package tracking | company, flat, status, time |

#### Epic 3: Complaint Management
| Class | Description | Key Fields |
|-------|-------------|-----------|
| **Complaint** | Issue raised by residents | title, category, flat, status, priority, assignee, aiRouted |

#### Epic 4: Community Communication
| Class | Description | Key Fields |
|-------|-------------|-----------|
| **Announcement** | Society-wide notices | title, body, date, pinned, author |
| **Document** | Uploaded society files | name, type, size, category |
| **Poll** | Community voting | question, closes, status |
| **PollOption** | Individual poll choices | text, votes |

#### Epic 5: Society Operations
| Class | Description | Key Fields |
|-------|-------------|-----------|
| **Staff** | Society employees | name, role, shift, present |
| **MeterReading** | Utility readings | block, unit, previous, current, month |
| **WorkItem** | Maintenance projects | title, vendor, progress, due, status |

---

## Key Relationships

```
User (abstract)
  ├── Resident ──── raises ──── Complaint
  │                ── creates ── PreApproval
  │                ── pays ───── MaintenanceDue
  ├── SocietySecretary ─ publishes ── Announcement
  │                    ─ manages ──── Staff
  │                    ─ tracks ───── WorkItem
  ├── Treasurer ── records ── Expense
  │              ─ manages ── MaintenanceDue
  ├── SecurityGuard ─ verifies ── Visitor
  │                 ─ logs ────── Courier
  └── CommitteeMember ─ creates ── Poll

Poll ── contains ── PollOption (1 to many)
Complaint ── may generate ── Expense (0 or 1)
CollectionStats ── aggregates ── MaintenanceDue
```

## Mermaid Diagram

```mermaid
classDiagram
    class User {
        <<abstract>>
        -id: int
        -name: string
        -email: string
        -phone: string
        -role: string
        +login() void
        +logout() void
    }
    class Resident {
        -flatNumber: string
        +payMaintenance() void
        +raiseComplaint() void
        +preApproveVisitor() void
        +voteInPoll() void
    }
    class SocietySecretary {
        +postAnnouncement() void
        +manageStaff() void
        +updateComplaint() void
        +viewReports() void
    }
    class Treasurer {
        +recordExpense() void
        +generateReport() void
        +scanReceipt() void
    }
    class SecurityGuard {
        -shift: string
        +verifyVisitorOTP() void
        +logCourier() void
    }
    class CommitteeMember {
        +reviewFinances() void
        +voteOnMatters() void
    }
    class Expense {
        -date: date
        -title: string
        -category: string
        -vendor: string
        -amount: float
        -aiCategorized: bool
        -flagged: bool
    }
    class MaintenanceDue {
        -month: string
        -amount: float
        -status: string
        -dueDate: date
        -paidOn: date
        -method: string
    }
    class Visitor {
        -name: string
        -flat: string
        -purpose: string
        -otp: string
        -status: string
        -preApproved: bool
        +verifyOTP() bool
    }
    class PreApproval {
        -name: string
        -validUntil: date
        -recurring: bool
        -code: string
    }
    class Courier {
        -company: string
        -flat: string
        -status: string
    }
    class Complaint {
        -title: string
        -category: string
        -status: string
        -priority: string
        -assignee: string
        -aiRouted: bool
        +assignVendor() void
    }
    class Announcement {
        -title: string
        -body: string
        -date: date
        -pinned: bool
        -author: string
    }
    class Document {
        -name: string
        -type: string
        -size: string
        -category: string
    }
    class Poll {
        -question: string
        -closes: date
        -status: string
        +vote() void
    }
    class PollOption {
        -text: string
        -votes: int
    }
    class Staff {
        -name: string
        -role: string
        -shift: string
        -present: bool
        +toggleAttendance() void
    }
    class MeterReading {
        -block: string
        -unit: string
        -previous: float
        -current: float
        -month: string
    }
    class WorkItem {
        -title: string
        -vendor: string
        -progress: int
        -due: date
        -status: string
    }

    User <|-- Resident
    User <|-- SocietySecretary
    User <|-- Treasurer
    User <|-- SecurityGuard
    User <|-- CommitteeMember

    Resident "1" --> "0..*" Complaint : raises
    Resident "1" --> "0..*" PreApproval : creates
    Resident "1" --> "0..*" MaintenanceDue : pays

    SocietySecretary "1" --> "0..*" Announcement : publishes
    SocietySecretary "1" --> "0..*" Staff : manages
    SocietySecretary "1" --> "0..*" WorkItem : tracks

    Treasurer "1" --> "0..*" Expense : records

    SecurityGuard "1" --> "0..*" Visitor : verifies
    SecurityGuard "1" --> "0..*" Courier : logs

    Poll "1" --> "1..*" PollOption : contains
```

## Design Principles Applied

1. **Single Responsibility** — Each class has a focused set of fields and methods aligned to its epic.
2. **Inheritance** — `User` base class avoids role duplication; concrete roles extend with specialized behavior.
3. **Composition** — `Poll → PollOption` uses composition (options don't exist without a poll).
4. **Encapsulation** — Private fields with public methods for state changes.
5. **Loose Coupling** — Domain classes reference each other via IDs/foreign keys, not object references.
