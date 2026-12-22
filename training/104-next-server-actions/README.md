# Next.js 11강 · 폼과 Server Action

> 지금까지 `~/next-cafe`는 메뉴를 읽기만 했어요. 이 챕터에서는 `/admin` 가게 관리 페이지에 메뉴 추가 폼을 만들고, 폼의 `action`에 주소 대신 서버에서 도는 함수(Server Action)를 넣어요. 저장한 메뉴가 바로 보이게 하는 법, JavaScript를 꺼도 폼이 되는 까닭, 누구나 부를 수 있는 POST 주소라는 것까지 curl로 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/104-next-server-actions/next-server-actions-slides.html) · [PDF 받기](https://axroadmap.com/decks/104-next-server-actions/next-server-actions-slides.pdf) | [Next.js 10강 · 빌드와 배포](../103-next-deploy) | [Next.js 12강 · 폼 결과와 오류 표시 (useActionState)](../105-next-action-state) |

<!-- /curriculum:top -->

## 학습 목표

- 파이썬 `http.server`가 POST에 `501`로 답하는 것을 보고, 메뉴를 쓰려면 쓰기를 맡을 서버가 필요하다는 것을 설명할 수 있어요.
- `"use server"`를 적은 `async` 함수를 `<form action={함수}>`에 넣어 메뉴 추가 폼을 만들 수 있어요.
- 폼 값이 `FormData`로 들어오고, `formData.get("name")`이 늘 글자나 `null`이라는 것을 알고 `Number()`로 바꿀 수 있어요.
- 저장한 뒤 `updateTag("menus")`를 빼면 파일에는 있는데 화면에는 없는 까닭을 7강의 캐시로 설명할 수 있어요.
- `updateTag`, `revalidatePath`, `refresh()`, `redirect`가 각각 무엇을 다시 그리는지 구별할 수 있어요.
- JavaScript를 끈 브라우저에서도 폼이 보내지는 것을 숨은 칸 `$ACTION_ID_...`와 curl로 확인할 수 있어요.
- Server Action은 화면 없이도 부를 수 있는 공개 POST 주소라서, 서버에서 값을 검사해야 한다는 것(12강)을 말할 수 있어요.

## 시작하기 전에

- 10강까지 만든 `~/next-cafe`를 이어서 고쳐요. `data/menus.ts`의 `getMenus()`는 `"use cache"`, `cacheLife("hours")`, `cacheTag("menus")`를 달고 파이썬 서버의 `api/menus.json`을 받아요. 공지(`components/Notice.tsx`)도 파이썬 서버에서 받아요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요. 덮어쓴 뒤 `cp .env.example .env.local`을 쳐요. 메뉴 사진은 들어 있지 않으니 `public/images`에 아무 사진이나 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`라는 이름으로 넣어요.
- React 13강의 `~/cafe-server` 파이썬 서버(`uv run python -m http.server 8000`)를 켜 둬요. 이번 챕터가 끝나도 공지는 계속 여기서 받아요.
- HTML과 CSS 5강의 `<form>`과 `action`, `method`, `name`, Docker와 데이터베이스 3강의 `curl`, 자바스크립트 7강의 JSON, 자바스크립트 12강의 `async`/`await`, 자바스크립트 7강의 `fs`, 5강의 서버 컴포넌트, 7강의 `cacheTag`와 `revalidateTag`, 8강의 `robots`, 9강의 `next/image`와 `public/images`를 배운 것으로 써요.
- 새로 넣는 메뉴는 모두 `public/images/new.jpg` 사진을 써요. 9강처럼 `public/images`에 아무 사진이나 한 장을 `new.jpg`로 두면 돼요. 슬라이드의 사진은 이 챕터의 `tools/make_images.py`로 그린 그림이에요.
- 다루지 않아요: `useActionState`와 서버에서 값 검사하기(12강), `useOptimistic`으로 먼저 보여 주기(13강), Route Handler로 쓰기 API 만들기(14강), 로그인과 권한, 데이터베이스(Supabase는 뒤의 강의), 파일 올리기, `bind`로 값 더 넘기기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 메뉴를 바꾸려면 파일을 손으로 고쳐야 하는 가게, 파이썬 서버에 POST를 보내면 `501 Unsupported method`, 폼과 Server Action과 `data/menus.json` 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | 메뉴 파일 옮기기와 `readFile`, `writeFile`, `addMenu`, `actions.ts`의 `"use server"`와 `<form action={createMenu}>`, 눌러 보면 `POST /admin 200`과 다섯째 메뉴 |
| 3 · 하나씩 보기 | 9~13 | HTML과 CSS 5강의 폼과 브라우저가 받은 폼(`method="POST"`, 숨은 칸), `"use server"`의 두 자리, `formData.get`은 글자나 `null`, `Object.fromEntries`, 메뉴는 파일에서 공지는 파이썬 서버에서 |
| 4 · 저장 뒤 화면 새로 고치기 | 14~18 | `updateTag`를 빼면 파일에만 있는 메뉴, `updateTag("menus")`와 다시 읽는 줄, 7강의 `revalidateTag`와 비교, `refresh()`와 `revalidatePath` 실험, `redirect`와 `303` |
| 5 · JavaScript를 꺼도 되는 폼 | 19~21 | `Disable JavaScript`로 눌러 보기, curl로 숨은 칸 보내기, JS를 켰을 때와 껐을 때 응답 비교 |
| 6 · 누구나 부를 수 있는 주소 | 22~23 | 다른 사이트에서 보낸 요청은 Next가 막는 것, 주소와 숨은 칸만 알면 curl로 `-4500원`과 빈 이름이 들어가는 것 |
| 7 · 비교하기 | 24~25 | HTML과 CSS 5강의 HTML 폼과 Route Handler(6강)와 Server Action, 저장 뒤 부를 함수 고르기(`updateTag`, `revalidateTag`, `revalidatePath`, `refresh()`) |
| 8 · 오류와 함정 | 26~30 | `"use server"`를 빠뜨린 `Functions cannot be passed directly to Client Components`, `async`를 뺀 `Server Actions must be async functions.`, `name`을 빠뜨린 `0원`, `redirect` 뒤의 `updateTag`, Route Handler의 `updateTag` |
| 9 · 실제 상황 | 31~33 | 가게 관리 페이지 완성과 `/menu`, `/menu/5`, `/kiosk`, build의 Route 표에 생긴 `/admin`, Vercel에서는 파일에 쓸 수 없다는 것 |
| 정리 | 34~36 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
브라우저 /admin              Next 서버                          data/menus.json
┌─────────────────┐  POST   ┌───────────────────────────┐ 쓰기 ┌──────────────┐
│ <form action=   │ ──────▶ │ createMenu(formData)      │ ───▶ │ [ ... 5번 ]  │
│   {createMenu}> │         │   "use server"            │      └──────────────┘
│ name · price    │ ◀────── │   addMenu · updateTag     │
└─────────────────┘ 새 화면 └───────────────────────────┘
                                 │ 공지는 그대로
                                 ▼
                         파이썬 서버 :8000 /api/notice.json
```

- Server Action은 Next 서버에서 도는 `async` 함수예요. 폼의 `action`에 넣으면 누를 때 브라우저가 POST를 보내고, Next가 그 함수를 불러 줘요. 브라우저는 함수 몸통 대신 번호(`$ACTION_ID_...`)만 받아요.
- 저장한 뒤 `updateTag("menus")`를 부르면 7강에서 `cacheTag("menus")`로 붙인 메모를 버리고, 같은 응답에 새로 그린 화면을 실어 보내요.

### 파이썬 서버에는 왜 쓸 수 없나요?

6강부터 메뉴는 파이썬 `http.server`가 내주는 `api/menus.json`에서 받았어요. 이 서버는 있는 파일을 내주기만 해요(Docker와 데이터베이스 3강의 웹 서버와 같아요). 새 메뉴를 POST로 보내면 `HTTP/1.0 501 Unsupported method ('POST')`라고 답해요. `501`은 "그 방법은 할 줄 몰라요"라는 뜻이에요. 그래서 메뉴 파일을 Next 서버 쪽 `~/next-cafe/data/menus.json`으로 옮기고, 읽기와 쓰기를 모두 Next 서버가 맡아요. 공지는 바꾸지 않으니 파이썬 서버에 그대로 둬요.

### 가장 작은 메뉴 추가 폼은 어떻게 생겼나요?

파일 세 개가 한 묶음이에요. 전체 코드는 실습 3~5에 있어요. `data/menus.ts`는 `fetch` 대신 `readFile`로 `data/menus.json`을 읽고, 쓰는 함수 `addMenu`가 하나 늘어요. `app/admin/actions.ts`의 `createMenu`는 폼 값을 받아 `addMenu`와 `updateTag("menus")`를 불러요. `app/admin/page.tsx`는 `<form action={createMenu}>`와 메뉴 목록을 그려요. `getMenus()`는 이름도 태그(`menus`)도 10강과 같아서 `/menu`, `/menu/[id]`, `/api/menus`는 한 줄도 안 고쳐요. `createMenu`는 `async`이고 파일 맨 위에 `"use server";`가 있어요. 이 두 가지가 Server Action의 조건이에요. 바닐라라떼, 5800을 넣고 누르면 개발 서버 터미널에 이렇게 찍혀요.

```
 GET /admin 200 in 71ms (next.js: 18ms, application-code: 53ms)
menus.json에서 메뉴를 읽어요
 Cache  menus.json에서 메뉴를 읽어요
 POST /admin 200 in 49ms (next.js: 1.4ms, application-code: 48ms)
  └─ ƒ createMenu({}) in 4ms app/admin/actions.ts
```

따로 주소를 만들지 않았는데 지금 페이지 주소로 POST가 갔어요. 회색 `Cache`가 없는 `menus.json에서 메뉴를 읽어요`는 메모를 버리고 파일을 진짜로 다시 읽은 줄이에요. 목록 맨 아래에 `바닐라라떼 5800원`이 생기고 파일 끝에 `"id": 5` 칸이 붙어요. `JSON.stringify(..., null, 2)`로 다시 써서 한 줄이던 메뉴가 칸마다 줄이 바뀌지만 내용은 같아요.

### HTML과 CSS 5강의 폼과 무엇이 달라졌나요?

소스 보기로 받은 HTML을 보면 Next가 폼에 `action=""`(지금 주소)과 `method="POST"`를 적고, 맨 앞에 숨은 칸 `<input type="hidden" name="$ACTION_ID_4054…"/>`를 넣어 보냈어요. HTML과 CSS 5강의 폼은 `method`를 안 적으면 값이 주소에 실렸어요. Server Action 폼은 늘 `POST`라서 값이 요청 안쪽에 실려요. 숨은 칸의 이름은 어느 함수를 부를지 적은 번호예요.

함수 몸통은 HTML 어디에도 없어요. `$ACTION_ID_` 뒤 숫자는 개발 서버를 다시 켜거나 build하면 바뀔 수 있어요. `"use server"`를 적는 자리는 둘이에요. 파일 맨 위에 적으면 그 파일이 내보내는 함수가 모두 Server Action이고, 서버 컴포넌트 안 `async` 함수의 몸통 맨 위에 적으면 그 함수 하나만이에요. 이 챕터는 파일 맨 위(`actions.ts`)를 써요. 12강에서 `'use client'` 폼이 같은 함수를 `import`하는데, 클라이언트 컴포넌트는 맨 위에 `"use server"`가 적힌 파일에서만 Server Action을 가져올 수 있기 때문이에요.

### formData.get은 무엇을 돌려주나요?

함수는 `FormData` 하나를 받아요. HTML과 CSS 5강에서 본 `이름=값` 짝을 담은 상자예요.

- `type="number"` 칸에 6000을 적어도 `formData.get("price")`는 글자 `"6000"`이라서 `Number(...)`로 바꿔요. 없는 이름을 물으면 `null`이에요. `String(null)`은 `"null"`, `Number(null)`은 `0`이라 이름을 잘못 적으면 이상한 메뉴가 들어가요.
- 칸이 많으면 `Object.fromEntries(formData)`로 한 번에 객체로 바꿔요. 브라우저에서 보내면 `name`, `price` 말고 숨은 칸 `$ACTION_ID_…`도 같이 들어 있어요. 공식 문서(Forms 가이드)도 `$ACTION_`으로 시작하는 칸이 섞일 수 있다고 적어 두었어요. 객체를 통째로 저장하지 말고 쓸 칸만 골라 써요. 숫자는 실행할 때마다 달라요.

### 저장했는데 왜 목록에 안 보이나요?

메뉴 목록은 세 곳에 있어요. 메뉴가 네 개일 때 바닐라라떼를 넣고, `createMenu`가 한 줄 돌 때마다 몇 개인지 셌어요.

| 차례 | 하는 일 | `menus.json` | 서버의 메모 | 브라우저 화면 |
| --- | --- | --- | --- | --- |
| 1 | 브라우저가 `POST /admin`을 보내고, `createMenu`가 이름과 가격을 꺼내요 | 4개 | 4개 | 4개 |
| 2 | `addMenu`가 파일에 써요 | 5개 | 4개 | 4개 |
| 3 | `updateTag("menus")`가 메모를 버려요 | 5개 | 없음 | 4개 |
| 4 | 서버가 파일을 다시 읽어 응답에 실을 목록을 그려요 | 5개 | 5개 | 4개 |
| 5 | 브라우저가 응답을 받아 목록을 바꿔요 | 5개 | 5개 | 5개 |

`updateTag("menus")` 줄을 지우면 3번이 없어져요. 서버는 4번에서 옛 메모 네 개로 목록을 그려요. 그래서 파일에는 5번이 들어가는데 `/admin` 목록은 녹차에서 끝나고, 새로고침해도 그대로예요. 개발 서버 터미널에도 메뉴를 읽은 줄은 ` Cache  menus.json에서 메뉴를 읽어요`뿐이에요. 7강에서 `getMenus()`에 `"use cache"`와 `cacheLife("hours")`를 달았으니 Next 서버는 처음 읽은 메뉴 네 개를 한 시간 동안 꺼내 써요. 파일이 바뀐 것은 몰라요. `updateTag("menus")`를 다시 넣으면 그 메모를 버려서 `/admin`, `/menu`, `/menu/5`, `/api/menus`가 같이 새 메뉴를 보여요.

7강의 `revalidateTag("menus", "max")`는 다음 손님에게 옛 메모를 먼저 주고 뒤에서 새로 받지만, `updateTag`는 새로 읽을 때까지 기다리고 지금 화면도 같은 응답에서 바꿔요. 그래서 방금 넣은 사람이 바로 봐야 하는 Server Action에서만 써요.

### refresh()와 revalidatePath는 무엇이 다른가요?

`createMenu` 끝 줄만 바꿔 `npm run build`, `npm start`로 띄우고, 메뉴를 하나 넣은 뒤 세 주소를 다시 열어 바닐라라떼가 보이는지 셌어요.

| 끝 줄 | `/admin` | `/menu` | `/api/menus` | `menus.json` |
| --- | --- | --- | --- | --- |
| 아무것도 안 부름 | 0 | 0 | 0 | 1 |
| `refresh()` | 0 | 0 | 0 | 1 |
| `revalidatePath("/admin")` | 1 | 0 | 0 | 1 |
| `updateTag("menus")` | 1 | 1 | 1 | 1 |

- `refresh()`는 메모는 두고 지금 화면만 다시 그려요. 그래서 옛 메뉴예요. 캐시를 쓰지 않는 값(예: 매번 받는 대기 번호)이 바뀌었을 때 써요.
- `revalidatePath("/admin")`은 그 주소 하나의 메모만 버려요. 여러 페이지가 같이 쓰는 메뉴에는 `updateTag("menus")`가 맞아요.
- `npm run dev`에서는 메모를 한 벌만 써서 `revalidatePath("/admin")` 뒤에 `/menu`도 바뀌어 보일 수 있어요. 차이는 build와 start에서 분명하게 보여요.

### 넣은 뒤 다른 페이지로 보내려면요?

`next/navigation`의 `redirect`를 맨 끝에 불러요.

```ts
const menu = await addMenu(name, price);
updateTag("menus");
redirect(`/menu/${menu.id}`); // JavaScript 없이 보내면 응답: HTTP/1.1 303 See Other, Location: /menu/5
```

`303`은 "결과는 저 주소에서 보세요"라는 뜻이라 브라우저가 `/menu/5`를 열어요. JavaScript를 켜 둔 브라우저에서는 303 대신 Server Action의 응답에 `/menu/5`로 가라는 내용이 실려 와서, 깜빡임 없이 바로 `바닐라라떼 | 우리 카페` 페이지로 바뀌어요. `redirect`는 4강의 `notFound()`처럼 그 자리에서 함수를 끝내요. 그래서 `updateTag`는 꼭 그 위에 적어요.

### 화면이 없어도 누구나 부를 수 있나요?

네. 숨은 칸 이름은 소스 보기로 누구나 볼 수 있고, 그 이름만 알면 폼을 거치지 않고 POST를 보낼 수 있어요. Next가 막아 주는 것도 있어요. 다른 사이트에서 보낸 요청(`Origin: http://other-site.example`)은 ``does not match `origin` header ... Aborting the action.``과 `Error: Invalid Server Actions request.`로 실행하지 않아요.

그런데 curl은 `Origin`을 마음대로 적을 수 있어요. 같은 주소를 적고 `name=공짜커피`, `price=-4500`과 `name=`(빈칸), `price=abc`를 보내면 그대로 저장돼요. `menus.json`에 `"name": "공짜커피", "price": -4500`과 `"name": "", "price": null`이 들어가요. `Number("abc")`는 `NaN`이고 JSON에는 `NaN`이 없어서 `null`이 됐어요. 브라우저의 `required`와 `type="number"`는 화면에서 누를 때만 막아요. Server Action은 공개 POST 주소라고 생각하고, 들어온 값은 서버에서 다시 검사해요. 그 검사는 12강에서 Zod로 해요. 누가 보냈는지(로그인) 확인하는 것은 뒤의 강의에서 해요.

### Route Handler와는 무엇이 다른가요?

Route Handler는 내가 정한 주소(`/api/menus`)로 데이터를 돌려줘요. Server Action은 주소를 따로 만들지 않아요. 폼이 지금 페이지로 POST를 보내고 다시 그린 화면을 받아요(24쪽 표). 같은 앱의 폼에서 데이터를 바꿀 때는 Server Action을 써요. 다른 프로그램이 부를 쓰기 주소가 필요하면 14강에서 Route Handler로 만들어요.

### 실제 상황

메뉴 줄의 관리 링크로 `/admin`을 열고 바닐라라떼를 넣으면 같은 `getMenus()`와 `menus` 태그를 쓰는 화면이 한 번에 바뀌어요. `/menu`에는 `new.jpg` 사진이 붙은 카드가 생기고(공지는 그대로 파이썬 서버에서), `/menu/5`의 탭 제목은 `바닐라라떼 | 우리 카페`, `/kiosk`가 받는 `/api/menus`에도 바닐라라떼가 들어 있어요. `npm run build`의 Route 표에는 `/admin`이 10강에서 본 ○ `1h 1d`로 생겨요. build 때 만든 목록을 한 시간 동안 쓰지만, 메뉴를 넣으면 `updateTag("menus")`가 메모를 버려서 바로 바뀌어요.

내 컴퓨터의 `npm run dev`와 `npm start`에서는 `data/menus.json`에 잘 써져요. 10강에서 올린 Vercel에서는 안 돼요. Vercel 문서(Runtimes)는 함수의 파일 시스템이 읽기 전용이고 `/tmp`만 최대 500MB까지 잠깐 쓸 수 있다고 적어요. `/tmp`의 파일도 그 함수가 꺼지면 사라지고 다른 인스턴스에서는 보이지 않아요. 그래서 실제 가게는 메뉴를 데이터베이스에 둬요. 뒤의 Supabase 강의에서 `getMenus`와 `addMenu`의 속만 데이터베이스로 바꾸고, 이 챕터의 폼과 `createMenu`는 그대로 써요.

## 실습

### 1. 파이썬 서버에 POST 보내 보기

파이썬 서버를 켜고, 다른 터미널에서 POST가 안 되는 것을 확인해요.

```bash
cd ~/cafe-server
uv run python -m http.server 8000
```

```bash
curl -i -X POST http://localhost:8000/api/menus.json -H "Content-Type: application/json" -d '{"name":"바닐라라떼","price":5800}'
```

첫 줄이 `HTTP/1.0 501 Unsupported method ('POST')`예요.

### 2. 메뉴 파일을 `~/next-cafe`로 옮기기

9강에서 `image` 칸을 더한 그 파일을 그대로 복사해요.

```bash
cd ~/next-cafe
cp ~/cafe-server/api/menus.json data/menus.json
```

`data/menus.json`을 열어 메뉴마다 `"image": "/images/americano.jpg"`처럼 사진 칸이 있는지 봐요. 없으면 9강을 보고 더해요.

### 3. `data/menus.ts`를 파일에서 읽고 쓰게 바꾸기

안의 내용을 모두 지우고 아래 코드를 넣어요. `Menu` 타입과 `getMenus()`의 이름, 캐시 세 줄은 10강 그대로예요.

```ts
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { cacheLife, cacheTag } from "next/cache";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

const FILE = path.join(process.cwd(), "data", "menus.json");

async function readMenus(): Promise<Menu[]> {
  const text = await readFile(FILE, "utf8");
  return JSON.parse(text);
}

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("menus.json에서 메뉴를 읽어요");
  return readMenus();
}

export async function addMenu(name: string, price: number): Promise<Menu> {
  const menus = await readMenus();
  const id = Math.max(0, ...menus.map((m) => m.id)) + 1;
  const menu = { id, name, price, soldOut: false, image: "/images/new.jpg" };
  await writeFile(FILE, JSON.stringify([...menus, menu], null, 2));
  return menu;
}
```

- `node:fs/promises`는 5강의 `fs`와 이름이 닮았지만 쓰는 법이 달라요. 5강의 `readFileSync`는 다 읽을 때까지 멈춰 서 있고, 여기의 `readFile`과 `writeFile`은 `await`로 기다려요. `from "fs"`로 적으면 `await`로 쓸 수 없는 `readFile`이 와서 `The "cb" argument must be of type function` 오류가 나요.
- `process.cwd()`는 `npm run dev`를 친 폴더(`~/next-cafe`)예요. `path.join`은 여기에 `data`와 `menus.json`을 이어 파일 위치를 만들어요.

### 4. `app/admin/actions.ts` 만들기

`app` 안에 `admin` 폴더를 만들고 `actions.ts`를 새로 만들어요.

```ts
"use server";

import { updateTag } from "next/cache";
import { addMenu } from "@/data/menus";

export async function createMenu(formData: FormData) {
  const name = String(formData.get("name"));
  const price = Number(formData.get("price"));
  await addMenu(name, price);
  updateTag("menus");
}
```

### 5. `app/admin/page.tsx` 만들기

같은 폴더에 `page.tsx`를 만들어요. `metadata`의 `robots`는 8강처럼 이 페이지를 검색에서 빼는 줄이에요.

```tsx
import type { Metadata } from "next";
import { getMenus } from "@/data/menus";
import { createMenu } from "./actions";

export const metadata: Metadata = {
  title: "가게 관리",
  robots: {
    index: false,
  },
};

export default async function AdminPage() {
  const menus = await getMenus();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">가게 관리</h1>
      <form action={createMenu} className="mt-6 flex gap-3">
        <input
          name="name"
          placeholder="메뉴 이름"
          required
          className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <input
          name="price"
          type="number"
          placeholder="가격"
          required
          className="w-32 rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <button className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white">
          메뉴 추가
        </button>
      </form>
      <ul className="mt-6 space-y-2">
        {menus.map((m) => (
          <li
            key={m.id}
            className="flex gap-4 border-b border-amber-200 py-2 text-lg text-amber-900"
          >
            <span className="w-40 font-bold">{m.name}</span>
            <span>{m.price}원</span>
            {m.soldOut && <span className="text-red-700">품절</span>}
          </li>
        ))}
      </ul>
    </main>
  );
}
```

`app/layout.tsx`의 메뉴 줄에서 `소개` 링크 아래에 한 줄을 더해요.

```tsx
<Link href="/admin">관리</Link>
```

### 6. 메뉴 넣어 보기

`npm run dev`를 켜고 `http://localhost:3000/admin`에서 바닐라라떼, 5800을 넣어요. 목록 맨 아래에 `바닐라라떼 5800원`이 생겨요. `/menu`를 새로고침하면 새 메뉴 카드가 보이고, 공지는 여전히 파이썬 서버에서 받아요.

### 7. JavaScript를 끄고 보내기

HTML 자체가 `method="POST"` 폼이고 숨은 칸에 함수 번호가 있어서, JavaScript를 꺼도 브라우저가 HTML과 CSS 5강의 폼처럼 그냥 보내요.

1. `F12`를 누르고 `Ctrl+Shift+P`(Mac `Cmd+Shift+P`)를 눌러 `Disable JavaScript`를 고른 뒤 새로고침해요.
2. 흑임자라떼, 6000을 넣어요. JavaScript를 켰을 때는 목록만 바뀌었지만, 이번에는 페이지 전체를 새로 받아 화면이 한 번 깜빡여요(21쪽 표).
3. 다 보면 같은 칸에서 `Enable JavaScript`로 되돌려요.

### 8. curl로 숨은 칸 보내기

숨은 칸을 찾아 그대로 보내요. 이름이 `$`로 시작해서 작은따옴표로 감싸요. 큰따옴표 안에서는 셸이 변수로 읽어 지워 버려요. 숫자는 내 화면에 나온 값으로 바꿔요.

```bash
curl -s http://localhost:3000/admin | grep -o '\$ACTION_ID_[0-9a-f]*'
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/admin \
  -H "Origin: http://localhost:3000" \
  --form-string '$ACTION_ID_4054211271cc9fc72055f6c5e07d7be9ce25ad4bf5=' \
  --form-string "name=바닐라라떼" \
  --form-string "price=5800"
```

첫 명령은 `$ACTION_ID_4054…`를, 둘째 명령은 `200`을 찍고 `data/menus.json` 끝에 바닐라라떼 칸이 하나 더 붙어요. `-H "Origin: ..."`은 브라우저가 늘 붙이는 "어느 사이트에서 보냈는지" 머리말이에요. 빼면 개발 서버에 ``⚠ Missing `origin` header from a forwarded Server Actions request.`` 경고가 찍혀요.

### 9. 한 가지 바꿔 보기

`actions.ts`에서 `updateTag("menus");` 줄을 지우고 메뉴를 하나 더 넣어요. 파일에는 들어가는데 목록에는 안 보이고, 터미널에는 `Cache`가 없는 `menus.json에서 메뉴를 읽어요` 줄이 찍히지 않아요. 확인했으면 줄을 다시 넣어요.

마지막으로 `data/menus.json`에서 연습으로 넣은 칸을 지워 처음 네 개로 되돌려요. 파일만 고치면 서버의 메모에는 옛 목록이 남아 있어요. `http://localhost:3000/api/revalidate/menus`(7강)를 한 번 열고 `/admin`을 새로고침하면 목록도 네 개예요.

## 명령어 요약

| 명령과 코드 | 하는 일 |
| --- | --- |
| `"use server";` | 파일(또는 함수) 맨 위에 적어 Server Action으로 만들어요 |
| `<form action={createMenu}>` | 누르면 `createMenu(formData)`가 Next 서버에서 돌아요 |
| `formData.get("name")` | 그 `name` 칸의 값(글자나 `null`) |
| `Object.fromEntries(formData)` | 폼 값을 한 번에 객체로 바꿔요 |
| `updateTag("menus")` | `menus` 태그 메모를 버리고 지금 화면을 새로 그려요(Server Action에서만) |
| `revalidatePath("/admin")`, `refresh()` | 그 주소의 메모만 버려요, 메모는 두고 화면만 다시 그려요 |
| `redirect("/menu/5")` | 끝나고 다른 페이지로 보내요(`303`), 아래 줄은 안 돌아요 |
| `curl -s 주소 \| grep -o '\$ACTION_ID_[0-9a-f]*'` | 폼의 숨은 칸 이름을 찾아요 |
| `curl 주소 --form-string '$ACTION_ID_...=' --form-string "name=..."` | JavaScript 없이 폼을 보내요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `HTTP/1.0 501 Unsupported method ('POST')` | 파이썬 `http.server`는 파일을 내주기만 해요 | 쓰기는 Next 서버의 Server Action에서 해요 |
| `Error: Functions cannot be passed directly to Client Components unless you explicitly expose it by marking it with "use server".` | `actions.ts` 맨 위의 `"use server";`가 빠졌어요 | 파일 맨 첫 줄에 `"use server";`를 적어요 |
| `Error: Server Actions must be async functions.` | `export function createMenu`에 `async`가 없어요 | `export async function`으로 고쳐요 |
| 파일에는 있는데 목록에 안 보여요(로그에 `Cache` 줄만) | 저장 뒤 캐시를 버리지 않았어요 | 액션 끝에 `updateTag("menus")`를 불러요 |
| `/admin`은 바뀌는데 `/menu`는 옛 목록이에요 | `revalidatePath("/admin")`은 그 주소만 버려요 | 같이 쓰는 데이터는 `updateTag("menus")`로 버려요 |
| 메뉴가 `0원`이나 `null`이라는 이름으로 들어가요 | `input`에 `name`이 없어 `get`이 `null`을 받았어요 | `name="price"`처럼 `get`과 같은 이름을 적어요 |
| `redirect` 뒤 상세 페이지가 `찾는 메뉴가 없어요.` | `updateTag`를 `redirect` 아래에 적어 안 돌았어요 | `updateTag`를 `redirect` 위로 올려요 |
| `Error: updateTag can only be called from within a Server Action.` | Route Handler에서 `updateTag`를 불렀어요 | Route Handler에서는 7강의 `revalidateTag`를 써요 |
| `Error: Invalid Server Actions request.` | 다른 사이트(`Origin`)에서 보낸 요청이에요 | 같은 사이트의 폼에서 보내요. curl은 `-H "Origin: http://localhost:3000"` |
| ``⚠ Missing `origin` header from a forwarded Server Actions request.`` | curl에 `Origin` 머리말이 없어요 | `-H "Origin: http://localhost:3000"`을 붙여요 |
| 빈 이름, `-4500원`이 그대로 저장돼요 | `required`는 브라우저에서만 막아요 | 12강에서 서버 검사(Zod)를 더해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/
  start/, root/, cafe-server/   11강 끝 모양 next-cafe와 설정 파일, notice.json
  post.sh, compare.sh           폼을 JavaScript 없이 보내기, createMenu 끝 줄 네 가지 비교
  pages.py, demo.js, public.js  오류 장면 파일 만들기, Chromium과 curl로 장면 모으기(out/)
  make_images.py, gen.py        메뉴 그림, 슬라이드 생성(base.py, slides.py, slides2.py)
```

출력은 실제 Next.js 16.5.1(Turbopack, Cache Components), React 19.3.1, TypeScript 5.9.3, Tailwind 4.3.3, Python 3.13.18 `http.server`를 Node.js v26.14.0에서 실행해 옮겼고 경로는 `~/next-cafe`로 바꿔 적었어요. 작업용 프로젝트는 포트 3104로 띄웠고, README의 명령과 출력은 수강생 기본값인 3000으로 바꿔 적었어요. 액션 ID는 그 실행에서 받은 값이고 개발 서버를 다시 켤 때마다 달라졌어요. 브라우저 장면은 `tools/demo.js`가 Playwright Chromium(글꼴은 리눅스의 나눔고딕)으로 `/admin` 폼을 실제로 눌러 찍은 것이고, JavaScript를 켜고 끈 응답(`text/x-component` 10,270바이트, `text/html` 18,428바이트)과 개발 서버 로그도 그 실행에서 받은 값이에요. 다른 사이트의 `Origin`과 값 검사가 없는 장면은 `tools/public.js`가 같은 개발 서버에 curl로 보내고 받은 값이에요. `refresh()`, `revalidatePath`, `updateTag` 표는 `tools/compare.sh`로 `next build`와 `next start`에서 잰 값이고, `next dev`에서는 `revalidatePath("/admin")` 뒤에도 `/menu`가 바뀌어 보였어요. `Object.fromEntries`에 `$ACTION_` 칸이 섞인다는 말은 공식 문서(Forms 가이드)의 문장이고, 16.5.1에서 Chromium으로 보낸 폼은 `$ACTION_ID_…` 칸이 같이 나왔어요. curl로 JavaScript 없이 보냈을 때는 `name`과 `price`만 나왔어요. Vercel에서 파일을 쓸 수 없다는 내용은 Vercel 문서 Runtimes 쪽(vercel.com/docs/functions/runtimes, 2026년 8월 12일 갱신)의 "read-only filesystem with writable /tmp scratch space up to 500 MB" 문장으로 확인했고, 배포해 보지는 않았어요. Google Fonts는 작업 환경에서 받을 수 없어서 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 가짜 글꼴을 주고 build했고, 개발 서버의 글꼴 경고 줄은 빼고 적었어요.

`tools/start`와 `tools/root`를 `~/next-cafe`에 두고, `python3 tools/make_images.py ~/next-cafe/public/images`로 그림을 그린 뒤 `npm run dev`를 켜요. `~/next-cafe`에서 `tools/post.sh 바닐라라떼 5800`을 `bash`로 돌리면 폼을 보내고, 개발 서버를 끈 뒤 `tools/compare.sh`를 돌리면 표를 다시 재요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 10강 · 빌드와 배포](../103-next-deploy) · [커리큘럼](../README.md) · [다음: Next.js 12강 · 폼 결과와 오류 표시 (useActionState) →](../105-next-action-state)

<!-- /curriculum:nav -->
