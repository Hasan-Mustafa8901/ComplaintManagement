from .models import Dealership, Showroom, Complaint, Employee
from .database import SessionLocal
from sqlalchemy.orm import Session,joinedload
from datetime import datetime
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