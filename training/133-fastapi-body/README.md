# 파이썬 백엔드 5강 · POST와 Pydantic으로 주문 받기

> 4강까지 만든 `~/cafe-api`는 메뉴를 내주기만 해요. 2강에서 연습 서버에 보낸 주문 요청을 그대로 보내면 `404 Not Found`예요. 이번 챕터는 같은 서버에 `POST /orders`를 더해서 주문을 받아요. 주문은 주소가 아니라 요청 본문에 JSON으로 오고, Pydantic의 `BaseModel`로 본문 모양을 적어 두면 FastAPI가 검사해서 객체로 건네줘요. `Field`로 잔 수의 기본값과 범위를 정하고, 틀린 본문에 오는 422를 읽는 법까지 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/133-fastapi-body/fastapi-body-slides.html) · [PDF 받기](https://axroadmap.com/decks/133-fastapi-body/fastapi-body-slides.pdf) | [파이썬 백엔드 4강 · 경로와 쿼리 매개변수](../132-fastapi-params) | [파이썬 백엔드 6강 · 응답 모델과 상태 코드](../134-fastapi-errors) |

<!-- /curriculum:top -->

## 학습 목표

- 새로 만들 내용을 주소(쿼리)가 아니라 본문에 담는 까닭을 세 가지로 말할 수 있어요.
- `class OrderIn(BaseModel):`에 칸 이름과 타입을 적고, 칸 이름을 JSON 이름(`menuId`) 그대로 쓰는 까닭을 설명해요.
- `@app.post("/orders")`와 `def create_order(order: OrderIn):`로 본문을 받고, `order.menuId`처럼 점으로 꺼내 새 주문을 만들어 `orders`에 쌓아요.
- `GET /orders`로 쌓인 주문을 봐요.
- `qty: int = Field(default=1, ge=1, le=10)`으로 빼도 되는 칸과 범위를 정해요.
- 422 본문의 `detail`에서 `type`과 `loc`를 읽고 `missing`, `int_parsing`, `less_than_equal`, `json_invalid`, `model_attributes_type`을 구별해요.
- `/docs`의 요청 본문 칸과 `OrderIn` 스키마가 클래스에서 만들어진다는 것을 확인해요.
- 2강의 `fetch` 코드로 같은 주문을 보내고, 4강의 경로·쿼리와 오늘의 본문을 비교해요.

## 시작하기 전에

- 파이썬 백엔드 4강 끝의 `~/cafe-api`에서 시작해요. `main.py`에 메뉴 네 개, `GET /`, `GET /menus`(쿼리 `maxPrice`), `GET /menus/{menu_id}`가 있어요.
- 파이썬 백엔드 1강의 타입 힌트와 `json.loads`, 2강의 요청 네 칸(시작 줄, 헤더, 빈 줄, 본문)과 curl의 `-X` `-H` `-d` `--json`, 3강의 `uv run fastapi dev`와 `/docs`, 4강의 경로·쿼리 매개변수와 422를 배운 것으로 써요. 클래스와 상속은 파이썬 프로그래밍 13~16강, `res.ok`는 React 14강이에요.
- 새로 설치할 것은 없어요. Pydantic은 3강에서 `uv add "fastapi[standard]"`로 같이 깔렸어요.
- 터미널은 두 개를 써요. 하나는 `~/cafe-api`에서 `uv run fastapi dev`로 서버를 켜 두고, 다른 하나에서 curl을 쳐요.
- Windows는 Git Bash에서 쳐요. PowerShell의 `curl`은 다른 명령이라 `-X` `-d`를 못 알아들어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 본문으로 받나요 | 3~7 | 2강의 주문 요청이 404, 쿼리로 받으면 주소가 기록에 남고 본문 요청은 422, 주소와 본문 비교, 큰 그림 |
| 2 · BaseModel로 본문 받기 | 8~13 | `class OrderIn(BaseModel)`, 칸 이름 `menuId`, `@app.post`와 모델 매개변수, 첫 주문, `order.menuId`, `GET /orders` |
| 3 · 기본값과 Field | 14~17 | `qty: int = 1`, 50잔과 -3잔도 받는 구멍, `Field(default=1, ge=1, le=10)`, 범위 밖의 422 |
| 4 · 422 읽기 | 18~21 | `detail`의 type·loc·msg·input, `int_parsing`과 `json_invalid`, Content-Type 빠짐(415와 422), `"2"`가 2로 바뀌는 것 |
| 5 · /docs에서 본문 보기 | 22~23 | Request body와 예시 값, Schemas의 OrderIn(재구성 그림) |
| 6 · fetch와 앞 강의 비교 | 24~27 | 2강 fetch 코드 그대로, fetch의 422와 `res.ok`, 경로·쿼리·본문 표, 1강 방식의 직접 검사와 비교 |
| 7 · 오류와 함정 | 28~31 | `order["menuId"]`의 500, 저장하면 비는 주문, 없는 메뉴와 품절 라떼도 받는 구멍, 201이 아닌 200 |
| 8 · 실제 상황 | 32~34 | 아메리카노 2잔 주문과 목록, 잔 수 빼고 주문, `--json`으로 여러 주문 |
| 정리 | 35~36 | 막힐 때 보는 표, 언제 쓰나요와 6강 예고 |

## 핵심 개념

### 1 · 왜 주문을 주소가 아니라 본문에 담나요?

4강에서 배운 쿼리로도 주문을 받을 수는 있어요. `def create_order(menuId: int, qty: int = 1):`로 만들면 `curl -X POST "localhost:8000/orders?menuId=1&qty=2"`가 들어와요. 그런데 서버 기록을 보면 주문 내용이 주소째 남아요.

```
INFO:     127.0.0.1:52590 - "POST /orders?menuId=1&qty=2 HTTP/1.1" 200 OK
```

2강처럼 본문에 담아 보낸 요청은 이 서버에서 막혀요. 서버는 쿼리에서 `menuId`를 찾았는데 주문은 본문에 있으니까요.

```
{"detail":[{"type":"missing","loc":["query","menuId"],"msg":"Field required","input":null}]}
```

주소에 담기 어려운 까닭은 세 가지예요. 칸이 늘수록 주소가 길어지고, 주소는 한 줄이라 길이에 한계가 있고, 서버 기록과 방문 기록에 그대로 남아요. 그래서 새로 만들 내용은 요청의 네 칸 중 본문에 담아요. 2강 연습 서버도, 나중에 붙일 React 앱도 본문에 JSON으로 보내요.

```
요청 본문 JSON ──▶ OrderIn이 칸·타입·범위 검사, "2"는 2로 ──▶ create_order(order)
                         │ 막히면 함수 없이 바로 422                │
응답 JSON ◀── orders.append(new) ◀── new = {"id": 1, ...} ◀────────────┘
```

### 2 · 본문은 어떻게 받나요?

```python
from pydantic import BaseModel, Field

orders = []


class OrderIn(BaseModel):
    menuId: int
    qty: int = Field(default=1, ge=1, le=10)
```

`class OrderIn(BaseModel):`은 BaseModel을 물려받은 틀이에요(파이썬 프로그래밍 13~16강의 상속). 안에는 1강의 타입 힌트처럼 `칸 이름: 타입`을 적어요. `__init__`은 적지 않아요.

칸 이름은 왜 `menu_id`가 아니라 `menuId`일까요? 파이썬 이름은 보통 4강의 `menu_id`처럼 밑줄로 짓지만, 본문 칸 이름은 손님과 맞춘 약속이에요. FastAPI는 본문의 이름과 칸 이름을 글자 그대로 맞춰 봐요. 칸만 `menu_id`로 바꾸면 2강의 요청이 이렇게 막혀요.

```
{"detail":[{"type":"missing","loc":["body","menu_id"],"msg":"Field required","input":{"menuId":1,"qty":2}}]}
```

```python
@app.get("/orders")
def read_orders():
    return orders


@app.post("/orders")
def create_order(order: OrderIn):
    new = {
        "id": len(orders) + 1,
        "menuId": order.menuId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
```

FastAPI는 매개변수의 타입을 보고 읽을 곳을 정해요. 주소의 중괄호 이름과 같으면 경로, `int` 같은 값 하나면 쿼리, BaseModel을 물려받은 클래스면 본문이에요. `order`에는 dict가 아니라 OrderIn 객체가 들어와서 칸은 점으로 꺼내요.

### 3 · 빼도 되는 칸과 범위는 어떻게 정하나요?

`qty: int`만 적으면 qty를 뺀 본문은 `missing`으로 막혀요. `qty: int = 1`로 바꾸면 빼도 1잔이에요. 그런데 `int`인지만 보니까 50잔도 -3잔도 그대로 받아요.

```
{"id":2,"menuId":1,"qty":50,"status":"접수"}
{"id":3,"menuId":1,"qty":-3,"status":"접수"}
```

`Field(default=1, ge=1, le=10)`은 기본값 1, 1 이상(greater than or equal), 10 이하(less than or equal)예요. 이제 범위 밖은 함수까지 오지 않아요. 막힌 요청은 리스트에 쌓이지 않으니, 그 뒤에 들어온 주문의 id가 1이에요.

### 4 · 422 본문은 어떻게 읽나요?

```
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "menuId"],
      "msg": "Field required",
      "input": {"qty": 2}
    }
  ]
}
```

`detail`은 막힌 칸마다 하나씩 든 목록이에요. `type`은 이유, `loc`는 어디(첫 칸이 `path`, `query`, `body`), `msg`는 설명, `input`은 받은 값이에요. 2강 연습 서버는 Content-Type이 빠지면 `415`, 숫자 글자 `"2"`는 `400`이었는데, FastAPI는 앞의 것을 422(`model_attributes_type`)로 막고 뒤의 것은 숫자 2로 바꿔서 받아요.

### 5 · /docs는 어떻게 바뀌나요?

`127.0.0.1:8000/docs`의 POST /orders에 Request body(required)와 예시 `{"menuId": 0, "qty": 1}`이 생겨요. 맨 아래 Schemas의 OrderIn은 `/openapi.json`의 이 부분을 그린 거예요. `menuId: int`는 `required`, `ge=1`은 `minimum`, `le=10`은 `maximum`, `default=1`은 `default`가 됐어요.

```
"OrderIn": {
  "properties": {
    "menuId": {"type": "integer", "title": "Menuid"},
    "qty": {"type": "integer", "maximum": 10.0, "minimum": 1.0, "title": "Qty", "default": 1}
  },
  "type": "object",
  "required": ["menuId"],
  "title": "OrderIn"
}
```

### 6 · 경로, 쿼리, 본문은 언제 쓰나요?

| 담는 곳 | 요청에서 | 함수 매개변수 | 막히면 loc | 언제 |
| --- | --- | --- | --- | --- |
| 경로 (4강) | `GET /menus/2` | `menu_id: int` | `["path", "menu_id"]` | 하나를 가리킬 때 |
| 쿼리 (4강) | `/menus?maxPrice=5000` | `maxPrice: int \| None = None` | `["query", "maxPrice"]` | 조건을 붙일 때 |
| 본문 (5강) | `POST /orders` + JSON | `order: OrderIn` | `["body", "menuId"]` | 새로 만들 내용을 보낼 때 |

1강에서 배운 `json.loads`와 `if`만으로 같은 검사를 짜면 함수만 18줄이에요(슬라이드 27쪽, 참고로 읽기만). OrderIn은 세 줄로 같은 본문 여섯 개를 똑같이 가르고, 막힌 이유를 `type`과 `loc`로 알려 줘요.

### 7 · 무엇을 조심하나요?

- `order["menuId"]`처럼 대괄호로 꺼내면 손님은 `500 Internal Server Error`를 받고, 서버 터미널에 `TypeError: 'OrderIn' object is not subscriptable`이 찍혀요. 422는 손님 본문이, 500은 서버 코드가 틀린 거예요.
- `main.py`를 저장하면 fastapi dev가 서버를 다시 켜서 `orders`가 빈 리스트로 돌아가요. PostgreSQL에 저장하는 건 8강이에요.
- OrderIn은 모양만 봐요. 없는 메뉴 99번과 품절인 라떼(2번)도 주문이 받아져요. 거절하는 법은 6강이에요.
- 만들었는데 응답이 `201 Created`가 아니라 `200 OK`이고 `Location` 헤더도 없어요. 6강에서 맞춰요.

## 실습

### 1. main.py에 모델과 두 함수 더하기

`~/cafe-api/main.py`를 VS Code로 열고 세 군데를 고쳐요. 맨 위에 import 한 줄을 더해요.

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field
```

메뉴 리스트 아래에 주문 리스트와 모델을 더해요.

```python
orders = []


class OrderIn(BaseModel):
    menuId: int
    qty: int = Field(default=1, ge=1, le=10)
```

파일 맨 아래에 두 함수를 더해요.

```python
@app.get("/orders")
def read_orders():
    return orders


@app.post("/orders")
def create_order(order: OrderIn):
    new = {
        "id": len(orders) + 1,
        "menuId": order.menuId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
```

### 2. 서버를 켜고 2강의 주문 보내기

서버 터미널에서 켜요(이미 켜 두었다면 저장만 해도 다시 켜져요).

```bash
cd ~/cafe-api
uv run fastapi dev
```

다른 터미널에서 2강의 주문 요청을 보내요.

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"menuId": 1, "qty": 2}' localhost:8000/orders
```

```
HTTP/1.1 200 OK
date: Mon, 21 Dec 2026 06:16:04 GMT
server: uvicorn
content-length: 45
content-type: application/json

{"id":1,"menuId":1,"qty":2,"status":"접수"}
```

서버 터미널에는 한 줄이 찍혀요. `127.0.0.1:` 뒤의 번호(손님 쪽 포트)와 `date`는 화면마다 달라요.

```
INFO:     127.0.0.1:53686 - "POST /orders HTTP/1.1" 200 OK
```

### 3. 주문 목록 보기와 잔 수 빼고 주문하기

```bash
curl localhost:8000/orders
```

```
[{"id":1,"menuId":1,"qty":2,"status":"접수"}]
```

```bash
curl -X POST -H "Content-Type: application/json" -d '{"menuId": 4}' localhost:8000/orders
```

```
{"id":2,"menuId":4,"qty":1,"status":"접수"}
```

앞의 아메리카노 주문에 이어서 보냈으니 id가 2예요. qty를 빼도 기본값 1이 들어가요.

### 4. 범위 밖의 잔 수 보내기

```bash
curl -X POST -H "Content-Type: application/json" -d '{"menuId": 1, "qty": 50}' localhost:8000/orders
```

```
{"detail":[{"type":"less_than_equal","loc":["body","qty"],"msg":"Input should be less than or equal to 10","input":50,"ctx":{"le":10}}]}
```

### 5. --json으로 여러 주문 넣기

2강의 `--json`은 `-X POST`, JSON 헤더 둘, `-d`를 한 번에 적어요. 서버를 새로 켠 뒤 차례로 보내요.

```bash
curl --json '{"menuId": 1, "qty": 2}' localhost:8000/orders
curl --json '{"menuId": 3}' localhost:8000/orders
curl --json '{"menuId": 4, "qty": 3}' localhost:8000/orders
curl localhost:8000/orders
```

```
{"id":1,"menuId":1,"qty":2,"status":"접수"}
{"id":2,"menuId":3,"qty":1,"status":"접수"}
{"id":3,"menuId":4,"qty":3,"status":"접수"}
[{"id":1,"menuId":1,"qty":2,"status":"접수"},{"id":2,"menuId":3,"qty":1,"status":"접수"},{"id":3,"menuId":4,"qty":3,"status":"접수"}]
```

### 변형: 경계값 0과 10

서버를 새로 켜고 `qty` 0을 먼저 보낸 뒤 `qty` 10을 보내 보세요. 몇 번이 막히고, 10은 받아질지 먼저 예상해 보세요.

```bash
curl -X POST -H "Content-Type: application/json" -d '{"menuId": 1, "qty": 0}' localhost:8000/orders
curl -X POST -H "Content-Type: application/json" -d '{"menuId": 1, "qty": 10}' localhost:8000/orders
```

```
{"detail":[{"type":"greater_than_equal","loc":["body","qty"],"msg":"Input should be greater than or equal to 1","input":0,"ctx":{"ge":1}}]}
{"id":1,"menuId":1,"qty":10,"status":"접수"}
```

`ge`와 `le`는 경계값을 포함해요. 0은 1보다 작아서 막히고, 10은 10 이하라서 받아져요. 0이 막혀 함수가 불리지 않았으니 10잔 주문의 id는 1이에요. 슬라이드 17쪽처럼 다른 주문을 먼저 넣었다면 id가 그만큼 커져요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run fastapi dev` | 서버 켜기(저장하면 다시 켜짐, 끄기는 `Ctrl+C`) |
| `from pydantic import BaseModel, Field` | 모델과 칸 설정 불러오기 |
| `class OrderIn(BaseModel):` | 본문 모양을 적을 모델 만들기 |
| `qty: int = Field(default=1, ge=1, le=10)` | 기본값 1, 1 이상 10 이하 |
| `@app.post("/orders")` | POST 요청을 받는 함수 |
| `def create_order(order: OrderIn):` | 본문을 OrderIn 객체로 받기 |
| `order.menuId` | 객체의 칸 꺼내기 |
| `orders.append(new)` | 새 주문을 리스트에 쌓기 |
| `curl -X POST -H "Content-Type: application/json" -d '{"menuId": 1, "qty": 2}' localhost:8000/orders` | 본문을 담아 주문 보내기 |
| `curl --json '{"menuId": 3}' localhost:8000/orders` | 같은 주문을 짧게 보내기 |
| `curl localhost:8000/orders` | 쌓인 주문 보기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `404 Not Found`, `{"detail":"Not Found"}` | `POST /orders` 함수가 없어요 | `@app.post("/orders")`를 더하고 저장해요 |
| `"loc":["query","menuId"]`, `"Field required"` | 매개변수를 모델이 아니라 `menuId: int`로 적어서 쿼리에서 찾아요 | `def create_order(order: OrderIn):`로 받아요 |
| `"type":"missing","loc":["body","menuId"]` | 본문에 `menuId`가 없어요 | `{"menuId": 1, "qty": 2}`처럼 넣어요 |
| `"loc":["body","menu_id"]`, `"Field required"` | 모델 칸 이름이 JSON 이름과 달라요 | 칸 이름을 `menuId`로 맞춰요 |
| `"type":"int_parsing"`, `unable to parse string as an integer` | 숫자 칸에 `"두 잔"` 같은 글자를 보냈어요 | 따옴표 없는 숫자로 보내요 |
| `"type":"int_from_float"`, `got a number with a fractional part` | `qty`에 `2.5`를 보냈어요 | 정수로 보내요 |
| `"type":"less_than_equal"` / `"greater_than_equal"` | `qty`가 1~10 밖이에요 | 범위 안으로 보내요 |
| `"type":"json_invalid"`, `Expecting property name enclosed in double quotes` | 본문을 작은따옴표로 적었어요 | 안은 큰따옴표, 바깥은 작은따옴표로 감싸요 |
| `"type":"model_attributes_type"`, `Input should be a valid dictionary or object to extract fields from` | `-H "Content-Type: application/json"`을 빠뜨렸어요 | 헤더를 붙이거나 `--json`을 써요 |
| `"loc":["body"],"msg":"Field required","input":null` | `-d` 없이 본문을 안 보냈어요 | 본문을 담아 보내요 |
| `500 Internal Server Error`, 서버에 `TypeError: 'OrderIn' object is not subscriptable` | `order["menuId"]`처럼 대괄호로 꺼냈어요 | `order.menuId`로 꺼내요 |
| `GET /orders`가 `[]` | `main.py`를 저장하거나 `Ctrl+C`로 서버가 다시 켜졌어요 | 메모리에만 있어서 그래요. 8강에서 PostgreSQL에 저장해요 |
| 오류 없이 모르는 칸(`"memo"`)이 사라져요 | 모델에 없는 칸은 버려요 | 받을 칸이면 모델에 더해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json                 슬라이드 순서와 파트 구분
  *.html                    한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py                   cafe-api를 임시 폴더에 만들고 장면마다 main.py를 바꿔 서버를 켜고 curl, node를 실제로 실행해 out/res.json에 모아요
  gen.py                    장 생성(base.py, slides.py, slides2.py를 읽어요)
  out/res.json              실제 출력
fastapi-body-slides.html    배포용 HTML
fastapi-body-slides.pdf     슬라이드 PDF
```

시작 코드는 4강 끝 코드, 끝 코드는 5강 끝 코드의 `main.py`예요. `demo.py`는 중간 단계(쿼리로 받는 코드, `qty: int`, `qty: int = 1`, `order["menuId"]`, `menu_id` 칸)를 5강 끝 코드에서 글자를 바꿔 만들고, 마지막에 끝 코드가 5강 끝 코드와 글자 하나까지 같은지 확인해요. 정답 저장소 위치는 `CAFE_REF` 환경 변수로 바꿀 수 있어요.

출력은 uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, curl 8.5.0으로 2026-12-21에 실제로 실행했어요. 경로는 `/Users/haneul/cafe-api`로 맞췄어요. fetch는 Node v22.24.0과 Prettier 3.8.1로 실행했어요(수업 기준은 Node 26이고 fetch 결과는 같아요). 2강 연습 서버와 비교한 화면(415, 400, 201)은 2강 `tools/out/res.json`의 실제 출력을 옮겼어요. 저장으로 서버가 다시 켜지는 장면은 스크립트가 같은 내용으로 `main.py`를 다시 써서 재현했어요. 제작 환경에서는 8000번 포트를 다른 작업과 같이 써서 서버를 켜는 단계를 `flock /tmp/cafe-8000.lock`으로 감쌌어요. 다시 찍기 전에 8000번을 쓰는 서버를 모두 꺼 둬요.

재구성 그림: 22쪽 `/docs`(Swagger UI)는 브라우저로 찍지 않고 실제 서버의 `openapi.json`(OAS 3.1.0, 경로와 요약)으로 모양을 다시 그렸어요. 예시 값 `{"menuId": 0, "qty": 1}`은 Swagger UI가 스키마에서 예시를 만드는 규칙(정수는 0, 기본값이 있으면 기본값)을 따라 적었어요. 23쪽 오른쪽 JSON은 실제 `openapi.json`의 `components.schemas.OrderIn`이고 짧은 칸은 한 줄로 모았어요. 터미널과 편집기 창은 그림으로 그렸어요.

Mac에서 남은 일: 이 환경에는 브라우저가 없어서 `build_player.js`, `export.js`, `check.js`, `boxcheck.js`, `playshots.js`, 표지와 파트 촬영을 실행하지 않았어요. 레이아웃은 글자 폭 계산으로만 검산했어요. Mac에서 아래 명령으로 HTML과 PDF를 만들고 모든 장을 원본 크기로 봐야 해요. 22쪽은 실제 Swagger UI 화면과 대조해 보면 좋아요.

```bash
python3 tools/demo.py setup
flock /tmp/cafe-8000.lock python3 tools/demo.py run   # flock이 없는 Mac에서는 python3 tools/demo.py run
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

[← 이전: 파이썬 백엔드 4강 · 경로와 쿼리 매개변수](../132-fastapi-params) · [커리큘럼](../README.md) · [다음: 파이썬 백엔드 6강 · 응답 모델과 상태 코드 →](../134-fastapi-errors)

<!-- /curriculum:nav -->
