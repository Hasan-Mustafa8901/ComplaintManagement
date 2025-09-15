from .models import Dealership, Showroom, Complaint, Employee
from .database import SessionLocal
from sqlalchemy import func,cast,String
from sqlalchemy.orm import Session,joinedload,aliased
from datetime import datetime,date
from . import models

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

def generate_complaint_code(session: Session, complaint):
    showroom = session.query(Showroom).get(complaint.complainant_showroom_id)
    if showroom is None:
        raise ValueError("Invalid complainant showroom_id")
    showroom.last_serial_no += 1
    serial = showroom.last_serial_no

    month = datetime.now().strftime("%m")   # e.g., 09
    complainant = showroom.name
    # ADD WHEN DEALERSHIP IS GIVEN BUT SHOWROOM IS UNKNOWN - BR-X
    complainee = complaint.complainee_showroom_rel.name if complaint.complainee_showroom_rel else "X"

    complaint_code = f"{month}/{complainant}/{complainee}/{serial}"

    return complaint_code, serial

def generate_complaint_code(session: Session, complaint: Complaint):
    """Generate complaint code in format: MM/Complainant/Complainee/S.No."""
    month = int(datetime.now().strftime("%m"))

    # --- Complainant showroom ---
    complainant_showroom = None
    if complaint.complainant_showroom_id:
        complainant_showroom = session.get(Showroom, complaint.complainant_showroom_id)
    complainant_code = complainant_showroom.name if complainant_showroom else "NA"

    # --- Complainee showroom/dealership ---
    complainee_showroom = session.get(Showroom, complaint.complainee_showroom_id) if complaint.complainee_showroom_id else None
    complainee_dealership = session.get(Dealership, complaint.complainee_dealership_id) if complaint.complainee_dealership_id else None

    if complainee_showroom:
        complainee_code = complainee_showroom.name
    elif complainee_dealership:
        complainee_code = str(complainee_dealership.name)
        complainee_code = complainee_code.split()[0]+"-X"
    else:
        complainee_code = "X"

    # --- Serial number with monthly reset ---
    if complainant_showroom:
        if complainant_showroom.last_serial_month != month:
            # Reset counter for new month
            complainant_showroom.last_serial_no = 1
            complainant_showroom.last_serial_month = month
        else:
            complainant_showroom.last_serial_no += 1
        serial_no = complainant_showroom.last_serial_no
    else:
        serial_no = 0

    # --- Complaint Code ---
    code = f"{month:02d}/{complainant_code}/{complainee_code}/{serial_no}"

    return code, serial_no



def query_complaints(session, filters=None, offset=0, limit=50):
    q = session.query(models.Complaint).options(
        joinedload(models.Complaint.customer),
        joinedload(models.Complaint.booking),
        joinedload(models.Complaint.vehicle),
        joinedload(models.Complaint.complainant_showroom_rel),
        joinedload(models.Complaint.complainant_dealership_rel),
        joinedload(models.Complaint.complainee_showroom_rel),
        joinedload(models.Complaint.complainee_dealership_rel),
    )

    if filters:
        if filters.get("dealer"):
            q = q.filter(models.Complaint.complainant_dealership_id == filters["dealer"])
        if filters.get("showroom"):
            q = q.filter(models.Complaint.complainant_showroom_id == filters["showroom"])
        # if filters.get("status"):
        #     q = q.filter(models.Complaint.status == filters["status"])
        if filters.get("q"):  # simple text search over customer name
            q = q.join(models.Customer).filter(models.Customer.customer_name.ilike(f"%{filters['q']}%"))
        # if filters.get("from_date"):
        #     q = q.filter(models.Complaint.created_at >= filters["from_date"])
        # if filters.get("to_date"):
        #     q = q.filter(models.Complaint.created_at <= filters["to_date"])

    total = q.count()
    rows = q.order_by(models.Complaint.complaint_code).offset(offset).limit(limit).all()
    return rows, total

def get_all_employees(session: Session):
    return session.query(Employee).all()

