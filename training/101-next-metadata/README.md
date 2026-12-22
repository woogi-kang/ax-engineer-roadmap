# Next.js 8강 · 메타데이터와 SEO

> 6강까지 만든 `next-cafe`는 모든 탭 이름이 "우리 카페"이고, 링크를 메신저로 보내면 카드에 create-next-app의 영어 안내문이 떠요. 이 챕터에서는 화면에는 안 보이지만 HTML의 head에 들어가는 메타데이터를 고쳐요. `layout.tsx`와 `page.tsx`의 `metadata`, 탭 뒤에 가게 이름을 붙이는 `title.template`, 메뉴마다 다른 제목을 만드는 `generateMetadata`, 공유 카드 그림(`opengraph-image.png`), 탭 그림(`icon.png`), 검색 엔진에 주는 `sitemap.ts`와 `robots.ts`를 차례로 더해요. 1강에서 본 "Vite 앱은 빈 HTML" 이야기와 이어서, 검색 로봇과 메신저가 실제로 받는 HTML을 소스 보기로 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/101-next-metadata/next-metadata-slides.html) · [PDF 받기](https://axroadmap.com/decks/101-next-metadata/next-metadata-slides.pdf) | [Next.js 7강 · 캐싱과 재검증](../100-next-cache) | [Next.js 9강 · 이미지, 폰트, 환경 변수](../102-next-assets-env) |

<!-- /curriculum:top -->

## 학습 목표

- `layout.tsx`와 `page.tsx`에 `export const metadata`로 제목과 설명을 적고, 같은 칸은 page가 이긴다는 것을 알아요.
- `title: { default, template }`로 모든 탭 뒤에 가게 이름을 붙이고, template이 같은 폴더의 page에는 안 붙는 까닭을 알아요.
- `[id]` 상세 페이지에서 `generateMetadata`로 메뉴 이름과 가격을 제목과 설명에 넣을 수 있어요.
- `generateMetadata`와 page가 같은 `getMenus()`를 불러도 파이썬 서버에는 한 번만 묻는다는 것을 확인할 수 있어요.
- `app/opengraph-image.png`와 `app/icon.png`를 두어 공유 카드 그림과 탭 그림을 바꿀 수 있어요.
- `app/sitemap.ts`와 `app/robots.ts`로 `/sitemap.xml`과 `/robots.txt`를 만들 수 있어요.
- 검색에서 빼고 싶은 페이지에 `robots: { index: false }`를 적고, robots.txt의 Disallow와 차이를 설명할 수 있어요.
- 소스 보기로 head에 들어간 태그를 직접 확인할 수 있어요.

## 시작하기 전에

- 2강의 `~/next-cafe`(`npx create-next-app@latest next-cafe`에서 "Yes, use recommended defaults")를 써요. VS Code에서 `next-cafe` 폴더를 열고 `npm run dev`를 켜 둔 채 `http://localhost:3000`을 봐요.
- 6강의 끝 모양을 이어서 고쳐요. `data/menus.ts`의 `getMenus()`는 React 13강의 파이썬 서버에서 메뉴를 받아요. 그래서 `~/cafe-server`에서 `uv run python -m http.server 8000`도 켜 둬요.
- 2강의 `layout.tsx`, 3강의 `params`, 4강의 `notFound()`, 5강의 `'use client'`, 6강의 `getMenus`와 Route Handler, React 7강의 `import type`, 자바스크립트 5강의 `map`, 자바스크립트 11강의 펼치기 `...`를 배운 것으로 써요.
- 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 다루지 않아요: 코드로 그림을 만드는 `opengraph-image.tsx`(`ImageResponse`), `manifest`, 구조화 데이터(JSON-LD), `alternates`와 여러 언어, 검색 순위를 올리는 방법, Search Console 등록, 배포(10강).

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 탭 네 개의 이름이 모두 우리 카페인 장면, 모카 링크 카드에 영어 안내문이 뜨는 장면, metadata가 head의 태그가 되는 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | 가게 소개 page에 metadata 다섯 줄, 탭 이름과 head 두 줄이 바뀐 것, layout과 page가 겹치면 page가 이기는 표 |
| 3 · 하나씩 보기 | 9~16 | `title.template`, `generateMetadata`, 같은 fetch는 한 번만 보내는 것, `opengraph-image.png`, 전후 카드 비교(끌어 보기), `icon.png`, `sitemap.ts`, `robots.ts` |
| 4 · 1강과 비교 | 17~18 | Vite 앱과 Next 앱이 보낸 head 비교, 브라우저와 메신저 로봇이 받은 HTML에서 title의 자리 |
| 5 · 오류와 함정 | 19~22 | 홈 page에 title을 적으면 template이 안 붙는 것, layout의 `openGraph`가 모든 카드 제목을 덮는 것, `'use client'` page의 metadata, `metadata`와 `generateMetadata`를 같이 내보낸 것과 `discription` 오타 |
| 6 · 실제 상황 | 23~25 | 메뉴마다 다른 공유 카드, 키오스크 화면을 검색에서 빼기, 사이트 주소를 `data/site.ts` 한 곳에 두기 |
| 정리 | 26~28 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

metadata는 화면에 그리지 않아요. Next.js가 HTML head의 `<title>`과 `<meta>` 태그로 바꾸고, 브라우저 탭, 검색 엔진, 메신저가 그 태그를 읽어요.

```tsx
// app/layout.tsx (모든 페이지가 받아요)
export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "우리 카페",
    template: "%s | 우리 카페",
  },
  description: "매일 9시부터 21시까지 여는 동네 카페예요. 원두는 매일 아침 볶아요",
};
```

```tsx
// app/about/page.tsx (이 페이지만 받아요)
export const metadata: Metadata = {
  title: "가게 소개",
  description: "작은 동네 카페예요. 원두는 매일 아침 볶아요",
};
```

```tsx
// app/menu/[id]/page.tsx (받아 와야 아는 제목)
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params;
  const menus = await getMenus();
  const menu = menus.find((m) => m.id === Number(id));

  if (!menu) {
    return { title: "없는 메뉴" };
  }

  return {
    title: menu.name,
    description: `${menu.name} ${menu.price}원이에요`,
  };
}
```

| 하고 싶은 일 | 적는 곳 |
| --- | --- |
| 모든 페이지에 공통인 제목과 설명 | `app/layout.tsx`의 `metadata` |
| 이 페이지만의 제목과 설명 | 그 폴더 `page.tsx`의 `metadata` |
| 주소마다 다른 제목(상세 페이지) | `generateMetadata` |
| 공유 카드 그림, 탭 그림 | `app/opengraph-image.png`, `app/icon.png` 파일만 두기 |
| 검색 엔진에 페이지 목록과 규칙 | `app/sitemap.ts`, `app/robots.ts` |
| 검색 결과에서 빼기 | page의 `robots: { index: false }` |

- `template`은 layout이 있는 폴더의 아래 폴더 page에만 붙어요. `app/page.tsx`(홈)는 같은 폴더라서 안 붙어요.
- og:title과 og:description은 `openGraph`를 따로 적지 않으면 title과 description을 따라가요.
- 한 번 그리는 동안 같은 주소로 보낸 `fetch`는 Next가 한 번만 보내요. 그래서 `generateMetadata`와 page가 `getMenus()`를 같이 불러도 돼요.
- `generateMetadata`가 기다리는 동안 Next 16은 브라우저에는 화면부터 보내고 title을 뒤에 붙여요. JS를 안 돌리는 메신저 로봇에게는 기다렸다가 title을 head 안에 넣어 보내요.

## 실습

1. `app/about/page.tsx` 맨 위에 metadata를 더하고 저장해요.

```tsx
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "가게 소개",
  description: "작은 동네 카페예요. 원두는 매일 아침 볶아요",
};
```

2. 브라우저 주소창에 아래를 치고 head를 봐요(`Ctrl+U`, Mac `Cmd+Option+U`).

```
view-source:localhost:3000/about
```

```
<title>가게 소개</title>
<meta name="description" content="작은 동네 카페예요. 원두는 매일 아침 볶아요"/>
```

3. `app/layout.tsx`의 `title`을 `{ default, template }`로 바꾸고, `description`을 가게 설명으로 바꿔요. 메뉴 page에도 `title: "메뉴"`를 적어요. 탭 이름이 `메뉴 | 우리 카페`, `가게 소개 | 우리 카페`가 돼요.

4. `app/menu/[id]/page.tsx`에 위 핵심 개념의 `generateMetadata`를 더해요. `/menu/1`~`/menu/3`은 메뉴 이름, `/menu/9`는 `없는 메뉴 | 우리 카페`가 탭에 나와요.

5. 1200 × 630 그림을 `app/opengraph-image.png`로, 정사각형 그림을 `app/icon.png`로 두고, `app/favicon.ico`는 지워요. 모카 상세의 head에 아래 줄이 생겨요(그림 주소 뒤의 물음표 이하는 줄였어요).

```
<title>모카 | 우리 카페</title>
<meta name="description" content="모카 5500원이에요"/>
<meta property="og:title" content="모카 | 우리 카페"/>
<meta property="og:description" content="모카 5500원이에요"/>
<meta property="og:image" content="http://localhost:3000/opengraph-image.png?…"/>
<meta property="og:image:type" content="image/png"/>
<meta property="og:image:width" content="1200"/>
<meta property="og:image:height" content="630"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="icon" href="/icon.png?…" sizes="512x512" type="image/png"/>
```

6. 사이트 주소를 한 곳에 적어요.

```ts
// data/site.ts
export const siteUrl = "http://localhost:3000";
```

`app/layout.tsx`의 metadata 맨 위에 `metadataBase: new URL(siteUrl),`를 더해요(맨 위 `import { siteUrl } from "@/data/site";`).

7. `app/sitemap.ts`를 만들어요.

```ts
import type { MetadataRoute } from "next";
import { getMenus } from "@/data/menus";
import { siteUrl } from "@/data/site";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const menus = await getMenus();
  const menuPages = menus.map((m) => ({
    url: `${siteUrl}/menu/${m.id}`,
  }));

  return [
    { url: siteUrl },
    { url: `${siteUrl}/menu` },
    { url: `${siteUrl}/about` },
    ...menuPages,
  ];
}
```

`http://localhost:3000/sitemap.xml`을 열면 주소 일곱 개가 나와요(실제로는 `<url>`, `<loc>`, `</url>`이 한 줄씩이에요).

```
<loc>http://localhost:3000</loc>
<loc>http://localhost:3000/menu</loc>
<loc>http://localhost:3000/about</loc>
<loc>http://localhost:3000/menu/1</loc>
<loc>http://localhost:3000/menu/2</loc>
<loc>http://localhost:3000/menu/3</loc>
<loc>http://localhost:3000/menu/4</loc>
```

8. `app/robots.ts`를 만들어요.

```ts
import type { MetadataRoute } from "next";
import { siteUrl } from "@/data/site";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      disallow: "/api/",
    },
    sitemap: `${siteUrl}/sitemap.xml`,
  };
}
```

`http://localhost:3000/robots.txt`를 열면 이렇게 나와요.

```
User-Agent: *
Allow: /
Disallow: /api/

Sitemap: http://localhost:3000/sitemap.xml
```

9. 6강의 키오스크 화면을 검색에서 빼요. `app/kiosk/page.tsx`를 아래처럼 고쳐요. 맨 위 `import type` 줄과 `metadata`를 더한 모양이에요.

```tsx
// app/kiosk/page.tsx
import type { Metadata } from "next";
import KioskBoard from "@/components/KioskBoard";

export const metadata: Metadata = {
  title: "키오스크",
  robots: {
    index: false,
  },
};

export default function KioskPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">
        지금 주문할 수 있어요
      </h1>
      <KioskBoard />
    </main>
  );
}
```

`http://localhost:3000/kiosk`를 열고 소스를 보면 head에 `<meta name="robots" content="noindex"/>`가 있어요.

6강에서 키오스크 화면을 안 만들었다면 고칠 파일이 없어요. 위 파일을 새로 만들고, 메뉴를 받아 그리는 `components/KioskBoard.tsx`도 만들어요. 이 파일이 없으면 `Module not found: Can't resolve '@/components/KioskBoard'`가 나와요.

```tsx
// components/KioskBoard.tsx
"use client";

import { useEffect, useState } from "react";
import type { Menu } from "@/data/menus";

export default function KioskBoard() {
  const [menus, setMenus] = useState<Menu[]>([]);

  useEffect(() => {
    async function load() {
      const res = await fetch("/api/menus");
      setMenus(await res.json());
    }

    load();
  }, []);

  return (
    <ul className="mt-6 space-y-2 text-xl text-amber-900">
      {menus.map((m) => (
        <li key={m.id}>
          {m.name} {m.price}원
        </li>
      ))}
    </ul>
  );
}
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `export const metadata: Metadata = { title: "메뉴" };` | 이 페이지의 탭 이름과 검색 결과 제목 |
| `title: { default: "우리 카페", template: "%s \| 우리 카페" }` | page에 title이 없을 때의 값과, page title을 끼울 틀 |
| `export async function generateMetadata({ params })` | 받아 와야 아는 제목과 설명 |
| `metadataBase: new URL(siteUrl)` | og:image 같은 주소의 앞부분 |
| `robots: { index: false }` | 검색 결과에서 빼기(noindex) |
| `export default async function sitemap()` | `/sitemap.xml` 만들기 |
| `export default function robots()` | `/robots.txt` 만들기 |

## 문제 해결

| 증상이나 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 탭 이름이 모든 페이지에서 같아요 | layout에만 title이 있어요 | page에 metadata, layout에 template |
| 카드 설명이 `Generated by create next app` | layout의 처음 description 그대로 | layout description을 가게 설명으로 |
| 홈 탭에 가게 이름이 안 붙어요 | template은 아래 폴더 page에만 붙어요 | 홈 page에서 title 빼기 |
| 모든 카드 제목이 우리 카페예요 | layout에 `openGraph`를 직접 적었어요 | `openGraph` 칸 지우기 |
| `You are attempting to export "metadata" from a component marked with "use client", which is disallowed.` | `'use client'` page에서 내보냈어요 | page는 서버에 두고 눌리는 부분만 따로 나누기 |
| `"metadata" and "generateMetadata" cannot be exported at the same time, please keep one of them.` | 둘을 같이 내보냈어요 | 하나만 남기기 |
| head에 description이 없어요 | 칸 이름 오타(`discription`) | VS Code 빨간 밑줄 `TS2561` 보기 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/           6강 끝 모양 next-cafe 파일
  make_images.py   opengraph-image.png(1200×630), icon.png(512×512) 그리기
  pages.py         상태 13가지(s0, min, tpl, gen, log, og, icon, final, e_home, e_ogobj, e_client, e_both, e_typo)의 파일 만들기
  demo.js          상태마다 실제 개발 서버를 켜고 탭, 소스, 오버레이, tsc, 파이썬 서버 로그를 out/에 모으기
  gen.py           장 만들기 (base.py, slides.py, slides2.py)
next-metadata-slides.html   배포용 HTML
next-metadata-slides.pdf    슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/make_images.py
python3 tools/pages.py
xvfb-run -a -s "-screen 0 3200x1000x24" node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides next-metadata-slides.html
node ../tools/export.js slides next-metadata-slides.pdf
```

- 버전: Next.js 16.5.1(Turbopack, 추천 설정이라 Cache Components 켜짐), React 19.3.1, TypeScript 5.9.3, Tailwind 4.3.3, Prettier 3.8.1, Node.js v26.14.0, Python 3.13. 화면은 Playwright Chromium으로 찍었어요.
- 메신저 로봇은 User-Agent를 `facebookexternalhit/1.1`로 흉내 냈어요. 개발 서버에서 이 User-Agent로 `/menu/3`을 받으면 응답은 200으로 정상이지만, 터미널에 `Error [InvariantError]: Invariant: Route "/menu/[id]" did not produce a static shell ... This is a bug in Next.js.`가 한 번 찍혀요. 수업 화면에는 나오지 않으니 덱에는 넣지 않았어요.
- 글자 수(19,172자와 17,548자, title 자리 16,552번째와 2,057번째)는 개발 서버에서 받은 HTML을 센 값이라 버전이나 코드가 바뀌면 달라져요.
- 카드 그림과 탭 그림은 `make_images.py`로 그린 연습용 그림이에요. 메신저 카드는 og 태그 값으로 그린 그림이고 실제 메신저 화면이 아니에요.
- 탭 줄의 주소창 오른쪽 번역 아이콘은 Chromium 기본 화면 그대로예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 7강 · 캐싱과 재검증](../100-next-cache) · [커리큘럼](../README.md) · [다음: Next.js 9강 · 이미지, 폰트, 환경 변수 →](../102-next-assets-env)

<!-- /curriculum:nav -->
