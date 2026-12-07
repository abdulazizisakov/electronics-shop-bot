import re
from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackContext, ConversationHandler

from config import CHANNELS, USERS_FILE
from database.db import load_json, save_json
from keyboards.user import (
    BACK_BUTTON_TEXT,
    get_back_keyboard,
    get_main_menu_keyboard,
    get_phone_keyboard,
)
from services.order_service import get_user_orders

REG_FULLNAME, REG_PHONE, REG_PHOTO = range(3)


def get_user_by_tg_id(tg_id: int) -> dict[str, Any] | None:
    """telegram_user_id bo'yicha foydalanuvchini users.json dan topadi."""
    for user in load_json(USERS_FILE):
        if int(user.get("telegram_user_id", 0)) == int(tg_id):
            return user
    return None


def is_user_registered(user: dict[str, Any] | None) -> bool:
    """Foydalanuvchi ism-familiya, raqam va rasm bilan ro'yxatdan o'tganini tekshiradi."""
    if not user:
        return False
    return bool(
        str(user.get("full_name", "")).strip()
        and str(user.get("phone", "")).strip()
        and str(user.get("photo_file_id", "")).strip()
    )


def save_registered_user(
    tg_user: Any,
    full_name: str,
    phone: str,
    photo_file_id: str,
) -> dict[str, Any]:
    """Foydalanuvchi ma'lumotlarini users.json ga saqlaydi yoki yangilaydi."""
    users = load_json(USERS_FILE)
    tg_id = int(tg_user.id)

    parts = full_name.strip().split(maxsplit=1)
    firstname = parts[0] if parts else (tg_user.first_name or "")
    lastname = parts[1] if len(parts) > 1 else (tg_user.last_name or "")

    for user in users:
        if int(user.get("telegram_user_id", 0)) == tg_id:
            user["telegram_username"] = tg_user.username or ""
            user["telegram_firtname"] = tg_user.first_name or ""
            user["full_name"] = full_name.strip()
            user["firstname"] = firstname
            user["lastname"] = lastname
            user["phone"] = phone.strip()
            user["photo_file_id"] = photo_file_id
            save_json(USERS_FILE, users)
            return user

    new_user = {
        "telegram_user_id": tg_id,
        "telegram_username": tg_user.username or "",
        "telegram_firtname": tg_user.first_name or "",
        "full_name": full_name.strip(),
        "firstname": firstname,
        "lastname": lastname,
        "phone": phone.strip(),
        "photo_file_id": photo_file_id,
    }
    users.append(new_user)
    save_json(USERS_FILE, users)
    return new_user


def get_unsubscribed_channels(context: CallbackContext, user_id: int) -> list[dict[str, Any]]:
    """Foydalanuvchi a'zo bo'lmagan kanal yoki guruhlarni qaytaradi."""
    if not CHANNELS:
        return []

    missing: list[dict[str, Any]] = []
    for ch in CHANNELS:
        chat_id = ch.get("chat_id")
        if chat_id is None:
            continue
        try:
            member = context.bot.get_chat_member(chat_id=chat_id, user_id=user_id)
            if member.status in ("left", "kicked"):
                missing.append(ch)
        except Exception as exc:
            print(f"[OBUNA XATOSI] chat_id={chat_id}, user_id={user_id}: {exc}")
            missing.append(ch)
    return missing


def send_subscription_prompt(update: Update, missing: list[dict[str, Any]]) -> None:
    """Kanal/guruh havolalari va 'Obunani tekshirish' tugmasini yuboradi."""
    buttons: list[list[InlineKeyboardButton]] = []
    for idx, ch in enumerate(missing, start=1):
        title = str(ch.get("title") or f"{idx}-kanal/guruh")
        url = str(ch.get("url") or "").strip()
        if url:
            buttons.append([InlineKeyboardButton(text=f"📢 {title}", url=url)])

    buttons.append([InlineKeyboardButton(text="✅ Obunani tekshirish", callback_data="check_sub")])

    text = (
        "📢 Botni ishga tushirish uchun quyidagi kanal va guruhlarga qo'shiling:\n\n"
        "Qo'shilgach, <b>«✅ Obunani tekshirish»</b> tugmasini bosing."
    )
    if update.message:
        update.message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))
    elif update.callback_query and update.callback_query.message:
        update.callback_query.message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


