#!/usr/bin/env python3
"""
Тест для проверки формата выходных данных парсера
"""
import json
import sys
import os
from pathlib import Path

# Добавляем путь к основному модулю
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


def validate_item_format(item):
    """
    Проверяет, что элемент соответствует требуемому формату
    """
    errors = []
    
    # Проверка обязательных полей
    required_fields = [
        'timestamp', 'RPC', 'url', 'title', 'marketing_tags',
        'brand', 'section', 'price_data', 'stock', 'assets',
        'metadata', 'variants'
    ]
    
    for field in required_fields:
        if field not in item:
            errors.append(f"Отсутствует обязательное поле: {field}")
    
    # Проверка типов данных
    if 'timestamp' in item and not isinstance(item['timestamp'], int):
        errors.append(f"Поле timestamp должно быть int, получено: {type(item['timestamp'])}")
    
    if 'RPC' in item and not isinstance(item['RPC'], str):
        errors.append(f"Поле RPC должно быть str, получено: {type(item['RPC'])}")
    
    if 'url' in item and not isinstance(item['url'], str):
        errors.append(f"Поле url должно быть str, получено: {type(item['url'])}")
    
    if 'title' in item and not isinstance(item['title'], str):
        errors.append(f"Поле title должно быть str, получено: {type(item['title'])}")
    
    if 'marketing_tags' in item and not isinstance(item['marketing_tags'], list):
        errors.append(f"Поле marketing_tags должно быть list, получено: {type(item['marketing_tags'])}")
    
    if 'brand' in item and not isinstance(item['brand'], str):
        errors.append(f"Поле brand должно быть str, получено: {type(item['brand'])}")
    
    if 'section' in item and not isinstance(item['section'], list):
        errors.append(f"Поле section должно быть list, получено: {type(item['section'])}")
    
    # Проверка вложенных структур
    if 'price_data' in item:
        price_data = item['price_data']
        if not isinstance(price_data, dict):
            errors.append(f"Поле price_data должно быть dict, получено: {type(price_data)}")
        else:
            required_price_fields = ['current', 'original', 'sale_tag']
            for field in required_price_fields:
                if field not in price_data:
                    errors.append(f"Поле price_data.{field} отсутствует")
            if 'current' in price_data and not isinstance(price_data['current'], (int, float)):
                errors.append(f"Поле price_data.current должно быть числом, получено: {type(price_data['current'])}")
            if 'original' in price_data and not isinstance(price_data['original'], (int, float)):
                errors.append(f"Поле price_data.original должно быть числом, получено: {type(price_data['original'])}")
            if 'sale_tag' in price_data and not isinstance(price_data['sale_tag'], str):
                errors.append(f"Поле price_data.sale_tag должно быть str, получено: {type(price_data['sale_tag'])}")
    
    if 'stock' in item:
        stock = item['stock']
        if not isinstance(stock, dict):
            errors.append(f"Поле stock должно быть dict, получено: {type(stock)}")
        else:
            required_stock_fields = ['in_stock', 'count']
            for field in required_stock_fields:
                if field not in stock:
                    errors.append(f"Поле stock.{field} отсутствует")
            if 'in_stock' in stock and not isinstance(stock['in_stock'], bool):
                errors.append(f"Поле stock.in_stock должно быть bool, получено: {type(stock['in_stock'])}")
            if 'count' in stock and not isinstance(stock['count'], int):
                errors.append(f"Поле stock.count должно быть int, получено: {type(stock['count'])}")
    
    if 'assets' in item:
        assets = item['assets']
        if not isinstance(assets, dict):
            errors.append(f"Поле assets должно быть dict, получено: {type(assets)}")
        else:
            required_assets_fields = ['main_image', 'set_images', 'view360', 'video']
            for field in required_assets_fields:
                if field not in assets:
                    errors.append(f"Поле assets.{field} отсутствует")
            if 'main_image' in assets and not isinstance(assets['main_image'], str):
                errors.append(f"Поле assets.main_image должно быть str, получено: {type(assets['main_image'])}")
            if 'set_images' in assets and not isinstance(assets['set_images'], list):
                errors.append(f"Поле assets.set_images должно быть list, получено: {type(assets['set_images'])}")
            if 'view360' in assets and not isinstance(assets['view360'], list):
                errors.append(f"Поле assets.view360 должно быть list, получено: {type(assets['view360'])}")
            if 'video' in assets and not isinstance(assets['video'], list):
                errors.append(f"Поле assets.video должно быть list, получено: {type(assets['video'])}")
    
    if 'metadata' in item and not isinstance(item['metadata'], dict):
        errors.append(f"Поле metadata должно быть dict, получено: {type(item['metadata'])}")
    
    if 'variants' in item and not isinstance(item['variants'], int):
        errors.append(f"Поле variants должно быть int, получено: {type(item['variants'])}")
    
    return errors


def main():
    # Поиск файла с результатами
    result_files = ['final_test_result.json', 'test_result.json', 'result.json', 'result_test.json', 'result_from_file.json']
    result_file = None

    for f in result_files:
        if os.path.exists(f):
            result_file = f
            break

    if not result_file:
        print("Не найден файл с результатами парсинга")
        return 1
    
    print(f"Проверка файла: {result_file}")
    
    try:
        with open(result_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Ошибка при чтении файла: {e}")
        return 1
    
    if not isinstance(data, list):
        print("Данные в файле должны быть массивом")
        return 1
    
    print(f"Найдено {len(data)} товаров для проверки")
    
    all_errors = []
    for i, item in enumerate(data):
        errors = validate_item_format(item)
        if errors:
            all_errors.extend([f"Товар {i}: {error}" for error in errors])
            if len(all_errors) > 10:  # Ограничим вывод ошибок
                all_errors.append("...")
                break
    
    if all_errors:
        print("Найдены ошибки:")
        for error in all_errors:
            print(f"  - {error}")
        return 1
    else:
        print("Формат всех товаров соответствует требованиям!")
        return 0


if __name__ == '__main__':
    sys.exit(main())