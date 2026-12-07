import logging

from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ConversationHandler,
    Filters,
    MessageHandler,
    Updater,
)

from config import BOT_TOKEN
from database.db import ensure_data_files
from handlers.admin import (
    ADD_CATEGORY_NAME,
    ADD_PRODUCT_CATEGORY,
    ADD_PRODUCT_DESC,
    ADD_PRODUCT_NAME,
    ADD_PRODUCT_PRICE,
    ADD_PRODUCT_STOCK,
    admin_command,
    admin_orders_list_handler,
    admin_products_list_handler,
    back_to_user_menu_handler,
    cancel_admin_conversation,
    receive_category_name,
    receive_product_category,
    receive_product_desc,
    receive_product_name,
    receive_product_price,
    receive_product_stock,
    start_add_category,
    start_add_product,
)
from handlers.cart import cart_callback_handler, show_cart_handler
from handlers.orders import my_orders_handler
from handlers.products import (
    add_to_cart_callback_handler,
    category_callback_handler,
    show_categories_handler,
)
from handlers.start import profile_handler, start_command

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def main() -> None:
    """Botni ishga tushiradi va barcha handlerlarni ulaydi."""
    ensure_data_files()

    updater = Updater(token=BOT_TOKEN, use_context=True)
    dispatcher = updater.dispatcher

    # Asosiy buyruqlar va foydalanuvchi tugmalari
    dispatcher.add_handler(CommandHandler("start", start_command))
    dispatcher.add_handler(CommandHandler("admin", admin_command))
    dispatcher.add_handler(MessageHandler(Filters.text("🛍 Mahsulotlar"), show_categories_handler))
    dispatcher.add_handler(MessageHandler(Filters.text("🛒 Savatcha"), show_cart_handler))
    dispatcher.add_handler(MessageHandler(Filters.text("📦 Buyurtmalarim"), my_orders_handler))
    dispatcher.add_handler(MessageHandler(Filters.text("👤 Profil"), profile_handler))
    dispatcher.add_handler(MessageHandler(Filters.text("🔙 Foydalanuvchi menyusi"), back_to_user_menu_handler))

    # Admin ro'yxatlari
    dispatcher.add_handler(MessageHandler(Filters.text("📋 Mahsulotlar ro'yxati"), admin_products_list_handler))
    dispatcher.add_handler(MessageHandler(Filters.text("📑 Buyurtmalar"), admin_orders_list_handler))

    # Admin: Kategoriya qo'shish ConversationHandler
    add_category_conv = ConversationHandler(
        entry_points=[MessageHandler(Filters.text("➕ Kategoriya qo'shish"), start_add_category)],
        states={
            ADD_CATEGORY_NAME: [MessageHandler(Filters.text & ~Filters.command, receive_category_name)],
        },
        fallbacks=[CommandHandler("cancel", cancel_admin_conversation)],
    )

    # Admin: Mahsulot qo'shish ConversationHandler
    add_product_conv = ConversationHandler(
        entry_points=[MessageHandler(Filters.text("➕ Mahsulot qo'shish"), start_add_product)],
        states={
            ADD_PRODUCT_CATEGORY: [CallbackQueryHandler(receive_product_category, pattern=r"^adm_cat:")],
            ADD_PRODUCT_NAME: [MessageHandler(Filters.text & ~Filters.command, receive_product_name)],
            ADD_PRODUCT_DESC: [MessageHandler(Filters.text & ~Filters.command, receive_product_desc)],
            ADD_PRODUCT_PRICE: [MessageHandler(Filters.text & ~Filters.command, receive_product_price)],
            ADD_PRODUCT_STOCK: [MessageHandler(Filters.text & ~Filters.command, receive_product_stock)],
        },
        fallbacks=[CommandHandler("cancel", cancel_admin_conversation)],
    )

    dispatcher.add_handler(add_category_conv)
    dispatcher.add_handler(add_product_conv)

    # Inline callback tugmalar
    dispatcher.add_handler(CallbackQueryHandler(category_callback_handler, pattern=r"^cat:"))
    dispatcher.add_handler(CallbackQueryHandler(add_to_cart_callback_handler, pattern=r"^add_cart:"))
    dispatcher.add_handler(CallbackQueryHandler(cart_callback_handler, pattern=r"^cart:"))

    print("Elektronika do'koni boti ishga tushdi...")
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()