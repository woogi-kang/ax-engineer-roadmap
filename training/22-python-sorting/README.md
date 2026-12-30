# 파이썬 프로그래밍 11강 · 정렬 (sorted, max, min)

> 가장 많이 팔린 상품을 찾으려고 상품별 판매량을 `max`에 넘겼더니 가장 적게 팔린 상품이 나왔어요. 이번 강의에서는 `key=`로 비교 기준을 정해서 이 문제를 고쳐요. 새 리스트를 만드는 `sorted`와 원본을 바꾸는 `sort`를 비교하고, 튜플과 딕셔너리를 가격순이나 판매량순으로 정렬해요. `max`와 `min`에도 `key`를 넣어 가장 많이 팔린 상품과 가장 적게 팔린 상품을 찾아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/22-python-sorting/python-sorting-slides.html) · [PDF 받기](https://axroadmap.com/decks/22-python-sorting/python-sorting-slides.pdf) | [파이썬 프로그래밍 10강 · 람다와 map, filter](../21-python-lambda) | [파이썬 프로그래밍 12강 · 리스트 컴프리헨션](../23-python-comprehension) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 원래 순서를 남기려면 `sorted`를, 원본을 바꿔도 되면 `sort`를 써요. `sort`의 결과를 변수에 담으면 `None`이 들어가는 이유도 설명해요.
- `reverse=True`로 큰 값부터 정렬해요.
- 글자를 비교하는 순서를 설명하고, `key=len`, `key=str.lower`, `key=int`로 비교 기준을 바꿔요.
- 튜플을 두 번째 값으로 정렬하고, 판매량이 같으면 이름순으로 나오도록 두 기준을 함께 정해요.
- 딕셔너리의 키, 값, `items()` 가운데 무엇을 정렬할지 고르고, `key=sales.get`으로 키를 판매량순으로 정렬해요.
- `max(sales, key=sales.get)`으로 가장 많이 팔린 상품을 찾고, 비어 있을 수 있는 리스트에는 `default=`를 적어요.
- `sum`, `len`, `[:3]`을 함께 써서 평균과 상위 3개를 구해요.

## 시작하기 전에

1~10강에서 쓰던 `hello-uv`의 `basics.ipynb`와 그때 배운 내용을 그대로 써요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 리스트, 튜플, `sort`, `sorted`, `max`, `min`, `[:3]` 자르기 | 2강 |
| 딕셔너리 `get`, `values`, `items` | 4강 |
| `sorted(..., reverse=True)` | 5강 |
| `enumerate()` | 7강 |
| `lambda`, `map`, `filter` | 10강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | `max(sales)`가 `stamp`인 이유, `key`가 비교할 값을 만드는 그림, 가장 짧은 `key` |
| 2. sorted, sort, key | 7–12 | 새 리스트와 원본, `prices = prices.sort()`에 남는 `None`, `reverse=True`, 글자를 비교하는 순서, `key=len`, `key=str.lower`와 `key=int` |
| 3. 튜플과 딕셔너리 정렬 | 13–18 | 첫 번째 값부터 비교하는 튜플, `m[1]`로 가격순 정렬, 두 기준 `(-m[1], m[0])`, 딕셔너리의 키·값·쌍, `items()`로 만든 판매 순위, `key=sales.get` |
| 4. max와 min | 19–22 | `max`와 `min`의 `key`, 가장 많이 팔린 상품, 빈 리스트와 `default=`, `sum` `len` `[:3]`으로 평균과 상위 3개 구하기 |
| 5. 오류와 함정 | 23–25 | 숫자와 글자가 섞인 리스트, `key`에 붙인 괄호, 빠뜨린 `lambda`와 `key=` |
| 6. 실습 | 26–29 | 3위까지 출력한 판매 순위표, 가장 비싼 상품과 가장 싼 상품, 길이순 상품 이름, 성적표 |
| 정리 | 30–31 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (4쪽)

우리 문구의 관리자 화면에 가장 많이 팔린 상품을 표시하는 기능을 추가했어요. 상품별 판매량이 딕셔너리에 담겨 있어서, 가장 큰 값을 구하는 `max`에 그대로 넘겼어요. 그런데 30개가 팔린 볼펜(pen) 대신 스탬프(stamp)가 나왔어요.

```python
sales = {"note": 12, "pen": 30, "stamp": 8, "scissors": 15}
print(max(sales))    # stamp
```

`max`는 딕셔너리를 받으면 값은 보지 않고 키만 비교해요. 여기서는 키가 상품 이름이라서, 판매량과 상관없이 abc 순으로 맨 뒤에 있는 이름이 나왔어요. 이대로 두면 관리자 화면에는 네 상품 가운데 가장 적은 8개가 팔린 스탬프가 판매 1위로 표시돼요.

### 배우는 내용 (5~6쪽)

정렬은 값을 정해진 기준에 따라 순서대로 놓는 일이에요. 파이썬에서는 `sorted`나 `sort`로 정렬하고, 무엇을 비교할지는 `key=`에 함수를 넣어서 정해요. 그러면 값마다 이 함수를 실행해서 나온 결과끼리 비교하고, 정렬한 리스트에는 원래 값을 넣어요. 예를 들어 `sorted(["pen", "scissors", "note"], key=len)`은 이름마다 `len`으로 센 글자 수를 비교해요.

| 원래 값 | `len`의 결과 | 정렬한 순서 |
| --- | :---: | :---: |
| `"pen"` | 3 | 첫 번째 |
| `"scissors"` | 8 | 세 번째 |
| `"note"` | 4 | 두 번째 |

`max`와 `min`에도 `key`를 똑같이 넣어요. 글자, 튜플, 딕셔너리를 차례로 정렬해 본 뒤, 실습에서 판매 순위표와 성적표를 만들어요.

### 필요한 이유

쇼핑몰에서는 같은 상품 목록을 이름순, 가격순, 판매량순으로 바꿔 가며 보여 줘야 해요. 그런데 `key`가 없으면 숫자는 작은 순, 글자는 abc 순으로만 정렬돼요. 판매량만 따로 꺼내서 정렬하면 30이 어느 상품의 판매량인지 알 수 없어요. `key`를 쓰면 이름과 판매량을 묶어 둔 채로 비교 기준만 바꿔서 정렬해요.

| 하려는 일 | `key` 없이 | `key`를 쓰면 |
| --- | --- | --- |
| 가장 많이 팔린 상품 찾기 | `max(sales)`<br>`'stamp'` | `max(sales, key=sales.get)`<br>`'pen'` |
| 글자로 저장된 숫자를 크기순으로 정렬하기 | `sorted(["10", "9", "100"])`<br>`['10', '100', '9']` | `sorted(["10", "9", "100"], key=int)`<br>`['9', '10', '100']` |

### 정렬하기 (7~9쪽)

| | `sorted(prices)` | `prices.sort()` |
| --- | --- | --- |
| 원본 `prices` | 그대로 있어요 | 순서가 바뀌어요 |
| 반환값 | 정렬한 새 리스트 | `None` |
| 정렬할 수 있는 것 | 리스트, 튜플, 딕셔너리, 집합 | 리스트 |

`sort`는 리스트를 직접 바꾸고 `None`을 반환해요. 그래서 `prices = prices.sort()`라고 적으면 `prices`에 `None`이 들어가고, 정렬한 리스트는 다시 쓸 수 없어요. `prices.sort()`만 쓰거나 `prices = sorted(prices)`로 적어야 해요.

둘 다 작은 값부터 정렬해요. 큰 값부터 정렬하려면 `sorted(prices, reverse=True)`처럼 `reverse=True`를 넣어요.

### 글자의 비교 기준 바꾸기 (10~12쪽)

글자는 사전에 실린 단어처럼 첫 글자부터 하나씩 비교해요. 대문자는 모든 소문자보다 앞에 와서 `"Scissors"`가 `"note"`보다 먼저 나와요. `"100"`과 `"9"`도 글자로 비교하면 첫 글자 1이 9보다 앞이라서 `"100"`이 먼저예요. 대소문자를 구분하지 않거나 숫자 크기로 비교하고 싶으면 파이썬에 이미 있는 함수를 `key`에 넣어요.

| 코드 | 비교하는 값 | 쓰는 예 |
| --- | --- | --- |
| `key=len` | 글자 수 | 짧은 이름부터 보여 주기 |
| `key=str.lower` | 소문자로 바꾼 글자 | 대소문자와 상관없이 abc 순으로 정렬하기 |
| `key=int` | 숫자로 바꾼 값 | 글자로 저장된 번호를 크기순으로 정렬하기 |

`key`에는 괄호 없이 함수 이름만 넣어요. `key=len()`이라고 적으면 정렬하기 전에 `len`이 값 없이 실행돼서 `TypeError`가 나요.

`note`와 `case`처럼 글자 수가 같은 이름은 `key=len`으로 정렬해도 처음 적은 순서대로 나와요. 다른 `key`를 쓸 때도 비교하는 값이 같으면 원래 순서가 유지돼요.

### 튜플과 딕셔너리 정렬하기 (13~18쪽)

튜플끼리는 첫 번째 값부터 비교하고, 그 값이 같을 때만 두 번째 값을 비교해요. 그래서 상품 이름과 가격을 묶은 튜플을 `key` 없이 정렬하면 이름순이 돼요. 가격순으로 정렬하려면 두 번째 값을 꺼내는 `lambda`를 `key`에 넣어요.

```python
products = [("pen", 5000), ("marker", 6500), ("note", 4500)]
print(sorted(products, key=lambda m: m[1]))
# [('note', 4500), ('pen', 5000), ('marker', 6500)]
```

판매량이 많은 순으로 정렬하면서 판매량이 같은 상품은 이름순으로 놓으려면, `key=lambda m: (-m[1], m[0])`처럼 두 기준을 튜플로 묶어요. 판매량에 `-`를 붙이면 30이 -30이 돼서, 작은 값부터 정렬해도 많이 팔린 상품이 앞에 와요.

딕셔너리는 결과로 무엇이 필요한지에 따라 코드가 달라져요. 아래 표는 "실무 상황"의 `sales`를 정렬한 결과예요. 마지막 코드의 `kv`에는 `(키, 값)` 튜플이 하나씩 들어가고, `kv[1]`이 판매량이에요.

| 필요한 결과 | 코드 | 결과 |
| --- | --- | --- |
| 키를 이름순으로 | `sorted(sales)` | `['note', 'pen', 'scissors', 'stamp']` |
| 키를 판매량이 적은 순으로 | `sorted(sales, key=sales.get)` | `['stamp', 'note', 'scissors', 'pen']` |
| 이름과 판매량을 많은 순으로 | `sorted(sales.items(), key=lambda kv: kv[1], reverse=True)` | `[('pen', 30), ('scissors', 15), ('note', 12), ('stamp', 8)]` |

`sales.get`은 키를 넣으면 값을 반환하는 메서드예요. `key`에 넣으면 상품마다 판매량을 꺼내서 비교해요.

### 가장 큰 값과 작은 값 고르기 (19~22쪽)

`max(sales, key=sales.get)`은 판매량이 가장 많은 상품 이름 `'pen'`을 반환해요. 판매량도 함께 필요하면 `max(sales.items(), key=lambda kv: kv[1])`을 써요. 이때는 `('pen', 30)`이 나와요.

`max`에 넘긴 리스트가 비어 있으면 고를 값이 없어서 `ValueError`가 나요. 예를 들어 1만 원이 넘는 가격만 골라 `big`에 담았는데 그런 상품이 하나도 없으면 `max(big)`에서 오류가 나요. `max(big, default=0)`처럼 비어 있을 때 대신 쓸 값을 적으면 오류 대신 0이 나와요.

상위 세 개가 필요하면 많은 순으로 정렬한 리스트를 앞에서부터 세 개 잘라요. `sorted(sales, key=sales.get, reverse=True)[:3]`의 결과는 `['pen', 'scissors', 'note']`예요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `sorted` | 원래 순서가 남고, 딕셔너리나 튜플도 정렬할 수 있어요 | 새 리스트를 만들어서 메모리를 더 써요 |
| `sort` | 새 리스트를 만들지 않아요 | 원래 순서가 사라지고, 리스트에만 쓸 수 있어요 |
| `max`, `min` | 전체를 정렬하지 않고 값 하나만 골라요 | 공동 1위가 있어도 먼저 나온 하나만 반환해요 |

`key`에 기준을 잘못 넣으면 오류 없이 순서만 틀리게 나오는 경우가 많아요. 결과가 이상하면 `list(map(len, names))`처럼 `key`에 넣은 함수를 `map`에 넘겨서, 어떤 값끼리 비교했는지 먼저 확인하세요.

### 선택 기준

| 하려는 일 | 쓰는 코드 | 예 |
| --- | --- | --- |
| 원래 순서도 나중에 써야 해요 | `sorted` | 등록한 순서와 가격순을 둘 다 보여 주기 |
| 정렬한 리스트만 있으면 돼요 | `sort` | 점수 목록을 정렬해서 저장하기 |
| 가장 크거나 작은 값 하나만 찾아요 | `max`, `min` | 가장 많이 팔린 상품, 가장 싼 상품 |
| 상위 몇 개를 뽑거나 공동 1위를 확인해요 | `sorted`와 자르기 | 3위까지의 판매 순위 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인한 뒤, 아래 코드를 한 덩어리씩 셀에 적고 `Shift+Enter`로 실행해요. 덩어리 끝의 주석(`#` 뒤)은 실제로 실행한 출력이에요.

### 1. max(sales)가 stamp인 이유

```python
sales = {"note": 12, "pen": 30, "stamp": 8, "scissors": 15}
print(sorted(sales))
print(max(sales))
print(max(sales, key=sales.get))
# ['note', 'pen', 'scissors', 'stamp']
# stamp
# pen
```

### 2. sorted와 sort

```python
prices = [6500, 4500, 5000]
a = sorted(prices)
print(a)
print(prices)
prices.sort()
print(prices)
# [4500, 5000, 6500]
# [6500, 4500, 5000]
# [4500, 5000, 6500]
```

```python
prices = [6500, 4500, 5000]
prices = prices.sort()
print(prices)
# None
```

### 3. key로 비교 기준 바꾸기

```python
names = ["pen", "scissors", "note", "case"]
print(sorted(names, key=len))
print(sorted(["Pen", "stamp", "Scissors", "note"]))
print(sorted(["Pen", "stamp", "Scissors", "note"], key=str.lower))
print(sorted(["10", "9", "100"], key=int))
# ['pen', 'note', 'case', 'scissors']
# ['Pen', 'Scissors', 'note', 'stamp']
# ['note', 'Pen', 'Scissors', 'stamp']
# ['9', '10', '100']
```

### 4. 튜플 정렬과 두 기준

```python
sales = [("pen", 30), ("marker", 8), ("note", 30), ("scissors", 15)]
print(sorted(sales, key=lambda m: m[1], reverse=True))
print(sorted(sales, key=lambda m: (-m[1], m[0])))
# [('pen', 30), ('note', 30), ('scissors', 15), ('marker', 8)]
# [('note', 30), ('pen', 30), ('scissors', 15), ('marker', 8)]
```

### 5. 딕셔너리 정렬과 max, min

```python
sales = {"note": 12, "pen": 30, "stamp": 8, "scissors": 15}
print(sorted(sales.items(), key=lambda kv: kv[1], reverse=True))
print(sorted(sales, key=sales.get, reverse=True))
print(min(sales, key=sales.get))
print(sum(sales.values()) / len(sales))
print(sorted(sales, key=sales.get, reverse=True)[:3])
# [('pen', 30), ('scissors', 15), ('note', 12), ('stamp', 8)]
# ['pen', 'scissors', 'note', 'stamp']
# stamp
# 16.25
# ['pen', 'scissors', 'note']
```

```python
prices = [4500, 5000, 6500, 3000]
big = list(filter(lambda p: p > 10000, prices))
print(big)
print(max(big, default=0))
# []
# 0
```

### 6. 실습: 판매 순위표

```python
sales = {"note": 12, "pen": 30, "stamp": 8, "tape": 15, "scissors": 15}
rank = sorted(sales.items(), key=lambda kv: (-kv[1], kv[0]))
for i, kv in enumerate(rank[:3], 1):
    print(f"{i}위 {kv[0]:<9}{kv[1]:>3}개")
# 1위 pen       30개
# 2위 scissors  15개
# 3위 tape      15개
```

모두 실행했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

`xs`는 리스트, `d`는 딕셔너리예요.

| 코드 | 하는 일 |
| --- | --- |
| `sorted(xs)` | 정렬한 새 리스트를 반환해요. 원본은 그대로예요 |
| `xs.sort()` | 원본을 정렬하고 `None`을 반환해요 |
| `reverse=True` | 큰 값부터 정렬 |
| `key=len` `key=str.lower` `key=int` | 글자 수, 소문자로 바꾼 글자, 숫자로 바꾼 값으로 비교 |
| `"Pen".lower()` | 글자를 소문자로 바꾸기 |
| `key=lambda m: m[1]` | 튜플의 두 번째 값으로 비교 |
| `key=lambda m: (-m[1], m[0])` | 판매량이 많은 순, 같으면 이름순 |
| `sorted(d, key=d.get)` | 딕셔너리의 키를 값이 작은 순으로 정렬 |
| `sorted(d.items(), key=lambda kv: kv[1])` | 키와 값을 묶은 튜플을 값이 작은 순으로 정렬 |
| `max(d, key=d.get)` `min(d, key=d.get)` | 값이 가장 큰 키, 가장 작은 키 |
| `max(xs, default=0)` | 가장 큰 값. 비어 있으면 0 |
| `sorted(...)[:3]` | 상위 3개 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `max(sales)`가 엉뚱한 이름이에요 | 딕셔너리를 넘기면 키끼리 abc 순으로 비교해요. `max(sales, key=sales.get)`으로 써요 |
| `prices`를 출력하니 `None`이에요 | `prices = prices.sort()`라고 적어서 `sort`가 반환한 `None`이 들어갔어요. `prices`를 만든 셀을 다시 실행한 뒤 `prices.sort()`만 써요 |
| `['10', '100', '9']` 순서예요 | 숫자가 글자로 저장돼 있어서 첫 글자부터 비교했어요. `key=int`를 넣어요 |
| `TypeError: '<' not supported between instances of 'str' and 'int'` | 리스트에 숫자와 글자가 섞여 있어요. `max`에서는 `'<'` 자리에 `'>'`가 나와요. `"5000"`처럼 숫자로 바꿀 수 있는 글자면 `key=int`를 넣고, 상품 이름이 섞였으면 리스트에서 먼저 빼요 |
| `TypeError: len() takes exactly one argument (0 given)` | `key`에 괄호를 붙였어요. `key=len`처럼 이름만 적어요 |
| `NameError: name 'kv' is not defined` | `lambda kv:`를 빠뜨렸어요. `key=lambda kv: kv[1]`로 써요 |
| `TypeError: sorted expected 1 argument, got 2` | `key=`를 빠뜨렸어요. `sorted(sales, key=sales.get)`으로 써요 |
| `TypeError: '>' not supported between instances of 'builtin_function_or_method' and 'dict'` | `max(sales, sales.get)`처럼 `key=`를 빠뜨려서 함수와 딕셔너리를 비교했어요. `max(sales, key=sales.get)`으로 써요 |
| `ValueError: max() iterable argument is empty` | `max`에 넘긴 리스트가 비어 있어요. `default=0`을 넣어요 |

순서가 예상과 다르면 `list(map(len, names))`처럼 `key`에 넣은 함수의 결과를 먼저 출력해 보세요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, key와 튜플 그림)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-sorting-slides.html  배포용 HTML
python-sorting-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/sorting-demo > /tmp/sorting-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-sorting-slides.html
node ../tools/export.js slides python-sorting-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요.

범위: `.lower()`는 이 챕터에서 처음 나와요. `operator.itemgetter`, `functools.cmp_to_key`, `zip()`, 딕셔너리 컴프리헨션(12강)은 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 10강 · 람다와 map, filter](../21-python-lambda) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 12강 · 리스트 컴프리헨션 →](../23-python-comprehension)

<!-- /curriculum:nav -->
