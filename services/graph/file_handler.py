# ./graph/file_handler.py
import io
import requests
from openpyxl import load_workbook
from services.auth.token_provider import get_access_token

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"

def download_excel(drive_id: str, item_id: str, user_id: int):
    """Download Excel File into memory+return Etag For safe upload."""
    token = get_access_token(user_id)
    headers = {"Authorization":f"Bearer {token}"}

    # Get metadata for concurrency control
    meta_url = f"{GRAPH_ROOT}/drives/{drive_id}/items/{item_id}"
    meta_resp = requests.get(meta_url,headers=headers)
    meta_resp.raise_for_status()
    etag = meta_resp.json().get("@odata.etag")

    # Download File content
    dl_url = f"{GRAPH_ROOT}/drives/{drive_id}/items/{item_id}/content"
    file_resp = requests.get(dl_url,headers=headers)
    file_resp.raise_for_status()

    return io.BytesIO(file_resp.content), etag

def upload_excel(drive_id: str, item_id: str, user_id: int, content_stream: io.BytesIO, etag: str):
    """Uploads updated Excel back to OneDrive."""
    token = get_access_token(user_id)
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "If-Match": etag,
    }
    url = f"{GRAPH_ROOT}/drives/{drive_id}/items/{item_id}/content"
    resp = requests.put(url, headers=headers,data=content_stream.getvalue())
    
    if resp.status_code == 412:
        raise RuntimeError(
            "File is being edited by someone else. Try Again."
        )
    resp.raise_for_status()

def append_row(drive_id: str, item_id: str, user_id: int, sheet_name: str, row_data: dict):
    """Append a single row of values to a worksheet in OneDrive Excel file."""
    file_stream, etag = download_excel(drive_id, item_id,user_id)
    wb = load_workbook(file_stream)
    if sheet_name not in wb.sheetnames:
        ws = wb.create_sheet(sheet_name)
        # Add header row for new worksheets
        ws.append(list(row_data.keys()))
    else:
        ws = wb[sheet_name]
    
    codes = [ cell.value for cell in ws["A"][1:] ]
    if row_data["Complaint Code"] in codes:
        print(f"Complaint Code : {row_data["Complaint Code"]} already logged. Skipping.")
    else:
        ws.append(list(row_data.values()))

        updated = io.BytesIO()
        wb.save(updated)
        updated.seek(0)
        upload_excel(drive_id,item_id,user_id,updated,etag=etag)
        return True