from books import BOOKS
from models import Book, Member

# 1. 딕셔너리 리스트를 Book 객체로 바꿔 번호로 찾게 담아요
books = {d["id"]: Book(d["id"], d["title"], d["author"], d["genre"], d["copies"]) for d in BOOKS}
members = [Member("지민"), Member("서준"), Member("하윤")]
jimin, seojun, hayun = members

# 2. 오늘 있었던 대출과 반납이에요
print("== 오늘 대출 기록 ==")
jimin.borrow(books["B01"])
jimin.borrow(books["B03"])
seojun.borrow(books["B03"])      # 데미안은 1권뿐이에요
seojun.borrow(books["B01"])
hayun.borrow(books["B01"])       # 어린 왕자 2권이 모두 나갔어요
jimin.give_back(books["B03"])
seojun.borrow(books["B03"])
seojun.borrow(books["B04"])
seojun.borrow(books["B12"])      # 서준은 이미 3권이에요
hayun.borrow(books["B04"])
hayun.borrow(books["B12"])
jimin.borrow(books["B12"])
jimin.borrow(books["B01"])       # 지민은 이미 빌렸어요
hayun.give_back(books["B07"])    # 하윤은 홍길동전을 빌리지 않았어요
seojun.give_back(books["B01"])
hayun.borrow(books["B01"])
jimin.borrow(books["B08"])

# 3. 회원마다 지금 빌린 책
print()
print("== 회원 현황 ==")
for m in members:
    titles = [books[i].title for i in m.borrowed]
    print(m, titles)

# 4. 지금 빌릴 수 있는 책
print()
print("== 지금 빌릴 수 있는 책 ==")
can_borrow = [b for b in books.values() if b.left > 0]
print(f"모두 {len(can_borrow)}권이고, 그중 소설은 이래요")
for b in can_borrow:
    if b.genre == "소설":
        print(b)

# 5. 두 회원이 같이 읽은 책
print()
print("== 지민과 서준이 같이 읽은 책 ==")
both = jimin.read & seojun.read
print(sorted([books[i].title for i in both]))

# 6. 인기 순위와 가장 많이 빌린 회원
print()
print("== 인기 책 3권 ==")
ranking = sorted(books.values(), key=lambda b: (-b.count, b.title))
for rank, b in enumerate(ranking[:3], start=1):
    print(f"{rank}위 {b.title} {b.count}번")

top = max(members, key=lambda m: m.count)
print(f"가장 많이 빌린 회원: {top.name} {top.count}번")
print(ranking[:3])
