# # Home.py (Landing Page + Login Form)
# import streamlit as st
# from services.ui.header import render_header
# from utils.authentication import load_authenticator

# # Safe initialization
# defaults = {
#     "authentication_status": None,
#     "name": None,
#     "username": None,
# }
# for key, value in defaults.items():
#     st.session_state.setdefault(key, value)

# # Load authenticator
# authenticator, config = load_authenticator()

# # Render header
# render_header(username=st.session_state.get("name"))

# # --- AUTH HANDLING ---
# if st.session_state["authentication_status"] is None:
#     # show login form only if not authenticated
#     authenticator.login(location="main", key="Login")
#     st.warning("Please enter your credentials")

# elif st.session_state["authentication_status"] is False:
#     authenticator.login(location="main", key="Login")
#     st.error("Invalid username/password")

# elif st.session_state["authentication_status"] is True:
#     # Save user details
#     st.session_state["role"] = config["credentials"]["usernames"][st.session_state["username"]]["role"]

#     # Sidebar welcome + logout
#     st.sidebar.success(f"Welcome {st.session_state['name']}")
#     authenticator.logout("Logout", "sidebar")

#     # Page config
#     st.set_page_config(
#         page_title="Complaint Management System",
#         page_icon="📃",
#         layout="wide",
#         initial_sidebar_state="expanded"
#     )

#     # Main content
#     st.markdown(
#         """
#         <h1 style="text-align:center; color:black; font-family: Serif;">
#             📄 Complaint Management System
#         </h1>
#         <p style="text-align:center; color:gray; font-size:16px;">
#             Streamline complaint handling across dealerships and showrooms
#         </p>
#         """,
#         unsafe_allow_html=True
#     )
#     st.markdown("---")

#     # 🎨 CSS for buttons
#     st.markdown("""
#     <style>
#     .stButton > button {
#         margin: 10px;
#         height: 200px; 
#         width: 100%;
#         border: 1px solid;
#         border-radius: 20px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#     }
#     .stButton > button p {
#         font-size: 30px !important;
#         margin: 0;
#     }
#     </style>
#     """, unsafe_allow_html=True)

#     # Panels
#     col1, col2, col3 = st.columns([1, 1, 1])
#     with col1:
#         if st.button("\nComplaint Form\n", use_container_width=True):
#             st.switch_page("pages/1_complaint_form.py")
#     with col2:
#         if st.button("Dashboard", use_container_width=True):
#             st.switch_page("pages/2_dashboard.py")
#     with col3:
#         if st.button("Admin Panel", use_container_width=True):
#             st.switch_page("pages/3_admin_panel.py")

#     st.markdown("---")
# import streamlit as st
# from services.ui.header import render_header
# from utils.authentication import load_authenticator

# # Safe initialization
# defaults = {
#     "authentication_status": None,
#     "name": None,
#     "username": None,
#     "role": None,
# }
# for key, value in defaults.items():
#     st.session_state.setdefault(key, value)

# # Load authenticator
# authenticator, config = load_authenticator()

# # Render header
# render_header(username=st.session_state.get("name"))

# # --- AUTH HANDLING ---
# if st.session_state["authentication_status"] is None:
#     authenticator.login(location="main", key="Login")
#     st.warning("Please enter your credentials")

# elif st.session_state["authentication_status"] is False:
#     authenticator.login(location="main", key="Login")
#     st.error("Invalid username/password")

# elif st.session_state["authentication_status"] is True:
#     # Save user details
#     username = st.session_state["username"]
#     st.session_state["role"] = config["credentials"]["usernames"][username]["role"]

#     # Sidebar welcome + logout
#     st.sidebar.success(f"Welcome {st.session_state['name']} ({st.session_state['role']})")
#     authenticator.logout("Logout", "sidebar")

#     # Page config
#     st.set_page_config(
#         page_title="Complaint Management System",
#         page_icon="📃",
#         layout="wide",
#         initial_sidebar_state="expanded"
#     )

#     # Main content
#     st.markdown(
#         """
#         <h1 style="text-align:center; color:black; font-family: Serif;">
#             📄 Complaint Management System
#         </h1>
#         <p style="text-align:center; color:gray; font-size:16px;">
#             Streamline complaint handling across dealerships and showrooms
#         </p>
#         """,
#         unsafe_allow_html=True
#     )
#     st.markdown("---")

#     # 🎨 CSS for buttons
#     st.markdown("""
#     <style>
#     .stButton > button {
#         margin: 10px;
#         height: 200px; 
#         width: 100%;
#         border: 1px solid;
#         border-radius: 20px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#     }
#     .stButton > button p {
#         font-size: 30px !important;
#         margin: 0;
#     }
#     </style>
#     """, unsafe_allow_html=True)

#     # Panels
#     col1, col2, col3 = st.columns([1, 1, 1])
#     with col1:
#         if st.button("\nComplaint Form\n", use_container_width=True):
#             st.switch_page("pages/1_complaint_form.py")
#     with col2:
#         if st.button("Dashboard", use_container_width=True):
#             st.switch_page("pages/2_dashboard.py")
#     with col3:
#         if st.session_state["role"] == "admin":
#             if st.button("Admin Panel", use_container_width=True):
#                 st.switch_page("pages/3_admin_panel.py")
#         else:
#             st.info("🔒 Admin Panel (restricted)")
    
