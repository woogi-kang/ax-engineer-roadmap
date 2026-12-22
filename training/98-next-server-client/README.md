# Next.js 5강 · 서버 컴포넌트와 클라이언트 컴포넌트

> React 9강에서 만든 수량 버튼(`useState`, `onClick`)을 4강의 `next-cafe` 메뉴 페이지에 그대로 옮기면 빨간 Build Error 창이 떠요. Next.js는 컴포넌트를 서버에서 먼저 실행하기 때문이에요. 이번에는 서버에서만 도는 서버 컴포넌트와, 파일 맨 위에 `"use client"`를 적어 브라우저에도 보내는 클라이언트 컴포넌트를 나눠 봐요. 경계는 눌리는 버튼만큼 작게 긋고, 서버 컴포넌트를 품을 때는 React 7강의 `children`으로 받아요. 실습은 4강까지 만든 `~/next-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/98-next-server-client/next-server-client-slides.html) · [PDF 받기](https://axroadmap.com/decks/98-next-server-client/next-server-client-slides.pdf) | [Next.js 4강 · App Router 특수 파일](../97-next-special-files) | [Next.js 6강 · 서버에서 데이터 가져오기](../99-next-fetch) |

<!-- /curriculum:top -->

## 학습 목표

- Next.js의 컴포넌트는 따로 적지 않으면 서버 컴포넌트이고, 서버에서 실행된 결과가 HTML로 온다는 것을 설명할 수 있어요.
- 서버 컴포넌트의 `console.log`가 터미널에 찍히는 것을 확인하고, 자바스크립트 7강의 `fs`로 파일을 바로 읽을 수 있어요.
- 서버 컴포넌트에서 `useState`, `onClick`을 쓰면 나는 오류를 읽고, 파일 맨 위 `"use client";` 한 줄로 고칠 수 있어요.
- `"use client"` 파일과 그 파일이 `import`한 것까지 브라우저로 간다는 것을 소스 보기로 확인할 수 있어요.
- 클라이언트 컴포넌트도 첫 HTML은 서버가 그리고, 브라우저에서 깨어난다(하이드레이션)는 것을 설명할 수 있어요.
- 버튼 부분만 `QtyButton`으로 떼어 내 경계를 작게 긋고, 서버에서 클라이언트로 넘기는 props는 글자로 바꿀 수 있는 값이어야 한다는 것을 알아요.
- 클라이언트 컴포넌트 안에 서버 컴포넌트를 둘 때는 `import`하지 않고 `children`으로 받아요.

## 시작하기 전에

- 4강까지 만든 `~/next-cafe`(Next.js 16.5.1, 위쪽 메뉴 막대가 있는 `app/layout.tsx`, `<main className="p-10">` 안에서 `await getMenus()`를 하는 `app/menu/page.tsx`, `app/menu/loading.tsx`와 `error.tsx`)를 그대로 써요. 메뉴 카드는 React 9강의 `MenuCard`에서 수량 버튼 자리를 비운 모양으로 시작해요. 코드는 실습 0번에 있어요. VS Code에서 `next-cafe` 폴더를 열고 `npm run dev`를 켜 둔 채 `http://localhost:3000/menu`를 봐요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `next-cafe` 폴더에 덮어써요. `next-cafe` 폴더부터 없으면 2강의 `npx create-next-app@latest next-cafe`(추천 기본값)를 먼저 해요.
- React 9강의 `useState`와 `useEffect`, 자바스크립트 9강의 `onClick`, React 7강의 props와 `children`, React 10강의 함수 props, React 12강의 `localStorage`, 자바스크립트 7강의 `fs`, React 3강의 소스 보기(`Ctrl+U`, Mac `Cmd+Option+U`)를 배운 것으로 써요.
- Node.js는 수업 기준 26이에요. Next.js 16은 Node.js 20.9 이상이 있어야 켜져요.
- 파일은 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 다루지 않아요: 서버 함수(`"use server"`), `server-only` 패키지, Context, 스트리밍과 캐시 설정, 서버에서 `fetch`(6강).

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | React 9강의 수량 버튼을 옮기면 뜨는 Build Error, 오류 창에서 읽을 세 군데, 서버에서 먼저 실행하는 Next.js 큰 그림 |
| 2 · 서버 컴포넌트 | 6~10 | `console.log`가 터미널에 찍히는 것, 소스 보기에 이미 들어 있는 메뉴, `fs`로 공지 파일 읽기, 서버 컴포넌트가 못 하는 일, `onClick`만 붙여도 나는 `Event handlers cannot be passed` |
| 3 · 'use client' | 11~14 | 맨 첫 줄 `"use client";`로 버튼이 움직이는 것, 경계와 브라우저로 가는 파일, 처음 HTML은 서버가 그리고 브라우저에서 깨우기, `console.log`가 양쪽에 찍히는 것 |
| 4 · 경계를 어디에 긋나요 | 15~23 | 페이지 맨 위에 붙이면 나는 async 오류, 눌리는 부분만 `QtyButton`으로 떼기, 브라우저로 가는 것은 `QtyButton` 코드와 `price` 값뿐, 함수 props는 서버에서 못 넘기는 것, `children`으로 서버 컴포넌트 품기, `import`하면 브라우저로 끌려가는 것, 고르는 질문, Vite와 비교 |
| 5 · 오류와 함정 | 24~27 | `import` 아래에 적은 `"use client"`, 철자가 틀린 `"use clinet"`, `window is not defined`, 오류 문장으로 찾는 표 |
| 6 · 실제 상황 | 28~30 | 검색칸(메뉴는 서버가 받고 거르기는 브라우저가), 4강의 `error.tsx`에 `"use client"`가 있던 까닭, 지금까지 만든 파일 나눠 보기 |
| 정리 | 31~32 | 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

