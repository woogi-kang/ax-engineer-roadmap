# 223 E2E 테스트 범위

223 `next-e2e`(E2E 테스트, Next.js 21강)는 주문 폼의 숨은 칸 이름을 바꿔서 빌드, 타입 검사, ESLint는 통과하는데 아무도 주문을 못 하는 장면에서 시작해요. 19강 끝의 `~/next-cafe`(112의 끝 모양)에 Playwright 테스트 네 개를 붙이고, 고장 세 가지를 내서 어느 테스트가 알려 주는지 봐요.

## 이어 쓰는 것

- 112의 `OrderForm`과 `placeOrder`, 107의 `/api/orders`, 108의 `?q=` 찾기, 109의 `QtyButton`, 110의 5초마다 받는 `OrderBoard`, 111의 `/admin/orders`, 100의 `Notice`와 `cacheComponents`.
- 222의 `getByRole` `getByText` `beforeEach`. 안 들은 수강생도 따라오게 처음부터 적어요. 222에서 놓친 고장 두 종류(주소, CSS)를 여기서 잡아요.

## 다루는 것

- `playwright.config.ts`의 `testDir` `workers` `baseURL` `trace` `webServer`(파이썬 서버와 빌드한 앱).
- `page.goto` `getByPlaceholder` `fill` `click`, `toBeVisible` `toHaveCount`, 로케이터, strict mode, `isVisible()`과 기다리는 `expect`.
- 두 번째에 실패하는 테스트, `ORDERS_FILE`로 나눈 주문 파일, `beforeEach`의 `writeFile`, 한꺼번에 돌릴 때 섞이는 데이터.
- `request`로 API 확인, `browser.newPage()`로 두 사람 열기, 공지 서버가 꺼진 경우, async 서버 컴포넌트.
- `show-trace`, 무엇을 몇 개나 E2E로 쓸지.

## 다루지 않는 것

- 여러 종류의 브라우저, 화면 사진 비교, 페이지 오브젝트, Cypress, 이미 로그인한 상태 저장, GitHub Actions(FastAPI 23강).
- 데이터베이스가 있는 API 서버와 함께 켜기는 224(FastAPI 25강)에서 해요.

## 다음 강의로 넘기는 모양

`next-cafe`에 `playwright.config.ts`, `e2e/order.spec.ts`(4개)가 늘고, `data/orders.ts`의 `FILE`이 `ORDERS_FILE`을 읽어요. `.gitignore`에 네 줄이 늘어요.

## 근거

- 출력은 `tools/demo.py`가 2026-12-30에 리눅스에서 Node.js 26.14.0, @playwright/test 1.66.1, Next.js 16.5.1, React 19.3.1로 돌린 결과예요. Windows와 Mac에서는 돌리지 않았어요.
- 작업 환경에서 `npx playwright install chromium`을 받을 수 없어서 다른 경로로 받은 Chromium으로 돌렸어요. 내려받는 출력은 싣지 않았어요.
- 화면은 `tools/shots.js`가 같은 빌드를 켜고 찍었어요.
