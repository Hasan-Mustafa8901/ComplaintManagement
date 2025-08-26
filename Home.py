# Home.py
import streamlit as st

st.set_page_config(page_title="Complaint Management System", layout="wide")
# --- Header ---
st.markdown(
    """
    <h1 style="text-align:center; color:black; font-family: Arial;">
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
/* Complaint Form button */
.stButton > button {
    height: 200px; 
    font-size: 30px;
    border: 2px solid;
    border-radius: 20px;
}

/* Dashboard button */
.stButton > button{
    height: 200px;        
    font-size: 30px;
    border: 2px solid;
    border-radius: 20px;
}

/* Admin Panel button */
.stButton > button{
    height: 200px;        
    font-size: 30px;
    border: 2px solid;
    border-radius: 20px;
            
}
/* Target the <p> inside the button for font size */
.stButton > button > p{
    font-size: 30px;
    font-weight: 700;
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


