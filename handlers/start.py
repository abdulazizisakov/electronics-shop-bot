from typing import Any

from telegram import Update
from telegram.ext import CallbackContext

from config import USERS_FILE
from database.db import load_json, save_json
from keyboards.user import get_main_menu_keyboard
from services.order_service import get_user_orders


def register_or_update_user(tg_user: Any) -> dict[str, Any]:
    """Telegram foydalanuvchisini users.json da saqlaydi yoki ma'lumotlarini yangilaydi."""
    users = load_json(USERS_FILE)
    tg_id = int(tg_user.id)

    for user in users:
        if int(user.get("telegram_user_id", 0)) == tg_id:
            user["telegram_username"] = tg_user.username or ""
            user["telegram_firtname"] = tg_user.first_name or ""
            if not user.get("firstname"):
                user["firstname"] = tg_user.first_name or ""
            if not user.get("lastname"):
                user["lastname"] = tg_user.last_name or ""
            save_json(USERS_FILE, users)
            return user

    new_user = {
        "telegram_user_id": tg_id,
        "telegram_username": tg_user.username or "",
        "telegram_firtname": tg_user.first_name or "",
        "firstname": tg_user.first_name or "",
        "lastname": tg_user.last_name or "",
    }
    users.append(new_user)
    save_json(USERS_FILE, users)
    return new_user


def start_command(update: Update, context: CallbackContext) -> None:
    """/start buyrug'i kelganda foydalanuvchini ro'yxatga olib, asosiy menyuni chiqaradi."""
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return

    user_data = register_or_update_user(tg_user)
    display_name = user_data.get("firstname") or tg_user.first_name or "foydalanuvchi"

    update.message.reply_text(
        f"Assalomu alaykum, {display_name}!\n"
        "Elektronika do'koni botiga xush kelibsiz. Quyidagi menyudan bo'limni tanlang:",
        reply_markup=get_main_menu_keyboard(),
    )


def profile_handler(update: Update, context: CallbackContext) -> None:
    """'👤 Profil' tugmasi bosilganda foydalanuvchi ma'lumotlari va buyurtmalar sonini ko'rsatadi."""
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return

    user_data = register_or_update_user(tg_user)
    orders_count = len(get_user_orders(int(tg_user.id)))

    text = (
        "👤 <b>Sizning profilingiz</b>\n\n"
        f"🆔 ID: <code>{user_data.get('telegram_user_id')}</code>\n"
        f"👤 Ism: {user_data.get('firstname') or 'Kiritilmagan'}\n"
        f"👥 Familiya: {user_data.get('lastname') or 'Kiritilmagan'}\n"
        f"🔗 Username: @{user_data.get('telegram_username') or 'yoq'}\n"
        f"📦 Buyurtmalar soni: {orders_count} ta"
    )
    update.message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard(),
    )