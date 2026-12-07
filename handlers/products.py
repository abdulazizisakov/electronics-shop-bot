from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackContext

from handlers.start import ensure_access
from keyboards.user import BACK_BUTTON_TEXT, get_main_menu_keyboard
from services.cart_service import add_to_cart
from services.product_service import (
    get_categories,
    get_category_by_id,
    get_product_by_id,
    get_products_by_category,
)
from utils.helpers import format_price


def show_categories_handler(update: Update, context: CallbackContext) -> None:
    """'🛍 Mahsulotlar' tugmasi bosilganda kategoriyalar ro'yxatini inline tugmalarda chiqaradi."""
    if update.message is None:
        return

    if not ensure_access(update, context):
        return

    categories = get_categories()
    if not categories:
        update.message.reply_text(
            "Hozircha kategoriyalar mavjud emas.",
            reply_markup=get_main_menu_keyboard(),
        )
        return

    buttons = [
        [
            InlineKeyboardButton(
                text=f"📁 {cat.get('name', 'Nomsiz')}",
                callback_data=f"cat:{cat.get('id')}",
            )
        ]
        for cat in categories
    ]

    update.message.reply_text(
        "Kategoriyani tanlang (asosiy menyuga qaytish uchun «⬅️ Orqaga» bosing):",
        reply_markup=InlineKeyboardMarkup(buttons),
    )
    update.message.reply_text(
        "👇 Menyudan foydalanishingiz mumkin:",
        reply_markup=get_main_menu_keyboard(),
    )


def back_from_products_handler(update: Update, context: CallbackContext) -> None:
    """Mahsulotlar bo'limida '⬅️ Orqaga' bosilganda asosiy menyuga qaytaradi."""
    if update.message is None:
        return

    if not ensure_access(update, context):
        return

    update.message.reply_text(
        f"{BACK_BUTTON_TEXT} — asosiy menyu:",
        reply_markup=get_main_menu_keyboard(),
    )


def category_callback_handler(update: Update, context: CallbackContext) -> None:
    """Kategoriya tugmasi bosilganda shu kategoriyadagi mahsulotlarni ko'rsatadi."""
    query = update.callback_query
    if query is None or not query.data:
        return

    if not ensure_access(update, context):
        query.answer()
        return

    query.answer()
    _, raw_cat_id = query.data.split(":", maxsplit=1)
    category_id = int(raw_cat_id)

    category = get_category_by_id(category_id)
    cat_name = category.get("name", "Kategoriya") if category else "Kategoriya"
    products = get_products_by_category(category_id=category_id, only_active=True)

    if not products:
        query.edit_message_text(f"📁 <b>{cat_name}</b> bo'limida hozircha mahsulot yo'q.", parse_mode="HTML")
        return

    query.edit_message_text(f"📁 <b>{cat_name}</b> mahsulotlari:", parse_mode="HTML")

    for product in products:
        prod_id = product.get("id")
        name = product.get("name", "Mahsulot")
        desc = product.get("description") or "Tavsif kiritilmagan"
        price = format_price(product.get("price", 0))
        stock = int(product.get("stock", 0))

        card_text = (
            f"🔌 <b>{name}</b>\n"
            f"📝 Tavsif: {desc}\n"
            f"💰 Narx: <b>{price}</b>\n"
            f"📦 Omborda: {stock} dona"
        )
        keyboard = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        text="🛒 Savatchaga qo'shish (+1)",
                        callback_data=f"add_cart:{prod_id}:1",
                    )
                ]
            ]
        )
        query.message.reply_text(
            card_text,
            parse_mode="HTML",
            reply_markup=keyboard,
        )


def add_to_cart_callback_handler(update: Update, context: CallbackContext) -> None:
    """Mahsulot kartasidagi 'Savatchaga qo'shish' inline tugmasi bosilganda ishlaydi."""
    query = update.callback_query
    tg_user = update.effective_user
    if query is None or tg_user is None or not query.data:
        return

    if not ensure_access(update, context):
        query.answer()
        return

    parts = query.data.split(":")
    if len(parts) < 3:
        query.answer("Noto'g'ri so'rov.", show_alert=True)
        return

    product_id = int(parts[1])
    quantity = int(parts[2])

    ok, message = add_to_cart(
        user_id=int(tg_user.id),
        product_id=product_id,
        quantity=quantity,
    )
    query.answer(message, show_alert=not ok)

    if ok:
        product = get_product_by_id(product_id)
        prod_name = product.get("name", "Mahsulot") if product else "Mahsulot"
        query.message.reply_text(f"✅ <b>{prod_name}</b> savatchaga qo'shildi.", parse_mode="HTML")