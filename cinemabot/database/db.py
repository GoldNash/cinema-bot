import aiosqlite
import os

DB_PATH = os.getenv("DB_PATH", "cinemabot.db")


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_watch_seconds INTEGER DEFAULT 0,
                last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS donations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                amount INTEGER,
                currency TEXT DEFAULT 'XTR',
                donated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS watch_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                movie_id TEXT,
                movie_title TEXT,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                duration_seconds INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS new_releases_notified (
                movie_id TEXT PRIMARY KEY,
                notified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def upsert_user(user_id: int, username: str, first_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO users (user_id, username, first_name)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username = excluded.username,
                first_name = excluded.first_name,
                last_active = CURRENT_TIMESTAMP
        """, (user_id, username or "anonymous", first_name or ""))
        await db.commit()


async def add_watch_time(user_id: int, seconds: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE users SET total_watch_seconds = total_watch_seconds + ?,
            last_active = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (seconds, user_id))
        await db.commit()


async def log_donation(user_id: int, username: str, amount: int, currency: str = "XTR"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO donations (user_id, username, amount, currency)
            VALUES (?, ?, ?, ?)
        """, (user_id, username or "anonymous", amount, currency))
        await db.commit()


async def get_top_donors(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT username, SUM(amount) as total, COUNT(*) as times
            FROM donations
            GROUP BY user_id
            ORDER BY total DESC
            LIMIT ?
        """, (limit,)) as cursor:
            return await cursor.fetchall()


async def get_top_watchers(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT username, first_name, total_watch_seconds
            FROM users
            WHERE total_watch_seconds > 0
            ORDER BY total_watch_seconds DESC
            LIMIT ?
        """, (limit,)) as cursor:
            return await cursor.fetchall()


async def get_all_user_ids():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users") as cursor:
            rows = await cursor.fetchall()
            return [row[0] for row in rows]


async def is_already_notified(movie_id: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT 1 FROM new_releases_notified WHERE movie_id = ?", (movie_id,)
        ) as cursor:
            return await cursor.fetchone() is not None


async def mark_as_notified(movie_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO new_releases_notified (movie_id) VALUES (?)",
            (movie_id,)
        )
        await db.commit()
