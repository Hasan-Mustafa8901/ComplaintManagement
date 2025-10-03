# auth/token_provider.py  (delegated – personal/Family accounts)
import os, json, time, webbrowser
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
import streamlit as st
import msal

load_dotenv()

# ---- Config ----
CLIENT_ID = os.getenv("CLIENT_ID")  # from your app registration

# For Microsoft personal/Family accounts, use "consumers"
AUTHORITY = os.getenv("AUTHORITY", "https://login.microsoftonline.com/consumers")

# Minimum needed for OneDrive file work + silent refresh
SCOPES = os.getenv("SCOPES", "Files.ReadWrite offline access").split()

# Cache persisted so users don’t have to log in every time
CACHE_PATH = Path(os.getenv("TOKEN_CACHE_PATH", "token_cache.json"))

def _load_cache() -> msal.SerializableTokenCache:
    cache = msal.SerializableTokenCache()
    if CACHE_PATH.exists():
        cache.deserialize(CACHE_PATH.read_text(encoding="utf-8"))
    return cache

def _save_cache(cache: msal.SerializableTokenCache):
    if cache.has_state_changed:
        CACHE_PATH.write_text(cache.serialize(), encoding="utf-8")

def _build_pca(cache: Optional[msal.SerializableTokenCache] = None) -> msal.PublicClientApplication:
    if cache is None:
        cache = _load_cache()
    return msal.PublicClientApplication(
        client_id=CLIENT_ID,
        authority=AUTHORITY,
        token_cache=cache
    )

def get_access_token() -> str:
    """
    Returns a valid access token for the signed-in user (service account).
    First tries silent from cache; if missing/expired, launches interactive login.
    """
    cache = _load_cache()
    pca = _build_pca(cache)

    # Try silent first
    accounts = pca.get_accounts()
    result = None
    if accounts:
        result = pca.acquire_token_silent(scopes=SCOPES, account=accounts[0])

    if not result:
        # Interactive auth (opens system browser). Redirect URI must be set in the app reg (e.g. http://localhost)
        flow = pca.initiate_device_flow(scopes=SCOPES)
        if "user_code" not in flow:
            raise RuntimeError("Failed to create device flow. Check app registration & scopes.")
        st.write("Please go to this URL to authenticate:")
        st.markdown(f"[{flow['verification_uri']}]({flow['verification_uri']})")
        st.code(flow["user_code"])

        # print(f"Please authenticate: {flow['user_code']}")

        result = pca.acquire_token_by_device_flow(flow)  # waits until complete

    if "access_token" not in result:
        raise RuntimeError(f"Auth failed: {result.get('error_description') or result}")

    _save_cache(cache)
    return result["access_token"]

def sign_out():
    """Clears local token cache (forces next run to re-authenticate)."""
    if CACHE_PATH.exists():
        CACHE_PATH.unlink()

def start_device_flow():
    """Returns a device flow dict + PCA object so UI can handle it."""
    cache = _load_cache()
    pca = _build_pca(cache)
    flow = pca.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        raise RuntimeError("Failed to create device flow.")
    return flow, pca
    

# --- Login State Check ---
def is_logged_in() -> bool:
    """
    Returns True if a valid access token can be acquired silently from cache.
    """
    cache = _load_cache()
    pca = _build_pca(cache)
    accounts = pca.get_accounts()
    if not accounts:
        return False
    
    result = pca.acquire_token_silent(scopes=SCOPES, account=accounts[0])
    if result and "access_token" in result:
        return True
    
    return False
