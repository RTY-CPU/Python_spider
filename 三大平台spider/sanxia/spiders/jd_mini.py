import scrapy
import json
import re
from sanxia.items import FoodItem


class JDjMiniSpider(scrapy.Spider):
    """
    京东到家小程序爬虫

    使用说明：
    1. 使用微信开发者工具或Charles抓包获取小程序的真实API
    2. 修改 mini_config.py 中的配置
    3. 运行: scrapy crawl jd_mini
    """

    name = 'jd_mini'
    allowed_domains = ['jd.com', 'daojia.jd.com']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.collected = 0
        self.offset = 0
        self.limit = 20

    def start_requests(self):
        """从配置文件读取API配置"""
        from sanxia.spiders.mini_config import JD_MINI, TARGET_COUNT

        base_url = JD_MINI['api_base']
        shop_api = JD_MINI['shop_list_api']

        url = f"{base_url}{shop_api}?page=1&pageSize={self.limit}"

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

        shops = []
        if isinstance(data, dict):
            shops = data.get('data', {}).get('list', [])
            if not shops:
                shops = data.get('result', {}).get('list', [])
            if not shops:
                shops = data.get('data', [])

        if not shops:
            self.logger.warning(f"第{page}页没有数据")
            return

        self.logger.info(f"第{page}页获取到 {len(shops)} 个店铺")

        for shop in shops:
            if self.collected >= TARGET_COUNT:
                break

            shop_id = shop.get('id', '') or shop.get('shopId', '')
            shop_name = shop.get('name', '') or shop.get('shopName', '')

            if not shop_id or not shop_name:
                continue

            yield {
                'platform': 'jd',
                'shop_name': shop_name,
                'food_name': '',
                'sales': 0,
                'price': 0.0
            }
            self.collected += 1

            self.crawl_shop_goods(shop_id, shop_name)

        if self.collected < TARGET_COUNT:
            next_page = page + 1
            yield scrapy.Request(
                f"{response.url.split('?')[0]}?page={next_page}&pageSize={self.limit}",
                headers=response.request.headers,
                callback=self.parse_shop_list,
                meta={'page': next_page}
            )

    def crawl_shop_goods(self, shop_id, shop_name):
        """爬取店铺商品"""
        from sanxia.spiders.mini_config import JD_MINI

        base_url = JD_MINI['api_base']
        goods_api = JD_MINI['menu_api']
        url = f"{base_url}{goods_api}?shopId={shop_id}&page=1&pageSize=100"

        yield scrapy.Request(
            url,
            callback=self.parse_goods,
            meta={'shop_name': shop_name, 'shop_id': shop_id}
        )

    def parse_goods(self, response):
        """解析商品"""
        from sanxia.spiders.mini_config import TARGET_COUNT

        shop_name = response.meta['shop_name']

        try:
            data = json.loads(response.text)
        except:
            return

        goods = []
        if isinstance(data, dict):
            goods = data.get('data', {}).get('list', [])
            if not goods:
                goods = data.get('result', {}).get('list', [])

        for good in goods[:20]:
            if self.collected >= TARGET_COUNT:
                break

            food_name = good.get('name', '') or good.get('goodsName', '')
            sales_match = re.search(r'(\d+)', str(good.get('saleNum', 0)))
            sales = int(sales_match.group(1)) if sales_match else 0

            price = float(good.get('price', 0))
            if price > 10000:
                price = price / 100

            yield FoodItem(
                platform='jd',
                shop_name=shop_name,
                food_name=food_name,
                sales=sales,
                price=price
            )
            self.collected += 1
