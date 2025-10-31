# complaint_form/remarks_page.py
import streamlit as st
from datetime import datetime
def show():
    # st.set_page_config(page_title="Remarks Page", layout="wide")

    st.header("Remarks")

    col1, col2 = st.columns(2)

    with col1:
        remarks_by_complainant = st.text_area(":red[Remarks by Complainant *]", placeholder= "Enter Remarks by Complainant")
        aa_name = st.text_input("AA Name at Complainee",placeholder= "Enter AA Name")

    with col2:
        remarks_by_aa = st.text_area("Remarks by AA at Complainant", placeholder= "Enter Remarks by Complainant")
        complaint_raised_date = st.date_input("Date of Complaint Raised", format="DD/MM/YYYY",max_value=datetime.now(), min_value= datetime(1900, 1, 1, 0, 0, 0))

    st.markdown("---")

    _,_ ,colNext = st.columns(3,vertical_alignment="bottom")
    with colNext:
        if st.button("Save",use_container_width=True):
            if not remarks_by_complainant:
                st.error("Enter Remarks by Complainants")
            else:
                st.session_state["remarks_page"] = {
                    "remarks_by_complainant":remarks_by_complainant,
                    "aa_name":aa_name,
                    "remarks_by_aa":remarks_by_aa,
                    "complaint_raised_date":complaint_raised_date              
                }
                st.success("Entries Recorded...")