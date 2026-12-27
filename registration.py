"""
registration.py - Student registration, capacity validation, and QR code token generation
for Eventra (DIMR College)
"""

import io
import secrets
import qrcode
from PIL import Image
from database import fetch_one, fetch_all, execute_query


def generate_qr_code(qr_token: str) -> bytes:
    """
    Generate a high-contrast QR code image containing the verification token.
    Returns PNG image data as bytes.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=3,
    )
    qr.add_data(qr_token)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def register_student(
    student_id: int,
    event_id: int,
    team_name: str = None,
    # Optional profile updates if student edits on form
    department: str = None,
    year: str = None,
    roll_no: str = None,
    contact: str = None
) -> tuple[bool, str, bytes | None, str | None, int | None]:
    """
    Register a student for an event with capacity and duplicate check.
    Generates a cryptographically secure 32-character hex QR token.
    Returns (success: bool, message: str, qr_bytes, qr_token, registration_id)
    """
    # 1. Verify user exists
    user = fetch_one("SELECT * FROM users WHERE id = ?", (student_id,))
    if not user:
        return False, "User profile not found. Please log in.", None, None, None

    # Update student profile details if provided
    update_fields = []
    update_params = []
    if department and department != user.get("department"):
        update_fields.append("department = ?")
        update_params.append(department)
    if year and year != user.get("year"):
        update_fields.append("year = ?")
        update_params.append(year)
    if roll_no and roll_no != user.get("roll_no"):
        update_fields.append("roll_no = ?")
        update_params.append(roll_no)
    if contact and contact != user.get("contact"):
        update_fields.append("contact = ?")
        update_params.append(contact)

    if update_fields:
        update_params.append(student_id)
        execute_query(f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?", tuple(update_params))

    # 2. Verify event exists and is open
    event = fetch_one("SELECT * FROM events WHERE id = ?", (event_id,))
    if not event:
        return False, "Selected event does not exist.", None, None, None

    if event["status"] == "completed":
        return False, "This event has already concluded. Registrations are closed.", None, None, None

    # 3. Check for existing registration
    existing_reg = fetch_one(
        "SELECT * FROM registrations WHERE student_id = ? AND event_id = ?",
        (student_id, event_id)
    )
    if existing_reg:
        qr_bytes = generate_qr_code(existing_reg["qr_token"])
        return True, "You are already registered for this event! Here is your QR Pass.", qr_bytes, existing_reg["qr_token"], existing_reg["id"]

    # 4. Check capacity
    count_row = fetch_one(
        "SELECT COUNT(*) as count FROM registrations WHERE event_id = ?",
        (event_id,)
    )
    current_count = count_row["count"] if count_row else 0
    if current_count >= event["capacity"]:
        return False, f"Sorry! Event capacity ({event['capacity']} seats) is full.", None, None, None

    # 5. Generate secure 16-byte (32 hex characters) QR token
    qr_token = secrets.token_hex(16)

    # 6. Insert registration record
    try:
        reg_id = execute_query("""
            INSERT INTO registrations (student_id, event_id, qr_token, status, team_name)
            VALUES (?, ?, ?, 'registered', ?);
        """, (student_id, event_id, qr_token, team_name.strip() if team_name else None))

        qr_bytes = generate_qr_code(qr_token)
        return True, "Registration successful! Your digital QR ticket has been generated.", qr_bytes, qr_token, reg_id

    except Exception as e:
        return False, f"Failed to complete registration: {str(e)}", None, None, None


def get_student_registrations(student_id: int) -> list:
    """Retrieve all registrations for a student with event details and certificate info."""
    sql = """
        SELECT r.id as reg_id, r.reg_date, r.qr_token, r.status as reg_status, r.team_name,
               e.id as event_id, e.title as event_title, e.date as event_date, e.time as event_time,
               e.venue as event_venue, e.club as event_club, e.category as event_category,
               e.status as event_status,
               a.scan_time,
               c.cert_number, c.issue_date as cert_issue_date
        FROM registrations r
        JOIN events e ON r.event_id = e.id
        LEFT JOIN attendance a ON a.registration_id = r.id
        LEFT JOIN certificates c ON c.student_id = r.student_id AND c.event_id = r.event_id
        WHERE r.student_id = ?
        ORDER BY e.date DESC;
    """
    return fetch_all(sql, (student_id,))


def get_registration_by_token(qr_token: str) -> dict:
    """Lookup registration details by QR token."""
    sql = """
        SELECT r.id as reg_id, r.student_id, r.event_id, r.reg_date, r.qr_token, r.status as reg_status, r.team_name,
               u.name as student_name, u.email as student_email, u.roll_no, u.department, u.year, u.contact,
               e.title as event_title, e.date as event_date, e.time as event_time, e.venue as event_venue,
               e.category as event_category, e.status as event_status,
               a.scan_time, a.id as attendance_id
        FROM registrations r
        JOIN users u ON r.student_id = u.id
        JOIN events e ON r.event_id = e.id
        LEFT JOIN attendance a ON a.registration_id = r.id
        WHERE r.qr_token = ?;
    """
    return fetch_one(sql, (qr_token.strip(),))


def cancel_registration(registration_id: int, student_id: int) -> tuple[bool, str]:
    """Allow student to cancel registration if event has not yet taken place."""
    reg = fetch_one("""
        SELECT r.*, e.status as event_status
        FROM registrations r
        JOIN events e ON r.event_id = e.id
        WHERE r.id = ? AND r.student_id = ?;
    """, (registration_id, student_id))

    if not reg:
        return False, "Registration not found or unauthorized."

    if reg["event_status"] == "completed" or reg["status"] == "attended":
        return False, "Cannot cancel attendance for an ongoing or completed event."

    try:
        execute_query("DELETE FROM registrations WHERE id = ?", (registration_id,))
        return True, "Registration cancelled successfully."
    except Exception as e:
        return False, f"Failed to cancel registration: {str(e)}"
