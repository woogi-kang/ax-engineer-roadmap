# React 13강 · 서버에서 데이터 불러오기

> 10강까지는 메뉴를 `src/data/menu.ts` 안에 적어 뒀어요. 아메리카노 값 하나를 바꾸려 해도 앱 코드를 열어야 했고, 같은 메뉴를 쓰는 앱이 둘이면 둘 다 고쳐야 했어요. 이번에는 메뉴를 앱 밖의 `menus.json` 파일로 빼고, 파이썬으로 켠 서버가 그 파일을 내려 줘요. 앱은 `useEffect` 안에서 `fetch`로 받아 와서 `setMenus`로 채워요. 포트가 달라서 막히는 CORS는 한 장으로만 보고, Vite의 `proxy`로 피해 가요. 실습은 12강까지 고친 `~/my-cafe`를 이어서 고쳐요. 느릴 때와 서버가 꺼졌을 때 보여 줄 화면(`try`, `catch`, `finally`, loading, error)은 14강에서 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/92-react-fetch/react-fetch-slides.html) · [PDF 받기](https://axroadmap.com/decks/92-react-fetch/react-fetch-slides.pdf) | [React 12강 · localStorage에 데이터 저장하기](../91-react-localstorage) | [React 14강 · 로딩과 오류 상태 처리](../93-react-loading-error) |

<!-- /curriculum:top -->

## 학습 목표

- 메뉴처럼 자주 바뀌는 데이터를 코드 밖의 파일로 빼 두는 까닭을 말할 수 있어요.
- 폴더 하나에 `api/menus.json`을 두고 `uv run python -m http.server 8000`으로 서버를 켤 수 있어요.
- 브라우저 주소창으로 먼저 열어 보고, 서버 터미널에 찍힌 요청 줄(`GET`, `200`)을 읽어요.
- `await fetch(...)`와 `await res.json()`을 쓰고, `res.status`와 `res.ok`가 무엇인지 말할 수 있어요.
- `useState<Menu[]>([])`로 빈 배열에서 시작해 `setMenus`로 채울 수 있어요.
- `useEffect` 안에 async 함수를 만들어 바로 부르는 모양을 쓰고, `useEffect(async () => ...)`가 안 되는 까닭을 말할 수 있어요.
- 개발 중에 요청이 두 번 가는 까닭(StrictMode)을 알아요.
- CORS가 왜 막는지 한 문장으로 말하고, `vite.config.ts`의 `server.proxy`로 풀 수 있어요.
- `Unexpected token '<'`, `blocked by CORS policy`, `502`, `menus.filter is not a function` 같은 메시지를 보고 원인을 찾아요.

## 시작하기 전에

- 12강까지 고친 `~/my-cafe`에서 시작해요. `App`이 `cart` state와 `handleAdd`를 갖고 `Header`, `MenuList`, `Cart`, `Footer`를 그리고, `MenuList`가 검색어와 분류 버튼, 카드 목록을 가지고 있는 상태예요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요.
- 슬라이드는 장바구니 목록과 분류 버튼을 뺀 작은 앱으로 찍었어요. 그 앱의 `App`은 `menus`를 쓰지 않아서 슬라이드에는 `App`을 고치는 장이 없어요. 여러분의 `App`은 `menus`를 쓰니까 실습 3번에서 같이 고쳐요.
- 자바스크립트 12강의 `async`와 `await`, 자바스크립트 7강의 JSON, 9강의 `useState`와 `useEffect`를 배운 것으로 써요.
- 서버용 폴더 `~/cafe-server`는 새로 만들어요. Docker와 데이터베이스 3강의 nginx가 폴더 속 파일을 내주던 것과 같은 일이에요.
- 파이썬 서버는 터미널과 Git 10강의 uv로 켜요. 새로 설치할 것은 없어요.
- 터미널이 둘 필요해요. 하나는 `cafe-server`에서 파이썬 서버를, 하나는 `my-cafe`에서 `npm run dev`를 켜 둬요.
- `try`, `catch`와 loading, error 화면은 14강에서 해요. 이 챕터에서는 서버가 잘 켜져 있다는 전제로 가요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 메뉴를 서버로 | 3~7 | 주문 앱만 고쳐서 키오스크와 가격이 어긋나는 장면, 메뉴를 서버의 파일 하나로 빼는 그림, 브라우저와 Vite와 파이썬 서버와 `menus.json`의 큰 그림, `uv run python -m http.server 8000`, 브라우저로 주소를 열어 본 화면과 서버 터미널의 요청 줄 |
| 2 · fetch와 async/await | 8~10 | `node main.js`로 `await fetch`와 `res.status` `res.ok`, `res.json()`도 Promise라서 `await`가 필요한 것, 자바스크립트 12강과 나란히 보기 |
| 3 · React에서 불러오기 | 11~15 | 빈 배열에서 시작하는 state, `useEffect` 안의 async 함수, `useEffect(async () => ...)`가 안 되는 까닭, 개발 중 요청이 두 번 찍히는 것(200과 304), 받아 온 메뉴로 그려진 화면 |
| 4 · CORS와 proxy | 16~18 | 8000번 주소를 바로 부르면 브라우저가 막는 것, 같은 곳인지 보는 세 가지(프로토콜, 호스트, 포트), `server.proxy`로 Vite가 대신 다녀오기 |
| 5 · 오류와 함정 | 19~23 | `fetch`를 `useEffect` 밖에 둔 끝없는 요청, `await`를 뺀 `menus.filter is not a function`, 주소 오타의 404와 JSON 오류, `proxy`를 빠뜨린 HTML, 파이썬 서버가 꺼진 502 |
| 6 · 실제 상황 | 24~26 | 1파트의 가격 부탁을 `menus.json` 한 곳에서 고치기, 메뉴 한 줄 더하기, 9강의 검색이 그대로 되는 것 |
| 정리 | 27~29 | 막힐 때, 이럴 때 이렇게, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant B as 브라우저 (앱)
    participant V as Vite :5173
    participant P as 파이썬 서버 :8000
    B->>V: fetch("/api/menus.json")
    V->>P: proxy
    Note over P: api/menus.json 읽기
    P-->>V: 메뉴 배열
    V-->>B: 메뉴 배열
```

- 메뉴는 코드가 아니라 파일에 있어요. 파일만 고치고 새로고침하면 앱 코드는 그대로인데 새 메뉴가 와요.
- 브라우저는 한 번 받은 답을 넣어 뒀다가 다시 쓰기도 해요. 그래서 `fetch`에 `{ cache: "no-cache" }`를 붙여, 넣어 둔 답을 쓰기 전에 바뀐 것이 있는지 서버에 꼭 물어보게 해요.
- `fetch`는 서버에 물어서 Promise를 돌려줘요. 자바스크립트 12강처럼 `await`로 기다려요. 답의 몸통을 읽는 `res.json()`도 Promise라서 `await`가 한 번 더 필요해요.
- 서버의 답은 나중에 와요. 그래서 `menus`는 `useState<Menu[]>([])`로 빈 배열에서 시작하고, 답이 오면 `setMenus(data)`로 채워서 화면을 다시 그려요.
- 서버에 물어보는 일은 그리는 도중이 아니라 그린 다음에 해요. 9강에서 본 것처럼 React는 화면의 HTML을 고친 다음에 `useEffect`를 실행해요. 그래서 `useEffect(() => { ... }, [])` 안에서 처음 한 번만 불러요.
- effect 함수 자체는 `async`로 못 만들어요. 안에 `async function loadMenus()`를 만들고 바로 불러요.
- 앱은 5173번, 파이썬 서버는 8000번이에요. 포트가 달라서 브라우저가 막는 것이 CORS예요. 서버에 허락 표시를 다는 방법은 백엔드에서 배워요. 오늘은 `vite.config.ts`의 `proxy`로 Vite가 대신 8000번에 다녀오게 해서 피해 가요.

## 실습

### 1. 서버 폴더 만들고 켜기 (1파트)

`~/cafe-server/api/menus.json`을 만들어요. 파일 내용은 자바스크립트 7강에서 배운 JSON이에요.

```bash
mkdir -p ~/cafe-server/api
cd ~/cafe-server
```

```json
[
  { "id": 1, "name": "아메리카노", "price": 4500, "soldOut": false, "category": "커피" },
  { "id": 2, "name": "라떼", "price": 5000, "soldOut": true, "category": "커피" },
  { "id": 3, "name": "모카", "price": 5500, "soldOut": false, "category": "커피" },
  { "id": 4, "name": "녹차", "price": 4800, "soldOut": false, "category": "차" }
]
```

11강의 메뉴 여덟 개 가운데 앞의 네 개만 옮겼어요. `category`는 11강의 분류 버튼이 쓰니까 빼지 말고 적어요. 슬라이드의 `menus.json`에는 `category`가 없어요.

서버를 켜요. 이 터미널은 서버가 도는 동안 닫지 않아요.

```bash
uv run python -m http.server 8000
```

```
Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ...
```

맥에서는 `0.0.0.0` 자리에 `::`, 아래 요청 줄의 `127.0.0.1` 자리에 `::1`이 보이기도 해요. 주소를 적는 방법이 다를 뿐 뜻은 같아요.

브라우저에서 `http://localhost:8000/api/menus.json`을 열면 파일 내용이 그대로 보여요. 서버 터미널에는 요청 줄이 한 줄 찍혀요.

```
127.0.0.1 - - [09/Dec/2026 05:08:15] "GET /api/menus.json HTTP/1.1" 200 -
```

### 2. node로 fetch 써 보기 (2파트)

브라우저 없이 `node`로 먼저 불러 봐요. `~/js-basics/main.js`에 적고 서버를 켜 둔 채 다른 터미널에서 실행해요.

```js
async function main() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  const data = await res.json();
  console.log(res.status, res.ok);
  console.log(data.length);
  console.log(data[0]);
}

main();
```

```bash
node main.js
```

```
200 true
4
{ id: 1, name: '아메리카노', price: 4500, soldOut: false, category: '커피' }
```

`res.json()` 앞의 `await`를 빼고 `console.log(res.json())`을 찍으면 `Promise { <pending> }`이 나와요.

### 3. MenuList에서 불러오기 (3파트)

먼저 화면에서 장바구니의 비우기를 눌러요. 12강부터 장바구니가 브라우저에 남아 있어요. 유자차처럼 서버로 옮기지 않은 메뉴가 담겨 있으면 실습 5번에서 더할 딸기라떼와 번호가 겹쳐요.

`~/my-cafe`에서 `src/data/menu.ts`에는 `Menu` 타입만 남겨요. 메뉴 데이터는 서버로 갔으니까요.

```tsx
export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  category: string;
};
```

`src/components/MenuList.tsx`에서 `menus`를 state로 바꾸고, `useEffect` 안에서 불러요. `onAdd`는 번호 대신 메뉴를 통째로 받도록 타입을 바꿔요.

```tsx
import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import SearchBox from "./SearchBox";
import type { Menu } from "../data/menu";

// categories, activeBtn, idleBtn은 11강 그대로예요.

type MenuListProps = {
  onAdd: (menu: Menu) => void;
};

function MenuList({ onAdd }: MenuListProps) {
  const [menus, setMenus] = useState<Menu[]>([]);
  // keyword부터 아래의 state와 shown, picks, reset은 11강 그대로예요.

  useEffect(() => {
    async function loadMenus() {
      const res = await fetch("/api/menus.json", { cache: "no-cache" });
      const data = await res.json();
      setMenus(data);
    }

    loadMenus();
  }, []);

  // 아래의 탭 제목 effect와 return의 JSX도 11강 그대로예요.
```

`{ cache: "no-cache" }`는 받아 둔 답을 쓰기 전에 서버에 바뀌었는지 꼭 물어보라는 뜻이에요. 이 파이썬 서버는 받아 둔 답을 언제까지 써도 되는지 알려 주지 않아요. 그래서 이 옵션이 없으면 `menus.json`을 고쳐도 브라우저가 한동안 옛 메뉴를 보여 줄 수 있어요. 슬라이드에서 화면을 찍은 앱에는 이 옵션이 없으니 실습에서는 붙여서 적어요.

카드를 그리는 줄에서는 `onAdd` 한 곳만 고쳐요.

```tsx
<MenuCard
  key={m.id}
  id={m.id}
  name={m.name}
  price={m.price}
  soldOut={m.soldOut}
  onAdd={() => onAdd(m)}
/>
```

`src/App.tsx`도 고쳐요. `App`은 `handleAdd`에서 번호로 `menus`를 찾아 담았는데, 이제 메뉴 목록은 `MenuList`가 가지고 있어요. 그래서 번호 대신 누른 메뉴를 통째로 받아 담아요. `import { menus } from "./data/menu";`를 첫 번째 칸의 줄로 바꾸고, `handleAdd`는 두 번째 칸으로 통째로 바꿔요.

```tsx
import type { Menu } from "./data/menu";
```

```tsx
function handleAdd(menu: Menu) {
  const inCart = cart.find((c) => c.id === menu.id);
  if (inCart) {
    setCart(
      cart.map((c) => (c.id === menu.id ? { ...c, qty: c.qty + 1 } : c)),
    );
    return;
  }
  setCart([
    ...cart,
    { id: menu.id, name: menu.name, price: menu.price, qty: 1 },
  ]);
}
```

`MenuCard.tsx`는 고치지 않아요. 카드는 전처럼 `onAdd(id)`를 부르고, `MenuList`가 넘긴 `() => onAdd(m)`이 번호 대신 메뉴 `m`을 `App`에 넘겨요.

이 상태에서 저장하면 화면에 카드가 없고 Console에 `Unexpected token '<'` 오류가 나와요. 주소가 `/api/menus.json`인데 Vite는 모르는 주소라서 앱의 `index.html`을 돌려주기 때문이에요. 다음 단계의 `proxy`가 필요해요.

### 4. proxy 적기 (4파트)

`vite.config.ts`의 `defineConfig` 안에 `server`를 더해요.

```ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
```

저장하면 `npm run dev`를 켠 터미널에 Vite가 스스로 다시 켜졌다는 줄이 나와요. 따로 껐다 켤 필요는 없어요.

```
4:57:43 AM [vite] vite.config.ts changed, restarting server...
4:57:43 AM [vite] server restarted.
```

브라우저를 새로고침하면 카드 네 장이 그려져요. 아메리카노의 담기를 눌러 장바구니 1잔이 되는지도 봐요. 디저트 버튼을 누르면 서버에 디저트가 아직 없어서 "찾는 메뉴가 없어요"가 나와요. 서버 터미널에는 요청이 두 줄 찍혀요. 개발 중에는 StrictMode가 effect를 한 번 더 실행해서 그래요. 이미 한 번 받아 온 뒤라면 두 줄 다 `304`예요. 파일이 그대로라서 내용을 다시 보내지 않았다는 뜻이에요.

```
127.0.0.1 - - [09/Dec/2026 05:08:09] "GET /api/menus.json HTTP/1.1" 200 -
127.0.0.1 - - [09/Dec/2026 05:08:09] "GET /api/menus.json HTTP/1.1" 304 -
```

### 5. 메뉴 파일만 고쳐 보기 (6파트)

`menus.json`에서 아메리카노의 `4500`을 `4300`으로 고치고 저장한 뒤 브라우저를 새로고침해요. 앱 코드는 한 글자도 안 고쳐도 카드에 4300원이 보여요. 장바구니에 이미 담아 둔 아메리카노는 담을 때 가격인 4500원 그대로예요.

메뉴를 더하려면 앞 줄 끝에 쉼표를 붙이고 한 줄을 더해요. `id`는 겹치지 않게 5번을 써요.

```json
  { "id": 4, "name": "녹차", "price": 4800, "soldOut": false, "category": "차" },
  { "id": 5, "name": "딸기라떼", "price": 6000, "soldOut": false, "category": "커피" }
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run python -m http.server 8000` | 지금 폴더를 8000번 서버로 열어요 |
| `await fetch("/api/menus.json")` | 서버에 물어서 응답(Response)을 기다려요 |
| `{ cache: "no-cache" }` | 받아 둔 답을 쓰기 전에 바뀌었는지 서버에 물어요. `fetch`의 두 번째 칸에 적어요 |
| `await res.json()` | 응답의 몸통을 JSON으로 읽어요 |
| `res.status` | 서버가 준 번호예요. 200이면 잘 왔어요 |
| `res.ok` | 번호가 200번대면 true예요 |
| `useState<Menu[]>([])` | 빈 배열로 시작하는 메뉴 state를 만들어요 |
| `useEffect(() => { loadMenus(); }, [])` | 처음 그린 다음 한 번만 불러요 |
| `server: { proxy: { "/api": "http://localhost:8000" } }` | `/api`로 시작하는 주소를 8000번으로 넘겨요 |
| `npm run dev` | 개발 서버를 켜요 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Unexpected token '<', "<!doctype "... is not valid JSON` | `proxy`가 없어서 앱의 HTML이 왔어요 | `vite.config.ts`에 `server.proxy`를 적어요. 파이썬 터미널에 요청 줄이 안 찍혀요 |
| `Unexpected token '<', "<!DOCTYPE "... is not valid JSON` | 주소가 틀려서 404 페이지가 왔어요 | `fetch` 주소의 철자를 맞춰요. 파이썬 터미널에 `404`가 찍혀요 |
| 화면이 하얗고 `does not provide an export named 'menus'` | `menu.ts`에서 `menus`를 지웠는데 `App.tsx`가 아직 가져와요 | 실습 3번처럼 `App.tsx`의 import와 `handleAdd`를 고쳐요 |
| `menus.json`을 고치고 새로고침해도 옛 가격이에요 | 브라우저가 받아 둔 답을 다시 썼어요 | `fetch`에 `{ cache: "no-cache" }`를 붙였는지 봐요 |
| `blocked by CORS policy` | 앱에서 `http://localhost:8000/...`를 바로 불렀어요 | `fetch("/api/menus.json")`로 적고 `proxy`를 써요 |
| `502 (Bad Gateway)`, `http proxy error`, `ECONNREFUSED` | 파이썬 서버가 꺼져 있어요. 컴퓨터에 따라 `AggregateError [ECONNREFUSED]`로 나와요 | 서버 터미널에서 `uv run python -m http.server 8000`을 다시 쳐요 |
| 서버를 켤 때 `OSError: [Errno 48] Address already in use` | 다른 터미널에서 켠 서버가 8000번을 쓰고 있어요 | 먼저 켠 터미널에서 `Ctrl+C`로 끄거나, 그 서버를 그대로 써요 |
| `Expected ',' or ']' after array element in JSON` | `menus.json`에서 앞 줄 끝의 쉼표를 빠뜨렸어요 | 새로 더한 줄의 바로 앞 줄 끝에 쉼표를 붙여요 |
| `menus.filter is not a function` | `res.json()` 앞의 `await`가 빠졌어요 | `await res.json()`으로 고쳐요 |
| `useEffect must not return anything besides a function` | `useEffect(async () => ...)`로 썼어요 | 안에 async 함수를 만들어 불러요 |
| 서버 터미널에 요청 줄이 끝없이 찍혀요 | `fetch`가 `useEffect` 밖, 컴포넌트 함수 몸통에 있어요 | `useEffect(() => { ... }, [])` 안으로 옮겨요 |
| 서버 터미널에 요청 줄이 두 줄 찍혀요 | 개발 중 StrictMode가 effect를 한 번 더 실행해요 | 고칠 것이 없어요. 배포한 앱에서는 한 번만 가요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/             이 챕터를 시작할 때의 my-cafe 파일 (앞 챕터를 끝낸 모양)
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         단계마다 my-cafe의 src 파일을 만들어요 (tools/pages/)
  demo.js          단계마다 파이썬 서버, Prettier, tsc, Vite 개발 서버, Chromium, node를 실제로 돌려 결과를 tools/out/에 저장해요
  base.py          편집기, 브라우저, Console, 터미널, VS Code 밑줄 메시지 그림
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
react-fetch-slides.html   배포용 HTML
react-fetch-slides.pdf    슬라이드 PDF
```

- 화면 캡처, Console, 서버 요청 줄, VS Code 빨간 밑줄 메시지는 모두 `demo.js`가 실제로 실행한 값이에요. Node.js v26.14.0, Vite 8.4.x, React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, Prettier 3.8.1, uv 0.11(Python 3.13), Chromium을 썼어요.
- 프로젝트는 `/Users/haneul/my-cafe`에 두고 실행했어요. VS Code 창 모양은 그림으로 그렸어요. 브라우저 글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요.
- 이 덱은 10강의 끝 모양에서 장바구니(`Cart`)를 뺀 상태(`App`이 `count`와 `handleAdd`를 가져요, `MenuList`가 검색어 state를 가져요)에서 시작해요. 수강생은 12강의 끝 모양(`Cart`, 분류 버튼, localStorage 저장)에서 시작해서, `App`의 `handleAdd`를 고치는 일이 실습 3번에만 있어요. 89가 바뀌면 `tools/pages.py`의 기본 상태를 같이 고쳐요.
- 슬라이드의 `fetch`는 `{ cache: "no-cache" }` 없이 찍었어요. 파이썬 `http.server`는 `Last-Modified`만 보내고 `Cache-Control`을 보내지 않아서, 옵션이 없으면 만든 지 오래된 `menus.json`일수록 브라우저가 옛 답을 오래 다시 써요.
- `vite.config.ts`를 고치면 Vite 8은 개발 서버를 스스로 다시 켜요. 껐다 켜라는 안내를 넣지 않았어요.
- 5파트의 "끝없는 요청" 장의 줄 수는 장면을 찍는 몇 초 동안 찍힌 수라서 실행할 때마다 달라요.
- `try`, `catch`, `finally`, loading, error state, `res.ok` 검사는 14강에서 해요. 이 챕터에서는 이름만 언급해요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides 92-react-fetch
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides react-fetch-slides.html
node ../tools/export.js slides react-fetch-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 12강 · localStorage에 데이터 저장하기](../91-react-localstorage) · [커리큘럼](../README.md) · [다음: React 14강 · 로딩과 오류 상태 처리 →](../93-react-loading-error)

<!-- /curriculum:nav -->
