# Решение проблемы с JavaScript-сайтом

## Проблема
Сайт alkoteka.com использует Single Page Application (SPA), где контент загружается через JavaScript. Стандартный Scrapy не может выполнить JavaScript, поэтому HTML страницы содержит только `<div id="root"></div>` без данных о товарах.

## Решение ✅
Найден **API endpoint**, который возвращает данные в JSON формате:

```
https://alkoteka.com/web-api/v1/product?city_uuid={city_uuid}&page={page}&per_page={per_page}&root_category_slug={category_slug}
```

### Параметры API:
- `city_uuid` - UUID города (для Краснодара: `4a70f9e0-46ae-11e7-83ff-00155d026416`)
- `page` - номер страницы (начинается с 1)
- `per_page` - количество товаров на странице (минимум 4)
- `root_category_slug` - slug категории (например: `slaboalkogolnye-napitki-2`)

### Структура ответа:
```json
{
  "success": true,
  "meta": {
    "current_page": 1,
    "has_more_pages": true,
    "total": 267,
    ...
  },
  "results": [
    {
      "uuid": "002b0883-2be0-11e7-82c0-00155d026416",
      "name": "Название товара",
      "slug": "slug-товара",
      "vendor_code": 29294,
      "price": 129,
      "prev_price": 145,
      "status": "active",
      "quantity_total": 763,
      "image_url": "https://...",
      "product_url": "https://alkoteka.com/product/...",
      "action_labels": [...],
      "filter_labels": [...],
      ...
    }
  ]
}
```

## Преимущества использования API:
1. ✅ **Не требует JavaScript** - работает со стандартным Scrapy
2. ✅ **Быстрее** - не нужно парсить HTML
3. ✅ **Надежнее** - структурированные данные в JSON
4. ✅ **Проще** - меньше селекторов, больше данных
5. ✅ **Пагинация** - через параметр `page` и `has_more_pages` в meta

## Что нужно сделать:
1. Обновить парсер для использования API вместо HTML парсинга
2. Для детальной информации о товаре использовать `product_url` из API
3. Использовать `meta.has_more_pages` для пагинации

## Пример использования:
```python
# Получение списка товаров
api_url = f"https://alkoteka.com/web-api/v1/product?city_uuid={city_uuid}&page=1&per_page=20&root_category_slug={category_slug}"
response = requests.get(api_url, headers=headers, cookies=cookies)
data = response.json()

# Обработка товаров
for product in data['results']:
    # Извлечение данных из JSON
    name = product['name']
    price = product['price']
    product_url = product['product_url']
    # ...
```

Это решение полностью соответствует требованиям задания (без Playwright/Selenium) и позволяет парсить сайт эффективно!


