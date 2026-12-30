# FastAPI 3강 · 첫 FastAPI 서버

> `main.py` 20줄로 상품 네 개를 JSON으로 보내는 서버를 완성해요. uv로 `shop-api` 프로젝트를 만들어 FastAPI를 설치하고, 주소마다 실행할 함수를 적은 뒤 `uv run fastapi dev`로 실행해요. 응답은 curl과 서버 로그로 확인하고, FastAPI가 코드를 읽어 만든 API 문서는 브라우저에서 열어요. 4강부터는 이 코드에 상품 조회와 주문 받기를 추가해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/131-fastapi-first/fastapi-first-slides.html) · [PDF 받기](https://axroadmap.com/decks/131-fastapi-first/fastapi-first-slides.pdf) | [FastAPI 2강 · HTTP와 REST 기초](../130-http-rest) | [FastAPI 4강 · 경로와 쿼리 매개변수](../132-fastapi-params) |

<!-- /curriculum:top -->

## 학습 목표

- 파일을 보내는 웹 서버와 코드를 실행해 응답을 만드는 앱 서버의 차이를 설명해요.
- `uv init --no-package`와 `uv add "fastapi[standard]"`로 프로젝트를 만들고, zsh에서 큰따옴표가 필요한 이유를 알아요.
- `app = FastAPI()`와 `@app.get("/products")`로 주소와 함수를 연결하고, 함수가 반환한 값을 JSON으로 받아요.
- `uv run fastapi dev`로 서버를 실행하고, 출력에서 앱 이름, 서버 주소, 문서 주소를 찾아요.
- `curl -i`와 서버 로그에서 상태 코드를 읽고 404와 405를 구분해요.
- `main.py`를 저장한 뒤 앱이 다시 시작되는 것을 확인하고, `/docs`에서 API 목록을 보고 요청을 보내요.

## 시작하기 전에

- FastAPI 1강의 `uv init --no-package`와 `json.dumps`, 2강의 `curl -i`, 상태 코드, 연습 서버 `shop_server.py`를 다시 써요.
- 터미널과 Git 10강의 uv, 파이썬 프로그래밍 4강의 딕셔너리 리스트, 8강의 `return`과 `None`, 13강의 객체 만들기, 17강의 `from 모듈 import 이름`을 알고 있어야 해요.
- 오늘 만드는 서버를 React 13강의 파이썬 서버(`uv run python -m http.server 8000`), Docker와 데이터베이스 3강의 nginx와 비교해요. 3쪽의 상품 목록은 2강 실습 1번에서 `~/cafe-server/api`에 받은 `products.json`이에요.
- 시작 파일은 없어요. 홈 폴더에 새 프로젝트 `~/shop-api`를 만들고, 다음 강의에서도 이 폴더를 이어서 써요. 터미널은 서버용과 요청용으로 두 개를 열어요.
- React 13강의 파이썬 서버나 2강의 연습 서버가 켜져 있으면 `Ctrl+C`로 먼저 꺼요. 세 서버가 모두 8000번 포트를 쓰는데, Mac에서는 오류 없이 함께 실행돼서 다른 서버의 응답을 받을 수 있어요.
- Windows에서는 Git Bash를 써요. PowerShell에서 `curl`은 다른 명령이라 옵션이 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · API 서버가 필요한 이유 | 3~6 | 파이썬 서버에 주문을 보내고 받은 501, 연습 서버 191줄과 `main.py` 20줄, 요청이 함수에 도착하는 순서, 9강까지 만들 API 표 |
| 2 · 프로젝트 만들기 | 7~10 | `uv init --no-package shop-api`, zsh와 대괄호, `uv add "fastapi[standard]"`로 설치되는 패키지, `pyproject.toml`과 `uv.lock` |
| 3 · 가장 작은 서버 | 11~15 | `FastAPI()`와 `app`, `@app.get("/")`, `uv run fastapi dev`의 출력, 첫 요청과 서버 로그, `Ctrl+C` |
| 4 · 상품 주소 추가하기 | 16~17 | 상품 리스트, `GET /products`, 파이썬 값이 JSON으로 바뀌는 규칙 |
| 5 · curl로 응답 읽기 | 18~22 | `curl -i`의 상태 줄과 헤더와 본문, 서버 로그 한 줄, 404와 `detail`, 405와 `allow`, 저장하면 다시 시작하는 서버 |
| 6 · /docs와 openapi.json | 23~25 | Swagger UI, `/openapi.json`, Try it out과 Execute |
| 7 · 앞 강의와 비교 | 26~27 | `http.server`, 연습 서버, FastAPI 비교, 웹 서버와 앱 서버 |
| 8 · 자주 나는 오류 | 28~32 | Failed to connect, Address already in use, `main.py`를 찾지 못한 오류, `null` 본문, 문법 오류 |
| 9 · 실제 상황 | 33~35 | 2강의 요청을 그대로 보내기, 볼펜 품절 풀기, 9강에서 연결할 화면 |
| 정리 | 36~38 | 오류 메시지별 해결 방법, 하려는 일과 쓰는 코드, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3쪽)

