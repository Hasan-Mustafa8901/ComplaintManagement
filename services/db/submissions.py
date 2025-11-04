# services/db/submissions.py
from services.db import query
from .database import SessionLocal
from services.db import models


def save_complaint(data: dict):
    session = SessionLocal()

    try:
        # --- Customer ---
        c = data.get("customer_details",{})

        if not c or not c.get("customer_name") or not c.get("contact_number") or not c.get("address"):
            return False, "Customer Details are required."
        
        customer = models.Customer(
            customer_name=c["customer_name"],
            relative_name=c.get("relative_name"),
            aadhar=c.get("aadhar"),
            pan=c.get("pan"),
            contact_number=c["contact_number"],
            date_of_birth=c.get("dob"),
            address=c["address"],
            pin_code=c["pin"],
            city = c["city"]
        )
        session.add(customer)
        session.flush()  # assigns customer_id

        # --- Vehicle ---
        v = data.get("vehicle_details",{})
        if not v or not v.get("model_name"):
            return False, "Vehicle Details are required. (Model Name missing)"
    
        vehicle = models.Vehicle(
            model_name=v["model_name"],
            variant=v.get("variant"),
            color=v.get("color"),
            offered_price=v.get("offered_price")
        )
        session.add(vehicle)
        session.flush()
        vehicle_id = vehicle.vehicle_id

        # --- Quotation ---
        q = data.get("quotation_details",{})
        quotation,quotation_id = None, None
        if q:
            quotation = models.Quotation(
                quotation_date=q.get("quotation_date"),
                quotation_number=q.get("quotation_number"),
                road_tax=q.get("road_tax"),
                ex_showroom_price=q.get("x_showroom_price"),
                tcs=q.get("tcs"),
                ins=q.get("ins"),
                acc=q.get("acc"),
                total_offered_price=q.get("total_offered_price"),
                net_offered_price=q.get("net_offered_price"),
                discount=q.get("discount"),
            )
            session.add(quotation)
            session.flush()
            quotation_id = quotation.quotation_id

        # --- Booking ---
        b = data.get("booking_details",{})
        booking, booking_id = None, None
        if b:
            booking = models.Booking(
                booking_file_number=b["booking_file_number"],
                booking_date=b["booking_date"],
                receipt_number=b["receipt_number"],
                instrument_number=b["instrument_number"],
                mode_of_payment=b["mode_of_payment"],
                bank_name=b["bank_name"],
                verified=b["verified"],
                customer_id = customer.customer_id
            )
            session.add(booking)
            session.flush()
            booking_id = booking.booking_id

        # --- Remark ---
        r = data.get("remarks_page",{})
        remark,remark_id = None,None
        if r:
            remark = models.Remark(
                remark_id=f"R-{customer.customer_id}",  # could be auto-increment if you prefer
                remarks_complainant=r["remarks_by_complainant"],
                remarks_complainant_aa=r["aa_name"],
                aa_complainee=r["remarks_by_aa"],

            )
            session.add(remark)
            session.flush()
            remark_id = remark.remark_id

        # --- Complaint ---
        d = data.get("dealer_showroom_details",{})
        if not d.get("complainant_dealership") or not d.get("complainant_showroom"):
            return False, "Dealership Details not provided (Enter your Dealership and Showroom)"
        complainant_dealership_id = query.get_dealership_id_by_name(session,d['complainant_dealership'])
        complainee_dealership_id = query.get_dealership_id_by_name(session,d['complainee_dealership'])
        complainant_showroom_id = query.get_showroom_id_by_name(session,d['complainant_showroom'], complainant_dealership_id)
        complainee_showroom_id = query.get_showroom_id_by_name(session,d['complainee_showroom'],complainee_dealership_id)
        complaint = models.Complaint(
            complainant_dealership_id=complainant_dealership_id,   # lookup from Dealership by name
            complainant_showroom_id=complainant_showroom_id,     # lookup from Showroom by name
            complainee_dealership_id=complainee_dealership_id,
            complainee_showroom_id=complainee_showroom_id,
            customer_id=customer.customer_id,
            vehicle_id=vehicle_id,
            quotation_id=quotation_id,
            booking_id=booking_id,
            remark_id=remark_id,
            raised_by=data.get("employee_id"),
            date_of_complaint=data.get("remarks_page", {}).get("complaint_raised_date")
        )
        code, serial = query.generate_complaint_code(session, complaint)
        complaint.complaint_code = code
        session.add(complaint)
        session.commit()

        return True, None
    
    except Exception as e:
        session.rollback()
        import traceback      # Remove in Deployment
        traceback.print_exc() #
        return False,str(e)
    
    finally:
        session.close()

def daily_reporting(data: dict,entry_type: str):
    session = SessionLocal()
    print(f"[daily_reporting]: {entry_type} outside try")
    try:
        print(f"[daily_reporting]: inside try")
        if entry_type == "booking":
            print(f"[daily_reporting]:  if inside{entry_type}")
            existing = session.query(models.DailyBooking).filter(
                models.DailyBooking.date == data.get("date"),
                models.DailyBooking.date == data.get("showroom")
            ).first()

            if existing:
                print(f"[daily_reporting]: {entry_type} existing: {True if existing else False}")
                return False
            
            entry = models.DailyBooking(
                date = data.get("date"),
                showroom_id = data.get("showroom"),
                number_bookings = data.get("bookings")
            )
            session.add(entry)
            print(f"[daily_reporting]: adding the data")
            # session.flush()
            session.commit()
            print(f"[daily_reporting]: commiting the data")
            return True
        
        elif entry_type == "delivery":
            existing = session.query(models.DailyDeliveries).filter(
                models.DailyDeliveries.date == data.get("date"),
                models.DailyDeliveries.date == data.get("showroom")
            ).first()

            if existing:
                return False 
            
            entry = models.DailyDeliveries(
                date = data.get("date"),
                showroom_id = data.get("showroom"),
                number_deliveries = data.get("deliveries")
            )
            session.add(entry)
            session.flush()
            session.commit()
            return True
        else:
            raise Exception("Not a Entry Type.")
    
    except Exception as e:
        session.rollback()
        print(e)
        return False
    finally:
        session.close()