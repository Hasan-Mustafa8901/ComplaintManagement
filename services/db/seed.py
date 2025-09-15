from services.db.database import init_db, SessionLocal
from services.db.models import Dealership, Showroom,Employee,Role
from utils.authentication import hash_password
dealerships = {
    "BR Hyundai": ["BR-GNR", "BR-MHN", "BR-SHN"],
    "JSV Hyundai": ["JSV-GMT", "JSV-RR"],
    "PR Hyundai": ["PR-CHK", "PR-SR"],
    "SAS Hyundai": ["SAS-ARJ", "SAS-KPR", "SAS-STR", "SAS-TLB"],
}

employees = [
    {"username":"admin","password":"Admin@123","name":"Admin","role":Role.ADMIN,"showroom_id":None},
    {"username":"hasan","password":"Hasan@123","name":"Hasan Mustafa","role":Role.USER,"showroom_id":None},
    {"username":"user1","password":"user@123","name":"testuser-1","role":Role.USER,"showroom_id":1},
    {"username":"user2","password":"user@123","name":"testuser-2","role":Role.USER,"showroom_id":4},
    {"username":"user3","password":"user@123","name":"testuser-3","role":Role.USER,"showroom_id":6},
    {"username":"user4","password":"user@123","name":"testuser-4","role":Role.USER,"showroom_id":8},
]
def seed_database():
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

    passwords = [e["password"] for e in employees]
    hashed_passwords=[]
    for password in passwords:
        hashed_passwords.append(hash_password(password))

    for emp, hash_pw in zip(employees,hashed_passwords):
        exists = session.query(Employee).filter_by(username=emp["username"]).first()
        if not exists:
            session.add(
                Employee(
                    username=emp["username"],
                    password_hash=hash_pw,
                    name=emp["name"],
                    role = emp["role"],
                    showroom_id = emp["showroom_id"]
                )
            )
    session.commit()
    session.close()
    print("✅ Dealership & showroom data seeded")

if __name__ == "__main__":
    init_db()            # create tables if not exist
    seed_database()   # insert reference data
