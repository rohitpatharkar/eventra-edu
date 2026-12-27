"""
faculty_portal.py - Faculty data access, multi-filter search, and reporting exports
for Eventra (DIMR College)
"""

import io
import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from database import fetch_all


def search_registrations(
    student_name: str = None,
    roll_no: str = None,
    department: str = None,
    year: str = None,
    event_id: int = None,
    status: str = None,
    start_date: str = None,
    end_date: str = None
) -> pd.DataFrame:
    """
    Search student registrations with multiple dynamic filters using parameterized SQL.
    Returns a pandas DataFrame.
    """
    query = """
        SELECT
            r.id AS "Reg ID",
            u.roll_no AS "Roll No",
            u.name AS "Student Name",
            u.department AS "Department",
            u.year AS "Year",
            u.email AS "Email",
            u.contact AS "Contact",
            e.title AS "Event Title",
            e.category AS "Category",
            e.date AS "Event Date",
            r.status AS "Attendance Status",
            a.scan_time AS "Check-in Time",
            r.team_name AS "Team Name",
            c.cert_number AS "Certificate No"
        FROM registrations r
        JOIN users u ON r.student_id = u.id
        JOIN events e ON r.event_id = e.id
        LEFT JOIN attendance a ON a.registration_id = r.id
        LEFT JOIN certificates c ON c.student_id = r.student_id AND c.event_id = r.event_id
        WHERE 1=1
    """
    params = []

    if student_name and student_name.strip():
        query += " AND LOWER(u.name) LIKE ?"
        params.append(f"%{student_name.strip().lower()}%")

    if roll_no and roll_no.strip():
        query += " AND LOWER(u.roll_no) LIKE ?"
        params.append(f"%{roll_no.strip().lower()}%")

    if department and department != "All":
        query += " AND u.department = ?"
        params.append(department)

    if year and year != "All":
        query += " AND u.year = ?"
        params.append(year)

    if event_id and event_id != 0:
        query += " AND e.id = ?"
        params.append(event_id)

    if status and status != "All":
        query += " AND r.status = ?"
        params.append(status.lower())

    if start_date:
        query += " AND e.date >= ?"
        params.append(str(start_date))

    if end_date:
        query += " AND e.date <= ?"
        params.append(str(end_date))

    query += " ORDER BY e.date DESC, u.roll_no ASC;"

    records = fetch_all(query, tuple(params))
    if not records:
        # Return empty DataFrame with specified columns
        return pd.DataFrame(columns=[
            "Reg ID", "Roll No", "Student Name", "Department", "Year",
            "Email", "Contact", "Event Title", "Category", "Event Date",
            "Attendance Status", "Check-in Time", "Team Name", "Certificate No"
        ])

    df = pd.DataFrame(records)
    # Format dates and nulls nicely
    df["Check-in Time"] = df["Check-in Time"].fillna("Not Checked In")
    df["Team Name"] = df["Team Name"].fillna("-")
    df["Certificate No"] = df["Certificate No"].fillna("Not Issued")
    df["Attendance Status"] = df["Attendance Status"].apply(lambda s: "Present" if s == "attended" else "Registered")
    return df


def export_to_excel(df: pd.DataFrame) -> bytes:
    """Export the DataFrame to Excel format (.xlsx) in memory."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Event Registrations")
    return output.getvalue()


def export_to_csv(df: pd.DataFrame) -> bytes:
    """Export the DataFrame to CSV format in memory."""
    return df.to_csv(index=False).encode("utf-8")


def export_to_pdf(df: pd.DataFrame, report_title: str = "DIMR College - Student Event Participation Report") -> bytes:
    """
    Generate an executive PDF report table using ReportLab.
    Returns PDF bytes.
    """
    buf = io.BytesIO()
    # Landscape Letter for wide table layout
    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(letter),
        leftMargin=24,
        rightMargin=24,
        topMargin=28,
        bottomMargin=28
    )

    elements = []
    styles = getSampleStyleSheet()

    # Title styling
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#64748b"),
        spaceAfter=14
    )

    elements.append(Paragraph(report_title, title_style))
    now_str = datetime.now().strftime("%d %B %Y, %I:%M %p")
    total_records = len(df)
    elements.append(Paragraph(f"Generated on: {now_str} • Total Records: {total_records} • Eventra Management System", subtitle_style))

    if df.empty:
        elements.append(Paragraph("No records found matching the specified filter criteria.", styles["Normal"]))
        doc.build(elements)
        buf.seek(0)
        return buf.getvalue()

    # Select compact columns for PDF display
    pdf_columns = ["Roll No", "Student Name", "Department", "Event Title", "Category", "Event Date", "Attendance Status"]
    display_df = df[pdf_columns].copy()

    # Truncate long event titles for clean PDF table layout
    display_df["Event Title"] = display_df["Event Title"].apply(lambda t: (t[:28] + "...") if len(str(t)) > 28 else t)

    # Convert to table data
    data = [pdf_columns] + display_df.values.tolist()

    table = Table(data, colWidths=[70, 130, 80, 190, 75, 75, 85])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#ffffff"), colors.HexColor("#f8fafc")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    elements.append(table)
    doc.build(elements)
    buf.seek(0)
    return buf.getvalue()


def get_department_stats_summary() -> pd.DataFrame:
    """Retrieve summary of registrations and attendance per department."""
    sql = """
        SELECT
            u.department AS "Department",
            COUNT(r.id) AS "Total Registrations",
            SUM(CASE WHEN r.status = 'attended' THEN 1 ELSE 0 END) AS "Attended",
            SUM(CASE WHEN r.status != 'attended' THEN 1 ELSE 0 END) AS "Absent",
            ROUND(CAST(SUM(CASE WHEN r.status = 'attended' THEN 1 ELSE 0 END) AS FLOAT) /
                  MAX(COUNT(r.id), 1) * 100, 1) AS "Attendance %"
        FROM users u
        LEFT JOIN registrations r ON r.student_id = u.id
        WHERE u.role = 'student'
        GROUP BY u.department;
    """
    records = fetch_all(sql)
    return pd.DataFrame(records) if records else pd.DataFrame()
