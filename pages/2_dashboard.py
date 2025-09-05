import streamlit as st
from services.ui.header import render_header
import streamlit.components.v1 as components

# --- Header ---
# inject_header_css()
render_header(username='Hasan')
st.header("Dashboard")
    
st.image(r"C:\Users\hasan\DataScience\Work\ComplaintManagement\assets\work-in-progress.png",channels='BGR')