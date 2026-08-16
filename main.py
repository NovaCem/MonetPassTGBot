import logging
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler,
    PreCheckoutQueryHandler, ContextTypes, filters
)

# =========================
# НАСТРОЙКИ
# =========================
BOT_TOKEN = "8924601020:AAFI_tNRXwEgnyIkk-GNFJ6_47xtAVkJvy0"
ADMIN_ID = 1410411897

DRIVE_LINK = "https://drive.google.com/drive/folders/16fXZ_tuOxq_7HXk6xeSCUTlLE8dvT2ac"

# Ссылки на картинки удалены по просьбе.
# Если нужно использовать картинки, укажи их здесь.
PHOTOS = {
    "start": "https://i.ibb.co/WNmf2PG3/file-00000000b46c81f491a297b429d64d48.png",
    "buy": "https://i.ibb.co/JjLMtw7G/file-000000002af481f48556478af24e6d7a.png",
    "info": "https://i.ibb.co/dsqD3JR8/file-00000000a59881f48f0bf9e2abf87c1b.png",
    "help": "https://i.ibb.co/PZHntXf6/file-00000000959081f4ae22e663fb5d4023.png",
}

orders = 0
user_state = {}
pending_stars = set()


# =========================
# КНОПКИ
# =========================
def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Купить Bypass", callback_data="buy")],
        [
            InlineKeyboardButton("Инфо 💁", callback_data="info"),
            InlineKeyboardButton("Помощь 🆘", callback_data="help"),
        ],
    ])


def back_to_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Вернуться в меню", callback_data="menu")]
    ])


def payment_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Карты 💳", callback_data="cards")],
        [InlineKeyboardButton("CryptoBot 🤖", callback_data="crypto")],
        [InlineKeyboardButton("Telegram Stars ⭐", callback_data="stars")],
        [InlineKeyboardButton("Вернуться в меню", callback_data="menu")],
    ])


def card_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Приват/Моно 🇺🇦", callback_data="privat_mono")]
    ])


def confirm_keyboard(user_id: int):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Да ✅", callback_data=f"approve:{user_id}"),
            InlineKeyboardButton("Нет ❌", callback_data=f"reject:{user_id}"),
        ]
    ])


# =========================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# =========================
async def send_photo_or_text(
    bot, chat_id, photo_key, text, reply_markup=None
):
    photo = PHOTOS.get(photo_key, "")
    if photo:
        await bot.send_photo(
            chat_id=chat_id,
            photo=photo,
            caption=text,
            reply_markup=reply_markup
        )
    else:
        await bot.send_message(
            chat_id=chat_id,
            text=text,
            reply_markup=reply_markup
        )


def user_label(user):
    if user.username:
        return f"@{user.username} (ID: {user.id})"
    return str(user.id)


async def forward_user_content(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    kind: str
):
    global orders

    user = update.effective_user
    chat_id = update.effective_chat.id

    # Сначала отправляем админу информацию об отправителе.
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"От: {user_label(user)}"
    )

    # Затем пересылаем само сообщение администратору.
    await update.effective_message.forward(chat_id=ADMIN_ID)

    # Для оплаты создаём номер заказа.
    if kind in ("cards", "crypto"):
        orders += 1
        order_number = orders

        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                f"Отлично! Ваш заказ №{order_number} был успешно отправлен "
                f"на обратку 💰\n"
                f"Ожидайте подтверждения заказа "
                f"(обычно это занимает около 10-ти минут 🕓)."
            )
        )

        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text="У пользователя прошла оплата 🤔",
            reply_markup=confirm_keyboard(user.id)
        )

        user_state.pop(user.id, None)

    elif kind == "help":
        user_state.pop(user.id, None)


# =========================
# START
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_state.pop(update.effective_user.id, None)

    text = (
        "Добро пожаловать в Arizona Mods Bypass!\n"
        "Здесь вы можете купить VIP скрипты для Arizona RP/Rodina RP в пол цены 💸\n"
        '💭 Всю актуальную информацию по поводу Bypass\'а или покупки есть нажав на кнопку "Инфо 💁"\n'
        '⁉️ Есть вопрос по поводу Bypass\'а или проблемы с выдачей? Обратитесь в поддержку нажав на кнопку "Поддержка 🆘".'
    )

    await send_photo_or_text(
        context.bot,
        update.effective_chat.id,
        "start",
        text,
        main_keyboard()
    )


