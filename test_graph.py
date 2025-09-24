import streamlit as st
import pandas as pd
from services.db import crud
from services.graph.folder_utils import get_my_drive_id
from services.graph.file_handler import append_row
from services.graph.file_picker import resolve_path_to_item_id

st.title("Test the Exporting Feature of Streamlit App")
# complaints, count = crud.query_complaints()
# df = pd.DataFrame(complaints)

# st.dataframe(df)

drive_id = get_my_drive_id()

file_path = st.text_input("Enter OneDrive path :grey[(relative to root)]",
                          "H/Hyundai/Master Complaint Register.xlsx")

sheet_name = st.text_input("Sheet Name","Complaints")

data_dict = {"complaint_code":"09/b/a/2",
             "Date":"22-09-2025",
             "Name":"John Doe",
             "Contact No" : 9090124312,
             "PIN":202002,
             "Address":"110/290, Jane Street, Angel Avenue."}

a = st.container(border=True)
with a:
    for key,value in data_dict.items():
        st.write(key,":",value)

if st.button("Append Test Complaint"):
        try:
            item_id = resolve_path_to_item_id(drive_id,file_path)
            res = append_row(drive_id,item_id,sheet_name,data_dict)
            if res:
                st.success("Successfully Written to Excel.")
        except Exception as e:
            st.error(f"Error: {e}",icon="❌")
