import gspread
from oauth2client.service_account import ServiceAccountCredentials
from typing import List, Any

def get_client(credentials_path: str):
    """Authenticate and return a gspread client."""
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_path, scope)
    client = gspread.authorize(creds)
    return client

def read_sheet(client, sheet_id: str, sheet_name: str) -> List[List[Any]]:
    """Read all data from a sheet."""
    sheet = client.open_by_key(sheet_id).worksheet(sheet_name)
    return sheet.get_all_values()

def update_rows_by_column(client, sheet_id: str, sheet_name: str, col_name: str, target_value: str, updates: dict):
    """
    Update rows where col_name == target_value.
    
    updates: dict with {column_name: new_value}
    """
    sheet = client.open_by_key(sheet_id).worksheet(sheet_name)
    data = sheet.get_all_values()
    
    if not data:
        return
    
    headers = data[0]
    col_index = headers.index(col_name)  # 0-based index
    update_indices = {headers.index(k): v for k, v in updates.items() if k in headers}

    for row_idx, row in enumerate(data[1:], start=2):  # start=2 because gspread rows start at 1, header at row 1
        if row[col_index] == target_value:
            for update_col_idx, new_value in update_indices.items():
                sheet.update_cell(row_idx, update_col_idx + 1, new_value)  # gspread is 1-indexed



# if __name__ == "__main__":
#     SHEET_ID = "1AJCFFYmbEMhWPw1mpWhhO_pFpvVdoLCD54qyfGAnEI8"
#     CREDENTIALS = "service_account.json"
#     SHEET_NAME = "Clients"

#     client = get_client(CREDENTIALS)

    # Example: Mark all Pending rows in 'Status' column as "In Review"
    # update_rows_by_column(
    #     client,
    #     SHEET_ID,
    #     SHEET_NAME,
    #     col_name="Name",
    #     target_value="John Doe",
    #     updates={"Status": "In Review", "Notes": "Reviewed today changed modifued"}
    # )

    # print("Update complete!")
