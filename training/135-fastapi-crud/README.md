# FastAPI 7강 · 상품 CRUD와 REST

> 상품을 등록하고 수정하고 삭제하는 API를 `~/shop-api`에 추가해요. 요청을 받는 모델 `ProductIn`과 응답 모델 `Product`를 나누고, 수정할 때 필드를 빠뜨리거나 없는 상품을 삭제하면 어떤 응답이 오는지 확인해요. 상품을 삭제한 뒤에 번호가 겹치는 문제는 `next_product_id()`로 고쳐요. 바꾼 내용은 서버를 다시 시작하면 사라져요. 8강에서 상품을 PostgreSQL에 저장해 이 문제를 해결해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/135-fastapi-crud/fastapi-crud-slides.html) · [PDF 받기](https://axroadmap.com/decks/135-fastapi-crud/fastapi-crud-slides.pdf) | [FastAPI 6강 · 응답 모델과 상태 코드](../134-fastapi-errors) | [FastAPI 8강 · PostgreSQL에 저장하기](../136-fastapi-postgres) |

<!-- /curriculum:top -->

## 학습 목표

- CRUD의 네 작업을 HTTP 메서드(POST, GET, PUT, DELETE), SQL(INSERT, SELECT, UPDATE, DELETE)과 짝짓고, 작업마다 `/products`와 `/products/{product_id}` 가운데 어느 주소로 요청을 보내는지 말해요.
- 요청을 받는 `ProductIn`에는 `id`가 없고 응답 모델 `Product`에는 있는 이유를 설명해요.
- `POST /products`에서 `body.model_dump()`로 딕셔너리를 만들고, 번호를 붙여 201로 응답해요.
- `PUT /products/{product_id}`에서 `product.update(...)`로 값을 덮어쓰고, 필드가 빠졌을 때 PUT과 PATCH의 결과가 어떻게 다른지 설명해요.
- `DELETE /products/{product_id}`를 `status_code=204`로 만들고, 응답에 본문이 없는지 `curl -i`로 확인해요.
- `len(products) + 1` 때문에 번호가 겹치는 상황을 직접 만들어 보고 `next_product_id()`로 고쳐요.
- 서버를 다시 시작하면 상품 목록이 처음으로 돌아가는 이유를 설명해요.

## 시작하기 전에

- 6강에서 완성한 `~/shop-api`를 이어서 써요. `main.py`에는 `Product`, `OrderIn`, `Order`, `find_product`가 있고, `read_product`는 없는 상품에 404를, `create_order`는 없거나 품절인 상품의 주문에 400을 보내야 해요. 파일이 없거나 코드가 다르면 [시작 파일](./start/)을 받아 `~/shop-api` 폴더에 덮어쓰세요. 폴더가 없으면 [3강 실습 1번](../131-fastapi-first)을 보고 먼저 만들어요.
- 2강의 메서드 표, 201과 204, PUT과 PATCH의 차이, 5강의 `BaseModel`과 `Field`, 6강의 반환 타입과 `HTTPException`을 다시 써요.
- 파이썬 프로그래밍에서 배운 것 가운데 리스트 `remove`(2강), 딕셔너리(4강), 반복문으로 최댓값 구하기(7강)를 써요. 함수에 넘긴 딕셔너리를 고치면 원본도 바뀐다는 9강의 내용도 다시 나와요.
- 터미널은 두 개를 열어요. 한쪽에서는 `uv run fastapi dev`로 서버를 실행하고, 다른 쪽에서는 curl로 요청을 보내요. Windows에서는 Git Bash를 쓰세요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 상품 API가 필요한 이유 | 3~5 | `main.py`를 고쳐 관리자의 부탁 세 가지 처리하기, 관리 화면과 서버 사이의 요청, CRUD와 메서드와 SQL의 관계 |
| 2 · POST로 상품 등록하기 | 6~11 | `ProductIn`과 `Product`, `POST /products`, 201과 5번 상품, `model_dump()` 전과 후, 빠뜨렸을 때의 500, 요청에 넣은 id가 버려지는 결과 |
| 3 · PUT으로 상품 수정하기 | 12~15 | `product.update(...)`, 볼펜 품절 해제, 필드가 빠졌을 때의 422, 만들지 않은 PATCH의 405 |
| 4 · DELETE로 상품 삭제하기 | 16~19 | `status_code=204`와 `remove`, 첫 번째 204와 두 번째 404, `len(products) + 1`로 번호가 겹치는 순서, `next_product_id()` |
| 5 · 완성한 API 확인하기 | 20~21 | 조회, 수정, 삭제 함수에 똑같이 들어가는 세 줄, `/docs` |
| 6 · 자주 나는 오류 | 22~26 | 가격에 0을 넣었을 때의 422, 두 번 보낸 POST, 없는 번호의 404, 204에서 값을 반환한 코드, 번호를 빠뜨린 DELETE와 주소창에서 보낸 GET |
| 7 · 상품 관리에 적용하기 | 27~29 | 관리자의 부탁을 요청으로 처리하기, 삭제한 가위 주문의 400, 다시 시작한 뒤의 상품 목록 |
| 정리 | 30~32 | 오류와 해결 방법, 완성한 상품 API, 추가한 코드 |

## 핵심 개념

### 실무 상황 (3쪽)

상품을 맡은 관리자가 볼펜의 품절을 풀어 달라고 개발자에게 연락했어요. 지우개를 5,200원에 새로 등록하고, 이제 팔지 않는 가위는 목록에서 빼 달라는 부탁도 함께 왔어요. 상품은 모두 `main.py`의 `products` 리스트에 적혀 있어서, 코드를 다루지 않는 관리자가 직접 바꿀 방법이 없어요.

개발자는 파일을 열어 볼펜 줄을 고치고, 가위 줄을 지운 자리에 지우개를 적었어요. 저장하자 서버가 다시 시작됐고, 메모리에 있던 주문도 함께 사라졌어요. 고친 코드는 두 줄뿐이지만, 다음에 가격 하나가 바뀌어도 관리자는 또 부탁해야 해요.

### 배우는 내용 (4~5쪽)

관리자가 관리 화면에서 버튼을 누르면 서버가 `products` 리스트를 고치도록 상품 API를 만들어요. 데이터를 다루는 네 작업인 등록(Create), 조회(Read), 수정(Update), 삭제(Delete)의 영어 첫 글자를 모아 CRUD라고 해요. 조회는 3강과 4강에서 만들었으니 나머지 세 작업을 추가해요. 관리 화면은 아직 없으니 요청은 curl로 보내요.

```mermaid
flowchart LR
    subgraph C["관리 화면"]
        A1["등록"]
        A2["수정"]
        A3["삭제"]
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

| CRUD | 작업 | 메서드 | SQL | 주소 | 성공 |
| --- | --- | --- | --- | --- | --- |
| Create | 등록 | POST | INSERT | `/products` | 201 |
| Read | 조회 | GET | SELECT | `/products`, `/products/{product_id}` | 200 |
| Update | 수정 | PUT | UPDATE | `/products/{product_id}` | 200 |
| Delete | 삭제 | DELETE | DELETE | `/products/{product_id}` | 204 |

주소는 2강에서 배운 REST 규칙을 따라요. `/products`는 상품 전체, `/products/{product_id}`는 상품 하나를 가리키고, 어떤 작업인지는 메서드로 구분해요. `/addProduct`처럼 작업 이름을 넣은 주소는 만들지 않아요.

### 필요한 이유 (3, 27쪽)

관리자가 부탁한 세 가지를 두 방법으로 처리해 봤어요. 상품 목록은 똑같이 바뀌었지만 바꾸는 사람과 과정이 달라요.

| | `main.py`를 고칠 때 | 상품 API를 쓸 때 |
| --- | --- | --- |
| 바꾸는 사람 | 코드를 고칠 수 있는 개발자 | 관리 화면을 쓰는 관리자 |
| 하는 일 | 파일을 열어 두 줄을 고치고 저장해요 | POST, PUT, DELETE 요청을 한 번씩 보내요 |
| 서버 | 저장할 때마다 다시 시작해요 | 실행 중인 서버에 바로 반영돼요 |
| 가격에 0을 넣으면 | 그대로 저장돼요 | 422가 와서 등록되지 않아요 |

### 요청 모델과 응답 모델 나누기 (6, 11쪽)

```python
class ProductIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False
```

등록과 수정 요청의 본문은 `ProductIn`으로 받아요. `gt=0`은 0보다 큰 값만 받는 조건이고, `soldOut`을 보내지 않으면 기본값 `False`가 들어가요. 응답에는 6강에서 만든 `Product`를 써요.

`Product`에 있는 `id`가 `ProductIn`에는 없어요. 보내는 쪽에서 번호를 정하면 두 사람이 같은 번호를 보낼 수 있어서 서버에서 번호를 붙여요. 상품이 5번까지 있을 때 본문에 `"id": 99`를 넣어 보냈더니, 오류 없이 6번으로 등록됐어요. Pydantic은 `ProductIn`에 적힌 필드만 읽고 나머지는 버려요.

### 상품 등록하기 (7~10쪽)

`create_product`는 본문을 딕셔너리로 바꾸고, 번호를 넣어서 `products`에 추가해요. 매개변수 `body`는 Pydantic 모델이라서 `body["id"] = 5`처럼 값을 넣으면 `TypeError: 'ProductIn' object does not support item assignment`가 나고, 요청을 보낸 쪽은 500을 받아요. `body.model_dump()`를 호출하면 `products`의 다른 상품처럼 딕셔너리가 되어 `new["id"]`에 번호를 넣을 수 있어요.

나중에 넣은 `id`는 딕셔너리의 맨 뒤에 있지만 응답에서는 맨 앞에 나와요. FastAPI가 반환값을 `Product`에 적은 순서인 `id`, `name`, `price`, `soldOut`으로 정리해서 보내기 때문이에요.

### 상품 수정하기 (12~15쪽)

`find_product`는 `products` 리스트에 들어 있는 바로 그 딕셔너리를 반환해요. 여기에 `product.update(body.model_dump())`를 실행하면 같은 키의 값을 덮어써서 상품 목록도 함께 바뀌어요. 본문에 없는 `id`는 그대로 남아요.

PUT은 상품 정보를 통째로 바꾸는 메서드라서, 바꾸지 않을 값도 함께 보내야 해요. 필드를 빠뜨렸을 때의 결과는 그 필드에 기본값이 있는지에 따라 달라요.

| 품절인 볼펜에 보낸 본문 | 결과 |
| --- | --- |
| `{"soldOut": false}` | 422. `name`과 `price`가 빠졌다는 `missing` 오류가 두 개 와요 |
| `{"name": "볼펜", "price": 5300}` | 200. 가격이 바뀌면서 `soldOut`에 `False`가 들어가 품절도 해제돼요 |
| `{"name": "볼펜", "price": 5300, "soldOut": true}` | 200. 가격만 바뀌어요 |

일부 필드만 바꾸는 PATCH는 [28강](../228-fastapi-partial-update)에서 만들어요. 지금은 없는 메서드라서 405가 와요. 이때 `allow` 헤더에는 이 주소에 가장 먼저 등록한 GET만 나오니, 쓸 수 있는 메서드는 `/docs`에서 확인하세요.

### 상품 삭제하기 (16~17, 25쪽)

`delete_product`는 상품을 리스트에서 빼고 204로 응답해요. 204는 요청이 성공했고 본문은 없다는 상태 코드라서 `return`과 반환 타입을 적지 않아요. 같은 상품을 한 번 더 삭제하면 이미 목록에 없어서 404가 와요.

204로 응답하는 함수에서 안내 문장을 반환하면 상품은 삭제되지만 문장은 오지 않아요. 반환 타입 `-> Product`까지 적으면 `AssertionError: Status code 204 must not have a response body`가 나서 서버가 시작되지 않아요.

### 겹치지 않는 번호 붙이기 (18~19쪽)

5강의 주문 번호처럼 개수에 1을 더하면, 상품을 삭제한 뒤에 같은 번호가 또 나와요.

| 순서 | `len(products) + 1` | `next_product_id()` |
| --- | --- | --- |
| 상품 네 개에 지우개 등록 | 5번 | 5번 |
| 4번 가위 삭제 | 상품이 다시 네 개 | 가장 큰 번호는 5 |
| 마스킹테이프 등록 | 또 5번 | 6번 |

번호가 겹치면 `GET /products/5`에는 먼저 찾은 지우개만 나와서, 마스킹테이프는 번호로 조회하거나 수정하거나 삭제할 수 없어요. `next_product_id()`는 반복문으로 가장 큰 번호를 찾아 1을 더하기 때문에 지금 있는 상품과 겹치지 않아요. 다만 삭제한 번호를 따로 저장하지는 않아서, 번호가 가장 큰 상품을 삭제하면 다음 상품이 그 번호를 다시 받아요. 주문은 삭제하는 API가 없으니 `len(orders) + 1`을 그대로 써요.

### 장단점 (29쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 상품 API로 바꾸기 | 관리자가 바꾼 내용이 다음 조회와 주문부터 적용돼요 | 지금은 리스트에만 저장해서 서버를 다시 시작하면 처음 상품 네 개로 돌아가요(8강에서 해결해요). 13강에서 로그인을 추가하기 전에는 주소를 아는 사람이면 누구나 상품을 바꿀 수 있어요 |
| PUT으로 수정하기 | `update` 한 줄로 세 필드를 덮어써요 | 바꾸지 않을 값도 보내야 하고, `soldOut`을 빠뜨리면 품절이 해제돼요 |
| PATCH로 수정하기 | 바꿀 필드만 보내면 돼요 | 본문에 어떤 필드가 들어 있었는지 구분하는 코드를 더 적어야 해요 |

### 선택 기준

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 새 상품을 팔기 시작해요 | `POST /products` | 지우개 등록 |
| 이름이나 가격이 바뀌었어요 | `PUT /products/{product_id}` | 볼펜 가격 인상 |
| 잠깐 팔지 않아요 | `soldOut`을 `true`로 바꾸는 PUT | 재입고를 기다리는 볼펜 |
| 앞으로 팔지 않고, 받은 주문도 없어요 | `DELETE /products/{product_id}` | 잘못 등록한 상품 |
| 개발자만 바꾸는 값이에요 | API를 만들지 않고 코드에 적어요 | `GET /`의 인사말 |

주문이 있는 상품을 삭제하면 주문에는 `productId`만 남아서, 어떤 상품이었는지 상품 목록에서 찾을 수 없어요.

## 실습

### 1. 서버 실행하기

```bash
cd ~/shop-api
uv run fastapi dev
```

이 터미널에서는 서버를 계속 실행하고, 아래 curl 명령은 새 터미널에서 입력해요. 코드를 고쳐 저장할 때마다 서버가 다시 시작되고 상품은 처음 네 개로 돌아가요.

### 2. `ProductIn`과 `POST /products` 추가하기

`main.py`의 `orders = []` 아래에 `ProductIn`을 추가해요.

```python
class ProductIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False
```

`read_product` 아래에 상품을 등록하는 함수를 추가해요. 번호는 우선 5강의 주문처럼 붙이고 실습 4번에서 고쳐요.

```python
@app.post("/products", status_code=201)
def create_product(body: ProductIn) -> Product:
    new = body.model_dump()
    new["id"] = len(products) + 1
    products.append(new)
    return new
```

저장한 다음 지우개를 등록해요. 아래 응답부터는 `date`와 `server` 헤더를 빼고 적었어요.

```bash
curl -i -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
```

```
HTTP/1.1 201 Created
content-length: 56
content-type: application/json

{"id":5,"name":"지우개","price":5200,"soldOut":false}
```

`curl localhost:8000/products`로 목록을 조회하면 맨 끝에 5번 지우개가 있어요.

### 3. `PUT /products/{product_id}` 추가하기

`create_product` 아래에 상품을 수정하는 함수를 추가하고 저장해요.

```python
@app.put("/products/{product_id}")
def replace_product(product_id: int, body: ProductIn) -> Product:
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    product.update(body.model_dump())
    return product
```

볼펜의 품절을 해제해요. `soldOut`만 바꾸더라도 세 필드를 모두 보내요.

```bash
curl -i -X PUT localhost:8000/products/2 -H "Content-Type: application/json" -d '{"name": "볼펜", "price": 5000, "soldOut": false}'
```

```
HTTP/1.1 200 OK
content-length: 53
content-type: application/json

{"id":2,"name":"볼펜","price":5000,"soldOut":false}
```

`soldOut` 하나만 보내면 `name`과 `price`가 빠져서 422가 와요.

```bash
curl -i -X PUT localhost:8000/products/2 -H "Content-Type: application/json" -d '{"soldOut": false}'
```

```
HTTP/1.1 422 Unprocessable Content
content-length: 193
content-type: application/json

{"detail":[{"type":"missing","loc":["body","name"],"msg":"Field required","input":{"soldOut":false}},{"type":"missing","loc":["body","price"],"msg":"Field required","input":{"soldOut":false}}]}
```

### 4. `DELETE /products/{product_id}` 추가하고 겹치는 번호 고치기

`replace_product` 아래에 상품을 삭제하는 함수를 추가해요. 저장한 다음 가위를 삭제해요.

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

응답에는 `HTTP/1.1 204 No Content`와 헤더만 있고 본문은 없어요. 같은 명령을 한 번 더 실행하면 `404 Not Found`와 `{"detail":"4번 상품은 없어요"}`가 와요.

`main.py`를 다시 저장해서 상품을 처음 네 개로 되돌려요. 그다음 지우개를 등록하고, 가위를 삭제하고, 마스킹테이프를 등록해요.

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

목록은 실제로 한 줄로 나오지만 상품마다 줄을 나눠 적었어요. 지우개와 마스킹테이프가 모두 5번이에요. `find_product` 아래에 `next_product_id`를 추가하고, `create_product`에서 번호를 넣는 줄은 `new["id"] = next_product_id()`로 고쳐요.

```python
def next_product_id() -> int:
    biggest = 0
    for p in products:
        if p["id"] > biggest:
            biggest = p["id"]
    return biggest + 1
```

저장한 다음 위의 명령 네 줄을 다시 실행하면 마스킹테이프의 응답이 `{"id":6,"name":"마스킹테이프","price":5500,"soldOut":false}`로 바뀌고, 목록의 번호도 1, 2, 3, 5, 6이 돼요. 여기까지가 이번 강의의 완성 코드예요. 결과가 다르면 [완성 코드 전체](tools/code/end.py)와 비교해 보세요. 브라우저에서 `localhost:8000/docs`를 열면 `POST /products`, `PUT /products/{product_id}`, `DELETE /products/{product_id}`가 추가돼 있어요.

### 5. 변형: 삭제한 상품 주문하기

실습 4번에서 가위를 삭제한 서버에 이어서 요청을 보내요. 코드를 저장하면서 볼펜이 다시 품절로 돌아갔으니 PUT으로 먼저 해제해요. 볼펜 주문은 접수되지만, 삭제한 가위를 주문하면 6강에서 만든 `create_order`가 오류를 보내요.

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

마지막 요청의 상태 코드는 400이에요. 서버 터미널에 남은 기록의 줄 끝에서 확인할 수 있어요. 이제 `main.py`를 한 번 더 저장하고 `curl localhost:8000/products`를 실행해 보세요. 지우개와 마스킹테이프는 없고, 가위가 다시 있고, 볼펜은 품절로 나와요.

## 명령어 요약

| 명령과 코드 | 하는 일 |
| --- | --- |
| `uv run fastapi dev` | 서버를 실행해요. 저장하면 다시 시작하고, `Ctrl+C`로 종료해요 |
| `curl -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'` | 상품을 등록해요(201) |
| `curl -X PUT localhost:8000/products/2 -H "Content-Type: application/json" -d '{"name": "볼펜", "price": 5000, "soldOut": false}'` | 상품 정보를 통째로 바꿔요(200) |
| `curl -i -X DELETE localhost:8000/products/4` | 상품을 삭제해요(204, 본문 없음) |
| `curl localhost:8000/products` | 상품 목록과 번호를 조회해요 |
| `@app.post("/products", status_code=201)` | 상품 등록 요청을 받고 201로 응답해요 |
| `@app.delete("/products/{product_id}", status_code=204)` | 상품 삭제 요청을 받고 본문 없이 204로 응답해요 |
| `body.model_dump()` | Pydantic 모델을 딕셔너리로 변환해요 |
| `product.update(body.model_dump())` | 본문의 값을 상품 딕셔너리에 한 번에 덮어써요 |
| `products.remove(product)` | 리스트에서 상품을 삭제해요 |

## 문제 해결

| 오류 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `422` + `"type":"missing"` (PUT) | PUT 본문에 `name`이나 `price`가 없어요 | 세 필드를 모두 보내요 |
| 가격만 바꿨는데 품절도 해제됐어요 | PUT 본문에 `soldOut`이 빠져서 기본값 `False`가 들어갔어요 | 본문에 `"soldOut": true`를 함께 넣어요 |
| `422` + `"type":"greater_than"` | `price`가 0 이하예요 | 1 이상으로 보내요 |
| `404` + `{"detail":"9번 상품은 없어요"}` | 없는 번호를 수정하거나 삭제했어요 | `curl localhost:8000/products`로 번호를 확인해요 |
| `405 Method Not Allowed` | PATCH를 보냈거나 DELETE 주소에 번호를 빠뜨렸어요 | `/docs`에서 주소와 메서드를 확인해요. `allow` 헤더에는 가장 먼저 등록한 메서드만 나와요 |
| `500 Internal Server Error`, 서버에 `TypeError: 'ProductIn' object does not support item assignment` | Pydantic 모델에 `["id"]`로 값을 넣었어요 | `new = body.model_dump()`로 변환한 다음 `new`에 넣어요 |
| `AssertionError: Status code 204 must not have a response body` | 204로 응답하는 함수에 `-> Product` 같은 반환 타입을 적었어요 | 반환 타입과 `return`을 지워요 |
| 삭제한 뒤 반환한 안내 문장이 오지 않아요 | 204 응답에는 본문이 없어요 | 안내 문장은 화면에서 보여 주거나, 상태 코드를 200으로 바꿔요 |
| id가 같은 상품이 두 개예요 | `len(products) + 1`로 번호를 붙였어요 | `next_product_id()`로 바꿔요 |
| 브라우저 주소창에 `/products/4`를 넣었는데 삭제되지 않아요 | 주소창에서는 GET 요청을 보내요 | `curl -X DELETE`나 `/docs`의 Try it out으로 DELETE를 보내요 |
| 서버를 다시 시작하니 상품이 처음으로 돌아갔어요 | 상품이 서버 메모리의 리스트에만 있어요 | 8강에서 PostgreSQL에 저장해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/main.py           6강 완성 코드 (이 강의를 시작할 때의 main.py)
slides/                 deck.json은 슬라이드 순서와 파트 구분
  *.html                한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  code/end.py           7강 완성 코드
  demo.py               서버를 uv run fastapi dev로 실행하고 curl 요청을 보내 out/res.json에 저장해요
  gen.py                슬라이드 생성(base.py, slides.py, slides2.py를 읽어요)
  out/res.json          실제 출력, 단계별 코드, openapi.json
fastapi-crud-slides.html, .pdf  배포용 HTML과 PDF
```

출력은 `tools/demo.py`가 임시 폴더에 `uv init --no-package shop-api`와 `uv add "fastapi[standard]"`로 프로젝트를 만들고, FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, Python 3.15.3, uv 0.14.0, curl 8.5.0으로 실행해서 모은 결과예요. 경로는 `/Users/haneul/shop-api`로 바꿔 적었어요. 중간 단계 코드(`len(products) + 1`, print 세 줄, `model_dump()`를 뺀 코드, 204에서 값을 반환하는 코드 두 가지, 직접 고친 상품 리스트)는 `demo.py`에서 `end.py`를 바꿔 만들고 assert로 확인해요. 저장은 파일을 다시 쓰는 방법으로, `Ctrl+C`는 서버 프로세스 그룹에 SIGINT를 보내는 방법으로 재현했어요. 다시 실행하기 전에 8000번 포트를 쓰는 서버를 모두 종료하세요.

- 한 줄로 오는 상품 목록의 JSON은 슬라이드와 교안에서 상품마다 줄을 나눴어요. 10쪽부터는 응답 헤더를 뺀 장이 있어요. 두 가지 모두 3쪽 노트에 적었어요. Traceback에서 FastAPI 안쪽 줄을 생략한 장은 노트나 터미널 안에 표시했어요.
- 21쪽 `/docs`는 브라우저 화면을 캡처하지 못해서 실제 서버의 `openapi.json`에 있는 paths를 Swagger UI의 색으로 다시 그렸어요. 4쪽 관리 화면은 설명하려고 만든 그림이고, 편집기 창에는 실제 코드를 넣었어요.
- `gen.py`는 글자 폭(JetBrains Mono ASCII 0.6em, 한글 0.92em)을 계산해서 터미널, 편집기, 설명 글이 정해진 자리를 넘으면 경고를 출력해요. 슬라이드를 고친 뒤에는 아래 명령으로 HTML과 PDF를 다시 만들고, 고친 장을 원본 크기로 확인하세요. Windows에서는 실행해 보지 않았어요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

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
