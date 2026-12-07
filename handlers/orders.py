from telegram import Update
from telegram.ext import CallbackContext

from services.order_service import get_user_orders
from services.product_service import get_product_by_id
from utils.helpers import format_price


def my_orders_handler(update: Update, context: CallbackContext) -> None:
    """'📦 Buyurtmalarim' tugmasi bosilganda foydalanuvchi buyurtmalarini ko'rsatadi."""
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return

    orders = get_user_orders(int(tg_user.id))
    if not orders:
        update.message.reply_text("📦 Sizda hali buyurtmalar mavjud emas.")
        return

    lines = ["📦 <b>Sizning buyurtmalaringiz:</b>\n"]
    for order in orders:
        order_id = order.get("id")
        total_str = format_price(order.get("total_price", 0))
        lines.append(f"🆔 Buyurtma <b>#{order_id}</b> — <b>{total_str}</b>")

        for item in order.get("items", []):
            product = get_product_by_id(int(item.get("product_id", 0)))
            prod_name = product.get("name", f"Mahsulot #{item.get('product_id')}") if product else f"Mahsulot #{item.get('product_id')}"
            qty = int(item.get("quantity", 0))
            lines.append(f"   • {prod_name} — {qty} dona")

        lines.append("")

    update.message.reply_text("\n".join(lines).strip(), parse_mode="HTML")