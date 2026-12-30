# FastAPI 6강 · 응답 모델과 상태 코드

> 5강의 `~/shop-api`는 없는 상품을 주문해도, 품절인 볼펜을 주문해도 200으로 받아 줘요. 없는 상품 번호도 200이고, 새 주문도 2강에서 배운 201이 아니라 200이에요. 이번 챕터는 상품 찾기를 `find_product`로 나누고, 문제가 있으면 `raise HTTPException`으로 404나 400을 보내요. 1강에서 본 `raise`를 그대로 다시 쓰고, 성공 번호는 `status_code=201`로 정해요. 나가는 모양은 `class Product(BaseModel)` 같은 응답 모델로 적어서 1강의 `-> int` 자리에 달아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/134-fastapi-errors/fastapi-errors-slides.html) · [PDF 받기](https://axroadmap.com/decks/134-fastapi-errors/fastapi-errors-slides.pdf) | [FastAPI 5강 · POST와 Pydantic으로 주문 받기](../133-fastapi-body) | [FastAPI 7강 · 메뉴 CRUD와 REST](../135-fastapi-crud) |

<!-- /curriculum:top -->

## 학습 목표

- 5강 서버가 실패도 200으로 보낼 때 고객 앱의 `res.ok`가 무엇을 놓치는지 말할 수 있어요.
- 상품 찾기를 `def find_product(product_id: int) -> dict | None:`으로 나누고, 없으면 `None`을 돌려줘요.
- `raise HTTPException(status_code=404, detail="...")`로 실패를 알리고, 번호는 상태 줄로, 이유는 본문의 `detail`로 간다는 것을 확인해요.
- `raise` 아래 줄은 실행되지 않는다는 것을 1강의 `raise ValueError`와 같은 일로 설명해요.
- 주소가 가리키는 것이 없으면 404, 본문의 값이 틀리면 400으로 고르고, 422(FastAPI가 함수 전에)와 400(우리 함수 안에서)을 구별해요. 상황마다 어떤 번호를 누가 보내는지 말할 수 있어요.
- `@app.post("/orders", status_code=201)`로 성공 번호를 바꿔요.
- `class Product`, `class Order`를 만들어 `-> Product`, `-> list[Order]`처럼 반환 타입 자리에 달고, 문서·거르기·검사 세 가지 일을 실제 출력으로 확인해요.
- `OrderIn`(들어오는 모양)과 `Order`(나가는 모양)를 왜 나누는지 말할 수 있어요.

## 시작하기 전에

- FastAPI 5강 끝의 `~/shop-api`에서 시작해요. `main.py`에 상품 네 개, `OrderIn` 모델, `GET /products`, `GET /products/{product_id}`, `GET /orders`, `POST /orders`가 있어요.
- FastAPI 1강의 `raise ValueError("설명")`, 타입 힌트(`-> int`, `X | None`, `list[str]`), 2강의 상태 코드와 연습 서버, 3강의 `uv run fastapi dev`와 `/docs`, 4강·5강의 422를 배운 것으로 써요. 자바스크립트 10강의 `throw`, React 14강의 `res.ok`와 비교해요.
- 새로 설치할 것은 없어요. `HTTPException`과 `BaseModel`은 3강에서 `uv add "fastapi[standard]"`로 같이 깔렸어요.
- 터미널은 두 개를 써요. 하나는 `~/shop-api`에서 `uv run fastapi dev`로 서버를 켜 두고, 다른 하나에서 curl을 쳐요. `main.py`를 저장하면 서버가 다시 읽어요.
- Windows는 Git Bash에서 쳐요. PowerShell의 `curl`은 다른 명령이라 `-X` `-d`를 못 알아들어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 번호를 직접 정하나요 | 3~5 | 5강 서버의 200 네 번, `res.ok`가 true인 없는 상품, raise와 return 두 길의 큰 그림 |
| 2 · HTTPException으로 실패 알리기 | 6~13 | `find_product`와 `dict \| None`, `raise HTTPException`과 404, raise 아래 줄, return과 raise 비교, 본문의 없는 상품·품절 400, 404와 400 고르기, 422와 400, `status_code=201` |
| 3 · 응답 모델로 나가는 모양 정하기 | 14~19 | `class Product`·`class Order`와 반환 타입 자리, OrderIn과 Order, 세 가지 일, /docs(재구성 그림), 없는 칸 거르기, `prise`의 500 |
| 4 · 앞 강의와 비교 | 20~22 | 2강 상태 코드표에서 쓰는 번호, 연습 서버의 error와 FastAPI의 detail, throw·raise·HTTPException |
| 5 · 자주 나는 오류 | 23~26 | raise 대신 return, 따옴표 친 status_code, import 빠짐, 영어 Not Found |
| 6 · 실제 상황 | 27~31 | 품절 볼펜 주문, 상품 번호 하나로 200·404·422, fetch의 `res.ok`와 `res.status` 갈래, 상황 일곱 개를 보고 번호와 보내는 쪽 고르기 |
| 정리 | 32~34 | 막힐 때 보는 표, 언제 쓰나요와 7강 예고, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    Q["요청"] --> F["경로 함수"]:::hot
    F -->|"문제가<br/>있으면"| R["raise HTTPException<br/>status_code=404,<br/>detail=#quot;...#quot;"] --> A["404<br/>{#quot;detail#quot;: #quot;...#quot;}"]
    F -->|"정상이면"| T["return 값<br/>반환 타입(응답 모델)이<br/>모양을 검사하고 정리해요"] --> B["status_code<br/>기본 200, POST는 201"]
```

**5강 서버는 왜 무엇이든 200일까요?** 서버는 우리가 정해 준 번호만 써요. 5강 코드는 번호를 정한 곳이 없어서, 함수가 무엇을 돌려주든 FastAPI가 기본 번호 200을 붙였어요. 없는 9번 상품에 `{"message": "..."}`를 돌려준 것도 FastAPI에게는 평범한 값이에요. 고객 앱은 2강과 React 14강에서 배운 대로 `res.ok`로 성공과 실패를 가르는데, 200은 성공이라서 `res.ok`가 true예요.

**raise와 return은 무엇이 다를까요?** 둘 다 함수를 그 자리에서 끝내요. `return`은 고객에게 보낼 값을 넘기고, `raise HTTPException(...)`은 실패했다는 알림을 넘겨요. FastAPI는 알림을 받으면 `status_code`를 상태 줄에, `detail`을 본문 `{"detail": ...}`에 담아 보내요. 1강에서 `raise ValueError`를 만나면 아래의 `return qty`까지 가지 않았던 것처럼, `raise` 아래 줄은 실행되지 않아요. 1강은 `try`와 `except`가 받았지만 오늘은 FastAPI가 받아서, 우리 코드에는 `try`가 없어요.

**같은 "없는 상품"인데 왜 404와 400으로 나눌까요?** `GET /products/9`는 주소가 9번 상품을 가리켜요. 가리키는 것이 없으니 404예요. `POST /orders`는 주소가 주문 모음이고 그 주소는 있어요. 틀린 것은 본문 안의 `productId` 값이라서 400이에요. 2강 연습 서버도 본문의 없는 상품에 400을 줬어요. 둘 다 4로 시작하니 고객이 요청을 고쳐요.

**422와 400은 누가 보낼까요?** FastAPI가 먼저 본문을 `OrderIn` 모양에 맞춰 봐요. `qty`가 0이면 우리 함수는 실행도 되지 않고 422가 나가요. 모양이 맞으면 `create_order`가 실행되고, 상품이 없거나 품절이면 우리가 400을 보내요. FastAPI는 상품 목록을 모르니, 상품이 있는지와 품절인지는 우리 함수가 봐야 해요.

**응답 모델은 무엇을 해 줄까요?** `def read_product(product_id: int) -> Product:`처럼 반환 타입 자리에 모델을 달면 세 가지 일을 해요.

| 일 | 확인한 것 |
| --- | --- |
| 문서 | openapi.json의 200 응답 `schema`가 `{}`에서 `{"$ref": "#/components/schemas/Product"}`로 바뀌고, /docs에 Product 모양이 나와요 |
| 거르기 | 상품 딕셔너리에 `"memo"`를 넣어도 `-> Product`를 단 뒤에는 응답에서 빠져요 |
| 검사 | `"price"`를 `"prise"`로 잘못 적으면 500 Internal Server Error, 서버 로그에 `ResponseValidationError` |

들어오는 모양 `OrderIn`(productId, qty)과 나가는 모양 `Order`(id, productId, qty, status)는 칸이 달라요. `id`와 `status`는 서버가 붙이고, 고객이 정해서 보내면 안 되니 들어오는 모양에는 없어요. 데코레이터에 `response_model=`로 적는 방법도 있지만 이 수업에서는 반환 타입 자리만 써요.

## 실습

### 1. 5강 서버에 잘못된 주문 보내 보기

서버를 켜 둔 채로 다른 터미널에서 쳐요.

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 99, "qty": 1}' localhost:8000/orders
```

```
HTTP/1.1 200 OK
date: Mon, 21 Dec 2026 06:17:51 GMT
server: uvicorn
content-length: 46
content-type: application/json

{"id":1,"productId":99,"qty":1,"status":"접수"}
```

없는 99번 상품이 주문으로 들어갔어요. `-d '{"productId": 2, "qty": 1}'`(품절 볼펜)도, `curl -i localhost:8000/products/9`도 200이에요.

### 2. find_product와 404

`main.py` 맨 윗줄에 `HTTPException`을 더하고, `OrderIn` 아래에 `find_product`를 만든 뒤 `read_product`를 바꿔요.

```python
from fastapi import FastAPI, HTTPException
```

```python
def find_product(product_id: int) -> dict | None:
    for m in products:
        if m["id"] == product_id:
            return m
    return None
```

```python
@app.get("/products/{product_id}")
def read_product(product_id: int):
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product
```

```bash
curl -i localhost:8000/products/9
```

```
HTTP/1.1 404 Not Found
date: Mon, 21 Dec 2026 06:18:00 GMT
server: uvicorn
content-length: 37
content-type: application/json

{"detail":"9번 상품은 없어요"}
```

### 3. 주문 본문의 400과 201

`create_order`의 데코레이터에 `status_code=201`을 더하고, 함수 맨 앞에 두 검사를 넣어요.

```python
@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    product = find_product(order.productId)
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} 상품은 품절이에요")
    new = {
        "id": len(orders) + 1,
        "productId": order.productId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
```

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 2, "qty": 1}' localhost:8000/orders
```

```
HTTP/1.1 400 Bad Request
date: Mon, 21 Dec 2026 06:18:07 GMT
server: uvicorn
content-length: 38
content-type: application/json

