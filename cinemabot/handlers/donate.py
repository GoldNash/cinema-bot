import os
from aiogram import Router, F
from aiogram.types import (
    Message, CallbackQuery, LabeledPrice,
    PreCheckoutQuery, SuccessfulPayment
)
from aiogram.filters import Command

from database.db import log_donation, get_top_donors
from utils.keyboards import donate_keyboard, main_menu

router = Router()

BOT_USERNAME = os.getenv("BOT_USERNAME", "mycinema_bot")

DONATE_AMOUNTS = [
    (50, "☕ Кофе"),
    (100, "🍕 Пицца"),
    (250, "🎬 Кино"),
    (500, "👑 VIP"),
    (1000, "💎 ЛЕГЕНДА"),
]


@router.message(F.text == "💎 Донат")
@router.message(Command("donate"))
async def show_donate(message: Message):
    text = """
💎 <b>ПОДДЕРЖАТЬ CINEMA BOT</b>

━━━━━━━━━━━━━━━━━━━━━
🙏 Спасибо что пользуешься ботом!

Твои донаты помогают:
✅ Держать бот живым 24/7
✅ Добавлять новые функции
✅ Улучшать поиск контента

⭐ <b>Оплата через Telegram Stars</b>
━━━━━━━━━━━━━━━━━━━━━
"""
    await message.answer(text, reply_markup=donate_keyboard(BOT_USERNAME))


@router.callback_query(F.data == "donate_stars")
async def donate_stars_menu(callback: CallbackQuery):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons = []
    for amount, label in DONATE_AMOUNTS:
        buttons.append([InlineKeyboardButton(
            text=f"{label} — {amount} ⭐",
            callback_data=f"pay_stars:{amount}"
        )])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_donate")])

    await callback.message.edit_text(
        "⭐ <b>Выбери сумму доната:</b>\n\n"
        "Все доноры попадают в 🏆 Топ!",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )
    await callback.answer()


@router.callback_query(F.data == "back_donate")
async def back_to_donate(callback: CallbackQuery):
    await callback.message.edit_text(
        "💎 <b>Поддержи Cinema Bot!</b>",
        reply_markup=donate_keyboard(BOT_USERNAME)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("pay_stars:"))
async def process_stars_payment(callback: CallbackQuery):
    amount = int(callback.data.split(":")[1])
    label_map = dict(DONATE_AMOUNTS)
    label = label_map.get(amount, "Донат")

    await callback.bot.send_invoice(
        chat_id=callback.from_user.id,
        title=f"💎 {label} для Cinema Bot",
        description=f"Донат {amount}⭐ для поддержки Cinema Bot. Ты попадёшь в топ донаторов!",
        payload=f"donate_{amount}",
        currency="XTR",
        prices=[LabeledPrice(label=label, amount=amount)],
    )
    await callback.answer()


@router.pre_checkout_query()
async def pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def payment_success(message: Message):
    payment: SuccessfulPayment = message.successful_payment
    amount = payment.total_amount
    user = message.from_user

    await log_donation(
        user_id=user.id,
        username=user.username or user.first_name,
        amount=amount,
        currency="XTR"
    )

    label_map = dict(DONATE_AMOUNTS)
    label = label_map.get(amount, "Супер")

    await message.answer(
        f"💎 <b>СПАСИБО ЗА ДОНАТ!</b>\n\n"
        f"🎉 Ты пожертвовал <b>{amount} ⭐</b>\n"
        f"🏅 Статус: <b>{label}</b>\n\n"
        f"Ты теперь в 🏆 Топе донаторов!\n"
        f"Проверь: /top_donors",
        reply_markup=main_menu()
    )
