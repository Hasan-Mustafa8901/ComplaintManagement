# Home.py
import streamlit as st

# Global CSS: hide the DataFrame / Data Editor CSV download button everywhere
st.markdown("""
<style>
/* Target the built-in DataFrame/Data Editor toolbars */
[data-testid="stDataFrame"] button[aria-label*="Download"],
[data-testid="stDataFrame"] button[title*="Download"],
[data-testid="stDataFrame"] [data-testid="stBaseButton-download"],
[data-testid="stDataEditor"] button[aria-label*="Download"],
[data-testid="stDataEditor"] button[title*="Download"],
[data-testid="stDataEditor"] [data-testid="stBaseButton-elementToolbar"] {
    display: none !important;
}

/* Fallback: if your version renders a <div role="toolbar"> inside the DF component */
[data-testid="stDataFrame"] [role="toolbar"] button[aria-label*="Download"],
[data-testid="stDataEditor"] [role="toolbar"] button[aria-label*="Download"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


st.set_page_config(page_title="Complaint Management System", layout="wide")
# --- Header ---
st.markdown(
    """
    <h1 style="text-align:center; color:black; font-family: Serif;">
        📄 Complaint Management System
    </h1>
    <p style="text-align:center; color:gray; font-size:16px;">
        Streamline complaint handling across dealerships and showrooms
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("---")

# 🎨 CSS only for these three buttons
st.markdown("""
<style>
/* Style all buttons */
.stButton > button {
    margin: 10px;
    height: 200px; 
    width: 100%;
    border: 1px solid;
    border-radius: 20px;
    display: flex;
    align-items: center;   /* center vertically */
    justify-content: center; /* center horizontally */
}

/* Style the text inside buttons */
.stButton > button p {
    font-size: 30px !important; 
    margin: 0;
}
</style>
""", unsafe_allow_html=True)

# Header bar
# st.header("Complaint Management System")

# 3 Panels (Complaint Form, Dashboard, Admin Panel)
col1, col2, col3 = st.columns([1,1,1])

with col1:
    if st.button("\nComplaint Form\n", use_container_width = True):
        st.switch_page('pages/1_complaint_form.py')
with col2:
    if st.button("Dashboard", use_container_width=True):
        st.switch_page("pages/2_dashboard.py")

with col3:
    if st.button("Admin Panel",use_container_width=True):
        st.switch_page("pages/3_admin_panel.py")

st.markdown("---")


