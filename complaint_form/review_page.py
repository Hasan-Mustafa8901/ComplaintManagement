## 
##      THIS PAGE MIGHT REQUIRE REFACTORING 
##      IF WE DECOUPLE THE FRONTEND FROM THE BACKEND.
##
# complaint_form/review_page.py
import streamlit as st
from services.db.database import SessionLocal
from services.db import models,crud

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
    dealer_data = st.session_state.get('dealer_showroom_detail',{})
    st.markdown(f"""
    <div class="card">
        <h3>Dealership Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div>
                <p><b>Complainant Dealership:</b> {dealer_data.get('complainant_dealership','')}</p>
                <p><b>Complainee Dealership:</b> {dealer_data.get('complainant_showroom','')}</p>
            </div>
            <div>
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
            <div>
                <p><b>Customer Name:</b> {customer_data.get('customer_name','')}</p>
                <p><b>Aadhar:</b> {customer_data.get('aadhar','')}</p>
                <p><b>PAN:</b> {customer_data.get('pan','')}</p>
                <p><b>Address:</b> {customer_data.get('address','')}</p>
            </div>
            <div>
                <p><b>Relative Name:</b> {customer_data.get('relative_name','')}</p>
                <p><b>Contact Number:</b> {customer_data.get('contact_number','')}</p>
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
                <p><b>Quotation Number:</b> {quotation_data.get('quotation_number','')}</p>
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
                <p><b>Booking File Number:</b> {booking_data.get('booking_file_number','')}</p>
                <p><b>Receipt Number:</b> {booking_data.get('receipt_number','')}</p>
                <p><b>Booking Amount:</b> {booking_data.get('booking_amt','')}</p>
                <p><b>Mode of Payment:</b> {booking_data.get('mode_of_payment','')}</p>
            </div>
            <div>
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
        if save_complaint():
            st.success("Your complaint has been submitted!")

def save_complaint():
    session = SessionLocal()

    try:
        # --- Customer ---
        c = st.session_state["customer_details"]
        customer = models.Customer(
            customer_name=c["customer_name"],
            relative_name=c["relative_name"],
            aadhar=c["aadhar"],
            pan=c["pan"],
            contact_number=c["contact_number"],
            date_of_birth=c["dob"],
            address=c["address"],
        )
        session.add(customer)
        session.flush()  # assigns customer_id

        # --- Vehicle ---
        v = st.session_state["vehicle_details"]
        if v:
            vehicle = models.Vehicle(
                model_name=v["model_name"],
                variant=v["variant"],
                color=v["color"],
                offered_price=v["offered_price"],
            )
            session.add(vehicle)
            session.flush()
            vehicle_id = vehicle.vehicle_id
        else:
            vehicle_id=None

        # --- Quotation ---
        q = st.session_state["quotation_details"]
        quotation = models.Quotation(
            quotation_date=q["quotation_date"],
            quotation_number=q["quotation_number"],
            road_tax=q["road_tax"],
            ex_showroom_price=q["x_showroom_price"],
            tcs=q["tcs"],
            ins=q["ins"],
            acc=q["acc"],
            total_offered_price=q["total_offered_price"],
            net_offered_price=q["net_offered_price"],
            discount=q["discount"],
        )
        session.add(quotation)
        session.flush()

        # --- Booking ---
        b = st.session_state["booking_details"]
        booking = models.Booking(
            booking_file_number=b["booking_file_number"],
            booking_date=b["booking_date"],
            receipt_number=b["receipt_number"],
            instrument_number=b["instrument_number"],
            mode_of_payment=b["mode_of_payment"],
            bank_name=b["bank_name"],
            customer_id = customer.customer_id
        )
        session.add(booking)
        session.flush()

        # --- Remark ---
        r = st.session_state["remarks_page"]
        remark = models.Remark(
            remark_id=f"R-{customer.customer_id}",  # could be auto-increment if you prefer
            remarks_complainant=r["remarks_by_complainant"],
            remarks_complainant_aa=r["aa_name"],
            aa_complainee=r["remarks_by_aa"],
        )
        session.add(remark)
        session.flush()

        # --- Complaint ---
        d = st.session_state["dealer_showroom_details"]
        complainant_dealership_id = crud.get_dealership_id_by_name(session,d['complainant_dealership'])
        complainee_dealership_id = crud.get_dealership_id_by_name(session,d['complainee_dealership'])
        complainant_showroom_id = crud.get_showroom_id_by_name(session,d['complainant_showroom'], complainant_dealership_id)
        complainee_showroom_id = crud.get_showroom_id_by_name(session,d['complainee_showroom'],complainee_dealership_id)
        complaint = models.Complaint(
            complainant_dealership_id= complainant_dealership_id,   # lookup from Dealership by name
            complainant_showroom_id= complainant_showroom_id,     # lookup from Showroom by name
            complainee_dealership_id= complainee_dealership_id,
            complainee_showroom_id=complainee_showroom_id,
            customer_id=customer.customer_id,
            vehicle_id=vehicle.vehicle_id,
            quotation_id=quotation.quotation_id,
            booking_id=booking.booking_id,
            remark_id=remark.remark_id,
            filed_by=st.session_state["user_id"]
        )
        code, serial = crud.generate_complaint_code(session, complaint)
        complaint.complaint_code = code
        session.add(complaint)

        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error saving complaint: {e}")
        return False
    finally:
        st.rerun()
        session.close()

