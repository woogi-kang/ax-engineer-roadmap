# Next.js 18강 · TanStack Query: 변경과 미리 불러오기

> 17강에서는 `useQuery`로 주문 목록을 받아 `/orders` "주문 현황"에 보여 줬어요. 이번에는 가게 쪽 `/admin/orders` "주문 관리"에서 "준비 중" 주문을 "완료로 바꾸기" 버튼으로 바꿔요. 바꾸는 일은 `useMutation`이 맡고, 14강에서 만든 `PATCH /api/orders/[id]`를 불러요. 바꾼 뒤에는 `invalidateQueries`로 `["orders"]` 키를 쓰는 화면을 다시 받게 해서 `/orders`까지 같이 바뀌어요. 끝에는 서버 컴포넌트에서 주문을 미리 받아(`prefetchQuery`, `dehydrate`, `HydrationBoundary`) 첫 HTML부터 목록이 차 있게 만들고, curl로 HTML 안에 주문이 들어 있는지 직접 확인해요. 13강의 `useOptimistic`, 14강의 주문 API와 `lib/order-api.ts`, 17강의 `Providers`와 `OrderBoard`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/111-next-query-mutation/next-query-mutation-slides.html) · [PDF 받기](https://axroadmap.com/decks/111-next-query-mutation/next-query-mutation-slides.pdf) | [Next.js 17강 · TanStack Query: 조회와 캐시](../110-next-tanstack-query) | [Next.js 19강 · 미니 프로젝트: 카페 주문 앱](../112-next-cafe-order) |

<!-- /curriculum:top -->

## 학습 목표

- `useMutation`의 `mutationFn`에 14강의 `PATCH /api/orders/[id]`를 부르는 함수를 넣고, 버튼에서 `mutation.mutate(o.id)`로 부를 수 있어요.
- `isPending`과 `variables`를 같이 봐서 누른 줄에만 "바꾸는 중"을 보여 줄 수 있어요.
- `onSuccess`에서 `queryClient.invalidateQueries({ queryKey: ["orders"] })`를 부르면 같은 키를 쓰는 화면(17강의 `/orders`)까지 다시 받는다는 것을 설명할 수 있어요.
- 13강의 `useOptimistic`과 TanStack Query의 `onMutate` 낙관적 업데이트가 어디서 다른지 코드로 비교할 수 있어요.
- 서버 컴포넌트에서 `prefetchQuery`, `dehydrate`, `HydrationBoundary`로 첫 HTML에 주문을 넣고, curl로 있을 때와 없을 때를 비교할 수 있어요.
- 서버에서는 `fetch("/api/orders")` 대신 `getOrders()`를 바로 부르는 까닭을 알아요.
- `await connection()`과 `loading.tsx`가 이 화면을 요청 때 만들게 하고 기다리는 글을 먼저 보낸다는 것을 build의 Route 표(◐)로 확인할 수 있어요.

## 시작하기 전에

- 17강이 끝난 `~/next-cafe`(Next.js 16.5.1, React 19.3.1, `@tanstack/react-query` 5.108.7)를 이어서 고쳐요. `app/providers.tsx`가 `QueryClientProvider`(기본 `staleTime` 60초)와 Devtools를 감싸고, `components/OrderBoard.tsx`가 `useQuery({ queryKey: ["orders"], queryFn: fetchOrders, refetchInterval: 5000 })`로 `/orders`를 그려요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 점으로 시작하는 파일은 Finder에 안 보이니 `unzip -o ~/Downloads/111-next-query-mutation-start.zip -d ~/next-cafe`로 풀어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요. 덮어쓴 뒤 `cp .env.example .env.local`과 `npm install zod zustand @tanstack/react-query @tanstack/react-query-devtools`를 쳐요. 메뉴 사진은 들어 있지 않으니 `public/images`에 아무 사진이나 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`, `new.jpg`라는 이름으로 넣어요.
- 14강의 주문 API를 그대로 써요. `GET`과 `POST /api/orders`, `PATCH`와 `DELETE /api/orders/[id]`(zod로 `status` 검사), 주문은 `data/orders.json`에 쌓이고 서버 코드는 `data/orders.ts`의 `getOrders`, `updateOrderStatus`로 읽고 써요.
- 13강의 `SoldOutToggle`(`useOptimistic`과 `useTransition`)을 비교하는 데 다시 봐요. 11강의 Server Action, 5강의 `'use client'`, 4강의 `loading.tsx`, 7강의 Cache Components, 10강의 `npm run build` Route 표도 배운 것으로 써요.
- `npm run dev`(`http://localhost:3000`)와 React 13강의 `~/cafe-server` 파이썬 서버(`uv run python -m http.server 8000`, 공지용)를 켜 둬요.
- 다루지 않아요: 무한 쿼리(`useInfiniteQuery`), 오프라인에서 쌓아 두기, 여러 mutation의 순서 맞추기, 로그인과 관리 화면 막기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 주문을 완료로 바꾸려면 curl을 쳐야 하는 가게, 서버는 완료인데 화면은 준비 중, 읽기(useQuery)와 쓰기(useMutation)와 미리 받기 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | `useMutation`과 `mutate`, `onSuccess`의 `invalidateQueries` 한 줄, dev 터미널의 PATCH 뒤 GET |
| 3 · 하나씩 보기 | 9~13 | `mutationFn`과 `patchOrderStatus`, `isPending`과 `variables`로 누른 줄만, 한 번 누르면 일어나는 순서, 같은 키를 쓰는 `/orders`까지 바뀌는 까닭, `onSuccess`가 Promise를 돌려줘야 버튼이 기다리는 까닭(중괄호로 감싼 모양과 실제로 비교) |
| 4 · 서버에서 미리 받기 | 14~20 | prefetch 없는 HTML의 빈 `<ul>`, `prefetchQuery`와 `dehydrate`와 `HydrationBoundary`, curl로 본 주문 세 줄, `staleTime`이 있으면 브라우저가 또 받지 않는 것, 서버에서는 `getOrders`를 바로, `await connection()`과 Route 표의 ◐, `loading.tsx` 글이 먼저 오는 HTML |
| 5 · 비교하기 | 21~23 | 13강 `useOptimistic`과 `onMutate`(코드만), Server Action과 `useOptimistic`과 `useMutation`, prefetch 있을 때와 없을 때 |
| 6 · 오류와 함정 | 24~27 | 서버 prefetch에 `fetchOrders`를 넣어 조용히 빈 목록, prefetch 키와 useQuery 키가 다를 때, `invalidateQueries` 키 오타, `loading.tsx` 없이 `connection()` |
| 7 · 실제 상황 | 28~30 | 실패하면 안내 한 줄(404와 `isError`), 계산대와 주방 태블릿, `npm start`에서 새 주문이 새로고침마다 들어오는 것 |
| 정리 | 31~33 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    S["서버<br/>prefetchQuery(getOrders)<br/>dehydrate"] -->|"HydrationBoundary로<br/>처음부터 차 있어요"| C["캐시 칸 [#quot;orders#quot;]<br/>staleTime 60초 동안<br/>다시 안 받아요"]:::hot
    C -->|"읽기"| Q["useQuery<br/>queryKey: [#quot;orders#quot;]"]
    M["쓰기<br/>mutate(1)"] -->|"PATCH"| A["/api/orders/1"] -->|"onSuccess, invalidateQueries<br/>같은 칸을 다시 받아요"| C
```

- 받기는 `useQuery`, 바꾸기는 `useMutation`이에요. `useMutation`은 버튼을 누를 때(`mutate`)만 `mutationFn`을 불러요.
- 바꾼 뒤 화면을 맞추는 일은 내가 해요. `onSuccess`에서 `invalidateQueries`로 같은 키를 "낡았어요"라고 표시하면 그 키를 보는 화면이 다시 받아요.
- 서버에서 미리 받은 데이터는 `dehydrate`로 HTML에 실어 보내고, `HydrationBoundary`가 브라우저의 같은 키 칸에 넣어 줘요.

버튼 하나에 필요한 것은 실습에서 만드는 `OrderAdmin.tsx`의 `useMutation({ … })`과 `<button>` 두 곳에 있어요. `isPending`은 "지금 무언가 바꾸는 중"이고 `variables`는 "`mutate`에 넘긴 값"이에요. 둘을 같이 봐야 1번을 눌렀을 때 1번 줄만 "바꾸는 중"이 돼요. `onSuccess`는 중괄호 없이 써서 `invalidateQueries`의 Promise를 돌려줘요. 그래야 `useMutation`이 다시 받기가 끝날 때까지 `isPending`을 true로 두고, 버튼이 "바꾸는 중"에서 바로 "완료"로 넘어가요(실습에서 중괄호로 감싼 모양과 비교해요).

서버에는 브라우저 주소창이 없어서 `fetch("/api/orders")`의 짧은 주소를 읽지 못해요. 서버 컴포넌트는 이미 서버 안에 있으니 Route Handler를 거치지 않고 `getOrders()`로 파일을 바로 읽어요.

13강의 `useOptimistic`과 TanStack Query의 `onMutate`는 둘 다 서버 대답 전에 화면을 먼저 바꿔요. 실패했을 때가 달라요. `useOptimistic`은 React가 원래 값으로 되돌리고, `onMutate`는 캐시 칸을 직접 고친 것이라 `onError`에서 내가 되돌려요. 두 코드는 21쪽에 나란히 있어요.

| | 11강·12강 Server Action + `updateTag` | 13강 `useOptimistic` | 18강 `useMutation` + `invalidateQueries` |
| --- | --- | --- | --- |
| 서버에 보내는 길 | Server Action 함수 | Server Action 함수 | Route Handler(`PATCH /api/orders/1`) |
| 화면을 새로 맞추는 쪽 | Next가 페이지를 다시 그려요 | Next가 다시 그리고 그 전까지 임시 값 | TanStack Query가 같은 키를 다시 받아요 |
| 기다리는 표시 | `useFormStatus`의 `pending` | `useTransition`의 `isPending` | `mutation.isPending`과 `variables` |
| 실패하면 | 오류 화면이나 반환값 | 원래 값으로 저절로 | `onError`, `isError`(되돌리기는 직접) |
| 잘 맞는 곳 | 폼, 서버 컴포넌트 화면 | 버튼 하나 바꾸기 | 여러 화면이 같은 데이터를 볼 때 |

## 실습

17강에서 넣은 주문을 지우고 주문 세 개를 새로 넣어요. 지워야 번호가 1번부터 시작해요. 14강의 `POST /api/orders`예요. 라떼는 품절이라 모카와 녹차를 골랐어요.

```bash
cd ~/next-cafe
echo "[]" > data/orders.json
curl -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"하늘","items":[{"menuId":1,"qty":2}]}'
curl -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"바다","items":[{"menuId":3,"qty":1},{"menuId":4,"qty":1}]}'
curl -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"구름","items":[{"menuId":1,"qty":1}]}'
```

```
{"id":1,"customer":"하늘","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"준비 중","createdAt":"2026-12-15T04:11:00.044Z"}
{"id":2,"customer":"바다","items":[{"menuId":3,"name":"모카","price":5500,"qty":1},{"menuId":4,"name":"녹차","price":4800,"qty":1}],"total":10300,"status":"준비 중","createdAt":"2026-12-15T04:11:00.059Z"}
{"id":3,"customer":"구름","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":1}],"total":4500,"status":"준비 중","createdAt":"2026-12-15T04:11:00.074Z"}
```

`lib/order-api.ts`에 상태를 바꾸는 함수를 더해요. 17강의 `fetchOrders`와 같은 모양이고, 14강의 PATCH를 불러요.

```ts
export async function patchOrderStatus(
  id: number,
  status: OrderStatus,
): Promise<Order> {
  const res = await fetch(`/api/orders/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) {
    throw new Error(`주문 상태 변경 오류: ${res.status}`);
  }
  return res.json();
}
```

맨 위 import는 `import type { Order, OrderStatus } from "@/data/orders";`로 고쳐요. 그다음 `components/OrderAdmin.tsx`를 만들어요. 상태가 "완료"인 줄은 버튼 대신 초록 글자 "완료"를 보여 줘요.

```tsx
// components/OrderAdmin.tsx
"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchOrders, patchOrderStatus } from "@/lib/order-api";

export default function OrderAdmin() {
  const queryClient = useQueryClient();
  const { data = [] } = useQuery({
    queryKey: ["orders"],
    queryFn: fetchOrders,
  });

  const mutation = useMutation({
    mutationFn: (id: number) => patchOrderStatus(id, "완료"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["orders"] }),
  });

  return (
    <ul className="mt-6 space-y-3">
      {data.map((o) => (
        <li
          key={o.id}
          className="flex items-center gap-4 rounded-xl border border-amber-200 bg-white p-4 text-lg text-amber-900"
        >
          <span className="text-2xl font-bold">{o.id}번</span>
          <span className="flex-1">
            {o.customer} 님 · {o.total}원
          </span>
          {o.status === "완료" ? (
            <span className="font-bold text-green-800">완료</span>
          ) : (
            <button
              disabled={mutation.isPending && mutation.variables === o.id}
              onClick={() => mutation.mutate(o.id)}
              className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
            >
              {mutation.isPending && mutation.variables === o.id
                ? "바꾸는 중"
                : "완료로 바꾸기"}
            </button>
          )}
        </li>
      ))}
    </ul>
  );
}
```

`queryClient`는 `useQueryClient()`로 꺼내요. 17강의 `Providers`가 만든 바로 그 보관함이에요. 여기서 `new QueryClient()`를 쓰면 빈 보관함이 하나 더 생겨요. 오류는 안 나지만 `invalidateQueries`를 불러도 화면이 안 바뀌어요.

이 화면으로 가는 링크도 만들어요. `app/admin/page.tsx` 맨 위에 `import Link from "next/link";`를 더하고, `<h1>` 바로 아래에 이 줄을 넣어요.

```tsx
      <Link
        href="/admin/orders"
        className="mt-2 inline-block text-amber-800 underline"
      >
        주문 관리로 가기
      </Link>
```

처음에는 `app/admin/orders/page.tsx`가 `OrderAdmin`만 그리게 해요.

```tsx
// app/admin/orders/page.tsx (처음 모양)
import OrderAdmin from "@/components/OrderAdmin";

export default function AdminOrdersPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 관리</h1>
      <OrderAdmin />
    </main>
  );
}
```

HTML을 받아서 버튼이 몇 개 들어 있는지 세어 봐요.

```bash
curl -s http://localhost:3000/admin/orders | grep -o "완료로 바꾸기" | wc -l
```

```
0
```

HTML 안에는 `<ul class="mt-6 space-y-3"></ul>`만 있어요. 주문은 브라우저가 JS를 받은 뒤 `/api/orders`로 따로 받아요. 이제 page를 서버에서 미리 받는 모양으로 바꿔요.

```tsx
// app/admin/orders/page.tsx
import type { Metadata } from "next";
import { connection } from "next/server";
import {
  dehydrate,
  HydrationBoundary,
  QueryClient,
} from "@tanstack/react-query";
import OrderAdmin from "@/components/OrderAdmin";
import { getOrders } from "@/data/orders";

export const metadata: Metadata = {
  title: "주문 관리",
  robots: {
    index: false,
  },
};

export default async function AdminOrdersPage() {
  await connection();
  const queryClient = new QueryClient();
  await queryClient.prefetchQuery({
    queryKey: ["orders"],
    queryFn: getOrders,
  });

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 관리</h1>
      <HydrationBoundary state={dehydrate(queryClient)}>
        <OrderAdmin />
      </HydrationBoundary>
    </main>
  );
}
```

`await connection()`이 요청을 기다리는 동안 보여 줄 글도 같은 폴더에 둬요. 이 파일이 없으면 dev가 오류를 띄워요.

```tsx
// app/admin/orders/loading.tsx
export default function Loading() {
  return (
    <p className="p-10 text-xl text-amber-700">주문을 불러오는 중이에요…</p>
  );
}
```

다시 받아 봐요.

```bash
curl -s http://localhost:3000/admin/orders | grep -o "완료로 바꾸기" | wc -l
curl -s http://localhost:3000/admin/orders | grep -o "하늘" | wc -l
curl -s http://localhost:3000/admin/orders | grep -o "<span class=\"flex-1\">[^/]*"
```

```
3
2
<span class="flex-1">하늘<!-- --> 님 · <!-- -->9000<!-- -->원<
<span class="flex-1">바다<!-- --> 님 · <!-- -->10300<!-- -->원<
<span class="flex-1">구름<!-- --> 님 · <!-- -->4500<!-- -->원<
```

"하늘"이 두 번 나오는 까닭은 하나는 화면의 줄이고, 하나는 `dehydrate`가 HTML 뒤쪽에 실어 보낸 주문 데이터(`"queryKey":["orders"]`, `"status":"success"`)라서예요. `<!-- -->`는 React가 글자 조각 사이에 넣는 표시예요.

브라우저에서 `http://localhost:3000/admin/orders`를 열고 1번 줄의 "완료로 바꾸기"를 눌러요. 1번 버튼만 잠깐 회색 "바꾸는 중"이 되고, 곧 초록 "완료"로 바뀌어요. 2번과 3번 버튼은 그대로예요. dev 터미널에는 이 줄이 찍혀요.

```
 PATCH /api/orders/1 200 in 19ms (next.js: 12ms, application-code: 7ms)
 GET /api/orders 200 in 6ms (next.js: 1.1ms, application-code: 5ms)
```

PATCH가 성공한 다음 `invalidateQueries`가 같은 키를 다시 받아서 GET이 한 번 더 찍혀요. 같은 일을 브라우저 안에서 시간 순서로 적으면 이래요. 1번을 누른 순간이 0ms예요.

```
    0ms  1번 줄 "완료로 바꾸기" 누름
    1ms  fetch PATCH /api/orders/1 보냄
   15ms  화면: 1번 버튼 "바꾸는 중"
   23ms  PATCH /api/orders/1 응답 200
   25ms  fetch GET /api/orders 보냄
   34ms  GET /api/orders 응답 200
   40ms  화면: 1번 줄 완료
```

누르고 40ms 만에 "완료"가 됐고, 그사이 1번 버튼은 계속 "바꾸는 중"이었어요. 같은 실행을 두 번 더 했을 때는 36ms와 137ms였어요.

위쪽 막대의 "주문 현황"을 누르면 `/orders`에도 1번이 "완료"로 보여요. 같은 탭의 두 화면은 `["orders"]` 캐시 칸 하나를 같이 써요. 옮기는 동안 `/api` 요청은 0번이었어요. 방금 다시 받은 칸이 아직 새것(`staleTime` 60초)이라서예요.

**한 가지 바꿔 보기 1**: `onSuccess`를 중괄호로 감싸 볼게요. `invalidateQueries`를 부르기만 하고 돌려주지 않는 모양이에요.

```tsx
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ["orders"] });
  },
```

터미널에서 `curl -X PATCH http://localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"준비 중"}'`을 쳐서 1번을 "준비 중"으로 돌려요. 화면을 새로고침하고 1번을 눌러요. PATCH 응답은 29ms, 다시 받기 GET의 응답은 44ms에 왔어요. 돌려주는 값이 없으니 `useMutation`은 PATCH만 기다리고 34ms에 `isPending`을 false로 바꿔요. 다시 받기 GET은 아직 오는 중이라 목록은 "준비 중"이고, 버튼이 16ms 동안 "완료로 바꾸기"로 돌아와요(세 번 돌려 16ms, 23ms, 20ms). 그 틈에 또 누를 수도 있어요. 서버가 느리면 틈도 길어져요. 다시 받기 GET을 일부러 1.5초 늦추고 누른 지 0.5초 뒤에 보면, 감싼 모양은 1번 버튼이 "완료로 바꾸기"로 돌아와 있고, 돌려주는 모양은 계속 "바꾸는 중"이에요. 확인했으면 중괄호 없는 모양으로 되돌려요.

**한 가지 바꿔 보기 2**: 같은 `PATCH` 명령으로 1번을 다시 "준비 중"으로 돌리고 새로고침해요. 1번을 누르고 끝나기 전에 2번을 누르면, 1번 버튼이 "완료로 바꾸기"로 돌아와 또 눌려요. 세 줄이 `mutation` 하나를 같이 써서 `variables`에는 마지막에 누른 2만 남기 때문이에요. 주문 한 줄을 컴포넌트로 나누면 줄마다 `mutation`이 따로 생겨요.

```tsx
function OrderRow({ o }: { o: Order }) {
  const queryClient = useQueryClient();
  const mutation = useMutation({
    mutationFn: (id: number) => patchOrderStatus(id, "완료"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["orders"] }),
  });

  return (
    // OrderAdmin의 <li>…</li>를 그대로 옮기고 key만 지워요
  );
}
```

`OrderAdmin`에는 `useQuery`와 `{data.map((o) => <OrderRow key={o.id} o={o} />)}`만 남아요. `Order` 타입은 `import type { Order } from "@/data/orders";`로 가져와요. 이제 줄마다 `mutation.isPending`만 봐도 돼요. 이 모양은 그대로 둬도 다음 강의와 이어져요.

마지막으로 build해서 Route 표를 봐요.

```bash
npm run build
```

```
├ ○ /admin                          1h      1d
├ ◐ /admin/orders
├ ƒ /api/orders
├ ƒ /api/orders/[id]
```

◐는 `loading.tsx` 글만 build 때 미리 만들고, 주문 목록은 요청이 올 때 서버에서 만든다는 뜻이에요(10강). 이 코드는 파일 읽기가 요청 때로 미뤄져서 `connection()`을 빼도 ◐예요. 그래도 요청 때 만드는 화면이라는 뜻이 코드에 보이게 적어 둬요. `npm start`로 띄우고 주문을 하나 더 넣은 뒤 다시 받으면 새 주문 줄도 첫 HTML에 바로 들어 있어요(30쪽).

## 명령어 요약

| 명령과 코드 | 하는 일 |
| --- | --- |
| `useMutation({ mutationFn, onSuccess })` | 버튼을 누를 때 서버 데이터를 바꿔요 |
| `mutation.mutate(o.id)` | `mutationFn`을 불러요. 넘긴 값은 `mutation.variables`에 남아요 |
| `mutation.isPending && mutation.variables === o.id` | 누른 줄만 "바꾸는 중"으로 |
| `queryClient.invalidateQueries({ queryKey: ["orders"] })` | 같은 키를 낡았다고 표시하고, 화면에 붙은 것은 다시 받아요 |
| `await queryClient.prefetchQuery({ queryKey, queryFn: getOrders })` | 서버 컴포넌트에서 미리 받아요 |
| `<HydrationBoundary state={dehydrate(queryClient)}>` | 미리 받은 데이터를 브라우저의 같은 키 칸에 넣어요 |
| `await connection()` | 이 화면은 요청이 올 때마다 만들어요 |
| `curl -s http://localhost:3000/admin/orders \| grep -o "완료로 바꾸기" \| wc -l` | 첫 HTML에 주문 줄이 몇 개 들어 있는지 세요 |
| `curl -X PATCH http://localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"완료"}'` | 버튼 없이 상태 바꾸기(14강) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 서버 파일은 "완료"인데 화면은 "준비 중" | `onSuccess`에서 다시 받지 않았거나 `invalidateQueries`의 키가 달라요(`["order"]`) | `useQuery`와 똑같은 `["orders"]`로 `invalidateQueries`를 불러요 |
| curl로 받은 HTML에 `<ul class="mt-6 space-y-3"></ul>`만 있음, 오류는 없음 | 서버 `prefetchQuery`에 `fetchOrders`를 넣었어요. `prefetchQuery`는 실패해도 오류를 던지지 않아요 | 서버에서는 `queryFn: getOrders`를 써요 |
| `TypeError: Failed to parse URL from /api/orders` | 서버에서 짧은 주소로 `fetch`했어요(`fetchQuery`로 바꾸면 이 오류가 보여요) | 서버는 `getOrders()`를 바로 불러요 |
| HTML에 `"queryKey":["admin-orders"]`는 있는데 주문 줄은 0개 | prefetch 키와 `useQuery` 키가 달라요 | 두 곳 모두 `["orders"]`로 맞춰요 |
| `Route "/admin/orders": Next.js encountered uncached data during prerendering.` | `loading.tsx`(Suspense) 없이 `connection()`이나 파일 읽기를 했어요 | `app/admin/orders/loading.tsx`를 둬요 |
| `{"error":"없는 주문이에요"}` (HTTP 404) | 없는 주문 번호로 PATCH했어요. `mutation.isError`가 true가 돼요 | `mutation.isError`일 때 안내 글을 보여 줘요 |
| `{"error":"status는 '준비 중'이나 '완료'여야 해요"}` (HTTP 400) | `status`에 다른 글자를 보냈어요(14강의 zod 검사) | `"준비 중"`이나 `"완료"`만 보내요 |
| 버튼이 아주 잠깐 "완료로 바꾸기"로 돌아왔다가 "완료"가 됨 | `onSuccess`를 `{ }`로 감싸 `invalidateQueries`의 Promise를 돌려주지 않았어요. `useMutation`이 PATCH만 기다려요 | 중괄호 없이 `onSuccess: () => queryClient.invalidateQueries({ queryKey: ["orders"] })`로 돌려줘요 |
| 1번을 눌렀는데 세 버튼이 모두 "바꾸는 중" | `isPending`만 봤어요 | `mutation.isPending && mutation.variables === o.id`로 누른 줄만 봐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`start/`는 17강 끝 모양, `tools/start/`는 18강 끝 모양이에요. `tools/pages.py`가 `tools/start`에서 글자 하나씩 바꿔 장면별 상태(PATCH만, `onSuccess` 없음, 중괄호, 키 오타, `staleTime` 0 등)를 `tools/pages/`에 쓰고, `demo.js`가 그 상태를 하나씩 얹어 Chromium으로 찍어 `tools/out/`에 남겨요. 터미널에서 직접 친 출력은 `tools/out/caps/`에 있고, 슬라이드는 `gen.py`(base.py, slides.py, slides2.py)가 만들어요.

출력은 실제 Next.js 16.5.1, React 19.3.1, `@tanstack/react-query` 5.108.7, zod 4.6.7을 Node.js v26.14.0에서 실행해 옮겼고, 경로는 `~/next-cafe`로 바꿔 적었어요. dev와 start는 3111번 포트로 띄우고 README와 슬라이드에는 3000으로 적었어요. 버튼을 누르는 장면은 Playwright의 Chromium에서 실제로 눌렀어요. 페이지에 넣은 기록 코드가 `performance.now()`로 fetch를 보내고 받은 때와 주문 줄 글자가 바뀐 때를 적었고, 밀리초 값은 그 실행의 값이에요. `onSuccess`를 중괄호로 감싼 모양(`pages/block`)과 돌려주는 모양(`pages/start`)은 같은 방법으로 세 번씩 돌렸어요. 짧은 순간을 사진으로 남길 때만 `page.route()`로 요청 하나를 늦췄고(PATCH 1.5초, GET 1.5초나 3초), 어느 장면이 그랬는지 `out/res.json`과 슬라이드 발표자 노트에 적었어요. 첫 HTML은 curl로 받은 실제 응답이에요. `staleTime` 장면은 페이지를 열고 3초 동안 브라우저가 보낸 `/api` 요청을 센 값이에요(60초 0번, 0이면 1번). Google Fonts에 닿지 않는 환경이라 dev와 build는 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 글꼴 CSS만 흉내 냈고, 화면 글꼴은 리눅스의 대체 글꼴이에요(동작과 Route 표에는 영향이 없어요).

`await connection()`을 빼도 이 코드에서는 build의 Route 표가 똑같이 ◐ /admin/orders였어요. `readFile`이 비동기라서 Next가 그 자리에서 요청 때로 미뤄 주기 때문이에요. dev에서 `loading.tsx`까지 빼면 오류가 가리키는 줄이 `connection()` 줄에서 `data/orders.ts`의 `readFile` 줄로 바뀌어요. 슬라이드에서는 "이 화면은 요청 때마다 만든다고 맨 위에 분명히 적는 줄"로 설명하고, 동기로 끝나는 저장소(예: better-sqlite3)로 바꾸면 build 때 주문이 굳을 수 있다는 공식 문서 설명을 덧붙여요.

`~/next-cafe`에 `tools/start`와 `tools/root`를 덮어쓰고 dev를 3111번으로 켠 뒤, 챕터 폴더에서 돌려요. 글꼴 서버에 닿지 않으면 dev 앞에 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES=<챕터 폴더>/tools/fontmock.js`를 붙여요.

```bash
python3 tools/pages.py
PROJ=~/next-cafe PORT=3111 DEVLOG=/tmp/dev.log node tools/demo.js
python3 tools/gen.py slides
node ../tools/build_player.js slides next-query-mutation-slides.html
node ../tools/export.js slides next-query-mutation-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 17강 · TanStack Query: 조회와 캐시](../110-next-tanstack-query) · [커리큘럼](../README.md) · [다음: Next.js 19강 · 미니 프로젝트: 카페 주문 앱 →](../112-next-cafe-order)

<!-- /curriculum:nav -->
