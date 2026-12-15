# 111 · Next.js 18: TanStack Query 2, 쓰기와 서버에서 미리 받기

> 110에서는 `useQuery`로 주문 목록을 받아 `/orders` "주문 현황"에 보여 줬어요. 이번에는 가게 쪽 `/admin/orders` "주문 관리"에서 "준비 중" 주문을 "완료로 바꾸기" 버튼으로 바꿔요. 바꾸는 일은 `useMutation`이 맡고, 107에서 만든 `PATCH /api/orders/[id]`를 불러요. 바꾼 뒤에는 `invalidateQueries`로 `["orders"]` 키를 쓰는 화면을 다시 받게 해서 `/orders`까지 같이 바뀌어요. 끝에는 서버 컴포넌트에서 주문을 미리 받아(`prefetchQuery`, `dehydrate`, `HydrationBoundary`) 첫 HTML부터 목록이 차 있게 만들고, curl로 HTML 안에 주문이 들어 있는지 직접 확인해요. 106의 `useOptimistic`, 107의 주문 API와 `lib/order-api.ts`, 110의 `Providers`와 `OrderBoard`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/103-next-deploy/next-deploy-slides.html) · [PDF 받기](https://axroadmap.com/decks/103-next-deploy/next-deploy-slides.pdf) | [102 · Next.js 9: 이미지, 폰트, 환경 변수](../102-next-assets-env) | 준비 중 |

<!-- /curriculum:top -->

## 학습 목표

- `useMutation`의 `mutationFn`에 107의 `PATCH /api/orders/[id]`를 부르는 함수를 넣고, 버튼에서 `mutation.mutate(o.id)`로 부를 수 있어요.
- `isPending`과 `variables`를 같이 봐서 누른 줄에만 "바꾸는 중"을 보여 줄 수 있어요.
- `onSuccess`에서 `queryClient.invalidateQueries({ queryKey: ["orders"] })`를 부르면 같은 키를 쓰는 화면(110의 `/orders`)까지 다시 받는다는 것을 설명할 수 있어요.
- 106의 `useOptimistic`과 TanStack Query의 `onMutate` 낙관적 업데이트가 어디서 다른지 코드로 비교할 수 있어요.
- 서버 컴포넌트에서 `prefetchQuery`, `dehydrate`, `HydrationBoundary`로 첫 HTML에 주문을 넣고, curl로 있을 때와 없을 때를 비교할 수 있어요.
- 서버에서는 `fetch("/api/orders")` 대신 `getOrders()`를 바로 부르는 까닭을 알아요.
- `await connection()`과 `loading.tsx`가 이 화면을 요청 때 만들게 하고 기다리는 글을 먼저 보낸다는 것을 build의 Route 표(◐)로 확인할 수 있어요.

## 시작하기 전에

- 110이 끝난 `~/next-cafe`(Next.js 16.5.1, React 19.3.1, `@tanstack/react-query` 5.108.7)를 이어서 고쳐요. `app/providers.tsx`가 `QueryClientProvider`(기본 `staleTime` 60초)와 Devtools를 감싸고, `components/OrderBoard.tsx`가 `useQuery({ queryKey: ["orders"], queryFn: fetchOrders, refetchInterval: 5000 })`로 `/orders`를 그려요.
- 107의 주문 API를 그대로 써요. `GET`과 `POST /api/orders`, `PATCH`와 `DELETE /api/orders/[id]`(zod로 `status` 검사), 주문은 `data/orders.json`에 쌓이고 서버 코드는 `data/orders.ts`의 `getOrders`, `updateOrderStatus`로 읽고 써요.
- 106의 `SoldOutToggle`(`useOptimistic`과 `useTransition`)을 비교하는 데 다시 봐요. 104의 Server Action, 98의 `'use client'`, 97의 `loading.tsx`, 100의 Cache Components, 103의 `npm run build` Route 표도 배운 것으로 써요.
- `npm run dev`(`http://localhost:3000`)와 92의 `~/cafe-server` 파이썬 서버(`uv run python -m http.server 8000`, 공지용)를 켜 둬요.
- 다루지 않아요: 무한 쿼리(`useInfiniteQuery`), 오프라인에서 쌓아 두기, 여러 mutation의 순서 맞추기, 로그인과 관리 화면 막기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 주문을 완료로 바꾸려면 curl을 쳐야 하는 가게, 서버는 완료인데 화면은 준비 중, 읽기(useQuery)와 쓰기(useMutation)와 미리 받기 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | `useMutation`과 `mutate`, `onSuccess`의 `invalidateQueries` 한 줄, dev 터미널의 PATCH 뒤 GET |
| 3 · 하나씩 보기 | 9~13 | `mutationFn`과 `patchOrderStatus`, `isPending`과 `variables`로 누른 줄만, 한 번 누르면 일어나는 순서, 같은 키를 쓰는 `/orders`까지 바뀌는 까닭, `onSuccess`에 `return`을 붙이면 |
| 4 · 서버에서 미리 받기 | 14~20 | prefetch 없는 HTML의 빈 `<ul>`, `prefetchQuery`와 `dehydrate`와 `HydrationBoundary`, curl로 본 주문 세 줄, `staleTime`이 있으면 브라우저가 또 받지 않는 것, 서버에서는 `getOrders`를 바로, `await connection()`과 Route 표의 ◐, `loading.tsx` 글이 먼저 오는 HTML |
| 5 · 비교하기 | 21~23 | 106 `useOptimistic`과 `onMutate`(코드만), Server Action과 `useOptimistic`과 `useMutation`, prefetch 있을 때와 없을 때 |
| 6 · 오류와 함정 | 24~27 | 서버 prefetch에 `fetchOrders`를 넣어 조용히 빈 목록, prefetch 키와 useQuery 키가 다를 때, `invalidateQueries` 키 오타, `loading.tsx` 없이 `connection()` |
| 7 · 실제 상황 | 28~30 | 실패하면 안내 한 줄(404와 `isError`), 계산대와 주방 태블릿, `npm start`에서 새 주문이 새로고침마다 들어오는 것 |
| 정리 | 31~33 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
읽기      useQuery({ queryKey: ["orders"] })        캐시 칸 ["orders"]를 읽어요
쓰기      mutate(1) → PATCH /api/orders/1
          onSuccess → invalidateQueries(["orders"])  같은 칸을 다시 받아요

서버      prefetchQuery(getOrders) → dehydrate → <HydrationBoundary>
브라우저  ["orders"] 칸이 처음부터 차 있어요 (staleTime 60초 동안 다시 안 받아요)
```

- 받기는 `useQuery`, 바꾸기는 `useMutation`이에요. `useMutation`은 버튼을 누를 때(`mutate`)만 `mutationFn`을 불러요.
- 바꾼 뒤 화면을 맞추는 일은 내가 해요. `onSuccess`에서 `invalidateQueries`로 같은 키를 "낡았어요"라고 표시하면 그 키를 보는 화면이 다시 받아요.
- 서버에서 미리 받은 데이터는 `dehydrate`로 HTML에 실어 보내고, `HydrationBoundary`가 브라우저의 같은 키 칸에 넣어 줘요.

```tsx
// components/OrderAdmin.tsx (부분)
const mutation = useMutation({
  mutationFn: (id: number) => patchOrderStatus(id, "완료"),
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ["orders"] });
  },
});