{"detail":"볼펜 상품은 품절이에요"}
```

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}' localhost:8000/orders
```

```
HTTP/1.1 201 Created
date: Mon, 21 Dec 2026 06:18:09 GMT
server: uvicorn
content-length: 45
content-type: application/json

{"id":1,"productId":1,"qty":2,"status":"접수"}
```

### 4. 응답 모델 달기

`OrderIn` 위에 `class Product`, 아래에 `class Order`를 만들고, 네 경로 함수의 괄호 뒤에 `-> list[Product]`, `-> Product`, `-> list[Order]`, `-> Order`를 달아요. 다 고친 `main.py`는 아래와 같아요.

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

products = [
    {"id": 1, "name": "스프링노트", "price": 4500, "soldOut": False},
    {"id": 2, "name": "볼펜", "price": 5000, "soldOut": True},
    {"id": 3, "name": "필통", "price": 5500, "soldOut": False},
    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},
]

orders = []


class Product(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool


class OrderIn(BaseModel):
    productId: int
    qty: int = Field(default=1, ge=1, le=10)


class Order(BaseModel):
    id: int
    productId: int
    qty: int
    status: str


def find_product(product_id: int) -> dict | None:
    for m in products:
        if m["id"] == product_id:
            return m
    return None


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}


@app.get("/products")
def read_products(maxPrice: int | None = None) -> list[Product]:
    if maxPrice is None:
        return products
    return [m for m in products if m["price"] <= maxPrice]


