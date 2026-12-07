from typing import Any

from config import CARTS_FILE
from database.db import load_json, save_json
from services.product_service import get_product_by_id
from utils.helpers import generate_id


def get_carts() -> list[dict[str, Any]]:
    """Barcha foydalanuvchilar savatchalarini carts.json dan o'qiydi."""
    return load_json(CARTS_FILE)


def get_user_cart(user_id: int) -> dict[str, Any] | None:
    """Berilgan user_id ga tegishli savatchani topadi."""
    for cart in get_carts():
        if int(cart.get("user_id", 0)) == int(user_id):
            return cart
    return None


def get_or_create_user_cart(user_id: int) -> dict[str, Any]:
    """Foydalanuvchi savatchasi bo'lsa qaytaradi, bo'lmasa yangisini yaratib saqlaydi."""
    cart = get_user_cart(user_id)
    if cart is not None:
        return cart

    carts = get_carts()
    new_cart = {
        "id": generate_id(carts),
        "user_id": int(user_id),
        "items": [],
    }
    carts.append(new_cart)
    save_json(CARTS_FILE, carts)
    return new_cart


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
    carts = get_carts()

    # Savatchani topish yoki yaratish
    target_cart = None
    for cart in carts:
        if int(cart.get("user_id", 0)) == int(user_id):
            target_cart = cart
            break

    if target_cart is None:
        target_cart = {
            "id": generate_id(carts),
            "user_id": int(user_id),
            "items": [],
        }
        carts.append(target_cart)

    items: list[dict[str, Any]] = target_cart.setdefault("items", [])

    # Mahsulot savatchada allaqachon bor-yo'qligini tekshirish
    for item in items:
        if int(item.get("product_id", 0)) == int(product_id):
            new_qty = int(item.get("quantity", 0)) + int(quantity)
            if new_qty > stock:
                return False, f"Omborda faqat {stock} dona mahsulot qolgan."
            item["quantity"] = new_qty
            save_json(CARTS_FILE, carts)
            return True, "Mahsulot savatchada yangilandi."

    if int(quantity) > stock:
        return False, f"Omborda faqat {stock} dona mahsulot qolgan."

    new_item = {
        "id": generate_id(items),
        "product_id": int(product_id),
        "quantity": int(quantity),
    }
    items.append(new_item)
    save_json(CARTS_FILE, carts)
    return True, "Mahsulot savatchaga qo'shildi."


def clear_user_cart(user_id: int) -> None:
    """Foydalanuvchi savatchasidagi barcha mahsulotlarni tozalaydi."""
    carts = get_carts()
    for cart in carts:
        if int(cart.get("user_id", 0)) == int(user_id):
            cart["items"] = []
            break
    save_json(CARTS_FILE, carts)


def calculate_cart_details(user_id: int) -> tuple[list[dict[str, Any]], float]:
    """Savatchadagi har bir mahsulot ma'lumotini (nomi, narxi, summasi) va jami summani hisoblaydi."""
    cart = get_user_cart(user_id)
    if not cart:
        return [], 0.0

    detailed_items: list[dict[str, Any]] = []
    total_price = 0.0

    for item in cart.get("items", []):
        product = get_product_by_id(int(item.get("product_id", 0)))
        if product is None:
            continue
        quantity = int(item.get("quantity", 0))
        price = float(product.get("price", 0.0))
        subtotal = price * quantity
        total_price += subtotal

        detailed_items.append(
            {
                "item_id": item.get("id"),
                "product_id": product.get("id"),
                "name": product.get("name"),
                "price": price,
                "quantity": quantity,
                "subtotal": subtotal,
            }
        )

    return detailed_items, total_price