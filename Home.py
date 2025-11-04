## Home.py (Landing Page + Login Form)
import streamlit as st
import streamlit_authenticator as stauth
from streamlit_authenticator.utilities import LoginError
from services.ui.header import render_header
from services.ui.dashboards import render_user_dashboard, render_admin_dashboard
from services.db.models import Role, Employee
from services.db.query import fetch_user_credentials

# --- Auth keys ---
cookie_key = st.secrets["auth"]["cookie_key"]
cookie_name = st.secrets["auth"]["cookie_name"]
COOKIE_DURATION = 30

# --- Main content ---
st.set_page_config(
    page_title="Complaint Management System",
    page_icon=":material/home:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- HEADER ---
render_header(username=st.session_state.get("name", ""))
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 1.5rem !important;
}
</style>
""", unsafe_allow_html=True)

# ------------------------------
# Authenticator Setup
# ------------------------------
credentials = fetch_user_credentials() or {}

authenticator = stauth.Authenticate(
    credentials,
    cookie_name=cookie_name,
    cookie_key=cookie_key,
    cookie_expiry_days=COOKIE_DURATION
)

# ------------------------------
# Render Login Form
# ------------------------------
try:
    col1,col2,col3 = st.columns([1,2,1])
    with col2:
        authenticator.login()
except LoginError as e:
    st.error("Could not Connect to Login")

# ------------------------------
# Dashboard UI (by role)
# ------------------------------
def render_dashboard_for(user: Employee):

    if user["role"] == Role.USER.value:
        render_user_dashboard(user)    
    else:
        render_admin_dashboard()

# ------------------------------
# Auth Flow
# ------------------------------
if st.session_state["authentication_status"]:
    st.sidebar.success(f"Welcome {st.session_state['name']}")

    # Get current user info from credentials
    if credentials and "usernames" in credentials and st.session_state["username"] in credentials["usernames"]:
        user_info = credentials["usernames"][st.session_state["username"]]
    else:
        st.error("User credentials not found. Please contact the administrator.")
        st.stop()

    # Save into session_state for reuse
    st.session_state["employee_id"] = user_info.get("employee_id")
    st.session_state["role"] = user_info.get("role")
    st.session_state["user_showroom_id"] = user_info.get("showroom_id")

    # Sidebar profile info
    with st.sidebar:
        with st.container(border=True, gap=None):
            st.write(f"**Name** : {user_info['name']}")
            st.write(f"**Username** : {st.session_state['username']}")
            st.write(f"**Role** : {user_info['role']}")

        # if st.button("Logout", use_container_width=True):
        authenticator.logout()
            # st.rerun()

    # Render dashboards depending on role
    render_dashboard_for(user_info)

    # ----- Panels ---------
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Complaint Form", use_container_width=True):
            st.switch_page("pages/1_Complaint_Form.py")
    with col2:
        if st.button("Dashboard", use_container_width=True):
            st.switch_page("pages/2_Dashboard.py")
    with col3:
        if user_info["role"] == "admin":
            if st.button("Admin Panel", use_container_width=True):
                st.switch_page("pages/3_Admin_Panel.py")
        else:
            st.info("Admin Panel (Restricted)", icon="🔒")
            st.markdown("""
            <style>
            div[data-testid="stAlertContainer"]:last-of-type {
                min-height: 40px !important;
                height: 40px !important;
                display: flex;
                align-items: center;
                text-align: center;
                padding: 5px !important;
            }
            </style>
            """, unsafe_allow_html=True)

    st.markdown("---")

elif st.session_state["authentication_status"] is False:
    st.error("❌ Invalid Username/Password")

elif st.session_state["authentication_status"] is None:
    col1,col2,col3 = st.columns([1,2,1])
    with col2:
        st.warning("Please enter your credentials")