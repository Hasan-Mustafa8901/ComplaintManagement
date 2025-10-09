from datetime import datetime
from .models import Dealership, Showroom, Complaint, Employee,DailyBooking 
from .database import SessionLocal
from sqlalchemy import func,cast,String,and_,or_,extract
from sqlalchemy.orm import Session,joinedload,aliased
from datetime import datetime,date
from . import models
from typing import cast
import pandas as pd

def get_all_dealerships():
    session = SessionLocal()
    try:
        dealerships = session.query(Dealership).all()
        return dealerships
    finally:
        session.close()


def get_showrooms_by_dealership(dealership: str):
    session = SessionLocal()
    try:
        dealer = session.query(Dealership).filter_by(name=dealership).first()
        if dealer:
            return [s.name for s in dealer.showrooms]
        return []
    finally:
        session.close()


def get_dealership_id_by_name(session: Session, name: str):
    dealer = session.query(Dealership).filter_by(name=name).first()
    return dealer.dealership_id if dealer else None

def get_showroom_id_by_name(session:Session, name:str, dealership_id: int):
    q = session.query(Showroom).filter_by(name=name)    
    if dealership_id:
        q = q.filter_by(dealership_id=dealership_id)
    showroom= q.first()
    return showroom.showroom_id if showroom else None

def get_showroom_name_by_id(showroom_id: int):
    session: Session = SessionLocal()
    try:
        q = session.query(Showroom.name).filter_by(showroom_id = showroom_id).scalar()
        return q
    except Exception as e:
        print("from:get_showroom_name_by_id\n{e}")
        return None
    finally:
        session.close()

def generate_complaint_code(session: Session, complaint: Complaint):
    """Generate complaint code in format: MM/Complainant/Complainee/S.No."""
    month = int(datetime.now().strftime("%m"))

    # --- Complainant showroom ---
    complainant_showroom = None
    if complaint.complainant_showroom_id is not None:
        complainant_showroom = session.get(Showroom, complaint.complainant_showroom_id)
    complainant_code = complainant_showroom.name if complainant_showroom else "NA"

    # --- Complainee showroom/dealership ---
    complainee_showroom = session.get(Showroom, complaint.complainee_showroom_id) if complaint.complainee_showroom_id is not None else None
    complainee_dealership = session.get(Dealership, complaint.complainee_dealership_id) if complaint.complainee_dealership_id is not None else None

    if complainee_showroom:
        complainee_code = complainee_showroom.name
    elif complainee_dealership:
        complainee_code = str(complainee_dealership.name)
        complainee_code = complainee_code.split()[0]+"-X"
    else:
        complainee_code = "X"

    # --- Serial number with monthly reset ---
    if complainant_showroom:
        last_month = cast(int,complainant_showroom.last_serial_month) or 0
        if last_month != month:
            # Reset counter for new month
            complainant_showroom.last_serial_no = 1             #type:ignore
            complainant_showroom.last_serial_month = month      #type:ignore
        else:
            complainant_showroom.last_serial_no += 1            #type:ignore
        serial_no = complainant_showroom.last_serial_no
    else:
        serial_no = 0

    # --- Complaint Code ---
    code = f"{month:02d}/{complainant_code}/{complainee_code}/{serial_no}"

    return code, serial_no

