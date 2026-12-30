# Next.js 3강 · 파일 기반 라우팅

> React 6~14강의 React 앱은 화면이 바뀌어도 주소가 `localhost:5173/` 하나였어요. 메뉴 화면만 따로 열 주소가 없고, 새로고침하면 홈으로 돌아갔어요. Next.js의 App Router는 `app` 폴더 구조가 그대로 주소가 돼요. 폴더를 만들고 `page.tsx`를 두면 주소가 생기고, 페이지 사이는 `Link`로 옮겨 다니고, `[id]` 폴더 하나로 메뉴마다 상세 페이지를 만들어요. 실습은 2강에서 만든 `~/next-cafe`를 이어서 고쳐요. `layout.tsx`, `loading.tsx`, `error.tsx`, `not-found.tsx`는 이름만 보고 4강에서 자세히 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/96-next-routing/next-routing-slides.html) · [PDF 받기](https://axroadmap.com/decks/96-next-routing/next-routing-slides.pdf) | [Next.js 2강 · 설치와 프로젝트 구조](../95-nextjs-setup) | [Next.js 4강 · App Router 특수 파일](../97-next-special-files) |

<!-- /curriculum:top -->

## 학습 목표

- 주소의 `/`로 나뉜 조각 하나가 `app` 안의 폴더 하나라는 것을 말할 수 있어요.
- `app/about/page.tsx`처럼 폴더와 `page.tsx`를 만들어 새 주소를 열 수 있어요.
- `page.tsx`가 없는 폴더와 다른 이름의 파일은 주소가 생기지 않는다는 것을 404 화면으로 확인해요.
- 폴더 안에 폴더를 만들어 `/about/map` 같은 긴 주소를 만들어요.
- `import Link from "next/link"`로 불러와 `<Link href="/menu">`로 페이지를 옮기고, `a` 태그와 무엇이 다른지 말할 수 있어요.
- `app/menu/[id]/page.tsx` 하나로 `/menu/1`부터 `/menu/4`까지 상세 페이지를 만들어요.
- `params`는 Promise라서 `const { id } = await params;`로 꺼내고, 글자 `id`를 `Number(id)`로 바꿔 메뉴를 찾아요.
- 404, `The default export is not a React Component`, `params is a Promise` 같은 메시지를 보고 원인을 찾아요.

## 시작하기 전에

- 2강의 `~/next-cafe`(create-next-app 추천 기본값, Next.js 16.5.1, App Router, TypeScript, Tailwind)를 그대로 써요. `npm run dev`로 켜고 `http://localhost:3000`을 열어 둬요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `next-cafe` 폴더에 덮어써요. `next-cafe` 폴더부터 없으면 2강의 `npx create-next-app@latest next-cafe`(추천 기본값)를 먼저 해요.
- React 6강의 컴포넌트와 `export default`, React 8강의 `map`과 `key`, 자바스크립트 6강의 `find`와 자바스크립트 2강의 `if`, 자바스크립트 12강의 `async`와 `await`, 자바스크립트 6강의 구조 분해, HTML과 CSS 3강의 HTML 링크와 상대 경로를 배운 것으로 써요.
- 1파트의 React 앱 장면은 React 6~10강의 `~/my-cafe`로 만든 화면이에요. 따라 칠 필요는 없어요.
- 수업 기준은 Node.js 26이에요. 덱은 Node.js v26.14.0, Next.js 16.5.1, React 19.3.1로 실제로 실행해서 만들었어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 주소가 하나뿐인 앱 | 3~6 | 화면이 바뀌어도 주소가 그대로인 React 앱, 새로고침하면 홈으로 돌아가는 장면, 주소 조각이 폴더로 이어지는 큰 그림, 오늘 만들 주소 네 종류 |
| 2 · 폴더가 곧 주소 | 7~12 | `app/page.tsx`가 `/`, `about` 폴더와 `page.tsx`로 `/about`, `page.tsx`까지의 폴더 길이 주소, `page.tsx`가 없으면 404, 폴더 안의 폴더 `/about/map`, HTML과 CSS 3강의 HTML 파일 주소와 비교 |
| 3 · Link로 페이지 옮기기 | 13~16 | `Link`는 메모가 남고 `a`는 지워지는 장면(요청 2개와 20개), `next/link`와 F12 Elements의 `a` 태그, 메뉴 줄을 `layout.tsx`에 한 번만, 뒤로 가기 |
| 4 · [id]로 메뉴 상세 페이지 | 17~23 | 메뉴마다 폴더를 만들면 생기는 같은 파일, `[id]` 폴더, `await params`, `Number(id)`와 `find`, 목록의 템플릿 문자열 `Link`, 없는 번호와 `if (!menu)`, 화면이 맞아도 뜨는 1 Issue 알림 |
| 5 · 오류와 함정 | 24~27 | 404 세 가지(`page.tsx` 없음, `Page.tsx` 대문자, `Link` 주소 오타), `export default` 빠짐, `await` 없이 `params.id`, 글자 `id`와 숫자 비교 |
| 6 · 실제 상황 | 28~30 | 폴더와 주소 한눈에 보기, 상세 페이지의 "다음 메뉴" 링크, 새로고침해도 같은 메뉴가 열리는 주소 |
| 정리 | 31~32 | 하고 싶은 일마다 만드는 것, 4강에서 볼 약속된 파일 |

## 핵심 개념

```mermaid
flowchart LR
    A["app<br/>localhost:3000"] --> B["menu<br/>/menu"] --> C["[id]<br/>/2 (id = #quot;2#quot;)"]:::hot --> D["page.tsx"]
```

- 주소를 열면 Next.js는 `app` 폴더에서 출발해서 `/`로 나뉜 조각마다 폴더를 하나씩 내려가요. 마지막 폴더의 `page.tsx`가 화면이 돼요.
- `page.tsx`는 React 6강에서 만든 컴포넌트와 같아요. 화면을 돌려주는 함수를 `export default`로 내보내요.
- 같은 폴더에 다른 이름의 파일(`MenuList.tsx` 등)을 둬도 주소는 생기지 않아요. 주소는 `page.tsx`만 열어요.
- 페이지 사이는 `Link`로 옮겨요. 화면에는 `a` 태그로 그려져서 주소가 보이고, 누를 때는 Next.js가 가로채서 바뀐 부분만 받아 와요.
- 대괄호를 친 `[id]` 폴더는 "여기는 정해지지 않은 자리"라는 표시예요. `/menu/2`, `/menu/99`, `/menu/abc` 모두 이 폴더의 `page.tsx`가 받고, 들어온 값은 `params`의 `id`로 와요.
- `params`는 Promise예요. `await params`로 기다린 뒤 꺼내고, 꺼낸 `id`는 늘 글자라서 숫자 id와 비교하려면 `Number(id)`로 바꿔요.

| 하고 싶은 일 | 만드는 것 | 주소 |
| --- | --- | --- |
| 새 페이지 하나 | `app/about/page.tsx` | `/about` |
| 페이지 안의 페이지 | `app/about/map/page.tsx` | `/about/map` |
| 메뉴마다 상세 페이지 | `app/menu/[id]/page.tsx` + `await params` | `/menu/1` … |
| 페이지 옮기기 | `<Link href="/menu">메뉴</Link>` | |
| 모든 페이지에 메뉴 줄 | `app/layout.tsx`의 `nav` | |
| 화면에 쓰는 다른 파일 | 같은 폴더에 두기 | 주소 없음 |

## 실습

### 1. 첫 화면 줄이기 (2파트)

`~/next-cafe`에서 개발 서버를 켜요.

```bash
cd ~/next-cafe
npm run dev
```

`app/page.tsx`를 제목과 한 줄만 남기고 줄여요. 2강에서 붙인 컴포넌트는 이 챕터에서는 쓰지 않아요.

```tsx
export default function Home() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">우리 카페</h1>
      <p className="mt-4 text-lg text-amber-700">
        매일 9시부터 21시까지 열어요
      </p>
    </main>
  );
}
```

### 2. 폴더와 page.tsx로 /about 만들기 (2파트)

먼저 `http://localhost:3000/about`을 열면 404가 나와요. `app` 안에 `about` 폴더를 만들고 `page.tsx`를 둬요.

```tsx
export default function About() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">가게 소개</h1>
      <p className="mt-4 text-lg text-amber-700">
        작은 동네 카페예요. 원두는 매일 아침 볶아요
      </p>
    </main>
  );
}
```

저장한 뒤 다시 열면 가게 소개가 나와요. `npm run dev` 터미널에 두 줄이 찍혀요.

```
 GET /about 404 in 33ms (next.js: 5ms, application-code: 28ms)
 GET /about 200 in 27ms (next.js: 1.1ms, application-code: 26ms)
```

같은 방법으로 `app/about/map/page.tsx`를 만들면 `/about/map`이 열려요.

### 3. 메뉴 데이터와 메뉴 목록 (4파트)

맨 위에 `data` 폴더를 만들고 `data/menus.ts`에 React 8강의 메뉴 네 개를 적어요. `app` 밖이라 주소는 생기지 않아요.

```ts
export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
  { id: 4, name: "녹차", price: 4800, soldOut: false },
];
```

`app/menu/page.tsx`에서 메뉴마다 `Link`를 만들어요. `@/`는 프로젝트 맨 위 폴더를 가리켜요(2강의 `tsconfig.json` 설정).

```tsx
import Link from "next/link";
import { menus } from "@/data/menus";

export default function MenuPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <ul className="mt-6 space-y-3">
        {menus.map((m) => (
          <li key={m.id}>
            <Link
              href={`/menu/${m.id}`}
              className="text-xl text-amber-800 underline"
            >
              {m.name} {m.price}원
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
```

### 4. [id] 폴더로 상세 페이지 (4파트)

`app/menu` 안에 `[id]` 폴더를 만들고 `page.tsx`를 둬요. 폴더 이름에 대괄호까지 그대로 적어요.

```tsx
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
    return <p className="p-10 text-xl">없는 메뉴예요</p>;
  }

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">{menu.name}</h1>
      <p className="mt-2 text-2xl text-amber-700">{menu.price}원</p>
      {menu.soldOut && (
        <p className="mt-2 font-bold text-red-700">오늘은 품절이에요</p>
      )}
      <Link href="/menu" className="mt-6 inline-block text-amber-800 underline">
        ← 메뉴 목록
      </Link>
    </main>
  );
}
```

`/menu/1`은 아메리카노, `/menu/2`는 라떼와 "오늘은 품절이에요", `/menu/99`는 "없는 메뉴예요"가 나와요.

화면이 맞게 나와도 왼쪽 아래에 빨간 `1 Issue`가 떠요. 눌러 보면 `Blocking Route`, `Next.js encountered runtime data during prerendering.`이 나와요. 주소 값을 기다리는 동안 보여 줄 화면이 없다는 뜻이에요.

개발 서버라서 화면이 나오는 거예요. 이대로 2강의 `npm run build`를 치면 이 페이지에서 멈춰요. 출력의 마지막 줄은 이래요.

```
Export encountered an error on /menu/[id]/page: /menu/[id], exiting the build.
```

4강에서 `loading.tsx`를 배우며 풀어요. 4강이 이 `1 Issue`에서 시작하니 지금은 그대로 두고 넘어가도 돼요. 완성본을 먼저 만들어 보고 싶으면 같은 `[id]` 폴더에 `loading.tsx`를 만들어요. `1 Issue`가 사라지고 `npm run build`도 끝까지 가요.

```tsx
export default function Loading() {
  return <p className="p-10 text-xl text-amber-700">메뉴를 찾는 중이에요…</p>;
}
```

### 5. 메뉴 줄을 layout.tsx에 (3파트)

`app/layout.tsx` 맨 위에 `import Link from "next/link";`를 더하고, `body` 안의 `{children}` 위에 `nav`를 넣어요. 모든 페이지 맨 위에 같은 메뉴 줄이 나와요.

```tsx
      <body className="min-h-full flex flex-col">
        <nav className="flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white">
          <Link href="/">홈</Link>
          <Link href="/menu">메뉴</Link>
          <Link href="/about">소개</Link>
        </nav>
        {children}
      </body>
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜요(`http://localhost:3000`) |
| `import Link from "next/link";` | 페이지를 옮기는 `Link`를 불러와요 |
| `<Link href="/menu">메뉴</Link>` | 누르면 `/menu`로 옮겨 가요 |
| `const { id } = await params;` | `[id]` 폴더에 들어온 주소 값을 꺼내요 |
| `Number(id)` | 주소에서 온 글자 id를 숫자로 바꿔요 |

## 문제 해결

오류 창의 버전 옆에 `(stale)`이 보이면 더 새 버전의 Next.js가 나왔다는 표시예요. 수업은 그대로 해도 돼요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `404 \| This page could not be found.` | 주소에 맞는 `page.tsx`가 없어요. 파일이 없거나, `Page.tsx`처럼 대문자로 적었거나, `Link` 주소에 오타(`/menus`)가 있어요 | 주소와 `app`의 폴더 길을 한 글자씩 맞추고, 파일 이름은 소문자 `page.tsx`로 적어요 |
| `The default export is not a React Component in "/event/page"` | `page.tsx`에 `export default`가 빠졌어요 | `export default function 이름()`으로 내보내요 |
| `Property 'id' does not exist on type 'Promise<{ id: string; }>'.` | `await` 없이 `params.id`를 썼어요. 화면은 "없는 메뉴예요"가 나와요 | `const { id } = await params;`로 먼저 꺼내요 |
| `` Route "/menu/[id]" used `params.id`. `params` is a Promise and must be unwrapped with `await` or `React.use()` before accessing its properties. `` | 위와 같은 원인으로 터미널에 찍히는 문장이에요 | 위와 같아요 |
| `This comparison appears to be unintentional because the types 'number' and 'string' have no overlap.` | 숫자 `m.id`와 글자 `id`를 `===`로 비교했어요. 모든 메뉴가 "없는 메뉴예요"가 돼요 | `m.id === Number(id)`로 비교해요 |
| 왼쪽 아래 `1 Issue`, `Blocking Route` | `await params`를 기다리는 동안 보여 줄 화면이 없다는 알림이에요. 개발 서버에서는 화면이 나오지만 `npm run build`는 멈춰요 | 같은 폴더에 `loading.tsx`를 둬요(4강) |
| `Export encountered an error on /menu/[id]/page: /menu/[id], exiting the build.` | 위와 같은 원인으로 `npm run build`가 멈췄어요 | 위와 같아요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         장면마다 next-cafe와 my-cafe에 넣을 파일
  demo.js          파일을 넣고 Prettier, tsc, next dev(또는 vite), Chromium으로 실제 실행해 찍기
  gen.py           이 챕터의 장 생성 (base.py, slides.py, slides2.py)
next-routing-slides.html   배포용 HTML
next-routing-slides.pdf    슬라이드 PDF
```

화면, 오류 창, 터미널 줄은 `tools/demo.js`로 Node.js v26.14.0, Next.js 16.5.1(Turbopack), React 19.3.1, TypeScript 5.9.3, Tailwind 4.3.3, Prettier 3.8.1, Chromium 158을 실제로 실행해서 옮겼어요. 1파트의 React 앱은 Vite 8.4.2예요. `next-cafe`는 `npx create-next-app@latest next-cafe`에서 추천 기본값을 고른 프로젝트예요. 추천 기본값에는 Cache Components가 켜져 있어서 `await params` 페이지에 1 Issue 알림이 떠요. VS Code 창과 밑줄 말풍선은 `tsc`가 알려 준 줄, 칸, 메시지로 그렸어요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `boxcheck.js`, `playshots.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides next-routing-slides.html
node ../tools/export.js slides next-routing-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 2강 · 설치와 프로젝트 구조](../95-nextjs-setup) · [커리큘럼](../README.md) · [다음: Next.js 4강 · App Router 특수 파일 →](../97-next-special-files)

<!-- /curriculum:nav -->
