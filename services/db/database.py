# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker
# from .models import Base
# import streamlit as st

# # For Deployment
# DATABASE_URL = st.secrets["database"]["url"]

# engine = create_engine(DATABASE_URL,pool_pre_ping=True,poll_size=5,max_overflow=10)
# SessionLocal = sessionmaker(autocommit=False,autoflush=False, bind = engine)

# # # For development
# # DATABASE_URL = 'sqlite:///complaints.db'
# # engine = create_engine(DATABASE_URL,
# #                        connect_args={"check_same_thread":False})
# # SessionLocal = sessionmaker(autocommit=False,autoflush=False, bind = engine)


# def init_db():
#     Base.metadata.create_all(bind=engine)

# # NEW: Dependency-style generator for DB sessions
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# if __name__ == "__main__":
#     init_db()
# services/db/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from .models import Base
import streamlit as st
import os
from contextlib import contextmanager

# Read DB URL from secrets (Streamlit) or env fallback
# DATABASE_URL = None
# try:
DATABASE_URL = st.secrets["database"]["url"]
# except Exception:
#     DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///complaints.db")

# # Detect sqlite (development) vs server DB
# IS_SQLITE = DATABASE_URL.startswith("sqlite")

# # Engine options tuned for web apps
# if IS_SQLITE:
#     # SQLite (development)
#     engine = create_engine(
#         DATABASE_URL,
#         connect_args={"check_same_thread": False},
#         echo=False,
#         future=True,
#     )
# else:
#     # Postgres / Neon / cloud DB — tuned pool settings
engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_size=5,          # keep small on serverless environments
        max_overflow=10,
        pool_timeout=30,
        pool_recycle=1800,    # recycle connections after 30 minutes
        echo=False,
        future=True,
    )

# Use scoped_session so each thread gets its own session
SessionLocal = scoped_session(sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True))

def init_db():
    """Create tables (use locally or once on deploy)."""
    Base.metadata.create_all(bind=engine)

@contextmanager
def get_db():
    """Yields a session and ensures it's closed."""
    db = SessionLocal()
    try:
        yield db
        # do not auto commit here — callers should commit explicitly
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
