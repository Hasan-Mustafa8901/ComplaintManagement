import streamlit as st
from sqlalchemy.orm import Session
from services.db.database import SessionLocal
from services.db.models import Employee
from datetime import datetime
from streamlit_cookies_controller import CookieController
import bcrypt

cookie_controller = CookieController()

def hash_password(password: str) -> str:
    '''Hash a password using bcrypt.'''
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"),salt)
    return hashed.decode("utf-8")

def login_user(username: str, password: str)-> bool:

    session: Session = SessionLocal()
    user = session.query(Employee).filter_by(username=username).first()
    if not user:
        return False
    
    # check Entered Password is equal to hashed one. 
    if not bcrypt.checkpw(password.encode(),user.password_hash.encode()):
        return False
    
    # Update login state 
    user.is_logged_in = True
    user.last_login = datetime.now()
    session.commit()

    # Set cookie for persistence
    cookie_controller.set("user_id",str(user.employee_id),max_age=60*60*24*7) # 7 days

    # set session state
    st.session_state["authentication_status"]=True
    st.session_state["username"] = user.username
    st.session_state["name"] = user.name
    st.session_state["role"] = user.role
    st.session_state["user_id"] = user.employee_id

    return True

def logout_user():

    session: Session=SessionLocal()
    username = st.session_state.get("username")

    if username:
        user = session.query(Employee).filter_by(username=username).first()
        if user:
            user.is_logged_in = False
            session.commit()
    # clear cookie + session
    cookie_controller.set("user_id","",max_age=0)
    for key in ["authentication_status", "username","name","role","user_id"]:
        st.session_state.pop(key,None)

def get_current_user():

    session: Session = SessionLocal()
    user_id = st.session_state.get("user_id")

    if not user_id:
        cookie_user_id = cookie_controller.get("user_id") or None
        if cookie_user_id:
            try:
                user_id = int(cookie_user_id)
                user = session.query(Employee).filter_by(employee_id=user_id,is_logged_in=True).first()
                if user:
                    st.session_state["user"] = user_id
                else:
                    return None
            except Exception:
                return None

    if not user_id:
        return None
    
    user = session.query(Employee).filter_by(employee_id = user_id, is_logged_in = True).first()
    if user:
        st.session_state["authentication_status"] = True
        st.session_state["showroom"] = user.showroom
        st.session_state["username"] = user.username
        st.session_state["name"] = user.name
        st.session_state["role"] = user.role.value
        return user
    else:
        st.session_state.pop("user_id",None)
        cookie_controller.remove("user_id")
    
    return None