# Next.js 4강 · App Router 특수 파일

> 3강에서 `app` 안의 폴더가 곧 주소가 된다는 것을 봤어요. 이번에는 그 폴더 안에 두는 이름이 정해진 파일 다섯 개(`page.tsx`, `layout.tsx`, `loading.tsx`, `error.tsx`, `not-found.tsx`)를 배워요. 메뉴를 2초 늦게 주고 가끔 실패하는 `getMenus` 함수를 만들고, 파일마다 그 파일이 없으면 손님이 어떤 화면을 만나는지부터 봐요. React 14강에서 `loading`과 `error` state로 직접 만든 일을 Next.js가 파일 이름으로 나눠 맡는다는 것도 나란히 비교해요. 실습은 2강에서 만든 `~/next-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/97-next-special-files/next-special-files-slides.html) · [PDF 받기](https://axroadmap.com/decks/97-next-special-files/next-special-files-slides.pdf) | [Next.js 3강 · 파일 기반 라우팅](../96-next-routing) | [Next.js 5강 · 서버 컴포넌트와 클라이언트 컴포넌트](../98-next-server-client) |

<!-- /curriculum:top -->

## 학습 목표

- 주소 하나를 여는 동안의 다섯 순간(화면, 틀, 기다림, 실패, 없음)과 그 순간을 맡는 파일 이름을 짝지을 수 있어요.
- 폴더만 있으면 404이고 `page.tsx`가 있어야 주소가 열린다는 것을 설명할 수 있어요.
- `layout.tsx`의 `{children}` 자리에 page가 들어오고, 페이지를 옮겨도 layout은 그대로라는 것을 확인할 수 있어요.
- `loading.tsx`를 두어 기다리는 동안 안내를 보여 주고, React 14강의 `loading` state와 비교할 수 있어요.
- `error.tsx`에 `"use client"`를 붙이고 `retry`로 다시 시도 버튼을 만들 수 있어요.
- 없는 데이터에서 `notFound()`를 부르고 `not-found.tsx`로 안내를 바꿀 수 있어요.
- 파일 이름을 틀렸을 때와 루트 레이아웃에서 html과 body를 빠뜨렸을 때 나는 일을 알아볼 수 있어요.

## 시작하기 전에

- 2강에서 만든 `~/next-cafe`(create-next-app 16.5.1, 추천 설정)와 3강의 페이지(`/`, `/menu`, `/menu/[id]`, `/about`), `/about/map`, `data/menus.ts`, 메뉴 줄(`nav`)이 든 `app/layout.tsx`를 그대로 써요. 상세 페이지는 3강에서 없는 번호를 `if`로 "없는 메뉴예요" 한 줄로 막아 둔 모양이에요. VS Code에서 `next-cafe` 폴더를 열고 `npm run dev`를 켜 둔 채 `http://localhost:3000`을 봐요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `next-cafe` 폴더에 덮어써요. `next-cafe` 폴더부터 없으면 2강의 `npx create-next-app@latest next-cafe`(추천 기본값)를 먼저 해요.
- 자바스크립트 12강의 `Promise`와 `setTimeout`, 자바스크립트 10강의 `throw`, React 6강의 `export default`, React 7강의 `children`, React 14강의 `loading`과 `error` state를 배운 것으로 써요.
- 이 덱은 Next.js 16.5.1, React 19.3.1, Node.js 26.14.0에서 실제로 실행해서 만들었어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 왜 필요한가 | 3~6 | 3강에서 남은 1 Issue, 2초 동안 그대로인 화면, 사라진 페이지와 React 14강의 MenuList, 다섯 순간과 상자 안의 상자 |
| 2 · page와 layout | 7~11 | `page.tsx`의 `export default`(함수 이름은 상관없음), page가 있는 폴더만 주소, 3강에서 메뉴 줄을 넣은 `layout.tsx`의 `{children}`, 옮겨도 그대로인 layout, 폴더 안의 layout |
| 3 · loading | 12~16 | 2초 기다리는 `getMenus`, 1 Issue, `loading.tsx`, Suspense로 끼우는 그림, React 14강과 비교 |
| 4 · error | 17~21 | 영어 안내만 남는 화면, `"use client"`, `retry`로 다시 시도, React 14강의 try와 catch와 비교 |
| 5 · not-found | 22~25 | 3강의 `if` 한 줄 안내와 빠뜨리면 실패로 보이는 없는 메뉴, `notFound()`, `not-found.tsx`, 가장 가까운 파일 |
| 6 · 함정과 실제 상황 | 26~29 | 대문자 `Loading.tsx`와 빠진 `export default`, 루트 레이아웃 규칙, 메뉴 상세 폴더, 어느 파일을 만들까 |
| 정리 | 30 | 다섯 파일 표 |

## 핵심 개념

Next.js는 이름이 정해진 파일을 폴더에서 찾아 알맞은 순간에 꺼내 써요. 직접 import해서 부르지 않아요.