@app.get("/products/{product_id}")
def read_product(product_id: int) -> Product:
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@app.get("/orders")
def read_orders() -> list[Order]:
    return orders


@app.post("/orders", status_code=201)
def create_order(order: OrderIn) -> Order:
    product = find_product(order.productId)
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} 상품은 품절이에요")
    new = {
        "id": len(orders) + 1,
        "productId": order.productId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
```

### 5. 변형: 모델에 없는 칸 넣어 보기

1번 상품 딕셔너리 끝에 `"memo": "원두 주문하기"`를 잠깐 더하고 `curl localhost:8000/products/1`을 쳐 보세요. 반환 타입을 달기 전에는 memo까지 나왔고, 단 뒤에는 빠져요.

```
{"id":1,"name":"스프링노트","price":4500,"soldOut":false,"memo":"원두 주문하기"}
```

```
{"id":1,"name":"스프링노트","price":4500,"soldOut":false}
```

다음으로 3번 상품의 `"price"`를 `"prise"`로 바꾸고 `curl -i localhost:8000/products/3`을 치면 `500 Internal Server Error`가 오고, 서버 터미널에 `ResponseValidationError`가 찍혀요. 확인이 끝나면 둘 다 원래대로 돌려요.

### 6. fetch로 번호 갈래 나누기

2강처럼 아무 폴더(예: `~/web`)에 `main.js`를 만들고, 서버를 켜 둔 채 `node main.js`로 실행해요.

```js
async function order(productId, qty) {
  const res = await fetch("http://localhost:8000/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ productId: productId, qty: qty }),
  });
  const data = await res.json();
  if (res.ok) {
    console.log(res.status, "주문 번호", data.id);
  } else if (res.status === 400) {
    console.log(res.status, data.detail);
  } else {
    console.log(res.status, "수량을 다시 봐 주세요");
  }
}

