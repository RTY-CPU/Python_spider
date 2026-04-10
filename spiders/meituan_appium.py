"""
美团外卖Appium爬虫

通过UI自动化从美团外卖App界面提取数据

使用方法：
1. 手机连接电脑，开启USB调试
2. 启动Appium: appium
3. 运行爬虫: python meituan_appium.py
"""

import time
import csv
import re
import logging
from appium import webdriver
from appium.webdriver.common.mobileby import MobileBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.appium_config import (
    MEITUAN, APPIUM_SERVER, SWIPE_DURATION,
    TARGET_COUNT, EXPLICIT_WAIT
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)


class MeituanAppiumSpider:
    """美团外卖Appium爬虫"""

    def __init__(self):
        self.driver = None
        self.collected = 0
        self.results = []

    def connect(self):
        """连接Appium服务器"""
        logger.info("正在连接Appium服务器...")
        try:
            self.driver = webdriver.Remote(APPIUM_SERVER, MEITUAN)
            logger.info("连接成功!")
            return True
        except Exception as e:
            logger.error(f"连接失败: {e}")
            return False

    def wait_for_element(self, locator, timeout=EXPLICIT_WAIT):
        """等待元素出现"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return element
        except:
            return None

    def swipe_up(self, duration=SWIPE_DURATION):
        """向上滑动"""
        size = self.driver.get_window_size()
        start_x = size['width'] // 2
        start_y = int(size['height'] * 0.8)
        end_y = int(size['height'] * 0.2)
        self.driver.swipe(start_x, start_y, start_x, end_y, duration)

    def parse_number(self, text):
        """解析数字"""
        if not text:
            return 0
        match = re.search(r'(\d+)', str(text))
        return int(match.group(1)) if match else 0

    def parse_price(self, text):
        """解析价格"""
        if not text:
            return 0.0
        match = re.search(r'[\d.]+', str(text))
        return float(match.group()) if match else 0.0

    def extract_data_from_page(self):
        """从当前页面提取数据"""
        data = []

        try:
            # 尝试多种定位方式获取店铺名称
            selectors = [
                (MobileBy.ID, "com.sankuai.meituan:id/poi_name"),
                (MobileBy.ID, "com.sankuai.meituan:id/name"),
                (MobileBy.CLASS_NAME, "android.widget.TextView"),
            ]

            for by, selector in selectors:
                try:
                    elements = self.driver.find_elements(by, selector)
                    for element in elements:
                        text = element.text
                        if text and len(text) > 1 and len(text) < 50:
                            data.append({
                                'platform': 'meituan',
                                'shop_name': text,
                                'food_name': '',
                                'sales': 0,
                                'price': 0.0
                            })
                    if data:
                        break
                except:
                    continue

        except Exception as e:
            logger.warning(f"提取数据失败: {e}")

        return data

    def start_crawl(self):
        """开始爬取"""
        if not self.connect():
            return

        try:
            logger.info("等待App启动完成...")
            time.sleep(5)

            logger.info("开始翻页爬取...")

            page_count = 0
            while self.collected < TARGET_COUNT:
                page_count += 1
                logger.info(f"正在爬取第 {page_count} 页...")

                # 提取当前页数据
                page_data = self.extract_data_from_page()
                for item in page_data:
                    if self.collected >= TARGET_COUNT:
                        break
                    self.results.append(item)
                    self.collected += 1
                    logger.info(f"已采集: {item['shop_name']}")

                # 向上滑动到下一页
                logger.info("滑动到下一页...")
                self.swipe_up()
                time.sleep(2)

        except Exception as e:
            logger.error(f"爬取过程出错: {e}")
        finally:
            self.save_results()
            self.close()

    def save_results(self):
        """保存结果到CSV"""
        if not self.results:
            logger.warning("没有采集到数据")
            return

        filename = f"meituan_appium_data_{time.strftime('%Y%m%d_%H%M%S')}.csv"
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'platform', 'shop_name', 'food_name', 'sales', 'price'
                ])
                writer.writeheader()
                writer.writerows(self.results)
            logger.info(f"数据已保存到 {filename}")
        except Exception as e:
            logger.error(f"保存失败: {e}")

    def close(self):
        """关闭连接"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Appium连接已关闭")
            except:
                pass


def main():
    """主函数"""
    logger.info("=" * 50)
    logger.info("美团外卖Appium爬虫启动")
    logger.info("=" * 50)

    spider = MeituanAppiumSpider()
    spider.start_crawl()

    logger.info("=" * 50)
    logger.info(f"爬虫结束，共采集 {spider.collected} 条数据")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
