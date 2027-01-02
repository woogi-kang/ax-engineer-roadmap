# Next.js 15강 · URL로 검색 상태 관리하기

> React 11강에서 `useState`로 만든 검색은 새로 고치면 검색어가 사라지고, 주소를 친구에게 보내도 친구는 메뉴 전체를 봐요. 검색어가 브라우저 메모리에만 있어서예요. 이 챕터에서는 검색어와 정렬을 주소 뒤쪽(`/menu?q=라&sort=price-asc`)에 둬요. 서버의 `app/menu/page.tsx`는 `searchParams`를 받아 메뉴를 거르고 정렬해서 HTML로 보내고, 브라우저의 `MenuFilter`는 입력칸과 정렬 상자가 바뀔 때 `router.replace`로 주소만 바꿔요. 주소가 곧 상태라서 새로 고쳐도, 새 탭에서 열어도, 친구에게 보내도 같은 결과가 나와요. 14강까지 만든 `~/next-cafe`(`data/menus.json`을 읽는 `getMenus`, `app/menu/loading.tsx`)를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/108-next-url-state/next-url-state-slides.html) · [PDF 받기](https://axroadmap.com/decks/108-next-url-state/next-url-state-slides.pdf) | [Next.js 14강 · HTTP 요청과 API 만들기](../107-next-http) | [Next.js 16강 · 전역 상태 관리 (Context, Zustand)](../109-next-zustand) |

<!-- /curriculum:top -->

## 학습 목표

- `useState`에 둔 검색어와 주소에 둔 검색어가 새로 고침, 새 탭, 친구에게 보내기에서 어떻게 다른지 설명할 수 있어요.
- page에서 `searchParams`(`PageProps<"/menu">`)를 `await`로 꺼내 서버에서 메뉴를 거르고 정렬할 수 있어요.
- `searchParams`의 값이 `string`, `string[]`, `undefined` 중 하나라는 것을 알고 `typeof q === "string"`으로 거를 수 있어요.
- `'use client'` 컴포넌트에서 `useSearchParams`, `usePathname`, `useRouter`와 `URLSearchParams`의 `set` `delete`로 주소를 바꿀 수 있어요.
- `router.push`와 `router.replace`가 뒤로 가기 기록에서 어떻게 다른지 알고 검색칸에 `replace`를 고를 수 있어요.
- `Link`로 검색어가 든 주소를 만들 수 있어요.
- `searchParams`를 읽는 페이지가 build 표에서 ○에서 ◐로 바뀌는 까닭과 `loading.tsx`(Suspense)가 필요한 까닭을 알아요.
- 글자를 칠 때마다 주소가 바뀌는 문제를 `setTimeout`으로 300ms 기다렸다 바꾸는 방법(debounce)으로 줄일 수 있어요.

## 시작하기 전에

- 2강의 `~/next-cafe`(Next.js 16.5.1, 추천 기본값이라 Cache Components가 켜져 있어요)에 14강까지 고친 모양을 써요. `/menu`는 `getMenus()`(7강의 `use cache`, 11강부터 `data/menus.json`을 읽어요)로 메뉴 넷(아메리카노 4500원, 라떼 5000원 품절, 모카 5500원, 녹차 4800원)을 그리고, 4강의 `app/menu/loading.tsx`가 있어요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요. 덮어쓴 뒤 `cp .env.example .env.local`과 `npm install zod`를 쳐요. 메뉴 사진은 들어 있지 않으니 `public/images`에 아무 사진이나 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`, `new.jpg`라는 이름으로 넣어요.
- React 13강의 `~/cafe-server` 파이썬 서버(`uv run python -m http.server 8000`)를 켜 둬요. `/menu`의 공지(`Notice`)가 물어요.
- HTML과 CSS 5강의 주소 뒤 `?이름=값`과 `&`(폼을 보내면 주소에 실리는 그것), 자바스크립트 6강의 `sort`와 `(a, b) => a.price - b.price`, React 9강의 `useState`와 검색칸, React 11강의 `filter`와 `includes`, 3강의 `Link`, 5강의 `'use client'`, 6강의 `async` page, 10강의 build 표(○ ◐ ƒ)를 배운 것으로 써요.
- 실습의 확인은 브라우저 주소창과 curl로 해요. curl로 한글 검색어를 보낼 때는 `-G`와 `--data-urlencode`를 써요(까닭은 31쪽).
- 다루지 않아요: 서버에 검색만 하는 API 따로 만들기, 페이지 나누기(`?page=2`), nuqs 같은 주소 상태 라이브러리, `useTransition`으로 기다리는 표시 꾸미기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 새로 고치면 사라지는 `useState` 검색어, 친구에게 보낸 `/menu?q=라`에 메뉴 넷이 다 나오는 장면, 주소가 상태를 드는 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | page에서 `searchParams`를 `await`해 거르기, curl로 받은 `/menu?q=라`의 라떼 하나, 없는 검색어 문구 |
| 3 · 하나씩 보기 | 9~13 | `PageProps<"/menu">`와 값의 세 가지 모양, Promise라서 `await`, 가격순 정렬, `q`와 `sort`를 `&`로 같이, 받은 HTML에 이미 든 결과와 `value="라"` |
| 4 · 입력칸이 주소를 바꾸게 | 14~19 | `MenuFilter`와 세 가지 hook, `URLSearchParams`의 `set` `delete`, `router.replace`와 dev 로그, push와 replace의 뒤로 가기, `defaultValue`로 채우고 `useEffect`로 주소를 따라가기, `Link`로 주소 만들기 |
| 5 · 요청마다 만드는 페이지 | 20~22 | build 표의 ○ `/menu`가 ◐로, 먼저 오는 `loading.tsx` 문구와 뒤에 오는 메뉴, 그래도 `getMenus`는 캐시 |
| 6 · 비교하기 | 23~24 | `useState`와 localStorage와 주소, `searchParams`와 `useSearchParams`와 push·replace |
| 7 · 오류와 함정 | 25~29 | `await`를 빼면 dev는 조용히 전부, build는 TS2339, `q`가 배열일 때 TS2345, `'use client'`가 빠진 MenuFilter, `loading.tsx`를 지우면 멈추는 build, 타자마다 바뀌는 주소와 debounce |
| 8 · 실제 상황 | 30~31 | 주소를 복사해 새 탭에서 열기(curl 세 가지), curl에 한글을 그대로 넣은 400 |
| 정리 | 32~34 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    I["입력칸에 #quot;라#quot;"] --> M["MenuFilter (브라우저)<br/>router.replace(#quot;/menu?q=라#quot;)"] -->|"주소가 바뀌면"| U["주소 /menu?q=라"]:::hot
    N["새로 고침, 새 탭,<br/>친구에게 보낸 주소"] -->|"같은 길"| U
    U --> P["app/menu/page.tsx (서버)<br/>await searchParams,<br/>filter, sort"] --> H["HTML"]
```

- 상태를 주소에 두면 주소 한 줄이 화면을 다시 만드는 데 필요한 것을 다 들고 있어요. 새로 고침, 새 탭, 친구에게 보내기가 모두 같은 결과를 내요.
- 서버 page는 `searchParams`로 주소를 읽어요. 값은 Promise라서 `await`해요.
- 브라우저 컴포넌트는 `useSearchParams`로 주소를 읽고 `router.replace`로 주소를 바꿔요. 걸러서 그리는 일은 서버 page가 해요.
- `searchParams`를 읽는 페이지는 미리 만들 수 없어서 요청마다 만들어져요. build 표에서 ◐가 되고, 그동안 `loading.tsx`가 먼저 보여요.

검색어를 `useState`, localStorage, 주소에 두었을 때의 차이는 23쪽 표에 있어요.

## 실습

### 1. 14강의 /menu는 주소 뒤쪽을 모른 척해요

파이썬 서버를 켜고 `~/next-cafe`에서 `npm run dev`를 켠 뒤, 다른 터미널에서 검색어가 든 주소를 받아 봐요. 받은 HTML에서 메뉴 이름 링크만 골라 봐요.

```bash
curl -s -G http://localhost:3000/menu --data-urlencode "q=라" | grep -o '<a href="/menu/[0-9]*">[^<]*</a>'
```

```
<a href="/menu/1">아메리카노</a>
<a href="/menu/2">라떼</a>
<a href="/menu/3">모카</a>
<a href="/menu/4">녹차</a>
```

주소에 `q=라`가 있어도 넷이 다 나와요. 14강의 page는 주소 뒤쪽을 읽지 않아요.

### 2. page에서 searchParams로 거르고 정렬하기

`app/menu/page.tsx`를 고쳐요. 위에서 불러오는 `MenuFilter`는 바로 다음 3에서 만들어요.

```tsx
// app/menu/page.tsx
import type { Metadata } from "next";
import MenuCard from "@/components/MenuCard";
import MenuFilter from "@/components/MenuFilter";
import Notice from "@/components/Notice";
import { getMenus } from "@/data/menus";

export const metadata: Metadata = {
  title: "메뉴",
  description: "우리 카페의 커피와 차 메뉴예요",
};

export default async function MenuPage({ searchParams }: PageProps<"/menu">) {
  const { q, sort } = await searchParams;
  const keyword = typeof q === "string" ? q : "";
  const menus = await getMenus();

  const list = menus.filter((m) => m.name.includes(keyword));
  if (sort === "price-asc") {
    list.sort((a, b) => a.price - b.price);
  } else if (sort === "price-desc") {
    list.sort((a, b) => b.price - a.price);
  }

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <MenuFilter />
      <div className="mt-6 space-y-3">
        <Notice />
        {list.length === 0 && (
          <p className="text-lg text-amber-700">
            &quot;{keyword}&quot;에 맞는 메뉴가 없어요
          </p>
        )}
        {list.map((m) => (
          <MenuCard
            key={m.id}
            id={m.id}
            name={m.name}
            price={m.price}
            soldOut={m.soldOut}
            image={m.image}
          />
        ))}
      </div>
    </main>
  );
}
```

- `PageProps<"/menu">`는 Next.js가 주소마다 만들어 주는 타입이라 import하지 않아요. `searchParams`는 `{ q: "라", sort: "price-asc" }` 같은 객체를 담은 Promise예요. 값은 `"라"` 같은 글자, `?q=라&q=모`처럼 두 번 오면 `["라", "모"]` 배열, 없으면 `undefined`예요. 그래서 글자일 때만 검색어로 써요. `?q=라&q=모`로 열면 검색어가 빈 글자가 되어 넷이 다 나와요.
- `sort`는 자바스크립트 6강에서 본 것처럼 원본을 바꿔요. `filter`가 만든 새 배열 `list`를 정렬하니 `getMenus()`가 준 `menus`는 그대로예요. 문구의 큰따옴표는 JSX에서 `&quot;`로 적어요.

### 3. 입력칸과 정렬 상자가 주소를 바꾸게

`components/MenuFilter.tsx`를 만들어요.

```tsx
// components/MenuFilter.tsx
"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";

export default function MenuFilter() {
  const searchParams = useSearchParams();
  const pathname = usePathname();
  const router = useRouter();

  function update(key: string, value: string) {
    const params = new URLSearchParams(searchParams);
    if (value) {
      params.set(key, value);
    } else {
      params.delete(key);
    }
    const query = params.toString();
    router.replace(query ? `${pathname}?${query}` : pathname);
  }

  return (
    <div className="mt-6 flex gap-3">
      <input
        className="flex-1 rounded-lg border border-amber-300 bg-white px-4 py-2"
        defaultValue={searchParams.get("q") ?? ""}
        onChange={(e) => update("q", e.target.value)}
        placeholder="메뉴 이름으로 찾기"
      />
      <select
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        value={searchParams.get("sort") ?? ""}
        onChange={(e) => update("sort", e.target.value)}
      >
        <option value="">기본 순서</option>
        <option value="price-asc">낮은 가격순</option>
        <option value="price-desc">높은 가격순</option>
      </select>
    </div>
  );
}
```

- `useSearchParams()`는 지금 주소의 `?` 뒤쪽, `usePathname()`은 `/menu`, `useRouter()`는 주소를 바꾸는 도구를 줘요. 세 가지 모두 서버 컴포넌트에서는 못 써서 `'use client'`가 필요해요.
- `useSearchParams()`가 준 값은 읽기만 돼요. `new URLSearchParams(searchParams)`로 복사본을 만들어 고쳐요.
- 칸을 비우면 `delete`로 이름까지 지워요. `?q=`처럼 빈 값이 남지 않아요. 두 칸을 다 비우면 `params.toString()`이 빈 글자라서 그대로 붙이면 `/menu?`가 돼요. 그때는 `?` 없이 `pathname`(`/menu`)만 넘겨요.
- `router.replace`는 기록을 새로 쌓지 않고 지금 칸을 바꿔요. 주소가 바뀌면 서버 page가 새 `searchParams`로 다시 실행돼요.
- 정렬 상자의 `value`는 주소에서 읽으니 고른 글자가 주소와 함께 바뀌어요. 주소는 새 화면을 받은 뒤에 바뀌어요. page를 일부러 1초 늦추면 고르고 1.2초쯤 옛 글자가 남아 있어요. 누르자마자 바꿔 보이려면 13강의 `useOptimistic`을 더해요.

`URLSearchParams`가 하는 일은 Node에서 볼 수 있어요.

```js
const params = new URLSearchParams("q=라");
console.log(params.get("q"));
params.set("sort", "price-asc");
console.log(params.toString());
params.set("q", "모카");
console.log(params.toString());
params.delete("q");
console.log(params.toString());
console.log(params.get("q"));
```

```
라
q=%EB%9D%BC&sort=price-asc
q=%EB%AA%A8%EC%B9%B4&sort=price-asc
sort=price-asc
null
```

`toString()`은 HTML과 CSS 5강에서 본 것처럼 한글을 `%`로 바꿔요. 브라우저 주소창은 다시 한글로 보여 줘요.

### 4. 주소를 바꿔 받아 보기

두 파일을 저장하고 주소를 바꿔 받아 봐요.

```bash
curl -s -G http://localhost:3000/menu --data-urlencode "q=라" | grep -o '<a href="/menu/[0-9]*">[^<]*</a>'
```

```
<a href="/menu/2">라떼</a>
```

```bash
curl -s "http://localhost:3000/menu?sort=price-desc" | grep -o '<a href="/menu/[0-9]*">[^<]*</a>'
curl -s -G http://localhost:3000/menu --data-urlencode "q=빙수" | grep -o '<p class="text-lg text-amber-700">[^/]*</p>'
```

```
<a href="/menu/3">모카</a>
<a href="/menu/2">라떼</a>
<a href="/menu/4">녹차</a>
<a href="/menu/1">아메리카노</a>
<p class="text-lg text-amber-700">&quot;<!-- -->빙수<!-- -->&quot;에 맞는 메뉴가 없어요</p>
```

`&quot;`는 큰따옴표, `<!-- -->`는 React가 글자 조각 사이에 넣는 표시예요. 화면에는 `"빙수"에 맞는 메뉴가 없어요`로 보여요.

브라우저에서 `http://localhost:3000/menu`를 열고 입력칸에 `라`를 쳐요. 주소가 `/menu?q=라`로 바뀌고 라떼만 남아요. 정렬 상자에서 낮은 가격순을 고르면 `/menu?q=라&sort=price-asc`가 돼요. 이 주소를 복사해 새 탭에 붙여 넣어도 입력칸에 `라`, 상자에 낮은 가격순이 그대로 있어요.

주소가 바뀔 때마다 서버 page가 다시 실행돼서 dev 터미널에 `GET /menu?q=%EB%9D%BC 200`처럼 한 줄씩 찍혀요. 두 칸을 다 비우면 `GET /menu 200`이에요.

### 5. 입력칸이 주소를 따라오게

입력칸에 `라`를 친 채로 위쪽 메뉴 줄의 메뉴를 눌러요. 주소는 `/menu`가 되고 메뉴 넷이 나오는데 입력칸에는 `라`가 남아요. `defaultValue`는 칸을 처음 만들 때 한 번만 쓰여요. 링크로 옮겨 다녀도 Next.js가 그 칸을 새로 만들지 않아요(Cache Components를 켜면 떠난 페이지도 잠시 숨겨 둬요). 정렬 상자는 `value`로 주소에 묶었으니 따라와요. 입력칸은 `q`가 바뀔 때 `useEffect`로 넣어요.

```tsx
// components/MenuFilter.tsx 바뀐 곳만
import { useEffect, useRef } from "react"; // "use client" 아래

const q = searchParams.get("q") ?? ""; // router 줄 아래
const input = useRef<HTMLInputElement>(null);

useEffect(() => {
  if (input.current && input.current !== document.activeElement) {
    input.current.value = q;
  }
}, [q]);

<input ref={input} defaultValue={q} /* 나머지 속성은 그대로 둬요 */ />
```

- `useRef`로 만든 `input`을 `ref`에 달면 `input.current`가 화면의 그 입력칸이에요. 칸을 그리기 전에는 `null`이라 먼저 확인해요.
- `document.activeElement`는 지금 커서가 있는 칸이에요. 글자를 치는 동안에는 건너뛰어서 친 글자를 덮어쓰지 않아요.

다시 `라`를 치고 메뉴를 누르면 입력칸도 비워져요.

### 6. Link로 주소 만들기

다른 페이지에서 검색 결과로 바로 보내려면 3강의 `Link`에 주소를 적어요. 객체로 적으면 한글을 알아서 바꿔 줘요.

```tsx
import Link from "next/link"; // app/page.tsx 맨 위
// app/page.tsx 안, 오늘의 추천 아래 (className은 줄여 적었어요)
<Link href={{ pathname: "/menu", query: { q: "모카" } }}>모카 보러 가기</Link>
<Link href="/menu?sort=price-asc">싼 메뉴부터 보기</Link>
```

```
<a class="mt-2 inline-block text-amber-800 underline" href="/menu?q=%EB%AA%A8%EC%B9%B4">모카 보러 가기</a>
<a class="ml-4 mt-2 inline-block text-amber-800 underline" href="/menu?sort=price-asc">싼 메뉴부터 보기</a>
```

### 7. build 표에서 바뀐 /menu 보기

`npm run build`를 쳐요. 14강에서 ○ `/menu`(Revalidate `1h`, Expire `1d`)였던 줄이 ◐로 바뀌어요.

```
Route (app)                 Revalidate  Expire
…
├ ○ /kiosk
├ ◐ /menu
├   /menu/[id]
│ └ ◐ /menu/[id]
…
◐  (Partial Prerender)  prerendered as static HTML with dynamic server-streamed content
```

손님마다 주소 뒤쪽이 다르니 메뉴 목록을 미리 만들 수 없어요. 위쪽 메뉴 막대와 `loading.tsx` 문구까지는 build 때 만들어 두고, 메뉴 목록은 요청이 올 때 만들어 이어 보내요. `npm start`로 띄워 받은 HTML에도 `메뉴를 불러오는 중이에요…`가 먼저 있고, 그 뒤 `<div hidden id="S:0">` 안에 메뉴가 와요. page는 요청마다 다시 실행되지만 `getMenus()`는 7강의 `use cache`라서 파일을 다시 읽지 않아요. dev 로그에 `Cache  menus.json에서 메뉴를 읽어요`처럼 Cache 표시가 붙어요.

### 8. 변형: 300ms 기다렸다 주소 바꾸기

지금은 글자가 바뀔 때마다 주소가 바뀌고 서버에 한 번씩 물어요. 한글은 조합 중인 글자(ㅇ, 아, 암)에서도 `onChange`가 불려요. `아메`를 치면 입력칸 값이 `ㅇ`, `아`, `암`, `아메`로 바뀌고, dev 터미널에 이렇게 찍혀요(브라우저 입력칸 값을 이 순서로 100ms 간격으로 바꿔 받은 로그예요).

```
 GET /menu?q=%E3%85%87 200 in 32ms (next.js: 1.5ms, application-code: 31ms)
 GET /menu?q=%EC%95%84 200 in 27ms (next.js: 1.4ms, application-code: 26ms)
 GET /menu?q=%EC%95%94 200 in 51ms (next.js: 3ms, application-code: 48ms)
 GET /menu?q=%EC%95%84%EB%A9%94 200 in 42ms (next.js: 1.4ms, application-code: 41ms)
```

300ms 동안 다음 글자가 없을 때만 주소를 바꿔요. React 9강에서 `clearInterval`로 멈춘 것처럼 `clearTimeout`으로 앞의 예약을 지워요.

```tsx
// components/MenuFilter.tsx 바뀐 곳만
let timer = 0; // import 아래, 함수 밖

useEffect(() => {
  return () => window.clearTimeout(timer); // 다른 페이지로 가면 예약을 지워요
}, []);

const params = new URLSearchParams(window.location.search); // update의 첫 줄

onChange={(e) => { // input의 onChange
  const value = e.target.value;
  window.clearTimeout(timer);
  timer = window.setTimeout(() => update("q", value), 300);
}}
```

`window.setTimeout`은 예약 번호(숫자)를 돌려줘요. 그 번호를 `timer`에 담아 두었다가 다음 글자가 오면 지워요. 같은 네 값을 100ms 간격으로 넣어 보면 dev 터미널에 `GET /menu?q=%EC%95%84%EB%A9%94` 한 줄만 찍혀요. 정렬 상자는 한 번 고르면 끝나니 바로 바꿔도 돼요.

`update`의 첫 줄을 `new URLSearchParams(searchParams)`로 되돌리고, `카`를 치자마자 높은 가격순을 골라 봐요. 주소가 `/menu?q=카`로 끝나고 정렬이 사라져요. 예약된 함수가 글자를 친 순간의 `searchParams`를 쓰기 때문이에요. 확인했으면 `window.location.search`로 다시 바꿔요. 예약이 실행될 때의 주소를 읽어서 `/menu?sort=price-desc&q=카`가 돼요. page가 1초 걸리면 그동안 주소가 옛것이라 이렇게 고쳐도 정렬이 사라져요. 주소로 상태를 다루는 앱은 page가 빨리 답해야 해요.

## 명령어 요약

| 명령과 코드 | 하는 일 |
| --- | --- |
| `const { q, sort } = await searchParams;` | page에서 주소 뒤쪽 값을 꺼내요 |
| `typeof q === "string" ? q : ""` | 글자일 때만 검색어로 써요(배열, `undefined` 거르기) |
| `useSearchParams()` `usePathname()` `useRouter()` | 브라우저 컴포넌트에서 주소를 읽고 바꿔요(`'use client'`) |
| `new URLSearchParams(searchParams)` | 읽기만 되는 주소 값을 고칠 수 있게 복사해요 |
| `params.set("q", "라")` `params.delete("q")` | 값을 넣거나 이름째 지워요 |
| `router.replace("/menu?q=라")` | 기록을 쌓지 않고 주소를 바꿔요(`push`는 쌓아요) |
| `<Link href={{ pathname: "/menu", query: { q: "모카" } }}>` | 검색어가 든 주소로 가는 링크를 만들어요 |
| `curl -s -G http://localhost:3000/menu --data-urlencode "q=라"` | 한글 검색어를 `%`로 바꿔 보내요 |
| `npm run build` | Route 표에서 `/menu`가 ◐인지 봐요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 새로 고치면 검색어가 사라져요 | 검색어가 `useState`에만 있어요 | 주소에 두고 page에서 `searchParams`로 읽어요 |
| `/menu?q=라`인데 메뉴가 다 나와요 | page가 `searchParams`를 안 읽어요 | `await searchParams`로 꺼내 `filter`해요 |
| `` Error: Route "/menu" used `searchParams.q`. `searchParams` is a Promise and must be unwrapped with `await` or `React.use()` before accessing its properties. `` | `await` 없이 꺼냈어요. dev 화면은 메뉴가 다 나와요 | `await searchParams`로 꺼내요 |
| `error TS2339: Property 'q' does not exist on type 'Promise<Record<string, string \| string[] \| undefined>>'.` | 같은 실수를 build의 타입 검사가 잡았어요 | `await`를 붙여요 |
| `error TS2345: Argument of type 'string \| string[]' is not assignable to parameter of type 'string'.` | `q ?? ""`만 하면 배열이 남아요 | `typeof q === "string" ? q : ""`로 걸러요 |
| `` You're importing a module that depends on `useSearchParams` into a React Server Component module. `` | `MenuFilter.tsx` 맨 위 `"use client";`가 빠졌어요 | 첫 줄에 `"use client";`를 적어요 |
| `Error: Route "/menu": Next.js encountered uncached or runtime data during prerendering.` | `loading.tsx`(Suspense)가 없는데 page가 `searchParams`를 읽어요 | `app/menu/loading.tsx`를 두거나 `<Suspense>`로 감싸요 |
| `HTTP/1.1 400 Bad Request` | curl 주소에 한글을 그대로 넣었어요 | `-G`와 `--data-urlencode "q=라"`로 보내요 |
| 다른 링크로 가도 입력칸에 옛 검색어가 남아요 | `defaultValue`는 처음 한 번만 쓰여요 | `useEffect`에서 `q`가 바뀔 때 칸에 넣어요 |
| 글자마다 `GET /menu?q=...`가 찍혀요 | `onChange`마다 `router.replace`를 불러요 | `setTimeout` 300ms로 마지막 한 번만 바꿔요 |
| 뒤로 가기를 눌렀더니 글자 하나씩 지워져요 | 검색칸에 `router.push`를 썼어요 | `router.replace`로 바꿔요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/
  start/, root/, cafe-server/   15강 끝 모양 next-cafe와 설정 파일, notice.json
  demo.js, node/, out/          앱 모양을 바꿔 가며 장면 모으기, Node 확인 코드, 모은 결과
  make_images.py, gen.py        메뉴 그림, 슬라이드 생성(base.py, slides.py, slides2.py)
```

출력은 실제 Next.js 16.5.1, React 19.3.1, TypeScript 5.9.3, Tailwind 4.3.3을 Node.js v26.14.0에서 실행해 옮겼고, 경로는 `~/next-cafe`, 포트는 `3000`으로 바꿔 적었어요. 오류 메시지는 같은 프로젝트에서 `await`를 빼고, `q ?? ""`로 바꾸고, `"use client"`를 지우고, `app/menu/loading.tsx`를 지운 뒤 build와 dev로 받았어요. 타자 장면의 dev 로그와 브라우저 화면은 실제 Chromium에서 입력칸 값을 바꿔 가며 받았어요. 글꼴은 리눅스에 있는 나눔고딕 같은 대체 글꼴이라 수강생 화면과 조금 달라요. Google 글꼴은 build 환경에서 받을 수 없어 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 대신 넣었어요.

`~/next-cafe`에 14강 모양을 넣고 `PROJ=~/next-cafe PORT=3000 node tools/demo.js`를 돌리면 15강 모양과 오류 모양으로 바꿔 가며 장면을 다시 모으고 15강 모양으로 끝나요. 공지 서버(8000)를 먼저 켜요. 슬라이드는 `python3 tools/gen.py slides`로 만들어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 14강 · HTTP 요청과 API 만들기](../107-next-http) · [커리큘럼](../README.md) · [다음: Next.js 16강 · 전역 상태 관리 (Context, Zustand) →](../109-next-zustand)

<!-- /curriculum:nav -->
