# FastAPI 25강 · 화면과 API를 함께 보기

> 화면 테스트와 API 테스트가 모두 통과했는데, 배포한 뒤에 아무도 저장하지 못하는 일이 있어요. 두 테스트 모두 화면과 서버가 실제로 요청을 주고받는 부분은 확인하지 않기 때문이에요. 이 강의에서는 명령 한 줄로 화면, 서버, 데이터베이스를 모두 켜고 진짜 브라우저로 로그인부터 저장까지 확인해요. 실패했을 때 원인을 찾는 순서도 배워요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/224-fullstack-e2e/fullstack-e2e-slides.html) · [PDF 받기](https://axroadmap.com/decks/224-fullstack-e2e/fullstack-e2e-slides.pdf) | [FastAPI 24강 · 백엔드를 쪼갤까 말까](../218-fastapi-msa) | [FastAPI 26강 · 부하 테스트](../225-fastapi-load-test) |

<!-- /curriculum:top -->

## 학습 목표

- 화면과 서버의 테스트가 따로 통과해도 함께 켜면 실패하는 이유를 설명해요.
- 설정 파일 하나로 화면과 서버를 함께 켜고, 테스트용 데이터베이스에서 테스트해요.
- 테스트를 먼저 쓰고, 실패 메시지를 보면서 로그인 기능을 추가해요.
- 브라우저 두 개로, 한 사람이 한 일이 다른 사람의 화면에 뜨는지 확인해요.
- 실패하면 상태 코드와 서버 기록으로 고칠 곳을 좁혀요.

## 시작하기 전에

- 실습 앱은 앞 강의부터 이어 온 주문 앱이에요. FastAPI 23강 끝의 `~/shop-api`에서 이어서 해요. `uv run pytest`가 `66 passed`인 상태면 돼요. 24강의 `~/shop-msa`는 쓰지 않아요.
- [FastAPI 9강](../137-fastapi-frontend)에서 고친 `~/my-shop`가 `~/shop-api`와 **나란히** 있어야 해요. 폴더가 없으면 [9강의 시작하기 전에](../137-fastapi-frontend)에 적힌 대로 먼저 만들어요.
- [React 15강](../222-react-testing)의 Vitest와 [Next.js 21강](../223-next-e2e)의 Playwright가 다시 나와요. 안 들었어도 따라올 수 있게 필요한 만큼 다시 적었어요.
- `my-pg`와 `my-redis` 컨테이너를 켜요. **켜 둔 `fastapi dev`와 `npm run dev`는 꺼요.** 테스트를 실행하면 Playwright가 두 서버를 켜고 꺼요.
- `shop-api/.env`의 `DSN`에 `dbname=shop_demo`가 있어야 해요. Windows는 Git Bash에서 쳐요.
- 다루지 않아요: GitHub Actions에서 E2E 돌리기, 화면 사진 비교, 로그인을 쿠키로 바꾸기, 배포한 화면 확인하기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 따로는 모두 통과하는데 | 3~6 | 74개 통과, `Not authenticated`, 가짜로 둔 상대, E2E가 지나는 칸 |
| 2 · 서버 둘을 켜고 한 번에 | 7~13 | Playwright, `webServer` 두 칸, `shop_e2e`, `e2e_reset.py`, 첫 테스트, Vitest의 `include` |
| 3 · 테스트가 시키는 대로 로그인 붙이기 | 14~21 | 테스트 먼저, `LoginBox`, `token.ts`, 빼먹은 토큰, 새로고침 |
| 4 · 고객과 출고를 함께 열기 | 22~24 | 브라우저 두 개, 출고 화면, 오가는 요청 |
| 5 · 가짜 답이 가린 것 | 25~29 | 분류 버튼, 진짜 답 복사하기, 보는 사이의 품절 |
| 6 · 어디가 고장인지 찾기 | 30~35 | 사라진 주문, COMMIT, 기록 열기, 상태 코드 표, 고장 다섯 가지 |
| 정리 | 36~38 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 따로는 통과하는데 함께 켜면 실패하는 상황 (3~6쪽)

서버 담당자가 보안을 위해 로그인한 사람만 저장할 수 있게 바꿨다고 해 볼게요. 서버 테스트는 로그인한 사용자로 실행하니 통과하고, 화면 테스트는 서버의 응답을 가짜로 만들어 쓰니 역시 통과해요. 하지만 화면 코드가 로그인 정보를 보내지 않기 때문에, 배포하면 모든 저장 요청이 401로 거절돼요.

화면과 서버를 다른 사람이 맡거나 서로 다른 날에 고치면 이런 문제가 생기기 쉬워요. 실습 앱도 같은 상태예요. 테스트 74개가 모두 통과하지만, 화면에서 주문하면 서버가 401로 거절해요.

### E2E 테스트가 확인하는 범위

E2E(End to End) 테스트는 브라우저에서 버튼을 누르는 것부터 데이터베이스에 저장하는 것까지 실제로 실행해 보는 테스트예요. 화면 테스트와 API 테스트는 여러 조건을 빠르게 확인할 때 쓰고, E2E 테스트는 화면과 서버가 제대로 연결됐는지 확인할 때 써요.

| | 화면 테스트 | API 테스트 | E2E 테스트 |
| --- | --- | --- | --- |
| 실제로 실행하는 것 | 화면 컴포넌트 | FastAPI, PostgreSQL | 전부 |
| 가짜로 바꾸는 것 | 브라우저, 서버의 응답 | 화면이 보내는 요청, 연결을 여는 `get_conn` | 없어요 |
| 걸린 시간 | 8개에 1초 | 66개에 10초 | 4개에 8초 |

### 장점과 한계 (34~35쪽)

| 장점 | 한계 |
| --- | --- |
| 잘못된 요청 주소, 빠진 로그인 정보, 저장 누락처럼 다른 두 테스트가 놓치는 문제를 찾아요 | 실패해도 원인이 어디인지는 바로 알 수 없어서 상태 코드와 서버 기록을 봐야 해요 |
| 사용자가 하는 동작을 그대로 적어서, 테스트만 읽어도 무엇을 확인하는지 알 수 있어요 | 서버와 데이터베이스까지 켜야 해서 준비할 것이 많고 느려요 |

모든 기능을 E2E 테스트로 확인하면 실행 시간이 너무 길어져요. 로그인, 결제, 신청처럼 멈추면 서비스를 쓸 수 없는 기능만 몇 개 고르고, 권한이나 계산은 더 빠른 화면 테스트와 API 테스트로 확인해요.

### 테스트용 데이터베이스 따로 두기 (9~11쪽)

한 사람이 저장한 내용이 다른 사람의 화면에도 보이는지 확인하려면 서버가 실제로 저장해야 해요. API 테스트처럼 ROLLBACK으로 되돌릴 수 없으니, 테스트용 데이터베이스를 따로 만들고 테스트마다 테이블을 지웠다가 다시 만들어요. 접속 주소를 잘못 적으면 실제 데이터가 지워질 수 있어서, 지우기 전에 이름부터 확인해요. 실습 코드는 데이터베이스 이름이 `shop_e2e`이고 Redis 데이터베이스 번호가 2번일 때만 지워요.

### API 테스트가 놓치는 저장 오류 (30~31쪽)

`conftest.py`는 데이터베이스 연결을 여는 `get_conn`을 테스트용 함수로 바꿔서 실행해요. 진짜 `get_conn`은 실행되지 않으니, 거기에서 COMMIT이 빠져도 API 테스트 66개가 모두 통과해요. 사용자는 접수 번호까지 받지만 데이터베이스에는 아무것도 남지 않아요. E2E 테스트는 진짜 `get_conn`을 쓰기 때문에 이 오류를 찾아요.

### 상태 코드로 원인 좁히기 (32~33쪽)

E2E 테스트가 실패하면 요청의 상태 코드부터 확인해요. 404면 화면이 부르는 주소, 401이면 로그인 정보를 보내는 코드, 400이면 응답의 `detail`, 500이면 서버 기록을 먼저 봐요. 201인데도 결과가 이상하면 데이터베이스에 실제로 저장됐는지 확인해요. 전체 표는 33쪽에 있어요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 써 보고 막힐 때만 봐요.

### 1. 준비하고 문제 확인하기 (3~7쪽)

[시작 파일](./start/)을 받아 홈에 풀어요. `my-shop`의 `src`와 `vite.config.ts`는 9강을 마친 상태로 바뀌고, `shop-api`에는 `e2e_reset.py`가 생겨요. 따로 고친 것이 있으면 먼저 커밋해요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
unzip -o ~/Downloads/224-fullstack-e2e-start.zip -d ~
cd ~/my-shop
npm install -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom @playwright/test
npx playwright install chromium
npx vitest run
```

`8 passed`가 나와요. 이제 터미널 두 개를 열어 한 줄씩 치고, 브라우저에서 `http://localhost:5173`을 열어요.

```bash
cd ~/shop-api && uv run fastapi run
cd ~/my-shop && npm run dev
```

스프링노트의 주문 버튼을 누르면 `Not authenticated`가 떠요. 다 봤으면 **두 서버를 `Ctrl+C`로 꺼요.**

### 2. 서버 둘을 켜는 설정 쓰기 (8~11쪽)

테스트용 데이터베이스를 만들어요. 한 번만 하면 돼요.

```bash
docker exec my-pg createdb -U postgres shop_e2e
```

`~/my-shop`에 `playwright.config.ts`를 만들어요.

```ts
import { defineConfig } from "@playwright/test";

process.loadEnvFile("../shop-api/.env");
process.env.DSN = process.env.DSN?.replace("shop_demo", "shop_e2e");
process.env.REDIS_URL = "redis://localhost:6379/2";

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  use: {
    baseURL: "http://localhost:5173",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: "uv run e2e_reset.py && uv run fastapi run",
      cwd: "../shop-api",
      url: "http://localhost:8000/health",
    },
    {
      command: "npm run dev",
      url: "http://localhost:5173",
    },
  ],
});
```

`e2e_reset.py`를 터미널에서 바로 실행해 봐요. 이때는 `.env`에 적힌 `shop_demo`에 연결하기 때문에, `테스트용 저장소가 아니라서 지우지 않았어요`가 나오고 아무것도 지우지 않은 채 멈춰야 해요.

```bash
cd ~/shop-api && uv run e2e_reset.py
```

### 3. 첫 테스트 (12~13쪽)

`~/my-shop`에 `e2e` 폴더를 만들고 `order.spec.ts`를 써요.

```ts
import { expect, test } from "@playwright/test";

test("데이터베이스의 상품 네 개가 보여요", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("4개", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "가위" })).toBeVisible();
});
```

```bash
cd ~/my-shop && npx playwright test
```

`1 passed`가 나와요. `[WebServer]`로 시작하는 줄은 켜진 서버의 기록이에요. 이제 `npx vitest run`을 치면 Vitest가 Playwright 테스트 파일까지 실행해서 `e2e/order.spec.ts`가 실패했다고 나와요. `vite.config.ts`의 `setupFiles` 아래에 한 줄을 더해요.

```ts
    include: ["src/**/*.test.tsx"],
```

`.gitignore` 맨 아래에 `/test-results/`도 한 줄 더해요. 실패한 테스트의 기록이 이 폴더에 저장돼요.

### 4. 테스트를 먼저 쓰고 로그인 붙이기 (14~21쪽)

`order.spec.ts`의 맨 위의 import 한 줄을 다음 코드로 바꿔요.

```ts
import { execSync } from "node:child_process";
import { expect, test, type Page } from "@playwright/test";

const API = "http://localhost:8000";
const PASSWORD = "shop-pass-1";

test.beforeEach(() => {
  execSync("uv run e2e_reset.py", { cwd: "../shop-api" });
});

async function login(page: Page, name: string) {
  await page.getByLabel("이름").fill(name);
  await page.getByLabel("비밀번호").fill(PASSWORD);
  await page.getByRole("button", { name: "로그인" }).click();
  await expect(page.getByText(`${name} 님, 어서 오세요`)).toBeVisible();
}

function productCard(page: Page, name: string) {
  const heading = page.getByRole("heading", { name });
  return page.locator("div").filter({ has: heading }).last();
}
```

맨 아래에 테스트를 더하고 돌려요.

```ts
test("로그인한 고객은 주문할 수 있어요", async ({ page }) => {
  await page.goto("/");
  await login(page, "haneul");
  await productCard(page, "필통").getByRole("button").click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();
});
```

"이름" 칸을 기다리다 30초 뒤에 실패해요. 받아 둔 `LoginBox`를 `App.tsx`에 붙여요. `ProductList`를 불러오는 줄 위에 import 한 줄을, `<ProductList` 위에 태그 한 줄을 넣어요.

```tsx
import LoginBox from "./components/LoginBox";
```

```tsx
      <LoginBox />
```

다시 돌리면 이번에는 `POST /orders 401`이 보여요. `ProductCard.tsx`에서 세 곳을 고쳐요. 맨 위에 import 줄을 더해요.

```tsx
import { authHeader } from "../token";
```

`handleOrder`의 `headers` 줄과 `setError(data.detail)` 줄을 바꿔요.

```tsx
        headers: { "Content-Type": "application/json", ...authHeader() },
```

```tsx
        setError(res.status === 401 ? "로그인하고 주문해 주세요" : data.detail);
```

```bash
npx playwright test
```

`2 passed`가 나와요. 화면을 직접 보고 싶으면 `npx playwright test --headed`를 쳐요.

### 5. 고객과 출고를 함께 열기 (22~24쪽)

4번에서 쓴 "로그인한 고객은 주문할 수 있어요"를 지우고 이 테스트로 바꿔요. 주문한 뒤 출고 화면까지 확인하는 테스트예요.

```ts
test("고객의 주문이 출고에 뜨고, 완료하면 사라져요", async ({
  page,
  browser,
}) => {
  const packing = await browser.newPage();
  await packing.goto(`${API}/packing`);
  await packing.getByPlaceholder("이름").fill("boss");
  await packing.getByPlaceholder("비밀번호").fill(PASSWORD);
  await packing.getByRole("button", { name: "로그인" }).click();
  await expect(packing.getByText("새 주문을 기다려요")).toBeVisible();

  await page.goto("/");
  await login(page, "haneul");
  await productCard(page, "필통").getByRole("button").click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();

  await expect(packing.getByText("1번 주문 · 상품 3번 1개")).toBeVisible();
  await packing.getByRole("button", { name: "완료" }).click();
  await expect(packing.getByText("1번 주문")).toHaveCount(0);
  await packing.close();
});
```

그 위에 로그인하지 않은 고객이 주문하는 테스트도 더해요.

```ts
test("로그인하지 않고 주문하면 안내가 나와요", async ({ page }) => {
  await page.goto("/");
  await productCard(page, "스프링노트").getByRole("button").click();
  await expect(page.getByText("로그인하고 주문해 주세요")).toBeVisible();
});
```

`npx playwright test`를 치면 `3 passed`가 나와요.

### 6. 가짜 응답을 실제 응답에 맞추기 (25~28쪽)

`npm run dev`와 서버를 켜고 문구 버튼을 누르면 "찾는 상품이 없어요"가 떠요. `curl localhost:8000/products`의 응답에는 `category`가 없어요. 두 서버를 다시 끄고, `App.test.tsx`의 `products`를 실제 응답과 같은 형식으로 고쳐요.

```tsx
const products = [
  { id: 1, name: "스프링노트", price: 4500, soldOut: false },
  { id: 2, name: "볼펜", price: 5000, soldOut: true },
  { id: 4, name: "가위", price: 4800, soldOut: false },
];
```

`npx vitest run`을 치면 "조건 지우기" 테스트가 실패해요. 고객이 화면에서 겪는 것과 같은 문제예요. `ProductList.tsx`의 `const picks` 위에 한 줄을 더해요.

```tsx
  const hasCategory = products.some((m) => m.category);
```

분류 버튼을 그리는 `<div>`부터 `</div>`까지를 이 두 줄 사이에 넣어요.

```tsx
      {hasCategory && (
      )}
```

`data/products.ts`의 `category`에는 물음표를 붙여요. 없을 수도 있다는 뜻이에요.

```ts
  category?: string;
```

"조건 지우기" 테스트는 분류 대신 품절 빼기를 써요. `name: "차"` 버튼을 누르는 줄과 바로 아래 `1개`를 확인하는 줄을 이 두 줄로 바꿔요.

```tsx
  await userEvent.click(screen.getByLabelText("품절 빼기"));
  expect(screen.getByText("2개")).toBeInTheDocument();
```

첫 E2E 테스트의 끝에도 한 줄을 더해요.

```ts
  await expect(page.getByRole("button", { name: "문구" })).toHaveCount(0);
```

### 7. 보는 사이에 품절되기 (29쪽)

29쪽의 테스트를 `order.spec.ts` 맨 아래에 더해요. [완성 파일](./project/)의 마지막 테스트를 옮겨도 돼요. 고객 화면을 열어 둔 채로, `request.put`으로 상품을 품절로 바꾸고 주문을 눌러요.

```bash
npx vitest run && npx playwright test
```

`8 passed`와 `4 passed`가 나와요.

### 8. 일부러 고장 내기 (30~34쪽)

`~/shop-api`를 커밋해 두고, `db.py`의 `get_conn`에서 `with`부터 두 줄을 이렇게 바꿔요. COMMIT이 빠진 코드예요.

```python
    conn = pool.getconn()
    try:
        yield conn
    finally:
        pool.putconn(conn)
```

`~/shop-api`에서 `uv run pytest -q`를, `~/my-shop`에서 `npx playwright test`를 돌려 결과를 비교해요. API 테스트는 66개가 모두 통과하고 E2E 테스트는 두 개가 실패해요. 실패 메시지 끝에 나오는 `npx playwright show-trace …`를 그대로 복사해서 쳐요. Network의 `orders`는 32쪽과 달리 201이에요. 서버가 주문을 받았다고 응답했지만 저장하지는 않았어요. 다 봤으면 **`db.py`를 원래대로 되돌리고** 네 개가 통과하는지 확인해요.

### 변형: 완료한 주문은 다시 안 떠요

출고에서 완료를 누르고, 출고 화면을 새로 열어도 그 주문이 안 나와야 해요. 실습 5번에서 쓴 출고 테스트의 `packing.close()` 앞에 이어 써 봐요. 주문을 하나 더 넣고 `packing.reload()`로 새로 연 다음, 다시 로그인해요.

- `2번 주문`이 보일 때까지 기다린 뒤에 `1번 주문`이 0개인지 봐요. 순서를 바꾸면 목록이 오기 전에 확인해서, 완료한 주문이 다시 떠도 테스트가 통과할 수 있어요.
- `packing.py`에서 `AND status = '접수'`를 잠깐 지우면 실패해야 맞아요. 확인하면 되돌려요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `npx playwright test` | 서버 둘을 켜고 E2E를 모두 돌린 다음 끄기 |
| `npx playwright show-trace 파일` | 실패한 순간의 화면과 요청 보기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `http://localhost:8000/health is already used` | 켜 둔 서버가 있어요 | `fastapi dev`와 `npm run dev`를 꺼요. `reuseExistingServer`는 켜지 않아요 |
| `Executable doesn't exist at …` | 브라우저를 안 받았어요 | `npx playwright install chromium` |
| `ENOENT: no such file or directory, open '../shop-api/.env'` | 두 폴더가 나란히 있지 않아요 | `~/shop-api`와 `~/my-shop`로 둬요 |
| `database "shop_e2e" does not exist` | 데이터베이스를 안 만들었어요 | 실습 2번의 `createdb`를 쳐요 |
| `테스트용 저장소가 아니라서 지우지 않았어요`가 나오며 서버가 안 켜져요 | `.env`의 이름이 `shop_demo`가 아니에요 | `DSN`에 `dbname=shop_demo`가 있는지 봐요 |
| `Playwright Test did not expect test() to be called here` | Vitest가 `e2e` 폴더를 돌렸어요 | `vite.config.ts`에 `include`를 적어요 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

`shop-api`의 끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s224`예요. 23강 끝(`s217`)에 `e2e_reset.py`만 더했어요. `demo.py`는 4분쯤 걸리고 8000번과 5173번을 써요.

```bash
APP=~/my-shop PG_CONTAINER=my-pg REDIS_CONTAINER=my-redis python3 tools/demo.py
SHOP_API=~/shop-api node tools/shots.js && python3 tools/gen.py slides && python3 tools/practice.py
```

- 버전: Node.js 26.14.0, Vite 8.4, React 19.3.1, Vitest 5.1.2, Playwright 1.66.1, uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7. 2026년 12월 30일에 Linux에서 실행했어요. 시간은 컴퓨터마다 달라요.
- 작업 환경에서 `npx playwright install chromium`으로 내려받을 수 없어서 다른 경로로 받은 Chromium으로 돌렸어요. 내려받는 출력은 싣지 않았어요. 슬라이드의 서버 기록은 시각, 요청 번호, 주소를 줄였어요. 고장 다섯 가지는 한 번에 한 곳만 바꾸고 돌렸어요. 기록 보기 화면은 HTML 보고서로 찍었어요. GitHub Actions, Windows, Mac에서는 돌려 보지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 24강 · 백엔드를 쪼갤까 말까](../218-fastapi-msa) · [커리큘럼](../README.md) · [다음: FastAPI 26강 · 부하 테스트 →](../225-fastapi-load-test)

<!-- /curriculum:nav -->
