from typing import Any

from config import ORDERS_FILE
from database.db import load_json, save_json
from services.cart_service import calculate_cart_details, clear_user_cart
from services.product_service import decrease_stock
from utils.helpers import generate_id


def get_orders() -> list[dict[str, Any]]:
    """Barcha buyurtmalar ro'yxatini orders.json dan qaytaradi."""
    return load_json(ORDERS_FILE)


def get_user_orders(user_id: int) -> list[dict[str, Any]]:
    """Faqat berilgan user_id ga tegishli buyurtmalarni qaytaradi."""
    return [
        order
        for order in get_orders()
        if int(order.get("user_id", 0)) == int(user_id)
    ]


def create_order_from_cart(user_id: int) -> tuple[bool, str, dict[str, Any] | None]:
    """Foydalanuvchi savatchasidagi mahsulotlardan yangi buyurtma yaratadi."""
    detailed_items, total_price = calculate_cart_details(user_id)
    if not detailed_items:
        return False, "Savatchangiz bo'sh.", None

    # Avval barcha mahsulotlar uchun omborda yetarli stock borligini tekshiramiz
    for item in detailed_items:
        product_id = int(item["product_id"])
        quantity = int(item["quantity"])
        ok = decrease_stock(product_id, quantity)
        if not ok:
            return (
                False,
                f"'{item['name']}' mahsulotidan omborda yetarli miqdor qolmagan.",
                None,
            )

    order_items = [
        {
            "id": idx + 1,
            "product_id": int(item["product_id"]),
            "quantity": int(item["quantity"]),
        }
        for idx, item in enumerate(detailed_items)
    ]

    orders = get_orders()
    new_order = {
        "id": generate_id(orders),
        "user_id": int(user_id),
        "total_price": float(total_price),
        "items": order_items,
    }

    orders.append(new_order)
    save_json(ORDERS_FILE, orders)
    clear_user_cart(user_id)

    return True, "Buyurtma muvaffaqiyatli rasmiylashtirildi!", new_order