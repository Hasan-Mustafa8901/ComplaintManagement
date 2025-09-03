from services.db.database import init_db, SessionLocal
from services.db.models import Dealership, Showroom

dealerships = {
    "BR Hyundai": ["BR-GNR", "BR-MHN", "BR-SHN"],
    "JSV Hyundai": ["JSV-GMT", "JSV-RR"],
    "PR Hyundai": ["PR-CHK", "PR-SR"],
    "SAS Hyundai": ["SAS-ARJ", "SAS-KPR", "SAS-STR", "SAS-TLB"],
}

def seed_dealerships():
    session = SessionLocal()

    for dealer_name, showroom_list in dealerships.items():
        # Check if dealer exists
        dealer = session.query(Dealership).filter_by(name=dealer_name).first()
        if not dealer:
            dealer = Dealership(name=dealer_name)
            session.add(dealer)
            session.commit()

        # Add showrooms
        for showroom_name in showroom_list:
            exists = session.query(Showroom).filter_by(
                name=showroom_name, dealership_id=dealer.dealership_id
            ).first()
            if not exists:
                session.add(Showroom(name=showroom_name, dealership_id=dealer.dealership_id))

    session.commit()
    session.close()
    print("✅ Dealership & showroom data seeded")

if __name__ == "__main__":
    init_db()            # create tables if not exist
    seed_dealerships()   # insert reference data
