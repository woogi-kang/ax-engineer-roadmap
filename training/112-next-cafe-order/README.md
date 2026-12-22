# Next.js 19강 · 미니 프로젝트: 카페 주문 앱

> 11강부터 18강까지 기능을 하나씩 만들었어요. 가게는 메뉴를 추가하고 품절을 바꿀 수 있고(11~13강), 주문 API가 있고(14강), 손님은 메뉴를 검색해서(15강) 장바구니에 담을 수 있어요(16강). 주문 현황은 5초마다 다시 받고(17강), 가게는 주문을 완료로 바꿔요(18강). 그런데 장바구니에 담은 커피를 주문할 버튼이 아직 없어요. 이 챕터에서는 파일 두 개를 새로 써서 흐름을 이어요. 첫째는 `app/cart/actions.ts`의 Server Action `placeOrder`이고, 둘째는 `components/OrderForm.tsx`예요. 끝에는 손님 한 명이 검색, 담기, 주문, 현황 보기를 거치고 가게가 완료로 바꾸는 흐름이 처음부터 끝까지 이어져요. 메뉴, 검색어, 장바구니, 주문 결과, 주문 목록을 각각 어디에 두었는지도 한 표로 정리해요. 18강까지 만든 `~/next-cafe`와 React 13강의 `~/cafe-server`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/112-next-cafe-order/next-cafe-order-slides.html) · [PDF 받기](https://axroadmap.com/decks/112-next-cafe-order/next-cafe-order-slides.pdf) | [Next.js 18강 · TanStack Query: 변경과 미리 불러오기](../111-next-query-mutation) | [Supabase 1강 · Supabase 소개](../113-supabase-intro) |

<!-- /curriculum:top -->

## 학습 목표

- 11~18강에서 만든 조각을 손님의 주문 흐름 하나(검색, 담기, 주문, 현황, 완료)로 잇고, 각 단계가 어느 챕터의 무엇인지 말할 수 있어요.
- 장바구니를 숨은 칸 `items`에 JSON 글자로 담아 Server Action `placeOrder`로 보내고, 서버에서 `JSON.parse`와 zod로 검사할 수 있어요.
- 14강의 `addOrder`를 다시 써서 주문을 저장하고, 서버가 이름과 가격을 메뉴에서 다시 채우는 까닭을 설명할 수 있어요.
- `useActionState`가 돌려준 `orderId`로 완료 화면을 보여 주고, `useEffect`에서 장바구니를 비울 수 있어요.
- 메뉴, 검색어, 장바구니, 주문 결과, 주문 목록을 서버 컴포넌트, URL, Zustand, Server Action, TanStack Query 중 어디에 두었는지 표로 정리할 수 있어요.
- `"use server"`가 빠졌을 때, `async`가 아닌 함수를 export했을 때, 숨은 칸에 배열을 그대로 넣었을 때 나는 오류를 읽고 고칠 수 있어요.

## 시작하기 전에

- 18강의 끝 모양 `~/next-cafe`(Next.js 16.5.1, `npm run dev`의 `http://localhost:3000`)를 이어서 고쳐요. 이미 있는 것은 이래요.
  - `/menu`: 서버 컴포넌트가 `getMenus()`로 메뉴를 읽고, `MenuFilter`가 검색어를 주소의 `?q=`에 둬요(15강). 카드의 `QtyButton`은 Zustand의 `useCartStore`로 담고 빼요(16강).
  - `/cart`: `CartList`가 장바구니와 합계를 보여 줘요. 주문하기 버튼은 아직 없어요.
  - `/orders`: `OrderBoard`가 `useQuery`의 `refetchInterval: 5000`으로 `/api/orders`를 5초마다 다시 받아요(17강).
  - `/admin/orders`: `OrderAdmin`이 `useMutation`으로 `PATCH /api/orders/:id`를 보내 완료로 바꿔요(18강).
  - `data/orders.ts`: 14강에서 만든 `addOrder`, `getOrders`, `updateOrderStatus`, `OrderError`가 `data/orders.json`에 주문을 적어요.
- React 13강의 `~/cafe-server`와 파이썬 서버(`uv run python -m http.server 8000`)를 켜 둬요. `/menu`의 공지를 물어요.
- 11강의 `"use server"`와 Server Action, 12강의 `useActionState`와 zod `safeParse`, `z.flattenError`, 자바스크립트 7강의 `JSON.stringify`와 `JSON.parse`, React 9강의 `useEffect`를 배운 것으로 써요.
- 다루지 않아요: 로그인과 회원, 결제, 실시간 알림(WebSocket), 데이터베이스(다음 챕터).

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 11~18강에서 따로 만든 조각들, 담기는 되는데 주문 버튼이 없는 /cart, 손님 한 명의 흐름 큰 그림과 새로 쓰는 파일 두 개 |
| 2 · 가장 작은 예제 | 6~8 | `app/cart/actions.ts`의 `placeOrder`, `components/OrderForm.tsx`와 `useActionState`, 첫 주문 "1번 주문을 받았어요" |
| 3 · 하나씩 보기 | 9~14 | 숨은 칸 `items`와 `JSON.stringify`, `readItems`의 `JSON.parse`와 zod 검사(빈 장바구니, JSON이 아닌 글자, 이름 빈칸), `addOrder` 다시 쓰기, 서버가 이름과 가격을 다시 채우는 까닭, 품절이면 `OrderError` 문구, `orderId`와 `useEffect`의 `clear` |
| 4 · 한 흐름으로 따라가기 | 15~20 | `/menu?q=카` 검색(15강), 수량 버튼과 장바구니 수(16강), 이름 적고 주문(11강·12강), 완료 화면과 주문 현황 링크, 5초마다 받는 `/orders`(17강), `/admin/orders`에서 완료로(18강) |
| 5 · 상태는 어디에 | 21~22 | 상태 다섯 가지 정리표, 새 상태를 둘 곳을 고르는 질문 순서 |
| 6 · 비교하기 | 23~24 | 같은 `addOrder`를 쓰는 `placeOrder`와 `POST /api/orders`, `useActionState`와 `useMutation` |
| 7 · 오류와 함정 | 25~27 | `"use server"`가 빠진 actions.ts, `async`가 아닌 함수를 export, 숨은 칸에 배열을 그대로(`String(...)`으로 감싸면 "장바구니 내용을 읽지 못했어요") |
| 8 · 실제 상황 | 28~30 | 담아 둔 사이 품절된 모카, 가격을 바꿔 보낸 주문, Vercel에서는 `data/*.json`에 쓸 수 없어요(다음 챕터 예고) |
| 정리 | 31~33 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
브라우저                                        Next 서버
/menu?q=카      ─ URL(15강) ─────────────────▶  menu/page.tsx: getMenus()로 읽고 q로 거르기
[−] 2잔 [+]     ─ Zustand cart(16강), 브라우저에만
/cart [주문하기] ─ placeOrder(FormData) ─────▶  cart/actions.ts: JSON.parse, zod, addOrder
                ◀─ { message, orderId } ────    data/orders.json에 한 줄 더하기
  useEffect: orderId가 생기면 clear()
/orders         ─ useQuery 5초마다 GET ─────▶  /api/orders: getOrders()  (17강)
/admin/orders   ─ useMutation PATCH ────────▶  /api/orders/1: updateOrderStatus()  (18강)
```

**새로 쓰는 코드는 두 파일이에요.** 18강과 19강의 끝 모양을 비교하면 `app/cart/actions.ts`와 `components/OrderForm.tsx`가 새로 생기고, `app/cart/page.tsx`에는 `<OrderForm />` 두 줄만 더해져요. 나머지는 11~18강에서 만든 것을 그대로 불러요.

**장바구니는 브라우저에만 있어요.** Zustand 장바구니는 손님 브라우저의 메모리와 `localStorage`의 `cart`에 있어요. 그래서 서버로 보내려면 폼에 실어야 해요. FormData의 값은 글자만 되니 배열을 `JSON.stringify`로 글자로 바꿔 숨은 칸 `items`에 넣고, 서버에서 `JSON.parse`로 되돌려요.

**서버는 손님이 보낸 이름과 가격을 믿지 않아요.** 숨은 칸은 개발자 도구나 curl로 누구나 고칠 수 있어요. 그래서 `items`에는 `menuId`와 `qty`만 담아요. zod는 모르는 칸(`name`, `price`)을 버리고, `addOrder`는 `getMenus()`에서 그 번호의 이름과 가격을 다시 찾아 합계를 계산해요. 품절인지도 여기서 다시 봐요.

**장바구니는 주문이 성공한 뒤에 브라우저가 비워요.** 서버는 브라우저의 장바구니에 손댈 수 없어요. `placeOrder`가 `orderId`를 돌려주면 `OrderForm`의 `useEffect`가 `clear()`를 불러요. 품절이나 이름 빈칸으로 실패하면 `orderId`가 없으니 장바구니가 그대로 남아요.

| 상태 | 어디에 두었나 | 누가 바꾸나 | 이 앱에서 |
| --- | --- | --- | --- |
| 메뉴 목록, 가격, 품절 | 서버 컴포넌트(`getMenus()`, 7강의 `use cache`) | 가게(`/admin`, `updateTag("menus")`) | `/menu`, `/admin`, `addOrder` |
| 검색어와 정렬 | URL(`/menu?q=카&sort=price-asc`) | 손님 입력, `router.replace` | `MenuFilter`(15강) |
| 장바구니 | Zustand(`localStorage`의 `cart`) | 손님의 `+` `−` 버튼, 주문 성공 뒤 `clear` | `QtyButton`, `CartCount`, `CartList`(16강) |
| 주문 넣기와 그 결과 | Server Action(`placeOrder`)과 `useActionState` | 주문하기 버튼 | `OrderForm`(19강) |
| 주문 목록과 상태 | TanStack Query(`["orders"]`, 5초마다) | 서버의 `data/orders.json`, 가게의 PATCH | `OrderBoard`(17강), `OrderAdmin`(18강) |

**새 상태는 질문 순서로 둘 곳을 골라요.** 서버의 파일이나 데이터베이스에 있어야 하는 값이면 서버 컴포넌트에서 읽어요. 주소를 보내면 같은 화면이 나와야 하는 값이면 URL에 둬요. 이 손님의 브라우저에서만 쓰고 페이지를 옮겨도 남아야 하면 Zustand에 둬요. 폼 하나를 보내고 그 결과만 보여 주면 Server Action과 `useActionState`를 써요. 서버에 있는 목록을 브라우저가 계속 새로 받아야 하면 TanStack Query를 써요.

| | `placeOrder`(Server Action) | `POST /api/orders`(14강 Route Handler) | `OrderAdmin`(18강 `useMutation`) |
| --- | --- | --- | --- |
| 부르는 쪽 | 우리 앱의 `<form action>`이 쓰라고 만들어요. 번호를 알면 밖에서도 불려요 | `fetch`, curl, 다른 앱 누구나 | 버튼의 `onClick`에서 `fetch` |
| 보내는 것 | FormData(`items`는 JSON 글자) | JSON 본문 | JSON 본문(`PATCH`) |
| 검사와 저장 | 같은 모양의 zod, `addOrder` | 같은 모양의 zod, `addOrder` | zod, `updateOrderStatus` |
| 돌려받는 것 | `{ message, orderId }`가 `state`로 | 201과 주문, 실패면 400과 `{ error }` | 주문 JSON, `onSuccess`에서 `invalidateQueries` |
| 기다리는 중 | `useActionState`의 `pending` | 직접 만들어요 | `mutation.isPending` |

`placeOrder`도 누구나 부를 수 있는 공개 POST 주소예요(11강). 주소와 번호를 Next가 정해서 다른 앱이 쓰기에 불편할 뿐, 막힌 것은 아니에요. 그래서 zod 검사와 품절 확인을 `POST /api/orders`와 똑같이 해요.

## 실습

파이썬 서버를 켜고, 다른 터미널에서 개발 서버를 켜요.

```bash
cd ~/cafe-server
uv run python -m http.server 8000
```

```bash
cd ~/next-cafe
npm run dev
```

`app/cart/actions.ts`를 새로 만들어요. 첫 줄의 `"use server"`가 이 파일의 함수를 서버에서만 실행하게 해요(11강). 검사 모양은 14강의 `app/api/orders/route.ts`와 같고, 손님에게 보일 문구만 더했어요.

```ts
"use server";

import { z } from "zod";
import { addOrder, OrderError } from "@/data/orders";

const OrderSchema = z.object({
  customer: z.string().trim().min(1, "주문하는 분 이름을 적어 주세요"),
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().positive(),
      }),
      "장바구니 내용을 읽지 못했어요",
    )
    .min(1, "장바구니가 비어 있어요"),
});

