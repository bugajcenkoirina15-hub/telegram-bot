import telebot
from telebot import types
import os

# ===== НАСТРОЙКИ =====
TOKEN = os.getenv("8200223295:AAEQlFQ-yLNRfq9URoaftfsXPcNC_AGIwRU") or "8200223295:AAEQlFQ-yLNRfq9URoaftfsXPcNC_AGIwRU"
ADMIN_ID = 8504964617

bot = telebot.TeleBot(TOKEN)

# ================= СОСТОЯНИЯ =================
booking_users = set()
anketa_users = set()
complaint_users = set()

admin_reply_target = {}

# ================= /start =================
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("1. Бронь персонажа", callback_data="booking"),
        types.InlineKeyboardButton("2. Анкетница", callback_data="anketa"),
        types.InlineKeyboardButton("3. Жалобы", callback_data="complaint")
    )

    try:
        with open("banner.jpg", "rb") as photo:
            bot.send_photo(
                message.chat.id,
                photo,
                caption="Выбери раздел:",
                reply_markup=markup
            )
    except:
        bot.send_message(message.chat.id, "Выбери раздел:", reply_markup=markup)

# ================= МЕНЮ =================
@bot.callback_query_handler(func=lambda call: call.data in ["booking", "anketa", "complaint"])
def menu(call):
    user_id = call.from_user.id

    booking_users.discard(user_id)
    anketa_users.discard(user_id)
    complaint_users.discard(user_id)

    if call.data == "booking":
        booking_users.add(user_id)
        text = "📝 Тут ты можешь забронировать персонажа.\nНапиши сообщение с заявкой."

    elif call.data == "anketa":
        anketa_users.add(user_id)
        text = "📋 Анкетница.\nПришли анкету, администратор её рассмотрит."

    else:
        complaint_users.add(user_id)
        text = (
            "⚠️ Раздел жалоб.\n"
            "Опишите ситуацию и отправьте сообщение.\n\n"
            "Жалоба не анонимна."
        )

    bot.send_message(call.message.chat.id, text)
    bot.answer_callback_query(call.id)

# ================= ОТВЕТ АДМИНА =================
@bot.message_handler(func=lambda m: m.chat.id == ADMIN_ID)
def admin_reply(message):
    if ADMIN_ID in admin_reply_target:
        user_id = admin_reply_target.pop(ADMIN_ID)
        bot.send_message(user_id, message.text)
        bot.send_message(ADMIN_ID, "✅ Ответ отправлен пользователю")
        return

# ================= БРОНЬ =================
@bot.message_handler(
    func=lambda m: m.from_user.id in booking_users and m.from_user.id != ADMIN_ID,
    content_types=telebot.util.content_type_media
)
def booking_forward(message):
    user = message.from_user

    info = (
        "📌 БРОНЬ\n\n"
        f"👤 Имя: {user.first_name}\n"
        f"👤 Username: @{user.username if user.username else 'нет'}\n"
        f"🆔 ID: {user.id}\n"
        f"💬 Chat ID: {message.chat.id}"
    )

    bot.send_message(ADMIN_ID, info)
    bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)
    bot.send_message(message.chat.id, "✅ Бронь принята")

# ================= АНКЕТНИЦА =================
@bot.message_handler(
    func=lambda m: m.from_user.id in anketa_users and m.from_user.id != ADMIN_ID,
    content_types=telebot.util.content_type_media
)
def anketa_forward(message):
    user = message.from_user

    info = (
        "📋 АНКЕТА\n\n"
        f"👤 Имя: {user.first_name}\n"
        f"👤 Username: @{user.username if user.username else 'нет'}\n"
        f"🆔 ID: {user.id}\n"
        f"💬 Chat ID: {message.chat.id}"
    )

    bot.send_message(ADMIN_ID, info)
    bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ Принять", callback_data=f"accept:{user.id}"),
        types.InlineKeyboardButton("❌ Отказать", callback_data=f"reject:{user.id}"),
        types.InlineKeyboardButton("💬 Ответить лично", callback_data=f"reply:{user.id}")
    )

    bot.send_message(ADMIN_ID, "Выберите действие:", reply_markup=markup)

# ================= ЖАЛОБЫ =================
@bot.message_handler(
    func=lambda m: m.from_user.id in complaint_users and m.from_user.id != ADMIN_ID,
    content_types=telebot.util.content_type_media
)
def complaint_forward(message):
    user = message.from_user

    info = (
        "🚨 ЖАЛОБА\n\n"
        f"👤 Имя: {user.first_name}\n"
        f"👤 Username: @{user.username if user.username else 'нет'}\n"
        f"🆔 ID: {user.id}\n"
        f"💬 Chat ID: {message.chat.id}"
    )

    bot.send_message(ADMIN_ID, info)
    bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)
    bot.send_message(message.chat.id, "✅ Жалоба отправлена администрации")

# ================= КНОПКИ АДМИНА =================
@bot.callback_query_handler(func=lambda call: call.data.startswith(("accept", "reject", "reply")))
def admin_actions(call):
    action, user_id = call.data.split(":")
    user_id = int(user_id)

    if action == "accept":
        bot.send_message(user_id, "🎉 Добро пожаловать!")

    elif action == "reject":
        bot.send_message(user_id, "❌ Вы не прошли")

    elif action == "reply":
        admin_reply_target[ADMIN_ID] = user_id
        bot.send_message(ADMIN_ID, "✏️ Напишите сообщение пользователю")

    bot.answer_callback_query(call.id)

# ================= ЗАПУСК =================
print("Бот запущен...")
bot.remove_webhook()
bot.infinity_polling(skip_pending=True)
