# Next.js 14강 · HTTP 요청과 API 만들기

> 6강에서 만든 `/api/menus`는 메뉴를 읽기만 해요. 이 챕터에서는 메서드(GET, POST, PATCH, DELETE)와 상태 코드(200, 201, 204, 400, 404, 500)를 정리하고, Route Handler로 주문을 넣고 바꾸고 지우는 API(`app/api/orders`)를 만들어요. 브라우저 Console의 `fetch`와 `curl -i`로 요청을 보내 보고, 11~13강의 Server Action도 결국 `POST` 요청이라는 것을 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/107-next-http/next-http-slides.html) · [PDF 받기](https://axroadmap.com/decks/107-next-http/next-http-slides.pdf) | [Next.js 13강 · 낙관적 업데이트 (useOptimistic)](../106-next-optimistic) | [Next.js 15강 · URL로 검색 상태 관리하기](../108-next-url-state) |

<!-- /curriculum:top -->

## 학습 목표

- GET, POST, PATCH, DELETE가 각각 무슨 일을 하는지 알고, 주문 목록 읽기, 넣기, 바꾸기, 지우기에 맞는 메서드를 고를 수 있어요.
- 200, 201, 204, 400, 404, 500을 보고 손님 쪽과 서버 쪽 중 어디를 고쳐야 하는지 말할 수 있어요.
- `fetch`에 `method`, `headers`, `body`를 적어 JSON 본문을 보내고, `res.status`와 `res.ok`로 결과를 확인할 수 있어요.
- Route Handler 파일에 `GET`, `POST`, `PATCH`, `DELETE` 함수를 만들고 알맞은 상태 코드를 돌려줄 수 있어요.
- `request.json()`과 zod로 받은 본문을 검사하고, 메뉴 이름과 가격은 서버가 채우는 까닭을 설명할 수 있어요.
- `curl -i`로 응답의 상태 줄, `content-type`, 본문을 읽을 수 있어요.
- 11강의 Server Action도 `POST` 요청이라는 것을 dev 서버 로그와 `Next-Action` 헤더로 확인할 수 있어요.

## 시작하기 전에

- 13강까지 만든 `~/next-cafe`(Next.js 16.5.1, 추천 기본값이라 Cache Components가 켜져 있어요)를 `npm run dev`(`http://localhost:3000`)로 켜 두고 이어서 고쳐요. 메뉴는 11강부터 `data/menus.json`에 있고, `getMenus()`는 7강의 `"use cache"`, `cacheLife("hours")`, `cacheTag("menus")`가 붙어 있어요. `app/admin/actions.ts`에는 11~13강의 `createMenu`와 `toggleSoldOut`(둘 다 `updateTag("menus")`)이 있어요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요. 덮어쓴 뒤 `cp .env.example .env.local`과 `npm install zod`를 쳐요. 메뉴 사진은 들어 있지 않으니 `public/images`에 아무 사진이나 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`, `new.jpg`라는 이름으로 넣어요.
- React 13강의 `~/cafe-server`와 파이썬 서버(`uv run python -m http.server 8000`)는 공지 칸 때문에 켜 둬요.
- Docker와 데이터베이스 3강의 `curl`과 200, 404, HTML과 CSS 5강의 `method="get"`과 `post`, 자바스크립트 7강의 `JSON.stringify`, 자바스크립트 10강의 `try`/`catch`와 `throw`, 자바스크립트 12강의 `async`/`await`, React 13강의 `fetch`와 `res.status`, React 14강의 `res.ok`, 3강의 `[id]` 폴더와 `params`, 6강의 Route Handler와 `Response.json`, 12강의 zod(`z.object`, `safeParse`)를 배운 것으로 써요.
- `curl` 명령은 macOS 터미널과 Windows Git Bash에서 쳐요. Console은 `http://localhost:3000`을 연 탭에서 F12로 열어요(자바스크립트 8강).
- 다루지 않아요: 인증 헤더와 로그인, CORS 자세히, REST 설계 규칙 전체, axios 인터셉터, 데이터베이스.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 13강까지의 앱에 주문을 보내면 405와 404가 나오는 장면, Server Action의 주소와 번호는 Next가 정하는 것, 요청 한 통과 응답 한 통의 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | `curl -i`로 GET 하나(200, `[]`), Console `fetch`로 주문 하나 넣기(201), dev 서버 로그의 `POST /api/orders 201` |
| 3 · 하나씩 보기 | 9~14 | 메서드 네 개, 상태 코드 여섯 개와 405, `Content-Type`과 JSON 본문, `fetch`의 `method` `headers` `body`, 400과 404에도 멈추지 않는 `fetch`와 `res.ok`, `curl`의 `-X` `-H` `-d` `-i` |
| 4 · 쓰기 API 만들기 | 15~21 | `route.ts`의 함수 이름이 곧 메서드, `GET`과 `await connection()`, `POST`의 `request.json()`과 zod, 이름과 가격은 서버가 채우기와 `OrderError`, `201`로 돌려주기, `[id]`의 `PATCH`(상태만)와 404, `DELETE`의 204와 없는 메서드 405 |
| 5 · Server Action도 POST | 22~24 | dev 서버 로그의 `POST /admin`과 `toggleSoldOut(3)`, `curl`로 똑같이 보낸 `Next-Action` 요청, JS 없이 보낸 폼도 `POST` |
| 6 · 비교하기 | 25~26 | Server Action과 Route Handler, `fetch`와 axios 한 장 |
| 7 · 오류와 함정 | 27~30 | `JSON.stringify`를 빠뜨린 본문, `method`를 빠뜨린 `fetch`, 204에 `res.json()`, `return`을 빠뜨려 500인데 저장은 된 주문 |
| 8 · 실제 상황 | 31~33 | 관리 화면에서 품절로 바꾸면 주문 API도 바로 400, `menus.json`을 손으로 고쳤는데 계속 품절일 때, `orders.json`의 쉼표 하나로 나는 500 |
| 정리 | 34~36 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

요청 한 통은 메서드, 주소, 헤더, 본문이고, 응답 한 통은 상태 코드, 헤더, 본문이에요(5쪽 그림). Route Handler는 `route.ts`에서 메서드 이름과 같은 함수를 내보내면 그 메서드의 요청을 받아요. 함수가 없는 메서드는 Next가 405로 막아요.

- `Content-Type: application/json`은 "본문은 JSON 글자예요"라는 표시예요. `body`에는 객체가 아니라 `JSON.stringify`로 바꾼 글자를 넣어요. 이 Route Handler의 `request.json()`은 표시를 보지 않고 읽어서 헤더를 빠뜨려도 201이 나왔지만, 받는 쪽이 이 값을 보고 읽는 법을 정하는 서버도 많아서 늘 적어요. 응답 쪽은 `Response.json`이 `content-type: application/json`을 붙여 줘요.
- `GET`의 `await connection()`은 "이 GET은 손님 요청이 올 때마다 실행해요"라는 한 줄이에요. `npm run build`의 Route 표에서 `/api/menus`는 `○ 1h 1d`(7강의 저장), `/api/orders`는 `ƒ`(요청마다)로 나와요. 지금 코드는 `readFile`만으로도 `ƒ`가 되지만(빼고 build해 봐도 `ƒ`였어요), 주문 목록은 늘 새로 읽는다는 뜻을 코드에 남겨 둬요.
- 11강의 Server Action도 같은 HTTP 위에서 움직여요. 브라우저는 페이지 주소로 `POST`를 보내고, `Next-Action` 헤더에 어느 함수인지 적어요. 주소와 번호를 Next가 정하고 번호는 build마다 바뀔 수 있어요. 다른 앱이 쓰기에 불편할 뿐, 막힌 것은 아니에요. 11강에서 본 것처럼 누구나 부를 수 있는 공개 POST 주소라서 들어온 값은 Server Action 안에서도 검사해요.

| 메서드 | 하는 일 | 본문 | 우리 주소 | 잘되면 |
| --- | --- | --- | --- | --- |
| GET | 읽기 | 없어요 | `/api/orders` | 200과 주문 목록 |
| POST | 새로 넣기 | 손님 이름과 메뉴 번호, 수량 | `/api/orders` | 201과 만든 주문 |
| PATCH | 일부만 바꾸기 | `{"status":"완료"}` | `/api/orders/1` | 200과 바뀐 주문 |
| DELETE | 지우기 | 없어요 | `/api/orders/1` | 204, 본문 없음 |

형식이 틀렸거나 품절이거나 없는 메뉴면 400, 없는 주문 번호면 404예요. 둘 다 보내는 쪽이 고쳐요. `orders.json`이 깨졌거나 `return`을 빠뜨리면 500이고, 이때는 서버 코드를 고쳐요(10쪽 표).

## 실습

`~/next-cafe`에 파일 네 개를 만들어요. 먼저 관리 화면(`/admin`)에서 모카가 `품절`이면 눌러서 `판매 중`으로 돌려놔요. 뒤에서 모카를 주문해요.

### 1. `data/orders.json`과 `data/orders.ts`

`data/orders.json`에는 `[]` 두 글자만 적어요. `data/orders.ts`는 네 토막을 위에서부터 이어 적어요. 첫 토막은 `import`와 주문의 타입이에요.

```ts
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { getMenus } from "./menus";

export type OrderItem = {
  menuId: number;
  name: string;
  price: number;
  qty: number;
};

export type OrderStatus = "준비 중" | "완료";

export type Order = {
  id: number;
  customer: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  createdAt: string;
};
```

둘째 토막은 주문 파일을 읽고 쓰는 함수예요. `saveOrders`는 이 파일 안에서만 써서 `export`가 없어요.

```ts
const FILE = path.join(process.cwd(), "data", "orders.json");

export async function getOrders(): Promise<Order[]> {
  const text = await readFile(FILE, "utf8");
  return JSON.parse(text);
}

async function saveOrders(orders: Order[]) {
  await writeFile(FILE, JSON.stringify(orders, null, 2));
}
```

셋째 토막은 주문 더하기예요. 손님이 보낸 메뉴 번호와 수량만 받고, 이름과 가격은 `getMenus()`에서, 주문 번호와 합계와 시각은 여기서 채워요.

```ts
export class OrderError extends Error {}

export async function addOrder(
  customer: string,
  lines: { menuId: number; qty: number }[],
): Promise<Order> {
  const menus = await getMenus();
  const items: OrderItem[] = lines.map(({ menuId, qty }) => {
    const menu = menus.find((m) => m.id === menuId);
    if (!menu) {
      throw new OrderError(`${menuId}번 메뉴는 없어요`);
    }
    if (menu.soldOut) {
      throw new OrderError(`${menu.name}는 지금 품절이에요`);
    }
    return { menuId, name: menu.name, price: menu.price, qty };
  });

  const orders = await getOrders();
  const order: Order = {
    id: Math.max(0, ...orders.map((o) => o.id)) + 1,
    customer,
    items,
    total: items.reduce((sum, i) => sum + i.price * i.qty, 0),
    status: "준비 중",
    createdAt: new Date().toISOString(),
  };
  await saveOrders([...orders, order]);
  return order;
}
```

`class OrderError extends Error {}`는 `Error`를 이어받아 우리가 따로 이름 붙인 오류예요. 파이썬 프로그래밍 15강에서 본 상속과 같은 생각이에요. 실습 2의 `error instanceof OrderError`는 잡은 오류가 이 오류인지 물어요. 그래서 손님이 고칠 일과 서버 고장을 나눌 수 있어요.

넷째 토막은 상태 바꾸기와 지우기예요. 그 번호의 주문이 없으면 `undefined`나 `false`를 돌려줘요.

```ts
export async function updateOrderStatus(
  id: number,
  status: OrderStatus,
): Promise<Order | undefined> {
  const orders = await getOrders();
  const order = orders.find((o) => o.id === id);
  if (!order) {
    return undefined;
  }
  order.status = status;
  await saveOrders(orders);
  return order;
}

export async function deleteOrder(id: number): Promise<boolean> {
  const orders = await getOrders();
  const rest = orders.filter((o) => o.id !== id);
  if (rest.length === orders.length) {
    return false;
  }
  await saveOrders(rest);
  return true;
}
```

### 2. `app/api/orders/route.ts`

`GET`과 `POST`를 만들어요. 우리가 던진 `OrderError`만 400으로 바꾸고, 그 밖의 오류는 다시 던져서 500이 되게 해요.

```ts
import { connection } from "next/server";
import { z } from "zod";
import { addOrder, getOrders, OrderError } from "@/data/orders";

const OrderSchema = z.object({
  customer: z.string().trim().min(1),
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().positive(),
      }),
    )
    .min(1),
});

export async function GET() {
  await connection();
  const orders = await getOrders();
  return Response.json(orders);
}

export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  const result = OrderSchema.safeParse(body);
  if (!result.success) {
    return Response.json(
      { error: "주문 내용을 확인해 주세요" },
      { status: 400 },
    );
  }

  try {
    const order = await addOrder(result.data.customer, result.data.items);
    return Response.json(order, { status: 201 });
  } catch (error) {
    if (error instanceof OrderError) {
      return Response.json({ error: error.message }, { status: 400 });
    }
    throw error;
  }
}
```

### 3. `app/api/orders/[id]/route.ts`

`orders` 폴더 안에 `[id]` 폴더를 만들고 `PATCH`와 `DELETE`를 적어요. `PATCH`는 `status`만 받아요. 다른 값이면 400, 없는 번호면 404예요.

```ts
import { z } from "zod";
import { deleteOrder, updateOrderStatus } from "@/data/orders";

const StatusSchema = z.object({
  status: z.enum(["준비 중", "완료"]),
});

export async function PATCH(
  request: Request,
  { params }: RouteContext<"/api/orders/[id]">,
) {
  const { id } = await params;
  const body = await request.json().catch(() => null);
  const result = StatusSchema.safeParse(body);
  if (!result.success) {
    return Response.json(
      { error: "status는 '준비 중'이나 '완료'여야 해요" },
      { status: 400 },
    );
  }

  const order = await updateOrderStatus(Number(id), result.data.status);
  if (!order) {
    return Response.json({ error: "없는 주문이에요" }, { status: 404 });
  }
  return Response.json(order);
}

export async function DELETE(
  _request: Request,
  { params }: RouteContext<"/api/orders/[id]">,
) {
  const { id } = await params;
  const deleted = await deleteOrder(Number(id));
  if (!deleted) {
    return Response.json({ error: "없는 주문이에요" }, { status: 404 });
  }
  return new Response(null, { status: 204 });
}
```

### 4. 주문 넣고, 바꾸고, 지우기

터미널에서 `curl -i http://localhost:3000/api/orders`로 목록을 먼저 읽어요. `-i`를 붙이면 상태 줄과 헤더도 보여요. 첫 줄이 `HTTP/1.1 200 OK`, `content-type`이 `application/json`이고 맨 아래에 빈 목록 `[]`이 와요.

이제 `http://localhost:3000`을 연 탭에서 F12, Console에 쳐서 주문을 넣고, 바꾸고, 지우고, 일부러 틀리게 보내 봐요.

```js
const headers = { "Content-Type": "application/json" };

const res = await fetch("/api/orders", {
  method: "POST",
  headers,
  body: JSON.stringify({ customer: "하늘", items: [{ menuId: 1, qty: 2 }, { menuId: 3, qty: 1 }] }),
});
console.log(res.status, res.ok, await res.json());

const patched = await fetch("/api/orders/1", { method: "PATCH", headers, body: JSON.stringify({ status: "완료" }) });
console.log(patched.status, (await patched.json()).status);

const deleted = await fetch("/api/orders/1", { method: "DELETE" });
console.log(deleted.status, deleted.ok);

const wrong = JSON.stringify({ customer: "하늘", items: [{ menuId: 1, qty: 0 }] });
const bad = await fetch("/api/orders", { method: "POST", headers, body: wrong });
console.log(bad.status, bad.ok, await bad.json());
```

```
201 true {id: 1, customer: '하늘', items: Array(2), total: 14500, status: '준비 중', …}
200 완료
204 true
POST http://localhost:3000/api/orders 400 (Bad Request)
400 false {error: '주문 내용을 확인해 주세요'}
```

보낸 것은 메뉴 번호와 수량뿐인데 받은 주문에는 합계(4500×2 + 5500)와 상태가 들어 있어요. 객체 앞의 ▶를 누르면 `items`의 이름과 가격, `createdAt`까지 펼쳐져요. 마지막 요청은 `qty`가 0이라 zod에 걸려 400이에요. 빨간 줄은 브라우저가 4xx를 알려 주는 줄이고, `fetch`는 멈추지 않아요. `res.ok`가 `false`인지 직접 확인해야 해요. `npm run dev` 터미널에는 ` POST /api/orders 201 in 216ms`처럼 요청마다 한 줄이 찍혀요.

### 5. curl로 틀린 요청 보내기

품절인 라떼(2번), 없는 9번 메뉴, 정해지지 않은 상태 값, 없는 주문 99번을 차례로 보내요. 다섯째 줄은 4800원짜리 녹차를 100원으로 적어 보낸 주문이고, 그 아래는 방금 넣은 주문을 두 번 지우기, 만들지 않은 메서드 `PUT`이에요.

```bash
curl -i -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"바다","items":[{"menuId":2,"qty":1}]}'
curl -i -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"바다","items":[{"menuId":9,"qty":1}]}'
curl -i -X PATCH http://localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"배달 중"}'
curl -i -X PATCH http://localhost:3000/api/orders/99 -H "Content-Type: application/json" -d '{"status":"완료"}'
curl -i -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"바다","items":[{"menuId":4,"qty":1,"price":100}]}'
curl -i -X DELETE http://localhost:3000/api/orders/1
curl -i -X DELETE http://localhost:3000/api/orders/1
curl -i -X PUT http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{}'
```

상태 번호와 본문만 옮기면 이래요.

```
400 {"error":"라떼는 지금 품절이에요"}
400 {"error":"9번 메뉴는 없어요"}
400 {"error":"status는 '준비 중'이나 '완료'여야 해요"}
404 {"error":"없는 주문이에요"}
201 {"id":1,"customer":"바다","items":[{"menuId":4,"name":"녹차","price":4800,"qty":1}],"total":4800,"status":"준비 중","createdAt":"2026-12-22T13:20:10.009Z"}
204 (본문 없음)
404 {"error":"없는 주문이에요"}
405 (본문 없음)
```

- 100원을 보내도 서버는 메뉴의 4800원을 써요. zod의 `z.object`가 정하지 않은 칸(`price`)을 버려요.
- 주문 번호는 남아 있는 주문의 가장 큰 번호에 1을 더해요. 앞에서 1번을 지워 목록이 비었으니 다시 1번이에요. `201` 응답의 `id`가 1이 아니면 `DELETE` 주소의 끝을 그 번호로 바꿔요.

### 6. Server Action도 POST

마지막으로 13강의 품절 버튼이 보내는 요청을 `curl`로 똑같이 보내 봐요. 브라우저가 Server Action을 부를 때처럼 `/admin`에 `POST`하고, `Next-Action` 헤더에 함수 번호를, 본문에 인자 `[3]`(모카)을 담아요. 함수 번호는 프로젝트마다, dev와 build마다 달라서 내 번호는 `.next/dev/server/app/admin/page/server-reference-manifest.json`에서 `toggleSoldOut` 옆의 값을 찾아 넣어요.

```bash
curl -i -X POST http://localhost:3000/admin -H 'Origin: http://localhost:3000' -H "Next-Action: 406be571c218f12a84db22dce1247201e4cbefabc5" -H "Accept: text/x-component" -H "Content-Type: text/plain;charset=UTF-8" -d '[3]'
```

`HTTP/1.1 200 OK`가 오고, dev 서버에 `POST /admin 200`과 그 요청이 부른 함수 `└─ ƒ toggleSoldOut(3)`이 같이 찍혀요. 관리 화면을 새로고침하면 모카가 품절이에요. 버튼을 누르는 것과 이 `curl`은 서버가 보기에 같은 요청이에요. 한 번 더 보내서 판매 중으로 돌려놔요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `curl -i 주소` | GET을 보내고 상태 줄, 헤더, 본문을 같이 보여 줘요 |
| `curl -i -X POST 주소 -H "Content-Type: application/json" -d '{...}'` | JSON 본문을 담아 POST를 보내요 |
| `curl -i -X PATCH 주소/1 -H "..." -d '{"status":"완료"}'` | 주문 1번의 상태만 바꿔요 |
| `curl -i -X DELETE 주소/1` | 주문 1번을 지워요(204) |
| `Response.json(값, { status: 201 })` | Route Handler에서 JSON과 상태 코드를 돌려줘요 |
| `new Response(null, { status: 204 })` | 본문 없는 응답을 돌려줘요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `405 Method Not Allowed` | 그 주소의 `route.ts`에 그 메서드 함수가 없어요(`POST /api/menus`, `PUT /api/orders`) | 메서드와 주소를 맞추거나 함수를 만들어요 |
| `404 Not Found`와 HTML 본문 | 주소에 `route.ts`가 없어요(13강까지의 `/api/orders`) | 폴더와 파일 이름을 확인해요 |
| `{"error":"주문 내용을 확인해 주세요"}`(400) | zod 검사에 걸렸어요. `JSON.stringify`를 빠뜨리면 본문이 `[object Object]`가 돼요 | 본문을 `JSON.stringify`로 감싸고 `qty`는 1 이상, `items`는 하나 이상 보내요 |
| `TypeError: Failed to execute 'fetch' on 'Window': Request with GET/HEAD method cannot have body.` | `fetch`에 `method`를 빠뜨려서 GET인데 `body`가 있어요 | `method: "POST"`를 적어요 |
| `SyntaxError: Unexpected end of JSON input` | 204 응답에 `res.json()`을 불렀어요 | 204는 `res.status`만 봐요 |
| `Error: No response is returned from route handler` | 함수 안에서 `return`을 빠뜨렸어요. 저장은 됐는데 500이 나가요 | `return Response.json(...)`으로 고쳐요 |
| `SyntaxError: "[object Object]" is not valid JSON`(500) | `request.json()`에 `.catch`가 없어 잘못된 본문이 500이 돼요 | `.catch(() => null)` 뒤 zod로 400을 돌려줘요 |
| `SyntaxError: Unexpected token ']'`(500, `getOrders`) | `orders.json`을 손으로 고치다 JSON이 깨졌어요 | 마지막 쉼표를 지우거나 `[]`로 되돌려요 |
| 손으로 품절을 풀었는데 계속 400 | `getMenus()`가 1시간 저장(7강)이라 옛 메뉴를 봐요 | 관리 화면 버튼(`updateTag`)을 쓰거나 `/api/revalidate/menus`를 열어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/
  start/, root/, cafe-server/api/   14강 끝 모양 next-cafe와 설정 파일, notice.json
  demo.js, axios-run.mjs            실제 요청을 보내 out/에 남겨요
  make_images.py, gen.py            메뉴 그림, 장 생성 (base.py, slides.py, slides2.py)
```

- `PATCH`는 `status`만 `"준비 중"`과 `"완료"`로 바꿔요. 17강, 18강의 주방 화면이 같은 주소를 써요.
- 출력은 실제 Next.js 16.5.1, React 19.3.1, zod 4.6.7, curl, axios 1.22.0을 Node.js v26.14.0에서 실행해 옮겼고 경로와 포트는 `~/next-cafe`, `localhost:3000`으로 바꿔 적었어요. `createdAt`, 걸린 시간, `Next-Action` 번호는 그 실행에서 받은 값이에요.
- 슬라이드의 Network, Console, 편집기, 터미널은 Playwright로 띄운 Chromium 160과 curl에서 받은 실제 값을 옮겨 그린 그림이고, 관리 화면과 404 페이지는 실제 캡처예요. `tools/demo.js`가 작업용 프로젝트를 3107번 포트로 띄워 장면을 차례로 돌리고 `tools/out/`에 남겨요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 13강 · 낙관적 업데이트 (useOptimistic)](../106-next-optimistic) · [커리큘럼](../README.md) · [다음: Next.js 15강 · URL로 검색 상태 관리하기 →](../108-next-url-state)

<!-- /curriculum:nav -->
