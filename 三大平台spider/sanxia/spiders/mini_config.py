"""
小程序爬虫配置
"""

# 小程序API配置 - 需要通过抓包获取真实API
MEITUAN_MINI = {
    'name': 'meituan',
    'platform': '美团外卖小程序',
    'api_base': 'https://apimobile.meituan.com',
    'shop_list_api': '/waimai-shop/poi/list',
    'menu_api': '/waimai-shop/poi/menu',
}

ELEME_MINI = {
    'name': 'eleme',
    'platform': '饿了么小程序',
    'api_base': 'https://h5.ele.me',
    'shop_list_api': '/restapi/shopping/v3/restaurants',
    'menu_api': '/restapi/shopping/v2/menu',
}

JD_MINI = {
    'name': 'jd',
    'platform': '京东到家小程序',
    'api_base': 'https://daojia.jd.com',
    'shop_list_api': '/client',
    'menu_api': '/client/goods/list',
}

# 爬虫配置
TARGET_COUNT = 3000
DOWNLOAD_DELAY = 1