def query_complaints(filters=None, offset=0, limit=50):
    """Queries and retrieves complaints from the database based on various filters.

    This function supports filtering by dealer, showroom, status, customer name, and date range.
    It also handles pagination with `offset` and `limit`.

    Args:
        filters (dict, optional): A dictionary containing filter criteria. Supported keys are:
            - `dealer` (int): Filters by the ID of either the complainant or complainee dealership.
            - `showroom` (int): Filters by the ID of either the complainant or complainee showroom.
            - `status` (str): Filters by the exact status of the complaint.
            - `q` (str): Performs a case-insensitive text search on `customer_name`.
            - `from_date` (datetime): Filters complaints raised on or after this date.
            - `to_date` (datetime): Filters complaints raised on or before this date.
        offset (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 50.

    Returns:
        tuple: A tuple containing:
            - `rows` (list): A list of `models.Complaint` objects matching the criteria,
              ordered by `raised_at`.
            - `total` (int): The total number of complaints matching the filters,
              ignoring pagination.
    """
    session: Session = SessionLocal()
    q = session.query(models.Complaint).options(
        joinedload(models.Complaint.customer),
        joinedload(models.Complaint.booking),
        joinedload(models.Complaint.vehicle),
        joinedload(models.Complaint.filed_by_employee),
        joinedload(models.Complaint.complainant_showroom_rel),
        joinedload(models.Complaint.complainant_dealership_rel),
        joinedload(models.Complaint.complainee_showroom_rel),
        joinedload(models.Complaint.complainee_dealership_rel),
    )

    if filters:
        if filters.get("dealer"):
            dealer_id = filters["dealer"]
            q = q.filter(
                (models.Complaint.complainant_dealership_id == dealer_id) |
                (models.Complaint.complainee_dealership_id == dealer_id)
            )

        if filters.get("showroom"):
            showroom_id = filters["showroom"]
            q = q.filter(
                (models.Complaint.complainant_showroom_id == showroom_id) |
                (models.Complaint.complainee_showroom_id == showroom_id)
            )

        if filters.get("status"):
            q = q.filter(models.Complaint.status == filters["status"])

        if filters.get("q"):  # simple text search over customer name
            q = q.join(models.Customer).filter(
                models.Customer.customer_name.ilike(f"%{filters['q']}%")
            )

        if filters.get("from_date"):
            q = q.filter(models.Complaint.raised_at >= filters["from_date"])
        if filters.get("to_date"):
            q = q.filter(models.Complaint.raised_at <= filters["to_date"])

    total = q.count()
    rows = q.order_by(models.Complaint.raised_at).offset(offset).limit(limit).all()
    return rows, total

def get_entire_complaint_data(complaint_code: list[str]):
    ''''''
    session: Session = SessionLocal()
    try:
        complaints = (
            session.query(models.Complaint)
            .options(
                joinedload(models.Complaint.customer),
                joinedload(models.Complaint.booking),
                joinedload(models.Complaint.quotation),
                joinedload(models.Complaint.vehicle),
                joinedload(models.Complaint.remark),
                joinedload(models.Complaint.filed_by_employee),
                joinedload(models.Complaint.complainant_dealership_rel),
                joinedload(models.Complaint.complainant_showroom_rel),
                joinedload(models.Complaint.complainee_dealership_rel),
                joinedload(models.Complaint.complainee_showroom_rel)
            )
            .filter(models.Complaint.complaint_code.in_(complaint_code))
            .all()
        )
        results = []
        for complaint in complaints:
            results.append({
                "Date of Complaint":complaint.date_of_complaint,
                "Complaint Code": complaint.complaint_code,
                "Status" : complaint.status.value,
                "Risk Category":complaint.flag.value if complaint.flag is not None else None,
                # Complaint Details
                "Complainant Showroom":complaint.complainant_dealership_rel.name if complaint.complainant_dealership_rel else None,
                "Complainant Dealer":complaint.complainant_showroom_rel.name if complaint.complainant_showroom_rel else None,
                "Stationed AA at Complainant": complaint.filed_by_employee.name if complaint.filed_by_employee else None,
                # Customer Details
                "Customer Name" : complaint.customer.customer_name if complaint.customer else None,
                "Relative Name" : complaint.customer.relative_name if complaint.customer else None,
                "Contact Number" : complaint.customer.contact_number if complaint.customer else None,
                "PAN" : complaint.customer.pan if complaint.customer else None,
                "Aadhaar" : complaint.customer.aadhar if complaint.customer else None,
                "DOB" : complaint.customer.date_of_birth if complaint.customer else None,
                "Address" : complaint.customer.address if complaint.customer else None,
                "City" : complaint.customer.city if complaint.customer else None,
                "PIN" : complaint.customer.pin_code if complaint.customer else None,
                # Quotation Details
                "Customer Name.": complaint.customer.customer_name if complaint.quotation else None,
                "Quotation Date": complaint.quotation.quotation_date if complaint.quotation else None,
                "Quotation Number": complaint.quotation.quotation_number if complaint.quotation else None,
                "Ex Showroom Price": complaint.quotation.ex_showroom_price if complaint.quotation else None,
                "Ins.": complaint.quotation.ins if complaint.quotation else None,
                "Regn. & Road Tax": complaint.quotation.road_tax if complaint.quotation else None,
                "TCS": complaint.quotation.tcs if complaint.quotation else None,
                "Acc.": complaint.quotation.acc if complaint.quotation else None,
                "Total Offered Price": complaint.quotation.total_offered_price if complaint.quotation else None,
                "Discount": complaint.quotation.discount if complaint.quotation else None,
                "Net Offered Price": complaint.quotation.total_offered_price if complaint.quotation else None,
                # Booking Details
                "Booking Date":complaint.booking.booking_date if complaint.booking else None,
                "Booking File Number":complaint.booking.booking_file_number if complaint.booking else None,
                "Receipt":complaint.booking.receipt_number if complaint.booking else None,
                # "Booking Amount":complaint.booking.booking_amount if complaint.booking else None,
                "Mode of Payment":complaint.booking.mode_of_payment if complaint.booking else None,
                # "Instrument Date":complaint.booking.instrument_date if complaint.booking else None,
                "Instrument Number":complaint.booking.instrument_number if complaint.booking else None,
                "Bank Name":complaint.booking.bank_name if complaint.booking else None,
                # Vehicle Details
                "Model Name":complaint.vehicle.model_name if complaint.vehicle else None,
                "Variant":complaint.vehicle.variant if complaint.vehicle else None,
                "Color":complaint.vehicle.color if complaint.vehicle else None,
                "Offered Price":complaint.vehicle.offered_price if complaint.vehicle else None,
                # Remarks Details
                "Remarks by Complainant": complaint.remark.remarks_complainant if complaint.remark else None,
                "Remarks by AA at Complainant": complaint.remark.remarks_complainant_aa if complaint.remark else None,
                # Complainee Deatails
                "Complainee Dealership":complaint.complainee_dealership_rel.name if complaint.complainee_dealership_rel else None,
                "Complainee Showroom":complaint.complainee_showroom_rel.name if complaint.complainee_showroom_rel else None,
                "AA at Complainee":complaint.remark.aa_complainee if complaint.remark else None,
                # Final Conclusion
                "Final Conclusion by us":complaint.remark_admin if complaint.remark_admin is None else None
            })
        return results
    finally:
        session.close()

