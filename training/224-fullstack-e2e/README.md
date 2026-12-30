# FastAPI 25강 · 화면과 API를 함께 보기

> 화면 테스트와 API 테스트가 모두 통과했는데, 배포하고 나니 아무도 저장 버튼을 쓸 수 없는 일이 있어요. 화면과 서버를 이어 주는 자리를 아무도 확인하지 않아서예요. 이 강의에서는 명령 한 줄로 화면, 서버, 데이터베이스를 모두 켜고 진짜 브라우저로 끝까지 써 봐요. 실패했을 때 어디부터 볼지도 정해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/224-fullstack-e2e/fullstack-e2e-slides.html) · [PDF 받기](https://axroadmap.com/decks/224-fullstack-e2e/fullstack-e2e-slides.pdf) | [FastAPI 24강 · 백엔드를 쪼갤까 말까](../218-fastapi-msa) | [FastAPI 26강 · 부하 테스트](../225-fastapi-load-test) |

<!-- /curriculum:top -->

## 학습 목표

- 화면과 서버의 테스트가 따로 통과해도 함께 켜면 고장 나는 까닭을 설명해요.
- 설정 파일 하나로 화면과 서버를 함께 켜고, 지워도 되는 데이터베이스에서 테스트해요.
- 테스트를 먼저 쓰고, 실패 메시지를 따라 로그인을 붙여요.
- 브라우저 두 개로, 한 사람이 한 일이 다른 사람의 화면에 뜨는지 확인해요.
- 실패하면 상태 코드와 서버 기록으로 고칠 곳을 좁혀요.

## 시작하기 전에

- 실습 앱은 앞 강의부터 이어 온 주문 앱이에요. 다른 서비스를 만들고 있어도 방법은 같아요. FastAPI 23강 끝의 `~/cafe-api`에서 이어 해요. `uv run pytest`가 `66 passed`인 상태면 돼요. 24강의 `~/cafe-msa`는 쓰지 않아요.
- [FastAPI 9강](../137-fastapi-frontend)에서 고친 `~/my-cafe`가 `~/cafe-api`와 **나란히** 있어야 해요. 폴더가 없으면 [9강의 시작하기 전에](../137-fastapi-frontend)에 적힌 대로 먼저 만들어요.
- [React 15강](../222-react-testing)의 Vitest와 [Next.js 21강](../223-next-e2e)의 Playwright가 다시 나와요. 안 들었어도 따라올 수 있게 필요한 만큼 다시 적었어요.
- `my-pg`와 `my-redis` 컨테이너를 켜요. **켜 둔 `fastapi dev`와 `npm run dev`는 꺼요.** 테스트가 직접 켜고 꺼요.
- `cafe-api/.env`의 `DSN`에 `dbname=shop_demo`가 있어야 해요. Windows는 Git Bash에서 쳐요.
- 다루지 않아요: GitHub Actions에서 E2E 돌리기, 화면 사진 비교, 로그인을 쿠키로 바꾸기, 배포한 화면 확인하기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 따로는 모두 통과하는데 | 3~6 | 74개 통과, `Not authenticated`, 가짜로 둔 상대, E2E가 지나는 칸 |
| 2 · 서버 둘을 켜고 한 번에 | 7~13 | Playwright, `webServer` 두 칸, `shop_e2e`, `e2e_reset.py`, 첫 테스트, Vitest의 `include` |
| 3 · 테스트가 시키는 대로 로그인 붙이기 | 14~21 | 테스트 먼저, `LoginBox`, `token.ts`, 빼먹은 토큰, 새로고침 |
| 4 · 손님과 주방을 함께 열기 | 22~24 | 브라우저 두 개, 주방 화면, 오가는 요청 |
| 5 · 가짜 답이 가린 것 | 25~29 | 분류 버튼, 진짜 답 복사하기, 보는 사이의 품절 |
| 6 · 어디가 고장인지 찾기 | 30~35 | 사라진 주문, COMMIT, 기록 열기, 상태 코드 표, 고장 다섯 가지 |
| 정리 | 36~38 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 어떤 상황에서 필요한가요? (3~6쪽)

서버 쪽에서 보안을 위해 "로그인한 사람만 저장할 수 있다"는 규칙을 넣었어요. 서버 테스트는 로그인한 사용자로 돌리니 통과해요. 화면 쪽 테스트는 서버의 답을 가짜로 적어 두었으니 역시 통과해요. 그런데 화면은 로그인 정보를 보내지 않아요. 배포하면 모든 저장이 401로 거절돼요. 이런 고장은 담당자가 나뉘어 있거나, 화면과 서버를 다른 날 고칠 때 자주 생겨요. 이 강의의 실습 앱도 같은 일을 겪고 있어요. 주문을 받는 작은 앱이에요. 테스트 74개가 모두 통과하는데 주문은 하나도 안 돼요.

### 무엇을, 왜 배우나요?

브라우저에서 데이터베이스까지 실제로 지나가 보는 테스트를 E2E(End to End) 테스트라고 해요. 화면 테스트와 API 테스트는 많은 것을 빠르게 보고, E2E는 둘이 이어지는 자리를 봐요.

| | 화면 테스트 | API 테스트 | E2E 테스트 |
| --- | --- | --- | --- |
| 진짜인 것 | 화면 조각 | FastAPI, PostgreSQL | 전부 |
| 가짜인 것 | 브라우저, 서버의 답 | 사용자, 연결을 여는 `get_conn` | 없어요 |
| 걸린 시간 | 8개에 1초 | 66개에 10초 | 4개에 8초 |

### 장점과 한계 (34~35쪽)

| 장점 | 한계 |
| --- | --- |
| 주소, 로그인 정보, 저장처럼 따로 보면 안 보이는 고장을 알려 줘요 | 어디가 고장인지는 바로 안 나와요. 상태 코드와 서버 기록을 봐야 해요 |
| 사용자가 하는 일을 그대로 적어서, 무엇을 지키는지 읽기 쉬워요 | 켤 것이 많고 하나하나가 느려요. 권한이나 계산은 다른 테스트가 맡아요 |

모든 기능을 E2E로 쓰지는 않아요. 로그인, 결제, 신청처럼 멈추면 서비스가 멈추는 기능만 몇 개 골라요.

### 지워도 되는 데이터베이스 (9~11쪽)

E2E에서는 서버가 진짜로 저장해야 다른 사람의 화면에서도 보여요. 그래서 API 테스트처럼 ROLLBACK으로 되돌릴 수 없어요. 테스트용 데이터베이스를 따로 만들고, 테스트마다 표를 지우고 다시 만들어요. 지우는 코드에는 안전장치를 둬요. 실습에서는 데이터베이스 이름이 `shop_e2e`이고 Redis가 2번 칸일 때만 지워요. 이름을 확인하지 않으면 접속 주소를 잘못 적은 날에 실제 데이터가 지워져요.

### 바꿔 끼운 자리는 API 테스트가 못 봐요 (30~31쪽)

`conftest.py`는 연결을 여는 `get_conn`을 테스트용 함수로 바꿔 놓고 돌아요. 그래서 진짜 `get_conn`에서 COMMIT이 빠져도 66개가 모두 통과해요. 사용자는 접수 번호까지 받았는데 저장된 것이 없는 고장이에요. E2E는 아무것도 바꾸지 않아서 이 고장을 알아채요.

### 상태 코드부터 봐요 (32~33쪽)

E2E는 고장 났다고만 알려 줘요. 요청의 답이 404면 화면이 부르는 주소를, 401이면 로그인 정보를 보내는 코드를, 400이면 응답의 `detail`을, 500이면 서버 기록을 먼저 봐요. 201인데 이상하면 저장이 됐는지 봐요. 전체 표는 33쪽에 있어요.

## 실습

다 쓴 파일은 [완성 파일](./project/)에 있어요. 먼저 직접 써 보고 막힐 때만 봐요.

### 1. 준비하고 고장 보기 (3~7쪽)

[시작 파일](./start/)을 받아 홈에 풀어요. `my-cafe`의 `src`와 `vite.config.ts`가 9강 끝 모양으로 바뀌어요. 따로 고친 것이 있으면 먼저 커밋해요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
unzip -o ~/Downloads/224-fullstack-e2e-start.zip -d ~
cd ~/my-cafe
npm install -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom @playwright/test
npx playwright install chromium
npx vitest run
```

`8 passed`가 나와요. 이제 터미널 두 개를 열어 한 줄씩 치고, 브라우저에서 `http://localhost:5173`을 열어요.

```bash
cd ~/cafe-api && uv run fastapi run
cd ~/my-cafe && npm run dev
```

아메리카노의 주문을 눌러요. `Not authenticated`가 떠요. 다 봤으면 **두 서버를 `Ctrl+C`로 꺼요.**

### 2. 서버 둘을 켜는 설정 쓰기 (8~11쪽)

테스트용 데이터베이스를 만들어요. 한 번만 하면 돼요.

```bash
docker exec my-pg createdb -U postgres shop_e2e
```

`~/my-cafe`에 `playwright.config.ts`를 만들어요.

```ts
import { defineConfig } from "@playwright/test";

process.loadEnvFile("../cafe-api/.env");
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
      cwd: "../cafe-api",
      url: "http://localhost:8000/health",
    },
    {
      command: "npm run dev",
      url: "http://localhost:5173",
    },
  ],
});
```

되돌리는 파일의 안전장치를 확인해요. 아무것도 지우지 않고 멈춰야 해요.

```bash
cd ~/cafe-api && uv run e2e_reset.py
```

### 3. 첫 테스트 (12~13쪽)

`~/my-cafe`에 `e2e` 폴더를 만들고 `order.spec.ts`를 써요.

```ts
import { expect, test } from "@playwright/test";

test("데이터베이스의 메뉴 네 개가 보여요", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("4개", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "녹차" })).toBeVisible();
});
```

```bash
cd ~/my-cafe && npx playwright test
```

`1 passed`가 나와요. `[WebServer]`로 시작하는 줄은 켜진 서버의 기록이에요. 이제 `npx vitest run`을 치면 `e2e/order.spec.ts`가 실패했다고 나와요. `vite.config.ts`의 `setupFiles` 아래에 한 줄을 더해요.

```ts
    include: ["src/**/*.test.tsx"],
```

`.gitignore` 맨 아래에 `/test-results/`도 한 줄 더해요. 실패한 기록이 여기에 쌓여요.

### 4. 테스트를 먼저 쓰고 로그인 붙이기 (14~21쪽)

`order.spec.ts`의 맨 위 한 줄을 아래로 바꿔요.

```ts
import { execSync } from "node:child_process";
import { expect, test, type Page } from "@playwright/test";

const API = "http://localhost:8000";
const PASSWORD = "cafe-pass-1";

test.beforeEach(() => {
  execSync("uv run e2e_reset.py", { cwd: "../cafe-api" });
});

async function login(page: Page, name: string) {
  await page.getByLabel("이름").fill(name);
  await page.getByLabel("비밀번호").fill(PASSWORD);
  await page.getByRole("button", { name: "로그인" }).click();
  await expect(page.getByText(`${name} 님, 어서 오세요`)).toBeVisible();
}

function menuCard(page: Page, name: string) {
  const heading = page.getByRole("heading", { name });
  return page.locator("div").filter({ has: heading }).last();
}
```

맨 아래에 테스트를 더하고 돌려요.

```ts
test("로그인한 손님은 주문할 수 있어요", async ({ page }) => {
  await page.goto("/");
  await login(page, "haneul");
  await menuCard(page, "모카").getByRole("button").click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();
});
```

"이름" 칸을 기다리다 30초 뒤에 실패해요. 받아 둔 `LoginBox`를 `App.tsx`에 붙여요. `MenuList`를 불러오는 줄 위에 한 줄, `<MenuList` 위에 한 줄이에요.

```tsx
import LoginBox from "./components/LoginBox";
```

```tsx
      <LoginBox />
```

다시 돌리면 이번에는 `POST /orders 401`이 보여요. `MenuCard.tsx`에서 세 곳을 고쳐요. 맨 위에 불러오는 줄을 더해요.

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

### 5. 손님과 주방을 함께 열기 (22~24쪽)

4번에서 쓴 "로그인한 손님은 주문할 수 있어요"를 지우고 이 테스트로 바꿔요. 같은 일을 하고 주방까지 봐요.

```ts
test("손님의 주문이 주방에 뜨고, 완료하면 사라져요", async ({
  page,
  browser,
}) => {
  const kitchen = await browser.newPage();
  await kitchen.goto(`${API}/kitchen`);
  await kitchen.getByPlaceholder("이름").fill("boss");
  await kitchen.getByPlaceholder("비밀번호").fill(PASSWORD);
  await kitchen.getByRole("button", { name: "로그인" }).click();
  await expect(kitchen.getByText("새 주문을 기다려요")).toBeVisible();

  await page.goto("/");
  await login(page, "haneul");
  await menuCard(page, "모카").getByRole("button").click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();

  await expect(kitchen.getByText("1번 주문 · 메뉴 3번 1잔")).toBeVisible();
  await kitchen.getByRole("button", { name: "완료" }).click();
  await expect(kitchen.getByText("1번 주문")).toHaveCount(0);
  await kitchen.close();
});
```

그 위에 로그인하지 않은 손님도 하나 더해요.

```ts
test("로그인하지 않고 주문하면 안내가 나와요", async ({ page }) => {
  await page.goto("/");
  await menuCard(page, "아메리카노").getByRole("button").click();
  await expect(page.getByText("로그인하고 주문해 주세요")).toBeVisible();
});
```

`npx playwright test`를 치면 `3 passed`가 나와요.

### 6. 가짜 답을 진짜로 바꾸기 (25~28쪽)

`npm run dev`와 서버를 켜고 커피 버튼을 누르면 "찾는 메뉴가 없어요"가 떠요. `curl localhost:8000/menus`의 답에는 `category`가 없어요. 두 서버를 다시 끄고, `App.test.tsx`의 `menus`를 진짜 모양으로 고쳐요.

```tsx
const menus = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 4, name: "녹차", price: 4800, soldOut: false },
];
```

`npx vitest run`을 치면 "조건 지우기" 테스트가 실패해요. 손님이 겪는 것과 같은 문제예요. `MenuList.tsx`의 `const picks` 위에 한 줄을 더해요.

```tsx
  const hasCategory = menus.some((m) => m.category);
```

분류 버튼을 그리는 `<div>`부터 `</div>`까지를 이 두 줄 사이에 넣어요.

```tsx
      {hasCategory && (
      )}
```

`data/menu.ts`의 `category`에는 물음표를 붙여요. 없을 수도 있다는 뜻이에요.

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
  await expect(page.getByRole("button", { name: "커피" })).toHaveCount(0);
```

### 7. 보는 사이에 품절되기 (29쪽)

29쪽의 테스트를 `order.spec.ts` 맨 아래에 더해요. [완성 파일](./project/)의 마지막 테스트를 옮겨도 돼요. 손님 화면을 열어 둔 채로, `request.put`으로 메뉴를 품절로 바꾸고 주문을 눌러요.

```bash
npx vitest run && npx playwright test
```

`8 passed`와 `4 passed`가 나와요.

### 8. 일부러 고장 내기 (30~34쪽)

`~/cafe-api`를 커밋해 두고, `db.py`의 `get_conn`에서 `with`부터 두 줄을 이렇게 바꿔요. COMMIT이 빠진 코드예요.

```python
    conn = pool.getconn()
    try:
        yield conn
    finally:
        pool.putconn(conn)
```

`~/cafe-api`에서 `uv run pytest -q`를, `~/my-cafe`에서 `npx playwright test`를 돌려 견줘 봐요.

실패 메시지 끝에 나오는 `npx playwright show-trace …`를 그대로 복사해서 쳐요. Network의 `orders`는 32쪽과 달리 201이에요. 받았다고 답했는데 저장이 안 된 거예요. 다 봤으면 **`db.py`를 원래대로 되돌리고** 네 개가 통과하는지 확인해요.

### 변형: 완료한 주문은 다시 안 떠요

주방에서 완료를 누르고, 주방 화면을 새로 열어도 그 주문이 안 나와야 해요. 실습 5번에서 쓴 주방 테스트의 `kitchen.close()` 앞에 이어 써 봐요. 주문을 하나 더 넣고 `kitchen.reload()`로 새로 연 다음, 다시 로그인해요.

- `2번 주문`이 보일 때까지 기다린 뒤에 `1번 주문`이 0개인지 봐요. 먼저 0개부터 보면 목록이 오기 전에 통과해 버려요.
- `kitchen.py`에서 `AND status = '접수'`를 잠깐 지우면 실패해야 맞아요. 확인하면 되돌려요.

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
| `ENOENT: no such file or directory, open '../cafe-api/.env'` | 두 폴더가 나란히 있지 않아요 | `~/cafe-api`와 `~/my-cafe`로 두기 |
| `database "shop_e2e" does not exist` | 데이터베이스를 안 만들었어요 | 실습 2번의 `createdb`를 쳐요 |
| `테스트용 저장소가 아니라서 지우지 않았어요`가 나오며 서버가 안 켜져요 | `.env`의 이름이 `shop_demo`가 아니에요 | `DSN`에 `dbname=shop_demo`가 있는지 봐요 |
| `Playwright Test did not expect test() to be called here` | Vitest가 `e2e` 폴더를 돌렸어요 | `vite.config.ts`에 `include` 적기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

`cafe-api`의 끝 코드는 `../131-fastapi-first/tools/cafe-api-steps/s224`예요. 23강 끝(`s217`)에 `e2e_reset.py`만 더했어요. `demo.py`는 4분쯤 걸리고 8000번과 5173번을 써요.

```bash
APP=~/my-cafe PG_CONTAINER=my-pg REDIS_CONTAINER=my-redis python3 tools/demo.py
CAFE_API=~/cafe-api node tools/shots.js && python3 tools/gen.py slides && python3 tools/practice.py
```

- 버전: Node.js 26.14.0, Vite 8.4, React 19.3.1, Vitest 5.1.2, Playwright 1.66.1, uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7. 2026년 12월 30일에 Linux에서 실행했어요. 시간은 컴퓨터마다 달라요.
- 작업 환경에서 `npx playwright install chromium`을 받을 수 없어서 다른 경로로 받은 Chromium으로 돌렸어요. 내려받는 출력은 싣지 않았어요. 슬라이드의 서버 기록은 시각, 요청 번호, 주소를 줄였어요. 고장 다섯 가지는 한 번에 한 곳만 바꾸고 돌렸어요. 기록 보기 화면은 HTML 보고서로 찍었어요. GitHub Actions, Windows, Mac에서는 돌려 보지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 24강 · 백엔드를 쪼갤까 말까](../218-fastapi-msa) · [커리큘럼](../README.md) · [다음: FastAPI 26강 · 부하 테스트 →](../225-fastapi-load-test)

<!-- /curriculum:nav -->
