# # Home.py (Landing Page + Login Form)
import streamlit as st
from services.ui.header import render_header
from utils.authentication import login_user, logout_user, get_current_user
import time
from datetime import datetime
import pandas as pd
import altair as alt
from streamlit_option_menu import option_menu   

# --- HEADER ---
render_header(username=st.session_state.get("name",""))
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 0rem !important;  /* reduce from default ~6rem */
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

    # --- Main content ---
    st.set_page_config(
            page_title="Complaint Management System",
            page_icon="📃",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    # place this once (immediately after set_page_config or before rendering UI)
    # st.markdown("""
    # <style>
    # /* --- Only make main-area buttons large --- */
    # /* 'main' targets the app body; this avoids touching sidebar buttons */
    # main div.stButton > button {
    #     margin: 10px;
    #     height: 200px;
    #     width: 100%;
    #     border: 1px solid;
    #     border-radius: 20px;
    #     display: flex;
    #     align-items: center;
    #     justify-content: center;
    # }

    # /* Button label inside main area */
    # main div.stButton > button p {
    #     font-size: 30px !important;
    #     margin: 0;
    # }

    # /* --- Keep sidebar buttons normal (Logout etc) --- */
    # div[data-testid="stSidebar"] div.stButton > button {
    #     height: auto !important;
    #     width: auto !important;
    #     font-size: 14px !important;
    #     padding: 0.35rem 0.7rem !important;
    #     border-radius: 8px !important;
    # }
    # </style>
    # """, unsafe_allow_html=True)

    with st.sidebar:
        st.empty()
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {user.name}")
            st.write(f"**Username** : {user.username}")
            st.write(f"**Role** : {user.role.value}")
# st.markdown(
#         """
#         <h1 style="text-align:center; color:black;">
#             📄 Complaint Management System
#         </h1>
#         <p style="text-align:center; color:gray; font-size:16px;">
#             Streamline complaint handling across dealerships and showrooms
#         </p>
#         """,
#         unsafe_allow_html=True
#     )
# st.markdown("---")
# ------------------------------------
# Dashboard UI
# ------------------------------------

    st.header("Dashboard")

    # ----- Top Metrics -------
    col1,col2,col3,col4 = st.columns(4)
    col1.metric("**Total Complaints**", 5)
    col2.metric("**Escalted**", 2)
    col3.metric("**Resolved**", 3)
    col4.metric("**Pending**", 0) 

    # ----- Charts -------------
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Complaint Over Time")
        # Placeholder : Data Frame
        df_time = pd.DataFrame({
            "Month":["June","July","Aug"],
            "Complaints": [10,14,20]
        })
        # st.bar_chart(df_time.set_index("Month"))
        chart = (
        alt.Chart(df_time)
        .mark_bar()
        .encode(
            x=alt.X("Month", sort=None, axis=alt.Axis(labelAngle=0)),  # 👈 labelAngle=0 makes labels horizontal
            y="Complaints"
        )
        .properties(width="container", height=400)
        )

        st.altair_chart(chart, use_container_width=True)

    with col_b:
        st.subheader("Complaints by Dealership")
        # Placeholder : Data Frame
        df_deal = pd.DataFrame({
            "Dealership":["BR Hyundai","JSV Hyundai","PR Hyundai","SAS Hyundai"],
            "Complaints" : [5,8,15,3]
        })
        bar_chart = (
        alt.Chart(df_deal)
            .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)  # Rounded corners
            .encode(
                x=alt.X("Dealership", sort=None, 
                        axis=alt.Axis(labelAngle=0,
                                      labelFontSize=14,
                                      labelColor="black")),  # horizontal labels
                y="Complaints",
                color=alt.value("#247fd4"),  # Custom color
                tooltip=["Dealership", "Complaints"]  # Hover info
            )
                .properties(
                width=500,
                height=400
            )  
        ) 
        st.altair_chart(bar_chart,use_container_width=True)


        # Panels
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Complaint Form", use_container_width=True):
            st.switch_page("pages/1_complaint_form.py")
    with col2:
        if st.button("Dashboard", use_container_width=True):
            st.switch_page("pages/2_dashboard.py")
    with col3:
        # if user.role.value == "admin":
            if st.button("Admin Panel", use_container_width=True):
                st.switch_page("pages/3_admin_panel.py")
        # else:
        #     st.info("🔒 Admin Panel (restricted)")

    st.markdown("---")
