from typing import Any

from config import CATEGORIES_FILE, PRODUCTS_FILE
from database.db import load_json, save_json
from utils.helpers import generate_id


def get_categories() -> list[dict[str, Any]]:
    """Barcha kategoriyalar ro'yxatini qaytaradi."""
    return load_json(CATEGORIES_FILE)


def get_category_by_id(category_id: int) -> dict[str, Any] | None:
    """ID bo'yicha bitta kategoriyani topadi."""
    for category in get_categories():
        if int(category.get("id", 0)) == int(category_id):
            return category
    return None


def add_category(name: str) -> dict[str, Any]:
    """Yangi kategoriya yaratib, categories.json ga saqlaydi."""
    categories = get_categories()
    new_category = {
        "id": generate_id(categories),
        "name": name.strip(),
    }
    categories.append(new_category)
    save_json(CATEGORIES_FILE, categories)
    return new_category


def get_products(only_active: bool = False) -> list[dict[str, Any]]:
    """Mahsulotlar ro'yxatini qaytaradi (ixtiyoriy faqat faol mahsulotlar)."""
    products = load_json(PRODUCTS_FILE)
    if not only_active:
        return products
    return [
        product
        for product in products
        if bool(product.get("status", True)) and int(product.get("stock", 0)) > 0
    ]


def get_products_by_category(category_id: int, only_active: bool = True) -> list[dict[str, Any]]:
    """Berilgan kategoriya ID bo'yicha mahsulotlarni qaytaradi."""
    products = get_products(only_active=only_active)
    return [
        product
        for product in products
        if int(product.get("category_id", 0)) == int(category_id)
    ]


def get_product_by_id(product_id: int) -> dict[str, Any] | None:
    """ID bo'yicha bitta mahsulotni topadi."""
    for product in get_products(only_active=False):
        if int(product.get("id", 0)) == int(product_id):
            return product
    return None


def add_product(
    name: str,
    description: str,
    price: float,
    stock: int,
    category_id: int,
    status: bool = True,
) -> dict[str, Any]:
    """Yangi mahsulot qo'shib, products.json ga saqlaydi."""
    products = get_products(only_active=False)
    new_product = {
        "id": generate_id(products),
        "name": name.strip(),
        "description": description.strip(),
        "status": bool(status),
        "stock": int(stock),
        "category_id": int(category_id),
        "price": float(price),
    }
    products.append(new_product)
    save_json(PRODUCTS_FILE, products)
    return new_product


def decrease_stock(product_id: int, quantity: int) -> bool:
    """Buyurtma rasmiylashtirilganda mahsulot qoldig'ini (stock) kamaytiradi."""
    products = get_products(only_active=False)
    for product in products:
        if int(product.get("id", 0)) == int(product_id):
            current_stock = int(product.get("stock", 0))
            if current_stock < int(quantity):
                return False
            product["stock"] = current_stock - int(quantity)
            if product["stock"] == 0:
                product["status"] = False
            save_json(PRODUCTS_FILE, products)
            return True
    return False