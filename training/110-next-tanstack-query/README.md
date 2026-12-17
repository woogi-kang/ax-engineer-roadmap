# Next.js 17강 · TanStack Query: 조회와 캐시

> 16강에서 장바구니는 Zustand에 담았어요. 장바구니는 내 브라우저 안에만 있으니 내가 주인이에요. 주문 목록은 달라요. 주문은 서버의 `data/orders.json`에 있고, 다른 손님이 주문하면 서버에서 바뀌어요. 내 화면에 있는 건 사본이라 언제든 낡을 수 있어요. 이 챕터에서는 이런 서버 데이터를 TanStack Query(React Query)의 `useQuery`로 받아 `/orders` "주문 현황" 화면을 만들어요. React 13강, 14강에서 `useEffect`와 `fetch`로 직접 하던 로딩, 오류, 중복 요청, 다시 받기를 TanStack Query가 맡아요. `app/providers.tsx`에서 `QueryClient`를 한 번 만들고, 14강에서 만든 `GET /api/orders`를 `queryFn`으로 쓰고, 5초마다 다시 받게 해요. 끝에는 서버 컴포넌트로 충분할 때는 쓰지 않아도 된다는 기준을 정리해요. 16강까지 만든 `~/next-cafe`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/110-next-tanstack-query/next-tanstack-query-slides.html) · [PDF 받기](https://axroadmap.com/decks/110-next-tanstack-query/next-tanstack-query-slides.pdf) | [Next.js 16강 · 전역 상태 관리 (Context, Zustand)](../109-next-zustand) | [Next.js 18강 · TanStack Query: 변경과 미리 불러오기](../111-next-query-mutation) |

<!-- /curriculum:top -->

## 학습 목표

- 장바구니 같은 클라이언트 상태와 주문 목록 같은 서버 상태를 나누고, 각각 Zustand와 TanStack Query에 맡길 수 있어요.
- `useEffect`와 `fetch`로 주문 현황을 직접 만들 때 손으로 챙겨야 하는 일(로딩, 오류, 중복 요청, 다시 받기)을 말할 수 있어요.
- `app/providers.tsx`에서 `QueryClient`를 `useState`로 한 번만 만들고 `QueryClientProvider`로 앱을 감쌀 수 있어요.
- `useQuery({ queryKey: ["orders"], queryFn: fetchOrders })`로 주문을 받고 `isPending`, `isError`, `data`, `dataUpdatedAt`으로 화면을 나눌 수 있어요.
- `queryKey`가 캐시 칸의 이름이라서 같은 키를 쓰는 컴포넌트가 데이터와 요청을 나눠 쓴다는 것을 알아요.
- `staleTime: 60 * 1000`과 `refetchInterval: 5000`이 각각 무엇을 정하는지 구별할 수 있어요.
- React Query Devtools로 캐시를 들여다볼 수 있고, build하면 빠진다는 것을 알아요.
- 서버 컴포넌트로 충분한 화면과 TanStack Query가 필요한 화면을 고를 수 있어요.

## 시작하기 전에

- 16강의 끝 모양 `~/next-cafe`를 이어서 고쳐요. `app/layout.tsx`가 `CartStoreProvider`로 감싸져 있고, 장바구니는 `stores/cart-store.ts`(Zustand, `persist`)에 있어요.
- 14강에서 만든 Route Handler를 그대로 써요. `GET /api/orders`는 `data/orders.json`을 읽어 돌려주고, `POST /api/orders`는 주문을 더하고, `PATCH /api/orders/[id]`는 상태를 `준비 중`이나 `완료`로 바꿔요. 처음 `data/orders.json`은 빈 배열 `[]`이에요.
- React 13강의 `~/cafe-server` 파이썬 서버(`uv run python -m http.server 8000`)를 켜 둬요. 공지(`Notice`)를 거기서 받아요.
- React 13강의 `fetch`와 `useEffect`, React 14강의 `loading`과 `error` state와 `res.ok` 뒤 `throw`, 5강의 `'use client'`, 6강의 서버 컴포넌트에서 `await fetch`, 7강의 `use cache`, 10강의 build Route 표, 14강의 `curl`로 API 부르기를 배운 것으로 써요.
- 다루지 않아요: `useMutation`으로 주문 넣고 고치기(18강), 서버에서 미리 받아 넘기기(18강), 무한 스크롤, SWR.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 새로 고침해야 보이는 새 주문, 장바구니(내가 주인)와 주문 목록(서버가 주인), `useEffect`로 직접 만들면 챙길 일 네 가지 |
| 2 · 가장 작은 예제 | 6~9 | 두 패키지 설치, `app/providers.tsx`와 layout 감싸기, `fetchOrders`와 `useQuery`, `/orders` 화면과 curl로 넣은 주문 |
| 3 · 하나씩 보기 | 10~15 | `QueryClient`를 `useState`로 한 번, `queryKey`는 캐시 칸의 이름, `queryFn`과 `throw`, `isPending` `isError` `data` 세 갈래, `dataUpdatedAt`, 처음 받은 HTML에는 "불러오는 중"만 |
| 4 · 캐시와 다시 받기 | 16~21 | 신선한 데이터와 낡은 데이터, `staleTime` 60초, `refetchInterval` 5초, dev 터미널에 5초마다 찍히는 요청, 같은 키는 요청 하나, 실패하면 세 번 더 |
| 5 · Devtools | 22~23 | React Query Devtools로 캐시 보기, build하면 빠지는 Devtools |
| 6 · 비교하기 | 24~26 | `useEffect` 방식과 `useQuery` 나란히, 서버 컴포넌트로 충분할 때, Zustand와 TanStack Query |
| 7 · 오류와 함정 | 27~30 | Provider 없이 쓴 `useQuery`, `'use client'`가 빠진 컴포넌트, 서버 컴포넌트에서 부른 `fetchOrders`, 글자로 쓴 `queryKey`와 `isPending` 확인 없이 쓴 `data` |
| 8 · 실제 상황 | 31~32 | 카운터 태블릿에 주문 현황 띄워 두기, 몇 초마다 받을지 정하기 |
| 정리 | 33~35 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
브라우저 (/orders)                                   Next 서버
┌──────────────────────────────┐  GET /api/orders   ┌──────────────────────┐
│ OrderBoard                   │ ─────────────────▶ │ app/api/orders       │
│   useQuery(["orders"])       │ ◀───────────────── │ data/orders.json     │
│                              │   5초마다 다시     │ (주문의 진짜 주인)   │
│ QueryClient 캐시             │                    └──────────────────────┘
│   ["orders"]: 주문 사본      │
│                              │
│ Zustand 장바구니             │  서버에 보내지 않아요
│   (브라우저가 주인)          │
└──────────────────────────────┘
```

- 서버 상태는 서버가 진짜 주인이고 내 화면은 사본이에요. 그래서 받는 중, 실패, 낡음, 다시 받기를 챙겨야 해요. 클라이언트 상태(장바구니)는 내 브라우저가 주인이라 이런 걱정이 없어요.
- `QueryClient`는 받은 데이터를 담아 두는 캐시 보관함이에요. 앱에 하나만 두고 `QueryClientProvider`로 아래 컴포넌트가 같이 쓰게 해요.
- `queryKey`는 캐시 칸의 이름이에요. 같은 이름을 쓰면 같은 칸의 데이터를 같이 보고, 요청도 한 번만 나가요.
- `staleTime`은 받은 데이터를 얼마 동안 신선하다고 볼지, `refetchInterval`은 몇 밀리초마다 다시 받을지 정해요. 둘은 따로 움직여요.

| | 장바구니 | 주문 목록 |
| --- | --- | --- |
| 주인 | 내 브라우저 | 서버(`data/orders.json`) |
| 바뀌는 때 | 내가 담을 때 | 다른 손님이 주문할 때, 바리스타가 완료할 때 |
| 맡는 도구 | Zustand(16강) | TanStack Query(17강) |
| 챙길 일 | 저장(`persist`) | 받는 중, 실패, 낡음, 다시 받기 |

React 13강, 14강처럼 `useEffect`로 직접 만들면 `useState` 네 개(`orders`, `loading`, `error`, `updatedAt`)와 `try` `catch` `finally`, `setInterval`과 `clearInterval`을 손으로 챙겨요. 같은 주문 목록을 쓰는 컴포넌트가 둘이면 요청도 두 번 나가요. `useQuery`는 이 일을 한 번의 호출로 맡아요.

| 챙길 일 | `useEffect` + `fetch` (React 13강, 14강) | `useQuery` (17강) |
| --- | --- | --- |
| 받는 중 | `loading` state, `finally`에서 끄기 | `isPending` |
| 실패 | `error` state, `catch`에서 넣기 | `isError` (세 번 더 시도한 뒤) |
| 다시 받기 | `setInterval`과 `clearInterval` | `refetchInterval: 5000` |
| 같은 데이터를 쓰는 두 컴포넌트 | 요청 두 번 | 같은 `queryKey`라 요청 한 번 |
| 다른 화면에 갔다 오기 | 다시 처음부터 "불러오는 중" | 캐시를 바로 보여 주고 `staleTime`이 지났으면 다시 받기 |

`QueryClient`는 `useState(() => new QueryClient())`로 만들어요. 컴포넌트 안에 그냥 `new QueryClient()`라고 쓰면 React가 다시 그릴 때 새 보관함이 생겨 캐시가 비어요. 파일 맨 위에 두면 서버에서는 여러 손님의 요청이 한 보관함을 같이 쓰게 돼요.

모든 서버 데이터에 TanStack Query가 필요하지는 않아요.

| 이런 화면 | 고르는 것 |
| --- | --- |
| 메뉴판, 소개처럼 열 때 한 번 보면 되고, 처음 HTML에 내용이 있어야 하는 화면 | 서버 컴포넌트에서 받기(6강), 필요하면 `use cache`(7강) |
| 주문 현황처럼 열어 둔 채 계속 바뀌는 화면 | `useQuery`와 `refetchInterval` |
| 여러 컴포넌트가 같은 서버 데이터를 보고, 화면을 오가도 캐시를 이어 쓰고 싶은 화면 | `useQuery` |
| 내 브라우저에만 있는 값(장바구니, 열린 메뉴) | Zustand나 `useState` |

## 실습

먼저 두 패키지를 설치해요. Devtools는 개발할 때만 보이는 도구예요.

```bash
cd ~/next-cafe
npm install @tanstack/react-query @tanstack/react-query-devtools
```

`package.json`의 `dependencies`에 두 줄이 생겨요.

```
    "@tanstack/react-query": "^5.108.7",
    "@tanstack/react-query-devtools": "^5.108.7",
```

`app/providers.tsx`를 새로 만들어요. `QueryClient`는 `useState`에 함수로 넘겨 처음 한 번만 만들어요. 16강의 `CartStoreProvider`도 여기로 옮겨요.

```tsx
// app/providers.tsx
"use client";

import { useState } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReactQueryDevtools } from "@tanstack/react-query-devtools";
import { CartStoreProvider } from "@/components/CartStoreProvider";