def ensure_access(update: Update, context: CallbackContext) -> bool:
    """Ro'yxatdan o'tish va majburiy obunani tekshiradi."""
    tg_user = update.effective_user
    if tg_user is None:
        return False

    user = get_user_by_tg_id(int(tg_user.id))
    if not is_user_registered(user):
        if update.message:
            update.message.reply_text("⚠️ Avval ro'yxatdan o'ting. /start buyrug'ini yuboring.")
        return False

    missing = get_unsubscribed_channels(context, int(tg_user.id))
    if missing:
        send_subscription_prompt(update, missing)
        return False

    return True


def _send_main_welcome(update: Update, full_name: str) -> None:
    """Asosiy menyuni ko'rsatadi."""
    if update.message:
        update.message.reply_text(
            f"Assalomu alaykum, <b>{full_name}</b>!\n"
            "Elektronika do'koni botiga xush kelibsiz. Quyidagi menyudan bo'limni tanlang:",
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard(),
        )


def start_command(update: Update, context: CallbackContext) -> int:
    """/start buyrug'i: ro'yxatdan o'tgan va obuna bo'lgan bo'lsa menyuni, bo'lmasa ro'yxatni boshlaydi."""
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return ConversationHandler.END

    context.user_data.clear()
    existing_user = get_user_by_tg_id(int(tg_user.id))

    if is_user_registered(existing_user):
        missing = get_unsubscribed_channels(context, int(tg_user.id))
        if missing:
            send_subscription_prompt(update, missing)
            return ConversationHandler.END

        full_name = str(existing_user.get("full_name") or tg_user.first_name or "foydalanuvchi")
        _send_main_welcome(update, full_name)
        return ConversationHandler.END

    update.message.reply_text(
        "👋 Assalomu alaykum! Botdan foydalanish uchun ro'yxatdan o'ting.\n\n"
        "1/3. <b>To'liq ism va familiyangizni</b> kiriting (masalan: <i>Ali Valiyev</i>):",
        parse_mode="HTML",
        reply_markup=get_back_keyboard(),
    )
    return REG_FULLNAME


def reg_fullname_step(update: Update, context: CallbackContext) -> int:
    """1-qadam: To'liq ism-familiyani oladi."""
    if update.message is None or not update.message.text:
        return REG_FULLNAME

    text = update.message.text.strip()
    if text == BACK_BUTTON_TEXT:
        context.user_data.clear()
        update.message.reply_text(
            "Ro'yxatdan o'tish bekor qilindi. Qayta boshlash uchun /start bosing.",
            reply_markup=get_main_menu_keyboard(),
        )
        return ConversationHandler.END

    if len(text.split()) < 2:
        update.message.reply_text(
            "⚠️ Iltimos, <b>ism va familiyangizni</b> to'liq kiriting (masalan: <i>Ali Valiyev</i>):",
            parse_mode="HTML",
            reply_markup=get_back_keyboard(),
        )
        return REG_FULLNAME

    context.user_data["reg_full_name"] = text
    update.message.reply_text(
        "2/3. <b>Telefon raqamingizni</b> yuboring (tugmani bosing yoki +998901234567 deb yozing):",
        parse_mode="HTML",
        reply_markup=get_phone_keyboard(),
    )
    return REG_PHONE


def reg_phone_step(update: Update, context: CallbackContext) -> int:
    """2-qadam: Telefon raqamini oladi yoki 1-qadamga qaytaradi."""
    if update.message is None:
        return REG_PHONE

    if update.message.text and update.message.text.strip() == BACK_BUTTON_TEXT:
        update.message.reply_text(
            "⬅️ Orqaga qaytdingiz.\n\n1/3. <b>To'liq ism va familiyangizni</b> kiriting:",
            parse_mode="HTML",
            reply_markup=get_back_keyboard(),
        )
        return REG_FULLNAME

    phone = ""
    if update.message.contact and update.message.contact.phone_number:
        raw_num = update.message.contact.phone_number.strip()
        phone = raw_num if raw_num.startswith("+") else f"+{raw_num}"
    elif update.message.text:
        digits = re.sub(r"[^\d+]", "", update.message.text.strip())
        if len(re.sub(r"\D", "", digits)) >= 9:
            phone = digits if digits.startswith("+") else f"+{digits}"

    if not phone:
        update.message.reply_text(
            "⚠️ Raqam noto'g'ri. «📱 Raqamni yuborish» tugmasini bosing yoki raqamni kiriting:",
            reply_markup=get_phone_keyboard(),
        )
        return REG_PHONE

    context.user_data["reg_phone"] = phone
    update.message.reply_text(
        "3/3. Endi <b>rasmingizni</b> yuboring:",
        parse_mode="HTML",
        reply_markup=get_back_keyboard(),
    )
    return REG_PHOTO


