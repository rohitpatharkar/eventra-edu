"""
database.py - Database operations and schema management for Eventra
Smart College Event Management System (DIMR College)
"""

import os
import sqlite3
import hashlib
import secrets
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eventra.db")


def get_connection():
    """Create and return a database connection with foreign keys enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def hash_password(password: str) -> str:
    """Hash password using SHA-256 with a consistent salt prefix."""
    salt = "dimr_eventra_secure_salt_"
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against the stored hash."""
    return hash_password(plain_password) == hashed_password


def execute_query(sql: str, params: tuple = ()) -> int:
    """Execute INSERT/UPDATE/DELETE query and return lastrowid or affected rows."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        last_id = cursor.lastrowid
        return last_id
    finally:
        conn.close()


def fetch_all(sql: str, params: tuple = ()) -> list:
    """Fetch all rows for a given SQL query as a list of dictionaries."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def fetch_one(sql: str, params: tuple = ()) -> dict:
    """Fetch single row for a query as dictionary or None."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def init_db():
    """Initialize all SQLite tables and seed initial sample data if empty."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('student', 'organizer', 'volunteer', 'faculty', 'admin')),
            department TEXT,
            year TEXT,
            roll_no TEXT,
            contact TEXT
        );
    """)

    # 2. events table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            venue TEXT NOT NULL,
            club TEXT,
            category TEXT NOT NULL CHECK(category IN ('technical', 'cultural', 'workshop', 'sports')),
            capacity INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'upcoming' CHECK(status IN ('upcoming', 'ongoing', 'completed')),
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
        );
    """)

    # 3. registrations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            reg_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            qr_token TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL DEFAULT 'registered' CHECK(status IN ('registered', 'attended')),
            team_name TEXT,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
            UNIQUE(student_id, event_id)
        );
    """)

    # 4. attendance table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration_id INTEGER NOT NULL UNIQUE,
            volunteer_id INTEGER NOT NULL,
            scan_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT NOT NULL DEFAULT 'present',
            FOREIGN KEY (registration_id) REFERENCES registrations(id) ON DELETE CASCADE,
            FOREIGN KEY (volunteer_id) REFERENCES users(id) ON DELETE SET NULL
        );
    """)

    # 5. certificates table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS certificates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            cert_number TEXT UNIQUE NOT NULL,
            issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
            UNIQUE(student_id, event_id)
        );
    """)

    # 6. event_photos table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS event_photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            photo_path TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()

    # Seed sample data if database is fresh
    seed_sample_data()


def seed_sample_data():
    """Populate database with sample testing accounts and initial events."""
    conn = get_connection()
    cursor = conn.cursor()

    # Check if admin already exists
    cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'admin'")
    if cursor.fetchone()["count"] > 0:
        conn.close()
        return

    # 1. Insert Initial Users
    sample_users = [
        (
            "Admin Officer",
            "admin@dimr.edu",
            hash_password("admin123"),
            "admin",
            "Administration",
            "Faculty/Staff",
            "ADM-001",
            "9890001122"
        ),
        (
            "Prof. Sneha Sharma",
            "organizer@dimr.edu",
            hash_password("organizer123"),
            "organizer",
            "MCA",
            "Faculty/Staff",
            "FAC-MCA-08",
            "9890002233"
        ),
        (
            "Dr. Rajesh Kulkarni",
            "faculty@dimr.edu",
            hash_password("faculty123"),
            "faculty",
            "Computer Applications",
            "Professor",
            "FAC-DIR-01",
            "9890003344"
        ),
        (
            "Rahul Deshmukh",
            "volunteer@dimr.edu",
            hash_password("volunteer123"),
            "volunteer",
            "MCA",
            "SY",
            "MCA-2024-015",
            "9890004455"
        ),
        (
            "Aarav Patel",
            "aarav@dimr.edu",
            hash_password("student123"),
            "student",
            "MCA",
            "SY",
            "MCA-2024-001",
            "9876543210"
        ),
        (
            "Pooja Verma",
            "pooja@dimr.edu",
            hash_password("student123"),
            "student",
            "MBA",
            "FY",
            "MBA-2024-042",
            "9812345678"
        ),
    ]

    cursor.executemany("""
        INSERT INTO users (name, email, password_hash, role, department, year, roll_no, contact)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, sample_users)

    # Retrieve IDs
    cursor.execute("SELECT id FROM users WHERE email = 'organizer@dimr.edu'")
    organizer_id = cursor.fetchone()["id"]

    cursor.execute("SELECT id FROM users WHERE email = 'volunteer@dimr.edu'")
    volunteer_id = cursor.fetchone()["id"]

    cursor.execute("SELECT id FROM users WHERE email = 'aarav@dimr.edu'")
    aarav_id = cursor.fetchone()["id"]

    cursor.execute("SELECT id FROM users WHERE email = 'pooja@dimr.edu'")
    pooja_id = cursor.fetchone()["id"]

    # 2. Insert Sample Events
    sample_events = [
        (
            "HackDIMR 2026 - National Tech Hackathon",
            "A high-octane 24-hour coding marathon bringing together innovators to build cutting-edge solutions in AI, Web3, and Green Computing. Prizes worth INR 1,50,000!",
            "2026-11-15",
            "09:00",
            "DIMR Main Auditorium & Advanced Computing Labs",
            "Tech Titans Club",
            "technical",
            120,
            "upcoming",
            organizer_id
        ),
        (
            "Tarang 2026 - Annual Cultural Festival",
            "The flagship cultural extravaganza of DIMR celebrating rhythm, harmony, drama, and street arts across departments.",
            "2026-10-20",
            "16:00",
            "DIMR Open Amphitheatre",
            "Cultural Club",
            "cultural",
            300,
            "completed",
            organizer_id
        ),
        (
            "Hands-on Cloud Computing & DevOps Workshop",
            "Practical immersion in Docker containers, Kubernetes orchestration, and continuous deployment pipelines hosted by AWS certified architects.",
            "2026-11-05",
            "10:30",
            "Seminar Hall 2 & Cloud Lab",
            "Cloud Innovators Guild",
            "workshop",
            60,
            "upcoming",
            organizer_id
        ),
        (
            "DIMR Inter-Department Cricket Tournament",
            "Annual sports championship fostering athletic excellence, teamwork, and sportsmanship across MCA, MBA, and Engineering batches.",
            "2026-10-15",
            "08:30",
            "DIMR Sports Ground",
            "Sports Committee",
            "sports",
            160,
            "completed",
            organizer_id
        )
    ]

    cursor.executemany("""
        INSERT INTO events (title, description, date, time, venue, club, category, capacity, status, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, sample_events)

    # Retrieve Event IDs
    cursor.execute("SELECT id FROM events WHERE title LIKE 'HackDIMR%'")
    hack_id = cursor.fetchone()["id"]

    cursor.execute("SELECT id FROM events WHERE title LIKE 'Tarang%'")
    tarang_id = cursor.fetchone()["id"]

    # 3. Seed Sample Registrations
    token_aarav_hack = secrets.token_hex(16)
    token_aarav_tarang = secrets.token_hex(16)
    token_pooja_tarang = secrets.token_hex(16)

    cursor.execute("""
        INSERT INTO registrations (student_id, event_id, qr_token, status, team_name)
        VALUES (?, ?, ?, 'registered', 'ByteWarriors');
    """, (aarav_id, hack_id, token_aarav_hack))

    cursor.execute("""
        INSERT INTO registrations (student_id, event_id, qr_token, status, team_name)
        VALUES (?, ?, ?, 'attended', 'RhythmMasters');
    """, (aarav_id, tarang_id, token_aarav_tarang))
    aarav_tarang_reg_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO registrations (student_id, event_id, qr_token, status, team_name)
        VALUES (?, ?, ?, 'attended', 'VocalVibes');
    """, (pooja_id, tarang_id, token_pooja_tarang))
    pooja_tarang_reg_id = cursor.lastrowid

    # 4. Seed Attendance Records for Attended Students
    cursor.execute("""
        INSERT INTO attendance (registration_id, volunteer_id, scan_time, status)
        VALUES (?, ?, '2026-10-20 16:15:22', 'present');
    """, (aarav_tarang_reg_id, volunteer_id))

    cursor.execute("""
        INSERT INTO attendance (registration_id, volunteer_id, scan_time, status)
        VALUES (?, ?, '2026-10-20 16:22:45', 'present');
    """, (pooja_tarang_reg_id, volunteer_id))

    # 5. Seed Sample Issued Certificate
    sample_cert_num = f"DIMR-CERT-{tarang_id}-AARAV001"
    cursor.execute("""
        INSERT INTO certificates (student_id, event_id, cert_number, issue_date)
        VALUES (?, ?, ?, '2026-10-21 11:00:00');
    """, (aarav_id, tarang_id, sample_cert_num))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully at:", DB_PATH)
