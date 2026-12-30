# FastAPI 4강 · 경로와 쿼리 매개변수

> 3강에서 만든 `~/shop-api`는 상품 목록 하나만 돌려줬어요. 상품 하나를 보려고 `/products/1`을 부르면 404이고, 번호마다 함수를 만들면 상품이 늘 때마다 함수도 늘어요. 이번 챕터는 주소에 든 값을 함수의 매개변수로 받아요. 경로 칸의 값은 `@app.get("/products/{product_id}")`와 `product_id: int`로, 물음표 뒤 쿼리 칸의 값은 `maxPrice: int | None = None`으로 받아요. 타입 힌트를 붙이면 FastAPI가 글자를 숫자로 바꾸고, 못 바꾸면 422로 막아요. 그 422의 `detail`을 읽는 법과, 2강에서 연습 서버에 보내던 curl을 우리 서버에 그대로 보내 보는 것까지 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/132-fastapi-params/fastapi-params-slides.html) · [PDF 받기](https://axroadmap.com/decks/132-fastapi-params/fastapi-params-slides.pdf) | [FastAPI 3강 · 첫 FastAPI 서버](../131-fastapi-first) | [FastAPI 5강 · POST와 Pydantic으로 주문 받기](../133-fastapi-body) |

<!-- /curriculum:top -->

## 학습 목표

- 주소 `/products/3?maxPrice=5000`을 경로 칸과 쿼리 칸으로 나누고, 각 값이 어느 매개변수로 들어가는지 말할 수 있어요.
- 데코레이터 주소의 `{product_id}`와 함수 매개변수 `product_id`의 이름을 맞춰 경로 매개변수를 받아요.
- 타입 힌트 없이 받은 `product_id`가 글자 `"3"`이라 비교가 늘 `False`가 되는 함정을 서버 터미널의 `type()`으로 찾아요.
- `product_id: int`를 붙이면 FastAPI가 값을 숫자로 바꾸고, 못 바꾸면 함수를 부르지 않고 422를 돌려준다는 것을 확인해요.
- 422 본문 `detail`의 `type`, `loc`, `msg`, `input`을 읽고 무엇을 고칠지 정해요.
- 주소에 없는 매개변수가 쿼리 매개변수가 된다는 것, 기본값이 있으면 선택이고 없으면 필수라는 것을 실제 응답으로 보여 줄 수 있어요.
- 하나를 가리킬 때는 경로, 고르는 조건은 쿼리로 나눠 주소를 짜요.

## 시작하기 전에

- 3강을 마친 `~/shop-api`에서 시작해요. `main.py`에는 `@app.get("/")`와 `@app.get("/products")` 두 함수가 있어요.
- 서버는 3강처럼 `uv run fastapi dev`로 켜 둬요. 파일을 저장하면 서버가 알아서 다시 켜져요.
- 터미널은 두 개를 써요. 하나는 서버, 다른 하나는 고객 역할로 curl을 쳐요(2강과 같아요).
- 2강의 주소 읽기와 4xx, 1강의 타입 힌트와 `X | None`, 파이썬 프로그래밍 2강의 `for`, 6강의 `if`, 9강의 기본값, 12강의 리스트 컴프리헨션을 배운 것으로 써요.
- Mac(zsh)은 `?`가 든 주소를 큰따옴표로 감싸요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 매개변수가 필요한가요 | 3~5 | `/products/1`의 404, 번호마다 함수 만들기, 상품 100개와 가격 조건, 주소를 잘라 매개변수에 넣는 큰 그림 |
| 2 · 경로 매개변수 | 6~9 | `{product_id}`와 `product_id` 이름 짝, `/products/3`의 3이 들어가는 길, `for`로 찾기, 없는 9번의 200 |
| 3 · 타입 힌트가 하는 일 | 10~13 | 힌트 없는 `product_id`는 `"3"`, `3 == "3"`은 False, `: int`로 숫자 받기, 1강 힌트·FastAPI·TypeScript 비교 |
| 4 · 422 읽기 | 14~16 | `/products/abc`의 422, `detail`의 네 칸, 4xx 묶음과 2강의 `error` |
| 5 · 쿼리 매개변수 | 17~21 | 주소에 없는 이름은 쿼리, `None`과 숫자, 컴프리헨션으로 거르기, 필수로 바꾸면 422 missing, `?maxPrice=abc`의 422 |
| 6 · 경로와 쿼리 나눠 쓰기 | 22~23 | 언제 무엇을 쓰나, `/docs`의 매개변수 칸(재구성 그림) |
| 7 · 자주 나는 오류와 함정 | 24~27 | `{id}`와 `product_id` 이름 다름, `maxprice` 대소문자, 끝 `/`의 307, zsh의 `?` |
| 8 · 실제 상황 | 28~30 | 5000원 이하 상품만(2강 curl 그대로), 2강 curl 다섯 줄 맞춰 보기, 목록에서 고르고 번호로 보기 |
| 정리 | 31~33 | 막힐 때 보는 표, 언제 쓰나요와 다음 강의, 끝 코드 |

## 핵심 개념

### 주소 하나에서 값을 어떻게 꺼내나요? (1~2파트)

```mermaid
flowchart LR
    A["localhost:8000<br/>/products/3"] -->|"경로 칸의 3"| B["def read_product(<br/>product_id: int)"] --> C["product_id = 3"]:::hot
    D["localhost:8000<br/>/products?maxPrice=5000"] -->|"쿼리 칸의 5000"| E["def read_products(<br/>maxPrice: ...)"] --> F["maxPrice = 5000"]:::hot
```

2강에서 주소를 조각으로 나눠 읽었어요. 경로는 무엇을, 물음표 뒤의 쿼리는 어떤 조건으로를 말해요. FastAPI는 주소를 잘라서 이 값을 함수의 매개변수에 넣어 줘요. 우리는 함수에 매개변수를 적기만 하면 돼요.

경로 매개변수는 데코레이터 주소에 중괄호로 이름을 적고, 함수에도 같은 이름을 적어요.

```python
@app.get("/products/{product_id}")
def read_product(product_id: int):
    for m in products:
        if m["id"] == product_id:
            return m
    return {"message": f"{product_id}번 상품은 없어요"}
```

`/products/3`을 부르면 `/products/`까지 같은지 보고, 그 뒤의 `3`을 `product_id`에 넣어요. `for` 문이 상품을 하나씩 보다가 id가 3인 필통에서 `return m`으로 끝나요. 없는 9번은 넷을 다 보고 마지막 줄이 `9번 상품은 없어요`를 돌려줘요. 그런데 상태 줄은 `200 OK`예요. 2강 연습 서버는 같은 요청에 404를 줬어요. 함수에서 404를 돌려주는 법은 6강에서 배워요.

### 타입 힌트 하나를 빼면 왜 늘 없다고 하나요? (3파트)

주소는 처음부터 끝까지 글자예요. `def read_product(product_id):`처럼 힌트를 빼면 FastAPI는 글자를 그대로 넘겨요. 함수 첫 줄에 `print("product_id:", product_id, type(product_id))`를 넣고 `/products/3`을 부르면, 고객 터미널에는 `{"message":"3번 상품은 없어요"}`가, 서버 터미널에는 이렇게 찍혀요.

```
product_id: 3 <class 'str'>
 ▕  127.0.0.1:49872 - "GET /products/3 HTTP/1.1" 200
```

products의 id는 숫자 `3`이고 product_id는 글자 `"3"`이라서 `==`가 늘 False예요. 오류 없이 틀린 답이 와서 찾기 어려워요. `product_id: int`를 붙이고 저장하면 같은 요청에 필통이 오고, 서버 터미널은 `product_id: 3 <class 'int'>`로 바뀌어요.

| | FastAPI 1강 · 파이썬 함수 | 오늘 · FastAPI 매개변수 | React 4강 · TypeScript |
| --- | --- | --- | --- |
| 언제 검사하나요 | 검사하지 않아요 | 요청이 올 때마다 | 실행 전에 tsc와 VS Code가 |
| 틀린 값이 오면 | 그대로 실행돼요 | 422로 막아요. 함수는 안 불려요 | 빨간 밑줄과 빌드 오류 |
| 값을 바꾸나요 | 안 바꿔요 | `"3"`을 `3`으로 바꿔요 | 안 바꿔요 |

### 422가 오면 어디부터 보나요? (4파트)

`/products/abc`를 보내면 `422 Unprocessable Content`가 와요. 받긴 했는데 처리할 수 없는 내용이라는 뜻이에요. 본문은 한 줄로 와요.

```
{"detail":[{"type":"int_parsing","loc":["path","product_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}
```

| 칸 | 값 | 뜻 |
| --- | --- | --- |
| `type` | `int_parsing` | 정수로 바꾸는 검사에서 걸렸어요 |
| `loc` | `["path", "product_id"]` | 경로에서 꺼낸 `product_id`예요. 쿼리면 첫 칸이 `query`예요 |
| `msg` | `Input should be a valid integer, …` | 정수여야 하는데 글자를 정수로 바꿀 수 없어요 |
| `input` | `abc` | 고객이 실제로 보낸 값이에요 |

422도 4xx라서 요청을 보낸 쪽이 고쳐요. 2강 연습 서버는 오류를 `error` 칸에 문장 하나로 줬고, FastAPI는 `detail` 칸에 목록으로 줘요. 이때 서버 터미널에는 함수 안의 `print`가 찍히지 않아요. FastAPI가 함수를 부르기 전에 막았기 때문이에요.

### 쿼리 매개변수는 어디에 적나요? (5파트)

```python
@app.get("/products")
def read_products(maxPrice: int | None = None):
    if maxPrice is None:
        return products
    return [m for m in products if m["price"] <= maxPrice]
```

데코레이터 주소 `/products`에는 `maxPrice`가 없어요. 주소에 없는 매개변수는 쿼리에서 꺼내요. `int | None`은 숫자이거나 없음, `= None`은 기본값이에요. 기본값이 있으면 고객이 안 보내도 되고, 그때는 `None`이 들어가서 상품 전체를 돌려줘요.

`is None`은 값이 없는지 물을 때 써요. `if not maxPrice:`로 물으면 0도 없음으로 읽어요(파이썬 프로그래밍 6강에서 0은 False). 실제로 그렇게 바꾸고 `?maxPrice=0`을 보냈더니 상품 넷이 다 왔고, `is None`으로 되돌리니 `[]`가 왔어요.

기본값 `= None`을 지우면 필수가 돼요. 그러면 쿼리 없이 `/products`를 부를 때 422가 와요.

```
{"detail":[{"type":"missing","loc":["query","maxPrice"],"msg":"Field required","input":null}]}
```

### 경로와 쿼리는 언제 무엇을 쓰나요? (6파트)

| | 경로 매개변수 | 쿼리 매개변수 |
| --- | --- | --- |
| 주소 | `/products/3` | `/products?maxPrice=5000` |
| 데코레이터 | `"/products/{product_id}"` | `"/products"` (이름을 안 적어요) |
| 함수 | `product_id: int` | `maxPrice: int \| None = None` |
| 안 보내면 | 주소가 달라져서 다른 함수가 받아요 | 기본값이 들어가요. 기본값이 없으면 422 |
| 언제 | 하나를 가리킬 때 (3번 상품, 7번 주문) | 거르기, 정렬처럼 고르는 조건 |

`/docs`를 열면 GET `/products`에는 `maxPrice` 칸이 `(query)`로, GET `/products/{product_id}`에는 `product_id` 칸이 `(path)`와 `* required`로 생겨요.

## 실습

수정할 파일은 `~/shop-api/main.py` 하나예요. 서버는 `uv run fastapi dev`로 켜 두고, 다른 터미널에서 curl을 쳐요.

### 1. 경로 매개변수 더하기

`read_products` 아래에 함수 하나를 더해요.

```python
@app.get("/products/{product_id}")
def read_product(product_id: int):
    for m in products:
        if m["id"] == product_id:
            return m
    return {"message": f"{product_id}번 상품은 없어요"}
```

저장하면 서버 터미널에 노란 막대와 `WatchFiles detected changes in 'main.py'. Reloading...`이 찍히고 다시 켜져요.

```bash
curl localhost:8000/products/3
```

```
{"id":3,"name":"필통","price":5500,"soldOut":false}
```

```bash
curl -i localhost:8000/products/9
```

```
HTTP/1.1 200 OK
date: Mon, 21 Dec 2026 06:16:43 GMT
server: uvicorn
content-length: 38
content-type: application/json

{"message":"9번 상품은 없어요"}
```

### 2. 422 일부러 만들어 보기

```bash
curl localhost:8000/products/abc
```

```
{"detail":[{"type":"int_parsing","loc":["path","product_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}
```

### 3. 쿼리 매개변수 더하기

`read_products`를 이렇게 바꿔요. 3강의 `return products`가 `if` 안으로 들어가요.

```python
@app.get("/products")
def read_products(maxPrice: int | None = None):
    if maxPrice is None:
        return products
    return [m for m in products if m["price"] <= maxPrice]
```

2강에서 연습 서버에 보내던 줄을 그대로 보내요.

```bash
curl "localhost:8000/products?maxPrice=5000"
```

```
[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},{"id":2,"name":"볼펜","price":5000,"soldOut":true},{"id":4,"name":"가위","price":4800,"soldOut":false}]
```

```bash
curl "localhost:8000/products?maxPrice=abc"
```

```
{"detail":[{"type":"int_parsing","loc":["query","maxPrice"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}
```

여기까지 치면 `main.py`가 이 챕터의 끝 코드와 같아요. 5강은 이 코드에서 시작해요.

### 변형: 힌트를 빼고 print로 들여다보기

`read_product`를 잠깐 이렇게 바꾸고 저장해요.

```python
@app.get("/products/{product_id}")
def read_product(product_id):
    print("product_id:", product_id, type(product_id))
    for m in products:
        if m["id"] == product_id:
            return m
    return {"message": f"{product_id}번 상품은 없어요"}
```

`curl localhost:8000/products/3`을 보내기 전에 무엇이 올지 먼저 적어 보세요. 실제로는 `{"message":"3번 상품은 없어요"}`가 오고, 서버 터미널에 `product_id: 3 <class 'str'>`가 찍혀요. `product_id: int`로 되돌리면 `<class 'int'>`와 필통이 와요. 확인이 끝나면 `print` 줄을 지우고 힌트를 되돌려 끝 코드로 맞춰요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run fastapi dev` | 개발 서버 켜기. 저장하면 다시 켜져요 |
| `@app.get("/products/{product_id}")` | 주소의 바뀌는 칸에 이름 붙이기 |
| `def read_product(product_id: int):` | 같은 이름의 경로 매개변수를 숫자로 받기 |
| `def read_products(maxPrice: int \| None = None):` | 주소에 없는 이름을 쿼리 매개변수로, 기본값으로 선택 |
| `curl localhost:8000/products/3` | 경로 매개변수 보내기 |
| `curl "localhost:8000/products?maxPrice=5000"` | 쿼리 매개변수 보내기(따옴표로 감싸기) |
| `curl -i localhost:8000/products/abc` | 422와 상태 줄 보기 |
| `curl -L localhost:8000/products/` | 307의 location을 따라가기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `{"detail":"Not Found"}` (404) | 그 주소의 함수가 없어요 | 데코레이터 주소와 부른 주소의 철자를 맞춰요 |
| 있는 번호인데 `{"message":"3번 상품은 없어요"}` | `product_id`에 힌트가 없어 글자 `"3"`이에요 | `product_id: int`를 붙여요. 서버 터미널에 `type()`을 찍어 보면 `<class 'str'>`이에요 |
| `422` · `"loc":["path","product_id"]` | 경로 값이 정수가 아니에요(`abc`, `2.5`) | 주소에 정수를 넣어요 |
| `422` · `"type":"missing","loc":["query","maxPrice"]` | 기본값 없는 쿼리 매개변수를 안 보냈어요 | `?maxPrice=5000`을 붙이거나 `= None`을 붙여요 |
| `422` · `"loc":["query","product_id"]` | 데코레이터는 `{id}`, 매개변수는 `product_id`로 이름이 달라요 | 두 이름을 똑같이 맞춰요 |
| 조건을 줬는데 상품이 전부 와요 | `?maxprice=5000`처럼 쿼리 이름 대소문자가 달라서 버려졌어요 | `maxPrice` 그대로 적어요 |
| `/products/3?maxPrice=5000`에 5500원 필통이 와요 | `read_product`는 `maxPrice`를 받지 않아서 쿼리를 버려요 | 쿼리는 그 주소의 함수가 받는 이름만 써요 |
| 아무것도 안 나와요 | `/products/`처럼 끝에 `/`를 붙여 `307 Temporary Redirect`가 왔어요 | `/products`로 부르거나 `curl -L`로 따라가요 |
| `zsh: no matches found: localhost:8000/products?maxPrice=5000` | zsh가 `?`를 파일 이름 패턴으로 읽어요 | 주소를 큰따옴표로 감싸요 |
| 없는 9번에 `200 OK` | 함수가 그냥 딕셔너리를 돌려줘요 | 6강에서 404로 고쳐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json           슬라이드 순서와 파트 구분
  *.html              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py             ~/shop-api를 새로 만들고 단계별 main.py로 fastapi dev를 켜서 curl, zsh 장면을 실제로 실행해 out/res.json에 모아요
  out/res.json        실제 출력
  gen.py              장 생성(base.py, slides.py, slides2.py를 읽어요. 2강의 실제 출력 ../130-http-rest/tools/out/res.json도 읽어요)
  base.py             2강 base.py 복사본 + 파이썬 문법 색(py_lines)
fastapi-params-slides.html  배포용 HTML
fastapi-params-slides.pdf   슬라이드 PDF
```

출력은 `tools/demo.py`가 임시 폴더에 `uv init --no-package shop-api`, `uv add "fastapi[standard]"`로 프로젝트를 만들고, 3강 끝 코드에서 시작해 단계마다 `main.py`를 바꿔 저장하며 `uv run fastapi dev`가 다시 켜지기를 기다린 뒤 curl을 보내 모아요. 마지막 `main.py`는 4강 끝 코드와 글자 하나까지 같은지 확인해요(`end_matches_s132`). 기준 버전은 FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, uv 0.14.0, Python 3.15.3, curl 8.5.0, zsh 5.9예요. 터미널 경로는 `/Users/haneul/shop-api`로 바꿨고, 서버 로그의 포트 번호와 `date` 헤더는 실행할 때마다 달라요.

8000번은 다른 작업과 같이 쓰니 데모 전체를 잠금으로 감싸요.

```bash
flock /tmp/cafe-8000.lock python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-params-slides.html
node ../tools/export.js slides fastapi-params-slides.pdf
```

- 한 줄로 오는 JSON 응답은 슬라이드 폭에 맞춰 쉼표 뒤에서 줄을 나눠 보여 줬어요. 글자는 그대로예요.
- 15쪽 `detail` 카드는 실제 응답 한 줄을 들여쓰기만 해서 펼친 거예요.
- 9쪽 두 터미널은 헤더 줄을 빼고 상태 줄과 본문만 남겼어요.
- 9, 16, 21, 28, 29쪽의 2강 연습 서버 출력은 2강 덱을 만들 때 실제로 실행한 `../130-http-rest/tools/out/res.json`에서 가져왔어요.
- 재구성 그림: 23쪽 `/docs`는 서버가 실제로 돌려준 `/openapi.json`의 `parameters`(이름, `in`, `required`, `schema`)를 Swagger UI 모양으로 다시 그렸어요. 칸 이름과 타입 글자는 Mac 브라우저의 실제 `/docs`와 맞춰 봤어요. 4, 8, 11, 19쪽은 코드가 도는 순서를 그린 그림이고 실행 결과는 옆 장의 터미널이에요.
- 24쪽 `{id}` 장의 `"in": "query"`는 그 코드로 켠 서버의 실제 `/openapi.json`에서 옮겼어요.
- 서버 터미널의 줄은 Mac에서 `fastapi dev`를 가상 터미널에 붙여 다시 받았어요. 출력을 파일로 받으면 색 막대(`▕`) 대신 `INFO:`가 찍혀서 수강생 화면과 달라요. Windows 명령은 실행해 보지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 3강 · 첫 FastAPI 서버](../131-fastapi-first) · [커리큘럼](../README.md) · [다음: FastAPI 5강 · POST와 Pydantic으로 주문 받기 →](../133-fastapi-body)

<!-- /curriculum:nav -->
