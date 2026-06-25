from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from database.db import add_watch_time, upsert_user

router = Router()


@router.callback_query(F.data.startswith("watched:"))
async def log_watch_time(callback: CallbackQuery):
    """Log watch time when user clicks a watch link."""
    _, seconds_str = callback.data.split(":", 1)
    try:
        seconds = int(seconds_str)
    except ValueError:
        seconds = 60

    user = callback.from_user
    await upsert_user(user.id, user.username, user.first_name)
    await add_watch_time(user.id, seconds)
    await callback.answer(f"⏱ +{seconds // 60} мин записано!")


@router.message(Command("mystats"))
async def my_stats(message: Message):
    from database.db import DB_PATH
    import aiosqlite

    user_id = message.from_user.id

    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT total_watch_seconds, joined_at FROM users WHERE user_id = ?",
            (user_id,)
        ) as cursor:
            row = await cursor.fetchone()

    if not row:
        await message.answer("❌ Ты ещё не зарегистрирован. Нажми /start")
        return

    total_secs, joined = row

    def fmt(s):
        if s < 60:
            return f"{s} сек"
        elif s < 3600:
            return f"{s // 60} мин"
        elif s < 86400:
            return f"{s // 3600}ч {(s % 3600) // 60}м"
        else:
            return f"{s // 86400}д {(s % 86400) // 3600}ч"

    await message.answer(
        f"📊 <b>Твоя статистика:</b>\n\n"
        f"⏱ Время в боте: <b>{fmt(total_secs)}</b>\n"
        f"📅 В боте с: <b>{joined[:10]}</b>\n\n"
        f"Смотри больше — попади в 🎮 /top_watchers!"
    )
