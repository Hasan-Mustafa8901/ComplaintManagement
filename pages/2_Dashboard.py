import streamlit as st
from services.ui.header import render_header
from services.report.bookings_report import booking_report_generator, delivery_report_generator
from datetime import datetime, timedelta
from utils.local_time import ist_today
from services.ui.table import make_table 
from utils.session import init_auth_state
from services.db.query import get_summary_with_group_totals

init_auth_state()

def subset_df(df,option: str):
    cols: list[str] = df.columns
    if option == "dealers":
        col = ["index"]+[col for col in cols if col.endswith("Total")]
        print(col)
        df = df[col]
        df["Total"] = df[col].sum(axis=1,numeric_only=True)
        return df
    elif option == "BR":
        col = ["index"]+[col for col in cols if col.startswith(option)]
        df = df[col]
        return df
    elif option == "SAS":
        col = ["index"]+[col for col in cols if col.startswith(option)]
        df = df[col]
        return df
    elif option == "JSV":
        col = ["index"]+[col for col in cols if col.startswith(option)]
        df = df[col]
        return df

st.set_page_config(page_title="Dashboard", page_icon=":material/analytics:",layout="wide")
# --- Header ---
render_header(username=st.session_state.get("name","")) 
st.markdown("""
<style>
.block-container {
    padding-top: 0.9rem !important;
}
</style>
""", unsafe_allow_html=True)

if st.session_state.get("authentication_status") and st.session_state.get("role") ==  "admin":

    today = ist_today()
    yesterday = today - timedelta(days=1)

    # ---- Heading ----
    st.header(":material/analytics: Dashboard")

    # ----- Side Bar -----
    with st.sidebar:
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {st.session_state.get("name","")}")
            st.write(f"**Username** : {st.session_state.get("username","")}")
            st.write(f"**Role** : {st.session_state.get("role","")}")

    # ------------ Page Starts Here ---------------
    # st.info("This page is underdevelopment. Data and graphics on this page are representational, not real data.")
    col_main , col_filter = st.columns([4,2])

    with col_filter:
        # Step 1: Your own clean filter options
        filter_option = st.selectbox(
            "Select Time Range",
            [f"Today ({today.strftime("%d-%m-%Y")})",
             f"Yesterday ({yesterday.strftime("%d-%m-%Y")})",
             "Last 7 Days",
             "Last 15 Days",
             "Custom Range"]
        )

        # Step 2: Determine date range
        if filter_option == f"Yesterday ({yesterday.strftime("%d-%m-%Y")})":
            start_date, end_date = yesterday, yesterday

        elif filter_option == f"Today ({today.strftime("%d-%m-%Y")})":
            start_date, end_date = today, today

        elif filter_option == "Last 7 Days":
            start_date, end_date = today - timedelta(days=7), today

        elif filter_option == "Last 15 Days":
            start_date, end_date = today - timedelta(days=15), today

        else:  # Custom Range
            date_range = st.date_input(
                "Select Custom Range",
                [today - timedelta(days=7), today],  # default to last week
                format="DD/MM/YYYY",
                max_value=today
            )
            if len(date_range) == 2:
                start_date, end_date = date_range
            else:
                start_date, end_date = None, None

        # Step 3: Show range
        if start_date and end_date:
            if start_date == end_date and start_date == yesterday:
                st.write(f"📆 Showing data from Yesterday **({yesterday.strftime("%d-%m-%Y")})**")
            elif start_date == end_date and start_date == today:
                st.write(f"📆 Showing data from Today **({today.strftime("%d-%m-%Y")})**")
            elif start_date == end_date:
                st.write(f"📆 Showing data from **{start_date.strftime("%d/%m/%Y")}**")
            else:
                st.write(f"📆 Showing data from **{start_date.strftime("%d/%m/%Y")}** to **{end_date.strftime("%d/%m/%Y")}**")
    # --------------- Main Page Content -------------------
    col_main.subheader("Booking Summary")
    
    booking_report_df = get_summary_with_group_totals(start_date,end_date,type="Bookings")

    booking_report_df.reset_index(inplace=True) 
    fig = make_table(booking_report_df,"b",start_date,end_date)

    # Display in Streamlit
    st.plotly_chart(fig, use_container_width=True,key="main")

    col_a, col_b = st.columns(2)
    with col_a: 
        # Only Dealer totals
        dealer_df = subset_df(booking_report_df,"dealers")
        fig_dealer = make_table(dealer_df,"b",start_date,end_date)
        st.plotly_chart(fig_dealer, use_container_width=True,key="dealers")

        # Only JSV
        jsv_df = subset_df(booking_report_df,"JSV")
        fig_jsv = make_table(jsv_df,"b",start_date,end_date)
        st.plotly_chart(fig_jsv, use_container_width=True,key="jsv")

    with col_b:
        # Only BR
        br_df = subset_df(booking_report_df,"BR")
        fig_br = make_table(br_df,"b",start_date,end_date)
        st.plotly_chart(fig_br, use_container_width=True,key="br")

        # Only SAS
        sas_df = subset_df(booking_report_df,"SAS")
        fig_sas = make_table(sas_df,"b",start_date,end_date)
        st.plotly_chart(fig_sas, use_container_width=True,key="sas")

    # ---- Download Excel ---- 
    if not booking_report_df.empty:
        buffer, file_name = booking_report_generator(booking_report_df, start_date, end_date)
        st.download_button(
            label="📥 Download Booking Report",
            data=buffer,
            file_name=file_name,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    else:
        st.info("No data available for the selected range.")
    
    st.subheader("Delivery Summary")
    delivery_report_df =  get_summary_with_group_totals(start_date,end_date,type="Deliveries")

    delivery_report_df.reset_index(inplace=True) 

    fig=make_table(delivery_report_df,"d",start_date,end_date)

    # Display in Streamlit
    st.plotly_chart(fig, use_container_width=True,key="delivery_report")

    col_a, col_b = st.columns(2)
    with col_a: 
        # Only Dealer totals
        dealer_df_delivery = subset_df(delivery_report_df,"dealers")
        fig_dealer_delivery = make_table(dealer_df_delivery,"d",start_date,end_date)
        st.plotly_chart(fig_dealer_delivery, use_container_width=True,key="dealers_d")

        # Only JSV
        jsv_df_delivery = subset_df(delivery_report_df,"JSV")
        fig_jsv_delivery = make_table(jsv_df_delivery,"d",start_date,end_date)
        st.plotly_chart(fig_jsv_delivery, use_container_width=True,key="jsv_d")

    with col_b:
        # Only BR
        br_df_delivery = subset_df(delivery_report_df,"BR")
        fig_br_delivery = make_table(br_df_delivery,"d",start_date,end_date)
        st.plotly_chart(fig_br_delivery, use_container_width=True,key="br_d")

        # Only SAS
        sas_df_delivery = subset_df(delivery_report_df,"SAS")
        fig_sas_delivery = make_table(sas_df_delivery,"d",start_date,end_date)
        st.plotly_chart(fig_sas_delivery, use_container_width=True,key="sas_d")


    # ---- Download Excel ---- 
    if not delivery_report_df.empty:
        buffer, file_name = delivery_report_generator(delivery_report_df, start_date, end_date)
        st.download_button(
            label="📥 Download Delivery Report",
            data=buffer,
            file_name=file_name,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="delivery_download"
        )
    else:
        st.info("No data available for the selected range.")

elif st.session_state.get("authentication_status") is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
elif st.session_state.get("authentication_status") is None:
    st.warning("You need to authenticate",icon="🔒") 