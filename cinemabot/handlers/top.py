from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from database.db import get_top_donors, get_top_watchers
from utils.keyboards import main_menu, back_keyboard

router = Router()

MEDALS = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]


def seconds_to_human(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds} сек"
    elif seconds < 3600:
        m = seconds // 60
        return f"{m} мин"
    elif seconds < 86400:
        h = seconds // 3600
        m = (seconds % 3600) // 60
        return f"{h}ч {m}м"
    else:
        d = seconds // 86400
        h = (seconds % 86400) // 3600
        return f"{d}д {h}ч"


@router.message(F.text == "🏆 Топ доноров")
@router.message(Command("top_donors"))
@router.callback_query(F.data == "top_donors")
async def show_top_donors(event):
    message = event if isinstance(event, Message) else event.message

    donors = await get_top_donors(10)

    if not donors:
        text = (
            "🏆 <b>ТОП ДОНАТОРОВ</b>\n\n"
            "😔 Пока никто не задонатил...\n\n"
            "Будь первым! 💎 /donate"
        )
    else:
        text = "🏆 <b>ТОП ДОНАТОРОВ CINEMA BOT</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n"

        for i, (username, total, times) in enumerate(donors):
            medal = MEDALS[i] if i < len(MEDALS) else "🎖"
            uname = f"@{username}" if not username.startswith("@") else username

            if i == 0:
                text += f"{medal} <b>{uname}</b>\n   💰 {total} ⭐ | {times} раз(а)\n   👑 <i>ЛЕГЕНДА</i>\n\n"
            elif i == 1:
                text += f"{medal} <b>{uname}</b>\n   💰 {total} ⭐ | {times} раз(а)\n   🥈 <i>Почётный спонсор</i>\n\n"
            elif i == 2:
                text += f"{medal} <b>{uname}</b>\n   💰 {total} ⭐ | {times} раз(а)\n   🥉 <i>Меценат</i>\n\n"
            else:
                text += f"{medal} {uname} — {total} ⭐\n"

        text += "\n━━━━━━━━━━━━━━━━━━━━━\n💎 Задонать и попади в топ: /donate"

    await message.answer(text, reply_markup=main_menu())
    if isinstance(event, CallbackQuery):
        await event.answer()


@router.message(F.text == "🎮 Топ задротов")
@router.message(Command("top_watchers"))
async def show_top_watchers(message: Message):
    watchers = await get_top_watchers(10)

    if not watchers:
        text = (
            "🎮 <b>ТОП ЗАДРОТОВ</b>\n\n"
            "😅 Пока никто не набрал времени просмотра...\n\n"
            "Начни смотреть! 🎬 /search"
        )
    else:
        text = "🎮 <b>ТОП ЗАДРОТОВ CINEMA BOT</b>\n━━━━━━━━━━━━━━━━━━━━━\n\n"
        text += "👇 Кто провёл больше всего времени в боте:\n\n"

        for i, (username, first_name, total_secs) in enumerate(watchers):
            medal = MEDALS[i] if i < len(MEDALS) else "🎖"
            display = f"@{username}" if username and username != "anonymous" else first_name or "Аноним"
            time_str = seconds_to_human(total_secs)

            badge = ""
            if i == 0:
                badge = " 👾 <i>ГЛАВНЫЙ ЗАДРОТ</i>"
            elif i == 1:
                badge = " 🎮 <i>Хардкор</i>"
            elif i == 2:
                badge = " 🍿 <i>Киноман</i>"

            text += f"{medal} <b>{display}</b> — {time_str}{badge}\n"

        text += (
            "\n━━━━━━━━━━━━━━━━━━━━━\n"
            "⏱ <i>Время считается при просмотре через бота</i>"
        )

    await message.answer(text, reply_markup=main_menu())
