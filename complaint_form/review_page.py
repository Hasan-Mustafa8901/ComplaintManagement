## 
##      THIS PAGE MIGHT REQUIRE REFACTORING 
##      IF WE DECOUPLE THE FRONTEND FROM THE BACKEND.
##
# complaint_form/review_page.py
import streamlit as st
from services.db.submissions import save_complaint
import time

def show():
    st.title("Review Your Submission")

    # Card CSS (only once in your app)
    st.markdown("""
    <style>
    .card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0px 4px 8px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        border: 1px solid #ddd;
    }
    .card h3 {
        margin-top: 0;
        color: #333333;
    }
    .card p {
        margin: 5px 0;
        font-size: 16px;
    }
    .firstCol{
        display:flex:
        flex-direction:column;
        width: 50%;
    }
    .secondCol{
        display:flex:
        flex-direction:column;
        width: 50%;
    }
        .remarks-grid-container {
        display: grid; 
        grid-template-columns: 1fr 1fr; 
        grid-template-rows: auto auto; 
        gap: 20px; 
    }
    .remarks-col {
        min-height: 100px; 
    }
    .date-of-complaint p {
        text-align: right; 
    }
    </style>
    """, unsafe_allow_html=True)

    # ------------ Dealership Details ----------
    dealer_data = st.session_state.get('dealer_showroom_details',{})
    st.markdown(f"""
    <div class="card">
        <h3>Dealership Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Complainant Dealership:</b> {dealer_data.get('complainant_dealership','')}</p>
                <p><b>Complainee Dealership:</b> {dealer_data.get('complainant_showroom','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Complainant Showroom:</b> {dealer_data.get('complainee_dealership','')}</p>
                <p><b>Complainee Showroom:</b> {dealer_data.get('complainee_showroom','')}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    # --- Customer Details ---
    customer_data = st.session_state.get("customer_details",{})
    st.markdown(f"""
    <div class="card">
        <h3>Customer Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Customer Name:</b> {customer_data.get('customer_name','')}</p>
                <p><b>Aadhar:</b> {customer_data.get('aadhar','')}</p>
                <p><b>PAN:</b> {customer_data.get('pan','')}</p>
                <p><b>Address:</b> {customer_data.get('address','')}</p>
                <p><b>City:</b> {customer_data.get('city','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Relative Name:</b> {customer_data.get('relative_name','')}</p>
                <p><b>Contact Number:</b> {customer_data.get('contact_number','')}</p>
                <p><b>Date of Birth:</b> {customer_data.get('dob','')}</p>
                <p><b>PIN Code:</b> {customer_data.get('pin','')}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Quotation Details ---
    quotation_data = st.session_state.get('quotation_details',{})
    st.markdown(f"""
    <div class="card">
        <h3>Quotation Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Customer Name:</b> {quotation_data.get('customer_name','')}</p>
                <p><b>Quotation Number:</b> {quotation_data.get('quotation_number','')}</p>
                <p><b>Ex-Showroom Price:</b> {quotation_data.get('x_showroom_price','')}</p>
                <p><b>Ins:</b> {quotation_data.get('ins','')}</p>
                <p><b>Total Offered Price:</b> {quotation_data.get('total_offered_price','')}</p>
                <p><b>Net Offered Price:</b> {quotation_data.get('net_offered_price','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Quotation Date:</b> {quotation_data.get('quotation_date','')}</p>
                <p><b>Regn. & Road Tax:</b> {quotation_data.get('road_tax','')}</p>
                <p><b>TCS:</b> {quotation_data.get('tcs','')}</p>
                <p><b>Acc.:</b> {quotation_data.get('acc','')}</p>
                <p><b>Discount:</b> {quotation_data.get('discount','')}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Booking Details ---
    booking_data = st.session_state.get('booking_details',{})
    if booking_data.get('verified'):
        verified = "✅"
    else:
        verified = "❌"
    st.markdown(f"""
    <div class="card">
        <h3>Booking Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Verified by Audit Assistant:</b> {verified}</p>
                <p><b>Booking File Number:</b> {booking_data.get('booking_file_number','')}</p>
                <p><b>Receipt Number:</b> {booking_data.get('receipt_number','')}</p>
                <p><b>Booking Amount:</b> {booking_data.get('booking_amt','')}</p>
                <p><b>Mode of Payment:</b> {booking_data.get('mode_of_payment','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Booking Date:</b> {booking_data.get('booking_date','')}</p>
                <p><b>Instrument Date:</b> {booking_data.get('instrument_date','')}</p>
                <p><b>Instrument Number:</b> {booking_data.get('instrument_number','')}</p>
                <p><b>Bank Name:</b> {booking_data.get('bank_name','')}</p>
    </div>
    """, unsafe_allow_html=True)

    # ----- Vehicle Details -------
    vehicle_data = st.session_state.get('vehicle_details',{})
    st.markdown(f"""
    <div class="card">
        <h3>Vehicle Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Model Name:</b> {vehicle_data.get('model_name','')}</p>
                <p><b>Variant:</b> {vehicle_data.get('variant','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Color:</b> {vehicle_data.get('color','')}</p>
                <p><b>Offered Price:</b> {vehicle_data.get('offered_price','')}</p>
            </div>
    """, unsafe_allow_html=True)

    # ---- Remarks ------
    remarks = st.session_state.get('remarks_page',{})
    date_of_complaint = remarks.get('complaint_raised_date','')
    if date_of_complaint:
        date_of_complaint = date_of_complaint.strftime("%d-%m-%Y")
    else:
        date_of_complaint = ""
    st.markdown(f"""
    <div class="card">
        <h3>Remarks</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Remarks by Complainant:</b> {remarks.get('remarks_by_complainant','')}</p>
                <p><b>Audit Assistant Name at Complainee:</b> {remarks.get('aa_name','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Remarks by Audit Assistant at Complainant:</b> {remarks.get('remarks_by_aa','')}</p>   
                <p><b>Date of Complaint:</b> {date_of_complaint}</p>   
    </div>
    """, unsafe_allow_html=True)

    # --- Final Submit Button ---
    if st.button("✅ Submit Complaint", use_container_width=True):
        success, error = save_complaint(dict(st.session_state))
        if success:
            st.success("Your complaint has been submitted!")
            # st.session_state = None
            time.sleep(5)
            st.rerun()
        else:
            st.error(f"Submission Blocked: {error}",icon="🚫")
            time.sleep(5)
            st.rerun()