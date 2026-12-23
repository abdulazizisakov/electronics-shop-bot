from typing import Any

from database.db import get_connection
from services.product_service import get_product_by_id


def get_carts() -> list[dict[str, Any]]:
    """Barcha foydalanuvchilar savatchalarini PostgreSQL dan o'qiydi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, user_id FROM carts ORDER BY id;")
            carts = [dict(row) for row in cur.fetchall()]
            for cart in carts:
                cur.execute(
                    "SELECT id, product_id, quantity FROM cart_items WHERE cart_id = %s ORDER BY id;",
                    (cart["id"],),
                )
                cart["items"] = [dict(item) for item in cur.fetchall()]
            return carts
    finally:
        conn.close()


def get_user_cart(user_id: int) -> dict[str, Any] | None:
    """Berilgan user_id ga tegishli savatchani topadi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, user_id FROM carts WHERE user_id = %s;",
                (int(user_id),),
            )
            cart_row = cur.fetchone()
            if not cart_row:
                return None
            cart = dict(cart_row)
            cur.execute(
                "SELECT id, product_id, quantity FROM cart_items WHERE cart_id = %s ORDER BY id;",
                (cart["id"],),
            )
            cart["items"] = [dict(item) for item in cur.fetchall()]
            return cart
    finally:
        conn.close()


def get_or_create_user_cart(user_id: int) -> dict[str, Any]:
    """Foydalanuvchi savatchasi bo'lsa qaytaradi, bo'lmasa yangisini yaratib saqlaydi."""
    cart = get_user_cart(user_id)
    if cart is not None:
        return cart

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO carts (user_id) VALUES (%s) RETURNING id, user_id;",
                (int(user_id),),
            )
            cart = dict(cur.fetchone())
            cart["items"] = []
        conn.commit()
        return cart
    finally:
        conn.close()


def add_to_cart(user_id: int, product_id: int, quantity: int = 1) -> tuple[bool, str]:
    """Mahsulotni savatchaga qo'shadi yoki miqdorini oshiradi."""
    if quantity <= 0:
        return False, "Miqdor 0 dan katta bo'lishi kerak."

    product = get_product_by_id(product_id)
    if product is None:
        return False, "Mahsulot topilmadi."

    if not bool(product.get("status", True)):
        return False, "Bu mahsulot hozir sotuvda emas."

    stock = int(product.get("stock", 0))
    cart = get_or_create_user_cart(user_id)
    cart_id = int(cart["id"])

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, quantity FROM cart_items WHERE cart_id = %s AND product_id = %s;",
                (cart_id, int(product_id)),
            )
            existing = cur.fetchone()

            if existing:
                new_qty = int(existing["quantity"]) + int(quantity)
                if new_qty > stock:
                    return False, f"Omborda faqat {stock} dona mahsulot qolgan."
                cur.execute(
                    "UPDATE cart_items SET quantity = %s WHERE id = %s;",
                    (new_qty, existing["id"]),
                )
                conn.commit()
                return True, "Mahsulot savatchada yangilandi."

            if int(quantity) > stock:
                return False, f"Omborda faqat {stock} dona mahsulot qolgan."

            cur.execute(
                "INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (%s, %s, %s);",
                (cart_id, int(product_id), int(quantity)),
            )
        conn.commit()
        return True, "Mahsulot savatchaga qo'shildi."
    finally:
        conn.close()


def clear_user_cart(user_id: int) -> None:
    """Foydalanuvchi savatchasidagi barcha mahsulotlarni tozalaydi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM cart_items
                WHERE cart_id IN (SELECT id FROM carts WHERE user_id = %s);
                """,
                (int(user_id),),
            )
        conn.commit()
    finally:
        conn.close()


def calculate_cart_details(user_id: int) -> tuple[list[dict[str, Any]], float]:
    """Savatchadagi har bir mahsulot ma'lumotini (nomi, narxi, summasi) va jami summani hisoblaydi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    ci.id AS item_id,
                    p.id AS product_id,
                    p.name,
                    p.price,
                    ci.quantity
                FROM carts c
                JOIN cart_items ci ON ci.cart_id = c.id
                JOIN products p ON p.id = ci.product_id
                WHERE c.user_id = %s
                ORDER BY ci.id;
                """,
                (int(user_id),),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    detailed_items: list[dict[str, Any]] = []
    total_price = 0.0

    for row in rows:
        quantity = int(row["quantity"])
        price = float(row["price"])
        subtotal = price * quantity
        total_price += subtotal

        detailed_items.append(
            {
                "item_id": row["item_id"],
                "product_id": row["product_id"],
                "name": row["name"],
                "price": price,
                "quantity": quantity,
                "subtotal": subtotal,
            }
        )

    return detailed_items, total_price