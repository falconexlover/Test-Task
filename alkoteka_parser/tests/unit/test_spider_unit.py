"""
Модуль с юнит-тестами для паука alkoteka_parser.

Этот модуль содержит тесты для проверки логики парсинга данных,
валидации и обработки различных сценариев.
"""
import unittest
from unittest.mock import Mock, patch
import json
from scrapy.http import HtmlResponse, Request
from alkoteka_parser.spiders.alkoteka import AlkotekaSpider
from alkoteka_parser.items import AlkotekaItem


class TestAlkotekaSpider(unittest.TestCase):
    """Тесты для AlkotekaSpider"""
    
    def setUp(self):
        """Настройка тестов"""
        crawler = Mock()
        crawler.settings = Mock()
        crawler.settings.get = Mock(return_value=50)
        self.spider = AlkotekaSpider.from_crawler(crawler)
    
    def test_safe_str(self):
        """Тест безопасного преобразования к строке"""
        # Проверяем с None значением
        result = self.spider._safe_str(None, default='default')
        self.assertEqual(result, 'default')
        
        # Проверяем с обычной строкой
        result = self.spider._safe_str('test value')
        self.assertEqual(result, 'test value')
        
        # Проверяем с числом
        result = self.spider._safe_str(123)
        self.assertEqual(result, '123')
        
        # Проверяем с числом и усечением пробелов
        result = self.spider._safe_str(' test value  ')
        self.assertEqual(result, 'test value')
    
    def test_safe_int(self):
        """Тест безопасного преобразования к целому числу"""
        # Проверяем с None значением
        result = self.spider._safe_int(None, default=10)
        self.assertEqual(result, 10)
        
        # Проверяем с строкой-числом
        result = self.spider._safe_int('123')
        self.assertEqual(result, 123)
        
        # Проверяем с числом
        result = self.spider._safe_int(456)
        self.assertEqual(result, 456)
        
        # Проверяем с некорректной строкой
        result = self.spider._safe_int('not_a_number', default=0)
        self.assertEqual(result, 0)
    
    def test_safe_float(self):
        """Тест безопасного преобразования к числу с плавающей точкой"""
        # Проверяем с None значением
        result = self.spider._safe_float(None, default=1.5)
        self.assertEqual(result, 1.5)
        
        # Проверяем с строкой-числом
        result = self.spider._safe_float('12.34')
        self.assertEqual(result, 12.34)
        
        # Проверяем с числом
        result = self.spider._safe_float(45.67)
        self.assertEqual(result, 45.67)
        
        # Проверяем с некорректной строкой
        result = self.spider._safe_float('not_a_number', default=0.0)
        self.assertEqual(result, 0.0)
        
        # Проверяем с пустой строкой
        result = self.spider._safe_float('', default=5.0)
        self.assertEqual(result, 5.0)
    
    def test_extract_brand(self):
        """Тест извлечения бренда из данных продукта"""
        # Тест с наличием вендора
        product = {
            'vendor': {'name': 'Test Brand'}
        }
        result = self.spider._extract_brand(product)
        self.assertEqual(result, 'Test Brand')
        
        # Тест с отсутствием вендора, но наличием brand
        product = {
            'brand': 'Another Brand'
        }
        result = self.spider._extract_brand(product)
        self.assertEqual(result, 'Another Brand')
        
        # Тест с отсутствием всех полей
        product = {}
        result = self.spider._extract_brand(product)
        self.assertEqual(result, 'Не указан')
    
    def test_extract_price_data(self):
        """Тест извлечения данных о ценах"""
        # Тест с нормальными ценами
        product = {
            'price': 100.0,
            'prev_price': 120.0
        }
        result = self.spider._extract_price_data(product)
        expected = {
            "current": 100.0,
            "original": 120.0,
            "sale_tag": "Скидка 16%"
        }
        self.assertEqual(result, expected)
        
        # Тест с одинаковыми ценами
        product = {
            'price': 100.0,
            'prev_price': 100.0
        }
        result = self.spider._extract_price_data(product)
        expected = {
            "current": 100.0,
            "original": 100.0,
            "sale_tag": ""
        }
        self.assertEqual(result, expected)
        
        # Тест с отсутствующей старой ценой
        product = {
            'price': 100.0
        }
        result = self.spider._extract_price_data(product)
        expected = {
            "current": 100.0,
            "original": 100.0,
            "sale_tag": ""
        }
        self.assertEqual(result, expected)
    
    def test_extract_marketing_tags(self):
        """Тест извлечения маркетинговых тегов"""
        # Тест с наличием action_labels
        product = {
            'action_labels': [
                {'name': 'Скидка'},
                {'name': 'Хит продаж'}
            ],
            'filter_labels': [
                {'name': 'Акция'}
            ]
        }
        result = self.spider._extract_marketing_tags(product)
        expected = ['Скидка', 'Хит продаж', 'Акция']
        # Проверяем, что все теги присутствуют
        for tag in expected:
            self.assertIn(tag, result)
        self.assertEqual(len(result), 3)
        
        # Тест с отсутствием тегов
        product = {}
        result = self.spider._extract_marketing_tags(product)
        self.assertEqual(result, [])
    
    def test_build_api_url(self):
        """Тест построения API URL"""
        result = self.spider._build_api_url('test-category', page=2)
        expected = f"https://alkoteka.com/web-api/v1/product?city_uuid={self.spider.CITY_UUID}&page=2&per_page=50&root_category_slug=test-category"
        self.assertEqual(result, expected)
    
    def test_create_item_from_product(self):
        """Тест создания элемента из данных продукта"""
        product = {
            'vendor_code': '12345',
            'product_url': 'https://example.com/product/12345',
            'name': 'Test Product',
            'price': 100.0,
            'prev_price': 120.0,
            'image_url': 'https://example.com/image.jpg',
            'quantity_total': 10,
            'action_labels': [{'name': 'Скидка'}],
            'vendor': {'name': 'Test Brand'},
            'description': 'Test description',
            'custom_field': 'custom_value'
        }
        
        item = self.spider._create_item_from_product(product, 'test-category')
        
        # Проверяем, что item не None
        self.assertIsNotNone(item)
        
        # Проверяем обязательные поля
        self.assertIsInstance(item['timestamp'], int)
        self.assertEqual(item['RPC'], '12345')
        self.assertEqual(item['url'], 'https://example.com/product/12345')
        self.assertEqual(item['title'], 'Test Product')
        self.assertEqual(item['marketing_tags'], ['Скидка'])
        self.assertEqual(item['brand'], 'Test Brand')
        self.assertEqual(item['section'], ['Test Category'])
        self.assertEqual(item['price_data'], {
            'current': 100.0,
            'original': 120.0,
            'sale_tag': 'Скидка 16%'
        })
        self.assertEqual(item['stock'], {
            'in_stock': True,
            'count': 10
        })
        self.assertEqual(item['assets'], {
            'main_image': 'https://example.com/image.jpg',
            'set_images': ['https://example.com/image.jpg'],
            'view360': [],
            'video': []
        })
        self.assertIn('Test description', item['metadata']['__description'])
        self.assertEqual(item['variants'], 1)
        self.assertEqual(item['metadata']['custom_field'], 'custom_value')


class TestAlkotekaItem(unittest.TestCase):
    """Тесты для AlkotekaItem"""
    
    def test_item_fields(self):
        """Тест всех полей в AlkotekaItem"""
        item = AlkotekaItem()
        
        # Проверяем наличие всех обязательных полей
        required_fields = [
            'timestamp', 'RPC', 'url', 'title', 'marketing_tags',
            'brand', 'section', 'price_data', 'stock', 'assets',
            'metadata', 'variants'
        ]
        
        for field in required_fields:
            self.assertIn(field, item.fields)


if __name__ == '__main__':
    unittest.main()