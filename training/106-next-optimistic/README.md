# Next.js 13강 · 낙관적 업데이트 (useOptimistic)

> 12강까지 만든 `/admin` 관리 화면은 메뉴 목록에 `품절` 글자만 보여 줘요. 이번에는 그 자리를 눌러서 바꾸는 품절 버튼으로 만들어요. 버튼은 폼이 아니라서 `onClick` 안에서 Server Action을 불러요. 그런데 서버 저장이 2초 걸리면 버튼이 2초 동안 그대로라서 답답하고, 안 눌린 줄 알고 한 번 더 누르면 원래대로 돌아가 버려요. `useTransition`으로 "저장하는 중"을 보여 주고, `useOptimistic`으로 서버 답이 오기 전에 버튼을 먼저 바꿔 보여 줘요. 저장에 실패하면 버튼이 원래 값으로 돌아가고 "서버에 저장하지 못해서 되돌렸어요"가 떠요. 마지막에는 12강의 `useActionState`(메뉴 추가 폼)와 무엇이 다른지 나란히 비교해요. 11강의 Server Action과 `updateTag`, 12강의 `useActionState`까지 만든 `~/next-cafe`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/106-next-optimistic/next-optimistic-slides.html) · [PDF 받기](https://axroadmap.com/decks/106-next-optimistic/next-optimistic-slides.pdf) | [Next.js 12강 · 폼 결과와 오류 표시 (useActionState)](../105-next-action-state) | [Next.js 14강 · HTTP 요청과 API 만들기](../107-next-http) |

<!-- /curriculum:top -->

## 학습 목표

- 폼이 없는 버튼의 `onClick`에서 Server Action(`toggleSoldOut(id)`)을 불러 `menus.json`을 바꿀 수 있어요.
- props만 그리는 버튼은 서버 답이 와야 바뀐다는 것을 서버 로그 시간(`POST /admin 200 in 2.3s`)으로 설명할 수 있어요.
- `useTransition`의 `startTransition`으로 Server Action을 감싸고 `isPending`으로 "저장하는 중"을 보여 줄 수 있어요.
- `useOptimistic`으로 서버 답이 오기 전에 버튼을 먼저 바꿔 보여 주고, 기다리는 동안만 그 값이 쓰인다는 것을 알아요.
- 저장이 실패하면 버튼이 원래 값으로 돌아가는 까닭을 알고, `try`와 `catch`로 안내 문장을 띄울 수 있어요.
- 12강의 `useActionState`(폼)와 13강의 `useTransition` + `useOptimistic`(버튼)을 표로 비교하고 어디에 무엇을 쓸지 고를 수 있어요.

## 시작하기 전에

- 2강의 `~/next-cafe`(Next.js 16.5.1, React 19.3.1)에 12강까지 고친 모양을 써요. `/admin`에는 메뉴 추가 폼(`components/MenuForm.tsx`의 `useActionState`, `components/SubmitButton.tsx`의 `useFormStatus`)과 메뉴 목록이 있어요. 메뉴는 `data/menus.json` 파일에 있고 `data/menus.ts`의 `getMenus()`(`"use cache"`, `cacheTag("menus")`)로 읽어요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요. 덮어쓴 뒤 `cp .env.example .env.local`과 `npm install zod`를 쳐요. 메뉴 사진은 들어 있지 않으니 `public/images`에 아무 사진이나 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`, `new.jpg`라는 이름으로 넣어요.
- 11강의 `"use server"`, Server Action, `updateTag("menus")`와 12강의 `useActionState`를 배운 것으로 써요. 5강의 `'use client'`, React 9강의 `useState`, 자바스크립트 10강의 `try`와 `catch`, 자바스크립트 12강의 `async`와 `await`도 써요.
- `npm run dev`(`http://localhost:3000/admin`)를 켜 두고 터미널 로그를 같이 봐요. 공지를 묻는 React 13강의 `~/cafe-server` 파이썬 서버도 켜 둬요.
- 화면이 바뀌는 순서는 브라우저로 직접 눌러 보고, 이 교안에서는 실제로 누른 화면과 서버 로그 시간으로 같이 설명해요.
- 다루지 않아요: TanStack Query의 낙관적 업데이트(18강), 여러 메뉴를 한꺼번에 바꾸기, 로그인과 관리 화면 막기, `useOptimistic`의 두 번째 인자(바꾸는 함수), error.tsx로 오류 넘기기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~6 | 글자뿐인 12강의 품절 표시, 눌러도 2.4초 동안 그대로인 버튼, 답답해서 두 번 누르면 끝까지 품절, 먼저 보여 주고 나중에 맞추는 큰 그림 |
| 2 · 가장 작은 예제 | 7~9 | 버튼 `onClick`에서 Server Action 부르기, 일부러 2초 늦춘 서버와 로그, 응답 하나에 새 목록이 실려 오는 것 |
| 3 · 하나씩 보기: useTransition | 10~13 | `startTransition`으로 감싸기, `isPending`과 "저장하는 중", 0.03초에 저장하는 중, 2.32초에 바뀌는 시간표, 액션은 한 번에 하나씩 |
| 4 · 먼저 보여 주기: useOptimistic | 14~18 | `useOptimistic(soldOut)`의 두 값, `startTransition` 안에서 바꾸기, 0.03초에 바뀌고 2.38초에 저장하는 중만 사라지는 시간표, 두 번 누를 때 `optimisticSoldOut`을 뒤집는 까닭, 끝 모양 `SoldOutToggle` |
| 5 · 실패하면 되돌리기 | 19~21 | 일부러 `throw`, `POST /admin 500`과 그대로인 `menus.json`, 되돌아가는 원리와 "서버에 저장하지 못해서 되돌렸어요" |
| 6 · 비교하기 | 22~24 | 12강의 폼과 13강의 버튼 코드 나란히, 폼의 숨은 칸과 그냥 버튼의 HTML, 네 가지 훅 비교표 |
| 7 · 오류와 함정 | 25~27 | `"use client"`를 빼먹은 `useOptimistic`, 버튼에서 `data/menus.ts`를 바로 부르기, 서버 오류 글을 그대로 보여 주면 배포 뒤에 사라지는 것 |
| 8 · 실제 상황 | 28~30 | 그사이 지워진 메뉴(없는 메뉴예요: 99), 손님 `/menu`에도 바로 품절, 지연을 빼면 61ms인데도 먼저 보여 주는 까닭 |
| 정리 | 31~33 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    A["누른 순간 (0초)<br/>버튼: 판매 중<br/>useOptimistic"]:::hot --> B["기다리는 동안<br/>버튼: 판매 중<br/>저장하는 중 (isPending)"]
    B -->|"2초 뒤 성공"| C["새 목록이 와서<br/>판매 중 그대로"]
    B -->|"2초 뒤 실패"| D["원래 값 품절로 되돌아가요<br/>서버에 저장하지 못해서<br/>되돌렸어요"]
```

- 관리 화면의 버튼은 서버 컴포넌트가 넘긴 `soldOut` props를 그려요. Server Action이 저장을 마치고 `updateTag("menus")`로 새 목록을 보내 줘야 props가 바뀌어요. 그래서 서버가 2초 걸리면 버튼도 2초 동안 그대로예요.
- `startTransition(async () => { ... })`으로 감싸면 React가 그 일이 끝날 때까지 `isPending`을 `true`로 둬요. 기다리는 중이라는 것은 알릴 수 있지만, 버튼 글자는 여전히 props라서 그대로예요.
- `useOptimistic(soldOut)`은 props 대신 그릴 값을 줘요. transition 안에서 `setOptimisticSoldOut(!optimisticSoldOut)`을 부르면 버튼이 누른 순간 바뀌어요. 이 값은 transition이 끝나면 사라지고 그때의 props로 돌아가요.
- 성공하면 새 props가 이미 바뀐 값이라 화면이 그대로 이어져요. 실패하면 props가 옛 값 그대로라 버튼이 원래대로 돌아가요. 버튼 값을 되돌리는 코드는 따로 쓰지 않아요. 그래도 오류를 받는 `catch`는 꼭 있어야 해요. `catch`가 없으면 버튼이 돌아오는 대신 화면 전체가 오류 화면으로 바뀌어요.

### 왜 눌러도 바로 안 바뀔까요?

일부러 2초 늦춘 서버에서 props만 그리는 버튼을 눌렀을 때의 서버 로그예요.

```
품절 바꾸기 시작: 2번
품절 바꾸기 끝: 2번
menus.json에서 메뉴를 읽어요
 Cache  menus.json에서 메뉴를 읽어요
 POST /admin 200 in 2.3s (next.js: 12ms, application-code: 2.3s)
  └─ ƒ toggleSoldOut(2) in 2026ms app/admin/actions.ts
```

버튼을 누르면 브라우저가 `/admin`으로 POST를 보내요. 서버는 2초 기다린 뒤 `menus.json`을 고치고, `updateTag("menus")` 덕분에 새 목록을 다시 그려 같은 응답에 실어 보내요. 그 응답 안에 `{"id":2,"soldOut":false}`가 들어 있어요. 브라우저는 누르고 2.43초 뒤, 이 응답을 받고 나서야 라떼 버튼을 `판매 중`으로 바꿔요.

버튼이 그대로라 안 눌린 줄 알고 한 번 더 누르면 어떻게 될까요? Next.js는 한 브라우저에서 Server Action을 한 번에 하나씩 보내요. 두 번째 요청은 첫 번째 답을 받은 뒤에 출발해요.

```
첫 번째  POST /admin 200  0.07초 ~ 2.14초
두 번째  POST /admin 200  2.14초 ~ 4.38초   (0.7초에 또 눌렀어요)
```

0초와 0.7초에 두 번 누르고 5.2초까지 지켜보면 화면은 내내 `품절`이에요. 첫 답이 오자마자 두 번째 요청이 출발해서 `판매 중`은 한 번도 그려지지 않아요. 서버는 두 번 다 저장해서 `menus.json`의 라떼는 처음과 같은 `"soldOut": true`로 끝나요. 점장이 판매 중으로 바꾸려던 라떼가 끝까지 품절이에요.

### useOptimistic를 쓰면 무엇이 달라질까요?

같은 2초 서버에 끝 모양 `SoldOutToggle`을 붙이고 품절인 라떼를 눌렀을 때, 세 곳에 있는 값이에요.

| 때 | 버튼에 그린 값 | 버튼이 받은 props | `menus.json` |
| --- | --- | --- | --- |
| 누르기 전 | 품절 | 품절 | 품절 |
| 누른 순간(0.03초) | 판매 중 | 품절 | 품절 |
| 서버가 저장한 뒤(2초) | 판매 중 | 품절 | 판매 중 |
| 성공했다는 답이 온 뒤 | 판매 중 | 판매 중 | 판매 중 |
| 저장하지 못했다는 답이 온 뒤 | 품절 | 품절 | 품절 |

서버는 앞과 똑같이 2초 걸려요. 그동안 버튼만 먼저 `판매 중`(초록)이 되고 옆에 `저장하는 중`이 떠요. 2.38초에 답이 오면 props도 `판매 중`이 되니 `저장하는 중`만 사라져요. 실패하면 props가 `품절` 그대로라 버튼이 돌아와요. 0.7초에 한 번 더 누르면 `optimisticSoldOut`을 뒤집으니 바로 `품절`로 바뀌고, 서버도 두 번 저장해서 화면과 파일이 같은 `품절`로 끝나요. `!soldOut`을 뒤집으면 두 번째 누름이 props 기준이라 화면이 그대로 `판매 중`이다가 4.56초에야 `품절`로 바뀌어요.

| | props만 그리기 | useTransition만 | useTransition + useOptimistic |
| --- | --- | --- | --- |
| 누른 순간 버튼 | 그대로 | 그대로 | 0.03초에 바뀌어요 |
| 기다리는 동안 | 아무 표시 없음 | "저장하는 중" | "저장하는 중" |
| 서버 로그 | 2.3s | 2.2s | 2.2s |
| 답이 온 뒤 | 2.43초에 바뀌어요 | 2.32초에 바뀌어요 | 그대로 이어져요 |
| 실패하면 | 버튼은 그대로, 오류는 Console과 왼쪽 아래 빨간 `1 Issue`에만 떠요 | 화면 전체가 오류 화면으로 바뀌어요 | `catch`가 있으면 원래 값으로 돌아가고 안내가 떠요. 없으면 여기도 화면 전체가 오류 화면이에요 |

## 실습

`~/next-cafe`에서 `npm run dev`를 켜 두고 `http://localhost:3000/admin`을 열어요. 먼저 `data/menus.ts`에 품절을 뒤집어 저장하는 함수를 더해요(맨 아래).

```ts
export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  const menus = await readMenus();
  const menu = menus.find((m) => m.id === id);
  if (!menu) {
    throw new Error(`없는 메뉴예요: ${id}`);
  }
  menu.soldOut = !menu.soldOut;
  await writeFile(FILE, JSON.stringify(menus, null, 2));
  return menu;
}
```

`app/admin/actions.ts`에 Server Action을 더해요. 폼에서 부르지 않으니 `FormData` 대신 메뉴 번호 하나만 받아요. 맨 위 import에 `toggleMenuSoldOut`도 더해요.

```ts
import { addMenu, toggleMenuSoldOut } from "@/data/menus";

export async function toggleSoldOut(id: number) {
  await toggleMenuSoldOut(id);
  updateTag("menus");
}
```

느린 서버를 흉내 내려고 잠깐 지연을 넣어요. 확인이 끝나면 지울 줄이에요.

```ts
export async function toggleSoldOut(id: number) {
  console.log(`품절 바꾸기 시작: ${id}번`);
  await new Promise((resolve) => setTimeout(resolve, 2000)); // 일부러 2초 늦춰요
  await toggleMenuSoldOut(id);
  updateTag("menus");
  console.log(`품절 바꾸기 끝: ${id}번`);
}
```

`components/SoldOutToggle.tsx`를 만들어요. 처음에는 props만 그리는 버튼이에요.

```tsx
"use client";

import { toggleSoldOut } from "@/app/admin/actions";

type SoldOutToggleProps = {
  id: number;
  soldOut: boolean;
};

export default function SoldOutToggle({ id, soldOut }: SoldOutToggleProps) {
  return (
    <button
      onClick={() => toggleSoldOut(id)}
      className={`rounded-full px-3 py-1 text-sm font-bold ${
        soldOut ? "bg-red-100 text-red-700" : "bg-green-100 text-green-800"
      }`}
    >
      {soldOut ? "품절" : "판매 중"}
    </button>
  );
}
```

`app/admin/page.tsx`에서 `{m.soldOut && <span className="text-red-700">품절</span>}` 줄을 버튼으로 바꿔요.

```tsx
import SoldOutToggle from "@/components/SoldOutToggle";

<SoldOutToggle id={m.id} soldOut={m.soldOut} />
```

라떼의 `품절`을 누르고 터미널을 봐요. 2초 동안 버튼이 그대로예요.

```
품절 바꾸기 시작: 2번
품절 바꾸기 끝: 2번
menus.json에서 메뉴를 읽어요
 Cache  menus.json에서 메뉴를 읽어요
 POST /admin 200 in 2.3s (next.js: 12ms, application-code: 2.3s)
  └─ ƒ toggleSoldOut(2) in 2026ms app/admin/actions.ts
```

`useTransition`으로 감싸고 기다리는 동안 글자를 띄워요. `import`는 파일 위쪽에, 나머지는 함수 안의 `return`까지를 이 코드로 바꿔요. 버튼과 글자가 나란히 있으니 `<span>` 하나로 묶어요.

```tsx
import { useTransition } from "react";

const [isPending, startTransition] = useTransition();

function toggle() {
  startTransition(async () => {
    await toggleSoldOut(id);
  });
}

return (
  <span className="flex items-center gap-2">
    <button
      onClick={toggle}
      className={`rounded-full px-3 py-1 text-sm font-bold ${
        soldOut ? "bg-red-100 text-red-700" : "bg-green-100 text-green-800"
      }`}
    >
      {soldOut ? "품절" : "판매 중"}
    </button>
    {isPending && <span className="text-sm text-gray-500">저장하는 중</span>}
  </span>
);
```

다시 누르면 0.03초에 `저장하는 중`이 떴다가 2.32초에 사라지고, 그때 버튼이 바뀌어요. 서버 쪽은 똑같이 2초 남짓 걸려요.

```
 POST /admin 200 in 2.2s (next.js: 1.8ms, application-code: 2.2s)
  └─ ƒ toggleSoldOut(2) in 2011ms app/admin/actions.ts
```

끝 모양이에요. `useOptimistic`으로 먼저 바꾸고, 실패하면 안내 문장을 띄워요.

```tsx
"use client";

import { useOptimistic, useState, useTransition } from "react";
import { toggleSoldOut } from "@/app/admin/actions";

type SoldOutToggleProps = {
  id: number;
  soldOut: boolean;
};

export default function SoldOutToggle({ id, soldOut }: SoldOutToggleProps) {
  const [optimisticSoldOut, setOptimisticSoldOut] = useOptimistic(soldOut);
  const [isPending, startTransition] = useTransition();
  const [error, setError] = useState("");

  function toggle() {
    setError("");
    startTransition(async () => {
      setOptimisticSoldOut(!optimisticSoldOut);
      try {
        await toggleSoldOut(id);
      } catch {
        setError("서버에 저장하지 못해서 되돌렸어요");
      }
    });
  }

  return (
    <span className="flex items-center gap-2">
      <button
        onClick={toggle}
        className={`rounded-full px-3 py-1 text-sm font-bold ${
          optimisticSoldOut
            ? "bg-red-100 text-red-700"
            : "bg-green-100 text-green-800"
        }`}
      >
        {optimisticSoldOut ? "품절" : "판매 중"}
      </button>
      {isPending && <span className="text-sm text-gray-500">저장하는 중</span>}
      {error && <span className="text-sm text-red-700">{error}</span>}
    </span>
  );
}
```

누른 순간 버튼이 바뀌고, 서버 로그는 여전히 2초 남짓이에요.

```
품절 바꾸기 시작: 2번
품절 바꾸기 끝: 2번
menus.json에서 메뉴를 읽어요
 Cache  menus.json에서 메뉴를 읽어요
 POST /admin 200 in 2.2s (next.js: 2ms, application-code: 2.2s)
  └─ ƒ toggleSoldOut(2) in 2007ms app/admin/actions.ts
```

실패도 확인해요. 앞에서 여러 번 눌러 라떼가 `판매 중`이면 한 번 더 눌러 `품절`로 맞춰요. 그다음 `toggleSoldOut`의 `toggleMenuSoldOut` 앞에 `throw` 한 줄을 넣어요(아래 두 줄은 실행되지 않아 VS Code에서 흐리게 보여요).

```ts
  await new Promise((resolve) => setTimeout(resolve, 2000)); // 일부러 2초 늦춰요
  throw new Error("일부러 낸 저장 실패예요"); // 실패를 흉내 내요
  await toggleMenuSoldOut(id);
  updateTag("menus");
```

라떼의 `품절`을 누르면 `판매 중`으로 바뀌었다가 3.15초에 `품절`로 돌아오고 `서버에 저장하지 못해서 되돌렸어요`가 떠요. 터미널에는 오류가 찍히고 응답은 500이에요. `menus.json`의 라떼는 `"soldOut": true` 그대로예요.

```
품절 바꾸기 시작: 2번
⨯ Error: 일부러 낸 저장 실패예요
    at toggleSoldOut (app/admin/actions.ts:53:9)
  51 |   console.log(`품절 바꾸기 시작: ${id}번`);
  52 |   await new Promise((resolve) => setTimeout(resolve, 2000)); // 일부러 2초 늦춰요
> 53 |   throw new Error("일부러 낸 저장 실패예요"); // 실패를 흉내 내요
     |         ^
  54 |   await toggleMenuSoldOut(id);
  55 |   updateTag("menus");
  56 | } {
  digest: '1956269859'
}
 POST /admin 500 in 3.0s (next.js: 1.9ms, application-code: 3.0s)
  └─ ƒ toggleSoldOut(2) in 2005ms app/admin/actions.ts
```

`throw`를 그대로 둔 채 `catch`도 빼 봐요. `SoldOutToggle.tsx`에서 `try {`부터 `catch` 묶음의 `}`까지를 `await toggleSoldOut(id);` 한 줄로 바꾸고 라떼를 다시 눌러요. `판매 중`으로 바뀐 버튼이 돌아오지 않고, 2초 뒤에 오류 창이 떠요. `Esc`로 창을 닫으면 메뉴 목록도 폼도 없이 `This page couldn’t load`만 남아 있어요. `startTransition` 안에서 `catch`로 받지 않은 오류는 가장 가까운 `error.tsx`로 가요(4강). `/admin`에는 `error.tsx`가 없어서 Next의 기본 오류 화면이 떠요. `Ctrl+Z`(Mac `Cmd+Z`)로 `try`와 `catch`를 되돌리고 새로고침해요.

확인이 끝나면 `throw` 줄, 지연 줄, `console.log` 두 줄을 지워 처음 모양으로 돌려요. 모카를 눌러 보면 지연 없이 금방 끝나요.

```
 POST /admin 200 in 61ms (next.js: 1.4ms, application-code: 60ms)
  └─ ƒ toggleSoldOut(3) in 2ms app/admin/actions.ts
```

손님용 `http://localhost:3000/menu`를 새로고침하면 모카에도 `품절`과 `오늘은 품절이에요`가 보여요. `updateTag("menus")`가 `getMenus()`의 캐시를 지웠기 때문이에요(7강, 11강). 확인했으면 `/admin`에서 모카를 한 번 더 눌러 `판매 중`으로 돌려놔요. 라떼도 처음처럼 `품절`로 둬요. 14강이 이 상태에서 시작해요.

## 명령어 요약

| 명령과 코드 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜요. Server Action이 불리면 `└─ ƒ toggleSoldOut(2) in 2007ms`처럼 이름과 걸린 시간이 찍혀요 |
| `onClick={toggle}` 안에서 `toggleSoldOut(id)` | 폼 없이 버튼에서 Server Action을 불러요 |
| `const [isPending, startTransition] = useTransition()` | `startTransition` 안의 일이 끝날 때까지 `isPending`이 `true`예요 |
| `startTransition(async () => { await ... })` | Server Action 부르기를 transition으로 감싸요 |
| `const [optimisticSoldOut, setOptimisticSoldOut] = useOptimistic(soldOut)` | 기다리는 동안 props 대신 그릴 값을 만들어요 |
| `setOptimisticSoldOut(!optimisticSoldOut)` | transition 안에서 불러 화면을 먼저 바꿔요 |
| `try { await toggleSoldOut(id) } catch { setError(...) }` | 실패했을 때 안내 문장을 띄워요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 눌러도 2초 동안 그대로, 로그는 `POST /admin 200 in 2.3s` | 버튼이 props만 그려서 서버 답이 와야 바뀌어요 | `useOptimistic`으로 먼저 바꿔 보여 줘요 |
| 두 번 눌렀더니 처음 값 그대로예요 | 버튼이 그대로라 한 번 더 눌렀고, 서버가 두 번 다 저장했어요 | `useOptimistic`으로 누른 결과를 바로 보여 주고 `optimisticSoldOut`을 뒤집어요 |
| ``You're importing a module that depends on `useOptimistic` into a React Server Component module.`` | `SoldOutToggle.tsx` 맨 위에 `"use client"`가 없어요 | 첫 줄에 `"use client";`를 써요 |
| `You're importing a module that depends on "cacheLife" into a React Client Component module.` | 버튼 파일이 `data/menus.ts`의 `toggleMenuSoldOut`을 바로 import했어요 | `app/admin/actions.ts`의 `toggleSoldOut`(Server Action)을 import해요 |
| `the chunking context (unknown) does not support external modules (request: node:fs/promises)` | 같은 원인이에요. 파일을 읽는 코드가 브라우저 쪽에 들어가려 했어요 | 위와 같아요 |
| `⨯ Error: 일부러 낸 저장 실패예요`와 `POST /admin 500` | Server Action 안에서 `throw`했어요 | 버튼은 되돌아가고 안내가 떠요. 확인이 끝나면 `throw` 줄을 지워요 |
| `⨯ Error: 없는 메뉴예요: 99`와 `POST /admin 500` | 그사이 지워진 메뉴를 눌렀어요 | 버튼이 되돌아가요. 새로고침하면 지금 목록이 보여요. `menus.json`을 편집기에서 고쳤다면 `/api/revalidate/menus`를 먼저 열고 새로고침해요 |
| 화면에 `Minified React error #441`, 응답에는 `{"digest":"4056514921"}`만 있어요 | `e.message`를 그대로 띄웠는데, 운영 build는 서버 오류 글을 브라우저에 보내지 않아요 | `catch`에서 우리가 정한 문장(`서버에 저장하지 못해서 되돌렸어요`)을 띄워요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/
  start/             13강 끝 모양 next-cafe (app, components, data)
                     12강에서 바뀐 곳: components/SoldOutToggle.tsx(새 파일),
                     app/admin/actions.ts의 toggleSoldOut, app/admin/page.tsx,
                     data/menus.ts의 toggleMenuSoldOut
  pages.py           장면마다 바꿔 끼울 파일을 pages/에 써요 (naive, transition,
                     slow, wrongflip, fail, msg, noclient, direct, final)
  demo.js            실제 next-cafe에서 장면을 하나씩 켜고 눌러 out/res.json과 out/shots/를 만들어요
  base.py, gen.py    덱 조각(편집기, 터미널, Network 패널, 시간표)
  slides.py, slides2.py   1~4부, 5~8부와 정리 쪽을 slides/에 써요
  root/              next.config.ts, .env.example, .gitignore
  cafe-server/api/   notice.json
  make_images.py     메뉴 그림을 그려요
next-optimistic-slides.html   (덱을 만들 때 생겨요)
next-optimistic-slides.pdf
```

출력은 실제 Next.js 16.5.1, React 19.3.1, Python 3 `http.server`를 Node.js v26.14.0에서 실행해 옮겼고 경로는 `~/next-cafe`로 바꿔 적었어요. 앱 화면은 `tools/demo.js`가 Playwright 1.66.0의 Chromium으로 `next dev`(운영 장면은 `next build` 뒤 `next start`)의 `/admin`을 760 x 620으로 열고 버튼을 실제로 눌러 찍었어요. 바뀌는 시각은 페이지 안의 MutationObserver가 누른 순간부터 잰 값이고, POST 요청 시간도 같은 기준이에요. 캡처는 다른 포트에서 띄웠고 주소는 실습과 같은 `localhost:3000`으로 적었어요. 2초 지연은 실습과 같은 줄을 Server Action에 넣은 것이고, 8부 느린 네트워크의 0.6초 지연은 `demo.js`에서 Chrome DevTools Protocol로만 걸었어요(실습 코드에는 없어요). 터미널 줄은 실제로 찍힌 줄이고, VS Code 편집기와 DevTools의 Network 탭은 실제 값을 옮겨 그린 그림이에요. 장면은 `python3 tools/pages.py && PROJ=~/next-cafe node tools/demo.js`로 다시 만들 수 있어요.

손으로 다시 볼 때는 `tools/start`의 `app`, `components`, `data`를 `~/next-cafe`에 넣고 공지 서버와 `npm run dev`를 켠 뒤, `components/SoldOutToggle.tsx`와 `app/admin/actions.ts`를 실습 순서대로 바꾸며 `/admin`에서 눌러요. 브라우저 없이 누르는 `curl`은 14강 실습 6에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 12강 · 폼 결과와 오류 표시 (useActionState)](../105-next-action-state) · [커리큘럼](../README.md) · [다음: Next.js 14강 · HTTP 요청과 API 만들기 →](../107-next-http)

<!-- /curriculum:nav -->
