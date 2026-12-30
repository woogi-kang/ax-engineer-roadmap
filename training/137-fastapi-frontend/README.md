# FastAPI 9강 · React와 Next.js에 붙이기

> 8강에서 상품과 주문을 PostgreSQL에 저장하는 `~/shop-api`를 만들었어요. 이번에는 그 API를 React 14강의 `~/my-shop` 상품 목록과 Next.js 6강의 `~/next-shop`에 붙여요. React 앱의 `fetch` 주소를 `http://localhost:8000/products`로 바꾸면 서버 터미널에는 200이 찍히는데 브라우저는 CORS로 막아요. 같은 출처로 부르게 Vite proxy에 다리를 놓는 길과, FastAPI에 `CORSMiddleware`로 허락 표시를 다는 길을 차례로 해 보고 둘을 비교해요. 상품 카드에 주문 버튼을 붙여 POST를 보내고, 서버가 거절한 이유(`detail`)를 화면에 보여 줘요. 마지막으로 Next.js의 서버 컴포넌트는 CORS 없이 FastAPI에 묻는다는 것을 확인하고, 1강부터 9강까지를 한 장으로 정리해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/137-fastapi-frontend/fastapi-frontend-slides.html) · [PDF 받기](https://axroadmap.com/decks/137-fastapi-frontend/fastapi-frontend-slides.pdf) | [FastAPI 8강 · PostgreSQL에 저장하기](../136-fastapi-postgres) | [FastAPI 10강 · 재시도와 중복 방지](../178-retry-idempotency) |

<!-- /curriculum:top -->

## 학습 목표

- 서버 터미널에 200이 찍혔는데도 브라우저가 막는 까닭을 출처(프로토콜, 호스트, 포트)와 `access-control-allow-origin` 헤더로 설명해요.
- `curl -i`에 `-H 'Origin: http://localhost:5173'`을 붙여 허락 표시가 붙는지 직접 확인해요.
- `vite.config.ts`의 `proxy`에 `target`과 `rewrite`를 적어 `/api/products`를 FastAPI의 `/products`로 넘겨요.
- `CORSMiddleware`의 `allow_origins`, `allow_methods`, `allow_headers`를 적고, JSON POST 앞에 브라우저가 보내는 OPTIONS(사전 요청)를 읽어요.
- 개발할 때는 proxy, 화면과 API 주소가 다른 배포에서는 CORS를 쓰는 이유를 말해요. `allow_origins=["*"]`가 왜 위험한지도 말해요.
- 상품 카드의 주문 버튼에서 `fetch`로 POST를 보내고, 201이면 주문 번호를, 400이면 서버의 `detail`을 화면에 보여 줘요.
- 서버 컴포넌트의 `fetch`는 Next 서버에서 돌아 CORS가 없다는 것을 서버 터미널로 확인해요.

## 시작하기 전에

- 8강의 끝 코드 `~/shop-api`(FastAPI, psycopg, `Depends(get_conn)`)와 Docker와 데이터베이스 7강의 `my-pg` 컨테이너(`shop_demo`)를 그대로 써요. 컨테이너가 꺼져 있으면 `docker start my-pg`로 켜요. 표는 실습 1에서 처음 상태로 되돌리고 시작해요.
- React 2강에서 만들고 React 14강까지 고친 `~/my-shop`(Vite, React, TypeScript, Tailwind CSS)를 써요. React 14강의 끝 모양, 그러니까 `ProductList`가 `loading` `error` `tryCount` state를 갖고 `/api/products.json`을 `fetch`하는 모양에서 시작해요. React 13강의 `~/cafe-server` 파이썬 서버는 이번에 쓰지 않아요. 그 서버도 8000번을 쓰니 켜져 있으면 `Ctrl+C`로 꺼요.
- Next.js 6강 끝 모양의 `~/next-shop`(Next.js 16.5.1)를 써요. `data/products.ts`의 `getProducts`가 파이썬 서버에 `fetch`하는 모양이에요. Next.js 11강부터는 `getProducts`에 `fetch`가 없으니, 11강이나 그 뒤까지 고친 폴더는 남겨 두고 실습 6에서 새로 만들어요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아요. zip을 풀면 `shop-api`(`main.py`, `shop.sql`), `my-shop`, `next-shop` 폴더가 나와요. 안에 든 파일을 같은 이름의 폴더에 덮어써요. 폴더부터 없으면 `shop-api`는 [3강 실습 1번](../131-fastapi-first)과 [8강 실습 2번](../136-fastapi-postgres)으로, `my-shop`는 [React 2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 쳐서 먼저 만들어요.
- 2강의 `fetch` 두 번째 칸(`method`, `headers`, `body`)과 `res.ok`, React 13강의 CORS와 `server.proxy`, React 14강의 `try` `catch`와 error state, Next.js 5강의 서버 컴포넌트와 `'use client'`를 배운 것으로 써요.
- 터미널은 세 개를 써요. `~/shop-api`에서 `uv run fastapi dev`, `~/my-shop`에서 `npm run dev`, 나머지 하나는 curl을 치는 고객 터미널이에요. 7파트에서는 `~/next-shop`의 `npm run dev`를 하나 더 켜요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 막히나요 | 3~4 | React 앱의 주소를 FastAPI로 바꾸면 CORS 오류, 서버 터미널에는 200 |
| 2 · 큰 그림 | 5~7 | 브라우저(5173), FastAPI(8000), Next 서버(3000), 출처 세 칸, 브라우저가 보는 허락 표시 |
| 3 · 길 하나: Vite proxy | 8~10 | Vite가 대신 다녀오는 그림, `target`과 `rewrite`, 5173번에 물으면 FastAPI가 답하는 것 |
| 4 · 길 둘: CORSMiddleware | 11~13 | `add_middleware` 여덟 줄, 목록에 있는 출처에만 붙는 허락 표시, JSON POST 앞의 OPTIONS |
| 5 · 두 길 비교 | 14 | proxy와 CORS 비교표, `allow_origins=["*"]` |
| 6 · 주문 보내기 | 15~18 | 주문 버튼의 `fetch` POST, 201과 주문 번호, 400의 `detail`을 빨간 칸에, React 14강과 비교 |
| 7 · Next.js 서버 컴포넌트 | 19~21 | `getProducts` 주소 한 줄, CORS 없이 받는 Next 서버, 서버 컴포넌트와 브라우저 코드 비교 |
| 8 · 자주 나는 오류 | 22~26 | `/api`를 안 뗀 404, 끝 슬래시와 `127.0.0.1`, FastAPI가 꺼진 ECONNREFUSED, headers 빠진 422, 맨 아래에 둔 미들웨어 |
| 9 · 실제 상황 | 27~29 | 지우개 추가, 볼펜 품절 풀고 주문, 화면을 연 사이 다시 품절이 된 400 |
| 정리 | 30~32 | 막힐 때 보는 표, 언제 쓰나요, FastAPI 1~9강 지도 |

## 핵심 개념

### 서버는 200을 줬는데 왜 화면은 실패할까요? (1~2파트)

```mermaid
sequenceDiagram
    participant B as 브라우저<br/>화면은 localhost:5173
    participant F as FastAPI<br/>localhost:8000
    B->>F: GET /products, Origin: http://localhost:5173
    F-->>B: 200 + 상품 + (허락 표시?)
```

- 화면을 받은 곳과 다른 출처에 `fetch`하면 브라우저가 CORS 검사를 해요. 출처는 주소의 앞 세 칸, 프로토콜과 호스트와 포트예요. 경로는 보지 않아요.
- 브라우저는 `Origin` 헤더에 화면의 출처를 적어 보내고, 응답에서 `access-control-allow-origin`을 찾아요. 이 줄이 없으면 답이 왔어도 코드에 넘기지 않고 `TypeError: Failed to fetch`로 끝내요.
- 그래서 서버 터미널에는 `"GET /products HTTP/1.1" 200`이 찍혀요. 서버는 답했고, 막은 쪽은 브라우저예요.
- curl과 서버(Next 서버, Vite)는 이 검사를 하지 않아요. CORS는 내가 연 화면의 코드가 다른 사이트의 답을 몰래 읽지 못하게 브라우저가 거는 규칙이에요.

| 화면 출처 `http://localhost:5173`에서 부른 주소 | 같은 출처? | 다른 칸 |
| --- | --- | --- |
| `http://localhost:5173/api/products` | 같아요 | 없어요 (경로만 달라요) |
| `http://localhost:8000/products` | 달라요 | 포트 |
| `http://127.0.0.1:5173/api/products` | 달라요 | 호스트 글자 |
| `https://localhost:5173/api/products` | 달라요 | 프로토콜 |

### 같은 출처로 부르려면 어떻게 하나요? (3파트, Vite proxy)

```mermaid
flowchart LR
    B["브라우저"] -->|"/api/products<br/>같은 출처, 검사 없음"| V["Vite :5173"]:::hot
    V -->|"/products<br/>서버끼리, 검사 없음"| F["FastAPI :8000"]
```

React 13강의 proxy는 `/api/products.json`을 그대로 파이썬 서버에 넘겼어요. FastAPI의 주소에는 `/api`가 없어서, 넘기기 전에 `rewrite`로 앞의 `/api`를 떼요. 서버 코드는 바꾸지 않아요.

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

### 서버가 허락하려면 어떻게 하나요? (4파트, CORSMiddleware)

```python
# shop-api/main.py (8강에서 더한 줄만)
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

- 미들웨어는 모든 요청과 응답이 지나가는 문이에요. 경로 함수를 고치지 않아도 모든 응답에 허락 표시가 붙어요.
- `allow_origins`에 적은 출처의 요청에만 `access-control-allow-origin`이 붙어요. 3000번 같은 다른 출처는 200이 와도 허락 표시가 없어요.
- `Content-Type: application/json`을 붙인 POST를 다른 출처로 보내면, 브라우저는 먼저 `OPTIONS` 요청(사전 요청, preflight)으로 되는지 물어요. CORSMiddleware가 200과 `access-control-allow-methods`, `access-control-allow-headers`로 답하면 그제야 진짜 POST가 가요.

### 두 길은 언제 쓰나요? (5파트)

proxy는 화면 쪽 설정(`vite.config.ts`)이라 서버를 안 고치고, 브라우저 입장에서 같은 출처라 검사도 OPTIONS도 없어요. 다만 `npm run dev`의 개발 서버 설정이라 `npm run build`로 만든 파일을 배포하면 proxy가 없어요. CORSMiddleware는 서버가 다는 헤더라 어디서나 그대로 동작해요.

개발할 때는 proxy로 같은 출처를 만들고, 화면과 API 주소가 다른 채로 배포하면 서버가 CORS 허락 표시를 달아요. 배포는 이 과목에서 다루지 않아요. `allow_origins=["*"]`는 아무 사이트의 화면이나 우리 API의 답을 읽게 하니, 허락할 출처를 하나씩 적어요. 오늘 끝 코드는 화면이 proxy로 부르고, 서버도 5173을 허락해 두는 모양이에요.

### 주문 버튼은 무엇을 보내나요? (6파트)

`ProductCard.tsx`의 `handleOrder`가 보내요. 코드 전체는 아래 실습 5에 있어요.

- 2강에서 node로 보낸 `fetch` POST와 같은 모양이에요(`method`, `headers`, `body`). 주소가 `/api/orders`라서 proxy를 타고 FastAPI의 `/orders`로 가요.
- 201이면 응답의 `id`로 "1번 주문을 받았어요"를 보여 주고 머리말의 잔 수를 올려요. 400이면 서버가 6강의 `HTTPException`에 적은 `detail` 글자를 그대로 빨간 칸에 보여 줘요.
- React 14강의 상품 받기와 틀이 같아요. 다른 점은 보내는 본문이 있다는 것과, 실패 글자를 서버가 정한다는 거예요. FastAPI가 꺼져 있으면 Vite가 본문이 빈 502를 줘서 `res.json()`이 실패하고 `catch`로 가요.

### 서버 컴포넌트는 왜 CORS가 없을까요? (7파트)

| | 서버 컴포넌트 (Next 서버) | 브라우저 코드 (Vite 앱, `'use client'`) |
| --- | --- | --- |
| 실행되는 곳 | Next 서버 (3000) | 브라우저 (화면의 출처) |
| FastAPI에 바로 물으면 | 검사 없음 | CORS 검사, 허락 표시가 있어야 받아요 |
| `fetch` 주소 | `"http://localhost:8000/products"` 끝까지 | `"/api/products"`(proxy) 또는 허락 받은 주소 |
| 잘 맞는 일 | 처음 그릴 상품 목록 | 누를 때 보내는 주문, 검색칸 |

`getProducts`는 서버 컴포넌트에서 불려서 Next 서버가 FastAPI에 물어요. 서버끼리라서 `Origin` 헤더도 검사도 없어요. 그래서 CORSMiddleware를 달기 전인 8강 서버로도 Next 화면에는 상품이 나와요.

## 실습

### 1. 표를 되돌리고 세 터미널 켜기

8강에서 넣은 상품과 주문이 남아 있으면 카드 수와 주문 번호가 아래 화면과 달라요. `shop.sql`을 다시 넣어 처음 상태로 만들어요.

```bash
cd ~/shop-api
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
```

첫 터미널은 `~/shop-api`에서 `uv run fastapi dev`, 둘째 터미널은 `~/my-shop`에서 `npm run dev`를 쳐요. 세 번째는 고객 터미널이에요. 아래 curl은 모두 여기서 쳐요.

### 2. 막히는 장면 보기 (1파트)

`src/components/ProductList.tsx`의 `loadProducts`에서 `fetch` 한 줄을 바꾸고(`{ cache: "no-cache" }`도 지워요) 저장한 뒤 브라우저(`http://localhost:5173`)를 새로고침해요.

```tsx
        const res = await fetch("http://localhost:8000/products");
```

화면에 "상품을 불러오지 못했어요"가 뜨고, F12 Console에 `has been blocked by CORS policy`가 보여요. 브라우저가 보낸 요청을 curl로 똑같이 보내 봐요.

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

200이고 상품도 다 왔지만 `access-control-allow-origin` 줄이 없어요.

### 3. 길 하나: Vite proxy (3파트)

`vite.config.ts`를 위 핵심 개념의 모양으로 고치고 저장해요. `npm run dev` 터미널에 Vite가 스스로 다시 켜졌다는 줄이 나와요.

```
1:28:11 PM [vite] vite.config.ts changed, restarting server...
1:28:11 PM [vite] server restarted.
```

`ProductList.tsx`의 주소는 `/api/products`로 바꿔요.

```tsx
        const res = await fetch("/api/products");
```

브라우저를 새로고침하면 상품 카드 네 장이 그려져요. 데이터베이스의 상품에는 `category`가 없어서 문구, 차, 소품 버튼을 누르면 "찾는 상품이 없어요"가 떠요. 오늘은 전체로 두고 봐요. `curl localhost:5173/api/products`로 물어도 같은 상품 네 개를 FastAPI가 답해요.

FastAPI 터미널에는 `/api`가 떨어진 `"GET /products HTTP/1.1" 200`이 찍혀요.

### 4. 길 둘: CORSMiddleware (4파트)

`main.py`에 위 핵심 개념의 줄을 더하고 저장해요. `fastapi dev`가 바뀐 파일을 보고 서버를 다시 켜요. 같은 curl을 다시 보내면 응답 헤더에 두 줄이 늘어요.

```
access-control-allow-origin: http://localhost:5173
vary: Origin
```

`Origin`을 `http://localhost:3000`으로 바꿔 보내면 200이지만 `access-control-allow-origin` 줄이 없어요. 브라우저가 JSON POST 앞에 보내는 사전 요청도 보내 봐요.

```bash
curl -i -X OPTIONS localhost:8000/orders -H 'Origin: http://localhost:5173' -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type'
```

`HTTP/1.1 200 OK`와 함께 `access-control-allow-origin: http://localhost:5173`, `access-control-allow-methods: DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT, QUERY`, `access-control-allow-headers: content-type`, `access-control-max-age: 600`이 와요. FastAPI 터미널에는 `"OPTIONS /orders HTTP/1.1" 200`이 찍혀요. 출처를 3000번으로 바꾸면 `400 Bad Request`와 `Disallowed CORS origin`이 와요.

### 5. 주문 버튼 붙이기 (6파트)

`src/components/ProductCard.tsx` 맨 위에 `import { useState } from "react";`를 더해요. `id`와 `onAdd`는 이미 props로 받고 있어요. 함수 안에는 결과 글자를 담을 state 둘과 `handleOrder`를 넣어요.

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

담기 버튼은 주문 버튼으로 바꾸고, 카드 맨 아래에 결과 글자 두 줄을 더해요. 고친 파일 전체는 [tools/front/end/my-shop/src/components/ProductCard.tsx](tools/front/end/my-shop/src/components/ProductCard.tsx)에 있어요.

```tsx
      {soldOut ? (
        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>
      ) : (
        <button
          className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white"
          onClick={handleOrder}
        >
          주문
        </button>
      )}
      {message && <p className="mt-3 font-bold text-green-700">{message}</p>}
      {error && (
        <p className="mt-3 rounded-xl bg-red-50 p-3 font-bold text-red-700">
          {error}
        </p>
      )}
```

스프링노트의 주문을 누르면 카드 아래에 "1번 주문을 받았어요"가 뜨고 머리말이 "장바구니 1개"이 돼요. `ProductList.tsx`는 더 고치지 않아요. 버튼이 보내는 요청은 이것과 같아요.

```bash
curl -i -X POST localhost:5173/api/orders -H "Content-Type: application/json" -d '{"productId": 1, "qty": 1}'
```

`HTTP/1.1 201 Created`와 본문 `{"id":2,"productId":1,"qty":1,"status":"접수"}`가 와요. 버튼으로 넣은 주문이 1번이라 이번에는 2번이에요. 화면의 번호가 이 `id`예요.

품절인 볼펜(2번)를 보내면 400과 이유가 와요. 이 `detail`이 카드 아래 빨간 칸에 그대로 떠요.

```bash
curl -i -X POST localhost:5173/api/orders -H "Content-Type: application/json" -d '{"productId": 2, "qty": 1}'
```

```
HTTP/1.1 400 Bad Request
(헤더는 줄였어요)

{"detail":"볼펜 상품은 품절이에요"}
```

### 6. Next.js 서버 컴포넌트 (7파트)

Next.js 11강이나 그 뒤까지 고친 `~/next-shop`가 있으면 이름을 바꿔 남겨 두고 새로 만들어요. 묻는 말에는 추천 기본값을 고르고, 시작 파일의 `next-shop`를 덮어써요. Windows에서 `unzip: command not found`가 나오면 `mkdir ~/shop-start`를 친 뒤 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
cd ~
mv next-shop next-shop-old
npx create-next-app@latest next-shop
unzip -o ~/Downloads/137-fastapi-frontend-start.zip -d ~/shop-start
cp -R shop-start/next-shop/. next-shop/
```

`~/next-shop/data/products.ts`의 `fetch` 주소 한 줄을 바꾸고 `npm run dev`로 켜요.

```ts
export async function getProducts(): Promise<Product[]> {
  const res = await fetch("http://localhost:8000/products");
  if (!res.ok) {
    throw new Error(`상품 서버 응답 오류: ${res.status}`);
  }
  return res.json();
}
```

```bash
curl -s localhost:3000/products | grep -o "가위"
```

`가위`가 두 줄 나와요. 하나는 화면에 그린 글자이고, 하나는 브라우저가 이어받을 데이터 안에 있어요. FastAPI 터미널에는 Next 서버가 보낸 `"GET /products HTTP/1.1" 200`이 찍혀요. `CORSMiddleware`를 달기 전 8강 서버로도 똑같이 받아요.

### 변형 해 보기

관리자 터미널에서 8강처럼 지우개를 넣고 `my-shop` 화면을 새로고침해요. 코드는 한 글자도 안 고쳐도 다섯 번째 카드가 생겨요.

```bash
curl -i -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
```

`201 Created`와 `{"id":5,"name":"지우개","price":5200,"soldOut":false}`가 와요.

이어서 `PUT /products/2`로 볼펜의 `soldOut`을 `false`로 바꾸고 새로고침하면 볼펜에도 주문 버튼이 생겨요. 화면을 그대로 둔 채 다시 `true`로 바꾸고 볼펜의 주문을 누르면 400과 "볼펜 상품은 품절이에요"가 떠요(9파트).

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `curl -i localhost:8000/products -H 'Origin: http://localhost:5173'` | 브라우저처럼 출처를 붙여 보내고 허락 표시가 붙는지 봐요 |
| `curl -i -X OPTIONS 주소 -H 'Origin: …' -H 'Access-Control-Request-Method: POST'` | 브라우저의 사전 요청을 흉내 내요 |
| `"/api": { target: "http://localhost:8000", rewrite: (path) => path.replace("/api", "") }` | Vite가 `/api`를 떼고 8000번으로 넘겨요 |
| `app.add_middleware(CORSMiddleware, allow_origins=[...], allow_methods=["*"], allow_headers=["*"])` | 적은 출처에만 허락 표시를 달아요 |
| `fetch("http://localhost:8000/products")` (서버 컴포넌트) | Next 서버가 FastAPI에 물어요. CORS가 없어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.` | 브라우저 코드가 다른 출처(8000번)에 `fetch`했고, 응답에 허락 표시가 없어요 | `fetch("/api/products")`로 proxy를 타거나, `allow_origins`에 화면의 출처를 적어요. 서버 터미널에 200이 찍혔으면 서버 코드의 문제가 아니에요 |
| `{"detail":"Not Found"}` (404), FastAPI 터미널에 `GET /api/products` | proxy가 `/api`를 떼지 않고 넘겼어요 | `rewrite: (path) => path.replace("/api", "")`를 더해요 |
| 200인데 `access-control-allow-origin`이 없어요 | `allow_origins` 끝에 `/`를 붙였거나, 화면을 `127.0.0.1:5173`으로 열었어요 | 끝 슬래시를 빼고, `npm run dev`가 보여 준 `http://localhost:5173`으로 열어요. Mac에서는 `127.0.0.1:5173`이 아예 연결되지 않기도 해요 |
| `502 Bad Gateway`, `http proxy error: /products`, `AggregateError [ECONNREFUSED]` 또는 `connect ECONNREFUSED 127.0.0.1:8000` | FastAPI가 꺼져 있어요 | `~/shop-api`에서 `uv run fastapi dev` |
| Next 터미널에 `⨯ [TypeError: fetch failed]`, `ECONNREFUSED` | FastAPI가 꺼져 있어요 | 서버를 켜고 `error.tsx`의 다시 시도를 눌러요 |
| `422 Unprocessable Content`, `Input should be a valid dictionary or object to extract fields from` | `fetch`의 `headers`를 빼먹어 `text/plain`으로 갔어요. `detail`이 목록이라 화면은 하얘지고 Console에 `Objects are not valid as a React child`가 떠요 | `headers: { "Content-Type": "application/json" }`을 넣어요 |
| `{"detail":"볼펜 상품은 품절이에요"}` (400) | 화면을 연 사이 품절이 됐어요 | 빨간 칸의 안내를 보고 새로고침해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/                   8강, React 14강, Next.js 6강의 끝 모양 (시작 파일)
slides/                  순서와 파트 구분은 deck.json, 한 장에 HTML 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  setup.sh               shop-api, my-shop, next-shop 세 프로젝트를 $WORK(기본 /tmp/l137)에 만들어요
  demo.py                FastAPI, Vite, Next를 실제로 켜고 curl을 보내 out/res.json에 모아요
  gen.py                 장 생성 (base.py, slides.py, slides2.py를 읽어요)
  layout_check.py        브라우저 없이 상자가 화면 밖으로 나가거나 겹치는지 어림해요
  front/end/             이번 강의의 끝 모양
fastapi-frontend-slides.html  배포용 HTML. 같은 이름의 .pdf는 슬라이드 PDF
```

```bash
bash tools/setup.sh
python3 tools/demo.py
python3 tools/gen.py slides
python3 tools/layout_check.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides fastapi-frontend-slides.html
node ../tools/export.js slides fastapi-frontend-slides.pdf
```

- 시작 코드는 8강 끝 코드이고, 끝 코드와의 차이는 `CORSMiddleware` 불러오기 한 줄과 `add_middleware` 일곱 줄이에요. `demo.py`는 `shop.sql`을 다시 넣어 `products`와 `orders` 표를 지우니, 수업용 데이터가 든 데이터베이스에서는 돌리지 않아요. 실제 상황 1~3은 한 데이터베이스를 이어서 써요. 포트나 컨테이너가 다르면 `API_PORT`, `VITE_PORT`, `NEXT_PORT`, `PG_PORT`, `PG_CONTAINER`로 바꿔요.
- 끝 슬래시와 맨 아래에 둔 `add_middleware`는 `demo.py`가 끝 코드를 고쳐 만든 오류 장면용 서버예요.
- 버전: FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1, Node.js v26.14.0, Vite 8.4.5, React 19.3.1, Next.js 16.5.1(Turbopack).
- 2026-12-23에 `postgres:18` 컨테이너(PostgreSQL 18.6)로 모든 터미널 장면을 다시 실행했어요. 실제 포트는 8031, 5181, 3031, 55480이었고 덱에는 8000, 5173, 3000, 5432로 적었어요. 경로는 `/Users/haneul`로 맞췄어요.
- 같은 날 실제 Chromium에서 CORS 차단, proxy로 받은 카드 네 장, 주문 성공과 품절 400, headers를 뺀 422, FastAPI를 끈 주문을 확인했어요. 덱의 브라우저 화면과 Console(3·16·17·24·27~29쪽)은 재구성 그림이고, 고르기 버튼과 장바구니 목록은 빼고 그렸어요.
- 끝 코드는 `npx tsc -p tsconfig.app.json --noEmit`, `npm run build`(my-shop)와 `npx tsc --noEmit`(next-shop)을 통과했어요(`out/res.json`의 `checks`).
- 노트에 이름만 적은 것: Next.js Route Handler로 proxy 만들기. 쿠키, 인증, `credentials`, 배포와 환경 변수, TanStack Query, Server Actions는 다루지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 8강 · PostgreSQL에 저장하기](../136-fastapi-postgres) · [커리큘럼](../README.md) · [다음: FastAPI 10강 · 재시도와 중복 방지 →](../178-retry-idempotency)

<!-- /curriculum:nav -->
