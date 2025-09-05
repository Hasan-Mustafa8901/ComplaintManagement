# Home.py
import streamlit as st
from services.ui.header import render_header
st.set_page_config(page_title="Complaint Management System",page_icon="📃", layout="wide",
                   initial_sidebar_state="expanded")
# --- Header ---
# inject_header_css()
render_header(username='Hasan')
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

# 🎨 CSS only for these three buttons
st.markdown("""
<style>
/* Style all buttons */
.stButton > button {
    margin: 10px;
    height: 200px; 
    width: 100%;
    border: 1px solid;
    border-radius: 20px;
    display: flex;
    align-items: center;   /* center vertically */
    justify-content: center; /* center horizontally */
}

/* Style the text inside buttons */
.stButton > button p {
    font-size: 30px !important; 
    margin: 0;
}
</style>
""", unsafe_allow_html=True)

# Header bar
# st.header("Complaint Management System")

# 3 Panels (Complaint Form, Dashboard, Admin Panel)
col1, col2, col3 = st.columns([1,1,1])

with col1:
    if st.button("\nComplaint Form\n", use_container_width = True):
        st.switch_page('pages/1_complaint_form.py')
with col2:
    if st.button("Dashboard", use_container_width=True):
        st.switch_page("pages/2_dashboard.py")

with col3:
    if st.button("Admin Panel",use_container_width=True):
        st.switch_page("pages/3_admin_panel.py")

st.markdown("---")


