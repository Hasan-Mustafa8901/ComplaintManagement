import streamlit as st
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from services.ui.table import make_table
from services.db.submissions import daily_reporting
from services.ui.header import render_header
from utils.session import init_auth_state
from services.db.query import get_summary_with_group_totals
from datetime import date
import calendar

def get_month_date_range(year: int, month: int):
    """Return (start_date, end_date) for a given month."""
    start_date = datetime(year, month, 1,tzinfo=ZoneInfo("Asia/Kolkata"))
    # calendar.monthrange returns (weekday, number_of_days)
    last_day = calendar.monthrange(year, month)[1]
    end_date = datetime(year, month, last_day,tzinfo=ZoneInfo("Asia/Kolkata"))
    return start_date, end_date 

init_auth_state()

st.set_page_config(page_title="Daily Reporting", page_icon=":material/today:",layout="wide")
today = datetime.today().date().strftime("%d-%m-%Y")
today_obj = datetime.strptime(today,"%d-%m-%Y").date()
yesterday = today_obj - timedelta(days=1)
tomorrow = today_obj + timedelta(days=1) 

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

    colheader, coldate = st.columns([2,0.5])
    colheader.header(":material/today: Daily Reporting")
    date = coldate.date_input(label="**Select Date**",
                       label_visibility="visible",
                       max_value=yesterday,
                       format="DD-MM-YYYY")


    # ----- Side Bar -----
    with st.sidebar:
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {st.session_state.get("name","")}")
            st.write(f"**Username** : {st.session_state.get("username","")}")
            st.write(f"**Role** : {st.session_state.get("role","")}")
    
# --- Main Page --- 
    showroom = st.session_state["user_showroom_id"]
    
    # --- Daily Booking Enry Form ---
    with st.container(border=True,key="daily_booking"):
        cola, _ = st.columns([5,1])
        with cola:
            st.subheader(f"Enter Number of Booking for :blue[{date.strftime("%d-%m-%Y")}]")
            with st.form(clear_on_submit=True,border=False,height="content",key="delivery_data"):
                colab, colcd = st.columns([2,3])
                with colab:
                    bookings = st.number_input("**Number of Bookings**", placeholder="Enter Number of Bookings",step=1,value=None)
                with colcd:
                    st.markdown("<div style='height:27.5px'></div>",unsafe_allow_html=True)    
                    if st.form_submit_button("Submit"):
                        showroom_id = st.session_state.get("user_showroom_id")
                        if showroom_id:
                            daily_report = {
                                "date": date,
                                "showroom": showroom_id,
                                "bookings": bookings
                            }
                            success, message = daily_reporting(data=daily_report,entry_type="booking")
                            if success:
                                st.success(message)
                            else:
                                st.warning(message)
                        else:
                            st.error("Showroom ID not found in session. Please log in again.")
        with st.expander("Bookings This Month",icon="📘"):
            
            start,end = get_month_date_range(year=today_obj.year,month=today_obj.month)
            booking = get_summary_with_group_totals(start_date=start,end_date=end,type="Bookings")
            booking.reset_index(inplace=True)
            fig = make_table(booking,"b",start_date=start,end_date=end)
            st.plotly_chart(fig,use_container_width=True)

    # --- Daily Delivery Enry Form ---
    with st.container(border=True,key="daily_delivery"):
        colb, _ = st.columns([5,1])
        with colb:
            st.subheader(f"Enter Number of Deliveries for :blue[{date.strftime("%d-%m-%Y")}]")
            with st.form(clear_on_submit=True,border=False,height="content",key="booking_data"):
                colab, colcd = st.columns([2,3])
                with colab:
                    deliveries = st.number_input("**Number of Delivery**", placeholder="Enter Number of Deliveries",step=1,value=None)
                with colcd:
                    st.markdown("<div style='height:27.5px'></div>",unsafe_allow_html=True)    
                    if st.form_submit_button("Submit"):
                        showroom_id = st.session_state.get("user_showroom_id")
                        if showroom_id:
                            daily_report = {
                                "date": date,
                                "showroom": showroom_id,
                                "deliveries": deliveries
                            }
                            success, message = daily_reporting(data=daily_report, entry_type="delivery")
                            if success:
                                st.success(message)
                            else:
                                st.warning(message)
                        else:
                            st.error("Showroom ID not found in session. Please log in again.")
        with st.expander("Deliveries This Month",icon="🚗"):
            
            start,end = get_month_date_range(year=today_obj.year,month=today_obj.month)
            delivery = get_summary_with_group_totals(start_date=start,end_date=end,type="Deliveries")
            delivery.reset_index(inplace=True)
            fig = make_table(delivery,"d",start_date=start,end_date=end)
            st.plotly_chart(fig,use_container_width=True,key="delivery")
   
elif st.session_state.get("authentication_status") is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
    
elif st.session_state.get("authentication_status") is None:
    st.warning("You need to authenticate",icon="🔒")
