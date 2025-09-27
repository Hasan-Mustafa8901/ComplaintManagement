import streamlit as st
from services.ui.header import render_header
import time
from utils.session import init_auth_state   

init_auth_state()


st.set_page_config(page_title="Complaints Tracker",page_icon="🔍",layout="wide")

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
if st.session_state.get("authentication_status"):
    st.info("This page is underdevelopment.")

elif st.session_state.get("authentication_status") is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
elif st.session_state.get("authentication_status") is None:
    st.warning("You need to authenticate",icon="🔒")
