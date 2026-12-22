# Next.js 6강 · 서버에서 데이터 가져오기

> React 13강에서는 브라우저가 `useEffect` 안에서 파이썬 서버의 `api/menus.json`을 받았고, 다른 포트라서 Vite proxy가 필요했어요. React 14강에서는 `loading`과 `error` state를 직접 만들었어요. Next.js에서는 `page.tsx`를 `async` 함수로 만들고 그 안에서 바로 `await fetch`해요. 받는 일은 Next 서버가 하니 proxy가 필요 없고, 브라우저는 메뉴가 다 들어 있는 HTML을 받아요. 기다리는 화면과 실패 화면은 4강에서 만든 `loading.tsx`와 `error.tsx`가 맡아요. 끝에는 브라우저 코드가 데이터를 받을 때 쓰는 Route Handler(`app/api/menus/route.ts`)를 맛봐요. 실습은 2강에서 만든 `~/next-cafe`와 React 13강의 `~/cafe-server`를 같이 켜고 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/99-next-fetch/next-fetch-slides.html) · [PDF 받기](https://axroadmap.com/decks/99-next-fetch/next-fetch-slides.pdf) | [Next.js 5강 · 서버 컴포넌트와 클라이언트 컴포넌트](../98-next-server-client) | [Next.js 7강 · 캐싱과 재검증](../100-next-cache) |

<!-- /curriculum:top -->

## 학습 목표

- `page.tsx`를 `async` 함수로 만들고 `await fetch`로 받은 메뉴를 그릴 수 있어요.
- 서버에서 받으면 CORS와 proxy가 필요 없는 까닭과 주소를 `http://localhost:8000`부터 끝까지 적는 까닭을 설명할 수 있어요.
- 소스 보기로 처음 받은 HTML에 메뉴가 들어 있는지 확인할 수 있어요.
- page 안의 `console.log`가 `npm run dev` 터미널에 찍힌다는 것을 알아요.
- `loading.tsx`와 `<Suspense>`가 바꾸는 범위의 차이를 알아요.
- `res.ok`를 확인하고 `throw`해서 `error.tsx`가 실패 화면과 다시 시도 버튼을 맡게 할 수 있어요.
- React 13강, 14강의 방식과 6강의 방식을 표로 비교할 수 있어요.
- Route Handler로 `/api/menus` 주소를 만들고 브라우저 컴포넌트가 같은 출처로 받게 할 수 있어요.

## 시작하기 전에

- 2강의 `~/next-cafe`(`npx create-next-app@latest next-cafe`에서 "Yes, use recommended defaults")를 써요. VS Code에서 `next-cafe` 폴더를 열고 `npm run dev`를 켜 둔 채 `http://localhost:3000/menu`를 봐요.
- 4강에서 만든 `app/menu/page.tsx`(연습용 `getMenus()`를 기다리는 page), `loading.tsx`, `error.tsx`, 상세 page `app/menu/[id]/page.tsx`와 5강에서 나눈 `MenuCard`, `QtyButton`(`'use client'`), `Notice`, `MenuSearch`를 이어서 고쳐요.
- React 13강의 `~/cafe-server/api/menus.json`과 파이썬 서버를 다시 써요.
- 자바스크립트 12강의 `async`/`await`, 자바스크립트 10강의 `throw`, React 13강의 `fetch`와 `res.json()`, React 14강의 `res.ok`, React 11강의 `filter`를 배운 것으로 써요.
- 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 다루지 않아요: 캐시 설정(`'use cache'`, `revalidate`), Server Actions, 데이터베이스에 바로 붙기, 배포.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | React 14강 방식을 그대로 옮기면 CORS로 막히는 장면, 처음 받은 HTML에 메뉴가 없는 장면, 파이썬 서버와 Next 서버와 브라우저 큰 그림 |
| 2 · 가장 작은 예제 | 6~9 | `async` page에서 `await fetch`, 소스 보기에 메뉴가 들어 있는 것, 개발 서버의 1 Issue, `loading.tsx`를 두면 사라지는 것 |
| 3 · 하나씩 보기 | 10~14 | page의 `console.log`는 터미널에, `menus.json`을 고치고 새로고침하면 바로 새 값, `loading.tsx`와 `<Suspense>`, 서버가 꺼지면 `error.tsx`, `res.ok`와 `throw` |
| 4 · React 13강, 14강과 비교 | 15~16 | 같은 메뉴판 코드 나란히 보기, 한 표로 비교 |
| 5 · 오류와 함정 | 17~19 | 짧은 주소의 `Failed to parse URL`, `await`를 뺀 `menus.map is not a function`, `'use client'`를 붙인 async page |
| 6 · 실제 상황 | 20~22 | `getMenus`를 진짜 fetch로 바꿔 목록과 상세 page가 같이 쓰기, 상세 page의 `notFound()`, 검색칸 컴포넌트에 props로 넘기기, Route Handler `/api/menus`와 키오스크 화면 |
| 정리 | 23~25 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```tsx
// app/menu/page.tsx
import MenuCard from "@/components/MenuCard";
import Notice from "@/components/Notice";
import type { Menu } from "@/data/menus";

export default async function MenuPage() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  if (!res.ok) {
    throw new Error(`메뉴 서버 응답 오류: ${res.status}`);
  }
  const menus: Menu[] = await res.json();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <div className="mt-6 space-y-3">
        <Notice />
        {menus.map((m) => (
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

- page는 Next 서버에서 실행돼요. 서버끼리 묻는 일이라 브라우저의 CORS 규칙이 끼지 않고 proxy도 필요 없어요.
- 서버에는 "지금 주소"가 없어서 `/api/...`처럼 짧게 적으면 `Failed to parse URL`이 나요. 주소는 `http://`부터 끝까지 적어요.
- 기다리는 동안은 같은 폴더의 `loading.tsx`가, 실패하면 `error.tsx`가 보여요. React 14강에서 직접 만든 `loading`, `error` state와 `finally`가 필요 없어요.
- `fetch`는 404도 "답이 왔다"며 끝나요. `res.ok`를 확인해 `throw`해야 `error.tsx`로 가요.
- Next.js 16의 `fetch`는 결과를 저장해 두지 않아요. 페이지를 열 때마다 다시 물어요. Next 14까지는 기본으로 저장해서 옛 글과 다를 수 있어요.
- `useState`가 필요한 곳(수량 버튼, 검색칸)만 `'use client'` 컴포넌트로 나누고, 받은 메뉴는 props로 넘겨요(5강).

```ts
// app/api/menus/route.ts
import { getMenus } from "@/data/menus";

export async function GET() {
  const menus = await getMenus();
  return Response.json(menus.filter((m) => !m.soldOut));
}
```

- `route.ts`는 화면 대신 데이터를 돌려주는 주소를 만들어요. 브라우저 코드가 `fetch("/api/menus")`로 같은 출처에서 받으니 CORS가 없어요.
- 같은 폴더에 `page.tsx`와 `route.ts`를 같이 두지 않아요. 그래서 `app/api/` 아래에 둬요.

## 실습

터미널 두 개를 열어 파이썬 서버와 Next 개발 서버를 따로 켜요.

```bash
cd ~/cafe-server
uv run python -m http.server 8000
```

```bash
cd ~/next-cafe
npm run dev
```

1. `app/menu/page.tsx`에서 4강의 `const list = await getMenus();` 한 줄을 `await fetch("http://localhost:8000/api/menus.json")`와 `await res.json()` 두 줄로 바꿔요. 가장 작게 보려고 `loading.tsx`와 `error.tsx`는 잠깐 다른 곳에 옮겨 두고, 1 Issue를 본 뒤 `loading.tsx`부터 되돌려요.
2. `http://localhost:3000/menu`를 열고 `Ctrl+U`(Mac `Cmd+Option+U`)로 소스를 봐요. `아메리카노`를 찾으면 HTML 안에 있어요.
3. page에 `console.log("메뉴", menus.length, "개를 받았어요");`를 넣고 `npm run dev` 터미널을 봐요.
4. `~/cafe-server/api/menus.json`의 아메리카노 값을 4300으로 바꾸고 저장한 뒤 새로고침해요.
5. 파이썬 서버를 `Ctrl+C`로 끄고 새로고침해 `error.tsx` 화면을 봐요. 서버를 켜고 다시 시도를 눌러요.
6. `res.ok` 확인과 `throw`를 넣고 주소를 `menu.json`으로 틀려서 `error.tsx`가 뜨는지 봐요. 확인하면 주소를 되돌려요.
7. `data/menus.ts`의 연습용 `getMenus`를 진짜 `fetch`로 바꾸고, 상세 page는 `const menus = await getMenus();`로 받게 고쳐요. `/menu/3`과 `/menu/9`를 열어 봐요.
8. `app/api/menus/route.ts`를 만든 뒤 `http://localhost:3000/api/menus`를 열어 JSON을 봐요.

```
메뉴 4 개를 받았어요
 GET /menu 200 in 48ms (next.js: 0.7ms, application-code: 47ms)
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run python -m http.server 8000` | React 13강의 파이썬 서버를 켜요 |
| `npm run dev` | Next 개발 서버를 켜요(`http://localhost:3000`) |
| `export default async function MenuPage()` | 서버에서 기다릴 수 있는 page를 만들어요 |
| `const res = await fetch("http://localhost:8000/api/menus.json");` | Next 서버가 파이썬 서버에 메뉴를 물어요 |
| `const menus: Menu[] = await res.json();` | 받은 JSON을 배열로 꺼내요 |
| `if (!res.ok) { throw new Error(...) }` | 404나 500을 `error.tsx`로 보내요 |
| `export async function GET()` | `route.ts`에서 데이터 주소를 만들어요 |
| `return Response.json(menus);` | Route Handler가 JSON으로 답해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Access to fetch at 'http://localhost:8000/api/menus.json' from origin 'http://localhost:3000' has been blocked by CORS policy` | React 14강처럼 브라우저 컴포넌트에서 8000번에 `fetch`했어요 | `fetch`를 page(서버)로 옮겨요 |
| 왼쪽 아래 `1 Issue`, `uncached data during prerendering` | 기다리는 동안 보여 줄 화면이 없어요. 개발 서버에서는 화면이 나오지만 `npm run build`는 멈춰요 | `app/menu/loading.tsx`를 둬요 |
| `Failed to parse URL from /api/menus.json` | 서버 `fetch`에 짧은 주소를 적었어요 | `http://localhost:8000`부터 끝까지 적어요 |
| `TypeError: menus.map is not a function`, `TS2740` | `res.json()` 앞의 `await`가 빠졌어요 | `await res.json()`으로 적어요 |
| `is an async Client Component. Only Server Components can be async at the moment.` | async page에 `'use client'`를 붙였어요 | `'use client'`를 지우고 버튼만 따로 나눠요 |
| `TypeError: fetch failed`, `ECONNREFUSED` | 파이썬 서버가 꺼져 있어요 | 서버를 켜고 다시 시도를 눌러요 |
| `SyntaxError: Unexpected token '<', "<!DOCTYPE "... is not valid JSON` | 주소가 틀려 404 HTML이 왔어요 | `res.ok`를 확인해 `throw`하고 주소를 고쳐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/           4강, 5강의 끝 모양 (이 덱의 시작 파일)
  pages.py         start/에서 출발해 단계마다 next-cafe의 app, components, data 파일을 만들어요 (tools/pages/)
  slow_server.py   menus.json을 3초 늦게 돌려주는 파이썬 서버 (기다리는 화면 찍기용)
  demo.js          파이썬 서버를 켜고 끄며 Next 개발 서버와 Chromium으로 단계마다 화면, 소스, 터미널, Console을 찍어 tools/out/에 저장해요
  base.py          편집기, 브라우저, 터미널 그림 (React 6강, 14강 덱과 같은 도구)
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
next-fetch-slides.html   배포용 HTML
next-fetch-slides.pdf    슬라이드 PDF
```

- 화면, 소스 보기, 터미널, Console, 오류 화면은 `demo.js`가 실제로 실행한 값이에요. Next.js 16.5.1(create-next-app 16.5.1의 권장 설정, Turbopack), React 19.3.1, TypeScript 5.9.3, Tailwind CSS 4.3.3, Prettier 3.8.1, Python 3.13, Node.js v26.14.0, 리눅스의 Chromium을 썼어요. 글꼴이 수강생 화면과 다를 수 있어요.
- 기다리는 화면은 `tools/slow_server.py`가 3초 늦게 답하게 해서 찍었어요. `'use client'` async page가 보낸 요청 수(3,072번)는 찍는 몇 초 동안 센 값이라 실행할 때마다 달라요.
- `fetch`가 결과를 저장하지 않는 것, `loading.js`가 `<Suspense>`로 감싸는 것, `error.tsx`의 `retry`, `route.ts`와 `page.tsx`를 같은 폴더에 두지 않는 것은 Next.js 16.5.1 공식 문서(`node_modules/next/dist/docs`와 nextjs.org/docs)로 확인했어요.
- 이 덱은 4강의 `app/menu`(`loading.tsx`, `error.tsx`)와 5강의 `MenuCard`, `QtyButton`을 이어 써요. 앞 덱의 코드가 바뀌면 `tools/pages.py`의 시작 단계를 같이 고쳐요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides next-fetch-slides.html
node ../tools/export.js slides next-fetch-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 5강 · 서버 컴포넌트와 클라이언트 컴포넌트](../98-next-server-client) · [커리큘럼](../README.md) · [다음: Next.js 7강 · 캐싱과 재검증 →](../100-next-cache)

<!-- /curriculum:nav -->
