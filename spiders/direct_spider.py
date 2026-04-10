"""
外卖数据爬虫 - 自动运行版

直接运行即可，无需任何输入
"""

import requests
import json
import time
import csv
import re
from typing import List, Dict, Optional


class DirectFoodSpider:
    """直接API爬虫"""

    def __init__(self, platform: str):
        self.platform = platform
        self.session = requests.Session()
        self.results = []
        self.collected = 0

        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        })

    def get(self, url: str, **kwargs) -> Optional[requests.Response]:
        try:
            response = self.session.get(url, timeout=15, **kwargs)
            response.raise_for_status()
            return response
        except Exception as e:
            print(f"请求失败: {e}")
            return None

    def parse_number(self, text: str) -> int:
        if not text:
            return 0
        match = re.search(r'(\d+)', str(text))
        return int(match.group(1)) if match else 0

    def parse_price(self, text: str) -> float:
        if not text:
            return 0.0
        match = re.search(r'[\d.]+', str(text))
        return float(match.group()) if match else 0.0

    def save_results(self, filename: str = None):
        if not self.results:
            print("没有采集到数据")
            return

        if not filename:
            filename = f"{self.platform}_data_{time.strftime('%Y%m%d_%H%M%S')}.csv"

        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'platform', 'shop_name', 'food_name', 'sales', 'price'
                ])
                writer.writeheader()
                writer.writerows(self.results)
            print(f"\n数据已保存到: {filename}")
            print(f"共 {len(self.results)} 条数据")
        except Exception as e:
            print(f"保存失败: {e}")


class MeituanDirectSpider(DirectFoodSpider):
    """美团外卖直接爬虫"""

    def __init__(self):
        super().__init__('meituan')
        self.base_url = "https://wholesale.superboss.cc"
        self.session.headers['Referer'] = 'https://wholesale.superboss.cc/'

    def test_api(self) -> bool:
        print("测试美团API...")
        test_urls = [
            "https://wholesale.superboss.cc/wm/poi/filter?offset=0&limit=20",
            "https://i.waimai.meituan.com/ajax/v2/poi/filter?offset=0&limit=20",
        ]

        for url in test_urls:
            print(f"尝试: {url[:50]}...")
            response = self.get(url)
            if response and response.status_code == 200:
                try:
                    data = response.json()
                    if data:
                        print("[OK] API可用!")
                        return True
                except:
                    pass

        print("[FAIL] API暂不可用")
        return False

    def crawl_shops(self, pages: int = 3) -> List[Dict]:
        print(f"\n开始爬取美团外卖数据 (共{pages}页)...")

        apis = [
            "https://wholesale.superboss.cc/wm/poi/filter?offset={}&limit=20",
            "https://i.waimai.meituan.com/ajax/v2/poi/filter?offset={}&limit=20",
        ]

        for page in range(pages):
            offset = page * 20

            for api_template in apis:
                url = api_template.format(offset)
                print(f"\n第{page+1}页: {url[:60]}...")

                response = self.get(url)
                if not response:
                    continue

                try:
                    data = response.json()
                    shops = []
                    if isinstance(data, dict):
                        shops = data.get('data', {}).get('poiList', [])
                        if not shops:
                            shops = data.get('poiList', [])
                        if not shops:
                            shops = data.get('data', [])

                    if not shops:
                        continue

                    print(f"  获取到 {len(shops)} 个店铺")

                    for shop in shops:
                        shop_name = shop.get('name', '') or shop.get('shopName', '')
                        shop_id = shop.get('id', '') or shop.get('poiId', '')

                        if not shop_name or not shop_id:
                            continue

                        self.crawl_shop_menu(shop_id, shop_name)

                except json.JSONDecodeError:
                    print(f"  JSON解析失败")
                except Exception as e:
                    print(f"  解析错误: {e}")

            time.sleep(1)

        return self.results

    def crawl_shop_menu(self, shop_id: str, shop_name: str):
        menu_apis = [
            f"https://wholesale.superboss.cc/wm/poi/spu?poiId={shop_id}",
            f"https://i.waimai.meituan.com/ajax/v2/poi/spu?poiId={shop_id}",
        ]

        for url in menu_apis:
            response = self.get(url)
            if not response:
                continue

            try:
                data = response.json()
                spu_list = []

                if isinstance(data, dict):
                    spu_list = data.get('data', {}).get('spuList', [])
                    if not spu_list:
                        spu_list = data.get('spuList', [])

                if spu_list:
                    for spu in spu_list[:20]:
                        food_name = spu.get('name', '')
                        sales = self.parse_number(spu.get('sale', 0))
                        price = self.parse_price(spu.get('price', 0))

                        if price > 10000:
                            price = price / 100

                        item = {
                            'platform': self.platform,
                            'shop_name': shop_name,
                            'food_name': food_name,
                            'sales': sales,
                            'price': price
                        }
                        self.results.append(item)
                        self.collected += 1

                    print(f"    - {shop_name}: {len(spu_list)} 个菜品")
                    return

            except:
                continue