#     st.markdown("---")
# import streamlit as st
# from services.ui.header import render_header
# from utils.authentication import login_user, logout_user, get_current_user
# from services.db.database import get_db

# # --- Safe initialization ---
# defaults = {
#     "authentication_status": False,
#     "employee": None,
# }
# for key, value in defaults.items():
#     st.session_state.setdefault(key, value)

# # --- Render header ---
# render_header(
#     username=st.session_state["employee"]["name"]
#     if st.session_state["employee"]
#     else None
# )

# # --- Check logged in user ---
# # db = next()
# employee = get_current_user()
# st.session_state["employee"] = employee
# st.session_state["authentication_status"] = bool(employee)

# # --- If not logged in → show login form ---
# if not st.session_state["authentication_status"]:
#     with st.form("login_form", clear_on_submit=True):
#         st.subheader("Login")
#         username = st.text_input("Username")
#         password = st.text_input("Password", type="password")
#         submit = st.form_submit_button("Login")

#     if submit:
#         user = login_user(username, password)
#         if user:
#             st.session_state["employee"] = {
#                 "id": employee.employee_id,
#                 "username": employee.username,
#                 "name": employee.name,
#                 "role": employee.role.value
#             }
#             st.session_state["authentication_status"] = True
#             st.rerun()
#         else:
#             st.error("Invalid username/password")

# else:
#     # --- Logged in view ---
#     employee = st.session_state["employee"]
#     st.sidebar.success(f"Welcome {employee['name']} ({employee['role']})")

#     if st.sidebar.button("Logout"):
#         logout_user(db, employee["id"])
#         for key in ["authentication_status", "employee"]:
#             st.session_state[key] = None
#         st.rerun()

#     # --- Landing Page ---
#     st.set_page_config(
#         page_title="Complaint Management System",
#         page_icon="📃",
#         layout="wide",
#         initial_sidebar_state="expanded"
#     )

#     st.markdown(
#         """
#         <h1 style="text-align:center; color:black; font-family: Serif;">
#             📄 Complaint Management System
#         </h1>
#         <p style="text-align:center; color:gray; font-size:16px;">
#             Streamline complaint handling across dealerships and showrooms
#         </p>
#         """,
#         unsafe_allow_html=True
#     )
#     st.markdown("---")

#     # 🎨 CSS for buttons
#     st.markdown("""
#     <style>
#     .stButton > button {
#         margin: 10px;
#         height: 200px; 
#         width: 100%;
#         border: 1px solid;
#         border-radius: 20px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#     }
#     .stButton > button p {
#         font-size: 30px !important;
#         margin: 0;
#     }
#     </style>
#     """, unsafe_allow_html=True)

#     # Panels
#     col1, col2, col3 = st.columns([1, 1, 1])
#     with col1:
#         if st.button("Complaint Form", use_container_width=True):
#             st.switch_page("pages/1_complaint_form.py")
#     with col2:
#         if st.button("Dashboard", use_container_width=True):
#             st.switch_page("pages/2_dashboard.py")
#     with col3:
#         if employee["role"] == "admin":
#             if st.button("Admin Panel", use_container_width=True):
#                 st.switch_page("pages/3_admin_panel.py")
#         else:
#             st.info("🔒 Admin Panel (restricted)")

#     st.markdown("---")


import streamlit as st
from services.ui.header import render_header
from utils.authentication import login_user, logout_user, get_current_user
from datetime import datetime

# --- HEADER ---
render_header(username=st.session_state.get("name"))

# --- CHECK IF USER IS LOGGED IN ---
user = get_current_user()

if not user:
    # Show login form
    with st.form("login_form",clear_on_submit=True):
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
    if submit:
        if login_user(username, password):
            st.success("✅ Login successful!")
            st.rerun()
        else:
            st.error("❌ Invalid username or password")

else:
    # Logged-in landing page
    st.sidebar.success(f"Welcome {user.name} ({user.role.value})")

    if st.sidebar.button("Logout"):
        logout_user()
        st.rerun()

    # --- Main content ---
    st.set_page_config(
        page_title="Complaint Management System",
        page_icon="📃",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.markdown(
        """
        <h1 style="text-align:center; color:black; font-family: Serif;">
            📄 Complaint Management System
        </h1>
        <p style="text-align:center; color:gray; font-size:16px;">
            Streamline complaint handling across dealerships and showrooms
        </p>
        """,
        unsafe_allow_html=True
    )
    st.markdown("---")

    # 🎨 CSS for buttons
    st.markdown("""
    <style>
    .stButton > button {
        margin: 10px;
        height: 200px; 
        width: 100%;
        border: 1px solid;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .stButton > button p {
        font-size: 30px !important;
        margin: 0;
    }
    </style>
    """, unsafe_allow_html=True)

    # Panels
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Complaint Form", use_container_width=True):
            st.switch_page("pages/1_complaint_form.py")
    with col2:
        if st.button("Dashboard", use_container_width=True):
            st.switch_page("pages/2_dashboard.py")
    with col3:
        if user.role.value == "admin":
            if st.button("Admin Panel", use_container_width=True):
                st.switch_page("pages/3_admin_panel.py")
        else:
            st.info("🔒 Admin Panel (restricted)")

    st.markdown("---")
