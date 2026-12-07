from telegram import KeyboardButton, ReplyKeyboardMarkup

BACK_BUTTON_TEXT = "⬅️ Orqaga"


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


def get_back_keyboard() -> ReplyKeyboardMarkup:
    """Faqat 'Orqaga' tugmasidan iborat klaviatura."""
    return ReplyKeyboardMarkup(
        [[KeyboardButton(BACK_BUTTON_TEXT)]],
        resize_keyboard=True,
    )


def get_phone_keyboard() -> ReplyKeyboardMarkup:
    """Telefon raqamini yuborish va 'Orqaga' tugmalari."""
    keyboard = [
        [KeyboardButton("📱 Raqamni yuborish", request_contact=True)],
        [KeyboardButton(BACK_BUTTON_TEXT)],
    ]
    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
    )