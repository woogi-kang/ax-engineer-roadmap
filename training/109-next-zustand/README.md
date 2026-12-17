# Next.js 16강 · 전역 상태 관리 (Context, Zustand)

> 메뉴 카드의 + 버튼을 눌러 아메리카노를 두 잔 담았는데, 위쪽 메뉴 줄에는 몇 잔 담았는지 보이지 않아요. 카드마다 `useState`로 자기 잔 수만 세기 때문이에요. React 10강에서는 가장 가까운 부모로 state를 올려 props로 내려 줬어요. Next.js에서는 메뉴 줄이 `app/layout.tsx`에, 카드가 `app/menu/page.tsx`에 있어서 그 방법이 막혀요. 이 챕터에서는 Context로 먼저 풀어 보고 한계를 로그로 확인한 뒤, Zustand store 하나를 헤더의 "장바구니 N잔"과 카드의 수량 버튼이 같이 쓰게 만들어요. React 12강에서 직접 쓴 localStorage 코드는 `persist` 한 겹으로 바꾸고, 서버가 여러 사람의 요청을 함께 처리하는 Next.js에 맞게 요청마다 store를 만들어 Provider로 내려 줘요. 끝은 `/cart` 페이지예요. 15강까지 만든 `~/next-cafe`와 React 13강의 `~/cafe-server`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/109-next-zustand/next-zustand-slides.html) · [PDF 받기](https://axroadmap.com/decks/109-next-zustand/next-zustand-slides.pdf) | [Next.js 15강 · URL로 검색 상태 관리하기](../108-next-url-state) | [Next.js 17강 · TanStack Query: 조회와 캐시](../110-next-tanstack-query) |

<!-- /curriculum:top -->

## 학습 목표

- React 10강의 props 넘기기로는 layout의 메뉴 줄과 page의 카드가 값을 나눌 수 없는 까닭을 설명할 수 있어요.
- Context로 장바구니를 나눠 보고, Provider 값이 바뀌면 그 값을 쓰는 컴포넌트가 모두 다시 그려진다는 것을 로그로 확인할 수 있어요.
- Zustand의 `create`로 store를 만들고, selector로 필요한 값만 골라 읽을 수 있어요.
- `persist`로 장바구니를 localStorage에 저장하고, React 12강에서 직접 쓴 effect 코드와 비교할 수 있어요.
- 모듈에 둔 store 하나를 서버에서 모든 요청이 같이 쓴다는 것을 알고, `createStore`와 Provider로 요청마다 store를 만들 수 있어요.
- 서버 HTML이 늘 0잔으로 오는 까닭을 알고, `skipHydration`과 `useEffect` 안의 `rehydrate()`로 저장한 장바구니를 그린 뒤에 불러올 수 있어요.
- 같은 store로 `/cart` 페이지의 목록, 합계, 비우기를 만들 수 있어요.

## 시작하기 전에

- 15강의 끝 모양 `~/next-cafe`(Next.js 16.5.1, React 19.3.1, `npm run dev`의 `http://localhost:3000`)를 이어서 고쳐요. 메뉴 줄은 `app/layout.tsx`에 있고, `app/menu/page.tsx`가 15강의 검색어와 정렬(URL)로 고른 메뉴를 `MenuCard`로 그려요. 카드 안의 `QtyButton`(`'use client'`)은 5강부터 쓴 `useState`로 자기 잔 수만 세요.
- React 13강의 `~/cafe-server`와 파이썬 서버(`uv run python -m http.server 8000`)를 켜 둬요. 메뉴 페이지의 공지를 물어요.
- React 10강의 부모 state와 함수 props, React 12강의 localStorage와 `JSON.stringify` `JSON.parse`, `useState(() => ...)` 처음 값, 개발 서버(StrictMode)에서 두 번 실행되는 것, 5강의 서버 컴포넌트와 `'use client'`, 10강의 `npm run build`와 `npm start`, 자바스크립트 5~6강의 `map` `filter` `find` `reduce`, 자바스크립트 11강의 펼치기를 배운 것으로 써요.
- 다루지 않아요: Redux, Jotai, 서버 데이터 캐시(17강), 장바구니를 서버에 저장하기, Zustand의 devtools와 immer 미들웨어, `useSyncExternalStore` 직접 쓰기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~8 | 카드는 2잔인데 메뉴 줄에는 장바구니가 없는 15강 끝 모양, React 10강의 props 넘기기 복습, Next에서는 공통 부모가 layout이라 `useState` 오류와 `children`만 받는 `LayoutProps`, Context로 짧게 풀기, 한 잔에 모든 카드가 다시 그려지는 Context의 한계, store 하나를 골라 읽는 큰 그림 |
| 2 · 가장 작은 예제 | 9~11 | `npm install zustand`, `create`로 만든 장바구니 store, 메뉴 줄과 카드가 같은 값을 쓰는 화면 |
| 3 · 하나씩 보기 | 12~15 | `set`과 `(state) => 새 값`, selector 한 줄로 고르기, 고른 값이 바뀐 컴포넌트만 다시 그리는 로그, store를 통째로 받으면 다시 모두 그리는 로그 |
| 4 · persist로 저장하기 | 16~18 | React 12강의 effect 두 개 대신 `persist` 한 겹, localStorage의 `cart` 값 모양, F5 뒤에도 3잔 |
| 5 · Next.js에서 store 만들기 | 19~26 | 서버 하나가 여러 사람 요청을 처리하는 그림, 모듈 store에 하늘이 담은 잔이 바다 요청에 남는 실험, `createStore`로 store 만드는 함수, `CartStoreProvider`와 `useCartStore`, 요청마다 새 store 로그, 서버 HTML은 늘 0잔, React 12강 방식으로 그리는 중에 localStorage를 읽어 낸 hydration 오류, `skipHydration`과 `rehydrate()` |
| 6 · 비교하기 | 27~28 | props와 Context와 Zustand, React 12강의 localStorage 코드와 `persist` |
| 7 · 오류와 함정 | 29~31 | Provider 밖에서 부른 `useCartStore`, 새 객체를 돌려주는 selector의 무한 반복, `rehydrate()`를 빼먹어 저장한 3잔이 1잔으로 덮이는 것 |
| 8 · 실제 상황 | 32~33 | `/cart` 페이지의 목록, 합계, 비우기, 메뉴 줄을 눌러 `/cart`로 가도 그대로인 장바구니와 build 때 만든 0잔 HTML |
| 정리 | 34~36 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
app/layout.tsx (서버)
 └─ CartStoreProvider ('use client')    요청마다 store 하나를 만들어 Context로 내려 줘요
     ├─ nav
     │   └─ CartCount       useCartStore((s) => 모든 잔의 합)
     └─ {children}  app/menu/page.tsx (서버)
         └─ MenuCard × 4
             └─ QtyButton   useCartStore((s) => 이 메뉴의 잔 수)
                            useCartStore((s) => s.add)

브라우저 localStorage "cart"  ←→  persist (그린 뒤 useEffect에서 rehydrate)
```

- React 10강에서는 `Header`와 `MenuList`를 둘 다 그리는 `App`이 `cart`를 들고 아래로 넘겼어요. Next.js에서 메뉴 줄과 카드를 둘 다 그리는 가장 가까운 부모는 `app/layout.tsx`예요. layout은 서버 컴포넌트라 `useState`를 못 쓰고, props도 `children`과 `params`만 받아요.
- Context는 `'use client'` 파일의 Provider로 layout을 감싸서 메뉴 줄과 카드가 같은 `items`를 쓰게 해요. 다만 Provider 값이 바뀌면 `useCart()`를 부른 컴포넌트가 모두 다시 그려져요. 아메리카노 한 잔에 모카와 녹차 카드도 다시 그려요.
- Zustand store는 컴포넌트 밖에 있는 값과 함수 한 묶음이에요. 컴포넌트는 `useCartStore((s) => ...)`로 필요한 값만 골라 읽고, 고른 값이 바뀔 때만 다시 그려요. `add`, `remove`, `clear`도 store 안에 있어서 props로 넘기지 않아요.
- `create`로 만든 store는 파일(모듈)이 처음 불릴 때 한 번 만들어져요. 브라우저는 손님 한 명의 탭이라 괜찮지만, 서버는 프로세스 하나가 하늘과 바다의 요청을 같이 처리해요. 그래서 `createStore`로 store를 만드는 함수를 두고, `CartStoreProvider`가 그릴 때 하나씩 만들어 Context로 내려 줘요.
- 서버에는 localStorage가 없어서 HTML은 늘 0잔으로 와요. 브라우저가 처음 그릴 때 3잔을 그리면 서버 HTML과 달라 hydration 오류가 나요. `skipHydration: true`로 store를 만들 때는 읽지 않고, 그린 뒤 `useEffect`에서 `store.persist.rehydrate()`로 불러와요.

| | props(React 10강) | Context | Zustand + Provider(16강) |
| --- | --- | --- | --- |
| 값이 사는 곳 | 가장 가까운 부모 state | Provider의 state | store(요청마다 하나) |
| layout과 page 사이 | 못 넘겨요 | 돼요 | 돼요 |
| 바꾸는 함수 | props로 넘겨요 | Provider 값에 넣어요 | store 안에 있어요 |
| 한 잔 담으면 다시 그리기 | 부모 아래 모두 | `useCart()`를 부른 컴포넌트 모두 | 고른 값이 바뀐 컴포넌트만 |
| 새로고침 뒤 | 직접 저장(React 12강) | 직접 저장(React 12강) | `persist` |

## 실습

### 1. 지금 모양 보기 (1파트)

`npm run dev`를 켜고 `http://localhost:3000/menu`에서 아메리카노의 +를 두 번 눌러요. 카드는 `2잔`이 되는데 메뉴 줄은 `홈 메뉴 소개 관리` 그대로예요.

layout에서 잔 수를 세 보려고 `useState`를 넣으면 이렇게 멈춰요.

```
⨯ ./app/layout.tsx:4:10
Error: You're importing a module that depends on `useState` into a React Server Component module. This API is only available in Client Components. To fix, mark the file (or its parent) with the `"use client"` directive.
```

page에서 잔 수를 받으려고 `RootLayout({ children, count }: LayoutProps<"/">)`라고 적으면 VS Code와 `npx tsc --noEmit`이 `error TS2339: Property 'count' does not exist on type 'LayoutProps<"/">'.`로 막아요.

### 2. Context로 먼저 풀어 보기 (1파트)

`components/CartContext.tsx`(`'use client'`)에서 `createContext`로 `CartContext`를 만들어요. `CartProvider`는 `useState`로 `items`를 들고, React 10강의 `handleAdd`처럼 `setItems`로 바꾸는 `add`, `remove`와 함께 `<CartContext.Provider value={{ items, add, remove }}>`로 내려 줘요. 컴포넌트는 `const { items, add, remove } = useCart();`로 꺼내요.

layout에서 `<CartProvider>`로 메뉴 줄과 `{children}`을 감싸고, 메뉴 줄 끝에 `<CartCount />`를 둬요. `CartCount`와 `QtyButton`에 `console.log`를 한 줄씩 넣고 아메리카노의 +를 한 번 누르면 F12 Console에 이렇게 찍혀요. 개발 서버는 한 번 더 그려 보기 때문에(React 12강의 StrictMode) 두 줄씩이에요.

```
CartCount 그려요
CartCount 그려요
QtyButton 아메리카노 그려요
QtyButton 아메리카노 그려요
QtyButton 모카 그려요
QtyButton 모카 그려요
QtyButton 녹차 그려요
QtyButton 녹차 그려요
```

메뉴 줄은 `장바구니 1잔`이 돼요. 그런데 잔 수가 그대로인 모카와 녹차 카드도 다시 그렸어요.

### 3. Zustand 설치와 가장 작은 store (2~3파트)

```bash
cd ~/next-cafe
npm install zustand
```

```
added 1 package, and audited 397 packages in 864ms

148 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
```

앞에 eslint 쪽 `npm warn` 줄이 여러 개 나올 수 있어요. 마지막 줄이 `found 0 vulnerabilities`면 설치가 끝난 거예요. `stores/cart-store.ts`를 만들어요. 맨 위에는 `CartItem`(`menuId`, `name`, `price`, `qty`)과 `CartStore`(`items`, `add`, `remove`, `clear`) 타입을 적어요. `create` 안의 함수는 `set`을 받아 처음 값과 바꾸는 함수를 돌려줘요. `set((state) => ({ items: ... }))`는 지금 값을 받아 새 값을 돌려주는 React 9강의 `setQty((prev) => ...)`와 같은 모양이에요.

```ts
import { create } from "zustand";

export const useCartStore = create<CartStore>()((set) => ({
  items: [],
  add: (menu) =>
    set((state) => {
      const found = state.items.find((i) => i.menuId === menu.id);
      if (found) {
        return {
          items: state.items.map((i) =>
            i.menuId === menu.id ? { ...i, qty: i.qty + 1 } : i,
          ),
        };
      }
      return {
        items: [
          ...state.items,
          { menuId: menu.id, name: menu.name, price: menu.price, qty: 1 },
        ],
      };
    }),
  remove: (menuId) =>
    set((state) => ({
      items: state.items
        .map((i) => (i.menuId === menuId ? { ...i, qty: i.qty - 1 } : i))
        .filter((i) => i.qty > 0),
    })),
  clear: () => set({ items: [] }),
}));
```

`CartCount`는 합만, `QtyButton`은 자기 메뉴의 잔 수와 함수만 골라요. `MenuCard`는 `<QtyButton id={id} name={name} price={price} />`로 넘겨요.

```tsx
// CartCount
const count = useCartStore((s) => s.items.reduce((sum, i) => sum + i.qty, 0));
// QtyButton
const qty = useCartStore(
  (s) => s.items.find((i) => i.menuId === id)?.qty ?? 0,
);
const add = useCartStore((s) => s.add);
const remove = useCartStore((s) => s.remove);
```

아메리카노의 +를 한 번 누르면 Console에는 이것만 찍혀요.

```
CartCount 그려요
CartCount 그려요
QtyButton 아메리카노 그려요
QtyButton 아메리카노 그려요
```

`QtyButton`에서 `const { items, add, remove } = useCartStore();`처럼 통째로 받으면 2번처럼 세 카드가 모두 다시 그려요. `items`가 바뀌면 고른 값 전체가 바뀐 것이기 때문이에요.

### 4. persist로 저장하기 (4파트)

React 12강에서는 저장 effect와 불러오기를 직접 썼어요. 이번에는 store를 `persist`로 한 겹 감싸고 이름만 정해요.

```ts
import { persist } from "zustand/middleware";

export const useCartStore = create<CartStore>()(
  persist(
    (set) => ({
      items: [],
      // add, remove, clear는 그대로
    }),
    { name: "cart" },
  ),
);
```

+를 세 번 누르면 localStorage의 `cart`에 이 글자가 들어가요. `state` 안에 store 값이, `version`에 저장 모양 번호가 있어요. 함수는 저장하지 않아요.

```
{"state":{"items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":3}]},"version":0}
```

F5를 눌러도 메뉴 줄은 `장바구니 3잔`, 아메리카노 카드는 `3잔`이에요.

### 5. 요청마다 store 만들기 (5파트)

먼저 `create`로 만든 store가 서버에서 어떻게 쓰이는지 실험해요. store 파일 맨 위에 `console.log("cart store를 만들어요");`를 넣고, 서버에서 store를 읽고 쓰는 실험용 `ServerPeek` 컴포넌트를 메뉴 page에 둬요(주소에 `?add=1`이 있으면 모카 한 잔을 담아요). `npm run build`와 `npm start`로 띄운 뒤 바다, 하늘(`/menu?add=1`), 바다 순서로 열면 터미널에 이렇게 찍혀요.

```
cart store를 만들어요
서버 store에 든 잔: 0
[zustand persist middleware] Unable to update item 'cart', the given storage is currently unavailable.
서버 store에 든 잔: 1
서버 store에 든 잔: 1
```

store는 한 번만 만들어졌고, 하늘이 담은 모카 한 잔이 바다의 요청에도 남아 있어요. 가운데 줄은 서버에 localStorage가 없어서 저장을 못 했다는 경고예요. 세 HTML의 메뉴 줄은 모두 0잔이었어요. Zustand 5.1.0의 hook은 서버에서 처음 값으로 그리기 때문이에요. 그래도 서버에서 store를 읽거나 쓰는 코드가 하나라도 생기면 이렇게 다른 사람의 값이 섞여요. 실험이 끝나면 `ServerPeek`는 지워요.

`stores/cart-store.ts`를 store를 만드는 함수로 바꾸고, 아래의 `components/CartStoreProvider.tsx`를 만들어요. `create` 대신 `zustand/vanilla`의 `createStore`를 쓰고, 옵션에 `skipHydration: true`를 더해요. 가운데 `add`, `remove`, `clear`는 3번과 같아요.

```ts
import { createStore } from "zustand/vanilla";
import { persist } from "zustand/middleware";

export const createCartStore = () => {
  return createStore<CartStore>()(
    persist(
      (set) => ({
        items: [],
        // add, remove, clear는 그대로
      }),
      { name: "cart", skipHydration: true },
    ),
  );
};
```

```tsx
"use client";

import { createContext, useContext, useEffect, useState } from "react";
import { useStore } from "zustand";
import { createCartStore, type CartStore } from "@/stores/cart-store";

type CartStoreApi = ReturnType<typeof createCartStore>;

const CartStoreContext = createContext<CartStoreApi | undefined>(undefined);

export function CartStoreProvider({ children }: { children: React.ReactNode }) {
  const [store] = useState(() => createCartStore());

  useEffect(() => {
    store.persist.rehydrate();
  }, [store]);

  return (
    <CartStoreContext.Provider value={store}>
      {children}
    </CartStoreContext.Provider>
  );
}

export function useCartStore<T>(selector: (store: CartStore) => T): T {
  const store = useContext(CartStoreContext);
  if (!store) {
    throw new Error("useCartStore는 CartStoreProvider 안에서만 쓸 수 있어요");
  }
  return useStore(store, selector);
}
```

- `useState(() => createCartStore())`는 이 Provider가 처음 그려질 때 한 번만 store를 만들어요. 서버에서는 요청마다, 브라우저에서는 탭마다 하나예요.
- Context에는 store 자체를 넣어요. store는 바뀌지 않으니 Context 때문에 다시 그리는 일은 없고, 다시 그리기는 `useStore(store, selector)`가 고른 값으로 정해요. `CartCount`와 `QtyButton`은 import 줄만 `./CartStoreProvider`로 바꿔요.

layout은 메뉴 줄과 `{children}`을 `<CartStoreProvider>`로 감싸요. 실험용 `console.log`를 `createCartStore` 안으로 옮기고 같은 순서로 다시 열면 요청마다 store를 새로 만들어요.

```
menus.json에서 메뉴를 읽어요
cart store를 만들어요
파이썬 서버에 공지를 물어요
cart store를 만들어요
cart store를 만들어요
```

### 6. 서버 HTML과 hydration (5파트)

브라우저의 localStorage에 3잔이 있어도 서버가 보내는 HTML의 메뉴 줄은 0잔이에요.

```bash
curl -s http://localhost:3000/menu | grep -o '장바구니 <!-- -->[0-9]*<!-- -->잔'
```

```
장바구니 <!-- -->0<!-- -->잔
```

React 12강처럼 처음 값에서 localStorage를 읽으면 어떻게 될까요? Context 버전의 `useState(() => { ... localStorage.getItem("cart") ... })`는 서버에서 먼저 멈춰요.

```
⨯ TypeError: Cannot read properties of undefined (reading 'getItem')
    at CartProvider (components/CartContext.tsx:16:37)
(node:28335) ExperimentalWarning: localStorage is not available because --localstorage-file was not provided.
```

`if (typeof window === "undefined") { return []; }`로 서버를 건너뛰면 이번에는 브라우저 Console에 hydration 오류가 나요. 서버 HTML의 `0`과 브라우저가 처음 그린 `3`이 달라요.

```
Hydration failed because the server rendered text didn't match the client. As a result this tree will be regenerated on the client.
...
                        <CartCount>
                          <LinkComponent href="/cart" className="ml-auto">
                            <a className="ml-auto" ref={function} onClick={function onClick} ...>
+                             3
-                             0
```

Zustand 버전은 `skipHydration: true`라서 store를 만들 때 localStorage를 읽지 않아요. 브라우저도 서버처럼 0잔으로 처음 그리고, 그린 뒤 `useEffect`의 `rehydrate()`가 3잔을 불러와요. Zustand 5.1.0의 `useStore`는 hydration 때 처음 값을 읽어서 `skipHydration`을 빼도 오류는 나지 않았어요. 그래도 그리는 중에 만드는 store가 저장소를 읽지 않도록 켜 둬요. `CartCount`에 `console.log`를 넣고 3잔을 저장한 채 F5를 누르면 이렇게 찍혀요.

```
CartCount 그려요: 0잔
CartCount 그려요: 0잔
CartCount 그려요: 3잔
CartCount 그려요: 3잔
```

### 7. /cart 페이지 (8파트)

`components/CartList.tsx`(`'use client'`)는 `items`와 `clear`를 골라 목록, 합계, 비우기 버튼을 그려요. `app/cart/page.tsx`는 서버 컴포넌트 그대로 `<CartList />`만 둬요. 아메리카노 3잔, 모카 1잔을 저장하고 `/cart`를 열면 `아메리카노 3잔 13500원`, `모카 1잔 5500원` 두 줄 아래에 `합계 19000원`과 비우기 버튼이 보여요. 메뉴 줄은 `장바구니 4잔`이에요.

비우기를 누르면 메뉴 줄이 `장바구니 0잔`, 목록 자리가 `장바구니가 비어 있어요`가 되고 localStorage의 `cart`는 `{"state":{"items":[]},"version":0}`이 돼요.

메뉴에서 2잔을 담고 메뉴 줄의 `장바구니 2잔`을 누르면 새로고침 없이 `/cart`로 가고 `아메리카노 2잔 9000원`, `합계 9000원`이 보여요. layout과 그 안의 Provider는 페이지를 옮겨도 그대로라 store도 그대로예요. `npm run build`의 Route 표에서 `/cart`는 `○`예요. build 때 만든 HTML에는 `장바구니 0잔`과 `장바구니가 비어 있어요`가 들어 있고, 담은 잔은 브라우저가 채워요.

## 명령어 요약

| 명령과 코드 | 하는 일 |
| --- | --- |
| `npm install zustand` | Zustand를 설치해요(5.1.0) |
| `create<T>()((set) => ({ ... }))` | 모듈에 store 하나를 만들고 hook을 돌려줘요. 브라우저만 쓰는 앱용이에요 |
| `createStore<T>()(...)` (`zustand/vanilla`) | store만 만들어요. 함수 안에서 불러 요청마다 하나씩 만들어요 |
| `useStore(store, (s) => s.값)` | Provider로 받은 store에서 값 하나를 골라 읽어요 |
| `set((state) => ({ items: ... }))` | 지금 값을 받아 새 값을 돌려줘요 |
| `persist(..., { name: "cart" })` | localStorage의 `cart`에 저장하고 불러와요 |
| `skipHydration: true` + `store.persist.rehydrate()` | 그린 뒤 `useEffect`에서 불러와요 |
| `useShallow((s) => ({ ... }))` | 여러 값을 객체로 고를 때 무한 반복을 막아요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| ``You're importing a module that depends on `useState` into a React Server Component module.`` | 서버 컴포넌트인 layout에 state를 넣었어요 | state는 `'use client'` 파일(Provider나 store)로 옮겨요 |
| `Property 'count' does not exist on type 'LayoutProps<"/">'.` | layout은 `children`과 `params`만 받아요 | page에서 올려 보내지 말고 store를 같이 써요 |
| `useCartStore는 CartStoreProvider 안에서만 쓸 수 있어요` | `CartCount`를 Provider 밖에 뒀어요 | layout에서 메뉴 줄까지 `<CartStoreProvider>`로 감싸요 |
| `Attempted to call useCartStore() from the server but useCartStore is on the client.` | 서버 컴포넌트 page에서 hook을 불렀어요 | `CartList` 같은 `'use client'` 컴포넌트에서 불러요 |
| `The result of getServerSnapshot should be cached to avoid an infinite loop`, `Maximum update depth exceeded.` | selector가 부를 때마다 새 객체를 돌려줘요 | 값마다 따로 고르거나 `useShallow`로 감싸요 |
| `Hydration failed because the server rendered text didn't match the client.` | 처음 그릴 때 localStorage 값을 그렸어요 | `skipHydration: true`로 만들고 `useEffect`에서 `rehydrate()`해요 |
| `TypeError: Cannot read properties of undefined (reading 'getItem')` | 서버에서 `localStorage`를 읽었어요 | 그리는 중에 읽지 말고 `persist`에 맡겨요 |
| `[zustand persist middleware] Unable to update item 'cart', the given storage is currently unavailable.` | 서버에서 store 값을 바꿨어요 | 서버에서 store에 쓰지 않아요. 담기는 버튼(브라우저)에서만 해요 |
| F5 뒤 0잔, 담으면 저장한 잔이 덮여요 | `skipHydration`만 켜고 `rehydrate()`를 빼먹었어요 | Provider의 `useEffect`에 `store.persist.rehydrate()`를 둬요 |
| 아메리카노만 담았는데 모든 카드가 다시 그려요 | Context나 `useCartStore()`로 통째로 받았어요 | selector로 필요한 값만 골라요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/
  start/             16강 끝 모양 (15강에서 stores/cart-store.ts, CartStoreProvider, CartCount, CartList, app/cart를 더하고 layout, MenuCard, QtyButton을 고쳤어요)
  root/              next.config.ts, .env.example, .gitignore (9강)
  cafe-server/api/   notice.json
  make_images.py     9강의 메뉴 그림을 그려요
  variants/          장면별로 바꿔 끼우는 파일 (ctx, global, leak, persist)
  pages.py           장면별 앱 모양을 tools/pages/에 써요
  demo.js            dev, build, start와 Playwright Chromium을 실제로 돌려 tools/out/에 남겨요
  gen.py             장 생성 (base.py, slides.py, slides2.py)
next-zustand-slides.html
next-zustand-slides.pdf
```

출력은 실제 Next.js 16.5.1, React 19.3.1, Zustand 5.1.0, TypeScript 5.9.3, Python 3.13 `http.server`를 Node.js v26.14.0에서 실행해 옮겼고 경로는 `~/next-cafe`로 바꿔 적었어요. 작업 환경에서는 3109번 포트로 띄웠고 README에는 수업 기본값 3000으로 적었어요. 브라우저 장면(버튼 누르기, Console 줄, localStorage 값, hydration 오류, F5, `/cart`로 이동)은 `tools/demo.js`가 Playwright Chromium으로 실제 서버를 띄워 찍었어요. 장의 DevTools 칸은 그 Console과 localStorage 값을 옮겨 그린 그림이에요. Google Fonts에 닿지 않는 환경이라 개발 서버의 글꼴 경고 줄은 뺐고, `npm run build`는 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 글꼴 응답을 대신 넣고 돌렸어요. `npm install zustand`의 eslint `npm warn` 줄은 이 예제 프로젝트의 eslint 판에서 나온 것이라 줄였어요.

Zustand 5.1.0의 `useStore`는 서버에서 그릴 때와 hydration 때 `getInitialState()`(처음 값)를 읽어요. 그래서 `skipHydration`을 빼도 이 판에서는 hydration 오류가 나지 않았고(로그는 같은 0, 0, 3, 3), 5번의 실험에서도 HTML의 메뉴 줄은 0잔이었어요. 수업 코드는 store를 그리는 중에 만들면서 localStorage를 읽지 않도록 `skipHydration`과 `useEffect`의 `rehydrate()`를 써요. hydration 오류 장면은 React 12강 방식(Context의 `useState(() => localStorage...)`)으로 실제로 낸 것이에요. 서버의 모듈 store 실험(`ServerPeek`)은 개발 서버가 store 모듈을 두 벌 만들어 숫자가 어지러워서 `npm run build`와 `npm start`로 찍었어요.

```bash
cd ~/next-cafe && npm install zustand
cp -r ~/ax-engineer-roadmap/training/109-next-zustand/tools/start/{app,components,data,stores} .
cd ~/cafe-server && uv run python -m http.server 8000
cd ~/next-cafe && npm run dev
curl -s http://localhost:3000/menu | grep -o '장바구니 <!-- -->[0-9]*<!-- -->잔'
npm run build && npm start
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 15강 · URL로 검색 상태 관리하기](../108-next-url-state) · [커리큘럼](../README.md) · [다음: Next.js 17강 · TanStack Query: 조회와 캐시 →](../110-next-tanstack-query)

<!-- /curriculum:nav -->