def get_all_employees(session: Session):
    return session.query(Employee).all()

def complaint_metrics_for_showroom(showroom_name: str):
    """
    For The User Dashboard.
    Returns dictionary:
      - filed_this_month: complaints filed by showroom this month (count)
      - against_this_month: complaints against showroom this month (including broadcasts)
      - filed_active: filed this month where status != RESOLVED
      - against_active: against this month where status != RESOLVED
      - resolved_this_month: complaints against this showroom that got resolved (this month)
    Date-bounds use a start/end date to be DB-portable (SQLite & Postgres).
    """
    session: Session = SessionLocal()
    try:
        showroom = session.query(Showroom).filter(Showroom.name == showroom_name).first()
        if not showroom:
            return {
                "filed_this_month": 0,
                "against_this_month": 0,
                "filed_active": 0,
                "against_active": 0,
                "resolved_this_month": 0
            }

        sid = showroom.showroom_id
        today = date.today()
        start_of_month = date(today.year, today.month, 1)
        # compute start of next month
        if today.month == 12:
            start_of_next_month = date(today.year + 1, 1, 1)
        else:
            start_of_next_month = date(today.year, today.month + 1, 1)

        # helper to avoid None from scalar()
        def _safe_count(q):
            return int(q.scalar() or 0)

        # filed this month (explicit complainant == sid)
        filed_this_month_q = session.query(func.count(Complaint.complaint_id)).filter(
            Complaint.complainant_showroom_id == sid,
            Complaint.raised_at >= start_of_month,
            Complaint.raised_at < start_of_next_month
        )
        filed_this_month = _safe_count(filed_this_month_q)

        filed_active_q = session.query(func.count(Complaint.complaint_id)).filter(
            Complaint.complainant_showroom_id == sid,
            Complaint.raised_at >= start_of_month,
            Complaint.raised_at < start_of_next_month,
            Complaint.status != models.Status.RESOLVED
        )
        filed_active = _safe_count(filed_active_q)

        # against this month: explicit matches OR broadcast rows (complainee IS NULL and complainant != sid)
        against_base_filter = and_(
            Complaint.raised_at >= start_of_month,
            Complaint.raised_at < start_of_next_month
        )

        against_this_month_q = session.query(func.count(Complaint.complaint_id)).filter(
            against_base_filter,
            or_(
                Complaint.complainee_showroom_id == sid,
                and_(Complaint.complainee_showroom_id.is_(None), Complaint.complainant_showroom_id != sid)
            )
        )
        against_this_month = _safe_count(against_this_month_q)

        against_active_q = session.query(func.count(Complaint.complaint_id)).filter(
            against_base_filter,
            or_(
                Complaint.complainee_showroom_id == sid,
                and_(Complaint.complainee_showroom_id.is_(None), Complaint.complainant_showroom_id != sid)
            ),
            Complaint.status != models.Status.RESOLVED
        )
        against_active = _safe_count(against_active_q)

        resolved_this_month_q = session.query(func.count(Complaint.complaint_id)).filter(
            against_base_filter,
            or_(
                Complaint.complainee_showroom_id == sid,
                and_(Complaint.complainee_showroom_id.is_(None), Complaint.complainant_showroom_id != sid)
            ),
            Complaint.status == models.Status.RESOLVED
        )
        resolved_this_month = _safe_count(resolved_this_month_q)

        return {
            "filed_this_month": filed_this_month,
            "against_this_month": against_this_month,
            "filed_active": filed_active,
            "against_active": against_active,
            "resolved_this_month": resolved_this_month
        }
    finally:
        session.close()