우리 문구의 상품 목록은 고객이 보는 웹 화면과 휴대폰 앱, 직원이 쓰는 사내 화면에 모두 나와요. 화면마다 상품 파일을 하나씩 복사해 뒀더니, 볼펜이 품절된 날 웹과 사내 화면의 파일만 고치고 앱은 빠뜨렸어요. 앱에서는 볼펜이 여전히 판매 중이라, 보낼 물건이 없는 주문이 계속 들어왔어요.

세 화면이 서버 한 곳에서 상품 목록을 받아 가면 파일은 한 번만 고쳐도 돼요. React 13강에서 실행한 파이썬 서버로도 목록은 받을 수 있어요. 하지만 같은 서버에 주문을 보내면 `501 Unsupported method ('POST')`가 와요. 이 서버는 폴더에 있는 파일을 그대로 보내기만 하고, 받은 주문을 읽어 처리하지는 못하기 때문이에요.

### 배우는 내용 (5~6쪽)

정해 둔 주소로 요청을 받아 데이터로 응답하는 서버를 API 서버라고 해요. FastAPI는 API 서버를 만들 때 쓰는 파이썬 프레임워크예요. 주소마다 실행할 함수를 적어 두면, FastAPI가 요청에 맞는 함수를 실행하고 반환값을 JSON으로 바꿔 보내요.

```mermaid
sequenceDiagram
    participant C as 클라이언트<br/>curl, 브라우저
    participant U as uvicorn<br/>8000번 포트
    participant A as FastAPI app<br/>함수 고르기
    participant F as read_products()
    C->>U: GET /products
    U->>A: 요청 넘기기
    A->>F: 함수 실행
    F-->>A: 상품 리스트 반환
    A-->>C: 200, JSON 배열
```

클라이언트는 요청을 보내는 프로그램이에요. 오늘은 curl과 브라우저를 쓰고, 9강에서는 React와 Next.js 화면이 같은 주소로 요청을 보내요. uvicorn은 8000번 포트에서 요청을 받아 FastAPI에 넘기는 서버 프로그램이고, FastAPI와 함께 설치해요. 우리가 적을 코드는 `app`을 만드는 줄과 주소마다 실행할 함수예요. 9강까지 이 프로젝트에 아래 기능을 하나씩 추가해요.

| 주소 | 응답 | 강의 |
| --- | --- | --- |
| `GET /`, `GET /products` | 인사말, 상품 네 개 | 3강 · 오늘 |
| `GET /products/{product_id}`, `GET /products?maxPrice=5000` | 상품 하나, 가격으로 거른 상품 | 4강 |
| `POST /orders` | 접수한 주문 | 5강 |
| 위와 같은 주소 | 404, 201 등 상황에 맞는 상태 코드 | 6강 |
| `POST`·`PUT`·`DELETE /products` | 상품 등록, 수정, 삭제 | 7강 |
| 위와 같은 주소 | PostgreSQL에 저장하고, React와 Next.js에서 요청 | 8강, 9강 |

### 필요한 이유 (4, 26쪽)

