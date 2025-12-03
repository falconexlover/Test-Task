# Быстрый старт

## Запуск парсера

```bash
scrapy crawl alkoteka -O result.json
```

## Что делает парсер

1. Парсит товары из категорий, указанных в `START_URLS` в файле `alkoteka_parser/spiders/alkoteka.py`
2. Автоматически устанавливает регион Краснодар через cookies
3. Собирает все обязательные поля согласно требованиям
4. Сохраняет результат в файл `result.json`

## Изменение списка категорий

### Вариант 1: Изменение в коде

Отредактируйте файл `alkoteka_parser/spiders/alkoteka.py`:

```python
START_URLS = [
    "https://alkoteka.com/catalog/slaboalkogolnye-napitki-2",
    "https://alkoteka.com/catalog/vino",
    "https://alkoteka.com/catalog/krepkie-napitki"
]
```

### Вариант 2: Использование файла

1. Создайте файл `urls.txt` (можно использовать `urls_example.txt` как шаблон)
2. Добавьте ссылки на категории (по одной на строку)
3. В `settings.py` установите:
```python
URLS_FILE = 'urls.txt'
```

## Включение прокси

1. Откройте `alkoteka_parser/settings.py`
2. Раскомментируйте строку:
```python
'alkoteka_parser.middlewares.RandomProxyMiddleware': 544,
```
3. Добавьте прокси в список:
```python
PROXY_LIST = [
    "http://user:pass@ip:port",
]
```

## Результат

После выполнения команды будет создан файл `result.json` с данными о товарах в формате, указанном в требованиях.