def get_complaints_per_status():
    """Returns the number of complaints, total and at each status."""
    session:Session = SessionLocal()
    today = date.today()
    current_year, current_month = today.year, today.month
    
    try:
        total = session.query(func.count(Complaint.complaint_id)).filter(
            extract("year", Complaint.raised_at) == str(current_year),
            extract("month", Complaint.raised_at) == f"{current_month:02d}").scalar()

        escalated = session.query(func.count(Complaint.complaint_id)).filter(
            extract("year", Complaint.raised_at) == str(current_year),
            extract("month", Complaint.raised_at) == f"{current_month:02d}",
            Complaint.status==models.Status.ESCALATED).scalar()

        unresolved = session.query(func.count(Complaint.complaint_id)).filter(
            extract("year", Complaint.raised_at) == str(current_year),
            extract("month", Complaint.raised_at) == f"{current_month:02d}",
            Complaint.status==models.Status.UNRESOLVED
        ).scalar()

        resolved = session.query(func.count(Complaint.complaint_id)).filter(
            extract("year", Complaint.raised_at) == str(current_year),
            extract("month", Complaint.raised_at) == f"{current_month:02d}",
            Complaint.status==models.Status.RESOLVED
        ).scalar()

        pending_complainee = session.query(func.count(Complaint.complaint_id)).filter(
            extract("year", Complaint.raised_at) == str(current_year),
            extract("month", Complaint.raised_at) == f"{current_month:02d}",
            Complaint.status==models.Status.PENDING_WITH_COMPLAINEE
        ).scalar()

        pending_team = session.query(func.count(Complaint.complaint_id)).filter(
            extract("year", Complaint.raised_at) == str(current_year),
            extract("month", Complaint.raised_at) == f"{current_month:02d}",
            Complaint.status==models.Status.PENDING_WITH_COMPLAINEE_STATION_TEAM
        ).scalar()
        return {
            "total" : total,
            "escalated":escalated,
            "unresolved":unresolved,
            "resolved" : resolved,
            "pending_complainee" : pending_complainee,
            "pending_team":pending_team
        }

    finally:
        session.close()

def fetch_user_credentials():
    session: Session = SessionLocal()
    try:
        users = session.query(Employee.employee_id,
                            Employee.name,
                            Employee.password_hash,
                            Employee.username,
                            Employee.role,
                            Employee.showroom_id,
                            Employee.is_logged_in).all()

        credentials = {"usernames":{}}
        for user in users:
            credentials["usernames"][user.username]={
                "name":user.name,
                "password":user.password_hash,
                "role":user.role.value,
                "showroom_id":user.showroom_id,
                "employee_id":user.employee_id,
                "is_logged_in":user.is_logged_in,
            }
        return credentials
    except Exception as e:
        print(f"Error: {e}")
    finally:
        session.close()

