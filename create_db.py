"""生成 E-Commerce IntelAgent 演示用 SQLite 数据库 ecommerce.db。"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "ecommerce.db"

# 爆款商品（高销量）
HOT_PRODUCTS = [
    {"product_id": "P001", "product_name": "小米Redmi Buds 5 无线蓝牙耳机", "price": 199.0},
    {"product_id": "P002", "product_name": "华为MatePad 11.5 平板电脑", "price": 2299.0},
    {"product_id": "P003", "product_name": "三只松鼠坚果大礼包 1500g", "price": 89.9},
    {"product_id": "P004", "product_name": "蕉下冰丝防晒衣 男女同款", "price": 159.0},
    {"product_id": "P005", "product_name": "戴森V12 Detect Slim 吸尘器", "price": 3990.0},
]

# 鞋底脱胶问题商品
SOLE_DEFECT_PRODUCT = {
    "product_id": "P101",
    "product_name": "回力经典帆布鞋 男女休闲板鞋",
    "price": 79.0,
}

# 物流慢问题商品
SLOW_LOGISTICS_PRODUCT = {
    "product_id": "P102",
    "product_name": "北欧实木书桌 简约家用电脑桌",
    "price": 458.0,
}

OTHER_PRODUCTS = [
    {"product_id": "P006", "product_name": "美的电饭煲 4L 智能预约", "price": 299.0},
    {"product_id": "P007", "product_name": "李宁运动T恤 速干透气", "price": 129.0},
    {"product_id": "P008", "product_name": "雅诗兰黛小棕瓶精华 30ml", "price": 680.0},
]

POSITIVE_REVIEWS = [
    "收到货第一时间就拆开了，包装很严实，没有任何破损。产品质量超出预期，做工精细，材质手感很好，和图片描述完全一致。已经推荐给身边的朋友了，下次还会回购！",
    "用了快一个月了，体验非常棒！性价比很高，功能齐全，操作简单易懂。客服态度也很好，有问必答。物流速度也快，整体购物体验满分，五星好评！",
    "这款真的是爆款实至名归，销量高是有道理的。颜色正、尺码准，穿着/用着都很舒服。细节处理到位，没有线头毛刺之类的小问题。家人看了都说好，准备再拍一件。",
    "双十一活动价入手的，比平时便宜了不少，非常划算。实物比直播间展示的还要好看，质感在线。安装/使用都很方便，说明书写得很清楚。满意的一次购物！",
    "回购第三次了，品质一直很稳定。每次发货都很快，快递小哥也很负责。产品耐用性好，用了这么久还跟新的一样。强烈推荐给犹豫的买家，闭眼入不会错。",
]

SOLE_DEFECT_REVIEWS = [
    {
        "rating": 1,
        "review_text": "穿了不到两周，鞋底就开始脱胶了！走路的时候咯吱咯吱响，昨天出门鞋底直接掉了一半，太尴尬了。找客服说要寄回检测，来回运费还得自己掏，79块钱的鞋折腾一圈不值当。质量太差了，完全对不起这个牌子，强烈不推荐！",
    },
    {
        "rating": 2,
        "review_text": "本来冲着老品牌买的，结果质量让人失望。收到时看着还行，正常穿了一星期，左右两只鞋的鞋底边缘都开胶了。胶水痕迹很明显，像是出厂就没粘牢。联系售后只肯补发胶水让我自己粘，这算什么解决方案？鞋底脱胶是硬伤，希望厂家重视品控。",
    },
    {
        "rating": 1,
        "review_text": "给男朋友买的，他穿去跑步第三次鞋底就翘起来了，脱胶脱得惨不忍睹。这哪是帆布鞋，简直是一次性用品。评论里不止我一个人遇到这个问题，看来不是偶发事件。已申请退货，大家擦亮眼睛别踩坑。",
    },
]

SLOW_LOGISTICS_REVIEWS = [
    {
        "rating": 2,
        "review_text": "桌子本身款式还可以，但物流真的太慢了！下单后显示三天发货，结果等了一星期才出库。快递在中转站又卡了五天，前前后后半个月才送到。急着搬家要用书桌，差点耽误事。商品还行，但这物流体验直接拉低整体评分。",
    },
    {
        "rating": 1,
        "review_text": "买的时候页面写着'预计3-5天送达'，实际等了22天才收到货，中间物流信息好几天不更新，问客服就只会说'帮您催促'。桌子到了还有一处磕碰，包装也破了个洞。大件商品物流慢我能理解，但慢成这样真的说不过去。",
    },
    {
        "rating": 3,
        "review_text": "产品质量中规中矩，组装说明清楚，花了两个小时装好了。但是必须吐槽物流：下单到收货整整18天，比去家具城买还慢。中间物流显示'派送中'停了四天不动，打电话催了两次才送来。如果急用的话建议换别家，物流是硬伤。",
    },
]

HOT_PRODUCT_REVIEWS = [
    {
        "rating": 5,
        "review_text": "不愧是全网爆款，销量第一是有原因的！音质清晰，降噪效果不错，续航也完全够用。佩戴舒适，长时间戴耳朵也不疼。这个价位能买到这品质，真的太香了，已经安利给整个办公室。",
    },
    {
        "rating": 5,
        "review_text": "平板用起来非常流畅，屏幕色彩艳丽，看网课追剧都很爽。电池耐用，充一次能用一整天。包装完好，物流也快，两天就到了。华为品质值得信赖，学生党办公族都合适！",
    },
]


def random_order_date() -> str:
    start = datetime(2024, 1, 1)
    end = datetime(2025, 5, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")


def build_orders() -> list[tuple]:
    orders: list[tuple] = []
    order_id = 1

    # 爆款：每个生成 3-5 条订单
    for product in HOT_PRODUCTS:
        for _ in range(random.randint(3, 5)):
            orders.append(
                (
                    order_id,
                    product["product_id"],
                    product["product_name"],
                    product["price"],
                    random.randint(1, 3),
                    random_order_date(),
                )
            )
            order_id += 1

    # 鞋底脱胶商品：少量订单
    for _ in range(2):
        orders.append(
            (
                order_id,
                SOLE_DEFECT_PRODUCT["product_id"],
                SOLE_DEFECT_PRODUCT["product_name"],
                SOLE_DEFECT_PRODUCT["price"],
                random.randint(1, 2),
                random_order_date(),
            )
        )
        order_id += 1

    # 物流慢商品：少量订单
    for _ in range(2):
        orders.append(
            (
                order_id,
                SLOW_LOGISTICS_PRODUCT["product_id"],
                SLOW_LOGISTICS_PRODUCT["product_name"],
                SLOW_LOGISTICS_PRODUCT["price"],
                1,
                random_order_date(),
            )
        )
        order_id += 1

    # 其他商品补充到约 50 条
    while len(orders) < 50:
        product = random.choice(OTHER_PRODUCTS)
        orders.append(
            (
                order_id,
                product["product_id"],
                product["product_name"],
                product["price"],
                random.randint(1, 2),
                random_order_date(),
            )
        )
        order_id += 1

    return orders[:50]


def build_reviews() -> list[tuple]:
    reviews: list[tuple] = []
    review_id = 1

    # 爆款好评
    for product in HOT_PRODUCTS[:2]:
        template = random.choice(HOT_PRODUCT_REVIEWS)
        reviews.append(
            (
                review_id,
                product["product_id"],
                product["product_name"],
                template["rating"],
                template["review_text"],
            )
        )
        review_id += 1

    for product in HOT_PRODUCTS:
        reviews.append(
            (
                review_id,
                product["product_id"],
                product["product_name"],
                5,
                random.choice(POSITIVE_REVIEWS),
            )
        )
        review_id += 1

    # 鞋底脱胶差评
    for item in SOLE_DEFECT_REVIEWS:
        reviews.append(
            (
                review_id,
                SOLE_DEFECT_PRODUCT["product_id"],
                SOLE_DEFECT_PRODUCT["product_name"],
                item["rating"],
                item["review_text"],
            )
        )
        review_id += 1

    # 物流慢差评
    for item in SLOW_LOGISTICS_REVIEWS:
        reviews.append(
            (
                review_id,
                SLOW_LOGISTICS_PRODUCT["product_id"],
                SLOW_LOGISTICS_PRODUCT["product_name"],
                item["rating"],
                item["review_text"],
            )
        )
        review_id += 1

    # 其他商品好评/中评补充到约 50 条
    while len(reviews) < 50:
        product = random.choice(OTHER_PRODUCTS + HOT_PRODUCTS[2:])
        rating = random.choices([3, 4, 5], weights=[1, 2, 5])[0]
        reviews.append(
            (
                review_id,
                product["product_id"],
                product["product_name"],
                rating,
                random.choice(POSITIVE_REVIEWS),
            )
        )
        review_id += 1

    return reviews[:50]


def create_database() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE orders (
            order_id   INTEGER PRIMARY KEY,
            product_id TEXT    NOT NULL,
            product_name TEXT NOT NULL,
            price      REAL    NOT NULL,
            quantity   INTEGER NOT NULL,
            order_date TEXT    NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE reviews (
            review_id    INTEGER PRIMARY KEY,
            product_id   TEXT    NOT NULL,
            product_name TEXT    NOT NULL,
            rating       INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
            review_text  TEXT    NOT NULL
        )
        """
    )

    orders = build_orders()
    reviews = build_reviews()

    cursor.executemany(
        """
        INSERT INTO orders (order_id, product_id, product_name, price, quantity, order_date)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        orders,
    )

    cursor.executemany(
        """
        INSERT INTO reviews (review_id, product_id, product_name, rating, review_text)
        VALUES (?, ?, ?, ?, ?)
        """,
        reviews,
    )

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM orders")
    order_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM reviews")
    review_count = cursor.fetchone()[0]

    conn.close()

    print(f"数据库已创建: {DB_PATH.resolve()}")
    print(f"  orders  表: {order_count} 条记录")
    print(f"  reviews 表: {review_count} 条记录")


if __name__ == "__main__":
    random.seed(42)
    create_database()
