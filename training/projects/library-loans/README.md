# 동네 도서관 대출 관리

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 파이썬 프로그래밍 | 기초 | 3시간 | 파이썬 프로그래밍 1~17강 |

<!-- /curriculum:top -->

> 책과 회원을 클래스로 만들고, 하루 동안 있었던 대출과 반납을 차례로 처리해서 회원 현황, 지금 빌릴 수 있는 책, 인기 순위를 찍어요. 파이썬 과목에서 배운 리스트와 딕셔너리, 집합, 조건문, 함수, 정렬, 컴프리헨션, 클래스, 모듈을 프로젝트 하나에서 다시 써요.

## 완성하면

`main.py`가 `books.py`의 책 12권을 `Book` 객체로 바꾸고, 회원(`Member`)이 `borrow`로 책을 빌리면 그 안에서 `Book`의 `lend()`를 불러 남은 권수를 줄여요.

![클래스 구조: Book과 Member가 들고 있는 값과 메서드, borrow가 lend를 부르는 화살표](./img/library-loans-classes.png)

**기대 결과**
- `uv run main.py`의 출력이 아래 완성 출력과 한 줄도 다르지 않아요. 모두 39줄이에요(빈 줄 4개 포함).
- 안내 문구 네 가지(이미 빌림, 3권까지만, 남은 책 없음, 빌리지 않음)가 모두 나와요. 남은 책 없음만 두 번이고 나머지는 한 번씩이에요.
- `== 지금 빌릴 수 있는 책 ==` 아래 첫 줄이 `모두 8권이고, 그중 소설은 이래요`예요.
- 인기 1위는 `어린 왕자 3번`, 마지막에서 둘째 줄은 `가장 많이 빌린 회원: 지민 4번`이에요.
- `uv run models.py`는 시험 출력 세 줄만 찍어요.

**결과물**

| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `books.py` | `library/` | 책 12권 데이터 (받아서 그대로 써요) |
| `models.py` | `library/` | `Book`, `Member` 클래스와 시험 코드 (직접 써요) |
| `main.py` | `library/` | 하루 대출과 반납 처리, 현황과 순위 출력 (받은 주석을 코드로 바꿔요) |

프로젝트 폴더에서 `uv run main.py`를 치면 이렇게 나와요. 이 출력과 한 줄도 다르지 않게 만드는 게 목표예요.

```text
== 오늘 대출 기록 ==
지민 님이 「어린 왕자」을(를) 빌렸어요
지민 님이 「데미안」을(를) 빌렸어요
「데미안」은(는) 남은 책이 없어요
서준 님이 「어린 왕자」을(를) 빌렸어요
「어린 왕자」은(는) 남은 책이 없어요
지민 님이 「데미안」을(를) 돌려줬어요
서준 님이 「데미안」을(를) 빌렸어요
서준 님이 「동물농장」을(를) 빌렸어요
서준 님은 3권까지만 빌릴 수 있어요
하윤 님이 「동물농장」을(를) 빌렸어요
하윤 님이 「하늘과 바람과 별과 시」을(를) 빌렸어요
지민 님이 「하늘과 바람과 별과 시」을(를) 빌렸어요
지민 님은 이미 「어린 왕자」을(를) 빌렸어요
하윤 님은 「홍길동전」을(를) 빌리지 않았어요
서준 님이 「어린 왕자」을(를) 돌려줬어요
하윤 님이 「어린 왕자」을(를) 빌렸어요
지민 님이 「운수 좋은 날」을(를) 빌렸어요

== 회원 현황 ==
지민 (빌린 책 3권) ['어린 왕자', '하늘과 바람과 별과 시', '운수 좋은 날']
서준 (빌린 책 2권) ['데미안', '동물농장']
하윤 (빌린 책 3권) ['동물농장', '하늘과 바람과 별과 시', '어린 왕자']

== 지금 빌릴 수 있는 책 ==
모두 8권이고, 그중 소설은 이래요
[B02] 노인과 바다 (헤밍웨이) 남은 1권
[B05] 변신 (카프카) 남은 1권
[B06] 이방인 (카뮈) 남은 1권

== 지민과 서준이 같이 읽은 책 ==
['데미안', '어린 왕자']

== 인기 책 3권 ==
1위 어린 왕자 3번
2위 데미안 2번
3위 동물농장 2번
가장 많이 빌린 회원: 지민 4번
[Book('B01', '어린 왕자'), Book('B03', '데미안'), Book('B04', '동물농장')]
```