export type OrderFormState = {
  message: string;
  orderId?: number;
  errors?: {
    customer?: string[];
    items?: string[];
  };
  customer?: string;
};

function readItems(formData: FormData): unknown {
  try {
    return JSON.parse(String(formData.get("items") ?? "[]"));
  } catch {
    return null;
  }
}

export async function placeOrder(
  prevState: OrderFormState,
  formData: FormData,
): Promise<OrderFormState> {
  const customer = String(formData.get("customer") ?? "");
  const result = OrderSchema.safeParse({
    customer,
    items: readItems(formData),
  });

  if (!result.success) {
    return {
      message: "주문 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      customer,
    };
  }

  try {
    const order = await addOrder(result.data.customer, result.data.items);
    return { message: `${order.id}번 주문을 받았어요`, orderId: order.id };
  } catch (error) {
    if (error instanceof OrderError) {
      return { message: error.message, customer };
    }
    throw error;
  }
}
```

`readItems`는 `JSON.parse`를 `try`, `catch`로 감싸요. 누가 `items`에 JSON이 아닌 글자를 넣어 보내면 `JSON.parse`가 오류를 던지는데, 그대로 두면 Server Action이 터져서 손님에게 오류 화면이 떠요. JSON이 아니면 `null`을 돌려주고, `null`은 배열이 아니니 zod가 `z.array`의 두 번째 인자 "장바구니 내용을 읽지 못했어요"를 칸 오류로 알려 줘요.

`components/OrderForm.tsx`를 새로 만들어요. `useActionState`의 세 번째 값 `pending`으로 보내는 동안 버튼을 막아서 같은 주문이 두 번 들어가지 않게 해요.

```tsx
"use client";

