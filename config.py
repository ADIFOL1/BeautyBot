import os
import logging

# Токен вашего бота. Получить его можно у @BotFather в Telegram.
# Замените 'YOUR_BOT_TOKEN_HERE' на реальный токен в коде или укажите его в переменных окружения (BOT_TOKEN).
BOT_TOKEN = os.getenv("BOT_TOKEN", "8264157073:AAFhIdo8uM_LWTmSHu9qm2jo_q35Nn9lp_k")

# ID администратора. Сюда будут приходить заявки.
# Это должен быть числовой ID (например, 123456789), получить его можно через ботов вроде @userinfobot.
# Замените 'YOUR_ADMIN_ID_HERE' на свой ID или укажите в переменных окружения (ADMIN_ID).
ADMIN_ID = os.getenv("ADMIN_ID", "511484257") 

# Данные для Google Таблиц
# Укажите тут ID вашей Google таблицы (это длинный набор символов в ссылке на таблицу)
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID", "1mmD8duv9sXzD2BShoRccKgBdsktuOmV7QbyYTXAAqPY")

# Имя файла с ключом сервисного аккаунта (вы уже добавили credentials.json в папку)
CREDENTIALS_FILE = "credentials.json"
