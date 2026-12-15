import sys, re, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nojs import Session
red = lambda b: re.findall(r'<p class="font-bold text-red-700">(.*?)</p>', b)
for i, mail in enumerate(["c2@example.com", "d2@example.com", "e2@example.com", "f2@example.com"]):
    s = Session(os.environ["BASE"])
    st, h, b = s.submit("/login", "가입하기", email=mail, password="secret789")
    print("signup", mail, st, h.get("location"), red(b))
s = Session(os.environ["BASE"])
st, h, b = s.submit("/login", "로그인", email="c2@example.com", password="secret789")
print("signin_unconfirmed", st, h.get("location"), red(b))