async function main() {
  await order(1, 2);
  await order(2, 1);
  await order(99, 1);
  await order(1, 0);
}

main();
```

서버를 새로 켠 뒤 실행하면 이렇게 나와요.

```
201 주문 번호 1
400 볼펜 상품은 품절이에요
400 99번 상품은 없어요
422 수량을 다시 봐 주세요
```

5강 끝 서버에 같은 코드를 보내면 `200 주문 번호 1`, `200 주문 번호 2`, `200 주문 번호 3`, `422 수량을 다시 봐 주세요`가 나와요.

### 7. 마무리: 번호와 보내는 쪽 고르기

30쪽에 나온 일곱 가지 상황에 번호와 보내는 쪽(FastAPI, 우리 코드)을 먼저 적은 뒤, 6강 끝 서버에 요청을 보내서 확인해요. 응답의 첫 줄과 `detail`만 보면 돼요. 500은 코드를 일부러 잘못 고쳐야 나와서 여기서는 빼고, 나머지 여섯 가지만 보내요.

```bash
curl -i localhost:8000/products/99
curl -i localhost:8000/orders --json '{"productId": 1, "qty": 2}'
curl -i localhost:8000/orders --json '{"productId": 1, "qty": 0}'
curl -i localhost:8000/orders --json '{"productId": 99, "qty": 1}'
curl -i localhost:8000/products
curl -i localhost:8000/orders --json '{"productId": 2, "qty": 1}'
```

<details>
<summary>나온 번호 보기</summary>

| 상황 | 번호 | 보내는 쪽 |
| --- | --- | --- |
| 주소의 99번 상품이 없어요 | 404 | 우리 코드의 `raise` |
| 주문을 새로 만들었어요 | 201 | 우리가 적은 `status_code=201` |
| 수량에 0을 적었어요 | 422 | FastAPI, `OrderIn` 검사 |
| 본문의 99번 상품이 없어요 | 400 | 우리 코드의 `raise` |
| 상품 목록을 돌려줬어요 | 200 | FastAPI의 기본값 |
| 돌려줄 상품에 `price`가 없어요 | 500 | FastAPI, `Product` 검사. 5번 실습에서 `prise`로 봤어요 |
| 볼펜이 품절이에요 | 400 | 우리 코드의 `raise` |

</details>

없는 상품과 품절은 원인이 다르지만 번호는 둘 다 400이에요. 지금은 화면이 `detail`을 그대로 보여 주기만 하니 번호를 나눌 필요가 없어요. 품절일 때 화면이 다르게 동작해야 하면 번호도 나눠야 하는데, 이 작업은 [FastAPI 27강](../227-fastapi-status-codes)에서 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `from fastapi import FastAPI, HTTPException` | HTTPException 불러오기 |
| `raise HTTPException(status_code=404, detail="...")` | 실패를 알리고 함수 끝내기(상태 줄 404, 본문 detail) |
| `@app.post("/orders", status_code=201)` | 성공했을 때의 번호 바꾸기 |
| `class Product(BaseModel):` | 나가는 모양(응답 모델) 적기 |
| `def read_product(product_id: int) -> Product:` | 반환 타입 자리에 응답 모델 달기 |
| `def read_orders() -> list[Order]:` | 목록으로 돌려줄 때 |
| `curl -i localhost:8000/products/9` | 상태 줄과 detail 함께 보기 |
| `curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 2, "qty": 1}' localhost:8000/orders` | 품절 볼펜 주문(400) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `{"detail":"Not Found"}` (404) | 주소 오타(`/products/9`), 그 주소의 경로 함수가 없어요 | 주소를 다시 봐요. 우리 함수가 보낸 404면 detail이 우리가 쓴 한국어 문장이에요 |
| `200 OK`와 `{"status_code":404,"detail":"9번 상품은 없어요","headers":null}` | 반환 타입이 없는 함수에서 `raise` 대신 `return HTTPException(...)`을 썼어요 | `raise`로 바꿔요. 고치면 `404 Not Found`와 `{"detail":"9번 상품은 없어요"}`가 와요 |
| `500 Internal Server Error`와 `ResponseValidationError: 4 validation errors` | `-> Product`가 있는 함수에서 `return HTTPException(...)`을 썼어요 | `raise`로 바꿔요 |
| `500 Internal Server Error`와 `ResponseValidationError: 1 validation error` `{'type': 'missing', 'loc': ('response', 'price'), ...}` | 돌려준 딕셔너리 키가 모델과 달라요(`prise`) | 키 이름을 모델 칸과 같게 고쳐요. 고치면 3번 상품이 200으로 와요 |
| `TypeError: '<' not supported between instances of 'str' and 'int'` (500) | `status_code="404"`처럼 번호를 따옴표로 감쌌어요 | `status_code=404`로 숫자를 적어요 |
| `NameError: name 'HTTPException' is not defined. Did you mean: 'BaseException'?` (500) | 맨 윗줄 import에 `HTTPException`이 빠졌어요 | `from fastapi import FastAPI, HTTPException` |
| `422 Unprocessable Content` | 요청이 `OrderIn`이나 주소의 타입과 달라요(`qty` 0, `/products/abc`) | 고객이 본문이나 주소를 고쳐요. 우리 함수까지 오지 않은 요청이에요 |
| `res.ok`가 true인데 실패한 주문이에요 | 서버가 실패를 200으로 보내요(5강 코드) | 서버에서 `raise HTTPException`으로 번호를 정해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json                 슬라이드 순서와 파트 구분
  *.html                    한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py                   서버 장면을 실제로 실행해 out/res.json에 모아요
  gen.py                    장 생성(base.py, slides.py, slides2.py를 읽어요)
  check_deck.py             장 파일, 노트, README 구성 표의 쪽 범위를 deck.json과 맞춰 봐요
