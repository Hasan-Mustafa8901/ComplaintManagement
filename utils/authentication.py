import streamlit as st
from sqlalchemy.orm import Session
from services.db.database import SessionLocal
from services.db.models import Employee
from datetime import datetime
import bcrypt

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

    for key in ["authentication_status", "username","name","role","user_id"]:
        st.session_state.pop(key,None)

def get_current_user():

    session: Session = SessionLocal()
    username = st.session_state.get("username")

    if not username:
        return None
    
    user = session.query(Employee).filter_by(username=username, is_logged_in = True).first()

    return user 