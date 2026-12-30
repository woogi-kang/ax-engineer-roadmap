# Next.js 21강 · E2E 테스트

> 숨은 칸의 이름 하나를 바꿨더니 손님이 아무도 주문을 못 해요. 그런데 `npm run build`도, 타입 검사도, ESLint도 통과해요. 이번에는 코드로 진짜 브라우저를 열어서 메뉴를 찾고, 담고, 주문하고, 주문 현황까지 가 봐요. Playwright로 테스트 네 개를 쓰고, 두 번 돌리면 실패하는 문제를 고치고, 일부러 고장을 내서 무엇을 잡는지 확인해요. 실습은 19강까지 만든 `~/next-cafe`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/223-next-e2e/next-e2e-slides.html) · [PDF 받기](https://axroadmap.com/decks/223-next-e2e/next-e2e-slides.pdf) | [Next.js 20강 · 로그인과 권한](../177-auth-session) | [Supabase 1강 · Supabase 소개](../113-supabase-intro) |

<!-- /curriculum:top -->

## 학습 목표

- 빌드와 타입 검사가 통과해도 주문이 안 될 수 있는 까닭을 예로 들어 설명해요.
- `playwright.config.ts`의 `webServer`에 필요한 서버를 모두 적어 명령 한 줄로 테스트를 돌려요.
- 손님 한 명이 주문하는 길을 `goto`, `getByRole`, `fill`, `click`, `expect`로 써요.
- `isVisible()`과 `await expect(...).toBeVisible()`의 차이를 말하고, 기다려야 하는 자리에 맞게 써요.
- 테스트가 쓰는 주문 파일을 따로 두고 `beforeEach`에서 비워, 몇 번을 돌려도 결과가 같게 해요.
- 실패한 테스트의 기록을 `show-trace`로 열어 그 순간의 화면에서 원인을 좁혀요.
- 단위 테스트로 볼 것과 E2E 테스트로 볼 것을 나눠요.

## 시작하기 전에

- 19강의 끝 모양 `~/next-cafe`에서 시작해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 덮어써요. 폴더부터 없으면 [19강의 시작하기 전에](../112-next-cafe-order)에 적힌 차례대로 만들고, 이 강의의 시작 파일을 덮어써요.
- `data/menus.json`에 메뉴가 네 개(아메리카노 4500원, 품절인 라떼, 모카 5500원, 녹차)인지 봐요. 12강과 13강에서 메뉴를 더하거나 품절을 바꿨다면 시작 파일의 `data/menus.json`으로 바꿔요. 테스트가 이 메뉴를 보고 눌러요.
- 시작 파일에는 빈 `data/orders.json`도 있어요. 전부 덮어쓰면 넣어 둔 주문이 사라지니, 남기고 싶으면 먼저 복사해 둬요.
- `~/cafe-server`가 `~/next-cafe`와 나란히 있어야 해요. 공지(`api/notice.json`)를 주는 파이썬 서버예요. 켜 두지 않아도 돼요. 테스트가 켜고 꺼요.
- 브라우저를 내려받아요. 인터넷이 느리면 실습 1의 명령 두 줄을 미리 쳐 둬요.
- 11강의 Server Action, 14강의 주문 API, 15강의 찾기 주소, 17강과 18강의 주문 현황과 완료 처리를 배운 것으로 써요.
- [React 15강](../222-react-testing)의 `getByRole`, `getByText`, `beforeEach`가 다시 나와요. 안 들었어도 처음부터 하나씩 적어요.
- 다루지 않아요: 여러 종류의 브라우저, 화면 사진 비교, Cypress 같은 다른 도구, GitHub Actions에서 돌리기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 빌드는 되는데 | 3~6 | 장바구니가 비었다고 나오는 화면, 통과하는 빌드와 타입 검사와 ESLint, 두 파일이 약속한 이름, E2E가 지나는 길 |
| 2 · 브라우저를 여는 테스트 | 7~11 | Playwright와 브라우저 받기, `playwright.config.ts`의 `webServer`, 품절 테스트, 돌리기, 명령 한 줄이 하는 다섯 가지 일 |
| 3 · 손님 한 명의 길 | 12~16 | 찾고 두 잔 담기, 주문하고 주문 현황 보기, 버튼이 셋일 때, 같은 값이 두 곳일 때, `isVisible()`과 `toBeVisible()` |
| 4 · 테스트끼리 안 섞이게 | 17~20 | 두 번째에 실패하는 테스트, `ORDERS_FILE`로 파일 나누기, `beforeEach`로 비우기, 한꺼번에 돌리면 섞이는 주문 |
| 5 · 손님이 가는 다른 길 | 21~24 | 이름을 비운 주문과 API 확인, 손님과 사장님 브라우저 두 개, 꺼진 공지 서버, 서버 컴포넌트와 E2E |
| 6 · 실제 상황 | 25~28 | 고장 잡기, 기록 열어 보기, 고장 세 가지와 테스트 네 개, 몇 개나 쓸지 |
| 정리 | 29~31 | 막혔을 때 보는 표, 언제 쓰는지, 한 장 요약 |

## 핵심 개념

### 빌드가 통과했는데 왜 주문이 안 되나요

`OrderForm`은 장바구니를 숨은 칸에 담아 보내요. 서버의 `actions.ts`는 `formData.get("items")`로 꺼내요. 숨은 칸의 이름을 `cart`로 바꾸면 서버는 `items`를 못 찾고 빈 장바구니로 알아요. 두 이름은 서로 다른 파일에 있고, 타입스크립트에게는 둘 다 그냥 글자라서 어긋난 것을 몰라요.

이런 고장은 화면과 서버를 함께 켜고 눌러 봐야 보여요. 손님이 지나는 길을 끝에서 끝까지 보는 테스트를 E2E(End to End) 테스트라고 해요.

| | 단위 테스트 (React 15강) | E2E 테스트 (오늘) |
| --- | --- | --- |
| 화면 | 가짜 화면 jsdom | 진짜 브라우저 |
| 서버의 답 | 우리가 적어 줘요 | 진짜 서버가 줘요 |
| 잘 잡는 것 | 계산, 조건, 오류 안내 | 폼과 서버의 약속, CSS로 숨은 버튼, 화면 이동 |
| 걸린 시간 | 7개에 1.25초 | 빌드까지 4개에 16초 |

### 언제까지 기다리나요

주문하기를 누르면 서버가 답할 때까지 잠깐 걸려요. `isVisible()`은 부르는 순간에 한 번만 봐요. 그래서 주문이 잘 돼도 "없다"고 답할 수 있어요. `await expect(...).toBeVisible()`은 나타날 때까지 5초 동안 다시 봐요. 나타나면 바로 다음 줄로 가요. 몇 초를 무조건 쉬는 코드는 쓰지 않아요.

### 왜 글이 두 개라고 하나요

링크로 화면을 옮기면 Next.js가 앞 화면을 지우지 않고 숨겨 둘 때가 있어요(7강의 Cache Components). `getByText`는 숨은 글까지 세고, `getByRole`은 숨은 것을 빼고 찾아요. 그래서 버튼과 링크는 `getByRole`로 찾고, 값은 `합계 9000원`처럼 앞의 글자까지 적어요.

React 15강의 `getByText`는 글 전체가 같아야 찾지만, Playwright의 `getByText`는 일부만 같아도 찾아요. 전체가 같은 것만 찾으려면 `{ exact: true }`를 붙여요. 5번 실습에서 "완료"라는 글만 정확히 찾을 때 이렇게 써요.

### 왜 두 번째에 실패하나요

테스트마다 브라우저는 새로 열려서 장바구니가 비어 있어요. 하지만 서버가 파일에 적은 주문은 남아요. 처음에는 "1번 주문을 받았어요"가 나오고, 다시 돌리면 "2번 주문을 받았어요"가 나와서 실패해요.

파일을 비우면 되지만 `data/orders.json`에는 내가 연습하며 넣은 주문도 있어요. 그래서 테스트가 켠 서버만 `orders.e2e.json`을 쓰게 하고, 그 파일만 비워요. 데이터베이스를 쓰는 서비스라면 테스트용 데이터베이스를 따로 두는 것과 같아요.

### 무엇을 E2E로 쓰나요

멈추면 손님이 주문을 못 하거나 가게가 돈을 못 받는 길 서너 개만 골라요. 서버를 켜고 브라우저를 여느라 느리고, 실패했을 때 원인을 한 번 더 찾아야 하거든요. 계산이나 조건은 단위 테스트로 촘촘하게 봐요.

`MenuPage`처럼 `async`가 붙은 서버 컴포넌트는 React 15강의 `render`로 그릴 수 없어요. Next.js 공식 문서도 이런 컴포넌트는 E2E로 보라고 권해요.

## 실습

테스트를 다 쓴 파일은 [완성 파일](./project/)에 있어요. 먼저 직접 쓰고 막힐 때만 봐요.

### 1. Playwright를 설치하고 서버를 적어요 (7~8쪽)

```bash
cd ~/next-cafe
npm install -D @playwright/test
npx playwright install chromium
```

`next-cafe` 폴더에 `playwright.config.ts`를 만들어요. 개발 서버 대신 빌드한 앱을 켜요. 손님이 보는 것이 빌드한 앱이라서예요.

```ts
import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  use: {
    baseURL: "http://localhost:3002",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: "uv run python -m http.server 8000",
      cwd: "../cafe-server",
      url: "http://localhost:8000/api/notice.json",
      reuseExistingServer: true,
    },
    {
      command: "npm run build && npm run start -- -p 3002",
      url: "http://localhost:3002",
      timeout: 120_000,
    },
  ],
});
```

`.gitignore` 맨 아래에 더해요.

```
# playwright
/test-results/
/playwright-report/
/data/orders.e2e.json
```

### 2. 첫 테스트를 돌려요 (9~11쪽)

`e2e` 폴더를 만들고 `e2e/order.spec.ts`를 써요.

```ts
import { expect, test } from "@playwright/test";

test("품절인 라떼에는 담는 버튼이 없어요", async ({ page }) => {
  await page.goto("/menu?q=라떼");
  await expect(page.getByText("오늘은 품절이에요")).toBeVisible();
  await expect(page.getByRole("button", { name: "+" })).toHaveCount(0);
});
```

```bash
npx playwright test
```

```
Running 1 test using 1 worker

  ✓  1 e2e/order.spec.ts:3:1 › 품절인 라떼에는 담는 버튼이 없어요 (594ms)

  1 passed (9.2s)
```

빌드부터 하느라 처음에는 조금 걸려요. `[WebServer]`로 시작하는 줄이 섞여 나오면 서버가 남긴 말이니 넘겨요. `--headed`를 붙이면 창이 뜨고, `--ui`를 붙이면 돌린 뒤 한 걸음씩 되돌려 볼 수 있어요.

### 3. 손님 한 명의 길을 써요 (12~16쪽)

`order.spec.ts` 아래에 더해요.

```ts
test("아메리카노 두 잔을 주문하면 주문 현황에 떠요", async ({ page }) => {
  await page.goto("/menu");
  await page.getByPlaceholder("메뉴 이름으로 찾기").fill("아메리카노");
  const plus = page.getByRole("button", { name: "+" });
  await expect(plus).toHaveCount(1);
  await plus.click();
  await plus.click();

  await page.getByRole("link", { name: "장바구니 2잔" }).click();
  await expect(page.getByText("합계 9000원")).toBeVisible();
  await page.getByPlaceholder("주문하는 분 이름").fill("하늘");
  await page.getByRole("button", { name: "주문하기" }).click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();

  await page.getByRole("link", { name: "주문 현황 보기" }).click();
  await expect(page.getByText("하늘 님 · 아메리카노 2잔")).toBeVisible();
});
```

```bash
npx playwright test
```

두 개가 통과하면 같은 명령을 한 번 더 쳐요. 이번에는 "아메리카노 두 잔"이 실패해요. 19강에서 넣어 본 주문이 파일에 남아 있으면 처음부터 실패해요. 까닭이 같으니 그대로 4번으로 가요. `data/orders.json`을 열어 하늘이라는 손님이 들어 있는지 봐요.

### 4. 테스트용 주문 파일을 나눠요 (17~20쪽)

`data/orders.ts`의 `const FILE` 줄을 이렇게 바꿔요.

```ts
const FILE = path.join(
  process.cwd(),
  "data",
  process.env.ORDERS_FILE ?? "orders.json",
);
```

`playwright.config.ts`에서 우리 앱을 켜는 칸의 `url` 아래에 한 줄을 더해요.

```ts
      env: { ORDERS_FILE: "orders.e2e.json" },
```

`order.spec.ts`의 맨 위를 이렇게 바꿔요.

```ts
import { writeFile } from "node:fs/promises";
import { expect, test } from "@playwright/test";

test.beforeEach(async () => {
  await writeFile("data/orders.e2e.json", "[]");
});
```

이제 두 번, 세 번 돌려도 통과해요. `data/orders.json`에 들어간 하늘의 주문은 `/admin/orders`에서 보거나 파일에서 직접 지워요. 내 주문이 섞여 있으니 통째로 비우지 않아요.

### 5. 다른 길 두 개를 더해요 (21~24쪽)

```ts
test("이름을 비우면 주문이 저장되지 않아요", async ({ page, request }) => {
  await page.goto("/menu?q=모카");
  await page.getByRole("button", { name: "+" }).click();
  await page.getByRole("link", { name: "장바구니 1잔" }).click();
  await page.getByRole("button", { name: "주문하기" }).click();
  await expect(page.getByText("주문하는 분 이름을 적어 주세요")).toBeVisible();

  const res = await request.get("/api/orders");
  expect(await res.json()).toEqual([]);
});

test("사장님이 완료로 바꾸면 손님 화면도 바뀌어요", async ({
  page,
  browser,
  request,
}) => {
  await request.post("/api/orders", {
    data: { customer: "바다", items: [{ menuId: 3, qty: 1 }] },
  });
  await page.goto("/orders");
  await expect(page.getByText("준비 중")).toBeVisible();

  const owner = await browser.newPage();
  await owner.goto("/admin/orders");
  await owner.getByRole("button", { name: "완료로 바꾸기" }).click();
  await expect(page.getByText("완료", { exact: true })).toBeVisible({
    timeout: 8000,
  });
  await owner.close();
});
```

```bash
npx playwright test
```

```
Running 4 tests using 1 worker

  ✓  1 e2e/order.spec.ts:8:1 › 품절인 라떼에는 담는 버튼이 없어요 (590ms)
  ✓  2 e2e/order.spec.ts:14:1 › 아메리카노 두 잔을 주문하면 주문 현황에 떠요 (808ms)
  ✓  3 e2e/order.spec.ts:32:1 › 이름을 비우면 주문이 저장되지 않아요 (467ms)
  ✓  4 e2e/order.spec.ts:43:1 › 사장님이 완료로 바꾸면 손님 화면도 바뀌어요 (5.5s)

  4 passed (16.0s)
```

### 6. 앱을 고장 내 봐요 (25~27쪽)

하나씩 바꾸고 `npx playwright test`를 돌린 다음 되돌려요. 돌리기 전에 어느 테스트가 실패할지 먼저 적어 봐요.

| 번호 | 파일 | 이렇게 바꿔요 | 실패하는 테스트 |
| --- | --- | --- | --- |
| 1 | `components/OrderForm.tsx` | `name="items"`를 `name="cart"`로 | 두 잔 주문 |
| 2 | `components/QtyButton.tsx` | 맨 바깥 `div`의 `className` 앞에 `hidden ` 넣기 | 두 잔 주문, 빈 이름 |
| 3 | `lib/order-api.ts` | `fetch("/api/orders")`를 `fetch("/api/order")`로 | 두 잔 주문, 사장님 |

1번을 고장 냈을 때 출력 아래쪽에 `npx playwright show-trace`로 시작하는 줄이 있어요. 그대로 복사해서 쳐요. 왼쪽 목록에서 마지막 빨간 줄을 고르면 "장바구니가 비어 있어요"가 뜬 화면이 보여요.

다 했으면 세 곳을 모두 되돌리고 한 번 더 돌려요.

```bash
npx playwright test
```

더 해 보고 싶으면 "모카를 담았다가 장바구니에서 빼면 장바구니가 비어 있어요가 나와요"라는 테스트를 써 봐요. 담고, 장바구니로 가고, 빼기를 누르고, 글을 확인하면 돼요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npx playwright install chromium` | 테스트가 열 브라우저를 받아요 |
| `npx playwright test` | 서버를 켜고 테스트를 모두 돌린 다음 꺼요 |
| `npx playwright test -g "두 잔을"` | 이름에 그 글자가 든 테스트만 돌려요 |
| `npx playwright test --headed` | 브라우저 창을 띄우고 돌려요 |
| `npx playwright test --ui` | 돌린 뒤 한 걸음씩 되돌려 봐요 |
| `npx playwright show-trace 파일` | 실패한 순간의 화면을 다시 봐요 |
| `await page.goto("/menu")` | 주소를 열어요 |
| `page.getByRole("button", { name: "주문하기" })` | 역할과 글자로 찾아요 |
| `await expect(찾은 것).toBeVisible()` | 보일 때까지 5초 기다려요 |
| `await request.get("/api/orders")` | 화면 없이 서버에 바로 물어요 |
| `await browser.newPage()` | 다른 사람의 브라우저를 하나 더 열어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `browserType.launch: Executable doesn't exist at ...` | 브라우저를 안 받았어요 | `npx playwright install chromium`을 한 번 쳐요 |
| `http://localhost:3002 is already used` | 3002번을 다른 서버가 쓰고 있어요 | 그 서버를 끄거나, `baseURL`과 `webServer`의 번호를 같이 바꿔요 |
| `Process from config.webServer was not able to start` | 빌드가 실패했거나, 8000번을 다른 서버(FastAPI 등)가 쓰고 있어요 | `npm run build`를 따로 쳐서 오류를 봐요. 빌드가 되면 8000번을 쓰는 서버를 꺼요 |
| `Failed to launch: Error: spawn ... ENOENT` | `cwd`에 적은 폴더가 없어요 | `cafe-server`가 `next-cafe`와 나란히 있는지 봐요 |
| `Timed out waiting 120000ms from config.webServer` | `~/cafe-server/api/notice.json`이 없거나 빌드가 오래 걸려요 | 파일이 있는지 보고, 있으면 `timeout`을 늘려요 |
| `strict mode violation: ... resolved to 3 elements` | 같은 버튼이나 글이 여러 개예요 | 먼저 찾아서 줄이거나 `합계 9000원`처럼 앞의 글자까지 적어요 |
| `toBeVisible() failed`, `element(s) not found` | 5초 동안 안 나타났어요 | `show-trace`로 그 순간의 화면을 봐요 |
| 처음에는 통과, 두 번째는 실패 | 앞에서 넣은 주문이 남았어요 | `beforeEach`에서 `orders.e2e.json`을 비우고, `env` 줄이 있는지 봐요 |
| 메뉴를 여는 테스트만 실패 | `data/menus.json`이 달라졌거나, `webServer`에 파이썬 서버를 안 적었어요 | 메뉴 네 개가 시작 파일과 같은지 보고, 설정의 칸 두 개를 확인해요 |
| 주문 현황에서 `완료`를 못 기다림 | 5초마다 다시 받아서 늦게 바뀌어요 | 그 `toBeVisible`에만 `timeout: 8000`을 줘요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/             이 챕터를 시작할 때의 next-cafe 파일 (19강을 끝낸 모양)
project/           고치고 더한 파일 (playwright.config.ts, e2e/order.spec.ts, data/orders.ts, .gitignore)
slides/            한 장에 한 파일, deck.json은 순서와 파트
tools/
  demo.py          통과, 고장, 섞임, 기다리기 장면을 next-cafe 복사본에서 돌려 tools/out/*.txt에 저장해요
  shots.js         demo.py가 빌드해 둔 앱을 켜서 화면과 기록 보기를 tools/out/*.png로 찍어요
  gen.py           장 생성 (222강의 tools/base.py를 같이 써요)
  practice.py      practice.json 생성
```

- 출력은 2026-12-30에 Node.js 26.14.0, Playwright 1.66.1, Next.js 16.5.1, React 19.3.1로 리눅스에서 돌린 결과예요. 걸린 시간은 컴퓨터마다 달라요. Windows와 Mac에서는 돌려 보지 않았어요.
- 작업 환경에서 `npx playwright install chromium`과 Google Fonts를 받을 수 없어서, 다른 경로로 받은 Chromium과 가짜 글꼴 주소로 돌렸어요. 그래서 브라우저를 내려받는 화면은 싣지 않았어요.
- 기록 보기 화면은 같은 실행의 HTML 보고서에 든 기록 보기로 찍었어요. `show-trace`가 여는 것과 같은 화면이에요.
- 고장 장면은 앱에서 한 곳만 바꾸고 다시 빌드해서 돌렸어요.

```bash
python3 tools/demo.py
python3 tools/demo.py full
python3 tools/demo.py first
python3 tools/demo.py no_notice
node tools/shots.js
python3 tools/gen.py slides
python3 tools/practice.py
node ../tools/build_player.js slides next-e2e-slides.html
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 20강 · 로그인과 권한](../177-auth-session) · [커리큘럼](../README.md) · [다음: Supabase 1강 · Supabase 소개 →](../113-supabase-intro)

<!-- /curriculum:nav -->
