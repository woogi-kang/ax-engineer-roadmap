# FastAPI 2강 · HTTP와 REST 기초

> React 13강과 Next.js 6강에서 `fetch`로 상품을 받아 왔지만, 받기만 했어요. React 13강의 파이썬 서버에 주문을 보내 보면 `501 Unsupported method`로 막혀요. 이번 챕터는 고객과 서버가 주고받는 말, HTTP를 curl로 한 줄씩 읽어요. 요청과 응답의 네 칸(시작 줄, 헤더, 빈 줄, 본문), 메서드(GET, POST, PUT, PATCH, DELETE), 상태 코드, 헤더, 쿼리, REST 주소 짜기를 보고, 같은 요청을 `fetch`로도 보내요. 서버는 미리 만든 연습 서버 `shop_server.py`를 받아서 켜요. 이런 서버를 FastAPI로 직접 만들 때도 여기서 배운 말을 그대로 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/130-http-rest/http-rest-slides.html) · [PDF 받기](https://axroadmap.com/decks/130-http-rest/http-rest-slides.pdf) | [FastAPI 1강 · 예외 처리, 파일, 타입 힌트](../129-python-errors-files) | [FastAPI 3강 · 첫 FastAPI 서버](../131-fastapi-first) |

<!-- /curriculum:top -->

## 학습 목표

- 요청 하나에 응답 하나가 오간다는 것과 그 약속이 HTTP라는 것을 말할 수 있어요.
- 주소를 프로토콜, 호스트, 포트, 경로, 쿼리로 나눠 읽어요.
- `curl`, `curl -i`, `curl -v`로 본문, 상태 줄과 헤더, 내가 보낸 요청까지 차례로 봐요.
- 요청과 응답이 시작 줄, 헤더, 빈 줄, 본문 네 칸이라는 것을 보여 줄 수 있어요.
- `-X` `-H` `-d`로 POST, PUT, PATCH, DELETE를 보내고 결과를 읽어요.
- 상태 코드를 앞자리로 나누고, 200 201 204 400 404 405 415가 무슨 뜻인지 말할 수 있어요. 상황에 맞는 번호를 직접 골라요.
- `Content-Type` 헤더가 왜 필요한지, 쿼리를 왜 큰따옴표로 감싸는지 설명해요.
- 주소에는 이름만, 할 일은 메서드로 나누는 REST 모양으로 API 주소를 짜요.
- `fetch`의 두 번째 칸(`method`, `headers`, `body`)으로 같은 요청을 코드에서 보내고, 404에도 멈추지 않는 까닭을 알아요.

## 시작하기 전에

- 터미널과 Git 10강의 uv, Docker와 데이터베이스 3강의 curl과 nginx, 자바스크립트 7강의 JSON, React 13강의 `~/cafe-server`와 `http.server`, React 14강의 `res.ok`, Next.js 6강의 서버에서 받는 `fetch`를 배운 것으로 써요.
- 새로 설치할 것은 없어요. 연습 서버는 파이썬 기본 기능만 써요.
- 터미널은 두 개를 써요. 하나는 서버를 켜 두고, 다른 하나에서 고객 역할로 curl을 쳐요.
- Windows는 Git Bash에서 쳐요. PowerShell의 `curl`은 다른 명령(`Invoke-WebRequest`)이라 옵션이 달라요. PowerShell에서 꼭 써야 하면 `curl.exe`로 적어요.
- Mac(zsh)은 `?`가 든 주소를 큰따옴표로 감싸야 해요(5파트).

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 왜 HTTP를 알아야 하나요 | 3~5 | React 13강의 서버에 주문을 보내면 501, 큰 그림, 연습 서버 받아서 켜기 |
| 2 · 요청과 응답 읽기 | 6~9 | curl과 서버 로그 한 줄, 주소 다섯 조각, `-i`, `-v` |
| 3 · 메서드로 할 일 말하기 | 10~15 | POST와 201, 요청과 응답의 네 칸, PATCH, PUT, DELETE와 204, 메서드 표 |
| 4 · 상태 코드 읽기 | 16~17 | 앞자리 다섯 무리, 4xx와 5xx는 누가 고치나 |
| 5 · 헤더와 쿼리 | 18~21 | Content-Type과 415, 헤더 표, 쿼리와 zsh 따옴표, `--json` |
| 6 · REST로 주소 짜기 | 22~23 | 동사 주소와 REST 주소, 연습 서버의 API 표 |
| 7 · fetch로 보내기 | 24~25 | fetch의 method, headers, body, curl·fetch·form 비교 |
| 8 · 자주 나는 오류 | 26~30 | JSON 따옴표와 끝 쉼표, stringify와 headers 빼먹기, 404에도 계속 가는 fetch, 연결 실패, 주소와 값 오타 |
| 9 · 실제 상황 | 31~35 | 주문 셋 받고 완료와 취소, 두 번 누른 POST, 회원 API 설계, 상황 일곱 개를 보고 번호 고르기 |
| 정리 | 36~38 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant C as 고객<br/>curl, 브라우저, fetch
    participant S as 서버<br/>nginx, http.server, Next, FastAPI
    C->>S: 요청: POST /orders + 헤더 + 본문
    S-->>C: 응답: 201 Created + 헤더 + 본문
```

- 요청 하나에 응답 하나예요. 고객과 서버가 무엇이든 오가는 말의 모양은 같아요. 그 약속이 HTTP(HyperText Transfer Protocol)예요.
- 요청과 응답은 같은 네 칸이에요. 시작 줄(요청은 메서드와 경로, 응답은 상태 번호), 헤더(본문에 대한 설명), 빈 줄, 본문이에요.
- 메서드는 할 일이에요. GET 보기, POST 만들기, PUT 통째로 바꾸기, PATCH 일부 바꾸기, DELETE 지우기예요.
- 상태 코드는 앞자리로 읽어요. 2xx 됐어요, 3xx 다른 데 보세요, 4xx 고객이 고칠 것, 5xx 서버가 고칠 것이에요.
- 같은 요청을 두 번 보내면 메서드마다 결과가 달라요. POST는 주문이 두 개 생기고, PUT과 DELETE는 한 번 보낸 것과 결과가 같아요. PATCH는 상태를 완료로 정하는 요청이면 같고, 1 늘리기처럼 더하는 요청이면 달라요([RFC 9110 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2), [RFC 5789 2](https://www.rfc-editor.org/rfc/rfc5789.html#section-2), 2026-12-22 확인).
- REST는 주소에 무엇(명사)만 적고 할 일은 메서드에 맡기는 규칙이에요. 모음은 `/orders`, 하나는 `/orders/1`이에요.

| 메서드 | 주소 | 성공 | 하는 일 | SQL로 치면 (SQL 1강) |
| --- | --- | --- | --- | --- |
| GET | `/orders`, `/orders/1` | 200 | 보기 | SELECT |
| POST | `/orders` | 201 + Location | 만들기 | INSERT |
| PUT | `/orders/1` | 200 | 통째로 바꾸기 | UPDATE |
| PATCH | `/orders/1` | 200 | 일부 바꾸기 | UPDATE |
| DELETE | `/orders/1` | 204 | 지우기 | DELETE |

## 실습

### 1. 연습 서버 받아서 켜기 (서버 터미널)

React 13강의 `http.server`가 켜져 있으면(슬라이드 3쪽) 그 터미널에서 먼저 `Ctrl+C`로 꺼요. 연습 서버도 같은 8000번을 써요.

```bash
mkdir ~/http-lab
cd ~/http-lab
curl -O https://axroadmap.com/decks/130-http-rest/shop_server.py
uv run shop_server.py
```

```
쇼핑몰 연습 서버를 켰어요: http://localhost:8000/products (멈추기: Ctrl+C)
```

이 터미널은 그대로 두고 터미널을 하나 더 열어요. 아래는 모두 새 터미널(고객)에서 쳐요.

### 2. 상품 보기

```bash
curl localhost:8000/products
```

```
[
  {"id": 1, "name": "스프링노트", "price": 4500, "soldOut": false},
  {"id": 2, "name": "볼펜", "price": 5000, "soldOut": true},
  {"id": 3, "name": "필통", "price": 5500, "soldOut": false},
  {"id": 4, "name": "가위", "price": 4800, "soldOut": false}
]
```

`-i`를 붙이면 상태 줄과 헤더도 보여요. `-v`는 내가 보낸 요청(`>` 줄)까지 보여 줘요.

```bash
curl -i localhost:8000/products/2
```

```
HTTP/1.1 200 OK
Server: BaseHTTP Python/3.15.3
Date: Sat, 19 Dec 2026 15:42:40 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 60

{"id": 2, "name": "볼펜", "price": 5000, "soldOut": true}
```

### 3. 주문 만들고, 바꾸고, 지우기

```bash
curl -i -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}'
```

```
HTTP/1.1 201 Created
Server: BaseHTTP Python/3.15.3
Date: Sat, 19 Dec 2026 15:42:43 GMT
Location: /orders/1
Content-Type: application/json; charset=utf-8
Content-Length: 53

