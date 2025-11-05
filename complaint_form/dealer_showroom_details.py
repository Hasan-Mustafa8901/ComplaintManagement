# pages/complaint_form/dealer_showroom_details.py
import streamlit as st
from utils.validators import dealer_showroom
from services.db.models import Role
from services.db import query

def show():
    
    dealerships = query.get_all_dealerships()
    dealership_names = [d.name for d in dealerships]
    
    st.header("Dealership Details")

    col1, col2 = st.columns(2)
    role = st.session_state.get("role")
    role = Role(role)
    # Left Column - Complainant Info
    with col1:
        st.subheader("Complainant Information")

        if role == Role.USER:
            complainant_showroom_id = int(st.session_state.get("user_showroom_id",""))

            # Complainant Dealership
            complainant_dealer = query.get_dealership_name_by_showroom_id(complainant_showroom_id)
            complainant_dealership = st.selectbox("Dealership *",options=[complainant_dealer], disabled=True ,key = "complainant_dealership")

            # # Complainant Showroom
            complainant_showroom=query.get_showroom_name_by_id(complainant_showroom_id)
            complainant_showroom = st.selectbox("Showroom *", options=[complainant_showroom],disabled=True, key = "complainant_showroom")
        else:
            # Complainant Dealership
            complainant_dealership = st.selectbox("Dealership *", ["Select Complainant Dealership"]+dealership_names,key = "complainant_dealership")

            # Complainant Showroom
            if complainant_dealership in dealership_names:
                showrooms = query.get_showrooms_by_dealership(str(complainant_dealership))
                # complainant_showroom = st.selectbox("Showroom *",["Select Complainant Showroom"]+showrooms, key = "complainant_showroom")
                complainant_showroom = st.selectbox("Showroom *",["Select Complainant Showroom"]+showrooms, key = "complainant_showroom")
            else:
                complainant_showroom = st.selectbox("Showroom *", ["Select Complainant Showroom"], key = "complainant_showroom")

    # Right Column - Complainee Info
    with col2:
        st.subheader(":red[Complainee Information]")
        filtered = [d for d in list(dealership_names) if d != complainant_dealership]  # type:ignore
        complainee_dealership = st.selectbox("Dealership *",["Select Complainee Dealership","X"]+filtered, key="complainee_dealership")

        if complainee_dealership in dealership_names:
            showrooms = query.get_showrooms_by_dealership(complainee_dealership)       # type:ignore
            complainee_showroom = st.selectbox("Showroom", ["Select Complainee Dealership","X"] + showrooms,
                                               key = "complainee_showroom")
        else:
            complainee_showroom = st.selectbox("Showroom",["Select Complainee Dealership"], key = "complainee_showroom")

    st.markdown("---")
    
    # # Success Button
    _,_, col_next = st.columns(3)

    with col_next:
        if st.button("Save", use_container_width=True):
            errors = dealer_showroom(complainant_dealership,complainant_showroom,complainee_dealership)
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