export default function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000,
          },
        },
      }),
  );

  return (
    <QueryClientProvider client={queryClient}>
      <CartStoreProvider>{children}</CartStoreProvider>
      <ReactQueryDevtools />
    </QueryClientProvider>
  );
}
```

`app/layout.tsx`에서 `CartStoreProvider` 대신 `Providers`로 감싸고, 위쪽 메뉴에 "주문 현황"을 더해요. layout은 서버 컴포넌트 그대로예요.

```tsx
// app/layout.tsx (바뀐 곳만)
import Providers from "./providers";

        <Providers>
          <nav className="flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white">
            <Link href="/">홈</Link>
            <Link href="/menu">메뉴</Link>
            <Link href="/about">소개</Link>
            <Link href="/orders">주문 현황</Link>
            <Link href="/admin">관리</Link>
            <CartCount />
          </nav>
          {children}
        </Providers>
```

주문을 받아 오는 함수는 `lib/order-api.ts`에 따로 둬요. React 14강처럼 `res.ok`가 아니면 `throw`해요.

```ts
// lib/order-api.ts
import type { Order } from "@/data/orders";

export async function fetchOrders(): Promise<Order[]> {
  const res = await fetch("/api/orders");
  if (!res.ok) {
    throw new Error(`주문 목록 응답 오류: ${res.status}`);
  }
  return res.json();
}
```

`components/OrderBoard.tsx`에서 `useQuery`로 받아요. 받는 중, 실패, 성공 세 갈래로 나눠 그려요.

```tsx
// components/OrderBoard.tsx (위쪽)
"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchOrders } from "@/lib/order-api";

