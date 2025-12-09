from sqlalchemy import (
    Column, Integer, ForeignKey, String,
    Date, Text, Enum, Float,VARCHAR,Boolean,TIMESTAMP, UniqueConstraint
)
import enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from utils.local_time import ist_today

Base = declarative_base()

# ----------------------------------
#              Enums
# ----------------------------------
class Role(enum.Enum):
    USER = "user"
    ADMIN = "admin"

class Status(enum.Enum):
    ESCALATED = "Escalated"
    RESOLVED = "Resolved"
    UNRESOLVED = "Unresolved"
    DETAILS_PENDING_FROM_COMPLAINANT = "Details Pending From Complainant"
    PENDING_WITH_COMPLAINEE = "Pending With Complainee"
    PENDING_WITH_COMPLAINEE_STATION_TEAM = "Pending With Complainee Station Team"

class Flag(enum.Enum):
    GREEN = "Green"
    YELLOW = "Yellow"
    ORANGE = "Orange"
    RED = "Red"

# tracking duration (in months)
FLAG_DURATIONS = {
    Flag.GREEN:0,
    Flag.YELLOW:1,
    Flag.ORANGE:2,
    Flag.RED:3,
}

# ----------------------------------
#       Dealership & Showroom
# ----------------------------------
class Dealership(Base):
    __tablename__ = "dealerships"
    __allow_unmapped__ = True

    dealership_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)

    # Relationships
    showrooms = relationship("Showroom", back_populates="dealership")
    complaints_as_complainant = relationship(
        "Complaint",
        foreign_keys="[Complaint.complainant_dealership_id]",
        back_populates="complainant_dealership_rel"
    )
    complaints_as_complainee = relationship(
        "Complaint",
        foreign_keys="[Complaint.complainee_dealership_id]",
        back_populates="complainee_dealership_rel"
    )

    def __repr__(self):
        return f"<Dealership(id={self.dealership_id}, name={self.name})>"


class Showroom(Base):
    __tablename__ = "showrooms"
    __allow_unmapped__ = True

    showroom_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)
    dealership_id = Column(Integer, ForeignKey("dealerships.dealership_id"), nullable=False)
    # To store the last serial number of the complaint.
    last_serial_no = Column(Integer,default=0)
    last_serial_month = Column(Integer, default=0)  # 1–12 

    # Relationships
    dealership = relationship("Dealership", back_populates="showrooms")
    employees = relationship("Employee", back_populates="showroom")
    daily_bookings = relationship("DailyBooking", back_populates="showroom")
    daily_deliveries = relationship("DailyDeliveries", back_populates="showroom")
    complaints_as_complainant = relationship(
        "Complaint",
        foreign_keys="[Complaint.complainant_showroom_id]",
        back_populates="complainant_showroom_rel"
    )
    complaints_as_complainee = relationship(
        "Complaint",
        foreign_keys="[Complaint.complainee_showroom_id]",
        back_populates="complainee_showroom_rel"
    )

    def __repr__(self):
        return f"<Showroom(id={self.showroom_id}, name={self.name}, dealership_id={self.dealership_id})>"


# -----------------------------------
#             Employees
# -----------------------------------
class Employee(Base):
    __tablename__ = "employees"
    __allow_unmapped__ = True

    employee_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(VARCHAR(50),unique=True,nullable=False)
    password_hash = Column(VARCHAR(255),nullable=False)
    name = Column(String, nullable=False)
    role = Column(Enum(Role), nullable=False, default=Role.USER)
    showroom_id = Column(Integer, ForeignKey("showrooms.showroom_id"))
    is_logged_in = Column(Boolean,default=False)
    token_cache = Column(Text)
    last_login = Column(TIMESTAMP)

    # Relationship
    showroom = relationship("Showroom", back_populates="employees")
    filed_complaints = relationship("Complaint",back_populates="filed_by_employee")

    def __repr__(self):
        return f"<Employee(id={self.employee_id}, name={self.name}, role={self.role}, showroom_id={self.showroom_id})>"


