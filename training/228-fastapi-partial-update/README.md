# FastAPI 28강 · 보낸 필드만 고치기

> 상품 가격만 고치려고 `PUT`을 보냈더니 품절 표시까지 풀리는 문제를 `PATCH`로 고쳐요. 보내지 않은 값과 `null`을 구분하고, `model_copy`로 일부만 고친 사본을 만들어요. 얕은 복사 때문에 다른 고객의 설정이 섞이는 문제도 찾아서 깊은 복사로 고쳐요. 28~31강 네 편에서는 실무에서 요청과 응답을 다룰 때 자주 쓰는 방법을 차례로 배워요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/228-fastapi-partial-update/fastapi-partial-update-slides.html) · [PDF 받기](https://axroadmap.com/decks/228-fastapi-partial-update/fastapi-partial-update-slides.pdf) | [FastAPI 27강 · 상황에 맞는 상태 코드 고르기](../227-fastapi-status-codes) | [FastAPI 29강 · 목록과 성공 응답의 형식](../229-fastapi-response-format) |

<!-- /curriculum:top -->

## 학습 목표

- 값을 몇 개만 담아 `PUT`을 보내면 나머지 값이 왜 바뀌는지 설명해요.
- `model_dump()`의 옵션을 비교하고, `exclude_unset=True`로 보낸 값만 꺼내 저장해요.
- `MISSING`으로 필드를 뺀 요청과 `null`을 보낸 요청을 구분해요.
- `model_copy(update=…)`로 고친 사본을 만들고, 저장하거나 응답하기 전에 다시 검사해요.
- 대입, 얕은 복사, 깊은 복사의 결과를 예상하고, 요청 사이에 값이 섞이는 코드를 고쳐요.
- 수정 요청을 `PUT`, `PATCH`, 동작별 주소 가운데 무엇으로 만들지 골라요.

## 시작하기 전에

- [7강](../135-fastapi-crud)의 `PUT`과 `model_dump()`, [8강](../136-fastapi-postgres)의 SQL, [12강](../190-fastapi-testing)의 테스트, [13강](../191-fastapi-auth)의 로그인을 들었으면 따라 할 수 있어요. 20~27강은 듣지 않아도 괜찮아요. 필요한 코드가 시작 파일에 모두 들어 있어요.
- 시작 파일은 [27강](../227-fastapi-status-codes) 완성 코드에서 연습용 파일을 빼고, [20강](../214-fastapi-slow-query)의 주문 목록 조회와 상품 안내 문구(`memo`)를 더한 쇼핑몰 API예요.
- `my-pg`와 `my-redis` 컨테이너가 필요해요. 꺼져 있으면 `docker start my-pg my-redis`를 실행해요.
- `~/shop-api`는 그대로 두고 새 폴더 `~/practice/shop-format`과 새 데이터베이스 `format_demo`, `format_test`를 써요. 28~31강이 같은 폴더를 이어서 써요.
- 터미널은 서버를 실행할 창과 요청을 보낼 창, 두 개를 열어요. Windows에서는 Git Bash를 써요.
- JSON Patch(RFC 6902)와 두 사람이 같은 값을 동시에 고칠 때 버전을 확인하는 방법은 다루지 않아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · PUT으로 가격만 고치기 | 3~5 | 가격을 고치자 풀린 품절, 창고에 없는 볼펜 주문, `PUT`과 `PATCH`의 차이 |
| 2 · 보낸 값만 저장하기 | 6~11 | 수정 모델, `model_dump()` 그대로 저장했을 때의 500, 옵션 비교, `model_fields_set`, `PATCH` 함수, 바뀐 열만 있는 `UPDATE` |
| 3 · null과 빠진 값 구분하기 | 12~17 | 세 가지 상태, `exclude_none`의 문제, 가격 `null`과 500, `MISSING`, 네 가지 요청의 결과, `mode="json"` |
| 4 · model_copy로 고친 사본 만들기 | 18~21 | 할인가 미리 보기, 가격 -500원, 사본 다시 검사하기, 수정하는 두 가지 순서 |
| 5 · 얕은 복사와 깊은 복사 | 22~28 | 다음 고객에게 켜진 할인 소식, 세 가지 복사, `deep=True`, 복사에 걸린 시간, 안쪽 모델 고치기 |
| 6 · 실무에서 고르는 기준 | 29~30 | 수정 요청을 만드는 세 가지 방법, 자주 하는 실수 |
| 정리 | 31~33 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 가격만 고쳤는데 품절이 풀린 상황 (3~4쪽)

쇼핑몰의 상품 담당자가 볼펜 가격을 5,000원에서 5,300원으로 올리려고 이름과 새 가격을 `PUT`으로 보냈어요. 200이 왔고 가격도 바뀌었는데, 품절이던 볼펜이 다시 판매 중으로 나오고 "1월 8일 입고"라고 적어 둔 안내 문구도 사라졌어요.

```
$ curl -X PUT localhost:8000/products/2 … --json '{"name": "볼펜", "price": 5300}'
{"id":2,"name":"볼펜","price":5300,"soldOut":false,"memo":null}
```

그 뒤로 고객들이 창고에 없는 볼펜을 주문하기 시작했어요. 가격을 고친 요청은 200, 주문은 201로 끝나서 서버 기록에는 오류가 하나도 없어요. 상품이 오지 않는다는 문의가 들어온 뒤에야 문제를 알게 돼요.

### PUT과 PATCH의 차이 (5쪽)

`PUT`은 보낸 내용으로 상품을 통째로 바꾸는 메서드예요. 보내지 않은 `soldOut`과 `memo`에는 `ProductIn`의 기본값 `False`와 `None`이 들어가고, 함수가 실행하는 `UPDATE` 문은 네 열을 모두 바꿔요. 반면 `PATCH`는 보낸 값만 고치고 나머지는 저장된 그대로 두는 메서드예요.

| 보낸 값 | `PUT` 뒤의 상품 | `PATCH` 뒤의 상품 |
| --- | --- | --- |
| `price`만 | 422 (이름이 필요해요) | 가격만 바뀌어요 |
| `name`, `price` | 품절이 풀리고 안내 문구가 지워져요 | 이름과 가격만 바뀌어요 |
| 네 값 모두 | 네 값이 바뀌어요 | 네 값이 바뀌어요 |

값이 두세 개뿐이면 `PUT`에 모두 담아 보내는 편이 단순해요. 상품처럼 필드가 많고 담당자마다 고치는 값이 다르면 `PATCH`가 필요해요.

### model_dump()로 보낸 값만 꺼내기 (6~11쪽)

수정 요청은 `ProductPatch`라는 모델로 따로 받아요. 모든 필드에 기본값이 있어서 고칠 필드만 골라 보내면 돼요. 받은 값을 저장하려면 `model_dump()`를 호출해 모델을 딕셔너리로 바꿔야 하는데, 옵션에 따라 남는 값이 달라요. 아래는 필드를 `name`, `price`, `memo` 세 개로 줄인 연습용 모델로 `{"price": 5300, "memo": null}`을 받았을 때의 결과예요.

| 호출 | 결과 |
| --- | --- |
| `model_dump()` | `{'name': None, 'price': 5300, 'memo': None}` |
| `model_dump(exclude_unset=True)` | `{'price': 5300, 'memo': None}` |
| `model_dump(exclude_none=True)` | `{'price': 5300}` |

옵션 없이 꺼낸 값을 저장하면 보내지 않은 이름까지 `NULL`로 바꾸려다가 500이 나요. `exclude_unset=True`를 쓰면 보내지 않은 필드만 빠져요. Pydantic은 요청에 들어 있던 필드 이름을 `model_fields_set`에 따로 기록해요. 그래서 값이 똑같이 `None`이어도 보낸 필드와 보내지 않은 필드를 구분해요.

꺼낸 값으로 `UPDATE` 문을 만들 때도 보낸 필드에 해당하는 열만 넣어요. 그러면 담당자가 가격을 고치는 사이에 창고 직원이 품절을 바꿔도, 서로 다른 열이라 둘 다 저장돼요.

### null과 빠진 값 구분하기 (12~16쪽)

수정 요청에서 필드를 빼면 그대로 두라는 뜻이고, `null`을 보내면 지우라는 뜻이에요. 값을 보내면 그 값으로 바꿔요. 다만 상품에는 이름과 가격이 꼭 있어야 하니, 두 필드에 `null`이 오면 거절해요.

```mermaid
flowchart LR
    A["요청에<br/>필드가 있나요?"] -->|"아니요"| B["저장된 값<br/>그대로 두기"]
    A -->|"네"| C["값이<br/>null인가요?"]
    C -->|"아니요"| D["새 값으로<br/>바꾸기"]
    C -->|"네"| E["지워도 되는<br/>필드인가요?"]:::hot
    E -->|"네, memo"| F["NULL로<br/>저장하기"]
    E -->|"아니요, price"| G["422로<br/>거절하기"]
```

`exclude_none=True`로 꺼내면 지우려고 보낸 `null`까지 빠져서 안내 문구를 지울 수 없어요. `exclude_unset=True`로 바꿔도 문제가 하나 남아요. 모델에 `price: int | None = None`이라고 적으면 가격에 `null`을 보낸 요청도 검사를 통과하고, 데이터베이스가 저장을 거절해서 500이 나요.

두 문제를 함께 해결하려면 Pydantic 2.14의 `MISSING`을 기본값으로 써요. `MISSING`은 값이 오지 않았다는 뜻의 특별한 값이에요. `price: int | MISSING = MISSING`이라고 적으면 필드가 빠져도 되지만 `null`은 422로 거절해요. `memo: str | None | MISSING = MISSING`이라고 적은 필드는 `null`도 받아요. 버전이 더 낮은 프로젝트에서는 `None`을 기본값으로 두고, 지울 수 없는 필드에 `null`이 왔는지 함수에서 직접 확인해요.

### model_copy로 고친 사본 만들기 (18~21쪽)

`model_copy(update={…})`는 원래 모델은 그대로 두고, 일부 필드만 다른 사본을 만들어요. 실습에서는 할인을 적용하기 전에 할인가를 미리 보여 줄 때 써요. 그런데 `update`에 넣은 값은 검사하지 않아서, 4,500원짜리 스프링노트에 할인액 5,000원을 넣으면 가격이 -500원인 상품이 200으로 와요.

사본을 저장하거나 응답하기 전에는 `ProductIn.model_validate(…)`에 넣어 다시 검사해요. 그러면 상품을 등록할 때 쓰는 `ProductIn`의 가격 규칙이 할인가를 미리 볼 때도 똑같이 적용돼요.

### 얕은 복사와 깊은 복사 (22~28쪽)

실습에서는 기본값 `BASE`를 복사해서 고객마다 알림 설정을 만들어요. 할인 소식에 동의한 고객의 사본에만 "할인 소식"을 추가했는데, 동의하지 않은 다음 고객에게도 할인 소식이 켜져 있었어요. 얕은 복사로 만든 사본이 안쪽 리스트를 원본과 같이 썼기 때문이에요. 얕은 복사는 바깥 객체만 새로 만들고, 깊은 복사는 안에 든 리스트와 모델까지 새로 만들어요.

| 방법 | 새로 만드는 것 | 사본의 안쪽 리스트를 고치면 |
| --- | --- | --- |
| `same = base` | 없어요 | 원본도 바뀌어요 |
| `copy(base)`, `model_copy()` | 바깥만 | 원본도 바뀌어요 |
| `deepcopy(base)`, `model_copy(deep=True)` | 안쪽까지 모두 | 원본은 그대로예요 |

`BASE`처럼 파일 맨 위에 둔 값은 서버가 켜져 있는 동안 모든 요청이 함께 쓰기 때문에, 한 요청에서 바꾸면 다음 요청에도 바뀐 값이 나와요. 사본의 안쪽 리스트나 모델을 고칠 때는 `deep=True`를 쓰거나, `append` 대신 새 리스트를 만들어 넣어요.

깊은 복사는 새로 만드는 것이 많아서 더 오래 걸려요. 딕셔너리 1,000개가 든 리스트로 재 보니 얕은 복사는 1.7마이크로초, 깊은 복사는 837마이크로초였어요. 설정 하나를 복사할 때는 신경 쓰지 않아도 되지만, 요청마다 상품 수천 개를 깊은 복사하면 응답이 느려져요.

`update`는 안쪽 모델의 필드끼리 합치지 않고 안쪽 모델을 통째로 바꿔요. 그래서 알림을 보내지 않는 시간에서 시작 시각만 바꾸려고 `update={"night": {"start": 22}}`를 쓰면 끝나는 시각이 사라져요. 이럴 때는 안쪽 모델의 사본을 먼저 만들고, 그 사본을 바깥 사본에 넣어요.

### 수정 요청을 만드는 방법 고르기 (21쪽, 29쪽)

| 방법 | 장점 | 단점 | 쓰는 곳 |
| --- | --- | --- | --- |
| `PUT /products/2` | 규칙이 단순하고 여러 번 보내도 결과가 같아요 | 값을 모두 보내야 하고, 빠뜨리면 지워져요 | 값이 두세 개뿐인 설정 화면 |
| `PATCH /products/2` | 고칠 값만 보내요 | 빠진 값과 `null`을 구분하는 코드가 필요해요 | 필드가 많은 상품과 회원 정보 |
| `POST /products/2/restock` | 무엇을 했는지 기록에 남고 권한을 따로 정할 수 있어요 | 동작이 늘면 주소도 늘어요 | 재입고, 환불처럼 여러 값을 함께 바꾸는 일 |

`PATCH`로 받은 값은 보낸 열만 바로 `UPDATE`하면 코드가 간단하고 다른 열도 건드리지 않아요. "할인가는 정가보다 낮아야 한다"처럼 두 값을 비교하는 규칙이 있으면 저장된 상품부터 읽어요. 거기에 `model_copy`로 보낸 값을 넣은 사본을 만들고, 검사한 다음 저장해요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고쳐 보고 막힐 때만 열어 보세요.

### 1. 새 폴더와 데이터베이스 준비하기

앞 강의의 서버가 실행 중이면 그 터미널에서 `Ctrl+C`로 종료해요. [시작 파일](./start/)을 받아 압축을 풀어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔서 실행해요.

```bash
mkdir -p ~/practice/shop-format
unzip -o ~/Downloads/228-fastapi-partial-update-start.zip -d ~/practice/shop-format
cd ~/practice/shop-format
cp .env.example .env
docker exec my-pg createdb -U postgres format_demo
docker exec my-pg createdb -U postgres format_test
```

`.env`를 열어 `여기에_비밀번호`와 `SECRET_KEY`를 `~/shop-api/.env`에 적은 값으로 바꿔요. `seed.py`는 두 데이터베이스에 테이블을 만들고, 연습용 고객 `haneul`과 관리자 `boss`를 넣어요. 다시 실행하면 처음 상태로 돌아가요.

```bash
uv run seed.py
uv run pytest
uv run fastapi dev
```

`60 passed`가 나오고 서버가 켜지면 준비가 끝나요. 두 번째 터미널에서 관리자와 고객으로 로그인해요. `login.py`가 출력한 토큰은 `BOSS`와 `TOKEN` 변수에 들어가요. 30분이 지나 401이 오면 두 줄을 다시 실행해요.

```bash
cd ~/practice/shop-format
BOSS=$(uv run login.py boss)
TOKEN=$(uv run login.py haneul)
```

### 2. PUT으로 가격만 고쳐 보기 (3~5쪽)

볼펜을 먼저 조회하고, 관리자로 이름과 가격만 보낸 다음, 고객으로 볼펜을 주문해요.

```bash
curl localhost:8000/products/2
curl -X PUT localhost:8000/products/2 -H "Authorization: Bearer $BOSS" --json '{"name": "볼펜", "price": 5300}'
curl -i localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 2}'
```

`soldOut`은 `false`로, `memo`는 `null`로 바뀌고 주문에는 201이 와요. 확인했으면 `uv run seed.py`로 볼펜을 처음 상태로 되돌려요.

### 3. PATCH 만들기 (6~11쪽)

`models.py`의 `class Product(BaseModel):` 위에 수정 모델을 추가해요.

```python
class ProductPatch(BaseModel):
    name: str | None = None
    price: int | None = Field(default=None, gt=0)
    soldOut: bool | None = None
    memo: str | None = None
```

`products.py`의 `from models import …` 줄에 `ProductPatch`를 추가하고, `change = [` 위에 고칠 수 있는 열을 적어요.

```python
SET = {
    "name": "name = %s",
    "price": "price = %s",
    "soldOut": "sold_out = %s",
    "memo": "memo = %s",
}
```

`@router.delete("/{product_id}", …)` 위에는 수정 함수를 추가해요. 오류를 먼저 보려고 `model_dump()`에는 일부러 옵션을 적지 않아요.

```python
@router.patch("/{product_id}", dependencies=change)
def change_product(product_id: int, body: ProductPatch, conn=Depends(get_conn, scope="function")) -> Product:
    changes = body.model_dump()
    if not changes:
        raise HTTPException(status_code=400, detail="바꿀 값을 하나 이상 보내 주세요")
    columns = ", ".join(SET[name] for name in changes)
    sql = f"UPDATE products SET {columns} WHERE id = %s RETURNING {PRODUCT_COLS}"
    product = conn.execute(sql, (*changes.values(), product_id)).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product
```

```bash
curl -i -X PATCH localhost:8000/products/2 -H "Authorization: Bearer $BOSS" --json '{"price": 5300}'
```

500이 오고, 서버를 켠 터미널에는 `NotNullViolation: null value in column "name"`이 나와요. `body.model_dump()`를 `body.model_dump(exclude_unset=True)`로 바꾸고 다시 보내면 가격만 바뀌고 품절과 안내 문구는 그대로예요.

옵션마다 결과가 어떻게 다른지 직접 비교해요. [완성 파일](./project/)의 `try_dump.py`를 `shop-format` 폴더로 복사하고, 출력 세 줄을 먼저 예상해 본 다음 실행해요. 마지막에 나오는 `TypeError`는 `mode="json"`이 필요한 이유를 보여 주려고 일부러 낸 오류예요. 날짜가 든 모델을 `json.dumps()`에 넣으려면 이 옵션으로 날짜를 문자열로 바꿔야 해요.

```bash
uv run try_dump.py
```

### 4. null 구분하기 (12~16쪽)

지금은 가격에 `null`을 보내면 다시 500이 와요. `models.py`의 import 줄에 `MISSING`을 넣고 `ProductPatch`를 바꿔요.

```python
from pydantic import MISSING, BaseModel, Field
```

```python
class ProductPatch(BaseModel):
    name: str | MISSING = MISSING
    price: int | MISSING = Field(default=MISSING, gt=0)
    soldOut: bool | MISSING = MISSING
    memo: str | None | MISSING = MISSING
```

상태 코드를 먼저 예상하고 세 줄을 실행해요.

```bash
curl -i -X PATCH localhost:8000/products/2 -H "Authorization: Bearer $BOSS" --json '{"price": null}'
curl -i -X PATCH localhost:8000/products/2 -H "Authorization: Bearer $BOSS" --json '{"memo": null, "soldOut": false}'
curl -i -X PATCH localhost:8000/products/2 -H "Authorization: Bearer $BOSS" --json '{}'
```

차례로 422, 200, 400이 와요.

### 5. 할인가 미리 보기 (18~20쪽)

`products.py`의 `@router.delete("/{product_id}", …)` 위에 할인가를 미리 보는 함수를 추가해요.

```python
@router.get("/{product_id}/sale", dependencies=[Depends(get_admin)])
def preview_sale(product_id: int, off: int, conn=Depends(get_conn, scope="function")) -> Product:
    product = Product.model_validate(read_product(product_id, conn))
    sale = product.model_copy(update={"price": product.price - off})
    return sale
```

```bash
curl "localhost:8000/products/1/sale?off=500" -H "Authorization: Bearer $BOSS"
curl -i "localhost:8000/products/1/sale?off=5000" -H "Authorization: Bearer $BOSS"
```

두 번째 요청에는 가격이 -500원인 상품이 200으로 와요. 파일 맨 위에 `from pydantic import ValidationError`를 추가하고, `return sale` 위에 아래 검사를 넣어요. 두 번째 요청을 다시 보내면 400이 와요.

```python
    try:
        ProductIn.model_validate(sale.model_dump(exclude={"id"}))
    except ValidationError:
        raise HTTPException(status_code=400, detail="할인한 가격은 0원보다 커야 해요")
```

### 6. 고객 사이에 섞이는 설정 고치기 (22~28쪽)

`models.py`의 `class Token(BaseModel):` 위에 알림 설정 모델을 추가해요.

```python
class Night(BaseModel):
    start: int
    end: int


class Alerts(BaseModel):
    mail: bool
    kinds: list[str]
    night: Night
```

`alerts.py`를 만들고, `main.py`에 `import alerts`와 `app.include_router(alerts.router)`를 추가해요.

```python
from fastapi import APIRouter

from models import Alerts, Night

router = APIRouter(tags=["알림"])
BASE = Alerts(mail=True, kinds=["주문 접수", "배송 시작"], night=Night(start=21, end=8))


@router.get("/alerts")
def read_alerts(sale: bool = False) -> Alerts:
    mine = BASE.model_copy()
    if sale:
        mine.kinds.append("할인 소식")
    return mine
```

```bash
curl localhost:8000/alerts
curl "localhost:8000/alerts?sale=true"
curl localhost:8000/alerts
```

세 번째 응답에도 할인 소식이 들어 있어요. `model_copy()`를 `model_copy(deep=True)`로 바꾸고 세 줄을 다시 실행하면, 세 번째 응답이 첫 번째와 같아요. 완성 파일의 `try_copy.py`와 `try_nested.py`도 복사해서, 출력을 예상한 다음 실행해 보세요.

### 7. 테스트로 확인하기

완성 파일의 `test_patch.py`를 `shop-format` 폴더로 복사하고 `uv run pytest`를 실행하면 `72 passed`가 나와요. `change_product`의 `exclude_unset=True`를 `exclude_none=True`로 바꾸고 다시 실행해서 어떤 테스트가 실패하는지도 확인해요. 안내 문구를 지우려고 보낸 `null`까지 빠지기 때문이에요. 확인이 끝나면 되돌려요.

### 변형: 재입고 주소 만들기

`POST /products/{product_id}/restock`을 만들어 보세요. 품절을 풀고 안내 문구를 `NULL`로 바꾼 다음 고친 상품을 반환해요. 관리자만 쓸 수 있어야 하고, 품절이 아닌 상품이면 409를 보내요. 같은 일을 `PATCH`로 할 때와 비교해서 어느 쪽이 나은지도 적어 보세요.

## 명령어 요약

| 코드나 명령 | 하는 일 |
| --- | --- |
| `body.model_dump(exclude_unset=True)` | 보낸 필드만 딕셔너리로 꺼내기 |
| `body.model_fields_set` | 보낸 필드의 이름 보기 |
| `price: int \| MISSING = MISSING` | 빠져도 되지만 `null`은 거절하기 |
| `model_dump(mode="json")` | 날짜 같은 값을 JSON에 넣을 수 있게 바꾸기 |
| `m.model_copy(update={…})` | 일부 필드만 다른 사본 만들기 (검사하지 않아요) |
| `m.model_copy(deep=True)` | 안쪽 리스트와 모델까지 복사하기 |
| `uv run seed.py` | 연습용 테이블을 처음 상태로 되돌리기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `null value in column "name"` | 보내지 않은 필드까지 저장하려고 했어요 | `exclude_unset=True`를 적어요 |
| `null`을 보냈는데 값이 그대로예요 | `exclude_none=True`가 `null`을 뺐어요 | `exclude_unset=True`를 써요 |
| `cannot import name 'MISSING' from 'pydantic'` | Pydantic이 2.14보다 낮아요 | 시작 파일의 `uv.lock`이 있는 폴더에서 `uv sync`를 실행해요 |
| `405 Method Not Allowed` | `PATCH` 함수를 적고 파일을 저장하지 않았거나 주소가 달라요 | `@router.patch("/{product_id}", …)`를 확인해요 |
| `Object of type datetime is not JSON serializable` | 날짜를 그대로 `json.dumps()`에 넣었어요 | `model_dump(mode="json")`을 써요 |
| `.env의 DSN이 format_demo를 가리키는지 확인해 주세요` | 다른 데이터베이스를 지우지 않으려고 `seed.py`가 멈췄어요 | `.env`의 `dbname=format_demo`를 확인해요 |
| `401` `다시 로그인해 주세요` | 토큰이 비었거나 30분이 지났어요 | `BOSS=$(uv run login.py boss)`를 다시 실행해요 |

## 강사용

```bash
python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides fastapi-partial-update-slides.html
```

- `demo.py`는 시작 파일과 완성 파일을 임시 폴더에 복사해 실제 서버를 실행해요. 테이블을 지우고 다시 만드니 따로 만든 컨테이너에서만 실행해요. 준비 명령은 [formatlab.py](../tools/formatlab.py) 맨 위에 있어요.
- 버전: Python 3.15.3, FastAPI 0.168.3, Pydantic 2.14.4, psycopg 3.3.10, PostgreSQL 18.7, Redis 8. 2026년 12월 31일에 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- 복사 시간은 Linux 서버에서 `timeit`으로 한 번 잰 값이에요.
- 근거: FastAPI 문서의 [본문 일부 수정](https://fastapi.tiangolo.com/tutorial/body-updates/), Pydantic 문서의 [BaseModel](https://docs.pydantic.dev/latest/api/base_model/), 파이썬 문서의 [copy](https://docs.python.org/3/library/copy.html), [RFC 7396 JSON Merge Patch](https://www.rfc-editor.org/rfc/rfc7396). 2026년 12월 31일에 봤어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 27강 · 상황에 맞는 상태 코드 고르기](../227-fastapi-status-codes) · [커리큘럼](../README.md) · [다음: FastAPI 29강 · 목록과 성공 응답의 형식 →](../229-fastapi-response-format)

<!-- /curriculum:nav -->
