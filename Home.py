# # Home.py (Landing Page + Login Form)
import streamlit as st
from services.ui.header import render_header
from utils.authentication import login_user, logout_user, get_current_user
import time
from datetime import datetime

# --- HEADER ---
render_header(username=st.session_state.get("name",""))

# --- CHECK IF USER IS LOGGED IN ---
user = get_current_user()

if not user:
    # Show login form
    with st.form("login_form",clear_on_submit=True):
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
    if submit:
        if login_user(username, password):
            st.success("✅ Login successful!")
            time.sleep(1)
            st.rerun()
        else:
            st.error("❌ Invalid username or password")
            time.sleep(2)

else:
    # Logged-in landing page
    st.sidebar.success(f"Welcome {user.name} ({user.role.value})")

    if st.sidebar.button("Logout"):
        logout_user()
        st.rerun()

    # --- Main content ---
    st.set_page_config(
        page_title="Complaint Management System",
        page_icon="📃",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.markdown(
        """
        <h1 style="text-align:center; color:black; font-family: Serif;">
            📄 Complaint Management System
        </h1>
        <p style="text-align:center; color:gray; font-size:16px;">
            Streamline complaint handling across dealerships and showrooms
        </p>
        """,
        unsafe_allow_html=True
    )
    st.markdown("---")

    # 🎨 CSS for buttons
    st.markdown("""
    <style>
    .stButton > button {
        margin: 10px;
        height: 200px; 
        width: 100%;
        border: 1px solid;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .stButton > button p {
        font-size: 30px !important;
        margin: 0;
    }
    </style>
    """, unsafe_allow_html=True)

    # Panels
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
            st.info("🔒 Admin Panel (restricted)")

    st.markdown("---")
