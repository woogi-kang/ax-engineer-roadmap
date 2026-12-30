# FastAPI 7강 · 상품 CRUD와 REST

> 6강까지 우리 서버는 상품을 보여 주기만 했어요. 관리자가 지우개를 더하고 볼펜 품절을 풀고 가위를 내리려면 `main.py`의 상품 리스트를 직접 고쳐야 해요. 이번 강의는 `~/shop-api`에 상품을 더하는 `POST /products`, 통째로 바꾸는 `PUT /products/{product_id}`, 내리는 `DELETE /products/{product_id}`를 만들어요. 받는 모델 `ProductIn`과 돌려주는 모델 `Product`를 나누고, 지운 뒤에도 번호가 겹치지 않게 `next_product_id()`를 써요. 마지막에는 서버가 다시 켜지면 바꾼 상품이 모두 사라지는 장면을 보고, 8강의 PostgreSQL로 넘어가요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/135-fastapi-crud/fastapi-crud-slides.html) · [PDF 받기](https://axroadmap.com/decks/135-fastapi-crud/fastapi-crud-slides.pdf) | [FastAPI 6강 · 응답 모델과 상태 코드](../134-fastapi-errors) | [FastAPI 8강 · PostgreSQL에 저장하기](../136-fastapi-postgres) |

<!-- /curriculum:top -->

## 학습 목표

- CRUD 네 글자를 HTTP 메서드(POST, GET, PUT, DELETE), SQL(INSERT, SELECT, UPDATE, DELETE), 우리 주소 `/products`와 `/products/{product_id}`에 짝지어 말할 수 있어요.
- 고객이 보내는 `ProductIn`(id 없음)과 서버가 돌려주는 `Product`(id 있음)를 나누는 까닭을 설명해요.
- `POST /products`에서 `body.model_dump()`로 딕셔너리를 만들고 번호를 붙여 201로 돌려줘요.
- `PUT /products/{product_id}`에서 `product.update(...)`로 칸을 덮어쓰고, 칸이 빠지면 422가 오는 까닭을 PATCH와 비교해 말해요.
- `DELETE /products/{product_id}`를 `status_code=204`로 만들고, 본문이 없다는 것을 `curl -i`로 확인해요.
- `len(products) + 1`이 지운 뒤에 번호를 겹치게 만드는 장면을 재현하고 `next_product_id()`로 고쳐요.
- 서버가 다시 켜지면 메모리 리스트가 처음으로 돌아간다는 것을 확인해요.

## 시작하기 전에

- 6강 끝 코드의 `~/shop-api`에서 시작해요. `Product`, `OrderIn`, `Order`, `find_product`, `HTTPException`으로 404를 보내는 `read_product`, 품절과 없는 상품을 400으로 막는 `create_order`가 있어야 해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/shop-api` 폴더에 덮어써요. 폴더부터 없으면 [3강 실습 1번](../131-fastapi-first)으로 먼저 만들어요.
- 2강(HTTP와 REST)의 메서드 표, 201과 204, PUT과 PATCH, 같은 요청을 두 번 보내는 실험을 다시 써요. 5강의 `BaseModel`과 `Field`, 6강의 반환 타입과 `HTTPException`도 그대로 써요.
- 파이썬은 파이썬 프로그래밍 2강의 리스트 `remove`, 4강의 딕셔너리, 7강의 반복문으로 최댓값 쌓기, 9강의 "넘겨 받은 딕셔너리를 고치면 원본이 바뀐다"를 써요.
- 터미널은 두 개예요. 하나는 `uv run fastapi dev`로 서버를 켜 두고, 다른 하나에서 고객 역할로 curl을 쳐요. Windows는 Git Bash에서 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 상품 API가 필요한가요 | 3~5 | `main.py`를 고쳐 저장하는 관리자 부탁 세 가지, 관리 화면과 서버 그림, CRUD와 메서드와 SQL 짝 맞추기 |
| 2 · POST로 상품 더하기 | 6~11 | `ProductIn`과 `Product`, `POST /products` 다섯 줄, 201과 5번 상품, print로 본 `model_dump()`, 빼먹으면 500, 고객이 보낸 id는 버려짐 |
| 3 · PUT으로 통째로 바꾸기 | 12~15 | `product.update(...)`, 볼펜 품절 풀기, 칸이 빠지면 422 missing, PATCH는 405 |
| 4 · DELETE로 내리기 | 16~19 | `status_code=204`와 `remove`, 204와 두 번째 404, `len(products) + 1`의 번호 겹침, `next_product_id()` |
| 5 · 주소표 한눈에 보기 | 20~21 | 읽기·바꾸기·지우기의 같은 세 줄, `/docs` |
| 6 · 자주 나는 오류 | 22~26 | price 0의 422, 같은 POST 두 번, 없는 번호 404, 204에 본문 돌려주기, 번호 없는 DELETE와 주소창 |
| 7 · 실제 상황 | 27~29 | 관리자 부탁을 요청 세 번으로, 내린 가위 주문은 400, 다시 켜면 처음 상품으로 |
| 정리 | 30~32 | 막힐 때 보는 표, 다섯 길 정리, 오늘 더한 코드 |

## 핵심 개념

```mermaid
flowchart LR
    subgraph C["관리 화면 (고객)"]
        A1["더하기"]
        A2["바꾸기"]
        A3["내리기"]
    end
    subgraph S["서버 (main.py)"]
        B1["create_product<br/>products.append(new)"]
        B2["replace_product<br/>product.update(...)"]
        B3["delete_product<br/>products.remove(product)"]
    end
    A1 -->|"POST /products"| B1 --> R1["201"]
    A2 -->|"PUT /products/2"| B2 --> R2["200"]
    A3 -->|"DELETE /products/4"| B3 --> R3["204"]
```

### 상품을 바꿀 때마다 왜 코드를 고치면 안 되나요?

지금은 `products` 리스트가 `main.py` 안에 적혀 있어서, 지우개를 더하려면 개발자가 파일을 열고 줄을 적고 저장해야 해요. `uv run fastapi dev`가 저장을 알아채고 서버를 다시 켜 줘서 동작은 해요. 하지만 관리자는 코드를 열 수 없어요. 관리 화면의 버튼이 서버에 요청을 보내고, 서버가 리스트를 고치는 주소가 있어야 해요.

### CRUD는 무엇과 짝을 이루나요?

| CRUD | 하는 일 | 메서드 | SQL | 우리 주소 | 성공 |
| --- | --- | --- | --- | --- | --- |
| Create | 만들기 | POST | INSERT | `/products` | 201 |
| Read | 보기 | GET | SELECT | `/products`, `/products/{product_id}` | 200 |
| Update | 바꾸기 | PUT | UPDATE | `/products/{product_id}` | 200 |
| Delete | 지우기 | DELETE | DELETE | `/products/{product_id}` | 204 |

2강의 REST 규칙 그대로예요. 주소는 복수 명사 모음 `/products`와 그중 하나 `/products/{product_id}` 두 개뿐이고, 할 일은 메서드가 말해요. `/addProduct` 같은 주소는 만들지 않아요.

### 왜 받는 모델과 돌려주는 모델을 나누나요?

```python
class ProductIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False
```

`ProductIn`에는 id가 없어요. 번호를 고객에게 맡기면 두 사람이 같은 번호를 보낼 수 있으니까요. 고객이 본문에 `"id": 99`를 넣어 보내도 Pydantic은 `ProductIn`에 적힌 칸만 꺼내고 나머지는 버려요(11쪽). `gt=0`은 0보다 커야 한다는 조건이에요. 5강의 `ge=1`(1 이상)과 한 글자 차이예요. `soldOut`은 기본값이 있어서 안 보내면 `False`예요. 돌려줄 때는 6강의 `Product`(id, name, price, soldOut)를 반환 타입으로 써요.

### `model_dump()`는 왜 필요한가요?

`body`는 Pydantic 모델이라서 `body["id"] = 5`처럼 칸을 넣으면 `TypeError: 'ProductIn' object does not support item assignment`로 멈추고 고객은 500을 받아요(10쪽). `body.model_dump()`는 모델을 딕셔너리로 바꿔요. `products` 리스트 안의 다른 상품과 같은 모양이 되고, `new["id"] = ...`로 번호를 넣을 수 있어요. 딕셔너리에서는 id가 맨 뒤에 붙지만, 반환 타입 `Product`가 칸 순서를 id, name, price, soldOut으로 정리해서 응답에서는 id가 맨 앞이에요(9쪽).

### PUT에 한 칸만 보내면 왜 422인가요?

PUT은 2강에서 본 대로 통째로 바꾸는 메서드예요. 본문을 `ProductIn`으로 받기 때문에 `name`과 `price`가 빠지면 FastAPI가 `"type":"missing"`으로 막아요. 볼펜 품절만 풀 때도 이름과 가격을 지금 값 그대로 같이 보내요. `soldOut`은 기본값이 있어서 빠져도 막히지 않고 `False`가 들어가요. 품절인 볼펜의 가격만 바꾸려고 `{"name": "볼펜", "price": 5300}`을 보내면 200이 오고 품절까지 풀려요. 일부만 바꾸는 PATCH는 이번 강의에서 만들지 않았어요. 그래서 PATCH를 보내면 405가 오고, `allow` 헤더에는 이 주소의 첫 번째 길인 GET만 적혀요(15쪽). 이 주소에 무엇이 있는지는 `/docs`가 정확해요.

### `product.update(...)`만 했는데 왜 리스트가 바뀌나요?

`find_product`가 돌려준 `product`는 `products` 리스트 안에 있는 바로 그 딕셔너리예요. `update`는 괄호 안 딕셔너리의 칸을 넣고 같은 키는 덮어써요. 그래서 리스트를 따로 고치지 않아도 2번 상품의 `soldOut`이 바뀌어요. 파이썬 프로그래밍 9강에서 함수에 넘긴 딕셔너리를 고치면 원본이 바뀐 것과 같아요.

### DELETE는 왜 아무것도 돌려주지 않나요?

`status_code=204`는 "지웠고, 돌려줄 본문은 없어요"라는 뜻이에요. 그래서 반환 타입도 `return`도 두지 않아요. 함수가 `None`으로 끝나면 FastAPI는 본문 없이 204를 보내요. 204 경로에 안내 글을 `return`하면 조용히 버려지고, `-> Product`를 붙이면 서버가 `AssertionError: Status code 204 must not have a response body`로 켜지지 않아요(25쪽).

### `len(products) + 1`은 무엇이 문제인가요?

5강의 주문 번호처럼 개수에 1을 더하면, 지운 뒤에 번호가 겹쳐요. 상품 넷에 지우개를 더하면 5번이에요. 가위 4번을 지우면 다시 넷이라, 마스킹테이프도 5번을 받아요. `GET /products/5`는 앞의 지우개만 찾아서, 마스킹테이프는 번호로 찾지도 지우지도 못해요(18쪽). 그래서 `next_product_id()`는 반복문으로 가장 큰 id를 찾아 1을 더해요. 지금 있는 어떤 상품보다도 큰 번호라 겹치지 않아요. 다만 지운 번호를 기억하지는 않아서, 가장 큰 5번을 지우고 더하면 새 상품이 다시 5번을 받아요. 상품이 하나도 없으면 반복을 돌지 않고 1을 돌려줘요. 주문은 지우는 주소가 없어서 `len(orders) + 1`로 둬도 겹치지 않아요.

### 왜 다시 켜면 상품이 처음으로 돌아가나요?

`products` 리스트는 서버 프로그램의 메모리에만 있어요. `main.py`를 저장해서 서버가 다시 켜지거나, `Ctrl+C`로 끄고 다시 켜면 `main.py`를 처음부터 실행해서 상품 네 개로 돌아가요(29쪽). 8강에서 상품을 PostgreSQL 표에 저장해서 이 문제를 풀어요.

## 실습

### 1. 서버 켜기 (서버 터미널)

```bash
cd ~/shop-api
uv run fastapi dev
```

서버 터미널은 켜 둔 채로 두고, 아래 curl은 새 터미널(고객)에서 쳐요. 코드를 고쳐 저장할 때마다 서버가 다시 켜지고 상품은 처음 네 개로 돌아가요.

### 2. `ProductIn`과 `POST /products` 더하기

`main.py`의 `orders = []` 아래에 `ProductIn`을 더해요.

```python
class ProductIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False
```

`read_product` 아래에 만들기 길을 더해요. 번호는 일단 5강의 주문처럼 붙여요(4번에서 고쳐요).

```python
@app.post("/products", status_code=201)
def create_product(body: ProductIn) -> Product:
    new = body.model_dump()
    new["id"] = len(products) + 1
    products.append(new)
    return new
```

저장하고 지우개를 보내요.

```bash
curl -i -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
```

```
HTTP/1.1 201 Created
date: Mon, 21 Dec 2026 06:00:37 GMT
server: uvicorn
content-length: 56
content-type: application/json

{"id":5,"name":"지우개","price":5200,"soldOut":false}
```

`curl localhost:8000/products`로 보면 다섯 번째에 지우개가 있어요. 한 줄로 오는 JSON을 상품마다 끊어서 적었어요.

```
[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},
{"id":2,"name":"볼펜","price":5000,"soldOut":true},
{"id":3,"name":"필통","price":5500,"soldOut":false},
{"id":4,"name":"가위","price":4800,"soldOut":false},
{"id":5,"name":"지우개","price":5200,"soldOut":false}]
```

### 3. `PUT /products/{product_id}` 더하기

`create_product` 아래에 바꾸기 길을 더하고 저장해요.

```python
@app.put("/products/{product_id}")
def replace_product(product_id: int, body: ProductIn) -> Product:
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    product.update(body.model_dump())
    return product
