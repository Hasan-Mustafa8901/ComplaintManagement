# auth/token_provider.py  (delegated – personal/Family accounts)
from pathlib import Path
from typing import Optional
import streamlit as st
from services.db.database import SessionLocal
from services.db import models
from sqlalchemy.orm import Session
import msal

# ---- Config ----
CLIENT_ID = st.secrets["msal"]["client_id"]  # from your app registration

# For Microsoft personal/Family accounts, use "consumers"
AUTHORITY = st.secrets["msal"]["authority"]

# Minimum needed for OneDrive file work + silent refresh
SCOPES = st.secrets["msal"]["scopes"]


# --- load token cache ---
def _load_token_cache(user_id: int, session: Session) -> msal.SerializableTokenCache:
    cache = msal.SerializableTokenCache()
    row = session.query(models.Employee).filter_by(employee_id = user_id).first()
    if row and row.token_cache is not None:
        cache.deserialize(row.token_cache)
    return cache

# --- save token cache ---
def _save_token_cache(user_id: int, cache: msal.SerializableTokenCache,session: Session):
    if cache.has_state_changed:
        serialized = cache.serialize()
        employee = session.query(models.Employee).filter_by(employee_id = user_id).first()
        if employee:
            employee.token_cache = serialized
            session.commit()

def _build_pca(cache: Optional[msal.SerializableTokenCache] = None) -> msal.PublicClientApplication:
    return msal.PublicClientApplication(
        client_id=CLIENT_ID,
        authority=AUTHORITY,
        token_cache=cache
    )

def get_access_token(user_id: int) -> str:
    """
    Returns a valid access token for the signed-in user (service account).
    First tries silent from cache; if missing/expired, launches interactive login.
    """
    session: Session = SessionLocal()
    cache = _load_token_cache(user_id, session)
    pca = _build_pca(cache)

    # Try silent first
    accounts = pca.get_accounts()
    result = None
    if accounts:
        result = pca.acquire_token_silent(scopes=SCOPES, account=accounts[0])

    if not result:
        # Interactive auth (opens system browser). Redirect URI must be set in the app reg (e.g. http://localhost)
        flow = pca.initiate_device_flow(scopes=SCOPES)
        print(f"from get_access_token\n{flow}")
        if "user_code" not in flow:
            raise RuntimeError("Failed to create device flow. Check app registration & scopes.")
        # prompts user with login credentials
        st.write("Please go to this URL to authenticate:")
        st.markdown(f"[{flow['verification_uri']}]({flow['verification_uri']})")
        st.code(flow["user_code"])

        result = pca.acquire_token_by_device_flow(flow)  # waits until complete

    if "access_token" not in result:
        raise RuntimeError(f"Auth failed: {result.get('error_description') or result}")

    _save_token_cache(user_id,cache,session)
    return result["access_token"]

def sign_out(user_id: int):
    session: Session = SessionLocal()
    employee = session.query(models.Employee).filter_by(employee_id = user_id).first()
    if employee:
        employee.token_cache = None
        session.commit()    

# def start_device_flow(user_id: int):
#     """Returns a device flow dict + PCA object so UI can handle it."""
#     session: Session = SessionLocal()
#     cache = _load_token_cache(user_id,session)
#     pca = _build_pca(cache)
#     flow = pca.initiate_device_flow(scopes=SCOPES)
#     print(f"from start_device_flow\n{flow}")
#     if "user_code" not in flow:
#         raise RuntimeError("Failed to create device flow.")
#     return flow, pca
    

# --- Login State Check ---
def is_logged_in(user_id: int) -> bool:
    """
    Returns True if a valid access token can be acquired silently from cache.
    """
    session: Session = SessionLocal()
    cache = _load_token_cache(user_id, session)
    pca = _build_pca(cache)
    accounts = pca.get_accounts()
    if not accounts:
        return False
    
    result = pca.acquire_token_silent(scopes=SCOPES, account=accounts[0])
    return bool(result and "access_token" in result)