## 준비

- 도구: [uv](../../09-python-uv)를 써요. `uv --version`이 `uv` 뒤에 버전 번호를 찍으면 돼요.
- 폴더: `uv init --no-package library`를 쳐서 프로젝트 폴더 `library`를 만들고 `cd library`로 들어가요. 파일 세 개를 모두 이 폴더에 둬요.
- [시작 파일](./starter/) 두 개를 받아 `library` 폴더에 넣어요. `uv init`이 만든 `main.py`는 받은 파일로 바꿔요.
  - [books.py](./starter/books.py): 책 12권을 딕셔너리 리스트로 적어 뒀어요. 고치지 않아요.
  - [main.py](./starter/main.py): 오늘 있었던 대출과 반납 순서를 주석으로 적어 뒀어요. 맨 위에 책 수를 세어 보는 `print(len(BOOKS), "권")` 줄이 있어요. 이 줄은 1단계 확인용이라 5단계에서 지워요.
- `input()`은 쓰지 않아요. 할 일은 모두 `main.py`에 적은 순서대로 실행돼요.

## 단계

### 1. 책 데이터를 불러와요

**목표**: `main.py`가 다른 파일인 `books.py`의 `BOOKS`를 꺼내 쓸 수 있어요.

**할 일**
1. `library` 폴더에서 받은 `main.py`를 고치지 않고 `uv run main.py`로 실행해요.
2. `main.py` 첫 줄의 `from books import BOOKS`가 `books.py`의 `BOOKS`를 꺼내 온다는 걸 읽어 둬요.

**완료 기준**
- 출력이 `12 권` 한 줄이에요.

<details><summary>힌트</summary>

`ModuleNotFoundError: No module named 'books'`가 나오면 `main.py`가 있는 폴더에 `books.py`가 없는 거예요. 파이썬은 실행한 파일이 있는 폴더에서 `books.py`를 찾아요. `library` 폴더에서 `ls`를 쳐서 두 파일이 같이 보이는지 확인해요. 안 보이면 받은 `books.py`를 옮겨 오고, `books (1).py`처럼 이름이 바뀌었으면 `books.py`로 고쳐요.

`Failed to spawn: main.py`가 나오면 지금 있는 폴더에 `main.py`가 없는 거예요. `pwd`로 위치를 확인하고 `library` 폴더로 들어가 다시 쳐요.

</details>

다시 볼 강의: [모듈과 import](../../28-python-modules), [딕셔너리](../../15-python-dict)

### 2. Book 틀을 만들어요

**목표**: 책 한 권을 `Book` 객체로 만들고, `print`와 리스트 안에서 정해진 모양으로 보여요.

**할 일**
1. `models.py` 파일을 새로 만들어요.
2. `Book` 클래스를 적어요. `Book(book_id, title, author, genre, copies)`로 만들어요.
3. 가진 권수는 `_copies`, 지금 빌려 간 권수는 `_out`, 지금까지 빌려 간 횟수는 `count`에 담아요.
4. `__str__`과 `__repr__`을 적어요. 남은 권수 자리는 3단계에서 `left`를 만든 뒤 채워요.

**꼭 지킬 것**
- 속성 이름은 `book_id`, `title`, `author`, `genre`, `_copies`, `_out`, `count` 그대로 써요. 구조는 완성하면의 클래스 그림을 봐요.
- `copies`를 안 주면 1권이에요. `_out`과 `count`는 0에서 시작해요.
- `print(book)`은 `[B01] 어린 왕자 (생텍쥐페리) 남은 2권` 모양, 리스트 안에서는 `Book('B01', '어린 왕자')` 모양이에요.

