import base64
import json
import os
import gspread
from google.oauth2.service_account import Credentials
from src import config

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def _get_worksheet():
    b64 = os.environ.get("GOOGLE_SERVICE_ACCOUNT_B64")
    if b64:
        info = json.loads(base64.b64decode(b64).decode("utf-8"))
    else:
        info = json.loads(config.GOOGLE_SERVICE_ACCOUNT_JSON)
        info["private_key"] = info["private_key"].replace("\\n", "\n")
    creds = Credentials.from_service_account_info(info, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(config.GOOGLE_SHEET_ID)
    return sheet.sheet1


def append_row(row: dict) -> None:
    ws = _get_worksheet()
    ws.append_row([
        row["date"],
        row["researcher"],
        row["feature_area"],
        row["research_type"],
        row["key_observations"],
        row["areas_of_improvement"],
        row["conclusion"],
        row["image_links"],
        row["raw_text"],
        row["message_link"],
    ])


def get_all_rows() -> list:
    ws = _get_worksheet()
    return ws.get_all_records()