import Link from "next/link";
import { useActionState, useEffect } from "react";
import { placeOrder, type OrderFormState } from "@/app/cart/actions";
import { useCartStore } from "./CartStoreProvider";

const initialState: OrderFormState = { message: "" };

export default function OrderForm() {
  const items = useCartStore((s) => s.items);
  const clear = useCartStore((s) => s.clear);
  const [state, formAction, pending] = useActionState(placeOrder, initialState);

  useEffect(() => {
    if (state.orderId) {
      clear();
    }
  }, [state.orderId, clear]);

  if (state.orderId) {
    return (
      <div className="mt-6">
        <p className="text-xl font-bold text-amber-900">{state.message}</p>
        <Link
          href="/orders"
          className="mt-2 inline-block text-amber-800 underline"
        >
          주문 현황 보기
        </Link>
      </div>
    );
  }

  return (
    <form action={formAction} className="mt-6 space-y-3">
      <input
        type="hidden"
        name="items"
        value={JSON.stringify(
          items.map((i) => ({ menuId: i.menuId, qty: i.qty })),
        )}
      />
      <input
        name="customer"
        placeholder="주문하는 분 이름"
        defaultValue={state.customer}
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
      />
      {state.errors?.customer && (
        <p className="text-sm text-red-700">{state.errors.customer[0]}</p>
      )}
      {state.errors?.items && (
        <p className="text-sm text-red-700">{state.errors.items[0]}</p>
      )}
      <button
        disabled={pending}
        className="ml-3 rounded-lg bg-amber-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
      >
        {pending ? "주문하는 중..." : "주문하기"}
      </button>
      {state.message && !state.errors && (
        <p className="text-red-700">{state.message}</p>
      )}
    </form>
  );
}
```

`app/cart/page.tsx`에는 두 줄만 더해요.

```tsx
import OrderForm from "@/components/OrderForm";
// ...
      <CartList />
      <OrderForm />
