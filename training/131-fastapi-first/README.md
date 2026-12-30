# FastAPI 3강 · 첫 FastAPI 서버

> React 13강의 `http.server`에 주문을 보내면 `501 Unsupported method`로 막히고, 2강의 연습 서버는 주문을 받지만 191줄 코드를 읽은 적이 없어요. 이번 챕터는 같은 일을 하는 서버를 FastAPI로 직접 만들어요. `uv init --no-package shop-api`로 프로젝트를 만들고 `uv add "fastapi[standard]"`로 설치한 뒤, `main.py` 20줄에 `app = FastAPI()`, `@app.get("/products")`, `return products`를 써요. `uv run fastapi dev`로 켜서 curl, 서버 터미널, `/docs`로 응답을 확인하고, 저장하면 서버가 스스로 다시 켜지는 것까지 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/131-fastapi-first/fastapi-first-slides.html) · [PDF 받기](https://axroadmap.com/decks/131-fastapi-first/fastapi-first-slides.pdf) | [FastAPI 2강 · HTTP와 REST 기초](../130-http-rest) | [FastAPI 4강 · 경로와 쿼리 매개변수](../132-fastapi-params) |

<!-- /curriculum:top -->

## 학습 목표

- 파일을 내주는 서버(`http.server`, nginx)와 함수가 답을 만드는 API 서버가 어떻게 다른지 말할 수 있어요.
- `uv init --no-package shop-api`와 `uv add "fastapi[standard]"`로 프로젝트를 만들고, zsh에서 큰따옴표가 왜 필요한지 설명해요.
- `from fastapi import FastAPI`, `app = FastAPI()`, `@app.get("/")`, `def`, `return`이 각각 무슨 일을 하는지 한 줄씩 읽어요.
- `uv run fastapi dev`로 서버를 켜고, 출력에서 앱을 찾은 줄, 서버 주소, 문서 주소, 지켜보기 줄을 찾아요. `Ctrl+C`로 꺼요.
- 함수가 돌려준 딕셔너리와 리스트가 JSON 본문이 된다는 것을 `curl -i`로 확인해요(`True`는 `true`, `None`은 `null`).
- 서버 터미널의 줄 하나에서 보낸 곳, 요청 첫 줄, 상태 코드를 읽고, 만들지 않은 주소의 404와 다른 메서드의 405를 구별해요.
- `main.py`를 저장하면 서버가 스스로 다시 켜진다는 것을 로그와 curl 결과로 확인해요.
- `/docs`와 `/openapi.json`이 우리 코드에서 저절로 만들어진다는 것을 알아요.

## 시작하기 전에

- FastAPI 1강(`uv init --no-package`, `~/shop-orders`, `json.dumps`), 2강(curl `-i` `-v`, 요청과 응답의 네 칸, 상태 코드, 연습 서버 `shop_server.py`)을 배운 것으로 써요.
- 터미널과 Git 10강의 uv, 파이썬 프로그래밍 4강의 딕셔너리 리스트, 8강의 `return`과 `None`, 13강의 클래스로 객체 만들기, 16강의 `@property`, 17강의 `from 모듈 import 이름`을 이어서 써요.
- React 13강의 `~/cafe-server`와 `uv run python -m http.server 8000`, 자바스크립트 7강의 JSON, Docker와 데이터베이스 3강의 웹 서버와 앱 서버(nginx)를 비교에 써요.
- 시작 코드는 없어요. 홈 폴더에서 새 프로젝트 `~/shop-api`를 만들어요. 이 폴더를 이번 과목 13강까지 계속 키워요.
- 터미널은 두 개를 써요. 하나는 서버를 켜 두고, 다른 하나에서 고객 역할로 curl을 쳐요. React 13강의 `http.server`나 2강의 연습 서버가 켜져 있으면 먼저 `Ctrl+C`로 꺼요. 같은 8000번이라, Mac에서는 오류 없이 같이 켜져서 엉뚱한 서버가 답할 수 있어요.
- Windows는 Git Bash에서 쳐요. PowerShell의 `curl`은 다른 명령이라 옵션이 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 API 서버인가요 | 3~6 | React 13강의 서버에 주문을 보내면 501, 연습 서버 191줄과 main.py 20줄, 큰 그림, 이번 과목의 API 표 |
| 2 · 프로젝트 만들기 | 7~10 | `uv init --no-package shop-api`, zsh와 대괄호, `uv add "fastapi[standard]"`로 들어온 것, pyproject.toml과 uv.lock |
| 3 · 가장 작은 서버 | 11~15 | `FastAPI()`와 `app`, `@app.get("/")`, `uv run fastapi dev` 출력 읽기, 첫 curl과 서버 로그, `Ctrl+C` |
| 4 · 상품 주소 더하기 | 16~17 | 상품 리스트, `GET /products`와 JSON으로 바뀌는 값 |
| 5 · curl로 응답 읽기 | 18~22 | `curl -i`의 네 칸, 서버 로그 한 줄, 404와 `detail`, 405와 `allow`, 저장하면 다시 켜지는 서버 |
| 6 · /docs와 openapi.json | 23~25 | Swagger UI, `/openapi.json`, Try it out과 Execute |
| 7 · 앞 강의와 비교 | 26~27 | http.server, 연습 서버, FastAPI 비교, 웹 서버와 앱 서버 |
| 8 · 자주 나는 오류 | 28~32 | Failed to connect, Address already in use, 파일을 못 찾는 fastapi dev, `null` 본문, 문법 오류 |
| 9 · 실제 상황 | 33~35 | 2강의 curl을 그대로 보내기, 볼펜 품절 풀기, 9강 예고 |
| 정리 | 36~38 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant C as 고객<br/>curl, 브라우저<br/>(9강부터 React와 Next.js)
    participant U as uvicorn<br/>8000번에서 받기
    participant A as FastAPI app<br/>경로와 메서드로 함수 고르기
    participant F as read_products()
    C->>U: GET /products
    U->>A: 요청 넘기기
    A->>F: 함수 부르기
    F-->>A: return products (리스트)
    A-->>C: 200 + JSON 배열
```

### 1파트 · 파이썬 서버가 이미 있는데 왜 또 만드나요?

React 13강의 `uv run python -m http.server 8000`은 폴더에 있는 파일을 찾아 그대로 내주는 서버예요. 그래서 상품 파일은 주지만, 주문을 POST로 보내면 `501 Unsupported method ('POST')`가 와요. 받은 내용을 보고 답을 만드는 일은 할 줄 몰라요.

2강의 연습 서버 `shop_server.py`는 주문을 받아요. 하지만 주소 나누기, 본문 읽기, 헤더 붙이기를 표준 라이브러리로 하나하나 짠 191줄이고, 수업에서는 받아서 켜기만 했어요. FastAPI로 같은 상품을 내주는 `main.py`는 20줄이에요. 주소를 나누고 JSON으로 바꾸는 일은 FastAPI가 맡고, 우리는 어느 주소에 무엇을 돌려줄지만 적어요.

API 서버는 2강에서 말한 대로 정해 둔 주소에 약속한 모양으로 답하는 서버예요. 이번 과목은 아래 표를 한 줄씩 채워요.

| 주소 | 답 | 언제 |
| --- | --- | --- |
| `GET /`, `GET /products` | 인사말, 상품 네 개 | 3강 · 오늘 |
| `GET /products/{product_id}`, `GET /products?maxPrice=5000` | 상품 하나, 가격으로 거른 상품 | 4강 |
| `POST /orders` | 주문 받기 | 5강 |
| 오류일 때 | 404, 201 같은 알맞은 번호 | 6강 |
| `POST`·`PUT`·`DELETE /products` | 상품 더하고 고치고 지우기 | 7강 |
| 그대로 | PostgreSQL에 저장, React와 Next.js에서 부르기 | 8강, 9강 |

### 2파트 · 왜 `fastapi[standard]`를 큰따옴표로 감싸나요?

대괄호 안의 `standard`는 같이 설치할 묶음 이름이에요. 이 묶음에 서버 프로그램 uvicorn, `fastapi dev` 명령(fastapi-cli), 저장을 지켜보는 watchfiles가 들어 있어요. Mac의 zsh는 대괄호를 파일 이름 패턴으로 읽어서, 따옴표 없이 치면 `zsh: no matches found: fastapi[standard]`가 나고 uv는 실행되지도 않아요. 2강에서 `?`가 든 주소를 큰따옴표로 감싼 것과 같은 이유예요.

`uv add`는 패키지 59개를 설치하고 `pyproject.toml`에 `"fastapi[standard]>=0.168.3"` 한 줄을 적어요. 정확한 버전은 `uv.lock`에 남아요. `pyproject.toml`, `uv.lock`, `.python-version`은 Git에 올리고 `.venv`는 올리지 않아요.

### 3파트 · `@app.get("/")` 한 줄은 무슨 일을 하나요?

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}
```

- `from fastapi import FastAPI`는 설치한 패키지에서 `FastAPI`를 가져와요(파이썬 프로그래밍 17강).
- `app = FastAPI()`는 앱 하나를 만들어요. 파이썬 프로그래밍 13강에서 틀로 붕어빵을 찍은 모양이고, 이 `app`이 서버 전체예요.
- `@app.get("/")`는 `GET /`가 오면 바로 아래 함수를 부르라고 `app`에 적어 두는 표시예요. `@`로 시작하는 이 줄을 데코레이터라고 불러요. 안에서 어떻게 동작하는지는 이 과목에서 다루지 않아요.
- `home()`이 return한 딕셔너리가 응답 본문이 돼요.

`uv run fastapi dev`는 `main.py`에서 `app`을 찾아(`Using import string: main:app`) `http://127.0.0.1:8000`에서 켜요. `Documentation at`은 6파트의 문서 주소, `Will watch for changes`는 저장하면 다시 켜겠다는 뜻, `Application startup complete.`는 요청을 받을 준비가 끝났다는 뜻이에요. 서버 터미널은 요청을 기다리느라 다른 명령을 받지 않으니, 고객 역할은 터미널을 하나 더 열어서 해요. 끌 때는 서버 터미널에서 `Ctrl+C`예요(Mac도 control).

### 4파트 · 함수가 돌려준 파이썬 값은 어떻게 JSON이 되나요?

딕셔너리는 JSON 객체, 리스트는 배열, `True`와 `False`는 `true`와 `false`, `None`은 `null`이 돼요. `read_products()`가 `return products`를 하면 FastAPI가 리스트를 JSON 배열로 바꿔 보내요. FastAPI 1강에서 `json.dumps`로 직접 하던 일이에요. 띄어쓰기 없이 한 줄로 붙여 보내서, 터미널에서는 긴 줄이 접혀 보여요. 상품 네 개는 2강 연습 서버와 같은 `id`, `name`, `price`, `soldOut`이에요.

### 5파트 · curl 결과와 서버 터미널은 어떻게 읽나요?

`curl -i`로 보면 2강의 네 칸(상태 줄, 헤더, 빈 줄, 본문)이 그대로예요. `server: uvicorn`은 요청을 받은 프로그램, `content-type: application/json`은 본문이 JSON이라는 뜻이에요. uvicorn은 헤더 이름을 소문자로 보내요. 헤더 이름은 대소문자를 가리지 않아요.

서버 터미널의 줄 `▕  127.0.0.1:40300 - "GET / HTTP/1.1" 200`은 앞에서부터 기록 등급(막대 색: 청록 INFO, 노랑 WARNING, 빨강 ERROR), 보낸 곳과 그쪽 포트, 받은 요청의 첫 줄, 상태 코드예요.

| 보낸 요청 | 상태 | 본문 | 왜 |
| --- | --- | --- | --- |
| `curl -i localhost:8000/products/2` | 404 | `{"detail":"Not Found"}` | 그 주소에 함수를 달지 않았어요(4강) |
| `curl -i -X POST localhost:8000/products` | 405, `allow: GET` | `{"detail":"Method Not Allowed"}` | 주소는 있는데 `GET`만 달았어요 |

2강 연습 서버는 오류 이유를 `error`에, FastAPI는 `detail`에 담아요. 서버를 켜 둔 채로 `main.py`를 저장하면 노란 막대의 `WatchFiles detected changes in 'main.py'. Reloading...` 줄이 찍히고 앱이 새 코드로 다시 켜져요. 끄고 다시 켤 필요가 없어요.

### 6파트 · `/docs`는 누가 만드나요?

브라우저에서 `http://127.0.0.1:8000/docs`를 열면 Swagger UI가 우리 주소 두 개를 `GET /`(Home), `GET /products`(Read Products)로 보여 줘요. 설명 글자는 함수 이름에서 왔어요. 이 화면은 `/openapi.json`이라는 JSON을 읽어 그려요. 그 JSON은 FastAPI가 우리 코드의 주소, 메서드, 함수 이름을 모아 만들어요. 주소를 하나 더 달면 둘 다 저절로 늘어요. Try it out과 Execute를 누르면 브라우저가 진짜 요청을 보내고, 서버 터미널에도 같은 줄이 찍혀요.

### 7파트 · nginx, http.server, 연습 서버와 무엇이 다른가요?

같은 `POST /orders`를 보내면 React 13강의 `http.server`는 501, 2강 연습 서버는 201, 오늘 서버는 아직 함수가 없어서 404예요. `server` 헤더도 `SimpleHTTP Python/3.15.3`, `BaseHTTP Python/3.15.3`, `uvicorn`으로 달라요.

Docker와 데이터베이스 3강의 말로 하면 nginx와 `http.server`는 있는 파일을 주는 웹 서버, FastAPI는 요청마다 코드를 실행해 답을 만드는 앱 서버예요. 실제 서비스에서는 nginx를 앞에 두고 `/api` 같은 주소를 뒤의 FastAPI에 넘겨요. 배포는 이 과목에서 다루지 않아요.

### 8파트 · 서버가 답을 안 하면 어디부터 보나요?

상태 코드가 없으면(`curl: (7)`) 요청이 서버까지 가지 못한 거예요. 서버 터미널이 켜져 있는지부터 봐요. 상태 코드가 있으면 서버는 동작한 거라서, 404면 주소, 405면 메서드, 200인데 `null`이면 `return` 줄을 봐요. 저장한 뒤 curl이 멈춰 있으면 서버 터미널 맨 아래의 `SyntaxError`와 줄 번호를 봐요.

### 9파트 · 2강의 요청을 그대로 보내면 어떻게 되나요?

상품 목록과 `/products`의 405는 연습 서버와 같은 답이에요. `?maxPrice=5000`을 붙이면 오류 없이 네 개가 다 와요. FastAPI는 함수가 받겠다고 적지 않은 쿼리를 그냥 지나쳐요. `/products/2`와 `POST /orders`는 404예요. 4강과 5강에서 이 줄을 채우면 연습 서버와 같은 답이 와요.

## 실습

수정할 파일은 `~/shop-api/main.py` 하나예요. 터미널 1은 서버, 터미널 2는 고객이에요.

### 1. 프로젝트 만들고 설치하기 (터미널 1)

```bash
cd ~
uv init --no-package shop-api
cd shop-api
uv add "fastapi[standard]"
```

```
Initialized project `shop-api` at `/Users/haneul/shop-api`
```

```
Using CPython 3.15.3
Creating virtual environment at: .venv
Resolved 62 packages in 395ms
Installed 59 packages in 18ms
 + agent-detector==2.0.0
 ...
 + fastapi==0.168.3
 + fastapi-cli==0.0.34
 ...
 + uvicorn==0.58.0
 ...
```

설치 목록은 59줄이라 가운데를 줄였어요. 이 출력은 받아 둔 캐시가 있을 때라서 빨리 끝났어요. 처음 설치할 때는 내려받는 시간이 더 걸려요.

### 2. 가장 작은 서버 켜기

`main.py`의 내용을 모두 지우고 아래 8줄을 써요.

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}
```

```bash
uv run fastapi dev
```

```
 ⚡️ Starting FastAPI in development mode

 🐍 Using import string: main:app (auto-discovered, use --verbose to learn more)

 💡 You can configure an entrypoint in pyproject.toml for this app with:

    [tool.fastapi]
    entrypoint = "main:app"

 🌐 Server started at http://127.0.0.1:8000
    Documentation at http://127.0.0.1:8000/docs

  Logs:

 ▕  Will watch for changes in these directories: ['/Users/haneul/shop-api']
 ▕  Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
 ▕  Started reloader process [21789] using WatchFiles
 ▕  Started server process [21791]
 ▕  Waiting for application startup.
 ▕  Application startup complete.