지금까지 8000번 포트에서 실행한 두 서버와 오늘 만들 서버에 같은 주문을 보내고 결과를 비교했어요.

| | React 13강의 `http.server` | 2강의 연습 서버 | 오늘 만드는 서버 |
| --- | --- | --- | --- |
| 응답을 만드는 방법 | 폴더의 파일을 그대로 보내요 | 표준 라이브러리로 쓴 코드 | 함수의 반환값 |
| `POST /orders` | `501` | `201 Created` | `404` (5강에서 만들어요) |
| `server` 헤더 | `SimpleHTTP Python/3.15.3` | `BaseHTTP Python/3.15.3` | `uvicorn` |
| 파이썬 코드 | 표준 라이브러리에 있어요 | 191줄 | 20줄 |

연습 서버는 주문을 받지만, 2강에서는 실행만 하고 코드는 읽지 않았어요. 주소를 나누고, 본문을 읽고, 헤더를 쓰는 코드까지 모두 적혀 있어서 191줄이나 돼요. FastAPI를 쓰면 이런 코드는 적지 않고, 주소마다 반환할 값만 적으면 돼요. 연습 서버에는 주문을 받고 수정하고 삭제하는 기능도 들어 있으니, 줄 수의 차이가 모두 FastAPI 덕분은 아니에요.

### 프로젝트 만들고 설치하기 (7~10쪽)

`uv init --no-package shop-api`로 `main.py` 하나짜리 프로젝트를 만들고 `uv add "fastapi[standard]"`로 설치해요. 대괄호 안의 `standard`는 함께 설치할 패키지 묶음의 이름이에요. 서버 프로그램 uvicorn, `fastapi dev` 명령이 있는 fastapi-cli, 파일이 바뀌었는지 확인하는 watchfiles가 이 묶음에 들어 있어요.

Mac의 zsh는 대괄호를 파일 이름 패턴으로 읽어요. 따옴표 없이 입력하면 `zsh: no matches found: fastapi[standard]`가 나오고 uv는 실행되지 않아요. 2강에서 `?`가 있는 주소를 감쌌던 것처럼 큰따옴표로 감싸야 이름이 그대로 전달돼요.

설치가 끝나면 `pyproject.toml`에는 `"fastapi[standard]>=0.168.3"`이 추가되고, `uv.lock`에는 설치한 패키지 59개의 정확한 버전이 적혀요. 두 파일과 `.python-version`은 Git에 올리고 `.venv`는 올리지 않아요. 레포를 받은 팀원은 `uv sync`로 같은 버전을 설치해요.

### 주소와 함수 연결하기 (11~17쪽)

```python
app = FastAPI()

@app.get("/products")
def read_products():
    return products
```

`FastAPI()`는 앱 객체를 만들어요. 파이썬 프로그래밍 13강에서 `Product("연필", 1000)`으로 상품 객체를 만들 때와 같은 문법이에요. `@app.get("/products")`는 `GET /products` 요청이 오면 바로 아래 함수를 실행하도록 이 앱에 등록해요. `@`로 시작하는 줄은 데코레이터라고 하고, 아래 함수에 기능을 추가할 때 써요. 함수 이름은 주소와 달라도 돼요.

`uv run fastapi dev`를 실행하면 `main.py`에서 `app`을 찾아 `http://127.0.0.1:8000`에서 서버를 시작해요. 출력에 `Application startup complete.`가 나오면 요청을 받을 준비가 끝난 거예요. 서버를 실행한 터미널에는 다른 명령을 입력할 수 없으니 터미널을 하나 더 열어 요청을 보내고, 종료할 때는 서버 터미널에서 `Ctrl+C`를 눌러요.

함수의 반환값은 FastAPI가 JSON으로 바꿔요. 1강에서 `json.dumps`로 하던 변환이에요. 딕셔너리는 객체, 리스트는 배열이 되고 `True`는 `true`, `None`은 `null`로 바뀌어요.

### 응답과 로그 읽기 (18~22쪽)

