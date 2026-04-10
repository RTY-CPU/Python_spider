"""
数据导出管道
"""

import csv
import time


class CsvExportPipeline:
    """CSV导出管道"""

    def __init__(self):
        self.filename = f'food_data_{time.strftime("%Y%m%d_%H%M%S")}.csv'
        self.file = None
        self.writer = None

    def open_spider(self, spider):
        """爬虫启动时打开文件"""
        self.file = open(self.filename, 'w', newline='', encoding='utf-8-sig')
        self.writer = csv.DictWriter(self.file, fieldnames=[
            'platform', 'shop_name', 'food_name', 'sales', 'price'
        ])
        self.writer.writeheader()
        spider.logger.info(f"数据将保存到: {self.filename}")

    def close_spider(self, spider):
        """爬虫关闭时关闭文件"""
        if self.file:
            self.file.close()
            spider.logger.info(f"数据已保存到: {self.filename}")

    def process_item(self, item, spider):
        """处理每个数据项"""
        self.writer.writerow(dict(item))
        return item