def number_of_complaints_per_aa():
    """Returns the number of complaints filed by each user (unique by user_id) for the current month."""
    session: Session = SessionLocal()
    today = date.today()
    current_year, current_month = today.year, today.month

    try:
        results = (
            session.query(
                models.Employee.name.label("Employee Name"),
                func.count(models.Complaint.complaint_id).label("Complaint Count")
            )
            .join(models.Employee, models.Complaint.raised_by == models.Employee.employee_id)  # FK: Complaint.raised_by → User.user_id
            .filter(
                func.extract("year", models.Complaint.raised_at) == current_year,
                func.extract("month", models.Complaint.raised_at) == current_month,
            )
            .group_by(models.Employee.employee_id, models.Employee.name)  # <-- group by both
            .all()
        )
        return results
    finally:
        session.close()

# ---------------------------
# Complaints Against Showroom
# ---------------------------

def get_complaints_against(showroom_name: str):
    """
    Complaints where `showroom_name` is the complainee (explicit) OR
    are broadcast complaints (complainee is NULL) — these should also be considered
    'against' every showroom except the complainant itself.
    Only returns complaints with Status != RESOLVED.
    """
    Complainant = aliased(models.Showroom)
    Complainee = aliased(models.Showroom)
    session: Session = SessionLocal()
    try:
        # get target showroom id
        showroom = session.query(models.Showroom).filter(models.Showroom.name == showroom_name).first()
        if not showroom:
            return []

        sid = showroom.showroom_id

        q = (
            session.query(
                models.Complaint.complaint_code.label("Complaint ID"),
                Complainant.name.label("Complainant"),
                models.Customer.customer_name.label("Customer Name"),
                models.Customer.contact_number.label("Customer Number"),
                models.Customer.address.label("Address"),
                models.Customer.city.label("City"),
                models.Customer.pin_code.label("Pin"),
                models.Complaint.status.label("Status")
            )
            .select_from(models.Complaint)
            # complainant may be NULL in some edge-cases -> we outerjoin
            .outerjoin(Complainant, models.Complaint.complainant_showroom_id == Complainant.showroom_id)
            # complainee is either explicit match OR NULL meaning broadcast
            .outerjoin(Complainee, models.Complaint.complainee_showroom_id == Complainee.showroom_id)
            .join(models.Customer, models.Complaint.customer_id == models.Customer.customer_id)
            .outerjoin(models.Booking, models.Complaint.booking_id == models.Booking.booking_id)
            .filter(
                # include explicit matches OR broadcast rows where complainant isn't the same showroom
                or_(
                    models.Complaint.complainee_showroom_id == sid,
                    and_(
                        models.Complaint.complainee_showroom_id.is_(None),
                        models.Complaint.complainant_showroom_id != sid
                    )
                ),
                models.Complaint.status != models.Status.RESOLVED
            )
            .order_by(models.Complaint.complaint_code)
        )
        return q.all()
    finally:
        session.close()
# ---------------------------
# Complaints Filed by Showroom
# ---------------------------
def get_complaints_filed(showroom_name: str):
    """Complaints where this showroom is the complainant and the complaints are not resolved."""
    ComplainantShowroom = aliased(models.Showroom)
    ComplaineeShowroom = aliased(models.Showroom)
    session: Session = SessionLocal()
    try:
        q = (
            session.query(
            models.Complaint.complaint_code.label("Complaint ID"),
            ComplaineeShowroom.name.label("Complainee"),
            models.Customer.customer_name.label("Customer Name"),
            models.Complaint.status.label("Status")
            )
        .select_from(models.Complaint) 
        .outerjoin(ComplaineeShowroom,
                models.Complaint.complainee_showroom_id == ComplaineeShowroom.showroom_id) 
        .join(models.Customer, models.Complaint.customer_id == models.Customer.customer_id) 
        .join(ComplainantShowroom, models.Complaint.complainant_showroom_id == ComplainantShowroom.showroom_id) 
        .filter(ComplainantShowroom.name == showroom_name,
                Complaint.status != models.Status.RESOLVED)
        )
        return q.all()
    finally:
        session.close()

