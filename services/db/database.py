from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base
import streamlit as st

# # # For Deployment
DATABASE_URL = st.secrets["database"]["prod_url"]

engine = create_engine(DATABASE_URL,pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False,autoflush=False, bind = engine)

# For development
# DATABASE_URL = 'sqlite:///complaints.db'
# engine = create_engine(DATABASE_URL,
#                     connect_args={"check_same_thread":False})

# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind = engine)

def init_db():
    Base.metadata.create_all(bind=engine)

# NEW: Dependency-style generator for DB sessions
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    init_db()