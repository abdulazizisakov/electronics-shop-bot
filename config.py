import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("TOKEN topilmadi! .env faylni tekshiring.")

_raw_admin_ids = os.getenv("ADMIN_ID", "")
ADMIN_IDS: list[int] = [
    int(admin_id.strip())
    for admin_id in _raw_admin_ids.split(",")
    if admin_id.strip().isdigit()
]

# Majburiy obuna uchun kanal yoki guruhlar ro'yxati.
# Eslatma: bot ushbu kanal/guruhda admin bo'lishi shart.
# Agar kanal yopiq bo'lsa, chat_id ga "-100..." raqamli ID kiriting.
CHANNELS: list[dict[str, str | int]] = [
    {
        "chat_id": "@networkdevelopers77",
        "title": "Network developers",
        "url": "https://t.me/networkdevelopers77",
    },
]

# PostgreSQL ulanish sozlamalari
DB_NAME: str = os.getenv("DB_NAME", "electronics_shop_db").strip()
DB_USER: str = os.getenv("DB_USER", "postgres").strip()
DB_PASSWORD: str = os.getenv("DB_PASSWORD", "").strip()
DB_HOST: str = os.getenv("DB_HOST", "localhost").strip()
DB_PORT: str = os.getenv("DB_PORT", "5434").strip()

BASE_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = BASE_DIR / "database"

USERS_FILE: Path = DATA_DIR / "users.json"
PRODUCTS_FILE: Path = DATA_DIR / "products.json"
CATEGORIES_FILE: Path = DATA_DIR / "categories.json"
CARTS_FILE: Path = DATA_DIR / "carts.json"
ORDERS_FILE: Path = DATA_DIR / "orders.json"