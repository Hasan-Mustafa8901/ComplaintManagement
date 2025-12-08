import streamlit as st
from services.db import query
from services.db.query import get_entire_complaint_data
from services.db.models import Employee
import pandas as pd
import time

def render_user_dashboard(user: Employee):
    '''This method renders landing page for USER.'''
    showroom_name = query.get_showroom_name_by_id(st.session_state["user_showroom_id"])
    showroom_name= str(showroom_name)
    showroom_metrics = query.complaint_metrics_for_showroom(showroom_name)

    against = query.get_complaints_against(showroom_name)
    df_against=pd.DataFrame(against)

    if "Status" in df_against.columns:
        df_against["Status"] = df_against["Status"].apply(lambda x: x.value if hasattr(x, "value") else str(x))
    else:
        df_against["Status"]=None

    filed = query.get_complaints_filed(showroom_name)
    df_filed = pd.DataFrame(filed)

    if "Status" in df_filed.columns:
        df_filed["Status"] = df_filed["Status"].apply(lambda x: x.value if hasattr(x, "value") else str(x))
    else:
        df_filed["Status"] = None

    # ------ Metrics for users -------
    col1,col2,col3,col4,col5 = st.columns(5)
    
    col1.metric(f"**Complaints Raised by {showroom_name}**",
                showroom_metrics["filed_this_month"],
                help=f"Total complaints raised by {showroom_name} (this month)",
                border=True)
    col2.metric(f"**Complaints Against {showroom_name}**",
                showroom_metrics["against_this_month"],
                help=f"Total complaints against {showroom_name} (this month)",
                border=True)
    col3.metric("**Total Resolved Complaints**",
                showroom_metrics["resolved_this_month"],
                help=f"Complaints against {showroom_name} that got resolved (this month)",
                border=True)
    col4.metric(f"**Active Complaints Raised by {showroom_name}**",
                showroom_metrics["filed_active"],
                help=f"Complaints raised by {showroom_name} (that are NOT resolved)",
                border=True)
    col5.metric(f"**Active Complaints Against {showroom_name}**",
                showroom_metrics["against_active"],
                help=f"Compliants Against {showroom_name} (that are NOT resolved)",
                border=True)

    # ------- Complaints table -------
    comp_against_me, comp_filed = st.columns(2)
    with comp_against_me:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint against {showroom_name}")
        if df_against.empty:
            st.info(f"No complaints found against {showroom_name}.", icon="ℹ️")  
        else:
            st.dataframe(df_against,row_height=40,hide_index=True)
    with comp_filed:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint Raised by {showroom_name}")
        if df_filed.empty:
            st.info(f"No complaints raised by {showroom_name}.", icon="ℹ️")  
        else:
            st.dataframe(df_filed,row_height=40,hide_index=True)
    # ------ Complainee Remarks --------
    colIn,colBut = st.columns([2,1])
    with colIn:
        complainee_remark=st.text_area("**Remarks**",placeholder="Enter your remarks on the complaint",height="stretch")

    complaint_codes = None
    with colBut:
        if "Complaint ID" in df_against.columns and not df_against.empty:
            complaint_codes = df_against["Complaint ID"]
            selected_code = st.selectbox("Select Complaint ID", complaint_codes)
            if st.button("Submit Your Remarks", use_container_width=True,
                         disabled=st.session_state.get("submitted",False)):
                success = query.submit_remarks(remark=complainee_remark,code=selected_code,
                                              submitted_by="complainee",complainee_name=str(st.session_state["name"]))
                if success:
                    st.session_state["submitted"]=True
                    st.success("Remark Recorded.")
                else:
                    st.error("Failed to record remark.")

        else:
            st.markdown("<div style='height:28px;'></div>",unsafe_allow_html=True)
            st.info(f"No complaints found against {showroom_name}.", icon="ℹ️")

    col_code, col_review = st.columns([1,4])
    with col_code:
        options = [] if complaint_codes is None else complaint_codes.tolist()
        selected_code = st.selectbox("Select Complaint ID", options, key="complaint-code")
    
    with col_review:
        st.markdown("<div style='height:28px;'></div>",unsafe_allow_html=True)
        with st.container(border=True):
            if selected_code:
                render_complaint_form([selected_code])
            else:
                st.info("No Complaints Selected")

def render_admin_dashboard(): 
    '''This method renders landing page for the Admin.'''
    metrics = query.get_complaints_per_status()
    # ----- Top Metrics -------
    col01,col02,col03,col04,col05,col06 = st.columns(6)

    col01.metric("**Total Complaints**",
                 metrics["total"],
                 border=True,
                 help="Total Complaints Raised This Month")
    col02.metric("**Escalated**",
                 metrics["escalated"],
                 border=True)
    col03.metric("**Resolved**",
                 metrics["resolved"],
                 border=True)
    col04.metric("**Unresolved**",
                 metrics["unresolved"],
                 border=True)
    col05.metric("**Pending(Complainee)**",
                 metrics["pending_complainee"],
                 border=True,
                 help="Pending with Complainee") 
    col06.metric("**Pending(Complainee Station Team)**",
                 metrics["pending_team"],
                 help="Pending with Complainee Station Team",
                 border=True) 
    
    col11,_,_ = st.columns(3)

    with col11:
        comps_per_user= query.number_of_complaints_per_aa()
        df_comps_per_user=pd.DataFrame(comps_per_user)
        st.dataframe(df_comps_per_user,row_height=40,hide_index=True)

