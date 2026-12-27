"""
test_eventra.py - Verification script for all Eventra modules
"""
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import database
import auth
import events
import registration
import attendance
import certificates
import faculty_portal
import analytics

# 1. Initialize DB
database.init_db()
print("1. DB Initialized.")

# 2. Test Auth
admin_user = auth.authenticate_user("admin@dimr.edu", "admin123")
assert admin_user is not None and admin_user["role"] == "admin", "Admin auth failed"

student = auth.authenticate_user("aarav@dimr.edu", "student123")
assert student is not None and student["role"] == "student", "Student auth failed"
print("2. Auth tests passed.")

# 3. Test Events
upcoming = events.get_upcoming_events()
assert len(upcoming) > 0, "No upcoming events found"
past = events.get_past_events()
assert len(past) > 0, "No past events found"
print(f"3. Events retrieved: {len(upcoming)} upcoming, {len(past)} past.")

# 4. Test Registration with a fresh student
reg_ok, reg_msg = auth.register_user(
    name="Test Runner",
    email="testrunner@dimr.edu",
    password="password123",
    role="student",
    department="MCA",
    year="FY",
    roll_no="MCA-TEST-999",
    contact="9999988888"
)
test_student = auth.authenticate_user("testrunner@dimr.edu", "password123")
student_id = test_student["id"]

# Use upcoming event
ev_id = upcoming[0]["id"]
ok, msg, qr_bytes, token, reg_id = registration.register_student(student_id, ev_id)
assert ok is True, f"Registration failed: {msg}"
assert qr_bytes is not None and len(qr_bytes) > 0, "QR generation failed"
print(f"4. Registration passed. Token: {token[:12]}...")

# 5. Test Attendance Verification
volunteer = auth.authenticate_user("volunteer@dimr.edu", "volunteer123")
ok_att, msg_att, info = attendance.verify_qr_token(token, volunteer["id"])
assert ok_att is True, f"Attendance verification failed: {msg_att}"
print(f"5. Attendance verification passed: {msg_att}")

# Test Duplicate Scan Prevention
ok_dup, msg_dup, _ = attendance.verify_qr_token(token, volunteer["id"])
assert ok_dup is False, "Duplicate attendance check failed"
print(f"6. Duplicate attendance prevented successfully: {msg_dup}")

# 6. Test Certificate Generation
cert_pdf = certificates.generate_certificate_pdf(
    student_name=student["name"],
    event_title=upcoming[0]["title"],
    event_date=upcoming[0]["date"],
    cert_number="DIMR-TEST-CERT-001",
    department=student["department"],
    roll_no=student["roll_no"]
)
assert len(cert_pdf) > 1000, "Certificate PDF generation failed"
print(f"7. Certificate PDF generated: {len(cert_pdf)} bytes.")

# 7. Test Faculty Portal Search & Exports
df = faculty_portal.search_registrations(department="MCA")
assert len(df) > 0, "Faculty search failed"
excel_data = faculty_portal.export_to_excel(df)
assert len(excel_data) > 500, "Excel export failed"
pdf_report = faculty_portal.export_to_pdf(df)
assert len(pdf_report) > 500, "PDF report export failed"
print(f"8. Faculty Portal search & export passed: {len(df)} records, Excel: {len(excel_data)} bytes, PDF: {len(pdf_report)} bytes.")

# 8. Test Analytics
kpi = analytics.get_kpi_summary()
dept_df = analytics.get_department_stats()
pie_chart = analytics.create_department_pie_chart(dept_df)
assert kpi["total_events"] > 0, "Analytics KPI failed"
print(f"9. Analytics charts generated successfully. Turnout rate: {kpi['turnout_pct']}%.")

print("\n==========================================")
print("SUCCESS: ALL EVENTRA TEST CASES PASSED!")
print("==========================================")
