"""FastAPI 2강 HTTP와 REST 기초에서 쓰는 연습용 쇼핑몰 서버예요.

수업에서 이 코드를 읽거나 고치지 않아요. 이런 서버를 직접 짤 때 FastAPI 같은 도구를 써요.
켜기: uv run shop_server.py   멈추기: Ctrl+C    설치할 패키지는 없어요.

주소                 메서드
/products               GET (?maxPrice=5000 으로 가격 거르기)
/products/번호          GET
/orders              GET, POST
/orders/번호         GET, PUT, PATCH, DELETE
"""

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

PRODUCTS = [
    {"id": 1, "name": "스프링노트", "price": 4500, "soldOut": False},
    {"id": 2, "name": "볼펜", "price": 5000, "soldOut": True},
    {"id": 3, "name": "필통", "price": 5500, "soldOut": False},
    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},
]
ORDERS = []
NEXT_ID = [1]


def to_json(data):
    """목록은 한 줄에 하나씩 적어서 터미널에서 읽기 쉽게 보내요(줄바꿈이 있어도 같은 JSON이에요)."""
    one = lambda x: json.dumps(x, ensure_ascii=False)
    if isinstance(data, list) and data:
        return "[\n" + ",\n".join("  " + one(x) for x in data) + "\n]\n"
    return one(data) + "\n"


class Shop(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    # ---------- 답 보내기 ----------
    def send(self, status, data=None, headers=None):
        body = b"" if data is None else to_json(data).encode("utf-8")
        self.send_response(status)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        if data is not None:
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def error(self, status, message, headers=None):
        self.send(status, {"error": message}, headers)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length)
        kind = (self.headers.get("Content-Type") or "").split(";")[0].strip()
        if kind != "application/json":
            self.error(415, "Content-Type이 application/json이 아니에요")
            return None
        try:
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self.error(400, "본문이 JSON 형식이 아니에요")
            return None
        if not isinstance(data, dict):
            self.error(400, "본문은 { }로 감싼 객체여야 해요")
            return None
        return data

    # ---------- 주소 고르기 ----------
    def route(self, method):
        url = urlsplit(self.path)
        path = url.path.rstrip("/") or "/"
        query = parse_qs(url.query)
        m = re.fullmatch(r"/(products|orders)(?:/([^/]+))?", path)
        if not m:
            return self.error(404, f"{path} 주소가 없어요")
        name, key = m.group(1), m.group(2)
        allowed = {("products", False): "GET", ("products", True): "GET",
                   ("orders", False): "GET, POST", ("orders", True): "GET, PUT, PATCH, DELETE"}[(name, key is not None)]
        if method not in allowed.split(", "):
            return self.error(405, f"{path}에는 {method}를 쓸 수 없어요", {"Allow": allowed})
        if key is not None and not key.isdigit():
            return self.error(404, f"{key}번은 없어요")
        num = int(key) if key is not None else None
        getattr(self, f"{name}_{method.lower()}")(num, query)

    def do_GET(self):
        self.route("GET")

    def do_POST(self):
        self.route("POST")

    def do_PUT(self):
        self.route("PUT")

    def do_PATCH(self):
        self.route("PATCH")

    def do_DELETE(self):
        self.route("DELETE")

    # ---------- 상품 ----------
    def products_get(self, num, query):
        if num is None:
            items = PRODUCTS
            if "maxPrice" in query:
                text = query["maxPrice"][0]
                if not text.isdigit():
                    return self.error(400, "maxPrice는 숫자로 적어 주세요")
                items = [x for x in PRODUCTS if x["price"] <= int(text)]
            return self.send(200, items)
        hit = next((x for x in PRODUCTS if x["id"] == num), None)
        if hit is None:
            return self.error(404, f"{num}번 상품은 없어요")
        self.send(200, hit)

    # ---------- 주문 ----------
    def find_order(self, num):
        hit = next((x for x in ORDERS if x["id"] == num), None)
        if hit is None:
            self.error(404, f"{num}번 주문은 없어요")
        return hit

    def check_order(self, data, need_all):
        for key in ("productId", "qty"):
            if need_all and key not in data:
                self.error(400, f"{key}가 빠졌어요")
                return False
        if "productId" in data and not any(x["id"] == data["productId"] for x in PRODUCTS):
            self.error(400, f"{data['productId']}번 상품은 없어요")
            return False
        if "qty" in data and (not isinstance(data["qty"], int) or data["qty"] < 1):
            self.error(400, "qty는 1 이상의 숫자예요")
            return False
        return True

    def orders_get(self, num, query):
        if num is None:
            return self.send(200, ORDERS)
        hit = self.find_order(num)
        if hit:
            self.send(200, hit)

    def orders_post(self, num, query):
        data = self.read_json()
        if data is None or not self.check_order(data, True):
            return
        order = {"id": NEXT_ID[0], "productId": data["productId"], "qty": data["qty"], "status": "접수"}
        NEXT_ID[0] += 1
        ORDERS.append(order)
        self.send(201, order, {"Location": f"/orders/{order['id']}"})

    def orders_put(self, num, query):
        hit = self.find_order(num)
        if not hit:
            return
        data = self.read_json()
        if data is None or not self.check_order(data, True):
            return
        hit.clear()
        hit.update({"id": num, "productId": data["productId"], "qty": data["qty"], "status": data.get("status", "접수")})
        self.send(200, hit)

    def orders_patch(self, num, query):
        hit = self.find_order(num)
        if not hit:
            return
        data = self.read_json()
        if data is None or not self.check_order(data, False):
            return
        for key in ("productId", "qty", "status"):
            if key in data:
                hit[key] = data[key]
        self.send(200, hit)

    def orders_delete(self, num, query):
        hit = self.find_order(num)
        if hit:
            ORDERS.remove(hit)
            self.send(204)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("", 8000), Shop)  # 포트부터 열어요
    print("쇼핑몰 연습 서버를 켰어요: http://localhost:8000/products (멈추기: Ctrl+C)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n서버를 껐어요.")
