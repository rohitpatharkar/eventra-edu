"""
certificates.py - Automated PDF Certificate Generation using ReportLab
for Eventra (DIMR College)
"""

import io
import secrets
from datetime import datetime
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from database import fetch_one, fetch_all, execute_query


def generate_certificate_pdf(
    student_name: str,
    event_title: str,
    event_date: str,
    cert_number: str,
    department: str = "",
    roll_no: str = "",
    college_name: str = "DNYANSAGAR INSTITUTE OF MANAGEMENT AND RESEARCH (DIMR)"
) -> bytes:
    """
    Generate an elegant, high-resolution landscape PDF Certificate using ReportLab canvas.
    Returns PDF content as bytes.
    """
    buf = io.BytesIO()
    # Landscape Letter: 792 x 612 points
    page_width, page_height = landscape(letter)
    c = canvas.Canvas(buf, pagesize=landscape(letter))

    # --- Background & Borders ---
    # Soft background fill
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(0, 0, page_width, page_height, fill=1, stroke=0)

    # Outer decorative border (Deep Navy)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(4)
    c.rect(24, 24, page_width - 48, page_height - 48)

    # Inner decorative border (Royal Blue)
    c.setStrokeColor(colors.HexColor("#2563eb"))
    c.setLineWidth(1.5)
    c.rect(32, 32, page_width - 64, page_height - 64)

    # Thin Gold Accent line
    c.setStrokeColor(colors.HexColor("#d97706"))
    c.setLineWidth(0.75)
    c.rect(36, 36, page_width - 72, page_height - 72)

    # Corner ornaments (subtle corner squares)
    corner_size = 14
    c.setFillColor(colors.HexColor("#2563eb"))
    # Top-Left, Top-Right, Bottom-Left, Bottom-Right
    c.rect(32, page_height - 32 - corner_size, corner_size, corner_size, fill=1, stroke=0)
    c.rect(page_width - 32 - corner_size, page_height - 32 - corner_size, corner_size, corner_size, fill=1, stroke=0)
    c.rect(32, 32, corner_size, corner_size, fill=1, stroke=0)
    c.rect(page_width - 32 - corner_size, 32, corner_size, corner_size, fill=1, stroke=0)

    # --- Header Information ---
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont("Helvetica-Bold", 17)
    c.drawCentredString(page_width / 2.0, page_height - 76, college_name)

    c.setFillColor(colors.HexColor("#2563eb"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(page_width / 2.0, page_height - 96, "EVENTRA • SMART CAMPUS EVENT MANAGEMENT SYSTEM")

    # Divider bar
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    c.setLineWidth(1)
    c.line(160, page_height - 110, page_width - 160, page_height - 110)

    # Certificate Title
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Times-Bold", 30)
    c.drawCentredString(page_width / 2.0, page_height - 150, "CERTIFICATE OF PARTICIPATION")

    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont("Helvetica-Oblique", 13)
    c.drawCentredString(page_width / 2.0, page_height - 176, "This is proudly and formally presented to")

    # Student Name
    c.setFillColor(colors.HexColor("#1d4ed8"))
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(page_width / 2.0, page_height - 218, student_name.upper())

    # Underline student name
    name_width = c.stringWidth(student_name.upper(), "Helvetica-Bold", 26)
    c.setStrokeColor(colors.HexColor("#d97706"))
    c.setLineWidth(2)
    c.line((page_width - name_width) / 2.0 - 15, page_height - 224, (page_width + name_width) / 2.0 + 15, page_height - 224)

    # Student details
    details_str = []
    if roll_no:
        details_str.append(f"Roll No: {roll_no}")
    if department:
        details_str.append(f"Department: {department}")
    if details_str:
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica", 11)
        c.drawCentredString(page_width / 2.0, page_height - 246, " • ".join(details_str))

    # Description text
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 13)
    c.drawCentredString(
        page_width / 2.0,
        page_height - 285,
        "for remarkable enthusiasm and active participation in the institutional event"
    )

    # Event Title
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(page_width / 2.0, page_height - 315, f"\"{event_title}\"")

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica", 12)
    c.drawCentredString(page_width / 2.0, page_height - 345, f"Organized and hosted on {event_date} at the College Campus.")

    # --- Footer and Signatures ---
    # Signature 1: Event Coordinator
    sig_y = 110
    c.setStrokeColor(colors.HexColor("#94a3b8"))
    c.setLineWidth(1)
    c.line(100, sig_y + 35, 270, sig_y + 35)

    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(185, sig_y + 20, "Prof. Sneha Sharma")
    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont("Helvetica", 9)
    c.drawCentredString(185, sig_y + 6, "Faculty Event Coordinator")

    # Seal Badge in center
    c.setStrokeColor(colors.HexColor("#d97706"))
    c.setFillColor(colors.HexColor("#fef3c7"))
    c.setLineWidth(1.5)
    c.circle(page_width / 2.0, sig_y + 22, 28, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#b45309"))
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(page_width / 2.0, sig_y + 28, "OFFICIAL")
    c.drawCentredString(page_width / 2.0, sig_y + 17, "SEAL")

    # Signature 2: Principal / Director
    c.setStrokeColor(colors.HexColor("#94a3b8"))
    c.setLineWidth(1)
    c.line(page_width - 270, sig_y + 35, page_width - 100, sig_y + 35)

    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(page_width - 185, sig_y + 20, "Dr. Rajesh Kulkarni")
    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont("Helvetica", 9)
    c.drawCentredString(page_width - 185, sig_y + 6, "Campus Director / Principal")

    # Verification and Security Footer
    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont("Helvetica", 8)
    c.drawString(48, 48, f"Certificate ID: {cert_number}")
    c.drawRightString(page_width - 48, 48, f"Verified via Eventra System • Date of Issue: {datetime.now().strftime('%d %b %Y')}")

    c.save()
    buf.seek(0)
    return buf.getvalue()


def issue_certificate(student_id: int, event_id: int) -> tuple[bool, str, dict | None]:
    """
    Issue an official certificate for a student who attended the event.
    Returns (success: bool, message: str, certificate_record: dict | None)
    """
    # Verify student attended the event
    reg = fetch_one("""
        SELECT r.*, u.name as student_name, u.roll_no, u.department,
               e.title as event_title, e.date as event_date, e.status as event_status
        FROM registrations r
        JOIN users u ON r.student_id = u.id
        JOIN events e ON r.event_id = e.id
        WHERE r.student_id = ? AND r.event_id = ?;
    """, (student_id, event_id))

    if not reg:
        return False, "Student is not registered for this event.", None

    if reg["status"] != "attended":
        return False, "Certificate can only be issued to students who marked attendance.", None

    # Check if certificate already exists
    existing = fetch_one("""
        SELECT * FROM certificates WHERE student_id = ? AND event_id = ?;
    """, (student_id, event_id))

    if existing:
        return True, "Certificate already issued.", existing

    # Generate unique certificate number
    cert_number = f"DIMR-{event_id}-{secrets.token_hex(4).upper()}"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cert_id = execute_query("""
            INSERT INTO certificates (student_id, event_id, cert_number, issue_date)
            VALUES (?, ?, ?, ?);
        """, (student_id, event_id, cert_number, now_str))

        new_cert = {
            "id": cert_id,
            "student_id": student_id,
            "event_id": event_id,
            "cert_number": cert_number,
            "issue_date": now_str,
            "student_name": reg["student_name"],
            "event_title": reg["event_title"],
            "event_date": reg["event_date"],
            "department": reg["department"],
            "roll_no": reg["roll_no"]
        }
        return True, f"Certificate generated successfully! Cert No: {cert_number}", new_cert

    except Exception as e:
        return False, f"Failed to issue certificate: {str(e)}", None


def batch_generate_certificates(event_id: int) -> tuple[int, list]:
    """
    Generate certificates for all attended students who do not yet have one.
    Returns (count_issued: int, certificates_list: list)
    """
    attended_regs = fetch_all("""
        SELECT r.student_id, r.event_id, u.name as student_name, u.roll_no, u.department,
               e.title as event_title, e.date as event_date
        FROM registrations r
        JOIN users u ON r.student_id = u.id
        JOIN events e ON r.event_id = e.id
        WHERE r.event_id = ? AND r.status = 'attended';
    """, (event_id,))

    issued_count = 0
    all_certs = []

    for reg in attended_regs:
        ok, msg, cert = issue_certificate(reg["student_id"], event_id)
        if ok and cert:
            all_certs.append(cert)
            if "already" not in msg.lower():
                issued_count += 1

    return issued_count, all_certs


def get_student_certificates(student_id: int) -> list:
    """Retrieve all issued certificates for a given student."""
    sql = """
        SELECT c.id as cert_id, c.cert_number, c.issue_date,
               e.id as event_id, e.title as event_title, e.date as event_date,
               e.venue as event_venue, e.category as event_category,
               u.name as student_name, u.roll_no, u.department
        FROM certificates c
        JOIN events e ON c.event_id = e.id
        JOIN users u ON c.student_id = u.id
        WHERE c.student_id = ?
        ORDER BY c.issue_date DESC;
    """
    return fetch_all(sql, (student_id,))
