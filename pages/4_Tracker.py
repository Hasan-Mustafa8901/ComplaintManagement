import streamlit as st
from services.ui.header import render_header
import time


st.set_page_config(page_title="Complaints Tracker",page_icon="🔍",layout="wide")

# user= require_login(role=models.Role.ADMIN)  # any logged-in user can access
# ---- Rendering header --------
render_header()
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 0.9rem !important;  /* reduce from default ~6rem */
}
</style>
""", unsafe_allow_html=True)
# -------------------------------   
st.image(r"C:\Users\hasan\DataScience\Work\ComplaintManagement\assets\work-in-progress.png")