class ElemeDirectSpider(DirectFoodSpider):
    """饿了么直接爬虫"""

    def __init__(self):
        super().__init__('eleme')
        self.base_url = "https://restapi.ele.me"
        self.session.headers['Referer'] = 'https://www.ele.me/'

    def test_api(self) -> bool:
        print("测试饿了么API...")
        test_urls = [
            "https://restapi.ele.me/shopping/v3/restaurants?offset=0&limit=20",
            "https://h5.ele.me/restapi/shopping/v3/restaurants?offset=0&limit=20",
        ]

        for url in test_urls:
            print(f"尝试: {url[:50]}...")
            response = self.get(url)
            if response and response.status_code == 200:
                try:
                    data = response.json()
                    if data:
                        print("[OK] API可用!")
                        return True
                except:
                    pass

        print("[FAIL] API暂不可用")
        return False

    def crawl_shops(self, pages: int = 3) -> List[Dict]:
        print(f"\n开始爬取饿了么数据 (共{pages}页)...")

        apis = [
            "https://restapi.ele.me/shopping/v3/restaurants?offset={}&limit=20",
            "https://h5.ele.me/restapi/shopping/v3/restaurants?offset={}&limit=20",
        ]

        for page in range(pages):
            offset = page * 20

            for api_template in apis:
                url = api_template.format(offset)
                print(f"\n第{page+1}页: {url[:60]}...")

                response = self.get(url)
                if not response:
                    continue

                try:
                    data = response.json()
                    restaurants = []

                    if isinstance(data, list):
                        restaurants = data
                    elif isinstance(data, dict):
                        restaurants = data.get('items', data.get('data', []))

                    if not restaurants:
                        continue

                    print(f"  获取到 {len(restaurants)} 个店铺")

                    for rest in restaurants:
                        rest_id = rest.get('id', '')
                        rest_name = rest.get('name', '')

                        if not rest_id or not rest_name:
                            continue

                        self.crawl_shop_menu(rest_id, rest_name)

                except json.JSONDecodeError:
                    print(f"  JSON解析失败")
                except Exception as e:
                    print(f"  解析错误: {e}")

            time.sleep(1)

        return self.results

    def crawl_shop_menu(self, shop_id: str, shop_name: str):
        menu_apis = [
            f"https://restapi.ele.me/shopping/v2/menu?restaurant_id={shop_id}",
            f"https://h5.ele.me/restapi/shopping/v2/menu?restaurant_id={shop_id}",
        ]

        for url in menu_apis:
            response = self.get(url)
            if not response:
                continue

            try:
                data = response.json()
                categories = data if isinstance(data, list) else []

                if categories:
                    for category in categories[:10]:
                        foods = category.get('foods', []) if isinstance(category, dict) else []

                        for food in foods[:20]:
                            food_name = food.get('name', '')
                            sales = self.parse_number(food.get('month_sales', 0))

                            spec = food.get('specfoods', [{}])[0]
                            price = self.parse_price(spec.get('price', 0)) if isinstance(spec, dict) else 0

                            if price > 10000:
                                price = price / 100

                            item = {
                                'platform': self.platform,
                                'shop_name': shop_name,
                                'food_name': food_name,
                                'sales': sales,
                                'price': price
                            }
                            self.results.append(item)
                            self.collected += 1

                    total_foods = sum(len(c.get('foods', []) if isinstance(c, dict) else []) for c in categories)
                    print(f"    - {shop_name}: {total_foods} 个菜品")
                    return

            except:
                continue


def main():
    print("="*60)
    print("外卖数据爬虫 - 自动运行版")
    print("="*60)

    print("\n自动运行美团外卖 (3页)")
    print("="*60)

    spider = MeituanDirectSpider()

    if not spider.test_api():
        print("\n美团API暂不可用，尝试饿了么...")

        spider2 = ElemeDirectSpider()
        if not spider2.test_api():
            print("\n所有API暂不可用，可能原因:")
            print("1. 平台API需要登录态")
            print("2. 网络连接问题")
            print("3. API地址已变更")
            return

        print("\n饿了么API可用，开始爬取...")
        spider2.crawl_shops(pages=3)
        if spider2.results:
            spider2.save_results()
    else:
        print("\n开始爬取...")
        spider.crawl_shops(pages=3)
        if spider.results:
            spider.save_results()

    print("\n" + "="*60)
    print("完成!")
    print("="*60)


if __name__ == "__main__":
    main()