| 파일 | 언제 보여요 | 없으면 |
| --- | --- | --- |
| `page.tsx` | 그 주소의 화면 | 폴더가 있어도 404 |
| `layout.tsx` | 늘 바깥에 있는 틀, 페이지를 옮겨도 그대로 | 메뉴 줄을 페이지마다 복사 |
| `loading.tsx` | page를 기다리는 동안 | 누르고 2초 동안 그대로 |
| `error.tsx` | page에서 오류가 났을 때(`"use client"` 필요) | 메뉴 줄까지 사라지고 영어 안내만 |
| `not-found.tsx` | `notFound()`를 불렀거나 없는 주소일 때 | Next.js 기본 404(영어) |

한 폴더의 파일은 바깥부터 layout, error, loading, not-found, page 순서로 상자 안의 상자처럼 끼워져요. 그래서 page에서 오류가 나도 layout의 메뉴 줄은 남아요.

```
app/
  layout.tsx          html, body, 메뉴 줄 (루트 레이아웃)
  not-found.tsx       어느 폴더에도 맞지 않는 주소
  page.tsx            /
  menu/
    error.tsx         /menu와 /menu/3의 오류
    loading.tsx       /menu와 그 아래 주소를 기다리는 동안
    page.tsx          /menu
    [id]/
      loading.tsx     /menu/3을 기다리는 동안(안내 글을 바꿀 때)
      not-found.tsx   notFound()를 불렀을 때
      page.tsx        /menu/3
```

## 실습

메뉴가 2초 늦게 오게 `data/menus.ts` 맨 아래에 함수를 더해요. 맨 위에는 `const serverOn = true;`를 둬요.

```tsx
export async function getMenus() {
  await new Promise((resolve) => setTimeout(resolve, 2000));
  if (!serverOn) {
    throw new Error("메뉴 서버가 꺼져 있어요");
  }
  return menus;
}
```

`app/menu/page.tsx`는 `async` 함수로 바꿔 `const list = await getMenus();`로 받아요. 홈에서 메뉴를 누르면 2초 동안 화면이 그대로고, 왼쪽 아래에 `1 Issue`가 떠요.

`app/menu/loading.tsx`를 만들어요.

```tsx
export default function Loading() {
  return (
    <p className="p-10 text-xl text-amber-700">메뉴를 불러오는 중이에요…</p>
  );
}
```

