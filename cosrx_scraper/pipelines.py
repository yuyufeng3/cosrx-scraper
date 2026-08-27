# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter

import pymysql

class CosrxScraperPipeline:
    def open_spider(self, spider):
        # 爬虫启动时，连接数据库
        # ！！！重要：把这里的密码改成你自己的 ！！！
        self.connection = pymysql.connect(
            host='localhost',
            user='root',
            password='密码',
            database='scrapy_cosrx',
            charset='utf8mb4'
        )
        self.cursor = self.connection.cursor()
        # 如果表不存在，则创建它
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS products_scrapy (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255),
            price DECIMAL(10,2),
            image_url TEXT,
            page INT
        )
        """)
        self.connection.commit()
        print("✅ 数据库已连接，并准备就绪")

    def process_item(self, item, spider):
        # 每抓到一个商品，立即插入数据库
        sql = "INSERT INTO products_scrapy (name, price, image_url, page) VALUES (%s, %s, %s, %s)"
        try:
            self.cursor.execute(sql, (
                item.get('name'),
                item.get('price'),
                item.get('image_url'),
                item.get('page', 1)
            ))
            self.connection.commit()
        except Exception as e:
            print(f"插入数据失败: {e}")
            self.connection.rollback()
        return item

    def close_spider(self, spider):
        # 爬虫结束时，关闭数据库连接
        self.cursor.close()
        self.connection.close()
        print("✅ 数据库连接已关闭")
