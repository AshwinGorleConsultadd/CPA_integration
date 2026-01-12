import csv
from typing import Optional
from gSheets import get_client, update_rows_by_column




# ---------- FUNCTIONS ----------
def update_client_statuses_from_csv(
    csv_path: str,
    credentials_path: str,
    sheet_id: str,
    sheet_name: str,
    email_col_csv: str = "Taxpayer E-mail Address",
    status_col_csv: str = "Client Status",
    email_col_sheet: str = "Client Email",
    status_col_sheet: str = "Client Status",
) -> None:
    """
    Read clients from a CSV and update their Client Status in Google Sheets
    by matching on email.

    - csv_path: path to CSV exported from ProSeries
    - credentials_path: path to service account JSON
    - sheet_id: Google Sheet ID
    - sheet_name: worksheet name
    - email_col_csv: email column name in CSV
    - status_col_csv: status column name in CSV
    - email_col_sheet: email column name in Sheet
    - status_col_sheet: status column name in Sheet
    """

    client = get_client(credentials_path)

    with open(csv_path, mode="r", newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        # Ensure required columns exist
        fieldnames = reader.fieldnames or []
        if email_col_csv not in fieldnames or status_col_csv not in fieldnames:
            raise ValueError(
                f"CSV missing required columns: '{email_col_csv}' and/or '{status_col_csv}'."
            )

        for row in reader:
            email: Optional[str] = (row.get(email_col_csv) or "").strip()
            status: Optional[str] = (row.get(status_col_csv) or "").strip()
            if not email:
                continue
            # If status is empty, skip to avoid overwriting with blank
            if status is None or status == "":
                continue

            update_rows_by_column(
                client=client,
                sheet_id=sheet_id,
                sheet_name=sheet_name,
                col_name=email_col_sheet,
                target_value=email,
                updates={status_col_sheet: status},
            )


