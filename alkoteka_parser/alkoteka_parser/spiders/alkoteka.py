# spiders/alkoteka_spider.py
import scrapy
import time
import re
import os
from urllib.parse import urljoin
from ..items import AlkotekaItem


class AlkotekaSpider(scrapy.Spider):
    name = "alkoteka"
    allowed_domains = ["alkoteka.com"]

    # Входные данные: Список категорий
    # Можно задать в виде константы или загрузить из файла
    START_URLS = [
        "https://alkoteka.com/catalog/slaboalkogolnye-napitki-2",
        "https://alkoteka.com/catalog/vino",
        "https://alkoteka.com/catalog/krepkie-napitki"
    ]

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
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
        for url in self.START_URLS:
            self.logger.info(f"Starting request to: {url}")
            yield scrapy.Request(url=url.strip(), callback=self.parse)

    def parse(self, response):
        """Парсинг каталога товаров"""
        self.logger.info(f"Parsing category page: {response.url}")
        
        # Множественные селекторы для ссылок на товары
        product_links = []
        
        # Попытка 1: Стандартные селекторы alkoteka.com
        product_links = response.css('a[href*="/product/"]::attr(href)').getall()
        
        # Попытка 2: Альтернативные селекторы
        if not product_links:
            product_links = response.css('.catalog-item a::attr(href), .product-card a::attr(href)').getall()
        
        # Попытка 3: Поиск по data-атрибутам
        if not product_links:
            product_links = response.css('[data-product-url]::attr(data-product-url)').getall()
        
        # Убираем дубликаты и нормализуем ссылки
        unique_links = []
        seen = set()
        for link in product_links:
            if link:
                absolute_link = response.urljoin(link)
                if absolute_link not in seen:
                    seen.add(absolute_link)
                    unique_links.append(absolute_link)

        self.logger.info(f"Found {len(unique_links)} unique product links on page {response.url}")

        for link in unique_links:
            yield response.follow(link, callback=self.parse_product)

        # Пагинация - множественные варианты селекторов
        next_page_link = None
        
        # Попытка 1: Стандартные селекторы пагинации
        next_page_link = response.css('a.pagination__next::attr(href), a.pagination-next::attr(href)').get()
        
        # Попытка 2: По rel="next"
        if not next_page_link:
            next_page_link = response.css('a[rel="next"]::attr(href)').get()
        
        # Попытка 3: По тексту "Следующая" или "Далее"
        if not next_page_link:
            next_page_link = response.xpath('//a[contains(text(), "Следующая") or contains(text(), "Далее")]/@href').get()
        
        # Попытка 4: По классу со стрелкой
        if not next_page_link:
            next_page_link = response.css('.pagination__arrow--next::attr(href), .pagination-arrow--next::attr(href)').get()

        if next_page_link:
            absolute_next_page = response.urljoin(next_page_link)
            self.logger.info(f"Following next page: {absolute_next_page}")
            yield response.follow(absolute_next_page, callback=self.parse)

    def parse_product(self, response):
        """Парсинг страницы товара"""
        self.logger.info(f"Parsing product page: {response.url}")
        item = AlkotekaItem()

        # 1. Timestamp
        item['timestamp'] = int(time.time())

        # 2. RPC (Уникальный код)
        # Попробуем извлечь ID из URL или из data-аттрибута
        rpc = None
        # Попытка 1: Извлечь из URL (обычно после последнего /product/)
        url_match = re.search(r'/product/(\d+)', response.url)
        if url_match:
            rpc = url_match.group(1)
        # Попытка 2: Извлечь из data-аттрибута (если есть)
        if not rpc:
            rpc = response.css('div[data-product-id]::attr(data-product-id)').get()
        # Fallback: используем URL как RPC
        if not rpc:
            rpc = response.url

        item['RPC'] = str(rpc)

        # 3. URL
        item['url'] = response.url

        # 4. Title + Volume/Color correction
        # Множественные селекторы для заголовка
        raw_title = response.css('h1::text, h1.product-title::text, .product-title h1::text').get()
        if not raw_title:
            raw_title = response.css('h1 *::text').getall()
            raw_title = ' '.join([t.strip() for t in raw_title if t.strip()])
        raw_title = raw_title.strip() if raw_title else ""

        # Ищем объем/вес или цвет в характеристиках
        title_lower = raw_title.lower()
        volume = None
        color = None

        # Ищем объем в таблице характеристик (множественные варианты)
        volume_selectors = [
            '//th[contains(text(), "Объем")]/following-sibling::td//text()',
            '//th[contains(text(), "Емкость")]/following-sibling::td//text()',
            '//td[contains(text(), "Объем")]/following-sibling::td//text()',
            '//*[contains(@class, "volume")]//text()',
        ]
        for selector in volume_selectors:
            volume_text = response.xpath(selector).getall()
            if volume_text:
                volume = " ".join([v.strip() for v in volume_text if v.strip()])
                break

        # Ищем цвет (если применимо)
        color_selectors = [
            '//th[contains(text(), "Цвет")]/following-sibling::td//text()',
            '//td[contains(text(), "Цвет")]/following-sibling::td//text()',
            '//*[contains(@class, "color")]//text()',
        ]
        for selector in color_selectors:
            color_text = response.xpath(selector).getall()
            if color_text:
                color = " ".join([c.strip() for c in color_text if c.strip()])
                break

        clean_title = raw_title
        # Добавляем объем, если он найден и не входит в заголовок
        if volume and volume.lower() not in title_lower:
            clean_title = f"{raw_title}, {volume.strip()}"
        # Добавляем цвет, если он найден и не входит в заголовок (приоритет у объема)
        elif color and color.lower() not in title_lower:
            clean_title = f"{raw_title}, {color.strip()}"

        item['title'] = clean_title if clean_title else "Без названия"

        # 5. Marketing tags
        # Ищем бейджики типа "Акция", "Хит", "Популярный" (только текстовые, не изображения)
        tags = []
        # Селекторы для текстовых тегов
        tag_selectors = [
            '.product-badge::text',
            '.badge::text',
            '.label--action::text',
            '.marketing-tag::text',
            '[class*="badge"]::text',
            '[class*="tag"]::text',
            '[class*="label"]::text',
        ]
        for selector in tag_selectors:
            found_tags = response.css(selector).getall()
            tags.extend([t.strip() for t in found_tags if t.strip()])
        
        # Убираем дубликаты
        unique_tags = list(dict.fromkeys(tags))
        item['marketing_tags'] = unique_tags if unique_tags else []

        # 6. Brand
        # Множественные варианты поиска бренда
        brand = None
        
        # Попытка 1: Из характеристик
        brand_selectors = [
            '//th[contains(text(), "Бренд")]/following-sibling::td//a/text()',
            '//th[contains(text(), "Бренд")]/following-sibling::td/text()',
            '//td[contains(text(), "Бренд")]/following-sibling::td//text()',
            '//*[contains(@class, "brand")]//text()',
        ]
        for selector in brand_selectors:
            brand = response.xpath(selector).get()
            if brand:
                brand = brand.strip()
                break
        
        # Попытка 2: Из хлебных крошек
        if not brand:
            brand = response.css('.breadcrumbs a[href*="/brand/"]::text, .breadcrumb a[href*="/brand/"]::text').get()
            if brand:
                brand = brand.strip()
        
        # Попытка 3: Из метаданных
        if not brand:
            brand = response.css('meta[property="product:brand"]::attr(content)').get()
            if brand:
                brand = brand.strip()
        
        item['brand'] = brand if brand else "Не указан"

        # 7. Section (Хлебные крошки)
        section = []
        
        # Множественные селекторы для хлебных крошек
        breadcrumb_selectors = [
            '.breadcrumbs__item a::text',
            '.breadcrumb a::text',
            'nav[aria-label="breadcrumb"] a::text',
            '.breadcrumbs a::text',
            'ol.breadcrumb li a::text',
        ]
        
        for selector in breadcrumb_selectors:
            breadcrumbs = response.css(selector).getall()
            if breadcrumbs:
                section = [b.strip() for b in breadcrumbs if b.strip()]
                break
        
        # Убираем "Главная", "Home" и текущее название товара
        exclude_words = ['главная', 'home', 'главная страница']
        section = [s for s in section if s.lower() not in exclude_words]
        
        # Убираем название товара из секций (оно может быть в последней крошке)
        if section and raw_title and section[-1].lower() == raw_title.lower():
            section = section[:-1]
        
        item['section'] = section if section else []

        # 8. Price Data
        def clean_price(price_str):
            """Очистка и парсинг цены из строки"""
            if not price_str:
                return 0.0
            # Удаляем всё, кроме цифр, точек и запятых
            digits = re.sub(r'[^\d.,]', '', str(price_str).replace(' ', '').replace('\xa0', ''))
            # Заменяем запятую на точку для корректного парсинга float
            digits = digits.replace(',', '.')
            try:
                return float(digits)
            except (ValueError, AttributeError):
                self.logger.warning(f"Could not parse price: {price_str}")
                return 0.0

        # Множественные селекторы для текущей цены
        price_current_raw = None
        current_price_selectors = [
            '.product-price__current::text',
            '.price-current::text',
            '.current-price::text',
            '[class*="price-current"]::text',
            '[class*="price__current"]::text',
            '.product-price .price::text',
            'span[itemprop="price"]::text',
            'meta[itemprop="price"]::attr(content)',
        ]
        for selector in current_price_selectors:
            price_current_raw = response.css(selector).get()
            if price_current_raw:
                break

        # Множественные селекторы для старой цены
        price_old_raw = None
        old_price_selectors = [
            '.product-price__old::text',
            '.price-old::text',
            '.original-price::text',
            '[class*="price-old"]::text',
            '[class*="price__old"]::text',
            '.product-price .old-price::text',
        ]
        for selector in old_price_selectors:
            price_old_raw = response.css(selector).get()
            if price_old_raw:
                break

        current_price = clean_price(price_current_raw)
        original_price = clean_price(price_old_raw) if price_old_raw else current_price

        # Если текущая цена не найдена, пробуем найти любую цену
        if current_price == 0.0:
            any_price = response.css('[class*="price"]::text').get()
            current_price = clean_price(any_price)
            original_price = current_price

        sale_tag = ""
        if original_price > current_price and original_price > 0:
            discount = int(((original_price - current_price) / original_price) * 100)
            sale_tag = f"Скидка {discount}%"

        item['price_data'] = {
            "current": current_price,
            "original": original_price,
            "sale_tag": sale_tag
        }

        # 9. Stock
        # Определение наличия товара
        is_in_stock = False
        count = 0

        # Индикаторы отсутствия товара
        out_of_stock_texts = [
            'нет в наличии',
            'недоступен',
            'распродан',
            'out of stock',
            'unavailable',
        ]
        
        # Проверяем наличие кнопки "Купить" (не отключена)
        buy_button = response.css('button[class*="buy"]:not([disabled]), a[class*="buy"]:not([disabled])').get()
        
        # Проверяем текстовые индикаторы наличия
        stock_text = ' '.join(response.css('[class*="stock"], [class*="availability"]::text').getall()).lower()
        
        # Проверяем наличие текста "в наличии"
        in_stock_texts = ['в наличии', 'available', 'есть в наличии']
        has_in_stock_text = any(text in stock_text for text in in_stock_texts)
        has_out_of_stock_text = any(text in stock_text for text in out_of_stock_texts)
        
        # Логика определения наличия
        if buy_button and not has_out_of_stock_text:
            is_in_stock = True
        elif has_in_stock_text:
            is_in_stock = True
        elif has_out_of_stock_text:
            is_in_stock = False
        else:
            # По умолчанию считаем, что товар в наличии, если есть кнопка покупки
            is_in_stock = bool(buy_button)

        # Попытка извлечь количество (обычно не доступно)
        count_text = response.css('[class*="count"], [class*="quantity"]::text').get()
        if count_text:
            count_match = re.search(r'(\d+)', count_text)
            if count_match:
                try:
                    count = int(count_match.group(1))
                except ValueError:
                    count = 0

        item['stock'] = {
            "in_stock": is_in_stock,
            "count": count
        }

        # 10. Assets (Images)
        # Основное изображение
        main_img_src = None
        main_img_selectors = [
            '.product-gallery__main-img img::attr(src)',
            '.product-image img::attr(src)',
            '.product-photo img::attr(src)',
            '[class*="main-image"] img::attr(src)',
            '[class*="product-image"] img::attr(src)',
            'img[itemprop="image"]::attr(src)',
            'meta[property="og:image"]::attr(content)',
        ]
        for selector in main_img_selectors:
            main_img_src = response.css(selector).get()
            if main_img_src:
                break
        
        # Если не нашли через src, пробуем data-src (lazy loading)
        if not main_img_src:
            main_img_src = response.css('img[class*="product"]::attr(data-src), img[class*="product"]::attr(data-lazy)').get()
        
        main_img_url = urljoin(response.url, main_img_src) if main_img_src else ""

        # Собираем все изображения товара
        set_img_srcs = []
        
        # Попытка 1: Галерея миниатюр
        gallery_selectors = [
            '.product-gallery__thumb img::attr(src)',
            '.product-gallery img::attr(src)',
            '.gallery img::attr(src)',
            '[class*="gallery"] img::attr(src)',
        ]
        for selector in gallery_selectors:
            set_img_srcs = response.css(selector).getall()
            if set_img_srcs:
                break
        
        # Попытка 2: Все изображения товара
        if not set_img_srcs:
            set_img_srcs = response.css('[class*="product"] img::attr(src), [class*="product"] img::attr(data-src)').getall()
        
        # Убираем дубликаты и добавляем основное изображение
        unique_images = []
        seen_images = set()
        if main_img_src:
            unique_images.append(main_img_src)
            seen_images.add(main_img_src)
        
        for img_src in set_img_srcs:
            if img_src and img_src not in seen_images:
                unique_images.append(img_src)
                seen_images.add(img_src)
        
        # Если не нашли изображения, используем основное
        if not unique_images and main_img_src:
            unique_images = [main_img_src]
        
        set_img_urls = [urljoin(response.url, src) for src in unique_images if src]
        
        # View360 и видео (обычно не доступны без JS)
        view360 = []
        video = []
        
        # Попытка найти view360
        view360_srcs = response.css('[class*="360"], [class*="view360"] img::attr(src)').getall()
        view360 = [urljoin(response.url, src) for src in view360_srcs if src]
        
        # Попытка найти видео
        video_srcs = response.css('video::attr(src), [class*="video"] video::attr(src)').getall()
        video = [urljoin(response.url, src) for src in video_srcs if src]

        item['assets'] = {
            "main_image": main_img_url,
            "set_images": set_img_urls,
            "view360": view360,
            "video": video
        }

        # 11. Metadata
        metadata = {}
        
        # Описание товара
        description = ""
        description_selectors = [
            '.product-description__text *::text',
            '.product-description *::text',
            '[class*="description"] *::text',
            'meta[name="description"]::attr(content)',
            'meta[property="og:description"]::attr(content)',
        ]
        for selector in description_selectors:
            description_parts = response.css(selector).getall()
            if description_parts:
                description = " ".join([p.strip() for p in description_parts if p.strip()])
                break
        
        metadata['__description'] = description if description else ""

        # Характеристики товара
        # Множественные варианты поиска характеристик
        
        # Вариант 1: Таблица характеристик (tr с th и td)
        characteristic_rows = response.css('table tr, .product-characteristics__item, .product-params__item, [class*="characteristics"] tr').getall()
        
        for row_html in characteristic_rows:
            row = scrapy.Selector(text=row_html)
            
            # Извлечение ключа и значения
            key_elem = None
            val_elem = None
            
            # Попытка 1: th/td структура
            key_elem = row.css('th::text, td:first-child::text, td:first-child strong::text').get()
            val_elem = row.css('td:last-child::text, td:nth-child(2)::text, td:last-child *::text').getall()
            
            # Попытка 2: div структура
            if not key_elem:
                key_elem = row.css('.product-characteristics__name::text, .param-name::text, [class*="name"]::text').get()
                val_elem = row.css('.product-characteristics__value::text, .param-value::text, [class*="value"]::text').getall()
            
            # Попытка 3: dl/dt/dd структура
            if not key_elem:
                key_elem = row.css('dt::text, dt *::text').get()
                val_elem = row.css('dd::text, dd *::text').getall()

            if key_elem and val_elem:
                key = key_elem.strip().replace(':', '').strip()
                val = " ".join([v.strip() for v in val_elem if v.strip()])
                if key and val:
                    metadata[key] = val

        # Вариант 2: Список характеристик (ul/li или div)
        if not metadata or len(metadata) <= 1:  # Если нашли только описание
            list_items = response.css('[class*="characteristics"] li, [class*="params"] li, [class*="specs"] li').getall()
            for item_html in list_items:
                item = scrapy.Selector(text=item_html)
                text = ' '.join(item.css('::text').getall()).strip()
                if ':' in text:
                    parts = text.split(':', 1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        val = parts[1].strip()
                        if key and val:
                            metadata[key] = val

        # Добавляем дополнительные метаданные, если они есть
        # Артикул
        if 'Артикул' not in metadata and 'Код товара' not in metadata:
            article = response.css('[class*="article"], [class*="sku"]::text').get()
            if article:
                metadata['Артикул'] = article.strip()
        
        # Страна производитель (если не найдена в характеристиках)
        if 'Страна' not in metadata and 'Страна производитель' not in metadata:
            country = response.css('[class*="country"]::text').get()
            if country:
                metadata['Страна'] = country.strip()

        item['metadata'] = metadata

        # 12. Variants
        # Варианты товара (только цвет или объем/масса, размер не считается)
        variants_count = 0
        
        # Ищем варианты по объему/массе
        volume_variants = response.css('[class*="volume"], [class*="capacity"], [class*="weight"], [class*="mass"]').getall()
        
        # Ищем варианты по цвету
        color_variants = response.css('[class*="color"], [class*="colour"]').getall()
        
        # Ищем варианты в общих селекторах
        variant_selectors = [
            '.product-modifications__item',
            '.variant-item',
            '.product-variants__item',
            '[class*="variant"]',
            '[class*="modification"]',
            'select[name*="volume"], select[name*="color"], select[name*="capacity"] option',
        ]
        
        all_variants = set()
        for selector in variant_selectors:
            variants = response.css(selector).getall()
            all_variants.update(variants)
        
        # Считаем уникальные варианты
        variants_count = len(all_variants) if all_variants else 0
        
        # Если варианты найдены через объем или цвет, используем их
        if volume_variants or color_variants:
            variants_count = max(len(volume_variants), len(color_variants))
        
        # Если варианты не найдены, у товара 1 вариант (он сам)
        item['variants'] = variants_count if variants_count > 0 else 1

        yield item