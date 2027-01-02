# FastAPI 6강 · 응답 모델과 상태 코드

> 5강에서 만든 `~/shop-api`가 요청 결과에 맞는 상태 코드를 보내도록 고쳐요. 없는 상품을 조회하면 404, 없거나 품절인 상품을 주문하면 400, 주문이 만들어지면 201을 보내요. 응답에 들어갈 필드는 `Product`와 `Order` 클래스에 적어서, 관리자만 볼 정보가 고객에게 나가지 않게 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/134-fastapi-errors/fastapi-errors-slides.html) · [PDF 받기](https://axroadmap.com/decks/134-fastapi-errors/fastapi-errors-slides.pdf) | [FastAPI 5강 · POST와 Pydantic으로 주문 받기](../133-fastapi-body) | [FastAPI 7강 · 상품 CRUD와 REST](../135-fastapi-crud) |

<!-- /curriculum:top -->

## 학습 목표

- 서버가 실패한 요청에도 200을 보내면 화면 코드에서 `res.ok`로 실패를 구분할 수 없는 이유를 설명해요.
- 상품을 찾는 코드를 `find_product` 함수로 분리하고, 없으면 `None`을 반환해요.
- `raise HTTPException(status_code=404, detail="...")`로 상태 코드와 이유를 보내고, `raise` 아래 줄이 실행되지 않는 것을 확인해요.
- 주소가 가리키는 상품이 없으면 404, 본문의 값이 틀리면 400을 골라요. FastAPI가 보내는 422와 우리 코드가 보내는 400도 구분해요.
- `@app.post("/orders", status_code=201)`로 성공했을 때의 상태 코드를 정해요.
- 응답 모델 `Product`와 `Order`를 반환 타입에 적고, `/docs`와 응답, 서버 로그에서 달라진 점을 확인해요.
- 요청 모델 `OrderIn`과 응답 모델 `Order`를 나누는 이유를 설명해요.

## 시작하기 전에

- FastAPI 5강을 마친 `~/shop-api`에서 시작해요. `main.py`에 상품 네 개와 `OrderIn` 모델, 상품과 주문을 조회하는 함수, 주문을 만드는 함수가 있어야 해요.
- FastAPI 1강의 `raise ValueError`와 타입 힌트(`-> int`, `X | None`, `list[str]`), 2강의 상태 코드, 4강과 5강의 422를 이어서 써요. 자바스크립트 10강의 `throw`, React 14강의 `res.ok`와도 비교해요.
- 새로 설치할 패키지는 없어요. `HTTPException`과 `BaseModel`은 3강에서 `uv add "fastapi[standard]"`를 실행할 때 함께 설치됐어요.
- 터미널은 두 개를 써요. 한쪽에서는 `~/shop-api`에서 `uv run fastapi dev`로 서버를 실행하고, 다른 쪽에서는 curl로 요청을 보내요. `main.py`를 저장하면 서버가 바뀐 코드를 다시 읽어요.
- Windows에서는 Git Bash를 쓰세요. PowerShell의 `curl`은 다른 명령이라 `-X`와 `-d`를 쓸 수 없어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 상태 코드를 직접 정하는 이유 | 3~5 | 실패한 요청에도 200을 보내는 5강 서버, `res.ok`가 true인 없는 상품, `raise`와 `return`으로 나뉘는 처리 순서 |
| 2 · HTTPException으로 실패 알리기 | 6~13 | `find_product`와 `dict \| None`, `raise HTTPException`과 404, `raise` 아래 줄, `return`과 `raise` 비교, 주문의 400, 404와 400 고르기, 422와 400 구분하기, `status_code=201` |
| 3 · 응답 모델로 응답 형식 정하기 | 14~19 | `Product`와 `Order`를 반환 타입에 적기, `OrderIn`과 `Order`, 응답 모델이 하는 세 가지 일, `/docs`(재구성 그림), 모델에 없는 필드 제외, `prise`로 난 500 |
| 4 · 앞 강의와 비교 | 20~22 | 2강의 상태 코드표, 연습 서버의 `error`와 FastAPI의 `detail`, `throw`와 `raise` |
| 5 · 자주 나는 오류 | 23~26 | `raise` 대신 `return`, 문자열로 적은 `status_code`, 빠뜨린 import, 영어 `Not Found` |
| 6 · 실제 상황 | 27~31 | 품절된 볼펜 주문, 주소에 따라 달라지는 200·404·422, 같은 fetch 코드로 두 서버에 주문하기, 상황 일곱 개로 상태 코드 고르기 |
| 정리 | 32~34 | 오류 메시지 표, 상황별 코드와 7강 예고, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3~4쪽)

