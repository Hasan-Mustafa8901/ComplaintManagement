import streamlit as st
from services.ui.header import render_header
import streamlit.components.v1 as components
from utils.page_guard import require_login

user = require_login()  # any logged-in user can access


# --- Header ---
# inject_header_css()
render_header(username=str(user.name))
st.header("Dashboard")
st.sidebar.write(user)
    
st.image(r"C:\Users\hasan\DataScience\Work\ComplaintManagement\assets\work-in-progress.png",channels='BGR')