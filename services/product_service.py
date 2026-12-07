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


def seed_electronics_data() -> dict[str, int]:
    """Elektronika do'koni uchun asosiy kategoriyalar va oz miqdorda namuna mahsulotlar qo'shadi."""
    catalog: dict[str, list[dict[str, Any]]] = {
        "Smartfonlar": [
            {
                "name": "Redmi Note 13 8/256GB",
                "description": "AMOLED ekran, 108 MP kamera, 5000 mAh batareya",
                "price": 2650000,
                "stock": 8,
            },
            {
                "name": "Samsung Galaxy A35 8/128GB",
                "description": "Super AMOLED 120Hz, 50 MP OIS kamera, IP67 himoya",
                "price": 3850000,
                "stock": 6,
            },
        ],
        "Noutbuklar": [
            {
                "name": "Lenovo IdeaPad Slim 3 i5",
                "description": "15.6 FHD, Core i5, 16GB RAM, 512GB SSD",
                "price": 6400000,
                "stock": 4,
            },
            {
                "name": "ASUS VivoBook 15 Ryzen 5",
                "description": "15.6 FHD, Ryzen 5, 8GB RAM, 512GB SSD",
                "price": 5750000,
                "stock": 5,
            },
        ],
        "Quloqchinlar": [
            {
                "name": "Redmi Buds 5",
                "description": "Shovqinni kamaytirish (ANC), 40 soatgacha ishlash",
                "price": 340000,
                "stock": 15,
            },
            {
                "name": "JBL Tune 520BT",
                "description": "Simsiz on-ear quloqchin, JBL Pure Bass, 57 soat quvvat",
                "price": 520000,
                "stock": 10,
            },
        ],
        "Zaryadlagichlar": [
            {
                "name": "Baseus 65W GaN USB-C",
                "description": "Tezkor zaryadlash adapteri, noutbuk va telefon uchun",
                "price": 290000,
                "stock": 12,
            },
            {
                "name": "Xiaomi 33W Turbo Charge",
                "description": "USB-A + kabel komplekti, tez quvvatlash",
                "price": 165000,
                "stock": 20,
            },
        ],
        "Aksessuarlar": [
            {
                "name": "Logitech M171 Simsiz Sichqoncha",
                "description": "2.4 GHz USB qabul qilgich, qulay ergonomik korpus",
                "price": 145000,
                "stock": 14,
            },
            {
                "name": "Ugreen USB-C Hub 4-in-1",
                "description": "4 ta USB 3.0 port, alyuminiy korpus",
                "price": 230000,
                "stock": 9,
            },
        ],
    }

    existing_categories = {
        str(cat.get("name", "")).strip().lower(): int(cat["id"])
        for cat in get_categories()
        if cat.get("id") is not None
    }
    existing_products = {
        str(prod.get("name", "")).strip().lower()
        for prod in get_products(only_active=False)
    }

    added_categories = 0
    added_products = 0

    for cat_name, items in catalog.items():
        key = cat_name.lower()
        if key not in existing_categories:
            created_cat = add_category(cat_name)
            existing_categories[key] = int(created_cat["id"])
            added_categories += 1

        category_id = existing_categories[key]
        for item in items:
            prod_key = str(item["name"]).strip().lower()
            if prod_key not in existing_products:
                add_product(
                    name=str(item["name"]),
                    description=str(item["description"]),
                    price=float(item["price"]),
                    stock=int(item["stock"]),
                    category_id=category_id,
                    status=int(item["stock"]) > 0,
                )
                existing_products.add(prod_key)
                added_products += 1

    return {"categories": added_categories, "products": added_products}