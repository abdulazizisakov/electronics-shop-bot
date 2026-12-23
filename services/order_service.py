from typing import Any

from database.db import get_connection
from services.cart_service import calculate_cart_details, clear_user_cart
from services.product_service import decrease_stock


def get_orders() -> list[dict[str, Any]]:
    """Barcha buyurtmalar ro'yxatini PostgreSQL dan qaytaradi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, user_id, total_price FROM orders ORDER BY id DESC;")
            orders = []
            for row in cur.fetchall():
                order = dict(row)
                order["total_price"] = float(order["total_price"])
                cur.execute(
                    "SELECT id, product_id, quantity FROM order_items WHERE order_id = %s ORDER BY id;",
                    (order["id"],),
                )
                order["items"] = [dict(item) for item in cur.fetchall()]
                orders.append(order)
            return orders
    finally:
        conn.close()


def get_user_orders(user_id: int) -> list[dict[str, Any]]:
    """Faqat berilgan user_id ga tegishli buyurtmalarni qaytaradi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, user_id, total_price FROM orders WHERE user_id = %s ORDER BY id DESC;",
                (int(user_id),),
            )
            orders = []
            for row in cur.fetchall():
                order = dict(row)
                order["total_price"] = float(order["total_price"])
                cur.execute(
                    "SELECT id, product_id, quantity FROM order_items WHERE order_id = %s ORDER BY id;",
                    (order["id"],),
                )
                order["items"] = [dict(item) for item in cur.fetchall()]
                orders.append(order)
            return orders
    finally:
        conn.close()


def create_order_from_cart(user_id: int) -> tuple[bool, str, dict[str, Any] | None]:
    """Foydalanuvchi savatchasidagi mahsulotlardan yangi buyurtma yaratadi."""
    detailed_items, total_price = calculate_cart_details(user_id)
    if not detailed_items:
        return False, "Savatchangiz bo'sh.", None

    # Avval barcha mahsulotlar uchun omborda yetarli stock borligini tekshiramiz va kamaytiramiz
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

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO orders (user_id, total_price)
                VALUES (%s, %s)
                RETURNING id, user_id, total_price;
                """,
                (int(user_id), float(total_price)),
            )
            order = dict(cur.fetchone())
            order["total_price"] = float(order["total_price"])
            order_id = order["id"]

            order_items = []
            for item in detailed_items:
                cur.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, quantity)
                    VALUES (%s, %s, %s)
                    RETURNING id, product_id, quantity;
                    """,
                    (order_id, int(item["product_id"]), int(item["quantity"])),
                )
                order_items.append(dict(cur.fetchone()))

            order["items"] = order_items
        conn.commit()
    finally:
        conn.close()

    clear_user_cart(user_id)
    return True, "Buyurtma muvaffaqiyatli rasmiylashtirildi!", order