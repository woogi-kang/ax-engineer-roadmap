# FastAPI 9강 · React와 Next.js에 붙이기

> React 화면의 `fetch` 주소를 FastAPI로 바꾸면 브라우저가 CORS 검사로 응답을 막아요. 응답 헤더에서 이유를 찾고, Vite proxy와 `CORSMiddleware`로 각각 해결해요. 그다음 상품 카드에 주문 버튼을 추가해 주문 번호나 서버가 거절한 이유를 보여 주고, Next.js의 서버 컴포넌트에서도 같은 API에 요청해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/137-fastapi-frontend/fastapi-frontend-slides.html) · [PDF 받기](https://axroadmap.com/decks/137-fastapi-frontend/fastapi-frontend-slides.pdf) | [FastAPI 8강 · PostgreSQL에 저장하기](../136-fastapi-postgres) | [FastAPI 10강 · 재시도와 중복 방지](../178-retry-idempotency) |

<!-- /curriculum:top -->

## 학습 목표

- 서버가 `200`을 보냈는데도 브라우저가 응답을 막는 이유를 출처와 `access-control-allow-origin` 헤더로 설명해요.
- `curl -i`에 `Origin` 헤더를 붙여서 서버가 이 출처를 허용하는지 확인해요.
- `vite.config.ts`의 `proxy`에 `target`과 `rewrite`를 적어 `/api/products` 요청을 FastAPI의 `/products`로 전달해요.
- `CORSMiddleware`에 허용할 출처를 적고, JSON POST보다 먼저 가는 OPTIONS 요청의 헤더를 읽어요.
- 개발할 때와 배포할 때 proxy와 CORS 설정 가운데 무엇이 필요한지 고르고, `allow_origins=["*"]`의 위험을 설명해요.
- 주문 버튼에서 POST를 보내고, `201`이면 주문 번호를, `400`이면 서버가 보낸 `detail`을 보여 줘요.
- 서버 컴포넌트에서 보낸 `fetch`가 CORS 검사를 받지 않는 것을 서버 로그로 확인해요.

## 시작하기 전에

- 8강까지 고친 `~/shop-api`, 그리고 Docker와 데이터베이스 7강에서 만든 `my-pg` 컨테이너(데이터베이스 `shop_demo`)가 필요해요. 컨테이너가 꺼져 있으면 `docker start my-pg`를 실행해요.
- 화면은 `~/my-shop`과 `~/next-shop`을 새로 만들어서 써요. React 14강의 `~/my-cafe`와 Next.js 6강의 `~/next-cafe`는 고치지 않아요. 두 앱의 코드를 쇼핑몰로 바꾼 파일이 [시작 파일](./start/)에 있어요. `my-shop`은 실습 1에서, `next-shop`은 실습 6에서 만들어요.
- 시작 파일의 압축을 풀면 `shop-api`(`main.py`, `shop.sql`), `my-shop`, `next-shop` 폴더가 나와요. `shop-api`가 8강과 다르면 여기 있는 두 파일을 덮어써요. 폴더가 아예 없으면 [3강 실습 1번](../131-fastapi-first)과 [8강 실습 2번](../136-fastapi-postgres)으로 먼저 만들어요.
- React 13강의 파이썬 서버와 `~/my-cafe`의 `npm run dev`가 실행 중이면 `Ctrl+C`로 종료해요. 파이썬 서버는 FastAPI와 같은 8000번을 쓰고, `my-cafe`는 `my-shop`과 같은 5173번을 써요.
- 2강의 `fetch` 옵션(`method`, `headers`, `body`), React 13강의 CORS와 `server.proxy`, React 14강의 `try`와 `catch`, Next.js 5강의 서버 컴포넌트와 `'use client'`를 이어서 써요.
- 터미널은 세 개를 열어요. `~/shop-api`에서 `uv run fastapi dev`를, `~/my-shop`에서 `npm run dev`를 실행하고, 나머지 하나에는 curl을 입력해요. 7파트에서는 `~/next-shop`의 `npm run dev`를 실행할 터미널이 하나 더 필요해요. Windows에서는 Git Bash를 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서와 폴더 준비 |
| 1 · CORS로 막힌 화면 | 3~4 | `fetch` 주소를 FastAPI로 바꾸자 나온 오류, 서버 로그의 `200` |
| 2 · 출처와 CORS 검사 | 5~7 | 검사하는 브라우저와 검사하지 않는 Next 서버, 출처를 비교하는 기준, 허용 헤더 |
| 3 · 방법 1: Vite proxy | 8~10 | `target`과 `rewrite`, 5173번으로 보낸 요청에 FastAPI가 응답하는 과정 |
| 4 · 방법 2: CORSMiddleware | 11~13 | `add_middleware` 설정, 허용한 출처에만 붙는 헤더, JSON POST보다 먼저 가는 OPTIONS |
| 5 · 두 방법 비교 | 14 | proxy와 CORS 비교, `allow_origins=["*"]`의 위험 |
| 6 · 주문 보내기 | 15~18 | 주문 버튼의 POST, `201`과 주문 번호, `400`의 `detail`, React 14강 코드와 비교 |
| 7 · Next.js 서버 컴포넌트 | 19~21 | `getProducts` 주소 변경, CORS 검사 없이 받은 상품, 브라우저 코드와 비교 |
| 8 · 자주 나는 오류 | 22~26 | `/api`를 빼지 않은 404, 한 글자 다른 출처, 꺼진 FastAPI, `headers`가 없는 422, 미들웨어의 위치 |
| 9 · 실제 상황 | 27~29 | 새 상품 등록, 품절 해제 후 주문, 화면을 연 뒤 품절된 상품의 주문 |
| 정리 | 30~32 | 오류 메시지 표, 상황별 코드, FastAPI 1~9강 정리 |

## 핵심 개념

### 실무 상황 (3~4쪽)

상품 목록 화면이 이제 JSON 파일 대신 FastAPI에서 상품을 받아야 해요. `fetch` 주소를 `http://localhost:8000/products`로 바꾸고 새로고침했더니 상품 네 개 대신 "상품을 불러오지 못했어요"가 나왔어요. 화면 개발자는 서버가 고장 났다고 했지만, 서버 로그에는 `"GET /products HTTP/1.1" 200`이 남아 있었어요.

같은 요청을 curl로 보내 보니 상품 네 개가 모두 왔어요. 화면에 나오지 않은 이유는 브라우저의 Console에 적혀 있었어요.

```
Access to fetch at 'http://localhost:8000/products' from origin 'http://localhost:5173' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.
```

### 배우는 내용 (5~6쪽)

CORS(Cross-Origin Resource Sharing)는 다른 출처에서 온 응답을 화면 코드가 읽어도 되는지 서버가 헤더로 알려 주는 규칙이에요. 출처는 주소에서 프로토콜, 호스트, 포트까지를 말해요. 셋 중 하나라도 다르면 다른 출처이고, 경로는 비교하지 않아요. 아래는 화면을 `http://localhost:5173`에서 열었을 때 비교한 결과예요.

| 요청한 주소 | 화면과 출처가 | 다른 부분 |
| --- | --- | --- |
| `http://localhost:5173/api/products` | 같아요 | 없음 (경로만 달라요) |
| `http://localhost:8000/products` | 달라요 | 포트 |
| `http://127.0.0.1:5173/api/products` | 달라요 | 호스트 |
| `https://localhost:5173/api/products` | 달라요 | 프로토콜 |

화면에서 상품을 읽으려면 같은 출처로 요청하도록 Vite를 설정하거나, 서버가 우리 화면의 출처를 허용해야 해요. 두 방법을 차례로 적용한 다음 주문 버튼을 연결해요.

### 필요한 이유 (7쪽)

브라우저에는 로그인한 사이트의 정보가 남아 있어요. 화면 코드가 다른 출처의 응답을 마음대로 읽을 수 있다면, 우연히 연 사이트의 코드가 내 정보를 가져갈 수도 있어요. 그래서 브라우저는 다른 출처의 응답을 기본으로 막고, 서버가 허용한 화면에만 넘겨요.

```mermaid
sequenceDiagram
    participant B as 브라우저<br/>localhost:5173
    participant F as FastAPI<br/>localhost:8000
    B->>F: GET /products<br/>Origin: http://localhost:5173
    F-->>B: 200, 상품 네 개
    Note over B: access-control-allow-origin이<br/>없으면 코드에 넘기지 않아요
```

브라우저는 요청의 `Origin` 헤더에 화면의 출처를 적고, 응답에서 `access-control-allow-origin`을 찾아요. 이 강의에서는 이 헤더를 허용 헤더라고 부를게요. 8강까지 만든 서버는 허용 헤더를 보내지 않아서, 상품이 도착했는데도 `fetch`는 `TypeError: Failed to fetch`로 실패했어요.

curl, Vite, Next 서버는 이 검사를 하지 않아요. CORS를 설정해도 curl로 보낸 주문은 그대로 저장되니, 누가 보낸 요청인지는 13강의 로그인으로 확인해야 해요.

### Vite proxy로 같은 출처 만들기 (8~10쪽)

```mermaid
flowchart LR
    B["브라우저"] -->|"/api/products<br/>같은 출처"| V["Vite :5173"]:::hot
    V -->|"/products<br/>서버끼리 전달"| F["FastAPI :8000"]
```

화면은 5173번의 Vite 개발 서버에서 받았어요. 상품도 5173번에 요청하고 Vite가 FastAPI에 전달하게 하면, 같은 출처로 보낸 요청이라 브라우저가 검사하지 않아요. React 13강의 proxy는 경로를 그대로 전달했지만, FastAPI의 주소에는 `/api`가 없으니 `rewrite`로 `/api`를 빼고 전달해요. 서버 코드는 고치지 않아요.

```ts
// my-shop/vite.config.ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        rewrite: (path) => path.replace("/api", ""),
      },
    },
  },
});
```

### CORSMiddleware로 출처 허용하기 (11~13쪽)

서버가 응답에 허용 헤더를 붙이는 방법이에요. 미들웨어는 모든 요청과 응답을 처리할 때 함께 실행되는 코드라서, 경로 함수를 하나씩 고치지 않아도 돼요.

```python
# shop-api/main.py (8강에서 추가한 줄만)
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

허용 헤더는 `allow_origins`에 적은 출처에서 온 요청에만 붙어요. 3000번에서 요청하면 상태 코드는 똑같이 `200`이지만 허용 헤더가 없어요. `Origin`과 `allow_origins`의 값을 문자 그대로 비교하기 때문에, 끝에 `/`를 하나 더 적어도 다른 출처로 봐요.

`Content-Type: application/json`을 붙인 POST를 다른 출처로 보낼 때는 브라우저가 `OPTIONS` 요청을 먼저 보내요. 이 요청을 사전 요청(preflight)이라고 해요. 서버가 출처, 메서드, 헤더를 모두 허용한다고 응답한 뒤에야 POST가 가요.

### 주문 버튼 연결하기 (15~18쪽)

`ProductCard`의 주문 버튼은 `/api/orders`로 POST를 보내고, 응답의 상태 코드에 따라 카드에 다른 문구를 보여 줘요.

| 서버의 응답 | 카드에 보이는 문구 | 문구를 정하는 곳 |
| --- | --- | --- |
| `201`과 새 주문 | 1번 주문을 받았어요 | 화면. 응답의 `id`를 넣어요 |
| `400`과 `detail` | 볼펜 상품은 품절이에요 | 서버. 6강에서 `HTTPException`에 적었어요 |
| 본문이 빈 `502` (FastAPI가 꺼짐) | 주문을 보내지 못했어요 | 화면. `res.json()`이 실패해서 `catch`가 실행돼요 |

화면의 품절 표시는 상품을 받았을 때의 값이에요. 그 뒤에 품절되면 화면에는 주문 버튼이 그대로 남아 있으니, 주문을 저장하기 전에 서버가 품절인지 다시 확인해야 해요.

### 서버 컴포넌트에서 요청하기 (19~21쪽)

| | 서버 컴포넌트 | 브라우저 코드 (Vite 앱, `'use client'`) |
| --- | --- | --- |
| 실행되는 곳 | Next 서버 (3000번) | 브라우저 |
| FastAPI에 바로 요청할 때 | CORS 검사 없음 | 허용 헤더가 있어야 응답을 읽어요 |
| `fetch` 주소 | `"http://localhost:8000/products"` | `"/api/products"`(proxy) 또는 FastAPI의 전체 주소 |
| 알맞은 일 | 처음 보여 줄 상품 목록 | 버튼을 눌러 보내는 주문 |

Next.js의 `getProducts`는 서버 컴포넌트가 호출하니 Next 서버가 요청을 보내요. 그래서 `CORSMiddleware`를 추가하기 전의 8강 서버에 요청해도 상품이 와요. 반면 같은 앱에서도 `'use client'`를 적은 컴포넌트가 8000번에 바로 요청하면, 3000번 화면이 보낸 요청이라 브라우저가 응답을 막아요.

### 장단점 (14쪽)

| | Vite proxy | CORSMiddleware |
| --- | --- | --- |
| 고치는 파일 | `vite.config.ts` | `main.py` |
| JSON 주문을 보낼 때 | POST 한 번 | OPTIONS가 먼저 가고 POST가 가요 |
| `npm run build`로 배포한 뒤 | 개발 서버의 설정이라 없어져요 | 그대로 동작해요 |
| 잘못 설정했을 때 | `/api`를 빼지 않으면 `404` | `200`이 오는데도 화면에서 실패해요 |
| 주의할 점 | 배포할 곳에서 주소를 따로 연결해야 해요 | 화면의 주소가 바뀌면 `allow_origins`도 고쳐요 |

`allow_origins=["*"]`를 쓰면 출처를 하나씩 적지 않아도 되지만, 어느 사이트의 화면 코드든 우리 API의 응답을 읽을 수 있게 돼요.

### 선택 기준 (14, 31쪽)

- 내 컴퓨터에서 Vite 앱을 개발할 때는 proxy를 써요. `fetch` 주소에 서버의 포트를 적지 않아도 돼요.
- 화면과 API를 서로 다른 주소로 배포하면 `CORSMiddleware`에 화면의 출처를 하나씩 적어요.
- Next.js에서 처음 보여 줄 데이터라면 서버 컴포넌트에서 요청해요. 이때는 proxy도 CORS 설정도 필요 없어요.

완성 코드에는 둘 다 들어 있어서, 화면은 proxy로 요청하고 서버는 5173번을 허용해요. 배포하는 방법은 이 과목에서 다루지 않아요.

## 실습

### 1. my-shop 만들고 서버 실행하기 (2쪽)

Vite 프로젝트를 새로 만들어요. React 2강과 5강에서 한 일을 명령으로 모았어요. `Ok to proceed? (y)`가 나오면 `y`를 입력해요.

```bash
cd ~
npm create vite@latest my-shop -- --template react-ts --no-interactive
cd ~/my-shop
npm install
npm install tailwindcss @tailwindcss/vite
```

[시작 파일](./start/)을 받아 압축을 풀고 `my-shop`에 덮어써요. Windows에서 `unzip: command not found`가 나오면 `mkdir -p ~/shop-start`를 먼저 실행하고, `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔요.

```bash
cd ~
unzip -o ~/Downloads/137-fastapi-frontend-start.zip -d ~/shop-start
cp -R shop-start/my-shop/. my-shop/
```

8강에서 등록한 상품과 주문이 남아 있으면 카드 수와 주문 번호가 달라지니, 테이블을 처음 상태로 되돌려요. **이때 `products`와 `orders`의 데이터가 모두 지워져요.**

```bash
cd ~/shop-api
docker exec -i my-pg psql -U postgres -d shop_demo < ~/shop-start/shop-api/shop.sql
```

첫 번째 터미널에서는 `~/shop-api`로 이동해 `uv run fastapi dev`를, 두 번째 터미널에서는 `~/my-shop`으로 이동해 `npm run dev`를 실행해요. Vite가 알려 준 주소가 `http://localhost:5173/`인지 확인하세요. 5174번이면 5173번을 쓰는 다른 개발 서버를 종료하고 다시 실행해요. 아래의 curl은 모두 세 번째 터미널에서 실행해요.

### 2. CORS 오류 확인하기 (1파트)

VS Code에서 `my-shop` 폴더를 열어요. 시작 파일이 요청하는 `/api/products.json`은 FastAPI에 없어서 아직 상품이 나오지 않아요. `src/components/ProductList.tsx`의 `loadProducts`에서 `fetch` 한 줄을 아래처럼 바꿔요. `{ cache: "no-cache" }`도 지워요.

```tsx
        const res = await fetch("http://localhost:8000/products");
```

`http://localhost:5173`을 새로고침하면 "상품을 불러오지 못했어요"가 나오고, F12의 Console에 `has been blocked by CORS policy`가 보여요. 같은 요청을 curl로도 보내요. 브라우저처럼 `Origin` 헤더를 붙여요.

```bash
curl -i localhost:8000/products -H 'Origin: http://localhost:5173'
```

```
HTTP/1.1 200 OK
date: Wed, 23 Dec 2026 04:28:03 GMT
server: uvicorn
content-length: 225
content-type: application/json

[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},{"id":2,"name":"볼펜","price":5000,"soldOut":true},{"id":3,"name":"필통","price":5500,"soldOut":false},{"id":4,"name":"가위","price":4800,"soldOut":false}]
```

`200`과 상품이 왔지만 `access-control-allow-origin` 헤더가 없어요.

### 3. Vite proxy 설정하기 (3파트)

`vite.config.ts`를 핵심 개념의 코드처럼 고치고 저장하면, `npm run dev` 터미널에 `[vite] server restarted.`가 나오고 Vite가 다시 시작해요. `ProductList.tsx`의 주소도 `fetch("/api/products")`로 바꿔요.

브라우저를 새로고침하면 상품 카드 네 장이 나와요. 데이터베이스의 상품에는 `category`가 없어서 문구나 소품 버튼을 누르면 "찾는 상품이 없어요"가 나오니, 전체를 선택한 채로 봐요. `curl localhost:5173/api/products`를 실행해도 같은 상품이 와요. FastAPI 로그에는 `/api`가 빠진 `"GET /products HTTP/1.1" 200`이 남아요.

### 4. CORSMiddleware 추가하기 (4파트)

`main.py`에 핵심 개념의 코드를 추가하고 저장해요. `fastapi dev`가 서버를 자동으로 다시 시작해요. 실습 2의 curl을 다시 보내면 응답에 `access-control-allow-origin: http://localhost:5173`과 `vary: Origin`이 추가돼 있어요. `Origin`을 `http://localhost:3000`으로 바꾸면 `200`은 오지만 `access-control-allow-origin`이 없어요. 브라우저가 JSON POST보다 먼저 보내는 사전 요청도 curl로 보내요.

```bash
curl -i -X OPTIONS localhost:8000/orders -H 'Origin: http://localhost:5173' -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type'
```

`200 OK`와 함께 `access-control-allow-origin: http://localhost:5173`, `access-control-allow-methods: DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT, QUERY`, `access-control-allow-headers: content-type`이 와요. 출처를 3000번으로 바꾸면 `400 Bad Request`와 `Disallowed CORS origin`이 와요.

### 5. 주문 버튼 추가하기 (6파트)

`src/components/ProductCard.tsx`의 맨 위에 `import { useState } from "react";`를 추가해요. `id`와 `onAdd`는 이미 props로 받고 있어요. 함수 안에는 결과 문구를 저장할 state 두 개와 `handleOrder`를 추가해요.

```tsx
function ProductCard({ id, name, price, soldOut, onAdd }: ProductCardProps) {
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleOrder() {
    setMessage(null);
    setError(null);
    try {
      const res = await fetch("/api/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ productId: id, qty: 1 }),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data.detail);
        return;
      }
      setMessage(`${data.id}번 주문을 받았어요`);
      onAdd(id);
    } catch (err) {
      console.error(err);
      setError("주문을 보내지 못했어요");
    }
  }
```

담기 버튼의 `onClick={() => onAdd(id)}`를 `onClick={handleOrder}`로 바꾸고, 버튼에 적힌 `담기`도 `주문`으로 바꿔요. 카드 맨 아래에는 결과 문구를 추가해요. 고친 파일 전체는 [ProductCard.tsx](tools/front/end/my-shop/src/components/ProductCard.tsx)에서 볼 수 있어요.

```tsx
      {message && <p className="mt-3 font-bold text-green-700">{message}</p>}
      {error && (
        <p className="mt-3 rounded-xl bg-red-50 p-3 font-bold text-red-700">
          {error}
        </p>
      )}
```

`my-cafe`를 5173번에서 실행했을 때 담은 상품이 장바구니에 남아 있으면 비우기를 먼저 눌러요. 브라우저가 출처마다 장바구니를 저장해서 같은 5173번인 `my-shop`에도 나와요. 이제 스프링노트의 주문을 누르면 카드 아래에 "1번 주문을 받았어요"가 나오고 위쪽의 장바구니가 1개로 바뀌어요. 버튼이 보내는 요청을 curl로도 보내요.

```bash
curl -i -X POST localhost:5173/api/orders -H "Content-Type: application/json" -d '{"productId": 1, "qty": 1}'
```

`201 Created`와 `{"id":2,"productId":1,"qty":1,"status":"접수"}`가 와요. 버튼으로 보낸 주문이 1번이라 이번 주문은 2번이에요. `productId`를 품절된 볼펜의 2로 바꾸면 `400 Bad Request`와 `{"detail":"볼펜 상품은 품절이에요"}`가 와요.

### 6. next-shop 만들고 연결하기 (7파트)

Next.js 프로젝트를 새로 만들고, 실습 1에서 압축을 푼 시작 파일을 덮어써요. 질문이 나오면 추천 기본값인 "Yes, use recommended defaults"를 골라요.

```bash
cd ~
npx create-next-app@latest next-shop
cp -R shop-start/next-shop/. next-shop/
```

`~/next-shop/data/products.ts`에서 `fetch`의 주소를 `"http://localhost:8000/products"`로 바꾸고, `~/next-shop`에서 `npm run dev`를 실행해요. `~/next-cafe`의 개발 서버가 3000번을 쓰고 있으면 먼저 종료해요.

```bash
curl -s localhost:3000/products | grep -o "가위"
```

`가위`가 두 줄 나와요. 하나는 화면에 보이는 상품 이름이고, 다른 하나는 브라우저가 이어서 쓸 데이터에 들어 있어요. FastAPI 로그에는 Next 서버가 보낸 `"GET /products HTTP/1.1" 200`이 남아요.

### 변형 해 보기 (9파트)

관리자가 새 상품인 지우개를 등록한 다음 고객이 `my-shop` 화면을 새로고침하는 상황이에요. 화면 코드를 고치지 않아도 다섯 번째 카드가 나와요.

```bash
curl -i -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
```

`201 Created`와 `{"id":5,"name":"지우개","price":5200,"soldOut":false}`가 와요.

이어서 `PUT /products/2`로 볼펜의 `soldOut`을 `false`로 바꾸고(명령은 28쪽) 새로고침하면 볼펜에도 주문 버튼이 생겨요. 화면을 그대로 둔 채 `soldOut`을 다시 `true`로 바꾼 뒤 볼펜의 주문을 누르면, `400`과 함께 "볼펜 상품은 품절이에요"가 나와요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `curl -i localhost:8000/products -H 'Origin: http://localhost:5173'` | 브라우저처럼 출처를 붙여 요청하고 허용 헤더를 확인해요 |
| `curl -i -X OPTIONS 주소 -H 'Origin: …' -H 'Access-Control-Request-Method: POST'` | 브라우저가 보내는 사전 요청을 직접 보내요 |
| `"/api": { target: "http://localhost:8000", rewrite: (path) => path.replace("/api", "") }` | Vite가 `/api`를 빼고 8000번에 전달해요 |
| `app.add_middleware(CORSMiddleware, allow_origins=[...], allow_methods=["*"], allow_headers=["*"])` | 적어 둔 출처의 요청에 허용 헤더를 붙여요 |
| `fetch("http://localhost:8000/products")` (서버 컴포넌트) | Next 서버가 FastAPI에 요청해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.` | 다른 출처(8000번)에 요청했고, 응답에 허용 헤더가 없어요 | `fetch("/api/products")`로 proxy를 쓰거나 `allow_origins`에 화면의 출처를 적어요 |
| `{"detail":"Not Found"}` (404), FastAPI 로그에 `GET /api/products` | proxy가 `/api`를 붙인 채 전달했어요 | `rewrite: (path) => path.replace("/api", "")`를 추가해요 |
| `200`인데 `access-control-allow-origin`이 없어요 | `allow_origins` 끝에 `/`를 붙였거나, 화면을 `127.0.0.1:5173`이나 5174번으로 열었어요 | `npm run dev`가 알려 준 주소와 `allow_origins`를 똑같이 맞춰요. Mac에서는 `127.0.0.1:5173`에 아예 연결되지 않기도 해요 |
| `502 Bad Gateway`와 `http proxy error: /products`, Next 터미널의 `⨯ [TypeError: fetch failed]`, `ECONNREFUSED` | FastAPI가 꺼져 있어요 | `~/shop-api`에서 `uv run fastapi dev`를 실행하고, 화면을 새로고침하거나 다시 시도를 눌러요 |
| `422 Unprocessable Content`, `Input should be a valid dictionary or object to extract fields from` | `fetch`에 `headers`가 없어서 본문이 `text/plain`으로 갔어요. `detail`이 목록이라 화면 전체가 비고 Console에 `Objects are not valid as a React child`가 나와요 | `headers: { "Content-Type": "application/json" }`을 추가해요 |
| `{"detail":"볼펜 상품은 품절이에요"}` (400) | 화면을 연 뒤에 품절됐어요 | 새로고침해서 최신 상품을 받아요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/                   시작 파일. 8강의 완성 코드와, React 14강과 Next.js 6강의 완성 코드를 쇼핑몰로 바꾼 것
slides/                  순서와 파트 구분은 deck.json, 한 장에 HTML 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  setup.sh               shop-api, my-shop, next-shop 세 프로젝트를 $WORK(기본 /tmp/l137)에 만들어요
  demo.py                FastAPI, Vite, Next를 실행하고 curl 결과를 out/res.json에 저장해요
  gen.py                 슬라이드 생성 (base.py, slides.py, slides2.py를 읽어요)
  layout_check.py        글과 창이 화면을 벗어나거나 겹치는지 브라우저 없이 계산해요
  front/end/             9강의 완성 코드
fastapi-frontend-slides.html  배포용 HTML. 같은 이름의 .pdf는 슬라이드 PDF
```

`tools/setup.sh`, `tools/demo.py`, `tools/gen.py slides`, `tools/layout_check.py slides`, `tools/verify.py` 차례로 실행한 다음 `../tools`의 `check.js`, `build_player.js`, `export.js`로 HTML과 PDF를 만들어요.

- 시작 코드는 8강 완성 코드이고, 완성 코드와의 차이는 `CORSMiddleware` 불러오기 한 줄과 `add_middleware` 여섯 줄이에요. `demo.py`는 `shop.sql`로 `products`와 `orders` 테이블을 지우고 다시 만드니, 수업용 데이터가 있는 데이터베이스에서는 실행하지 마세요. 27~29쪽은 한 데이터베이스를 이어서 써요. 포트나 컨테이너가 다르면 `API_PORT`, `VITE_PORT`, `NEXT_PORT`, `PG_PORT`, `PG_CONTAINER`로 바꿔요.
- 끝에 `/`를 붙인 `allow_origins`(23쪽)와 맨 아래에 둔 `add_middleware`(26쪽)는 `demo.py`가 완성 코드를 고쳐서 실행한 서버예요.
- 버전: FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1, Node.js v26.14.0, Vite 8.4.5, React 19.3.1, Next.js 16.5.1(Turbopack).
- 2026-12-23에 `postgres:18` 컨테이너(PostgreSQL 18.6)로 터미널 출력을 모두 다시 실행했어요. 실제 포트는 8031, 5181, 3031, 55480이었고 슬라이드에는 8000, 5173, 3000, 5432로 적었어요. 경로는 `/Users/haneul`로 맞췄어요.
- 같은 날 실제 Chromium에서 CORS 차단, proxy로 받은 카드 네 장, 주문 성공과 품절 400, headers를 뺀 422, FastAPI를 끈 주문을 확인했어요. 슬라이드의 브라우저 화면과 Console(3·16·17·24·27~29쪽)은 다시 그린 그림이고, 분류 버튼과 장바구니 목록은 뺐어요.
- 완성 코드는 `npx tsc -p tsconfig.app.json --noEmit`, `npm run build`(my-shop)와 `npx tsc --noEmit`(next-shop)을 통과했어요(`out/res.json`의 `checks`).
- Next.js Route Handler로 proxy를 만드는 방법은 노트에 이름만 적었어요. 쿠키, 인증, `credentials`, 배포와 환경 변수, TanStack Query, Server Actions는 다루지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 8강 · PostgreSQL에 저장하기](../136-fastapi-postgres) · [커리큘럼](../README.md) · [다음: FastAPI 10강 · 재시도와 중복 방지 →](../178-retry-idempotency)

<!-- /curriculum:nav -->
