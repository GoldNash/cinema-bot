import asyncio
import logging
from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from database.db import get_all_user_ids, is_already_notified, mark_as_notified
from utils.tmdb import get_new_releases, get_new_tv, get_anime_new, get_title, get_year, get_poster_url

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler(timezone="Europe/Moscow")


async def check_new_releases(bot: Bot):
    logger.info("🔍 Проверка новинок...")
    all_new = []

    movies = await get_new_releases()
    for m in movies:
        m["_type"] = "movie"
        all_new.append(m)

    tv = await get_new_tv()
    for t in tv:
        t["_type"] = "tv"
        all_new.append(t)

    anime = await get_anime_new()
    for a in anime:
        a["_type"] = "anime"
        all_new.append(a)

    user_ids = await get_all_user_ids()
    if not user_ids:
        return

    for item in all_new:
        movie_id = str(item.get("id"))
        if await is_already_notified(movie_id):
            continue

        title = get_title(item)
        year = get_year(item)
        media_type = item.get("_type", "movie")
        overview = (item.get("overview") or "Описание отсутствует.")[:200]
        poster = get_poster_url(item)

        type_emoji = {"movie": "🎬 Новый фильм", "tv": "📺 Новый сериал", "anime": "🎌 Новое аниме"}.get(media_type, "🎬")

        text = (
            f"🚨 <b>НОВИНКА!</b>\n\n"
            f"{type_emoji}\n"
            f"<b>🎞 {title}</b> ({year})\n\n"
            f"📖 {overview}...\n\n"
            f"🔍 Ищи в боте: /search {title}"
        )

        notified_count = 0
        for uid in user_ids[:100]:  # limit to avoid flood
            try:
                if poster:
                    await bot.send_photo(uid, photo=poster, caption=text)
                else:
                    await bot.send_message(uid, text)
                notified_count += 1
                await asyncio.sleep(0.05)
            except Exception:
                pass

        if notified_count > 0:
            await mark_as_notified(movie_id)
            logger.info(f"📨 Уведомление о '{title}' отправлено {notified_count} пользователям")


async def start_scheduler(bot: Bot):
    scheduler.add_job(
        check_new_releases,
        "interval",
        hours=6,
        args=[bot],
        id="new_releases_check",
        replace_existing=True
    )
    scheduler.start()
    logger.info("⏰ Планировщик запущен (проверка каждые 6 часов)")
