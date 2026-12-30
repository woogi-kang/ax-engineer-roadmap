"""이 챕터의 실습 셀이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

브라우저 안 파이썬에서는 서버를 실행할 수 없어요. 그래서 숨은 셀에 shop_server.py의 처리 코드를 그대로 넣고,
send()가 요청 내용을 그 코드에 바로 넘긴 뒤 응답을 출력해요.
curl처럼 본문 길이(Content-Length)는 자동으로 붙이고, 요청 하나만 처리하도록 Connection: close를 추가해요. shop_server.py를 고치면 이 스크립트를 다시 돌려요.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

SERVER = (HERE.parent / "shop_server.py").read_text(encoding="utf-8")
SERVER = SERVER[SERVER.index("import json"):SERVER.index('if __name__ == "__main__":')].rstrip("\n")
SEND = '''


import io


class _Wire:
    """소켓 대신 요청 내용을 읽게 해 주고, 서버가 보낸 응답을 모아요."""

    def __init__(self, raw):
        self.raw, self.out = io.BytesIO(raw), b""

    def makefile(self, *a):
        return self.raw

    def sendall(self, b):
        self.out += bytes(b)


class _Quiet(Shop):
    def log_message(self, *a):
        pass


def send(text):
    head, _, body = text.strip("\\n").partition("\\n\\n")
    lines, body = head.split("\\n"), body.encode("utf-8")
    if body and not any(x.lower().startswith("content-length:") for x in lines):
        lines.append(f"Content-Length: {len(body)}")
    lines.append("Connection: close")
    wire = _Wire("\\r\\n".join(lines).encode("utf-8") + b"\\r\\n\\r\\n" + body)
    _Quiet(wire, ("127.0.0.1", 0), None)
    top, _, rest = wire.out.decode("utf-8").partition("\\r\\n\\r\\n")
    print("\\n".join(x for x in top.split("\\r\\n") if not x.startswith(("Date:", "Server:"))))
    if rest:
        print()
        print(rest.rstrip("\\n"))
    print()
'''
P2, P3, P5, P8, P9 = "2 · 요청과 응답 읽기", "3 · 메서드로 작업 구분하기", "5 · 헤더와 쿼리", "8 · 자주 나는 오류", "9 · 실제 상황"
JSON_H = "Content-Type: application/json\n"
C = [{"id": "s0", "chain": "s", "page": 9, "part": P2, "title": "준비", "code": SERVER + SEND.rstrip("\n"), "hidden": True}]


def reset(id, more=""):
    C.append({"id": id, "chain": "s", "page": 9, "part": P2, "title": "준비", "code": "ORDERS.clear()\nNEXT_ID[0] = 1" + more, "hidden": True})


def req(first, headers="", body=""):
    return f'send("""\n{first} HTTP/1.1\n{headers}' + (f"\n{body}\n" if body else "") + '""")'


def cell(id, page, part, title, code, **kw):
    C.append({"id": id, "chain": "s", "page": page, "part": part, "title": title, "code": code, **kw})


cell("r1", 9, P2, "필통 정보 조회하기", req("GET /product/3", "Host: localhost:8000\n"),
     fix=req("GET /products/3", "Host: localhost:8000\n"),
     wrong=[req("GET /products?3", "Host: localhost:8000\n"), req("POST /products/3", "Host: localhost:8000\n")],
     hint="시작 줄의 주소를 고쳐서 200 OK와 필통 정보를 받아 보세요. 브라우저에서는 서버를 실행할 수 없어서, curl이 보내는 요청 내용을 shop_server.py의 처리 코드에 바로 넘겨요. 응답의 Date와 Server 줄은 생략했어요.")

ORDER = '{"productId": 3, "qty": 2}'
cell("r2", 11, P3, "필통 2개 주문 만들기", req("GET /orders", JSON_H, ORDER), fix=req("POST /orders", JSON_H, ORDER),
     wrong=[req("PUT /orders", JSON_H, ORDER), req("POST /orders", JSON_H, ORDER).replace("\n\n", "\n")],
     hint="시작 줄의 메서드를 바꿔서 201 Created와 새 주문의 주소를 받아 보세요. 성공하면 본문 앞의 빈 줄을 지우고 다시 보내 응답이 어떻게 달라지는지도 확인해 보세요.")

reset("s1", '\nORDERS.append({"id": 1, "productId": 1, "qty": 2, "status": "접수"})\nNEXT_ID[0] = 2')
DONE = '{"status": "완료"}'
cell("r3", 12, P3, "1번 주문의 상태만 완료로 바꾸기", req("PUT /orders/1", JSON_H, DONE), fix=req("PATCH /orders/1", JSON_H, DONE),
     wrong=[req("POST /orders/1", JSON_H, DONE), req("PATCH /orders", JSON_H, DONE)],
     hint="1번 주문은 스프링노트 2개이고 접수 상태예요. 본문은 그대로 두고, 상품과 수량은 유지하면서 상태만 완료로 바뀌도록 시작 줄을 고쳐 보세요.")

reset("s2")
SCISSORS = '{"productId": 4, "qty": 1}'
cell("r4", 18, P5, "본문의 형식을 헤더에 적기", req("POST /orders", "Host: localhost:8000\n", SCISSORS),
     fix=req("POST /orders", "Host: localhost:8000\n" + JSON_H, SCISSORS),
     wrong=[req("POST /orders", "Host: localhost:8000\nAccept: application/json\n", SCISSORS),
            req("POST /orders", "Host: localhost:8000\nContent-Type: text/plain\n", SCISSORS)],
     hint="헤더 한 줄을 추가해서 415 대신 201 Created를 받아 보세요.")

cell("r5", 20, P5, "4800원 이하 상품만 조회하기", req("GET /products?price=4800"), fix=req("GET /products?maxPrice=4800"),
     wrong=[req("GET /products?maxPrice=4,800"), req("GET /products/maxPrice=4800")],
     hint="연습 서버는 모르는 쿼리 이름을 무시해서 지금은 상품 네 개가 모두 와요. 쿼리를 고쳐서 스프링노트와 가위만 받아 보세요.")

reset("s3")
BAD = '{"productId": 1, \'qty\': "2",}'
cell("r6", 26, P8, "본문의 JSON 고치기", req("POST /orders", JSON_H, BAD), fix=req("POST /orders", JSON_H, '{"productId": 1, "qty": 2}'),
     wrong=[req("POST /orders", JSON_H, '{"productId": 1, "qty": "2"}'), req("POST /orders", JSON_H, '{"productId": 1, "qty": 2,}')],
     hint="본문에 틀린 곳이 세 군데 있어요. 하나씩 고칠 때마다 응답에 적힌 오류 이유를 읽고, 201 Created가 올 때까지 고쳐 보세요.")

reset("s4")
cell("r7", 32, P9, "같은 POST를 두 번 보내고 주문 목록 확인하기", 'order = """\nPOST /orders HTTP/1.1\n' + JSON_H + '\n{"productId": 1, "qty": 2}\n"""\nsend(order)\nsend(order)\nsend("GET /orders HTTP/1.1")')

build(HERE, "shop_server.py의 처리 코드에 요청 내용을 넘겨 실제 파이썬(CPython 3.14)으로 받은 응답이에요. Date와 Server 줄은 생략했어요.", C)
