"""
Scrapy 爬虫设置
"""

BOT_NAME = 'sanxia'

SPIDER_MODULES = ['sanxia.spiders']
NEWSPIDER_MODULE = 'sanxia.spiders'

ROBOTSTXT_OBEY = False

USER_AGENT = 'Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36 MicroMessenger/8.0.5.2020(0x26050035) NetType/WIFI Language/zh_CN'

DOWNLOAD_DELAY = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 3

ITEM_PIPELINES = {
    'sanxia.pipelines.CsvExportPipeline': 300,
}

LOG_LEVEL = 'INFO'
