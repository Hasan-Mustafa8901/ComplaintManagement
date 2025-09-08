# pages/admin_panel.py
import streamlit as st
import pandas as pd
from datetime import date
from services.db.database import SessionLocal
from services.db import crud, models
from services.ui.header import render_header
from utils.page_guard import require_login
# from utils.authentication import get_current_user

st.set_page_config(page_title="Admin Panel",page_icon="⚙️")

user= require_login(role="admin")  # any logged-in user can access

# --- Header ---

render_header(username=st.session_state.get("name",""))

st.sidebar.write(user)
if not user:
    st.error("🔒 Please login first.")
    st.stop()

st.title("⚙️ Admin Panel")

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
        options=["All"] + [s.value for s in models.Status]  # get from Enum
    )
    query_text = col4.text_input("Search (customer name...)", "")

# Pagination params
page = st.session_state.get("admin_page", 1)
per_page = st.selectbox("Rows per page", [10,25,50,100],index=0)

# Build filters dict
filters = {}
if dealer != "All":
    filters["dealer"] = session.query(models.Dealership).filter_by(name=dealer).one().dealership_id
if showroom != "All":
    filters["showroom"] = session.query(models.Showroom).filter_by(name=showroom).one().showroom_id
if status != "All":
    filters["status"] = status
if query_text:
    filters["q"] = query_text

offset = (page - 1) * per_page
rows, total = crud.query_complaints(session, filters=filters, offset=offset, limit=per_page)

# --------------------------------------
# 📊 RESULTS TABLE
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
            "Complainant": c.complainant_showroom_rel.name if c.complainant_showroom_rel else "",
            "Complainee": c.complainee_showroom_rel.name if c.complainee_showroom_rel else "",
            "Customer": c.customer.customer_name if c.customer else "",
            "Booking": c.booking.booking_file_number if c.booking else "",
            "Status": c.status.value if c.status else "Escalated",
        })

    df = pd.DataFrame(data)

    st.dataframe(df, use_container_width=True,hide_index=True)

    # Selection: complaint codes instead of IDs
    selected_codes = st.multiselect(
        "Select complaints to act on",
        options=df["Complaint Code"].dropna().tolist()
    )

# --------------------------------------
# 🛠️ ADMIN ACTIONS
# --------------------------------------
st.subheader("Actions")

colA, colB, colC, colD = st.columns(4)

with colA:
    with st.container():
    # Dynamic status change
        new_status = st.selectbox("New Status", [s.value.title() for s in models.Status])
        st.markdown("<div style='height:5px'></div>", unsafe_allow_html=True)  # small spacer
        if st.button("Change Status",use_container_width=True):
            for code in selected_codes:
                comp = session.query(models.Complaint).filter_by(complaint_code=code).first()
                if comp:
                    comp.status = models.Status(new_status)
            session.commit()
            st.success(f"Updated {len(selected_codes)} complaints to {new_status}")

with colB:
    st.markdown("<div style='height:27.5px'></div>", unsafe_allow_html=True)  # small spacer
    if st.button("Set Resolved",use_container_width=True):
        for code in selected_codes:
            comp = session.query(models.Complaint).filter_by(complaint_code=code).first()
            if comp:
                comp.status = models.Status.RESOLVED
        session.commit()
        st.success(f"Marked {len(selected_codes)} complaints as Resolved")

with colC:
    st.markdown("<div style='height:27.5px'></div>", unsafe_allow_html=True)  # small spacer
    if st.button("Export selected to OneDrive",use_container_width=True):
        st.warning("🚧 Export integration not yet implemented.")

with colD:
    st.markdown("<div style='height:27.5px'></div>", unsafe_allow_html=True)  # small spacer
    if st.button("Retry failed exports",use_container_width=True):
        st.warning("🚧 Retry feature coming soon.")

# --------------------------------------
# 📑 PAGINATION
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

session.close()


