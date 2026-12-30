# FastAPI 5강 · POST와 Pydantic으로 주문 받기

> 2강에서 연습 서버에 보낸 주문 요청을 `~/shop-api` 서버에 보내면 지금은 `404 Not Found`가 와요. 이 서버에 `POST /orders`를 추가해 주문을 받고, 상품 번호가 없거나 수량이 틀린 주문은 Pydantic 모델로 검사해서 422로 막아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/133-fastapi-body/fastapi-body-slides.html) · [PDF 받기](https://axroadmap.com/decks/133-fastapi-body/fastapi-body-slides.pdf) | [FastAPI 4강 · 경로와 쿼리 매개변수](../132-fastapi-params) | [FastAPI 6강 · 응답 모델과 상태 코드](../134-fastapi-errors) |

<!-- /curriculum:top -->

## 학습 목표

- 새 주문을 쿼리 대신 본문에 담는 이유를 서버 기록과 주소 길이를 들어 설명해요.
- `class OrderIn(BaseModel):`에 필드 이름과 타입을 적고, 필드 이름을 JSON과 똑같이 `productId`로 쓰는 이유를 말해요.
- `@app.post("/orders")`와 `def create_order(order: OrderIn):`으로 본문을 받고, `order.productId`처럼 값을 꺼내 새 주문을 `orders`에 추가해요.
- `qty: int = Field(default=1, ge=1, le=10)`으로 기본값과 범위를 정해요.
- 422 응답의 `type`과 `loc`를 읽고 `missing`, `int_parsing`, `less_than_equal`, `json_invalid`, `model_attributes_type`의 원인을 구분해요.
- `/docs`에 나온 요청 본문과 `OrderIn` 스키마가 클래스에서 만들어진 것을 확인해요.
- 값을 경로, 쿼리, 본문 가운데 어디에 담을지 골라요.

## 시작하기 전에

- FastAPI 4강을 마친 `~/shop-api`에서 시작해요. `main.py`에 상품 네 개와 `GET /`, `GET /products`(쿼리 `maxPrice`), `GET /products/{product_id}`가 있어요.
- FastAPI 1강의 타입 힌트와 `json.loads`, 2강의 HTTP 요청과 curl 옵션(`-X`, `-H`, `-d`, `--json`), 3강의 `uv run fastapi dev`와 `/docs`, 4강의 매개변수와 422를 알고 있어야 해요. 클래스와 상속은 파이썬 프로그래밍 13~16강, `res.ok`는 React 14강에서 배웠어요.
- 새로 설치할 것은 없어요. Pydantic은 3강에서 `uv add "fastapi[standard]"`를 실행할 때 함께 설치됐어요.
- 터미널을 두 개 열어요. 한쪽에서는 `~/shop-api`에서 `uv run fastapi dev`로 서버를 실행하고, 다른 쪽에서는 curl로 요청을 보내요.
- Windows에서는 Git Bash를 써요. PowerShell의 `curl`은 이름만 같은 다른 명령이라 `-X`와 `-d`를 인식하지 못해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 본문으로 받는 이유 | 3~7 | 2강의 주문 요청에 온 404, 쿼리로 받았을 때 남는 서버 기록, 본문으로 보냈을 때의 422, 요청이 저장되기까지의 순서 |
| 2 · BaseModel로 본문 받기 | 8~13 | `class OrderIn(BaseModel)`, 필드 이름 `productId`, `@app.post`와 모델 매개변수, 첫 주문, `order.productId`, `GET /orders` |
| 3 · 기본값과 Field | 14~17 | `qty: int = 1`, 그대로 저장되는 50개와 -3개, `Field(default=1, ge=1, le=10)`, 범위를 벗어난 주문의 422 |
| 4 · 422 읽기 | 18~21 | `detail`의 type·loc·msg·input, `int_parsing`과 `json_invalid`, Content-Type이 없을 때(415와 422), 문자열 `"2"`를 정수로 바꾸기 |
| 5 · /docs에서 본문 보기 | 22~23 | Request body와 예시 값, Schemas의 OrderIn(재구성 그림) |
| 6 · fetch와 앞 강의 비교 | 24~27 | 2강의 fetch 코드로 주문하기, fetch의 422와 `res.ok`, 경로·쿼리·본문 고르기, 직접 작성한 검사와 비교 |
| 7 · 오류와 함정 | 28~31 | `order["productId"]`의 500, 저장하면 사라지는 주문, 없는 상품과 품절 볼펜 주문, 201 대신 오는 200 |
| 8 · 실제 상황 | 32~34 | 스프링노트 2개 주문하고 조회하기, 수량을 빼고 주문하기, `--json`으로 주문 세 건 보내기 |
| 정리 | 35~36 | 오류 메시지 표, 하려는 일과 쓰는 코드, 6강 예고 |

## 핵심 개념

### 실무 상황 (15쪽)

상품 목록만 보내던 서버에 주문 기능을 붙이면, 앱과 웹에서 들어온 값을 서버에 저장하게 돼요. 앱 화면에서 수량을 1개부터 10개까지만 고르게 만들어도 안심할 수는 없어요. 서버 주소를 아는 사람은 앱을 거치지 않고 curl로도 주문을 보낼 수 있으니까요. 화면 코드에 실수가 있으면 상품 번호가 빠지거나 수량 자리에 `"두 개"`라는 글자가 들어오기도 해요.

수량이 정수인지만 확인하는 서버에 스프링노트 50개와 -3개를 주문했더니, 두 주문이 모두 저장됐어요.

```
{"id":2,"productId":1,"qty":50,"status":"접수"}
{"id":3,"productId":1,"qty":-3,"status":"접수"}
```

스프링노트는 한 개에 4,500원이라서, -3개 주문까지 매출에 더하면 합계가 13,500원 줄어요.

### 배우는 내용 (7쪽)

요청 본문(request body)은 HTTP 요청에서 헤더 다음에 오는 데이터예요. 2강에서 curl의 `-d` 뒤에 적은 JSON이 본문이었어요. FastAPI에서는 본문에 필요한 값을 클래스로 적고, 검사는 Pydantic에 맡겨요. Pydantic은 데이터의 타입과 범위를 검사하는 파이썬 라이브러리예요. Pydantic의 `BaseModel`을 상속한 클래스를 모델이라고 하고, 모델에 적은 `productId`와 `qty` 같은 값을 필드라고 해요.

```mermaid
flowchart LR
    Q["요청 본문<br/>JSON"] --> O["OrderIn으로<br/>필드, 타입, 범위 검사"]:::hot
    O -->|"통과"| C["create_order(order)<br/>orders에 추가"] --> R["응답 JSON"]
    O -->|"실패"| E["422<br/>함수는 실행 안 함"]
```

주문 모델 `OrderIn`을 만들어 `POST /orders`에 연결하고, 수량의 기본값과 범위를 정해요. 그다음 일부러 틀린 본문을 보내 422 응답에서 원인을 찾아요.

### 필요한 이유 (27쪽)

모델을 쓰지 않아도 1강에서 배운 `json.loads`와 `if`로 본문을 검사할 수 있어요. 직접 작성한 함수(코드는 슬라이드 27쪽)와 `OrderIn`에 같은 본문 여섯 개를 넣어 비교했어요.

| 보낸 본문 | 직접 작성한 함수 (18줄) | `OrderIn` (3줄) |
| --- | --- | --- |
| `{"productId": 1, "qty": 2}` | 통과 | 통과 |
| `{"qty": 2}` | productId가 빠졌어요 | `missing` |
| `{"productId": 1, "qty": "두 개"}` | qty는 숫자예요 | `int_parsing` |
| `{"productId": 1, "qty": 50}` | qty는 1부터 10까지예요 | `less_than_equal` |
| `{'productId': 1, 'qty': 2}` | 본문이 JSON 형식이 아니에요 | `json_invalid` |
| `{"productId": 1, "qty": "2"}` | 통과, qty는 정수 2 | 통과, qty는 정수 2 |

여섯 본문의 통과와 실패는 두 방법이 똑같아요. 차이는 배송지나 쿠폰 번호 같은 항목을 추가할 때 커져요. 직접 작성한 함수에는 항목마다 `if`와 오류 문구를 더 써야 하지만, 모델에는 필드를 한 줄씩 추가하면 돼요.

### 주문을 본문에 담는 이유 (3~6쪽)

4강에서 배운 쿼리로도 주문을 받을 수 있어요. 매개변수를 `productId: int, qty: int = 1`로 적은 함수에 `POST /orders?productId=1&qty=2`를 보내면 주문이 만들어져요. 하지만 서버 기록에 주문 내용까지 남아요.

```
 ▕  127.0.0.1:54523 - "POST /orders?productId=1&qty=2 HTTP/1.1" 200
```

배송지나 전화번호까지 쿼리로 보내면 개인정보가 서버 기록에 쌓여요. 항목이 늘 때마다 주소도 길어지는데, 너무 긴 주소는 서버가 받지 않아요. 본문에 담으면 기록에는 `POST /orders`만 남고, 항목이 늘어도 주소는 바뀌지 않아요.

### BaseModel로 본문 받기 (8~13쪽)

```python
class OrderIn(BaseModel):
    productId: int
    qty: int
```

필드는 1강의 타입 힌트처럼 `이름: 타입`으로 적어요. `__init__`은 `BaseModel`이 만들어 주니 따로 적지 않아요. 파이썬에서는 이름을 `product_id`처럼 짓는 편이지만, 여기서는 JSON의 이름인 `productId`를 그대로 써요. FastAPI가 두 이름을 글자 그대로 비교하기 때문이에요. 모델의 필드만 `product_id`로 바꾸고 `productId`가 든 요청을 보내면, 본문에 `product_id`가 없다는 422가 와요.

```python
@app.post("/orders")
def create_order(order: OrderIn):
    new = {
        "id": len(orders) + 1,
        "productId": order.productId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
```

매개변수의 타입이 모델이면 FastAPI는 본문에서 값을 읽어요. 검사를 통과한 본문은 `OrderIn` 객체가 되어 `order`에 들어오고, 함수에서는 `order.productId`처럼 점으로 값을 꺼내요. 검사에 실패하면 이 함수는 실행되지 않아요.

### 기본값과 범위 정하기 (14~17, 23쪽)

| `qty`를 적는 방법 | 수량을 뺀 주문 | 50개 주문 | -3개 주문 |
| --- | --- | --- | --- |
| `qty: int` | 422 `missing` | 저장돼요 | 저장돼요 |
| `qty: int = 1` | 1개로 저장돼요 | 저장돼요 | 저장돼요 |
| `qty: int = Field(default=1, ge=1, le=10)` | 1개로 저장돼요 | 422 `less_than_equal` | 422 `greater_than_equal` |

`ge`는 greater than or equal, `le`는 less than or equal의 약자예요. 그래서 경계값인 1개와 10개도 받아요. 막힌 주문은 `orders`에 추가되지 않아서 주문 번호도 늘지 않아요. 50개와 0개를 먼저 보내 422를 받은 뒤 수량을 빼고 주문하면, 그 주문의 id는 1이에요. `/docs`의 `OrderIn` 스키마(필드 이름과 규칙을 적은 문서)에도 기본값은 `default`로, 1과 10은 `minimum`과 `maximum`으로 나와요.

### 422 응답 읽기 (18~21쪽)

상품 번호를 빼고 `{"qty": 2}`만 보내면 다음 응답이 와요.

```
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "productId"],
      "msg": "Field required",
      "input": {"qty": 2}
    }
  ]
}
```

`detail`은 리스트이고 막힌 필드마다 항목이 하나씩 들어 있어요. 먼저 `loc`로 위치를, `type`으로 이유를 확인하세요. 이 응답은 본문(`body`)에 `productId`가 없다는 뜻이에요. 화면에서 `fetch`로 보내도 같은 응답이 오니, `res.ok`가 `false`이면 `detail`을 읽어요. 2강의 `~/http-lab/main.js`를 고쳐서 확인하는 코드는 24~25쪽에 있어요.

`type`이 `model_attributes_type`이면 헤더부터 확인해요. `Content-Type: application/json`이 빠지면 본문이 맞아도 FastAPI가 JSON으로 읽지 않아요. 2강의 연습 서버는 이때 `415`로 응답했어요. 문자열 `"2"`를 보냈을 때도 두 서버의 응답이 달라요. 연습 서버는 `400`으로 막았지만, Pydantic은 정수 2로 바꿔서 받아요.

### 모델이 막지 못하는 주문과 서버 오류 (28~31쪽)

`OrderIn`은 본문만 검사하고 상품 목록은 확인하지 않아요. 그래서 없는 상품인 99번을 주문해도, 품절인 볼펜(2번)을 주문해도 그대로 저장돼요. 두 주문은 6강에서 `products`를 조회해 거절해요.

`order["productId"]`처럼 대괄호로 값을 꺼내면 `500 Internal Server Error`가 와요. 응답에는 이유가 없으니 서버 터미널을 봐요. `TypeError: 'OrderIn' object is not subscriptable`은 `OrderIn` 객체에 대괄호를 쓸 수 없다는 뜻이에요. 422가 오면 보낸 요청을 고치고, 500이 오면 서버 코드를 고쳐요.

주문은 메모리에만 저장돼 있어서 `main.py`를 저장해 서버가 다시 시작하면 사라져요. 8강에서 PostgreSQL로 옮겨요. 새 주문을 만들었을 때의 상태 코드도 아직 `200`이고, `201 Created`로 바꾸는 방법은 6강에서 배워요.

### 장단점 (23, 27쪽)

| | `BaseModel`로 검사 | `if`로 직접 검사 |
| --- | --- | --- |
| 장점 | 틀린 필드를 `detail`에서 한꺼번에 알려 줘요. `le=10` 같은 규칙이 `/docs`의 API 문서에도 `maximum`으로 나와요 | 오류 문구를 한국어로 정하고, 상품 목록을 조회하는 검사도 넣을 수 있어요 |
| 단점 | `msg`가 영어라서 화면에 보여 줄 문구는 따로 정해야 해요. 모델에 없는 필드는 알리지 않고 버려서, `qty`를 `Qty`로 잘못 적으면 5개를 주문해도 1개로 저장돼요 | 처음 걸린 오류 하나만 알려 줘요. 규칙을 바꾸면 API 문서도 직접 고쳐야 해요 |

실제로는 둘을 함께 써요. 필드, 타입, 범위는 모델로 검사하고, 품절처럼 데이터를 조회해야 아는 조건은 함수 안에서 `if`로 확인해요.

### 선택 기준: 경로, 쿼리, 본문 (26쪽)

| 값의 위치 | 쓰는 경우 | 요청 | 함수 매개변수 | 422의 `loc` |
| --- | --- | --- | --- | --- |
| 경로 | 하나를 가리킬 때 | `GET /products/2` | `product_id: int` | `["path", "product_id"]` |
| 쿼리 | 조건으로 거를 때 | `GET /products?maxPrice=5000` | `maxPrice: int \| None = None` | `["query", "maxPrice"]` |
| 본문 | 새로 만들 내용을 보낼 때 | `POST /orders`와 JSON | `order: OrderIn` | `["body", "productId"]` |

값이 한두 개뿐이어도 전화번호처럼 서버 기록에 남으면 안 되는 값은 본문에 담아요. 반대로 상품 목록을 가격으로 거르는 요청은 데이터를 만들지 않으니 쿼리를 써요.

## 실습

### 1. main.py에 모델과 함수 추가하기

`~/shop-api/main.py`를 VS Code로 열고 세 곳을 고쳐요. 먼저 맨 위에 import 한 줄을 추가해요.

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field
```

상품 리스트 아래에 주문 리스트와 모델을 추가해요.

```python
orders = []


class OrderIn(BaseModel):
    productId: int
    qty: int = Field(default=1, ge=1, le=10)
```

파일 맨 아래에 함수 두 개를 추가해요.

```python
@app.get("/orders")
def read_orders():
    return orders


@app.post("/orders")
def create_order(order: OrderIn):
    new = {
        "id": len(orders) + 1,
        "productId": order.productId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
```

### 2. 서버를 실행하고 주문 보내기

첫 번째 터미널에서 서버를 실행해요. 이미 실행 중이면 파일을 저장할 때 서버가 다시 시작해요.

```bash
cd ~/shop-api
uv run fastapi dev
```

두 번째 터미널에서 2강의 주문 요청을 보내요.

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}' localhost:8000/orders
```

```
HTTP/1.1 200 OK
date: Mon, 21 Dec 2026 06:16:04 GMT
server: uvicorn
content-length: 48
content-type: application/json

{"id":1,"productId":1,"qty":2,"status":"접수"}
```

서버 터미널에도 기록이 한 줄 남아요. `date`의 시각과 `127.0.0.1:` 뒤의 포트 번호는 실행할 때마다 달라요.

```
 ▕  127.0.0.1:54615 - "POST /orders HTTP/1.1" 200
```

### 3. 주문을 조회하고 수량 없이 주문하기

```bash
curl localhost:8000/orders
```

```
[{"id":1,"productId":1,"qty":2,"status":"접수"}]
```

이번에는 가위(4번)를 `qty` 없이 주문해요.

```bash
curl -X POST -H "Content-Type: application/json" -d '{"productId": 4}' localhost:8000/orders
```

```
{"id":2,"productId":4,"qty":1,"status":"접수"}
```

앞에서 스프링노트를 주문했으니 id는 2이고, 수량에는 기본값 1이 들어가요.

### 4. 범위를 벗어난 수량 보내기

```bash
curl -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 50}' localhost:8000/orders
```

```
{"detail":[{"type":"less_than_equal","loc":["body","qty"],"msg":"Input should be less than or equal to 10","input":50,"ctx":{"le":10}}]}
```

### 5. --json으로 주문 세 건 보내기

`--json`을 쓰면 `-X POST`, JSON 헤더 두 개, `-d`를 따로 적지 않아도 돼요. id가 1부터 시작하도록 서버를 다시 시작한 뒤 차례로 보내요.

```bash
curl --json '{"productId": 1, "qty": 2}' localhost:8000/orders
curl --json '{"productId": 3}' localhost:8000/orders
curl --json '{"productId": 4, "qty": 3}' localhost:8000/orders
curl localhost:8000/orders
```

```
{"id":1,"productId":1,"qty":2,"status":"접수"}
{"id":2,"productId":3,"qty":1,"status":"접수"}
{"id":3,"productId":4,"qty":3,"status":"접수"}
[{"id":1,"productId":1,"qty":2,"status":"접수"},{"id":2,"productId":3,"qty":1,"status":"접수"},{"id":3,"productId":4,"qty":3,"status":"접수"}]
```

### 변형: 경계값 0과 10

서버를 다시 시작하고 `qty`를 0과 10으로 바꿔 차례로 보내요. 보내기 전에 어느 요청이 막힐지, 받은 주문의 id는 몇일지 예상해 보세요.

```bash
curl -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 0}' localhost:8000/orders
curl -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 10}' localhost:8000/orders
```

```
{"detail":[{"type":"greater_than_equal","loc":["body","qty"],"msg":"Input should be greater than or equal to 1","input":0,"ctx":{"ge":1}}]}
{"id":1,"productId":1,"qty":10,"status":"접수"}
```

0은 1보다 작아서 막히고, 10은 경계값이라 통과해요. 첫 번째 요청에서는 함수가 실행되지 않았으니 10개 주문의 id는 1이에요. 서버를 다시 시작하지 않고 보냈다면 이미 저장된 주문 수만큼 id가 커져요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run fastapi dev` | 서버 실행하기(파일을 저장하면 다시 시작, 종료는 `Ctrl+C`) |
| `from pydantic import BaseModel, Field` | 모델과 필드 설정에 필요한 이름 불러오기 |
| `class OrderIn(BaseModel):` | 주문 본문의 모델 정의하기 |
| `qty: int = Field(default=1, ge=1, le=10)` | 기본값 1, 범위 1 이상 10 이하로 정하기 |
| `@app.post("/orders")` | POST 요청을 받을 함수 지정하기 |
| `def create_order(order: OrderIn):` | 본문을 `OrderIn` 객체로 받기 |
| `order.productId` | 객체에서 필드 값 꺼내기 |
| `orders.append(new)` | 새 주문을 리스트에 추가하기 |
| `curl -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}' localhost:8000/orders` | 본문에 주문을 담아 보내기 |
| `curl --json '{"productId": 3}' localhost:8000/orders` | 옵션을 줄여 주문 보내기 |
| `curl localhost:8000/orders` | 저장된 주문 조회하기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `404 Not Found`, `{"detail":"Not Found"}` | `POST /orders`를 받는 함수가 없어요 | `@app.post("/orders")` 함수를 추가하고 저장해요 |
| `"loc":["query","productId"]`, `"Field required"` | 매개변수를 `productId: int`로 적어서 쿼리에서 값을 찾아요 | `def create_order(order: OrderIn):`로 고쳐요 |
| `"type":"missing","loc":["body","productId"]` | 본문에 `productId`가 없어요 | `{"productId": 1, "qty": 2}`처럼 상품 번호를 넣어요 |
| `"loc":["body","product_id"]`, `"Field required"` | 모델의 필드 이름이 JSON의 이름과 달라요 | 모델의 필드 이름을 `productId`로 고쳐요 |
| `"type":"int_parsing"`, `unable to parse string as an integer` | 정수 필드에 `"두 개"` 같은 글자를 보냈어요 | `2`처럼 숫자로 보내요 |
| `"type":"int_from_float"`, `got a number with a fractional part` | `qty`에 `2.5`를 보냈어요 | 정수로 보내요 |
| `"type":"less_than_equal"` / `"greater_than_equal"` | `qty`가 1~10을 벗어났어요 | 1부터 10까지의 수량을 보내요 |
| `"type":"json_invalid"`, `Expecting property name enclosed in double quotes` | JSON의 이름을 작은따옴표로 감쌌어요 | JSON 안에서는 큰따옴표를 쓰고, `-d` 뒤 전체를 작은따옴표로 감싸요 |
| `"type":"model_attributes_type"`, `Input should be a valid dictionary or object to extract fields from` | `-H "Content-Type: application/json"`을 빠뜨렸어요 | 헤더를 추가하거나 `--json`을 써요 |
| `"loc":["body"],"msg":"Field required","input":null` | `-d`를 빠뜨려서 본문이 없어요 | `-d` 뒤에 주문을 적어 보내요 |
| `500 Internal Server Error`, 서버에 `TypeError: 'OrderIn' object is not subscriptable` | `order["productId"]`처럼 대괄호로 값을 꺼냈어요 | `order.productId`로 고쳐요 |
| `GET /orders`가 `[]` | `main.py`를 저장하거나 `Ctrl+C`로 종료한 뒤 다시 실행해서, 메모리에만 있던 주문이 사라졌어요 | 주문을 다시 보내요. 8강에서 PostgreSQL에 저장하면 다시 시작해도 남아요 |
| 오류 없이 `"memo"` 같은 필드가 사라져요 | 모델에 없는 필드라서 무시됐어요 | 저장할 값이면 모델에 필드를 추가하고, 함수에서 `new`에도 넣어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json                 슬라이드 순서와 파트 구분
  *.html                    한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py                   임시 폴더에 shop-api를 만들고, 장면마다 main.py를 바꿔 서버를 실행한 뒤 curl과 node의 출력을 out/res.json에 저장
  gen.py                    슬라이드 생성(base.py, slides.py, slides2.py를 읽어요)
  out/res.json              실제 출력
fastapi-body-slides.html    배포용 HTML
fastapi-body-slides.pdf     슬라이드 PDF
```

시작 코드와 완성 코드는 각각 4강과 5강을 마친 `main.py`예요. `demo.py`는 완성 코드의 글자를 바꿔 중간 단계(쿼리로 받는 코드, `qty: int`, `qty: int = 1`, `order["productId"]`, `product_id` 필드)를 만들고, 마지막에 완성 코드가 5강의 정답과 같은지 확인해요. 정답 저장소의 위치는 `SHOP_REF` 환경 변수로 바꿔요.

출력은 2026-12-21에 uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, curl 8.5.0으로 실행해서 얻었어요. 경로는 `/Users/haneul/shop-api`로 바꿔 적었어요. fetch는 Node v22.24.0과 Prettier 3.8.1로 실행했어요. 수업에서는 Node 26을 쓰지만 fetch 결과는 같아요. 2강 연습 서버의 응답(415, 400, 201)은 2강 `tools/out/res.json`에서 가져왔어요. 파일을 저장해 서버가 다시 시작하는 장면은 스크립트가 같은 내용으로 `main.py`를 다시 써서 만들었어요. 다시 실행하기 전에 8000번 포트를 쓰는 서버를 모두 종료하세요.

22쪽의 `/docs`(Swagger UI)는 캡처 사진이 아니라 실제 서버의 `openapi.json`(OAS 3.1.0, 경로와 요약)으로 다시 그린 그림이에요. 예시 값 `{"productId": 0, "qty": 1}`은 Swagger UI가 스키마에서 예시를 만드는 규칙(정수는 0, 기본값이 있으면 기본값)에 따라 적었어요. 23쪽 오른쪽의 JSON은 실제 `openapi.json`의 `components.schemas.OrderIn`이고, 짧은 필드는 한 줄로 모았어요. 터미널과 편집기 창도 그림이에요.

슬라이드를 고친 뒤에는 아래 명령으로 HTML과 PDF를 다시 만들고, 고친 장을 원본 크기로 확인해요.

```bash
python3 tools/demo.py setup
python3 tools/demo.py run
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-body-slides.html
node ../tools/export.js slides fastapi-body-slides.pdf
node ../tools/playshots.js fastapi-body-slides.html played
```

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 4강 · 경로와 쿼리 매개변수](../132-fastapi-params) · [커리큘럼](../README.md) · [다음: FastAPI 6강 · 응답 모델과 상태 코드 →](../134-fastapi-errors)

<!-- /curriculum:nav -->
