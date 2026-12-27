"""
auth.py - Authentication, session state management, and role-based access control
for Eventra (DIMR College)
"""

import streamlit as st
from database import fetch_one, execute_query, hash_password, verify_password


def init_session():
    """Initialize session state keys for user authentication."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "user" not in st.session_state:
        st.session_state["user"] = None
    if "role" not in st.session_state:
        st.session_state["role"] = "guest"


def get_current_user() -> dict:
    """Return the currently logged-in user dictionary or None."""
    init_session()
    return st.session_state.get("user")


def is_authenticated() -> bool:
    """Check if a valid user is logged in."""
    init_session()
    return st.session_state.get("logged_in", False)


def get_current_role() -> str:
    """Return the current user's role, default 'guest'."""
    init_session()
    return st.session_state.get("role", "guest")


def has_role(allowed_roles: list) -> bool:
    """Check if the currently active role is in the allowed list."""
    current_role = get_current_role()
    return current_role in allowed_roles


def authenticate_user(email: str, plain_password: str):
    """
    Validate user credentials against database.
    Returns user dict on success, None on failure.
    """
    email_clean = email.strip().lower()
    user = fetch_one("SELECT * FROM users WHERE LOWER(email) = ?", (email_clean,))
    if not user:
        return None
    if verify_password(plain_password, user["password_hash"]):
        # Do not keep password hash in session for security
        user_safe = {k: v for k, v in user.items() if k != "password_hash"}
        return user_safe
    return None


def login(email: str, plain_password: str) -> bool:
    """Log the user into session state."""
    user = authenticate_user(email, plain_password)
    if user:
        st.session_state["logged_in"] = True
        st.session_state["user"] = user
        st.session_state["role"] = user["role"]
        return True
    return False


def quick_switch_user(email: str) -> bool:
    """Helper for testing to switch accounts instantly."""
    user = fetch_one("SELECT * FROM users WHERE LOWER(email) = ?", (email.strip().lower(),))
    if user:
        st.session_state["logged_in"] = True
        st.session_state["user"] = {k: v for k, v in user.items() if k != "password_hash"}
        st.session_state["role"] = user["role"]
        return True
    return False


def logout():
    """Clear session state and log out."""
    st.session_state["logged_in"] = False
    st.session_state["user"] = None
    st.session_state["role"] = "guest"
    st.rerun()


def register_user(name: str, email: str, password: str, role: str, department: str, year: str = "", roll_no: str = "", contact: str = ""):
    """
    Register a new user into the database.
    Returns (success: bool, message: str)
    """
    email_clean = email.strip().lower()
    name_clean = name.strip()

    if not name_clean or not email_clean or not password:
        return False, "Please fill in all mandatory fields (Name, Email, Password)."

    if "@" not in email_clean or "." not in email_clean:
        return False, "Please enter a valid email address."

    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    existing = fetch_one("SELECT id FROM users WHERE LOWER(email) = ?", (email_clean,))
    if existing:
        return False, f"An account with email '{email_clean}' already exists."

    pwd_hash = hash_password(password)

    try:
        user_id = execute_query("""
            INSERT INTO users (name, email, password_hash, role, department, year, roll_no, contact)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (name_clean, email_clean, pwd_hash, role, department, year, roll_no, contact))
        return True, "Account registered successfully! You can now log in."
    except Exception as e:
        return False, f"Registration failed: {str(e)}"


def render_auth_widget():
    """
    Render login, profile badge, and authentication forms in the sidebar.
    """
    init_session()

    if st.session_state["logged_in"]:
        user = st.session_state["user"]
        role_badges = {
            "admin": "👑 Administrator",
            "organizer": "🎯 Event Organizer",
            "faculty": "🎓 Faculty Member",
            "volunteer": "📋 Event Volunteer",
            "student": "🎒 Student"
        }
        badge_text = role_badges.get(user.get("role"), user.get("role").capitalize())

        with st.sidebar:
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #1e293b, #0f172a); padding: 14px; border-radius: 10px; border: 1px solid #334155; margin-bottom: 12px;">
                    <div style="color: #94a3b8; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">Active Session</div>
                    <div style="color: #f8fafc; font-size: 1.05rem; font-weight: 700; margin-top: 2px;">{user.get('name')}</div>
                    <div style="display: inline-block; background: #2563eb; color: #ffffff; padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; font-weight: 600; margin-top: 6px;">
                        {badge_text}
                    </div>
                    <div style="color: #cbd5e1; font-size: 0.8rem; margin-top: 6px;">
                        🏛️ {user.get('department', 'General')} {('• ' + user.get('roll_no')) if user.get('roll_no') else ''}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            if st.button("🚪 Log Out", use_container_width=True, type="secondary"):
                logout()

    else:
        with st.sidebar:
            st.markdown("""
                <div style="background: linear-gradient(135deg, #1e293b, #0f172a); padding: 14px; border-radius: 10px; border: 1px solid #334155; margin-bottom: 12px;">
                    <div style="color: #38bdf8; font-size: 1.1rem; font-weight: 700;">🔐 Sign In to Eventra</div>
                    <div style="color: #94a3b8; font-size: 0.8rem; margin-top: 4px;">Access registrations, tickets, scanner, and portals.</div>
                </div>
            """, unsafe_allow_html=True)

            auth_tab1, auth_tab2 = st.tabs(["Login", "Sign Up"])

            with auth_tab1:
                with st.form("sidebar_login_form"):
                    email_input = st.text_input("College Email", placeholder="user@dimr.edu")
                    pass_input = st.text_input("Password", type="password", placeholder="••••••••")
                    login_btn = st.form_submit_button("Log In", use_container_width=True, type="primary")

                    if login_btn:
                        if not email_input or not pass_input:
                            st.error("Please enter email and password.")
                        else:
                            if login(email_input, pass_input):
                                st.success("Welcome back!")
                                st.rerun()
                            else:
                                st.error("Invalid email or password.")

            with auth_tab2:
                with st.form("sidebar_register_form"):
                    new_name = st.text_input("Full Name", placeholder="e.g. Rohini Sharma")
                    new_email = st.text_input("Email", placeholder="e.g. rohini@dimr.edu")
                    new_pass = st.text_input("Create Password", type="password")
                    new_role = st.selectbox("Role", ["student", "volunteer", "faculty"])
                    new_dept = st.selectbox("Department", ["MCA", "MBA", "Computer Applications", "Engineering", "Other"])
                    new_year = st.selectbox("Year", ["FY", "SY", "TY", "Staff"])
                    new_roll = st.text_input("Roll No / Staff ID", placeholder="MCA-2024-099")
                    new_contact = st.text_input("Contact No.", placeholder="98XXXXXXXX")

                    register_btn = st.form_submit_button("Create Account", use_container_width=True)

                    if register_btn:
                        ok, msg = register_user(
                            name=new_name,
                            email=new_email,
                            password=new_pass,
                            role=new_role,
                            department=new_dept,
                            year=new_year,
                            roll_no=new_roll,
                            contact=new_contact
                        )
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)
