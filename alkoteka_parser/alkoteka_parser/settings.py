import random

BOT_NAME = 'alkoteka_parser'

SPIDER_MODULES = ['alkoteka_parser.spiders']
NEWSPIDER_MODULE = 'alkoteka_parser.spiders'

USER_AGENT_LIST = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
]
USER_AGENT = random.choice(USER_AGENT_LIST)

ROBOTSTXT_OBEY = False
DOWNLOAD_DELAY = 1.5
RANDOMIZE_DOWNLOAD_DELAY = True

CONCURRENT_REQUESTS = 4
CONCURRENT_REQUESTS_PER_DOMAIN = 2
CONCURRENT_REQUESTS_PER_IP = 2

RETRY_ENABLED = True
RETRY_TIMES = 5
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429, 403, 421]

DOWNLOADER_MIDDLEWARES = {
    'alkoteka_parser.middlewares.AlkotekaRegionMiddleware': 543,
    'alkoteka_parser.middlewares.RandomProxyMiddleware': 544,
}

PROXY_LIST = [
]

USE_FREE_PROXIES = False

URLS_FILE = None

API_PER_PAGE = 50

FEED_EXPORT_ENCODING = 'utf-8'

FEEDS = {
    'result.json': {
        'format': 'json',
        'encoding': 'utf-8',
        'store_empty': False,
        'indent': 2,
    },
}

LOG_LEVEL = 'INFO'

DNSCACHE_ENABLED = True
DNSCACHE_SIZE = 1000
REACTOR_THREADPOOL_MAXSIZE = 20
COOKIES_ENABLED = True
COOKIES_DEBUG = False

HTTPCACHE_ENABLED = False
HTTPCACHE_EXPIRATION_SECS = 3600

DOWNLOAD_TIMEOUT = 30
REDIRECT_ENABLED = True
REDIRECT_MAX_TIMES = 3