`curl -i`로 요청하면 2강에서 본 순서대로 상태 줄, 헤더, 빈 줄, 본문이 나와요. `server: uvicorn`은 요청을 받은 프로그램이고, `content-type: application/json`은 본문이 JSON이라는 뜻이에요. uvicorn은 헤더 이름을 소문자로 보내는데, 헤더 이름은 대소문자를 구분하지 않아서 뜻은 같아요.

서버 터미널에는 요청마다 `▕  127.0.0.1:40300 - "GET / HTTP/1.1" 200` 같은 로그가 한 줄씩 남아요. 맨 앞 막대는 등급이고(청록 INFO, 노랑 WARNING, 빨강 ERROR), 이어서 요청을 보낸 주소와 포트, 요청의 첫 줄, 상태 코드가 나와요. 여기서 40300은 curl이 쓴 포트라서 요청할 때마다 바뀌어요.

| 보낸 요청 | 상태 코드 | 본문 | 원인 |
| --- | --- | --- | --- |
| `GET /products/2` | 404 | `{"detail":"Not Found"}` | 등록하지 않은 주소예요. 4강에서 만들어요 |
| `POST /products` | 405, `allow: GET` | `{"detail":"Method Not Allowed"}` | 주소는 있지만 `GET`만 등록했어요 |

오류 이유는 `detail` 키에 들어 있어요. 2강 연습 서버는 `error` 키를 썼어요.

서버를 켜 둔 채로 `main.py`를 저장하면 `WatchFiles detected changes in 'main.py'. Reloading...`이 나오고 앱이 새 코드로 다시 시작해요. 노란 WARNING이지만 오류가 난 것은 아니에요.

### API 문서 보기 (23~25쪽)

브라우저에서 `http://127.0.0.1:8000/docs`를 열면 등록한 주소가 `GET /`(Home)과 `GET /products`(Read Products)로 나와요. 이름은 함수 이름 `home`과 `read_products`에서 왔어요. Swagger UI라는 이 화면은 FastAPI가 주소, 메서드, 함수 이름을 모아 만든 `/openapi.json`을 읽어 그려요. 주소를 추가하면 문서에도 함께 추가돼요. Try it out과 Execute를 차례로 누르면 브라우저가 서버에 요청을 보내고, 서버 터미널에도 curl로 요청했을 때와 같은 로그가 남아요.

### 원인을 좁히는 순서 (28~33쪽)

| 받은 결과 | 뜻 | 확인할 곳 |
| --- | --- | --- |
| `curl: (7) Failed to connect` | 요청이 서버에 도착하지 못했어요 | 서버가 실행 중인지 |
| 404나 405 | 주소나 메서드를 등록하지 않았어요 | `@app.get`에 적은 주소와 메서드 |
| 200인데 본문이 `null` | 함수가 `None`을 반환했어요 | 함수에 `return`이 있는지 |
| 응답이 오지 않고 멈춰요 | 앱이 시작되지 않았을 수 있어요 | 서버 터미널 맨 아래의 `SyntaxError`와 줄 번호 |

상태 코드가 없으면 서버부터, 있으면 코드부터 확인해요. `server` 헤더가 `uvicorn`이 아니면 끄지 않은 앞 강의의 서버가 응답한 거예요.

원하는 결과가 아닌데 200이 올 때도 있어요. 오늘 서버에 `GET /products?maxPrice=5000`을 보내면 5,500원인 필통까지 네 개가 모두 와요. FastAPI가 함수에 적지 않은 쿼리를 무시하기 때문이고, 4강에서 `maxPrice`를 함수로 받으면 연습 서버처럼 세 개만 와요.

### 장단점

**장점**

- JSON 변환과 404·405 응답, API 문서까지 FastAPI가 맡아서 직접 적는 코드는 20줄이면 돼요.
- 문서를 코드에서 만들기 때문에, 주소를 추가할 때 문서를 따로 고치지 않아도 돼요.
- 개발할 때는 파일을 저장하기만 해도 새 코드로 다시 시작돼요.

**단점**