**완료 기준**
- 3단계까지 마친 뒤 `Book("B01", "어린 왕자", "생텍쥐페리", "소설", 2)`를 `print`하면 `[B01] 어린 왕자 (생텍쥐페리) 남은 2권`이에요.
- 같은 책을 리스트에 넣어 `print([book])`하면 `[Book('B01', '어린 왕자')]`예요.

<details><summary>힌트</summary>

`print`가 부르는 건 `__str__`, 리스트 안에서 보이는 건 `__repr__`이에요. 둘 다 글자를 `return`해야 해요. 남은 권수는 3단계에서 만들 `left`를 써요.

</details>

다시 볼 강의: [클래스와 객체](../../24-python-class), [객체를 글자로 보여 주기](../../25-python-str-repr)

### 3. 남은 권수와 빌려주기를 만들어요

**목표**: `Book`이 남은 권수를 스스로 계산하고, 빌려줄 수 있을 때만 빌려줘요.

**할 일**
1. `left`를 `@property`로 만들어요. 값은 `_copies - _out`이에요.
2. `lend()`를 적어요. 남은 책이 없으면 `False`를 돌려주고 끝나요. 있으면 `_out`과 `count`를 1씩 올리고 `True`를 돌려줘요.
3. `take_back()`을 적어요. `_out`을 1 내려요.
4. `models.py` 맨 아래에 `if __name__ == "__main__":`을 두고, 그 안에서 책 한 권을 만들어 빌려 보고 `print`해요.
5. `uv run models.py`로 실행해요.

**꼭 지킬 것**
- `left`는 `book.left`처럼 괄호 없이 꺼내요.
- `_out`은 `lend()`와 `take_back()` 안에서만 바꿔요. 밖에서 `book._out += 1`처럼 건드리지 않아요.

**완료 기준**
- 시험 코드에서 1권짜리 책에 `lend()`를 두 번 부르면 `True`, `False`가 차례로 나오고, 그 뒤 `left`는 0이에요.
- `print(책)`의 끝이 `남은 0권`이에요.

<details><summary>힌트</summary>

`lend()` 첫 줄은 `if self.left == 0:`이에요. `return False`를 만나면 그 아래 줄은 실행되지 않아요.

</details>

다시 볼 강의: [캡슐화와 property](../../27-python-encapsulation), [함수 정의와 반환값](../../19-python-functions)

### 4. 회원과 빌리기 규칙을 만들어요

**목표**: 회원이 규칙 세 가지를 지키며 책을 빌리고 돌려줘요.

**할 일**
1. 같은 `models.py`에 `Member` 클래스를 적어요. `Member(name)`으로 만들어요.
2. 지금 빌린 책 번호 리스트 `borrowed`, 한 번이라도 빌린 책 번호 집합 `read`, 빌린 횟수 `count`를 만들어요.
3. `borrow(book)`을 적어요. 아래 셋 중 하나에 걸리면 안내만 찍고 끝나요. 위에서부터 차례로 물어요.
   1. 이미 빌린 책이에요.
   2. 지금 3권을 빌리고 있어요.
   3. 남은 책이 없어요(`book.lend()`가 `False`).
4. 셋 다 통과하면 `borrowed`와 `read`에 책 번호를 넣고 `count`를 올린 뒤 안내를 찍어요.
5. `give_back(book)`을 적어요. 빌리지 않은 책이면 안내만 찍고, 빌린 책이면 `borrowed`에서 빼고 `book.take_back()`을 부른 뒤 안내를 찍어요.
6. `__str__`은 `지민 (빌린 책 3권)`, `__repr__`은 `Member('지민')` 모양으로 적어요.
7. `if __name__ == "__main__":` 안의 시험 코드를 `Member` 하나가 1권짜리 책을 빌리는 내용으로 바꾸고 `uv run models.py`로 실행해요.

**꼭 지킬 것**
- 안내 문구는 완성 출력과 글자 하나까지 똑같이 적어요. `「」` 괄호와 `을(를)`, `은(는)`도 그대로예요.
- 검사 순서는 위의 1, 2, 3 그대로예요. 순서가 바뀌면 안내 문구가 달라져요.
- `read`는 집합이라 같은 책을 두 번 빌려도 한 번만 남아요. 6단계에서 두 회원이 같이 읽은 책을 구할 때 써요.

