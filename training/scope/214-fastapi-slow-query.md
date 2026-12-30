# 214 느린 조회 찾아 고치기 범위

214 `fastapi-slow-query`(느린 조회 찾아 고치기, FastAPI 20강)는 주문이 100만 건이 되자 관리자의 주문 목록이 3초 걸리는 장면에서 시작해요. 데이터베이스에게 어떻게 찾았는지 묻고, 인덱스와 나눠 받기와 `JOIN`으로 고쳐요. 19강 끝의 `~/shop-api`(s209)를 이어 써요.

## 끝나면 할 수 있는 일

- 느린 요청을 찾는 시간과 답을 만드는 시간으로 나눠요.
- `EXPLAIN ANALYZE`에서 `Scan`, `Rows Removed by Filter`, `Execution Time`을 읽어요.
- 자주 도는 조회에 맞는 인덱스를 만들고, 인덱스가 안 쓰이는 두 까닭을 말해요.
- 목록을 `limit`과 `before`로 나눠 주고 `OFFSET`과 견줘요.
- N+1을 SQL 수로 찾아 `JOIN` 한 번으로 바꾸고, 남의 주문이 섞이지 않는지 테스트로 지켜요.

## 앞에서 배운 것

- `LIMIT`, `OFFSET`(36), `JOIN`(40), `EXPLAIN` 화면 읽기(41), 트랜잭션(43), 쿼리 매개변수(132), psycopg(136), 고객과 관리자의 권한(191), 출고 화면의 조회(206), 부하 시험과 연결 풀(209).
- 여기서 처음 나오는 것: 100만 줄, `Query(ge=…, le=…)`, `EXPLAIN ANALYZE`, `CREATE INDEX`, 두 칸 인덱스, `before`로 이어 받기, N+1, `log_min_duration_statement`, `log_statement`.

## 다루는 것

- 큰 답이 느린 요청과 찾기가 느린 요청의 차이, 고객 50명일 때의 시간.
- 다 읽는 조회와 인덱스로 찾는 조회, 기본 키의 인덱스, 흔한 값과 계산한 칸에서 인덱스가 안 쓰이는 것, 인덱스가 저장을 늦추는 정도.
- `OFFSET`이 뒤로 갈수록 느린 것과 새 주문이 끼면 겹치는 것, 주문이 없는 고객이 가장 느려지는 것과 `(user_id, id)`.
- 주문마다 상품 이름을 묻는 코드 101번과 `JOIN` 1번, 고치는 순서.

## 다루지 않는 것

- 인덱스 종류(GIN, 부분 인덱스, 표현식 인덱스), 통계와 `autovacuum` 조절, 파티션, 읽기 전용 복제본, 글자 찾기. `CONCURRENTLY`는 이름과 까닭만 적어요.
- SQLAlchemy의 `selectinload`는 강사용에 이름만 적어요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s214`이고 테스트는 55개예요. `GET /orders`는 최근 주문 스무 건과 `productName`을 줘요. `indexes.sql`이 늘었고, `ORDER_COLS`에는 `orders.`이 붙어요. 21강은 주문 수와 상관없이 시작해요.

## 근거

- 화면과 숫자는 `214-fastapi-slow-query/tools/demo.py`가 2026-12-30에 코어 네 개짜리 Linux에서 Python 3.15.3, FastAPI 0.168.3, psycopg 3.3.10, PostgreSQL 18.7로 실행한 결과예요. 시간은 세 번에서 다섯 번 재서 가운데 값을 썼고, 전체 값은 `tools/out/res.json`에 있어요.
- `ANALYZE`가 정말 실행하는 것, 큰 `OFFSET`, 여러 칸 인덱스의 앞 칸, 인덱스를 만드는 동안 쓰기가 막히는 것은 PostgreSQL 18 문서에서 확인했어요(2026-12-30).
- Windows와 Mac에서는 실행하지 않았어요. 슬라이드 움직임은 브라우저로 보지 못했어요.
