import streamlit as st
import pandas as pd
from services.ui.header import render_header
from services.db import crud
from utils.session import init_auth_state
from services.graph.folder_utils import get_my_drive_id
from services.graph.file_handler import append_row
from services.graph.file_picker import resolve_path_to_item_id

init_auth_state()


st.set_page_config("Export to Excel",page_icon=":material/file_export:",layout="wide")

# ---- Rendering header --------
render_header(username=st.session_state.get("name",""))
st.markdown("""
<style>
.block-container {
    padding-top: 0.9rem !important;
</style>
""", unsafe_allow_html=True)

if st.session_state.get("authentication_status"):
    with st.sidebar:
        pass
        # authenticator.logout()

    st.header("Export to Excel")
    complaints = crud.get_entire_complaint_data(["09/BR-SHN/JSV-GMT/1","09/BR-SHN/SAS-KPR/3","09/BR-SHN/SAS-STR/2"])
    df = pd.DataFrame(complaints)

    st.dataframe(df,hide_index=True)


    drive_id = get_my_drive_id()

    file_path = st.text_input("Enter OneDrive path :grey[(relative to root)]",
                            "H/Hyundai/Master Complaint Register.xlsx")

    sheet_name = st.text_input("Sheet Name","Complaints")


    if st.button("Append Test Complaint"):
        try:
            res = False
            for complaint in complaints:
                item_id = resolve_path_to_item_id(drive_id,file_path)
                res = append_row(drive_id,item_id,sheet_name,complaint)
            if res:
                st.success("Successfully Written to Excel.")
        except Exception as e:
            st.error(f"Error: {e}",icon="❌")

elif st.session_state.get("authentication_status") is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
elif st.session_state.get("authentication_status") is None:
    st.warning("You need to authenticate",icon="🔒")