출고 담당자가 주문 목록에서 이상한 주문을 발견했어요. 상품 번호가 99인데 지금 상품 목록에는 99번이 없어요. 판매를 끝낸 상품을, 예전에 화면을 열어 둔 고객이 주문한 거예요. 고객은 주문 번호까지 받았어요. 화면은 `res.ok`가 true일 때만 주문 번호를 보여 주는데, 서버가 이 주문에 200을 보냈기 때문이에요.

5강을 마친 서버에 스프링노트 2개, 품절인 볼펜, 없는 99번 상품을 차례로 주문해 보면 세 번 모두 200이 와요. 고객은 주문 번호 1, 2, 3을 받지만 실제로 보낼 수 있는 주문은 1번뿐이에요.

### 배우는 내용 (5쪽)

FastAPI는 함수가 값을 반환하면 200을 보내요. 5강 코드에는 다른 상태 코드를 정한 곳이 없어서, 상품이 없다는 안내 문장을 반환해도 성공으로 처리됐어요. 이번에는 실패했을 때 `raise HTTPException(...)`으로 상태 코드와 이유를 보내요. 성공했을 때 보낼 필드와 타입은 응답 모델이라는 클래스에 적어요.

```mermaid
flowchart LR
    Q["요청"] --> F["경로 함수"]:::hot
    F -->|"없거나 품절"| R["raise HTTPException<br/>상태 코드와 이유"] --> A["404 또는 400<br/>{#quot;detail#quot;: 이유}"]
    F -->|"정상"| T["return 값<br/>응답 모델로 검사"] --> B["200 또는 201<br/>모델에 적은 필드"]
```

### 필요한 이유 (18, 29쪽)

같은 fetch 코드로 5강을 마친 서버와 6강을 마친 서버에 주문을 보냈어요. 화면 코드는 그대로인데 고객이 보는 내용이 달라졌어요.

| 주문 | 5강을 마친 서버 | 6강을 마친 서버 |
| --- | --- | --- |
| 스프링노트 2개 | `200 주문 번호 1` | `201 주문 번호 1` |
| 품절인 볼펜 | `200 주문 번호 2` | `400 볼펜 상품은 품절이에요` |
| 없는 99번 상품 | `200 주문 번호 3` | `400 99번 상품은 없어요` |

반환하는 값에 고객이 보면 안 되는 정보가 섞이는 문제도 있어요. 1번 상품에 `"memo": "노트 발주하기"`라는 관리자 메모를 추가하면 5강 코드에서는 메모까지 응답에 들어가요. 반환 타입에 `Product`를 적으면 `Product`의 필드만 나가서 메모가 빠져요.

### raise HTTPException으로 실패 알리기 (6~9쪽)

```python
@app.get("/products/{product_id}")
def read_product(product_id: int):
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product
```

없는 9번 상품을 요청하면 상태 줄은 `404 Not Found`, 본문은 `{"detail":"9번 상품은 없어요"}`가 돼요. `status_code`에 적은 숫자가 상태 줄에, `detail`에 적은 이유가 본문에 들어간 거예요.

