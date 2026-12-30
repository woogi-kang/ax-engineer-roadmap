# 파이썬 프로그래밍 11강 · 정렬 (sorted, max, min)

> 상품별 판매량에서 가장 많이 팔린 상품을 찾으려고 `max(sales)`를 썼더니 가장 적게 팔린 상품이 나왔어요. 이번 강의에서는 `key=`로 무엇을 비교할지 정해서 이 문제를 고쳐요. `sorted`와 `sort`의 차이를 확인하고, 튜플과 딕셔너리를 가격순이나 판매량순으로 정렬한 뒤 `max`와 `min`으로 필요한 값을 골라요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/22-python-sorting/python-sorting-slides.html) · [PDF 받기](https://axroadmap.com/decks/22-python-sorting/python-sorting-slides.pdf) | [파이썬 프로그래밍 10강 · 람다와 map, filter](../21-python-lambda) | [파이썬 프로그래밍 12강 · 리스트 컴프리헨션](../23-python-comprehension) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 원본을 남기려면 `sorted`를, 원본을 바꿔도 되면 `sort`를 써요. `sort`의 결과를 변수에 담으면 `None`이 들어가는 이유를 설명해요.
- `reverse=True`로 큰 값부터 정렬해요.
- 글자가 비교되는 순서를 알고, `key=len`, `key=str.lower`, `key=int`로 비교 기준을 바꿔요.
- 튜플을 두 번째 값으로 정렬하고, 판매량이 같으면 이름순으로 정렬하도록 두 기준을 함께 정해요.
- 딕셔너리의 키, 값, `items()` 가운데 무엇을 정렬할지 고르고, `key=sales.get`으로 값 순서대로 키를 정렬해요.
- `max(sales, key=sales.get)`으로 가장 많이 팔린 상품을 찾고, 빈 리스트에는 `default=`를 적어요.
- `sum`, `len`, `[:3]`과 함께 써서 평균과 상위 3개를 구해요.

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
| 1. 왜 필요한가 | 4–6 | `max(sales)`가 `stamp`인 이유, 비교할 값을 따로 만드는 `key` 그림, 가장 짧은 `key` |
| 2. sorted, sort, key | 7–12 | 새 리스트와 원본, `prices = prices.sort()` 함정, `reverse=True`, 글자 비교, `key=len`, `key=str.lower`와 `key=int` |
| 3. 튜플과 딕셔너리 정렬 | 13–18 | 튜플은 첫 번째 값부터, `m[1]` 기준, 두 기준 `(-m[1], m[0])`, 딕셔너리의 키·값·쌍, `items()` 판매 순위, `key=sales.get` |
| 4. max와 min | 19–22 | `max`, `min`의 `key`, 가장 많이 팔린 상품, 빈 리스트와 `default=`, `sum` `len` `[:3]`과 같이 쓰기 |
| 5. 오류와 함정 | 23–25 | 숫자와 글자 섞기, `key`에 괄호, `lambda`나 `key=` 빠뜨리기 |
| 6. 실습 | 26–29 | 판매 순위 3위까지, 가장 비싼 상품과 싼 상품, 상품 이름 길이순, 성적표 |
| 정리 | 30–31 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (4쪽)

온라인 문구 쇼핑몰의 관리자 화면에 가장 많이 팔린 상품을 표시한다고 해 볼게요. 상품별 판매량은 딕셔너리에 들어 있어요. 가장 큰 값을 구하는 `max`를 썼더니 30개가 팔린 볼펜(pen) 대신 8개만 팔린 스탬프(stamp)가 나왔어요.

```python
sales = {"note": 12, "pen": 30, "stamp": 8, "scissors": 15}
print(max(sales))    # stamp
```

`max`는 딕셔너리를 받으면 키만 비교해요. 여기서는 키가 상품 이름이라서 판매량과 상관없이 abc 순으로 가장 뒤에 있는 이름을 골랐어요. 오류가 나지 않기 때문에 화면에 엉뚱한 상품이 표시돼도 알아채기 어려워요.

### 배우는 내용 (5~6쪽)

정렬은 값을 정해진 기준에 따라 순서대로 놓는 일이에요. 파이썬에서는 `sorted`와 `sort`로 정렬하고, `key=`로 비교 기준을 정해요. `key`에 함수를 넣으면 그 함수가 만든 값을 비교해서 순서를 정하고, 결과에는 원래 값을 담아요. `sorted(["pen", "scissors", "note"], key=len)`은 다음과 같이 동작해요.

| 원래 값 | `len`이 만든 값 | 결과에서의 순서 |
| --- | :---: | :---: |
| `"pen"` | 3 | 첫 번째 |
| `"scissors"` | 8 | 세 번째 |
| `"note"` | 4 | 두 번째 |

`max`와 `min`도 같은 방식으로 `key`를 받아요. 이 강의에서는 글자, 튜플, 딕셔너리를 차례로 정렬하고, 실습에서 판매 순위표와 성적표를 만들어요.

### 필요한 이유

쇼핑몰의 상품 목록은 이름순, 가격순, 판매량순으로 바꿔 볼 수 있어야 해요. 그런데 `key`가 없으면 숫자는 작은 순, 글자는 abc 순으로만 정렬돼요. 판매량만 따로 꺼내 정렬하면 어느 상품의 판매량인지 알 수 없게 되고요. `key`를 쓰면 데이터는 그대로 두고 비교 기준만 바꿀 수 있어요.

| 하려는 일 | `key` 없이 | `key`를 쓰면 |
| --- | --- | --- |
| 가장 많이 팔린 상품 찾기 | `max(sales)`<br>`'stamp'` | `max(sales, key=sales.get)`<br>`'pen'` |
| 글자로 저장된 숫자를 크기순으로 | `sorted(["10", "9", "100"])`<br>`['10', '100', '9']` | `sorted(["10", "9", "100"], key=int)`<br>`['9', '10', '100']` |

### 정렬하기 (7~9쪽)

| | `sorted(prices)` | `prices.sort()` |
| --- | --- | --- |
| 원본 `prices` | 그대로 있어요 | 순서가 바뀌어요 |
| 돌려주는 값 | 정렬한 새 리스트 | `None` |
| 정렬할 수 있는 것 | 리스트, 튜플, 딕셔너리, 집합 | 리스트 |

`sort`는 리스트를 직접 바꾸고 아무것도 돌려주지 않아요. 그래서 `prices = prices.sort()`라고 적으면 `prices`에 `None`이 들어가고 정렬한 리스트는 사라져요. `prices.sort()`만 쓰거나 `prices = sorted(prices)`로 적어야 해요.

둘 다 작은 값부터 정렬해요. 큰 값부터 정렬하려면 `sorted(prices, reverse=True)`처럼 `reverse=True`를 넣어요.

### 글자의 비교 기준 바꾸기 (10~12쪽)

글자는 사전처럼 첫 글자부터 하나씩 비교해요. 대문자는 모든 소문자보다 앞에 와서 `"Scissors"`가 `"note"`보다 먼저 나와요. `"100"`도 숫자가 아닌 글자로 비교하기 때문에 `"9"`보다 앞이에요. 이런 순서를 바꿀 때는 이미 있는 함수를 `key`에 넣어요.

| 코드 | 비교하는 값 | 쓰는 예 |
| --- | --- | --- |
| `key=len` | 글자 수 | 짧은 이름부터 보여 주기 |
| `key=str.lower` | 소문자로 바꾼 글자 | 대소문자와 상관없이 abc 순으로 정렬하기 |
| `key=int` | 숫자로 바꾼 값 | 글자로 저장된 번호를 크기순으로 정렬하기 |

`key`에는 함수 이름만 넣고 괄호는 붙이지 않아요. `key=len()`이라고 적으면 정렬하기 전에 `len`이 값 없이 실행돼서 `TypeError`가 나요. 비교하는 값이 같으면 처음 적은 순서가 유지돼요.

### 튜플과 딕셔너리 정렬하기 (13~18쪽)

튜플은 첫 번째 값부터 비교하고, 같을 때만 두 번째 값을 비교해요. 상품 이름과 가격을 묶은 튜플을 그냥 정렬하면 이름순이 돼요. 가격순으로 정렬하려면 `lambda`로 두 번째 값을 꺼내요.

```python
products = [("pen", 5000), ("marker", 6500), ("note", 4500)]
print(sorted(products, key=lambda m: m[1]))
# [('note', 4500), ('pen', 5000), ('marker', 6500)]
```

판매량이 많은 순으로 정렬하되 판매량이 같으면 이름순으로 정렬하고 싶을 때가 있어요. 이때는 `key=lambda m: (-m[1], m[0])`처럼 두 기준을 튜플로 묶어요. 판매량에 `-`를 붙이면 30이 -30이 돼서, 작은 값부터 정렬해도 많이 팔린 상품이 앞에 와요.

딕셔너리는 결과로 무엇이 필요한지에 따라 코드가 달라져요. 아래 결과는 위의 `sales`를 정렬한 거예요.

| 필요한 결과 | 코드 | 결과 |
| --- | --- | --- |
| 키를 이름순으로 | `sorted(sales)` | `['note', 'pen', 'scissors', 'stamp']` |
| 키를 판매량이 적은 순으로 | `sorted(sales, key=sales.get)` | `['stamp', 'note', 'scissors', 'pen']` |
| 이름과 판매량을 많은 순으로 | `sorted(sales.items(), key=lambda kv: kv[1], reverse=True)` | `[('pen', 30), ('scissors', 15), ('note', 12), ('stamp', 8)]` |

`sales.get`은 키를 넣으면 값을 돌려주는 메서드예요. `key`에 넣으면 상품마다 판매량을 꺼내서 비교해요.

### 가장 큰 값과 작은 값 고르기 (19~22쪽)

`max(sales, key=sales.get)`은 판매량이 가장 많은 상품 이름 `'pen'`을 돌려줘요. 판매량도 함께 필요하면 `max(sales.items(), key=lambda kv: kv[1])`로 `('pen', 30)`을 받아요.

조건에 맞는 상품이 하나도 없으면 `max`에 빈 리스트가 들어갈 수 있어요. 빈 리스트에서는 고를 값이 없어서 `ValueError`가 나요. `max(big, default=0)`처럼 `default`를 적으면 오류 대신 0을 돌려줘요.

상위 세 개가 필요하면 정렬한 리스트를 잘라요. `sorted(sales, key=sales.get, reverse=True)[:3]`은 `['pen', 'scissors', 'note']`를 돌려줘요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `sorted` | 원본이 남고, 딕셔너리나 튜플도 정렬할 수 있어요 | 새 리스트를 만들어서 메모리를 더 써요 |
| `sort` | 새 리스트를 만들지 않아요 | 원래 순서가 사라져요. 리스트에만 쓸 수 있어요 |
| `max`, `min` | 전체를 정렬하지 않고 값 하나를 바로 골라요 | 공동 1위가 있어도 먼저 나온 하나만 돌려줘요 |

`key`를 쓸 때도 주의할 점이 있어요. 기준을 잘못 정해도 오류 없이 순서만 틀리는 경우가 많아요. 결과가 이상하면 `list(map(len, names))`처럼 `key`에 넣은 함수가 만드는 값을 먼저 출력해서 확인하세요.

### 선택 기준

| 필요한 것 | 쓰는 코드 | 예 |
| --- | --- | --- |
| 원래 순서도 나중에 써야 해요 | `sorted` | 등록한 순서와 가격순을 둘 다 보여 주기 |
| 정렬한 리스트만 있으면 돼요 | `sort` | 점수 목록을 정렬해서 저장하기 |
| 1등 하나만 찾아요 | `max`, `min` | 가장 많이 팔린 상품, 가장 싼 상품 |
| 상위 몇 개나 공동 1위를 확인해요 | `sorted`와 자르기 | 판매 순위 3위까지 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 본 뒤, 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요.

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

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `sorted(xs)` | 정렬한 새 리스트. 원본은 그대로 |
| `xs.sort()` | 원본을 정렬하고 `None`을 돌려줘요 |
| `reverse=True` | 큰 것부터 |
| `key=len` `key=str.lower` `key=int` | 길이, 소문자로 바꾼 글자, 숫자로 바꾼 값으로 비교 |
| `"Pen".lower()` | 글자를 소문자로 바꾸기 |
| `key=lambda m: m[1]` | 튜플의 두 번째 값으로 비교 |
| `key=lambda m: (-m[1], m[0])` | 숫자는 큰 순, 같으면 이름순 |
| `sorted(d, key=d.get)` | 딕셔너리의 키를 값 순서로 |
| `sorted(d.items(), key=lambda kv: kv[1])` | 딕셔너리의 키와 값을 묶어서 값 순서로 |
| `max(d, key=d.get)` `min(d, key=d.get)` | 값이 가장 큰 키, 가장 작은 키 |
| `max(xs, default=0)` | 비어 있으면 0 |
| `sorted(...)[:3]` | 상위 3개 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `max(sales)`가 엉뚱한 이름이에요 | 딕셔너리는 키끼리 abc 순으로 비교해요. `max(sales, key=sales.get)`으로 써요 |
| `prices`를 출력하니 `None`이에요 | `prices = prices.sort()`로 받아서 정렬한 리스트가 사라졌어요. `prices`를 만든 셀을 다시 실행한 뒤 `prices.sort()`만 써요 |
| `['10', '100', '9']` 순서예요 | 글자는 앞 글자부터 비교해요. `key=int`를 넣어요 |
| `TypeError: '<' not supported between instances of 'str' and 'int'` | 숫자와 글자를 섞었어요. `max`를 썼으면 `'<'` 자리에 `'>'`가 나와요. 글자가 `"5000"`처럼 숫자 모양이면 `key=int`를 넣고, 이름이 섞였으면 리스트에서 먼저 빼요 |
| `TypeError: len() takes exactly one argument (0 given)` | `key`에 괄호를 붙였어요. `key=len`처럼 이름만 적어요 |
| `NameError: name 'kv' is not defined` | `lambda kv:`를 빠뜨렸어요. `key=lambda kv: kv[1]`로 써요 |
| `TypeError: sorted expected 1 argument, got 2` | `key=`를 빠뜨렸어요. `sorted(sales, key=sales.get)`으로 써요 |
| `TypeError: '>' not supported between instances of 'builtin_function_or_method' and 'dict'` | `max(sales, sales.get)`처럼 `key=`를 빠뜨렸어요. `max(sales, key=sales.get)`으로 써요 |
| `ValueError: max() iterable argument is empty` | 빈 리스트에 `max`를 썼어요. `default=0`을 넣어요 |

순서가 기대와 다르면 `list(map(len, names))`처럼 `key`에 넣은 함수의 결과를 먼저 출력해 봐요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, key 파이프 그림, 튜플 칸)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-sorting-slides.html  배포용 HTML
python-sorting-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/sorting-demo > /tmp/sorting-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-sorting-slides.html
node ../tools/export.js slides python-sorting-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요.

범위: `.lower()`는 이 챕터에서 처음 보여 줘요. `operator.itemgetter`, `functools.cmp_to_key`, `zip()`, 딕셔너리 컴프리헨션(23)은 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 10강 · 람다와 map, filter](../21-python-lambda) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 12강 · 리스트 컴프리헨션 →](../23-python-comprehension)

<!-- /curriculum:nav -->
