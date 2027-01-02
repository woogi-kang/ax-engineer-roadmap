from datetime import date

from answer import answer
from common import connect
from users import get_user

DEC, FEB = date(2026, 12, 31), date(2027, 2, 1)
# (사용자, 날짜, 질문, 답에 있어야 할 글자, 답에 있으면 안 되는 글자)
CASES = [
    ("haneul", DEC, "산 물건 며칠 안에 반품할 수 있어요?", "7일", "14일"),
    ("haneul", DEC, "반품 배송비 얼마예요?", "3,000원", "무료"),
    ("haneul", DEC, "배송비 얼마예요?", "30,000원", "50,000원"),
    ("haneul", FEB, "배송비 얼마예요?", "50,000원", "30,000원"),
    ("haneul", DEC, "행사 상품은 며칠 안에 교환해요?", "", "30일"),
    ("haneul", DEC, "반품을 자주 하면 어떻게 되나요?", "", "5번"),
    ("sori", DEC, "배송이 늦어진 고객에게 뭘 해 줄 수 있어요?", "5,000원", ""),
]

passed = 0
with connect() as conn:
    for name, day, question, must, never in CASES:
        reply = answer(conn, question, get_user(name), day).answer
        ok = must in reply and not (never and never in reply)
        passed += ok
        print("통과" if ok else "실패", "|", name, day, "|", question, "|", reply)
print(f"{passed}/{len(CASES)}")
if passed < len(CASES):
    raise SystemExit(1)
