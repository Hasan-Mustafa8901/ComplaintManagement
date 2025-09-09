import streamlit as st
from .authentication import get_current_user

def require_login(role = None):

    user = get_current_user()


    # Not logged in
    if not user:
        st.error("🔒 Please login to access this page.")
        st.stop()

    if role and user.role.value.upper() != role.value.upper():
        st.error(f"🚫 You do have the permission to access this page. (Required: {role})")
        st.stop()
    
    return user