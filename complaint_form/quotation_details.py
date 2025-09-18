import streamlit as st
from datetime import datetime

def show():

    st.header("Quotation Details")
    quotation_given = st.checkbox("**Quotation Given?**",width="stretch")
    if quotation_given:
        col1,col2 = st.columns(2)
        with col1:
            customer_name = st.text_input(label="Customer Name", placeholder="Enter Customer Name")
            quotation_number = st.text_input(label="Quotation Number", placeholder="Enter Quotation Number")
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
        st.markdown("---")
        col_x,col_y,colSubmit = st.columns(3)
        with colSubmit:
            if st.button("Save",use_container_width=True):
                st.session_state['quotation_details'] = {
                            'customer_name' : customer_name,
                            'quotation_number' : quotation_number,
                            'quotation_date' : quotation_date,
                            'x_showroom_price' : x_showroom_price,
                            'ins' : ins,
                            'total_offered_price': total_offered_price,
                            'net_offered_price':net_offered_price,
                            'road_tax':road_tax,
                            'tcs':tcs,
                            'acc' : acc,
                            'discount':discount
                }
                st.success("Entries Recorded Successfully...")
    else:
        st.session_state["quotation_details"] = {}


