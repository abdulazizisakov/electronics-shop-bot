from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackContext, ConversationHandler

from keyboards.admin import get_admin_menu_keyboard
from keyboards.user import BACK_BUTTON_TEXT, get_back_keyboard, get_main_menu_keyboard
from services.order_service import get_orders
from services.product_service import (
    add_category,
    add_product,
    get_categories,
    get_category_by_id,
    get_product_by_id,
    get_products,
)
from utils.helpers import format_price, is_admin

ADD_CATEGORY_NAME = 1
ADD_PRODUCT_CATEGORY = 2
ADD_PRODUCT_NAME = 3
ADD_PRODUCT_DESC = 4
ADD_PRODUCT_PRICE = 5
ADD_PRODUCT_STOCK = 6


def _check_admin(update: Update) -> bool:
    """Foydalanuvchi admin ekanini tekshiradi."""
    tg_user = update.effective_user
    if tg_user is None or not is_admin(int(tg_user.id)):
        if update.message:
            update.message.reply_text("⛔ Bu bo'lim faqat adminlar uchun.")
        return False
    return True


def admin_command(update: Update, context: CallbackContext) -> None:
    """/admin buyrug'i kelganda admin menyusini ko'rsatadi."""
    if not _check_admin(update) or update.message is None:
        return

    update.message.reply_text(
        "🛠 <b>Admin paneli</b>\nKerakli amalni tanlang:",
        parse_mode="HTML",
        reply_markup=get_admin_menu_keyboard(),
    )


def back_to_user_menu_handler(update: Update, context: CallbackContext) -> None:
    """'🔙 Foydalanuvchi menyusi' bosilganda oddiy menyuga qaytaradi."""
    if update.message is None:
        return
    context.user_data.clear()
    update.message.reply_text(
        "🏠 Oddiy foydalanuvchi menyusiga qaytdingiz.",
        reply_markup=get_main_menu_keyboard(),
    )


def admin_products_list_handler(update: Update, context: CallbackContext) -> None:
    """'📋 Mahsulotlar ro'yxati' tugmasi bosilganda barcha mahsulotlarni chiqaradi."""
    if not _check_admin(update) or update.message is None:
        return

    products = get_products(only_active=False)
    if not products:
        update.message.reply_text("📋 Hozircha mahsulotlar ro'yxati bo'sh.")
        return

    lines = ["📋 <b>Barcha mahsulotlar:</b>\n"]
    for prod in products:
        cat = get_category_by_id(int(prod.get("category_id", 0)))
        cat_name = cat.get("name", f"#{prod.get('category_id')}") if cat else f"#{prod.get('category_id')}"
        status_label = "Faol" if prod.get("status") else "Nofaol"
        lines.append(
            f"• <b>{prod.get('name')}</b> (ID: <code>{prod.get('id')}</code>)\n"
            f"  Kategoriya: {cat_name} | Narx: {format_price(prod.get('price', 0))} | "
            f"Qoldiq: {prod.get('stock', 0)} dona | Holat: {status_label}"
        )

    update.message.reply_text("\n".join(lines), parse_mode="HTML")


def admin_orders_list_handler(update: Update, context: CallbackContext) -> None:
    """'📑 Buyurtmalar' tugmasi bosilganda barcha buyurtmalarni chiqaradi."""
    if not _check_admin(update) or update.message is None:
        return

    orders = get_orders()
    if not orders:
        update.message.reply_text("📑 Hozircha buyurtmalar yo'q.")
        return

    lines = ["📑 <b>Barcha buyurtmalar:</b>\n"]
    for order in orders:
        lines.append(
            f"🆔 Buyurtma <b>#{order.get('id')}</b> | "
            f"User ID: <code>{order.get('user_id')}</code> | "
            f"Summa: <b>{format_price(order.get('total_price', 0))}</b>"
        )
        for item in order.get("items", []):
            prod = get_product_by_id(int(item.get("product_id", 0)))
            prod_name = prod.get("name", f"#{item.get('product_id')}") if prod else f"#{item.get('product_id')}"
            lines.append(f"   - {prod_name} × {item.get('quantity', 0)} dona")

    update.message.reply_text("\n".join(lines), parse_mode="HTML")


