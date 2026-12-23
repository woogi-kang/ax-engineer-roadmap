# Next.js 7강 · 캐싱과 재검증

> 6강에서는 page가 열릴 때마다 Next 서버가 파이썬 서버에 메뉴를 물었어요. 파이썬 서버가 3초 걸리면 손님마다 3초를 기다려요. 메뉴는 하루에 몇 번밖에 안 바뀌는데도요. 이번에는 받은 메뉴를 Next 서버에 적어 두는 `"use cache"`를 붙이고, `cacheLife`로 얼마 동안 쓸지 정하고, 메뉴가 바뀌었을 때만 `revalidateTag`로 버려서 새로 받아요. 실습은 6강까지 만든 `~/next-cafe`와 `~/cafe-server`를 같이 켜고 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/100-next-cache/next-cache-slides.html) · [PDF 받기](https://axroadmap.com/decks/100-next-cache/next-cache-slides.pdf) | [Next.js 6강 · 서버에서 데이터 가져오기](../99-next-fetch) | [Next.js 8강 · 메타데이터와 SEO](../101-next-metadata) |

<!-- /curriculum:top -->

## 학습 목표

- 캐시(적어 둔 메모)가 왜 빠르고, 대신 어떤 값이 옛 값으로 남을 수 있는지 설명할 수 있어요.
- 함수와 async 서버 컴포넌트의 맨 첫 줄에 `"use cache";`를 붙일 수 있어요.
- `cacheLife("hours")`처럼 이름으로 메모를 쓸 기간을 정하고, 기간이 지나면 옛 값을 먼저 주고 뒤에서 새로 받는다는 것을 알아요.
- `cacheTag`로 메모에 태그를 달고, Route Handler에서 `revalidateTag`로 그 태그의 메모를 버릴 수 있어요.
- `revalidateTag`의 두 번째 칸 `"max"`와 `{ expire: 0 }`의 차이를 알고 고를 수 있어요.
- `revalidatePath`와 `revalidateTag`가 버리는 범위의 차이를 알아요.
- 캐시를 붙일 데이터와 붙이지 않을 데이터를 나눌 수 있어요.

## 시작하기 전에

- 6강의 끝 모양을 써요. `~/next-cafe`(Next.js 16.5.1, 2강에서 "Yes, use recommended defaults"로 만들어서 `next.config.ts`에 `cacheComponents: true`가 있어요)의 `data/menus.ts`에 진짜 `fetch`를 하는 `getMenus`, `app/menu`(page, `loading.tsx`, `error.tsx`, `[id]`), 5강의 `Notice`와 `MenuCard`, 6강의 `app/api/menus/route.ts`와 `/kiosk`가 있어요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요.
- React 13강의 `~/cafe-server/api/menus.json`과 파이썬 서버(`uv run python -m http.server 8000`)를 다시 켜요. 공지는 `~/cafe-server/api/notice.json`(`{ "text": "..." }`)을 새로 만들어 받아요.
- 앞 강의에서 아메리카노 값을 바꿨거나 딸기라떼를 더해 두었다면 `menus.json`을 아래 네 줄로 맞춰요. 실습의 가격이 이 값에서 시작해요. `category` 칸은 남겨 둬도 돼요.

```json
[
  { "id": 1, "name": "아메리카노", "price": 4500, "soldOut": false },
  { "id": 2, "name": "라떼", "price": 5000, "soldOut": true },
  { "id": 3, "name": "모카", "price": 5500, "soldOut": false },
  { "id": 4, "name": "녹차", "price": 4800, "soldOut": false }
]
```

- 6강의 `await fetch`와 Route Handler, 5강의 서버 컴포넌트, React 12강의 `localStorage`를 배운 것으로 써요.
- 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 다루지 않아요: `"use cache: private"`와 `"use cache: remote"`, `cacheLife`에 숫자를 직접 적기, `updateTag`와 Server Actions, `refresh()`, 버리는 주소를 비밀 값으로 지키기, 여러 서버에 나눠 둔 캐시, 배포(10강).

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~4 | 6강 방식으로 손님 세 명이 모두 3초씩 기다리고 파이썬 서버에 세 번 묻는 장면, 처음 받은 메뉴를 Next 서버에 적어 두는 큰 그림 |
| 2 · 가장 작은 예제 | 5~8 | `getMenus` 맨 첫 줄에 `"use cache";`, 손님 2와 3은 0.2초, 터미널의 회색 `Cache` 표시, 가격을 바꿔도 옛 가격이 남는 장면 |
| 3 · 하나씩 보기 | 9~15 | 함수와 컴포넌트에 붙이기, `cacheLife` 이름 표, 1분 기다려 보기, `cacheTag`와 `revalidateTag`, `"max"`와 `{ expire: 0 }`, `revalidatePath`, 캐시를 안 쓰는 데이터 |
| 4 · 6강, React 12강과 비교 | 16~17 | 6강의 그냥 `fetch`, `"use cache"`, 태그까지 단 모양 비교, React 12강의 `localStorage`와 비교 |
| 5 · 오류와 함정 | 18~22 | `"use cache"` 없는 `cacheLife`, 다른 줄 아래의 `"use cache"`, 다른 태그 이름과 빠진 두 번째 칸, page 안의 `revalidateTag`, 개발자 도구의 Disable cache |
| 6 · 실제 상황 | 23~25 | 모카 품절을 주소 하나로 세 화면에 알리기, 공지는 하루 동안 적어 두고 고치면 `"max"`, 우리 카페 캐시 지도와 `npm run build` 결과 |
| 정리 | 26~28 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```ts
// data/menus.ts
import { cacheLife, cacheTag } from "next/cache";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("파이썬 서버에 메뉴를 물어요");
  const res = await fetch("http://localhost:8000/api/menus.json");
  if (!res.ok) {
    throw new Error(`메뉴 서버 응답 오류: ${res.status}`);
  }
  return res.json();
}
```

- `"use cache";`는 함수 몸통 맨 첫 줄에 적어요. 그 함수가 돌려준 값을 Next 서버가 적어 두고, 다음 손님에게는 파이썬 서버에 묻지 않고 바로 줘요. 실제로 재 보니 손님 1은 3.2초, 손님 2는 0.2초, 손님 3은 0.1초였어요.
- `async` 함수와 `async` 서버 컴포넌트에만 붙여요. 파일 맨 위에 적으면 그 파일이 내보내는 함수 모두에 붙인 것과 같아요.
- `cacheLife("hours")`는 메모를 쓸 기간이에요. 새로 받기 시작(1시간)이 지나면 옛 값을 먼저 주고 뒤에서 새로 받고, 다 버리기(1일)까지 아무도 안 오면 버려요. 안 적으면 15분짜리 기본값이 쓰여요.
- `cacheTag("menus")`로 메모에 태그를 달면, 메뉴가 바뀐 순간에 그 태그만 골라 버릴 수 있어요.
- 개발 서버 터미널에서 회색 `Cache` 표시가 붙은 줄은 적어 둔 메모를 꺼냈다는 뜻이에요. 파이썬 서버 터미널의 요청 줄로 실제로 물었는지 확인해요.

```ts
// app/api/revalidate/menus/route.ts
import { revalidateTag } from "next/cache";

export async function GET() {
  revalidateTag("menus", { expire: 0 });
  return Response.json({ revalidated: true });
}
```

- `revalidateTag`는 Route Handler(`route.ts`)나 Server Action에서만 불러요. page 안에서 부르면 Runtime Error가 나요.
- 두 번째 칸 `"max"`는 메모에 옛 값 표시만 해요. 다음 손님은 옛 값을 바로 받고, 그 뒤에 새로 받아요. 공식 문서가 권하는 기본이에요.
- `{ expire: 0 }`은 메모를 바로 버려요. 다음 손님은 파이썬 서버의 새 값을 기다려서 받아요. 품절과 가격처럼 다음 손님부터 바로 새 값이어야 할 때 써요.
- 둘 다 Next 서버의 메모만 버려요. 이미 메뉴를 열어 둔 손님의 브라우저는 받은 화면을 따로 들고 있어요. 그 손님은 새로고침하거나, 5분이 지난 뒤 링크로 다시 들어와야 새 값을 봐요. 실습의 "열어 둔 화면은 언제 바뀔까요?"에서 확인해요.
- `revalidatePath("/menu")`는 그 주소에서 쓴 메모를 모두 버려요. 메뉴처럼 여러 페이지가 같이 쓰는 데이터는 태그로 버리는 편이 정확해요.
- 버리는 주소는 로그인도 비밀 값도 확인하지 않아요. 주소만 알면 누구나 부를 수 있어요. 메뉴가 바뀌거나 새어 나가지는 않지만, 부를 때마다 메모가 버려져 다음 손님이 다시 기다리고 파이썬 서버에 요청이 하나 더 가요. 내 컴퓨터에서 연습할 때는 괜찮아요. 인터넷에 올려 손님을 받기 전에는 이 주소를 지우거나, 비밀 값을 확인한 요청만 받게 고쳐요.

| 데이터 | 이렇게 해요 |
| --- | --- |
| 메뉴, 공지 (하루에 몇 번 바뀌고 모두 같음) | `"use cache"` + 태그로 버리기 |
| 주문 대기 번호 (몇 초마다 바뀜) | 적지 않고 6강처럼 매번 `fetch` |
| 장바구니 (손님마다 다름) | 브라우저에 (React 9강 state, React 12강 `localStorage`) |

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

1. `data/menus.ts`의 `getMenus` 맨 첫 줄에 `"use cache";`를 더하고 저장해요.
2. `http://localhost:3000/menu`를 새로고침하며 두 터미널을 봐요. 파이썬 서버에는 처음 한 번만 요청 줄이 찍히고, 개발 서버에는 회색 `Cache` 표시가 붙은 줄이 찍혀요.
3. `~/cafe-server/api/menus.json`의 아메리카노 값을 4300으로 바꾸고 새로고침해요. 메모가 남아 있어서 4500원 그대로예요.
4. `import { cacheLife, cacheTag } from "next/cache";`를 더하고 `"use cache";` 아래에 `cacheLife("hours");`와 `cacheTag("menus");`를 적어요. 저장하고 새로고침하면 4300원이 보여요. 메모를 버린 적이 없는데도요. 개발 서버는 코드를 고쳐 저장하면 메모를 새로 만들어요.
5. `app/api/revalidate/menus/route.ts`를 위 코드대로 만들고 `/menu`를 한 번 열어요. 코드를 다 고쳤으니 이제부터 바뀌는 값은 버리는 주소 때문이에요. 아메리카노 값을 4700으로 바꾸고 새로고침하면 4300원 그대로예요.
6. `http://localhost:3000/api/revalidate/menus`를 열어요. `{"revalidated":true}`가 나오면 `/menu`를 새로고침해요. 4700원이 보이고 파이썬 서버에 새 요청 줄이 하나 생겨요.

```
127.0.0.1 - - [14/Dec/2026 13:39:28] "GET /api/menus.json HTTP/1.1" 200 -
```

7. `~/cafe-server/api/notice.json`을 만들고 5강의 `Notice`를 아래처럼 바꿔요. `app/api/revalidate/notice/route.ts`는 메뉴의 `route.ts`를 복사해 `revalidateTag("notice", "max");`로 고쳐요.

```json
{ "text": "이번 주는 모카 원두를 바꿨어요." }
```

```tsx
// components/Notice.tsx
import { cacheLife, cacheTag } from "next/cache";

export default async function Notice() {
  "use cache";
  cacheLife("days");
  cacheTag("notice");
  console.log("파이썬 서버에 공지를 물어요");
  const res = await fetch("http://localhost:8000/api/notice.json");
  const notice: { text: string } = await res.json();

  return (
    <p className="mt-4 rounded-xl bg-amber-100 p-4 text-amber-900">
      {notice.text}
    </p>
  );
}
```

8. `/menu`를 한 번 연 다음 공지 글을 고치고 `http://localhost:3000/api/revalidate/notice`를 열어요. 두 번 새로고침하면 첫 번째는 옛 공지, 두 번째는 새 공지예요.

### `"max"`와 `{ expire: 0 }` 비교하기

개발 서버를 켜 둔 채 메뉴의 `route.ts` 두 번째 칸만 바꿔 가며 같은 순서로 해 봐요. 먼저 아메리카노를 4500으로 되돌리고 버리는 주소를 열어요. 그다음 두 번째 칸을 `"max"`로 고치고 `/menu`를 한 번 연 뒤 표의 가운데 칸을 따라 해요. 끝나면 `{ expire: 0 }`으로 고치고 `/menu`를 한 번 연 뒤 오른쪽 칸을 따라 해요. 한 줄씩 하기 전에 손님이 얼마를 볼지 먼저 맞혀 봐요.

| 순서 | `"max"` | `{ expire: 0 }` |
| --- | --- | --- |
| 1. 처음 가격 | 4500원 | 4300원 |
| 2. `menus.json`을 고치고 새로고침 | 4300으로 고쳐도 4500원 | 4700으로 고쳐도 4300원 |
| 3. 버리는 주소 열기 | 옛 값 표시만 해요. 파이썬 서버에는 묻지 않아요 | 메모를 버려요. 파이썬 서버에는 묻지 않아요 |
| 4. 다음 손님(새로고침) | 4500원을 바로 받아요. 그 뒤에 요청 줄이 하나 생겨요 | 요청 줄이 하나 생기고 4700원을 받아요 |
| 5. 그다음 손님(한 번 더) | 4300원 | 4700원 |

주소를 여는 것만으로는 파이썬 서버에 새 요청이 가지 않아요. 두 방식 모두 다음 손님이 와야 물어요. 다른 점은 그 손님을 기다리게 하느냐예요. 다 해 봤으면 `route.ts`는 `{ expire: 0 }`으로, 아메리카노는 4500으로 되돌리고 버리는 주소를 한 번 열어요.

### 열어 둔 화면은 언제 바뀔까요?

개발 서버에서는 링크로 들어가도 바로 새 값이라 차이가 안 보여요. `npm run dev`를 끄고 손님용으로 띄워요.

```bash
npm run build
npm start
```

build 끝의 Route 표에서 `/menu` 줄에 `1h`와 `1d`가 붙은 것도 봐요. 그다음 이 순서로 해요.

1. 탭 하나에서 `/menu`를 열고 화면 위쪽의 홈을 눌러요. 아메리카노는 4500원이었어요.
2. `menus.json`의 아메리카노 값을 4300으로 바꾸고, 새 탭에서 `http://localhost:3000/api/revalidate/menus`를 열어요.
3. 새 탭에서 `/menu`를 열면 4300원이에요.
4. 처음 탭으로 돌아와 화면 위쪽의 메뉴를 눌러요. 아직 4500원이에요. 새로고침하면 4300원으로 바뀌어요.

처음 탭은 1번에서 받은 화면을 브라우저가 들고 있었어요. `"max"`든 `{ expire: 0 }`이든 이 화면까지 지우지는 못해요. 들고 있는 시간은 `cacheLife`의 `stale` 값이고 `hours`는 5분이에요([cacheLife](https://nextjs.org/docs/app/api-reference/functions/cacheLife), [revalidateTag](https://nextjs.org/docs/app/api-reference/functions/revalidateTag), 확인일 2026-12-23). 품절된 메뉴를 주문하지 못하게 막는 일은 화면에 맡기지 말고, 주문을 받는 서버에서 한 번 더 확인해요.

다 봤으면 `npm start`를 끄고, 아메리카노를 4500으로 되돌린 다음 `npm run dev`를 다시 켜요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `"use cache";` | 함수나 async 서버 컴포넌트가 돌려준 값을 Next 서버에 적어 둬요 |
| `import { cacheLife, cacheTag } from "next/cache";` | 기간과 태그를 정하는 함수를 불러와요 |
| `cacheLife("hours");` | 메모를 쓸 기간을 이름으로 정해요(seconds, minutes, hours, days, weeks, max) |
| `cacheTag("menus");` | 메모에 태그를 달아요 |
| `revalidateTag("menus", "max");` | 그 태그의 메모에 옛 값 표시를 해요(다음 손님은 옛 값, 그 뒤 새 값) |
| `revalidateTag("menus", { expire: 0 });` | 그 태그의 메모를 바로 버려요 |
| `revalidatePath("/menu");` | 그 주소에서 쓴 메모를 모두 버려요 |
| `npm run build` | Route 표에서 캐시 기간(Revalidate, Expire)을 확인해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 가격을 바꿨는데 옛 가격이 보여요 | 메모가 아직 남아 있어요 | 버리는 주소를 열어 `revalidateTag`로 버려요 |
| 메모를 버렸는데 링크로 들어가면 옛 가격이에요(`npm start`) | 열어 둔 화면을 브라우저가 들고 있어요 | 새로고침해요. 5분이 지난 뒤에는 링크로 들어가도 새 값이에요 |
| 버리는 주소를 안 열었는데 새 가격이에요 | 개발 서버가 코드를 저장할 때 메모를 새로 만들었어요 | `/menu`를 한 번 연 다음 가격을 바꿔 봐요 |
| `cacheLife() can only be called inside a "use cache" or "use cache: private" function.` | `"use cache"` 없이 `cacheLife`를 적었어요 | 함수 맨 첫 줄에 `"use cache";`를 적어요 |
| `The "use cache" directive must be at the top of the function body, and cannot be wrapped in parentheses.` | 다른 줄 아래에 적어서 Prettier가 괄호로 감쌌어요 | 맨 첫 줄로 옮기고 괄호를 지워요 |
| `Route "/menu": revalidateTag("menus") can't be called during render.` | page 안에서 불렀어요 | `route.ts`(Route Handler)에서 불러요 |
| `Expected 2 arguments, but got 1.` | Next 15까지의 한 칸 모양이에요 | `"max"`나 `{ expire: 0 }`을 두 번째 칸에 적어요 |
| 가격을 안 고쳤는데 파이썬 서버에 요청이 자꾸 와요(배포한 뒤) | 누군가 버리는 주소를 부르고 있어요. 누구나 부를 수 있는 주소예요 | 배포 전에 `app/api/revalidate`를 지우거나 비밀 값을 확인한 요청만 받아요 |
| `revalidated: true`인데 그대로 | 태그 이름이 달라요 | `cacheTag`와 같은 글자로 적어요 |
| `Route /menu is rendering with server caches disabled.` | 개발자 도구의 Disable cache나 강력 새로고침 | Disable cache를 끄고 그냥 F5로 새로고침해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/           6강의 끝 모양 (이 덱의 시작 파일)
  cafe-server/     menus.json, notice.json
  pages.py         start/에서 출발해 단계마다 next-cafe의 app, components, data 파일을 만들어요 (tools/pages/)
  slow_server.py   요청마다 3초 늦게 답하는 파이썬 서버 (손님이 기다리는 시간 재기용)
  demo.js          파이썬 서버와 Next 개발 서버를 켜고 단계마다 손님 요청 시간, 화면, 두 터미널, 오류 화면, npm run build 결과를 tools/out/에 저장해요
  base.py          편집기, 브라우저, 터미널 그림 (6강 덱과 같은 도구)
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
next-cache-slides.html   배포용 HTML
next-cache-slides.pdf    슬라이드 PDF
```

- 손님이 기다린 시간, 화면, 두 터미널의 줄, 오류 화면, Route 표는 `demo.js`가 실제로 실행한 값이에요. Next.js 16.5.1(create-next-app 16.5.1의 권장 설정, Cache Components 켜짐, Turbopack), React 19.3.1, TypeScript 5.9.3, Tailwind CSS 4.3.3, Prettier 3.8.1, Python 3.13, Node.js v26.14.0, 리눅스의 Chromium을 썼어요. 글꼴이 수강생 화면과 다를 수 있어요.
- 기다린 시간은 `tools/slow_server.py`가 3초 늦게 답하게 해서 쟀어요. 실행할 때마다 0.1초 안팎으로 달라요.
- 1분 기다려 보기 장은 `cacheLife("minutes")`로 실제로 70초 넘게 기다리며 잰 값이에요. 개발자 도구 칸은 그림이에요.
- `"use cache"`의 자리, `cacheLife` 이름별 기간, `revalidateTag`의 두 번째 칸과 `"max"` 권장, Route Handler와 Server Action에서만 부른다는 것은 Next.js 16.5.1 공식 문서(`node_modules/next/dist/docs`와 nextjs.org/docs)로 확인했어요.
- 1장은 "옛 가격" 장면이 아니라 "손님마다 3초 기다리기"로 시작해요. 6강에서 Next 16의 `fetch`는 저장하지 않는다고 배웠으니, 옛 가격은 캐시를 붙인 뒤에야 생겨요. 그래서 2파트 끝(8쪽)에서 보여 주고 3파트로 이어요.
- 10강이 이 덱의 끝 모양 위에 이어서 만들어요. 앞 덱의 코드가 바뀌면 `tools/pages.py`의 시작 단계를 같이 고쳐요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides next-cache-slides.html
node ../tools/export.js slides next-cache-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 6강 · 서버에서 데이터 가져오기](../99-next-fetch) · [커리큘럼](../README.md) · [다음: Next.js 8강 · 메타데이터와 SEO →](../101-next-metadata)

<!-- /curriculum:nav -->
