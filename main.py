from fastapi import FastAPI, HTTPException, status, Body
from pydantic import BaseModel, Field
from typing import Any

app = FastAPI()

class PorductBase(BaseModel):
    name: str = Field(min_length=3, description='Имя')
    category: str = Field(min_length=3, description='Категория')
    price: float = Field(ge=0, description='Цена')
    description: str = Field(default='', description='Описание')

class Product(PorductBase):
    id: int

PRODUCTS: list[Product] = [
    Product(
        id=1,
        name="Ноутбук",
        category="Электроника",
        price=89990.0,
        description="Лёгкий ноутбук для работы и учёбы",
        ),
    Product(
        id=2,
        name="Смартфон",
        category="Электроника",
        price=54990.0,
        description="Смартфон с хорошей камерой",
        ),
    Product(
        id=3,
        name="Кофеварка",
        category="Бытовая техника",
        price=12990.0,
        description="Капельная кофеварка для дома",
        ),
    Product(
        id=4,
        name="Чайник",
        category="Бытовая техника",
        price=2990.0,
        description="Электрический чайник, объём 1.7 л",
        ),
    Product(
        id=5,
        name="Книга по Python",
        category="Книги",
        price=1490.0,
        description="Введение в язык программирования Python",
        ),
    Product(
        id=6,
        name="Книга по FastAPI",
        category="Книги",
        price=1990.0,
        description="Практическое руководство по фреймворку FastAPI",
        )
]

@app.get('/health')
def healthcheck():
    return {'status': 'ok'}

@app.get('/products', response_model=list[Product])
async def get_products():
    return PRODUCTS

@app.get("/products/search", response_model=list[Product])
async def search_products(q: str):
    query = q.casefold()
    return [product for product in PRODUCTS
            if query in product.name.casefold()
            or query in product.description.casefold()]

@app.get('/products/by-price', response_model=list[Product])
async def get_products_by_price(min_price: float, max_price: float):
    return [product for product in PRODUCTS 
            if product.price >= min_price and product.price <= max_price]
    
@app.get('/products/by-category', response_model=list[Product])
async def get_products_by_category(category: str):
    return [product for product in PRODUCTS 
            if product.category.casefold() == category.casefold()]
    
@app.get('/products/{product_id}', response_model=Product)
async def get_product(product_id: int):
    try:
        return [product for product in PRODUCTS if product.id == product_id][0]
    except IndexError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                detail='Продукт не найден')
    # for product in PRODUCTS:
    #     if product.get('id') == product_id:
    #         return product
    # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
    #                     detail='Продукт не найден')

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
