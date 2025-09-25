##
##      THIS PAGE MIGHT NEED TO REFACTORED 
##      IF WE DECOUPLE THE FRONTEND FROM BACKEND
##
## Home.py (Landing Page + Login Form)
import streamlit as st
from services.ui.header import render_header
from services.ui.dashboards import render_user_dashboard,render_admin_dashboard
from utils.authentication import login_user, logout_user, get_current_user
import time
from datetime import datetime
from services.db import crud 
from services.db.models import Role,Employee
# --- Main content ---
st.set_page_config(
             page_title="Complaint Management System",
             page_icon="📃",
             layout="wide",
             initial_sidebar_state="expanded"
         )

# --- HEADER ---
render_header(username=st.session_state.get("name",""))
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 1.5rem !important;  /* reduce from default ~6rem */
}
</style>
""", unsafe_allow_html=True)

# ------------------------------------
#            Dashboard UI 
#    is rendered based on user role
# ------------------------------------

def render_dashboard_for(user):
    if user.role == Role.USER:
        render_user_dashboard(user)
    else:
        render_admin_dashboard()

# --- CHECK IF USER IS LOGGED IN ---
user: Employee = get_current_user()
# ----------------------------------
#           Authentication
# ----------------------------------
if not user:
    # Show login form
    with st.form("login_form",clear_on_submit=True):
        print("1.",st.session_state)
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        print("2.",st.session_state)
    if submit:
        if login_user(username, password):
            st.success("✅ Login successful!")
            time.sleep(1)
            st.rerun()
        else:
            st.error("❌ Invalid username or password")
            time.sleep(1)

else:
    # Logged-in landing page
    st.sidebar.success(f"Welcome {user.name} ({user.role.value})")
    if st.sidebar.button("Logout",use_container_width=True):
        logout_user()
        st.rerun()

    with st.sidebar:
        st.empty()
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {user.name}")
            st.write(f"**Username** : {user.username}")
            st.write(f"**Role** : {user.role.value}")
    render_dashboard_for(user)


    # ----- Panels -----------
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Complaint Form", use_container_width=True):
            st.switch_page("pages/1_complaint_form.py")
    with col2:
        if st.button("Dashboard", use_container_width=True):
            st.switch_page("pages/2_dashboard.py")
    with col3:
        if user.role.value == "admin":
            if st.button("Admin Panel", use_container_width=True):
                st.switch_page("pages/3_admin_panel.py")
        else:
            st.info("Admin Panel (Restricted)",icon="🔒")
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