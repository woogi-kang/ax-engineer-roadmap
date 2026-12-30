from datetime import datetime, timedelta, timezone

import httpx2
import jwt
import psycopg

from cache import forget
from settings import settings

BASE = "http://localhost:8000"
PASSWORD = "shop-pass-1"


def login(client, name):
    client.post("/users", json={"name": name, "password": PASSWORD})
    res = client.post("/token", data={"username": name, "password": PASSWORD})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def old_token():
    end = datetime.now(timezone.utc) - timedelta(minutes=1)
    token = jwt.encode({"sub": "1", "exp": end}, settings.secret_key, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


def main():
    if "dbname=codes_demo" not in settings.dsn:
        raise SystemExit(".env의 DSN이 codes_demo를 가리키는지 확인해 주세요")
    conn = psycopg.connect(settings.dsn, autocommit=True)
    with open("shop.sql", encoding="utf-8") as file:
        conn.execute(file.read())
    forget("products")
    forget("login:bada")

    with httpx2.Client(base_url=BASE, timeout=20, follow_redirects=False) as client:
        customer, other, boss = login(client, "haneul"), login(client, "bada"), login(client, "boss")
        conn.execute("UPDATE users SET is_admin = true WHERE name = 'boss'")
        for product_id in (1, 1, 3):
            client.post("/orders", json={"productId": product_id}, headers=customer)
        client.patch("/orders/2", json={"status": "완료"}, headers=boss)

        def send(text, method, path, headers=customer, **body):
            res = client.request(method, path, headers=headers, **body)
            print(f"{res.status_code}  {text}")

        send("새 상품을 등록했어요", "POST", "/products", boss, json={"name": "지우개", "price": 5200})
        send("매출 보고서를 부탁받아 줄에만 적었어요", "POST", "/reports", boss)
        send("주문을 취소했고 돌려줄 내용이 없어요", "DELETE", "/orders/1")
        send("수량에 0을 적었어요", "POST", "/orders", json={"productId": 1, "qty": 0})
        send("본문에 적힌 99번 상품이 없어요", "POST", "/orders", json={"productId": 99})
        send("주소에 적힌 99번 상품이 없어요", "GET", "/products/99")
        send("고르는 사이 볼펜이 품절됐어요", "POST", "/orders", json={"productId": 2})
        send("이미 완료된 주문을 취소하려 해요", "DELETE", "/orders/2")
        send("토큰 기한이 지났어요", "GET", "/orders", old_token())
        send("고객이 상품을 지우려 해요", "DELETE", "/products/4")
        send("남의 주문 번호를 열었어요", "GET", "/orders/3", other)
        for _ in range(5):
            client.post("/token", data={"username": "bada", "password": "틀린 비밀번호"})
        form = {"username": "bada", "password": "틀린 비밀번호"}
        send("1분에 여섯 번째로 로그인해요", "POST", "/token", {}, data=form)
        forget("login:bada")
        send("/order를 /orders로 아주 옮겼어요", "POST", "/order", json={"productId": 1})


if __name__ == "__main__":
    main()
