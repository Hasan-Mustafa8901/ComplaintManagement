import streamlit as st
import pandas as pd
from services.db import crud
from services.graph.folder_utils import get_my_drive_id
from services.graph.file_handler import append_row
from services.graph.file_picker import resolve_path_to_item_id

st.set_page_config("Test",layout="wide")
st.title("Test the Exporting Feature of Streamlit App")
complaints = crud.get_entire_complaint_data(["09/BR-SHN/JSV-GMT/1","09/BR-SHN/SAS-KPR/3","09/BR-SHN/SAS-STR/2"])
print(len(complaints))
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
