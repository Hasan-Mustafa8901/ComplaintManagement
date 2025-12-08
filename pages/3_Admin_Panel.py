# pages/admin_panel.py
import streamlit as st
import pandas as pd
from services.db import query
from services.db.models import Role
from services.db.database import SessionLocal
from services.db import models
from services.ui.header import render_header
from services.ui.dashboards import render_complaint_form
from utils.authentication import hash_password
from services.graph.folder_utils import get_my_drive_id
from services.graph.file_handler import append_row
from services.graph.file_picker import resolve_path_to_item_id
import time
from utils.session import init_auth_state   

init_auth_state()
st.set_page_config(page_title="Admin Panel",page_icon=":material/manage_accounts:",layout="wide")


# --- Header ---

render_header(username=st.session_state.get("name",""))
st.markdown("""
<style>
/* Remove extra space between custom header and Streamlit content */
.block-container {
    padding-top: 0.9rem !important;  /* reduce from default ~6rem */
}
</style>
""", unsafe_allow_html=True)
if st.session_state.get("authentication_status") and st.session_state.get("role") == "admin":

    with st.sidebar:
        with st.container(border=True,gap=None,vertical_alignment="distribute"):
            st.write(f"**Name** : {st.session_state.get("name","")}")
            st.write(f"**Username** : {st.session_state.get("username","")}")
            st.write(f"**Role** : {st.session_state.get("role","")}")

    st.title(":material/manage_accounts: Admin Panel")

    session = SessionLocal()

    # --------------------------------------
    #                FILTERS
    # --------------------------------------
    with st.expander("Filters", expanded=True):
        col1, col2, col3, col4 = st.columns([2,2,2,3])
        dealer = col1.selectbox(
            "Dealership",
            options=["All"] + [d.name for d in session.query(models.Dealership).all()]
        )
        showroom = col2.selectbox(
            "Showroom",
            options=["All"] + [s.name for s in session.query(models.Showroom).all()]
        )
        status = col3.selectbox(
        "Status",
        options=["All"] + list(models.Status),
        format_func=lambda x: x if isinstance(x, str) else x.value
        )
        query_text = col4.text_input("Search (customer name...)", "")

    # Pagination params
    page = st.session_state.get("admin_page", 1)
    per_page = st.selectbox("Rows per page", [10,25,50,100],index=0)

    # Build filters dict
    filters = {}
    if str(dealer) != "All":
        filters["dealer"] = session.query(models.Dealership).filter_by(name=dealer).one().dealership_id
    if str(showroom) != "All":
        filters["showroom"] = session.query(models.Showroom).filter_by(name=showroom).one().showroom_id
    if status != "All":
        filters["status"] = status
    if query_text:
        filters["q"] = query_text

    offset = (page - 1) * per_page
    rows, total = query.query_complaints(filters=filters, offset=offset, limit=per_page)

    # --------------------------------------
    # RESULTS TABLE
    # --------------------------------------
    if not rows:
        st.info("No Complaints Found. Try adjusting filters or add new complaints.")
        df = pd.DataFrame()
        selected_codes = []
    else:
        data = []
        for c in rows:
            data.append({
                "Complaint Code": getattr(c, "complaint_code", None),
                "Complaint Date" : getattr(c, "date_of_complaint", None),
                "Complainant": c.complainant_showroom_rel.name if c.complainant_showroom_rel else "",
                "Complainee": c.complainee_showroom_rel.name if c.complainee_showroom_rel else "",
                "Customer": c.customer.customer_name if c.customer else "",
                "Customer Number" : c.customer.contact_number if c.customer else "",
                "Address" : c.customer.address if c.customer else "",
                "City" : c.customer.city if c.customer else "",
                "PIN" : c.customer.pin_code if c.customer else "",
                "Status": c.status.value if c.status else "Escalated", #type:ignore
                "Complainee Remarks" : getattr(c,"remark_complainee_aa",None),
                "Final Remarks" : getattr(c,"remark_admin",None),
                "Flag" : c.flag.value if c.flag else None,              #type:ignore
            })

        df = pd.DataFrame(data)

        st.dataframe(df, use_container_width=True, hide_index=True, row_height=40, selection_mode="multi-row")

        # Selection: complaint codes instead of IDs
        selected_codes = st.multiselect(
            "**Select complaints to act on**",
            options=df["Complaint Code"].dropna().tolist()
        )

    # --------------------------------------
    # ADMIN ACTIONS
    # --------------------------------------
    st.subheader("Actions")

    colA, colB, colC = st.columns([1,2,1])

    with colA:
        with st.container():
        # Dynamic status change
            new_status = st.selectbox("New Status", [s.value.title() for s in models.Status])
            # st.markdown("<div style='height:5px'></div>", unsafe_allow_html=True)  # small spacer
            if st.button("Change Status",use_container_width=True):
                for code in selected_codes:
                    comp = session.query(models.Complaint).filter_by(complaint_code=code).first()
                    if comp:
                        comp.status = models.Status(new_status) # type:ignore
                session.commit()
                st.success(f"Updated {len(selected_codes)} complaints to {new_status}")
            
            st.markdown("<div style='height:2px'></div>", unsafe_allow_html=True)  # small spacer
            if st.button("Set Resolved",use_container_width=True):
                for code in selected_codes:
                    comp = session.query(models.Complaint).filter_by(complaint_code=code).first()
                    if comp:
                        comp.status = models.Status.RESOLVED #type:ignore
                        comp.flag = models.Flag.GREEN   #type:ignore
                session.commit()
                st.success(f"Marked {len(selected_codes)} complaint{"s" if len(selected_codes)>1 else ""} as Resolved")
                time.sleep(1)
                st.rerun()

    with colB:
        admin_remarks = st.text_area(":blue[**Admin Remarks**]", placeholder="Enter Your remarks here",height="stretch")
        if st.button("Submit Your Remarks"):
            if len(selected_codes)==0:
                st.warning("Select a complaint to add remarks to.")
            elif len(selected_codes)>1:
                st.warning("Select a single file to add remarks to.")
            else:
                success = query.submit_remarks(admin_remarks,selected_codes[0],"admin")
                if success:
                    st.success("Remark Recorded.")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Failed to record remark.")



    with colC:
        # st.markdown("<div style='height:27.5px'></div>", unsafe_allow_html=True)  # small spacer
        flags = [f.value.title() for f in models.Flag]
        selected_flag = st.selectbox("Flag",options=["Select Flag"]+flags)
        
        if st.button("Set Flag",use_container_width=True):
            for code in selected_codes:
                    comp = session.query(models.Complaint).filter_by(complaint_code=code).first()
                    if comp:
                        comp.flag = models.Flag(selected_flag)   #type:ignore
            session.commit()
            st.success(f"Marked {len(selected_codes)} complaint{"s" if len(selected_codes)>1 else ""} set as {selected_flag}")
            time.sleep(1)
            st.rerun()
    with st.expander("Export to OneDrive"):
        complaints = query.get_entire_complaint_data(selected_codes)
        col1,col2,col3 = st.columns([1,1,1])
        with col1:
            file_path = st.text_input("**Save to File**", value="H/Hyundai/Master Complaint Register.xlsx",placeholder="Enter File Path")
        with col2:
            sheet_name = st.text_input("**Sheet Name**", value="Complaints Out",placeholder="Enter Sheet Name")
        with col3:
            st.markdown("<div style='height:27px'></div>", unsafe_allow_html=True)  # small spacer
            if st.button("Export",use_container_width=True):
                try:
                    user_id = st.session_state["employee_id"]
                    drive_id = get_my_drive_id(user_id)
                    res = False
                    for complaint in complaints:
                        item_id = resolve_path_to_item_id(drive_id,file_path,user_id)
                        res = append_row(drive_id,item_id,user_id,sheet_name,complaint)
                    if res:
                        st.success("Successfully Written to Excel.")
                except Exception as e:
                    st.error(f"Error: {e}",icon="❌")
    
    col_code, col_review = st.columns([1,4])
    with col_code:
        # options = [] if complaint_codes is None else complaint_codes.tolist()
        selected_code = st.selectbox("Select Complaint ID", selected_codes, key="complaint-code")
    
    with col_review:
        st.markdown("<div style='height:28px;'></div>",unsafe_allow_html=True)
        with st.container(border=True):
            if selected_code:
                render_complaint_form([selected_code])
            else:
                st.info("No Complaints Selected")
                
