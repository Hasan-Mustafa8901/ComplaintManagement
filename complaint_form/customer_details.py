import streamlit as st
from datetime import datetime

def show():
    # st.set_page_config(page_title='Customer Details', layout='wide')

    # --- Form Card Layout ---
    st.markdown(
        """
        <div>
            <h3>Customer Details</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1,col2 = st.columns(2)

    with col1:
        customer_name = st.text_input("Customer Name", placeholder="Enter Customer Name")
        aadhar = st.text_input("Aadhar", placeholder="Enter Aadhar Number")
        pan = st.text_input("PAN ", placeholder="Enter PAN Number")
        address = st.text_area("Address",placeholder="Enter Customer Addresss")
    with col2:
        relative_name = st.text_input("Relative Name", placeholder="Enter Relative Number")
        contact_no = st.text_input("Contact Number", placeholder="Enter Contact Number")
        dob = st.date_input("Date of Birth", format="DD/MM/YYYY",max_value=datetime.now(), min_value= datetime(1900, 1, 1, 0, 0, 0))
    
    # Navigation Button
    col_prev, col_next = st.columns([3, 1])
    with col_next:
        if st.button("Continue", use_container_width=True):
            # st.session_state["form_page"] = "customer_details"
            st.success("Moving to next page...")  