# ----------------------------------
#              Customers
# ----------------------------------
class Customer(Base):
    __tablename__ = "customers"
    __allow_unmapped__ = True

    customer_id = Column(Integer, primary_key=True, autoincrement=True)
    customer_name = Column(String, nullable=False)
    relative_name = Column(String)
    aadhar = Column(String)
    pan = Column(String)
    contact_number = Column(String)
    date_of_birth = Column(Date)
    address = Column(Text)
    pin_code = Column(String)
    city = Column(String)

    # Relationships
    complaints = relationship("Complaint", back_populates="customer")
    bookings = relationship("Booking", back_populates="customer")

    def __repr__(self):
        return f"<Customer(id={self.customer_id}, name={self.customer_name})>"


# ---------------------------------
#           Vehicles
# ---------------------------------
class Vehicle(Base):
    __tablename__ = "vehicles"
    __allow_unmapped__ = True

    vehicle_id = Column(Integer, primary_key=True, autoincrement=True)
    model_name = Column(String,nullable=False)
    variant = Column(String)
    color = Column(String)
    offered_price = Column(Float)

    # Relationship
    complaints = relationship("Complaint", back_populates="vehicle")

    def __repr__(self):
        return f"<Vehicle(id={self.vehicle_id}, model={self.model_name}, variant={self.variant})>"


# ---------------------------------
#           Quotations
# ---------------------------------
class Quotation(Base):
    __tablename__ = "quotations"
    __allow_unmapped__ = True

    quotation_id = Column(Integer, primary_key=True, autoincrement=True)
    quotation_date = Column(Date)
    quotation_number = Column(String)
    road_tax = Column(Float)
    ex_showroom_price = Column(Float)
    tcs = Column(Float)
    ins = Column(Float)
    acc = Column(Float)
    total_offered_price = Column(Float)
    net_offered_price = Column(Float)
    discount = Column(Float)

    complaints = relationship("Complaint", back_populates="quotation")

    def __repr__(self):
        return f"<Quotation(id={self.quotation_id}, num={self.quotation_number})>"


# ---------------------------------
#             Bookings
# ---------------------------------
class Booking(Base):
    __tablename__ = "bookings"
    __allow_unmapped__ = True

    booking_id = Column(Integer, primary_key=True, autoincrement=True)
    booking_file_number = Column(String)
    booking_date = Column(Date)
    receipt_number = Column(String)
    # add Instrument Date
    instrument_number = Column(String)
    mode_of_payment = Column(String)
    bank_name = Column(String)
    verified = Column(Boolean, default=False)

    # Foreign Keys
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))

    # Relationships
    customer = relationship("Customer", back_populates="bookings")
    complaint = relationship("Complaint", back_populates="booking", uselist=False)

    def __repr__(self):
        return f"<Booking(id={self.booking_id}, file_number={self.booking_file_number})>"


# -----------------------------------------
#                Remarks
# -----------------------------------------
class Remark(Base):
    __tablename__ = "remarks"
    __allow_unmapped__ = True

    remark_id = Column(VARCHAR, primary_key=True)
    remarks_complainant = Column(Text)
    remarks_complainant_aa = Column(Text)
    aa_complainee = Column(String)

    complaints = relationship("Complaint", back_populates="remark")

    def __repr__(self):
        return f"<Remark(id={self.remark_id})>"
# -----------------------------------------
#                Daily Bookings
# -----------------------------------------
class DailyBooking(Base):
    __tablename__ = "daily_bookings"

    id = Column(Integer,primary_key=True,autoincrement=True)
    date = Column(Date,nullable=False)
    showroom_id = Column(Integer,ForeignKey("showrooms.showroom_id"),nullable=False)
    number_bookings = Column(Integer,nullable=False)

    # Each(date, showroom_id) pair is unique.
    __table_args__ = (UniqueConstraint("date","showroom_id",name="uq_date_showroom"),)

    showroom = relationship("Showroom",back_populates="daily_bookings")
    def __repr__(self):
        return f"<DailyBookings(id={self.id},date={self.date},showroomID={self.showroom_id},NumBookings={self.number_bookings})>"