export default function OrderBoard() {
  const { data, isPending, isError, dataUpdatedAt } = useQuery({
    queryKey: ["orders"],
    queryFn: fetchOrders,
    refetchInterval: 5000,
  });

  if (isPending) {
    return (
      <p className="mt-6 text-lg text-amber-700">주문을 불러오는 중이에요</p>
    );
  }
  if (isError) {
    return (
      <p className="mt-6 text-lg text-red-700">주문을 불러오지 못했어요</p>
    );
  }

  return (
    <div className="mt-6">
      <p className="text-sm text-gray-500">
        {new Date(dataUpdatedAt).toLocaleTimeString("ko-KR")}에 받아 왔어요
      </p>
      {data.length === 0 && (
        <p className="mt-4 text-lg text-amber-700">아직 주문이 없어요</p>
      )}
      {/* data.map으로 주문 번호, 손님, 메뉴와 잔 수, 상태를 한 줄씩 그려요 */}
    </div>
  );
}
```

`app/orders/page.tsx`는 서버 컴포넌트 그대로 두고 `OrderBoard`만 그려요.

```tsx
// app/orders/page.tsx
import type { Metadata } from "next";
import OrderBoard from "@/components/OrderBoard";

export const metadata: Metadata = {
  title: "주문 현황",
};

