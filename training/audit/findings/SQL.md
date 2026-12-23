# SQL 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| 데이터 조회와 수정 (SELECT, UPDATE) (`training/36-sql-basics`) | 일부 | 2 | 1 | 2 | 보강 |
| 제약 조건으로 테이블 설계하기 (`training/37-sql-constraints`) | 일부 | 1 | 1 | 5 | 보강 |
| 조건식과 CASE (`training/38-sql-case`) | 일부 | 0 | 2 | 2 | 보강 |
| 집계 함수와 GROUP BY (`training/39-sql-aggregate`) | 일부 | 1 | 1 | 2 | 보강 |
| UNION과 JOIN (`training/40-sql-union-join`) | 일부 | 0 | 0 | 5 | 유지 |
| 서브쿼리 (`training/41-sql-subquery`) | 전부 | 0 | 0 | 6 | 유지 |
| 다른 테이블 기준으로 추가·수정·삭제 (`training/42-sql-insert-select`) | 전부 | 0 | 1 | 5 | 보강 |
| 트랜잭션 (`training/43-sql-transaction`) | 일부 | 0 | 1 | 4 | 보강 |
| 파이썬에서 PostgreSQL 사용하기 (`training/44-python-postgres`) | 일부 | 0 | 3 | 5 | 보강 |

## 데이터 조회와 수정 (SELECT, UPDATE)

`training/36-sql-basics` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README와 슬라이드의 SQL, 실습 칸, 장면형 실습은 PGlite 0.6.0(PostgreSQL 19)으로 실행했어요. docker와 psql 전용 명령(`CREATE/DROP DATABASE`, `\c`, `\d`, `\dt`, `\q`)은 허락 범위 밖이라 실행하지 않았어요.

공통 문제 표시: R1, R2, R6, R7: 실습 칸이 완성된 문장을 실행만 하게 해서 스스로 쓰는 문제가 없어요

### 심각 · 36-1 · `training/36-sql-basics/README.md:234`

- 원문: `` 슬라이드 34쪽의 `member` 표(`tools/files.py`)를 만든 뒤 쳐요. ``
- 문제: 실습 5에 필요한 `member` 표를 만드는 SQL이 README와 슬라이드 어디에도 없어요. 가리킨 `tools/files.py`는 덱을 만드는 파이썬 파일이라 `CREATE TABLE` 줄이 파이썬 리스트 안에 있고 값은 튜플이에요. 터미널로 따라 하는 수강생은 실습 5와 34~37쪽(10월 가입 회원, DISTINCT, 등급 올리기, 탈퇴)을 시작할 수 없어요. 브라우저 칸은 숨은 `m-make` 칸이 표를 먼저 만들어 줘서 돼요.
- 근거(실행): README의 SQL을 실습 1부터 순서대로 PGlite 0.6.0(PostgreSQL 19)에서 실행: 실습 5의 세 문장이 모두 `ERROR:  relation "member" does not exist`. `CREATE TABLE member`를 README와 slides/에서 찾으면 0건이고 practice.json의 숨은 `m-make` 칸에만 있어요.
- 고칠 방법: 실습 5 첫머리에 `CREATE TABLE member (...)`와 `INSERT INTO member ...` 6줄을 sql 칸으로 넣고 `(6 rows)` 결과까지 보여 줘요. `practice.json`의 `m-make` 코드를 그대로 옮기면 돼요. 34쪽에도 표를 만드는 문장이 어디 있는지 한 줄로 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 사이트의 실습 탭 그대로 치면 실습 5에서 relation "member" does not exist로 멈춰요(PGlite에서 확인). 만드는 SQL은 README, 슬라이드, 노트, 바로 쳐 보기 화면, 앞 강의 어디에도 보이지 않고, 가리키는 tools/files.py는 링크도 내려받기도 없는 파이썬 목록 파일이에요.

### 심각 · 36-2 · `training/36-sql-basics/slides/t-time.html:3`

- 원문: `TIMESTAMPTZ는 시간대를 기억해서 보는 곳의 시각으로 바꿔 보여 줘요`
- 문제: `TIMESTAMPTZ`는 입력한 시간대를 저장하지 않아요. UTC로 바꾼 순간만 저장하고, 보여 줄 때 지금 접속의 시간대로 바꿔요. 이 제목대로 배우면 "뉴욕에서 넣은 값인지 나중에 꺼내 볼 수 있다"고 잘못 설계해요. 같은 장 노트(23줄 "TIMESTAMPTZ는 시간대까지 담아요")와 `practice.json:171` 칸 제목도 같아요. 같은 강의의 "직접 해 보기"는 처음 입력한 지역 이름을 따로 두지 않는다고 바르게 적어서 한 강의 안에서 말이 달라요. README:73은 맞아요.
- 근거(공식문서): PGlite 0.6.0(PostgreSQL 19): '2026-11-17 09:30'(서울 접속), '09:30+09', '00:30+00', '2026-11-16 19:30 America/New_York'을 TIMESTAMPTZ에 넣으면 timestamptz_send 값이 모두 0003036cc36a3200이고 COUNT(DISTINCT tz)는 1. 문서 https://www.postgresql.org/docs/18/datatype-datetime.html, https://www.postgresql.org/docs/19/datatype-datetime.html (2026-12-22 확인). 사이트 36강 직접 해 보기 탭을 Chromium으로 눌러 '처음 입력한 지역 이름은 따로 두지 않아요'가 두 번째 문제에 답한 뒤에만 보이는 것을 확인
- 고칠 방법: 제목을 "TIMESTAMPTZ는 순간을 저장하고, 보는 곳의 시각으로 바꿔 보여 줘요"로 바꾸고, "입력한 시간대 이름은 남지 않아요. 지역이 필요하면 열을 따로 둬요"를 한 줄 더해요. 노트와 practice.json 제목도 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. 18판과 19판 문서 모두 처음 시간대는 보관하지 않는다고 적었고, 네 시간대로 넣은 같은 순간이 저장된 값까지 똑같았어요. 처음에는 직접 해 보기 탭이 바로잡는다고 보고 큼으로 매겼는데, 눌러 보니 처음 입력한 지역은 남지 않는다는 말은 마지막 문제에 답한 뒤에야 나오고 슬라이드, 노트, 실습 칸 제목은 그대로 틀려서 심각으로 올려요.

### 큼 · 36-3 · `training/36-sql-basics/slides/u-oops.html:20`

- 원문: `지운 데이터는 다시 INSERT하는 수밖에 없어요.`
- 문제: 28쪽에서 `UPDATE product SET price = 0;`과 `DELETE FROM product;`를, 29쪽에서 `type_time`까지 지우는 `DROP TABLE`을 보여 준 뒤 31~33쪽은 데이터가 남아 있는 것처럼 이어져요. 14쪽의 INSERT를 다시 치라거나 28쪽은 눈으로만 보라는 안내가 없어요. 슬라이드를 터미널로 따라 친 수강생은 그 뒤 결과가 모두 달라지는데 이유를 알 수 없어요.
- 근거(실행): 슬라이드 SQL을 쪽 순서대로 PGlite에서 실행: 31쪽 `name = '웹캠'`은 `(0 rows)`(슬라이드는 1줄), 32쪽 `WHERE id < 4`는 `(0 rows)`(슬라이드는 3줄), 33쪽은 `UPDATE 0`과 `ERROR:  relation "type_time" does not exist`. 브라우저 칸은 `p-reload`가 데이터를 다시 넣어서 되고, README 실습에는 전체 DELETE가 없어서 심각으로 잡지 않았어요.
- 고칠 방법: 28쪽 끝에 "표를 비웠으면 14쪽 INSERT를 다시 쳐요"를 넣고, 29쪽은 `type_time`을 지우는 목록에서 빼거나 33쪽 날짜 예제를 29쪽 앞으로 옮겨요. 사고 장면은 `product`를 복사한 연습 표로 보여 줘도 돼요.
- 작업 크기: 소

### 작음 · 36-5 · `training/36-sql-basics/README.md:206`

- 원문: `` `SUM`, `AVG` 같은 다른 계산과 묶어 세기는 다음 SQL 챕터에서 배워요. ``
- 문제: 바로 다음은 2강 제약 조건이고 `SUM`, `AVG`, 묶어 세기는 4강이에요. 20쪽(`slides/w-null.html:17`)도 같아요.
- 근거(원문대조): 39-sql-aggregate/README.md 학습 목표에서 `SUM`, `AVG`, `GROUP BY`를 처음 가르치고, 37 README에는 없어요.
- 고칠 방법: "SQL 4강에서 배워요"로 바꿔요.
- 작업 크기: 소