`raise`가 실행되면 함수가 그 줄에서 끝나고 아래의 `return product`는 실행되지 않아요. 1강의 `raise ValueError`와 같은 문법이지만, `HTTPException`은 FastAPI가 처리해서 응답으로 바꾸기 때문에 우리 코드에 `try`와 `except`를 쓰지 않아도 돼요. 서버도 멈추지 않고 다음 요청을 계속 처리해요.

`raise`를 써야 할 자리에 `return HTTPException(...)`을 쓰면, 위 코드처럼 반환 타입이 없는 함수에서는 FastAPI가 이 객체를 다른 반환값처럼 JSON으로 바꾸고 200을 보내요. 본문에 404가 적혀 있어도 `res.ok`는 true예요(23쪽).

### 404, 400, 422 구분하기 (10~12쪽)

| 요청 | 상태 코드 | 틀린 곳 | 보내는 쪽 |
| --- | --- | --- | --- |
| `GET /products/9` | 404 | 주소가 가리키는 9번 상품이 없어요 | `read_product`의 `raise` |
| `POST /orders`에 `{"productId": 99}` | 400 | 주소는 맞지만 본문에 적힌 상품이 없어요 | `create_order`의 `raise` |
| `POST /orders`에 `{"productId": 2}` | 400 | 본문에 적힌 볼펜이 품절이에요 | `create_order`의 `raise` |
| `POST /orders`에 `{"productId": 1, "qty": 0}` | 422 | 수량이 1~10을 벗어났어요 | FastAPI의 `OrderIn` 검사 |

422는 `create_order`가 실행되기 전에 나와요. FastAPI가 본문을 `OrderIn`과 먼저 비교하고, 형식이 틀리면 함수를 호출하지 않아요. 99번 상품이 있는지, 볼펜이 품절인지는 `products`를 조회해야 알 수 있어서 우리 코드에서 검사해요. 상품이 없는데 수량까지 0이라면 형식 검사에서 먼저 막혀 422가 와요.

### 성공했을 때 201 보내기 (13쪽)

2강에서 데이터를 새로 만들면 201로 응답한다고 배웠어요. `@app.post("/orders", status_code=201)`처럼 데코레이터에 적으면 함수가 `return`으로 끝났을 때 200 대신 201을 보내요. `raise`로 끝나면 데코레이터의 201 대신 `HTTPException`에 적은 상태 코드를 보내요.

### 응답 모델로 보낼 필드 정하기 (14~19쪽)

5강의 `OrderIn`처럼 `BaseModel`로 클래스를 만들고, `def read_product(product_id: int) -> Product:`처럼 반환 타입에 적어요. 상품 여러 개를 반환하는 함수에는 `list[Product]`를 적어요. 그러면 FastAPI가 세 가지 일을 해요.

| 하는 일 | 확인한 결과 |
| --- | --- |
| 문서에 응답 형식 표시 | `openapi.json`의 응답 `schema`가 `{}`에서 `Product`로 바뀌고, `/docs`에 필드 네 개가 나와요 |
| 모델에 없는 필드 제외 | 딕셔너리에 `memo`가 있어도 응답에서는 빠져요 |
| 보내기 전에 검사 | `price`를 `prise`로 잘못 적으면 500을 보내고, 서버 로그에 `ResponseValidationError`를 남겨요 |

주문은 요청 모델과 응답 모델을 따로 만들어요. 고객이 보내는 `OrderIn`에는 `productId`와 `qty`만 있고, 응답으로 보내는 `Order`에는 서버가 정하는 `id`와 `status`가 더 있어요. `OrderIn`에 없는 필드는 요청에 적어도 버려지기 때문에, 고객이 `"status": "완료"`를 보내도 주문은 `접수` 상태로 만들어져요.

