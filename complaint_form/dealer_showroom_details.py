# pages/complaint_form/dealer_showroom_details.py
import streamlit as st
from utils.validators import dealer_showroom

def show():
    # st.set_page_config(page_title="Complaint Form", layout="wide")

    dealerships = {
        "BR Hyundai" : ["BR-GNR","BR-MHN","BR-SHN"],
        "JSV Hyundai" : ["JSV-GMT","JSV-RR"],
        "PR Hyundai" : ["PR-CHK","PR-SR"],
        "SAS Hyundai" : ["SAS-ARJ","SAS-KPR","SAS-STR","SAS-TLB"]
    }

    st.header("Dealership Details")

    col1, col2 = st.columns(2)

    # Left Column - Complainant Info
    with col1:
        st.subheader("Complainant Information")
        # Complainant Dealership
        complainant_dealership = st.selectbox("Dealership *", ["Select Complainant Dealership"]+list(dealerships.keys()),key = "complainant_dealership")

        # Complainant Showroom
        if complainant_dealership in dealerships:
            complainant_showroom = st.selectbox("Showroom *",["Select Complainant Showroom"]+dealerships[complainant_dealership], key = "complainant_showroom")
        else:
            complainant_showroom = st.selectbox("Showroom *", ["Select Complainant Showroom"], key = "complainant_showroom")

    # Right Column - Complainee Info
    with col2:
        st.subheader(":red[Complainee Information]")
        filtered = [d for d in list(dealerships.keys()) if d != complainant_dealership]
        complainee_dealership = st.selectbox("Dealership *",["Select Complainee Dealership","X"]+filtered, key="complainee_dealership")

        if complainee_dealership in dealerships:
            complainee_showroom = st.selectbox("Showroom", ["Select Complainee Dealership","X"] +dealerships[complainee_dealership],
                                               key = "complainee_showroom")
        else:
            complainee_showroom = st.selectbox("Showroom",["Select Complainee Dealership"], key = "complainee_showroom")

    st.markdown("---")
    # # Debug: show what user selected (remove later)
    # st.write("Complainant →", complainant_dealership, ":", complainant_showroom)
    # st.write("Complainee →", complainee_dealership, ":", complainee_showroom)

    # Success Button
    col_prev, col_next = st.columns([3,1])
    with col_next:
        if st.button("Save & Continue", use_container_width=True):
            errors = dealer_showroom(complainant_showroom,complainant_showroom,complainee_dealership)
            if errors:
                for e in errors:
                    st.error(e)
            else:
                st.session_state['dealer_showroom_details'] = {
                'complainant_dealership' : complainant_dealership,
                'complainant_showroom' : complainant_showroom,
                'complainee_dealership' : complainee_dealership,
                'complainee_showroom' : complainee_showroom
            }
                st.success("Saved Entries Successfully.")