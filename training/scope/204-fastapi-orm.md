# 204 테이블 변경 기록과 ORM 범위

204 `fastapi-orm`(테이블 변경 기록과 ORM, FastAPI 14강)은 `shop.sql`을 다시 실행했을 때 주문이 모두 지워지는 것을 확인하면서 시작해요. 13강 끝의 `~/shop-api`를 `~/shop-orm`으로 복사해서, 테이블을 SQLAlchemy 클래스로 옮기고 Alembic으로 변경 파일을 만들어요. `~/shop-api`와 `shop_demo`, `shop_test`는 고치지 않아요. 15강부터는 다시 `~/shop-api`에서 이어 해요.

## 끝나면 할 수 있는 일

- `CREATE TABLE`을 SQLAlchemy 클래스로 옮기고, ORM이 보낸 SQL을 읽어요.
- 변경 파일을 만들고, 실행하기 전에 읽고 고친 다음 두 데이터베이스에서 실행해요.
- 주문이 있는 테이블에 NULL을 허용하지 않는 열을 추가하고, `server_default`가 필요한 이유를 설명해요.
- 열 이름을 바꿀 때 데이터가 지워지는 변경 파일을 찾아서 `alter_column`으로 고쳐요.
- 빈 DB에는 `upgrade head`, 이미 테이블이 있는 DB에는 `stamp head`를 골라 써요.

## 앞에서 배운 것

- `CREATE TABLE`, `ALTER TABLE ADD COLUMN`, 외래 키(SQL 과목), `Depends`와 `yield`로 요청마다 연결 열기(136), 환경 변수가 `.env`보다 우선인 것(189), fixture와 `dependency_overrides`(190), 로그인과 `get_user`(191).
- 여기서 처음 나오는 것: `DeclarativeBase`, `Mapped`, `mapped_column`, `create_engine`, `Session`, `select`, `session.scalars`, `session.get`·`add`·`commit`·`refresh`·`delete`, `IntegrityError`, `alembic init`·`revision`·`upgrade`·`downgrade`·`stamp`·`current`·`history`·`check`, `server_default`, 명령 앞에 붙이는 `DSN=…`.

## 다루는 것

- 데이터베이스를 따로 둔 이유: 두 폴더가 같은 테이블을 쓰면 오늘 추가한 열이 앞 강의의 코드에 영향을 줘요. `orm_demo`는 주문이 있는 상태로, `orm_test`는 비운 상태로 시작해서 `stamp`와 `upgrade`를 모두 실행해 봐요.
- 도구는 SQLAlchemy예요. 처음에는 SQLModel로 만들었다가, 회사 코드에서 더 자주 만나는 SQLAlchemy로 2026-12-30에 바꿨어요. SQLModel은 FastAPI 공식 문서에 나오는 이름이라 노트와 해설에 관계만 적어요.
- `models.py`(JSON의 모양, 값 검사)와 `tables.py`(테이블의 모양, 검사 없음)의 차이, 반환 타입이 없으면 `password_hash`까지 나가는 것.
- 복사한 `.venv`가 옛 폴더를 가리키는 문제.
- `products.py`와 `orders.py`는 직접 고치고, 나머지(`tables.py`, `auth.py`, `conftest.py`, `test_auth.py`, `env.py`, `try_orm.py`, SQL 두 개)는 받아서 읽어요.
- `Text`, `Identity`, `CheckConstraint`로 `shop.sql`과 똑같은 테이블을 만드는 것. 두 DB의 정의를 `pg_dump`로 비교해 같은 것을 확인했어요.
- 접속 주소는 `alembic.ini`에 적지 않고 `env.py`가 `db.py`의 `engine`을 써요. 비밀번호가 Git에 올라가지 않고 `%` 기호 처리도 필요 없어요.
- `commit`을 경로 함수 안에서 호출해 응답보다 먼저 저장하는 것(8강의 방식과 다른 점).

## 다루지 않는 것

- `relationship`과 여러 테이블을 함께 조회하기, 비동기 세션, `Annotated`로 만드는 `SessionDep`(노트에 이름만), Alembic의 갈래와 `merge`(노트에 이름만), `--sql`로 SQL만 뽑기, 행이 많은 테이블을 서비스를 멈추지 않고 바꾸는 방법. 연결 풀은 19강에서 다뤄요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s204`이고 테스트는 24개예요. 15강은 이 코드가 아니라 `s191`에서 이어져요.

## 근거

- 화면과 숫자는 `204-fastapi-orm/tools/demo.py`가 2026-12-30에 리눅스에서 Python 3.15.3, FastAPI 0.168.3, SQLAlchemy 2.1.10, Alembic 1.20.1, psycopg 3.3.10, PostgreSQL 18.7로 실행한 결과예요. 전체 화면은 `tools/out/res.json`에 있어요. Mac과 Windows에서는 실행하지 않았어요.
- 이름 변경이 추가와 삭제로 나오고 만들어진 파일을 직접 확인해야 한다는 내용은 [Alembic 자동 생성 문서](https://alembic.sqlalchemy.org/en/latest/autogenerate.html), 앱을 켜기 전에 별도의 스크립트로 변경 파일을 실행한다는 내용은 [FastAPI SQL 데이터베이스 문서](https://fastapi.tiangolo.com/tutorial/sql-databases/)에서 확인했어요(2026-12-30). CHECK 조건과 `server_default`가 바뀐 것을 `alembic check`가 알리지 않는 것은 직접 바꿔 보고 확인했어요.
- 테스트에서 세션을 접속의 트랜잭션에 끼워 넣고 되돌리는 방법은 [SQLAlchemy 문서](https://docs.sqlalchemy.org/en/21/orm/session_transaction.html)의 예를 따랐어요.
- 36쪽의 배포 순서와 큰 테이블에서 다른 요청이 기다릴 수 있다는 내용은 설명이고, 실제 서비스에 배포해 보지는 않았어요.
