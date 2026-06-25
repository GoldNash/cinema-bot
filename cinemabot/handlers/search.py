from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from utils.tmdb import (
    search_tmdb, get_title, get_year, get_rating,
    format_media_type, get_poster_url, get_watch_links,
    get_trending
)
from utils.keyboards import search_results_keyboard, watch_links_keyboard, main_menu
from database.db import upsert_user

router = Router()


class SearchState(StatesGroup):
    waiting_for_query = State()


CATEGORY_PARAMS = {
    "🎬 Фильмы": ("movie", "🎬 <b>ФИЛЬМЫ</b>"),
    "📺 Сериалы": ("tv", "📺 <b>СЕРИАЛЫ</b>"),
    "🎌 Аниме": ("tv", "🎌 <b>АНИМЕ</b>"),
}


@router.message(F.text.in_(["🎬 Фильмы", "📺 Сериалы", "🎌 Аниме"]))
async def show_category(message: Message):
    category = message.text
    media_type, title = CATEGORY_PARAMS[category]

    await message.answer(f"⏳ Загружаю {title}...")

    if category == "🎌 Аниме":
        items = await get_trending("tv", "week")
        items = [i for i in items if 16 in i.get("genre_ids", [])]
        if not items:
            items = await get_trending("tv", "week")
    else:
        items = await get_trending(media_type, "week")

    if not items:
        await message.answer("😕 Ничего не найдено. Попробуй поиск: /search Название")
        return

    text = f"{title}\n━━━━━━━━━━━━━━━━━━━━━\n🔥 <b>Популярное прямо сейчас:</b>\n\n"

    for i, item in enumerate(items[:8], 1):
        t = get_title(item)
        y = get_year(item)
        r = get_rating(item)
        text += f"<b>{i}.</b> {t} ({y}) — {r}\n"

    text += "\n🔍 Нажми кнопку Поиск или введи:\n<code>/search Название фильма</code>"
    await message.answer(text, reply_markup=main_menu())


@router.message(F.text == "🔍 Поиск")
async def ask_search_query(message: Message, state: FSMContext):
    await state.set_state(SearchState.waiting_for_query)
    await message.answer(
        "🔍 <b>Введи название фильма, сериала или аниме:</b>\n\n"
        "<i>Например: Аватар, Атака Титанов, Игра Престолов...</i>"
    )


@router.message(SearchState.waiting_for_query)
async def handle_search_input(message: Message, state: FSMContext):
    await state.clear()
    query = message.text.strip()
    await perform_search(message, query)


@router.message(Command("search"))
async def cmd_search(message: Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer(
            "❌ Укажи название!\n"
            "Пример: <code>/search Аватар</code>"
        )
        return
    query = parts[1].strip()
    await perform_search(message, query)


async def perform_search(message: Message, query: str):
    await message.answer(f"🔍 Ищу: <b>{query}</b>...")

    results = await search_tmdb(query, "multi")

    if not results:
        await message.answer(
            f"😕 <b>'{query}'</b> не найдено.\n\n"
            "Попробуй:\n"
            "• Другое написание\n"
            "• Оригинальное название (англ.)\n"
            "• Сократить запрос"
        )
        return

    text = f"🎬 <b>Результаты поиска: «{query}»</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n"
    text += "👇 <b>Выбери что хочешь посмотреть:</b>"

    await message.answer(
        text,
        reply_markup=search_results_keyboard(results)
    )


@router.callback_query(F.data.startswith("watch:"))
async def show_watch_options(callback: CallbackQuery):
    _, media_type, item_id, title_short = callback.data.split(":", 3)

    results = await search_tmdb(title_short, media_type if media_type in ["movie", "tv"] else "multi")

    item = None
    for r in results:
        if str(r.get("id")) == item_id:
            item = r
            break

    if not item and results:
        item = results[0]

    if not item:
        await callback.answer("❌ Информация не найдена", show_alert=True)
        return

    title = get_title(item)
    year = get_year(item)
    rating = get_rating(item)
    mtype = format_media_type(item)
    overview = (item.get("overview") or "Описание отсутствует.")[:300]
    poster = get_poster_url(item)
    watch_links = get_watch_links(title, year)

    caption = (
        f"{mtype}\n"
        f"<b>🎞 {title}</b> ({year})\n\n"
        f"⭐ <b>Рейтинг:</b> {rating}\n\n"
        f"📖 <b>Описание:</b>\n{overview}...\n\n"
        f"🎬 <b>Выбери где смотреть:</b>"
    )

    kb = watch_links_keyboard(title, year, watch_links)

    try:
        if poster:
            await callback.message.answer_photo(
                photo=poster,
                caption=caption,
                reply_markup=kb
            )
        else:
            await callback.message.answer(caption, reply_markup=kb)
    except Exception:
        await callback.message.answer(caption, reply_markup=kb)

    await callback.answer()
