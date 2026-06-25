from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🎬 Фильмы"),
                KeyboardButton(text="📺 Сериалы"),
                KeyboardButton(text="🎌 Аниме"),
            ],
            [
                KeyboardButton(text="🔥 Трендинг"),
                KeyboardButton(text="🔍 Поиск"),
            ],
            [
                KeyboardButton(text="💎 Донат"),
                KeyboardButton(text="🏆 Топ доноров"),
                KeyboardButton(text="🎮 Топ задротов"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выбери раздел или введи название..."
    )


def watch_links_keyboard(title: str, year: str, watch_links: dict) -> InlineKeyboardMarkup:
    buttons = []
    for platform, url in watch_links.items():
        buttons.append([InlineKeyboardButton(text=platform, url=url)])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def search_results_keyboard(results: list) -> InlineKeyboardMarkup:
    buttons = []
    for item in results[:6]:
        from utils.tmdb import get_title, get_year, format_media_type
        title = get_title(item)
        year = get_year(item)
        mtype = format_media_type(item)
        item_id = item.get("id")
        media = item.get("media_type", "movie")

        label = f"{mtype} {title} ({year})"[:50]
        buttons.append([InlineKeyboardButton(
            text=label,
            callback_data=f"watch:{media}:{item_id}:{title[:20]}"
        )])

    buttons.append([InlineKeyboardButton(text="❌ Закрыть", callback_data="close")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def donate_keyboard(bot_username: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Задонатить звёздами Telegram", callback_data="donate_stars")],
        [InlineKeyboardButton(text="🏆 Топ донаторов", callback_data="top_donors")],
        [InlineKeyboardButton(text="🔙 Меню", callback_data="back_to_menu")],
    ])


def back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="back_to_menu")]
    ])
