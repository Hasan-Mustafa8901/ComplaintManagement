import streamlit as st
from datetime import datetime

def show():
    # st.set_page_config(page_title="Quotation Details",layout='wide')
    
    st.markdown('''
                <div>
                <h3>Quotation Details</h3>
                </div>
                ''',
                unsafe_allow_html=True)
    st.header("Quotation Details")
    col1,col2 = st.columns(2)
    with col1:
        customer_name = st.text_input(label="Customer Name", placeholder="Enter Customer Name")
        quotation_no = st.text_input(label="Quotation Number", placeholder="Enter Quotation Number")
        x_showroom_price = st.number_input(label="Ex-Showroom Price", placeholder="Enter Ex-Showroom Price", step= 1000.000, )
        ins = st.number_input(label="Ins", placeholder="Enter Ins", step=1000.000)
        total_offered_price = st.number_input(label="Total Offered Price", placeholder="Enter Total Offered Price", step= 1000.000)
        net_offered_price = st.number_input(label="Net Offered Price", placeholder="Enter Net Offered Price", step= 1000.000)

    with col2:
        quotation_date = st.date_input("Quotation Date", format="DD/MM/YYYY",max_value=datetime.now())
        road_tax = st.number_input("Regn. & Road Tax", placeholder="Enter Regn & Road Tax", step= 1000.00)
        tcs = st.number_input("TCS", placeholder="Enter TCS", step= 1000.00)
        acc = st.number_input("Acc.", placeholder="Enter Acc", step= 1000.00)
        discount = st.number_input("Discount", placeholder="Enter Discount", step= 1000.00)


