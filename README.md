# electronics-shop-bot

Elektronika do'koni uchun Telegram bot. Loyiha avval JSON fayllarda ishlagan, hozirda to'liq **PostgreSQL** ma'lumotlar bazasiga (`psycopg2` orqali) o'tkazilgan.

## Asosiy o'zgarishlar (PostgreSQL migratsiyasi)

* **Kutubxonalar:** Loyihaga `psycopg2-binary` moduli qo'shildi (`uv` va `pyproject.toml` yangilandi).
* **Sozlamalar (`.env`, `.env.example`, `config.py`):** PostgreSQL bazasiga ulanish uchun `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` va `DB_PORT` o'zgaruvchilari qo'shildi.
* **Baza bilan ulanish (`database/db.py`):** Eski `load_json`, `save_json` va `ensure_data_files` funksiyalari olib tashlanib, `RealDictCursor` bilan ishlaydigan `get_connection()` funksiyasi yozildi.
* **Jadvallar (SQL):** JSON fayllar o'rniga PostgreSQL'da 7 ta o'zaro bog'langan jadval yaratildi:
  * `users` — foydalanuvchilar ma'lumotlari (`telegram_user_id` primary key).
  * `categories` — mahsulot kategoriyalari.
  * `products` — mahsulotlar (`category_id` orqali bog'langan).
  * `carts` va `cart_items` — foydalanuvchi savatchasi va uning ichidagi mahsulotlar.
  * `orders` va `order_items` — buyurtmalar va buyurtma qilingan mahsulotlar.
* **Servislar (`services/`):**
  * `product_service.py` — kategoriyalar va mahsulotlarni o'qish, qo'shish, `stock` kamaytirish (`SELECT`, `INSERT ... RETURNING`, `UPDATE`).
  * `cart_service.py` — savatchani yaratish, mahsulot qo'shish/yangilash, tozalash va `JOIN` orqali jami summani hisoblash.
  * `order_service.py` — savatchadan buyurtma yaratish va buyurtmalar tarixini bazadan olish.
* **Foydalanuvchilar (`handlers/start.py`):** Ro'yxatdan o'tgan foydalanuvchilarni `users` jadvalidan qidirish va `ON CONFLICT (telegram_user_id) DO UPDATE` yordamida saqlash/yangilash yo'lga qo'yildi.
* **Botni ishga tushirish (`bot.py`):** Eski `ensure_data_files()` chaqiruvi olib tashlandi.

## Ishga tushirish

1. PostgreSQL'da `electronics_shop_db` bazasini yarating va jadvallarni ishga tushiring.
2. `.env` faylida `TOKEN`, `ADMIN_ID` va PostgreSQL ulanish ma'lumotlarini to'ldiring.
3. Boshlang'ich mahsulotlarni bazaga yuklash:
   ```bash
   uv run python -c "from services.product_service import seed_electronics_data; print(seed_electronics_data())"