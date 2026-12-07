from fastapi import FastAPI, HTTPException, status, Body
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

@app.post('/products', status_code=status.HTTP_201_CREATED)
async def create_product(product: dict[str, Any] = Body(
    ...,
    examples=[{'name': 'Название товара',
             'category': 'Категория',
             'price': 0.0,
             'description': 'Описание товара'}])
             ):
    name = product.get('name')
    category = product.get('category')
    price = product.get('price')
    description = product.get('description')

    errors = []

    if not isinstance(name, str) or not name.strip():
        errors.append('поле name обязательное и не должно быть пустой строкой')

    if not isinstance(category, str) or not category.strip():
        errors.append('поле category обязательное и не должно быть пустой строкой')

    if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
        errors.append('Поле price обязательно и должно быть неотрицательным числом')

    if not isinstance(description, str) or not description.strip():
        description = ''

    if errors:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, 
                      detail=errors)

    next_id = max(prod['id'] for prod in PRODUCTS) + 1
    new_product = {
        'id': next_id,
        'name': name,
        'category': category, 
        'price': price,
        'description': description
    }
    PRODUCTS.append(new_product)
    return new_product

@app.put('/products/{product_id}', status_code=status.HTTP_204_NO_CONTENT)
async def update_product(
    product_id: int,
    product: dict[str, Any] = Body(
        ...,
        examples=[{'name': 'Название товара',
                 'category': 'Категория',
                 'price': 0.0,
                 'description': 'Описание товара'}])
                 ):
    
    name = product.get('name')
    category = product.get('category')
    price = product.get('price')
    description = product.get('description')

    errors = []
    
    if not isinstance(name, str) or not name.strip():
        errors.append('поле name обязательное и не должно быть пустой строкой')

    if not isinstance(category, str) or not category.strip():
        errors.append('поле category обязательное и не должно быть пустой строкой')

    if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
        errors.append('Поле price обязательно и должно быть неотрицательным числом')

    if not isinstance(description, str) or not description.strip():
        description = ''

    if errors:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                            detail=errors)

    for i in range(len(PRODUCTS)):
        if PRODUCTS[i].get('id') == product_id:
            PRODUCTS[i] = {
                'id': product_id,
                'name': name,
                'price': price,
                'category': category, 
                'description': description
            }
            return
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail='Такого product_id нет')

@app.delete('/products/{product_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: int):
    for i in range(len(PRODUCTS)):
        if PRODUCTS[i].get('id') == product_id:
            PRODUCTS.pop(i)
            return
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Такого продукта нет')
