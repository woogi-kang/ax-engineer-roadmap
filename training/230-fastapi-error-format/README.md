# FastAPI 30강 · 오류 응답의 형식

> 고객이 수량을 잘못 적으면 주문 화면에 `[object Object]`가 나와요. 이 문제를 고치면서 모든 오류 응답을 `code`, `detail`, `requestId`, `fields`로 맞춰요. 응답은 예외 처리기에서 만들고, 422에는 틀린 칸마다 한국어 안내를 넣어요. 고객이 알려 준 문의 번호로 서버 기록에서 원인을 찾는 방법도 다뤄요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/230-fastapi-error-format/fastapi-error-format-slides.html) · [PDF 받기](https://axroadmap.com/decks/230-fastapi-error-format/fastapi-error-format-slides.pdf) | [FastAPI 29강 · 목록과 성공 응답의 형식](../229-fastapi-response-format) | [FastAPI 31강 · 요청 모델에 규칙 적기](../231-fastapi-request-rules) |

<!-- /curriculum:top -->

## 학습 목표

- 오류 응답에 담을 필드를 정하고, 다른 공개 API와 표준인 RFC 9457의 형식과 비교해요.
- `HTTPException`을 상속한 `ShopError`로 오류마다 바뀌지 않는 이름을 붙이고, FastAPI가 낸 오류까지 예외 처리기에서 같은 모양으로 바꿔요.
- 422 응답에 틀린 칸과 고칠 방법을 담고, 고객이 보낸 비밀번호는 응답에서 빼요.
- 오류 응답의 문의 번호로 서버 기록에서 원인을 찾아요.
- 화면, `/docs`, 테스트를 새 형식에 맞춰요.

## 시작하기 전에

- [6강](../134-fastapi-errors)의 `HTTPException`, [13강](../191-fastapi-auth)의 로그인, [27강](../227-fastapi-status-codes)의 상태 코드를 들었으면 따라 할 수 있어요. 요청마다 문의 번호를 만드는 미들웨어는 [19강](../209-fastapi-deploy-ready)에서 만든 코드이고, 시작 파일에 들어 있어요.
- [29강](../229-fastapi-response-format)의 `~/practice/shop-format` 폴더를 이어서 써요. 29강을 듣지 않았으면 [28강](../228-fastapi-partial-update) 실습 1번의 순서대로 폴더와 데이터베이스를 먼저 만들어요. 시작 파일은 29강 완성 코드에서 27강 때 화면에 적어 둔 수량 안내 한 줄을 뺀 거예요. 이 안내는 서버가 보낸 문구로 바꿔요.
- 안내를 여러 언어로 보내는 방법과, Sentry처럼 오류를 모아 주는 서비스는 다루지 않아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 오류마다 모양이 다른 응답 | 3~6 | `[object Object]`, 문장과 리스트가 섞인 `detail`, 문구를 비교하는 화면, 되돌아온 비밀번호 |
| 2 · 오류 응답의 형식 정하기 | 7~10 | 네 필드, `detail`을 남긴 까닭, RFC 9457, `code` 정하는 기준 |
| 3 · 오류를 한곳에서 응답으로 바꾸기 | 11~15 | `ShopError`, 예외 처리기, 없는 주소의 404, 영어 안내 바꾸기 |
| 4 · 422를 칸마다 한국어로 알려 주기 | 16~18 | `fields` 만들기, 규칙마다 적는 문구, 받은 값 빼기 |
| 5 · 문의 번호로 기록 찾기 | 19~20 | `request.state`, 번호로 찾은 오류 |
| 6 · 화면과 문서 맞추기 | 21~25 | `code`로 나누는 화면, 고친 화면, `/docs`, 테스트, 자주 하는 실수 |
| 정리 | 26~28 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 고객이 무엇을 고쳐야 할지 모르는 상황 (3~6쪽)

고객이 주문 화면에서 수량에 0을 적고 주문하기를 눌렀더니, 안내 대신 `[object Object]`라는 글자가 나왔어요. 자바스크립트가 객체를 글자로 바꿀 때 나오는 표시예요. 같은 화면에서 품절된 상품을 주문하면 "필통 상품은 품절이에요"라는 안내가 제대로 나와요.

화면은 서버가 보낸 `detail`을 그대로 보여 주는데, `detail`의 모양이 오류마다 달라요.

| 상황 | 상태 코드 | `detail` |
| --- | --- | --- |
| 품절 | 409 | 우리가 적은 한국어 문장 |
| 없는 주소 | 404 | 프레임워크가 보낸 영어 `Not Found` |
| 수량 0 | 422 | 객체가 든 리스트 |

상태 코드만으로는 화면이 할 일을 정하지 못할 때도 있어요. 비밀번호가 틀렸으면 다시 입력하게 하고 로그인이 만료됐으면 로그인 화면을 보여 줘야 하는데, 두 경우 모두 401이 와요. 둘을 구분하려고 `detail`의 문구를 비교하면, 누군가 문구를 다듬는 순간 화면이 제대로 동작하지 않아요.

FastAPI의 기본 422는 고객이 보낸 값도 `input`에 담아 돌려줘요. 그래서 너무 짧은 비밀번호로 가입하면 응답에 그 비밀번호가 그대로 들어가고, 오류를 모으는 서비스나 중간 서버의 기록에 남을 수 있어요.

### 오류 응답에 담는 네 필드 (7~10쪽)

쇼핑몰 API의 오류 응답을 모두 아래 모양으로 맞춰요. 수량에 0을 적었을 때 오는 응답이에요.

```json
{
  "code": "WRONG_INPUT",
  "detail": "입력한 값을 확인해 주세요",
  "requestId": "45f723d9",
  "fields": [{"name": "qty", "message": "1 이상으로 적어 주세요"}]
}
```

| 필드 | 읽는 쪽 | 정한 규칙 |
| --- | --- | --- |
| `code` | 화면과 프로그램 | 원인을 영어 대문자로 적고, 한번 정하면 바꾸지 않아요 |
| `detail` | 고객 | 한국어 문장으로 적고, 언제든 다듬어도 돼요 |
| `requestId` | 상담 직원과 개발자 | 서버 기록에서 이 요청을 찾을 때 써요 |
| `fields` | 화면 | 틀린 칸과 고칠 방법을 담고, 422에만 넣어요 |

고객이 읽는 문장은 `message`로 이름을 바꾸지 않고 `detail`에 그대로 담아요. 이미 `detail`을 읽는 화면이 많아서, 이름을 바꾸면 모든 화면과 앱을 동시에 고쳐야 해요. 필드를 추가하기만 하면 예전 화면도 그대로 동작해요. 새로 시작하는 서비스라면 `message`로 정해도 괜찮아요.

`code`는 화면이 할 일이 달라질 때만 나눠요. 예를 들어 401은 `LOGIN_REQUIRED`(로그인 화면 보여 주기), `LOGIN_AGAIN`(다시 로그인하라고 안내하기), `WRONG_LOGIN`(입력 칸에 표시하기)으로 나눴어요. `ERROR_17` 같은 번호는 표를 찾아봐야 뜻을 알 수 있어서 쓰지 않아요.

### 우리 형식과 표준 비교하기 (9쪽)

오류 본문의 모양을 정해 둔 RFC 9457이라는 표준도 있어요. 필드 이름은 `type`, `title`, `status`, `detail`, `instance`이고, 응답의 종류(`Content-Type`)는 `application/problem+json`으로 보내요. 회사에 정해 둔 형식이 있으면 그 형식을 따르고, 없으면 둘을 비교해서 골라요. 어떤 형식을 고르든 모든 오류를 같은 모양으로 보내야 해요.

| 비교 | 우리가 정한 형식 | RFC 9457 |
| --- | --- | --- |
| 오류의 종류 | 짧은 이름 `code` | 주소 `type` |
| 장점 | 짧고, 지금 화면에서 고칠 곳이 적어요 | 표준을 아는 개발자에게는 설명할 것이 적어요 |
| 단점 | 처음 쓰는 개발자에게 문서를 줘야 해요 | 필드가 많고, 오류의 종류마다 주소를 정해야 해요 |
| 어울리는 곳 | 회사 안의 화면과 앱이 쓰는 API | 여러 회사나 팀에 공개하는 API |

### 예외 처리기에서 응답 만들기 (11~15쪽)

예외 처리기는 정해 둔 종류의 예외가 났을 때 FastAPI가 호출하는 함수예요. 주문 함수나 로그인 함수에는 `raise ShopError(409, "SOLD_OUT", "볼펜 상품은 품절이에요")`처럼 이유만 적고, 응답은 모두 처리기에서 만들어요.

```mermaid
flowchart TD
    A["ShopError<br/>우리가 낸 오류"] --> H["on_http_error"]
    B["프레임워크의 HTTPException<br/>없는 주소, 토큰 없음"] --> H
    C["RequestValidationError<br/>틀린 입력"] --> W["on_wrong_input"]
    D["그 밖의 예외<br/>코드의 버그"] --> L["write_log 미들웨어"]
    H --> R["answer<br/>네 필드를 담은 응답"]
    W --> R
    L --> R
```

처리기는 Starlette의 `HTTPException`에 연결해요. Starlette은 FastAPI가 바탕으로 쓰는 프레임워크이고, 없는 주소의 404는 여기서 나요. 처리기를 FastAPI의 `HTTPException`에 연결하면 없는 상품의 404만 새 모양으로 바뀌고, 없는 주소의 404는 `{"detail":"Not Found"}`로 남아요. FastAPI의 `HTTPException`은 Starlette의 `HTTPException`을 상속했기 때문에, 부모인 Starlette 쪽에 연결하면 두 404를 모두 처리해요.

응답을 만들 때 `error.headers`도 함께 넘겨요. 로그인을 너무 많이 시도했을 때 보내는 `Retry-After`가 여기에 들어 있어서, 넘기지 않으면 응답에서 사라져요.

### 422를 칸마다 알려 주기 (16~18쪽)

요청에 담긴 값이 모델에 적은 규칙과 맞지 않으면 FastAPI가 `RequestValidationError`라는 예외를 내요. 이 예외에는 어긴 규칙의 이름(`type`), 칸의 위치(`loc`), 규칙에 적은 숫자(`ctx`)가 들어 있어요. 규칙마다 문구를 하나씩 적고 숫자 자리에 `ctx`의 값을 넣으면, 칸이 늘어나도 안내를 새로 쓰지 않아도 돼요. 모델에서 최소 수량을 바꾸면 안내에 나오는 숫자도 함께 바뀌어요. 고객이 보낸 값인 `input`은 응답에 옮기지 않아요. `input`이라는 이름만 검사하면 다른 필드에 담긴 비밀번호를 놓치니, 테스트에서는 보낸 비밀번호가 응답 전체에 없는지 확인해요.

### 문의 번호로 원인 찾기 (19~20쪽)

`request.state`는 요청 하나를 처리하는 동안 쓸 값을 넣어 두는 곳이에요. 19강의 미들웨어에서 만든 문의 번호를 여기에 넣으면, 예외 처리기에서도 같은 번호를 꺼내 응답에 담을 수 있어요. 고객이 화면에 나온 번호를 알려 주면 서버 기록에서 그 번호를 검색해요. 번호가 있는 줄 아래에 `ZeroDivisionError` 같은 원인과 오류가 난 위치가 나와요. 고객에게 보내는 응답에는 이런 원인을 적지 않아요. 테이블 이름이나 SQL 문장은 고객에게 도움이 되지 않고, 서비스를 공격하려는 사람에게는 단서가 돼요.

### 화면과 문서 맞추기 (21~25쪽)

화면에서는 응답의 `code`로 할 일을 정하고, 처음 보는 `code`면 `detail`을 보여 줘요. 그러면 서버에 새 오류를 추가한 뒤 화면을 아직 고치지 않았어도 고객이 안내를 볼 수 있어요. FastAPI 앞에 둔 nginx가 보내는 502는 본문이 JSON이 아니라서, 본문을 읽지 못했을 때 보여 줄 안내도 따로 적어요.

처리기를 연결해도 `/docs`에는 예전 422가 그대로 나와요. `FastAPI(…)`의 `responses`에 `"4XX"`와, 네 필드를 적은 `ErrorBody` 모델을 넣어야 문서에도 새 모양이 나와요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고쳐 보고 막힐 때만 열어 보세요.

### 1. 시작 파일 준비하기

앞 강의의 서버가 켜져 있으면 `Ctrl+C`로 먼저 종료해요. [시작 파일](./start/)을 받아 29강에서 쓰던 폴더에 덮어써요. `.env`는 그대로 남아요.

```bash
unzip -o ~/Downloads/230-fastapi-error-format-start.zip -d ~/practice/shop-format
cd ~/practice/shop-format
uv run seed.py
uv run pytest
uv run fastapi dev
```

`79 passed`가 나오고 서버가 켜지면 준비가 끝나요. 29강 실습 6번에서 쓴 `wrapped.py`는 이제 필요 없으니 지워도 돼요. 두 번째 터미널을 열고 로그인해서 관리자의 토큰은 `BOSS`에, 고객의 토큰은 `TOKEN`에 담아요. 30분이 지나 401이 오면 두 줄을 다시 실행해요.

```bash
cd ~/practice/shop-format
BOSS=$(uv run login.py boss)
TOKEN=$(uv run login.py haneul)
```

### 2. 모양이 다른 오류 모으기 (3~6쪽)

브라우저에서 `localhost:8000/shop`을 열고 `haneul`, `shop-pass-1`로 로그인해요. 스프링노트의 수량에 0을 적고 주문하면 `[object Object]`가 나와요. 두 번째 터미널에서 서버가 보낸 본문도 확인해요. 마지막 응답의 `"input":"sea-1"`이 방금 보낸 비밀번호예요.

```bash
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 2}'
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 1, "qty": 0}'
curl localhost:8000/product
curl localhost:8000/users --json '{"name": "bada", "password": "sea-1"}'
```

### 3. ShopError 만들고 바꾸기 (11~12쪽)

`errors.py`를 새로 만들어요. `JSONResponse`와 `BaseModel`은 뒤에서 써요.

```python
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class ShopError(HTTPException):
    def __init__(self, status_code, code, detail, headers=None):
        super().__init__(status_code, detail, headers)
        self.code = code
```

`orders.py`, `products.py`, `auth.py`, `report.py`, `health.py`에서 `raise HTTPException(…)`을 `raise ShopError(…)`로 바꿔요. 아래처럼 상태 코드와 문구 사이에 이름을 적고, 파일마다 `from errors import ShopError`를 추가해요. `status_code=`와 `detail=`은 지우고 값만 남기고, `headers=`는 그대로 둬요.

```python
        raise ShopError(409, "SOLD_OUT", f"{product['name']} 상품은 품절이에요")
```

| 파일 | 쓰는 이름 |
| --- | --- |
| `orders.py` | `NO_ORDER`, `NO_PRODUCT`, `SOLD_OUT`, `ORDER_DONE` |
| `products.py` | `NO_PRODUCT`, `NOTHING_TO_CHANGE`, `WRONG_SALE`, `PRODUCT_HAS_ORDERS` |
| `auth.py` | `LOGIN_AGAIN`, `ADMIN_ONLY`, `NAME_TAKEN`, `TOO_MANY_LOGINS`, `WRONG_LOGIN` |
| `report.py`, `health.py` | `NO_JOB`, `DATABASE_DOWN` |

`auth.py` 위쪽의 `LOGIN_AGAIN = HTTPException(…)`도 함께 바꿔요. `ShopError`는 `HTTPException`을 상속했기 때문에, 처리기를 만들기 전에도 응답은 전과 같아요. `uv run pytest`를 실행해서 그대로 `79 passed`가 나오는지 확인해요.

### 4. 처리기 만들고 연결하기 (13~15쪽)

FastAPI가 영어로 보내던 안내를 대신할 문구를 `errors.py`의 import 아래에 적어요.

```python
OURS = {
    400: ("BAD_REQUEST", "요청을 확인해 주세요"),
    401: ("LOGIN_REQUIRED", "로그인해 주세요"),
    404: ("NO_ADDRESS", "없는 주소예요"),
    405: ("NO_METHOD", "이 주소에서는 할 수 없는 요청이에요"),
}
```

파일 끝에는 응답을 만드는 함수 `answer`와 처리기 두 개를 추가해요.

```python
def answer(request, status_code, code, detail, headers=None, fields=None):
    body = {"code": code, "detail": detail, "requestId": request.state.number}
    if fields is not None:
        body["fields"] = fields
    return JSONResponse(body, status_code=status_code, headers=headers)


def on_http_error(request, error):
    if isinstance(error, ShopError):
        code, detail = error.code, error.detail
    else:
        code, detail = OURS.get(error.status_code, ("ERROR", str(error.detail)))
    return answer(request, error.status_code, code, detail, error.headers)


def on_database_down(request, error):
    headers = {"Retry-After": "10"}
    return answer(request, 503, "TRY_LATER", "잠시 뒤에 다시 해 주세요", headers)
```

`logs.py`에서는 `from fastapi.responses import JSONResponse`를 `from errors import answer`로 바꾸고, `number = …` 바로 아래에 `request.state.number = number`를 추가해요. `except Exception:` 안의 코드는 이렇게 고쳐요.

```python
        log.exception("%s 처리하지 못했어요", number)
        detail = f"잠시 뒤에 다시 해 주세요. 문의 번호 {number}"
        response = answer(request, 500, "SERVER_ERROR", detail)
```

`main.py`에서는 `database_is_down` 함수와 그 위의 데코레이터, `fastapi.responses`에서 가져오던 `JSONResponse`를 지워요. 아래 코드에서 import 두 줄은 파일 위쪽에, 처리기를 연결하는 두 줄은 함수를 지운 자리에 적어요.

```python
from starlette.exceptions import HTTPException

from errors import on_database_down, on_http_error

app.add_exception_handler(HTTPException, on_http_error)
app.add_exception_handler(PoolTimeout, on_database_down)
```

2번의 요청을 다시 보내면 품절과 없는 주소의 응답이 같은 모양이에요. 이번에는 방금 적은 첫 줄을 `from fastapi import HTTPException`으로 바꾸고 `curl localhost:8000/product`를 실행해 보세요. 응답이 `{"detail":"Not Found"}`로 돌아가요. 확인했으면 되돌려요.

### 5. 422를 fields로 바꾸기 (16~18쪽)

`errors.py`의 `OURS` 아래에 규칙마다 쓸 문구를 적어요.

```python
MESSAGES = {
    "missing": "꼭 적어야 해요",
    "int_parsing": "숫자로 적어 주세요",
    "greater_than": "{gt}보다 큰 수를 적어 주세요",
    "greater_than_equal": "{ge} 이상으로 적어 주세요",
    "less_than_equal": "{le} 이하로 적어 주세요",
    "string_too_short": "{min_length}자 이상 적어 주세요",
}
```

`on_http_error` 아래에는 422를 바꾸는 처리기를 추가해요.

```python
def on_wrong_input(request, error):
    fields = []
    for problem in error.errors():
        text = MESSAGES.get(problem["type"], "값을 확인해 주세요")
        name = ".".join(str(part) for part in problem["loc"][1:])
        fields.append({"name": name, "message": text.format(**problem.get("ctx", {}))})
    return answer(request, 422, "WRONG_INPUT", "입력한 값을 확인해 주세요", fields=fields)
```

`main.py`에서 `from fastapi.exceptions import RequestValidationError`를 추가하고, `from errors import …` 줄에도 `on_wrong_input`을 넣은 다음, 처리기를 연결해요.

```python
app.add_exception_handler(RequestValidationError, on_wrong_input)
```

이름을 빼고 가격을 0으로 적은 상품과, 비밀번호가 짧은 가입 요청을 보내요. 첫 번째 응답의 `fields`에는 틀린 두 칸이 모두 있고, 두 번째 응답에는 `sea-1`이 없어야 해요.

```bash
curl localhost:8000/products -H "Authorization: Bearer $BOSS" --json '{"price": 0}'
curl localhost:8000/users --json '{"name": "bada", "password": "sea-1"}'
```

### 6. 화면 고치기 (21~22쪽)

`shop.html`의 `failed` 함수 첫 줄에 본문을 읽는 코드를 추가해요. 본문이 JSON이 아니면 `code`를 `NO_BODY`로 정해요.

```js
    const problem = await res.json().catch(() => ({ code: "NO_BODY" }));
```

같은 함수에서 `if (res.status >= 500)` 줄부터 끝까지는 이렇게 바꿔요.

```js
    if (problem.code === "NO_BODY") return say("잠시 뒤에 다시 해 주세요");
    if (problem.code === "SOLD_OUT") {
      await loadProducts();
      return say(`${problem.detail}. 상품 목록을 새로 받았어요`);
    }
    if (problem.code === "WRONG_INPUT") {
      const qty = problem.fields.find((field) => field.name === "qty");
      return say(qty ? `수량을 ${qty.message}` : problem.detail);
    }
    say(problem.detail);
```

브라우저를 새로 고침하고 수량에 0을 적어 주문하면 "수량을 1 이상으로 적어 주세요"가 나와요.

### 7. 문서 맞추기 (23쪽)

`localhost:8000/docs`에서 `POST /orders`를 열면 422의 예시가 아직 예전 모양이에요. `errors.py`의 `ShopError` 위에 새 모양을 적은 모델을 추가해요.

```python
class Field(BaseModel):
    name: str
    message: str


class ErrorBody(BaseModel):
    code: str
    detail: str
    requestId: str
    fields: list[Field] | None = None
```

`main.py`에서 `ErrorBody`를 가져오고 `app`을 만드는 코드를 바꿔요.

```python
app = FastAPI(
    dependencies=[Depends(open_pool, scope="lifespan")],
    responses={"4XX": {"model": ErrorBody, "description": "요청을 고쳐야 해요"}},
)
```

문서를 새로 고침하면 422가 사라지고 `4XX`에 네 필드가 나와요.

### 8. 문의 번호로 원인 찾기 (19~20쪽)

일부러 0으로 나누는 버그를 만들어요. `products.py`의 `read_product` 첫 줄에 `stock = 10 / (product_id - 4)`를 넣고 4번 상품을 조회해요.

```bash
curl localhost:8000/products/4
```

응답의 `requestId`를 복사해서 서버를 켠 터미널에서 찾아요. VS Code 터미널에서는 `Ctrl+F`(Mac은 `Cmd+F`)로 검색해요. `ZeroDivisionError`와 오류가 난 줄을 확인했으면 추가한 코드를 지워요.

### 9. 테스트로 마무리하기

완성 파일의 `test_errors.py`를 `shop-format` 폴더에 복사하고 `uv run pytest`를 실행하면 `89 passed`가 나와요.

### 변형: 새 오류에 이름 붙이기

지금은 한 번에 10개까지 주문할 수 있어요. 이제 5개까지만 받고, 더 많이 주문하려는 고객은 고객센터로 안내하려고 해요. `create_order`에서 수량이 5보다 크면 400을 보내고, 알맞은 `code`와 `detail`을 정해 보세요. `OrderIn`의 `le=10`을 `le=5`로 바꿔서 막을 때와 응답이 어떻게 다른지, 화면이 고객센터 버튼을 보여 주려면 어느 쪽이 나은지도 비교해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class ShopError(HTTPException)` | `code`를 담는 예외 만들기 |
| `app.add_exception_handler(예외, 함수)` | 예외가 났을 때 호출할 함수 연결하기 |
| `from starlette.exceptions import HTTPException` | 없는 주소의 404까지 처리하기 |
| `error.errors()` | 틀린 칸마다 어긴 규칙, 위치, 숫자 꺼내기 |
| `request.state.number = number` | 같은 요청을 처리하는 함수에 값 전하기 |
| `responses={"4XX": {"model": ErrorBody}}` | `/docs`에 오류 응답의 모양 적기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 없는 주소만 `{"detail":"Not Found"}`예요 | FastAPI의 `HTTPException`에 처리기를 연결했어요 | `starlette.exceptions`에서 가져와요 |
| `'State' object has no attribute 'number'` | 번호를 넣기 전에 `answer`를 불렀어요 | `write_log`에서 번호를 만들자마자 `request.state.number`에 넣어요 |
| `cannot import name … (most likely due to a circular import)` | `errors.py`와 `logs.py`가 서로를 가져와요 | `errors.py`에서 `logs.py`를 가져오는 줄을 지워요 |
| `KeyError: 'ge'` | 규칙의 `ctx`에 없는 이름을 문구에 적었어요 | `print(problem)`으로 `ctx`의 이름을 확인해요 |
| `/docs`에 `HTTPValidationError`가 나와요 | `responses`에 `"4XX"`를 적지 않았어요 | `FastAPI(…)`에 `responses`를 적어요 |

## 강사용

```bash
python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides fastapi-error-format-slides.html
```

- `demo.py`를 실행할 컨테이너를 만드는 명령은 [formatlab.py](../tools/formatlab.py) 맨 위에 있어요. 화면은 `tools/shop.js`가 `jsdom`(브라우저를 흉내 내는 도구)에서 실제 서버의 `shop.html`을 실행해 확인했고, 실제 브라우저에서는 확인하지 못했어요.
- 버전: Python 3.15.3, FastAPI 0.168.3, Pydantic 2.14.4, Starlette 1.11.2, PostgreSQL 18.7, Redis 8. 2026년 12월 31일에 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- 근거: FastAPI 문서의 [오류 처리](https://fastapi.tiangolo.com/tutorial/handling-errors/)와 [추가 응답](https://fastapi.tiangolo.com/advanced/additional-responses/), [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457), Pydantic의 [검증 오류 목록](https://pydantic.dev/docs/validation/latest/errors/validation_errors/), [토스페이먼츠 에러 객체](https://docs.tosspayments.com/reference/using-api/req-res). 2026년 12월 31일에 확인했어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 29강 · 목록과 성공 응답의 형식](../229-fastapi-response-format) · [커리큘럼](../README.md) · [다음: FastAPI 31강 · 요청 모델에 규칙 적기 →](../231-fastapi-request-rules)

<!-- /curriculum:nav -->
