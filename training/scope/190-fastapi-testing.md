# 190 API 테스트 범위

190 `fastapi-testing`(API 테스트, FastAPI 12강)은 코드를 고칠 때마다 `curl`을 다시 치던 일을 `uv run pytest` 한 번으로 바꿔요. 11강 끝의 `~/cafe-api`에 테스트 파일 세 개를 더하고, 테스트가 수업용 메뉴와 주문을 건드리지 않게 만들어요. API 코드는 고치지 않아요.

## 끝나면 할 수 있는 일

- `TestClient`로 서버를 켜지 않고 요청을 보내 상태 코드와 JSON을 확인해요.
- 테스트가 진짜 표를 바꾸는 장면을 보고, 연습용 DB `shop_test`와 ROLLBACK으로 막아요.
- `@pytest.fixture`로 준비와 정리를 한 곳에 두고 `conftest.py`로 함께 써요.
- `app.dependency_overrides`로 `get_conn`을 테스트용 연결로 바꿔 끼워요.
- 고장 난 API를 테스트로 찾아 고쳐요.

## 앞에서 배운 것

- pytest의 `assert`, `test_` 이름, 실패 화면 읽기, `parametrize`(파이썬 프로그래밍 19강, 176). 이 강의에서 다시 가르치지 않고 링크로 이어요.
- `Depends`와 `yield`가 있는 `get_conn`(136), 트랜잭션과 ROLLBACK, 되돌려도 번호는 돌아오지 않는 것(136), 상태 코드 201·400·404·422(134).
- 여기서 처음 나오는 것: `TestClient`, `@pytest.fixture`, fixture의 `yield`, `conftest.py`, `app.dependency_overrides`.

## 다루는 것

- 막히는 순서대로: 진짜 DB에 대고 테스트를 두 번 돌리면 메뉴가 늘어 두 번째부터 실패하는 장면, 연습용 DB, 끝나면 ROLLBACK, fixture로 묶기.
- `id`에 딱 맞는 숫자를 적으면 다시 돌릴 때 깨지는 함정(번호는 되돌아가지 않아요).
- `dependency_overrides`를 비우지 않은 함정, fixture 이름을 매개변수에 적지 않은 `NameError`, 이름이 틀린 `fixture 'clinet' not found`, `shop_test`가 없을 때의 `OperationalError`.
- 이 방식으로는 확인하지 못하는 것: 요청마다 따로 열고 COMMIT하는 `get_conn` 자체, CORS, 여러 손님이 동시에 보내는 요청.

## 다루지 않는 것

- fixture의 `scope`, `autouse`, `monkeypatch`, mock, 비동기 테스트, 커버리지, 브라우저 테스트, GitHub Actions에서 돌리기(이름만), 테스트용 컨테이너를 자동으로 띄우는 도구.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s190`이고 테스트는 14개예요. 13강(191)은 로그인을 붙인 뒤 이 테스트를 다시 돌려 11개가 401로 실패하는 장면에서 고칠 곳을 찾아요.

## 근거

- 화면과 숫자는 `190-fastapi-testing/tools/demo.py`가 2026-12-23에 pytest 9.2.0, FastAPI 0.168.3, psycopg 3.3.10, PostgreSQL 18.6에서 실행한 결과예요. 전체 화면은 `tools/out/res.json`에 있어요.
- s189에서 README 실습을 끝까지 따라 하면 s190과 파일이 똑같아요(`.env`는 비교에서 뺐어요). Windows에서는 실행하지 않았어요.
- 테스트가 못 보는 것은 고장을 직접 만들어 확인했어요. `WHERE` 없는 PUT과 COMMIT하지 않는 `get_conn`은 둘 다 `14 passed`가 나와요. CORS와 동시 요청은 실행해 보지 않고 까닭만 적었어요.
