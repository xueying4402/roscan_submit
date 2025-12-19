# ，
import os
import time


os.system("scrapy crawl foxy -o foxy.json --logfile foxy.log")
time.sleep(300)
os.system("scrapy crawl humble -o humble.json --logfile humble.log")
time.sleep(300)
os.system("scrapy crawl rolling -o rolling.json --logfile rolling.log")
time.sleep(300)
os.system("scrapy crawl iron -o iron.json --logfile iron.log")