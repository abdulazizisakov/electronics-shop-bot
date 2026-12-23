from typing import Any

from database.db import get_connection


def get_categories() -> list[dict[str, Any]]:
    """Barcha kategoriyalar ro'yxatini PostgreSQL dan qaytaradi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name FROM categories ORDER BY id;")
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def get_category_by_id(category_id: int) -> dict[str, Any] | None:
    """ID bo'yicha bitta kategoriyani topadi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, name FROM categories WHERE id = %s;",
                (int(category_id),),
            )
            row = cur.fetchone()
            return dict(row) if row else None
    finally:
        conn.close()


def add_category(name: str) -> dict[str, Any]:
    """Yangi kategoriya yaratib, PostgreSQL ga saqlaydi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO categories (name) VALUES (%s) RETURNING id, name;",
                (name.strip(),),
            )
            row = cur.fetchone()
        conn.commit()
        return dict(row)
    finally:
        conn.close()


def get_products(only_active: bool = False) -> list[dict[str, Any]]:
    """Mahsulotlar ro'yxatini qaytaradi (ixtiyoriy faqat faol mahsulotlar)."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if only_active:
                cur.execute(
                    """
                    SELECT id, name, description, status, stock, category_id, price
                    FROM products
                    WHERE status = TRUE AND stock > 0
                    ORDER BY id;
                    """
                )
            else:
                cur.execute(
                    """
                    SELECT id, name, description, status, stock, category_id, price
                    FROM products
                    ORDER BY id;
                    """
                )
            rows = cur.fetchall()
            result = []
            for row in rows:
                item = dict(row)
                item["price"] = float(item["price"])
                result.append(item)
            return result
    finally:
        conn.close()


def get_products_by_category(category_id: int, only_active: bool = True) -> list[dict[str, Any]]:
    """Berilgan kategoriya ID bo'yicha mahsulotlarni qaytaradi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if only_active:
                cur.execute(
                    """
                    SELECT id, name, description, status, stock, category_id, price
                    FROM products
                    WHERE category_id = %s AND status = TRUE AND stock > 0
                    ORDER BY id;
                    """,
                    (int(category_id),),
                )
            else:
                cur.execute(
                    """
                    SELECT id, name, description, status, stock, category_id, price
                    FROM products
                    WHERE category_id = %s
                    ORDER BY id;
                    """,
                    (int(category_id),),
                )
            rows = cur.fetchall()
            result = []
            for row in rows:
                item = dict(row)
                item["price"] = float(item["price"])
                result.append(item)
            return result
    finally:
        conn.close()


def get_product_by_id(product_id: int) -> dict[str, Any] | None:
    """ID bo'yicha bitta mahsulotni topadi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, description, status, stock, category_id, price
                FROM products
                WHERE id = %s;
                """,
                (int(product_id),),
            )
            row = cur.fetchone()
            if not row:
                return None
            item = dict(row)
            item["price"] = float(item["price"])
            return item
    finally:
        conn.close()


def add_product(
    name: str,
    description: str,
    price: float,
    stock: int,
    category_id: int,
    status: bool = True,
) -> dict[str, Any]:
    """Yangi mahsulot qo'shib, PostgreSQL ga saqlaydi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO products (name, description, status, stock, category_id, price)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, name, description, status, stock, category_id, price;
                """,
                (
                    name.strip(),
                    description.strip(),
                    bool(status),
                    int(stock),
                    int(category_id),
                    float(price),
                ),
            )
            row = cur.fetchone()
        conn.commit()
        item = dict(row)
        item["price"] = float(item["price"])
        return item
    finally:
        conn.close()


def decrease_stock(product_id: int, quantity: int) -> bool:
    """Buyurtma rasmiylashtirilganda mahsulot qoldig'ini (stock) kamaytiradi."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE products
                SET stock = stock - %s,
                    status = CASE WHEN stock - %s = 0 THEN FALSE ELSE status END
                WHERE id = %s AND stock >= %s
                RETURNING id;
                """,
                (int(quantity), int(quantity), int(product_id), int(quantity)),
            )
            updated = cur.fetchone()
        conn.commit()
        return updated is not None
    finally:
        conn.close()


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