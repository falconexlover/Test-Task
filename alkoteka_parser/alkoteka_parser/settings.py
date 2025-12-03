# settings.py
"""
Настройки для Scrapy-проекта парсера alkoteka.com

Этот файл содержит все настройки для проекта, включая:
- Настройки производительности
- Настройки повторных попыток
- Настройки прокси
- Настройки логирования
- Настройки экспорта данных
"""
import random

BOT_NAME = 'alkoteka_parser'

SPIDER_MODULES = ['alkoteka_parser.spiders']
NEWSPIDER_MODULE = 'alkoteka_parser.spiders'

# User-Agent - важная часть, чтобы не заблокировали
USER_AGENT_LIST = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
]
USER_AGENT = random.choice(USER_AGENT_LIST)

# Соблюдаем этикет (и чтобы не получить бан)
ROBOTSTXT_OBEY = False  # Важно для сайтов, которые не хотят, чтобы их парсили
DOWNLOAD_DELAY = 1.5  # Пауза между запросами
RANDOMIZE_DOWNLOAD_DELAY = True  # Случайная задержка для имитации человеческого поведения

# Настройки скорости и конкурентности
CONCURRENT_REQUESTS = 4  # Количество одновременных запросов
CONCURRENT_REQUESTS_PER_DOMAIN = 2  # Ограничение запросов на домен
CONCURRENT_REQUESTS_PER_IP = 2  # Ограничение запросов на IP

# Настройки повторных попыток
RETRY_ENABLED = True
RETRY_TIMES = 5  # Увеличено количество повторных попыток
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429, 403, 421]

# Подключаем Middleware
DOWNLOADER_MIDDLEWARES = {
    'alkoteka_parser.middlewares.AlkotekaRegionMiddleware': 543,
    # Раскомментировать если есть список прокси или хотите использовать бесплатные прокси
    'alkoteka_parser.middlewares.RandomProxyMiddleware': 544,
}

# Список прокси (пример) - раскомментировать и заполнить при необходимости
PROXY_LIST = [
    # "http://user:pass@ip:port",
    # "http://proxy2:port",
]

# Использовать бесплатные прокси (требует настройки)
USE_FREE_PROXIES = False

# Файл со списком URL для парсинга (опционально)
# Если указан, URL из этого файла будут использоваться вместо START_URLS в пауке
# Формат: одна ссылка на строку, строки начинающиеся с # игнорируются
URLS_FILE = None  # Например: 'urls.txt'

# Настройки API
API_PER_PAGE = 50  # Количество товаров на страницу в API (по умолчанию)

# Кодировка и формат
FEED_EXPORT_ENCODING = 'utf-8'

# Настройки экспорта
FEEDS = {
    'result.json': {
        'format': 'json',
        'encoding': 'utf-8',
        'store_empty': False,
        'indent': 2,
    },
}

# Настройки логирования
LOG_LEVEL = 'INFO'  # Показывать только важные сообщения

# Настройки для улучшения производительности
DNSCACHE_ENABLED = True
DNSCACHE_SIZE = 1000
REACTOR_THREADPOOL_MAXSIZE = 20
COOKIES_ENABLED = True
COOKIES_DEBUG = False

# Настройки кэширования для ускорения повторных запусков
HTTPCACHE_ENABLED = False  # Отключаем кэширование для получения актуальных данных
HTTPCACHE_EXPIRATION_SECS = 3600

# Дополнительные настройки для обработки ошибок
DOWNLOAD_TIMEOUT = 30  # Таймаут для загрузки в секундах
REDIRECT_ENABLED = True
REDIRECT_MAX_TIMES = 3