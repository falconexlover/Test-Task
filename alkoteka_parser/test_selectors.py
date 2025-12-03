#!/usr/bin/env python3
"""Тестовый скрипт для проверки селекторов на alkoteka.com"""
import scrapy
from scrapy.http import Request
from scrapy.crawler import CrawlerProcess
from alkoteka_parser.middlewares import AlkotekaRegionMiddleware

class TestSpider(scrapy.Spider):
    name = "test"
    allowed_domains = ["alkoteka.com"]
    start_urls = ["https://alkoteka.com/catalog/slaboalkogolnye-napitki-2"]
    
    def parse(self, response):
        print(f"\n=== Анализ страницы: {response.url} ===\n")
        print(f"Статус: {response.status}")
        print(f"Размер ответа: {len(response.body)} байт\n")
        
        # Проверяем различные селекторы для ссылок на товары
        selectors_to_test = [
            ('a[href*="/product/"]', 'a[href*="/product/"]::attr(href)'),
            ('.catalog-item a', '.catalog-item a::attr(href)'),
            ('.product-card a', '.product-card a::attr(href)'),
            ('[data-product-url]', '[data-product-url]::attr(data-product-url)'),
            ('a[href*="product"]', 'a[href*="product"]::attr(href)'),
            ('.catalog-grid a', '.catalog-grid a::attr(href)'),
            ('article a', 'article a::attr(href)'),
            ('.item a', '.item a::attr(href)'),
        ]
        
        print("=== Проверка селекторов для товаров ===")
        found_links = []
        for name, selector in selectors_to_test:
            links = response.css(selector).getall()
            if links:
                print(f"✓ {name}: найдено {len(links)} ссылок")
                found_links.extend(links[:3])  # Первые 3 для примера
            else:
                print(f"✗ {name}: не найдено")
        
        if found_links:
            print(f"\nПримеры найденных ссылок:")
            for link in found_links[:5]:
                print(f"  - {link}")
        else:
            print("\n⚠ Ссылки на товары не найдены!")
            print("\nПроверяем структуру HTML...")
            # Ищем любые ссылки
            all_links = response.css('a::attr(href)').getall()
            product_links = [l for l in all_links if 'product' in l.lower() or 'catalog' in l.lower()]
            print(f"Всего ссылок на странице: {len(all_links)}")
            print(f"Ссылки с 'product' или 'catalog': {len(product_links)}")
            if product_links:
                print("Примеры:")
                for link in product_links[:10]:
                    print(f"  - {link}")
        
        # Проверяем пагинацию
        print("\n=== Проверка пагинации ===")
        pagination_selectors = [
            ('a.pagination__next', 'a.pagination__next::attr(href)'),
            ('a[rel="next"]', 'a[rel="next"]::attr(href)'),
            ('.pagination a', '.pagination a::attr(href)'),
        ]
        for name, selector in pagination_selectors:
            next_link = response.css(selector).get()
            if next_link:
                print(f"✓ {name}: найдено - {next_link}")
            else:
                print(f"✗ {name}: не найдено")
        
        # Сохраняем HTML для анализа
        with open('test_page.html', 'wb') as f:
            f.write(response.body)
        print("\nHTML страницы сохранен в test_page.html")

if __name__ == '__main__':
    process = CrawlerProcess({
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOADER_MIDDLEWARES': {
            'alkoteka_parser.middlewares.AlkotekaRegionMiddleware': 543,
        },
        'ROBOTSTXT_OBEY': False,
    })
    process.crawl(TestSpider)
    process.start()


