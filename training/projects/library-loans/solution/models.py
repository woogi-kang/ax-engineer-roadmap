class Book:
    def __init__(self, book_id, title, author, genre, copies=1):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.genre = genre
        self._copies = copies   # 가진 권수
        self._out = 0           # 지금 빌려 간 권수
        self.count = 0          # 지금까지 빌려 간 횟수

    @property
    def left(self):
        return self._copies - self._out

    def lend(self):
        if self.left == 0:
            return False
        self._out += 1
        self.count += 1
        return True

    def take_back(self):
        self._out -= 1

    def __str__(self):
        return f"[{self.book_id}] {self.title} ({self.author}) 남은 {self.left}권"

    def __repr__(self):
        return f"Book('{self.book_id}', '{self.title}')"


class Member:
    def __init__(self, name):
        self.name = name
        self.borrowed = []   # 지금 빌린 책 번호
        self.read = set()    # 한 번이라도 빌린 책 번호
        self.count = 0       # 지금까지 빌린 횟수

    def borrow(self, book):
        if book.book_id in self.borrowed:
            print(f"{self.name} 님은 이미 「{book.title}」을(를) 빌렸어요")
            return
        if len(self.borrowed) >= 3:
            print(f"{self.name} 님은 3권까지만 빌릴 수 있어요")
            return
        if not book.lend():
            print(f"「{book.title}」은(는) 남은 책이 없어요")
            return
        self.borrowed.append(book.book_id)
        self.read.add(book.book_id)
        self.count += 1
        print(f"{self.name} 님이 「{book.title}」을(를) 빌렸어요")

    def give_back(self, book):
        if book.book_id not in self.borrowed:
            print(f"{self.name} 님은 「{book.title}」을(를) 빌리지 않았어요")
            return
        self.borrowed.remove(book.book_id)
        book.take_back()
        print(f"{self.name} 님이 「{book.title}」을(를) 돌려줬어요")

    def __str__(self):
        return f"{self.name} (빌린 책 {len(self.borrowed)}권)"

    def __repr__(self):
        return f"Member('{self.name}')"


if __name__ == "__main__":
    b = Book("T01", "시험용 책", "아무개", "소설")
    m = Member("시험")
    m.borrow(b)
    print(b)
    print(m)