```

터미널 2를 열어 요청을 보내요.

```bash
curl localhost:8000/
```

```
{"message":"우리 문구 API예요"}
```

Mac에서는 본문 끝에 색이 뒤집힌 `%`가 하나 붙어 보여요. FastAPI는 본문 끝에 줄바꿈을 넣지 않고, zsh는 줄바꿈 없이 끝난 출력 뒤에 이 표시를 붙여요. 응답에 든 글자가 아니에요.

터미널 1에는 이 줄이 쌓여요.

```
 ▕  127.0.0.1:40300 - "GET / HTTP/1.1" 200
```

### 3. 상품 주소 더하기

서버를 켜 둔 채로 `main.py`를 아래처럼 고치고 저장해요. 이 20줄이 오늘의 끝 코드예요.

```python
from fastapi import FastAPI

app = FastAPI()

products = [
    {"id": 1, "name": "스프링노트", "price": 4500, "soldOut": False},
    {"id": 2, "name": "볼펜", "price": 5000, "soldOut": True},
    {"id": 3, "name": "필통", "price": 5500, "soldOut": False},
    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},
]


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}


@app.get("/products")
def read_products():
    return products
```

```bash
curl -i localhost:8000/products
```

```
HTTP/1.1 200 OK
date: Mon, 21 Dec 2026 06:27:08 GMT
server: uvicorn
content-length: 225
content-type: application/json

