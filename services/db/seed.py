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
    {"username":"shambhavi","password":"Shambhavi@123","name":"Shambhavi Shukla","role":Role.ADMIN,"showroom_id":None},
    {"username":"rishabh","password":"Rishabh@123","name":"Rishabh Srivastava","role":Role.ADMIN,"showroom_id":None},
    {"username":"hasan","password":"Hasan@123","name":"Hasan Mustafa","role":Role.USER,"showroom_id":None},
    {"username":"brgnr","password":"user@123","name":"BR-GNR","role":Role.USER,"showroom_id":1},
    {"username":"brmhn","password":"user@123","name":"BR-MHN","role":Role.USER,"showroom_id":2},
    {"username":"brshn","password":"user@123","name":"BR-SHN","role":Role.USER,"showroom_id":3},
    {"username":"jsvgmt","password":"user@123","name":"JSV-GMT","role":Role.USER,"showroom_id":4},
    {"username":"jsvrr","password":"user@123","name":"JSV-RR","role":Role.USER,"showroom_id":5},
    {"username":"prchk","password":"user@123","name":"PR-CHK","role":Role.USER,"showroom_id":6},
    {"username":"prsr","password":"user@123","name":"PR-SR","role":Role.USER,"showroom_id":7},
    {"username":"sasarj","password":"user@123","name":"SAS-ARJ","role":Role.USER,"showroom_id":8},
    {"username":"saskpr","password":"user@123","name":"SAS-KPR","role":Role.USER,"showroom_id":9},
    {"username":"sasstr","password":"user@123","name":"SAS-STR","role":Role.USER,"showroom_id":10},
    {"username":"sastlb","password":"user@123","name":"SAS-TLB","role":Role.USER,"showroom_id":11}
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