fastapi-errors-slides.html  배포용 HTML
fastapi-errors-slides.pdf   슬라이드 PDF
```

`tools/demo.py`는 임시 폴더에서 `uv init --no-package shop-api`와 `uv add "fastapi[standard]"`로 프로젝트를 만들고, 장면마다 `main.py`를 바꿔 `uv run fastapi dev`로 서버를 새로 켠 뒤 curl과 node를 보내요. 시작 코드는 5강 끝 코드, 끝 코드는 6강 끝 코드이고, 중간 단계는 끝 코드에서 줄을 빼서 만들어요. 스크립트 끝에서 끝 코드가 6강 끝 코드와 글자 하나까지 같은지 확인해요(`end_matches_s134`). 2강 연습 서버(`../130-http-rest/shop_server.py`)도 같은 방법으로 켜서 error와 detail 비교, 400 비교를 찍었어요. 다시 찍기 전에 8000번을 쓰는 서버를 모두 꺼요.

쓴 버전은 FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, Python 3.15.3(uv가 받은 것), uv 0.14.0, curl 8.5.0, Node.js v26.15.1, Prettier 3.8.1이에요. 터미널 경로는 `/Users/haneul/shop-api`로 맞췄고, date 헤더는 찍은 시각이에요. 서버 로그의 traceback은 라이브러리 안쪽 줄을 줄였다고 노트에 밝혔어요.

재구성 그림: 17쪽 오른쪽 /docs(Swagger UI) 화면은 브라우저 없이 실제 openapi.json 내용으로 다시 그렸어요. 27쪽 오른쪽 아래 "고객 앱 화면"은 이해를 돕는 그림이에요.

`gen.py`는 글자 폭 계산(`tw`, `sw`)으로 넘침과 상자 겹침을 검사해요(끝에 "0 over"). 슬라이드를 고치면 아래 명령으로 HTML과 PDF를 다시 만들고, 고친 장을 1920×1080으로 봐요.

```bash
python3 tools/demo.py setup
python3 tools/demo.py run
python3 tools/gen.py slides
python3 tools/check_deck.py
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-errors-slides.html
node ../tools/export.js slides fastapi-errors-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 5강 · POST와 Pydantic으로 주문 받기](../133-fastapi-body) · [커리큘럼](../README.md) · [다음: FastAPI 7강 · 메뉴 CRUD와 REST →](../135-fastapi-crud)

<!-- /curriculum:nav -->
