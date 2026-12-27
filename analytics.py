"""
analytics.py - Interactive Plotly charts, attendance analytics, and KPI reporting
for Eventra (DIMR College)
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database import fetch_one, fetch_all


def calculate_attendance_percentage(event_id: int = None) -> float:
    """Calculate attendance percentage overall or for a specific event."""
    if event_id:
        reg_count = fetch_one("SELECT COUNT(*) as count FROM registrations WHERE event_id = ?", (event_id,))["count"]
        att_count = fetch_one("SELECT COUNT(*) as count FROM registrations WHERE event_id = ? AND status = 'attended'", (event_id,))["count"]
    else:
        reg_count = fetch_one("SELECT COUNT(*) as count FROM registrations")["count"]
        att_count = fetch_one("SELECT COUNT(*) as count FROM registrations WHERE status = 'attended'")["count"]

    if reg_count == 0:
        return 0.0
    return round((att_count / reg_count) * 100.0, 1)


def get_kpi_summary() -> dict:
    """Retrieve high-level metrics for administrator dashboard."""
    total_events = fetch_one("SELECT COUNT(*) as count FROM events")["count"]
    upcoming_events = fetch_one("SELECT COUNT(*) as count FROM events WHERE status = 'upcoming'")["count"]
    completed_events = fetch_one("SELECT COUNT(*) as count FROM events WHERE status = 'completed'")["count"]
    total_students = fetch_one("SELECT COUNT(*) as count FROM users WHERE role = 'student'")["count"]
    total_registrations = fetch_one("SELECT COUNT(*) as count FROM registrations")["count"]
    total_attended = fetch_one("SELECT COUNT(*) as count FROM attendance")["count"]
    total_certificates = fetch_one("SELECT COUNT(*) as count FROM certificates")["count"]
    turnout_pct = calculate_attendance_percentage()

    return {
        "total_events": total_events,
        "upcoming_events": upcoming_events,
        "completed_events": completed_events,
        "total_students": total_students,
        "total_registrations": total_registrations,
        "total_attended": total_attended,
        "total_certificates": total_certificates,
        "turnout_pct": turnout_pct
    }


def get_department_stats() -> pd.DataFrame:
    """Retrieve participant distribution by student department."""
    sql = """
        SELECT COALESCE(u.department, 'Not Specified') as department,
               COUNT(r.id) as registrations_count,
               SUM(CASE WHEN r.status = 'attended' THEN 1 ELSE 0 END) as attended_count
        FROM registrations r
        JOIN users u ON r.student_id = u.id
        GROUP BY u.department
        ORDER BY registrations_count DESC;
    """
    rows = fetch_all(sql)
    if not rows:
        return pd.DataFrame(columns=["department", "registrations_count", "attended_count"])
    return pd.DataFrame(rows)


def get_category_stats() -> pd.DataFrame:
    """Retrieve registrations and event counts by category."""
    sql = """
        SELECT e.category,
               COUNT(DISTINCT e.id) as total_events,
               COUNT(r.id) as registrations_count
        FROM events e
        LEFT JOIN registrations r ON e.id = r.event_id
        GROUP BY e.category;
    """
    rows = fetch_all(sql)
    if not rows:
        return pd.DataFrame(columns=["category", "total_events", "registrations_count"])
    return pd.DataFrame(rows)


def get_event_turnout_stats() -> pd.DataFrame:
    """Retrieve capacity, registered count, and attended count per event."""
    sql = """
        SELECT e.id, e.title, e.capacity, e.category, e.status,
               COUNT(r.id) as registered,
               SUM(CASE WHEN r.status = 'attended' THEN 1 ELSE 0 END) as attended
        FROM events e
        LEFT JOIN registrations r ON e.id = r.event_id
        GROUP BY e.id
        ORDER BY e.date DESC;
    """
    rows = fetch_all(sql)
    if not rows:
        return pd.DataFrame(columns=["id", "title", "capacity", "category", "status", "registered", "attended"])
    df = pd.DataFrame(rows)
    df["attended"] = df["attended"].fillna(0).astype(int)
    df["turnout_rate"] = df.apply(
        lambda row: round((row["attended"] / row["registered"] * 100), 1) if row["registered"] > 0 else 0.0,
        axis=1
    )
    return df


def create_department_pie_chart(dept_df: pd.DataFrame) -> go.Figure:
    """Generate donut chart of department participation."""
    if dept_df.empty or dept_df["registrations_count"].sum() == 0:
        fig = go.Figure()
        fig.add_annotation(text="No registration data available yet", showarrow=False, font=dict(size=14))
        fig.update_layout(height=320, margin=dict(t=20, b=20, l=20, r=20))
        return fig

    fig = px.pie(
        dept_df,
        names="department",
        values="registrations_count",
        hole=0.45,
        color_discrete_sequence=["#2563eb", "#38bdf8", "#8b5cf6", "#10b981", "#f59e0b", "#ec4899"],
        title="<b>Registration Share by Department</b>"
    )
    fig.update_traces(textposition="inside", textinfo="percent+label", hoverinfo="label+value+percent")
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        height=350,
        margin=dict(t=40, b=40, l=20, r=20),
        font=dict(family="sans-serif")
    )
    return fig


def create_category_bar_chart(cat_df: pd.DataFrame) -> go.Figure:
    """Generate bar chart showing event counts and registrations by category."""
    if cat_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No categories data available", showarrow=False)
        fig.update_layout(height=320)
        return fig

    cat_df["category_label"] = cat_df["category"].str.capitalize()
    fig = px.bar(
        cat_df,
        x="category_label",
        y="registrations_count",
        color="category_label",
        text="registrations_count",
        color_discrete_map={
            "Technical": "#2563eb",
            "Cultural": "#ec4899",
            "Workshop": "#10b981",
            "Sports": "#f59e0b"
        },
        labels={"category_label": "Category", "registrations_count": "Total Registrations"},
        title="<b>Registrations by Event Category</b>"
    )
    fig.update_traces(texttemplate="%{text}", textposition="outside")
    fig.update_layout(
        showlegend=False,
        height=350,
        margin=dict(t=40, b=20, l=20, r=20),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        font=dict(family="sans-serif")
    )
    return fig


def create_event_turnout_bar_chart(turnout_df: pd.DataFrame) -> go.Figure:
    """Generate grouped comparison bar chart for Capacity vs Registered vs Attended."""
    if turnout_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No event data available", showarrow=False)
        fig.update_layout(height=380)
        return fig

    # Shorten title for readable chart labels
    turnout_df["short_title"] = turnout_df["title"].apply(lambda t: (t[:22] + "...") if len(t) > 22 else t)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Capacity",
        x=turnout_df["short_title"],
        y=turnout_df["capacity"],
        marker_color="#94a3b8"
    ))
    fig.add_trace(go.Bar(
        name="Registered",
        x=turnout_df["short_title"],
        y=turnout_df["registered"],
        marker_color="#3b82f6"
    ))
    fig.add_trace(go.Bar(
        name="Attended",
        x=turnout_df["short_title"],
        y=turnout_df["attended"],
        marker_color="#10b981"
    ))

    fig.update_layout(
        barmode="group",
        title="<b>Event Capacity vs Registrations vs Actual Attendance</b>",
        height=400,
        margin=dict(t=50, b=40, l=20, r=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", title="Count"),
        xaxis=dict(tickangle=-15),
        font=dict(family="sans-serif")
    )
    return fig
