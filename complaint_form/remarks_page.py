import streamlit as st

def show():
    # st.set_page_config(page_title="Remarks Page", layout="wide")

    st.header("Remarks")

    col1, col2 = st.columns(2)

    with col1:
        remarks_by_complainant = st.text_area("Remarks by Complainant", placeholder= "Enter Remarks by Complainant")
        aa_name = st.text_input("AA Name at Complainee",placeholder= "Enter AA Name")

    with col2:
        remarks_by_aa = st.text_area("Remarks by AA at Complainant", placeholder= "Enter Remarks by Complainant")

    colPrev,colNext = st.columns([3,1],vertical_alignment='bottom')
    with colNext:
        if st.button("Save",use_container_width=True):
            st.session_state['remarks_page'] = {
                'remarks_by_complainant':remarks_by_complainant,
                'aa_name':aa_name,
                'remarks_by_aa':remarks_by_aa                
            }
            st.success("Entries Recorded...")
        