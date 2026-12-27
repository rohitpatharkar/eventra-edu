"""
app.py - Main entry point and navigation for Eventra
Smart College Event Management System (DIMR College)
2-Person Team Project (MCA)
"""

import os
import base64
from datetime import datetime, date
import streamlit as st
import pandas as pd
from PIL import Image
import io

# Import modular project components
from database import init_db, fetch_all, fetch_one
from auth import (
    init_session,
    get_current_user,
    get_current_role,
    is_authenticated,
    has_role,
    logout,
    render_auth_widget
)
import events
import registration
import attendance
import certificates
import faculty_portal
import analytics

# --- Helper for Logo Base64 ---
def get_image_base64(filepath: str) -> str:
    """Read an image file and return its base64 string."""
    try:
        if os.path.exists(filepath):
            with open(filepath, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    except Exception:
        pass
    return ""

LOGO_PATH = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
LOGO_B64 = get_image_base64(LOGO_PATH)

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="Eventra | DIMR College",
    page_icon=LOGO_PATH if os.path.exists(LOGO_PATH) else "🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database on first load
init_db()
init_session()

# --- 2. Custom Modern UI Styles ---
st.markdown("""
<style>
    /* Global Typography and layout */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Top Brand Bar */
    .brand-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0369a1 100%);
        padding: 24px 28px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.3);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    
    .brand-title {
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0;
        background: linear-gradient(90deg, #ffffff, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .brand-sub {
        font-size: 0.95rem;
        color: #94a3b8;
        margin-top: 4px;
        font-weight: 500;
    }
    
    /* Event Cards */
    .event-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 18px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .event-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.08);
    }
    
    /* Category Badges */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-technical { background-color: #dbeafe; color: #1e40af; }
    .badge-cultural { background-color: #fce7f3; color: #9d174d; }
    .badge-workshop { background-color: #d1fae5; color: #065f46; }
    .badge-sports { background-color: #fef3c7; color: #92400e; }
    
    .badge-status-upcoming { background-color: #e0f2fe; color: #0369a1; }
    .badge-status-ongoing { background-color: #fef08a; color: #854d0e; }
    .badge-status-completed { background-color: #f1f5f9; color: #475569; }
    
    /* Countdown Pill */
    .countdown-pill {
        background: #0f172a;
        color: #38bdf8;
        padding: 6px 14px;
        border-radius: 30px;
        font-size: 0.85rem;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    
    /* Metric container */
    [data-testid="stMetric"] {
        background: #ffffff;
        padding: 16px 20px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
</style>
""", unsafe_allow_html=True)


# --- Helper: Countdown Timer calculation ---
def get_countdown_string(event_date_str: str, event_time_str: str) -> str:
    """Calculate remaining time until the event starts."""
    try:
        event_dt = datetime.strptime(f"{event_date_str} {event_time_str}", "%Y-%m-%d %H:%M")
        now = datetime.now()
        diff = event_dt - now

        if diff.total_seconds() <= 0:
            return "Happening Today / Live"

        days = diff.days
        hours = int((diff.total_seconds() % 86400) // 3600)
        minutes = int((diff.total_seconds() % 3600) // 60)

        if days > 0:
            return f"⏳ In {days}d {hours}h"
        elif hours > 0:
            return f"⏳ In {hours}h {minutes}m"
        else:
            return f"⏳ In {minutes} minutes"
    except Exception:
        return "Upcoming"


# --- 3. Sidebar Navigation & Authentication ---
with st.sidebar:
    if LOGO_B64:
        st.markdown(f"""
            <div style="text-align: center; padding: 4px 0 10px 0;">
                <img src="data:image/png;base64,{LOGO_B64}" alt="Eventra Logo" style="width: 175px; max-width: 90%; height: auto; object-fit: contain; margin: 0 auto; display: block;" />
                <div style="font-size: 0.74rem; color: #64748b; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 6px;">
                    DIMR College Campus
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
                <div style="background: #2563eb; color: white; width: 40px; height: 40px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 1.4rem; font-weight: 800;">E</div>
                <div>
                    <div style="font-size: 1.25rem; font-weight: 800; color: #0f172a; line-height: 1.1;">Eventra</div>
                    <div style="font-size: 0.72rem; color: #64748b; font-weight: 600; text-transform: uppercase;">DIMR College Campus</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    # Render User Auth widget (Login, Signup, User Profile)
    render_auth_widget()
    st.divider()

    # Dynamic Menu Options Based on Role
    current_role = get_current_role()
    current_user = get_current_user()

    # Navigation choices
    nav_options = ["📅 Upcoming Events", "🏛️ Past Events"]

    if current_role == "student":
        nav_options.extend([
            "📝 Event Registration",
            "🎟️ My Registrations & QR Passes",
            "🏆 My Certificates"
        ])
    elif current_role == "volunteer":
        nav_options.extend([
            "📷 QR Attendance Scanner",
            "📝 Event Registration",
            "🎟️ My Registrations & QR Passes"
        ])
    elif current_role == "organizer":
        nav_options.extend([
            "⚙️ Event Management",
            "🎓 Certificate Generation",
            "📷 QR Attendance Scanner",
            "📊 Faculty & Student Portal",
            "📈 Analytics Dashboard"
        ])
    elif current_role == "faculty":
        nav_options.extend([
            "📊 Faculty & Student Portal",
            "📈 Analytics Dashboard"
        ])
    elif current_role == "admin":
        nav_options.extend([
            "📈 Analytics Dashboard",
            "⚙️ Event Management",
            "📊 Faculty & Student Portal",
            "🎓 Certificate Generation",
            "📷 QR Attendance Scanner",
            "👥 User Directory"
        ])

    st.subheader("Navigation")
    selected_page = st.radio("Go to Page", nav_options, label_visibility="collapsed")

    st.markdown("---")
    st.caption("Eventra v1.0 • DIMR College Project")
    st.caption("Senior Dev Stack: Python + Streamlit + SQLite")


# --- 4. Main Page Header ---
logo_header_badge = ""
if LOGO_B64:
    logo_header_badge = f'<div style="background:#ffffff;padding:6px 14px;border-radius:12px;box-shadow:0 4px 12px rgba(0,0,0,0.15);display:flex;align-items:center;justify-content:center;flex-shrink:0;"><img src="data:image/png;base64,{LOGO_B64}" alt="Eventra Logo" style="height:54px;width:auto;object-fit:contain;display:block;" /></div>'

st.markdown(f"""
<div class="brand-header">
<div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap;">
{logo_header_badge}
<div>
<h1 class="brand-title">Eventra • Smart Campus Event Portal</h1>
<div class="brand-sub">Dnyansagar Institute of Management and Research (DIMR)</div>
</div>
</div>
<div>
<span style="background:rgba(255,255,255,0.18);padding:6px 14px;border-radius:20px;font-size:0.82rem;font-weight:600;white-space:nowrap;display:inline-block;">
🎓 Academic Session 2026-27
</span>
</div>
</div>
""", unsafe_allow_html=True)


# ==============================================================================
# PAGE 1: UPCOMING EVENTS (Public)
# ==============================================================================
if selected_page == "📅 Upcoming Events":
    st.markdown("### 📅 Live & Upcoming Campus Events")
    st.write("Browse campus hackathons, workshops, cultural festivals, and seminars.")

    # Search and Filter Controls
    col_search, col_cat = st.columns([3, 1])
    with col_search:
        search_query = st.text_input("🔍 Search events by title, venue, or hosting club", placeholder="e.g. HackDIMR, Cloud, Amphitheatre...")
    with col_cat:
        cat_filter = st.selectbox("Category", ["All", "Technical", "Cultural", "Workshop", "Sports"])

    upcoming_list = events.get_upcoming_events(category=cat_filter, search=search_query)

    if not upcoming_list:
        st.info("No upcoming events found matching your criteria. Check back soon!")
    else:
        for ev in upcoming_list:
            stats = events.get_event_stats(ev["id"])
            countdown = get_countdown_string(ev["date"], ev["time"])
            cat = ev["category"].lower()
            badge_class = f"badge-{cat}" if cat in ["technical", "cultural", "workshop", "sports"] else "badge-technical"

            with st.container():
                st.markdown(f"""
                <div class="event-card">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 8px;">
                        <div>
                            <span class="badge {badge_class}">{ev['category']}</span>
                            <span class="badge badge-status-{ev['status']}">{ev['status']}</span>
                            <h3 style="margin: 8px 0 4px 0; color: #0f172a; font-size: 1.35rem; font-weight: 700;">{ev['title']}</h3>
                            <div style="color: #64748b; font-size: 0.85rem; font-weight: 600; margin-bottom: 8px;">
                                Organized by: <span style="color: #2563eb;">{ev['club']}</span> • Coordinator: {ev['organizer_name'] or 'Staff'}
                            </div>
                        </div>
                        <div class="countdown-pill">
                            {countdown}
                        </div>
                    </div>
                    <p style="color: #334155; font-size: 0.95rem; margin: 10px 0 14px 0; line-height: 1.5;">
                        {ev['description']}
                    </p>
                </div>
                """, unsafe_allow_html=True)

                col_det1, col_det2, col_det3, col_act = st.columns([2, 2, 2, 2])
                with col_det1:
                    st.write(f"📅 **Date:** {ev['date']}")
                    st.write(f"⏰ **Time:** {ev['time']}")
                with col_det2:
                    st.write(f"📍 **Venue:** {ev['venue']}")
                    st.write(f"👥 **Capacity:** {ev['capacity']} seats")
                with col_det3:
                    seats_left = stats.get("remaining_seats", 0)
                    if seats_left > 0:
                        st.success(f"🟢 **{seats_left} seats remaining**")
                    else:
                        st.error("🔴 **Housefull (Capacity Reached)**")
                    st.write(f"🎟️ Registered: {stats.get('registered', 0)}")
                with col_act:
                    if is_authenticated() and current_role == "student":
                        if stats.get("is_full"):
                            st.button("Event Full", disabled=True, key=f"full_{ev['id']}")
                        else:
                            if st.button("Register Now ➜", key=f"reg_btn_{ev['id']}", type="primary"):
                                st.session_state["preselected_event_id"] = ev["id"]
                                st.session_state["nav_override"] = "📝 Event Registration"
                                st.rerun()
                    else:
                        st.caption("Sign in as Student to register for ticket passes.")

                st.markdown("<hr style='border: 0; border-top: 1px dashed #cbd5e1; margin: 16px 0 24px 0;'/>", unsafe_allow_html=True)


# ==============================================================================
# PAGE 2: PAST EVENTS (Archive)
# ==============================================================================
elif selected_page == "🏛️ Past Events":
    st.markdown("### 🏛️ Past Events & Activity Archive")
    st.write("Browse completed events, attendance records, and event outcomes.")

    col_search, col_cat = st.columns([3, 1])
    with col_search:
        past_search = st.text_input("Search past events", placeholder="Filter by event title, club...")
    with col_cat:
        past_cat = st.selectbox("Category", ["All", "Technical", "Cultural", "Workshop", "Sports"], key="past_cat_filter")

    past_list = events.get_past_events(category=past_cat, search=past_search)

    if not past_list:
        st.info("No past events found in the archive.")
    else:
        for ev in past_list:
            stats = events.get_event_stats(ev["id"])
            with st.expander(f"🏅 {ev['title']} — {ev['date']} ({ev['category'].capitalize()})", expanded=True):
                col_info, col_metrics = st.columns([3, 2])
                with col_info:
                    st.markdown(f"**Club / Committee:** {ev['club']}")
                    st.markdown(f"**Venue:** {ev['venue']}")
                    st.markdown(f"**Description:** {ev['description']}")
                with col_metrics:
                    m1, m2 = st.columns(2)
                    m1.metric("Registered", stats.get("registered", 0))
                    m2.metric("Attended", stats.get("attended", 0))
                    st.caption(f"Official Turnout: **{stats.get('turnout_pct', 0)}%**")


# ==============================================================================
# PAGE 3: EVENT REGISTRATION (Student)
# ==============================================================================
elif selected_page == "📝 Event Registration":
    st.markdown("### 📝 Event Registration & Instant QR Pass")
    st.write("Register for upcoming campus events and immediately generate your secure QR entry token.")

    if not is_authenticated():
        st.warning("Please sign in with your student account from the sidebar to register.")
    else:
        user = get_current_user()
        upcoming_events = events.get_upcoming_events()

        if not upcoming_events:
            st.info("No upcoming events currently accepting registrations.")
        else:
            event_options = {ev["id"]: f"{ev['title']} ({ev['date']} @ {ev['time']})" for ev in upcoming_events}

            default_idx = 0
            if "preselected_event_id" in st.session_state and st.session_state["preselected_event_id"] in event_options:
                default_idx = list(event_options.keys()).index(st.session_state["preselected_event_id"])

            with st.form("student_registration_form"):
                st.subheader("1. Select Event")
                selected_event_id = st.selectbox(
                    "Available Events",
                    options=list(event_options.keys()),
                    format_func=lambda x: event_options[x],
                    index=default_idx
                )

                ev_info = events.get_event_by_id(selected_event_id)
                ev_stats = events.get_event_stats(selected_event_id)

                st.caption(f"📍 **Venue:** {ev_info['venue']} | 👥 **Capacity:** {ev_info['capacity']} | 🟢 **Seats Left:** {ev_stats.get('remaining_seats')}")

                st.subheader("2. Student Details (Verify or Update)")
                col1, col2 = st.columns(2)
                with col1:
                    st_name = st.text_input("Student Name", value=user.get("name", ""), disabled=True)
                    st_email = st.text_input("College Email", value=user.get("email", ""), disabled=True)
                    st_roll = st.text_input("Roll Number", value=user.get("roll_no", "") or "MCA-2024-001")
                with col2:
                    st_dept = st.selectbox("Department", ["MCA", "MBA", "Computer Applications", "Engineering", "Other"],
                                           index=["MCA", "MBA", "Computer Applications", "Engineering", "Other"].index(user.get("department")) if user.get("department") in ["MCA", "MBA", "Computer Applications", "Engineering", "Other"] else 0)
                    st_year = st.selectbox("Current Year", ["FY", "SY", "TY"],
                                           index=["FY", "SY", "TY"].index(user.get("year")) if user.get("year") in ["FY", "SY", "TY"] else 0)
                    st_contact = st.text_input("Contact Mobile", value=user.get("contact", "") or "9876543210")

                st.subheader("3. Team Participation (Optional)")
                team_name_val = st.text_input("Team / Group Name (Leave blank if individual entry)", placeholder="e.g. ByteMasters")

                submit_reg = st.form_submit_button("Confirm Registration & Generate QR Pass", use_container_width=True, type="primary")

                if submit_reg:
                    success, msg, qr_bytes, qr_token, reg_id = registration.register_student(
                        student_id=user["id"],
                        event_id=selected_event_id,
                        team_name=team_name_val,
                        department=st_dept,
                        year=st_year,
                        roll_no=st_roll,
                        contact=st_contact
                    )

                    if success:
                        st.success(msg)
                        st.balloons()
                        # Display QR ticket
                        col_qr, col_info = st.columns([1, 2])
                        with col_qr:
                            st.image(qr_bytes, caption="Your Digital Entry Pass", width=220)
                            st.download_button(
                                "📥 Download QR Image",
                                data=qr_bytes,
                                file_name=f"eventra_qr_{qr_token[:8]}.png",
                                mime="image/png",
                                use_container_width=True
                            )
                        with col_info:
                            st.markdown(f"""
                                <div style="background: #f8fafc; border: 1px solid #cbd5e1; padding: 16px; border-radius: 12px;">
                                    <div style="font-weight: 700; color: #0f172a; font-size: 1.1rem;">Digital Pass Details</div>
                                    <div style="margin-top: 6px;"><b>Event:</b> {ev_info['title']}</div>
                                    <div><b>Student:</b> {user['name']} ({st_roll})</div>
                                    <div><b>Department:</b> {st_dept} - {st_year}</div>
                                    <div><b>Token:</b> <code style="color: #2563eb;">{qr_token}</code></div>
                                    <div style="color: #64748b; font-size: 0.85rem; margin-top: 8px;">
                                        Present this QR code to the volunteer desk at the venue on event day for quick attendance check-in.
                                    </div>
                                </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.error(msg)


# ==============================================================================
# PAGE 4: MY REGISTRATIONS & TICKETS (Student View)
# ==============================================================================
elif selected_page == "🎟️ My Registrations & QR Passes":
    st.markdown("### 🎟️ My Event Registrations & Digital Tickets")
    st.write("Access your active event tickets, verify check-in status, and download certificates.")

    if not is_authenticated():
        st.warning("Please log in to view your registrations.")
    else:
        user = get_current_user()
        my_regs = registration.get_student_registrations(user["id"])

        if not my_regs:
            st.info("You haven't registered for any events yet. Check out the Upcoming Events page!")
        else:
            for item in my_regs:
                qr_img_bytes = registration.generate_qr_code(item["qr_token"])
                is_attended = (item["reg_status"] == "attended")

                with st.container():
                    st.markdown(f"""
                        <div class="event-card" style="border-left: 6px solid {'#10b981' if is_attended else '#3b82f6'};">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <div>
                                    <span class="badge badge-{item['event_category']}">{item['event_category']}</span>
                                    <span class="badge {'badge-status-ongoing' if is_attended else 'badge-status-upcoming'}">
                                        {'✅ ATTENDED' if is_attended else '🎟️ REGISTERED'}
                                    </span>
                                    <h3 style="margin: 6px 0; color: #0f172a;">{item['event_title']}</h3>
                                    <div style="color: #475569; font-size: 0.9rem;">
                                        📅 {item['event_date']} at {item['event_time']} • 📍 {item['event_venue']}
                                    </div>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

                    c_qr, c_details, c_actions = st.columns([1, 2, 2])
                    with c_qr:
                        st.image(qr_img_bytes, width=170)
                    with c_details:
                        st.write(f"**Registration ID:** #{item['reg_id']}")
                        st.write(f"**Verification Token:** `{item['qr_token'][:16]}...`")
                        if item.get("team_name"):
                            st.write(f"**Team Name:** {item['team_name']}")
                        if is_attended:
                            st.success(f"Checked in at: {item.get('scan_time', 'Present')}")
                        else:
                            st.info("Status: Awaiting Check-in on Event Day")

                    with c_actions:
                        st.download_button(
                            "📥 Download QR Pass",
                            data=qr_img_bytes,
                            file_name=f"eventra_pass_{item['reg_id']}.png",
                            mime="image/png",
                            key=f"dl_qr_{item['reg_id']}",
                            use_container_width=True
                        )

                        # Certificate download button if attended
                        if is_attended:
                            cert_pdf = certificates.generate_certificate_pdf(
                                student_name=user["name"],
                                event_title=item["event_title"],
                                event_date=item["event_date"],
                                cert_number=item.get("cert_number") or f"DIMR-{item['event_id']}-{user['id']}",
                                department=user.get("department", ""),
                                roll_no=user.get("roll_no", "")
                            )
                            st.download_button(
                                "🏆 Download Certificate (PDF)",
                                data=cert_pdf,
                                file_name=f"certificate_{user['name'].replace(' ', '_')}_{item['event_id']}.pdf",
                                mime="application/pdf",
                                key=f"dl_cert_{item['reg_id']}",
                                type="primary",
                                use_container_width=True
                            )
                        else:
                            if st.button("Cancel Registration", key=f"cancel_btn_{item['reg_id']}", type="secondary"):
                                ok, msg = registration.cancel_registration(item["reg_id"], user["id"])
                                if ok:
                                    st.success(msg)
                                    st.rerun()
                                else:
                                    st.error(msg)

                    st.markdown("<hr style='border: 0; border-top: 1px dashed #cbd5e1; margin: 16px 0 24px 0;'/>", unsafe_allow_html=True)


# ==============================================================================
# PAGE 5: MY CERTIFICATES (Student)
# ==============================================================================
elif selected_page == "🏆 My Certificates":
    st.markdown("### 🏆 My Verified Event Certificates")
    st.write("View and download your official college participation and achievement certificates.")

    if not is_authenticated():
        st.warning("Please log in to view your certificates.")
    else:
        user = get_current_user()
        cert_list = certificates.get_student_certificates(user["id"])

        if not cert_list:
            st.info("No certificates issued yet. Certificates are unlocked once your attendance is marked at completed events.")
        else:
            for cert in cert_list:
                with st.container():
                    st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #fefce8, #fef3c7); border: 2px solid #f59e0b; padding: 20px; border-radius: 14px; margin-bottom: 16px;">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <div>
                                    <div style="font-size: 0.8rem; font-weight: 700; color: #b45309; text-transform: uppercase;">Official Certificate of Participation</div>
                                    <div style="font-size: 1.4rem; font-weight: 800; color: #78350f;">{cert['event_title']}</div>
                                    <div style="color: #92400e; font-size: 0.9rem; margin-top: 4px;">
                                        Awarded to: <b>{cert['student_name']}</b> ({cert['roll_no']}) • {cert['department']}
                                    </div>
                                    <div style="font-family: monospace; font-size: 0.8rem; color: #b45309; margin-top: 6px;">
                                        Certificate ID: {cert['cert_number']} • Issued: {cert['issue_date']}
                                    </div>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

                    pdf_data = certificates.generate_certificate_pdf(
                        student_name=cert["student_name"],
                        event_title=cert["event_title"],
                        event_date=cert["event_date"],
                        cert_number=cert["cert_number"],
                        department=cert["department"],
                        roll_no=cert["roll_no"]
                    )

                    col_prev, col_dl = st.columns([1, 1])
                    with col_dl:
                        st.download_button(
                            "📥 Download Official PDF Certificate",
                            data=pdf_data,
                            file_name=f"Certificate_{cert['cert_number']}.pdf",
                            mime="application/pdf",
                            key=f"cert_dl_page_{cert['cert_id']}",
                            type="primary",
                            use_container_width=True
                        )


# ==============================================================================
# PAGE 6: QR ATTENDANCE SCANNER (Volunteer / Organizer View)
# ==============================================================================
elif selected_page == "📷 QR Attendance Scanner":
    st.markdown("### 📷 Volunteer QR Check-in Terminal")
    st.write("Instant verification of student QR passes, real-time check-in logging, and duplicate prevention.")

    if not is_authenticated() or not has_role(["volunteer", "organizer", "admin"]):
        st.error("Access Restricted. This terminal is reserved for Event Volunteers, Organizers, and Admins.")
    else:
        user = get_current_user()

        col_scan_input, col_recent = st.columns([1, 1])

        with col_scan_input:
            st.subheader("Scan / Enter Verification Token")
            with st.form("qr_verify_form", clear_on_submit=False):
                token_input = st.text_input(
                    "QR Token (32-character Hex String)",
                    placeholder="e.g. paste or scan token from student pass...",
                    help="Enter or paste the token embedded in the student's QR code."
                )
                verify_btn = st.form_submit_button("Verify & Mark Attendance ➜", use_container_width=True, type="primary")

                if verify_btn:
                    if not token_input:
                        st.error("Please enter a token string.")
                    else:
                        success, message, reg_info = attendance.verify_qr_token(token_input, user["id"])
                        if success:
                            st.success(message)
                            st.balloons()
                            if reg_info:
                                st.markdown(f"""
                                    <div style="background: #ecfdf5; border: 2px solid #10b981; border-radius: 12px; padding: 16px; margin-top: 12px;">
                                        <div style="color: #065f46; font-weight: 700; font-size: 1.1rem;">Verified Student Credentials</div>
                                        <div style="margin-top: 4px;"><b>Name:</b> {reg_info['student_name']}</div>
                                        <div><b>Roll No:</b> {reg_info['roll_no']}</div>
                                        <div><b>Department:</b> {reg_info['department']} ({reg_info['year']})</div>
                                        <div><b>Event:</b> {reg_info['event_title']}</div>
                                        <div><b>Check-in Time:</b> {reg_info.get('scan_time')}</div>
                                    </div>
                                """, unsafe_allow_html=True)
                        else:
                            st.error(message)
                            if reg_info:
                                st.warning(f"Registered Student: {reg_info.get('student_name')} ({reg_info.get('roll_no')}) | Event: {reg_info.get('event_title')}")

            # Quick helper for testing scanner
            with st.expander("🧪 Test Tokens Helper (Click to autofill)"):
                st.caption("Active tokens in database for rapid testing:")
                sample_regs = fetch_all("""
                    SELECT r.qr_token, r.status, u.name, e.title
                    FROM registrations r
                    JOIN users u ON r.student_id = u.id
                    JOIN events e ON r.event_id = e.id
                    LIMIT 4;
                """)
                for sr in sample_regs:
                    st.code(f"{sr['qr_token']}", language="text")
                    st.caption(f"{sr['name']} — {sr['title']} (Status: {sr['status']})")

        with col_recent:
            st.subheader("Recent Verification Activity")
            recent_scans = attendance.get_recent_scans(limit=8)
            if not recent_scans:
                st.info("No attendance scans recorded yet today.")
            else:
                for sc in recent_scans:
                    st.markdown(f"""
                        <div style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px 14px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <div style="font-weight: 700; color: #0f172a; font-size: 0.95rem;">{sc['student_name']} <span style="color: #64748b; font-weight: normal;">({sc['roll_no']})</span></div>
                                <div style="font-size: 0.8rem; color: #475569;">{sc['event_title']} • {sc['department']}</div>
                            </div>
                            <div style="text-align: right;">
                                <span style="background: #d1fae5; color: #065f46; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 4px;">PRESENT</span>
                                <div style="font-size: 0.75rem; color: #94a3b8; margin-top: 2px;">{sc['scan_time'].split(' ')[-1]}</div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)


# ==============================================================================
# PAGE 7: EVENT MANAGEMENT (Organizer / Admin CRUD)
# ==============================================================================
elif selected_page == "⚙️ Event Management":
    st.markdown("### ⚙️ Event Lifecycle Management (Organizer Desk)")
    st.write("Create, update, monitor, and manage campus events and participant capacities.")

    if not is_authenticated() or not has_role(["organizer", "admin"]):
        st.error("Access Restricted. Organizer or Administrator role required.")
    else:
        user = get_current_user()
        tab_list, tab_create, tab_edit = st.tabs(["📋 All Events & Monitor", "➕ Create New Event", "✏️ Edit / Delete Event"])

        # TAB 1: List & Monitor
        with tab_list:
            all_evs = events.get_all_events()
            if not all_evs:
                st.info("No events registered in system.")
            else:
                for ev in all_evs:
                    st_stats = events.get_event_stats(ev["id"])
                    with st.expander(f"📍 {ev['title']} ({ev['status'].upper()}) - {ev['date']}", expanded=False):
                        c1, c2 = st.columns([2, 1])
                        with c1:
                            st.write(f"**Category:** {ev['category'].capitalize()} | **Club:** {ev['club']}")
                            st.write(f"**Venue:** {ev['venue']} | **Time:** {ev['time']}")
                            st.write(f"**Description:** {ev['description']}")
                            st.write(f"**Coordinator:** {ev['organizer_name']}")
                        with c2:
                            st.metric("Total Capacity", ev["capacity"])
                            st.metric("Registered Students", st_stats.get("registered", 0))
                            st.metric("Verified Attendees", st_stats.get("attended", 0))

                        # Registered Students Table for this event
                        reg_rows = fetch_all("""
                            SELECT r.id as "Reg ID", u.roll_no as "Roll No", u.name as "Student",
                                   u.department as "Department", r.status as "Status", r.team_name as "Team"
                            FROM registrations r
                            JOIN users u ON r.student_id = u.id
                            WHERE r.event_id = ?;
                        """, (ev["id"],))

                        if reg_rows:
                            st.write("**Registered Participants:**")
                            st.dataframe(pd.DataFrame(reg_rows), use_container_width=True)
                        else:
                            st.caption("No student registrations yet.")

        # TAB 2: Create New Event
        with tab_create:
            with st.form("create_event_form"):
                st.subheader("New Event Specifications")
                c_t1, c_t2 = st.columns([2, 1])
                with c_t1:
                    new_title = st.text_input("Event Title", placeholder="e.g. AI-Con 2026 Symposium")
                with c_t2:
                    new_cat = st.selectbox("Category", ["technical", "cultural", "workshop", "sports"])

                new_desc = st.text_area("Detailed Event Description", placeholder="Outline objectives, prizes, guest speakers...")

                col_d1, col_d2, col_d3 = st.columns(3)
                with col_d1:
                    new_date = st.date_input("Event Date", value=date.today())
                with col_d2:
                    new_time = st.time_input("Start Time", value=datetime.strptime("10:00", "%H:%M").time())
                with col_d3:
                    new_cap = st.number_input("Max Capacity (Seats)", min_value=10, max_value=2000, value=100, step=10)

                col_v1, col_v2 = st.columns(2)
                with col_v1:
                    new_venue = st.text_input("Venue / Room", placeholder="e.g. Main Auditorium / Lab 3")
                with col_v2:
                    new_club = st.text_input("Hosting Club / Committee", placeholder="e.g. MCA Student Council")

                create_submit = st.form_submit_button("Publish New Event", use_container_width=True, type="primary")

                if create_submit:
                    time_str = new_time.strftime("%H:%M")
                    date_str = str(new_date)
                    ok, msg, new_id = events.create_event(
                        title=new_title,
                        description=new_desc,
                        event_date=date_str,
                        event_time=time_str,
                        venue=new_venue,
                        club=new_club,
                        category=new_cat,
                        capacity=new_cap,
                        status="upcoming",
                        created_by=user["id"]
                    )
                    if ok:
                        st.success(f"{msg} (Event ID: #{new_id})")
                        st.rerun()
                    else:
                        st.error(msg)

        # TAB 3: Edit / Delete Event
        with tab_edit:
            all_ev_choices = {e["id"]: f"#{e['id']} - {e['title']}" for e in events.get_all_events()}
            if not all_ev_choices:
                st.info("No events to edit.")
            else:
                edit_id = st.selectbox("Select Event to Modify", options=list(all_ev_choices.keys()), format_func=lambda x: all_ev_choices[x])
                target_ev = events.get_event_by_id(edit_id)

                if target_ev:
                    with st.form("edit_event_form"):
                        e_title = st.text_input("Title", value=target_ev["title"])
                        e_desc = st.text_area("Description", value=target_ev["description"] or "")
                        ec1, ec2, ec3 = st.columns(3)
                        with ec1:
                            e_date = st.text_input("Date (YYYY-MM-DD)", value=target_ev["date"])
                        with ec2:
                            e_time = st.text_input("Time (HH:MM)", value=target_ev["time"])
                        with ec3:
                            e_cap = st.number_input("Capacity", value=int(target_ev["capacity"]), min_value=1)

                        ec4, ec5, ec6 = st.columns(3)
                        with ec4:
                            e_venue = st.text_input("Venue", value=target_ev["venue"])
                        with ec5:
                            e_club = st.text_input("Club", value=target_ev["club"] or "")
                        with ec6:
                            cat_opts = ["technical", "cultural", "workshop", "sports"]
                            e_cat = st.selectbox("Category", cat_opts, index=cat_opts.index(target_ev["category"]) if target_ev["category"] in cat_opts else 0)

                        e_status_opts = ["upcoming", "ongoing", "completed"]
                        e_status = st.selectbox("Status", e_status_opts, index=e_status_opts.index(target_ev["status"]) if target_ev["status"] in e_status_opts else 0)

                        col_update, col_del = st.columns(2)
                        with col_update:
                            update_btn = st.form_submit_button("Save Changes", use_container_width=True, type="primary")
                        with col_del:
                            delete_btn = st.form_submit_button("🗑️ Delete Event", use_container_width=True, type="secondary")

                        if update_btn:
                            ok, msg = events.update_event(
                                event_id=edit_id,
                                title=e_title,
                                description=e_desc,
                                event_date=e_date,
                                event_time=e_time,
                                venue=e_venue,
                                club=e_club,
                                category=e_cat,
                                capacity=e_cap,
                                status=e_status
                            )
                            if ok:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)

                        if delete_btn:
                            ok, msg = events.delete_event(edit_id)
                            if ok:
                                st.warning(msg)
                                st.rerun()
                            else:
                                st.error(msg)


# ==============================================================================
# PAGE 8: CERTIFICATE GENERATION (Organizer View)
# ==============================================================================
elif selected_page == "🎓 Certificate Generation":
    st.markdown("### 🎓 Automated Certificate Generation")
    st.write("Batch generate verified ReportLab PDF certificates for attendees of completed events.")

    if not is_authenticated() or not has_role(["organizer", "admin"]):
        st.error("Access Restricted. Organizer or Administrator role required.")
    else:
        # Fetch completed events
        completed_evs = events.get_past_events()
        if not completed_evs:
            st.info("No completed events found. Complete an event to issue participant certificates.")
        else:
            ev_dict = {e["id"]: f"{e['title']} ({e['date']})" for e in completed_evs}
            sel_ev_id = st.selectbox("Select Completed Event", options=list(ev_dict.keys()), format_func=lambda x: ev_dict[x])

            att_stats = attendance.get_event_attendance_stats(sel_ev_id)
            c1, c2, c3 = st.columns(3)
            c1.metric("Registered", att_stats["total_registered"])
            c2.metric("Verified Attendees", att_stats["total_attended"])
            c3.metric("Attendance Rate", f"{att_stats['attendance_pct']}%")

            if att_stats["total_attended"] == 0:
                st.warning("No students have verified attendance for this event yet.")
            else:
                st.write("#### Issue Batch Certificates")
                if st.button("🚀 Batch Generate All Pending Certificates", type="primary"):
                    issued_count, cert_list = certificates.batch_generate_certificates(sel_ev_id)
                    st.success(f"Batch generation completed! Issued {issued_count} new certificate(s). Total verified: {len(cert_list)}.")
                    st.rerun()

                # Table of attendees and individual download links
                st.write("#### Verified Attendees & Certificate Downloads")
                att_list = attendance.get_event_attendance(sel_ev_id)
                if att_list:
                    for att in att_list:
                        with st.container():
                            col_s1, col_s2 = st.columns([3, 1])
                            with col_s1:
                                st.write(f"🎓 **{att['student_name']}** ({att['roll_no']}) • {att['department']} • Checked-in at: {att['scan_time']}")
                            with col_s2:
                                # Generate PDF
                                cert_num = f"DIMR-{sel_ev_id}-{att['student_id']}"
                                pdf_bytes = certificates.generate_certificate_pdf(
                                    student_name=att["student_name"],
                                    event_title=ev_dict[sel_ev_id].split(" (")[0],
                                    event_date=att["reg_date"].split(" ")[0],
                                    cert_number=cert_num,
                                    department=att["department"],
                                    roll_no=att["roll_no"]
                                )
                                st.download_button(
                                    "📥 Download PDF",
                                    data=pdf_bytes,
                                    file_name=f"Certificate_{att['roll_no']}.pdf",
                                    mime="application/pdf",
                                    key=f"att_cert_dl_{att['attendance_id']}"
                                )


# ==============================================================================
# PAGE 9: FACULTY & STUDENT PORTAL (Faculty / Admin View)
# ==============================================================================
elif selected_page == "📊 Faculty & Student Portal":
    st.markdown("### 📊 Faculty Portal & Multi-filter Data Reporting")
    st.write("Search, filter, analyze, and export student event registration and participation records.")

    if not is_authenticated() or not has_role(["faculty", "admin", "organizer"]):
        st.error("Access Restricted. Faculty, Organizer, or Administrator credentials required.")
    else:
        # Multi-filter Toolbar
        st.subheader("Filter & Search Criteria")
        with st.expander("🔍 Filter Controls", expanded=True):
            f_col1, f_col2, f_col3 = st.columns(3)
            with f_col1:
                search_st_name = st.text_input("Student Name", placeholder="e.g. Aarav")
                search_st_roll = st.text_input("Roll Number", placeholder="e.g. MCA-2024")
            with f_col2:
                dept_choices = ["All", "MCA", "MBA", "Computer Applications", "Engineering", "Other"]
                search_dept = st.selectbox("Department", dept_choices)
                year_choices = ["All", "FY", "SY", "TY"]
                search_year = st.selectbox("Year", year_choices)
            with f_col3:
                all_ev_opts = {0: "All Events"}
                for e in events.get_all_events():
                    all_ev_opts[e["id"]] = e["title"]
                search_ev_id = st.selectbox("Event", options=list(all_ev_opts.keys()), format_func=lambda x: all_ev_opts[x])
                search_status = st.selectbox("Attendance Status", ["All", "Registered", "Attended"])

        # Fetch filtered data
        df = faculty_portal.search_registrations(
            student_name=search_st_name,
            roll_no=search_st_roll,
            department=search_dept,
            year=search_year,
            event_id=search_ev_id,
            status=search_status
        )

        # Summary KPIs
        st.markdown(f"**Found {len(df)} matching records**")
        st.dataframe(df, use_container_width=True)

        # Export Buttons
        st.subheader("Export Filtered Data")
        exp_col1, exp_col2, exp_col3 = st.columns(3)

        with exp_col1:
            excel_bytes = faculty_portal.export_to_excel(df)
            st.download_button(
                "📥 Export to Excel (.xlsx)",
                data=excel_bytes,
                file_name=f"DIMR_Event_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                type="primary"
            )

        with exp_col2:
            csv_bytes = faculty_portal.export_to_csv(df)
            st.download_button(
                "📄 Export to CSV (.csv)",
                data=csv_bytes,
                file_name=f"DIMR_Event_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                use_container_width=True
            )

        with exp_col3:
            pdf_bytes = faculty_portal.export_to_pdf(df)
            st.download_button(
                "📑 Export to PDF Report (.pdf)",
                data=pdf_bytes,
                file_name=f"DIMR_Event_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )


# ==============================================================================
# PAGE 10: ANALYTICS DASHBOARD (Admin / Faculty View)
# ==============================================================================
elif selected_page == "📈 Analytics Dashboard":
    st.markdown("### 📈 Campus Event Analytics & Institutional KPIs")
    st.write("Real-time visual insights into student engagement, department turnout, and event performance.")

    if not is_authenticated() or not has_role(["admin", "organizer", "faculty"]):
        st.error("Access Restricted. Administrator, Organizer, or Faculty role required.")
    else:
        kpi = analytics.get_kpi_summary()

        # Top Metric Cards
        col_m1, col_m2, col_m3, col_m4, col_m5 = st.columns(5)
        col_m1.metric("Total Events", kpi["total_events"])
        col_m2.metric("Upcoming Events", kpi["upcoming_events"])
        col_m3.metric("Total Registrations", kpi["total_registrations"])
        col_m4.metric("Verified Attendees", kpi["total_attended"])
        col_m5.metric("Campus Turnout Rate", f"{kpi['turnout_pct']}%")

        st.markdown("<br/>", unsafe_allow_html=True)

        # Plotly Charts Grid
        c_chart1, c_chart2 = st.columns(2)

        with c_chart1:
            dept_df = analytics.get_department_stats()
            pie_fig = analytics.create_department_pie_chart(dept_df)
            st.plotly_chart(pie_fig, use_container_width=True)

        with c_chart2:
            cat_df = analytics.get_category_stats()
            cat_fig = analytics.create_category_bar_chart(cat_df)
            st.plotly_chart(cat_fig, use_container_width=True)

        # Turnout comparison bar chart
        st.subheader("Event Capacity Utilization & Real Turnout")
        turnout_df = analytics.get_event_turnout_stats()
        bar_fig = analytics.create_event_turnout_bar_chart(turnout_df)
        st.plotly_chart(bar_fig, use_container_width=True)


# ==============================================================================
# PAGE 11: USER DIRECTORY (Admin Only)
# ==============================================================================
elif selected_page == "👥 User Directory":
    st.markdown("### 👥 Institutional User Directory & Permissions")
    st.write("Manage student, faculty, organizer, and volunteer accounts.")

    if not is_authenticated() or not has_role(["admin"]):
        st.error("Administrator access required.")
    else:
        all_users = fetch_all("SELECT id, name, email, role, department, year, roll_no, contact FROM users ORDER BY role, name")
        if all_users:
            users_df = pd.DataFrame(all_users)
            st.dataframe(users_df, use_container_width=True)
            st.caption(f"Total Users Registered in Eventra: **{len(all_users)}**")
