import streamlit as st
import pandas as pd
from services.report.complaint_flash_report import ComplaintFlashReport
from io import BytesIO
from services.ui.header import render_header
from services.ui.dashboards import render_complaint_form
from utils.session import init_auth_state
from services.db.models import Role
from services.db import query

init_auth_state()

st.set_page_config(page_title="Flash Report",page_icon=":material/bolt:",layout="wide")

# --- Header ---
st.markdown("""
<style>
.block-container {
    padding-top: 0.9rem !important;
}
</style>
""", unsafe_allow_html=True)
render_header(st.session_state.get("name",""))

if st.session_state.get("authentication_status"):

    # ----- Side Bar -----
    with st.sidebar:
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {st.session_state.get("name","")}")
            st.write(f"**Username** : {st.session_state.get("username","")}")
            st.write(f"**Role** : {st.session_state.get("role","")}")

    # --- main page starts ----
    st.header("Flash Report")

    role = Role(st.session_state['role']) # Role fetching
    complaints = None
    if role == Role.USER:
        showroom_id = st.session_state["user_showroom_id"]
        showroom_name = query.get_showroom_name_by_id(showroom_id)
        complaints = query.get_complaints_against(str(showroom_name))
    elif role == Role.ADMIN:
        complaints = query.get_all_complaints_admin()

    # Add this later to filter complaints for admin
    # if role == Role.ADMIN:
    #     col1, col2 = st.columns(2)

    # with col1:
    #     dealer = st.selectbox(
    #         "Filter by Dealership",
    #         ["All"] + query.get_all_dealership_names()
    #     )

    # with col2:
    #     showroom = st.selectbox(
    #         "Filter by Showroom",
    #         ["All"] + query.get_all_showroom_names(dealer)
    #     )

    # complaints = query.filter_complaints(dealer, showroom)
    # df = pd.DataFrame(complaints)
    df =pd.DataFrame(complaints)

    complaint_code = st.dataframe(df,
                                  hide_index=True,on_select="rerun",
                                  selection_mode=["single-row"])
    selection = complaint_code.selection.rows
    selected_complaint_id = None
    if selection:
        selected_row_index = selection[0]
        selected_complaint_id = df.iloc[selected_row_index]["Complaint ID"]

        st.success(f"Selected Complaint ID: {selected_complaint_id}")

    if not selected_complaint_id:
        st.info("Please select a complaint first")
        st.stop()

    complaint_info = st.container()
    complaint_data = query.get_entire_complaint_data([selected_complaint_id])[0]
    with complaint_info:
        col1, col2 = st.columns(2)

        with col1:
            st.text_area(
                "**Remarks by Other Audit Assistants:**",
                         placeholder="Remarks...",
                         value=complaint_data["Remarks by Complainee"],
                         height="stretch",
                         key="remarks_other_aa"
            )
            st.text_area(
                "**Remarks by Complainant**",
                         placeholder="Remarks...",
                         value=complaint_data["Remarks by Complainant"],
                         height="stretch",
                         key="remarks_complaiant"
            )
            st.text_area(
                "**Remarks by Audit Assistant at Complaint showroom**",
                         placeholder="Remarks...",
                         value=complaint_data["AA at Complainee"],
                         height="stretch",
                         key='remark_complainant_aa'
            )
        with col2:
            st.text_area(
                "**Final Conclusion:**",
                placeholder="Remarks...",
                value=complaint_data["Final Conclusion by us"],
                height="stretch",
                key='final_remarks'
            )
        
        with st.expander("More Info About Complaint",expanded=False):
            if selected_complaint_id:
                render_complaint_form([selected_complaint_id])
            else:
                st.info("No Complaints Selected")
    report_gen = st.container(border=True)

    with report_gen:
        st.image(r"assets\letter_head.png",use_container_width=True)
        st.markdown(
            '''
            <div style="text-align: center;font-weight: bold;">
            <h3 style="margin: 0px;"><u>Flash Report</u></h3>
            <h4 style="margin:0px;"><u>(Complaint & Resolution Summary)</u></h4>
            </div>
            ''', unsafe_allow_html=True
        )
        _, colMain, _ =st.columns([0.25,1,0.25])
        with colMain:
            
            st.text_input(label="**Complaint No**",
                          value=complaint_data["Complaint Code"],disabled=True,key="complaint_no")
            
            st.text_input(label="**Date of Complaint**",
                         value = complaint_data["Date of Complaint"].strftime("%d-%m-%Y"),
                         disabled=True,
                         key="date_complaint")
            
            resolution = st.text_input(label="**Date of Resolution**",
                                               placeholder="Enter the Date of Resolution (DD-MM-YYYY)",
                                               key="date_resolution")
            st.subheader("1. Details of Complainant")

            st.text_input("**Dealer**",
                          value=complaint_data["Complainant Dealer"],
                          disabled=True,
                          key='dealer')
            
            st.text_input("**Showroom**",
                          value=complaint_data["Complainant Showroom"],
                          disabled=True,
                          key='showroom')
            
            point = st.text_input("**Point of Complaint**",
                          placeholder="Enter Point of Complaint",
                          key='point_complaint')
            
            booking_date = st.text_input("**Booking Date**",
                          value=complaint_data["Booking Date"].strftime(r"%d-%m-%Y"),
                          key='booking')
            
            complainant_name = st.text_input("**Complainant Name**",
                          placeholder="Enter the Name of complainant",
                          key="complainant_name")
            
            designation = st.text_input("**Designation of Complainant**",
                          placeholder="Enter the Designation of complainant",
                          key='designation')
            
            customer_name = st.text_input("**Customer Name**",
                          value=complaint_data["Customer Name"],
                          key = 'customer_name')
            
            car = st.text_input("**Car Name**",
                          value=complaint_data["Model Name"],
                          key='car')
            
            price=st.text_input("**Price Offered by Complainant**",
                          value=complaint_data["Offered Price"])
            
            aa_name = st.text_input("**Name of Audit Assistant (AA) stationed at Complainant**",
                          placeholder="Enter Your Name",value=st.session_state.get("name",""))

            st.subheader("2. Audit Procedure")
            procedure = st.text_area(label="ap",label_visibility="collapsed",height="stretch")

            st.subheader("3. Audit Findings")
            findings = st.text_area(label="af",label_visibility="collapsed",height="stretch")

            st.subheader("4. Audit Evidence")
            evidence = st.text_area(label="ae",label_visibility="collapsed",height="stretch")
            
            st.subheader("5. Conclusion")
            conclusion = st.text_area(label="conclusion",label_visibility="collapsed",height="stretch")

            colA, colB = st.columns(2)
            colA.text_input("**Prepared By:**",value=aa_name,disabled=True)
            reviewer = colB.text_input("**Reviewed By:**",value="CA Sahil Dua",disabled=True)

            data = {
                    "complaint_no": complaint_data["Complaint Code"],
                    "date_of_complaint": complaint_data["Date of Complaint"].strftime("%d-%m-%Y"),
                    "date_of_resolution": resolution,
                    "dealer": complaint_data["Complainant Dealer"],
                    "showroom": complaint_data["Complainant Showroom"],
                    "point_of_complaint": point,
                    "booking_date": booking_date,
                    "complainant_name": complainant_name,
                    "customer_name": customer_name,
                    "designation_complainant": designation,
                    "complainant_aa" : aa_name,
                    "complainant_aa_designation" : "Audit Assistant",
                    "car_name": car,
                    "price_offered": price,
                    "reviewer": reviewer,
                    "reviewer_designation": "Project Lead",
                    "audit_procedure": procedure,
                    "audit_findings": findings,
                    "audit_evidence": evidence,
                    "conclusion": conclusion,
                }
            
            if st.button("Generate Flash Report", icon="📥"):
                try:
                    pdf = ComplaintFlashReport()
                    pdf.build(data)

                    buffer = BytesIO()
                    pdf.output(buffer)
                    buffer.seek(0)

                    st.download_button(
                        label="Download PDF",
                        data=buffer,
                        file_name=f"{data['customer_name']} {data['dealer']}.pdf" if data["customer_name"] else "flash_report.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(e)
                    st.stop()