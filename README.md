# 🎓 Eventra - Smart College Event Management System
### Dnyansagar Institute of Management & Research (DIMR College)
**A 2-Person Team Capstone Project (MCA)**

---

## 📌 Project Overview
**Eventra** is an enterprise-grade Smart College Event Management System developed with Python, Streamlit, and SQLite. It provides an end-to-end event management workflow covering public event discovery, secure student registrations, encrypted QR pass generation, volunteer check-in scanner terminals, automated PDF certificate issuance, multi-filter faculty portals with Excel/CSV/PDF exports, and real-time executive Plotly analytics.

---

## 👥 2-Person Team Division & Modular Architecture

```
MCA Project Eventra/
├── app.py                  # Main entry point & role-based dynamic navigation
├── database.py             # SQLite schema, connections, and sample seed data
├── requirements.txt        # Project dependencies
├── test_eventra.py         # Automated test suite
│
├── [PERSON 1 MODULES]
│   ├── auth.py             # Authentication, password hashing, session state, role access control
│   ├── events.py           # Event CRUD operations, status management, capacity tracking
│   ├── registration.py     # Student registration, capacity checks, and QR pass generation
│   └── app.py (Part 1)     # Upcoming Events countdowns, Past Events archive, My Registrations
│
└── [PERSON 2 MODULES]
    ├── attendance.py       # QR token verification, real-time check-in, duplicate prevention
    ├── certificates.py     # Automated ReportLab PDF certificate generation & batch processing
    ├── faculty_portal.py   # Multi-filter search engine and Excel/CSV/PDF export utilities
    ├── analytics.py        # Institutional KPI calculations & interactive Plotly charts
    └── app.py (Part 2)     # Scanner terminal, Faculty reporting portal, Admin dashboard
```

### Module Breakdown
| Module | Responsible | Core Capabilities |
| :--- | :--- | :--- |
| **`auth.py`** | Person 1 | Salted SHA-256 password hashing, user registration, role session management (`admin`, `organizer`, `faculty`, `volunteer`, `student`), 1-click test switchers. |
| **`events.py`** | Person 1 | CRUD operations (`create_event`, `update_event`, `delete_event`, `get_upcoming_events`, `get_past_events`), real-time seat tracking. |
| **`registration.py`** | Person 1 | Student registration, event capacity constraints, unique 32-character hex QR token generation (`secrets.token_hex(16)`), QR image rendering. |
| **`attendance.py`** | Person 2 | QR token lookup, instant student identity display, one-time attendance marking, duplicate scan rejection, recent scan audit trail. |
| **`certificates.py`** | Person 2 | Professional landscape PDF certificates using ReportLab, official college branding, signature blocks, unique verification certificate IDs, batch generation. |
| **`faculty_portal.py`** | Person 2 | Multi-parameter search (student name, roll no, department, year, event, attendance status), direct export to Excel (`.xlsx`), CSV, and summary PDF tables. |
| **`analytics.py`** | Person 2 | Overall & per-event turnout rate computation, department participation donut charts, category bar charts, capacity vs turnout grouped comparisons. |
| **`database.py`** | Joint | SQLite database engine with foreign keys (`PRAGMA foreign_keys = ON`), parameterized queries, auto-initialization, and seed data. |
| **`app.py`** | Joint | Central Streamlit application with custom responsive CSS, category badges, countdown timers, role-guarded views, and mobile responsiveness. |

---

## 🗄️ Database Schema (`eventra.db`)

1. **`users`**: `id`, `name`, `email`, `password_hash`, `role`, `department`, `year`, `roll_no`, `contact`
2. **`events`**: `id`, `title`, `description`, `date`, `time`, `venue`, `club`, `category`, `capacity`, `status`, `created_by`, `created_at`
3. **`registrations`**: `id`, `student_id`, `event_id`, `reg_date`, `qr_token`, `status`, `team_name` *(UNIQUE: student_id, event_id)*
4. **`attendance`**: `id`, `registration_id`, `volunteer_id`, `scan_time`, `status` *(UNIQUE: registration_id)*
5. **`certificates`**: `id`, `student_id`, `event_id`, `cert_number`, `issue_date` *(UNIQUE: student_id, event_id)*
6. **`event_photos`**: `id`, `event_id`, `photo_path`, `uploaded_at`

---

## 🚀 Installation & Setup Instructions

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.10, 3.11, 3.12, 3.14)
- Git (optional)

### 2. Install Dependencies
Open your command terminal (PowerShell or Bash) in the project directory:
```bash
pip install -r requirements.txt
```
*(Or with Python launcher: `py -m pip install -r requirements.txt`)*

### 3. Launch the Application
Run the Streamlit application:
```bash
streamlit run app.py
```
*(Or with Python launcher: `py -m streamlit run app.py`)*

The system will automatically initialize `eventra.db` and open `http://localhost:8501` in your default browser.

### 4. Run Automated Test Suite (Optional)
To verify all module integrations and test cases:
```bash
py test_eventra.py
```

---

## 🔑 Demo Login Credentials for Testing

Eventra comes pre-seeded with sample accounts across all roles:

| Role | Name | Email Address | Password | Permissions & Available Pages |
| :--- | :--- | :--- | :--- | :--- |
| **Administrator** | Admin Officer | `admin@dimr.edu` | `admin123` | Full access: Analytics Dashboard, Event Management, Faculty Portal, User Directory, Scanner |
| **Organizer** | Prof. Sneha Sharma | `organizer@dimr.edu` | `organizer123` | Event CRUD, Seat Monitor, Batch Certificate Generation, QR Scanner, Faculty Search |
| **Faculty** | Dr. Rajesh Kulkarni | `faculty@dimr.edu` | `faculty123` | Faculty Data Portal (Multi-filter search & Excel/CSV/PDF exports), Analytics Dashboard |
| **Volunteer** | Rahul Deshmukh | `volunteer@dimr.edu` | `volunteer123` | QR Attendance Scanner Terminal (Instant verification, duplicate alert), Registrations |
| **Student 1** | Aarav Patel | `aarav@dimr.edu` | `student123` | Event Registration, My Registrations (View/Download QR Pass & Issued Certificate) |
| **Student 2** | Pooja Verma | `pooja@dimr.edu` | `student123` | Event Registration, QR Pass generation, Ticket Management |

> 💡 **Quick Switcher**: The sidebar includes a **"⚡ Quick Role Switcher"** allowing evaluators and reviewers to jump between roles with a single click without manual login/logout!

---

## 🔒 Security & Best Practices Implemented
- **Salted Password Hashing**: Passwords stored as SHA-256 hashes with an application-specific cryptographic salt.
- **SQL Injection Prevention**: 100% parameterized queries (`?` placeholders) across all database interactions.
- **Duplicate Registration Prevention**: SQLite unique composite constraints ensure a student cannot register twice for the same event.
- **Duplicate Attendance Prevention**: Unique constraints and pre-scan database checks ensure QR passes cannot be scanned more than once.
- **Cryptographic QR Tokens**: Generated with `secrets.token_hex(16)` (128 bits of entropy) to prevent token spoofing or prediction.
- **Role-Based Access Control (RBAC)**: Protected pages verify user session roles before executing sensitive actions.
