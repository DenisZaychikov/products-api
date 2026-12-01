from fastapi import FastAPI, HTTPException, status
from typing import Any

app = FastAPI()

PRODUCTS: list[dict[str, Any]] = [
    {
        "id": 1,
        "name": "Ноутбук",
        "category": "Электроника",
        "price": 89990.0,
        "description": "Лёгкий ноутбук для работы и учёбы",
    },
    {
        "id": 2,
        "name": "Смартфон",
        "category": "Электроника",
        "price": 54990.0,
        "description": "Смартфон с хорошей камерой",
    },
    {
        "id": 3,
        "name": "Кофеварка",
        "category": "Бытовая техника",
        "price": 12990.0,
        "description": "Капельная кофеварка для дома",
    },
    {
        "id": 4,
        "name": "Чайник",
        "category": "Бытовая техника",
        "price": 2990.0,
        "description": "Электрический чайник, объём 1.7 л",
    },
    {
        "id": 5,
        "name": "Книга по Python",
        "category": "Книги",
        "price": 1490.0,
        "description": "Введение в язык программирования Python",
    },
    {
        "id": 6,
        "name": "Книга по FastAPI",
        "category": "Книги",
        "price": 1990.0,
        "description": "Практическое руководство по фреймворку FastAPI",
    },
]

@app.get('/health')
def healthcheck():
    return {'status': 'ok'}

@app.get('/products')
async def get_products():
    return PRODUCTS

@app.get("/products/search")
async def search(q: str):
    query = q.casefold()
    result = [product for product in PRODUCTS 
              if query in product.get('name', '').casefold() 
              or query in product.get('description', '').casefold()]
    return result

@app.get('/products/by-price')
async def get_products_by_price(min_price: float, max_price: float):
    result = [product for product in PRODUCTS if product.get('price', 0) >= min_price and product.get('price', 0) <= max_price]
    return result

@app.get('/products/by-category')
async def get_products_by_category(category: str):
    result = []
    for product in PRODUCTS:
        cur_category:str = product.get('category', '')
        if category.casefold() == cur_category.casefold():
            result.append(product)
    return result

@app.get('/products/{product_id}')
async def get_product(product_id: int):
    for product in PRODUCTS:
        if product.get('id') == product_id:
            return product
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                        detail='Продукт не найден')


 
