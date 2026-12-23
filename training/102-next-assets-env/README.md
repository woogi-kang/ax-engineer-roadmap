# Next.js 9강 · 이미지, 폰트, 환경 변수

> HTML과 CSS 3강에서는 `img` 태그로 사진을 넣었고, HTML과 CSS 7강에서는 `link`와 `font-family`로 글꼴을 입혔어요. React 13강과 Next.js 6강에서는 파이썬 서버 주소 `http://localhost:8000`을 코드에 바로 적었어요. Next.js에서 그대로 쓰면 큰 사진이 늦게 와서 글자를 밀어내고, 손님 브라우저가 구글에 글꼴을 물으러 가고, 컴퓨터마다 주소를 코드에서 고쳐야 해요. 이 챕터는 `next/image`의 `Image`로 사진 자리를 미리 잡고 줄여 보내기, `next/font`로 글꼴을 우리 서버에서 주기, `.env.local`에 주소를 두고 `process.env`로 읽기를 차례로 봐요. 실습은 2강에서 만든 `~/next-cafe`와 React 13강의 `~/cafe-server`를 같이 켜고 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/102-next-assets-env/next-assets-env-slides.html) · [PDF 받기](https://axroadmap.com/decks/102-next-assets-env/next-assets-env-slides.pdf) | [Next.js 8강 · 메타데이터와 SEO](../101-next-metadata) | [Next.js 10강 · 빌드와 배포](../103-next-deploy) |

<!-- /curriculum:top -->

## 학습 목표

- `img`를 `next/image`의 `Image`로 바꾸고 `width`와 `height`를 적는 까닭(자리 미리 잡기)을 설명할 수 있어요.
- Network 탭에서 `/_next/image` 요청을 보고, 원본보다 작은 WebP를 받는다는 것을 확인할 수 있어요.
- 다른 사이트의 사진을 `next.config.ts`의 `images.remotePatterns`에 허락해서 쓸 수 있어요.
- 화면 맨 위 큰 사진에만 `preload`를 붙여요.
- `next/font/google`로 글꼴을 불러 `className`으로 입히고, 사이트 전체 글꼴은 `layout.tsx`의 `body`에 입힐 수 있어요.
- `.env.local`에 값을 적고 `process.env.이름`으로 읽을 수 있어요.
- `NEXT_PUBLIC_`이 붙은 값과 안 붙은 값이 어디에서 읽히는지 구별하고, 비밀 키에는 붙이지 않아요.
- 비밀 키를 화면에 그리거나 `'use client'` 컴포넌트에 props로 넘기면 손님이 받는 HTML에 들어간다는 것을 소스 보기로 확인할 수 있어요.
- `.env.local`이 GitHub에 올라가지 않는 까닭을 알고, `.env.example`로 적어야 할 이름을 알려 줄 수 있어요.

## 시작하기 전에

- 2강의 `~/next-cafe`(`npx create-next-app@latest next-cafe`에서 "Yes, use recommended defaults")를 써요. VS Code에서 `next-cafe` 폴더를 열고 `npm run dev`를 켜 둔 채 `http://localhost:3000`을 봐요.
- 6강에서 만든 `data/menus.ts`의 `getMenus`와 `components/Notice.tsx`(파이썬 서버에 묻는 코드), 7강의 캐시 설정, 8강의 `layout.tsx` `metadata`를 이어서 고쳐요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요. 덮어쓴 뒤 `app/favicon.ico`가 있으면 지워요(8강).
- React 13강의 `~/cafe-server`와 파이썬 서버(`uv run python -m http.server 8000`)를 다시 써요.
- HTML과 CSS 3강의 `img`, HTML과 CSS 7강의 `link`와 `font-family`, 5강의 `'use client'`, 6강의 `fetch`를 배운 것으로 써요.
- 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 다루지 않아요: `Image`의 `fill`과 `sizes`, `loader` 설정, 로컬 글꼴 파일(`next/font/local`), 글꼴 변수(`variable`)와 Tailwind 연결, 배포 서버의 환경 변수(10강), `.env.production` 같은 다른 파일.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~6 | `img`로 넣은 2MB 사진이 늦게 와서 글자를 밀어내는 장면, `link`로 붙인 구글 글꼴이 늦게 바뀌고 구글에 5번 묻는 장면, 서버 주소가 코드 두 곳에 적힌 장면, 큰 그림 |
| 2 · 이미지 | 7~12 | `Image`와 `height`, 자리를 미리 잡아 CLS 0, `/_next/image`의 WebP 6KB, 브라우저가 받은 `img`의 `lazy`와 `srcset`, 다른 사이트 사진이 막히는 오류, `remotePatterns` |
| 3 · 글꼴 | 13~16 | `next/font/google`의 `Jua`와 `className`, 구글에 가는 요청 0개, 대신 쓰는 글꼴(`Jua Fallback`)의 폭, `layout.tsx`의 `body`에 사이트 전체 글꼴 |
| 4 · 환경 변수 | 17~21 | `.env.local`과 `process.env`, 친구 컴퓨터에서는 값만 바꾸기, `'use client'`에서는 `undefined`, `NEXT_PUBLIC_`이 JS 파일에 박히는 것, `.gitignore`의 `.env*` |
| 5 · HTML과 CSS 3강, 7강, Next.js 6강과 비교 | 22 | 앞에서 배운 방법과 오늘 방법을 한 표로 |
| 6 · 오류와 함정 | 23~27 | `width` 빠짐, 글꼴 `weight` 빠짐, `localhost` 사진, `.env.local`이 없을 때, 서버 전용 값을 `'use client'`에서 그린 Hydration 오류 |
| 7 · 실제 상황 | 28~30 | 메뉴 카드마다 사진 붙이기, 상세 page 큰 사진의 `preload`, `.env.example`로 친구에게 알려 주기 |
| 정리 | 31~33 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```tsx
// app/page.tsx
import Image from "next/image";
import { Jua } from "next/font/google";

const jua = Jua({
  weight: "400",
  subsets: ["latin"],
});

export default function Home() {
  return (
    <main className="p-10">
      <h1 className={`text-4xl font-bold text-amber-900 ${jua.className}`}>
        우리 카페
      </h1>
      <Image
        src="/images/mocha.jpg"
        alt="오늘의 추천 모카"
        width={480}
        height={360}
        className="mt-6 rounded-xl"
      />
    </main>
  );
}
```

- `Image`는 `width`와 `height`로 사진 칸을 먼저 비워 두고, 사진이 오면 그 칸에 채워요. 글자가 밀리지 않아요.
- 브라우저는 원본(`public/images/mocha.jpg`, 2,095,056 B) 대신 Next 서버가 줄인 `/_next/image?url=…&w=1080&q=75`(WebP, 6,252 B)를 받아요.
- 화면 아래쪽 사진은 가까이 와야 받아요(`loading="lazy"`). 맨 위 큰 사진에만 `preload`를 붙여요. Next.js 16에서 `priority`가 `preload`로 바뀌었어요.
- `next/font`는 글꼴 파일을 빌드할 때 받아 두고 우리 서버(`/_next/static/media/`)에서 줘요. 손님 브라우저는 구글에 묻지 않아요.
- Jua는 굵기가 400 하나뿐이라 `weight`를 꼭 적어요. Noto Sans KR 같은 가변 글꼴은 빼도 돼요.

```ts
// next.config.ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "raw.githubusercontent.com",
        pathname: "/woogi-kang/**",
      },
    ],
  },
};

export default nextConfig;
```

- 다른 사이트 사진은 허락한 곳만 Next 서버가 대신 받아 줄여요. `next.config.ts`를 고치면 개발 서버가 스스로 다시 켜져요.
- 맨 아래 `images` 칸만 더한 거예요. create-next-app이 적어 둔 줄은 지우지 않아요. `cacheComponents`를 지우면 7강의 `"use cache"` 때문에 build가 멈추고, `turbopack` 칸을 지우면 Tailwind 스타일이 사라져요.

```bash
# .env.local (프로젝트 맨 위 폴더, git에 안 올라가요)
MENU_API_URL=http://localhost:8000
NEXT_PUBLIC_SHOP_PHONE=02-123-4567
```

```ts
// data/menus.ts
const res = await fetch(`${process.env.MENU_API_URL}/api/menus.json`);
```

- `NEXT_PUBLIC_`이 없는 값은 브라우저 JS 파일에 들어가지 않아요. 그래서 `'use client'` 컴포넌트가 브라우저에서 읽으면 `undefined`예요.
- `NEXT_PUBLIC_`이 붙은 값은 빌드할 때 브라우저 JS 파일에 글자 그대로 들어가요. 공개해도 되는 값에만 붙여요.
- create-next-app이 만든 `.gitignore`의 `.env*` 줄 때문에 `.env.local`은 GitHub에 올라가지 않아요.

### `NEXT_PUBLIC_`만 안 붙이면 비밀 키는 안전할까요?

아니에요. 안 붙이면 값이 JS 파일에 박히지 않을 뿐이에요. 서버가 읽은 값을 화면 쪽으로 넘기면 손님이 받는 HTML에 그대로 들어가고, 소스 보기(`Ctrl+U`)로 누구나 볼 수 있어요. 가짜 키 `demo-secret-123`을 넣고 `npm run build`와 `npm start`로 띄워 확인한 결과예요(Next.js 16.5.1).

| 비밀 키를 쓴 곳 | JS 파일 | 손님이 받는 HTML |
| --- | --- | --- |
| 서버 컴포넌트가 화면에 그려요 | 없어요 | 들어 있어요 |
| `'use client'` 컴포넌트가 화면에 그려요 | 없어요 | 들어 있어요. 첫 HTML은 서버가 그려요 |
| `'use client'` 컴포넌트에 props로 넘기고 그리지는 않아요 | 없어요 | 들어 있어요. 화면에는 안 보여요 |
| 서버에서 `fetch`할 때만 쓰고 결과만 넘겨요 | 없어요 | 없어요 |

비밀 키는 마지막 줄처럼만 써요. Next.js 공식 문서도 클라이언트 컴포넌트에 넘기기 전에 필요한 값만 남기라고 해요([데이터 보안](https://nextjs.org/docs/app/guides/data-security), 확인일 2026-12-22).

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

1. `public/images/mocha.jpg`에 사진 한 장을 두고, `app/page.tsx`에 HTML과 CSS 3강처럼 `<img src="/images/mocha.jpg" width="480" />`를 넣어요. F12 Network 탭에서 크기를 봐요.
2. `img`를 `import Image from "next/image";`의 `Image`로 바꾸고 `height={360}`을 더해요. Network 탭에서 `/_next/image` 요청의 종류(webp)와 크기를 원본과 비교해요.
3. Elements 탭에서 `img`를 골라 `loading="lazy"`와 `srcset`을 찾아봐요.
4. 다른 사이트의 사진을 넣어 봐요. `app/about/page.tsx`에 HTML과 CSS 3강에서 그린 라떼 그림을 GitHub 주소로 더해요. 앞의 두 덩이는 맨 위 import 줄 옆에, `<Image>`는 소개 문단 아래에 넣어요.

```tsx
import Image from "next/image";

const LATTE =
  "https://raw.githubusercontent.com/woogi-kang/fullstack-ax-ai-engineer/main/56-html-links-images/example/cafe-site/images/latte.png";

<Image
  src={LATTE}
  alt="우리 카페 라떼"
  width={480}
  height={360}
  className="mt-6 rounded-xl"
/>
```

   `http://localhost:3000/about`을 열면 `hostname "raw.githubusercontent.com" is not configured` 오류가 떠요. 위 핵심 개념처럼 `next.config.ts`에 `images` 칸을 더하고 저장해요. 개발 서버가 스스로 다시 켜지고 그림이 보여요.

5. `app/page.tsx`에 `import { Jua } from "next/font/google";`를 넣고 제목 `className`에 `${jua.className}`을 더해요. Network 탭에서 `fonts.googleapis.com` 요청이 없는지 봐요.
6. `app/layout.tsx`의 `Geist`를 `Noto_Sans_KR`로 바꾸고 `body`의 `className`에 `notoSansKr.className`을 더해요. 8강의 `metadata`는 그대로 둬요.
7. `next-cafe` 맨 위 폴더에 `.env.local`을 만들고 `MENU_API_URL=http://localhost:8000`을 적어요. `data/menus.ts`와 `components/Notice.tsx`의 주소 앞부분을 `${process.env.MENU_API_URL}`로 바꾸고 `npm run dev`를 다시 켜요.
8. 파이썬 서버를 `uv run python -m http.server 8001`로 다시 켜고, `.env.local`의 8000만 8001로 바꿔요. `npm run dev`도 `Ctrl+C`로 껐다 켜고 `/menu`를 열어요. 8001번 터미널에 요청 두 줄이 찍히면 바뀐 거예요. 새로고침만 하면 7강의 `use cache`가 저장한 메뉴가 나와서 요청이 안 가요. 확인하면 8000으로 되돌리고 두 서버를 다시 켜요.
9. 전화번호를 보여 주는 `components/CallButton.tsx`(`'use client'`)를 만들고 `app/page.tsx`의 `</main>` 바로 위에 `<CallButton />`을 넣어요(맨 위 `import CallButton from "@/components/CallButton";`). 처음에는 아래 코드의 이름을 `SHOP_PHONE`으로 적고, `.env.local`에도 `SHOP_PHONE=02-123-4567`을 적어요. 버튼을 누르면 번호 자리가 비어 있어요. 두 곳의 이름을 `NEXT_PUBLIC_SHOP_PHONE`으로 바꾸고 `npm run dev`를 다시 켜면 번호가 보여요.

```tsx
// components/CallButton.tsx
"use client";

import { useState } from "react";

export default function CallButton() {
  const [open, setOpen] = useState(false);

  return (
    <div className="mt-6">
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => setOpen(true)}
      >
        전화번호 보기
      </button>
      {open && (
        <p className="mt-2 text-xl text-amber-900">
          전화: {process.env.NEXT_PUBLIC_SHOP_PHONE}
        </p>
      )}
    </div>
  );
}
```

10. 아래 명령으로 `.env.local`이 git에서 무시되는지 확인해요.

```bash
git check-ignore -v .env.local
```

```
.gitignore:34:.env*	.env.local
```

11. `.env.example`을 만들어 두 이름과 예시 값을 적고, `.gitignore`의 `.env*` 아래에 `!.env.example`을 더해요.

```bash
git status --short .env*
```

```
?? .env.example
```

12. 메뉴 카드에 사진을 붙여요. `public/images`에 사진 네 장을 두고 이름을 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`로 지어요. 사진이 한 장뿐이면 복사해서 이름만 바꿔도 돼요. 그다음 이 순서로 고쳐요. 데이터를 먼저 고쳐야 카드가 받을 주소가 있어요.

   1. `~/cafe-server/api/menus.json`의 메뉴마다 `image` 칸을 더해요. 아메리카노라면 `"image": "/images/americano.jpg"`예요.
   2. `data/menus.ts`의 `Menu` 타입에 `image: string;`을 더해요.
   3. `components/MenuCard.tsx` 맨 위에 `import Image from "next/image";`를 더하고, props로 `image`를 받아 제목 위에 `Image`를 그려요. `width={448}`, `height={336}`이에요.
   4. `app/menu/page.tsx`의 `<MenuCard`에 `image={m.image}`를 넘겨요.

   `/menu`에 사진이 안 나오고 `An empty string ("") was passed to the src attribute.` 오류가 뜨면 옛 메모에 `image`가 없는 거예요. `http://localhost:3000/api/revalidate/menus`를 연 뒤 새로고침해요.

13. 메뉴 상세의 큰 사진은 먼저 받게 해요. `app/menu/[id]/page.tsx`에도 같은 `import` 줄을 더하고, `<main className="p-10">` 바로 아래에 홈과 같은 크기의 `Image`를 넣어요. `src={menu.image}`, `alt={menu.name}`으로 적고 `preload`를 한 줄 더해요.

   `/menu/3`의 소스 보기에서 `<link rel="preload" as="image"`를 찾아봐요. `preload`를 지우고 새로고침하면 이 줄이 없어지고 `img`에 `loading="lazy"`가 붙어요. 확인했으면 `preload`를 되돌려요.

실습을 마친 전체 코드는 [10강의 시작 파일](../103-next-deploy/start/)에 있어요. 사진은 들어 있지 않아요.

### 가짜 키로 소스 보기

화면에 안 보이는 키가 HTML에 들어가는 것을 직접 확인해요. 진짜 키는 쓰지 않아요.

1. `.env.local` 맨 아래에 `PAY_API_KEY=demo-secret-123`을 더해요.
2. 아래 두 파일을 만들어요. 키는 props로 넘기기만 하고 화면에는 그리지 않아요.

```tsx
// components/PayButton.tsx
"use client";

export default function PayButton({ apiKey }: { apiKey?: string }) {
  return (
    <button
      className="mt-6 rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
      onClick={() => alert(apiKey ? "결제할 수 있어요" : "준비 중이에요")}
    >
      결제하기
    </button>
  );
}
```

```tsx
// app/key-test/page.tsx
import PayButton from "@/components/PayButton";

export default function KeyTestPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">키 확인</h1>
      <PayButton apiKey={process.env.PAY_API_KEY} />
    </main>
  );
}
```

3. `http://localhost:3000/key-test`를 열어요. 화면에는 제목과 버튼만 보여요. `Ctrl+U`(Mac `Cmd+Option+U`)로 소스를 열고 `demo-secret-123`을 찾아봐요. 터미널에서는 이렇게 찾아요.

```bash
curl -s http://localhost:3000/key-test | grep -o "demo-secret-123"
```

```
demo-secret-123
```

4. 키 대신 키가 있는지만 넘기게 네 곳을 고쳐요.

| 파일 | 지금 | 이렇게 고쳐요 |
| --- | --- | --- |
| `page.tsx` | `return (` 바로 위 | `const ready = process.env.PAY_API_KEY !== undefined;`를 더해요 |
| `page.tsx` | `apiKey={process.env.PAY_API_KEY}` | `ready={ready}` |
| `PayButton.tsx` | `{ apiKey }: { apiKey?: string }` | `{ ready }: { ready: boolean }` |
| `PayButton.tsx` | `alert(apiKey ? …)` | `alert(ready ? …)` |

5. 다시 세어 보면 0이에요. 버튼에는 `true`만 갔어요.

```bash
curl -s http://localhost:3000/key-test | grep -c "demo-secret-123"
```

```
0
```

6. 확인했으면 `app/key-test` 폴더, `components/PayButton.tsx`, `.env.local`의 `PAY_API_KEY` 줄을 지워요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `import Image from "next/image";` | 사진 부품을 불러와요 |
| `<Image src="/images/a.jpg" alt="…" width={480} height={360} />` | 칸 크기를 정해 사진을 넣어요 |
| `preload` | 맨 위 큰 사진을 먼저 받아요 |
| `images: { remotePatterns: [...] }` | `next.config.ts`에서 다른 사이트 사진을 허락해요 |
| `import { Jua } from "next/font/google";` | 구글 글꼴을 빌드할 때 받아 와요 |
| `const jua = Jua({ weight: "400", subsets: ["latin"] });` | 글꼴을 준비해요 |
| `className={jua.className}` | 글꼴을 입혀요 |
| `process.env.MENU_API_URL` | `.env.local`의 값을 서버에서 읽어요 |
| `process.env.NEXT_PUBLIC_SHOP_PHONE` | 브라우저에서도 읽는 공개 값이에요 |
| `git check-ignore -v .env.local` | 어느 줄 때문에 무시되는지 봐요 |
| `cp .env.example .env.local` | 친구 컴퓨터에서 `.env.local`을 만들어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Image with src "/images/mocha.jpg" is missing required "width" property.` | `Image`에 칸 크기가 없어요 | `width`와 `height`를 적어요 |
| `hostname "raw.githubusercontent.com" is not configured under images in your next.config.js` | 다른 사이트 사진을 허락하지 않았어요 | `next.config.ts`의 `remotePatterns`에 적어요 |
| `To use "use cache", please enable the feature flag cacheComponents in your Next.js config.` | `next.config.ts`를 통째로 바꿔서 `cacheComponents: true`가 없어졌어요 | 위의 전체 파일처럼 있던 줄을 되돌리고 `images` 칸만 더해요 |
| `Parsing CSS source code failed` 경고가 나오고 화면에 색과 여백이 없어요 | `next.config.ts`의 `turbopack` 칸이 없어졌어요 | `turbopack` 칸을 되돌려요 |
| `upstream image http://localhost:8000/images/mocha.jpg hostname resolved to private IP ["127.0.0.1"]` | 내 컴퓨터 주소 사진은 기본으로 막혀요 | 사진은 `public/images`에 두고 `/images/`로 불러요 |
| `Missing weight for Jua. Available weights: 400` | 고정 굵기 글꼴에 `weight`가 없어요 | `weight: "400"`을 적어요 |
| `Failed to parse URL from undefined/api/menus.json` | `.env.local`이 없거나 이름 철자가 달라요 | 파일과 철자를 확인하고 `npm run dev`를 다시 켜요 |
| 브라우저 Console에 `undefined` | `'use client'`에서 `NEXT_PUBLIC_`이 없는 값을 읽었어요 | 공개해도 되는 값이면 `NEXT_PUBLIC_`을 붙여요 |
| `Hydration failed because the server rendered HTML didn't match the client.` | 서버 전용 값을 `'use client'` 화면에 그렸어요. 첫 HTML에는 이미 값이 들어 있어요 | 공개해도 되는 값이면 `NEXT_PUBLIC_`을 붙여요. 비밀 키면 화면에 그리는 코드를 지워요 |
| 소스 보기에 비밀 키가 보여요 | 키를 화면에 그렸거나 `'use client'` 컴포넌트에 props로 넘겼어요 | 서버에서 `fetch`할 때만 쓰고 결과만 넘겨요. 이미 배포했다면 그 키를 버리고 새로 받아요 |
| `Image with src … was detected as the Largest Contentful Paint (LCP).` | 맨 위 큰 사진이 `lazy`예요 | 그 사진에 `preload`를 붙여요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/              7강의 끝 모양 (이 덱의 시작 파일)
  make_images.py      메뉴 사진 4장(4032×3024 JPEG, 약 2MB)을 그려요
  pages.py            start/에서 출발해 단계마다 next-cafe 파일을 만들어요 (tools/pages/)
  slow_server.py      답을 늦게 돌려주는 연습용 파이썬 서버 (밀리는 화면 찍기용)
  demo.js             파이썬 서버와 Next 개발 서버, Chromium으로 단계마다 화면, Network, Console, 터미널, 글꼴 폭을 찍어 tools/out/에 저장해요
  layout_with_101.tsx 8강의 metadata와 합친 layout.tsx (16쪽에 보여 줘요)
  base.py             편집기, 브라우저, 터미널 그림
  gen.py              장 생성 (slides.py, slides2.py를 차례로 실행)
next-assets-env-slides.html   배포용 HTML
next-assets-env-slides.pdf    슬라이드 PDF
```

- 화면, Network 크기, Console, 터미널, 오류 화면은 `demo.js`가 실제로 실행한 값이에요. Next.js 16.5.1(create-next-app 16.5.1의 권장 설정, Turbopack), React 19.3.1, TypeScript 5.9.3, Tailwind CSS 4.3.3, Prettier 3.8.1, Python 3.13, Node.js v26.14.0, 리눅스의 Chromium을 썼어요. 글꼴이 수강생 화면과 다를 수 있어요.
- 메뉴 사진은 실제 사진이 아니라 `make_images.py`로 그린 그림이에요. 휴대폰 사진처럼 2MB가 되도록 작은 알갱이를 넣었어요.
- 밀리는 화면(0.9초, 4초)은 `slow_server.py`로 답을 늦게 보내서 찍었어요. CLS(0.021과 0)는 같은 화면에서 브라우저의 `layout-shift` 값을 더한 거예요.
- 글꼴 폭(154px, 153px, 126px)은 같은 page에서 제목의 `font-family`만 바꿔 가며 잰 값이에요.
- 16쪽의 `layout.tsx`는 8강의 끝 모양(`metadataBase`, title template, description, `data/site.ts`)과 합친 파일이에요. 합친 파일은 `tsc --noEmit`과 Prettier로 확인했어요. 화면은 8강을 합치기 전에 찍었고, 탭 제목 말고는 같아요.
- `priority`가 `preload`로 바뀐 것, `remotePatterns`, `dangerouslyAllowLocalIP`, `NEXT_PUBLIC_`이 빌드할 때 바뀌어 들어가는 것은 Next.js 16.5.1 공식 문서(`node_modules/next/dist/docs`와 nextjs.org/docs)로 확인했어요.
- 이 덱은 6강의 `getMenus`와 `Notice`, 7강의 캐시 설정을 이어 써요. 앞 덱의 코드가 바뀌면 `tools/start/`를 다시 복사하고 `pages.py`와 `demo.js`를 다시 돌려요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides next-assets-env-slides.html
node ../tools/export.js slides next-assets-env-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 8강 · 메타데이터와 SEO](../101-next-metadata) · [커리큘럼](../README.md) · [다음: Next.js 10강 · 빌드와 배포 →](../103-next-deploy)

<!-- /curriculum:nav -->
