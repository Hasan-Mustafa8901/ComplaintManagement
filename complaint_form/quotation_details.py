import streamlit as st
from datetime import datetime
from utils.validators import parse_float

def show():

    st.header("Quotation Details")
    quotation_given = st.checkbox("**Quotation Given?**",width="stretch")
    if quotation_given:
        col1,col2 = st.columns(2)
        with col1:
            customer_name = st.text_input(label="Customer Name", placeholder="Enter Customer Name")
            quotation_number = st.text_input(label="Quotation Number", placeholder="Enter Quotation Number")

            x_showroom_price = parse_float(st.text_input("Ex-Showroom Price", placeholder="Enter Ex-Showroom Price"))
            ins = parse_float(st.text_input("Ins", placeholder="Enter Ins"))
            total_offered_price = parse_float(st.text_input("Total Offered Price", placeholder="Enter Total Offered Price"))
            net_offered_price = parse_float(st.text_input("Net Offered Price", placeholder="Enter Net Offered Price"))

        with col2:
            quotation_date = st.date_input("Quotation Date", format="DD/MM/YYYY", max_value=datetime.now())
            road_tax = parse_float(st.text_input("Regn. & Road Tax", placeholder="Enter Regn & Road Tax"))
            tcs = parse_float(st.text_input("TCS", placeholder="Enter TCS"))
            acc = parse_float(st.text_input("Acc.", placeholder="Enter Acc"))
            discount = parse_float(st.text_input("Discount", placeholder="Enter Discount"))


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


