import streamlit as st

def init_auth_state():
    defaults = {
        "authentication_status" : None,
        "username" : None,
        "name" : None,
        "role" : None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key]=value