[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},{"id":2,"name":"볼펜","price":5000,"soldOut":true},{"id":3,"name":"필통","price":5500,"soldOut":false},{"id":4,"name":"가위","price":4800,"soldOut":false}]
```

`date`는 보낸 시각이라 화면마다 달라요. 만들지 않은 주소와 다른 메서드도 보내 봐요.

```bash
curl -i localhost:8000/products/2
```

```
HTTP/1.1 404 Not Found
date: Mon, 21 Dec 2026 06:27:09 GMT
server: uvicorn
content-length: 22
content-type: application/json

{"detail":"Not Found"}
```

`curl -i -X POST localhost:8000/products`는 `405 Method Not Allowed`와 `allow: GET` 헤더, `{"detail":"Method Not Allowed"}`가 와요.

브라우저로 `http://127.0.0.1:8000/docs`를 열어 `GET /products`를 펼치고 Try it out, Execute를 눌러 봐요.

### 4. 변형: 저장하면 다시 켜지는 서버

`products`의 가위 줄 아래에 한 줄을 더하고 저장해요.

```python
    {"id": 5, "name": "지우개", "price": 5200, "soldOut": False},
```

터미널 1에 노란 막대 줄과 다시 켜는 줄이 찍혀요.

```
 ▕  WatchFiles detected changes in 'main.py'. Reloading...

 ▕  Shutting down
 ▕  Waiting for application shutdown.
 ▕  Application shutdown complete.
 ▕  Finished server process [21799]
 ▕  Started server process [21827]
 ▕  Waiting for application startup.
 ▕  Application startup complete.
```