```

볼펜 품절을 풀어요. 세 칸을 모두 보내요.

```bash
curl -i -X PUT localhost:8000/products/2 -H "Content-Type: application/json" -d '{"name": "볼펜", "price": 5000, "soldOut": false}'
```

```
HTTP/1.1 200 OK
date: Mon, 21 Dec 2026 06:00:42 GMT
server: uvicorn
content-length: 53
content-type: application/json

{"id":2,"name":"볼펜","price":5000,"soldOut":false}
```

`soldOut` 하나만 보내면 422예요.

```bash
curl -i -X PUT localhost:8000/products/2 -H "Content-Type: application/json" -d '{"soldOut": false}'
```

```
HTTP/1.1 422 Unprocessable Content
date: Mon, 21 Dec 2026 06:00:43 GMT
server: uvicorn
content-length: 193
content-type: application/json

{"detail":[{"type":"missing","loc":["body","name"],"msg":"Field required","input":{"soldOut":false}},{"type":"missing","loc":["body","price"],"msg":"Field required","input":{"soldOut":false}}]}
```

### 4. `DELETE /products/{product_id}` 더하고 번호 겹침 보기

`replace_product` 아래에 지우기 길을 더하고 저장한 뒤 가위를 지워요.

```python
@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    products.remove(product)
```

```bash
curl -i -X DELETE localhost:8000/products/4
```

```
HTTP/1.1 204 No Content
date: Mon, 21 Dec 2026 06:00:46 GMT
server: uvicorn
content-type: application/json