Next.js의 컴포넌트는 기본이 서버 컴포넌트예요. 서버에서 실행돼 다 그린 결과만 브라우저로 보내요. 그래서 `fs`로 파일을 읽거나 `await`로 데이터를 기다릴 수 있지만, 누르기(`onClick`)와 기억하기(`useState`)는 못 해요. 사람이 있는 브라우저에서 돌아야 하는 부분만 파일 맨 위에 `"use client";`를 적어 클라이언트 컴포넌트로 만들어요.

```
app/menu/page.tsx         서버 컴포넌트 (await getMenus())
└─ components/MenuCard.tsx    서버 컴포넌트 (카드 모양)
   └─ components/QtyButton.tsx   "use client" (− 잔 수 +)
```

페이지 하나를 열면 이런 순서로 일이 생겨요.

1. 브라우저가 서버에 `/menu`를 달라고 해요.
2. 서버가 `page.tsx`와 `MenuCard`를 실행해요. 이 두 코드는 서버에서만 돌아요.
3. 서버가 `QtyButton`도 한 번 실행해서 `0잔`과 버튼을 HTML에 적어요.
4. 브라우저가 받은 HTML을 바로 보여 줘요. 버튼은 보이지만 아직 안 눌려요.
5. `QtyButton` 코드가 든 자바스크립트가 도착해요.
6. React가 브라우저에서 `QtyButton`을 실행하고 버튼에 `onClick`을 붙여요. 이 단계를 하이드레이션이라고 불러요.
7. 버튼을 누르면 브라우저가 `QtyButton`만 다시 그려요.