# --------------------------------------
#             Pagination
# --------------------------------------
    total_pages = (total + per_page - 1) // per_page
    st.write(f"Page {page} / {total_pages} — {total} results")
    prev, *n,next_ = st.columns(4)
    if prev.button("⬅ \t Prev",use_container_width=True):
        st.session_state.admin_page = max(1, page-1)
        st.rerun()
    if next_.button("Next \t ➡",use_container_width=True):
        st.session_state.admin_page = min(total_pages, page+1)
        st.rerun()

# --------------------------------------
#           Employee Management
# --------------------------------------
    # Fetch Employees
    employees = query.get_all_employees(session=session)
    # Converting it to dataframe
    employees_df = pd.DataFrame([{
        "employee_id": e.employee_id,
        "name": e.name,
        "username": e.username,
        "role": e.role.value if e.role else None,   # ✅ store Enum as string #type:ignore
        "Showroom":e.showroom.name if e.showroom else None
    } for e in employees])

    showrooms = session.query(models.Showroom).all()
    showroom_names = [s.name for s in showrooms]
    showroom_map = {s.name : s.showroom_id for s in showrooms} # id -> Name
    st.subheader("Employee Records")
    edited_df = st.data_editor(
        employees_df,
        num_rows="dynamic",
        use_container_width=True,
        key="employee_editor",
        hide_index=True,
        column_config={
            "role": st.column_config.SelectboxColumn(
                "Role",
                options=[r.value for r in models.Role],   # ✅ use Enum values directly
                required=True
            ),
            "showroom": st.column_config.TextColumn(
                "Showroom"
            )
        }
    )
    col1, col2, col3 = st.columns([1,2,1])

    with col1:
        st.markdown("<div style='height: 27.5px'></div>",unsafe_allow_html=True)
        if st.button("💾 Save Changes", use_container_width=True):
            changes = edited_df.to_dict("records")

            for row in changes:
                emp_id = row["employee_id"]
                role = models.Role(row["role"])  # convert back to Enum
                showroom_name = row.get("Showroom")
                employee = session.query(query.Employee).filter_by(employee_id=emp_id).first()

                if not employee:
                    st.warning(f"Employee ID {emp_id} not found. New users cannot be added here.",icon="⚠️")
                    continue

                showroom_obj = None
                if role == models.Role.ADMIN:
                    # Admins can have no showroom
                    if showroom_name:
                        showroom_obj = session.query(models.Showroom).filter_by(name=showroom_name).first()
                        if not showroom_obj:
                            st.warning(f"Showroom '{showroom_name}' not found in database! (Admin {row['name']})",icon="⚠️")
                else:
                    # Non-admins must have a valid showroom
                    if showroom_name:
                        showroom_obj = session.query(models.Showroom).filter_by(name=showroom_name).first()
                        if not showroom_obj:
                            st.error(f"Showroom '{showroom_name}' not found in database for employee {row['name']}. Skipping update.",icon="❌")
                            continue
                    else:
                        st.error(f"Employee {row['name']} must be assigned a showroom (role = {role.value}). Skipping update.",icon="❌")
                        continue

                # ✅ Update existing employee
                employee.name = row["name"]
                employee.username = row["username"]
                employee.role = role # type:ignore
                employee.showroom = showroom_obj  # Can be None if ADMIN

            session.commit()
            st.success("✅ Employee records updated successfully!")

    with col2:
        del_emp_id = st.text_input("**Employee ID to be Deleted**")

    with col3:
        st.markdown("<div style='height: 27.5px'></div>", unsafe_allow_html=True)

        @st.dialog("⚠️ Confirm Deletion")
        def confirm_delete(emp_id):
            st.write(f"Are you sure you want to delete **{emp_id}** from the records?")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("✅ Yes, Delete", use_container_width=True):
                    user = session.query(models.Employee).filter_by(employee_id=emp_id).first()
                    if user:
                        session.delete(user)
                        session.commit()
                        # Make success span full width
                        st.success(f"Employee '{user.name}' deleted successfully.", icon="✅")
                        time.sleep(1.5)
                        st.rerun()
                    else:
                        st.error(f"No employee found with ID {emp_id}", icon="🚫")
            with col_b:
                if st.button("❌ Cancel", use_container_width=True):
                    st.rerun()

        # Main delete button (with validation check)
        if st.button(":red[Delete From Record]", use_container_width=True):
            if not del_emp_id:
                st.error("Please enter an Employee ID before deleting.", icon="⚠️")
            else:
                confirm_delete(del_emp_id)



    # --------------------------------------
    # ➕ Add New Employee
    # --------------------------------------
    st.subheader("Add New Employee")

    # Fetch all showrooms for dropdown
    showroom_options = {s.name: s.showroom_id for s in showrooms}

    with st.form("add_employee_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_name = st.text_input("Full Name", key="new_name")
            new_username = st.text_input("Username", key="new_username")

            # Showroom selectbox (only enabled for non-admin roles)
            # Placeholder default value
            new_showroom = st.selectbox(
                "Showroom",
                options=["Select Showroom"] + list(showroom_options.keys()),
                key="new_showroom"
            )

        with col2:
            new_role = st.selectbox(
                "Role",
                options=[r.value for r in models.Role],
                key="new_role"
            )
            new_password = st.text_input("Password", type="password", key="new_password")

        submitted = st.form_submit_button("➕ Create Employee")

        if submitted:
            if not new_name or not new_username or not new_password:
                st.error("❌ Name, Username, and Password are required.")
            else:
                # Check if username already exists
                existing = session.query(models.Employee).filter_by(username=new_username).first()
                if existing:
                    st.error(f"⚠️ Username '{new_username}' already exists.")
                else:
                    # Handle Admin role → no showroom assignment
                    if new_role == models.Role.ADMIN.value:
                        showroom_id = None
                    else:
                        if new_showroom == "Select Showroom": # type:ignore
                            st.error("⚠️ Please select a showroom for non-admin employees.")
                            st.stop()
                        showroom_id = showroom_options[new_showroom] # type:ignore

                    # Create the employee record
                    new_emp = models.Employee(
                        name=new_name,
                        username=new_username,
                        role=models.Role(new_role),
                        password_hash=hash_password(new_password),
                        showroom_id=showroom_id,
                    )
                    session.add(new_emp)
                    session.commit()

                    st.success(
                        f"✅ Employee '{new_name}' created successfully "
                        f"{'as Admin' if new_role == models.Role.ADMIN.value else f'in {new_showroom} as {new_role}'}."
                    )
                    time.sleep(2)
                    st.rerun()

    session.close()

elif st.session_state["authentication_status"] and st.session_state.get("role") != Role.ADMIN:
    st.info("You don't have access to this page",icon="ℹ️")

elif st.session_state["authentication_status"] is False:
    st.error("You need to authenticate with correct credentials",icon="❌")
elif st.session_state["authentication_status"] is None:
    st.warning("You need to authenticate",icon="🔒")