<button
  disabled={mutation.isPending && mutation.variables === o.id}
  onClick={() => mutation.mutate(o.id)}
>
  {mutation.isPending && mutation.variables === o.id ? "바꾸는 중" : "완료로 바꾸기"}
</button>
```

`isPending`은 "지금 무언가 바꾸는 중"이고 `variables`는 "`mutate`에 넘긴 값"이에요. 둘을 같이 봐야 1번을 눌렀을 때 1번 줄만 "바꾸는 중"이 돼요.

```tsx
// app/admin/orders/page.tsx (부분)
export default async function AdminOrdersPage() {
  await connection();
  const queryClient = new QueryClient();
  await queryClient.prefetchQuery({ queryKey: ["orders"], queryFn: getOrders });
  return (
    <HydrationBoundary state={dehydrate(queryClient)}>
      <OrderAdmin />
    </HydrationBoundary>
  );
}
```

서버에는 브라우저 주소창이 없어서 `fetch("/api/orders")`의 짧은 주소를 읽지 못해요. 서버 컴포넌트는 이미 서버 안에 있으니 Route Handler를 거치지 않고 `getOrders()`로 파일을 바로 읽어요.

106의 `useOptimistic`과 TanStack Query의 `onMutate`를 나란히 놓으면 이래요. 둘 다 서버 대답 전에 화면을 먼저 바꿔요.

```tsx
// 106 SoldOutToggle: 실패하면 React가 원래 props로 되돌려요
const [optimisticSoldOut, setOptimisticSoldOut] = useOptimistic(soldOut);
startTransition(async () => {
  setOptimisticSoldOut(!optimisticSoldOut);
  await toggleSoldOut(id);
});

