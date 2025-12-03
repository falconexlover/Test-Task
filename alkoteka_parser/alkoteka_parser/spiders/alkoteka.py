# spiders/alkoteka_spider.py
"""
Scrapy Spider для парсинга товаров с сайта alkoteka.com.

Этот паук использует внутренний API сайта для получения информации о товарах
в заданных категориях с учетом региона Краснодар.
"""
import scrapy
import time
import re
import os
import json
from urllib.parse import urljoin, urlparse
from ..items import AlkotekaItem


class AlkotekaSpider(scrapy.Spider):
    """
    Паук для парсинга товаров с сайта alkoteka.com.

    Использует внутренний API сайта для получения информации о товарах
    с учетом региона (Краснодар). Поддерживает загрузку URL-ов из файла,
    пагинацию, прокси и обработку ошибок.
    """

    name = "alkoteka"
    allowed_domains = ["alkoteka.com"]

    # Входные данные: Список категорий
    # Можно задать в виде константы или загрузить из файла
    START_URLS = [
        "https://alkoteka.com/catalog/slaboalkogolnye-napitki-2",
        "https://alkoteka.com/catalog/vino",
        "https://alkoteka.com/catalog/tekila"
    ]

    # UUID города Краснодар
    CITY_UUID = "4a70f9e0-46ae-11e7-83ff-00155d026416"

    def __init__(self, *args, **kwargs):
        """
        Инициализация паука.

        Загружает настройки и URL-ы для парсинга.
        """
        super(AlkotekaSpider, self).__init__(*args, **kwargs)

        # Инициализируем атрибуты для сбора статистики
        self.items_scraped = 0

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        """
        Метод для инициализации паука через crawler.

        Позволяет загружать URL-ы из файла и настраивать логику загрузки.
        """
        spider = super(AlkotekaSpider, cls).from_crawler(crawler, *args, **kwargs)
        # Поддержка загрузки URL из файла
        urls_file = crawler.settings.get('URLS_FILE', None)
        if urls_file and os.path.exists(urls_file):
            spider.logger.info(f"Loading URLs from file: {urls_file}")
            with open(urls_file, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]
                if urls:
                    spider.START_URLS = urls
                    spider.logger.info(f"Loaded {len(urls)} URLs from file")
        return spider

    def start_requests(self):
        """
        Инициализирует начальные запросы к API.

        Преобразует URL-ы категорий в API-запросы и отправляет их.
        """
        for url in self.START_URLS:
            # Преобразуем URL категории в API endpoint
            category_slug = url.split('/')[-1]
            api_url = self._build_api_url(category_slug, page=1)

            self.logger.info(f"Starting API request to: {api_url}")
            yield scrapy.Request(
                url=api_url,
                callback=self.parse_api,
                meta={'page': 1, 'category_slug': category_slug},
                errback=self.handle_error
            )

    def _build_api_url(self, category_slug, page=1):
        """
        Строит URL для API-запроса.

        Args:
            category_slug (str): Слаг категории
            page (int): Номер страницы

        Returns:
            str: Полный URL для API-запроса
        """
        per_page = self.settings.get('API_PER_PAGE', 50)
        return f"https://alkoteka.com/web-api/v1/product?city_uuid={self.CITY_UUID}&page={page}&per_page={per_page}&root_category_slug={category_slug}"

    def parse_api(self, response):
        """
        Парсинг ответа от API.

        Обрабатывает JSON-ответ от API и извлекает информацию о товарах.
        Обрабатывает пагинацию и возможные ошибки.

        Args:
            response: Ответ от сервера
        """
        self.logger.info(f"Parsing API response: {response.url}")

        try:
            data = json.loads(response.text)
        except json.JSONDecodeError as e:
            self.logger.error(f"Could not decode JSON from {response.url}: {e}")
            return

        if not data.get('success', False):
            self.logger.error(f"API request failed: {response.url}")
            return

        results = data.get('results', [])
        self.logger.info(f"Found {len(results)} products in response")

        # Обработка товаров из API
        for product in results:
            item = self._create_item_from_product(product, response.meta['category_slug'])
            if item:
                self.items_scraped += 1
                yield item

        # Проверяем пагинацию
        meta_info = data.get('meta', {})
        has_more_pages = meta_info.get('has_more_pages', False)
        current_page = response.meta['page']

        if has_more_pages:
            next_page = current_page + 1
            category_slug = response.meta['category_slug']
            next_api_url = self._build_api_url(category_slug, page=next_page)

            self.logger.info(f"Following next page: {next_page}")
            yield scrapy.Request(
                url=next_api_url,
                callback=self.parse_api,
                meta={'page': next_page, 'category_slug': category_slug},
                errback=self.handle_error
            )

    def _create_item_from_product(self, product, category_slug):
        """
        Создает объект Item из данных продукта API.

        Args:
            product (dict): Данные продукта из API
            category_slug (str): Слаг категории

        Returns:
            AlkotekaItem: Сформированный объект товара
        """
        try:
            # Создаем объект товара
            item = AlkotekaItem()

            # 1. Timestamp
            item['timestamp'] = int(time.time())

            # 2. RPC (Уникальный код)
            item['RPC'] = self._safe_str(product.get('vendor_code', product.get('uuid', '')), default='')

            # 3. URL
            item['url'] = self._safe_str(product.get('product_url', ''), default='')

            # 4. Title
            title = self._safe_str(product.get('name', ''), default='Без названия')
            # Если в карточке товара указан цвет или объем, но их нет в названии,
            # добавляем их в title в формате: "{Название}, {Цвет или Объем}"
            volume = self._safe_str(product.get('volume', ''), default=None)
            color = self._safe_str(product.get('color', ''), default=None)

            if volume and volume.lower() not in title.lower():
                title = f"{title}, {volume.strip()}"
            elif color and color.lower() not in title.lower():
                title = f"{title}, {color.strip()}"

            item['title'] = title

            # 5. Marketing tags
            item['marketing_tags'] = self._extract_marketing_tags(product)

            # 6. Brand
            item['brand'] = self._extract_brand(product)

            # 7. Section
            item['section'] = [category_slug.replace('-', ' ').title()]

            # 8. Price data
            item['price_data'] = self._extract_price_data(product)

            # 9. Stock
            quantity = self._safe_int(product.get('quantity_total', 0), default=0)
            item['stock'] = {
                "in_stock": quantity > 0,
                "count": quantity
            }

            # 10. Assets
            item['assets'] = self._extract_assets(product)

            # 11. Metadata
            item['metadata'] = self._extract_metadata(product)

            # 12. Variants
            variants = product.get('variants', [])
            item['variants'] = len(variants) if variants else 1

            return item

        except Exception as e:
            self.logger.error(f"Error creating item from product: {e}, product: {product}")
            return None

    def _safe_str(self, value, default=''):
        """
        Безопасное преобразование значения к строке.

        Args:
            value: Значение для преобразования
            default: Значение по умолчанию

        Returns:
            str: Преобразованное значение или значение по умолчанию
        """
        if value is None:
            return default
        return str(value).strip()

    def _safe_int(self, value, default=0):
        """
        Безопасное преобразование значения к целому числу.

        Args:
            value: Значение для преобразования
            default: Значение по умолчанию

        Returns:
            int: Преобразованное значение или значение по умолчанию
        """
        if value is None:
            return default
        try:
            return int(value)
        except (ValueError, TypeError):
            return default

    def _safe_float(self, value, default=0.0):
        """
        Безопасное преобразование значения к числу с плавающей точкой.

        Args:
            value: Значение для преобразования
            default: Значение по умолчанию

        Returns:
            float: Преобразованное значение или значение по умолчанию
        """
        if value is None:
            return default
        try:
            # Сначала преобразуем в строку, чтобы обработать числа в виде строк
            str_value = str(value).strip()
            if str_value == '':
                return default
            return float(str_value)
        except (ValueError, TypeError):
            return default

    def _extract_marketing_tags(self, product):
        """
        Извлекает маркетинговые теги из данных продукта.

        Args:
            product (dict): Данные продукта из API

        Returns:
            list: Список маркетинговых тегов
        """
        action_labels = product.get('action_labels', [])
        filter_labels = product.get('filter_labels', [])
        all_labels = action_labels + filter_labels

        tags = []
        for label in all_labels:
            tag_name = label.get('name')
            if tag_name:
                tags.append(str(tag_name))

        # Убираем дубликаты, сохраняя порядок
        unique_tags = []
        seen = set()
        for tag in tags:
            if tag not in seen:
                seen.add(tag)
                unique_tags.append(tag)

        return unique_tags

    def _extract_brand(self, product):
        """
        Извлекает бренд из данных продукта.

        Args:
            product (dict): Данные продукта из API

        Returns:
            str: Название бренда
        """
        # Пытаемся получить бренд разными способами
        brand = (
            product.get('vendor', {}).get('name') or
            product.get('brand') or
            product.get('producer') or
            'Не указан'
        )
        return self._safe_str(brand, default='Не указан')

    def _extract_price_data(self, product):
        """
        Извлекает данные о ценах из данных продукта.

        Args:
            product (dict): Данные продукта из API

        Returns:
            dict: Словарь с информацией о ценах
        """
        current_price = self._safe_float(product.get('price', 0), default=0.0)
        original_price = self._safe_float(product.get('prev_price', current_price), default=current_price)

        sale_tag = ""
        if original_price > current_price and original_price > 0:
            discount = int(((original_price - current_price) / original_price) * 100)
            sale_tag = f"Скидка {discount}%"

        return {
            "current": current_price,
            "original": original_price,
            "sale_tag": sale_tag
        }

    def _extract_assets(self, product):
        """
        Извлекает информацию об изображениях и других ассетах.

        Args:
            product (dict): Данные продукта из API

        Returns:
            dict: Словарь с информацией об ассетах
        """
        image_url = self._safe_str(product.get('image_url', ''), default='')
        return {
            "main_image": image_url,
            "set_images": [image_url] if image_url else [],
            "view360": [],
            "video": []
        }

    def _extract_metadata(self, product):
        """
        Извлекает метаданные из данных продукта.

        Args:
            product (dict): Данные продукта из API

        Returns:
            dict: Словарь с метаданными
        """
        metadata = {"__description": self._safe_str(product.get('description', ''), default='')}

        # Добавим все характеристики из API, исключая основные поля
        excluded_keys = {
            'name', 'price', 'prev_price', 'image_url', 'product_url',
            'vendor_code', 'uuid', 'volume', 'color', 'description',
            'action_labels', 'filter_labels', 'vendor', 'quantity_total',
            'variants'
        }

        for key, value in product.items():
            if key not in excluded_keys:
                if value is not None:
                    if isinstance(value, (str, int, float, bool)):
                        metadata[key] = str(value)
                    elif isinstance(value, dict):
                        try:
                            metadata[key] = json.dumps(value, ensure_ascii=False)
                        except TypeError:
                            metadata[key] = str(value)
                    elif isinstance(value, list):
                        try:
                            metadata[key] = ', '.join(str(item) for item in value)
                        except TypeError:
                            metadata[key] = str(value)

        return metadata

    def handle_error(self, failure):
        """
        Обработчик ошибок для запросов.

        Args:
            failure: Объект ошибки от Twisted
        """
        self.logger.error(f"Request failed: {failure.request.url} - {failure.value}")