### 작음 · 36-4 · `training/36-sql-basics/slides/w-in.html:4`

- 원문: `긴 문장 · 결과 4줄`
- 문제: 화면이 짧은 문장(`IN`)으로 바뀐 뒤에도 위 라벨은 "긴 문장"이에요. 멈춘 마지막 화면에는 짧은 문장만 남아서 견줄 긴 문장(OR 두 개)이 보이지 않아요.
- 근거(화면): 18쪽을 Chromium으로 끝까지 재생한 화면에서 라벨은 "긴 문장 · 결과 4줄", 아래 코드는 `IN` 문장이에요.
- 고칠 방법: 긴 문장과 짧은 문장을 위아래로 나란히 두거나 라벨을 "긴 문장을 짧게"로 바꿔요.
- 작업 크기: 소

## 제약 조건으로 테이블 설계하기

`training/37-sql-constraints` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README와 슬라이드의 SQL, 실습 칸, 장면형 실습은 PGlite 0.6.0(PostgreSQL 19)으로 실행했어요. docker와 psql 전용 명령(`\d`, `\dt`)은 허락 범위 밖이라 실행하지 않았어요.

공통 문제 표시: R1, R2, R7: 실습 칸이 완성된 문장을 실행만 하게 해서 스스로 쓰는 문제가 없어요

### 심각 · 37-1 · `training/37-sql-constraints/README.md:82`

- 원문: `이름 없음, 열 이름이 나와요`
- 문제: 수업에서 쓰는 PostgreSQL 18부터 `NOT NULL`도 이름이 있는 제약 조건이에요. 이름을 안 붙이면 `member_name_not_null`처럼 지어 주고, `CONSTRAINT 이름 NOT NULL`로 직접 붙이거나 `DROP CONSTRAINT`로 뺄 수도 있어요. 12쪽(`slides/k-rule.html:28` "NOT NULL은 이름이 없어요"), 30쪽 노트(`slides/a-drop.html:16`), 퀴즈 a2(`quiz.json:197` "이름이 없는 `NOT NULL`")가 같은 말을 되풀이해요. 규칙 이름을 다루는 강의라 `DROP CONSTRAINT`로는 못 뺀다고 잘못 판단하게 돼요. 오류 문장에 이름이 안 나온다는 말과 `ALTER COLUMN ... DROP NOT NULL`로 빼는 방법은 맞아서 따라 하기가 막히지는 않아요.
- 근거(공식문서): PostgreSQL 18 릴리스 노트 https://www.postgresql.org/docs/18/release-18.html (2026-12-22): "Store column NOT NULL specifications in pg_constraint", 이름을 지정할 수 있다고 적혀 있어요. 실행(PGlite, PostgreSQL 19): `SELECT conname, contype FROM pg_constraint ...` 결과가 `member_name_not_null | n`, `ALTER TABLE member DROP CONSTRAINT member_name_not_null;`이 `ALTER TABLE`로 성공하고 그 뒤 NULL이 들어가요.
- 고칠 방법: 표의 칸을 "`표_열_not_null`(18부터). 오류에는 이름 대신 열 이름이 나와요"로 고치고, 12쪽과 30쪽 노트도 같은 말로 바꿔요. 퀴즈 a2는 "이름이 없는"을 빼면 정답이 그대로 맞아요.
- 작업 크기: 소
- 재확인: 심각 그대로. 교안이 쓰는 18판부터 NOT NULL에도 이름이 붙고(18판 릴리스 노트와 회귀 테스트 출력의 _a_not_null), 19판에서 DROP CONSTRAINT member_name_not_null이 그대로 성공했어요. README, 12쪽, 30쪽 노트, 확인 문제 a2가 모두 이름이 없다고 가르치고 바로잡는 곳이 없어서 이름으로는 못 지운다고 잘못 판단하게 돼요.

### 큼 · 37-2 · `training/37-sql-constraints/practice.json:127`