def reg_photo_step(update: Update, context: CallbackContext) -> int:
    """3-qadam: Rasmni oladi, foydalanuvchini saqlaydi va obunani tekshiradi."""
    tg_user = update.effective_user
    if update.message is None or tg_user is None:
        return REG_PHOTO

    if update.message.text and update.message.text.strip() == BACK_BUTTON_TEXT:
        update.message.reply_text(
            "⬅️ Orqaga qaytdingiz.\n\n2/3. <b>Telefon raqamingizni</b> yuboring:",
            parse_mode="HTML",
            reply_markup=get_phone_keyboard(),
        )
        return REG_PHONE

    if not update.message.photo:
        update.message.reply_text(
            "⚠️ Iltimos, rasm yuboring:",
            reply_markup=get_back_keyboard(),
        )
        return REG_PHOTO

    photo_file_id = update.message.photo[-1].file_id
    full_name = str(context.user_data.get("reg_full_name", "")).strip()
    phone = str(context.user_data.get("reg_phone", "")).strip()

    save_registered_user(
        tg_user=tg_user,
        full_name=full_name,
        phone=phone,
        photo_file_id=photo_file_id,
    )
    context.user_data.clear()

    update.message.reply_text(
        "✅ Ro'yxatdan muvaffaqiyatli o'tdingiz!",
        reply_markup=get_main_menu_keyboard(),
    )

    missing = get_unsubscribed_channels(context, int(tg_user.id))
    if missing:
        send_subscription_prompt(update, missing)
        return ConversationHandler.END

    _send_main_welcome(update, full_name)
    return ConversationHandler.END


def check_subscription_callback(update: Update, context: CallbackContext) -> None:
    """'✅ Obunani tekshirish' tugmasi bosilganda a'zolikni tekshiradi."""
    query = update.callback_query
    tg_user = update.effective_user
    if query is None or tg_user is None:
        return

    user = get_user_by_tg_id(int(tg_user.id))
    if not is_user_registered(user):
        query.answer("Avval /start orqali ro'yxatdan o'ting.", show_alert=True)
        return

    missing = get_unsubscribed_channels(context, int(tg_user.id))
    if missing:
        query.answer("Hali barcha kanal/guruhlarga qo'shilmadingiz!", show_alert=True)
        return

    query.answer("Obuna tasdiqlandi!")
    try:
        query.edit_message_text("✅ Obuna tasdiqlandi! Endi botdan foydalanishingiz mumkin.")
    except Exception:
        pass

    full_name = str(user.get("full_name") or tg_user.first_name or "foydalanuvchi")
    if query.message:
        query.message.reply_text(
            f"Assalomu alaykum, <b>{full_name}</b>!\nAsosiy menyu:",
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard(),
        )


def profile_handler(update: Update, context: CallbackContext) -> None:
    """'👤 Profil' tugmasi bosilganda foydalanuvchi profilini ko'rsatadi."""
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return

    if not ensure_access(update, context):
        return

    user_data = get_user_by_tg_id(int(tg_user.id)) or {}
    orders_count = len(get_user_orders(int(tg_user.id)))

    caption = (
        "👤 <b>Sizning profilingiz</b>\n\n"
        f"🆔 ID: <code>{user_data.get('telegram_user_id')}</code>\n"
        f"👤 To'liq ism-familiya: <b>{user_data.get('full_name') or 'Kiritilmagan'}</b>\n"
        f"📞 Telefon: <code>{user_data.get('phone') or 'Kiritilmagan'}</code>\n"
        f"🔗 Username: @{user_data.get('telegram_username') or 'yoq'}\n"
        f"📦 Buyurtmalar soni: {orders_count} ta"
    )

    photo_id = user_data.get("photo_file_id")
    if photo_id:
        update.message.reply_photo(
            photo=photo_id,
            caption=caption,
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard(),
        )
    else:
        update.message.reply_text(
            caption,
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard(),
        )