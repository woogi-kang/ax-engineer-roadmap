# 풀스택 코드 구조 2강 · 화면, 규칙, 저장 나누기

> 한 번에 10잔까지라고 장바구니 쪽에 적었는데, 주문 API로는 99잔이 들어와요. Next.js 카페 앱의 주문 규칙을 `rules/order.ts` 한 파일로 모으고, 화면과 저장이 그 파일을 부르게 바꿔요. 규칙은 앱을 켜지 않고 0.2초에 시험하고, 메뉴의 저장은 JSON 파일에서 1강의 FastAPI로 바꿔요. 화면 파일은 그대로예요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/220-next-layers/next-layers-slides.html) · [PDF 받기](https://axroadmap.com/decks/220-next-layers/next-layers-slides.pdf) | [풀스택 코드 구조 1강 · 규칙을 웹에서 떼어 내기](../219-fastapi-layers) | [풀스택 코드 구조 3강 · 에이전트와 함께 고치기](../221-agent-layers) |

<!-- /curriculum:top -->

## 학습 목표

- 같은 규칙이 두 파일에 있을 때 무엇이 새는지 `curl`로 보여 줘요.
- 코드를 입구(`app/`), 규칙(`rules/`), 저장(`data/`)으로 나누고, 어느 쪽이 어느 쪽을 부르는지 말해요.
- 규칙을 `node --test`로 시험하고, 규칙 파일이 Next.js를 부르면 ESLint가 막게 해요.
- 화면을 고치지 않고 `data/menus.ts`만 바꿔서 메뉴를 FastAPI에서 받아요.
- 바깥에서 온 모양을 우리 앱의 모양으로 바꾸는 자리를 한 곳에 둬요.
- 나누면 얻는 것과 내는 것을 견주고, 그대로 둘 코드를 골라요.

## 시작하기 전에

- Next.js 19강의 카페 앱을 써요. `~/next-cafe`는 그대로 두고, 같은 모양의 [시작 파일](./start/)을 새 폴더 `~/practice/next-layers`에 풀어요. 메뉴 그림도 들어 있어요.
- Node.js 26을 써요. `node -v`로 확인해요. 다른 버전으로는 돌려 보지 않았어요.
- 4파트에서 1강의 카페 API가 `http://127.0.0.1:8000`에 켜져 있어야 해요. 1강을 마쳤다면 `~/practice/cafe-layers`에서 `uv run fastapi run`을 켜요. `my-pg`와 `my-redis` 컨테이너도 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- 1강을 건너뛰었다면 [1강의 실습 1단계](../219-fastapi-layers/#실습)만 하고 `~/practice/cafe-layers`에서 `uv run fastapi run`을 켜요. 1강의 시작 파일에도 똑같은 `/menus`가 있어요. FastAPI 19강의 `~/cafe-api`를 켜도 돼요. 그때는 8단계의 `layers_demo`를 `shop_demo`로, `-n 2`를 `-n 0`으로 바꿔 쳐요.
- 터미널을 세 개 써요. 하나는 `npm run dev`, 하나는 카페 API, 하나는 명령을 치는 곳이에요. Windows는 Git Bash에서 쳐요. `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.
- 이 교안의 출력은 Linux에서 받은 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요. 브라우저 단추 대신, 화면이 보내는 것과 같은 요청을 보내서 확인했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 규칙이 두 벌일 때 | 3~6 | 장바구니에만 적은 10잔, API로 들어온 99잔, 품절은 왜 안 샜는지 |
| 2 · 세 칸으로 나누기 | 7~15 | 입구 세 가지, 화살표의 방향, `rules/order.ts`, 두 길 모두 막기 |
| 3 · 규칙만 따로 시험하기 | 16~22 | `node --test`, 설정 두 곳, 일부러 고장 내기, ESLint |
| 4 · 저장만 바꾸기 | 23~30 | `getMenus`의 속만 바꾸기, `openapi-typescript`, 반만 옮겼을 때, 상태의 이름 |
| 5 · 언제 나누나요 | 31~34 | 규칙의 주인, 얻은 것과 낸 것, 그대로 둔 곳, 다른 나누기 |
| 정리 | 35~36 | 막힐 때 보는 표, 한 장 정리 |

## 핵심 개념

### 안쪽은 바깥쪽을 몰라요 (7~9쪽)

```
입구 app/                 규칙 rules/order.ts        저장 data/
page.tsx                  10잔까지, 품절, 합계        orders.ts, menus.ts
Server Action      ───▶                        ◀───  파일이나 API에서
Route Handler                                        읽고 써요
```

- 입구는 받은 것을 꺼내고 답을 만들어요. Server Action은 `FormData`를, Route Handler는 JSON을 꺼내요.
- 규칙에는 가게가 정한 것만 있어요. Next.js도 파일도 데이터베이스도 몰라요. 필요한 메뉴 목록은 인자로 받아요.
- 저장은 읽고 써요. 바깥에서 온 모양을 우리 모양으로 바꾸는 일도 여기서 해요.

규칙에서 나가는 화살표는 없어요. 그래서 화면이 바뀌어도, 저장이 바뀌어도 규칙은 그대로예요. 메뉴를 읽을 때처럼 입구가 저장을 부르는 것은 괜찮아요. 규칙이 바깥을 부르는 것만 막아요.

### 규칙은 하나, 말하는 방법은 둘 (13~15쪽)

두 입구가 `OrderSchema` 하나를 부르지만 답은 달라요. 장바구니는 어느 칸이 왜 틀렸는지 돌려주고, 주문 API는 한 문장과 400을 돌려줘요. 무엇이 안 되는지는 규칙이, 어떻게 말할지는 입구가 정해요. 규칙 파일은 브라우저에서도 돌아서 `CartList`의 합계도 `sumItems`를 써요. 장바구니의 10잔 검사는 Server Action이라 서버에서 돌아요. 화면에 검사를 더해도 손님을 돕는 용도이고, 받을지는 서버가 정해요.

### 설정 두 줄의 뜻 (18쪽)

| 설정 | 없으면 |
| --- | --- |
| `package.json`의 `"type": "module"` | 시험은 돌지만 `Module type … is not specified` 경고가 나와요. `import`를 쓰는 파일이라고 Node.js에 알려 주는 줄이에요 |
| `tsconfig.json`의 `"allowImportingTsExtensions": true` | `npx tsc`가 `TS5097` 오류를 내요. Node.js는 `./order.ts`처럼 확장자까지 적어야 파일을 찾는데, TypeScript는 이것을 원래 허락하지 않아요 |

### 저장을 옮길 때는 읽기와 쓰기를 함께 (28~29쪽)

`getMenus`만 카페 API로 바꾸면 관리 화면의 품절 버튼은 여전히 `menus.json`에 적어요. 오류 없이 품절인 모카가 팔려요. 쓰는 함수를 아직 못 옮기면 오류를 던져서 막아 둬요.

### 언제 나누나요? (31~34쪽)

입구가 둘 이상이거나 규칙이 늘어날 때 나눠요. 메뉴 이름과 가격 검사는 관리 화면 하나만 쓰니 `app/admin/actions.ts`에 그대로 뒀어요. 나누면 주문 하나를 이해하려고 여는 파일이 늘어요.

## 실습

### 1. 시작 파일 켜기

```bash
mkdir -p ~/practice/next-layers
unzip -o ~/Downloads/220-next-layers-start.zip -d ~/practice/next-layers
cd ~/practice/next-layers
cp .env.example .env.local
npm install
npm run dev
```

설치할 때 `npm warn ERESOLVE`가 길게 나와요. ESLint 버전 안내라서 그대로 둬도 돼요.

### 2. 장바구니 쪽에만 10잔 적기

`app/cart/actions.ts`에서 `qty` 줄을 고쳐요.

```ts
qty: z.number().int().positive().max(10, "한 번에 1잔부터 10잔까지예요"),
```

`http://localhost:3000/menu`에서 모카의 `+`를 11번 누르고, `/cart`에서 이름을 적고 주문해요. "한 번에 1잔부터 10잔까지예요"가 보여요. 이번에는 다른 터미널에서 `cd ~/practice/next-layers`를 치고 주문 API로 99잔을 보내요.

```bash
curl -s -w '\nHTTP %{http_code}\n' localhost:3000/api/orders -H 'Content-Type: application/json' -d '{"customer":"하늘","items":[{"menuId":3,"qty":99}]}'
grep -rn 'const OrderSchema' app
```

`HTTP 201`이고 합계가 544,500원이에요. `OrderSchema`는 두 파일에서 나와요.

### 3. 규칙을 한 파일로 모으기

`rules` 폴더를 만들고 `rules/order.ts`를 적어요.

```ts
import { z } from "zod";

export const MAX_QTY = 10;

export type OrderStatus = "준비 중" | "완료";

export type OrderLine = { menuId: number; qty: number };

export type OrderItem = OrderLine & { name: string; price: number };

type MenuInfo = { id: number; name: string; price: number; soldOut: boolean };

const qtyMessage = `한 번에 1잔부터 ${MAX_QTY}잔까지예요`;

export const OrderSchema = z.object({
  customer: z.string().trim().min(1, "주문하는 분 이름을 적어 주세요"),
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().min(1, qtyMessage),
      }),
      "장바구니 내용을 읽지 못했어요",
    )
    .min(1, "장바구니가 비어 있어요")
    .refine(
      (lines) => lines.reduce((sum, i) => sum + i.qty, 0) <= MAX_QTY,
      qtyMessage,
    ),
});

export class OrderError extends Error {}

export function fillItems(lines: OrderLine[], menus: MenuInfo[]): OrderItem[] {
  return lines.map(({ menuId, qty }) => {
    const menu = menus.find((m) => m.id === menuId);
    if (!menu) {
      throw new OrderError(`${menuId}번 메뉴는 없어요`);
    }
    if (menu.soldOut) {
      throw new OrderError(`${menu.name}는 지금 품절이에요`);
    }
    return { menuId, name: menu.name, price: menu.price, qty };
  });
}

export function sumItems(items: { price: number; qty: number }[]): number {
  return items.reduce((sum, i) => sum + i.price * i.qty, 0);
}
```

2단계의 `max(10)`은 메뉴 하나의 잔 수만 봐요. 장바구니에는 메뉴가 여러 개라 여기서는 `refine`으로 잔 수를 더해서 봐요. `refine`은 적은 조건이 참이 아니면 뒤의 문구를 돌려줘요.

이제 다섯 파일에서 옮긴 코드를 지우고 이 파일을 불러요.

| 파일 | 지울 것 | 더할 것 |
| --- | --- | --- |
| `app/cart/actions.ts` | `const OrderSchema = …` 전체, `OrderError` import | `import { OrderError, OrderSchema } from "@/rules/order";` |
| `app/api/orders/route.ts` | `const OrderSchema = …` 전체, `zod` import, `OrderError` import | `import { OrderError, OrderSchema } from "@/rules/order";` |
| `components/CartList.tsx` | `items.reduce(…)` | `import { sumItems } from "@/rules/order";`, `const total = sumItems(items);` |
| `lib/order-api.ts` | `OrderStatus` import | `import type { OrderStatus } from "@/rules/order";` |
| `data/orders.ts` | `OrderItem`, `OrderStatus`, `OrderError` | 아래 코드 |

`actions.ts`의 `zod` import는 남겨요. `z.flattenError`가 써요. `data/orders.ts`는 `import { getMenus }` 줄 위에 이것을 더해요.

```ts
import {
  fillItems,
  sumItems,
  type OrderItem,
  type OrderLine,
  type OrderStatus,
} from "@/rules/order";
```

`addOrder`는 세 곳을 고쳐요. 둘째 인자를 `lines: OrderLine[]`로 적고, `const menus`부터 `items`를 만드는 `map`이 끝나는 데까지를 이 한 줄로 바꾸고, `total`은 `sumItems(items)`로 적어요.

```ts
  const items = fillItems(lines, await getMenus());
```

`npx tsc --noEmit`이 아무 말도 안 하면 다 옮긴 거예요. 2단계의 `curl`을 다시 쳐요. `HTTP 400`이에요. `99`를 `2`로 바꾸면 `HTTP 201`이고, 거기서 `menuId`까지 `2`로 바꾸면 라떼가 품절이라고 나와요. 장바구니도 11잔을 전처럼 막아요.

### 4. 규칙만 시험하기

`rules/order.test.ts`를 만들어요.

```ts
import assert from "node:assert/strict";
import test from "node:test";
import { fillItems, OrderError, OrderSchema, sumItems } from "./order.ts";

const menus = [
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
];

test("품절이면 막아요", () => {
  assert.throws(() => fillItems([{ menuId: 2, qty: 1 }], menus), OrderError);
});

test("가격은 메뉴에서 채워요", () => {
  assert.equal(sumItems(fillItems([{ menuId: 3, qty: 2 }], menus)), 11000);
});

test("11잔은 막아요", () => {
  const body = { customer: "하늘", items: [{ menuId: 3, qty: 11 }] };
  assert.equal(OrderSchema.safeParse(body).success, false);
});

test("모두 더해 20잔이어도 막아요", () => {
  const items = [
    { menuId: 3, qty: 10 },
    { menuId: 1, qty: 10 },
  ];
  const body = { customer: "하늘", items };
  assert.equal(OrderSchema.safeParse(body).success, false);
});
```

`package.json`의 `"private": true,` 아래에 `"type": "module",`을 더하고, `"lint": "eslint"` 뒤에 쉼표를 붙인 다음 `"test": "node --test rules/"`를 적어요. `tsconfig.json`의 `"noEmit": true,` 아래에는 `"allowImportingTsExtensions": true,`를 더해요.

```bash
npm test
npx tsc --noEmit
```

`pass 4`가 나와요. `rules/order.ts`의 `if (menu.soldOut)`을 `if (false)`로 바꿔 다시 돌리면 "품절이면 막아요"가 실패해요. 편집기가 `menu.name`에 빨간 줄을 그어도 그대로 둬요. 확인했으면 되돌려요.

### 5. 규칙이 바깥을 부르지 못하게 하기

`eslint.config.mjs`의 `...nextTs,` 아래에 더해요. `rules` 폴더에만 걸리고, 여기 적은 이름만 막아요.

```js
  {
    files: ["rules/**/*.ts"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          patterns: [
            {
              group: ["next", "react", "react-dom", "@/*", "../*", "fs", "node:fs"],
              message: "규칙은 화면과 저장을 몰라요",
            },
          ],
        },
      ],
    },
  },
```

`rules/order.ts` 맨 위에 `import { updateTag } from "next/cache";`를 더하고 `npx eslint rules`를 쳐요. "규칙은 화면과 저장을 몰라요"가 보여요. 더한 줄은 지워요.

### 6. 카페 API의 모양 받아 오기

카페 API가 켜져 있는지 보고 타입을 만들어요.

```bash
curl -s localhost:8000/menus
npm install -D openapi-typescript
npx openapi-typescript http://127.0.0.1:8000/openapi.json -o lib/cafe-api.d.ts
```

### 7. 메뉴 읽기 바꾸기

`data/menus.ts`의 `next/cache` import 아래에 `import type { components } from "@/lib/cafe-api";`를 더하고, `export type Menu = {…};` 아래에 이 코드를 더해요.

```ts
type ApiMenu = components["schemas"]["Menu"];

const IMAGES = ["americano", "latte", "mocha", "greentea"];

function toMenu(menu: ApiMenu): Menu {
  return { ...menu, image: `/images/${IMAGES[menu.id - 1] ?? "new"}.jpg` };
}
```

`getMenus`는 이름과 돌려주는 모양을 두고 속만 바꿔요.

```ts
export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("카페 API에 메뉴를 물어요");
  const res = await fetch(`${process.env.CAFE_API_URL}/menus`);
  if (!res.ok) {
    throw new Error(`메뉴 응답 오류: ${res.status}`);
  }
  const menus: ApiMenu[] = await res.json();
  return menus.map(toMenu);
}
```

마지막 줄을 `return menus;`로 바꿔 `npx tsc --noEmit`을 치면 `Property 'image' is missing`이 나와요. 보고 되돌려요. `/menu`를 새로 고치면 `npm run dev` 터미널에 "카페 API에 메뉴를 물어요"가 보여요.

이제 `/admin`에서 모카를 품절로 바꾸고, 2단계의 `curl`에서 `99`를 `1`로 바꿔 쳐요. `HTTP 201`이에요. 버튼은 `menus.json`에 적었고 주문은 카페 API를 읽었어요. 쓰는 함수 두 개를 닫아요. `FILE`, `readMenus`, 맨 위의 `node:fs/promises`와 `node:path` import는 이제 안 쓰니 지워요.

```ts
export async function addMenu(name: string, price: number): Promise<Menu> {
  throw new Error(`${name}(${price}원) 추가는 카페 API에서 해요`);
}

export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  throw new Error(`${id}번 메뉴의 품절은 카페 API에서 바꿔요`);
}
```

품절 버튼을 다시 누르면 화면에 "서버에 저장하지 못해서 되돌렸어요"가 나와요.

### 8. 정말 카페 API를 쓰는지 확인하기

모카의 값을 바꾸고 두 앱의 캐시를 비워요.

```bash
docker exec my-pg psql -U postgres -d layers_demo -c "UPDATE menus SET price = 6000 WHERE name = '모카'"
docker exec my-redis redis-cli -n 2 del menus
curl -s localhost:3000/api/revalidate/menus
```

2단계의 `curl`로 모카 2잔을 주문하면 합계가 12,000원이에요. 첫 줄의 `6000`을 `5500`으로 바꿔 세 줄을 다시 쳐서 되돌려요.

끝으로 모두 돌려요. `npm run build`를 하는 동안에도 카페 API가 켜져 있어야 해요.

```bash
npm test
npm run lint
npx tsc --noEmit
npm run build
```

### 변형: 한 번에 12잔까지

`rules/order.ts`의 `MAX_QTY`를 12로 바꾸고 `npm test`를 돌려요. 어느 시험이 왜 걸리는지 보고, 그 시험의 숫자와 이름을 새 규칙에 맞게 고쳐요. 장바구니와 API는 고칠 것이 없어요. 4강에서 이 코드를 이어 쓰니 `MAX_QTY`와 시험을 모두 원래대로 되돌려요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm test` | `rules/`의 시험만 돌리기. 앱을 켜지 않아도 돼요 |
| `npx eslint rules` | 규칙 파일이 막아 둔 이름을 부르는지 보기 |
| `npx tsc --noEmit` | 타입이 맞는지만 보기 |
| `npx openapi-typescript 주소 -o 파일` | FastAPI의 `/openapi.json`으로 타입 만들기 |
| `curl localhost:3000/api/revalidate/menus` | Next.js가 담아 둔 메뉴 비우기 |
| `docker exec my-redis redis-cli -n 2 del menus` | 카페 API가 담아 둔 메뉴 비우기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| 99잔이 여전히 201이에요 | `route.ts`에 옛 `OrderSchema`가 남았어요 | 두 입구 모두 `@/rules/order`에서 불러오기 |
| `TS5097 … '.ts' extension` | 시험 파일에서 확장자를 적었어요 | `tsconfig.json`에 `allowImportingTsExtensions` |
| `Cannot find module '…/next/cache'` | 규칙 파일이 Next.js를 불러요 | 그 줄을 입구로 옮기기 |
| `TypeError: fetch failed`와 `ECONNREFUSED` | 카페 API가 꺼져 있어요 | `~/practice/cafe-layers`에서 `uv run fastapi run` |
| `Failed to parse URL from undefined/menus` | `.env.local`에 주소가 없어요 | `CAFE_API_URL`을 적고 `npm run dev` 다시 켜기 |
| 메뉴를 바꿨는데 화면이 그대로예요 | 캐시에 옛 메뉴가 있어요 | `/api/revalidate/menus` 열기. 카페 API의 캐시는 60초 뒤에 비워져요 |

## 강사용

<details>
<summary>자료 다시 만들기</summary>

끝 코드는 `tools/end`에 있어요(그림은 `start/public`과 같아서 뺐어요). `demo.py`는 `start`를 `/tmp/next-layers-demo`에 복사해 실습 순서대로 돌리고 `tools/out/res.json`에 적어요. 1강의 끝 코드를 8020번에 켜 두고 돌려요.

```bash
API=http://127.0.0.1:8020 API_DB=layers2_demo API_REDIS=4 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides next-layers-slides.html
```

- 버전: Node.js 26.15.1, Next.js 16.5.1, React 19.3.1, zod 4.6.7, zustand 5.1.1, TypeScript 5.9.3, ESLint 10.17.0, openapi-typescript 7.13.0. 2026년 12월 30일에 Linux에서 돌렸어요. 화면에는 8000번, `layers_demo`, `/Users/haneul`로 바꿔 적었어요.
- 장바구니와 품절 버튼은 브라우저로 누르지 않았어요. 화면이 보내는 것과 같은 Server Action 요청을 `tools/action.sh`로 보냈어요. 단추 누르기와 슬라이드 움직임은 수업 전에 한 번 확인해요.
- 근거: Next.js 공식 문서의 [데이터 보안](https://nextjs.org/docs/app/guides/data-security)과 [프로젝트 구조](https://nextjs.org/docs/app/getting-started/project-structure)는 설치된 `next` 패키지의 `dist/docs`에서 같은 글을 읽었어요. ESLint, TypeScript, Node.js의 동작은 모두 직접 돌려서 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 풀스택 코드 구조 1강 · 규칙을 웹에서 떼어 내기](../219-fastapi-layers) · [커리큘럼](../README.md) · [다음: 풀스택 코드 구조 3강 · 에이전트와 함께 고치기 →](../221-agent-layers)

<!-- /curriculum:nav -->