**완료 기준**
- 예시 답안의 시험 코드(`Book("T01", "시험용 책", "아무개", "소설")`, `Member("시험")`)로 `uv run models.py`를 치면 아래 세 줄이 나와요.

  ```text
  시험 님이 「시험용 책」을(를) 빌렸어요
  [T01] 시험용 책 (아무개) 남은 0권
  시험 (빌린 책 1권)
  ```

![borrow 검사 순서: 이미 빌림, 3권 빌리는 중, 남은 책 없음을 차례로 묻고 걸리면 안내만 찍고 끝](./img/library-loans-borrow-check.png)

<details><summary>힌트</summary>

책 번호가 리스트에 있는지는 `in`, 없는지는 `not in`으로 물어요. 3번은 `book.lend()`가 돌려주는 `True`나 `False`를 그대로 조건에 써요. 부르는 순간 책을 빌려주니, 1번과 2번을 지난 뒤에 한 번만 불러요.

</details>

다시 볼 강의: [조건문](../../17-python-if), [집합](../../16-python-sets), [문자열과 리스트](../../13-python-strings-lists)

### 5. 하루 대출을 처리하고 현황을 찍어요

**목표**: `main.py`가 오늘 있었던 대출과 반납을 처리하고, 회원 현황과 지금 빌릴 수 있는 책을 찍어요.

**할 일**
1. `main.py`의 `print(len(BOOKS), "권")` 줄을 지워요. 1단계 확인용 줄이라 남겨 두면 완성 출력과 첫 줄이 달라져요.
2. 둘째 줄 `# from models import Book, Member`의 주석(`# `)을 풀어요. `Member`까지 만든 지금부터 풀어야 `ImportError`가 나지 않아요.
3. `BOOKS`를 딕셔너리 컴프리헨션으로 `{"B01": Book(...), ...}` 모양의 `books`로 바꿔요.
4. 회원 세 명 `지민`, `서준`, `하윤`을 만들어요.
5. `print("== 오늘 대출 기록 ==")`을 찍고, 주석 순서대로 `borrow`와 `give_back`을 불러요.
6. 빈 줄과 `== 회원 현황 ==`을 찍고, 회원마다 지금 빌린 책 제목을 리스트 컴프리헨션으로 만들어 `print(회원, 제목_리스트)`로 찍어요.
7. 빈 줄과 `== 지금 빌릴 수 있는 책 ==`을 찍어요. 남은 책이 있는 책만 골라 `모두 N권이고, 그중 소설은 이래요`를 찍고, 그중 소설만 `for`와 `if`로 찍어요.

**꼭 지킬 것**
- 제목 줄(`== ... ==`)과 그 앞 빈 줄은 완성 출력 그대로 찍어요.
- 회원 순서는 지민, 서준, 하윤이에요.

**완료 기준**
- 출력의 첫 줄이 `== 오늘 대출 기록 ==`이고, `12 권` 줄과 `models.py`의 시험 출력(`시험 님이 ...`)은 없어요.
- 대출 기록이 17줄이고, 완성 출력과 같아요.
- 회원 현황 세 줄이 `지민 (빌린 책 3권)`, `서준 (빌린 책 2권)`, `하윤 (빌린 책 3권)`으로 시작해요.
- `모두 8권이고, 그중 소설은 이래요` 아래에 노인과 바다, 변신, 이방인 세 권이 나와요.

<details><summary>힌트</summary>

딕셔너리가 든 리스트도 한 줄로 바꿀 수 있어요. `people = [{"id": "P1", "name": "민수"}]`일 때 `{p["id"]: p["name"] for p in people}`은 `{"P1": "민수"}`예요. 책에서는 `p["name"]` 자리에 `Book(...)`이 와요. 빌린 책 제목은 `borrowed`에 든 번호를 하나씩 꺼내 `books[번호].title`로 찾아요.

</details>