- 원문: `NOT NULL을 붙인 열은 비워 둘 수 없어요`
- 문제: 보이는 실습 칸 34개 중 11개가 다른 장의 제목과 쪽 번호를 달고 있어요. 이 칸은 `UNIQUE` 실습(맞는 쪽 9)인데 제목이 `NOT NULL`이고, `N쪽` 버튼을 누르면 6쪽이 열려요. `ALTER TABLE ... ADD CONSTRAINT`(al-add, 맞는 쪽 28)는 "TRUNCATE로 비우고…", `ON DELETE CASCADE`(fk-cascade, 23)는 "만들 때는 부모부터…"예요. 나머지는 df(7), nm(11), sr(14), fk-restrict와 fk-setnull(24), tr-fix(33), ex-make(35), tc-fk(27)예요. 새 개념 셋 중 하나가 다른 개념의 이름으로 소개돼서 제목을 믿으면 출력과 이어지지 않아요.
- 근거(원문대조): practice.json의 칸 코드와 slides/*.html의 코드를 줄 단위로 견줬어요(run/sql-1/titles.py). 원인은 `training/site/scripts/practice/build_sql.py:114-115`가 코드의 첫 줄(`CREATE TABLE member (`처럼 여러 장에 나오는 줄)만으로 쪽을 찾는 거예요. 화면에는 `components/practice/PracticeCell.tsx`가 이 제목을 그대로 보여 줘요.
- 고칠 방법: `build_sql.py`가 첫 줄이 아니라 칸의 모든 줄이 가장 많이 겹치는 장을 고르게 바꾸고 36~43의 practice.json을 다시 만들어요. 한 곳을 고치면 SQL 과목 전체가 같이 고쳐져요.
- 작업 크기: 중

### 작음 · 37-7 · `training/37-sql-constraints/README.md:37`

- 원문: `docker run -d --name my-pg -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 postgres:18`
- 문제: 1강과 3강은 같은 컨테이너를 `-v pgdata:/var/lib/postgresql`로 켜는데 여기만 볼륨이 없어요. 이 줄로 켠 수강생은 컨테이너를 지우면 표가 사라지고 3강 안내와도 달라요.
- 근거(원문대조): 36-sql-basics/README.md:88, 38-sql-case/README.md:34와 대조. Docker는 실행하지 않았어요.
- 고칠 방법: 1강과 같은 줄로 맞춰요.
- 작업 크기: 소

### 작음 · 37-3 · `training/37-sql-constraints/README.md:84`

- 원문: `### 번호를 자동으로 채우는 세 가지`
- 문제: README가 415줄로 400줄을 넘어요. 덜어 낼 곳: 84~92줄 번호 세 가지 비교표(17쪽과 같음), 113~121줄 TRUNCATE 표나 251~266줄 실습 중 하나(같은 내용 두 번), 266줄의 수업용 문장, 356~372줄 문제 해결 표에서 31쪽과 겹치는 줄, 392~394줄 강사용 메모예요. 앞 셋만 덜어도 400줄 아래로 내려가요.
- 근거(원문대조): `wc -l` 415줄. 규칙은 training/CLAUDE.md의 "챕터 README는 400줄 아래로 둬요".
- 고칠 방법: 비교표는 17쪽 링크 한 줄로 바꾸고 TRUNCATE 설명은 실습 쪽에만 남겨요.
- 작업 크기: 소

### 작음 · 37-4 · `training/37-sql-constraints/README.md:266`

- 원문: `TRUNCATE enrollments, lockers, courses, instructors, sports, members RESTART IDENTITY;`
- 문제: 수강생이 아직 보지 못한 표 이름이에요. `sports.sql`은 3강에서 넣고 `lockers`는 그 파일에도 없어요. 그대로 치면 오류가 나요. 27쪽(`slides/f-trfk.html:15`)에도 같은 문장이 있어요.
- 근거(원문대조): 38-sql-case/sports.sql의 `CREATE TABLE`은 sports, instructors, courses, members, enrollments 다섯 개예요.
- 고칠 방법: 이 문장을 빼거나 이 강의의 표로 만든 `TRUNCATE cart_item, member, product RESTART IDENTITY;`로 바꿔요.
- 작업 크기: 소

### 작음 · 37-6 · `training/37-sql-constraints/slides/a-col.html:12`

- 원문: `Table "public.member"`
- 문제: 29쪽 `\d member` 화면에서 실제 출력에 있던 `Indexes:` 두 줄(`member_pkey`, `member_email_key`)이 줄임 표시 없이 빠졌어요. 직접 치면 화면이 달라요.
- 근거(원문대조): `tools/out.json`의 al-col 출력에는 두 줄이 있고 슬라이드에는 없어요. `\d`는 psql 명령이라 직접 실행하지는 못했어요.
- 고칠 방법: 빠진 줄 자리에 `…`를 넣거나 두 줄을 그대로 보여 줘요.
- 작업 크기: 소

### 작음 · 37-5 · `training/37-sql-constraints/slides/sum.html:40`

- 원문: `다음에 배울 것`
- 문제: 다음에 배울 것으로 JOIN, COUNT, SUM, GROUP BY를 적었는데 바로 다음 3강은 조건 섞기와 CASE예요. JOIN은 5강, 집계는 4강이에요.
- 근거(원문대조): 37 README 아래 이동 링크와 38-sql-case/README.md 제목 대조.
- 고칠 방법: "3강에서는 조건을 섞고 CASE로 값을 붙여요"를 먼저 적어요.
- 작업 크기: 소

## 조건식과 CASE

`training/38-sql-case` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README와 슬라이드의 SQL, 실습 칸, 장면형 실습은 PGlite 0.6.0(PostgreSQL 19)으로 실행했어요. docker와 psql 전용 명령(`\dt`, `\q`, `psql -f`. en_US.utf8 정렬 순서도 확인하지 못했어요)은 허락 범위 밖이라 실행하지 않았어요.

공통 문제 표시: R1, R2, R6, R7: 실습 칸이 완성된 문장을 실행만 하게 해서 스스로 쓰는 문제가 없어요

### 큼 · 38-2 · `training/38-sql-case/README.md:108`

- 원문: `docker exec -it my-pg psql -U postgres -d shop_demo -f /tmp/sports.sql`
- 문제: Windows Git Bash는 `/tmp/sports.sql`을 Windows 경로로 바꿔서 넘겨요. 그러면 컨테이너 안에 없는 경로라 표를 넣지 못하고 이 강의의 SQL을 하나도 칠 수 없어요. Docker 2, 3, 5, 7강은 새 창마다 `export MSYS_NO_PATHCONV=1`을 먼저 치라고 적었는데, SQL 과목에는 그 말이 없고 문제 해결 표에도 없어요. 같은 자리: 34줄 `-v pgdata:/var/lib/postgresql`, 36 README:88, 39 README:35, 40 README:37이에요. 39와 40은 이 강의에서 표를 넣었으면 다시 안 해도 돼서 여기 한 건으로 적어요.
- 근거(공식문서): MSYS2 문서 https://www.msys2.org/docs/filesystem-paths/ (2026-12-22): 유닉스 경로처럼 보이는 인자는 자동으로 Windows 경로로 바뀐다고 적혀 있어요. Git for Windows 릴리스 노트도 `MSYS_NO_PATHCONV`로 끈다고 안내해요. 30 README:33-36, 31 README:34, 33 README:32, 35 README:33과 대조했어요. Windows에서 직접 돌려 보지는 못했고, 앞 강의에서 한 번 가르친 내용이라 심각으로 잡지 않았어요.
- 고칠 방법: "시작하기 전에"에 Docker와 데이터베이스 7강과 같은 한 줄과 `export MSYS_NO_PATHCONV=1` 칸을 넣고, 문제 해결 표에 `C:/...: No such file` 줄을 더해요. 36, 39, 40도 같은 줄을 넣어요.
- 작업 크기: 소

### 큼 · 38-1 · `training/38-sql-case/slides/e-sms.html:15`

- 원문: `괄호가 없으면 AND가 먼저 묶여서 전화번호 없는 할인 회원까지 섞여요.`
- 문제: 이 강의의 핵심이 괄호인데, 마무리 예제에서는 괄호를 지워도 결과가 같아요. 1960년 이전에 태어난 회원 다섯 명이 모두 전화번호가 있어서 섞일 사람이 없어요. 노트대로 괄호를 지워 본 수강생은 "없어도 되네"라고 배우게 돼요.
- 근거(실행): 실행(sports.sql을 넣은 PGlite): 괄호 있음 13줄, 괄호 없음 13줄. `birth_year <= 1960`인 다섯 명은 전화번호와 이메일이 모두 있어서 `email IS NOT NULL`로 바꿔도 11줄, 11줄로 같아요.
- 고칠 방법: 차이가 나는 조건으로 바꿔요. 예를 들어 `AND region = '구로구'`는 괄호가 있으면 3줄, 없으면 6줄이에요(실행해 본 값). 전화번호를 꼭 쓰려면 실습에서 할인 회원 한 명의 phone을 NULL로 바꾼 뒤 두 문장을 나란히 돌려요. sports.sql을 고치면 39~43강 숫자가 바뀌니 피해요.
- 작업 크기: 중

### 작음 · 38-3 · `training/38-sql-case/practice.json:55`

- 원문: `OR를 괄호로 묶으면 수영 안에서만 골라요`
- 문제: 실습 칸 20개 중 3개의 제목과 쪽이 달라요. 괄호가 없는 `noparen` 칸(맞는 쪽 3)이 "괄호로 묶으면"이라는 제목이고, `paren-and`(10), `case-wrong`(15)도 앞 장 제목이에요. `sort-level`, `null-sort`, `nulls-last` 칸은 쪽을 못 찾아 숨겨져서, 학습 목표인 `ORDER BY CASE`와 `NULLS LAST`를 브라우저에서 쳐 볼 칸이 없어요. README 실습 4와 퀴즈 o2, o3은 있어요.
- 근거(원문대조): practice.json 399, 430, 461줄 `"hidden": true`와 slides/의 코드 대조. 원인은 37-2와 같은 `build_sql.py`예요.
- 고칠 방법: `build_sql.py`를 고친 뒤 다시 만들고, 숨은 세 칸은 22~24쪽에 이어요.
- 작업 크기: 소

### 작음 · 38-4 · `training/38-sql-case/slides/o-dir.html:11`

- 원문: `글자 기준은 가나다 순이라 고급, 중급, 초급(ㄱ, ㅈ, ㅊ) 순서로 서요.`
- 문제: 21쪽, 22쪽, 퀴즈 o2 해설은 글자를 세우면 가나다 순이라고 적고, 28쪽은 `en_US.utf8`에서 한글이 가나다 순으로 안 설 때가 있다고 적어요. 먼저 배운 말이 뒤에서 뒤집히는데 21쪽에 단서가 없어요.
- 근거(원문대조): slides/o-case.html:8, quiz.json:117, slides/x-collate.html:3과 대조. PGlite는 정렬 규칙이 C라서 en_US.utf8 순서는 실행해 보지 못했어요.
- 고칠 방법: 21쪽에 "이 세 낱말은 가나다 순으로 서요. 늘 그렇지는 않아요(28쪽)"를 더해요.
- 작업 크기: 소

## 집계 함수와 GROUP BY

`training/39-sql-aggregate` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README와 슬라이드의 SQL, 실습 칸, 장면형 실습은 PGlite 0.6.0(PostgreSQL 19)으로 실행했어요. docker와 psql 전용 명령(`docker cp`, `psql -f`)은 허락 범위 밖이라 실행하지 않았어요.

공통 문제 표시: R1, R2, R6, R7: 실습 칸이 완성된 문장을 실행만 하게 해서 스스로 쓰는 문제가 없어요

### 심각 · 39-1 · `training/39-sql-aggregate/quiz.json:161`

- 원문: `SELECT는 그다음이라 AS 이름은 ORDER BY에서만 써요.`
- 문제: PostgreSQL에서는 AS 이름을 `GROUP BY`에도 쓸 수 있어요. 이 해설대로라면 `GROUP BY 신청월`은 오류가 나야 하는데 그대로 실행돼요. README:95와 28쪽은 "ORDER BY에는 써도 돼요"까지만 적어 틀리지는 않지만, 실행 순서로만 설명해서 같은 결론에 이르게 해요.
- 근거(실행): 실행: `SELECT enroll_month AS 신청월, COUNT(*) FROM enrollments GROUP BY 신청월 ORDER BY 신청월;`이 64, 60, 63 세 줄로 나와요. 공식 문서 https://www.postgresql.org/docs/18/sql-select.html (2026-12-22): grouping_element는 "the name or ordinal number of an output column"일 수 있어요. 같은 이름을 `WHERE`에 쓰면 `column "신청월" does not exist`가 맞아요.
- 고칠 방법: 해설을 "그래서 WHERE와 HAVING에는 AS 이름을 못 쓰고 ORDER BY에는 써요"로 바꿔요. README 95줄 뒤에 "PostgreSQL은 편하게 쓰라고 `GROUP BY`에도 AS 이름을 받아 줘요. 다른 데이터베이스는 다를 수 있어요"를 한 줄 더해요.
- 작업 크기: 소
- 재확인: 심각 그대로. 강의의 sports.sql로 GROUP BY 신청월을 돌리면 오류 없이 64, 60, 63 세 줄이 나오고, 18판과 19판 SELECT 문서도 AS 이름을 ORDER BY와 GROUP BY에서 쓸 수 있다고 적었어요. 해설은 ORDER BY에서만 된다고 못 박았고 강의 안에 바로잡는 말이 없어요.

### 큼 · 39-2 · `training/39-sql-aggregate/practice.json:661`

- 원문: `18건 넘는 강좌만 보려고 WHERE에 COUNT를 넣으면 오류가 나요`
- 문제: 보이는 실습 칸 37개 중 12개가 다른 장의 제목과 쪽 번호를 달고 있어요. 이 칸은 구마다 회원 수를 세는 `HAVING` 실습(맞는 쪽 25)이고 오류도 안 나요. `HAVING` 칸 네 개(h-course 24, h-nowhere 27, h-region 25, h-alias 29)가 모두 "WHERE에 COUNT를 넣으면 오류"라는 같은 제목이라, 이 강의의 핵심인 HAVING을 칠 칸을 제목으로 찾을 수 없어요. 나머지는 five(9), count3(13), g-month(18), g-two(20), c-py-sql(31), ex-report(34), ex-vip(36), ex-sport(37)예요.
- 근거(원문대조): practice.json의 칸 코드와 slides/*.html의 코드를 줄 단위로 견줬어요(run/sql-1/titles.py). 칸 41개는 모두 실행했고, 내용은 줄 순서와 버전 문구 말고는 적힌 출력과 같아요. 원인은 37-2와 같아요.
- 고칠 방법: `build_sql.py`의 쪽 찾기를 고치고 다시 만들어요(37-2와 한 번에).
- 작업 크기: 중

### 작음 · 39-4 · `training/39-sql-aggregate/README.md:78`

- 원문: `같은 줄끼리 한 바구니에 담고, 집계 함수가 바구니마다 따로 계산해요.`
- 문제: 묶이는 과정은 17쪽에서 방향키를 누를 때마다 바구니에 담기, 한 줄로 접기 두 단계로 보여요. 다만 세 바구니가 한꺼번에 차고, 수강생이 묶는 열을 바꿔 보는 곳은 없어요. "직접 해 보기" 장면은 GROUP BY가 아니라 0과 NULL의 평균이에요. 단계 장면이 있어서 큼으로 잡지 않았어요.
- 근거(원문대조): slides/g-pic.html의 data-build-in이 order 1, 2, 3이고, site/content/experiments/39-sql-aggregate.json의 제목은 "0원 한 건이 평균을 얼마나 낮출까?"예요.
- 고칠 방법: 강좌 11번 신청 6줄로 `GROUP BY enroll_month`와 `GROUP BY enroll_month, status`를 번갈아 고르고, 3줄과 5줄 중 몇 줄이 될지 먼저 맞히는 장면을 하나 더해요.
- 작업 크기: 중

### 작음 · 39-3 · `training/39-sql-aggregate/README.md:203`

- 원문: `### 5. 회원이 10명 넘게 사는 구`
- 문제: 제목은 "넘게"인데 문장은 `>= 10`이고 딱 10명인 강서구도 나와요. 223줄 "60만 원 넘게", 23쪽 "18건 넘는", 25쪽 "10명 넘게", 36쪽 "60만 원 넘게"도 같아요. 제목만 보고 `>`로 쓰면 결과가 달라요. 181줄은 "18건 이상"으로 맞아요.
- 근거(실행): 실행: `HAVING COUNT(*) > 10`은 2줄(영등포구, 마포구), `>= 10`은 3줄이에요.
- 고칠 방법: 제목을 모두 "이상"으로 바꿔요.
- 작업 크기: 소

## UNION과 JOIN

`training/40-sql-union-join` · 판정 `유지` · 실행 확인 `일부`

실행 메모: README와 슬라이드의 SQL, 실습 칸, 장면형 실습은 PGlite 0.6.0(PostgreSQL 19)으로 실행했어요. docker와 psql 전용 명령(`docker cp`, `psql -f`)은 허락 범위 밖이라 실행하지 않았어요.

공통 문제 표시: R1, R2, R6, R7: 실습 칸이 완성된 문장을 실행만 하게 해서 스스로 쓰는 문제가 없어요

### 작음 · rk-1-sql-union-join-4 · `training/40-sql-union-join/README.md:244`

- 원문: `` | `ERROR: syntax error at or near ";"` (JOIN 뒤) ``
- 문제: ON을 빠뜨렸을 때 메시지를 near ";" 하나만 적었어요. JOIN 뒤에 WHERE나 ORDER BY가 이어지면 near "WHERE", near "ORDER"로 나와서 표에서 찾을 수 없어요. 이 강의의 JOIN 예제는 거의 다 뒤에 WHERE나 ORDER BY가 있어요.
- 근거(실행): JOIN instructors i WHERE ...는 syntax error at or near "WHERE", JOIN instructors i ORDER BY ...는 near "ORDER"였어요(PGlite 실행).
- 고칠 방법: 메시지를 near ";", "WHERE", "ORDER"로 넓히고 "JOIN 바로 다음 낱말을 가리켜요"라고 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 40-1 · `training/40-sql-union-join/practice.json:408`

- 원문: `JOIN은 짝이 없는 줄을 결과에서 빼요`
- 문제: 실습 칸 25개 중 4개의 제목과 쪽이 달라요. 이 칸은 짝이 없는 줄을 남기는 `LEFT JOIN`(맞는 쪽 19)인데 제목은 반대로 읽혀요. `UNION` 칸(u-union, 9)도 "UNION ALL은…" 제목이고, u-all3(8), e-roster(31)도 앞 장 제목이에요.
- 근거(원문대조): practice.json의 칸 코드와 slides/*.html의 코드를 대조했어요(run/sql-1/titles.py). 원인은 37-2와 같아요. 설명은 슬라이드와 README에 바르게 있고 네 칸뿐이라 작음이에요.
- 고칠 방법: `build_sql.py`를 고치면 같이 고쳐져요.
- 작업 크기: 소

### 작음 · 40-3 · `training/40-sql-union-join/slides/e-roster.html:12`

- 원문: `회원이 지워졌는데 신청 기록만 남은 경우까지 대비하려고 LEFT JOIN으로 썼어요.`
- 문제: 2강에서 배운 외래 키 때문에 이 표에서는 그런 일이 생기지 않아요. 바로 앞 문장도 "신청 표는 짝이 반드시 있어서"라고 적어서 LEFT JOIN을 고른 이유가 어긋나요.
- 근거(실행): 실행: `DELETE FROM members WHERE member_id = 3;`이 `violates foreign key constraint "enrollments_member_id_fkey"`로 막혀요.
- 고칠 방법: 짝이 반드시 있으면 `JOIN`으로 충분하다고 적고 예제도 `JOIN`으로 바꾸거나, "외래 키가 없는 표라면"이라는 조건을 붙여요.
- 작업 크기: 소

### 작음 · 40-2 · `training/40-sql-union-join/slides/x-on.html:7`

- 원문: `같은 문장에서 이 한 곳만 고친 결과예요.`
- 문제: 왼쪽 문장은 열이 세 개인데 오른쪽 결과는 `enroll_month`, `status`까지 다섯 칸이에요. ON만 고치면 이 화면이 나오지 않아요. 오른쪽은 31쪽 문장의 결과예요. 같은 장 12줄과 퀴즈 e2의 "15번이 넘는 회원"도 강좌가 14번까지라서 "14번이 넘는"이 맞아요.
- 근거(실행): 실행: ON만 고친 문장은 `member_id | name | course_name` 세 칸 7줄이에요. sports.sql의 강좌는 14개예요.
- 고칠 방법: ON만 고친 문장의 세 칸 결과로 바꾸고 숫자를 14로 고쳐요.
- 작업 크기: 소

### 작음 · 40-4 · `training/40-sql-union-join/slides/x-where.html:13`

- 원문: `조건에 IS NULL을 더해요. 3강에서 배운 괄호로 AND와 OR를 묶어요.`
- 문제: 함정의 고친 문장이 조각(`OR i.name IS NULL`)으로만 있고 완성된 문장과 결과가 없어요. 괄호를 어디에 치는지에 따라 결과가 크게 달라지는데 확인할 화면이 없어요. README:250과 퀴즈 e3도 말로만 적었어요.
- 근거(실행): 실행: `(i.name <> '박서연' OR i.name IS NULL) AND c.sport_id = 1`은 3줄, 괄호를 빼면 다른 종목까지 섞여 12줄이에요.
- 고칠 방법: 고친 문장과 3줄 결과를 30쪽이나 README 실습에 넣고, 괄호를 빼면 몇 줄일지 묻는 칸을 하나 만들어요.
- 작업 크기: 소

## 서브쿼리

`training/41-sql-subquery` · 판정 `유지` · 실행 확인 `전부`

실행 메모: README 실습 1~4와 실습 칸 24개를 PGlite 0.6.0(PostgreSQL 19)에서 실행했어요. 줄 순서와 EXPLAIN 시간·이름을 빼고 값과 오류 문구가 모두 같아요. 초기화 없이 이어 친 경우와 직접 해 보기 장면도 돌렸어요. Docker와 psql은 쓰지 않아서 psql 프롬프트 모양은 확인하지 못했어요.

공통 문제 표시: R1, R6, R7

### 작음 · rk-1-sql-subquery-3 · `training/41-sql-subquery/README.md:214`

- 원문: `` `=` 뒤 서브쿼리가 여러 줄을 돌려줬어요 | `IN (...)`으로 바꿔요 ``
- 문제: 같은 오류는 `fee > (여러 줄)`과 SELECT 칸 서브쿼리에서도 나는데 표와 26쪽은 `=`만 원인으로 적었어요. 그때 IN으로 바꾸면 뜻이 달라져요. 비교는 MAX나 AVG로 값 하나를 만들고 SELECT 칸은 1줄로 줄여야 해요.
- 근거(실행): fee > (SELECT fee FROM courses WHERE sport_id = 1)과 SELECT 칸의 (SELECT fee FROM courses) 모두 more than one row returned by a subquery used as an expression이 났어요. 첫 문장을 IN으로 바꾸니 오류 없이 다른 뜻의 6줄이 나왔어요.
- 고칠 방법: 원인을 "값 하나 자리(=, >, SELECT 칸)"로 넓히고, 해결을 = 은 IN, 비교와 SELECT 칸은 MAX, AVG, LIMIT 1로 나눠요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 41-4 · `training/41-sql-subquery/practice.json:432`

- 원문: `"id": "s-col"`
- 문제: 실습 칸 위의 쪽 번호와 제목이 다른 장이에요. SELECT 칸 예제인 s-col과 s-ratio가 27쪽 "괄호와 AS 이름을 빼먹으면 이렇게 막혀요"에, min이 3쪽에, f-join과 f-having이 16쪽에 묶였어요. 쪽 단추를 누르면 엉뚱한 장이 열려요.
- 근거(원문대조): practice.json의 page와 slides/deck.json의 순서를 대조했어요. 실제 자리는 s-col 20, s-ratio 21, min 6, f-join 17, f-having 18쪽이에요. 칸을 자리에 묶는 site/scripts/practice/deck.py의 find()가 첫 명령이 보이는 첫 쪽을 골라서 생겨요. 네 편에 똑같이 나와요.
- 고칠 방법: 칸 이름이 슬라이드 id와 같으면 그 쪽을 먼저 쓰게 스크립트를 고치고 네 편을 다시 만들어요.
- 작업 크기: 소

### 작음 · 41-3 · `training/41-sql-subquery/practice.json:575`

- 원문: `ORDER BY가 없어서 줄 순서가 수업 화면과 다를 수 있어요`
- 문제: r-seat 칸은 `ORDER BY 남은자리, c.course_name`이 있는데 줄 순서가 다른 이유를 "ORDER BY가 없어서"라고 알려 줘요. 진짜 이유는 한글 정렬 규칙이 달라서예요. 3강에서 가르친 내용과 어긋나요. 42강 union 칸(practice.json:222)도 ORDER BY가 있는데 같은 문구예요.
- 근거(실행): 칸을 실행하면 수업은 `필라테스 중급`, 여기는 `테니스 입문`이 먼저예요. 38-sql-case/README.md:266은 shop_demo의 기본 정렬 규칙이 en_US.utf8이라 이렇게 나온다고 설명해요.
- 고칠 방법: "한글 정렬 규칙이 수업 서버(en_US.utf8)와 브라우저가 달라서 같은 값끼리 순서가 달라요. 3강의 COLLATE를 봐요"로 바꿔요.
- 작업 크기: 소

### 작음 · rk-1-sql-subquery-2 · `training/41-sql-subquery/quiz.json:73`

- 원문: `목록에 NULL이 섞이면 아무 줄도 남지 않아요.`
- 문제: NOT IN 목록에 NULL이 있으면 0줄이 된다고만 하고 이유를 12쪽, README, 해설 어디에서도 말하지 않아요. README 221줄의 해결("비어 있지 않은 열로 목록을 만들어요")은 이 데이터의 맡은 강좌가 없는 강사 찾기에는 쓸 수 없어요. 목록이 될 열이 courses.instructor_id뿐이고 5번 강좌가 비어 있어서, 안쪽에 IS NOT NULL을 걸어야 풀려요.
- 근거(실행): instructor_id NOT IN (SELECT instructor_id FROM courses)는 0줄, 안쪽에 WHERE instructor_id IS NOT NULL을 붙이니 윤태호 1명이 나왔어요. 7강에서 이 함정을 NOT EXISTS로 다시 다뤄서 작음으로 봤어요.
- 고칠 방법: "NULL과 다른지 물으면 답이 참이 아니라서 모든 줄이 걸러져요" 한 줄과 안쪽 `WHERE instructor_id IS NOT NULL` 해결을 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 41-2 · `training/41-sql-subquery/slides/cmp.html:12`

- 원문: `없어요`
- 문제: 24쪽 표가 `WHERE 열 > (…)`와 `SELECT (…)` 자리에 "같은 일을 하는 다른 방법: 없어요"라고 단정해요. 5강에서 배운 JOIN과 바로 앞 파트의 FROM 임시 표로도 할 수 있어요.
- 근거(실행): `SELECT c.course_name, c.fee FROM courses c JOIN (SELECT AVG(fee) AS a FROM courses) AS t ON c.fee > t.a ORDER BY c.fee DESC;`가 실습 1과 같은 6줄을 돌려줬어요. 같은 표를 CROSS JOIN하면 전체평균 칸도 붙어요.
- 고칠 방법: "FROM 임시 표와 JOIN(더 길어요)"로 바꿔요.
- 작업 크기: 소

### 작음 · 41-1 · `training/41-sql-subquery/slides/w-auto.html:5`

- 원문: `INSERT INTO courses VALUES (15, 2, '헬스 PT 집중'`
- 문제: 9쪽에서 강좌 하나를 넣는데 다시 지우라는 말이 화면에도 노트에도 없어요. 자기 psql에서 따라 넣고 이어 가면 20쪽과 README 실습 4가 97857.14·14 rows가 아니라 104666.67·15 rows로 나와요. 9쪽이 평균이 오른다고 스스로 말해 주어서 이유는 짐작할 수 있으니 작음으로 봤어요.
- 근거(실행): 실습 칸 24개를 초기화 없이 쪽 순서로 PGlite 0.6.0(PostgreSQL 19)에 이어 쳤어요. s-col이 `104666.67 | -34666.67`, `(15 rows)`로 나왔어요. 칸마다 초기화하면 같아요.
- 고칠 방법: 9쪽 아래에 "확인한 뒤 `DELETE FROM courses WHERE course_id = 15;`로 지워요"를 한 줄 넣어요.
- 작업 크기: 소
- 재확인: 작음 그대로. 자기 psql에 9쪽 INSERT까지 치면 20쪽과 README 실습 4가 97857.14, 14줄 대신 104666.67, 15줄로 나오는 것을 PGlite로 확인했고, 되돌리라는 말은 없어요. 하지만 막히는 곳이 없고 README 실습에는 INSERT가 없으며 사이트 실습 칸은 칸마다 새 DB로 시작하고, 9쪽이 새 강좌 때문에 평균이 104666.67이 됐다고 알려 줘서 큼으로 올리지 않았어요.

## 다른 테이블 기준으로 추가·수정·삭제

`training/42-sql-insert-select` · 판정 `보강` · 실행 확인 `전부`

실행 메모: README 실습 1~8을 차례로, 실습 칸을 칸마다 초기화해서 한 번, 초기화 없이 쪽 순서로 한 번 PGlite 0.6.0(PostgreSQL 19)에서 실행했어요. 초기화하면 값과 오류 문구가 모두 같아요. x2, e2, i2의 보기와 직접 해 보기 장면도 돌렸어요. Docker와 psql은 쓰지 않았어요.

공통 문제 표시: R1, R3, R6, R7

### 큼 · 42-1 · `training/42-sql-insert-select/slides/err-cols.html:4`

- 원문: `INSERT has more target columns than expressions`
- 문제: 슬라이드를 자기 psql에서 차례로 치면 중간에 끊겨요. 3쪽은 아직 안 만든 contact_lists에 INSERT하고, 26쪽에서 `DROP TABLE contact_lists`를 친 뒤 27쪽과 32쪽이 그 표를 다시 써요. 그래서 27쪽에서 배우려던 "열 개수가 안 맞는 오류" 대신 `relation "contact_lists" does not exist`가 나와요. 23쪽에서 40번 회원을 지워 28쪽 숫자(1, 0, 40)도 0, 0, 39가 되고, 13쪽에서 더한 열 때문에 29쪽은 `contains null values` 대신 `already exists`가 나와요. 장면마다 데이터를 새로 넣었다는 말이 수강생에게는 없어요.
- 근거(실행): 실습 칸 25개를 초기화 없이 쪽 순서로 PGlite 0.6.0에 이어 쳤어요. 순서만 다른 칸을 빼고 3, 12, 26, 27(두 칸), 28, 29, 32쪽이 적힌 출력과 달랐어요. README 실습 1~8은 차례로 치면 모두 같고, 사이트 칸은 숨은 준비 칸이 표를 채워 줘요. 문제 해결 표(README:335)에 표를 다시 만들라는 말이 있어서 심각이 아니라 큼으로 봤어요. sports.sql을 다시 넣어도 contact_lists는 남아서 실습 1을 다시 하면 `already exists`가 나는 것도 확인했어요.
- 고칠 방법: 27, 29, 32쪽에 "표를 다시 만들고 시작해요" 한 줄과 복사할 준비 문장을 넣어요. README 실습 앞에 처음으로 돌리는 묶음(`DROP TABLE IF EXISTS contact_lists, cancelled;`와 sports.sql 다시 넣기)을 두고 슬라이드에서 가리켜요. 3쪽은 표를 만든 뒤의 장면이라고 밝혀요.
- 작업 크기: 중
- 재확인: 큼 그대로. 처음에는 27쪽만 보고 제외로 적었어요. 실습 칸을 초기화 없이 덱 순서로 PGlite에 이어 치니 26쪽의 DROP 뒤 27쪽 두 칸과 32쪽이 `relation "contact_lists" does not exist`, 29쪽은 `already exists`로 달라졌고, 새로 넣으라는 말은 덱에 없지만 README 실습과 실습 칸은 맞게 나와서 큼이에요.

### 작음 · 42-6 · `training/42-sql-insert-select/README.md:348`

- 원문: `sports.sql 수강생이 받는 스포츠 센터 데이터`
- 문제: `training/42-sql-insert-select/42/`에 슬라이드 PNG 34장(6.1MB)이 커밋돼 있어요. 파일 구조 설명에도 없고 쓰는 곳도 못 찾았어요. 레포를 받는 사람이 헛갈려요.
- 근거(원문대조): `git ls-files training/42-sql-insert-select/42 | wc -l`이 34, `du -sh`가 6.1M였어요. 옆 41, 43, 44 폴더에는 이런 폴더가 없어요.
- 고칠 방법: 쓰는 곳이 없는지 한 번 더 보고 지워요.
- 작업 크기: 소

### 작음 · 42-5 · `training/42-sql-insert-select/practice.json:136`

- 원문: `"id": "union-err"`
- 문제: union-err 칸이 9쪽 "VALUES 열 줄이 SELECT 세 줄로 줄어요"에, min 칸이 3쪽에 묶여 제목과 내용이 달라요. union과 r-contact 칸의 "ORDER BY가 없어서"라는 안내도 사실과 달라요(41-3과 같은 원인).
- 근거(원문대조): practice.json의 page와 slides/deck.json을 대조했어요. 실제 자리는 union-err 10쪽, min 6쪽이에요. 칸을 자리에 묶는 site/scripts/practice/deck.py의 find()가 첫 명령이 보이는 첫 쪽을 골라서 생겨요. 네 편에 똑같이 나와요.
- 고칠 방법: 41-3, 41-4와 함께 스크립트에서 고쳐요.
- 작업 크기: 소

### 작음 · 42-2 · `training/42-sql-insert-select/quiz.json:117`

- 원문: `잇는 조건을 빼면 0명, EXISTS면 40명이 나와요`
- 문제: x2의 보기 3은 잇는 조건이 있는 EXISTS라서 39명이에요. 40명은 잇는 조건까지 뺐을 때 숫자예요. 3번을 고른 사람은 틀린 숫자로 배워요.
- 근거(실행): PGlite에서 보기 3의 문장으로 세면 39, 조건을 뺀 `EXISTS (SELECT 1 FROM enrollments e)`는 40이에요.
- 고칠 방법: "2번은 0명, 3번은 신청이 있는 39명이 나와요"로 고쳐요.
- 작업 크기: 소

### 작음 · 42-3 · `training/42-sql-insert-select/quiz.json:199`

- 원문: `` `NOT NULL`을 `NULL`로 바꿔요 ``
- 문제: e2에서 오답으로 둔 보기 1도 오류를 없애요. 문제는 "어떻게 고치나요?"라고만 물어서 답이 둘이에요.
- 근거(실행): `ALTER TABLE courses ADD COLUMN class_days VARCHAR(10) NULL;`이 `ALTER TABLE`로 성공했어요.
- 고칠 방법: 문제에 "빈칸은 계속 막으면서"를 넣거나 보기를 바꿔요.
- 작업 크기: 소

### 작음 · 42-4 · `training/42-sql-insert-select/slides/ex-idea.html:16`

- 원문: `187`
- 문제: 18쪽 enrollments 그림의 마지막 줄이 187번, 회원 11, 강좌 14예요. 실제 데이터의 187번은 회원 39예요. 같은 그림의 1, 2, 9번 줄은 맞아요.
- 근거(실행): `SELECT enrollment_id, member_id, course_id FROM enrollments WHERE enrollment_id IN (1,2,9,187)`의 마지막 줄이 `187 | 39 | 14`였고, 44강 19쪽 출력도 39예요. 18쪽 화면을 열어 11인 것을 봤어요.
- 고칠 방법: 11을 39로 고쳐요.
- 작업 크기: 소

## 트랜잭션

`training/43-sql-transaction` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 실습 1, 3, 4와 실습 칸 17개를 PGlite 0.6.0(PostgreSQL 19)에서 실행했고 칸마다 초기화하면 모두 같아요. 실습 2와 12~14쪽의 두 창, 기다림, `\q` 장면은 PGlite가 연결 하나뿐이고 Docker와 psql을 쓰지 않아서 돌리지 못했어요. PostgreSQL 18 문서(transaction-iso, sql-begin의 autocommit, app-psql의 %x)와 MySQL 8.4 implicit commit 문서로 대조했고 어긋난 것은 43-3뿐이에요.

공통 문제 표시: R1, R2, R3, R6, R7

### 큼 · 43-1 · `training/43-sql-transaction/slides/min.html:4`

- 원문: `UPDATE courses SET fee = 0;`
- 문제: 3쪽에서 BEGIN 없이 `UPDATE courses SET fee = 0;`을 치면 0원이 저장돼요. 다시 넣으라는 말이 없어서 그대로 5쪽을 치면 ROLLBACK 뒤에도 70000, 70000, 80000이 아니라 0, 0, 0이 나와요. 이 강의에서 가장 중요한 "ROLLBACK하면 돌아온다"가 자기 화면에서는 안 되는 것처럼 보여요. 뒤도 이어서 어긋나요. 16쪽에서 188번을 COMMIT한 뒤 17~20쪽의 신청 상태와 187줄, 6줄이 달라지고, 25~26쪽 수강료와 정원도 달라요.
- 근거(실행): 실습 칸 17개를 초기화 없이 쪽 순서로 PGlite 0.6.0에 이어 쳤어요. 5, 17, 18, 19, 20, 21, 25, 26쪽의 8칸이 적힌 출력과 달랐고 5쪽은 마지막 SELECT가 0, 0, 0이었어요. 칸마다 초기화하면 17칸이 모두 같고, README 실습 1, 3, 4도 새 데이터에서 같아요. README를 따라가면 막히지 않아서 심각이 아니라 큼으로 봤어요.
- 고칠 방법: 3쪽 끝에 "0원이 저장됐으니 sports.sql을 다시 넣고 다음으로 가요"를 넣어요. 이 한 줄은 "되돌리려면 원본이 있어야 한다"는 교훈도 돼요. COMMIT으로 끝나는 16, 20쪽 뒤에도 같은 안내를 둬요.
- 작업 크기: 소
- 재확인: 큼 그대로. 덱 순서로 이어 치니 5쪽의 ROLLBACK 뒤 수강료가 70000이 아니라 0이었고, 17칸 가운데 8칸이 적힌 출력과 달랐어요. 데이터를 다시 넣으라는 말이 덱에 없지만, README 실습과 실습 칸은 새 데이터로 시작해 맞게 나오고 다음 단계도 막히지 않아요.

### 작음 · 43-2 · `training/43-sql-transaction/README.md:15`

- 원문: `트랜잭션이 DML을 묶는다는 것을 말해요`
- 문제: 첫 목표와 6쪽("트랜잭션은 DML을 묶어요", "DML 묶음을 확정하거나 취소해요")은 DML만 묶는 것처럼 읽혀요. 그런데 19쪽과 README:87은 DDL인 `DROP TABLE`과 `TRUNCATE`도 ROLLBACK으로 돌아온다고 보여 줘요. DDL, DML, TCL을 나누는 목표는 6쪽에만 있고 README 본문과 확인 문제에는 없어요.
- 근거(실행): 6쪽 화면(kinds.html:28)과 19쪽 화면을 열어 대조했어요. ddl 칸을 실행하면 DROP TABLE과 TRUNCATE 뒤에 모두 187줄로 돌아와요. 확인 문제 15개에 이 구분을 묻는 것이 없어요.
- 고칠 방법: "PostgreSQL에서는 DML과 대부분의 DDL을 트랜잭션으로 묶어요"로 고치고, 문장 네 개를 셋으로 나누는 문제를 하나 넣어요.
- 작업 크기: 소

### 작음 · 43-4 · `training/43-sql-transaction/README.md:125`

- 원문: `창 두 개로 COMMIT 전후 비교하기`
- 문제: 목표 4는 `\q`로 나가면 버려지는 것도 "두 창으로 확인해요"라고 하는데 실습은 COMMIT 전후만 해요. 같은 줄을 고치면 기다리는 장면(13쪽)도 따라 할 순서가 없어요. 사이트 실습 칸도 이 파트는 0개예요.
- 근거(원문대조): README 실습 1~4, practice.json의 파트 이름, 12~14쪽 화면을 대조했어요. `\q`와 기다림은 슬라이드와 w2, w3 문제에만 있어요.
- 고칠 방법: 실습 2의 순서 표에 `\q`로 나가 보기와 같은 줄 UPDATE하기를 이어 붙여요. 기다리는 창이 멈춘 것이 아니라는 말도 같이 적어요.
- 작업 크기: 중

### 작음 · 43-5 · `training/43-sql-transaction/practice.json:8`

- 원문: `"id": "why"`
- 문제: 실습 칸 17개 중 13개가 다른 장의 쪽 번호와 제목을 달고 있어요. 첫 두 칸은 1쪽 표지 "트랜잭션"이고, 수강료 미리보기(r-fee), 정원(r-cap), 회원 탈퇴(r-quit)가 모두 20쪽 "지우기 전에 줄 수를 세고…"예요. 제목만 보고는 무엇을 하는 칸인지 몰라요.
- 근거(화면): practice.json의 page와 slides/deck.json을 대조하고 사이트의 바로 쳐 보기 탭을 열어 봤어요. 20쪽 제목이 다섯 번, 8쪽과 16쪽 제목이 되풀이돼요. 칸을 자리에 묶는 site/scripts/practice/deck.py의 find()가 첫 명령이 보이는 첫 쪽을 골라서 생겨요. 네 편에 똑같이 나와요.
- 고칠 방법: 41-4와 함께 스크립트에서 고쳐요.
- 작업 크기: 소

### 작음 · 43-3 · `training/43-sql-transaction/slides/w-wait.html:22`

- 원문: `두 사람이 동시에 고쳐도 한 사람씩 차례로 들어가서 값이 꼬이지 않아요`
- 문제: 이 장의 `capacity = capacity + 5`처럼 DB 안에서 계산할 때만 맞는 말이에요. 두 사람이 25를 읽고 각자 `SET capacity = 30`, `SET capacity = 26`을 치면 기다렸다가 나중 값이 앞 값을 덮어요. 다음 강의에서 파이썬이 값을 읽어 와 고치기 시작하니 조건을 밝혀야 해요.
- 근거(공식문서): PostgreSQL 18 문서 13.2.1 Read Committed(https://www.postgresql.org/docs/18/transaction-iso.html, 2026-12-22 확인): 먼저 고친 쪽이 COMMIT하면 기다리던 쪽은 바뀐 줄에 자기 연산을 적용해요. 두 창 장면은 PGlite가 연결 하나뿐이라 직접 돌리지 못했어요.
- 고칠 방법: "`capacity + 1`처럼 지금 값에 더하면 둘 다 반영돼요. 읽어 둔 숫자를 그대로 적으면 나중 사람이 덮어써요"로 바꿔요.
- 작업 크기: 소

## 파이썬에서 PostgreSQL 사용하기

`training/44-python-postgres` · 판정 `보강` · 실행 확인 `일부`

실행 메모: psycopg 3.3.10(PyPI 최신)과 파이썬 3.14로 tools/src의 프로그램 25개와 README 실습 2~4를, 5310번에 연 PGlite 0.6.3(pglite-socket)에 포트만 바꿔 붙여 실행했어요. 접속, 결과 꺼내기, %s, 인젝션 40명과 0명, commit과 rollback, 줄 수, 쉼표·따옴표·열 이름·닫힌 연결 오류가 적힌 것과 같아요. 비밀번호 오류(그 서버에 인증이 없음), no pq wrapper(libpq 없는 컨테이너가 필요), docker와 psql 명령은 실행하지 못했어요. Connection refused는 첫 줄이 같고, IPv6까지 시도하는 컴퓨터에서는 뒤에 줄이 더 붙어요. uv 명령은 0.14.0으로 확인했어요.

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 큼 · 44-1 · `training/44-python-postgres/README.md:34`

- 원문: `3강에서 이미 넣었다면 건너뛰어도 돼요`
- 문제: 앞 43강 실습 2가 5번 강좌 수강료를 65000으로 COMMIT하고 실습 4가 11월 취소 6줄을 지워요. 안내대로 건너뛰고 44강 실습 4를 치면 `60,000원`이 아니라 `65,000원`이 나오고 psql의 pay_amount도 65000이에요. 코드를 잘못 쳤다고 여기기 쉬운데 이유를 어디서도 말하지 않아요.
- 근거(실행): PGlite 0.6.3을 pglite-socket으로 5310번에 열고 43강 README 실습을 차례로 친 뒤, 44강 README 코드를 포트만 바꿔 psycopg 3.3.10으로 실행했어요. `10번 회원이 5번 강좌를 신청했어요 (65,000원)`, 마지막 줄 `(188, 10, 5, '2026-11', '신청', 65000)`, 전체 182줄이었어요. 새 데이터에서는 적힌 대로 60,000원, 188줄이에요.
- 고칠 방법: 42, 43강처럼 "앞 강의에서 값을 바꿨으니 다시 넣고 시작해요"로 바꿔요. 6쪽 준비 줄도 맞춰요.
- 작업 크기: 소

### 큼 · 44-3 · `training/44-python-postgres/practice.json:112`

- 원문: `"cmd": "uv init sports-app"`
- 문제: setup 칸의 정답이 `uv init sports-app`이에요. README:90과 6쪽은 `--no-package`를 "꼭 붙여요"라고 가르치는데, 배운 대로 치면 이 칸은 틀렸다고 해요. 칸이 알려 준 명령을 자기 터미널에 치면 지금 uv에서는 main.py가 안 생겨서 다음 `uv run main.py`가 멈춰요.
- 근거(실행): uv 0.14.0(2026-12-17, PyPI 최신)을 작업 폴더에 넣고 두 명령을 쳤어요. 옵션이 없으면 `src/` 폴더만 생기고 `error: Failed to spawn: main.py`, `--no-package`면 `Hello from …`이 나왔어요. ReplayCell.tsx의 same()은 글자가 같아야 통과시켜요. 같은 화면의 README에 바른 명령과 이유가 있어 되돌아올 수 있으니 심각이 아니라 큼으로 봤어요.
- 고칠 방법: 명령을 `uv init --no-package sports-app`으로 바꾸고 출력을 다시 옮겨요. 09강 practice.json(13, 115, 193, 438줄)도 옵션이 빠져 있으니 같이 고쳐요.
- 작업 크기: 소
- 재확인: 큼 그대로. 사이트 실습 칸이 `uv init --no-package sports-app`을 거절하고 옵션 빠진 명령만 받았어요. uv 0.14.0에서 그 명령은 main.py를 만들지 않아 `Failed to spawn: main.py`로 멈추지만, 같은 강의 README:90과 6쪽이 이 함정을 분명히 알려 줘서 큼이에요.

### 큼 · 44-2 · `training/44-python-postgres/practice.json:174`

- 원문: `"id": "fetchall"`
- 문제: 바로 쳐 보기 29칸이 연습이 되지 않아요. "준비하고 접속하기" 파트 19칸 중 18칸의 제목이 모두 8쪽 "with 블록 안에서만 연결이 열려 있어요"이고, 칠 명령도 모두 `uv run main.py`예요. 어떤 main.py를 실행하는지 코드가 보이지 않아서 fetchall, dict_row, %s, 인젝션, 오류 장면을 구별할 수 없어요. 결과를 예상할 거리도 바꿔 볼 것도 없어요. enroll과 rollback, dup, nocommit은 23쪽과 24쪽 "설치 오류 두 가지"에 묶였어요.
- 근거(화면): 사이트의 바로 쳐 보기 탭을 열어 파트마다 펼쳐 봤어요. 8쪽 제목이 18번 이어지고 칸에는 빈 프롬프트만 있어요. practice.json과 slides/deck.json을 대조하면 fetchall 9, fetchone 11, param 14, e-col 28쪽처럼 실제 자리가 따로 있는데 모두 8쪽이고, 저장을 다루는 enroll(18쪽)은 23쪽, rollback(21쪽)은 24쪽이에요. 칸을 자리에 묶는 site/scripts/practice/deck.py의 find()가 첫 명령이 보이는 첫 쪽을 골라서 생겨요. 네 편에 똑같이 나와요. 여기서는 명령이 모두 같아서 가장 심해요.
- 고칠 방법: 칸마다 실행하는 main.py(tools/src/*.py)를 위에 보여 주고 실제 쪽에 묶어요. 실행 전에 출력을 고르게 하는 예측을 붙이고, 오류 칸은 틀린 줄 찾기로 바꿔요. 같은 명령만 되풀이하는 칸은 8~10개로 줄여요.
- 작업 크기: 대

### 작음 · 44-8 · `training/44-python-postgres/README.md:101`

- 원문: `password=cafe1234`
- 문제: 비밀번호를 main.py에 적은 채 끝나요. 내 컴퓨터 연습용이라 지금 새는 것은 아니지만, 진짜 비밀번호는 코드에 적거나 GitHub에 올리지 않는다는 말이 한 줄도 없어요. Git 과목(04-git-diff)에서 `.env`를 .gitignore로 숨기는 연습을 했는데 여기서 이어 주지 않아요.
- 근거(원문대조): 44강 README, 슬라이드, 퀴즈에서 `.env`, 환경 변수, GitHub, .gitignore를 찾았지만 0건이에요. 04-git-diff/README.md:115~129는 `.env`를 .gitignore에 적는 법만 가르치고, 파이썬이 그 값을 읽는 법은 앞 강의 README에 없어요.
- 고칠 방법: 7쪽과 실습 2에 "연습용 비밀번호라서 적었어요. 진짜 비밀번호는 코드에 적지 않아요"를 넣고 04강 .gitignore와 뒤에서 배울 강의를 가리켜요.
- 작업 크기: 소

### 작음 · 44-4 · `training/44-python-postgres/README.md:231`

- 원문: `따옴표는 psycopg가 붙여요`
- 문제: 바로 앞 17쪽은 psycopg가 SQL과 값을 따로 보낸다고 옳게 설명하는데, 여기서는 따옴표를 붙여 준다고 해요. 값을 글자에 끼워 넣는다는 오해가 다시 생겨요. e-params.html:19~20과 quiz.json:207도 같은 말이에요.
- 근거(공식문서): psycopg 3 문서 https://www.psycopg.org/psycopg3/docs/basic/from_pg2.html (2026-12-22 확인)의 Server-side binding: 쿼리와 값을 클라이언트에서 합치지 않고 서버로 따로 보낸다고 적었어요. 오류 문구 IndeterminateDatatype은 실행해서 같게 나왔어요.
- 고칠 방법: "값은 따로 가니까 따옴표가 필요 없어요. 따옴표 안의 %s는 글자로 읽혀요"로 바꿔요.
- 작업 크기: 소

### 작음 · 44-7 · `training/44-python-postgres/slides/enroll.html:3`

- 원문: `수업 TODO`
- 문제: 혼자 배우는 사람은 본 적이 없는 "수업 코드"와 "수업 TODO"를 기준으로 설명해요. 18쪽 제목, README 실습 4 제목, t3 문제가 "수업 TODO"이고, 포트 5433, sports_id, LEFT JOIN과 DISTINCT를 뺐다는 설명도 원본을 모르면 뜻이 없어요. 43강 6쪽과 14쪽에도 있어요.
- 근거(원문대조): README 4줄, 슬라이드 11장, quiz.json:29와 168에서 찾았어요. training/CLAUDE.md:112는 누구나 따라 할 일반 예제로 쓰라고 해요.
- 고칠 방법: 제목을 "수강료를 SELECT로 꺼내 INSERT에 넣어요"로 바꾸고, 원본 코드와 다른 점은 강사용 접힌 칸으로 옮겨요.
- 작업 크기: 중

### 작음 · 44-5 · `training/44-python-postgres/slides/sum.html:22`

- 원문: `다음에는 이 함수들을 웹 서버에 붙여서`
- 문제: 바로 다음 강의는 데이터 분석 1강(NumPy와 pandas)이에요. 웹 서버에 붙이는 일은 나오지 않아서 다음 강의를 열면 어리둥절해요.
- 근거(원문대조): README:9와 276의 다음 챕터 링크가 45-numpy-pandas예요. FastAPI 자리(131~137)는 아직 비어 있어요.
- 고칠 방법: "나중에 웹 서버를 배우면 이 함수들을 붙여요. 다음 강의는 데이터 분석이에요"로 바꿔요. 노트도 맞춰요.
- 작업 크기: 소

### 작음 · 44-6 · `training/site/content/experiments.json:1263`

- 원문: `다시 실행하지 않고 같은 커서로 한 번 더 읽었어요`
- 문제: 직접 해 보기가 "기본 커서", "같은 커서"라고 하는데 이 강의는 커서를 가르치지 않아요. 본문 코드는 늘 `conn.execute(...).fetchone()`을 한 줄로 써서, 같은 결과에서 두 번 읽는 코드가 어떤 모양인지도 알 수 없어요.
- 근거(원문대조): scope/44-python-postgres.md가 커서 객체를 다루지 않는다고 적었어요. 값은 맞아요. psycopg 3.3.10에서 첫 번째 `(0,)`, 두 번째 `None`이 나왔어요.
- 고칠 방법: `result = conn.execute(...)`로 받아 `result.fetchone()`을 두 번 부르는 코드를 보여 주고 "같은 결과"라고 불러요.
- 작업 크기: 소
