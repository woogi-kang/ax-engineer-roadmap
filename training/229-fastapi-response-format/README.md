# FastAPI 29강 · 목록과 성공 응답의 형식

> 주문이 정확히 20건인 고객에게도 "더 보기" 버튼이 나오는 문제를 고치면서, 목록 응답에 다음 페이지 정보를 함께 보내요. 마지막으로 본 번호부터 이어 받는 커서와 페이지 번호를 비교하고, 응답을 감싸는 세 가지 방법도 만들어 봐요. 원가처럼 숨길 값이 응답에 섞여 나가는 코드를 고치고, 이미 쓰고 있는 응답의 모양을 어떤 순서로 바꾸는지도 다뤄요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/229-fastapi-response-format/fastapi-response-format-slides.html) · [PDF 받기](https://axroadmap.com/decks/229-fastapi-response-format/fastapi-response-format-slides.pdf) | [FastAPI 28강 · 보낸 필드만 고치기](../228-fastapi-partial-update) | [FastAPI 30강 · 오류 응답의 형식](../230-fastapi-error-format) |

<!-- /curriculum:top -->

## 학습 목표

- 목록 응답을 `items`와 `nextBefore`가 있는 객체로 바꾸고, 한 건을 더 조회해서 다음 페이지가 있는지 확인해요.
- 안에 담을 타입을 나중에 정하는 제네릭 모델 `Page[T]`를 만들어 어떤 목록에든 다시 써요.
- 커서와 페이지 번호의 차이를 설명하고 화면에 맞는 방법을 골라요.
- 응답을 감싸는 세 가지 방법의 장단점을 비교하고, 팀에서 쓸 규칙을 정해요.
- `JSONResponse`를 직접 반환해서 응답 모델을 건너뛰는 코드를 찾아 고쳐요.
- 이미 쓰고 있는 응답의 모양을 바꿔야 할 때, 새 주소를 만들어 예전 화면이 멈추지 않게 해요.

## 시작하기 전에

- [5강](../133-fastapi-body)의 응답 모델, [13강](../191-fastapi-auth)의 로그인을 들었으면 따라 할 수 있어요. 목록을 20건씩 나누는 `limit`과 `before`는 [20강](../214-fastapi-slow-query)에서 만들었어요. 20강을 듣지 않았어도 시작 파일에 들어 있어요.
- [28강](../228-fastapi-partial-update)의 `~/practice/shop-format` 폴더를 이어서 써요. 28강을 듣지 않았으면 28강 실습 1번의 순서대로 폴더와 데이터베이스를 먼저 만들어요.
- 시작 파일은 28강 완성 코드에 상품 원가(`cost`) 열과 주문 목록 화면(`orders.html`)을 더한 거예요.
- 실습 6번에서 자바스크립트 코드를 실행하니 Node.js가 필요해요.
- JSON:API, HATEOAS, GraphQL처럼 응답 형식을 통째로 정해 둔 규격은 다루지 않아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 목록을 리스트로만 보낼 때 | 3~5 | 주문 20건의 "더 보기", 빈 목록을 받는 두 번째 요청, 정보를 더할 자리가 없는 리스트 |
| 2 · 목록에 다음 페이지 담기 | 6~10 | `nextBefore`, 한 건 더 조회하기, `Page[T]`, 고친 응답과 화면 |
| 3 · 페이지 번호와 커서 비교하기 | 11~14 | 페이지 번호와 전체 개수, 두 번 나오는 주문, 주문 100만 건에서 잰 시간, 고르는 기준 |
| 4 · 응답을 감싸는 세 가지 방법 | 15~19 | 세 가지 모양, `ApiResponse[T]`, 실패에 200을 보내는 실수, 공개 API 네 곳, 고르는 기준 |
| 5 · 응답 모델로 보낼 값 정하기 | 20~23 | 반환 타입이 빼 주는 원가, `JSONResponse`, `response_model=`, `null` 빼고 보내기 |
| 6 · 쓰고 있는 응답 바꾸기 | 24~27 | 멈춘 상품 화면, 바꿔도 되는 것, 새 주소와 `deprecated`, 테스트 |
| 정리 | 28~30 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 주문이 20건인데 "더 보기"가 나오는 상황 (3~5쪽)

쇼핑몰의 "내 주문" 화면은 주문을 20건씩 보여 주고, 더 있으면 "더 보기" 버튼을 띄워요. 그런데 주문이 정확히 20건인 고객에게도 버튼이 나와요. 눌러도 새 주문은 나오지 않고 "더 볼 주문이 없어요"라는 안내만 떠요. 주문이 40건, 60건인 고객도 마지막 페이지에서 같은 일을 겪어요.

서버가 주문 리스트만 보내기 때문에 화면은 뒤에 주문이 더 있는지 알 수 없어요. 그래서 화면 코드는 받은 주문이 20건보다 적으면 마지막 페이지라고 판단해요. 마지막 페이지가 딱 20건이면 한 번 더 요청해서 빈 목록을 받은 뒤에야 버튼을 숨겨요.

### 목록을 객체에 담기 (5~10쪽)

목록 응답을 객체로 바꾸고, 다음 요청에 쓸 번호를 함께 보내요.

```json
{
  "items": [
    {"id": 20, "productName": "필통"},
    {"id": 19, "productName": "스프링노트"}
  ],
  "nextBefore": 19
}
```

`nextBefore`에 번호가 있으면 그 번호를 `before`에 넣어 다음 페이지를 요청하고, `null`이면 버튼을 숨겨요. 화면 코드에는 한 페이지가 몇 건인지 적지 않아도 돼요. 나중에 전체 개수나 안내 문구가 필요해지면 `items` 옆에 필드를 추가해요. `items`만 읽던 화면은 고치지 않아도 그대로 동작해요.

다음 페이지가 있는지는 한 건을 더 조회해서 확인해요. 20건을 보여 줄 때 21건을 조회해서 21번째 주문이 나오면 다음 페이지가 있는 거예요. 21번째 주문은 확인에만 쓰고 응답에는 넣지 않아요.

```mermaid
sequenceDiagram
    participant W as 화면
    participant A as FastAPI
    participant D as PostgreSQL
    W->>A: GET /orders (20건)
    A->>D: LIMIT 21
    D-->>A: 20건
    A-->>W: items 20건, nextBefore null
    Note over W: "더 보기"를 숨겨요
```

목록 모델은 `class Page[T](BaseModel)`로 한 번만 만들어요. `T`는 나중에 정할 타입이 들어갈 자리예요. `Page[OrderLine]`이라고 쓰면 `items`가 `list[OrderLine]`인 모델이 돼요. 이렇게 안에 담을 타입을 쓸 때 정하는 클래스를 제네릭이라고 불러요.

### 커서와 페이지 번호 비교하기 (11~14쪽)

`before`에 넣는 번호처럼 어디까지 봤는지 가리키는 값을 커서라고 해요. 커서로는 원하는 페이지로 바로 갈 수 없어서, 관리 화면처럼 3페이지로 바로 가거나 전체 개수를 보여 줘야 하면 페이지 번호를 써요.

| 비교 | 커서 | 페이지 번호 |
| --- | --- | --- |
| 화면 | "더 보기" 버튼, 스크롤 | 1 2 3 페이지 이동 |
| 보는 사이 목록이 바뀔 때 | 겹치거나 빠지지 않아요 | 한 건이 두 번 나오거나 빠져요 |
| 주문 100만 건의 뒤쪽 조회 | 0.07ms | 130ms |
| 전체 개수 | 보통 보내지 않아요 | `count(*)`로 함께 보내요 (48ms) |
| 할 수 없는 것 | 10페이지로 바로 가기 | 데이터가 많을 때 뒤쪽 페이지 빠르게 보기 |

페이지 번호를 쓸 때는 SQL의 `OFFSET`으로 앞쪽 행을 건너뛰고 조회해요. 건너뛸 행도 하나씩 읽기 때문에 뒤쪽 페이지일수록 느려져요. 상품이 수천 개인 관리 화면에서는 차이를 느끼기 어려우니 페이지 번호로도 충분해요. 쇼핑몰 API는 고객의 주문 목록에 커서를, 상품 관리 목록에 페이지 번호를 써요.

### 응답을 감싸는 세 가지 방법 (15~19쪽)

보낼 데이터를 `items`나 `data` 같은 필드에 넣고 객체로 보내는 것을 감싼다고 해요. 어디까지 감싸는지에 따라 세 가지 방법으로 나뉘어요.

| 방법 | 상품 하나를 보낼 때 | 장점 | 단점 |
| --- | --- | --- | --- |
| 감싸지 않기 | `{"id": 1, …}` | 코드가 가장 짧아요 | 목록에 다른 정보를 더할 수 없어요 |
| 목록만 객체로 | `{"id": 1, …}` | 반환 타입과 문서를 그대로 쓰고, 목록에 정보를 더할 수 있어요 | 하나일 때와 목록일 때 모양이 달라요 |
| 모두 감싸기 | `{"success": true, "data": {…}, "error": null}` | 모든 응답의 바깥 모양이 같고, 공통 정보를 붙이기 쉬워요 | 응답마다 `data`에서 한 번 더 꺼내야 하고, 상태 코드와 `success`가 어긋날 수 있어요 |

모두 감쌀 때 가장 흔한 실수는 실패에도 200을 보내는 거예요. 자바스크립트의 `res.ok`는 상태 코드만 보기 때문에 `true`가 되고, 화면은 실패한 요청을 성공으로 처리해요. 재시도 프로그램과 부하 테스트도 마찬가지예요. 감싸더라도 상태 코드는 [27강](../227-fastapi-status-codes)에서 정한 대로 보내요.

공개 API도 회사마다 방식이 달라요. Stripe와 카카오 로컬은 목록만 객체로 보내고, GitHub는 리스트를 그대로 보내면서 다음 페이지 주소를 헤더에 넣어요. Slack은 모든 응답에 `ok`를 넣는데, 실패해도 상태 코드가 200인 경우가 많아서 `ok`를 꼭 확인해야 해요.

회사나 팀에 규칙이 있으면 그 규칙을 따라요. 새로 시작한다면 목록만 객체로 만드는 방법을 추천해요. FastAPI의 반환 타입과 문서를 그대로 쓰면서 목록에 정보를 더할 수 있어요. 서버 시각처럼 모든 응답에 넣을 정보가 있으면 모두 감싸는 방법이 편해요. 어느 방법이든 한 서비스 안에서는 하나만 써요.

### 숨길 값이 응답에 섞이지 않게 하기 (20~23쪽)

상품 테이블에는 고객에게 보이면 안 되는 원가(`cost`) 열이 있어요. SQL에서 원가까지 조회하더라도 반환 타입이 `Product`면 FastAPI가 모델에 없는 필드를 빼고 보내요. 그런데 마지막 줄을 `return JSONResponse(product)`로 바꾸면 모델에 맞추는 단계를 건너뛰어서 원가 2,100원이 고객에게 그대로 나가요. `/docs`에는 여전히 `Product`라고 나와서 문서만 봐서는 알 수 없어요.

헤더를 추가하고 싶으면 `Response`를 매개변수로 받아 헤더만 적고, 데이터는 평소처럼 반환해요. 고객이 받는 응답에 `cost`가 없는지 확인하는 테스트도 만들어 둬요.

### 쓰고 있는 응답의 모양 바꾸기 (24~27쪽)

상품 목록도 객체로 바꾸면, 응답을 리스트로 읽는 React 화면이 `products.filter is not a function` 오류로 멈춰요. 고객 휴대폰에 설치된 예전 앱도 이 응답을 써요. 서버만 먼저 바꾸면 업데이트하지 않은 고객의 앱이 모두 멈춰요.

| 그대로 배포해도 되는 변경 | 예전 화면이 멈추는 변경 |
| --- | --- |
| 응답에 새 필드 추가하기 | 필드 이름을 바꾸거나 지우기 |
| 새 주소 만들기 | 리스트를 객체로 바꾸기 |
| 요청에 기본값이 있는 필드 추가하기 | 요청에 꼭 필요한 필드 추가하기 |

응답의 모양을 바꿔야 하면 `/v2/products`처럼 새 주소를 먼저 만들어요. 화면과 앱을 새 주소로 옮긴 다음, 예전 주소에 요청이 오지 않는 것을 확인하고 지워요. 그동안 예전 주소에는 `deprecated=True`를 적어 둬요. `/docs`에서 주소에 줄이 그어지지만 문서에만 나오는 표시라서, 이 주소를 쓰고 있는 팀에는 언제 없앨지 따로 알려야 해요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고쳐 보고 막힐 때만 열어 보세요.

### 1. 시작 파일 준비하기

28강의 서버가 켜져 있으면 `Ctrl+C`로 먼저 종료해요. [시작 파일](./start/)을 받아 28강에서 쓰던 폴더에 덮어써요. 28강에서 만든 `.env`는 그대로 남아요. 직접 고친 코드를 남기고 싶으면 폴더를 먼저 복사해 둬요.

```bash
unzip -o ~/Downloads/229-fastapi-response-format-start.zip -d ~/practice/shop-format
cd ~/practice/shop-format
uv run seed.py
uv run pytest
uv run fastapi dev
```

테스트 결과가 `72 passed`면 준비가 끝났어요. 서버는 켜 두고, 두 번째 터미널에서 로그인해 토큰을 변수에 저장해요. 30분이 지나 401이 오면 두 줄을 다시 실행해요.

```bash
cd ~/practice/shop-format
BOSS=$(uv run login.py boss)
TOKEN=$(uv run login.py haneul)
```

### 2. "더 보기"가 잘못 나오는지 확인하기 (3~4쪽)

브라우저에서 `localhost:8000/my-orders`를 열고 `haneul`, `shop-pass-1`로 로그인해요. 주문이 20건뿐인데 버튼이 나와요. 버튼을 눌러 안내 문구를 확인한 다음, 두 번째 터미널에서 주문을 두 건씩 받아 봐요.

```bash
curl "localhost:8000/orders?limit=2&before=3" -H "Authorization: Bearer $TOKEN"
curl "localhost:8000/orders?limit=2&before=1" -H "Authorization: Bearer $TOKEN"
```

첫 번째 요청에서 마지막 두 건을 받았지만 응답에는 끝이라는 표시가 없어요. 두 번째 요청에서 `[]`를 받은 뒤에야 주문이 더 없다는 것을 알 수 있어요.

### 3. 목록을 객체로 바꾸기 (6~10쪽)

`models.py`의 `class ProductIn(BaseModel):` 위에 목록 모델을 추가해요.

```python
class Page[T](BaseModel):
    items: list[T]
    nextBefore: int | None = None
```

`orders.py`의 `from models import …` 줄에 `Page`를 추가하고, `read_orders`의 반환 타입 `-> list[OrderLine]`을 `-> Page[OrderLine]`으로 바꿔요. 함수 안은 아래처럼 고쳐요.

```python
    if user["isAdmin"]:
        sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
        rows = conn.execute(sql, (before, limit + 1)).fetchall()
    else:
        sql = f"{LINES} WHERE orders.user_id = %s AND orders.id < %s ORDER BY orders.id DESC LIMIT %s"
        rows = conn.execute(sql, (user["id"], before, limit + 1)).fetchall()
    orders = rows[:limit]
    next_before = orders[-1]["id"] if len(rows) > limit else None
    return {"items": orders, "nextBefore": next_before}
```

2번의 두 요청을 다시 보내면 이번에는 첫 번째 응답에 `"nextBefore":null`이 들어 있어요. 하지만 `my-orders` 화면은 아직 응답을 리스트로 읽어서 로그인해도 주문이 나오지 않아요. `orders.html`의 `let lastId = null;`을 `let nextBefore = null;`로 바꾸고, `loadOrders` 함수 전체를 아래 코드로 바꿔요.

```js
  async function loadOrders() {
    const address = nextBefore === null ? "/orders" : `/orders?before=${nextBefore}`;
    const res = await fetch(address, { headers: { Authorization: `Bearer ${token}` } });
    const page = await res.json();
    for (const { id, productName, qty, status } of page.items) {
      const line = document.createElement("li");
      line.textContent = `${id}번 · ${productName} ${qty}개 · ${status}`;
      list.append(line);
    }
    nextBefore = page.nextBefore;
    more.hidden = nextBefore === null;
    state.textContent = `주문 ${list.children.length}건`;
  }
```

화면을 새로 고치고 로그인하면 20건이 나오고 버튼은 보이지 않아요. `curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'`로 주문을 하나 추가한 다음 다시 새로 고쳐 로그인하면 버튼이 나와요. 버튼을 누르면 마지막 한 건이 이어서 나와요.

### 4. 테스트 고치기 (27쪽)

`uv run pytest`를 실행하면 `6 failed, 66 passed`가 나와요. 실패한 테스트 여섯 개는 아직 주문 목록을 리스트로 읽고 있어요. `.json()` 뒤에 `["items"]`를 붙여 고쳐 보세요. 막히면 완성 파일의 `test_auth.py`, `test_codes.py`, `test_orders.py`, `test_order_pages.py`와 비교해요.

### 5. 페이지 번호로 상품 목록 만들기 (11~14쪽)

`models.py`의 `Page` 아래에 모델을 추가해요.

```python
class NumberedPage[T](BaseModel):
    items: list[T]
    page: int
    size: int
    total: int
```

`products.py`에서 `fastapi`의 import에 `Query`를, `models`의 import에 `NumberedPage`를 추가해요. `router = APIRouter(…)` 아래에는 새 라우터를 만들어요.

```python
router_v2 = APIRouter(prefix="/v2/products", tags=["상품"])
```

`@router.get("/{product_id}")` 위에 목록 함수를 추가하고, `read_products`의 데코레이터에는 `deprecated=True`를 넣어요.

```python
@router_v2.get("")
def read_product_page(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    conn=Depends(get_conn, scope="function"),
) -> NumberedPage[Product]:
    sql = f"SELECT {PRODUCT_COLS} FROM products ORDER BY id LIMIT %s OFFSET %s"
    products = conn.execute(sql, (size, (page - 1) * size)).fetchall()
    total = conn.execute("SELECT count(*) AS total FROM products").fetchone()["total"]
    return {"items": products, "page": page, "size": size, "total": total}
```

`main.py`에 `app.include_router(products.router_v2)`를 추가하고 확인해요.

```bash
curl "localhost:8000/v2/products?page=2&size=3"
```

`localhost:8000/docs`를 열어 `GET /products`에 줄이 그어졌는지, `GET /v2/products`의 응답에 `NumberedPage_Product_`가 나오는지도 확인해요.

### 6. 모두 감싸 보기 (15~17쪽)

완성 파일의 `wrapped.py`를 `shop-format` 폴더로 복사하고, `main.py`에 `import wrapped`와 `app.include_router(wrapped.router)`를 추가해요. 비교하려고 만든 연습용 파일이라 30강부터는 쓰지 않아요.

```bash
curl localhost:8000/wrapped/products/1
node -e 'fetch("http://localhost:8000/wrapped/products/99").then(async (res) => console.log(res.status, "res.ok =", res.ok, await res.text()))'
```

`404 res.ok = false`가 나와요. `wrapped.py`에서 `response.status_code = error.status_code` 줄을 지우고 다시 실행하면 실패인데도 `200 res.ok = true`가 나와요. 확인한 뒤 지운 줄을 되돌려요.

### 7. 원가가 응답에 나가는 코드 찾기 (20~21쪽)

`products.py`의 `read_product`에서 `{PRODUCT_COLS}`를 `{PRODUCT_COLS}, cost`로 바꾸고 `curl localhost:8000/products/1`을 실행해요. 반환 타입 `Product`에 `cost`가 없어서 응답에도 원가가 나오지 않아요. 이번에는 `return product`를 `return JSONResponse(product)`로 바꾸고, 맨 위에 `from fastapi.responses import JSONResponse`를 추가해요. 같은 요청을 다시 보내면 응답에 `"cost":2100`이 나와요. 확인한 뒤 고친 세 곳을 모두 되돌려요.

### 8. 테스트로 마무리하기

완성 파일의 `test_format.py`를 `shop-format` 폴더로 복사하고 `uv run pytest`를 실행하면 `80 passed`가 나와요.

### 변형: 다른 목록에 Page 다시 쓰기

상품이 많아졌다고 가정하고, 고객 화면에서 쓸 상품 목록 `GET /v2/products/feed`를 커서로 만들어 보세요. 번호가 `after`보다 큰 상품을 번호순으로 `limit`개 보내고, 반환 타입에는 `Page[Product]`를 써요. `nextBefore`라는 이름이 이 목록에도 맞는지, 이름을 `next`로 바꾼다면 어떤 화면을 함께 고쳐야 하는지도 적어 보세요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class Page[T](BaseModel)` | 안에 담을 타입을 나중에 정하는 모델 만들기 |
| `-> Page[OrderLine]` | `items`에 주문이 든 페이지로 응답하기 |
| `rows[:limit]` | 확인하려고 더 조회한 행을 빼고 보내기 |
| `LIMIT %s OFFSET %s` | 앞의 몇 행을 건너뛰고 조회하기 |
| `response_model=Product` | 함수의 반환 타입과 다르게 응답 모델 정하기 |
| `response_model_exclude_none=True` | 값이 `null`인 필드를 빼고 보내기 |
| `@router.get("", deprecated=True)` | 문서에 없앨 주소라고 표시하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 로그인해도 주문 건수가 나오지 않아요 | 화면이 아직 응답을 리스트로 읽고 있어요 | `page.items`를 읽는지, 새로 고침을 했는지 확인해요 |
| `products.filter is not a function` | 응답을 리스트로 읽는 화면에 객체를 보냈어요 | `items`를 읽게 고치거나 예전 주소를 남겨요 |
| `ResponseValidationError` | 반환한 값이 반환 타입과 달라요 | 딕셔너리에 `items`와 `nextBefore`가 있는지 확인해요 |
| `string indices must be integers` | 테스트가 아직 응답을 리스트로 읽고 있어요 | `.json()["items"]`로 고쳐요 |
| 다음 페이지에서 한 건이 빠져요 | `nextBefore`에 보내지 않은 행의 번호를 넣었어요 | `orders[-1]["id"]`를 넣어요 |
| `column "cost" does not exist` | 28강의 테이블을 그대로 쓰고 있어요 | `uv run seed.py`를 다시 실행해요 |

## 강사용

```bash
python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides fastapi-response-format-slides.html
```

- `demo.py`를 실행할 컨테이너를 만드는 명령은 [formatlab.py](../tools/formatlab.py) 맨 위에 있어요. 화면은 `tools/orders.js`가 `jsdom`(브라우저를 흉내 내는 도구)에서 실제 서버의 `orders.html`을 실행해 확인했고, 실제 브라우저에서는 확인하지 못했어요.
- 버전: Python 3.15.3, FastAPI 0.168.3, Pydantic 2.14.4, PostgreSQL 18.7, Redis 8. 2026년 12월 31일에 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- 시간은 주문 100만 건을 넣은 연습용 테이블에서 `EXPLAIN ANALYZE`를 열한 번씩 실행한 중앙값이에요.
- 근거: FastAPI 문서의 [응답 모델](https://fastapi.tiangolo.com/tutorial/response-model/), [Stripe 페이지 나누기](https://docs.stripe.com/api/pagination), [카카오 로컬 API](https://developers.kakao.com/docs/latest/ko/local/dev-guide), [GitHub 페이지 나누기](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api), [Slack Web API](https://docs.slack.dev/apis/web-api/), [Google AIP-158](https://google.aip.dev/158). 2026년 12월 31일에 확인했어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 28강 · 보낸 필드만 고치기](../228-fastapi-partial-update) · [커리큘럼](../README.md) · [다음: FastAPI 30강 · 오류 응답의 형식 →](../230-fastapi-error-format)

<!-- /curriculum:nav -->
