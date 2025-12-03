import random
from scrapy import signals
from scrapy.downloadermiddlewares.retry import RetryMiddleware
from scrapy.utils.response import response_status_message


class AlkotekaRegionMiddleware:
    def __init__(self):
        krasnodar_locality_encoded = '%7B%22uuid%22%3A%224a70f9e0-46ae-11e7-83ff-00155d026416%22%2C%22name%22%3A%22%D0%9A%D1%80%D0%B0%D1%81%D0%BD%D0%BE%D0%B4%D0%B0%D1%80%22%2C%22slug%22%3A%22krasnodar%22%2C%22longitude%22%3A%2238.975996%22%2C%22latitude%22%3A%2245.040216%22%2C%22accented%22%3Atrue%7D'

        self.krasnodar_cookies = {
            'alkoteka_locality': krasnodar_locality_encoded,
            'alkoteka_geo': 'true',
        }

    def process_request(self, request, spider):
        request.cookies.update(self.krasnodar_cookies)
        return None

class RandomProxyMiddleware:
    def __init__(self, proxy_list=None, use_free_proxies=False):
        self.proxies = proxy_list if proxy_list else []
        self.use_free_proxies = use_free_proxies
        self.failed_proxies = set()

        if self.use_free_proxies and not self.proxies:
            self._load_free_proxies()

    @classmethod
    def from_crawler(cls, crawler):
        proxy_list = crawler.settings.get('PROXY_LIST', [])
        use_free_proxies = crawler.settings.get('USE_FREE_PROXIES', False)
        return cls(proxy_list if proxy_list else [], use_free_proxies)

    def _load_free_proxies(self):
        free_proxies = []
        if free_proxies:
            self.proxies.extend(free_proxies)

    def process_request(self, request, spider):
        if 'proxy' in request.meta:
            return None

        if self.proxies:
            working_proxies = [p for p in self.proxies if p not in self.failed_proxies]

            if working_proxies:
                proxy = random.choice(working_proxies)
                request.meta['proxy'] = proxy
            elif self.proxies:
                self.failed_proxies.clear()
                proxy = random.choice(self.proxies)
                request.meta['proxy'] = proxy

        return None

    def process_exception(self, request, exception, spider):
        if 'proxy' in request.meta:
            failed_proxy = request.meta['proxy']
            self.failed_proxies.add(failed_proxy)
        return None