{"id": 1, "productId": 1, "qty": 2, "status": "접수"}
```

```bash
curl -i -X PATCH localhost:8000/orders/1 -H "Content-Type: application/json" -d '{"status": "완료"}'
```

```
HTTP/1.1 200 OK
Server: BaseHTTP Python/3.15.3
Date: Sat, 19 Dec 2026 15:42:44 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 53

{"id": 1, "productId": 1, "qty": 2, "status": "완료"}
```

```bash
curl -i -X DELETE localhost:8000/orders/1
```

```
HTTP/1.1 204 No Content
Server: BaseHTTP Python/3.15.3
Date: Sat, 19 Dec 2026 15:42:45 GMT
```

같은 DELETE를 한 번 더 치면 `404 Not Found`예요. 상품 목록에 DELETE를 보내면 `405 Method Not Allowed`와 `Allow: GET` 헤더가 와요.

### 4. 쿼리로 조건 붙이기

```bash
curl "localhost:8000/products?maxPrice=5000"
```

```
[
  {"id": 1, "name": "스프링노트", "price": 4500, "soldOut": false},
  {"id": 2, "name": "볼펜", "price": 5000, "soldOut": true},
  {"id": 4, "name": "가위", "price": 4800, "soldOut": false}
]
```

### 5. 같은 POST를 fetch로 보내기

`~/http-lab`에 `main.js`를 만들고 `node main.js`로 실행해요(서버는 켜 둔 채로).

```js
async function main() {
  const res = await fetch("http://localhost:8000/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ productId: 3, qty: 1 }),
  });
  console.log(res.status, res.statusText);
  console.log(res.headers.get("Location"));
  const order = await res.json();
  console.log(order);
}

