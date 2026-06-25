from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command

from database.db import upsert_user
from utils.keyboards import main_menu, back_keyboard
from utils.tmdb import get_trending, get_title, get_year, get_rating, format_media_type

router = Router()

WELCOME_TEXT = """
🎬✨ <b>Добро пожаловать в CINEMA BOT!</b> ✨🎬

━━━━━━━━━━━━━━━━━━━━━
🍿 <b>Здесь ты найдёшь:</b>
   🎥 Тысячи фильмов
   📺 Популярные сериалы
   🎌 Аниме любых жанров
   🔥 Актуальные новинки
━━━━━━━━━━━━━━━━━━━━━

⚡ <b>Как пользоваться:</b>
   • Нажми кнопку в меню ниже
   • Или введи <code>/search Название</code>
   • Получи ссылки для просмотра!

🚨 Новинки приходят автоматически!

Выбирай раздел 👇
"""


@router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user
    await upsert_user(user.id, user.username, user.first_name)

    await message.answer_sticker("CAACAgIAAxkBAAEKuR5lNdvAAXzBAAEEMUTp6-hVPG6n6QACU0UAAh3xaUs-MNaFYSfMHDAE")
    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu()
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    text = """
🎬 <b>CINEMA BOT — Справка</b>

<b>Команды:</b>
/start — Главное меню
/search &lt;название&gt; — Поиск фильма/сериала
/trending — Топ трендов
/donate — Поддержать бота
/top_donors — Топ донаторов
/top_watchers — Топ задротов

<b>Кнопки меню:</b>
🎬 Фильмы — Каталог фильмов
📺 Сериалы — Каталог сериалов
🎌 Аниме — Каталог аниме
🔥 Трендинг — Что смотрят сейчас
🔍 Поиск — Найти что угодно
💎 Донат — Поддержать проект
🏆 Топ доноров — Лучшие спонсоры
🎮 Топ задротов — Кто смотрит больше всех
"""
    await message.answer(text, reply_markup=main_menu())


@router.message(F.text == "🔥 Трендинг")
@router.message(Command("trending"))
async def show_trending(message: Message):
    await message.answer("⏳ Загружаю трендовые новинки...")

    items = await get_trending("all", "week")
    if not items:
        await message.answer("😕 Не удалось загрузить тренды. Попробуй позже.")
        return

    text = "🔥 <b>ТОП ТРЕНДОВ ЭТОЙ НЕДЕЛИ</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n"

    medals = ["🥇", "🥈", "🥉"] + ["🎖"] * 10

    for i, item in enumerate(items[:10]):
        title = get_title(item)
        year = get_year(item)
        rating = get_rating(item)
        mtype = format_media_type(item)

        text += (
            f"{medals[i]} <b>{title}</b> ({year})\n"
            f"   {mtype} | {rating}\n\n"
        )

    text += "🔍 Ищи любой из них: <code>/search Название</code>"
    await message.answer(text, reply_markup=main_menu())


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery):
    await callback.message.answer("🏠 Главное меню", reply_markup=main_menu())
    await callback.answer()


@router.callback_query(F.data == "close")
async def close_callback(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer()