export default function OrdersPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 현황</h1>
      <OrderBoard />
    </main>
  );
}
```

`npm run dev`를 켜고 브라우저로 `http://localhost:3000/orders`를 열어요.

```
▲ Next.js 16.5.1 (Turbopack)
- Local:         http://localhost:3000
- Network:       http://192.0.2.2:3000
- Environments: .env.local
✓ Ready in 211ms
✓ Running next.config.ts took 31ms
```

```
 GET /orders 200 in 239ms (next.js: 92ms, application-code: 147ms)
```

이 줄은 페이지 HTML을 준 기록이에요. 브라우저에서는 이어서 `useQuery`가 `/api/orders`를 따로 받아요. 같은 주소를 curl로 불러 보면 빈 배열이 와요.

```bash
curl -s localhost:3000/api/orders
```

```
[]
```

```
 GET /api/orders 200 in 146ms (next.js: 93ms, application-code: 53ms)
```

dev 터미널에 찍히는 `GET /api/orders` 줄도 이 모양이에요. 주문이 없으니 화면에는 받은 시각과 "아직 주문이 없어요"가 보여요. 시각은 `toLocaleTimeString("ko-KR")`이라 "오후 2:09:44에 받아 왔어요" 모양이고, 내 컴퓨터 시계로 찍혀요.

화면을 열어 둔 채 다른 터미널에서 14강처럼 주문을 넣어요.

```bash
curl -s -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"하늘","items":[{"menuId":1,"qty":2}]}'
```

```
{"id":1,"customer":"하늘","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"준비 중","createdAt":"2026-12-15T05:09:50.131Z"}
```

새로 고침하지 않아도 5초 안에 "1번 하늘 님 · 아메리카노 2잔 준비 중" 줄이 나타나요. `useQuery`가 5초마다 같은 주소를 다시 받기 때문이에요. 브라우저가 받는 것과 같은 응답을 curl로 받아 보면 이래요.

```bash
curl -s localhost:3000/api/orders
```

```
[{"id":1,"customer":"하늘","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"준비 중","createdAt":"2026-12-15T05:09:50.131Z"}]
```

주문을 하나 더 넣고 1번을 완료로 바꿔요.

```bash
curl -s -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"바다","items":[{"menuId":3,"qty":1},{"menuId":4,"qty":1}]}'
curl -s -X PATCH localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"완료"}'
```