def render_complaint_form(selected_code: list[str]):

    complaint_data = get_entire_complaint_data(selected_code)[0]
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
    </style>
    """, unsafe_allow_html=True)

    # ------------ Dealership Details ----------
    st.markdown(f"""
    <div class="card">
        <h3>Dealership Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Complainant Dealership:</b> {complaint_data.get('Complainant Dealer','')}</p>
                <p><b>Complainant Showroom:</b> {complaint_data.get('Complainant Showroom','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Complainee Dealership:</b> {complaint_data.get('Complainee Dealership','')}</p>
                <p><b>Complainee Showroom:</b> {complaint_data.get('Complainee Showroom','')}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    # --- Customer Details ---
    
    st.markdown(f"""
    <div class="card">
        <h3>Customer Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Customer Name:</b> {complaint_data.get('Customer Name','')}</p>
                <p><b>Aadhar:</b> {complaint_data.get('Aadhaar','')}</p>
                <p><b>PAN:</b> {complaint_data.get('PAN','')}</p>
                <p><b>Address:</b> {complaint_data.get('Address','')}</p>
                <p><b>City:</b> {complaint_data.get('City','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Relative Name:</b> {complaint_data.get('Relative Name','')}</p>
                <p><b>Contact Number:</b> {complaint_data.get('Contact Number','')}</p>
                <p><b>Date of Birth:</b> {complaint_data.get('DOB','')}</p>
                <p><b>PIN Code:</b> {complaint_data.get('PIN','')}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Quotation Details ---
    
    st.markdown(f"""
    <div class="card">
        <h3>Quotation Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Customer Name:</b> {complaint_data.get('Customer Name','')}</p>
                <p><b>Quotation Number:</b> {complaint_data.get('Quotation Number','')}</p>
                <p><b>Ex-Showroom Price:</b> {complaint_data.get('Ex Showroom Price','')}</p>
                <p><b>Ins:</b> {complaint_data.get('Ins.','')}</p>
                <p><b>Total Offered Price:</b> {complaint_data.get('Total Offered Price','')}</p>
                <p><b>Net Offered Price:</b> {complaint_data.get('Net Offered Price','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Quotation Date:</b> {complaint_data.get('Quotation Date','')}</p>
                <p><b>Regn. & Road Tax:</b> {complaint_data.get('Road Tax','')}</p>
                <p><b>TCS:</b> {complaint_data.get('TCS','')}</p>
                <p><b>Acc.:</b> {complaint_data.get('Acc.','')}</p>
                <p><b>Discount:</b> {complaint_data.get('Discount','')}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Booking Details ---

    if complaint_data.get('verified'):
        verified = "✅"
    else:
        verified = "❌"
    st.markdown(f"""
    <div class="card">
        <h3>Booking Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Verified by Audit Assistant:</b> {verified}</p>
                <p><b>Booking File Number:</b> {complaint_data.get('Booking File Number','')}</p>
                <p><b>Receipt Number:</b> {complaint_data.get('Receipt','')}</p>
                <p><b>Booking Amount:</b> {complaint_data.get('Booking Amount','')}</p>
                <p><b>Mode of Payment:</b> {complaint_data.get('Mode of Payment','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Booking Date:</b> {complaint_data.get('booking_date','')}</p>
                <p><b>Instrument Date:</b> {complaint_data.get('instrument_date','')}</p>
                <p><b>Instrument Number:</b> {complaint_data.get('instrument_number','')}</p>
                <p><b>Bank Name:</b> {complaint_data.get('bank_name','')}</p>
    </div>
    """, unsafe_allow_html=True)

    # ----- Vehicle Details -------
    
    st.markdown(f"""
    <div class="card">
        <h3>Vehicle Details</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Model Name:</b> {complaint_data.get('model_name','')}</p>
                <p><b>Variant:</b> {complaint_data.get('variant','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Color:</b> {complaint_data.get('color','')}</p>
                <p><b>Offered Price:</b> {complaint_data.get('offered_price','')}</p>
            </div>
    """, unsafe_allow_html=True)

    # ---- Remarks ------
    
    date_of_complaint = complaint_data.get('complaint_raised_date','')
    if date_of_complaint:
        date_of_complaint = date_of_complaint.strftime("%d-%m-%Y")
    else:
        date_of_complaint = ""
    st.markdown(f"""
    <div class="card">
        <h3>Remarks</h3>
        <div style="display: flex; justify-content: space-between;">
            <div class="firstCol">
                <p><b>Remarks by Complainant:</b> {complaint_data.get('Remarks by Complainant','')}</p>
                <p><b>Audit Assistant Name at Complainee:</b> {complaint_data.get('AA at Complainee','')}</p>
            </div>
            <div class="secondCol">
                <p><b>Remarks by Audit Assistant at Complainant:</b> {complaint_data.get('Remarks by AA at Complainant','')}</p>   
                <p><b>Date of Complaint:</b> {date_of_complaint}</p>
            </div>   
    </div>
    """, unsafe_allow_html=True)