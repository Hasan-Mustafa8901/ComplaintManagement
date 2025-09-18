import streamlit as st
from utils.validators import is_valid_aadhar,is_valid_contact_number,is_valid_pan,is_valid_pin
from datetime import datetime

def show():
    # st.set_page_config(page_title="Customer Details", layout="wide")

    # --- Form Card Layout ---
    st.header("Customer Details")

    col1,col2 = st.columns(2)

    with col1:
        customer_name = st.text_input(":red[Customer Name *]", placeholder="Enter Customer Name")
        aadhar = st.text_input("Aadhar", placeholder="Enter Aadhar Number")
        pan = st.text_input("PAN ", placeholder="Enter PAN Number")
        address = st.text_area(":red[Address *]",placeholder="Enter Customer Addresss", 
                               height="stretch")
    with col2:
        relative_name = st.text_input("Relative Name", placeholder="Enter Relative Number")
        contact_number = st.text_input(":red[Contact Number *]", placeholder="Enter Contact Number")
        dob = st.date_input("Date of Birth", format="DD/MM/YYYY",max_value=datetime.now(), min_value= datetime(1900, 1, 1, 0, 0, 0))
        pin = st.text_input(":red[PIN Code *]",placeholder="Enter PIN code")
        city = st.text_input(":red[City *]",placeholder="Enter City")

    *colempty,colbutton = st.columns(3)
    with colbutton:
        if st.button("Save",use_container_width=True):
            if not customer_name:
                st.error("Enter a Customer Name.")
            elif not contact_number:
                st.error("Enter a Customer Contact Number.")
            elif contact_number and not is_valid_contact_number(contact_number):
                st.error("Invalid Contact Number format. Use digits only, optional "+".")
            elif not address:
                st.error("Enter Customer Address")
            elif not pin:
                st.error("Enter PIN code")
            elif pin and not is_valid_pin(pin):
                st.error("Invalid PIN format (e.g., 226001).")
            elif not city:
                st.error("Enter City")
            elif pan and not is_valid_pan(pan):
                st.error("Invalid PAN format (e.g., ABCDE1234F).")

            elif aadhar and not is_valid_aadhar(aadhar):
                st.error("Invalid Aadhar format (12 digits).")
            
            else:
                st.session_state["customer_details"] = {
                    "customer_name" : customer_name,
                    "relative_name" : relative_name,
                    "pan" : pan.upper(),
                    "aadhar" : aadhar,
                    "contact_number" : contact_number,
                    "dob" : dob,
                    "address" : address,
                    "pin":pin,
                    "city":city
                    }
                st.success("Entries Recorded...")
    colempty=None