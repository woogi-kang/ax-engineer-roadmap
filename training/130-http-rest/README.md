# FastAPI 2강 · HTTP와 REST 기초

> `curl`로 연습용 쇼핑몰 서버에 주문을 만들고, 고치고, 지우면서 요청과 응답을 한 줄씩 읽어요. 메서드와 상태 코드, 헤더, 쿼리를 익힌 다음 REST 방식으로 API 주소를 정하고, 같은 요청을 자바스크립트의 `fetch`로도 보내요. 서버는 만들어 둔 `shop_server.py`를 내려받아 실행하고, 서버 코드는 3강부터 작성해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/130-http-rest/http-rest-slides.html) · [PDF 받기](https://axroadmap.com/decks/130-http-rest/http-rest-slides.pdf) | [FastAPI 1강 · 예외 처리, 파일, 타입 힌트](../129-python-errors-files) | [FastAPI 3강 · 첫 FastAPI 서버](../131-fastapi-first) |

<!-- /curriculum:top -->

## 학습 목표

- 클라이언트와 서버의 역할을 구분하고, HTTP가 어떤 규칙인지 설명해요.
- 주소를 프로토콜, 호스트, 포트, 경로, 쿼리로 나눠 읽어요.
- `curl`에 `-i`와 `-v`를 붙이고, 출력된 요청과 응답에서 시작 줄, 헤더, 빈 줄, 본문을 찾아요.
- `-X`, `-H`, `-d`로 POST, PUT, PATCH, DELETE 요청을 보내고 PUT과 PATCH의 결과를 비교해요.
- 상태 코드의 첫 자리로 결과의 종류를 구분하고, 상황에 맞게 200, 201, 204, 400, 404, 405, 415를 골라요.
- `Content-Type` 헤더가 필요한 이유와 쿼리가 있는 주소를 큰따옴표로 감싸는 이유를 설명해요.
- 대상은 주소에, 할 일은 메서드에 적는 REST 방식으로 API를 설계해요.
- `fetch`의 두 번째 인자에 `method`, `headers`, `body`를 적어 요청하고, 404 응답을 `res.ok`로 확인해요.

## 시작하기 전에

- 터미널과 Git 10강의 uv, Docker와 데이터베이스 3강의 curl과 nginx, 자바스크립트 7강의 JSON, React 13강의 파이썬 서버(`http.server`), React 14강의 `res.ok`, Next.js 6강의 `fetch`를 이어서 써요.
- 연습 서버는 파이썬 표준 라이브러리만 사용해서 새로 설치할 패키지가 없어요.
- 터미널을 두 개 열어요. 하나에서는 서버를 실행하고, 다른 하나에서는 `curl`로 요청을 보내요.
- Windows에서는 Git Bash를 써요. PowerShell의 `curl`은 `Invoke-WebRequest`라는 다른 명령이라 옵션이 달라요. PowerShell을 써야 한다면 `curl.exe`로 적어요.
- Mac의 zsh에서는 `?`가 들어간 주소를 큰따옴표로 감싸야 해요(5파트).

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · HTTP가 필요한 이유 | 3~5 | React 13강의 서버에 POST를 보내면 오는 501, 클라이언트와 서버, 연습 서버 실행 |
| 2 · 요청과 응답 읽기 | 6~9 | `curl`과 서버 로그, 주소의 다섯 부분, `-i`, `-v` |
| 3 · 메서드로 작업 구분하기 | 10~15 | POST와 201, 요청과 응답의 네 부분, PATCH, PUT, DELETE와 204, 메서드 표 |
| 4 · 상태 코드 읽기 | 16~17 | 첫 자리로 나눈 다섯 종류, 4xx와 5xx를 받았을 때 확인할 곳 |
| 5 · 헤더와 쿼리 | 18~21 | `Content-Type`과 415, 헤더 표, 쿼리와 zsh의 따옴표, `--json` |
| 6 · REST로 주소 정하기 | 22~23 | 주소에 동사를 적은 방식과 REST 방식, 연습 서버의 API 표 |
| 7 · fetch로 보내기 | 24~25 | `method`, `headers`, `body`, curl과 fetch와 form 비교 |
| 8 · 자주 나는 오류 | 26~30 | JSON 문법 오류, 빠뜨린 `JSON.stringify`와 `headers`, 404에도 오류를 내지 않는 `fetch`, 연결 실패, 잘못 적은 주소와 값 |
| 9 · 실제 상황 | 31~35 | 주문 세 건 처리하기, 두 번 전송된 POST, 회원 API 설계, 일곱 가지 상황에 맞는 상태 코드 고르기 |
| 정리 | 36~38 | 문제 해결 표, 하려는 일에 따라 쓰는 명령, 한 장 요약 |

## 핵심 개념

### 실무 상황 (18, 27쪽)

화면 개발자가 주문 버튼을 눌러도 주문이 들어가지 않는다고 알려 왔어요. 그런데 서버 개발자가 같은 상품을 `curl`로 주문해 보니 `201 Created`가 오고 주문도 만들어졌어요. 화면 코드와 서버 코드를 각자 다시 읽어 봐도 이상한 곳을 찾지 못했어요.

두 사람은 코드 대신 요청과 응답을 비교하기로 했어요. 서버 로그에는 화면에서 보낸 `POST /orders`에 `415`로 응답한 기록이 있었어요. 본문은 `curl`로 보낸 것과 같았지만 `Content-Type: application/json` 헤더가 없었어요. 화면의 `fetch`에 `headers`를 추가하자 `201`이 왔어요.

### 배우는 내용 (4, 11쪽)

HTTP(HyperText Transfer Protocol)는 클라이언트와 서버가 요청과 응답을 주고받는 규칙이에요. 클라이언트는 요청을 보내는 프로그램이고, 서버는 요청을 받아 처리한 뒤 응답을 보내는 프로그램이에요. 요청 하나에는 응답 하나가 와요.

```mermaid
sequenceDiagram
    participant C as 클라이언트<br/>curl, 브라우저, fetch
    participant S as 서버<br/>nginx, http.server, FastAPI
    C->>S: 요청: POST /orders + 헤더 + 본문
    S-->>C: 응답: 201 Created + 헤더 + 본문
```

어떤 프로그램을 쓰든 요청과 응답은 아래 네 부분으로 이루어져요. 표의 값은 연습 서버에 주문을 보냈을 때 실제로 오간 내용이에요.

| 부분 | 요청 | 응답 |
| --- | --- | --- |
| 시작 줄 | `POST /orders HTTP/1.1` | `HTTP/1.1 201 Created` |
| 헤더 | `Content-Type: application/json` 등 | `Location: /orders/1` 등 |
| 빈 줄 | 헤더가 끝났다는 표시 | 헤더가 끝났다는 표시 |
| 본문 | `{"productId": 1, "qty": 2}` | `{"id": 1, "productId": 1, "qty": 2, "status": "접수"}` |

### 필요한 이유 (17, 29쪽)

"주문이 안 돼요"라는 말만으로는 화면, 서버, 네트워크 가운데 어디가 문제인지 알 수 없어요. 요청과 응답을 읽을 줄 알면 확인할 곳을 바로 좁힐 수 있어요. 아래는 슬라이드에서 실제로 받은 응답과 오류예요.

| 받은 결과 | 원인 | 확인할 곳 |
| --- | --- | --- |
| `415 Unsupported Media Type` | 본문이 JSON이라고 알리지 않았어요 | 요청의 `Content-Type` 헤더 |
| `400 Bad Request` | 본문에 `qty`가 빠졌거나 JSON 문법이 틀렸어요 | 요청의 본문 |
| `404 Not Found` | 서버에 없는 주소이거나 없는 번호예요 | 요청의 경로 |
| `501 Unsupported method` | 서버에 POST를 처리하는 코드가 없어요 | 서버 코드 |
| `Failed to connect` | 서버에 연결하지 못해 상태 코드도 없어요 | 서버가 실행 중인지, 포트가 맞는지 |

### 주소와 요청, 응답 읽기 (6~9, 20쪽)

`http://localhost:8000/products?maxPrice=5000`은 다섯 부분으로 나눠 읽어요.

| 부분 | 값 | 나타내는 것 |
| --- | --- | --- |
| 프로토콜 | `http://` | 통신 규칙 |
| 호스트 | `localhost` | 요청을 받을 컴퓨터 |
| 포트 | `:8000` | 그 컴퓨터에서 요청을 받을 프로그램 |
| 경로 | `/products` | 요청할 대상 |
| 쿼리 | `?maxPrice=5000` | 결과를 거르는 조건 |

`curl` 뒤에 주소만 적으면 응답의 본문만 출력돼요. `-i`를 붙이면 상태 줄과 헤더도 나오고, `-v`를 붙이면 내가 보낸 요청까지 나와요. `-v`의 출력에서 `>`로 시작하는 줄이 요청, `<`로 시작하는 줄이 응답이에요.

### 메서드로 작업 구분하기 (10~15, 32쪽)

메서드는 대상에 어떤 작업을 할지 나타내요. 주문 API는 주소 두 개에 메서드를 바꿔 가며 요청해요.

| 메서드 | 주소 | 성공했을 때 | 하는 일 | 비슷한 SQL (SQL 1강) |
| --- | --- | --- | --- | --- |
| GET | `/orders`, `/orders/1` | 200 | 조회 | SELECT |
| POST | `/orders` | 201과 `Location` 헤더 | 생성 | INSERT |
| PUT | `/orders/1` | 200 | 전체 수정 | UPDATE |
| PATCH | `/orders/1` | 200 | 일부 수정 | UPDATE |
| DELETE | `/orders/1` | 204, 본문 없음 | 삭제 | DELETE |

PUT과 PATCH는 보내지 않은 필드를 다르게 처리해요. 완료된 주문에 `productId`와 `qty`만 담아 PUT을 보냈더니, 빠뜨린 `status`가 처음 값인 접수로 돌아갔어요. PATCH로 `status`만 보냈을 때는 상품과 수량이 그대로 남았어요.

같은 요청을 두 번 보냈을 때의 결과도 메서드마다 달라요. 주문 버튼을 두 번 눌러 POST가 두 번 전송되면 주문이 두 건 생겨요. PUT과 DELETE는 두 번 보내도 한 번 보낸 것과 결과가 같아요. PATCH는 상태를 완료로 바꾸는 요청이면 결과가 같고, 수량을 1 늘리는 요청이면 보낼 때마다 늘어나요([RFC 9110 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2), [RFC 5789 2](https://www.rfc-editor.org/rfc/rfc5789.html#section-2), 2026-12-22 확인).

### 상태 코드와 Content-Type 확인하기 (16~18쪽)

상태 코드는 첫 자리로 결과의 종류를 나타내요. 2xx는 성공, 3xx는 다른 주소나 저장해 둔 응답을 쓰라는 안내예요. 4xx를 받으면 보낸 요청을 고치고, 5xx를 받으면 서버를 확인해요. 1xx는 처리 중이라는 알림이고 직접 볼 일은 거의 없어요.

`Content-Type`은 본문의 형식을 적는 헤더예요. `curl`은 `-d`만 적으면 본문을 form 형식이라고 표시해서 보내요. 그래서 본문이 올바른 JSON이어도 `-H "Content-Type: application/json"`을 빠뜨리면 연습 서버가 415로 응답해요.

### REST 방식으로 주소 정하기 (22~23쪽)

REST 방식에서는 주소에 대상을 명사로 적고, 할 일은 메서드로 나타내요. 주문 목록은 `/orders`, 주문 한 건은 `/orders/1`이고, 목록을 거르는 조건은 쿼리로 붙여요. 기능마다 주소를 만들 때와 비교하면 아래와 같아요.

| 하려는 일 | 주소에 동사를 적은 방식 | REST 방식 |
| --- | --- | --- |
| 상품 목록 조회 | `GET /getProducts` | `GET /products` |
| 주문 만들기 | `POST /addOrder` | `POST /orders` |
| 1번 주문의 상태 바꾸기 | `POST /updateOrderStatus?id=1` | `PATCH /orders/1` |
| 1번 주문 삭제 | `GET /deleteOrder?id=1` | `DELETE /orders/1` |

### fetch로 같은 요청 보내기 (24~28쪽)

`fetch`에 주소만 넘기면 GET으로 요청해요. 주문을 만들 때는 두 번째 인자에 `method`, `headers`, `body`를 적는데, 각각 `curl`의 `-X`, `-H`, `-d`에 해당해요. `body`에는 객체를 `JSON.stringify`로 바꾼 문자열을 넣어요.

`fetch`는 404나 500을 받아도 오류를 내지 않아요. 없는 9번 주문에 DELETE를 보냈을 때도 `404`를 받은 뒤 다음 줄이 그대로 실행됐어요. 응답을 받으면 `res.ok`를 확인하고, `false`이면 직접 `throw`해요.

### 장단점 (22, 33쪽)

| 비교 항목 | 주소에 동사를 적은 방식 | REST 방식 |
| --- | --- | --- |
| 회원 목록, 가입, 조회, 전화번호 수정, 탈퇴에 필요한 주소 | 5개 | 2개 |
| 처음 보는 API 읽기 | 주소마다 이름의 뜻을 확인해야 해요 | 메서드와 주소로 하는 일을 짐작할 수 있어요 |
| 실수하기 쉬운 점 | `GET /deleteOrder?id=1`처럼 조회 메서드로 삭제하는 주소가 생길 수 있어요 | 주소가 같아서 메서드를 잘못 적으면 다른 작업을 하거나 405가 와요 |
| 로그인처럼 조회나 수정으로 나누기 어려운 기능 | `/login`처럼 기능 이름을 적으면 돼요 | 어떤 대상과 메서드로 나타낼지 팀에서 정해야 해요 |

### 선택 기준 (37쪽)

| 하려는 일 | 쓰는 것 |
| --- | --- |
| 응답 데이터만 빠르게 보기 | `curl 주소` |
| 요청이 실패한 원인 찾기 | `curl -i`, 보낸 요청도 봐야 하면 `curl -v` |
| 만든 주문 수정하기 | 일부 필드만 바꾸면 PATCH, 모든 필드를 바꾸면 PUT |
| 목록에서 조건에 맞는 데이터만 받기 | 경로는 그대로 두고 쿼리 추가 |
| 화면을 옮기지 않고 데이터를 주고받기 | `fetch` |

화면에서 요청이 실패하면 먼저 `curl`로 같은 요청을 보내 보세요. `curl`에서도 실패하면 요청의 내용이나 서버를 확인하고, `curl`에서만 성공하면 화면에서 보낸 헤더와 본문을 `curl`의 요청과 비교해요.

## 실습

### 1. 연습 서버 실행하기 (서버 터미널)

슬라이드 3쪽의 요청을 따라 해 보려면 React 13강의 `~/cafe-server` 폴더에 상품 파일을 받은 뒤 파이썬 서버를 실행해요.

```bash
cd ~/cafe-server
curl -o api/products.json https://axroadmap.com/decks/130-http-rest/products.json
uv run python -m http.server 8000
```

확인이 끝나면 이 터미널에서 `Ctrl+C`로 서버를 종료해요. 연습 서버도 8000번 포트를 써요.

```bash
mkdir ~/http-lab
cd ~/http-lab
curl -O https://axroadmap.com/decks/130-http-rest/shop_server.py
uv run shop_server.py
```

```
쇼핑몰 연습 서버를 켰어요: http://localhost:8000/products (멈추기: Ctrl+C)
```

이 터미널은 그대로 두고 새 터미널을 하나 더 열어요. 2번부터는 새 터미널에서 실행해요.

### 2. 상품 조회하기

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

`-i`를 붙여 상태 줄과 헤더도 확인해요. `Date`는 요청을 보낸 시각이라 아래와 달라요. 내가 보낸 요청(`>` 줄)까지 보려면 `-i` 대신 `-v`를 붙여요.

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

### 3. 주문 만들고, 수정하고, 삭제하기

```bash
curl -i -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}'
```

```
HTTP/1.1 201 Created
Server: BaseHTTP Python/3.15.3
Date: Sat, 19 Dec 2026 15:42:43 GMT
Location: /orders/1
Content-Type: application/json; charset=utf-8
Content-Length: 56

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
Content-Length: 56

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

같은 DELETE를 한 번 더 보내면 `404 Not Found`가 와요. 상품 목록에 DELETE를 보내면 `405 Method Not Allowed`와 함께, 쓸 수 있는 메서드를 적은 `Allow: GET` 헤더가 와요.

### 4. 쿼리로 5,000원 이하 상품만 조회하기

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

### 5. fetch로 주문 만들기

서버를 실행해 둔 채 `~/http-lab`에 `main.js`를 만들고 `node main.js`로 실행해요.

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

3번 실습에서 1번 주문을 지웠지만, 서버는 지운 번호를 다시 쓰지 않아서 이번 주문은 2번이에요. 주문은 서버의 메모리에만 저장돼요. 서버를 다시 실행하면 주문이 모두 사라지고 번호도 1부터 시작해요.

### 6. 마무리: 상태 코드 예상하고 확인하기

34쪽에 나온 일곱 가지 상황의 상태 코드를 먼저 적은 다음, 연습 서버에 같은 종류의 요청을 보내 확인해요. 5번 실습까지 마친 서버를 이어서 쓰고, 응답의 첫 줄만 비교해요.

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
<summary>응답의 첫 줄 확인하기</summary>

| 순서 | 상태 코드 | 고칠 곳 |
| --- | --- | --- |
| 1 | `201 Created` | 없어요. 주문이 새로 만들어졌어요 |
| 2 | `404 Not Found` | 주소의 번호 |
| 3 | `204 No Content` | 없어요. 응답에 본문도 없어요 |
| 4 | `415 Unsupported Media Type` | `Content-Type` 헤더 |
| 5 | `200 OK` | 없어요 |
| 6 | `405 Method Not Allowed` | 메서드 |
| 7 | `400 Bad Request` | 본문 끝의 쉼표 |

</details>

로그인과 요청 제한을 만들 때는 401이나 429 같은 상태 코드도 필요해요. 뒤에서 나오는 상태 코드까지 모아 고르는 연습은 [FastAPI 27강](../227-fastapi-status-codes)에서 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `curl -O 주소` | 주소 끝에 있는 이름으로 파일 저장하기 |
| `uv run shop_server.py` | 연습 서버 실행하기(8000번, `Ctrl+C`로 종료) |
| `curl localhost:8000/products` | GET으로 요청하고 본문만 보기 |
| `curl -i localhost:8000/products/2` | 상태 줄과 헤더까지 보기 |
| `curl -v localhost:8000/products/2` | 보낸 요청(`>`)과 받은 응답(`<`) 보기 |
| `curl -X POST 주소 -H "Content-Type: application/json" -d '{...}'` | 메서드, 헤더, 본문을 정해서 보내기 |
| `curl --json '{...}' 주소` | `-X POST`, JSON 헤더 두 개, `-d`를 한 번에 적기(curl 7.82부터) |
| `curl -X PATCH 주소 --json '{...}'` | PATCH로 JSON 보내기 |
| `curl -i -X DELETE localhost:8000/orders/1` | 1번 주문 삭제하기(204) |
| `curl "localhost:8000/products?maxPrice=5000"` | 쿼리로 조건에 맞는 상품만 조회하기 |
| `fetch(url, { method, headers, body })` | 자바스크립트에서 같은 요청 보내기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 연습 서버를 실행할 때 `OSError: [Errno 48] Address already in use` (Linux는 `[Errno 98]`) | 다른 서버가 8000번 포트를 쓰고 있어요. 3쪽에서 실행한 `http.server`일 때가 많아요 | 그 서버의 터미널에서 `Ctrl+C`로 종료하고 다시 실행해요 |
| `curl: (7) Failed to connect to localhost port 8000` | 서버가 꺼져 있거나 포트가 달라요 | 서버 터미널과 주소의 포트를 확인해요 |
| `zsh: no matches found: localhost:8000/products?maxPrice=5000` | zsh가 `?`를 파일 이름 패턴으로 읽어요 | 주소를 큰따옴표로 감싸요 |
| `415 Unsupported Media Type` | `-H "Content-Type: application/json"`이나 `fetch`의 `headers`를 빠뜨렸어요 | 헤더를 추가하거나 `--json`을 써요 |
| `{"error": "본문이 JSON 형식이 아니에요"}` (400) | JSON에 작은따옴표를 썼거나, 끝에 쉼표가 있거나, `fetch`에서 `JSON.stringify`를 빠뜨렸어요 | JSON에는 큰따옴표를 쓰고 끝 쉼표를 지워요. `curl`에서는 본문 전체를 작은따옴표로 감싸요 |
| `{"error": "qty는 1 이상의 숫자예요"}` (400) | 숫자를 `"2"`처럼 문자열로 보냈어요 | 따옴표 없이 `2`로 적어요 |
| `405 Method Not Allowed` | 그 주소에서 쓸 수 없는 메서드예요 | 응답의 `Allow` 헤더에 적힌 메서드를 써요 |
| `404 Not Found` | 주소를 잘못 적었거나(`/product`) 없는 번호예요 | 주소와 번호를 확인해요 |
| `501 Unsupported method` | React 13강의 `http.server`에 POST를 보냈어요 | 주문은 연습 서버(`shop_server.py`)로 보내요 |
| `TypeError: fetch failed` | 서버에 연결하지 못했어요 | 서버가 실행 중인지, 주소가 맞는지 확인해요 |
| 오류 없이 `404 false`가 출력돼요 | `fetch`는 404나 500에도 오류를 내지 않아요 | React 14강처럼 `res.ok`를 확인하고 `throw`해요 |
| PowerShell에서 `-X`나 `-d`를 쓰면 오류가 나요 | PowerShell의 `curl`은 다른 명령이에요 | Git Bash를 쓰거나 `curl.exe`로 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
shop_server.py        연습 서버(파이썬 표준 라이브러리, 8000번). 수강생이 curl -O로 받아요
slides/
  deck.json           슬라이드 순서와 파트 구분
  *.html              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py             curl, fetch, zsh 장면을 실제로 실행해 out/res.json에 모아요
  gen.py              슬라이드 생성(base.py, slides.py, slides2.py를 읽어요)
  practice.py         실습 셀 정의. shop_server.py의 처리 코드로 실행해 practice.json을 써요
http-rest-slides.html 배포용 HTML
http-rest-slides.pdf  슬라이드 PDF
```

`tools/demo.py`는 연습 서버를 `uv run shop_server.py`로 실행하고 요청을 보내 출력을 모아요. curl 8.5.0, uv 0.14.0, Python 3.15.3, Node.js v26.15.1, zsh 5.9를 썼고, 터미널 경로는 `/Users/haneul/http-lab`으로 맞췄어요. Mac의 curl은 버전이 달라서 `-v`의 `*` 줄이 조금 다를 수 있어요. 3쪽의 501은 React 13강의 `http.server`에 실제로 보낸 결과이고, 응답으로 온 HTML 본문 21줄은 생략했어요. Windows 명령은 실행해 보지 않았어요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 [tools/](../tools)에 있어요. 아래 명령은 이 폴더에서 실행해요.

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
