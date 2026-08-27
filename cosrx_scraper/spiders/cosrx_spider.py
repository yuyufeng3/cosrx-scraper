import scrapy
from cosrx_scraper.items import CosrxScraperItem
from lxml import etree

class CosrxSpider(scrapy.Spider):
    name = 'cosrx'
    allowed_domains = ['cosrx.com']
    start_urls = ['https://www.cosrx.com/collections/all']

    def parse(self, response):
        # scrapy接受xpath语法，所以不需要下面这行代码
        # xml = etree.HTML(response)

        # 要对 ctrl+U里的html 进行提取 element里面的html是经过修饰的和response返回的不一样
        # 末尾要加上.getall() 因为Scrapy 的 xpath() 方法：默认返回选择器对象列表（SelectorList）如 <Selector xpath='//a/text()' data='眼贴'> 这样的对象，不是字符串！
        titles = response.xpath('//div[@class="product-block"]//a[@class="product-link"]/div[@class="product-block__title"]/text()').getall()
        prices = response.xpath('//div[@class="product-block"]//div[@class="product-price-data"]/span[contains(@class,"product-price__item product-price__amount")]/text()').getall()
        # 尽量有 代码块 意识，每个商品的标题，价格，图片都在每个代码块
        # 所以xpath语法尽量开头加上代码块开头里的某个class属性，防止出现乱序，以及数量不对等问题
        pics = response.xpath('//div[@class="product-block"]//div[contains(@class, "rimage-wrapper")]/noscript/img[contains(@class, "rimage__image")]/@src').getall()

        for title,price,pic in zip(titles,prices,pics):
            item = CosrxScraperItem()
            item['name'] = title.strip() if title else None
            item['price'] = price.replace('$', '').strip() if price else None
            item['image_url'] = pic.strip() if pic else None

            # 只要商品名称不为空，就交出去
            if item['name']:
                yield item

        #  如果没找到上面那把钥匙（'page'），就返回这个数字 1 作为结果。
        current_page = response.meta.get('page', 1)

        next_page = current_page + 1
        # 如果抓取到数据（商品名称），并且页面不超过5
        if titles and next_page <= 5:
            next_url = f'https://www.cosrx.com/collections/all?page={next_page}'
            # callback=：指定当请求成功返回数据（HTML）时，由哪个函数来处理。
            yield scrapy.Request(url=next_url,callback=self.parse,meta={'page': next_page})