"""
attendance.py - QR verification and real-time attendance marking
for Eventra (DIMR College)
"""

from datetime import datetime
from database import fetch_one, fetch_all, execute_query
from registration import get_registration_by_token


def verify_qr_token(qr_token: str, volunteer_id: int) -> tuple[bool, str, dict | None]:
    """
    Verify QR token, mark student attendance, prevent duplicates, and log scan.
    Returns (success: bool, message: str, registration_details: dict | None)
    """
    clean_token = qr_token.strip()
    if not clean_token:
        return False, "Please enter or scan a valid QR token.", None

    # 1. Lookup registration record
    reg = get_registration_by_token(clean_token)
    if not reg:
        return False, "❌ Invalid QR Token! No registration record found in database.", None

    reg_id = reg["reg_id"]

    # 2. Check if already marked present
    existing_scan = fetch_one("SELECT * FROM attendance WHERE registration_id = ?", (reg_id,))
    if existing_scan or reg.get("reg_status") == "attended":
        scan_time_str = existing_scan["scan_time"] if existing_scan else reg.get("scan_time", "Earlier")
        msg = f"⚠️ DUPLICATE SCAN! Student already checked in at {scan_time_str}."
        return False, msg, reg

    # 3. Mark attendance
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        # Record into attendance log
        execute_query("""
            INSERT INTO attendance (registration_id, volunteer_id, scan_time, status)
            VALUES (?, ?, ?, 'present');
        """, (reg_id, volunteer_id, now_str))

        # Update registration status to attended
        execute_query("""
            UPDATE registrations
            SET status = 'attended'
            WHERE id = ?;
        """, (reg_id,))

        # Update returned dictionary with scan time
        reg["scan_time"] = now_str
        reg["reg_status"] = "attended"

        success_msg = f"✅ Attendance Marked Successfully for {reg['student_name']} ({reg['roll_no']})!"
        return True, success_msg, reg

    except Exception as e:
        return False, f"Database error during attendance mark: {str(e)}", reg


def get_event_attendance(event_id: int) -> list:
    """Retrieve full attendance list for a specific event."""
    sql = """
        SELECT a.id as attendance_id, a.scan_time, a.status as attendance_status,
               u.id as student_id, u.name as student_name, u.email as student_email,
               u.roll_no, u.department, u.year, u.contact,
               r.id as registration_id, r.team_name, r.reg_date,
               v.name as volunteer_name
        FROM attendance a
        JOIN registrations r ON a.registration_id = r.id
        JOIN users u ON r.student_id = u.id
        LEFT JOIN users v ON a.volunteer_id = v.id
        WHERE r.event_id = ?
        ORDER BY a.scan_time DESC;
    """
    return fetch_all(sql, (event_id,))


def get_recent_scans(limit: int = 10) -> list:
    """Retrieve the most recent attendance scans across all events."""
    sql = """
        SELECT a.scan_time, a.status,
               u.name as student_name, u.roll_no, u.department,
               e.title as event_title,
               v.name as volunteer_name
        FROM attendance a
        JOIN registrations r ON a.registration_id = r.id
        JOIN users u ON r.student_id = u.id
        JOIN events e ON r.event_id = e.id
        LEFT JOIN users v ON a.volunteer_id = v.id
        ORDER BY a.scan_time DESC
        LIMIT ?;
    """
    return fetch_all(sql, (limit,))


def get_event_attendance_stats(event_id: int) -> dict:
    """Calculate attendee count and percentage for a specific event."""
    total_reg = fetch_one("SELECT COUNT(*) as count FROM registrations WHERE event_id = ?", (event_id,))["count"]
    total_att = fetch_one("""
        SELECT COUNT(*) as count FROM registrations r
        JOIN attendance a ON a.registration_id = r.id
        WHERE r.event_id = ?;
    """, (event_id,))["count"]

    pct = round((total_att / total_reg * 100), 1) if total_reg > 0 else 0.0
    return {
        "total_registered": total_reg,
        "total_attended": total_att,
        "absent": max(0, total_reg - total_att),
        "attendance_pct": pct
    }