// TanStack Query: 캐시 칸을 직접 고치고, 실패하면 내가 되돌려요
useMutation({
  mutationFn: (id: number) => patchOrderStatus(id, "완료"),
  onMutate: async (id) => {
    await queryClient.cancelQueries({ queryKey: ["orders"] });
    const before = queryClient.getQueryData<Order[]>(["orders"]);
    queryClient.setQueryData<Order[]>(["orders"], (old = []) =>
      old.map((o) => (o.id === id ? { ...o, status: "완료" } : o)),
    );
    return { before };
  },
  onError: (_error, _id, context) => {
    queryClient.setQueryData(["orders"], context?.before);
  },
  onSettled: () => queryClient.invalidateQueries({ queryKey: ["orders"] }),
});
```

| | 104·105 Server Action + `updateTag` | 106 `useOptimistic` | 111 `useMutation` + `invalidateQueries` |
| --- | --- | --- | --- |
| 서버에 보내는 길 | Server Action 함수 | Server Action 함수 | Route Handler(`PATCH /api/orders/1`) |
| 화면을 새로 맞추는 쪽 | Next가 페이지를 다시 그려요 | Next가 다시 그리고 그 전까지 임시 값 | TanStack Query가 같은 키를 다시 받아요 |
| 기다리는 표시 | `useFormStatus`의 `pending` | `useTransition`의 `isPending` | `mutation.isPending`과 `variables` |
| 실패하면 | 오류 화면이나 반환값 | 원래 값으로 저절로 | `onError`, `isError`(되돌리기는 직접) |
| 잘 맞는 곳 | 폼, 서버 컴포넌트 화면 | 버튼 하나 바꾸기 | 여러 화면이 같은 데이터를 볼 때 |

## 실습

먼저 주문을 세 개 넣어요. 107의 `POST /api/orders`예요. 라떼는 품절이라 모카와 녹차를 골랐어요.

```bash
curl -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"하늘","items":[{"menuId":1,"qty":2}]}'
curl -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"바다","items":[{"menuId":3,"qty":1},{"menuId":4,"qty":1}]}'
curl -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"구름","items":[{"menuId":1,"qty":1}]}'
```

```
{"id":1,"customer":"하늘","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"준비 중","createdAt":"2026-12-15T04:11:00.044Z"}
{"id":2,"customer":"바다","items":[{"menuId":3,"name":"모카","price":5500,"qty":1},{"menuId":4,"name":"녹차","price":4800,"qty":1}],"total":10300,"status":"준비 중","createdAt":"2026-12-15T04:11:00.059Z"}
{"id":3,"customer":"구름","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":1}],"total":4500,"status":"준비 중","createdAt":"2026-12-15T04:11:00.074Z"}
```

`lib/order-api.ts`에 상태를 바꾸는 함수를 더해요. 110의 `fetchOrders`와 같은 모양이고, 107의 PATCH를 불러요.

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

맨 위 import는 `import type { Order, OrderStatus } from "@/data/orders";`로 고쳐요. 그다음 `components/OrderAdmin.tsx`를 만들어요(`'use client'`, `useQuery`와 `useMutation`, 위 핵심 개념의 버튼). 상태가 "완료"인 줄은 버튼 대신 초록 글자 "완료"를 보여 줘요.

처음에는 `app/admin/orders/page.tsx`가 `<OrderAdmin />`만 그리게 하고 HTML을 받아 봐요.

```bash
curl -s http://localhost:3000/admin/orders | grep -o "완료로 바꾸기" | wc -l
```

```
0
```

HTML 안에는 `<ul class="mt-6 space-y-3"></ul>`만 있어요. 주문은 브라우저가 JS를 받은 뒤 `/api/orders`로 따로 받아요. 이제 page를 서버에서 미리 받는 모양(위 핵심 개념)으로 바꾸고, 같은 폴더에 `loading.tsx`(`주문을 불러오는 중이에요…`)를 둬요. 다시 받아 봐요.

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
 PATCH /api/orders/1 200 in 18ms (next.js: 11ms, application-code: 7ms)
 GET /api/orders 200 in 10ms (next.js: 1.8ms, application-code: 9ms)
```

PATCH가 성공한 다음 `invalidateQueries`가 같은 키를 다시 받아서 GET이 한 번 더 찍혀요. 같은 일을 시간 순서로 찍으면 이래요.