- `http.server`는 파이썬만 있으면 실행되지만, FastAPI를 쓰려면 패키지 59개를 설치하고 버전을 관리해야 해요.
- `return`을 빠뜨리거나 받지 않는 쿼리를 보내도 200이 와요. 상태 코드만 보지 말고 본문도 확인해야 해요.
- 오늘 만든 서버는 상품이 코드에 들어 있어서, 품절 하나를 풀 때도 `main.py`를 고쳐야 해요. 7강과 8강에서 요청으로 수정하고 데이터베이스에 저장하도록 바꿔요.

### 선택 기준 (27쪽)

| 보낼 것 | 쓸 서버 | 예 |
| --- | --- | --- |
| 누가 요청해도 같은 파일 | nginx 같은 웹 서버 | 로고 그림, 빌드한 화면 파일 |
| 요청할 때마다 달라질 수 있는 값 | FastAPI 같은 앱 서버 | 품절 여부, 주문 내역, 가격으로 거른 상품 |
| 화면 파일과 데이터 모두 | 웹 서버와 앱 서버를 함께 | nginx가 화면 파일을 보내고 `/api` 요청은 FastAPI로 넘기기 |

nginx가 `/api` 요청을 FastAPI로 넘기는 구조는 Docker와 데이터베이스 3강에서 본 리버스 프록시예요. 운영 환경에 올리기 전에 서버에서 준비할 것은 19강에서 다뤄요.

## 실습

고칠 파일은 `~/shop-api/main.py` 하나예요. 터미널 1에서 서버를 실행하고, 터미널 2에서 요청을 보내요.

### 1. 프로젝트 만들고 설치하기 (터미널 1)

```bash
cd ~
uv init --no-package shop-api
cd shop-api
uv add "fastapi[standard]"
```

```
Initialized project `shop-api` at `/Users/haneul/shop-api`
Using CPython 3.15.3
Creating virtual environment at: .venv
Resolved 62 packages in 395ms
Installed 59 packages in 18ms
 ...
 + fastapi==0.168.3
 + fastapi-cli==0.0.34
 ...
 + uvicorn==0.58.0
 ...
```

설치 목록 59줄 가운데 세 줄만 옮겼어요. 여기서는 내려받아 둔 캐시가 있어서 빨리 끝났고, 처음 설치할 때는 시간이 더 걸려요.

### 2. 가장 작은 서버 실행하기

`main.py`의 예시 코드를 모두 지우고 아래 8줄을 적어요.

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
 ...
 🌐 Server started at http://127.0.0.1:8000
    Documentation at http://127.0.0.1:8000/docs

  Logs:

 ▕  Will watch for changes in these directories: ['/Users/haneul/shop-api']
 ...
 ▕  Application startup complete.
```

`...`은 줄인 곳이에요. `Application startup complete.`가 나오면 터미널 2를 열어 첫 요청을 보내요.

```bash
curl localhost:8000/
```

```
{"message":"우리 문구 API예요"}
```

Mac에서는 본문 끝에 색이 뒤집힌 `%`가 하나 보여요. 줄바꿈 없이 끝난 출력 뒤에 zsh가 붙이는 표시이고, 응답에 들어 있는 글자는 아니에요.

터미널 1에는 `▕  127.0.0.1:40300 - "GET / HTTP/1.1" 200`처럼 로그가 한 줄 추가돼요. 포트 번호 40300은 요청할 때마다 바뀌어요.

### 3. 상품 주소 추가하기

서버를 켜 둔 채로 `main.py`를 아래처럼 고치고 저장해요. 이 20줄이 오늘 완성할 코드예요.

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

`date`는 응답한 시각이라 화면마다 달라요. 이번에는 아직 등록하지 않은 주소와 메서드로 요청을 보내요.

```bash
curl -i localhost:8000/products/2
curl -i -X POST localhost:8000/products
```

첫 번째 요청에는 `404 Not Found`와 `{"detail":"Not Found"}`가, 두 번째 요청에는 `405 Method Not Allowed`와 `allow: GET` 헤더, `{"detail":"Method Not Allowed"}`가 와요.

브라우저에서도 확인해요. `http://127.0.0.1:8000/docs`를 열어 `GET /products`를 펼친 다음 Try it out과 Execute를 차례로 눌러요.

