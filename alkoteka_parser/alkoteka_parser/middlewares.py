# middlewares.py
import random
from scrapy import signals
from scrapy.downloadermiddlewares.retry import RetryMiddleware
from scrapy.utils.response import response_status_message


class AlkotekaRegionMiddleware:
    """
    Middleware для установки региона (Краснодар).
    Устанавливает необходимые cookies для выбора региона Краснодар.
    """
    def __init__(self):
        # Используем актуальное закодированное значение куки alkoteka_locality для Краснодара
        # Это значение было получено из браузера после ручного выбора Краснодара
        krasnodar_locality_encoded = '%7B%22uuid%22%3A%224a70f9e0-46ae-11e7-83ff-00155d026416%22%2C%22name%22%3A%22%D0%9A%D1%80%D0%B0%D1%81%D0%BD%D0%BE%D0%B4%D0%B0%D1%80%22%2C%22slug%22%3A%22krasnodar%22%2C%22longitude%22%3A%2238.975996%22%2C%22latitude%22%3A%2245.040216%22%2C%22accented%22%3Atrue%7D'

        self.krasnodar_cookies = {
            'alkoteka_locality': krasnodar_locality_encoded,
            'alkoteka_geo': 'true',
        }

    def process_request(self, request, spider):
        # Обновляем куки запроса для установки региона
        request.cookies.update(self.krasnodar_cookies)
        return None

class RandomProxyMiddleware:
    """
    Middleware для ротации прокси.
    Поддерживает как список прокси из настроек, так и автоматический сбор бесплатных прокси.
    """
    def __init__(self, proxy_list=None, use_free_proxies=False):
        self.proxies = proxy_list if proxy_list else []
        self.use_free_proxies = use_free_proxies
        self.failed_proxies = set()  # Отслеживание неработающих прокси
        
        # Если включены бесплатные прокси и список пуст, пытаемся получить их
        if self.use_free_proxies and not self.proxies:
            self._load_free_proxies()

    @classmethod
    def from_crawler(cls, crawler):
        proxy_list = crawler.settings.get('PROXY_LIST', [])
        use_free_proxies = crawler.settings.get('USE_FREE_PROXIES', False)
        return cls(proxy_list if proxy_list else [], use_free_proxies)

    def _load_free_proxies(self):
        """
        Загрузка списка бесплатных прокси.
        В реальном проекте можно использовать API для получения прокси.
        """
        # Пример бесплатных прокси (в реальности лучше использовать API)
        # Это примеры, которые могут не работать
        free_proxies = [
            # Можно добавить реальные бесплатные прокси здесь
            # "http://proxy1:port",
            # "http://proxy2:port",
        ]
        if free_proxies:
            self.proxies.extend(free_proxies)

    def process_request(self, request, spider):
        # Если прокси уже установлен в meta, не перезаписываем
        if 'proxy' in request.meta:
            return None
            
        if self.proxies:
            # Фильтруем неработающие прокси
            working_proxies = [p for p in self.proxies if p not in self.failed_proxies]
            
            if working_proxies:
                proxy = random.choice(working_proxies)
                request.meta['proxy'] = proxy
                spider.logger.debug(f"Using proxy: {proxy}")
            elif self.proxies:
                # Если все прокси не работают, пробуем снова
                self.failed_proxies.clear()
                proxy = random.choice(self.proxies)
                request.meta['proxy'] = proxy
                spider.logger.warning(f"All proxies failed, retrying with: {proxy}")
        
        return None

    def process_exception(self, request, exception, spider):
        # Если прокси не работает, добавляем его в список неработающих
        if 'proxy' in request.meta:
            failed_proxy = request.meta['proxy']
            self.failed_proxies.add(failed_proxy)
            spider.logger.warning(f"Proxy {failed_proxy} failed, marking as unavailable")
        return None
