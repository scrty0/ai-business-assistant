import gspread
from src.core.config import settings
from typing import List, Any

class GoogleSheetsService:
    def __init__(self):
        self.credentials_path = settings.GOOGLE_SHEETS_CREDENTIALS_PATH

    def append_row(self, sheet_name: str, row_data: List[Any]):
        try:
            gc = gspread.service_account(filename=self.credentials_path)
            sh = gc.open(sheet_name)
            worksheet = sh.get_worksheet(0)
            worksheet.append_row(row_data)
        except Exception as e:
            print(f"Error writing to Google Sheets: {e}")
            # In a real app we'd log this properly