# =========================
# INLINE-КНОПКИ
# =========================
async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    chat_id = query.message.chat_id
    data = query.data

    if data == "menu":
        user_state.pop(user_id, None)
        await query.message.delete()

        text = (
            "Добро пожаловать в Arizona Mods Bypass!\\n"
            "Здесь вы можете купить VIP скрипты для Arizona RP/Rodina RP а пол цены 💸\\n"
            "💭 Всю актуальную информацию по поводу Bypass'а или покупки есть "
            'нажав на кнопку "Инфо 💁"\\n'
            "⁉️ Есть вопрос по поводу Bypass'а или проблемы с выдачей? "
            'Обратитесь в поддержку нажав на кнопку "Поддержка 🆘".'
        )

        await send_photo_or_text(
            context.bot,
            chat_id,
            "start",
            text,
            main_keyboard()
        )

    elif data == "buy":
        user_state.pop(user_id, None)
        await query.message.delete()

        await send_photo_or_text(
            context.bot,
            chat_id,
            "buy",
            "Выберите доступный способ оплаты:",
            payment_keyboard()
        )

    elif data == "cards":
        user_state[user_id] = "cards_select"
        await query.message.delete()

        await context.bot.send_message(
            chat_id=chat_id,
            text="Выберите карту:",
            reply_markup=card_keyboard()
        )

    elif data == "privat_mono":
        user_state[user_id] = "cards"
        await query.message.delete()

        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                "Переведите 50₴ на карту ниже 👈\n"
                "4441111162229813\n"
                "Затем напишите Отправил(а) и ожидайте пока ваш заказ "
                "обработают 👨‍💻"
            )
        )

    elif data == "crypto":
        user_state[user_id] = "crypto"
        await query.message.delete()

        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                "Переведите 1,12 USDT в TON на данный счёт в боте\n"
                "UQDwXBM4y054JVGvWxZKVNUDztp0cr3GZNjs_3zDsvFBIAsx\n"
                "Затем напишите Отправил(а) и ожидайте пока ваш заказ "
                "обработают 👨‍💻"
            )
        )

    elif data == "stars":
        user_state.pop(user_id, None)
        await query.message.delete()
        pending_stars.add(user_id)

        prices = [LabeledPrice("VIP скрипты Arizona Mods", 50)]

        await context.bot.send_invoice(
            chat_id=chat_id,
            title="Arizona Mods Bypass",
            description="Оплатите 50 ⭐ и получите сразу доступ к VIP функциям!",
            payload=f"bypass_stars:{user_id}",
            currency="XTR",
            prices=prices,
        )

    elif data == "info":
        user_state.pop(user_id, None)
        await query.message.delete()

        text = (
            "Это бот для покупки VIP скриптов из Arizona Mods.\n"
            "За 50₴/50 ⭐/1,12 USDT вы сможете получить ссылку на диск "
            "с более 40-ка скриптами для Arizona RP и Rodina RP."
        )

        await send_photo_or_text(
            context.bot,
            chat_id,
            "info",
            text,
            back_to_menu_keyboard()
        )

    elif data == "help":
        user_state[user_id] = "help"
        await query.message.delete()

        await send_photo_or_text(
            context.bot,
            chat_id,
            "help",
            "Напишите нам что у вас случилось и ожидайте ответа 🚑",
            back_to_menu_keyboard()
        )

    elif data.startswith("approve:") or data.startswith("reject:"):
        if query.from_user.id != ADMIN_ID:
            return

        target_id = int(data.split(":")[1])

        if data.startswith("approve:"):
            await context.bot.send_message(
                chat_id=target_id,
                text=(
                    "Оплата была подтверждена 😎\n"
                    f"Вот ссылка на все скрипты: {DRIVE_LINK}"
                )
            )
        else:
            await context.bot.send_message(
                chat_id=target_id,
                text="Оплата была отклонена, попробуйте ещё раз 🤕"
            )

        await query.edit_message_reply_markup(reply_markup=None)


# =========================
# TELEGRAM STARS
# =========================
async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.pre_checkout_query

    if query.from_user.id not in pending_stars:
        await query.answer(ok=False, error_message="Оплата недоступна.")
        return

    await query.answer(ok=True)


async def successful_payment(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    if user_id in pending_stars:
        pending_stars.discard(user_id)

        await update.effective_chat.send_message(
            text=(
                "Оплата была подтверждена 😎\n"
                f"Вот ссылка на все скрипты: {DRIVE_LINK}"
            )
        )


# =========================
# СООБЩЕНИЯ ПОЛЬЗОВАТЕЛЯ
# =========================
async def user_messages(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    state = user_state.get(user.id)

    # Сообщения вне режимов Карты/CryptoBot/Помощь не отправляются.
    if state not in ("cards", "crypto", "help"):
        return

    await forward_user_content(update, context, state)


# =========================
# ЗАПУСК
# =========================
def main():
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO
    )

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(callbacks))

    application.add_handler(
        PreCheckoutQueryHandler(precheckout)
    )

    application.add_handler(
        MessageHandler(
            filters.SUCCESSFUL_PAYMENT,
            successful_payment
        )
    )

    # Фото, видео и остальные сообщения пользователя.
    application.add_handler(
        MessageHandler(
            filters.ALL & ~filters.COMMAND,
            user_messages
        )
    )

    application.run_polling()


if __name__ == "__main__":
    main()
