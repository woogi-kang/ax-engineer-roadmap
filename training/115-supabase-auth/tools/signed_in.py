import sys, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nojs import Session, text_of
import re
s = Session(os.environ["BASE"])
r = s.submit("/login", "로그인", email="a@example.com", password="secret123")
print("login", r[0], r[1].get("location"))
for path in ["/menu", "/orders"]:
    st, h, b = s.get(path)
    print("GET", path, st)
st, h, b = s.submit("/orders", "주문 넣기", menu_id="4", qty="1")
print("add", st, re.findall(r'<p class="font-bold text-red-700">(.*?)</p>', b))
