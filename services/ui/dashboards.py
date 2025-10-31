import streamlit as st
from services.db import crud
from services.db.models import Role,Employee
import pandas as pd
import time

def render_user_dashboard(user: Employee):
    '''This method renders landing page for USER.'''
    showroom_name = crud.get_showroom_name_by_id(st.session_state["user_showroom_id"])
    showroom_name= str(showroom_name)
    showroom_metrics = crud.complaint_metrics_for_showroom(showroom_name)

    against = crud.get_complaints_against(showroom_name)
    df_against=pd.DataFrame(against)
    if "Status" in df_against.columns:
        df_against["Status"] = df_against["Status"].apply(lambda x: x.value if hasattr(x, "value") else str(x))
    else:
        df_against["Status"]=None

    filed = crud.get_complaints_filed(showroom_name)
    df_filed = pd.DataFrame(filed)
    if "Status" in df_filed.columns:
        df_filed["Status"] = df_filed["Status"].apply(lambda x: x.value if hasattr(x, "value") else str(x))
    else:
        df_filed["Status"]=None

    # ------ Metrics for users -------
    col1,col2,col3,col4,col5 = st.columns(5)
    
    col1.metric(f"Complaints Raised by {showroom_name}",showroom_metrics["filed_this_month"],help=f"Total complaints raised by {showroom_name} (this month)")
    col2.metric(f"Complaints Against {showroom_name}",showroom_metrics["against_this_month"],help=f"Total complaints against {showroom_name} (this month)")
    col3.metric("Total Resolved Complaints", showroom_metrics["resolved_this_month"],help=f"Complaints against {showroom_name} that got resolved (this month)")
    col4.metric(f"Active Complaints Raised by {showroom_name}",showroom_metrics["filed_active"],help=f"Complaints raised by {showroom_name} (that are NOT resolved)")
    col5.metric(f"Active Complaints Against {showroom_name}", showroom_metrics["against_active"], help=f"Compliants Against {showroom_name} (that are NOT resolved)")
    
    # ------- Complaints table -------
    comp_against_me, comp_filed = st.columns(2)
    with comp_against_me:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint against {showroom_name}")
        if df_against.empty:
            st.info(f"No complaints found against {showroom_name}.", icon="ℹ️")  
        else:
            st.dataframe(df_against,row_height=40,hide_index=True)
    with comp_filed:
        # Add a if condition for no Complaints
        st.subheader(f"Complaint Raised by {showroom_name}")
        if df_filed.empty:
            st.info(f"No complaints found against {showroom_name}.", icon="ℹ️")  
        else:
            st.dataframe(df_filed,row_height=40,hide_index=True)
    # ------ Complainee Remarks --------
    colIn,colBut = st.columns([2,1])
    with colIn:
        complainee_remark=st.text_area("**Remarks**",placeholder="Enter your remarks on the complaint",height="stretch")

    with colBut:
        if "Complaint ID" in df_against.columns and not df_against.empty:
            complaint_codes = df_against["Complaint ID"]
            selected_code = st.selectbox("Select Complaint ID", complaint_codes)
            if st.button("Submit Your Remarks", use_container_width=True,
                         disabled=st.session_state.get("submitted",False)):
                success = crud.submit_remarks(remark=complainee_remark,code=selected_code,
                                              submitted_by="complainee",complainee_name=str(st.session_state["name"]))
                if success:
                    st.session_state["submitted"]=True
                    st.success("Remark Recorded.")
                else:
                    st.error("Failed to record remark.")

        else:
            st.markdown("<div style='height:28px;'></div>",unsafe_allow_html=True)
            st.info(f"No complaints found against {showroom_name}.", icon="ℹ️")


def render_admin_dashboard(): 
    '''This method renders landing page for the Admin.'''
    metrics = crud.get_complaints_per_status()
    # ----- Top Metrics -------
    col01,col02,col03,col04,col05,col06 = st.columns(6)

    col01.metric("**Total Complaints**", metrics["total"],border=True,help="Total Complaints Filed This Month")
    col02.metric("**Escalted**", metrics["escalated"],border=True)
    col03.metric("**Resolved**", metrics["resolved"],border=True)
    col04.metric("**Unresolved**",metrics["unresolved"],border=True)
    col05.metric("**Pending(Complainee)**", metrics["pending_complainee"],border=True,help="Pending with Complainee") 
    col06.metric("**Pending(Complainee Station Team)**", metrics["pending_team"],help="Pending with Complainee Station Team",border=True) 
    
    col11,col12,col13 = st.columns(3)

    with col11:
        comps_per_user= crud.number_of_complaints_per_aa()
        df_comps_per_user=pd.DataFrame(comps_per_user)
        st.dataframe(df_comps_per_user,row_height=40,hide_index=True)
