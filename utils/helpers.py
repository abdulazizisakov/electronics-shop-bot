from typing import Any

from config import ADMIN_IDS


def generate_id(items: list[dict[str, Any]]) -> int:
    """Elementlar ro'yxati uchun yangi unikal butun ID qaytaradi."""
    if not items:
        return 1
    max_id = max(int(item.get("id", 0)) for item in items)
    return max_id + 1


def format_price(price: float | int) -> str:
    """Narxni bo'shliqlar bilan ajratib, so'm ko'rinishida formatlaydi."""
    if float(price).is_integer():
        formatted = f"{int(price):,}".replace(",", " ")
    else:
        formatted = f"{float(price):,.2f}".replace(",", " ")
    return f"{formatted} so'm"


def is_admin(user_id: int | None) -> bool:
    """Berilgan Telegram user_id adminlar ro'yxatida bor-yo'qligini tekshiradi."""
    if user_id is None:
        return False
    return int(user_id) in ADMIN_IDS