### 장단점 (17, 19, 21쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `HTTPException` | 화면 코드가 `res.ok`와 `res.status`로 실패를 구분하고, 이유는 `detail`을 그대로 보여 주면 돼요 | `raise`로 보내는 404와 400은 `/docs`에 자동으로 나오지 않아서 화면 개발자에게 따로 알려야 해요 |
| 응답 모델 | 관리자 메모 같은 내부 정보가 고객에게 나가지 않고, 가격이 빠진 상품도 화면까지 가지 않아요 | 반환하는 값이 모델과 달라도 서버는 정상으로 실행되고, 그 상품을 요청했을 때에야 500이 와요 |

`detail`의 형식도 상태 코드에 따라 달라요. 400과 404에는 우리가 적은 문장이, 422에는 오류 목록이 들어 있어요. 화면에서 `"안내: " + data.detail`처럼 그대로 이어 붙이면 422일 때 `안내: [object Object]`가 나와요.

### 선택 기준 (30~31쪽)

| 상황 | 쓰는 방법 |
| --- | --- |
| 주소가 가리키는 상품이나 주문이 없어요 | `raise HTTPException(status_code=404, ...)` |
| 본문 형식은 맞지만 없는 상품이거나 품절이에요 | `raise HTTPException(status_code=400, ...)` |
| 수량의 범위처럼 본문만 보고 알 수 있어요 | `HTTPException` 대신 5강의 `Field`로 규칙을 적어 FastAPI가 422를 보내게 해요 |
| `maxPrice=100`처럼 조건에 맞는 상품이 없어요 | 오류가 아니므로 빈 리스트를 반환해 200을 보내요 |
| 요청으로 주문을 새로 만들었어요 | 데코레이터에 `status_code=201`을 적어요 |

없는 상품과 품절은 원인이 다르지만 이번에는 둘 다 400으로 보내요. 화면에서 `detail`을 보여 주기만 하면 되기 때문이에요. 품절일 때만 상품 목록을 새로 받는 것처럼 화면의 동작이 달라져야 하면 상태 코드도 나눠야 해요. 품절에 다른 상태 코드를 보내는 방법은 [FastAPI 27강](../227-fastapi-status-codes)에서 배워요.

## 실습

### 1. 5강 서버에 잘못된 주문 보내기

서버를 실행해 둔 채로 다른 터미널에서 없는 99번 상품을 주문해요.

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 99, "qty": 1}' localhost:8000/orders
```

```
HTTP/1.1 200 OK
date: Mon, 21 Dec 2026 06:17:51 GMT
server: uvicorn
content-length: 49
content-type: application/json

{"id":1,"productId":99,"qty":1,"status":"접수"}
```

주문이 만들어지고 200이 와요. 품절인 볼펜을 `'{"productId": 2, "qty": 1}'`로 주문하거나 `curl -i localhost:8000/products/9`로 없는 상품을 조회해도 200이에요. 아래부터는 응답에서 상태 줄과 본문만 옮겼어요.

### 2. find_product를 만들고 404 보내기

`main.py` 맨 윗줄의 import에 `HTTPException`을 추가하고, `OrderIn` 아래에 `find_product`를 만들어요. `read_product`는 `find_product`를 호출하도록 고쳐요.

```python
from fastapi import FastAPI, HTTPException
```

```python
def find_product(product_id: int) -> dict | None:
    for p in products:
        if p["id"] == product_id:
            return p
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

`curl -i localhost:8000/products/9`를 다시 실행하면 404와 이유가 와요.

```
HTTP/1.1 404 Not Found
{"detail":"9번 상품은 없어요"}
```

### 3. 주문에 400과 201 보내기

`create_order`의 데코레이터에 `status_code=201`을 추가하고, 주문을 만들기 전에 상품이 있는지와 품절인지 검사해요.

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

품절인 볼펜과 스프링노트 2개를 차례로 주문해요.

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 2, "qty": 1}' localhost:8000/orders
curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}' localhost:8000/orders
```

```
HTTP/1.1 400 Bad Request
{"detail":"볼펜 상품은 품절이에요"}

