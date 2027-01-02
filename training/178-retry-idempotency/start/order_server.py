"""재시도와 중복 방지 강의에서 쓰는 주문 서버예요. 이 파일은 읽거나 고치지 않아도 돼요.

주문을 저장하는 방법은 save.py에 있고, 수업에서는 save.py를 고쳐요.

켜기  uv run order_server.py            바로 응답해요
      uv run order_server.py slow 1     처음 1번은 저장한 뒤 3초 늦게 응답해요
      uv run order_server.py busy 2     처음 2번은 저장하지 않고 503으로 응답해요
멈추기  Ctrl+C
"""

import json
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg

from save import save_order

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"
PRODUCTS = {1: "스프링노트", 2: "볼펜", 3: "필통", 4: "가위"}
MODE = sys.argv[1] if len(sys.argv) > 1 else ""
LEFT = [int(sys.argv[2]) if len(sys.argv) > 2 else 0]
LOCK = threading.Lock()


def take(mode):
    """slow나 busy로 켰고 아직 횟수가 남았으면 하나 쓰고 True를 반환해요."""
    with LOCK:
        if MODE != mode or LEFT[0] <= 0:
            return False
        LEFT[0] -= 1
        return True


def problem(order):
    """주문에 잘못이 있으면 이유를, 없으면 None을 반환해요."""
    if not isinstance(order, dict):
        return "본문은 { }로 감싼 객체여야 해요"
    for name in ("productId", "qty"):
        if name not in order:
            return f"{name}가 빠졌어요"
    if order["productId"] not in PRODUCTS:
        return f"{order['productId']}번 상품은 없어요"
    if not isinstance(order["qty"], int) or order["qty"] < 1:
        return "qty는 1 이상의 숫자예요"
    return None


class Orders(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, data, headers=None):
        body = (json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def client_left(self):
        """응답을 기다리던 클라이언트가 연결을 끊었으면 True를 반환해요."""
        self.connection.settimeout(0.05)
        try:
            return self.connection.recv(1, socket.MSG_PEEK) == b""
        except TimeoutError:
            return False
        except OSError:
            return True
        finally:
            self.connection.settimeout(None)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path.rstrip("/") != "/orders":
            return self.reply(404, {"error": f"{self.path} 주소가 없어요"})
        if take("busy"):
            say("503 지금은 바빠서 저장하지 않았어요")
            return self.reply(503, {"error": "지금은 바빠요"}, {"Retry-After": "1"})
        try:
            order = json.loads(raw.decode("utf-8"))
        except ValueError:
            return self.reply(400, {"error": "본문이 JSON 형식이 아니에요"})
        wrong = problem(order)
        if wrong:
            say(f"400 {wrong}")
            return self.reply(400, {"error": wrong})
        key = (self.headers.get("Idempotency-Key") or "").strip().strip('"')
        try:
            with psycopg.connect(DSN) as conn:
                status, data = save_order(conn, key, order["productId"], order["qty"])
        except psycopg.Error as e:
            say(f"500 {type(e).__name__}: {str(e).splitlines()[0]}")
            return self.reply(500, {"error": "저장하다가 오류가 났어요"})
        say(f"{status} {json.dumps(data, ensure_ascii=False)}")
        if take("slow"):
            time.sleep(3)
            if self.client_left():
                return say("    3초 뒤에 응답하려고 보니 클라이언트가 이미 연결을 끊었어요")
        self.reply(status, data)

    def do_GET(self):
        self.reply(405, {"error": "이 서버는 POST /orders만 받아요"}, {"Allow": "POST"})


def say(text):
    print(text, flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("", 8000), Orders)
    say("주문 서버를 켰어요: http://localhost:8000/orders (멈추기: Ctrl+C)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        say("\n서버를 껐어요.")