def _send_product_category_prompt(update: Update) -> int:
    """Mahsulot qo'shish uchun kategoriya tanlash tugmalarini chiqaradi."""
    categories = get_categories()
    if not categories:
        if update.message:
            update.message.reply_text(
                "⚠️ Avval kamida bitta kategoriya qo'shing ('➕ Kategoriya qo'shish').",
                reply_markup=get_admin_menu_keyboard(),
            )
        return ConversationHandler.END

    buttons = [
        [
            InlineKeyboardButton(
                text=cat.get("name", "Kategoriya"),
                callback_data=f"adm_cat:{cat.get('id')}",
            )
        ]
        for cat in categories
    ]
    if update.message:
        update.message.reply_text(
            "Mahsulot qaysi kategoriyaga tegishli? Tanlang yoki «⬅️ Orqaga» bosing:",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        update.message.reply_text("👇", reply_markup=get_back_keyboard())
    return ADD_PRODUCT_CATEGORY


def start_add_category(update: Update, context: CallbackContext) -> int:
    """'➕ Kategoriya qo'shish' bosilganda nom so'raydi."""
    if not _check_admin(update) or update.message is None:
        return ConversationHandler.END

    update.message.reply_text(
        "📁 Yangi kategoriya nomini kiriting (qaytish uchun «⬅️ Orqaga»):",
        reply_markup=get_back_keyboard(),
    )
    return ADD_CATEGORY_NAME


def receive_category_name(update: Update, context: CallbackContext) -> int:
    """Kiritilgan nom bilan kategoriya qo'shadi yoki ortga qaytaradi."""
    if update.message is None or not update.message.text:
        return ADD_CATEGORY_NAME

    name = update.message.text.strip()
    if name == BACK_BUTTON_TEXT:
        update.message.reply_text("⬅️ Admin menyusiga qaytdingiz.", reply_markup=get_admin_menu_keyboard())
        return ConversationHandler.END

    if not name:
        update.message.reply_text("Kategoriya nomi bo'sh bo'lmasin. Qayta kiriting:", reply_markup=get_back_keyboard())
        return ADD_CATEGORY_NAME

    created = add_category(name)
    update.message.reply_text(
        f"✅ Kategoriya qo'shildi: <b>{created.get('name')}</b> (ID: <code>{created.get('id')}</code>)",
        parse_mode="HTML",
        reply_markup=get_admin_menu_keyboard(),
    )
    return ConversationHandler.END


def start_add_product(update: Update, context: CallbackContext) -> int:
    """'➕ Mahsulot qo'shish' bosilganda kategoriyani tanlashni boshlaydi."""
    if not _check_admin(update) or update.message is None:
        return ConversationHandler.END
    return _send_product_category_prompt(update)


def back_from_product_category(update: Update, context: CallbackContext) -> int:
    """Kategoriya bosqichida '⬅️ Orqaga' bosilganda admin menyusiga qaytaradi."""
    context.user_data.clear()
    if update.message:
        update.message.reply_text("⬅️ Admin menyusiga qaytdingiz.", reply_markup=get_admin_menu_keyboard())
    return ConversationHandler.END


def receive_product_category(update: Update, context: CallbackContext) -> int:
    """Kategoriya tanlangach, mahsulot nomini so'raydi."""
    query = update.callback_query
    if query is None or not query.data:
        return ADD_PRODUCT_CATEGORY

    query.answer()
    category_id = int(query.data.split(":", maxsplit=1)[1])
    context.user_data["new_product_category_id"] = category_id

    query.edit_message_text("🔌 Yangi mahsulot nomini kiriting:")
    if query.message:
        query.message.reply_text("👇 Nomi (qaytish uchun «⬅️ Orqaga»):", reply_markup=get_back_keyboard())
    return ADD_PRODUCT_NAME


def receive_product_name(update: Update, context: CallbackContext) -> int:
    """Mahsulot nomini saqlab, tavsifini so'raydi yoki ortga qaytaradi."""
    if update.message is None or not update.message.text:
        return ADD_PRODUCT_NAME

    text = update.message.text.strip()
    if text == BACK_BUTTON_TEXT:
        return _send_product_category_prompt(update)

    context.user_data["new_product_name"] = text
    update.message.reply_text(
        "📝 Mahsulot tavsifini kiriting (qaytish uchun «⬅️ Orqaga»):",
        reply_markup=get_back_keyboard(),
    )
    return ADD_PRODUCT_DESC


def receive_product_desc(update: Update, context: CallbackContext) -> int:
    """Tavsifni saqlab, narxini so'raydi yoki ortga qaytaradi."""
    if update.message is None or not update.message.text:
        return ADD_PRODUCT_DESC

    text = update.message.text.strip()
    if text == BACK_BUTTON_TEXT:
        update.message.reply_text(
            "⬅️ Orqaga qaytdingiz.\n🔌 Mahsulot nomini kiriting:",
            reply_markup=get_back_keyboard(),
        )
        return ADD_PRODUCT_NAME

    context.user_data["new_product_desc"] = text
    update.message.reply_text(
        "💰 Mahsulot narxini son ko'rinishida kiriting (masalan: 1500000; qaytish uchun «⬅️ Orqaga»):",
        reply_markup=get_back_keyboard(),
    )
    return ADD_PRODUCT_PRICE


def receive_product_price(update: Update, context: CallbackContext) -> int:
    """Narxni tekshirib saqlaydi va ombordagi sonini so'raydi yoki ortga qaytaradi."""
    if update.message is None or not update.message.text:
        return ADD_PRODUCT_PRICE

    raw = update.message.text.strip()
    if raw == BACK_BUTTON_TEXT:
        update.message.reply_text(
            "⬅️ Orqaga qaytdingiz.\n📝 Mahsulot tavsifini kiriting:",
            reply_markup=get_back_keyboard(),
        )
        return ADD_PRODUCT_DESC

    raw_price = raw.replace(" ", "").replace(",", ".")
    try:
        price = float(raw_price)
        if price < 0:
            raise ValueError
    except ValueError:
        update.message.reply_text(
            "⚠️ Narx noto'g'ri kiritildi. Faqat musbat son kiriting (yoki «⬅️ Orqaga»):",
            reply_markup=get_back_keyboard(),
        )
        return ADD_PRODUCT_PRICE

    context.user_data["new_product_price"] = price
    update.message.reply_text(
        "📦 Ombordagi mahsulot sonini (butun son) kiriting (masalan: 10; qaytish uchun «⬅️ Orqaga»):",
        reply_markup=get_back_keyboard(),
    )
    return ADD_PRODUCT_STOCK


def receive_product_stock(update: Update, context: CallbackContext) -> int:
    """Ombordagi sonini tekshirib, yangi mahsulotni saqlaydi yoki ortga qaytaradi."""
    if update.message is None or not update.message.text:
        return ADD_PRODUCT_STOCK

    raw_stock = update.message.text.strip()
    if raw_stock == BACK_BUTTON_TEXT:
        update.message.reply_text(
            "⬅️ Orqaga qaytdingiz.\n💰 Mahsulot narxini kiriting:",
            reply_markup=get_back_keyboard(),
        )
        return ADD_PRODUCT_PRICE

    if not raw_stock.isdigit():
        update.message.reply_text(
            "⚠️ Miqdor butun musbat son bo'lishi kerak (masalan: 10; yoki «⬅️ Orqaga»):",
            reply_markup=get_back_keyboard(),
        )
        return ADD_PRODUCT_STOCK

    stock = int(raw_stock)
    category_id = int(context.user_data.get("new_product_category_id", 0))
    name = str(context.user_data.get("new_product_name", ""))
    desc = str(context.user_data.get("new_product_desc", ""))
    price = float(context.user_data.get("new_product_price", 0.0))

    created = add_product(
        name=name,
        description=desc,
        price=price,
        stock=stock,
        category_id=category_id,
        status=stock > 0,
    )
    context.user_data.clear()

    update.message.reply_text(
        f"✅ Mahsulot qo'shildi!\n\n"
        f"🔌 Nomi: <b>{created.get('name')}</b>\n"
        f"💰 Narxi: <b>{format_price(created.get('price', 0))}</b>\n"
        f"📦 Omborda: <b>{created.get('stock')}</b> dona",
        parse_mode="HTML",
        reply_markup=get_admin_menu_keyboard(),
    )
    return ConversationHandler.END


def cancel_admin_conversation(update: Update, context: CallbackContext) -> int:
    """/cancel buyrug'i kelganda kiritish jarayonini bekor qiladi."""
    context.user_data.clear()
    if update.message:
        update.message.reply_text(
            "❌ Amal bekor qilindi.",
            reply_markup=get_admin_menu_keyboard(),
        )
    return ConversationHandler.END