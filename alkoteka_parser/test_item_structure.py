# test_item_structure.py
import sys
import os
import time
import inspect # Для отладки импорта

def test_item_structure():
    """
    Функция для проверки структуры AlkotekaItem.
    """
    print("=== Запуск проверки структуры AlkotekaItem ===")

    # Добавляем путь к модулю проекта, чтобы можно было импортировать items
    project_root = os.path.dirname(os.path.abspath(__file__))
    print(f"Путь к корню проекта: {project_root}")
    sys.path.insert(0, project_root)

    # Проверяем, существует ли файл items.py
    items_path = os.path.join(project_root, "alkoteka_parser", "items.py")
    print(f"Проверяем существование файла items.py: {items_path}")
    if not os.path.exists(items_path):
        print(f"ОШИБКА: Файл {items_path} не найден.")
        return

    # Импортируем AlkotekaItem из вашего проекта
    try:
        print("Попытка импорта AlkotekaItem...")
        from alkoteka_parser.items import AlkotekaItem
        print("Успешно импортирован AlkotekaItem.")
    except ImportError as e:
        print(f"ОШИБКА импорта: {e}")
        return
    except Exception as e:
        print(f"Неожиданная ошибка при импорте: {e}")
        return

    # Создаем экземпляр AlkotekaItem
    try:
        item = AlkotekaItem()
        print("Создан экземпляр AlkotekaItem.")
    except Exception as e:
        print(f"ОШИБКА при создании экземпляра: {e}")
        return

    # Пример данных
    example_data = {
        'timestamp': int(time.time()),
        'RPC': '12345',
        'url': 'https://alkoteka.com/product/12345',
        'title': 'Тестовый Напиток, 0.5л',
        'marketing_tags': ['Хит', 'Акция'],
        'brand': 'ТестБренд',
        'section': ['Алкоголь', 'Слабоалкогольные напитки'],
        'price_data': {
            'current': 299.99,
            'original': 399.99,
            'sale_tag': 'Скидка 25%'
        },
        'stock': {
            'in_stock': True,
            'count': 10
        },
        'assets': {
            'main_image': 'https://example.com/image.jpg',
            'set_images': ['https://example.com/image1.jpg', 'https://example.com/image2.jpg'],
            'view360': [],
            'video': []
        },
        'metadata': {
            '__description': 'Описание тестового напитка.',
            'Бренд': 'ТестБренд',
            'Производитель': 'ТестПроизводитель',
            'Страна': 'Россия',
            'Вид': 'Фруктовый',
            # --- Добавлено из Knowledge Base ---
            'Вид упаковки': 'Бутылка',
            'Гастрономические сочетания c сырами': 'Мягкие сыры',
            'Гастрономические сочетания с мясом, птицей': 'Курица гриль',
            'Гастрономические сочетания с рыбой': 'Лосось',
            'Гастрономические сочетания с морепродуктами': 'Креветки',
            'Другие гастрономические сочетания': 'Фрукты',
            # ---
        },
        'variants': 2
    }

    print("Заполняем item данными...")
    for key, value in example_data.items():
        item[key] = value

    print("Проверяем наличие ключей и типов данных...")
    errors = []
    # Проверяем наличие ключей
    for key in example_data.keys():
        if key not in item:
            errors.append(f"Ключ '{key}' отсутствует в AlkotekaItem.")

    # Проверяем типы данных
    if not isinstance(item.get('timestamp'), int):
        errors.append("timestamp должен быть int")
    if not isinstance(item.get('RPC'), str):
        errors.append("RPC должен быть str")
    if not isinstance(item.get('url'), str):
        errors.append("url должен быть str")
    if not isinstance(item.get('title'), str):
        errors.append("title должен быть str")
    if not isinstance(item.get('marketing_tags'), list):
        errors.append("marketing_tags должен быть list")
    else:
        for tag in item.get('marketing_tags', []):
            if not isinstance(tag, str):
                errors.append(f"Элемент marketing_tags '{tag}' должен быть str")

    if not isinstance(item.get('brand'), str):
        errors.append("brand должен быть str")
    if not isinstance(item.get('section'), list):
        errors.append("section должен быть list")
    else:
        for sec in item.get('section', []):
            if not isinstance(sec, str):
                errors.append(f"Элемент section '{sec}' должен быть str")

    price_data = item.get('price_data')
    if not isinstance(price_data, dict):
        errors.append("price_data должен быть dict")
    else:
        if not isinstance(price_data.get('current'), (int, float)): # Допускаем int для цены
            errors.append("price_data.current должен быть float или int")
        if not isinstance(price_data.get('original'), (int, float)):
            errors.append("price_data.original должен быть float или int")
        if not isinstance(price_data.get('sale_tag'), str):
            errors.append("price_data.sale_tag должен быть str")

    stock = item.get('stock')
    if not isinstance(stock, dict):
        errors.append("stock должен быть dict")
    else:
        if not isinstance(stock.get('in_stock'), bool):
            errors.append("stock.in_stock должен быть bool")
        if not isinstance(stock.get('count'), int):
            errors.append("stock.count должен быть int")

    assets = item.get('assets')
    if not isinstance(assets, dict):
        errors.append("assets должен быть dict")
    else:
        if not isinstance(assets.get('main_image'), str):
            errors.append("assets.main_image должен быть str")
        if not isinstance(assets.get('set_images'), list):
            errors.append("assets.set_images должен быть list")
        else:
            for img in assets.get('set_images', []):
                if not isinstance(img, str):
                    errors.append(f"Элемент set_images '{img}' должен быть str")
        if not isinstance(assets.get('view360'), list):
            errors.append("assets.view360 должен быть list")
        if not isinstance(assets.get('video'), list):
            errors.append("assets.video должен быть list")

    metadata = item.get('metadata')
    if not isinstance(metadata, dict):
        errors.append("metadata должен быть dict")
    # Проверим, что в metadata есть хотя бы одна характеристика из Knowledge Base
    knowledge_base_keys = [
        'Вид упаковки', 'Гастрономические сочетания c сырами',
        'Гастрономические сочетания с мясом, птицей', 'Гастрономические сочетания с рыбой',
        'Гастрономические сочетания с морепродуктами', 'Другие гастрономические сочетания'
    ]
    found_kb_key = any(key in metadata for key in knowledge_base_keys)
    if not found_kb_key:
        errors.append(f"metadata должен содержать хотя бы одну характеристику из 'Knowledge Base': {knowledge_base_keys}")

    if not isinstance(item.get('variants'), int):
        errors.append("variants должен быть int")

    # Выводим результат
    if errors:
        print("--- Результат проверки: ОШИБКИ НАЙДЕНЫ ---")
        for error in errors:
            print(f"ОШИБКА: {error}")
        return False
    else:
        print("--- Результат проверки: ВСЁ В ПОРЯДКЕ ---")
        print("Структура AlkotekaItem соответствует требованиям.")
        return True

if __name__ == '__main__':
    success = test_item_structure()
    if success:
        print("\nТест структуры завершён успешно.")
    else:
        print("\nТест структуры выявил ошибки.")