다시 볼 강의: [리스트 컴프리헨션](../../23-python-comprehension), [딕셔너리](../../15-python-dict), [2차원 리스트와 in 연산자](../../14-python-2d-lists)

### 6. 같이 읽은 책과 인기 순위를 찍어요

**목표**: 집합과 정렬로 같이 읽은 책, 인기 책 3권, 가장 많이 빌린 회원을 찍어서 완성 출력을 다 채워요.

**할 일**
1. 빈 줄과 `== 지민과 서준이 같이 읽은 책 ==`을 찍어요.
2. 지민과 서준의 `read` 집합에서 겹치는 책 번호를 구해, 제목을 가나다순 리스트로 찍어요.
3. 빈 줄과 `== 인기 책 3권 ==`을 찍어요.
4. 책을 빌린 횟수가 많은 순서로 줄 세워요. 횟수가 같으면 제목 가나다순으로 놓아요.
5. 앞의 3권을 `1위 어린 왕자 3번` 모양으로 찍어요.
6. `max`로 가장 많이 빌린 회원을 찾아 `가장 많이 빌린 회원: 이름 N번`으로 찍어요.
7. 마지막으로 앞의 3권 리스트를 그대로 `print`해서 `__repr__` 모양을 확인해요.

**꼭 지킬 것**
- 순위는 앞의 3권만 찍어요.
- 마지막 줄은 줄 세운 리스트의 앞 3권을 `print` 하나로 찍어요. 책을 하나씩 찍지 않아요.

**완료 기준**
- 같이 읽은 책이 `['데미안', '어린 왕자']`예요.
- 순위가 `1위 어린 왕자 3번`, `2위 데미안 2번`, `3위 동물농장 2번`이에요.
- 마지막 두 줄이 `가장 많이 빌린 회원: 지민 4번`과 `[Book('B01', '어린 왕자'), Book('B03', '데미안'), Book('B04', '동물농장')]`이에요.
- 전체 출력이 완성 출력과 한 줄도 다르지 않아요.

<details><summary>힌트</summary>

기준이 두 개면 `key`가 튜플을 돌려주게 해요. `("민수", 20)`처럼 이름과 나이가 든 `people`을 나이 많은 순서로, 나이가 같으면 이름 가나다순으로 세우려면 `sorted(people, key=lambda p: (-p[1], p[0]))`이에요. 앞 칸에 빼기를 붙이면 큰 수가 앞으로 와요. 책에서는 어떤 값 두 개가 그 자리에 오는지 골라 봐요. 순위 번호는 `enumerate(리스트, start=1)`로 붙여요.

</details>

다시 볼 강의: [정렬](../../22-python-sorting), [람다와 map, filter](../../21-python-lambda), [반복문](../../18-python-while)

## 마무리 체크리스트

- [ ] `uv run main.py`의 출력이 완성 출력과 같고, 마지막 줄이 `[Book('B01', '어린 왕자'), ...]` 리스트예요
- [ ] 시작 파일의 `12 권` 줄을 지웠어요
- [ ] 같은 책 두 번, 4권째, 남은 책 없음, 빌리지 않은 책 반납에서 안내가 나와요
- [ ] `_out`은 `Book`의 메서드 안에서만 바꿔요
- [ ] `books.py`, `models.py`, `main.py` 세 파일로 나눴어요
- [ ] `uv run models.py`는 시험 출력 세 줄만, `uv run main.py`는 대출 기록부터 찍어요

## 더 해 보기

- 장르마다 빌려 간 횟수를 딕셔너리로 세어 많은 순서대로 찍어 보세요.
- 회원이 지금 빌린 책을 한꺼번에 돌려주는 `give_back_all(books)` 메서드를 만들어 보세요.
- 하루에 빌려줄 수 있는 횟수에 한도를 두고, 넘으면 안내하는 규칙을 더해 보세요.

## 예시 답안

다 해 본 뒤에 비교해 보세요. 이름과 줄 순서가 달라도 출력이 같으면 괜찮아요. 파일은 [solution](./solution) 폴더에도 있어요.

`models.py`

```python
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
```

`main.py`

```python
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
```

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