def submit_remarks(remark: str, code: str, submitted_by: str, complainee_name: str | None = None) -> bool:
    if not remark or not code:
        return False

    session = SessionLocal()
    now = datetime.now().strftime("%#d %b %I:%M %p")
    try:
        complaint = session.query(Complaint).filter(
            Complaint.complaint_code == code
        ).first()

        if not complaint:
            return False

        if submitted_by == "admin":
            complaint.remark_admin = remark #type:ignore

        elif submitted_by == "complainee":
            new_entry = f"{complainee_name} ({now}): {remark}" if complainee_name else remark
            if complaint.remark_complainee_aa is None:
                complaint.remark_complainee_aa = new_entry #type:ignore
            else:
                complaint.remark_complainee_aa += f"\n{new_entry}"  #type:ignore
        else:
            return False

        session.commit()
        return True

    except Exception as e:
        session.rollback()
        print(f"[submit_remarks] Error: {e}")
        return False

    finally:
        session.close()

def get_daily_booking_summary_with_defaults(start_date, end_date):
    """
    Returns a pivoted table (Date as index, Showroom as columns, Bookings as values)
    for the given date range. If no data exists for today's date, it still shows the 
    expected columns (showrooms) with None bookings.
    """
    session: Session = SessionLocal()

    showrooms = session.query(Showroom.name).all()
    showroom_names = [s[0] for s in showrooms]

    result = (
        session.query(
            DailyBooking.date,
            Showroom.name.label("Showroom"),
            DailyBooking.number_bookings.label("Bookings")
        )
        .join(Showroom, Showroom.showroom_id == DailyBooking.showroom_id)
        .filter(DailyBooking.date.between(start_date, end_date))
        .order_by(DailyBooking.date)
        .all()
    )

    if result:
        df = pd.DataFrame(result, columns=["Date", "Showroom", "Bookings"])
        pivot_df = (
            df.pivot_table(
                index="Date",
                columns="Showroom",
                values="Bookings",
                aggfunc="sum",
                fill_value=None  # 👈 show None instead of 0
            ).sort_index()
        )
    else:
        pivot_df = pd.DataFrame(None, index=[pd.to_datetime(date.today())], columns=showroom_names)
        pivot_df.index.name = "Date"

    for showroom in showroom_names:
        if showroom not in pivot_df.columns:
            pivot_df[showroom] = None

    pivot_df = pivot_df[sorted(showroom_names)]

    pivot_df.index = pd.to_datetime(pivot_df.index, errors="coerce").strftime("%d-%m-%Y")

    return pivot_df

# def get_booking_summary_with_group_totals(start_date, end_date):
#     """
#     Returns booking summary (Date × Showrooms) with dealership-wise total columns 
#     inserted immediately after each group of showrooms (e.g., BR-Total after BR-*).
#     """
#     session = SessionLocal()
#     try:
#         showrooms = session.query(Showroom.name).all()
#         showroom_names = [s[0] for s in showrooms]
#     # --- Fetch booking data
#         rows = session.query(
#             DailyBooking.date,
#             Showroom.name.label("Showroom"),
#             DailyBooking.number_bookings.label("Bookings")
#         ).join(Showroom, Showroom.showroom_id == DailyBooking.showroom_id)\
#          .filter(DailyBooking.date.between(start_date, end_date))\
#          .order_by(DailyBooking.date)\
#          .all()


#         if rows:
#             df = pd.DataFrame(rows, columns=["Date", "Showroom", "Bookings"])

#         # --- Pivot the data into a table: Date × Showroom
#             pivot_df = (
#                 df.pivot_table(
#                     index="Date",
#                     columns="Showroom",
#                     values="Bookings",
#                     aggfunc="sum",
#                     fill_value=None
#                 ).sort_index()
#             )

#             # --- Define dealership groups
#             groups = {
#                 "BR": ["BR-SHN", "BR-MHN", "BR-GNR"],
#                 "JSV": ["JSV-GMT", "JSV-RR"],
#                 "SAS": ["SAS-STR", "SAS-KPR", "SAS-TLB", "SAS-ARJ"]
#             }