# -----------------------------------------
#            Daily Deliveries
# -----------------------------------------
class DailyDeliveries(Base):
    __tablename__ = "daily_deliveries"

    id = Column(Integer,primary_key=True,autoincrement=True)
    date = Column(Date,nullable=False)
    showroom_id = Column(Integer,ForeignKey("showrooms.showroom_id"),nullable=False)
    number_deliveries = Column(Integer,nullable=False) 

    # Each(date, showroom_id) pair is unique.
    __table_args__ = (UniqueConstraint("date","showroom_id",name="uniq_date_showroom"),)

    showroom = relationship("Showroom",back_populates="daily_deliveries")
    def __repr__(self):
        return f"<DailyDeliveries(id={self.id},date={self.date},showroomID={self.showroom_id},NumDeliveries={self.number_deliveries})>"

# -----------------------------------------
#                Complaint
# -----------------------------------------
class Complaint(Base):
    __tablename__ = "complaints"
    __allow_unmapped__ = True

    complaint_id = Column(Integer, primary_key=True, autoincrement=True)

    # Complaint Code - month/complainant/complainee/serial number
    complaint_code = Column(String,unique=True)

    # Dealer/Showroom
    complainant_dealership_id = Column(Integer, ForeignKey("dealerships.dealership_id"))
    complainant_showroom_id = Column(Integer, ForeignKey("showrooms.showroom_id"))
    complainee_showroom_id = Column(Integer, ForeignKey("showrooms.showroom_id"))
    complainee_dealership_id = Column(Integer, ForeignKey("dealerships.dealership_id"))

    # Status/Escalation date
    status = Column(Enum(Status),default=Status.ESCALATED,nullable=True)
    # Employee who raised the complaint
    raised_by = Column(Integer,ForeignKey("employees.employee_id"),nullable=False)
    # Date of Raising system generated
    raised_at = Column(Date,default=ist_today(),nullable=False)
    # Date of Raising manually entered
    date_of_complaint = Column(Date,nullable=False)

    # Remarks by Complainee and Admin
    remark_complainee_aa = Column(Text)
    remark_admin = Column(Text)

    # Flag
    flag = Column(Enum(Flag))

    # Foreign Keys to related tables
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    vehicle_id = Column(Integer, ForeignKey("vehicles.vehicle_id"))
    quotation_id = Column(Integer, ForeignKey("quotations.quotation_id"))
    remark_id = Column(VARCHAR, ForeignKey("remarks.remark_id"))
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"))

    # Relationships: Dealership
    complainant_dealership_rel = relationship(
        "Dealership", foreign_keys=[complainant_dealership_id], back_populates="complaints_as_complainant"
    )
    complainee_dealership_rel = relationship(
        "Dealership", foreign_keys=[complainee_dealership_id], back_populates="complaints_as_complainee"
    )

    # Relationships: Showroom
    complainant_showroom_rel = relationship(
        "Showroom", foreign_keys=[complainant_showroom_id], back_populates="complaints_as_complainant"
    )
    complainee_showroom_rel = relationship(
        "Showroom", foreign_keys=[complainee_showroom_id], back_populates="complaints_as_complainee"
    )

    # Relationships: Other entities
    customer = relationship("Customer", back_populates="complaints")
    vehicle = relationship("Vehicle", back_populates="complaints")
    quotation = relationship("Quotation", back_populates="complaints")
    remark = relationship("Remark", back_populates="complaints")
    booking = relationship("Booking", back_populates="complaint")

    filed_by_employee = relationship("Employee",back_populates="filed_complaints")

    def __repr__(self):
        return f"<Complaint(id={self.complaint_id}, customer_id={self.customer_id})>"
