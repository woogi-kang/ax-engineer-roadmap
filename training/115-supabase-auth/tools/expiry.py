import sys, re, time
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nojs import Session
s = Session(os.environ["BASE"])
st, h, b = s.submit("/login", "로그인", email="a@example.com", password="secret123")
print("login", st, h.get("location"), flush=True)
def show(tag):
    st, h, b = s.get("/orders")
    m = re.search(r"<main.*?</main>", b, flags=re.S)
    main = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(0))).strip() if m else ""
    sc = h.get("Set-Cookie", "")
    print(tag, st, h.get("location"), "set-cookie:" , "sb-127-auth-token" in sc, "|", main[:60], flush=True)
show("t0")
time.sleep(35); show("t35")
time.sleep(15); show("t50")
time.sleep(15); show("t65")