main();
```

```
201 Created
/orders/2
{ id: 2, productId: 3, qty: 1, status: '접수' }
```

3번에서 주문을 하나 만들었다가 지웠어요. 지운 번호는 다시 쓰지 않아서 이번 주문은 2번이에요. 주문은 서버 메모리에만 있어서 서버를 껐다 켜면 비고, 번호도 1부터 다시 세요.

### 6. 마무리: 번호를 먼저 적고 확인하기

34쪽에 나온 일곱 가지 상황의 번호를 먼저 적은 뒤, 연습 서버에 같은 종류의 요청을 보내서 확인해요. 5번 실습까지 마친 서버를 그대로 쓰고, 응답의 첫 줄만 보면 돼요.

```bash
curl -i localhost:8000/orders --json '{"productId": 1, "qty": 2}'
curl -i localhost:8000/products/99
curl -i -X DELETE localhost:8000/orders/2
curl -i localhost:8000/orders -d '{"productId": 1, "qty": 2}'
curl -i localhost:8000/products
curl -i -X DELETE localhost:8000/products
curl -i localhost:8000/orders --json '{"productId": 1, "qty": 2,}'
```

<details>
<summary>나온 번호 보기</summary>

| 차례 | 첫 줄 | 고칠 자리 |
| --- | --- | --- |
| 1 | `201 Created` | 없어요. 주문이 새로 생겼어요 |
| 2 | `404 Not Found` | 주소의 번호 |
| 3 | `204 No Content` | 없어요. 본문도 비어 있어요 |
| 4 | `415 Unsupported Media Type` | `Content-Type` 헤더 |
| 5 | `200 OK` | 없어요 |
| 6 | `405 Method Not Allowed` | 메서드 |
| 7 | `400 Bad Request` | 본문 끝의 쉼표 |

</details>

로그인과 요청 제한을 만들 때는 401이나 429 같은 번호도 필요해요. 뒤에서 나오는 번호까지 모아 고르는 연습은 [FastAPI 27강](../227-fastapi-status-codes)에서 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `curl -O 주소` | 받은 파일을 주소 끝 이름으로 저장 |
| `uv run shop_server.py` | 연습 서버 켜기(8000번, 끄기는 `Ctrl+C`) |
| `curl localhost:8000/products` | GET으로 본문만 보기 |
| `curl -i localhost:8000/products/2` | 상태 줄과 헤더까지 보기 |
| `curl -v localhost:8000/products/2` | 보낸 요청(`>`)과 받은 응답(`<`)까지 보기 |
| `curl -X POST 주소 -H "Content-Type: application/json" -d '{...}'` | 메서드, 헤더, 본문을 붙여 보내기 |
| `curl --json '{...}' 주소` | `-X POST`, JSON 헤더 둘, `-d`를 한 번에(curl 7.82부터) |
| `curl -X PATCH 주소 --json '{...}'` | PATCH에 `--json` 쓰기 |
| `curl -i -X DELETE localhost:8000/orders/1` | 지우기(204) |
| `curl "localhost:8000/products?maxPrice=5000"` | 쿼리는 큰따옴표로 감싸기 |
| `fetch(url, { method, headers, body })` | 코드에서 같은 요청 보내기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 연습 서버를 켤 때 `OSError: [Errno 48] Address already in use` (Linux는 `[Errno 98]`) | 8000번에 다른 서버가 이미 켜져 있어요. 3쪽에서 켠 `http.server`일 때가 많아요 | 먼저 켠 터미널에서 `Ctrl+C`로 끄고 다시 켜요 |
| `curl: (7) Failed to connect to localhost port 8000` | 서버가 꺼졌거나 포트가 달라요 | 서버 터미널이 켜져 있는지, 주소의 포트가 8000인지 봐요 |
| `zsh: no matches found: localhost:8000/products?maxPrice=5000` | zsh가 `?`를 파일 이름 패턴으로 읽어요 | 주소를 큰따옴표로 감싸요 |
| `415 Unsupported Media Type` | `-H "Content-Type: application/json"`이나 fetch의 `headers`를 빠뜨렸어요 | 헤더를 붙이거나 `--json`을 써요 |
| `{"error": "본문이 JSON 형식이 아니에요"}` (400) | 작은따옴표, 끝 쉼표, fetch에서 `JSON.stringify` 빠짐 | 안은 큰따옴표, 바깥은 작은따옴표, 끝 쉼표 없이 적어요 |
| `{"error": "qty는 1 이상의 숫자예요"}` (400) | 숫자를 `"2"`처럼 글자로 보냈어요 | 따옴표 없이 `2`로 적어요 |
| `405 Method Not Allowed` | 그 주소에 없는 메서드예요 | 응답의 `Allow` 헤더에 적힌 메서드를 써요 |
| `404 Not Found` | 주소 오타(`/products`)나 없는 번호예요 | 주소와 번호를 다시 봐요 |
| `501 Unsupported method` | React 13강의 `http.server`에 POST를 보냈어요 | 주문은 연습 서버(`shop_server.py`)로 보내요 |
| `TypeError: fetch failed` | fetch가 서버에 닿지 못했어요 | 서버를 켜고 주소를 봐요 |
| 오류 없이 `404 false`가 찍혀요 | fetch는 404, 500에도 멈추지 않아요 | React 14강처럼 `res.ok`를 보고 `throw`해요 |
| PowerShell에서 `-X`나 `-d`를 못 알아들어요 | PowerShell의 `curl`은 다른 명령이에요 | Git Bash에서 치거나 `curl.exe`로 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
shop_server.py        연습 서버(파이썬 기본 기능, 8000번). 수강생이 curl -O로 받아요
slides/
  deck.json           슬라이드 순서와 파트 구분
  *.html              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py             curl, fetch, zsh 장면을 실제로 실행해 out/res.json에 모아요
  gen.py              장 생성(base.py, slides.py, slides2.py를 읽어요)
  practice.py         실습 칸 정의. shop_server.py의 처리 코드로 실행해 practice.json을 써요
http-rest-slides.html 배포용 HTML
http-rest-slides.pdf  슬라이드 PDF
```

출력은 `tools/demo.py`가 연습 서버를 `uv run shop_server.py`로 켜고 curl 8.5.0, uv 0.14.0, Python 3.15.3, Node.js v26.15.1, zsh 5.9로 실제로 실행해서 모아요. 터미널 경로는 `/Users/haneul/http-lab`으로 맞췄어요. Mac의 curl은 버전이 달라서 `-v`의 `*` 줄이 조금 다를 수 있다고 노트에 적었어요. 1장의 501은 React 13강의 `http.server`에 실제로 보낸 결과이고, 그 HTML 본문 21줄은 줄였어요. Windows 명령은 실행해 보지 않았어요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides http-rest-slides.html
node ../tools/export.js slides http-rest-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 1강 · 예외 처리, 파일, 타입 힌트](../129-python-errors-files) · [커리큘럼](../README.md) · [다음: FastAPI 3강 · 첫 FastAPI 서버 →](../131-fastapi-first)

<!-- /curriculum:nav -->
