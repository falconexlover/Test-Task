#!/usr/bin/env python3
"""Тест формата выходных данных"""
import json
import time
from alkoteka_parser.items import AlkotekaItem

def test_output_format():
    """Проверка формата выходных данных"""
    print("=== Тест формата выходных данных ===\n")
    
    # Создаем тестовый item
    item = AlkotekaItem()
    
    # Заполняем все обязательные поля
    item['timestamp'] = int(time.time())
    item['RPC'] = "12345"
    item['url'] = "https://alkoteka.com/product/12345"
    item['title'] = "Тестовый напиток, 0.5л"
    item['marketing_tags'] = ["Популярный", "Акция"]
    item['brand'] = "ТестБренд"
    item['section'] = ["Алкоголь", "Слабоалкогольные напитки"]
    item['price_data'] = {
        "current": 299.99,
        "original": 399.99,
        "sale_tag": "Скидка 25%"
    }
    item['stock'] = {
        "in_stock": True,
        "count": 0
    }
    item['assets'] = {
        "main_image": "https://example.com/image.jpg",
        "set_images": ["https://example.com/image1.jpg"],
        "view360": [],
        "video": []
    }
    item['metadata'] = {
        "__description": "Описание тестового товара",
        "Артикул": "12345",
        "Страна": "Россия",
        "Объем": "0.5л"
    }
    item['variants'] = 2
    
    # Преобразуем в dict для JSON
    item_dict = dict(item)
    
    # Проверяем структуру
    errors = []
    
    # Проверка обязательных полей
    required_fields = [
        'timestamp', 'RPC', 'url', 'title', 'marketing_tags',
        'brand', 'section', 'price_data', 'stock', 'assets',
        'metadata', 'variants'
    ]
    
    for field in required_fields:
        if field not in item_dict:
            errors.append(f"Отсутствует обязательное поле: {field}")
    
    # Проверка типов
    if not isinstance(item_dict.get('timestamp'), int):
        errors.append("timestamp должен быть int")
    if not isinstance(item_dict.get('RPC'), str):
        errors.append("RPC должен быть str")
    if not isinstance(item_dict.get('marketing_tags'), list):
        errors.append("marketing_tags должен быть list")
    if not isinstance(item_dict.get('section'), list):
        errors.append("section должен быть list")
    if not isinstance(item_dict.get('price_data'), dict):
        errors.append("price_data должен быть dict")
    if not isinstance(item_dict.get('stock'), dict):
        errors.append("stock должен быть dict")
    if not isinstance(item_dict.get('assets'), dict):
        errors.append("assets должен быть dict")
    if not isinstance(item_dict.get('metadata'), dict):
        errors.append("metadata должен быть dict")
    if not isinstance(item_dict.get('variants'), int):
        errors.append("variants должен быть int")
    
    # Проверка вложенных структур
    price_data = item_dict.get('price_data', {})
    if 'current' not in price_data:
        errors.append("price_data.current отсутствует")
    if 'original' not in price_data:
        errors.append("price_data.original отсутствует")
    if 'sale_tag' not in price_data:
        errors.append("price_data.sale_tag отсутствует")
    
    stock = item_dict.get('stock', {})
    if 'in_stock' not in stock:
        errors.append("stock.in_stock отсутствует")
    if 'count' not in stock:
        errors.append("stock.count отсутствует")
    
    assets = item_dict.get('assets', {})
    required_assets = ['main_image', 'set_images', 'view360', 'video']
    for asset_field in required_assets:
        if asset_field not in assets:
            errors.append(f"assets.{asset_field} отсутствует")
    
    metadata = item_dict.get('metadata', {})
    if '__description' not in metadata:
        errors.append("metadata.__description отсутствует")
    
    # Выводим результат
    if errors:
        print("❌ ОШИБКИ В ФОРМАТЕ:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("✅ Все обязательные поля присутствуют")
        print("✅ Все типы данных корректны")
        print("✅ Вложенные структуры корректны\n")
        
        # Показываем пример JSON
        print("=== Пример выходных данных (JSON) ===")
        print(json.dumps(item_dict, ensure_ascii=False, indent=2))
        print("\n✅ Формат данных соответствует требованиям!")
        return True

if __name__ == '__main__':
    success = test_output_format()
    exit(0 if success else 1)