def complaint_metrics_for_showroom(showroom_name: str):
    """Return complaint KPIs for this month for a given showroom (by showroom name)."""
    session: Session = SessionLocal()

    # Get the showroom
    showroom = session.query(Showroom).filter(Showroom.name == showroom_name).first()
    if not showroom:
        return {
            "filed_this_month": 0,
            "against_this_month": 0,
            "filed_active": 0,
            "against_active": 0,
            "resolved_this_month":0
        }

    sid = showroom.showroom_id
    today = date.today()
    current_year, current_month = today.year, today.month

    # --- Complaints filed by this showroom ---
    filed_this_month = session.query(func.count(Complaint.complaint_id)).filter(
        Complaint.complainant_showroom_id == sid,
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}"
    ).scalar()

    filed_active = session.query(func.count(Complaint.complaint_id)).filter(
        Complaint.complainant_showroom_id == sid,
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
        Complaint.status != models.Status.RESOLVED
    ).scalar()

    # --- Complaints against this showroom ---
    against_this_month = session.query(func.count(Complaint.complaint_id)).filter(
        Complaint.complainee_showroom_id == sid,
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}"
    ).scalar()

    against_active = session.query(func.count(Complaint.complaint_id)).filter(
        Complaint.complainee_showroom_id == sid,
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
        Complaint.status != models.Status.RESOLVED
    ).scalar()

    resolved_this_month = session.query(func.count(Complaint.complaint_id)).filter(
        Complaint.complainee_showroom_id == sid,
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
        Complaint.status == models.Status.RESOLVED
    ).scalar()

    return {
        "filed_this_month": filed_this_month,
        "against_this_month": against_this_month,
        "filed_active": filed_active,
        "against_active": against_active,
        "resolved_this_month":resolved_this_month
    }


def get_complaints_per_status():
    """Returns the number of complaints, total and at each status."""
    session:Session = SessionLocal()
    today = date.today()
    current_year, current_month = today.year, today.month

    total = session.query(func.count(Complaint.complaint_id)).filter(
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}").scalar()

    escalated = session.query(func.count(Complaint.complaint_id)).filter(
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
        Complaint.status==models.Status.ESCALATED).scalar()

    unresolved = session.query(func.count(Complaint.complaint_id)).filter(
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
        Complaint.status==models.Status.UNRESOLVED
    ).scalar()

    resolved = session.query(func.count(Complaint.complaint_id)).filter(
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
        Complaint.status==models.Status.RESOLVED
    ).scalar()

    pending_complainee = session.query(func.count(Complaint.complaint_id)).filter(
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
        Complaint.status==models.Status.PENDING_WITH_COMPLAINEE
    ).scalar()

    pending_team = session.query(func.count(Complaint.complaint_id)).filter(
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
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

def get_complainant_by_id():
    '''Returns the number of complaints filed by users.'''
    session: Session = SessionLocal()
    today = date.today()
    current_year, current_month = today.year,today.month

    session.query(func.count(Complaint.complaint_id)).filter(
        func.strftime("%Y", Complaint.escalated_at) == str(current_year),
        func.strftime("%m", Complaint.escalated_at) == f"{current_month:02d}",
    ).group_by(Complaint.filed_by).all()


# ---------------------------
# Complaints Against Showroom
# ---------------------------
def get_complaints_against(showroom_name: str):
    """Complaints where this showroom is the complainee and the complaints are not resolved."""
    ComplainantShowroom = aliased(models.Showroom)
    ComplaineeShowroom = aliased(models.Showroom)

    session: Session= SessionLocal()

    q = (
        session.query(
        models.Complaint.complaint_code.label("Complaint ID"),
        ComplainantShowroom.name.label("Complainant"),
        models.Customer.customer_name.label("Customer Name"),
        models.Booking.booking_file_number.label("Booking File Number")
        )
    .select_from(models.Complaint)
    .join(ComplainantShowroom,models.Complaint.complainant_showroom_id == ComplainantShowroom.showroom_id) \
    .join(models.Customer,models.Complaint.customer_id == models.Customer.customer_id) \
    .join(ComplaineeShowroom, models.Complaint.complainee_showroom_id == ComplaineeShowroom.showroom_id) \
    .outerjoin(models.Booking, models.Complaint.booking_id==models.Booking.booking_id) \
    .filter(ComplaineeShowroom.name==showroom_name,
            Complaint.status != models.Status.RESOLVED) # Returns only those complaints that are not resolved.
    )

    return q.all()
# ---------------------------
# Complaints Filed by Showroom
# ---------------------------
def get_complaints_filed(showroom_name: str):
    """Complaints where this showroom is the complainant and the complaints are not resolved."""
    ComplainantShowroom = aliased(models.Showroom)
    ComplaineeShowroom = aliased(models.Showroom)
    session: Session = SessionLocal()

    q = (
        session.query(
        models.Complaint.complaint_code.label("Complaint ID"),
        ComplaineeShowroom.name.label("Complainee"),
        models.Customer.customer_name.label("Customer Name"),
        cast(models.Complaint.status,String).label("Status")) \
    .select_from(models.Complaint) \
    .join(ComplaineeShowroom, models.Complaint.complainee_showroom_id == ComplaineeShowroom.showroom_id) \
    .join(models.Customer, models.Complaint.customer_id == models.Customer.customer_id) \
    .join(ComplainantShowroom, models.Complaint.complainant_showroom_id == ComplainantShowroom.showroom_id) \
    .filter(ComplainantShowroom.name == showroom_name,
            Complaint.status != models.Status.RESOLVED)
    )
    return q.all()