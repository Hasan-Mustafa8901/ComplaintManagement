# complaint_form/review_page.py
import streamlit as st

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
    </style>
    """, unsafe_allow_html=True)

    # ------------ Dealership Details ----------
    st.markdown(f"""
    <div class="card">
        <h3>Dealership Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div>
                <p><b>Complainant Dealership:</b> {st.session_state.get('complainant_dealership','')}</p>
                <p><b>Complainee Dealership:</b> {st.session_state.get('complainant_showroom','')}</p>
            </div>
            <div>
                <p><b>Complainant Showroom:</b> {st.session_state.get('complainee_dealership','')}</p>
                <p><b>Complainee Showroom:</b> {st.session_state.get('complainee_showroom','')}</p>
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
            <div>
                <p><b>Customer Name:</b> {customer_data.get('customer_name','')}</p>
                <p><b>Aadhar:</b> {customer_data.get('aadhar','')}</p>
                <p><b>PAN:</b> {customer_data.get('pan','')}</p>
                <p><b>Address:</b> {customer_data.get('address','')}</p>
            </div>
            <div>
                <p><b>Relative Name:</b> {customer_data.get('relative_name','')}</p>
                <p><b>Contact Number:</b> {customer_data.get('contact_no','')}</p>
                <p><b>Date of Birth:</b> {customer_data.get('dob','')}</p>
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
            <div>
                <p><b>Customer Name:</b> {quotation_data.get('customer_name','')}</p>
                <p><b>Quotation Number:</b> {quotation_data.get('quotation_no','')}</p>
                <p><b>Ex-Showroom Price:</b> {quotation_data.get('x_showroom_price','')}</p>
                <p><b>Ins:</b> {quotation_data.get('ins','')}</p>
                <p><b>Total Offered Price:</b> {quotation_data.get('total_offered_price','')}</p>
                <p><b>Net Offered Price:</b> {quotation_data.get('net_offered_price','')}</p>
            </div>
            <div>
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
    st.markdown(f"""
    <div class="card">
        <h3>Booking Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div>
                <p><b>Booking File Number:</b> {booking_data.get('booking_file_no','')}</p>
                <p><b>Receipt Number:</b> {booking_data.get('receipt_no','')}</p>
                <p><b>Booking Amount:</b> {booking_data.get('booking_amt','')}</p>
                <p><b>Mode of Payment:</b> {booking_data.get('moode_of_payment','')}</p>
            </div>
            <div>
                <p><b>Booking Date:</b> {booking_data.get('booking_date','')}</p>
                <p><b>Instrument Date:</b> {booking_data.get('instrument_date','')}</p>
                <p><b>Instrument Number:</b> {booking_data.get('instrument_no','')}</p>
                <p><b>Bank Name:</b> {booking_data.get('bank_name','')}</p>
    </div>
    """, unsafe_allow_html=True)

    # ----- Vehicle Details -------
    vehicle_data = st.session_state.get('vehicle_details',{})
    st.markdown(f"""
    <div class="card">
        <h3>Booking Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div>
                <p><b>Model Name:</b> {vehicle_data.get('model_name','')}</p>
                <p><b>Variant:</b> {vehicle_data.get('variant','')}</p>
            </div>
            <div>
                <p><b>Color:</b> {vehicle_data.get('color','')}</p>
                <p><b>Offered Price:</b> {vehicle_data.get('offered_price','')}</p>
    </div>
    """, unsafe_allow_html=True)

    # ---- Remarks ------
    remarks = st.session_state.get('remarks_page',{})
    st.markdown(f"""
    <div class="card">
        <h3>Remarks</h3>
        <div style="display: flex; justify-content: space-between;">
            <div>
                <p><b>Remarks by Complainant:</b> {remarks.get('remarks_by_complainant','')}</p>
                <p><b>Remarks by AA at Complainant:</b> {remarks.get('aa_name','')}</p>
            </div>
            <div>
                <p><b>AA Name at Complainee:</b> {remarks.get('remarks_by_aa','')}</p>   
    </div>
    """, unsafe_allow_html=True)
    # --- Final Submit Button ---
    if st.button("✅ Submit Complaint", use_container_width=True):
        st.success("Your complaint has been submitted!")
        # 🚀 Hook into DB / API call here

