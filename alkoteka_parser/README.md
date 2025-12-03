# Парсер для alkoteka.com

Парсер на базе Scrapy для сбора информации о товарах с сайта alkoteka.com с учетом региона Краснодар.

## Основные возможности

- ✅ Парсинг товаров из заданных категорий через внутренний API
- ✅ Учет региона Краснодар (через UUID в API-запросах)
- ✅ Поддержка пагинации
- ✅ Поддержка прокси (опционально)
- ✅ Загрузка списка URL из файла
- ✅ Сбор всех обязательных полей согласно требованиям
- ✅ Экспорт данных в JSON
- ✅ Тестирование функционала
- ✅ Безопасная обработка данных

## Использование

### Установка

```bash
pip install -r requirements.txt
```

### Базовый запуск

```bash
scrapy crawl alkoteka -O result.json
```

### Загрузка URL из файла

1. Создайте файл `urls.txt` (или используйте `urls_example.txt` как шаблон)
2. Добавьте ссылки на категории (по одной на строку)
3. Установите `URLS_FILE = 'urls.txt'` в `settings.py`
4. Запустите парсер:

```bash
scrapy crawl alkoteka -O result.json
```

### Использование прокси

1. Убедитесь, что `RandomProxyMiddleware` включен в `settings.py`:
```python
DOWNLOADER_MIDDLEWARES = {
    'alkoteka_parser.middlewares.AlkotekaRegionMiddleware': 543,
    'alkoteka_parser.middlewares.RandomProxyMiddleware': 544,
}
```

2. Добавьте список прокси в `settings.py`:
```python
PROXY_LIST = [
    "http://user:pass@ip:port",
    "http://proxy2:port",
]
```

## Структура выходных данных

Парсер собирает данные в следующем формате:

```json
{
    "timestamp": 1234567890,
    "RPC": "12345",
    "url": "https://alkoteka.com/product/12345",
    "title": "Название товара, 0.5л",
    "marketing_tags": ["Популярный", "Акция"],
    "brand": "Название бренда",
    "section": ["Категория 1", "Категория 2"],
    "price_data": {
        "current": 299.99,
        "original": 399.99,
        "sale_tag": "Скидка 25%"
    },
    "stock": {
        "in_stock": true,
        "count": 0
    },
    "assets": {
        "main_image": "https://...",
        "set_images": ["https://..."],
        "view360": [],
        "video": []
    },
    "metadata": {
        "__description": "Описание товара",
        "Артикул": "12345",
        "Страна": "Россия",
        ...
    },
    "variants": 2
}
```

## Архитектура

```
├── scrapy.cfg
├── requirements.txt
├── PROJECT_INFO.md          # Описание проекта для работодателя
├── README.md                # Текущий файл
├── urls.txt                 # Файл со списком URL (пример)
├── urls_example.txt         # Пример файла с URL-ами
├── alkoteka_parser/         # Основной модуль
│   ├── __init__.py
│   ├── items.py             # Структура данных
│   ├── middlewares.py       # Middleware для региона и прокси
│   ├── settings.py          # Настройки проекта
│   └── spiders/
│       ├── __init__.py
│       └── alkoteka.py      # Основной паук
└── tests/                   # Тесты проекта
    ├── __init__.py
    ├── unit/
    │   ├── __init__.py
    │   └── test_spider_unit.py
    ├── integration/
    │   ├── __init__.py
    │   ├── test_format.py
    │   └── test_project_structure.py
    └── data/
        └── __init__.py
```

## Тестирование

Запуск юнит-тестов:
```bash
python -m pytest tests/unit/ -v
```

Запуск интеграционных тестов:
```bash
python -m pytest tests/integration/ -v
```

## Требования

- Python 3.7+
- Scrapy 2.0+