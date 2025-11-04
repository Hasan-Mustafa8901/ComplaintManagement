import streamlit as st
from datetime import datetime

def show():

    st.markdown("""
                <style>
                [data-testid="stTextInput"] label {
                    font-size: 30px; /* Adjust percentage as needed */
                }
                </style>
                """, unsafe_allow_html=True)
    st.header("Booking Details")

    col1,col2 = st.columns(2)

    with col1:
        booking_file_number = st.text_input("Booking File Number", placeholder="Enter Booking File Number")
        receipt_number = st.text_input("Receipt Number", placeholder="Enter Receipt Number")
        booking_amt = st.number_input("Booking Amount", placeholder="Enter Booking Amount", step=1000.00)
        mode_of_payment = st.text_input("Mode Of Payment", placeholder="Enter Payment Method")
        st.markdown("<div style='height:5px;'></div>",unsafe_allow_html=True)
        verified = st.checkbox("**Booking Verified By Audit Assistant**",width="stretch")
    
    with col2:
        booking_date = st.date_input("Booking Date",format="DD/MM/YYYY",max_value=datetime.now())
        instrument_date = st.date_input("Instrument Date",format="DD/MM/YYYY",max_value=datetime.now())
        instrument_number = st.text_input("Instrument Number", placeholder="Enter Intrument Number")
        bank_name = st.text_input("Bank Name", placeholder="Enter Bank Name")
    
    st.markdown("---")
    
    _ ,colSubmit = st.columns([2,1])
    with colSubmit:
        if st.button("Save",use_container_width=True):
            st.session_state["booking_details"] = {
                "booking_file_number": booking_file_number,
                "booking_date":booking_date,
                "booking_amt":booking_amt, 
                "receipt_number" :receipt_number,
                "mode_of_payment" : mode_of_payment,
                "instrument_date" : instrument_date,
                "instrument_number" : instrument_number,
                "bank_name":bank_name,
                "verified" : verified
            }
            st.success("Entries Recorded...")

    