```

이제 손님이 되어 브라우저로 따라가요.

1. `http://localhost:3000/menu`의 검색칸에 `카`를 적어요. 주소가 `/menu?q=카`로 바뀌고 아메리카노와 모카만 남아요(15강). 라떼는 품절이라 카드에 수량 버튼 대신 "오늘은 품절이에요"가 있어요.
2. 아메리카노의 `+`를 두 번, 모카의 `+`를 한 번 눌러요. 위 메뉴줄이 "장바구니 3잔"이 돼요(16강).
3. "장바구니 3잔"을 눌러 `/cart`로 가요. 이름을 비운 채 주문하기를 누르면 칸 아래에 "주문하는 분 이름을 적어 주세요"가 나오고 장바구니는 그대로예요.
4. 이름에 `하늘`을 적고 주문하기를 눌러요. "1번 주문을 받았어요"와 "주문 현황 보기" 링크가 나오고, 메뉴줄이 "장바구니 0잔"이 돼요.

`npm run dev` 터미널에는 Server Action을 부른 줄이 찍혀요. FormData는 `{}`로만 보여요.

```
 POST /cart 200 in 59ms (next.js: 1.1ms, application-code: 58ms)
  └─ ƒ placeOrder({"customer":"","errors":{"customer":"[Array]"},"message":"주문 내용을 확인해 주세요"}, {}) in 22ms app/cart/actions.ts
```

