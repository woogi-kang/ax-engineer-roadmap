# 225 부하 테스트 범위

225 `fastapi-load-test`(부하 테스트, FastAPI 26강)는 화면, API, E2E 테스트가 모두 통과하는데, 낮 12시에 쿠폰을 받으려고 고객 50명이 함께 로그인하면 상품 목록의 느린 5%가 1초 가까이 걸리는 상황에서 시작해요. 25강 끝의 `~/shop-api`(s224)에서 이어지고, Locust로 고객의 행동을 코드로 적어 원인을 찾고, 가입과 로그인을 한 번에 두 개로 제한해요.

## 끝나면 할 수 있는 일

- 가입하고 로그인한 뒤 몇 초씩 쉬면서 요청하는 고객을 `locustfile.py`에 적어요.
- 느린 5%와 요청 수를 읽고, 통과 기준을 먼저 적어 넘으면 종료 코드 1로 끝나게 해요.
- 오래 걸리는 요청 때문에 다른 요청이 기다리는 곳을 찾아, 로그인이 쓰는 자리를 따로 제한해요.
- 부하, 스트레스, 스파이크, 오래 켜기 테스트를 구별하고, 문제마다 어떤 테스트로 찾을지 정해요.

## 이어 쓰는 것

- 191의 `argon2` 해시와 `/token`, 207의 상품 캐시와 로그인 횟수 제한, 209의 `asyncio.Semaphore`(연결 자리 10개)와 `load.py`, 214에서 바꾼 `load.py`, 217의 `--no-dev`와 GitHub의 빨간 X, 224의 `shop_e2e`, `e2e_reset.py`, E2E 네 개.

## 다루는 것

- `HttpUser`, `wait_time`, `on_start`, `@task`의 비율, `name`, `fixed_count`, `events.quitting`, `process_exit_code`와 종료 코드(여기서 처음 배워요).
- `uv run --env-file`, `--headless -u -r -t --only-summary`, 웹 화면의 그래프.
- 연결 40개, 서버 프로세스 네 개, 로그인 자리 두 개를 같은 조건으로 비교하기. 로그인 자리를 연결 자리보다 먼저 얻는 순서.
- 상품 목록을 한 번도 요청하지 못했는데 0ms로 통과하는 테스트.

## 다루지 않는 것

- 컴퓨터 여러 대로 나눠 보내기, 배포한 서버에 보내기, GitHub Actions에서 돌리기, 화면이 그려지는 속도(Lighthouse).
- 로그인을 별도 서비스로 떼어 내기, 해시 설정 바꾸기.

## 안전

- 부하는 내 컴퓨터에서 켠 서버에만 보내요. `locustfile.py`의 `host`를 `127.0.0.1`로 적고, 서버와 Locust 화면도 `127.0.0.1`에서만 열어요.
- 데이터베이스는 지워도 되는 `shop_e2e`만 써요. `.env.load`는 커밋하지 않아요.

## 다음 강의로 넘기는 코드

`shop-api`의 끝 코드는 `131-fastapi-first/tools/shop-api-steps/s225`예요. s224에 `locustfile.py`를 추가하고 `auth.py`에 `login_turns`, `wait_login`, `slow`를 넣었어요. `pyproject.toml`의 dev에 `locust`가 늘었어요. API 테스트 66개는 그대로예요.

## 근거

- 출력은 `225-fastapi-load-test/tools/demo.py`가 2026-12-30에 코어 네 개짜리 Linux에서 Locust 2.49.0, FastAPI 0.168.3, Python 3.15.3, PostgreSQL 18.7로 실행한 결과예요. Locust 화면은 `tools/shots.js`가 찍었어요.
- 숫자는 컴퓨터마다 크게 달라요. 수업에서는 고치기 전과 후의 차이를 봐요. Windows와 Mac에서는 실행해 보지 못했어요.
