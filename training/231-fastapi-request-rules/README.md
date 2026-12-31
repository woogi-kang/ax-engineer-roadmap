# FastAPI 31강 · 요청 모델에 규칙 적기

> 앱이 `qty`를 `Qty`로 잘못 적어 보냈는데도 서버는 성공으로 응답했고, 5개를 고른 고객의 주문은 1개로 저장됐어요. 이런 요청이 저장되지 않도록 모르는 이름을 거절하고, 값을 정리하고, 두 값을 비교하는 규칙을 요청 모델에 적어요. 되풀이되는 규칙에 이름을 붙이는 방법, 파이썬과 화면에서 이름을 다르게 쓰는 방법, 날짜와 금액의 타입, 요청과 응답의 모델을 나누는 까닭도 다뤄요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/231-fastapi-request-rules/fastapi-request-rules-slides.html) · [PDF 받기](https://axroadmap.com/decks/231-fastapi-request-rules/fastapi-request-rules-slides.pdf) | [FastAPI 30강 · 오류 응답의 형식](../230-fastapi-error-format) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- 요청 모델에 `extra="forbid"`를 적어 모르는 이름을 거절하고, 이 설정을 쓰면 안 되는 경우를 설명해요.
- `Annotated`로 자주 쓰는 타입, 데이터베이스 연결, 로그인한 사용자에 이름을 붙여요.
- 주소의 물음표 뒤에 붙는 조건을 모델 하나로 받아요.
- `field_validator`로 값을 정리하고, `model_validator`로 두 값을 비교해요.
- 파이썬에서는 `product_id`, 화면에서는 `productId`를 쓰도록 모델에서 이름을 바꿔요.
- 시간대가 있는 날짜와 정수 금액을 쓰고, 응답 모델에 요청의 규칙이 섞이지 않게 나눠요.

## 시작하기 전에

- [5강](../133-fastapi-body)의 요청 모델과 `Field`, [8강](../136-fastapi-postgres)의 `Depends`, [13강](../191-fastapi-auth)의 로그인을 들었으면 따라 할 수 있어요.
- [30강](../230-fastapi-error-format)의 `~/practice/shop-format` 폴더를 이어서 써요. 앞 강의를 듣지 않았으면 [28강](../228-fastapi-partial-update) 실습 1번의 순서대로 폴더와 데이터베이스를 먼저 만들어요.
- 시작 파일은 30강 완성 코드에 쿠폰 테이블(`coupons`)을 더한 거예요.
- 타입을 직접 만드는 방법(`__get_pydantic_core_schema__`)과 `"3"`을 숫자로 바꿔 주지 않는 `strict` 설정은 다루지 않아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 조용히 사라지는 값 | 3~5 | 5개가 1개로 저장된 주문, 버려진 `Limit`과 공백 이름, 규칙을 적는 곳 |
| 2 · 모르는 이름 거절하기 | 6~8 | `extra="forbid"`, 부모 모델 `InModel`, 다른 회사가 보내는 웹훅 |
| 3 · 자주 쓰는 규칙에 이름 붙이기 | 9~12 | `Name`, `Conn`, `CurrentUser`, `OrderFilter` |
| 4 · 값을 정리하고 서로 비교하기 | 13~15 | `field_validator`, `model_validator`, 데이터베이스를 봐야 아는 규칙 |
| 5 · 이름, 날짜, 금액의 규칙 | 16~20 | `alias_generator`, 그대로인 응답, `by_alias`, 시간대, 1원이 모자란 할인 |
| 6 · 요청과 응답의 모델 나누기 | 21~24 | 세 모델 비교, 상속해서 난 500, 테스트, 규칙을 추가할 때의 장단점 |
| 정리 | 25~27 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 5개 주문이 1개로 저장된 상황 (3~5쪽)

쇼핑몰 앱을 새로 만든 개발자가 주문 요청에서 `qty`를 `Qty`로 적었어요. 서버는 모르는 이름을 버리고 `qty`에 기본값 1을 넣어 저장했어요. 상태 코드가 201이라 앱은 주문 완료 화면을 보여 줬고, 고객은 상품을 받고 나서야 수량이 다른 것을 알았어요.

오류가 나지 않았으니 서버 기록을 봐도 이 문제를 찾을 수 없어요. 주문 목록에서도 `limit`을 `?Limit=5`로 잘못 적으면 기본값인 20건이 오고, 상품 이름에 공백만 세 칸 보내면 이름이 빈 상품이 저장돼요. 요청이 틀렸다고 서버가 알려 줘야 보내는 쪽에서 고칠 수 있어요.

규칙을 적는 곳은 확인하는 데 필요한 정보에 따라 달라요.

| 확인할 것 | 적는 곳 | 예 |
| --- | --- | --- |
| 이름과 타입, 범위 | 모델의 필드와 설정 | 모르는 이름, 1 이상 |
| 값 하나를 정리하거나 확인 | `@field_validator` | 쿠폰 코드를 대문자로 바꾸기 |
| 값 여러 개의 관계 | `@model_validator` | 끝나는 시각이 시작보다 늦은지 |
| 저장된 데이터 | 함수 안 | 이미 있는 쿠폰인지, 품절인지 |

### 모르는 이름 거절하기 (6~8쪽)

모델 설정에 `extra="forbid"`를 적으면 모델에 없는 이름이 왔을 때 422를 보내요. 요청 모델마다 적는 대신 부모 모델 `InModel`에 한 번 적고 상속하면, 모델을 새로 만들 때 이 설정을 빠뜨릴 일이 줄어요.

하지만 모든 요청에 쓰지는 않아요. 배송이 끝날 때마다 택배사의 서버가 우리 서버로 알림을 보내 준다고 해 볼게요. 이렇게 다른 회사의 서버가 우리 서버로 보내는 알림 요청을 웹훅이라고 해요. 29강에서 본 것처럼 필드를 추가하는 일은 보통 안전한 변경으로 여겨서, 택배사가 미리 알리지 않고 `driver` 필드를 추가할 때도 있어요. 모델에 `forbid`를 적어 뒀다면 그날부터 배송 알림을 모두 거절하게 돼요.

| 보내는 쪽 | 설정 | 까닭 |
| --- | --- | --- |
| 우리 앱과 화면 | `extra="forbid"` | 틀린 이름을 우리가 바로 고칠 수 있어요 |
| 결제사, 택배사 같은 다른 회사 | 기본값(`ignore`) | 우리가 고칠 수 없고, 필요한 필드만 읽으면 돼요 |

### 되풀이되는 규칙에 이름 붙이기 (9~12쪽)

`Annotated`는 타입에 추가 정보를 붙이는 파이썬 문법이에요. `Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]`이라고 적어 두고 상품 이름과 회원 이름의 타입을 `Name`으로 바꾸면, 두 곳 모두 앞뒤 공백을 지운 다음 한 글자 이상인지 확인해요.

`Depends`에도 같은 방법으로 이름을 붙여요. 시작 파일에는 `conn=Depends(get_conn, scope="function")`이 열다섯 번 나와요. 연결 타입과 `Depends`를 `Conn` 하나에 담아 두면 매개변수에는 `conn: Conn`만 적으면 되고, 한 곳에서만 `scope`를 빠뜨리는 실수도 막아요. 로그인한 사용자를 받을 때는 `CurrentUser`를 써요.

주문 목록의 조건은 `OrderFilter` 모델에 모으고 `Annotated[OrderFilter, Query()]`로 받아요. `Query()`는 값을 주소의 물음표 뒤에서 꺼내라는 표시예요. 조건이 늘어도 함수의 매개변수는 그대로이고, `OrderFilter`도 `InModel`을 상속해서 `Limit`처럼 틀린 이름이 오면 거절해요.

### 값을 정리하고 비교하기 (13~15쪽)

`@field_validator`를 붙인 함수는 필드 하나의 값을 받아서 정리한 값을 반환해요. 이렇게 값을 정리하거나 확인하는 함수를 validator라고 해요. 쿠폰 코드로 `" new2027 "`이 오면 공백을 지우고 대문자로 바꿔 `NEW2027`로 저장해요. 규칙에 맞지 않으면 `ValueError`를 내고, 여기에 적은 문구는 30강에서 만든 `fields`에 들어가요. 마지막 `return`을 빠뜨리면 값이 `None`이 되니 조심해요.

`@model_validator(mode="after")`를 붙인 함수는 모든 필드를 확인한 뒤에 실행돼요. 끝나는 시각이 시작보다 늦은지처럼 값 두 개가 필요한 규칙을 여기에 적어요. 틀린 칸을 하나로 정할 수 없어서, 응답에는 칸 이름 대신 `body`가 나가요.

이미 있는 쿠폰인지는 요청만 봐서는 알 수 없어요. 지금처럼 함수 안에서 저장해 보고, 코드가 겹쳐서 데이터베이스가 `UniqueViolation`을 내면 409로 바꿔요. validator에서 데이터베이스를 조회하면 모델을 만들 때마다 조회하게 되고, 두 요청이 동시에 확인했을 때 겹치는 것도 막지 못해요.

### 파이썬 이름과 화면 이름 나누기 (16~18쪽)

파이썬에서는 `sold_out`처럼 단어 사이에 밑줄을 넣고(snake_case), 자바스크립트에서는 `soldOut`처럼 다음 단어를 대문자로 시작해요(camelCase). 지금까지는 SQL마다 `sold_out AS "soldOut"`을 적어서 이름을 바꿨어요. 모델의 `alias_generator`에 `to_camel`을 적으면 요청을 받을 때와 응답을 보낼 때 모델에서 이름이 바뀌어요.

```mermaid
flowchart TB
    A["화면<br/>productId"] -->|"요청"| M["모델<br/>alias_generator"]
    M --> P["파이썬과 SQL<br/>product_id"]
    P -->|"반환 타입"| M2["모델"]
    M2 -->|"응답"| B["화면<br/>productId"]
    P -->|"model_dump()"| X["직접 만든 JSON<br/>product_id 그대로"]
```

JSON을 직접 만드는 코드는 따로 고쳐야 해요. `model_dump()`는 파이썬 이름을 쓰기 때문에, 출고 화면에 새 주문을 계속 보내 주는 SSE 응답에서 `product_id`가 나갔어요. `model_dump(by_alias=True)`로 바꾸면 화면에서 쓰는 `productId`가 나가요. 웹소켓과 `JSONResponse`, 다른 서버로 보내는 요청도 함께 확인해요. 모델 설정에 `serialize_by_alias=True`를 적으면 항상 화면에서 쓰는 이름이 나가지만, SQL에 값을 넘기려고 쓴 `model_dump()`의 이름까지 바뀌어서 실습에서는 쓰지 않았어요.

로그인 응답인 `Token`의 `access_token`은 OAuth2 표준에 정해진 이름이라 바꾸지 않아요.

### 날짜와 금액 (19~20쪽)

새해 0시에 여는 쿠폰을 `2027-01-01T00:00:00`으로만 받으면 어느 나라의 0시인지 알 수 없어요. 서버의 시간대가 세계 공통 기준인 UTC라면 쿠폰은 한국 시간 오전 9시에 열려요. 타입을 `AwareDatetime`으로 적으면 `+09:00` 같은 시간대가 없는 값을 거절해요. 응답은 UTC로 나가고, 화면에서 고객의 시간대로 바꿔 보여 줘요.

금액은 `float`으로 계산하지 않아요. 1,300원짜리 상품을 30% 할인하면 910원인데, `int(1300 * 0.7)`은 909예요. 컴퓨터가 0.7을 정확히 저장하지 못해서 곱한 값이 `909.9999999999999`가 되고, 소수점 아래를 버리면 1원이 모자라요. 원 단위는 `1300 * 70 // 100`처럼 정수로 계산하고, 센트나 환율처럼 소수가 필요하면 소수를 적은 그대로 계산하는 `Decimal`을 써요.

### 요청과 응답의 모델 나누기 (21~22쪽)

쿠폰의 응답 모델을 `class Coupon(CouponIn)`으로 만들면 코드는 짧지만, 요청의 규칙까지 상속해요. "봄맞이 할인" 쿠폰은 코드에 공백을 쓰지 못하게 하는 규칙이 생기기 전에 저장됐어요. 이 쿠폰을 조회하면 응답을 만들 때 규칙을 다시 확인하다가 500이 나요. 그래서 필드의 이름과 타입만 부모 모델 `CouponFields`에 두고, 규칙은 요청 모델 `CouponIn`에만 적어요.

### 장단점과 켜는 순서 (24쪽)

규칙을 모델에 적으면 틀린 값을 저장하기 전에 거절하고, 함수 안의 `if`가 줄고, `/docs`에도 규칙이 나와요. 대신 모델과 클래스가 늘어나고, 이름을 바꾸는 설정을 모르는 사람은 코드를 읽기 어려워요.

이미 쓰고 있는 API에 `forbid`를 바로 켜면, 틀린 이름을 보내면서도 잘 동작하던 앱이 갑자기 422를 받아요. 처음에는 모르는 이름을 서버 기록에 남기기만 하면서 어떤 앱이 보내는지 확인하고, 그 앱을 고친 뒤에 켜요. 새로 만드는 주소에는 처음부터 켜 둬요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고쳐 보고 막힐 때만 열어 보세요.

### 1. 시작 파일 준비하기

앞 강의의 서버가 켜져 있으면 `Ctrl+C`로 먼저 종료해요. [시작 파일](./start/)을 받아 30강에서 쓰던 폴더에 덮어써요. `.env`는 그대로 남아요.

```bash
unzip -o ~/Downloads/231-fastapi-request-rules-start.zip -d ~/practice/shop-format
cd ~/practice/shop-format
uv run seed.py
uv run pytest
uv run fastapi dev
```

테스트에서 `89 passed`가 나오면 준비가 끝났어요. 서버를 켠 터미널은 그대로 두고, 두 번째 터미널에서 로그인해요. 30분이 지나 401이 오면 두 줄을 다시 실행해요.

```bash
cd ~/practice/shop-format
BOSS=$(uv run login.py boss)
TOKEN=$(uv run login.py haneul)
```

### 2. 조용히 사라지는 값 확인하기 (3~4쪽)

수량의 이름을 틀린 주문과 이름이 공백뿐인 상품을 보내요.

```bash
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 1, "Qty": 5}'
curl localhost:8000/products -H "Authorization: Bearer $BOSS" --json '{"name": "   ", "price": 5200}'
```

첫 응답에는 `"qty":1`이, 두 번째 응답에는 공백뿐인 이름이 나와요. 두 요청 모두 성공으로 처리됐어요.

### 3. 모르는 이름 거절하기 (6~7쪽)

`models.py`의 pydantic import에 `ConfigDict`를 추가하고, 첫 모델 위에 부모 모델을 만들어요.

```python
class InModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
```

`ProductIn`, `ProductPatch`, `OrderIn`, `OrderPatch`, `UserIn`이 `BaseModel` 대신 `InModel`을 상속하게 바꿔요. `errors.py`의 `MESSAGES`에는 문구를 추가해요.

```python
    "extra_forbidden": "모르는 이름이에요",
    "timezone_aware": "시간대까지 적어 주세요. 예: +09:00",
    "value_error": "{error}",
```

2번의 첫 요청을 다시 보내면 422와 함께 `"name":"Qty","message":"모르는 이름이에요"`가 와요. 완성 파일의 `try_webhook.py`를 복사해 `uv run try_webhook.py`를 실행하면, 택배사가 필드를 추가했을 때 `forbid`가 있는 모델과 없는 모델의 결과를 비교할 수 있어요.

### 4. 규칙에 이름 붙이기 (9~12쪽)

`models.py`에 `from typing import Annotated`를 추가하고(`Literal`과 한 줄에 적어도 돼요), pydantic import에 `StringConstraints`를 넣은 다음, 이름의 규칙 `Name`과 주문 번호의 최댓값 `LAST_ID`를 만들어요.

```python
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
LAST_ID = 2_147_483_647
```

`ProductIn`과 `UserIn`의 `name`은 `name: Name`으로, `ProductPatch`는 `name: Name | MISSING = MISSING`으로 바꿔요. 주문 목록의 조건도 모델로 만들어요.

```python
class OrderFilter(InModel):
    limit: int = Field(default=20, ge=1, le=100)
    before: int = LAST_ID
    status: Literal["접수", "완료"] | None = None
```

`db.py`의 맨 끝에는 `Conn`을, `auth.py`의 `get_admin` 함수 위에는 `CurrentUser`를 만들어요. 두 파일 모두 `from typing import Annotated`를 추가하고, `db.py`에는 `from psycopg import Connection`도 추가해요.

```python
Conn = Annotated[Connection, Depends(get_conn, scope="function")]
```

```python
CurrentUser = Annotated[dict, Depends(get_user)]
```

`orders.py`의 `read_orders`를 아래처럼 바꿔요. `LAST_ID`는 `models.py`로 옮겼으니 `orders.py`에서는 지우고, `Annotated`, `CurrentUser`, `Conn`, `OrderFilter`를 가져와요.

```python
@router.get("")
def read_orders(
    filters: Annotated[OrderFilter, Query()], user: CurrentUser, conn: Conn
) -> Page[OrderLine]:
    rules, values = ["orders.id < %s"], [filters.before]
    if not user["isAdmin"]:
        rules.append("orders.user_id = %s")
        values.append(user["id"])
    if filters.status is not None:
        rules.append("orders.status = %s")
        values.append(filters.status)
    sql = f"{LINES} WHERE {' AND '.join(rules)} ORDER BY orders.id DESC LIMIT %s"
    rows = conn.execute(sql, (*values, filters.limit + 1)).fetchall()
    orders = rows[: filters.limit]
    next_before = orders[-1]["id"] if len(rows) > filters.limit else None
    return {"items": orders, "nextBefore": next_before}
```

SQL에 이어 붙이는 `rules`에는 우리가 적은 문장만 넣고, 고객이 보낸 값은 `values`에 담아 `%s`로 넘겨요. 나머지 함수의 `conn=Depends(…)`와 `user=Depends(get_user)`도 `conn: Conn`, `user: CurrentUser`로 바꿔 보세요. `read_product_page`에서는 기본값이 있는 `page`, `size`보다 앞에 `conn: Conn`을 적어요. `auth.py`의 `get_user`와 `login`은 매개변수의 순서를 바꾸지 말고 앞의 매개변수도 `token: Annotated[str, Depends(get_token)]`, `form: Annotated[OAuth2PasswordRequestForm, Depends()]`로 바꿔요. 채팅 코드가 `get_user(token, conn)` 순서로 부르고 있어서, 순서를 바꾸면 채팅이 연결되지 않아요. 그다음 3번 주문을 완료로 바꾸고, 상태가 완료인 주문만 조회해요.

```bash
curl -X PATCH localhost:8000/orders/3 -H "Authorization: Bearer $BOSS" --json '{"status": "완료"}'
curl -G localhost:8000/orders -H "Authorization: Bearer $TOKEN" --data-urlencode "status=완료"
```

### 5. 쿠폰 만들기 (13~15쪽)

완성 파일의 `coupons.py`를 복사하고, `main.py`에 `import coupons`와 `app.include_router(coupons.router)`를 추가해요. `models.py`에는 `AwareDatetime`, `field_validator`, `model_validator`를 가져와서 쿠폰 모델을 만들고, 이름을 바꾸는 설정도 함께 적어요.

```python
class CouponFields(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)

    code: str
    amount: int
    starts_at: AwareDatetime
    ends_at: AwareDatetime


class CouponIn(CouponFields):
    model_config = ConfigDict(extra="forbid")

    amount: int = Field(gt=0)

    @field_validator("code")
    @classmethod
    def clean_code(cls, value):
        value = value.strip().upper()
        if not value.isalnum():
            raise ValueError("글자와 숫자만 적어 주세요")
        return value

    @model_validator(mode="after")
    def check_period(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("끝나는 시각은 시작하는 시각보다 늦어야 해요")
        return self


class Coupon(CouponFields):
    id: int
```

`models.py`에 `from pydantic.alias_generators import to_camel`도 추가해요. `clean_code`는 쿠폰 객체가 만들어지기 전에 실행돼서, 객체 대신 클래스를 받는 `@classmethod`로 적어요. `errors.py`의 `on_wrong_input`에서 `name = …` 줄 끝에 `or "body"`를 붙이고 쿠폰을 만들어요.

```bash
curl localhost:8000/coupons -H "Authorization: Bearer $BOSS" --json '{"code": " new2027 ", "amount": 1000, "startsAt": "2027-01-01T00:00:00+09:00", "endsAt": "2027-01-08T00:00:00+09:00"}'
```

`"code":"NEW2027"`이 나와요. 끝나는 날을 2026년으로 바꾸거나, 시작 시각에서 `+09:00`을 지우거나, 코드를 `새해!`로 바꿔 보내면서 안내가 어떻게 달라지는지 확인해 보세요.

### 6. 이름 바꾸기를 모든 모델에 (16~18쪽)

쿠폰에 적은 설정을 부모 모델 `ShopModel`로 옮기고, 다른 모델이 `ShopModel`이나 `InModel`을 상속하게 해요. 고칠 곳이 많으니 완성 파일의 `models.py`를 열어 비교하면서 바꿔요.

```python
class ShopModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)


class InModel(ShopModel):
    model_config = ConfigDict(extra="forbid")
```

- 모델의 필드를 `sold_out`, `product_id`, `is_admin`, `next_before`처럼 단어 사이에 밑줄을 넣은 이름으로 바꿔요. `Token`은 그대로 둬요.
- `db.py`의 세 상수에서 `AS "soldOut"` 같은 부분을 지워요. `orders.py`의 `LINES`는 `AS product_name`으로 바꿔요.
- `user["isAdmin"]`, `order.productId`, `product["soldOut"]`, `body.soldOut`처럼 파이썬에서 쓰던 이름을 모두 바꿔요. VS Code의 전체 찾기로 `isAdmin`, `productId`, `soldOut`, `nextBefore`를 검색하면 빠뜨리지 않아요. 화면 파일과 테스트에 나오는 이름은 그대로 둬요.

`uv run pytest`를 실행하면 `test_packing.py`는 통과해요. 하지만 출고 화면으로 보내는 데이터를 직접 받아 보면 `productId`가 `product_id`로 바뀌어 있어요.

```bash
curl -N -m 2 localhost:8000/packing/orders -H "Authorization: Bearer $BOSS"
```

`packing.py`에서 `yield` 줄을 아래 두 줄로 바꾸고, `from models import Order`를 추가해요.

```python
            body = Order.model_validate(order).model_dump(by_alias=True)
            yield ServerSentEvent(data=body, id=str(last_id))
```

### 7. 금액 계산해 보기 (20쪽)

완성 파일의 `try_money.py`를 복사해 `uv run try_money.py`를 실행해요. 둘째 줄은 909, 셋째 줄은 910이에요. `price`를 1400과 1900으로도 바꿔 실행해 보세요. 1,400원은 1원이 모자라지만 1,900원은 맞게 나와서, 몇 번만 시험해 봐서는 문제를 찾기 어려워요.

### 8. 테스트로 마무리하기

완성 파일의 `test_rules.py`를 복사하고 `uv run pytest`를 실행하면 `101 passed`가 나와요.

### 변형: 예약 주문의 규칙

고객이 상품을 받을 날짜를 고르는 예약 주문을 만든다고 해 볼게요. 요청에는 날짜 `deliverOn`이 들어 있고, 오늘보다 뒤이면서 30일 안이어야 해요. 이 규칙을 필드의 타입, `field_validator`, 함수 안 가운데 어디에 적을지 정해 보세요. 이미 저장된 예약을 조회할 때 규칙을 다시 확인하면 어떤 일이 생길지도 적어 보세요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `ConfigDict(extra="forbid")` | 모델에 없는 이름이 오면 거절하기 |
| `Annotated[str, StringConstraints(…)]` | 타입에 규칙 붙이기 |
| `Annotated[Connection, Depends(…)]` | 되풀이되는 `Depends`에 이름 붙이기 |
| `Annotated[OrderFilter, Query()]` | 주소의 물음표 뒤 조건을 모델로 받기 |
| `@field_validator("code")` | 값 하나를 정리하고 확인하기 |
| `@model_validator(mode="after")` | 여러 값을 비교하기 |
| `alias_generator=to_camel` | 화면에서 쓸 이름을 camelCase로 바꾸기 |
| `model_dump(by_alias=True)` | 화면에서 쓰는 이름으로 딕셔너리 만들기 |
| `AwareDatetime` | 시간대가 있는 날짜만 받기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `KeyError: 'soldOut'` | SQL 결과의 이름이 `sold_out`으로 바뀌었어요 | 파이썬 코드에서는 `sold_out`을 써요 |
| 화면에 `undefined`가 나와요 | 직접 만든 JSON에 파이썬 이름이 나갔어요 | `model_dump(by_alias=True)`를 써요 |
| 쿠폰을 만들 때 500이 나고 기록에 `NotNullViolation`이 있어요 | validator에서 `return`을 빠뜨려서 값이 `None`이에요 | `return value`, `return self`를 적어요 |
| `can't compare offset-naive and offset-aware datetimes` | 시간대가 있는 값과 없는 값을 비교했어요 | `datetime.now(timezone.utc)`를 써요 |
| `ResponseValidationError` | 응답 모델이 요청의 규칙까지 상속했어요 | 필드만 있는 부모를 상속해요 |
| `Invalid HTTP request received.` | 주소에 한글을 그대로 적었어요 | `curl -G --data-urlencode`를 써요 |
| `relation "coupons" does not exist` | 30강의 테이블을 그대로 쓰고 있어요 | `uv run seed.py`를 다시 실행해요 |

## 강사용

```bash
python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides fastapi-request-rules-slides.html
```

- `demo.py`를 실행할 컨테이너를 만드는 명령은 [formatlab.py](../tools/formatlab.py) 맨 위에 있어요.
- 버전: Python 3.15.3, FastAPI 0.168.3, Pydantic 2.14.4, PostgreSQL 18.7, Redis 8. 2026년 12월 31일에 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- 근거: Pydantic 문서의 [모델 설정](https://pydantic.dev/docs/validation/latest/api/pydantic/config/), [validator](https://pydantic.dev/docs/validation/latest/concepts/validators/), [별칭](https://pydantic.dev/docs/validation/latest/concepts/alias/), FastAPI 문서의 [쿼리 모델](https://fastapi.tiangolo.com/tutorial/query-param-models/)과 [의존성](https://fastapi.tiangolo.com/tutorial/dependencies/). 2026년 12월 31일에 봤어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 30강 · 오류 응답의 형식](../230-fastapi-error-format) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
