import gspread
import logging
from google.oauth2.service_account import Credentials
import asyncio
from datetime import datetime
from config import SPREADSHEET_ID, CREDENTIALS_FILE

SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

def _get_client():
    """Синхронная функция получения клиента gspread"""
    try:
        credentials = Credentials.from_service_account_file(
            CREDENTIALS_FILE,
            scopes=SCOPES
        )
        return gspread.authorize(credentials)
    except Exception as e:
        logging.error(f"Google Auth Error: {e}")
        return None

def _get_sheet(client, title):
    """Безопасное получение или создание листа"""
    try:
        spreadsheet = client.open_by_key(SPREADSHEET_ID)
        try:
            return spreadsheet.worksheet(title)
        except gspread.exceptions.WorksheetNotFound:
            return spreadsheet.add_worksheet(title=title, rows=1000, cols=10)
    except Exception as e:
        logging.error(f"Google Sheet Access Error: {e}")
        return None

def _sync_add_appointment(name, phone, user_id):
    client = _get_client()
    if not client: return
    sheet = _get_sheet(client, "Заявки")
    if not sheet: return
    
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    profile_link = f'=HYPERLINK("https://web.telegram.org/k/#?user_id={user_id}"; "Открыть чат")'
    try:
        sheet.append_row([date_str, name, f"'{phone}", profile_link, "Новый 🆕"], value_input_option='USER_ENTERED')
    except Exception as e:
        logging.error(f"Failed to append appointment: {e}")

def _sync_add_consultation(tg_name, user_id, question):
    client = _get_client()
    if not client: return
    sheet = _get_sheet(client, "Консультации")
    if not sheet: return
    
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    profile_link = f'=HYPERLINK("https://web.telegram.org/k/#?user_id={user_id}"; "Открыть чат")'
    try:
        sheet.append_row([date_str, tg_name, profile_link, question, "Новый 🆕"], value_input_option='USER_ENTERED')
    except Exception as e:
        logging.error(f"Failed to append consultation: {e}")

def _sync_update_statistics(total_users, used_bonuses, conversion_rate):
    client = _get_client()
    if not client: return
    sheet = _get_sheet(client, "Статистика")
    if not sheet: return
    
    try:
        # Убедимся, что есть заголовки
        headers = ["Всего пользователей", "Использовали бонус", "Конверсия в запись (%)"]
        try:
            if sheet.row_values(1) != headers:
                sheet.update('A1:C1', [headers])
        except Exception:
            sheet.update('A1:C1', [headers])
            
        # Обновляем значения на 2 строке
        sheet.update('A2:C2', [[total_users, used_bonuses, f"{conversion_rate:.2f}%"]])
    except Exception as e:
        logging.error(f"Failed to update statistics: {e}")

# Асинхронные обертки для вызова из хендлеров Aiogram
async def add_appointment(name, phone, user_id):
    await asyncio.to_thread(_sync_add_appointment, name, phone, user_id)

async def add_consultation(tg_name, user_id, question):
    await asyncio.to_thread(_sync_add_consultation, tg_name, user_id, question)

async def update_statistics(total_users, used_bonuses, conversion_rate):
    await asyncio.to_thread(_sync_update_statistics, total_users, used_bonuses, conversion_rate)
