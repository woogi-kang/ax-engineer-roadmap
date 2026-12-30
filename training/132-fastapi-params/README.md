# FastAPI 4강 · 경로와 쿼리 매개변수

> 3강의 서버에서 상품 정보를 받으려면 `/products`로 목록 전체를 요청해야 해요. 주소에 든 상품 번호와 가격 조건을 함수의 매개변수로 받으면, 함수 두 개로 상품 하나만 조회하거나 5,000원 이하 상품만 골라 보낼 수 있어요. FastAPI는 매개변수의 타입 힌트를 보고 주소의 문자열을 숫자로 바꾸고, 바꿀 수 없으면 422로 응답해요. 422 응답에서 틀린 값을 찾아 고치고, 2강에서 연습 서버에 보낸 curl 명령을 우리 서버에도 보내서 결과를 비교해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/132-fastapi-params/fastapi-params-slides.html) · [PDF 받기](https://axroadmap.com/decks/132-fastapi-params/fastapi-params-slides.pdf) | [FastAPI 3강 · 첫 FastAPI 서버](../131-fastapi-first) | [FastAPI 5강 · POST와 Pydantic으로 주문 받기](../133-fastapi-body) |

<!-- /curriculum:top -->

## 학습 목표

- 주소 `/products/3?maxPrice=5000`을 경로와 쿼리로 나누고, 각 값이 어느 매개변수로 들어가는지 설명해요.
- 데코레이터 주소의 `{product_id}`와 함수의 매개변수 이름을 맞춰 상품 하나를 조회하는 주소를 만들어요.
- 타입 힌트를 뺐을 때 있는 상품도 찾지 못하는 이유를 서버 터미널에 출력한 `type()`으로 확인하고, `product_id: int`로 고쳐요.
- 422 응답의 `detail`에서 `type`, `loc`, `msg`, `input`을 읽고 고칠 값을 찾아요.
- 기본값이 있는 쿼리 매개변수와 없는 쿼리 매개변수를 만들고, 쿼리를 생략했을 때 응답이 어떻게 다른지 비교해요.
- 하나를 가리키는 값은 경로에, 목록을 거르는 조건은 쿼리에 넣어 주소를 정해요.

## 시작하기 전에

- 3강에서 완성한 `~/shop-api`에 이어서 적어요. `main.py`에는 `@app.get("/")`와 `@app.get("/products")` 함수가 있어요.
- 터미널은 두 개를 써요. 하나에서는 `uv run fastapi dev`로 서버를 실행해 두고, 다른 하나에서 curl로 요청을 보내요. 파일을 저장하면 서버가 다시 시작돼요.
- Mac의 zsh에서는 `?`가 든 주소를 큰따옴표로 감싸요.

| 알고 있어야 하는 것 | 배운 곳 |
| --- | --- |
| 주소의 경로와 쿼리, 4xx 상태 코드 | FastAPI 2강 |
| 타입 힌트, `X \| None` | FastAPI 1강 |
| `type()`과 `int()`, `for`, `if` | 파이썬 프로그래밍 1, 2, 6강 |
| 매개변수의 기본값 | 파이썬 프로그래밍 9강 |
| 리스트 컴프리헨션 | 파이썬 프로그래밍 12강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 매개변수가 필요한 이유 | 3~5 | `/products/1`의 404, 상품마다 함수를 만들었을 때, 주소의 값이 매개변수로 들어가는 그림 |
| 2 · 경로 매개변수 | 6~9 | `{product_id}`와 매개변수 이름 맞추기, `for`로 상품 찾기, 없는 9번에 오는 200 |
| 3 · 타입 힌트가 하는 일 | 10~13 | 타입 힌트를 뺐을 때와 붙였을 때, 파이썬·FastAPI·TypeScript 비교 |
| 4 · 422 응답 읽기 | 14~16 | `/products/abc`의 422, `detail`의 네 필드, 4xx 상태 코드 |
| 5 · 쿼리 매개변수 | 17~21 | `maxPrice`와 기본값, 가격으로 거르기, 쿼리를 빠뜨렸을 때와 `?maxPrice=abc`를 보냈을 때의 422 |
| 6 · 경로와 쿼리 구분하기 | 22~23 | 비교표, `/docs`에 생긴 입력란(다시 그린 그림) |
| 7 · 자주 나는 오류와 함정 | 24~27 | `{id}`와 `product_id`처럼 다른 이름, `maxprice` 대소문자, 주소 끝 `/`의 307, zsh의 `?` |
| 8 · 실무 예제 | 28~30 | 5,000원 이하 상품 받기, 2강의 요청 다섯 개를 두 서버에 보낸 결과, 목록에서 고른 상품 조회하기 |
| 정리 | 31~33 | 막힐 때 보는 표, 하려는 일에 맞는 문법, 완성 코드 |

## 핵심 개념

### 실무 상황 (3~4쪽)

쇼핑몰 앱의 상세 화면에는 고객이 누른 상품 하나의 정보만 있으면 돼요. 하지만 3강에서 만든 서버에는 목록 전체를 보내는 `/products`밖에 없어서 `/products/1`을 요청하면 `404 Not Found`가 와요. 1번과 2번 상품을 보내는 함수를 하나씩 만들어 봤더니, 두 상품은 나왔지만 3번은 여전히 404였어요.

상품이 100개면 함수도 100개를 만들어야 하고, 새 상품을 등록할 때마다 서버 코드도 고쳐야 해요. 가격으로 거르는 화면도 마찬가지예요. 기준이 5,000원에서 4,500원으로 바뀌면 함수가 하나 더 필요해요. 그런데 이 함수들은 주소에 든 숫자만 다르고 하는 일은 모두 같아요.

### 배우는 내용 (5쪽)

주소에서 달라지는 숫자를 매개변수로 받으면 함수를 늘리지 않아도 돼요. `/products/3`의 `3`처럼 경로에 든 값을 받는 매개변수를 경로 매개변수(path parameter), `?maxPrice=5000`처럼 물음표 뒤에 이름과 함께 적은 값을 받는 매개변수를 쿼리 매개변수(query parameter)라고 해요.

```mermaid
flowchart LR
    A["localhost:8000<br/>/products/3"] -->|"경로의 3"| B["def read_product(<br/>product_id: int)"] --> C["product_id = 3"]:::hot
    D["localhost:8000<br/>/products?maxPrice=5000"] -->|"쿼리의 5000"| E["def read_products(<br/>maxPrice: ...)"] --> F["maxPrice = 5000"]:::hot
```

상품 하나를 조회하는 `read_product` 함수를 새로 만들고, 목록을 보내는 `read_products`에는 가격 조건 `maxPrice`를 추가해요. 타입 힌트를 뺀 코드와 잘못된 값을 보낸 요청도 실행해 보고, 서버 터미널과 응답에서 원인을 찾아요.

### 필요한 이유 (3~4, 21쪽)

| 하려는 일 | 주소마다 함수를 만들 때 | 매개변수로 받을 때 |
| --- | --- | --- |
| 상품 100개를 하나씩 조회 | 함수 100개 | `read_product` 하나 |
| 5,000원 이하와 4,500원 이하 조회 | 기준마다 함수 하나 | `read_products` 하나 |
| 새 상품 추가 | 상품과 함수를 모두 추가 | `products`에 상품만 추가 |

값을 숫자로 바꾸고 검사하는 코드도 줄어요. 2강의 연습 서버에는 `?maxPrice=abc`를 막으려고 숫자로 바꾸는 코드와 "maxPrice는 숫자로 적어 주세요"라는 오류 문장이 직접 적혀 있어요. FastAPI에서는 매개변수에 `int`라고만 적으면 돼요. FastAPI가 값을 정수로 바꾸고, 바꿀 수 없으면 오류로 응답해요.

### 경로에서 값 받기 (6~9, 24쪽)

데코레이터의 주소에서 번호가 들어올 자리에 중괄호로 이름을 적고, 함수의 매개변수에도 같은 이름을 적어요.

```python
@app.get("/products/{product_id}")
def read_product(product_id: int):
    for p in products:
        if p["id"] == product_id:
            return p
    return {"message": f"{product_id}번 상품은 없어요"}
```

`/products/3`을 요청하면 FastAPI가 `{product_id}` 자리에 온 값을 꺼내 매개변수 `product_id`에 넣어요. `for` 문은 상품의 id를 하나씩 비교하다가 3번 필통에서 `return p`를 실행해요. 그러면 함수가 끝나고 필통이 응답으로 나가요.

없는 9번을 요청하면 상품 네 개를 모두 비교한 뒤 마지막 줄에서 `9번 상품은 없어요`를 반환해요. 그런데 상태 코드는 `200 OK`예요. 2강의 연습 서버는 같은 요청에 404로 응답했어요. 상태 코드가 200이면 React 14강에서 쓴 `res.ok`가 `true`라서 화면은 상품을 찾은 것으로 처리해요. 6강에서 404로 응답하게 고쳐요.

데코레이터에 `{id}`, 매개변수에 `product_id`처럼 이름을 다르게 적으면 FastAPI는 `product_id`를 쿼리에서 찾아요. 이때 `/products/3`을 요청하면 쿼리의 `product_id`가 빠졌다는 422가 와요.

### 타입 힌트로 정수 받기 (10~13쪽)

주소는 전체가 문자열이라서 경로에서 꺼낸 값도 문자열 `"3"`이에요. 타입 힌트 없이 `def read_product(product_id):`라고 적으면 FastAPI가 이 문자열을 그대로 전달해요. 함수 첫 줄에 `print("product_id:", product_id, type(product_id))`를 넣고 `/products/3`을 요청하면 서버 터미널에 다음과 같이 나와요.

```
product_id: 3 <class 'str'>
 ▕  127.0.0.1:49872 - "GET /products/3 HTTP/1.1" 200
```

`products`의 id는 정수이므로 `3 == "3"`의 결과는 False예요. 네 상품과 비교한 결과가 모두 False라서 필통이 있는데도 `{"message":"3번 상품은 없어요"}`가 와요. `product_id: int`로 고치면 서버 터미널의 타입이 `<class 'int'>`로 바뀌고 필통이 와요.

```mermaid
flowchart LR
    A["주소에서 꺼낸 값"] --> B["FastAPI<br/>int로 바꾸기"]:::hot
    B -->|"3을 받으면"| C["함수 실행"]
    B -->|"abc를 받으면"| D["422 응답"]
```

같은 타입 힌트라도 읽는 프로그램에 따라 하는 일이 달라요.

| | FastAPI 1강 · 파이썬 함수 | FastAPI 4강 · 매개변수 | React 4강 · TypeScript |
| --- | --- | --- | --- |
| 검사하는 때 | 검사하지 않아요 | 요청이 올 때마다 | 실행하기 전에 tsc와 VS Code가 |
| 틀린 값이 오면 | 그대로 실행돼요 | 함수를 실행하지 않고 422로 응답해요 | 빨간 밑줄이 생기고 빌드 오류가 나요 |
| 타입 변환 | 하지 않아요 | `"3"`을 `3`으로 바꿔요 | 하지 않아요 |

### 422 응답에서 원인 찾기 (14~16, 21쪽)

`/products/abc`를 요청하면 상태 줄에 `422 Unprocessable Content`가 나와요. 요청은 받았지만 안에 든 값을 처리할 수 없다는 뜻이에요. 본문의 `detail`은 목록이고, 틀린 값마다 항목이 하나씩 들어 있어요.

```
{"detail":[{"type":"int_parsing","loc":["path","product_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}
```

| 필드 | 값 | 뜻 |
| --- | --- | --- |
| `type` | `int_parsing` | 정수로 바꾸지 못했어요 |
| `loc` | `["path", "product_id"]` | 경로에서 꺼낸 `product_id`에 문제가 있어요 |
| `msg` | `Input should be a valid integer, …` | 정수가 와야 하는데 받은 문자열을 정수로 바꿀 수 없어요 |
| `input` | `abc` | 실제로 받은 값이에요 |

`loc`에서 고칠 위치를 찾고 `input`에서 보낸 값을 확인하세요. `?maxPrice=abc`를 보냈을 때는 `loc`이 `["query", "maxPrice"]`로 오니 쿼리에 적은 값을 고치면 돼요. 422도 4xx라서 요청을 보낸 쪽에서 고쳐요. 화면에 오류 내용을 보여 줄 때는 `detail`을 읽어요. 2강의 연습 서버는 이 내용을 `error`에 담았어요.

### 쿼리로 조건 받기 (17~21, 25쪽)

```python
@app.get("/products")
def read_products(maxPrice: int | None = None):
    if maxPrice is None:
        return products
    return [p for p in products if p["price"] <= maxPrice]
```

데코레이터의 주소에 없는 매개변수는 쿼리에서 찾아요. `int | None`은 정수이거나 None이라는 뜻이고, `= None`은 쿼리를 생략했을 때 들어갈 기본값이에요.

| 요청 | `maxPrice`의 값 | 응답 |
| --- | --- | --- |
| `/products` | `None` | 상품 네 개 |
| `/products?maxPrice=5000` | `5000` | 5,500원 필통을 뺀 세 개 |
| `/products?maxPrice=0` | `0` | 빈 목록 `[]` |
| `/products?maxprice=5000` | `None` | 상품 네 개 |

쿼리 이름은 대소문자를 구분해요. 마지막 요청은 `maxPrice`의 `P`를 소문자로 적어서, 함수가 받지 않는 쿼리가 됐어요. FastAPI는 이런 쿼리를 오류 없이 무시해요. 조건을 보냈는데 목록이 줄지 않으면 쿼리 이름부터 확인하세요.

쿼리를 생략했는지는 `is None`으로 확인해요. `if`는 0도 False로 보기 때문에 `if not maxPrice:`라고 적으면 0을 보냈을 때와 생략했을 때를 구분하지 못해요. 실제로 바꿔서 실행했더니 `?maxPrice=0`에 상품 네 개가 모두 왔어요.

기본값 `= None`을 지우면 `maxPrice`를 꼭 보내야 해요. 쿼리 없이 `/products`를 요청하면 422가 오고, `type`은 `missing`, `loc`은 `["query", "maxPrice"]`예요.

### 장단점 (22~23, 25, 30쪽)

| | 장점 | 단점 |
| --- | --- | --- |
| 경로 매개변수 | 주소만 봐도 몇 번 상품인지 알 수 있어요. 번호를 빼면 목록 주소가 되어서, 번호 없이 `read_product`가 실행되는 일이 없어요 | 생략할 수 없어서 필요할 때만 붙이는 조건에는 맞지 않아요 |
| 쿼리 매개변수 | 필요할 때만 보내면 되고, 조건을 추가해도 `/products` 주소는 그대로예요 | 이름을 틀리거나 함수가 받지 않는 쿼리를 보내도 오류가 나지 않아요. `/products/3?maxPrice=5000`에는 5,500원 필통이 그대로 와요 |
| 타입 힌트 | 변환하고 검사하는 코드를 적지 않아도 되고, `/docs`에도 타입과 필수 여부가 나와요 | 오류 내용이 영어로 와서 고객에게 보여 줄 문장은 화면에서 따로 정해야 해요 |

### 선택 기준 (22, 28~30쪽)

| 하려는 일 | 쓸 것 | 예 |
| --- | --- | --- |
| 번호로 하나를 가리키기 | 경로 매개변수 | 3번 상품 `/products/3`, 7번 주문 `/orders/7` |
| 목록을 거르거나 정렬하기 | 기본값이 있는 쿼리 매개변수 | `/products?maxPrice=5000` |
| 조건이 없으면 처리할 수 없는 조회 | 기본값이 없는 쿼리 매개변수 | `maxPrice: int` |
| 화면에 이미 있는 짧은 목록 거르기 | 서버에 요청하지 않고 화면에서 `filter` | React 11강에서 만든 분류와 가격 필터 |

쇼핑몰 앱에서는 경로와 쿼리를 이어서 써요. `/products?maxPrice=5000`으로 목록을 보여 주고, 고객이 가위를 누르면 `/products/4`로 상세 정보를 받아요.

## 실습

`~/shop-api/main.py`만 고쳐요. 터미널 하나에서 `uv run fastapi dev`로 서버를 실행하고, 다른 터미널에서 curl 명령을 입력해요.

### 1. 경로 매개변수 추가하기

`read_products` 아래에 다음 함수를 추가해요.

```python
@app.get("/products/{product_id}")
def read_product(product_id: int):
    for p in products:
        if p["id"] == product_id:
            return p
    return {"message": f"{product_id}번 상품은 없어요"}
```

저장하면 서버 터미널에 `WatchFiles detected changes in 'main.py'. Reloading...`이 노란 막대와 함께 나오고 서버가 다시 시작돼요.

```bash
curl localhost:8000/products/3
```

```
{"id":3,"name":"필통","price":5500,"soldOut":false}
```

없는 번호를 요청할 때는 `-i`를 붙여 상태 코드도 확인해요.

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

### 2. 잘못된 값을 보내서 422 받기

```bash
curl localhost:8000/products/abc
```

```
{"detail":[{"type":"int_parsing","loc":["path","product_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}
```

### 3. 쿼리 매개변수 추가하기

`read_products` 함수를 다음과 같이 고쳐요. 3강에서 적은 `return products`는 `if` 안으로 들어가요.

```python
@app.get("/products")
def read_products(maxPrice: int | None = None):
    if maxPrice is None:
        return products
    return [p for p in products if p["price"] <= maxPrice]
```

2강에서 연습 서버에 보낸 명령을 우리 서버에 보내요.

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

이제 `main.py`가 이번 강의의 완성 코드와 같아요. 5강은 이 코드에서 시작해요.

### 변형: 타입 힌트를 빼고 값 확인하기

`read_product` 함수를 잠깐 다음과 같이 바꾸고 저장해요.

```python
@app.get("/products/{product_id}")
def read_product(product_id):
    print("product_id:", product_id, type(product_id))
    for p in products:
        if p["id"] == product_id:
            return p
    return {"message": f"{product_id}번 상품은 없어요"}
```

실행하기 전에 `curl localhost:8000/products/3`의 응답을 예상해서 적어 보세요. 응답은 `{"message":"3번 상품은 없어요"}`이고, 서버 터미널에는 `product_id: 3 <class 'str'>`가 나와요. 매개변수를 `product_id: int`로 고쳐서 다시 요청하면 필통이 오고 타입은 `<class 'int'>`로 바뀌어요. 확인을 마치면 `print` 줄을 지우고, 타입 힌트는 붙인 채로 두세요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run fastapi dev` | 개발 서버 실행하기. 파일을 저장하면 다시 시작돼요 |
| `@app.get("/products/{product_id}")` | 주소에서 값을 꺼낼 자리에 이름 붙이기 |
| `def read_product(product_id: int):` | 경로의 값을 정수로 바꿔서 받기 |
| `def read_products(maxPrice: int \| None = None):` | 생략할 수 있는 쿼리 매개변수 받기 |
| `curl localhost:8000/products/3` | 3번 상품 조회하기 |
| `curl "localhost:8000/products?maxPrice=5000"` | 5,000원 이하 상품만 조회하기 |
| `curl -i localhost:8000/products/abc` | 422의 상태 줄과 헤더까지 보기 |
| `curl -L localhost:8000/products/` | 307이 오면 `location`의 주소로 다시 요청하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `{"detail":"Not Found"}` (404) | 요청한 주소를 받는 함수가 없어요 | 데코레이터의 주소와 요청한 주소를 비교해요 |
| 있는 번호인데 `{"message":"3번 상품은 없어요"}` | `product_id`에 타입 힌트가 없어서 정수 id와 문자열을 비교했어요 | `product_id: int`로 고쳐요 |
| `422` · `"loc":["path","product_id"]` | 경로에 `abc`나 `2.5`처럼 정수가 아닌 값이 있어요 | 주소에 정수를 적어요 |
| `422` · `"type":"missing","loc":["query","maxPrice"]` | 기본값이 없는 쿼리 매개변수를 보내지 않았어요 | `?maxPrice=5000`을 붙이거나, 생략해도 되는 값이면 `= None`을 붙여요 |
| `422` · `"loc":["query","product_id"]` | 데코레이터의 `{id}`와 매개변수 `product_id`의 이름이 달라요 | 두 이름을 똑같이 맞춰요 |
| 조건을 보냈는데 상품이 모두 와요 | `?maxprice=5000`처럼 쿼리 이름의 대소문자가 달라서 무시됐어요 | `maxPrice`로 고쳐요 |
| `/products/3?maxPrice=5000`에 5,500원 필통이 와요 | `read_product`에는 `maxPrice` 매개변수가 없어요 | 조건은 `/products` 뒤에 붙여요 |
| curl을 실행했는데 아무것도 출력되지 않아요 | 주소 끝에 `/`를 붙여서 `307 Temporary Redirect`가 왔어요 | `/products`로 요청하거나 `curl -L`을 써요 |
| `zsh: no matches found: localhost:8000/products?maxPrice=5000` | zsh가 `?`를 파일 이름 패턴으로 해석했어요 | 주소를 큰따옴표로 감싸요 |
| 없는 9번을 요청해도 `200 OK`가 와요 | 함수가 딕셔너리를 반환하면 기본 상태 코드가 200이에요 | 6강에서 404로 고쳐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json           슬라이드 순서와 파트 구분
  *.html              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py             ~/shop-api를 새로 만들고 단계별 main.py로 fastapi dev를 실행해 curl과 zsh 결과를 out/res.json에 저장해요
  out/res.json        실제 출력
  gen.py              슬라이드 생성(base.py, slides.py, slides2.py와 2강의 ../130-http-rest/tools/out/res.json을 읽어요)
  base.py             2강 base.py 복사본에 파이썬 문법 색(py_lines)을 추가한 파일
fastapi-params-slides.html  배포용 HTML
fastapi-params-slides.pdf   슬라이드 PDF
```

`tools/demo.py`는 임시 폴더에서 `uv init --no-package shop-api`와 `uv add "fastapi[standard]"`로 프로젝트를 만들어요. 3강 완성 코드에서 시작해 단계마다 `main.py`를 바꿔 저장하고, `uv run fastapi dev`가 다시 시작된 뒤 curl을 보내 결과를 모아요. 마지막 `main.py`가 4강 완성 코드와 똑같은지도 확인해요(`end_matches_s132`). 기준 버전은 FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, uv 0.14.0, Python 3.15.3, curl 8.5.0, zsh 5.9예요. 터미널의 경로는 `/Users/haneul/shop-api`로 바꿨고, 서버 기록의 포트 번호와 `date` 헤더는 실행할 때마다 달라요.

8000번 포트는 다른 작업도 함께 쓰므로 데모를 실행하는 동안 잠가 둬요.

```bash
flock /tmp/cafe-8000.lock python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-params-slides.html
node ../tools/export.js slides fastapi-params-slides.pdf
```

- 한 줄로 오는 JSON 응답은 슬라이드 폭에 맞춰 쉼표 뒤에서 줄을 나눴어요. 내용은 바꾸지 않았어요.
- 15쪽의 `detail` 카드는 실제 응답 한 줄에 들여쓰기만 넣은 거예요.
- 9쪽의 두 터미널에는 헤더를 빼고 상태 줄과 본문만 남겼어요.
- 9, 16, 21, 28, 29쪽에 나오는 2강 연습 서버의 출력은 2강 슬라이드를 만들 때 실행한 `../130-http-rest/tools/out/res.json`에서 가져왔어요.
- 23쪽의 `/docs`는 서버가 보낸 `/openapi.json`의 `parameters`(이름, `in`, `required`, `schema`)를 Swagger UI 모양으로 다시 그린 그림이에요. 입력란 이름과 타입은 Mac 브라우저에서 연 실제 `/docs`와 비교했어요. 4, 8, 11, 19쪽은 실행 순서와 비교 과정을 그린 그림이고, 실행 결과는 옆 장의 터미널에 있어요.
- 24쪽의 `"in": "query"`는 두 이름이 다른 코드로 서버를 실행하고 실제 `/openapi.json`에서 옮겼어요.
- 서버 터미널의 줄은 Mac에서 `fastapi dev`를 가상 터미널에 연결해 받았어요. 출력을 파일로 받으면 색 막대(`▕`) 대신 `INFO:`가 나와서 수강생 화면과 달라요. Windows 명령은 실행해 보지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 3강 · 첫 FastAPI 서버](../131-fastapi-first) · [커리큘럼](../README.md) · [다음: FastAPI 5강 · POST와 Pydantic으로 주문 받기 →](../133-fastapi-body)

<!-- /curriculum:nav -->
