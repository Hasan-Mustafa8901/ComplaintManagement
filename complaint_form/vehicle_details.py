import streamlit as st

def show():
    # st.set_page_config(page_title="Vehicle Details", layout="wide")

    st.header("Vehicle Details")

    col1,col2 = st.columns(2)

    with col1:
        model_name = st.text_input(":red[Model Name *]", placeholder="Enter Model Name")
        variant = st.text_input("Variant", placeholder="Enter Variant")

    with col2:
        color = st.text_input("Color", placeholder="Enter Color")
        offered_price = st.number_input("Offered Price", placeholder="Enter Offered Price", step=1000.00)

    st.markdown("---")
    
    *colPrev,colNext = st.columns(3)
    with colNext:
        if st.button("Save",use_container_width=True):
            if not model_name:
                st.error("Enter a model name")
            else:
                st.session_state["vehicle_details"] = {
                    "model_name" : model_name,
                    "variant" : variant,
                    "color":color,
                    "offered_price":offered_price
                }
                st.success("Entries Recorded...")