### 4. 변형: 저장해서 서버 다시 시작하기

`products`의 가위 줄 아래에 지우개를 추가하고 저장해요.

```python
    {"id": 5, "name": "지우개", "price": 5200, "soldOut": False},
```

터미널 1에 노란 막대로 시작하는 로그가 나오고 앱이 다시 시작돼요.

```
 ▕  WatchFiles detected changes in 'main.py'. Reloading...
 ...
 ▕  Application startup complete.
```

터미널 2에서 `curl localhost:8000/products`를 다시 보내면 지우개까지 다섯 개가 오고, 마지막에 `{"id":5,"name":"지우개","price":5200,"soldOut":false}`가 있어요.

확인했으면 지우개 줄을 지우고 저장해서 3번의 20줄로 되돌려요. 4강은 상품 네 개로 시작해요. 실습이 끝나면 터미널 1에서 `Ctrl+C`를 눌러 서버를 종료해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv init --no-package shop-api` | `main.py` 하나로 시작하는 프로젝트를 만들어요 |
| `uv add "fastapi[standard]"` | FastAPI, uvicorn, `fastapi dev` 명령을 설치해요 |
| `uv run fastapi dev` | `main.py`의 `app`을 8000번 포트에서 실행하고, 파일을 저장하면 다시 시작해요 |
| `curl localhost:8000/products` | 응답 본문을 봐요 |
| `curl -i localhost:8000/products` | 상태 줄과 헤더까지 봐요 |
| `curl localhost:8000/openapi.json` | FastAPI가 만든 API 설명을 JSON으로 봐요 |
| `wc -l main.py` | 파일의 줄 수를 세요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `zsh: no matches found: fastapi[standard]` | zsh가 대괄호를 파일 이름 패턴으로 읽었어요 | `uv add "fastapi[standard]"`처럼 큰따옴표로 감싸요 |
| `curl: (7) Failed to connect to localhost port 8000 after 0 ms: Couldn't connect to server` | 서버가 꺼져 있어요 | 터미널 1에서 `uv run fastapi dev`를 실행하고 `Application startup complete.`가 나온 뒤 요청해요 |
| `[Errno 98] Address already in use` (Mac은 `[Errno 48]`) | 다른 터미널에서 `fastapi dev`를 이미 실행했어요 | 먼저 실행한 터미널에서 `Ctrl+C`로 종료하고 다시 실행해요 |
| 서버는 오류 없이 실행됐는데 `curl -i localhost:8000/products`에 `404 File not found`와 `Server: SimpleHTTP`가 와요 | React 13강의 파이썬 서버가 함께 실행 중이에요(Mac) | 그 서버를 실행한 터미널에서 `Ctrl+C`를 눌러요. `server: uvicorn`이 나오면 오늘 만든 서버의 응답이에요 |
| `Could not find a default file to run, please provide an explicit path` | 폴더에 `main.py`, `app.py`, `api.py`가 모두 없어요 | 파일 이름을 `main.py`로 바꾸거나 `uv run fastapi dev 파일이름.py`로 실행해요 |
| `{"detail":"Not Found"}` (404) | 등록하지 않은 주소예요 | `@app.get`에 적은 주소와 요청한 주소를 비교해요 |
| `{"detail":"Method Not Allowed"}` (405) | 그 주소에서 쓸 수 없는 메서드예요 | 응답의 `allow` 헤더에 나온 메서드로 요청해요 |
| 200인데 본문이 `null` | 함수에 `return`이 없어서 `None`을 반환했어요 | `return products`처럼 반환할 값을 적어요 |
| `SyntaxError: expected ':'`가 나오고 curl은 응답 없이 멈춰요 | 문법 오류 때문에 앱이 다시 시작되지 못했어요 | curl은 `Ctrl+C`로 중단해요. 서버 터미널 맨 아래의 줄 번호를 보고 고친 뒤 저장해요 |

고친 뒤 같은 요청을 다시 보내 상품 네 개가 오는지 확인하세요.