첫 인자는 앞의 결과(`prevState`)예요. 3번에서 이름을 비우고 처음 보냈을 때는 `{"message":""}`였고, 4번에서 하늘로 보낼 때는 그 이름 빈칸 결과가 들어와요. 처음 보낸 줄은 ` POST /cart 200 in 42ms (next.js: 3ms, application-code: 38ms)`와 `└─ ƒ placeOrder({"message":""}, {}) in 4ms`였어요.

저장된 주문을 봐요. `/orders`의 `OrderBoard`가 5초마다 받는 주소와 같아요.

```bash
curl -s localhost:3000/api/orders
```

```
[{"id":1,"customer":"하늘","items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2},{"menuId":3,"name":"모카","price":5500,"qty":1}],"total":14500,"status":"준비 중","createdAt":"2026-12-15T04:58:49.980Z"}]
```

같은 폼을 다섯 가지로 보내면 `placeOrder`가 이렇게 돌려줘요. 브라우저가 보내는 요청과 같은 요청을 curl로 보내 받은 값이에요(만든 방법은 강사용 칸에 있어요). 이 값이 `useActionState`의 `state`가 돼요.

```
빈 장바구니       {"message":"주문 내용을 확인해 주세요","errors":{"items":["장바구니가 비어 있어요"]},"customer":"하늘"}
JSON이 아닌 items  {"message":"주문 내용을 확인해 주세요","errors":{"items":["장바구니 내용을 읽지 못했어요"]},"customer":"하늘"}
이름 빈칸         {"message":"주문 내용을 확인해 주세요","errors":{"customer":["주문하는 분 이름을 적어 주세요"]},"customer":""}
품절(라떼)        {"message":"라떼는 지금 품절이에요","customer":"바다"}
정상              {"message":"1번 주문을 받았어요","orderId":1}
```

두 번째 줄은 `items`에 `abc`를 넣어 보낸 결과예요. `JSON.parse`가 던진 오류를 `readItems`가 `null`로 바꿔서 Server Action이 터지지 않고 칸 오류가 돌아와요.

실패한 네 가지에는 `orderId`가 없어서 장바구니가 비지 않아요. `customer`를 돌려주니 이름 칸의 `defaultValue`로 적은 이름이 남아요. 이름에 띄어쓰기만 적어도 `trim()` 때문에 이름 빈칸과 같은 결과예요.

가게가 되어 `http://localhost:3000/admin/orders`에서 1번의 "완료로 바꾸기"를 눌러요(18강). `OrderAdmin`의 `useMutation`이 `PATCH /api/orders/1`을 보내고, 성공하면 `invalidateQueries`로 목록을 다시 받아요. `npm run dev` 터미널에 이렇게 찍혀요.

```
 PATCH /api/orders/1 200 in 911ms (next.js: 876ms, application-code: 35ms)
 GET /api/orders 200 in 19ms (next.js: 0.9ms, application-code: 18ms)
 GET /api/orders 200 in 47ms (next.js: 10ms, application-code: 37ms)
```

버튼 없이 같은 요청을 보내려면 `curl -s -X PATCH localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"완료"}'`를 써요.

손님 화면 `/orders`는 새로고침하지 않아도 5초 안에 1번이 "완료"로 바뀌어요(17강).

한 가지 바꿔 보기: 숨은 칸에 가격을 바꿔 넣어 보내 봐요. 아래는 바다가 아메리카노 2잔을 `"price":100`으로 적어 보낸 2번 주문이 `data/orders.json`에 저장된 모양의 끝부분이에요. 합계는 200원이 아니라 9000원이에요.

```
        "name": "아메리카노",
        "price": 4500,
        "qty": 2
      }
    ],
    "total": 9000,
```

담아 둔 사이에 품절이 되면 어떻게 될까요? 하늘이 모카 1잔을 담아 둔 사이에 가게가 `/admin`에서 모카를 품절로 바꿨어요(13강의 `toggleSoldOut`, `updateTag("menus")`). 장바구니는 브라우저에 있으니 모카가 그대로 남아 있어요. 그대로 주문하면 `addOrder`가 새로 읽은 메뉴에서 품절을 보고 `OrderError`를 던지고, `placeOrder`가 그 문구를 돌려줘요.

```
{"message":"모카는 지금 품절이에요","customer":"하늘"}
```

`orderId`가 없으니 장바구니는 비지 않아요. 손님이 모카만 빼고 다시 주문하면 돼요. 품절 검사를 브라우저의 카드에만 맡기면 이 주문이 그대로 들어갔을 거예요.

올리기 전에 build로 타입을 확인해요(10강). 이 챕터에서 바뀐 페이지만 옮겼어요.

```bash
npm run build
```

```
├ ◐ /admin/orders
├ ƒ /api/orders
├ ƒ /api/orders/[id]
├ ○ /cart
├ ◐ /menu
├ ○ /orders
```

`/cart`와 `/orders`는 ○(Static)이에요. 장바구니와 주문 목록은 페이지가 아니라 브라우저에서 채우기 때문이에요. 주문은 `/cart` 페이지가 아니라 `placeOrder`가 서버에서 받아요.