```
 110ms  [mutation] isPending=true isError=false variables=1  1번 버튼 "바꾸는 중" 2번 버튼 "완료로 바꾸기"
 110ms  fetch PATCH /api/orders/1
 144ms  onSuccess, invalidateQueries(["orders"])
 144ms  [orders] fetchStatus=fetching  1번 준비 중 / 2번 준비 중 / 3번 준비 중
 144ms  fetch GET /api/orders
 145ms  [mutation] isPending=false isError=false variables=1  1번 버튼 "완료로 바꾸기" 2번 버튼 "완료로 바꾸기"
 160ms  [orders] fetchStatus=idle  1번 완료 / 2번 준비 중 / 3번 준비 중
```

위쪽 막대의 "주문 현황"을 누르면 `/orders`에도 1번이 "완료"로 보여요. 같은 탭의 두 화면은 `["orders"]` 캐시 칸 하나를 같이 써요.

한 가지 바꿔 보기: 145ms와 160ms 사이 15ms 동안은 `isPending`이 이미 false인데 목록은 아직 "준비 중"이라 버튼이 잠깐 "완료로 바꾸기"로 돌아와요. `onSuccess`를 `() => queryClient.invalidateQueries({ queryKey: ["orders"] })`처럼 돌려주는 모양으로 바꾸면 다시 받기가 끝날 때까지 기다려요.

```
 132ms  onSuccess, invalidateQueries(["orders"])
 133ms  fetch GET /api/orders
 147ms  [orders] fetchStatus=idle  1번 완료 / 2번 준비 중 / 3번 준비 중
 147ms  [mutation] isPending=false isError=false variables=1  1번 버튼 "완료로 바꾸기" 2번 버튼 "완료로 바꾸기"
```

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

◐는 `loading.tsx` 글만 build 때 미리 만들고, 주문 목록은 요청이 올 때 서버에서 만든다는 뜻이에요(103). `npm start`로 띄우고 주문을 하나 더 넣은 뒤 다시 받으면 새 주문이 바로 들어 있어요.

```
<span class="flex-1">하늘<!-- --> 님 · <!-- -->9000<!-- -->원<
<span class="flex-1">바다<!-- --> 님 · <!-- -->10300<!-- -->원<
<span class="flex-1">구름<!-- --> 님 · <!-- -->4500<!-- -->원<
<span class="flex-1">별<!-- --> 님 · <!-- -->9600<!-- -->원<
```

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
| `curl -X PATCH http://localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"완료"}'` | 버튼 없이 상태 바꾸기(107) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 서버 파일은 "완료"인데 화면은 "준비 중" | `onSuccess`에서 다시 받지 않았거나 `invalidateQueries`의 키가 달라요(`["order"]`) | `useQuery`와 똑같은 `["orders"]`로 `invalidateQueries`를 불러요 |
| curl로 받은 HTML에 `<ul class="mt-6 space-y-3"></ul>`만 있음, 오류는 없음 | 서버 `prefetchQuery`에 `fetchOrders`를 넣었어요. `prefetchQuery`는 실패해도 오류를 던지지 않아요 | 서버에서는 `queryFn: getOrders`를 써요 |
| `TypeError: Failed to parse URL from /api/orders` | 서버에서 짧은 주소로 `fetch`했어요(`fetchQuery`로 바꾸면 이 오류가 보여요) | 서버는 `getOrders()`를 바로 불러요 |
| HTML에 `"queryKey":["admin-orders"]`는 있는데 주문 줄은 0개 | prefetch 키와 `useQuery` 키가 달라요 | 두 곳 모두 `["orders"]`로 맞춰요 |
| `Route "/admin/orders": Next.js encountered uncached data during prerendering.` | `loading.tsx`(Suspense) 없이 `connection()`이나 파일 읽기를 했어요 | `app/admin/orders/loading.tsx`를 둬요 |
| `{"error":"없는 주문이에요"}` (HTTP 404) | 없는 주문 번호로 PATCH했어요. `mutation.isError`가 true가 돼요 | `mutation.isError`일 때 안내 글을 보여 줘요 |
| `{"error":"status는 '준비 중'이나 '완료'여야 해요"}` (HTTP 400) | `status`에 다른 글자를 보냈어요(107의 zod 검사) | `"준비 중"`이나 `"완료"`만 보내요 |
| 버튼이 아주 잠깐 "완료로 바꾸기"로 돌아왔다가 "완료"가 됨 | `onSuccess`가 다시 받기를 기다리지 않아요 | `onSuccess: () => queryClient.invalidateQueries(...)`처럼 돌려줘요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/
  start/             111 끝 모양 next-cafe (app, components, data, stores, lib)
    components/OrderAdmin.tsx        useQuery + useMutation, 누른 줄만 "바꾸는 중"
    app/admin/orders/page.tsx        connection, prefetchQuery(getOrders), dehydrate, HydrationBoundary
    app/admin/orders/loading.tsx     주문을 불러오는 중이에요…
    lib/order-api.ts                 fetchOrders(110) + patchOrderStatus
    app/admin/page.tsx               "주문 관리로 가기" 링크
  root/              next.config.ts, .env.example, .gitignore
  cafe-server/api/   notice.json
  make_images.py     메뉴 그림
