# 224 화면과 API를 함께 보기 범위

224 `fullstack-e2e`(화면과 API를 함께 보기, FastAPI 25강)는 화면 테스트 8개와 API 테스트 66개가 모두 통과하는데 화면에서 주문하면 `Not authenticated`가 나오는 상황에서 시작해요. 23강을 마친 `~/shop-api`(s217)와 9강을 마친 `~/my-shop`을 Playwright로 함께 켜고, 로그인을 추가하고, 고객의 주문이 출고 화면에 나오는 것까지 확인해요. 24강의 `~/shop-msa`는 쓰지 않아요.

## 끝나면 할 수 있는 일

- `webServer`에 서버 두 개를 적어 화면과 서버를 함께 켜고, 지워도 되는 데이터베이스에서 테스트해요.
- 테스트를 먼저 쓰고, 실패한 곳을 고치면서 `LoginBox`와 토큰을 추가해요.
- 브라우저 두 개를 열어 한 사람의 주문이 다른 사람의 화면에 나오는지 테스트해요.
- 테스트가 실패하면 기록의 상태 코드로 고칠 곳을 좁히고, 어떤 고장을 어떤 테스트로 확인할지 정해요.

## 이어 쓰는 것

- 137의 proxy와 주문 버튼, 189의 `.env`와 환경 변수 순서, 190의 `dependency_overrides`와 ROLLBACK, 191의 `/token`, 206의 출고 화면, 207의 상품 캐시, 209의 `/health`.
- 222의 화면 테스트 7개. 9강에서 담기 버튼이 주문 버튼으로 바뀌어서 글자를 고치고, 주문 번호 테스트를 하나 더해 8개로 시작해요.
- 223의 Playwright. 듣지 않은 수강생도 따라올 수 있게 필요한 내용을 다시 설명해요.

## 다루는 것

- `process.loadEnvFile`, `webServer`의 `cwd`, `e2e_reset.py`와 이름 확인, Vitest의 `include`.
- `browser.newPage()`, `toHaveCount(0)`, `request.put`, `show-trace`의 Network, `[WebServer]` 기록.
- 가짜 응답을 실제 응답과 맞추기, `category`가 없을 때 분류 버튼 숨기기.
- COMMIT이 빠진 `get_conn`을 API 테스트가 찾지 못하는 이유, 고장 다섯 가지와 테스트 세 가지.

## 다루지 않는 것

- GitHub Actions에서 E2E 테스트 실행하기(레포 두 개를 함께 받아야 해요), 여러 종류의 브라우저, 화면 사진 비교, 로그인한 상태 저장.
- 로그인을 쿠키로 바꾸기, 데이터베이스에 분류 열 만들기.

## 다음 강의로 넘기는 상태

`shop-api`의 끝 코드는 `131-fastapi-first/tools/shop-api-steps/s224`예요. s217에 `e2e_reset.py`만 추가했고 테스트는 66개 그대로예요. `my-shop`에는 `playwright.config.ts`, `e2e/order.spec.ts`(4개), `LoginBox.tsx`, `token.ts`가 추가돼요. 26강은 `shop-api`를 고친 뒤 이 테스트 네 개를 다시 실행해요.

## 근거

- 출력은 `224-fullstack-e2e/tools/demo.py`를 2026-12-30에 Linux에서 Node.js 26.14.0, Playwright 1.66.1, Vitest 5.1.2, FastAPI 0.168.3, PostgreSQL 18.7로 실행한 결과예요. 화면은 `tools/shots.js`로 찍었어요.
- `npx playwright install chromium`으로 받을 수 없어서 다른 경로로 받은 Chromium을 썼어요. Windows와 Mac, GitHub Actions에서는 실행해 보지 못했어요.
