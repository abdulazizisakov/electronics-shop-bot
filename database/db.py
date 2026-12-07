import json
from pathlib import Path
from typing import Any

from config import (
    CARTS_FILE,
    CATEGORIES_FILE,
    DATA_DIR,
    ORDERS_FILE,
    PRODUCTS_FILE,
    USERS_FILE,
)

ALL_DATA_FILES: list[Path] = [
    USERS_FILE,
    PRODUCTS_FILE,
    CATEGORIES_FILE,
    CARTS_FILE,
    ORDERS_FILE,
]


def ensure_data_files() -> None:
    """Papka yoki JSON fayllar yo'q bo'lsa, bo'sh ro'yxat [] bilan yaratadi."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for file_path in ALL_DATA_FILES:
        if not file_path.exists():
            file_path.write_text("[]", encoding="utf-8")


def load_json(file_path: Path) -> list[dict[str, Any]]:
    """JSON fayldan ro'yxatni o'qiydi."""
    ensure_data_files()
    raw = file_path.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    data = json.loads(raw)
    return data if isinstance(data, list) else []


def save_json(file_path: Path, data: list[dict[str, Any]]) -> None:
    """Ro'yxatni chiroyli formatda (UTF-8) JSON faylga yozadi."""
    ensure_data_files()
    file_path.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )