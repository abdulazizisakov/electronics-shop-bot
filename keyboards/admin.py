from telegram import KeyboardButton, ReplyKeyboardMarkup


def get_admin_menu_keyboard() -> ReplyKeyboardMarkup:
    """Admin uchun boshqaruv menyu tugmalari."""
    keyboard = [
        [KeyboardButton("➕ Kategoriya qo'shish"), KeyboardButton("➕ Mahsulot qo'shish")],
        [KeyboardButton("📋 Mahsulotlar ro'yxati"), KeyboardButton("📑 Buyurtmalar")],
        [KeyboardButton("🔙 Foydalanuvchi menyusi")],
    ]
    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
    )