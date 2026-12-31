# 190 API 테스트 범위

190 `fastapi-testing`(API 테스트, FastAPI 12강)은 코드를 고칠 때마다 `curl`로 확인하던 일을 `uv run pytest` 한 번으로 바꿔요. 11강 끝의 `~/shop-api`에 테스트 파일 세 개를 추가하고, 테스트가 `shop_demo`의 상품과 주문을 바꾸지 않게 만들어요. API 코드는 고치지 않아요.

## 끝나면 할 수 있는 일

- `TestClient`로 서버를 켜지 않고 요청을 보내 상태 코드와 JSON을 확인해요.
- 테스트가 `shop_demo`에 상품을 남기는 것을 확인하고, 테스트용 데이터베이스 `shop_test`와 ROLLBACK으로 막아요.
- `@pytest.fixture`로 준비와 정리 코드를 한 곳에 두고 `conftest.py`로 여러 테스트 파일에서 써요.
- `app.dependency_overrides`로 `get_conn`을 테스트용 함수로 교체해요.
- 고장 난 API를 테스트로 찾아 고쳐요.

## 앞에서 배운 것

- pytest의 `assert`, `test_` 이름, 실패 화면 읽기, `parametrize`(파이썬 프로그래밍 19강, 176). 이 강의에서 다시 가르치지 않고 링크만 적어요.
- `Depends`와 `yield`가 있는 `get_conn`(136), 트랜잭션과 ROLLBACK, ROLLBACK해도 IDENTITY 번호는 되돌아가지 않는 것(136), 상태 코드 201·400·404·422(134).
- 여기서 처음 나오는 것: `TestClient`, `@pytest.fixture`, fixture의 `yield`, `conftest.py`, `app.dependency_overrides`.

## 다루는 것

- 문제가 나오는 순서대로: `shop_demo`에 연결한 테스트가 두 번째 실행부터 실패하는 장면, 테스트용 데이터베이스, 테스트가 끝나면 ROLLBACK, fixture로 묶기.
- `id`를 숫자로 적은 테스트가 다음 실행에서 실패하는 이유(번호는 되돌아가지 않아요).
- `dependency_overrides`를 비우지 않았을 때의 오류, fixture 이름을 매개변수에 적지 않은 `NameError`, 이름이 틀린 `fixture 'clinet' not found`, `shop_test`가 없을 때의 `OperationalError`.
- 이 방식으로는 확인하지 못하는 것: 요청마다 따로 열고 COMMIT하는 `get_conn` 자체, CORS, 여러 고객이 동시에 보내는 요청.

## 다루지 않는 것

- fixture의 `scope`, `autouse`, `monkeypatch`, mock, 비동기 테스트, 커버리지, 브라우저 테스트, GitHub Actions에서 실행하기(23강), 테스트용 컨테이너를 자동으로 켜는 도구.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s190`이고 테스트는 14개예요. 13강(191)은 로그인을 추가한 뒤 이 테스트를 다시 실행하고, 401로 실패한 11개를 보고 고칠 곳을 찾아요.

## 근거

- 화면과 숫자는 `190-fastapi-testing/tools/demo.py`가 2026-12-23에 pytest 9.2.0, FastAPI 0.168.3, psycopg 3.3.10, PostgreSQL 18.6에서 실행한 결과예요. 전체 화면은 `tools/out/res.json`에 있어요.
- s189에서 README 실습을 끝까지 따라 하면 s190과 파일이 똑같아요(`.env`는 비교에서 뺐어요). Windows에서는 실행하지 않았어요.
- 테스트로 확인할 수 없는 것은 고장을 직접 만들어 확인했어요. `WHERE` 없는 PUT과 COMMIT하지 않는 `get_conn`은 둘 다 `14 passed`가 나와요. CORS와 동시 요청은 실행해 보지 않고 이유만 적었어요.
