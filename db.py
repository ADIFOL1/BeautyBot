import aiosqlite

DB_NAME = "bot_database.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                is_played BOOLEAN DEFAULT 0,
                phone TEXT
            )
        ''')
        await db.commit()

async def add_user(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
        await db.commit()

async def get_user_status(user_id: int) -> bool:
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT is_played FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                return bool(row[0])
            return False

async def update_user_status(user_id: int, is_played: bool):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET is_played = ? WHERE user_id = ?", (is_played, user_id))
        await db.commit()

async def update_user_phone(user_id: int, phone: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET phone = ? WHERE user_id = ?", (phone, user_id))
        await db.commit()

async def get_statistics() -> tuple:
    """Возвращает (total_users, used_bonuses, conversion_rate)"""
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cursor:
            row = await cursor.fetchone()
            total_users = row[0] if row else 0
            
        async with db.execute("SELECT COUNT(*) FROM users WHERE is_played = 1") as cursor:
            row = await cursor.fetchone()
            used_bonuses = row[0] if row else 0
            
        async with db.execute("SELECT COUNT(*) FROM users WHERE phone IS NOT NULL") as cursor:
            row = await cursor.fetchone()
            converted_users = row[0] if row else 0
            
        conversion_rate = (converted_users / total_users * 100) if total_users > 0 else 0.0
        return total_users, used_bonuses, conversion_rate