```bash
curl localhost:8000/products
```

```
[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},{"id":2,"name":"볼펜","price":5000,"soldOut":true},{"id":3,"name":"필통","price":5500,"soldOut":false},{"id":4,"name":"가위","price":4800,"soldOut":false},{"id":5,"name":"지우개","price":5200,"soldOut":false}]
```

확인했으면 지우개 줄을 지우고 저장해서 3번의 20줄로 되돌려요. 4강은 상품 네 개에서 시작해요. 다 했으면 터미널 1에서 `Ctrl+C`로 서버를 꺼요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv init --no-package shop-api` | `main.py` 하나로 시작하는 프로젝트 만들기 |
| `uv add "fastapi[standard]"` | FastAPI와 서버 프로그램, `fastapi dev` 명령 설치 |
| `uv run fastapi dev` | `main.py`의 `app`을 8000번에서 켜기(저장하면 다시 켜져요) |
| `uv run fastapi dev server.py` | 다른 이름의 파일에서 앱 켜기 |
| `curl localhost:8000/products` | 본문만 보기 |
| `curl -i localhost:8000/products` | 상태 줄과 헤더까지 보기 |
| `curl localhost:8000/openapi.json` | FastAPI가 만든 API 설명 JSON 보기 |
| `wc -l main.py` | 파일의 줄 수 세기 |
| `@app.get("/products")` | `GET /products`가 오면 아래 함수 부르기 |
| `return products` | 돌려준 값이 JSON 응답 본문이 돼요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `zsh: no matches found: fastapi[standard]` | zsh가 대괄호를 파일 이름 패턴으로 읽어요 | `uv add "fastapi[standard]"`처럼 큰따옴표로 감싸요 |
| `curl: (7) Failed to connect to localhost port 8000 after 0 ms: Couldn't connect to server` | 서버가 꺼져 있어요 | 터미널 1에서 `uv run fastapi dev`를 치고 `Application startup complete.`를 본 뒤 보내요 |
| `[Errno 98] Address already in use` (Mac은 `[Errno 48]`) | 다른 터미널에서 `fastapi dev`를 이미 켰어요 | 먼저 켠 터미널에서 `Ctrl+C`로 끄고 다시 켜요 |
| 오류 없이 켰는데 `curl -i localhost:8000/products`가 `404 File not found`이고 `Server: SimpleHTTP`예요 | React 13강의 `http.server`가 같이 켜져 있어요(Mac) | `http.server`를 켠 터미널에서 `Ctrl+C`로 꺼요. `server: uvicorn`이 나오면 우리 서버예요 |
| `Could not find a default file to run, please provide an explicit path` | 폴더에 `main.py`(또는 `app.py`, `api.py`)가 없어요 | 파일 이름을 `main.py`로 두거나 `uv run fastapi dev 파일이름.py`로 켜요 |
| `{"detail":"Not Found"}` (404) | 함수를 달지 않은 주소예요 | `@app.get`의 주소와 curl의 주소를 한 글자씩 비교해요 |
| `{"detail":"Method Not Allowed"}` (405) | 그 주소에 없는 메서드예요 | 응답의 `allow` 헤더를 봐요 |
| curl 본문 끝에 `%`가 붙어 보여요(Mac) | 본문이 줄바꿈 없이 끝나서 zsh가 붙인 표시예요 | 고칠 것이 없어요. 응답에 든 글자가 아니에요 |
| 200인데 본문이 `null` | 함수에 `return`이 없어서 `None`이 갔어요 | `return products`처럼 돌려줄 값을 적어요 |
| `SyntaxError: expected ':'`, curl이 답 없이 멈춰요 | 문법 오류로 앱이 다시 뜨지 못했어요 | 서버 터미널 맨 아래 줄과 줄 번호를 보고 고친 뒤 저장해요. curl은 `Ctrl+C`로 멈춰요 |

