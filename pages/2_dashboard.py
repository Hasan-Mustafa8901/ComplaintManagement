import streamlit as st
from services.ui.header import render_header
from utils.page_guard import require_login
import pandas as pd
import altair as alt

user = require_login()  # any logged-in user can access

# --- Header ---
render_header(username=str(user.name))
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 0.9rem !important;  /* reduce from default ~6rem */
}
</style>
""", unsafe_allow_html=True)

st.header("Dashboard")
with st.sidebar:
    with st.container(border=True,gap=None,vertical_alignment="distribute"):
        st.write(f"**Name** : {user.name}")
        st.write(f"**Username** : {user.username}")
        st.write(f"**Role** : {user.role.value}")

st.info("This page is underdevelopment. Data and graphics on this page are representational, not real data.")
    
# ----- Charts -------------
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Complaint Over Time")
    # Placeholder : Data Frame
    df_time = pd.DataFrame({
        "Month":["June","July","Aug"],
        "Complaints": [10,14,20]
    })
    # st.bar_chart(df_time.set_index("Month"))
    chart = (
    alt.Chart(df_time)
    .mark_bar(cornerRadiusTopLeft=8,cornerRadiusTopRight=8)
    .encode(
        x=alt.X("Month", sort=None, axis=alt.Axis(labelAngle=0,
                                                  labelColor="black",
                                                  labelFontSize=14)),  # 👈 labelAngle=0 makes labels horizontal
        y="Complaints",
        tooltip=["Month","Complaints"],
        color=alt.value("#247fd4")
    )
    .properties(width="container", height=400)
    )

    st.altair_chart(chart, use_container_width=True)

with col_b:
    st.subheader("Complaints by Dealership")
    # Placeholder : Data Frame
    df_deal = pd.DataFrame({
        "Dealership":["BR Hyundai","JSV Hyundai","PR Hyundai","SAS Hyundai"],
        "Complaints" : [5,8,15,3]
    })
    bar_chart = (
    alt.Chart(df_deal)
        .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)  # Rounded corners
        .encode(
            x=alt.X("Dealership", sort=None, 
                    axis=alt.Axis(labelAngle=0,
                                  labelFontSize=14,
                                  labelColor="black")),  # horizontal labels
            y="Complaints",
            color=alt.value("#247fd4"),  # Custom color
            tooltip=["Dealership", "Complaints"]  # Hover info
        )
            .properties(
            width=500,
            height=400
        )  
    ) 
    st.altair_chart(bar_chart,use_container_width=True)