HTTP/1.1 201 Created
{"id":1,"productId":1,"qty":2,"status":"접수"}
```

볼펜 주문은 저장되지 않아서 스프링노트의 주문 번호가 1이에요.

### 4. 응답 모델 만들기

`OrderIn` 위에 `Product`를, 아래에 `Order`를 만들어요.

```python
class Product(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool
```

```python
class Order(BaseModel):
    id: int
    productId: int
    qty: int
    status: str
```

그다음 네 경로 함수의 첫 줄에 반환 타입을 적어요. 함수 안의 코드는 고치지 않아요.

```python
def read_products(maxPrice: int | None = None) -> list[Product]:
def read_product(product_id: int) -> Product:
def read_orders() -> list[Order]:
def create_order(order: OrderIn) -> Order:
```

서버 터미널에 오류가 있으면 [완성 코드](../131-fastapi-first/tools/shop-api-steps/s134/main.py)와 비교해 보세요.

### 5. 모델과 다른 값 반환해 보기

1번 상품 딕셔너리 끝에 `"memo": "노트 발주하기"`를 추가하고 `curl localhost:8000/products/1`을 실행하세요. 아래 첫 줄은 `-> Product`를 적기 전에 받은 응답이고, 지금은 둘째 줄처럼 `memo`가 빠져서 와요.

```
{"id":1,"name":"스프링노트","price":4500,"soldOut":false,"memo":"노트 발주하기"}
{"id":1,"name":"스프링노트","price":4500,"soldOut":false}
```

다음으로 3번 상품의 `"price"`를 `"prise"`로 바꾸고 `curl -i localhost:8000/products/3`을 실행하면 `500 Internal Server Error`가 오고, 서버 터미널에 `ResponseValidationError`가 출력돼요. 확인이 끝나면 `memo`를 지우고 `prise`를 `price`로 되돌리세요.

### 6. fetch에서 상태 코드에 따라 다르게 처리하기

2강에서 만든 `~/http-lab/main.js`의 내용을 아래 코드로 바꿔요.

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

주문 번호가 1부터 시작하도록 서버를 다시 실행하고 `~/http-lab`에서 `node main.js`를 실행하면 아래처럼 출력돼요.

```
201 주문 번호 1
400 볼펜 상품은 품절이에요
400 99번 상품은 없어요
422 수량을 다시 봐 주세요
```

### 7. 상태 코드 맞혀 보기

30쪽의 일곱 가지 상황에 상태 코드와 보내는 쪽(FastAPI, 우리 코드)을 먼저 적은 뒤 지금까지 고친 서버에 요청을 보내 확인해요. 500은 코드를 잘못 고쳐야 나오니 나머지 여섯 가지만 보내요.

```bash
curl -i localhost:8000/products/99
curl -i localhost:8000/orders --json '{"productId": 1, "qty": 2}'
curl -i localhost:8000/orders --json '{"productId": 1, "qty": 0}'
curl -i localhost:8000/orders --json '{"productId": 99, "qty": 1}'
curl -i localhost:8000/products
curl -i localhost:8000/orders --json '{"productId": 2, "qty": 1}'
```

위에서부터 404, 201, 422, 400, 200, 400이 와요. 상황마다 누가 보냈는지는 31쪽에서 확인하세요.

## 명령어 요약

| 코드와 명령 | 하는 일 |
| --- | --- |
| `from fastapi import FastAPI, HTTPException` | `HTTPException` 불러오기 |
| `raise HTTPException(status_code=404, detail="...")` | 함수를 끝내고 상태 코드와 이유 보내기 |
| `@app.post("/orders", status_code=201)` | 성공했을 때의 상태 코드 정하기 |
| `class Product(BaseModel):` | 응답 모델 만들기 |
| `def read_product(product_id: int) -> Product:` | 반환 타입에 응답 모델 적기 |
| `def read_orders() -> list[Order]:` | 여러 개를 반환하는 함수에 적기 |
| `curl -i localhost:8000/products/9` | 상태 줄과 `detail` 함께 확인하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 404와 `{"detail":"Not Found"}` | `/product/9`처럼 주소가 틀려서 처리할 함수가 없어요 | 주소의 철자를 확인해요. 우리 함수가 보낸 404라면 `detail`에 직접 적은 한국어 문장이 와요 |
| 200과 `{"status_code":404,"detail":"9번 상품은 없어요","headers":null}` | 반환 타입이 없는 함수에서 `return HTTPException(...)`을 썼어요 | `return`을 `raise`로 바꿔요 |
| 500과 `ResponseValidationError: 4 validation errors` | `-> Product`를 적은 함수에서 `return HTTPException(...)`을 썼어요 | `return`을 `raise`로 바꿔요 |
| 500과 `ResponseValidationError: 1 validation error`, `'loc': ('response', 'price')` | 반환한 딕셔너리의 키가 모델의 필드와 달라요(`prise`) | 키 이름을 모델의 필드와 똑같이 고쳐요 |
| 500과 `TypeError: '<' not supported between instances of 'str' and 'int'` | `status_code="404"`처럼 따옴표로 감쌌어요 | `status_code=404`처럼 숫자로 적어요 |
| 500과 `NameError: name 'HTTPException' is not defined. Did you mean: 'BaseException'?` | 맨 윗줄 import에 `HTTPException`이 없어요 | `from fastapi import FastAPI, HTTPException`으로 고쳐요 |
| `422 Unprocessable Content` | `qty`가 0이거나 `/products/abc`처럼 요청 형식이 틀려서 우리 함수가 실행되지 않았어요 | 보내는 본문이나 주소를 고쳐요 |
| 실패한 주문인데 `res.ok`가 true | 서버가 실패에도 200을 보내요(5강 코드) | 서버에서 `raise HTTPException`으로 상태 코드를 정해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

- `slides/`: `deck.json`에 순서와 파트가 있고, 한 장이 HTML 파일 하나예요. 발표자 노트는 `<aside>`에 있어요.
- `tools/demo.py`: 서버를 실제로 실행해 출력을 `out/res.json`에 모아요.
- `tools/gen.py`: `base.py`, `slides.py`, `slides2.py`를 읽어 슬라이드를 만들어요. 글자가 넘치거나 상자가 겹치면 `OVER`로 알려 주고, 정상이면 `0 over`로 끝나요.
- `tools/check_deck.py`: 슬라이드 파일, 노트, 구성 표의 쪽 범위를 `deck.json`과 비교해요.

`demo.py`는 임시 폴더에 `shop-api` 프로젝트를 만들고, 장면마다 `main.py`를 바꿔 서버를 새로 실행한 뒤 curl과 Node로 요청을 보내요. 시작 코드는 5강의 완성 코드이고, 마지막에 6강의 완성 코드가 `shop-api-steps/s134`와 똑같은지 확인해요. 2강 연습 서버(`../130-http-rest/shop_server.py`)도 같은 방법으로 실행해요. 8000번 포트를 쓰는 서버는 먼저 모두 종료하세요.

버전은 FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, Python 3.15.3, uv 0.14.0, curl 8.5.0, Node.js v26.15.1, Prettier 3.8.1이에요. 터미널 경로는 `/Users/haneul/shop-api`로 맞췄어요. 17쪽의 `/docs` 화면은 실제 `openapi.json`으로 다시 그린 재구성 그림이고, 27쪽의 쇼핑몰 화면은 이해를 돕는 그림이에요.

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

[← 이전: FastAPI 5강 · POST와 Pydantic으로 주문 받기](../133-fastapi-body) · [커리큘럼](../README.md) · [다음: FastAPI 7강 · 상품 CRUD와 REST →](../135-fastapi-crud)

<!-- /curriculum:nav -->
