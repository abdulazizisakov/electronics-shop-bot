# electronics-shop-bot

# Project File Structure

```
electronics_shop_bot/
│
├── bot.py
├── config.py
├── requirements.txt
│
├── handlers/
│   ├── start.py
│   ├── products.py
│   ├── cart.py
│   ├── orders.py
│   └── admin.py
│
├── keyboards/
│   ├── user.py
│   └── admin.py
│
├── services/
│   ├── product_service.py
│   ├── cart_service.py
│   └── order_service.py
│
├── database/
│   ├── db.py
│   ├── users.json
│   ├── products.json
│   ├── categories.json
│   ├── carts.json
│   └── orders.json
│
└── utils/
    └── helpers.py
```


users.json
```json
[
    {
        "telegram_user_id": 513253245345,
        "telegram_username": "fkandsfkbnsd",
        "telegram_firtname": "fadsfsd",
        "firstname": "Ali",
        "lastname": "Valiyev"
    }
]
```

products.json
```json
[
    {
        "id": 32423,
        "name": "fadfads",
        "description": "fadsfsd",
        "status": false,
        "stock": 121,
        "category_id": 23,
        "price": 41324.432,
    }
]
```


categories.json
```json
[
    {
        "id": 32423,
        "name": "fadfads"
    }
]
```


carts.json
```json
[
    {
        "id": 32423,
        "user_id": 4235234534,
        "items": [
            {
                "id": 1,
                "product_id": 123,
                "quantity": 5
            },
            {
                "id": 2,
                "product_id": 122,
                "quantity": 2
            },
        ]
    }
]
```


orders.json
```json
[
    {
        "id": 32423,
        "user_id": 4235234534,
        "total_price": 43214.34,
        "items": [
            {
                "id": 1,
                "product_id": 123,
                "quantity": 5
            },
            {
                "id": 2,
                "product_id": 122,
                "quantity": 2
            },
        ]
    }
]
```
