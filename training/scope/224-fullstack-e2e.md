# 224 화면과 API를 함께 보기 범위

224 `fullstack-e2e`(화면과 API를 함께 보기, FastAPI 25강)는 화면 테스트 8개와 API 테스트 66개가 모두 통과하는데 주문하면 `Not authenticated`가 뜨는 장면에서 시작해요. 23강 끝의 `~/cafe-api`(s217)와 9강 끝의 `~/my-cafe`를 Playwright로 함께 켜고, 로그인을 붙이고, 손님의 주문이 주방에 뜨는 것까지 봐요. 24강의 `~/cafe-msa`는 쓰지 않아요.

## 끝나면 할 수 있는 일

- `webServer` 두 칸으로 화면과 서버를 함께 켜고, 지워도 되는 데이터베이스에서 돌려요.
- 테스트를 먼저 쓰고 실패를 따라 `LoginBox`와 토큰을 붙여요.
- 브라우저 두 개로 두 사람이 이어지는 길을 테스트해요.
- 실패하면 기록의 상태 코드로 고칠 곳을 좁히고, 어떤 고장을 어떤 테스트가 맡을지 정해요.

## 이어 쓰는 것

- 137의 proxy와 주문 버튼, 189의 `.env`와 환경 변수 순서, 190의 `dependency_overrides`와 ROLLBACK, 191의 `/token`, 206의 주방 화면, 207의 메뉴 캐시, 209의 `/health`.
- 222의 화면 테스트 7개. 9강에서 담기 버튼이 주문 버튼으로 바뀌어서 글자를 고치고, 주문 번호 테스트를 하나 더해 8개로 시작해요.
- 223의 Playwright. 안 들은 수강생도 따라오게 필요한 만큼 다시 적어요.

## 다루는 것

- `process.loadEnvFile`, `webServer`의 `cwd`, `e2e_reset.py`와 안전장치, Vitest의 `include`.
- `browser.newPage()`, `toHaveCount(0)`, `request.put`, `show-trace`의 Network, `[WebServer]` 기록.
- 가짜 답을 진짜 답에서 복사하기, `category`가 없을 때 분류 버튼 숨기기.
- COMMIT이 빠진 `get_conn`을 API 테스트가 못 보는 까닭, 고장 다섯 가지와 테스트 세 가지.

## 다루지 않는 것

- GitHub Actions에서 E2E 돌리기(레포 두 개를 함께 받아야 해요), 여러 종류의 브라우저, 화면 사진 비교, 로그인한 상태 저장.
- 로그인을 쿠키로 바꾸기, 데이터베이스에 분류 칸 만들기.

## 다음 강의로 넘기는 모양

`cafe-api`의 끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s224`예요. s217에 `e2e_reset.py`만 늘었고 테스트는 66개 그대로예요. `my-cafe`에는 `playwright.config.ts`, `e2e/order.spec.ts`(4개), `LoginBox.tsx`, `token.ts`가 늘었어요. 26강은 `cafe-api`를 고친 뒤 이 테스트 네 개를 다시 돌려요.

## 근거

- 출력은 `224-fullstack-e2e/tools/demo.py`가 2026-12-30에 Linux에서 Node.js 26.14.0, Playwright 1.66.1, Vitest 5.1.2, FastAPI 0.168.3, PostgreSQL 18.7로 돌린 결과예요. 화면은 `tools/shots.js`가 찍었어요.
- `npx playwright install chromium`을 받을 수 없어서 다른 경로로 받은 Chromium을 썼어요. Windows와 Mac, GitHub Actions에서는 돌려 보지 못했어요.
