# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

from scrapy.item import Item, Field

class ROSItem(Item):
    ros_name = Field()
    dev_status = Field()
    last_update = Field()
    github_rul = Field()
    ros_url = Field()
    vcs_type = Field()
    vcs_version = Field()
    has_released = Field()
    release_version = Field()
    
    