## 강사용

<details>
<summary>파일 구조, 다시 만드는 법, 쓴 버전</summary>

3~9강(131~137)의 예제는 앞 강의에서 완성한 코드로 시작해요. 강의마다 완성한 코드는 `tools/shop-api-steps/s131`~`s137`에 있고, 각 강의의 `tools/demo.py`는 이 코드에 태그를 단 git 저장소를 읽어요. `bash tools/shop-api-steps/make_repo.sh ~/w/shop-api`로 저장소를 만든 뒤, `demo.py`가 읽는 환경 변수(이 강의는 `SHOP_API_REPO`)에 그 경로를 넣어요.

```
slides/
  deck.json           슬라이드 순서와 파트 구분 (38장)
  *.html              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py             모든 명령을 실제로 실행해 out/res.json에 저장해요
  out/res.json        실제 출력
  gen.py              장 생성과 배치 검사(base.py, slides.py, slides2.py를 읽어요)
fastapi-first-slides.html  배포용 HTML
fastapi-first-slides.pdf   슬라이드 PDF
```

`tools/demo.py`는 가로 100자, 색을 켠 가상 터미널에서 명령을 실행해요. 연습 서버의 출력도 같은 환경에서 2강의 `shop_server.py`를 실행해 받았어요. 쓴 버전은 uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, fastapi-cli 0.0.34, Uvicorn 0.58.0, Starlette 1.11.2, Pydantic 2.14.4, curl 8.5.0, zsh 5.9예요. 홈 폴더는 같은 길이의 임시 경로에서 실행하고 `/Users/haneul`로 바꿔 적었어요. 스크립트는 마지막에 `main.py`, `pyproject.toml`, `.python-version`이 `s131`의 코드와 같은지 확인해요. 8000번 포트는 다른 강의의 스크립트도 쓰니 `flock`으로 잠그고 실행해요.

```bash
flock /tmp/cafe-8000.lock python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-first-slides.html
node ../tools/export.js slides fastapi-first-slides.pdf
```

- fastapi-cli 0.0.34의 `fastapi dev`는 로그 앞에 `INFO:` 글자 대신 색 막대(`▕`, 청록 INFO, 노랑 WARNING, 빨강 ERROR)를 출력해요. 슬라이드의 막대 색은 실제 출력의 색 코드에서 가져왔어요.
- 3쪽의 501 응답 아래 HTML 18줄, `uv add`의 설치 목록(59줄 중 6줄만), `fastapi dev` 출력의 빈 줄, 문법 오류 Traceback의 가운데 줄은 줄였어요. 줄인 곳은 화면이나 노트에 적었어요.
- 32쪽의 curl은 4초 기다린 뒤 `Ctrl+C`로 중단했어요. `curl -m 5`로 보내면 `curl: (28) Operation timed out after 5002 milliseconds with 0 bytes received`가 나와요. 이 내용은 노트에 있어요.
- 재구성 그림: 23쪽 `/docs`, 25쪽 Try it out(실제 `/openapi.json`, curl로 받은 본문과 헤더, 서버 로그로 다시 그렸어요. 주소 목록과 Curl 명령은 Mac 브라우저의 `/docs`와 비교해 확인했어요), 27쪽 웹 서버와 앱 서버 그림, 35쪽 9강에서 연결할 화면(실행 결과가 아니에요).
- Mac에서 2강 연습 서버나 `http.server`를 켜 둔 채 `fastapi dev`를 실행하면 `[Errno 48]` 없이 함께 실행돼요. 앞의 두 서버는 모든 주소에서 요청을 기다리고, uvicorn은 `127.0.0.1`에서만 기다리기 때문이에요. `http.server`는 IPv6 주소에서도 기다려서 `curl localhost`에 먼저 응답했고, 연습 서버와 함께 실행했을 때는 uvicorn이 응답했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 2강 · HTTP와 REST 기초](../130-http-rest) · [커리큘럼](../README.md) · [다음: FastAPI 4강 · 경로와 쿼리 매개변수 →](../132-fastapi-params)

<!-- /curriculum:nav -->