지금 주문은 `data/orders.json` 파일에 적혀요. 10강처럼 Vercel에 올리면 메뉴는 열리지만 주문은 저장되지 않아요. Vercel 서버에서는 배포한 프로젝트의 파일을 고쳐 쓸 수 없기 때문이에요. 다음 챕터에서는 Supabase 데이터베이스로 옮겨요. 이때 `data/menus.ts`와 `data/orders.ts`의 함수 이름(`getMenus`, `addOrder`, `getOrders`, `updateOrderStatus`)은 그대로 두고 함수 안쪽만 파일 읽기에서 데이터베이스 묻기로 바꿔요. 함수를 부르는 쪽은 이름만 알면 되니, 이 챕터에서 쓴 `placeOrder`와 `OrderForm`은 그대로 둘 수 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜요. Server Action을 부르면 `└─ ƒ placeOrder(...)` 줄이 찍혀요 |
| `curl -s localhost:3000/api/orders` | 저장된 주문을 JSON으로 봐요(`/orders`가 5초마다 받는 주소) |
| `cat data/orders.json` | 파일에 적힌 주문을 봐요 |
| `curl -s -X PATCH localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"완료"}'` | `/admin/orders`의 완료 버튼과 같은 요청이에요 |
| `echo "[]" > data/orders.json` | 연습한 주문을 지워요. 다음 주문은 다시 1번이에요 |
| `npm run build` | 올리기 전에 타입 오류를 잡아요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `It is not allowed to define inline "use cache" annotated functions in Client Components.` | `actions.ts` 첫 줄의 `"use server"`가 빠져서 `data/orders.ts`와 `data/menus.ts`까지 브라우저 코드가 됐어요. 같은 build에 `depends on "cacheLife"`, `does not support external modules (request: node:fs/promises)`도 같이 나와요 | `actions.ts` 맨 첫 줄에 `"use server";`를 적어요 |
| `Server Actions must be async functions.` | `"use server"` 파일에서 `async`가 아닌 함수를 export했어요 | 그 함수는 다른 파일로 옮기거나 `OrderForm` 안에 둬요. 이 파일에서는 `async` 함수와 `type`만 export해요 |
| `error TS2322: Type '{ menuId: number; qty: number; }[]' is not assignable to type 'string \| number \| readonly string[] \| undefined'.` | 숨은 칸 `value`에 배열을 그대로 넣었어요 | `JSON.stringify(...)`로 감싸요 |
| `장바구니 내용을 읽지 못했어요`(빨간 글자) | `items`가 JSON 배열이 아니에요. 숨은 칸을 `String(배열)`로 감싸면 `"[object Object]"`가 가요 | `JSON.stringify(...)`로 감싸요 |
| `장바구니가 비어 있어요`(빨간 글자) | `items`가 `[]`예요 | `/menu`에서 담고 와요 |
| `주문하는 분 이름을 적어 주세요` | 이름이 비었거나 띄어쓰기만 있어요 | 이름을 적어요 |
| `라떼는 지금 품절이에요` | 담아 둔 메뉴를 가게가 품절로 바꿨어요 | 장바구니에서 빼고 다시 주문해요 |
| 주문했는데 장바구니가 그대로예요 | `useEffect`의 `clear()`가 없거나, `placeOrder`가 `orderId`를 돌려주지 않아요 | 성공할 때 `orderId`를 돌려주고 `useEffect`에서 `clear()`를 불러요 |
| `/orders`에 새 주문이 바로 안 보여요 | 5초마다 다시 받아요(17강) | 5초 기다리거나 새로고침해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/
  start/             18강 끝 모양에 app/cart/actions.ts, components/OrderForm.tsx를 더한 next-cafe 끝 모양
                     (app, components, data, stores, lib. app/cart/page.tsx에 <OrderForm /> 두 줄)
  root/              next.config.ts, .env.example, .gitignore (9강)
  cafe-server/api/   notice.json
  make_images.py     메뉴 그림 5장(아메리카노, 라떼, 모카, 녹차, 새 메뉴)을 그려요
  action.sh          브라우저 JS와 같은 Next-Action 요청으로 placeOrder, toggleSoldOut을 불러 돌려받은 값을 봐요
  demo.js            덱이 보여 주는 것을 실제 next-cafe에서 돌려 out/에 저장해요(dev 서버, Chromium 캡처, curl, 함정 build)
  strip.cjs          터미널 출력의 색 코드를 지워요
  out/               demo.js가 받은 값(res.json)과 화면 캡처(shots/)
  gen.py             slides/*.html과 deck.json을 만들어요(base.py, slides.py, slides2.py를 불러요)
```

출력은 실제 Next.js 16.5.1, React 19.3.1, zod 4.6.7, zustand 5.1.0, @tanstack/react-query 5.108.7을 Node.js v26.14.0에서 실행해 옮겼고 경로는 `~/next-cafe`로 바꿔 적었어요. 개발 서버는 3112번 포트로 띄웠고 README의 명령은 수강생 기준 3000번으로 적었어요(출력에 포트가 나오는 줄은 옮기지 않았어요). 만든 곳에서 Google Fonts에 닿지 않아 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 글꼴 응답만 바꿔 build했고, 옮긴 출력에는 영향이 없어요. 빈 장바구니, JSON이 아닌 items, 이름 빈칸, 품절(라떼) 결과는 `tools/action.sh place`로 받은 RSC 응답의 `1:` 줄이고, 정상 주문과 모카 품절 결과는 실제 Chromium에서 주문하기를 눌러 받은 응답이에요. 화면 모습은 `tools/demo.js`가 Playwright로 찍은 캡처예요(`tools/out/shots/`). JS 없이 보내는 폼(`$ACTION_REF_1` 숨은 칸)으로 보내도 받은 HTML에 같은 문구가 들어 있는 것을 확인했어요. 오류와 함정의 메시지는 작업용 프로젝트에서 코드를 바꿔 `npx next build`로 받은 출력이에요. `createdAt` 값은 실제로 주문한 시각이에요.

```bash
# 2강의 ~/next-cafe(추천 기본값)에 19강 끝 모양을 덮어써요
cp -r tools/start/app tools/start/components tools/start/data tools/start/stores tools/start/lib ~/next-cafe/
cp tools/root/next.config.ts ~/next-cafe/ && cp tools/root/.env.example ~/next-cafe/.env.local
python3 tools/make_images.py ~/next-cafe/public/images
cd ~/next-cafe && npm install zod zustand @tanstack/react-query @tanstack/react-query-devtools
npm run build
npm run dev
# 다른 터미널에서 (/cart, /admin을 한 번씩 연 뒤, 레포의 training/112-next-cafe-order에서)
bash tools/action.sh place '[]' '하늘'
bash tools/action.sh place 'abc' '하늘'
bash tools/action.sh place '[{"menuId":1,"qty":2}]' ''
bash tools/action.sh place '[{"menuId":2,"qty":1},{"menuId":3,"qty":1}]' '바다'
bash tools/action.sh place '[{"menuId":1,"qty":2},{"menuId":3,"qty":1}]' '하늘'
bash tools/action.sh place '[{"menuId":1,"qty":2,"name":"아메리카노","price":100}]' '바다'
bash tools/action.sh toggle 3
bash tools/action.sh place '[{"menuId":3,"qty":1}]' '하늘'
bash tools/action.sh toggle 3
curl -s localhost:3000/api/orders
```

덱의 값과 캡처를 다시 받고 덱을 다시 만들려면 챕터 폴더에서 이렇게 해요. `demo.js`는 React 13강의 파이썬 서버가 8000번에서 답하고 있어야 하고, `~/next-cafe`의 app, components, data, stores, lib을 바꿔 써요.

```bash
PROJ=~/next-cafe PORT=3112 node tools/demo.js
python3 tools/gen.py slides
node ../tools/build_player.js slides next-cafe-order-slides.html
node ../tools/export.js slides next-cafe-order-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 18강 · TanStack Query: 변경과 미리 불러오기](../111-next-query-mutation) · [커리큘럼](../README.md) · [다음: Supabase 1강 · Supabase 소개 →](../113-supabase-intro)

<!-- /curriculum:nav -->