고친 뒤에는 같은 curl을 다시 보내 상품 네 개가 오는지 봐요.

## 강사용

<details>
<summary>파일 구조, 다시 만드는 법, 쓴 버전</summary>

3~9강(131~137)의 예제 코드는 강의마다 앞 강의 끝 코드에서 시작해요. 강의별 끝 코드는 `tools/shop-api-steps/s131`~`s137`에 있고, 각 강의의 `tools/demo.py`는 이것을 태그로 단 git 저장소를 읽어요. `bash tools/shop-api-steps/make_repo.sh ~/w/shop-api`로 만든 뒤 demo.py가 읽는 환경 변수(이 강의는 `SHOP_API_REPO`)에 그 경로를 넣어요.

```
slides/
  deck.json           슬라이드 순서와 파트 구분 (38장)
  *.html              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py             모든 장면을 실제로 실행해 out/res.json에 모아요
  out/res.json        실제 출력
  gen.py              장 생성과 배치 검사(base.py, slides.py, slides2.py를 읽어요)
fastapi-first-slides.html  배포용 HTML
fastapi-first-slides.pdf   슬라이드 PDF
```

출력은 `tools/demo.py`가 가상 터미널(100칸, 색 켬)에서 실제로 실행해서 모아요. uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, fastapi-cli 0.0.34, Uvicorn 0.58.0, Starlette 1.11.2, Pydantic 2.14.4, curl 8.5.0, zsh 5.9예요. 홈 폴더는 같은 길이의 임시 경로에서 실행하고 `/Users/haneul`로 바꿔 적었어요. 끝 코드는 3강 끝 코드(`main.py`, `pyproject.toml`, `.python-version`)과 글자까지 같은지 스크립트가 확인해요. 8000번은 다른 강의 스크립트와 같이 쓰니 락으로 감싸서 돌려요.