```

출력은 실제 Next.js 16.5.1, React 19.3.1, `@tanstack/react-query`와 `@tanstack/query-core` 5.108.7, zod 4.6.7을 Node.js v26.14.0에서 실행해 옮겼고, 경로는 `~/next-cafe`로 바꿔 적었어요. dev와 start는 3111번 포트로 띄우고 README에는 3000으로 적었어요. 브라우저가 없어서 버튼을 누르는 장면은 `@tanstack/query-core`의 `QueryClient`, `QueryObserver`, `MutationObserver`에 OrderAdmin과 같은 옵션과 실제 `lib/order-api.ts`를 넣고 Node에서 돌려 dev 서버에 실제 요청을 보낸 기록이에요(밀리초 값은 그 실행의 값). 브라우저 화면 모습은 글로만 설명했어요. 첫 HTML은 curl로 받은 실제 응답이에요. `staleTime` 장면은 서버 `QueryClient`에서 `dehydrate`한 값을 JSON으로 바꿔 다른 `QueryClient`에 `hydrate`해서 확인했어요. Google Fonts에 닿지 않는 환경이라 build는 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 글꼴 CSS만 흉내 냈어요(화면과 Route 표에는 영향이 없어요).

`await connection()`을 빼도 이 코드에서는 build의 Route 표가 똑같이 ◐ /admin/orders였어요. `readFile`이 비동기라서 Next가 그 자리에서 요청 때로 미뤄 주기 때문이에요. dev에서 `loading.tsx`까지 빼면 오류가 가리키는 줄이 `connection()` 줄에서 `data/orders.ts`의 `readFile` 줄로 바뀌어요. 슬라이드에서는 "이 화면은 요청 때마다 만든다고 맨 위에 분명히 적는 줄"로 설명하고, 동기로 끝나는 저장소(예: better-sqlite3)로 바꾸면 build 때 주문이 굳을 수 있다는 공식 문서 설명을 덧붙여요.

```bash
# tools/start와 tools/root를 ~/next-cafe에 넣은 뒤 (data/orders.json은 [])
cd ~/next-cafe && npx next dev -p 3111
# 다른 터미널: 주문 세 개 넣고 첫 HTML 받기
curl -X POST http://localhost:3111/api/orders -H "Content-Type: application/json" -d '{"customer":"하늘","items":[{"menuId":1,"qty":2}]}'
curl -s http://localhost:3111/admin/orders > captures/02-admin-orders-prefetch.html
# 버튼 장면: query-core로 OrderAdmin과 같은 순서를 따라가요
node --no-warnings captures/scripts/mutation-sim.mjs                     # 기본
RETURN=1 node --no-warnings captures/scripts/mutation-sim.mjs            # onSuccess에서 돌려주기
KEY='["order"]' node --no-warnings captures/scripts/mutation-sim.mjs     # 키 오타
ID=99 node --no-warnings captures/scripts/mutation-sim.mjs               # 404
NOINV=1 node --no-warnings captures/scripts/mutation-sim.mjs             # 다시 받지 않기
node --no-warnings captures/scripts/hydrate-sim.mjs                      # staleTime 60초와 0
NEXT_FONT_GOOGLE_MOCKED_RESPONSES=$PWD/captures/scripts/fontmock.js npx next build
```

원본 출력과 스크립트는 작업용 프로젝트의 `captures/`에 번호 순서로 있어요(01 주문 넣기, 02와 03 prefetch 있을 때와 없을 때, 04~06·19·21 mutation 순서, 07 PATCH curl, 08과 09 서버의 `fetchOrders`, 10~15 `connection`과 `loading.tsx`, 16 start의 새 주문, 17 hydrate, 18 키가 다를 때, 20 HTML 안의 순서).

</details>

---

<!-- curriculum:nav -->

[← 이전: 102 · Next.js 9: 이미지, 폰트, 환경 변수](../102-next-assets-env) · [커리큘럼](../README.md)

<!-- /curriculum:nav -->
