# 214 느린 조회 찾아 고치기 범위

214 `fastapi-slow-query`(느린 조회 찾아 고치기, FastAPI 20강)는 주문이 100만 건으로 늘자 관리자의 주문 목록이 3초 걸리는 문제에서 시작해요. PostgreSQL의 실행 계획에서 원인을 찾고, 인덱스와 나눠 보내기와 `JOIN`으로 고쳐요. 19강까지 만든 `~/shop-api`(s209)를 이어서 써요.

## 끝나면 할 수 있는 일

- 느린 요청의 시간을 조회하는 시간과 응답을 만드는 시간으로 나눠요.
- `EXPLAIN ANALYZE`에서 `Scan`, `Rows Removed by Filter`, `Execution Time`을 읽어요.
- 자주 실행하는 조회에 맞는 인덱스를 만들고, 인덱스가 쓰이지 않는 이유 두 가지를 설명해요.
- 목록을 `limit`과 `before`로 나눠 보내고 `OFFSET`과 비교해요.
- N+1 문제를 SQL 횟수로 찾아 `JOIN` 한 번으로 바꾸고, 다른 고객의 주문이 섞이지 않는지 테스트로 확인해요.

## 앞에서 배운 것

- `LIMIT`, `OFFSET`(36), `JOIN`(40), `EXPLAIN` 화면 읽기(41), 트랜잭션(43), 쿼리 매개변수(132), psycopg(136), 고객과 관리자의 권한(191), 출고 화면의 조회(206), 부하 시험과 연결 풀(209).
- 여기서 처음 나오는 것: 100만 행, `Query(ge=…, le=…)`, `EXPLAIN ANALYZE`, `CREATE INDEX`, 열 두 개를 묶은 인덱스, `before`로 이어 받기, N+1, `log_min_duration_statement`, `log_statement`.

## 다루는 것

- 응답이 커서 느린 요청과 찾는 데 오래 걸리는 요청의 차이, 고객 50명일 때의 시간.
- 테이블을 모두 읽는 조회와 인덱스로 찾는 조회, 기본 키의 인덱스, 대부분의 행이 맞는 조건과 열을 계산한 조건에서 인덱스가 쓰이지 않는 것, 인덱스가 저장을 늦추는 정도.
- `OFFSET`이 뒤 페이지로 갈수록 느린 것과 새 주문이 들어오면 겹치는 것, 주문이 없는 고객이 가장 느려지는 것과 `(user_id, id)`.
- 주문마다 상품 이름을 조회하는 SQL 101번과 `JOIN` 1번, 고치는 순서.

## 다루지 않는 것

- 인덱스 종류(GIN, 부분 인덱스, 표현식 인덱스), 통계와 `autovacuum` 조절, 파티션, 읽기 전용 복제본, 문자열 검색. `CONCURRENTLY`는 이름과 쓰는 이유만 적어요.
- SQLAlchemy의 `selectinload`는 강사용에 이름만 적어요.

## 다음 강의로 넘기는 모양

완성 코드는 `131-fastapi-first/tools/shop-api-steps/s214`이고 테스트는 55개예요. `GET /orders`는 최근 주문 스무 건과 `productName`을 보내요. `indexes.sql`이 추가됐고, `ORDER_COLS`에는 `orders.`이 붙어요. 21강은 주문 수와 상관없이 시작해요.

## 근거

- 화면과 숫자는 `214-fastapi-slow-query/tools/demo.py`를 2026-12-30에 코어가 네 개인 Linux에서 Python 3.15.3, FastAPI 0.168.3, psycopg 3.3.10, PostgreSQL 18.7로 실행한 결과예요. 시간은 세 번에서 다섯 번 재서 중간값을 썼고, 전체 값은 `tools/out/res.json`에 있어요.
- `ANALYZE`가 SQL을 실제로 실행하는 것, 큰 `OFFSET`, 여러 열 인덱스의 앞 열, 인덱스를 만드는 동안 쓰기가 막히는 것은 PostgreSQL 18 문서에서 확인했어요(2026-12-30).
- Windows와 Mac에서는 실행하지 않았어요. 슬라이드 움직임은 브라우저로 보지 못했어요.