```

같은 명령을 한 번 더 치면 `404 Not Found`와 `{"detail":"4번 상품은 없어요"}`가 와요.

이제 저장해서 서버를 처음 상품으로 되돌린 뒤, 지우개 더하기, 가위 지우기, 마스킹테이프 더하기를 차례로 보내요.

```bash
curl -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
curl -X DELETE localhost:8000/products/4
curl -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "마스킹테이프", "price": 5500}'
curl localhost:8000/products
```

```
{"id":5,"name":"지우개","price":5200,"soldOut":false}
{"id":5,"name":"마스킹테이프","price":5500,"soldOut":false}
[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},
{"id":2,"name":"볼펜","price":5000,"soldOut":true},
{"id":3,"name":"필통","price":5500,"soldOut":false},
{"id":5,"name":"지우개","price":5200,"soldOut":false},
{"id":5,"name":"마스킹테이프","price":5500,"soldOut":false}]
```

5번이 둘이에요. `find_product` 아래에 `next_product_id`를 더하고, `create_product`의 번호 줄을 바꿔요.

```python
def next_product_id() -> int:
    biggest = 0
    for m in products:
        if m["id"] > biggest:
            biggest = m["id"]
    return biggest + 1
```

```python
    new["id"] = next_product_id()
```

저장한 뒤 같은 네 줄을 다시 보내면 마스킹테이프가 6번을 받아요.

```
{"id":5,"name":"지우개","price":5200,"soldOut":false}
{"id":6,"name":"마스킹테이프","price":5500,"soldOut":false}
[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},
{"id":2,"name":"볼펜","price":5000,"soldOut":true},
{"id":3,"name":"필통","price":5500,"soldOut":false},
{"id":5,"name":"지우개","price":5200,"soldOut":false},
{"id":6,"name":"마스킹테이프","price":5500,"soldOut":false}]
```

이것이 오늘의 끝 코드예요. 내 코드와 다르면 [끝 코드 전체](tools/code/end.py)와 견줘 봐요. 브라우저에서 `localhost:8000/docs`를 열면 POST /products, PUT /products/{product_id}, DELETE /products/{product_id}가 더해져 있어요.

### 5. 변형: 내린 상품을 주문해 보기

4번에서 가위를 지운 서버에 이어서 보내요. 그사이 저장하면서 볼펜이 다시 품절이 됐으니 PUT으로 먼저 풀어요. 품절을 푼 볼펜은 주문되고, 지운 가위는 6강의 `create_order`가 그대로 막아요.

```bash
curl -X PUT localhost:8000/products/2 -H "Content-Type: application/json" -d '{"name": "볼펜", "price": 5000, "soldOut": false}'
curl -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 2, "qty": 1}'
curl -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 4, "qty": 1}'
```

```
{"id":2,"name":"볼펜","price":5000,"soldOut":false}
{"id":1,"productId":2,"qty":1,"status":"접수"}
{"detail":"4번 상품은 없어요"}
```

마지막 줄의 상태 번호는 400이에요(서버 터미널의 줄 끝에 `400`). 그다음 `main.py`를 한 번 저장하고 `curl localhost:8000/products`를 다시 쳐 보세요. 지우개와 마스킹테이프는 사라지고 가위가 돌아오고 볼펜은 다시 품절이에요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run fastapi dev` | 서버 켜기(저장하면 다시 켜져요, 끄기는 `Ctrl+C`) |
| `curl -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'` | 상품 더하기(201) |
| `curl -X PUT localhost:8000/products/2 -H "Content-Type: application/json" -d '{"name": "볼펜", "price": 5000, "soldOut": false}'` | 상품 통째로 바꾸기(200) |
| `curl -i -X DELETE localhost:8000/products/4` | 상품 내리기(204, 본문 없음) |
| `curl localhost:8000/products` | 지금 상품과 번호 보기 |
| `@app.post("/products", status_code=201)` | 만들기 길과 성공 번호 |
| `@app.delete("/products/{product_id}", status_code=204)` | 지우기 길과 본문 없는 성공 |
| `body.model_dump()` | 모델을 딕셔너리로 바꾸기 |
| `product.update(body.model_dump())` | 같은 키는 덮어쓰고 칸을 한 번에 넣기 |
| `products.remove(product)` | 리스트에서 그 상품 빼기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `422` + `"type":"missing"` (PUT) | PUT 본문에 `name`이나 `price`가 없어요 | 세 칸을 모두 보내요 |
| 가격만 바꿨는데 품절이 풀렸어요 | PUT 본문에 `soldOut`이 빠져서 기본값 `False`가 들어갔어요 | `"soldOut": true`까지 보내요 |
| `422` + `"type":"greater_than"` | `price`가 0 이하예요 | 1원 이상으로 보내요 |
| `404` + `{"detail":"9번 상품은 없어요"}` | 없는 번호를 바꾸거나 지웠어요 | `curl localhost:8000/products`로 번호를 봐요 |
| `405 Method Not Allowed` | PATCH를 보냈거나 DELETE에 번호를 빼먹었어요 | `/docs`에서 주소와 메서드를 봐요. `allow`에는 첫 번째 길만 적혀요 |
| `500 Internal Server Error`, 서버에 `TypeError: 'ProductIn' object does not support item assignment` | 모델에 `["id"]`로 칸을 넣었어요 | `new = body.model_dump()`로 바꾼 뒤 넣어요 |
| `AssertionError: Status code 204 must not have a response body` | 204 경로에 `-> Product` 같은 반환 타입을 붙였어요 | 반환 타입과 `return`을 빼요 |
| 204인데 `return`한 안내 글이 안 와요 | 204는 본문이 없다는 약속이라 버려져요 | 안내가 필요하면 화면 쪽에서 적어요 |
| id가 같은 상품이 둘이에요 | `len(products) + 1`로 번호를 붙였어요 | `next_product_id()`로 바꿔요 |
| 브라우저 주소창에 `/products/4`를 넣었는데 안 지워져요 | 주소창은 늘 GET이에요 | `curl -X DELETE`나 `/docs`의 Try it out을 써요 |
| 다시 켜니 상품이 처음으로 돌아갔어요 | 상품이 서버 메모리 리스트에만 있어요 | 8강에서 PostgreSQL에 저장해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/main.py           6강 끝 코드 (이 강의를 시작할 때의 main.py)
slides/
  deck.json             슬라이드 순서와 파트 구분
  *.html                한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  code/end.py           7강 끝 코드 (shop-api 7강 끝 코드)
  demo.py               서버를 uv run fastapi dev로 켜고 curl을 실제로 보내 out/res.json에 모아요
  gen.py                장 생성(base.py, slides.py, slides2.py를 읽어요)
  out/res.json          실제 출력, 단계별 코드, openapi.json
