import streamlit as st
from utils.page_guard import require_login
from services.ui.header import render_header
from services.db import models
import pandas as pd

st.set_page_config(page_title="Complaints Tracker",page_icon="🔍",layout="wide")

user= require_login(role=models.Role.ADMIN)  # any logged-in user can access
# ---- Rendering header --------
render_header(username=str(user.name))
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 0.9rem !important;  /* reduce from default ~6rem */
}
</style>
""", unsafe_allow_html=True)
# -------------------------------
df = pd.DataFrame({"Name":["Hasan","Ishan",""],"Age":[12,13,14]})
df.style.highlight_max(color="red")
st.dataframe(df,hide_index=True)
