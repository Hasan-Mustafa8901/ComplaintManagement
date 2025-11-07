# graph/folder_utils.py
from typing import List, Tuple, Optional, TypedDict, Dict
import requests
import urllib.parse
from services.auth.token_provider import get_access_token

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"


class FolderItem(TypedDict):
    name: str
    driveId: str
    id: str # Changed from itemId to id to match Graph API response

def get_my_drive_id(user_id: int) -> str:
    """Return the driveId of the signed-in (service) account."""
    token = get_access_token(user_id)
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{GRAPH_ROOT}/me/drive/sharedWithMe", headers=headers)
    if resp.status_code != 200:
        raise Exception(f"Failed to get my drive id: {resp.text}")
    return resp.json()["id"]

def get_shared_drive_items(user_id: int):
    """Return a list of drive items (folders/files) shared with user."""
    token = get_access_token(user_id)
    headers = {"Authorization":f"Bearer {token}"}

    response = requests.get(f"{GRAPH_ROOT}/me/drive/sharedWithMe", headers=headers)
    if response.status_code != 200:
        raise Exception(f"Failed to get shared items: {response.text}")
    
    data = response.json.get("value",[])
    shared_folders = []

    for item in data:
        remote = item.get("remoteItem",{})
        parent = item.get("parentReference",{})
        if "folder" in remote:
            shared_folders.append({
                "name": item["name"],
                "driveId":parent.get("driveId"),
                "itemId":parent.get("id"),
                "webUrl" : remote.get("webUrl"),
            })
        return shared_folders
    
def list_folder_items(
    drive_id: str,
    user_id: int,
    item_id: Optional[str] = None,
    folder_path: Optional[str] = None
) -> List[FolderItem]:
    """
    List all items in a folder in OneDrive/SharePoint.
    You can specify either:
      - item_id: the unique ID of the folder, OR
      - folder_path: the path from root (e.g., 'Parent/Child')
    Returns a list of FolderItem dicts.
    """
    if not (item_id or folder_path):
        raise ValueError("Either item_id or folder_path must be provided.")

    token = get_access_token(user_id)
    headers = {"Authorization": f"Bearer {token}"}

    if item_id:
        url = f"{GRAPH_ROOT}/drives/{drive_id}/items/{item_id}/children"
    else:
        url = f"{GRAPH_ROOT}/drives/{drive_id}/root:/{folder_path}:/children"

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        raise Exception(f"Failed to list folder items: {response.text}")

    items = response.json().get("value", [])
    return [
        FolderItem(
            name=item["name"],
            driveId=item["parentReference"]["driveId"],
            id=item["id"], # Changed from itemId to id
        )
        for item in items
    ]


def get_item_id_by_path(drive_id: str, path: str, user_id: int) -> Optional[str]:
    """
    Given a path relative to the drive root, return the item's ID.
    Handles URL encoding for special characters in the path.
    """
    if not path:
        return None
    
    token = get_access_token(user_id)
    headers = {"Authorization": f"Bearer {token}"}
    
    # The path needs to be URL-encoded.
    # The part after 'root:' must not have a leading slash.
    encoded_path = urllib.parse.quote(path.lstrip('/'))
    
    url = f"{GRAPH_ROOT}/drives/{drive_id}/root:/{encoded_path}"
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return response.json().get("id")
    elif response.status_code == 404:
        return None  # Not found
    else:
        # Raise an exception for other errors (e.g., permissions, throttling)
        raise Exception(f"Failed to get item ID for path '{path}': {response.status_code} - {response.text}")


def find_file_in_folder(drive_id: str, folder_path: str, filename: str, user_id: int) -> Optional[str]:
    """
    Search for a file in a given folder path and return its item_id if found.
    """
    items = list_folder_items(drive_id, user_id, folder_path=folder_path)
    for item in items:
        if item["name"].lower() == filename.lower():
            return item["id"] # Changed from itemId to id
    return None


def get_all_other_showroom_files(
    root_drive_id: str,
    complainant_drive_id: str,
    complainant_item_id: str,
    user_id: int
) -> List[Tuple[str, str]]:
    """
    Traverse the folder structure starting at root_drive_id and return a list of
    (drive_id, item_id) for all files matching "Complaint Register(...).xlsx",
    excluding the complainant's own file.

    Expected folder hierarchy:
    root
    ├── Dealership1
    │     ├── ShowroomA
    │     │     └── Final
    │     │           └── Date
    │     │                 └── Complaint Register(...).xlsx
    """
    result: List[Tuple[str, str]] = []

    # 1) List dealerships under the root folder
    dealerships = list_folder_items(root_drive_id,user_id)

    for dealer in dealerships:
        dealer_item_id = dealer["id"] # Changed from itemId to id
        dealer_drive_id = dealer["driveId"]

        try:
            # 2) List showrooms under this dealership
            showrooms = list_folder_items(dealer_drive_id, user_id, item_id=dealer_item_id)
        except Exception:
            continue

        for showroom in showrooms:
            showroom_item_id = showroom["id"]
            showroom_drive_id = showroom["driveId"]

            try:
                # 3) Find 'Final' folder
                showroom_children = list_folder_items(showroom_drive_id, user_id, item_id=showroom_item_id)
                final_folder_item = next(
                    (ch for ch in showroom_children if ch["name"].lower() == "final"), None
                )
                if not final_folder_item:
                    continue

                # 4) Inside Final, find 'Date' folder (or use Final directly if not present)
                final_children = list_folder_items(final_folder_item["driveId"], user_id, item_id=final_folder_item["id"])
                date_folder_item = next(
                    (ch for ch in final_children if ch["name"].lower() == "date"), None
                )
                search_folder = date_folder_item or final_folder_item

                # 5) List files in the target folder
                candidates = list_folder_items(search_folder["driveId"], user_id, item_id=search_folder["id"])
                for candidate in candidates:
                    # Check if it's the target file and not the complainant's own file
                    if candidate["name"].lower().startswith("complaint register") and \
                       candidate["name"].lower().endswith(".xlsx"):
                        
                        f_drive = candidate["driveId"]
                        f_item = candidate["id"]
                        
                        if not (f_drive == complainant_drive_id and f_item == complainant_item_id):
                            result.append((f_drive, f_item))
            except Exception:
                continue

    return result

if __name__ == "__main__":
    get_shared_drive_items(1)