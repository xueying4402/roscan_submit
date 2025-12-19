# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import json
from scrapy.exceptions import DropItem


class CoolscrapyPipeline:
    def open_spider(self, spider):
        # 
        self.file_name = spider.settings.get('FEED_URI', 'output.json')

    def process_item(self, item, spider):
        #  Item， JSON 
        with open(self.file_name, 'a') as f:
            line = json.dumps(dict(item)) + '\n'
            f.write(line)
        return item
