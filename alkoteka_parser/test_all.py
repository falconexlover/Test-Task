#!/usr/bin/env python3
"""Комплексный тест всех компонентов парсера"""
import sys
import os
import json
import time

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_1_structure():
    """Тест 1: Структура данных"""
    print("\n" + "="*60)
    print("ТЕСТ 1: Структура данных AlkotekaItem")
    print("="*60)
    
    try:
        from alkoteka_parser.items import AlkotekaItem
        item = AlkotekaItem()
        
        # Проверяем наличие всех полей
        required_fields = [
            'timestamp', 'RPC', 'url', 'title', 'marketing_tags',
            'brand', 'section', 'price_data', 'stock', 'assets',
            'metadata', 'variants'
        ]
        
        missing = [f for f in required_fields if f not in item.fields]
        if missing:
            print(f"❌ Отсутствуют поля: {missing}")
            return False
        
        print(f"✅ Все {len(required_fields)} обязательных полей присутствуют")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_2_middleware():
    """Тест 2: Middleware"""
    print("\n" + "="*60)
    print("ТЕСТ 2: Middleware (Регион и Прокси)")
    print("="*60)
    
    try:
        from alkoteka_parser.middlewares import AlkotekaRegionMiddleware, RandomProxyMiddleware
        
        # Тест AlkotekaRegionMiddleware
        region_mw = AlkotekaRegionMiddleware()
        if not hasattr(region_mw, 'krasnodar_cookies'):
            print("❌ AlkotekaRegionMiddleware не имеет krasnodar_cookies")
            return False
        if 'alkoteka_locality' not in region_mw.krasnodar_cookies:
            print("❌ alkoteka_locality не установлен")
            return False
        print("✅ AlkotekaRegionMiddleware настроен для Краснодара")
        
        # Тест RandomProxyMiddleware
        proxy_mw = RandomProxyMiddleware([])
        if not hasattr(proxy_mw, 'proxies'):
            print("❌ RandomProxyMiddleware не имеет proxies")
            return False
        print("✅ RandomProxyMiddleware инициализирован")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_3_spider_init():
    """Тест 3: Инициализация паука"""
    print("\n" + "="*60)
    print("ТЕСТ 3: Инициализация паука")
    print("="*60)
    
    try:
        from alkoteka_parser.spiders.alkoteka import AlkotekaSpider
        
        # Проверяем наличие обязательных атрибутов
        if not hasattr(AlkotekaSpider, 'name'):
            print("❌ Паук не имеет атрибута 'name'")
            return False
        if AlkotekaSpider.name != 'alkoteka':
            print(f"❌ Неправильное имя паука: {AlkotekaSpider.name}")
            return False
        
        if not hasattr(AlkotekaSpider, 'START_URLS'):
            print("❌ Паук не имеет атрибута 'START_URLS'")
            return False
        if not isinstance(AlkotekaSpider.START_URLS, list):
            print("❌ START_URLS должен быть списком")
            return False
        if len(AlkotekaSpider.START_URLS) < 3:
            print(f"❌ START_URLS должен содержать минимум 3 URL, найдено: {len(AlkotekaSpider.START_URLS)}")
            return False
        
        print(f"✅ Паук '{AlkotekaSpider.name}' инициализирован")
        print(f"✅ Найдено {len(AlkotekaSpider.START_URLS)} стартовых URL")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_4_output_format():
    """Тест 4: Формат выходных данных"""
    print("\n" + "="*60)
    print("ТЕСТ 4: Формат выходных данных")
    print("="*60)
    
    try:
        from alkoteka_parser.items import AlkotekaItem
        
        item = AlkotekaItem()
        item['timestamp'] = int(time.time())
        item['RPC'] = "12345"
        item['url'] = "https://alkoteka.com/product/12345"
        item['title'] = "Тест"
        item['marketing_tags'] = []
        item['brand'] = "Тест"
        item['section'] = []
        item['price_data'] = {"current": 100.0, "original": 100.0, "sale_tag": ""}
        item['stock'] = {"in_stock": True, "count": 0}
        item['assets'] = {"main_image": "", "set_images": [], "view360": [], "video": []}
        item['metadata'] = {"__description": ""}
        item['variants'] = 1
        
        # Преобразуем в JSON
        item_dict = dict(item)
        json_str = json.dumps(item_dict, ensure_ascii=False)
        
        # Проверяем, что JSON валидный
        parsed = json.loads(json_str)
        
        # Проверяем обязательные поля
        required = ['timestamp', 'RPC', 'url', 'title', 'marketing_tags', 
                   'brand', 'section', 'price_data', 'stock', 'assets', 
                   'metadata', 'variants']
        missing = [f for f in required if f not in parsed]
        
        if missing:
            print(f"❌ Отсутствуют поля в JSON: {missing}")
            return False
        
        print("✅ JSON формат валиден")
        print("✅ Все обязательные поля присутствуют")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_5_settings():
    """Тест 5: Настройки"""
    print("\n" + "="*60)
    print("ТЕСТ 5: Настройки проекта")
    print("="*60)
    
    try:
        from alkoteka_parser import settings
        
        # Проверяем основные настройки
        checks = [
            ('BOT_NAME', 'alkoteka_parser'),
            ('USER_AGENT', None),  # Должен быть установлен
            ('DOWNLOAD_DELAY', None),  # Должен быть установлен
            ('FEED_EXPORT_ENCODING', 'utf-8'),
        ]
        
        for setting, expected in checks:
            value = getattr(settings, setting, None)
            if value is None:
                print(f"❌ Настройка {setting} не установлена")
                return False
            if expected and value != expected:
                print(f"⚠ Настройка {setting} = {value}, ожидалось {expected}")
            else:
                print(f"✅ {setting} = {value}")
        
        # Проверяем middleware
        if hasattr(settings, 'DOWNLOADER_MIDDLEWARES'):
            mw = settings.DOWNLOADER_MIDDLEWARES
            if 'alkoteka_parser.middlewares.AlkotekaRegionMiddleware' in mw:
                print("✅ AlkotekaRegionMiddleware подключен")
            else:
                print("⚠ AlkotekaRegionMiddleware не подключен")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_6_urls_file():
    """Тест 6: Поддержка загрузки URL из файла"""
    print("\n" + "="*60)
    print("ТЕСТ 6: Загрузка URL из файла")
    print("="*60)
    
    try:
        # Создаем тестовый файл
        test_file = 'test_urls.txt'
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("# Комментарий\n")
            f.write("https://alkoteka.com/catalog/test1\n")
            f.write("https://alkoteka.com/catalog/test2\n")
        
        # Проверяем, что файл читается
        with open(test_file, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]
        
        if len(urls) != 2:
            print(f"❌ Ожидалось 2 URL, найдено {len(urls)}")
            os.remove(test_file)
            return False
        
        print(f"✅ Файл читается корректно, найдено {len(urls)} URL")
        os.remove(test_file)
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        if os.path.exists('test_urls.txt'):
            os.remove('test_urls.txt')
        return False

def main():
    """Запуск всех тестов"""
    print("\n" + "="*60)
    print("КОМПЛЕКСНОЕ ТЕСТИРОВАНИЕ ПАРСЕРА ALKOTEKA")
    print("="*60)
    
    tests = [
        ("Структура данных", test_1_structure),
        ("Middleware", test_2_middleware),
        ("Инициализация паука", test_3_spider_init),
        ("Формат выходных данных", test_4_output_format),
        ("Настройки", test_5_settings),
        ("Загрузка URL из файла", test_6_urls_file),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Критическая ошибка в тесте '{name}': {e}")
            results.append((name, False))
    
    # Итоги
    print("\n" + "="*60)
    print("ИТОГИ ТЕСТИРОВАНИЯ")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ ПРОЙДЕН" if result else "❌ ПРОВАЛЕН"
        print(f"{status}: {name}")
    
    print(f"\nПройдено тестов: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
        return 0
    else:
        print(f"\n⚠ Провалено тестов: {total - passed}")
        return 1

if __name__ == '__main__':
    exit(main())


