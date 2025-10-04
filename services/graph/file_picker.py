# ./graph/file_picker.py
import requests
from services.auth.token_provider import get_access_token

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"

def resolve_path_to_item_id(drive_id: str, path: str,user_id: int) -> str:
    """
    Given a OneDrive-relative path(like "Folder/Sub/complaint.xlsx")
    and returns its item_id
    """
    token = get_access_token(user_id)
    headers= {"Authorization": f"Bearer {token}"}
    url = f"{GRAPH_ROOT}/drives/{drive_id}/root:/{path}"
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()["id"]