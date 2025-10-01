# pages/1_complaint_form.py
import streamlit as st
from complaint_form import dealer_showroom_details
from complaint_form import customer_details
from complaint_form import quotation_details
from complaint_form import booking_details
from complaint_form import vehicle_details
from complaint_form import remarks_page
from complaint_form import review_page
from services.ui.header import render_header
from utils.session import init_auth_state   

init_auth_state()
# # --- Header ---
st.set_page_config(page_title="Form",page_icon=":material/article:",layout="wide")
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 0.9rem !important;  /* reduce from default ~6rem */
}
</style>
""", unsafe_allow_html=True)


render_header(username=st.session_state.get("name",""))

if st.session_state.get("authentication_status"):
    # Sidebar navigation
    pages = {
        "Dealership Details": dealer_showroom_details.show,
        "Customer Details": customer_details.show,
        "Quotation Details": quotation_details.show,
        "Booking Details": booking_details.show,
        "Vehicle Details": vehicle_details.show,
        "Remarks": remarks_page.show,
        "Review": review_page.show
    }

    choice = st.sidebar.radio("Navigate to:", list(pages.keys()))
    pages[choice.title()]()   # Render selected page

elif st.session_state.get("authentication_status") is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
    
elif st.session_state.get("authentication_status") is None:
    st.warning("You need to authenticate",icon="🔒")
