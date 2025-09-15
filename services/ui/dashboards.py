import streamlit as st
from services.db import crud
from services.db.models import Role,Employee
import pandas as pd

def render_user_dashboard(user: Employee):
    '''This method renders landing page for USER.'''
    showroom_name = str(user.showroom.name)
    showroom_metrics = crud.complaint_metrics_for_showroom(showroom_name)
    against = crud.get_complaints_against(showroom_name)
    filed = crud.get_complaints_filed(showroom_name)
    # ------ Metrics for users -------
    col1,col2,col3,col4,col5 = st.columns(5)
    col1.metric("Total Complaints",showroom_metrics["filed_this_month"],help="Total Complaints Filed This Month")
    col2.metric("Total Complaints Against",showroom_metrics["against_this_month"],help="Total Complaints Against This Month")
    col3.metric("Total Resolved Compliants", showroom_metrics["resolved_this_month"],help="")
    col4.metric("Active Complaints Filed",showroom_metrics["filed_active"],help="Complaints Filed")
    col5.metric("Active Complaints Against", showroom_metrics["against_active"], help="Compliants Against")
    # ------- Complaints table -------
    comp_against_me, comp_filed = st.columns(2)
    with comp_against_me:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint against {showroom_name}")
        df_against=pd.DataFrame(against)
        st.dataframe(df_against,hide_index=True)
    with comp_filed:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint filed by {showroom_name}")
        df_filed = pd.DataFrame(filed)
        st.dataframe(df_filed,hide_index=True)


def render_admin_dashboard(): 
    '''This method renders landing page for the Admin.'''
    metrics = crud.get_complaints_per_status()
    # ----- Top Metrics -------
    col1,col2,col3,col4,col5,col6 = st.columns(6)
    col1.metric("**Total Complaints**", metrics["total"],border=True,help="Total Complaints Filed This Month")
    col2.metric("**Escalted**", metrics["escalated"],border=True)
    col3.metric("**Resolved**", metrics["resolved"],border=True)
    col4.metric("**Unresolved**",metrics["unresolved"],border=True)
    col5.metric("**Pending(Complainee)**", metrics["pending_complainee"],border=True,help="Pending with Complainee") 
    col6.metric("**Pending(Complainee Station Team)**", metrics["pending_team"],help="Pending with Complainee Station Team",border=True) 