위 폴더의 `loading.tsx`가 아래 주소까지 맡아요. 이 파일 하나로 3강에서 남은 상세 페이지의 `1 Issue`도 사라져요([Next.js 공식 문서](https://nextjs.org/docs/app/api-reference/file-conventions/loading), 2026-12-23 확인). 상세 페이지의 안내 글을 바꾸고 싶으면 `app/menu/[id]/loading.tsx`를 따로 둬요. 가까운 파일이 먼저 쓰여요.

```tsx
export default function Loading() {
  return <p className="p-10 text-xl text-amber-700">메뉴를 찾는 중이에요…</p>;
}
```

`serverOn`을 `false`로 바꾸고 `app/menu/error.tsx`를 만들어요. 첫 줄의 `"use client"`를 빼면 `must be a Client Component` 오류가 나요. 버튼이 없어도 똑같이 나요.

```tsx
"use client";

export default function Error({ retry }: { retry: () => void }) {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-red-700">
        메뉴를 불러오지 못했어요.
      </p>
      <button
        className="mt-4 rounded-full bg-red-700 px-5 py-2 text-white"
        onClick={() => retry()}
      >
        다시 시도
      </button>
    </main>
  );
}
```

`serverOn`을 다시 `true`로 저장하고 다시 시도를 누르면 불러오는 중 안내 뒤에 목록이 나와요.

상세 페이지 `app/menu/[id]/page.tsx`에서 3강의 `return <p ...>없는 메뉴예요</p>;` 자리에 `notFound()`를 적고, 맨 위에 `import { notFound } from "next/navigation";`를 더해요.

```tsx
import { notFound } from "next/navigation";
import Link from "next/link";
import { menus } from "@/data/menus";

export default async function MenuDetail({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const menu = menus.find((m) => m.id === Number(id));

  if (!menu) {
    notFound();
  }

  const next = menus.find((m) => m.id === menu.id + 1);

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">{menu.name}</h1>
      <p className="mt-2 text-2xl text-amber-700">{menu.price}원</p>
      {menu.soldOut && (
        <p className="mt-2 font-bold text-red-700">오늘은 품절이에요</p>
      )}
      <div className="mt-6 flex gap-6 text-amber-800 underline">
        <Link href="/menu">← 메뉴 목록</Link>
        {next && <Link href={`/menu/${next.id}`}>다음: {next.name} →</Link>}
      </div>
    </main>
  );
}
```

같은 `[id]` 폴더에 `not-found.tsx`를 만들면 `localhost:3000/menu/99`에서 "찾는 메뉴가 없어요."가 떠요.

```tsx
import Link from "next/link";

export default function NotFound() {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-amber-900">찾는 메뉴가 없어요.</p>
      <Link href="/menu" className="mt-4 inline-block text-amber-800 underline">
        ← 메뉴 목록
      </Link>
    </main>
  );
}
```

마지막으로 `app/not-found.tsx`를 만들어 `localhost:3000/nothing` 같은 없는 주소의 안내도 바꿔요.

```tsx
import Link from "next/link";

export default function NotFound() {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-amber-900">없는 주소예요.</p>
      <Link href="/" className="mt-4 inline-block text-amber-800 underline">
        홈으로
      </Link>
    </main>
  );
}
```

두 주소 모두 없다는 안내가 뜨지만 서버가 보내는 상태 번호는 달라요. 개발 서버를 켜 둔 채 다른 터미널에서 물어봐요.

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/menu/99
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/nothing
```

```
200
404
```

`/menu/99`는 `loading.tsx` 화면을 먼저 보내요. 이때 상태 번호 200이 함께 나가서, 뒤에 `notFound()`를 불러도 404로 바꾸지 못해요. `/nothing`은 맞는 폴더가 없다는 것을 보내기 전에 알아서 404예요. 그래서 상태 번호만 보고 없는 메뉴인지 가려내면 안 돼요. 검색 로봇에게는 따로 알려요. Next.js가 두 화면의 HTML에 모두 `<meta name="robots" content="noindex"/>`를 넣어서 검색 결과에 올리지 말라고 해요([Next.js 공식 문서](https://nextjs.org/docs/app/api-reference/file-conventions/not-found), 2026-12-22 확인).

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `app/폴더/page.tsx` | 그 폴더 주소의 화면을 만들어요 |
| `{children}` | layout 안에서 page가 들어올 자리예요 |
| `app/폴더/loading.tsx` | 그 폴더의 page를 기다리는 동안 보여요 |
| `"use client"` | error.tsx 맨 첫 줄에 붙여요(까닭은 5강) |
| `retry()` | error.tsx에서 page를 다시 그려요 |
| `notFound()` | `next/navigation`에서 가져와 가장 가까운 not-found.tsx를 보여요 |

## 문제 해결

오류 창의 버전 옆에 `(stale)`이 보이면 더 새 버전의 Next.js가 나왔다는 표시예요. 수업은 그대로 해도 돼요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `404 This page could not be found.` | 폴더에 `page.tsx`가 없거나 `Page.tsx`처럼 대문자로 적었어요(3강) | 소문자 `page.tsx`를 만들어요 |
| `Next.js encountered uncached data during prerendering.` | 기다리는 page에 loading이 없어요 | 같은 폴더에 `loading.tsx`를 둬요 |
| `app/menu/error.tsx must be a Client Component.` | error.tsx에 `"use client"`가 없어요 | 맨 첫 줄에 `"use client";`를 붙여요 |
| `The default export is not a React Component in "/menu/loading"` | `export default`를 빠뜨렸어요 | `export default function Loading()`으로 적어요 |
| `'menu' is possibly 'undefined'.` | `find`가 못 찾을 수 있어요 | `if (!menu) { notFound(); }`를 더해요 |
| `Missing <html> and <body> tags in the root layout.` | 루트 layout을 div로 감쌌어요 | `<html lang="ko">`와 `<body>`로 감싸요 |
| `page.tsx doesn't have a root layout.` | `app/layout.tsx`를 지웠어요 | git으로 되돌리거나 다시 만들어요 |
| `Loading.tsx`를 만들었는데 아무 일도 없어요 | 이름이 대문자라 무시돼요 | `loading.tsx`로 바꿔요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         상태 18개(3강 끝 모양에서 시작한 파일 묶음)와 찍을 화면 36장
  demo.js          상태마다 파일을 /Users/haneul/next-cafe에 두고 Prettier, tsc, npm run dev, Chromium으로 찍기
  gen.py           장 생성 (base.py, slides.py, slides2.py)
  ref/             React 14강의 MenuList (비교용)
next-special-files-slides.html   배포용 HTML
next-special-files-slides.pdf    슬라이드 PDF
```

화면은 `tools/demo.js`로 실제 Next.js 16.5.1(Turbopack), React 19.3.1, Tailwind 4.3.3, TypeScript 5.9.3, Prettier 3.8.1을 Node.js 26.14.0에서 실행하고 Playwright Chromium으로 찍었어요. 개발 서버 오류 창도 그때 뜬 그대로예요. 404 안내는 화면 가운데 아래에 나와서 가운데 빈 곳을 잘라 붙였어요. 매개변수 모양(`retry`, `params`)은 Next.js 16.5.1에 들어 있는 공식 문서(`node_modules/next/dist/docs/`)를 따랐어요.

```bash
python3 tools/pages.py
PATH=/path/to/node26/bin:$PATH node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides next-special-files-slides.html
node ../tools/export.js slides next-special-files-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 3강 · 파일 기반 라우팅](../96-next-routing) · [커리큘럼](../README.md) · [다음: Next.js 5강 · 서버 컴포넌트와 클라이언트 컴포넌트 →](../98-next-server-client)

<!-- /curriculum:nav -->
