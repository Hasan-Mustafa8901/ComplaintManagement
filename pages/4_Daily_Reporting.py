import streamlit as st
from datetime import datetime, timedelta
from services.db.submissions import daily_reporting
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
    
    # --- Main Page --- 
    showroom = st.session_state["user_showroom_id"]
    time_out: bool = False
    
    # --- Daily Booking Enry Form ---
    with st.container(border=True,key="daily_booking"):
        cola, _ = st.columns([5,1])
        with cola:
            st.subheader(f"Enter Number of Booking for :blue[{yesterday.strftime("%d-%m-%Y")}] (Yesterday)")
            with st.form(clear_on_submit=True,border=False,height="content",key="delivery_data"):
                colab, colcd = st.columns([2,3])
                with colab:
                    bookings = st.number_input("**Number of Bookings**", placeholder="Enter Number of Bookings",step=1,value=None)
                with colcd:
                    st.markdown("<div style='height:27.5px'></div>",unsafe_allow_html=True)    
                    if st.form_submit_button("Submit",disabled = time_out):
                        showroom_id = st.session_state.get("user_showroom_id")
                        st.write(showroom_id)
                        if showroom_id:
                            daily_report = {
                                "date": yesterday,
                                "showroom": showroom_id,
                                "bookings": bookings
                            }
                            success = daily_reporting(data=daily_report,entry_type="booking")
                            if success:
                                st.success("Submitted successfully")
                            else:
                                st.warning("Record already exists for this date and showroom.")
                        else:
                            st.error("Showroom ID not found in session. Please log in again.")

    # --- Daily Delivery Enry Form ---
    with st.container(border=True,key="daily_delivery"):
        colb, _ = st.columns([5,1])
        with colb:
            st.subheader(f"Enter Number of Deliveries for :blue[{yesterday.strftime("%d-%m-%Y")}] (Yesterday)")
            with st.form(clear_on_submit=True,border=False,height="content",key="booking_data"):
                colab, colcd = st.columns([2,3])
                with colab:
                    deliveries = st.number_input("**Number of Delivery**", placeholder="Enter Number of Deliveries",step=1,value=None)
                with colcd:
                    st.markdown("<div style='height:27.5px'></div>",unsafe_allow_html=True)    
                    if st.form_submit_button("Submit",disabled = time_out):
                        showroom_id = st.session_state.get("user_showroom_id")
                        st.write(showroom_id)
                        if showroom_id:
                            daily_report = {
                                "date": yesterday,
                                "showroom": showroom_id,
                                "deliveries": deliveries
                            }
                            success = daily_reporting(data=daily_report, entry_type="delivery")
                            if success:
                                st.success("Submitted successfully")
                            else:
                                st.warning("Record already exists for this date and showroom.")
                        else:
                            st.error("Showroom ID not found in session. Please log in again.")
   
elif st.session_state.get("authentication_status") is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
    
elif st.session_state.get("authentication_status") is None:
    st.warning("You need to authenticate",icon="🔒")
