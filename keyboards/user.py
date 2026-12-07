from telegram import KeyboardButton, ReplyKeyboardMarkup


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Oddiy foydalanuvchi uchun asosiy menyu tugmalari."""
    keyboard = [
        [KeyboardButton("🛍 Mahsulotlar"), KeyboardButton("🛒 Savatcha")],
        [KeyboardButton("📦 Buyurtmalarim"), KeyboardButton("👤 Profil")],
    ]
    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
    )