# 파이썬 프로그래밍 3강 · 2차원 리스트와 in 연산자

> 2강에서는 리스트와 튜플에 값을 저장하고 `for`로 하나씩 꺼냈어요. 이번 강의에서는 리스트 안에 리스트를 넣은 2차원 리스트로 행과 열이 있는 표를 다뤄요. `in`과 `not in`으로 값이 들어 있는지 확인하고, 성적표, 좌석표, 우리 문구 판매표를 만들어 합계를 구해요. 예제는 1, 2강에서 쓰던 노트북에 이어서 실행하면 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/14-python-2d-lists/python-2d-lists-slides.html) · [PDF 받기](https://axroadmap.com/decks/14-python-2d-lists/python-2d-lists-slides.pdf) | [파이썬 프로그래밍 2강 · 문자열과 리스트, for 반복문](../13-python-strings-lists) | [파이썬 프로그래밍 4강 · 딕셔너리](../15-python-dict) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 리스트, 튜플, 문자열에 값이 들어 있는지 `in`과 `not in`으로 확인하고, 결과를 `and`, `or`와 함께 써요.
- `in`이 바깥 리스트의 값만 확인한다는 것을 알고, 안쪽 값은 `orders[2]`처럼 먼저 꺼낸 뒤 확인해요.
- 2차원 리스트를 만들고 `scores[1]`로 행을, `scores[1][2]`로 값 하나를 꺼내요.
- `len(scores)`로 행 수, `len(scores[0])`으로 열 수를 구해요.
- `for row in scores:`로 행마다 `sum`, `max`를 구하고, `append`로 열 하나를 모아요.
- 행을 추가하고(`scores.append([...])`) 열을 추가해요(`for` 안에서 `row.append(0)`).
- `for name, kor, eng, math in students:`로 성적표를 출력하고, `products.index("pen")`으로 찾은 번호로 판매표의 열 합계를 구해요.
- `[[0] * 3] * 3`으로 만든 표에서 모든 행이 함께 바뀌는 이유를 설명하고, `IndexError`와 `ValueError`의 마지막 줄을 읽고 고쳐요.

## 시작하기 전에

1, 2강에서 쓰던 `hello-uv`의 `basics.ipynb`와 그때 배운 내용을 그대로 써요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 비교와 `True`·`False`, `and` `or` `not` | 1강 · 4파트 |
| f-string과 칸 수, 소수점 맞추기 | 2강 · 1파트 |
| 리스트와 튜플, `orders[1][0]`, `append` `join` `count`, `for`와 `+=` | 2강 · 2파트 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. in과 not in | 4–8 | `count`, `index`로 확인할 때의 불편한 점, 리스트에서 `in`과 `not in`, 튜플과 문자열의 `in`(숫자와 글자, 붙어 있는 글자, 대소문자), `and` `or` `not`과 함께 쓰기, 바깥 리스트의 값만 확인하는 `in` |
| 2. 2차원 리스트 | 9–21 | 필요한 이유, 리스트 안의 리스트와 `len`, `[행][열]`로 꺼내기, 값과 행 바꾸기, `for`로 행마다 `sum` `max`, 열 하나 모으기, 전체 합계와 평균, 행과 열 자르기, 2차원 리스트의 `in`, 행과 열 추가하기, 2강의 리스트와 비교, `[[0] * 3] * 3`의 문제, 자주 나는 오류 |
| 3. 실제로 써 보기 | 22–24 | 이름이 들어간 성적표, 좌석표, 우리 문구 판매표 |
| 정리 | 25–26 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

관리자가 월요일부터 수요일까지 상품별로 몇 개가 팔렸는지 엑셀로 정리해 보냈어요. 이 표에서 하루 합계와 상품별 합계를 구해야 해요.

| | note | pen | stamp |
| --- | ---: | ---: | ---: |
| 월 | 12 | 8 | 5 |
| 화 | 10 | 9 | 7 |
| 수 | 15 | 11 | 4 |

2강에서 배운 리스트로 옮기면 날짜마다 변수를 하나씩 만들게 돼요.

```python
mon = [12, 8, 5]
tue = [10, 9, 7]
wed = [15, 11, 4]
print(sum(mon), sum(tue), sum(wed))    # 25 26 30
```

사흘 치는 변수 세 개로 끝나지만, 30일 치 표를 받으면 변수를 30개 만들고 `sum`도 30번 적어야 해요. 볼펜(pen)이 모두 몇 개 팔렸는지 구할 때도 `mon[1] + tue[1] + wed[1]`처럼 모든 변수를 다시 적어야 해요.

### 배우는 내용

2차원 리스트는 리스트 안에 리스트를 넣어 표 모양 데이터를 저장하는 방법이에요. 안쪽 리스트 하나가 표의 가로 한 줄이에요. 가로 줄을 행, 세로 줄을 열이라고 해요.

```python
products = ["note", "pen", "stamp"]
sales = [[12, 8, 5],
         [10, 9, 7],
         [15, 11, 4]]
```

`sales`에서 값을 꺼내고 바꾸는 방법과 행, 열의 합계를 구하는 방법을 배워요. 찾는 상품이 목록에 있는지 확인하는 `in`과 `not in`도 함께 익혀요. 이번 강의에서는 엑셀 파일을 읽지 않고 표의 값을 코드에 옮겨 적어요.

### 필요한 이유

표 전체를 변수 하나에 저장하면 `for`로 한 행씩 꺼내 같은 계산을 할 수 있어요.

```python
for row in sales:
    print(row, "하루 합계:", sum(row))
# [12, 8, 5] 하루 합계: 25
# [10, 9, 7] 하루 합계: 26
# [15, 11, 4] 하루 합계: 30
```

목요일 판매량이 추가되면 `sales`에 행 하나만 더 적으면 돼요. 30일 치를 넣어도 합계를 구하는 `for` 두 줄은 고치지 않아요. 성적표나 좌석표처럼 행과 열이 있는 다른 데이터도 같은 방법으로 저장하고 계산해요.

### 값이 있는지 확인하기

`in`은 왼쪽 값이 오른쪽에 들어 있으면 `True`, 없으면 `False`예요. `not in`은 결과가 반대예요. 아래 표의 `orders`는 `[("note", 4500, 2), ("pen", 5000, 1), ("stamp", 6500, 3)]`이에요.

| 코드 | 결과 | 설명 |
| --- | --- | --- |
| `"pen" in products` | `True` | 상품 목록에 pen이 있어요 |
| `"tape" not in products` | `True` | 상품 목록에 tape가 없어요 |
| `"4500" in ("note", 4500, 2)` | `False` | 글자 `"4500"`과 숫자 `4500`은 다른 값이에요 |
| `"th" in "python"` | `True` | 문자열에서는 글자가 그 순서로 붙어 있는지 확인해요 |
| `"P" in "python"` | `False` | 대문자와 소문자를 구분해요 |
| `"stamp" in orders` | `False` | `orders`에 든 값은 튜플이라 글자와 같지 않아요 |
| `"stamp" in orders[2]` | `True` | 튜플을 먼저 꺼내면 그 안의 값과 비교해요 |

마지막 두 줄처럼 `in`은 바깥 리스트에 든 값하고만 비교해요. 2차원 리스트에서도 `9 in sales`는 `False`이고, 화요일 행을 꺼낸 `9 in sales[1]`은 `True`예요.

### 행과 열 번호로 꺼내기

| 코드 | 결과 | 설명 |
| --- | --- | --- |
| `sales[1]` | `[10, 9, 7]` | 1행 전체, 화요일 판매량 |
| `sales[1][2]` | `7` | 1행의 2열, 화요일에 팔린 stamp |
| `sales[-1][-1]` | `4` | 마지막 행의 마지막 열 |
| `len(sales)` | `3` | 행 수 |
| `len(sales[0])` | `3` | 0행에 든 값의 수, 곧 열 수 |
| `sales[:2]` | `[[12, 8, 5], [10, 9, 7]]` | 0행과 1행 |
| `sales[1][:2]` | `[10, 9]` | 1행의 0열과 1열 |

앞 번호가 행, 뒤 번호가 열이에요. 엑셀은 행 번호를 1부터 매기지만 파이썬은 0부터 세기 때문에, 엑셀 화면의 번호를 그대로 옮기면 다른 행이 나와요.

### 바꾸고 추가하기

| 코드 | 하는 일 |
| --- | --- |
| `sales[0][1] = 9` | 0행 1열의 값 하나를 바꿔요 |
| `sales[2] = [16, 11, 4]` | 2행 전체를 바꿔요 |
| `sales.append([9, 12, 6])` | 맨 아래에 행 하나를 추가해요 |
| `for row in sales:` 안에서 `row.append(0)` | 모든 행의 끝에 0을 추가해서 열을 하나 늘려요 |

`row`는 복사본이 아니라 `sales` 안에 있는 행이에요. 그래서 `row`에 값을 추가하면 `sales`도 바뀌어요.

### 열 하나의 합계 구하기

열은 번호 하나로 바로 꺼낼 수 없어서 행마다 같은 번호의 값을 모아요. 몇 번째 열인지는 `products`에서 `index`로 찾아요.

```python
col = products.index("pen")
pen = []
for row in sales:
    pen.append(row[col])
print("pen:", pen, "합계:", sum(pen))    # pen: [8, 9, 11] 합계: 28
```

이 코드는 `products`의 순서와 `sales`의 열 순서가 같아야 맞아요. `products`를 `["pen", "note", "stamp"]`로 잘못 적으면 `col`이 0이 되어 note 열을 더하고, 28개여야 할 볼펜 합계가 37개로 나와요.

### 0으로 채운 표 만들기

판매량을 채워 넣을 빈 표를 `[[0] * 3] * 3`으로 만들면 행 하나를 세 번 담은 리스트가 돼요. 세 행이 모두 같은 리스트라서 값 하나를 바꾸면 모든 행이 바뀌어요.

```python
board = [[0] * 3] * 3
board[0][0] = 9
print(board)    # [[9, 0, 0], [9, 0, 0], [9, 0, 0]]
```

`[[0, 0, 0], [0, 0, 0], [0, 0, 0]]`처럼 행을 하나씩 직접 적으면 행마다 다른 리스트가 만들어져서 `[[9, 0, 0], [0, 0, 0], [0, 0, 0]]`이 나와요.

### 장단점

**장점**

- 날짜가 늘어도 변수를 새로 만들지 않고, 모든 행을 `for` 하나로 계산해요.
- 줄을 맞춰 적으면 엑셀 표와 모양이 같아서, 옮겨 적은 값이 맞는지 대조하기 쉬워요.

**단점**

- `sales[1][2]`만 봐서는 화요일에 팔린 stamp의 개수라는 걸 알 수 없어요. 행과 열의 뜻을 주석이나 `products` 같은 리스트로 따로 남겨야 해요.
- 행은 번호 하나로 꺼내지만 열은 `for`로 모아야 해요.
- 행마다 값의 개수가 달라도 리스트를 만들 때는 오류가 나지 않아요. 값이 빠진 행은 나중에 그 열을 꺼낼 때 `IndexError`가 나요.

### 선택 기준

| 데이터의 특징 | 저장 방법 | 예 |
| --- | --- | --- |
| 한 줄로 이어지는 값 | 리스트 | 하루 동안의 주문 금액 |
| 모든 행의 열 순서와 뜻이 같은 표 | 2차원 리스트 | 판매표, 성적표, 좌석표 |
| 열이 많아서 번호만으로는 헷갈리는 표 | 딕셔너리를 담은 리스트(4강) | 받는 사람, 주소, 상품, 수량이 있는 주문 목록 |

값을 찾을 때 있는지만 알면 되면 `in`, 몇 개인지 세려면 `count`, 몇 번째인지 알아야 하면 `index`를 써요. `index`는 없는 값을 찾으면 `ValueError`가 나기 때문에, 없을 수도 있는 값은 `in`으로 먼저 확인해요.

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인한 뒤, 아래 코드를 블록마다 새 셀에 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요.

### 1. in과 not in

```python
products = ["note", "pen", "stamp"]
print("pen" in products)         # True
print("tape" in products)        # False
print("tape" not in products)    # True
print("pen" not in products)     # False
```

```python
word = "python"
print("th" in word)      # True
print("pt" in word)      # False
print("P" in word)       # False
print("z" not in word)   # True
```

```python
has_both = "pen" in products and "stamp" in products
print(has_both)                                         # True
print("tape" in products or "scissors" in products)     # False
```

```python
orders = [("note", 4500, 2), ("pen", 5000, 1), ("stamp", 6500, 3)]
print(("stamp", 6500, 3) in orders)   # True
print("stamp" in orders)              # False
print("stamp" in orders[2])           # True
```

```python
print(products.count("tape"))   # 0
products.index("tape")          # ValueError: list.index(x): x not in list
```

### 2. 2차원 리스트

```python
scores = [[90, 85, 77],
          [70, 95, 88],
          [60, 75, 99]]
print(len(scores))       # 3
print(len(scores[0]))    # 3
print(scores[1][2])      # 88
scores[0][1] = 100
scores[2] = [65, 80, 90]
print(scores)            # [[90, 100, 77], [70, 95, 88], [65, 80, 90]]
```

```python
for row in scores:
    print(row, "합계:", sum(row), "최고:", max(row))
# [90, 100, 77] 합계: 267 최고: 100
# [70, 95, 88] 합계: 253 최고: 95
# [65, 80, 90] 합계: 235 최고: 90
```

```python
eng = []
for row in scores:
    eng.append(row[1])
print(eng)          # [100, 95, 80]

total = 0
count = 0
for row in scores:
    total += sum(row)
    count += len(row)
print("전체 합계:", total)          # 전체 합계: 755
print(f"평균: {total / count:.1f}")  # 평균: 83.9
```

### 3. 실제로 써 보기

```python
students = [["kim", 90, 85, 77],
            ["lee", 70, 95, 88],
            ["park", 60, 75, 99]]
print(f"{'name':<6}{'kor':>5}{'eng':>5}{'math':>5}")
print("-" * 21)
for name, kor, eng, math in students:
    print(f"{name:<6}{kor:>5}{eng:>5}{math:>5}")
# name    kor  eng math
# ---------------------
# kim      90   85   77
# lee      70   95   88
# park     60   75   99
```

```python
seats = [["O", "O", "X", "O"],
         ["X", "O", "O", "O"],
         ["O", "X", "X", "O"]]
seats[0][1] = "X"
for row in seats:
    print(" ".join(row))
# O X X O
# X O O O
# O X X O
print(seats[2].count("X"))          # 2
print(len(seats) * len(seats[0]))   # 12
```

```python
products = ["note", "pen", "stamp"]
sales = [[12, 8, 5],
         [10, 9, 7],
         [15, 11, 4]]
for row in sales:
    print(row, "하루 합계:", sum(row))
# [12, 8, 5] 하루 합계: 25
# [10, 9, 7] 하루 합계: 26
# [15, 11, 4] 하루 합계: 30
col = products.index("pen")
pen = []
for row in sales:
    pen.append(row[col])
print("pen:", pen, "합계:", sum(pen))   # pen: [8, 9, 11] 합계: 28
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `"pen" in products` | 들어 있으면 `True` |
| `"tape" not in products` | 없으면 `True` |
| `"stamp" in orders[2]` | 튜플을 꺼낸 뒤 그 안에 있는지 확인해요 |
| `scores[1]` | 1행 전체를 꺼내요 |
| `scores[1][2]` | 1행 2열의 값을 꺼내요 |
| `len(scores)` | 행 수를 구해요 |
| `len(scores[0])` | 열 수를 구해요 |
| `scores.append([80, 70, 60])` | 맨 아래에 행 하나를 추가해요 |
| `for row in scores:` | 한 행씩 꺼내 들여 쓴 줄을 반복해요 |
| `eng.append(row[1])` | `for` 안에서 1열을 모아요 |
| `products.index("pen")` | pen이 몇 번째 열인지 찾아요 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `TypeError: 'in <string>' requires string as left operand, not int` | 문자열에서 숫자를 찾으려고 했어요. `"3" in word`처럼 따옴표로 감싸요 |
| `IndexError: list index out of range` | 행이나 열 번호가 범위를 넘었어요. 행 수는 `len(scores)`, 열 수는 `len(scores[0])`로 확인해요 |
| `ValueError: too many values to unpack (expected 3, got 4)` | 변수는 세 개인데 행의 값은 네 개예요. 변수 개수를 값 개수에 맞춰요. 파이썬 3.13까지는 `got 4`가 나오지 않아요 |
| `ValueError: list.index(x): x not in list` | 리스트에 없는 값을 `index`로 찾았어요. `"tape" in products`로 먼저 확인해요. 파이썬 3.13까지는 `'tape' is not in list`로 나와요 |
| 값 하나만 바꿨는데 모든 행이 바뀌어요 | `[[0] * 3] * 3`으로 만들었어요. 행을 하나씩 직접 적어요 |
| `90 in students`가 `False`예요 | `in`은 바깥 리스트의 값만 확인해요. `90 in students[0]`처럼 행을 꺼낸 뒤 확인해요 |
| `"P" in word`가 `False`예요 | 대문자와 소문자를 구분해요. `"p" in word`로 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 리스트 칸, 2차원 표 그림)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-2d-lists-slides.html  배포용 HTML
python-2d-lists-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/2d-lists-demo > /tmp/2d-lists-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-2d-lists-slides.html
node ../tools/export.js slides python-2d-lists-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 2파트는 앞 셀에서 바꾼 `scores`를 계속 써요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요. `if`는 아직 배우지 않아서 쓰지 않았고, `zip`과 `range`도 쓰지 않았어요. 2강의 2파트 찾기 장에 나온 `in`을 이 챕터 1파트에서 `not in`과 함께 정리해요. 퀴즈 `r2`의 상품은 `note`, `pen`, `card`예요. `stamp`를 쓰면 정렬해도 순서가 그대로라서 문제가 성립하지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 2강 · 문자열과 리스트, for 반복문](../13-python-strings-lists) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 4강 · 딕셔너리 →](../15-python-dict)

<!-- /curriculum:nav -->