```
{"id":2,"customer":"바다","items":[{"menuId":3,"name":"모카","price":5500,"qty":1},{"menuId":4,"name":"녹차","price":4800,"qty":1}],"total":10300,"status":"준비 중","createdAt":"2026-12-15T05:09:55.478Z"}
{"id":1,"customer":"하늘","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"완료","createdAt":"2026-12-15T05:09:50.131Z"}
```

다음 5초 안에 2번 바다 님 줄이 생기고 1번의 상태 칸이 초록 "완료"로 바뀌어요. 그 사이 dev 터미널에는 `GET /api/orders 200 in …ms` 줄이 5초에 하나씩 늘어요. 다른 탭을 보고 있으면 이 줄이 멈췄다가 탭으로 돌아오면 다시 찍혀요. 화면 오른쪽 아래의 TanStack 로고 버튼을 누르면 Devtools가 열려 `["orders"]` 칸과 상태(Fresh, Fetching, Stale)를 보여 줘요.

처음 받은 HTML을 curl로 보면 주문이 아니라 "불러오는 중"이 들어 있어요. 주문은 HTML이 아니라 브라우저가 따로 받아요.

```bash
curl -s localhost:3000/orders | grep -o "주문을 불러오는 중이에요"
```

```
주문을 불러오는 중이에요
```

build해 보면 `/orders`는 ○(미리 만든 HTML), `/api/orders`는 ƒ(부를 때마다 실행)예요.

```bash
npm run build
```

```
Route (app)                 Revalidate  Expire
…
├ ƒ /api/orders
├ ƒ /api/orders/[id]
…
├ ○ /orders
…
```

한 가지 바꿔 보기: `refetchInterval: 5000`을 지우고 저장해요. 이제 curl로 주문을 넣어도 화면이 그대로예요. 다른 메뉴로 갔다가 60초 뒤 돌아오면 그때 다시 받아요(`staleTime` 60초). 확인했으면 다시 넣어요.

## 명령어 요약

| 명령과 코드 | 하는 일 |
| --- | --- |
| `npm install @tanstack/react-query @tanstack/react-query-devtools` | TanStack Query와 Devtools를 설치해요 |
| `useState(() => new QueryClient(...))` | 캐시 보관함을 처음 한 번만 만들어요 |
| `<QueryClientProvider client={queryClient}>` | 아래 컴포넌트가 같은 캐시를 쓰게 해요 |
| `useQuery({ queryKey, queryFn })` | 캐시 칸 이름과 받는 함수를 주고 데이터를 받아요 |
| `staleTime: 60 * 1000` | 받은 뒤 60초 동안은 다시 받지 않아도 된다고 봐요 |
| `refetchInterval: 5000` | 화면을 보는 동안 5초마다 다시 받아요 |
| `curl -s localhost:3000/api/orders` | 브라우저가 받는 것과 같은 응답을 터미널에서 봐요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `No QueryClient set, use QueryClientProvider to set one` | `QueryClientProvider` 밖에서 `useQuery`를 불렀어요 | layout을 `Providers`로 감싸요 |
| `Attempted to call useQuery() from the server but useQuery is on the client.` | `useQuery`를 쓰는 파일에 `'use client'`가 없어요 | 파일 맨 위에 `"use client";`를 넣어요 |
| `TypeError: Failed to parse URL from /api/orders` | 서버 컴포넌트에서 `fetchOrders`를 불렀어요. 서버에는 "지금 주소"가 없어요 | 서버에서는 `getOrders()`를 바로 부르거나 브라우저 컴포넌트의 `useQuery`에서 불러요 |
| `error TS2769: No overload matches this call.` 와 `Type 'string' is not assignable to type 'readonly unknown[]'.` | `queryKey: "orders"`처럼 글자로 적었어요 | `queryKey: ["orders"]`처럼 배열로 적어요 |
| `error TS18048: 'data' is possibly 'undefined'.` | `isPending` 확인 없이 `data`를 썼어요 | `if (isPending)`과 `if (isError)`를 먼저 적어요 |
| 화면이 "주문을 불러오지 못했어요"로 늦게 바뀜 | 실패하면 세 번 더 시도한 뒤에 `isError`가 돼요 | 기다리는 동안은 "불러오는 중"이 맞아요. 서버와 주소를 확인해요 |
| 주문을 넣었는데 화면이 그대로 | `refetchInterval`이 없고 아직 `staleTime` 60초 안이에요 | `refetchInterval: 5000`을 넣어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/             17강 끝 모양 next-cafe (app, components, data, stores, lib)
                     17강에서 새로 생긴 파일: app/providers.tsx, app/orders/page.tsx,
                     components/OrderBoard.tsx, lib/order-api.ts (app/layout.tsx는 Providers로 바뀜)
  root/              next.config.ts, .env.example, .gitignore (9강)
  cafe-server/api/   notice.json
  make_images.py     9강의 메뉴 그림을 그려요
  demo.js            start를 실제로 띄워 화면, 터미널, tsc, build 결과를 받아요 (ONLY=traps로 함정만)
  variants/          일부러 바꾼 코드 (useEffect 버전, Provider 없음, 'use client' 없음, 주소 오타 등)
  out/               demo.js가 받은 값 res.json과 화면 캡처 shots/
  gen.py, base.py,   슬라이드 HTML과 deck.json을 만들어요 (python3 tools/gen.py slides)
  slides.py, slides2.py
