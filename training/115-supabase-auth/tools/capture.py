"""브라우저 없이 115강 실제 출력을 모아요.

미리 할 일: 로컬 Supabase와 next-cafe 개발 서버를 켜 두고, orders 표를 비워 둬요.
    BASE=http://localhost:3000 python3 -I capture.py out/run.json
테스트 계정은 로컬 스택에만 있는 예시 주소(a@example.com, b@example.com)예요.
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nojs import Session, text_of  # noqa: E402

BASE = os.environ["BASE"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "out/run.json"
res = {}


def red(body):
    """폼 아래 빨간 글자(오류 메시지)를 찾아요."""
    m = re.findall(r'<p class="font-bold text-red-700">(.*?)</p>', body)
    return m


def nav(body):
    m = re.search(r"<nav.*?</nav>", body, flags=re.S)
    return text_of(m.group(0)) if m else ""


def main_text(body):
    m = re.search(r"<main.*?</main>", body, flags=re.S)
    return text_of(m.group(0)) if m else ""


def step(name, r, s=None):
    st, h, b = r
    res[name] = {
        "status": st,
        "location": h.get("location") or h.get("Location"),
        "set_cookie": [c.split("=")[0] for c in h.get("Set-Cookie", "").split(", sb-") if c] if h.get("Set-Cookie") else [],
        "red": red(b),
        "nav": nav(b),
        "main": main_text(b),
        "cookies": s.cookie_names() if s else [],
    }
    print(name, json.dumps(res[name], ensure_ascii=False))


anon = Session(BASE)
step("anon_orders", anon.get("/orders"), anon)
step("anon_menu", anon.get("/menu"), anon)
step("wrong_login", anon.submit("/login", "로그인", email="a@example.com", password="secret123"), anon)
step("short_pw", anon.submit("/login", "가입하기", email="a@example.com", password="12345"), anon)

a = Session(BASE)
step("signup_a", a.submit("/login", "가입하기", email="a@example.com", password="secret123"), a)
step("a_orders_empty", a.get("/orders"), a)
step("a_add", a.submit("/orders", "주문 넣기", menu_id="1", qty="2"), a)
step("a_orders", a.get("/orders"), a)
step("a_add_zero", a.submit("/orders", "주문 넣기", menu_id="1", qty="0"), a)

b = Session(BASE)
step("signup_dup", b.submit("/login", "가입하기", email="a@example.com", password="other123"), b)
step("signup_b", b.submit("/login", "가입하기", email="b@example.com", password="secret456"), b)
step("b_add", b.submit("/orders", "주문 넣기", menu_id="3", qty="1"), b)
step("b_orders", b.get("/orders"), b)

step("a_menu_header", a.get("/menu"), a)
step("a_signout", a.submit("/menu", "로그아웃"), a)
step("a_after_signout_orders", a.get("/orders"), a)
step("a_signin_again", a.submit("/login", "로그인", email="a@example.com", password="secret123"), a)
step("a_orders_again", a.get("/orders"), a)

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
