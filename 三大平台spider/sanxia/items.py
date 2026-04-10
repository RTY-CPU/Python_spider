import scrapy


class FoodItem(scrapy.Item):
    """外卖数据Item"""
    platform = scrapy.Field()  # 平台名称
    shop_name = scrapy.Field()  # 店铺名称
    food_name = scrapy.Field()  # 外卖名称
    sales = scrapy.Field()  # 销量
    price = scrapy.Field()  # 售价