next-tanstack-query-slides.html
next-tanstack-query-slides.pdf
```

출력은 실제 Next.js 16.5.1, React 19.3.1, @tanstack/react-query 5.108.7, @tanstack/react-query-devtools 5.108.7, zod 4.6.7, zustand 5.1.0, TypeScript 5.9.3을 Node.js v26.14.0에서 실행해 옮겼고 경로는 ~/next-cafe로 바꿔 적었어요. 같은 기계에서 여러 강의를 함께 돌려서 dev 서버는 3110번 포트로 띄웠고, 출력과 명령의 포트는 수강생이 쓰는 3000으로 바꿔 적었어요. 화면은 `tools/demo.js`가 Chromium으로 `/orders`를 열어 찍은 실제 캡처이고 시각은 Asia/Seoul이에요. 주문은 화면을 연 채 curl로 넣었어요. 5초 간격 다시 받기(dev 터미널에 `GET /api/orders`가 약 5.0초 간격), 같은 키를 쓰는 두 컴포넌트(16초 동안 `useEffect` 버전은 `GET /api/orders` 10번, `useQuery` 버전은 4번), `staleTime` 60초(`refetchInterval`을 뺀 뒤 10.9초에 돌아오면 다시 받지 않고 61.2초에 돌아오면 다시 받음), 실패 뒤 세 번 더 시도(주소를 `/api/order`로 틀리면 404가 0.0, 1.0, 3.2, 7.3초에 찍히고 약 7초 뒤 `isError`)는 `tools/variants`의 코드로 바꿔 돌린 뒤 되돌려 확인했어요. Devtools가 build에서 빠지는 것은 dev 화면에는 TanStack 로고 버튼이 있고 `npm run start` 화면에는 없으며, build한 `.next/static`에 Devtools 코드가 한 파일도 없는 것으로 확인했어요. 받은 시각 문구는 `toLocaleTimeString("ko-KR")`을 Asia/Seoul 시간대에서 실행한 값이에요. build 때 Noto Sans KR 글꼴은 Google Fonts에서 실제로 받았어요.

```bash
# 16강 끝 모양에서 시작해 17강 파일을 넣어요
cp -r tools/start/app tools/start/components tools/start/lib ~/next-cafe/
cd ~/next-cafe
npm install @tanstack/react-query @tanstack/react-query-devtools
echo "[]" > data/orders.json
npm run dev
# 다른 터미널
curl -s localhost:3000/api/orders
curl -s -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"하늘","items":[{"menuId":1,"qty":2}]}'
curl -s -X PATCH localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"완료"}'
curl -s localhost:3000/orders | grep -o "주문을 불러오는 중이에요"
npm run build
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 16강 · 전역 상태 관리 (Context, Zustand)](../109-next-zustand) · [커리큘럼](../README.md) · [다음: Next.js 18강 · TanStack Query: 변경과 미리 불러오기 →](../111-next-query-mutation)

<!-- /curriculum:nav -->