[Next.js 공식 문서](https://nextjs.org/docs/app/getting-started/server-and-client-components)도 같은 순서로 설명해요(2026-12-23 확인). 실습 4번에서 로그로 확인해요.

- `"use client"` 파일과 그 파일이 `import`한 모듈은 모두 브라우저로 가요. 경계 아래 파일마다 다시 적지 않아요.
- 서버 컴포넌트가 클라이언트 컴포넌트에 넘기는 props는 글자로 바꿀 수 있는 값(숫자, 글자, 참거짓, `null`, 배열, 객체)이어야 해요. 함수는 못 넘겨요.
- 클라이언트 컴포넌트 안에 서버 컴포넌트를 두려면 `import`하지 않고 `children`으로 받아요.

| 질문 | 답이 하나라도 예라면 |
| --- | --- |
| `useState`나 `useEffect`를 쓰나요? | `"use client"` |
| `onClick`이나 `onChange`를 붙이나요? | `"use client"` |
| `window`나 `localStorage`를 쓰나요? | `"use client"` |
| 모두 아니요 | 아무것도 안 적어요(서버 컴포넌트) |

## 실습

0. 4강의 메뉴 페이지는 링크 목록이라 `MenuCard`를 부르지 않아요. 먼저 카드 목록으로 바꿔요. React 9강의 `MenuCard`에 `id`와 `Link`를 더하고, 수량 버튼 자리는 글자 한 줄로 비워 둬요. 버튼까지 그대로 가져오면 `useState` 때문에 3쪽의 Build Error가 떠요.

`components/MenuCard.tsx`

```tsx
import Link from "next/link";

type MenuCardProps = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export default function MenuCard({ id, name, price, soldOut }: MenuCardProps) {
  return (
    <div className="rounded-xl border border-amber-200 bg-white p-4">
      <h2 className="text-2xl font-bold text-amber-900">
        <Link href={`/menu/${id}`}>{name}</Link>
        {soldOut && (
          <span className="ml-2 rounded-full bg-red-100 px-3 py-1 text-sm text-red-700">
            품절
          </span>
        )}
      </h2>
      <p className="mt-2 text-lg text-amber-700">{price}원</p>
      {soldOut ? (
        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>
      ) : (
        <p className="mt-4 text-amber-700">수량 버튼 자리</p>
      )}
    </div>
  );
}
```

`app/menu/page.tsx`

```tsx
import MenuCard from "@/components/MenuCard";
import { getMenus } from "@/data/menus";

export default async function MenuPage() {
  const list = await getMenus();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <div className="mt-6 space-y-3">
        {list.map((m) => (
          <MenuCard
            key={m.id}
            id={m.id}
            name={m.name}
            price={m.price}
            soldOut={m.soldOut}
          />
        ))}
      </div>
    </main>
  );
}
```

저장하고 `http://localhost:3000/menu`를 열면 카드 네 장이 보여요. 품절인 라떼를 뺀 세 장에 "수량 버튼 자리"가 적혀 있어요.

1. `npm run dev`를 켠 터미널을 보이게 두고 `components/MenuCard.tsx`의 함수 첫 줄에 `console.log("MenuCard를 그려요:", name);`를 넣어요. 저장하고 `http://localhost:3000/menu`를 새로고침해요.

```
MenuCard를 그려요: 아메리카노
MenuCard를 그려요: 라떼
MenuCard를 그려요: 모카
MenuCard를 그려요: 녹차
 GET /menu 200 in 2.2s (next.js: 143ms, application-code: 2.1s)
```

2. 브라우저에서 `Ctrl+U`(Mac `Cmd+Option+U`)로 소스 보기를 열고 `아메리카노`를 찾아요. React 3강의 Vite 프로젝트와 달리 메뉴 글자가 HTML에 들어 있어요.

3. 버튼 부분만 `components/QtyButton.tsx`로 만들어요. 빼기와 더하기는 React 9강과 같아요.

```tsx
"use client";

import { useState } from "react";

type QtyButtonProps = {
  price: number;
};

export default function QtyButton({ price }: QtyButtonProps) {
  const [qty, setQty] = useState(0);

  function minus() {
    if (qty > 0) {
      setQty(qty - 1);
    }
  }

  return (
    <div className="mt-4 flex items-center">
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => minus()}
      >
        −
      </button>
      <span className="mx-4 text-xl font-bold text-amber-900">{qty}잔</span>
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => setQty(qty + 1)}
      >
        +
      </button>
      <span className="ml-auto text-lg font-bold text-amber-900">
        {qty * price}원
      </span>
    </div>
  );
}
```

`MenuCard.tsx`는 맨 위에서 `import QtyButton from "./QtyButton";`으로 가져오고, "수량 버튼 자리" 줄을 `<QtyButton price={price} />`로 바꿔요. `MenuCard.tsx`에는 `"use client"`를 적지 않아요.

4. 핵심 개념에 적은 순서를 로그로 확인해요. `QtyButton`의 `useState` 줄 바로 아래에도 `console.log("QtyButton을 그려요:", price, qty);`를 넣고, `MenuCard`의 로그는 1번 것을 그대로 둬요.

먼저 아래 두 가지를 하면 어디에 몇 줄이 찍힐지 적어 봐요. 품절인 라떼 카드에는 `QtyButton`이 없어요.

| 할 일 | `npm run dev` 터미널 | 브라우저 Console |
| --- | --- | --- |
| `/menu` 새로고침 | `MenuCard` ?줄, `QtyButton` ?줄 | `QtyButton` ?줄 |
| 아메리카노 더하기 두 번 | ?줄 | ?줄 |

<details>
<summary>실제로 찍힌 줄과 비교해요</summary>

새로고침하면 터미널에 이렇게 찍혀요. 서버가 두 컴포넌트를 모두 실행했어요. 개발 서버에서는 `GET` 줄 뒤에 `QtyButton` 세 줄이 한 번 더 나와요.

```
MenuCard를 그려요: 아메리카노
MenuCard를 그려요: 라떼
MenuCard를 그려요: 모카
MenuCard를 그려요: 녹차
QtyButton을 그려요: 4500 0
QtyButton을 그려요: 5500 0
QtyButton을 그려요: 4800 0
 GET /menu 200 in 2.0s (next.js: 0.9ms, application-code: 2.0s)
```

Console에는 `QtyButton` 로그가 여섯 줄 나와요. 브라우저가 버튼 세 개를 실행했고, React 9강의 StrictMode 때문에 두 줄씩이에요. `MenuCard` 줄에는 `Server` 표시가 붙어 있어요. 서버에서 찍힌 로그를 개발 서버가 옮겨 보여 준 거예요.

더하기를 두 번 누르면 터미널은 그대로예요. Console에만 `4500 1` 두 줄과 `4500 2` 두 줄이 늘고, 화면은 `2잔`과 `9000원`이 돼요.

</details>

버튼이 보이지만 안 눌리는 순간도 직접 봐요. F12의 Network 탭에서 `Disable cache`를 켜고 속도를 `Slow 4G`로 바꿔요. 새로고침한 뒤 아메리카노의 `+`가 보이자마자 계속 눌러요. 처음에는 눌러도 `0잔`이다가 자바스크립트가 다 온 뒤부터 늘어나요. 수업 컴퓨터에서는 버튼이 2.4초에 보였고 7.3초부터 눌렸어요. 다 봤으면 속도를 `No throttling`으로 되돌리고 두 파일의 로그를 지워요.

5. 공지 파일을 읽는 서버 컴포넌트를 만들어요. `data/notice.txt`에 `이번 주는 모카 원두를 바꿨어요.` 한 줄을 적고 `components/Notice.tsx`를 만들어요.

```tsx
import { readFileSync } from "fs";

export default function Notice() {
  const text = readFileSync("data/notice.txt", "utf8");

  return (
    <p className="mt-4 rounded-xl bg-amber-100 p-4 text-amber-900">{text}</p>
  );
}
```

`app/menu/page.tsx`에서 `import Notice from "@/components/Notice";`로 가져와 카드 목록 바로 위에 `<Notice />`를 놓아요.

```tsx
      <div className="mt-6 space-y-3">
        <Notice />
```

6. 펼치고 접는 `components/Fold.tsx`를 만들어요.

```tsx
"use client";

import { useState } from "react";
import type { ReactNode } from "react";

type FoldProps = {
  children: ReactNode;
};

export default function Fold({ children }: FoldProps) {
  const [open, setOpen] = useState(false);

  return (
    <div>
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => setOpen(!open)}
      >
        {open ? "공지 접기" : "공지 펼치기"}
      </button>
      {open && children}
    </div>
  );
}
```

`app/menu/page.tsx`에서 `import Fold from "@/components/Fold";`로 가져와 `<Notice />`를 `<Fold>`와 `</Fold>` 사이에 넣어요. 공지 펼치기를 누르면 서버가 읽은 공지가 나와요.

7. 검색칸 `components/MenuSearch.tsx`를 만들어요(28쪽). 메뉴는 page가 받아 props로 넘기고, 거르기만 브라우저가 해요.

```tsx
"use client";

import { useState } from "react";
import type { Menu } from "@/data/menus";

type MenuSearchProps = {
  menus: Menu[];
};

export default function MenuSearch({ menus }: MenuSearchProps) {
  const [keyword, setKeyword] = useState("");
  const shown = menus.filter((m) => m.name.includes(keyword));

  return (
    <div>
      <input
        className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        placeholder="메뉴 이름으로 찾기"
      />
      <ul className="mt-4">
        {shown.map((m) => (
          <li
            key={m.id}
            className="border-b border-amber-200 py-2 text-lg text-amber-900"
          >
            {m.name} {m.price}원
          </li>
        ))}
      </ul>
    </div>
  );
}
```

`app/menu/page.tsx`에서 `import MenuSearch from "@/components/MenuSearch";`로 가져오고, `<div className="mt-6 space-y-3">`부터 `</div>`까지를 `<MenuSearch menus={list} />` 한 줄로 바꿔요. 검색칸에 `카`를 치면 아메리카노와 모카만 남아요.

8. 메뉴 페이지를 5번 모양(`<Notice />`와 카드 목록)으로 되돌려요. 6강이 이 모양에서 시작해요. `Fold.tsx`와 `MenuSearch.tsx`는 지우지 않고 둬요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `"use client";` | 파일 맨 첫 줄에 적어 이 파일부터 브라우저에도 보내요 |
| `npm run dev` | 개발 서버를 켜요. 서버 컴포넌트의 `console.log`는 이 터미널에 찍혀요 |
| `Ctrl+U` | 소스 보기로 서버가 보낸 HTML을 봐요(Mac `Cmd+Option+U`) |
| `<QtyButton price={price} />` | 서버 컴포넌트가 클라이언트 컴포넌트에 글자로 바꿀 수 있는 값을 넘겨요 |
| `<Fold><Notice /></Fold>` | 클라이언트 컴포넌트 안에 서버 컴포넌트를 `children`으로 넣어요 |
| `useEffect(() => { ... }, []);` | `window`, `localStorage`는 화면을 그린 다음 브라우저에서만 읽어요 |

## 문제 해결

오류 창의 버전 옆에 `(stale)`이 보이면 더 새 버전의 Next.js가 나왔다는 표시예요. 수업은 그대로 해도 돼요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| ``You're importing a module that depends on `useState` into a React Server Component module.`` | 서버 컴포넌트 파일에서 `useState`를 불렀어요 | 버튼 부분을 떼어 낸 파일 맨 위에 `"use client";`를 적어요 |
| `Event handlers cannot be passed to Client Component props.` | 서버 컴포넌트에서 `onClick`을 붙였거나 함수를 props로 넘겼어요 | `onClick`과 함수는 `"use client"` 파일 안으로 옮겨요 |
| `<MenuPage> is an async Client Component.` | `async` 페이지에 `"use client"`를 붙였어요 | 페이지에서 지우고 버튼만 떼어 내요 |
| `Module not found: Can't resolve 'fs'` | `"use client"` 파일이 `fs`를 쓰는 서버 컴포넌트를 `import`했어요 | `import`하지 말고 `children`으로 받아요 |
| `The "use client" directive must be placed before other expressions.` | `import` 아래에 적었어요. 저장하면 Prettier가 `("use client");`로 감싸요 | 파일 맨 첫 줄로 옮겨요 |
| `ReferenceError: window is not defined` | 클라이언트 컴포넌트도 첫 HTML은 서버에서 그리는데, 함수 몸통에서 `window`를 읽었어요 | `useEffect` 안에서 읽어요 |
| `npm run lint`에서 `react-hooks/set-state-in-effect` | `useEffect` 안에서 바로 `set` 함수를 부르면 화면을 한 번 더 그려서 알려 줘요 | 저장한 값을 처음에 한 번 읽는 줄이면 그 윗줄에 `// eslint-disable-next-line react-hooks/set-state-in-effect`를 적어요 |
| `"use client"`를 붙였는데 `useState` 오류가 그대로예요 | `"use clinet"`처럼 철자가 틀리면 아무 말 없이 서버 컴포넌트가 돼요 | 따옴표 안 철자를 봐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         장면마다 next-cafe 파일을 만들어요 (tools/pages/)
  demo.js          장면마다 실제 Next.js 개발 서버를 켜고 Chromium으로 찍어요 (tools/out/)
  gen.py           공용 그리기 함수, slides.py와 slides2.py를 불러 장을 만들어요
  base.py          편집기, 브라우저, 터미널 그림
next-server-client-slides.html   배포용 HTML
next-server-client-slides.pdf    슬라이드 PDF
```

화면, 소스 보기, 오류 창, 터미널과 Console 출력은 `tools/demo.js`로 실제 Next.js 16.5.1(Turbopack), React 19.3.1, Tailwind 4.3.3, TypeScript 5.9.3, Prettier 3.8.1, Chromium 158을 Node.js v26.14.0에서 실행해 옮겼어요. 프로젝트 경로는 `/Users/haneul/next-cafe`로 맞췄어요. VS Code 창과 터미널 창은 그림으로 그렸어요. `getMenus()`는 4강처럼 2초 기다리게 해서 `loading.tsx`가 보여요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides next-server-client-slides.html
node ../tools/export.js slides next-server-client-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 4강 · App Router 특수 파일](../97-next-special-files) · [커리큘럼](../README.md) · [다음: Next.js 6강 · 서버에서 데이터 가져오기 →](../99-next-fetch)

<!-- /curriculum:nav -->
