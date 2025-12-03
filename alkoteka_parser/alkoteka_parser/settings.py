# settings.py
BOT_NAME = 'alkoteka_parser'

SPIDER_MODULES = ['alkoteka_parser.spiders']
NEWSPIDER_MODULE = 'alkoteka_parser.spiders'

# User-Agent - важная часть, чтобы не заблокировали
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Соблюдаем этикет (и чтобы не получить бан)
ROBOTSTXT_OBEY = False  # Важно для сайтов, которые не хотят, чтобы их парсили
DOWNLOAD_DELAY = 1.5  # Пауза между запросами
CONCURRENT_REQUESTS = 4  # Количество одновременных запросов
CONCURRENT_REQUESTS_PER_DOMAIN = 2  # Ограничение запросов на домен

# Настройки повторных попыток
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# Подключаем Middleware
DOWNLOADER_MIDDLEWARES = {
    'alkoteka_parser.middlewares.AlkotekaRegionMiddleware': 543,
    # Раскомментировать если есть список прокси или хотите использовать бесплатные прокси
    # 'alkoteka_parser.middlewares.RandomProxyMiddleware': 544,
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

# Кодировка и формат
FEED_EXPORT_ENCODING = 'utf-8'

# Настройки экспорта (можно переопределить через командную строку)
# FEEDS = {
#     'result.json': {
#         'format': 'json',
#         'encoding': 'utf-8',
#         'store_empty': False,
#         'indent': 2,
#     },
# }

# Дополнительно: отключаем логирование INFO, чтобы видеть только WARNING и ERROR
# LOG_LEVEL = 'WARNING'