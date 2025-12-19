from typing import Any
import scrapy
from scrapy import signals
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from pyvirtualdisplay import Display
from selenium.webdriver.common.by import By
import sys
sys.path.append("/root/research/roscan/roscan/roscan/analysis/coolscrapy/coolscrapy")
from items import ROSItem


class IronSpider(scrapy.Spider):
    name = "iron"
    allowed_domains = ["index.ros.org"]
    start_urls = ["https://index.ros.org/repos/#iron"]
    def __init__(self):
        super().__init__()
        self._ros_version = 'iron'
        display = Display(visible=0, size=(1024, 768))  
        display.start()

        options = webdriver.ChromeOptions()
        options.add_argument('--no-sandbox')
        options.add_argument('start-maximized')
        options.add_argument('enable-automation')
        options.add_argument('--disable-infobars')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-browser-side-navigation')
        options.add_argument("--remote-debugging-port=9222")
        # options.add_argument("--headless")
        options.add_argument('--disable-gpu')
        options.add_argument("--log-level=3")
        self.driver = webdriver.Chrome(options=options)
        self.driver.implicitly_wait(300)


    @property
    def ros_version(self):
        return self._ros_version

    @ros_version.setter
    def ros_version(self, new_version):
        self._ros_version = new_version

    # def start_requests(self):
    #     urls_dict = {
    #         'humble': 'https://index.ros.org/repos/#humble',
    #         # 'iron': 'https://index.ros.org/repos/#iron',
    #         # 'rolling': 'https://index.ros.org/repos/#rolling',
    #         # 'foxy': 'https://index.ros.org/repos/#foxy'
    #     }
    #     for ros_version, url in urls_dict.items():
    #         self.ros_version = ros_version
    #         yield scrapy.Request(url=url, callback=self.parse)

    def package_parse(self, response):
        with open('example.html', 'wb') as f:
            f.write(response.body)
        yield {
            'last_data': response.xpath("/html/body/div/div/div/div/div[4]/div/div[2]/table/tbody/tr/td[4]/a/text()").get()
            }

    def dynamic_parse(self, package_url, package_name, no_package):
        try:
            self.driver.get(package_url)
            dev_stauts = self.driver.find_element(By.XPATH, '/html/body/div/div/div[3]/div/div[1]/div[2]/table/tbody/tr[5]/td[2]/span')
            last_data = self.driver.find_element(By.XPATH, '/html/body/div/div/div[3]/div/div[1]/div[2]/table/tbody/tr[4]/td[2]/span')
            github_url = self.driver.find_element(By.XPATH, '/html/body/div/div/div[3]/div/div[1]/div[2]/table/tbody/tr[1]/td[2]/a')
            vcs_type = self.driver.find_element(By.XPATH, '/html/body/div/div/div[3]/div/div[1]/div[2]/table/tbody/tr[2]/td[2]/span')
            vcs_version = self.driver.find_element(By.XPATH, '/html/body/div/div/div[3]/div/div[1]/div[2]/table/tbody/tr[3]/td[2]/span')
            has_released = self.driver.find_element(By.XPATH, '/html/body/div/div/div[3]/div/div[1]/div[2]/table/tbody/tr[7]/td[2]/span')
            if no_package:
                default_release_version = ''
            else:
                package_releases = self.driver.find_elements(By.XPATH, '/html/body/div/div/div[3]/div/div[2]/div/table/tbody/tr/td[2]')
                default_release_version = self.driver.find_element(By.XPATH, '/html/body/div/div/div[3]/div/div[2]/div/table/tbody/tr[1]/td[2]').text
                for package_release in package_releases:
                    if package_release.text > default_release_version:
                        default_release_version = package_release.text
            self.log(f'Title for {package_url}: {last_data.text}')
            item = ROSItem()
            item['ros_name'] = package_name
            item['last_update'] =  last_data.text
            item['github_rul'] = github_url.text
            item['ros_url'] = package_url
            item['vcs_type'] = vcs_type.text
            item['vcs_version'] = vcs_version.text
            item['dev_status'] = dev_stauts.text.strip()
            item['has_released'] = has_released.text.strip()
            item['release_version'] = default_release_version
            yield item
        except:
            with open('error.txt', 'a') as f:
                f.write(f'{package_url}\n')
            self.log(f'get error: ', package_url)

    def parse(self, response):
        has_end = False
        for quote_name, quote, package in zip(response.xpath('/html/body/div/div/div/div/div[5]/div/div[2]/table/tbody/tr/td[4]/a/text()'), 
                         response.xpath('/html/body/div/div/div/div/div[5]/div/div[2]/table/tbody/tr/td[4]/a/@href'),
                         response.xpath('/html/body/div/div/div/div/div[5]/div/div[2]/table/tbody/tr/td[5]'),
                         ):
            package_name = quote_name.get()
            if package_name == '':
                has_end = True
                break
            if package_name == 'repos':
                continue
            package_url = 'https://index.ros.org' + quote.get() + '/#' + self.ros_version
            no_package = False
            if package.get() == "<td>\n                      \n                    </td>":
                no_package = True
            yield from self.dynamic_parse(package_url, package_name, no_package)
        #     break
        # return
        
        next_page = response.xpath('/html/body/div/div/div/div/div[21]/div/ul/li[last()]/a/@href').get()
        if (not has_end) and next_page:
            yield response.follow(next_page, self.parse)


    # driver
    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super(IronSpider, cls).from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider.spider_closed, signal=signals.spider_closed)
        return spider

    def spider_closed(self, spider):
        # 
        self.driver.close()