```bash
flock /tmp/cafe-8000.lock python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-first-slides.html
node ../tools/export.js slides fastapi-first-slides.pdf
```

- fastapi-cli 0.0.34의 `fastapi dev`는 로그 앞에 `INFO:` 글자 대신 색 막대(`▕`, 청록 INFO, 노랑 WARNING, 빨강 ERROR)를 찍어요. 슬라이드의 막대 색은 실제 출력의 색 코드에서 가져왔어요.
- `[Errno 98] Address already in use`는 Linux 번호예요. Mac에서는 `[Errno 48]`로 나와요.
- 3쪽의 501 응답 아래 HTML 18줄, `uv add`의 설치 목록(59줄 중 6줄만), `fastapi dev` 출력의 빈 줄, 문법 오류 Traceback의 가운데 줄은 줄였고, 줄인 곳마다 장에 적었어요.
- 연습 서버 출력은 2강의 `shop_server.py`를 이번에 같은 방법으로 켜서 받았어요.
- 문법 오류 장의 curl은 4초 기다린 뒤 `Ctrl+C`로 멈췄어요. `curl -m 5`로 보내면 `curl: (28) Operation timed out after 5002 milliseconds with 0 bytes received`가 나와요(노트에 적었어요).
- 재구성 그림: 23쪽 `/docs`, 25쪽 Try it out(실제 `/openapi.json`, curl로 받은 본문과 헤더, 서버 로그로 다시 그렸어요. 주소 목록과 Curl 칸은 Mac 브라우저의 실제 `/docs`와 맞춰 봤어요), 27쪽 웹 서버와 앱 서버 그림, 35쪽 9강 예고 그림(실행 결과 아님).
- Mac에서 2강 연습 서버나 `http.server`를 켜 둔 채 `fastapi dev`를 켜면 `[Errno 48]` 없이 같이 켜져요. 앞의 둘은 모든 주소에서, uvicorn은 `127.0.0.1`에서만 기다려서예요. `http.server`는 IPv6 주소에서도 기다려서 `curl localhost`에 먼저 답했고, 연습 서버일 때는 uvicorn이 답했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 2강 · HTTP와 REST 기초](../130-http-rest) · [커리큘럼](../README.md) · [다음: FastAPI 4강 · 경로와 쿼리 매개변수 →](../132-fastapi-params)

<!-- /curriculum:nav -->
