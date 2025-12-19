# Define here the models for your spider middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/spider-middleware.html

from scrapy import signals
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from scrapy.http import HtmlResponse
from scrapy.exceptions import NotConfigured
from pyvirtualdisplay import Display
import time

# useful for handling different item types with a single interface
from itemadapter import is_item, ItemAdapter


class CoolscrapySpiderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, or item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request or item objects.
        pass

    def process_start_requests(self, start_requests, spider):
        # Called with the start requests of the spider, and works
        # similarly to the process_spider_output() method, except
        # that it doesn’t have a response associated.

        # Must return only requests (not items).
        for r in start_requests:
            yield r

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class CoolscrapyDownloaderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the downloader middleware does not modify the
    # passed objects.

    # def __init__(self):
    #     display = Display(visible=0, size=(1024, 768))  
    #     display.start()

    #     options = webdriver.ChromeOptions()
    #     options.add_argument('--no-sandbox')
    #     options.add_argument('start-maximized')
    #     options.add_argument('enable-automation')
    #     options.add_argument('--disable-infobars')
    #     options.add_argument('--disable-dev-shm-usage')
    #     options.add_argument('--disable-browser-side-navigation')
    #     options.add_argument("--remote-debugging-port=9222")
    #     # options.add_argument("--headless")
    #     options.add_argument('--disable-gpu')
    #     options.add_argument("--log-level=3")
    #     self.driver = webdriver.Chrome(options=options)
    #     self.driver.implicitly_wait(300)

    @classmethod
    def from_crawler(cls, crawler):
        if not crawler.settings.getbool('SCREENSHOT_ENABLED'):
            raise NotConfigured
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware.

        # Must either:
        # - return None: continue processing this request
        # - or return a Response object
        # - or return a Request object
        # - or raise IgnoreRequest: process_exception() methods of
        #   installed downloader middleware will be called
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        # Must either;
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest
        # if isinstance(response, HtmlResponse):
        #     try:
        #         self.driver.get(response.url)
        #         screenshot_path = f"screenshot_{spider.name}.png"
        #         self.driver.save_screenshot(screenshot_path)
        #         spider.logger.info(f"Screenshot saved: {screenshot_path}")
        #     except Exception as e:
        #         spider.logger.error(f"Error taking screenshot: {e}")
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request()
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)

    # def __del__(self):
    #     self.driver.quit()


