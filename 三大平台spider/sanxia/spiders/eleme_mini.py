import scrapy
import json
import re
from sanxia.items import FoodItem


class ElemeMiniSpider(scrapy.Spider):
    """
    饿了么小程序爬虫

    使用说明：
    1. 使用微信开发者工具或Charles抓包获取小程序的真实API
    2. 修改 mini_config.py 中的配置
    3. 运行: scrapy crawl eleme_mini
    """

    name = 'eleme_mini'
    allowed_domains = ['ele.me', 'h5.ele.me']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.collected = 0
        self.offset = 0
        self.limit = 20

    def start_requests(self):
        """从配置文件读取API配置"""
        from sanxia.spiders.mini_config import ELEME_MINI, TARGET_COUNT

        base_url = ELEME_MINI['api_base']
        shop_api = ELEME_MINI['shop_list_api']

        url = f"{base_url}{shop_api}?offset={self.offset}&limit={self.limit}"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36 MicroMessenger/8.0.5.2020(0x26050035) NetType/WIFI Language/zh_CN',
            'Referer': 'https://servicewechat.com/',
            'Accept': 'application/json',
        }

        yield scrapy.Request(
            url,
            headers=headers,
            callback=self.parse_shop_list,
            meta={'page': 1}
        )

    def parse_shop_list(self, response):
        """解析店铺列表"""
        from sanxia.spiders.mini_config import TARGET_COUNT

        page = response.meta['page']

        try:
            data = json.loads(response.text)
        except:
            self.logger.warning(f"第{page}页 JSON解析失败")
            return

        restaurants = []
        if isinstance(data, list):
            restaurants = data
        elif isinstance(data, dict):
            restaurants = data.get('items', data.get('data', []))

        if not restaurants:
            self.logger.warning(f"第{page}页没有数据")
            return

        self.logger.info(f"第{page}页获取到 {len(restaurants)} 个店铺")

        for rest in restaurants:
            if self.collected >= TARGET_COUNT:
                break

            rest_id = rest.get('id', '')
            rest_name = rest.get('name', '')

            if not rest_id or not rest_name:
                continue

            yield {
                'platform': 'eleme',
                'shop_name': rest_name,
                'food_name': '',
                'sales': 0,
                'price': 0.0
            }
            self.collected += 1

            self.crawl_shop_menu(rest_id, rest_name)

        if self.collected < TARGET_COUNT:
            self.offset += self.limit
            yield scrapy.Request(
                f"{response.url.split('?')[0]}?offset={self.offset}&limit={self.limit}",
                headers=response.request.headers,
                callback=self.parse_shop_list,
                meta={'page': page + 1}
            )

    def crawl_shop_menu(self, shop_id, shop_name):
        """爬取店铺菜单"""
        from sanxia.spiders.mini_config import ELEME_MINI

        base_url = ELEME_MINI['api_base']
        menu_api = ELEME_MINI['menu_api']
        url = f"{base_url}{menu_api}?restaurant_id={shop_id}"

        yield scrapy.Request(
            url,
            callback=self.parse_menu,
            meta={'shop_name': shop_name, 'shop_id': shop_id}
        )

    def parse_menu(self, response):
        """解析菜单"""
        from sanxia.spiders.mini_config import TARGET_COUNT

        shop_name = response.meta['shop_name']

        try:
            data = json.loads(response.text)
        except:
            return

        categories = data if isinstance(data, list) else []

        for category in categories[:10]:
            foods = category.get('foods', []) if isinstance(category, dict) else []

            for food in foods[:20]:
                if self.collected >= TARGET_COUNT:
                    break

                food_name = food.get('name', '')
                sales_match = re.search(r'(\d+)', str(food.get('month_sales', 0)))
                sales = int(sales_match.group(1)) if sales_match else 0

                spec = food.get('specfoods', [{}])[0]
                price = float(spec.get('price', 0)) if isinstance(spec, dict) else 0.0

                if price > 10000:
                    price = price / 100

                yield FoodItem(
                    platform='eleme',
                    shop_name=shop_name,
                    food_name=food_name,
                    sales=sales,
                    price=price
                )
                self.collected += 1