fastapi-crud-slides.html  배포용 HTML
fastapi-crud-slides.pdf   슬라이드 PDF
```

출력은 `tools/demo.py`가 임시 폴더에 `uv init --no-package shop-api`와 `uv add "fastapi[standard]"`로 프로젝트를 만들고, FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, Python 3.15.3, uv 0.14.0, curl 8.5.0으로 실제로 실행해서 모았어요. 경로는 `/Users/haneul/shop-api`로 바꿔 적었어요. 중간 단계 코드(`len(products) + 1`, print 세 줄, `model_dump()` 뺀 코드, 204에 본문을 돌려주는 두 가지, 관리자가 손으로 고친 상품 리스트)는 `demo.py`가 `end.py`에서 만들고 assert로 확인해요. 저장은 파일을 다시 쓰는 것으로, `Ctrl+C`는 서버 프로세스 묶음에 SIGINT를 보내는 것으로 했어요. 다시 찍기 전에 8000번을 쓰는 서버를 모두 꺼요.

- 한 줄로 오는 JSON 응답은 슬라이드와 교안에서 상품마다 줄을 나눠 보여 줬어요(노트에 적었어요).
- 응답 헤더나 Traceback의 FastAPI 안쪽 줄을 줄인 장은 노트에 적었어요.
- 재구성 그림: 21쪽 `/docs`는 브라우저 화면을 찍지 못해서 실제 서버의 `openapi.json`의 paths로 다시 그렸어요(색은 Swagger UI의 색). 4쪽 관리 화면은 상상해서 그린 그림이에요. 편집기 창은 실제 코드로 그렸어요.
- `gen.py`는 글자 폭(JetBrains Mono ASCII 0.6em, 한글 0.92em)으로 터미널, 편집기, 꼬리표가 상자 밖으로 넘치지 않는지 계산해요. 슬라이드를 고치면 아래 명령으로 HTML과 PDF를 다시 만들고 고친 장을 원본 크기로 봐요.
- Windows 명령은 실행해 보지 않았어요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-crud-slides.html
node ../tools/export.js slides fastapi-crud-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 6강 · 응답 모델과 상태 코드](../134-fastapi-errors) · [커리큘럼](../README.md) · [다음: FastAPI 8강 · PostgreSQL에 저장하기 →](../136-fastapi-postgres)

<!-- /curriculum:nav -->
