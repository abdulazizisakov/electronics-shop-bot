from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackContext

from services.cart_service import calculate_cart_details, clear_user_cart
from services.order_service import create_order_from_cart
from utils.helpers import format_price


def _render_cart_text(user_id: int) -> tuple[str, bool]:
    """Savatcha matnini va bo'sh emasligini (bool) qaytaradi."""
    items, total_price = calculate_cart_details(user_id)
    if not items:
        return "🛒 Savatchangiz hozircha bo'sh.", False

    lines = ["🛒 <b>Sizning savatchangiz:</b>\n"]
    for idx, item in enumerate(items, start=1):
        name = item.get("name", "Mahsulot")
        qty = int(item.get("quantity", 0))
        price_str = format_price(item.get("price", 0))
        subtotal_str = format_price(item.get("subtotal", 0))
        lines.append(
            f"{idx}. <b>{name}</b>\n"
            f"   {qty} dona × {price_str} = <b>{subtotal_str}</b>"
        )

    lines.append(f"\n💳 <b>Jami summa:</b> {format_price(total_price)}")
    return "\n".join(lines), True


def show_cart_handler(update: Update, context: CallbackContext) -> None:
    """'🛒 Savatcha' tugmasi bosilganda savatcha tarkibini ko'rsatadi."""
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return

    text, has_items = _render_cart_text(int(tg_user.id))
    if not has_items:
        update.message.reply_text(text)
        return

    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("✅ Buyurtma berish", callback_data="cart:checkout"),
                InlineKeyboardButton("🗑 Tozalash", callback_data="cart:clear"),
            ]
        ]
    )
    update.message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)


def cart_callback_handler(update: Update, context: CallbackContext) -> None:
    """Savatcha ostidagi 'Buyurtma berish' va 'Tozalash' tugmalarini boshqaradi."""
    query = update.callback_query
    tg_user = update.effective_user
    if query is None or tg_user is None or not query.data:
        return

    user_id = int(tg_user.id)
    action = query.data.split(":", maxsplit=1)[1]

    if action == "clear":
        clear_user_cart(user_id)
        query.answer("Savatcha tozalandi.")
        query.edit_message_text("🗑 Savatchangiz tozalandi.")
        return

    if action == "checkout":
        ok, message, order = create_order_from_cart(user_id)
        query.answer(message, show_alert=not ok)

        if not ok or order is None:
            query.edit_message_text(f"⚠️ {message}")
            return

        total_formatted = format_price(order.get("total_price", 0))
        query.edit_message_text(
            f"✅ <b>Buyurtma rasmiylashtirildi!</b>\n\n"
            f"🆔 Buyurtma raqami: <code>#{order.get('id')}</code>\n"
            f"💰 Jami summa: <b>{total_formatted}</b>\n\n"
            "Buyurtmalaringizni '📦 Buyurtmalarim' bo'limida ko'rishingiz mumkin.",
            parse_mode="HTML",
        )