import streamlit as st
from datetime import datetime, timedelta
from services.db.submissions import daily_bookings_reporting
from services.ui.header import render_header
from utils.session import init_auth_state   

init_auth_state()

st.set_page_config(page_title="Daily Reporting", page_icon=":material/today:",layout="wide")
today = datetime.today().date().strftime("%d-%m-%Y")
today_obj = datetime.strptime(today,"%d-%m-%Y").date()
yesterday = today_obj - timedelta(days=1) 

# --- Header ---
st.markdown("""
<style>
.block-container {
    padding-top: 0.9rem !important;
}
</style>
""", unsafe_allow_html=True)
render_header(st.session_state.get("name",""))

if st.session_state.get("authentication_status"):

    st.header(":material/today: Daily Reporting")


    # ----- Side Bar -----
    with st.sidebar:
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {st.session_state.get("name","")}")
            st.write(f"**Username** : {st.session_state.get("username","")}")
            st.write(f"**Role** : {st.session_state.get("role","")}")
    
    showroom = st.session_state["user_showroom_id"]
    with st.container(border=True):
        cola, colb = st.columns([5,1])
        with cola:
            st.subheader(f"Enter Number of Booking for {yesterday.strftime("%d-%m-%Y")}")
            with st.form(clear_on_submit=True,border=False,height="content",key="delivery_data"):
                colab, colcd = st.columns([2,3])
                with colab:
                    delivery_today = st.number_input("**Number of Bookings**", placeholder="Enter Number of Bookings",step=1,value=None)
                with colcd:
                    st.markdown("<div style='height:27.5px'></div>",unsafe_allow_html=True)    
                    if st.form_submit_button("Submit"):
                        showroom_id = st.session_state.get("user_showroom_id")
                        if showroom_id:
                            daily_report = {
                                "date": yesterday,
                                "showroom": showroom_id,
                                "delivery_today": delivery_today
                            }
                            success = daily_bookings_reporting(data=daily_report)
                            if success:
                                st.success("Submitted successfully")
                            else:
                                st.warning("Booking already exists for this date and showroom.")
                        else:
                            st.error("Showroom ID not found in session. Please log in again.")
        with colb:
            st.subheader(today)
   
elif st.session_state.get("authentication_status") is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
    
elif st.session_state.get("authentication_status") is None:
    st.warning("You need to authenticate",icon="🔒")