#             # --- Add group totals and maintain order
#             final_cols = []
#             for group_name, cols in groups.items():
#                 existing_cols = [c for c in cols if c in pivot_df.columns]
#                 if existing_cols:
#                     # Add the existing columns
#                     final_cols.extend(existing_cols)
#                     # Create a new total column
#                     pivot_df[f"{group_name}-Total"] = pivot_df[existing_cols].sum(axis=1, numeric_only=True)
#                     # Add the total column name to the final order
#                     final_cols.append(f"{group_name}-Total")

#             # --- Ensure all columns are included
#             remaining_cols = [c for c in pivot_df.columns if c not in final_cols]
#             final_cols.extend(remaining_cols)

#             # --- Reorder columns
#             pivot_df = pivot_df[final_cols]

#             pivot_df.index = pd.to_datetime(pivot_df.index, errors="coerce").strftime("%d-%m-%Y")

#             return pivot_df
#         else:
#             pivot_df = pd.DataFrame(None, index=[pd.to_datetime(date.today())], columns=showroom_names)
#             pivot_df.index.name = "Date"

#         for showroom in showroom_names:
#             if showroom not in pivot_df.columns:
#                 pivot_df[showroom] = None

#         pivot_df = pivot_df[sorted(showroom_names)]

#         pivot_df.index = pd.to_datetime(pivot_df.index, errors="coerce").strftime("%d-%m-%Y")

#         return pivot_df

#     finally:
#         session.close()

def get_booking_summary_with_group_totals(start_date, end_date):
    """
    Returns a static booking summary (Date × Showrooms) with dealership-wise total columns
    inserted immediately after each group of showrooms (e.g., BR-Total after BR-*).
    Missing data shows None instead of 0.
    """
    session = SessionLocal()
    try:
        # --- Define dealership groups
        groups = {
            "BR": ["BR-SHN", "BR-MHN", "BR-GNR"],
            "JSV": ["JSV-GMT", "JSV-RR"],
            "SAS": ["SAS-STR", "SAS-KPR", "SAS-TLB", "SAS-ARJ"]
        }

        # Flatten all showroom names from groups
        showroom_names = [s for group in groups.values() for s in group]

        # --- Fetch data
        rows = (
            session.query(
                DailyBooking.date,
                Showroom.name.label("Showroom"),
                DailyBooking.number_bookings.label("Bookings")
            )
            .join(Showroom, Showroom.showroom_id == DailyBooking.showroom_id)
            .filter(DailyBooking.date.between(start_date, end_date))
            .order_by(DailyBooking.date)
            .all()
        )

        # --- Create pivot table if data exists
        if rows:
            df = pd.DataFrame(rows, columns=["Date", "Showroom", "Bookings"])
            pivot_df = (
                df.pivot_table(
                    index="Date",
                    columns="Showroom",
                    values="Bookings",
                    aggfunc="sum",
                )
                .sort_index()
                .reindex(columns=showroom_names)
            )
        else:
            # --- No data: show current date with None values
            pivot_df = pd.DataFrame(None, index=[pd.to_datetime(date.today())], columns=showroom_names)
            pivot_df.index.name = "Date"

        # --- Add group total columns
        for group_name, cols in groups.items():
            pivot_df[f"{group_name}-Total"] = pivot_df[cols].sum(axis=1, numeric_only=True)
            # Replace NaN with None to keep consistency
            pivot_df[f"{group_name}-Total"] = pivot_df[f"{group_name}-Total"].where(
                pd.notnull(pivot_df[f"{group_name}-Total"]), None
            )

        # --- Reorder columns to keep totals right after each group
        ordered_cols = []
        for group_name, cols in groups.items():
            ordered_cols.extend(cols)
            ordered_cols.append(f"{group_name}-Total")
        pivot_df = pivot_df[ordered_cols]

        # --- Format date
        pivot_df.index = pd.to_datetime(pivot_df.index, errors="coerce").strftime("%d-%m-%Y")

        # --- Add final total row (sum across all dates)
        total_row = pivot_df.sum(numeric_only=True)
        total_row.name = "Total"
        pivot_df = pd.concat([pivot_df, total_row.to_frame().T])

        # Replace 0s with None for visual clarity
        pivot_df = pivot_df.where(pivot_df != 0, None)

        return pivot_df

    finally:
        session.close()
