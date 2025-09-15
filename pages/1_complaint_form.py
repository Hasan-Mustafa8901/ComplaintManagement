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
from utils.page_guard import require_login

# # --- Header ---
st.set_page_config(page_title="Form",page_icon="📃",layout="wide")
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 0.9rem !important;  /* reduce from default ~6rem */
}
</style>
""", unsafe_allow_html=True)

user =  require_login()  # any logged-in user can access
render_header(username=str(user.name))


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
# st.sidebar.write(user)

# if "form_page" not in st.session_state:
#     st.session_state["form_page"] = "Dealership Details"

# pages[st.session_state['form_page']]()
