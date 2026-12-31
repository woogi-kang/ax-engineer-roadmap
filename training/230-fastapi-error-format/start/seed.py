import psycopg

from auth import password_hash
from cache import forget
from settings import settings

PASSWORD = "shop-pass-1"
TEST_DSN = settings.dsn.replace("dbname=format_demo", "dbname=format_test")


def main():
    if "dbname=format_demo" not in settings.dsn:
        raise SystemExit(".env의 DSN이 format_demo를 가리키는지 확인해 주세요")
    with open("shop.sql", encoding="utf-8") as file:
        tables = file.read()
    with psycopg.connect(TEST_DSN) as conn:
        conn.execute(tables)
    hashed = password_hash.hash(PASSWORD)
    with psycopg.connect(settings.dsn) as conn:
        conn.execute(tables)
        sql = "INSERT INTO users (name, password_hash, is_admin) VALUES (%s, %s, %s)"
        conn.execute(sql, ("haneul", hashed, False))
        conn.execute(sql, ("boss", hashed, True))
        for number in range(20):
            product_id = 1 if number % 2 == 0 else 3
            conn.execute(
                "INSERT INTO orders (product_id, user_id, qty, unit_price)"
                " SELECT id, 1, 1, price FROM products WHERE id = %s",
                (product_id,),
            )
    forget("products")
    print("상품 4개, 고객 haneul과 관리자 boss, haneul의 주문 20건을 만들었어요")


if __name__ == "__main__":
    main()
