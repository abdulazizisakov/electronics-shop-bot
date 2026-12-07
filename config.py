from pathlib import Path
import os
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

# Kerakli kanal yoki guruhlarni shu ro'yxatga qo'shing:
# CHANNELS = [
#     {
#         "chat_id": "@sizning_kanal",
#         "title": "Kanal nomi",
#         "url": "https://t.me/sizning_kanal",
#     },
# ]
CHANNELS: list[dict[str, str | int]] = []

BASE_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = BASE_DIR / "database"

USERS_FILE: Path = DATA_DIR / "users.json"
PRODUCTS_FILE: Path = DATA_DIR / "products.json"
CATEGORIES_FILE: Path = DATA_DIR / "categories.json"
CARTS_FILE: Path = DATA_DIR / "carts.json"
ORDERS_FILE: Path = DATA_DIR / "orders.json"