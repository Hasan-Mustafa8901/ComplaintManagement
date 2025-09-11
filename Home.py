# # Home.py (Landing Page + Login Form)
import streamlit as st
from services.ui.header import render_header
from utils.authentication import login_user, logout_user, get_current_user
import time
from datetime import datetime
import pandas as pd
import altair as alt
from streamlit_option_menu import option_menu  
from services.db import crud 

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
            time.sleep(1)

else:
    # Logged-in landing page
    st.sidebar.success(f"Welcome {user.name} ({user.role.value})")
    st.sidebar.markdown("<div class='stButton logout-btn'>",unsafe_allow_html=True)
    if st.sidebar.button("Logout",use_container_width=True):
        logout_user()
        st.sidebar.markdown("</div>",unsafe_allow_html=True)
        st.rerun()

    with st.sidebar:
        st.empty()
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {user.name}")
            st.write(f"**Username** : {user.username}")
            st.write(f"**Role** : {user.role.value}")
#     # --- Main content ---
    st.set_page_config(
             page_title="Complaint Management System",
             page_icon="📃",
             layout="wide",
             initial_sidebar_state="expanded"
         )

# ------------------------------------
# Dashboard UI
# ------------------------------------

    showroom_name = "BR-SHN"
    metrics = crud.get_complaints_per_status(showroom_name)
    against = crud.get_complaints_against(showroom_name)
    filed = crud.get_complaints_filed(showroom_name)
    # ----- Top Metrics -------
    col1,col2,col3,col4,col5,col6 = st.columns(6)
    col1.metric("**Total Complaints**", metrics["total"],border=True)
    col2.metric("**Escalted**", metrics["escalated"],border=True)
    col3.metric("**Resolved**", metrics["resolved"],border=True)
    col4.metric("**Unresolved**",metrics["unresolved"],border=True)
    col5.metric("**Pending with Complainee**", metrics["pending_complainee"],border=True) 
    col6.metric("**Pending with Complainee Station Team**", metrics["pending_team"],help="Pending with Complainee Station Team",border=True) 
    # ------- Complaints table -------
    comp_against_me, comp_filed = st.columns(2)
    with comp_against_me:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint against {showroom_name}")
        df_against=pd.DataFrame(against)
        st.dataframe(df_against,hide_index=True)
    with comp_filed:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint filed by {showroom_name}")
        df_filed = pd.DataFrame(filed)
        st.dataframe(df_filed,hide_index=True)
        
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