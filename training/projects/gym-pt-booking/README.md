# 헬스장 PT 예약 데이터베이스

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| SQL | 응용 | 3.5시간 | SQL 1~9강 |

<!-- /curriculum:top -->

> 작은 헬스장의 회원, 트레이너, 수업, 예약을 표 네 개로 설계하고, 운영자가 묻는 질문 10개에 SQL로 답해요. 탈퇴 회원의 예약을 지우고, 다음 달 수업을 한 번에 만들고, 정원을 넘는 예약 옮기기는 트랜잭션으로 되돌려요. 마지막에는 파이썬 프로그램이 예약 한 건을 저장해요. SQL 과목에서 배운 제약 조건, CASE, 집계, JOIN, 서브쿼리, INSERT ... SELECT, EXISTS, 트랜잭션, psycopg를 프로젝트 하나에서 다시 써요.

## 완성하면

`schema.sql`이 표 네 개를 만들고 `seed.sql`이 12월 데이터를 채우면, `questions.sql`과 `manage.sql`이 그 표에 묻고 고치고, `book.py`가 psycopg로 예약 한 건을 넣어요.

![표 관계 그림: 부모 표 members와 trainers, trainers의 자식 classes, members와 classes의 자식 bookings, 만드는 순서 1·2·3](./img/gym-pt-booking-erd.png)

**기대 결과**
- `schema.sql`을 넣고 바로 `seed.sql`을 넣으면 마지막 줄이 `INSERT 0 25`예요. `schema.sql`을 두 번 연달아 넣어도 오류가 없어요.
- 규칙을 어기는 `INSERT` 네 개(정원 12명, 겹친 예약, 99번 회원, 겹친 전화번호)가 모두 `ERROR`로 막혀요.
- 질문 1~10의 결과 줄 수가 차례로 2, 5, 8, 8, 3, 25, 1, 15, 10, 2줄이에요.
- `manage.sql`을 넣으면 `DELETE 4`와 `INSERT 0 4`가 나와요. psql에서 해 보는 예약 옮기기는 예약 3명이 정원 2명을 넘어서 `ROLLBACK`으로 되돌려요.
- `uv run book.py`가 아래 네 줄을 찍고, 예약은 첫 줄의 한 건만 저장돼요.

**결과물**

| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `schema.sql` | `gym-pt/` | 표 네 개를 지우고 다시 만드는 SQL (직접 써요) |
| `seed.sql` | `gym-pt/` | 12월 연습 데이터 (받아서 그대로 써요) |
| `questions.sql` | `gym-pt/` | 운영자 질문 10개와 내가 쓴 답 |
| `manage.sql` | `gym-pt/` | 탈퇴 회원 예약 지우기, 다음 달 수업 만들기 |
| `book.py` | `gym-pt/` | 예약 한 건을 저장하는 파이썬 프로그램 |

마지막 단계에서 `uv run book.py`를 치면 이렇게 나와요. 예약은 한 건만 저장되고, 나머지 세 번은 안내만 찍혀요.

```text
3번 회원이 「어깨 재활」을(를) 예약했어요 (2/2명)
3번 회원은 이미 「어깨 재활」을(를) 예약했어요
「어깨 재활」은(는) 정원 2명이 다 찼어요
99번 수업은 없어요
```

## 준비

- 도구: Docker와 uv를 써요. `docker --version`과 `uv --version`이 버전 번호를 찍으면 돼요.
- 컨테이너: [Docker와 데이터베이스 7강](../../35-docker-cli)부터 쓰던 `my-pg` 컨테이너를 켜요. `docker ps`의 `NAMES` 칸에 `my-pg`가 보이면 켜진 거예요.

  ```bash
  docker start my-pg
  ```

  `No such container`가 나오면 [SQL 1강](../../36-sql-basics)과 같은 명령으로 새로 만들어요. 새로 만들었으면 `docker logs --tail 3 my-pg`에 `ready to accept connections`가 보일 때 다음으로 가요. 처음 켤 때는 데이터베이스가 한 번 꺼졌다가 다시 켜지니, 몇 초 뒤에 한 번 더 봐요.

  ```bash
  docker run -d --name my-pg -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 -v pgdata:/var/lib/postgresql postgres:18
  ```

- 데이터베이스: 이 프로젝트만 쓰는 `gym_pt`를 만들어요. SQL 강의에서 쓰던 `shop_demo`와 섞이지 않게 따로 둬요. `CREATE DATABASE`가 찍히면 돼요.

  ```bash
  docker exec -it my-pg psql -U postgres -c "CREATE DATABASE gym_pt;"
  ```

- 폴더: uv로 `gym-pt` 폴더를 만들고 psycopg를 넣어요. SQL 파일도 모두 이 폴더에 둬요. `uv init`이 만든 `main.py`는 쓰지 않아요.

  ```bash
  uv init --no-package gym-pt
  cd gym-pt
  uv add "psycopg[binary]"
  ```

- [시작 파일](./starter/) 두 개를 받아 `gym-pt` 폴더에 넣어요.
  - [seed.sql](./starter/seed.sql): 회원 12명, 트레이너 5명, 12월 수업 8개, 예약 25건이에요. 고치지 않아요.
  - [questions.sql](./starter/questions.sql): 운영자 질문 10개를 주석으로 적어 뒀어요. 질문마다 아래 빈 줄에 SQL을 적어요.
- SQL 파일 넣는 법: 첫 줄처럼 파일을 통째로 넣어요. 직접 쳐 보고 싶을 때는 둘째 줄로 psql에 들어가요.

  ```bash
  docker exec -i my-pg psql -U postgres -d gym_pt < schema.sql
  docker exec -it my-pg psql -U postgres -d gym_pt
  ```

## 단계

### 1. 표 네 개를 설계해요

**목표**: `schema.sql` 하나로 표 네 개를 몇 번이든 처음 상태로 다시 만들 수 있어요.

**할 일**
1. `schema.sql`을 새로 만들어요.
2. 파일 맨 위에 네 표를 지우는 `DROP TABLE IF EXISTS`를 적어요.
3. 아래 표의 열과 규칙대로 `CREATE TABLE` 네 개를 적어요. 관계는 완성하면의 표 관계 그림을 봐요.

   | 표 | 열 | 규칙 |
   | --- | --- | --- |
   | `members` 회원 | `member_id`, `name`, `phone`, `joined_on`(가입일), `status` | 번호는 자동 번호 기본 키, 이름과 가입일은 비울 수 없어요. 전화번호는 비워도 되지만 겹치면 안 돼요. 상태는 `'이용중'`과 `'탈퇴'`만 받고, 안 적으면 `'이용중'`이에요 |
   | `trainers` 트레이너 | `trainer_id`, `name`, `specialty`(전문 분야) | 번호는 자동 번호 기본 키, 나머지는 비울 수 없어요 |
   | `classes` 수업 | `class_id`, `trainer_id`, `title`, `class_month`(`'2026-12'` 모양), `days`(`'월수'` 모양), `start_time`, `capacity`, `fee` | 번호는 자동 번호 기본 키, 트레이너는 `trainers`에 있는 번호만, 모든 열은 비울 수 없어요. 정원은 1~10명, 수강료는 0원 이상이에요 |
   | `bookings` 예약 | `booking_id`, `member_id`, `class_id`, `visits`(12월에 나온 횟수) | 번호는 자동 번호 기본 키, 회원과 수업은 각 표에 있는 번호만, 모든 열은 비울 수 없어요. 나온 횟수는 안 적으면 0이고 음수는 안 돼요. 같은 회원이 같은 수업을 두 번 예약할 수 없어요 |

4. `schema.sql`을 넣고 바로 뒤에 `seed.sql`을 넣어요.
5. `schema.sql`과 `seed.sql`을 한 번 더 넣어요.

**꼭 지킬 것**
- 열 이름과 순서는 `seed.sql`이 넣는 모양과 똑같이 맞춰요.
- 자동 번호는 `INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY`로 만들어요. [SQL 2강](../../37-sql-constraints)에서 새 표에 쓰기로 한 방법이에요. `SERIAL`은 쓰지 않아요.
- 파일 맨 위에서 네 표를 지우고 시작해요. 그래야 몇 번을 다시 넣어도 번호가 1부터 다시 매겨져요.

**완료 기준**
- `seed.sql`의 출력이 `INSERT 0 12`, `INSERT 0 5`, `INSERT 0 8`, `INSERT 0 25` 네 줄이에요.
- 두 번째로 넣을 때도 `ERROR` 없이 `DROP TABLE` 한 줄과 `CREATE TABLE` 네 줄이 나와요.

<details><summary>힌트</summary>

표는 부모부터 만들고 자식부터 지워요. `members`와 `trainers`가 먼저, `classes`가 다음, `bookings`가 마지막이에요. 지울 때는 `DROP TABLE IF EXISTS`에 네 표를 한 줄로 적으면 순서 걱정이 없어요. "같은 회원이 같은 수업을 두 번"은 열 두 개를 묶은 `UNIQUE`예요.

</details>

다시 볼 강의: [제약 조건으로 테이블 설계하기](../../37-sql-constraints), [데이터 조회와 수정 (SELECT, UPDATE)](../../36-sql-basics)

### 2. 규칙이 잘못된 행을 막는지 시험해요

**목표**: 표에 건 규칙 다섯 가지가 실제로 잘못된 행을 막거나 채우는 걸 눈으로 확인해요.

**할 일**
1. psql로 `gym_pt`에 들어가요.
2. 정원이 12명인 수업을 넣어요.
3. 김하준(1번)이 근력 입문(1번)을 한 번 더 예약해요.
4. 없는 99번 회원으로 예약을 넣어요.
5. 전화번호와 상태를 빼고 회원을 하나 넣어요. 끝에 `RETURNING member_id, name, status`를 붙여요.
6. 김하준이 쓰는 전화번호로 회원을 하나 더 넣어요.
7. 시험이 끝나면 `schema.sql`과 `seed.sql`을 다시 넣어 처음 상태로 돌려요.

**완료 기준**
- 2~4번과 6번이 모두 `ERROR`예요. 막은 규칙 이름은 차례로 `classes_capacity_check`, `bookings_member_id_class_id_key`, `bookings_member_id_fkey`, `members_phone_key`예요.
- 5번의 `RETURNING`이 `13 | 새회원 | 이용중`처럼 `status`에 `이용중`을 보여 줘요(이름은 넣은 대로).
- 다시 넣은 뒤 `SELECT COUNT(*) FROM members;`가 12예요.

<details><summary>힌트</summary>

실패한 `INSERT`도 자동 번호를 하나 써 버려요. 시험을 하고 나서 그대로 이어 가면 뒤에서 만드는 수업과 예약의 번호가 예시 답안과 달라져요. 그래서 다시 넣고 시작해요.

</details>

다시 볼 강의: [제약 조건으로 테이블 설계하기](../../37-sql-constraints)

### 3. 골라 보고 조건을 붙여요 (질문 1~3)

**목표**: 질문 1~3을 `WHERE`, 별명, `ORDER BY`, `CASE`로 답해요.

**할 일**
1. 질문 1: 상태와 빈 전화번호를 함께 따져 회원을 골라요.
2. 질문 2: 열 이름을 한글로 붙이고 비싼 순서로 세워요.
3. 질문 3: `CASE`로 시간대 열을 하나 만들어요.
4. 답을 `questions.sql`의 질문 아래 빈 줄에 적고, psql에서 하나씩 쳐요.

**꼭 지킬 것**
- 결과 열과 순서는 `questions.sql` 질문 아래 괄호 주석을 따라요. 예를 들어 질문 2의 열 이름은 `수업`, `수강료`, `정원`이에요.

**완료 기준**
- 질문 1은 2줄이에요. 박지후(3번)와 조민재(7번)예요.
- 질문 2는 5줄이고, 맨 위가 `허리 재활 | 280000 | 2`예요.
- 질문 3은 8줄이고, 오전 3개, 오후 3개, 저녁 2개예요. 맨 위는 7시 근력 입문이에요.

<details><summary>힌트</summary>

`TIME` 열은 `start_time < '12:00'`처럼 글자 시각과 비교할 수 있어요. `CASE`는 위에서부터 처음 맞는 `WHEN` 하나만 써요. 12시 전을 먼저 묻고, 18시 전을 다음에 물으면 "12시부터 18시 전"은 따로 적지 않아도 돼요.

</details>

다시 볼 강의: [데이터 조회와 수정 (SELECT, UPDATE)](../../36-sql-basics), [조건식과 CASE](../../38-sql-case)

### 4. 묶고 잇고 합쳐요 (질문 4~8)

**목표**: 질문 4~8을 `GROUP BY`, `JOIN`, `LEFT JOIN`, `UNION ALL`로 답해요.

**할 일**
1. 질문 4: 예약을 수업마다 `GROUP BY`로 묶어요.
2. 질문 5: 표 세 개를 `JOIN`으로 잇고, 트레이너마다 묶은 뒤 `HAVING`으로 걸러요.
3. 질문 6: 예약에 회원 이름과 수업 이름을 붙이고, 나온 횟수로 등급을 매겨요.
4. 질문 7: 짝이 없는 트레이너를 찾아요.
5. 질문 8: 두 표의 이름을 위아래로 이어 붙여요. 구분 칸은 표에 없는 글자로 만들어요.

**꼭 지킬 것**
- 결과 열과 순서는 `questions.sql` 괄호 주석을 따라요.
- 질문 6의 등급은 출석 6번 이상 `꾸준`, 3번 이상 `보통`, 나머지 `분발`이에요.

**완료 기준**
- 질문 4는 8줄이에요. 예약이 가장 많은 수업은 3번(5건)이에요.
- 질문 5는 3줄이고, 맨 위가 `서하늘 | 9`예요.
- 질문 6은 25줄, 질문 7은 1줄(남궁별, 필라테스)이에요.
- 질문 8은 15줄이에요. 트레이너 5명에 이용 중인 회원 10명이고, 탈퇴한 정도윤과 장우진은 없어요.

<details><summary>힌트</summary>

`SELECT`에 묶지 않은 열을 적으면 `must appear in the GROUP BY clause` 오류가 나요. 짝이 없는 줄은 `LEFT JOIN` 뒤에 오른쪽 표의 번호가 `IS NULL`인 줄이에요. 같은 이름이 두 번 나와도 다 보이게 하려면 `UNION`이 아니라 `UNION ALL`을 써요.

</details>

다시 볼 강의: [집계 함수와 GROUP BY](../../39-sql-aggregate), [UNION과 JOIN](../../40-sql-union-join), [조건식과 CASE](../../38-sql-case)

### 5. 서브쿼리로 답해요 (질문 9~10)

**목표**: 질문 9~10을 평균과 예약 수를 계산하는 서브쿼리로 답해요.

**할 일**
1. 질문 9: 나온 횟수의 평균을 `WHERE` 안의 서브쿼리가 계산하게 해요.
2. 질문 10: 수업마다 예약 수를 센 결과를 `FROM` 안의 임시 표로 만들고, `classes`와 이어서 정원과 비교해요.

**꼭 지킬 것**
- 평균 3.36 같은 숫자를 손으로 적지 않아요. 데이터가 바뀌어도 맞게 서브쿼리로 계산해요.
- 결과 열과 순서는 `questions.sql` 괄호 주석을 따라요.

**완료 기준**
- 질문 9는 10줄이고, 맨 위가 `김하준 | 1 | 8`, 맨 아래가 `최윤서 | 5 | 4`예요.
- 질문 10은 2줄이에요. 근력 입문(정원 4, 예약 4)과 허리 재활(정원 2, 예약 2)이에요.

<details><summary>힌트</summary>

`WHERE`에는 `COUNT`를 바로 쓸 수 없어요. `FROM (SELECT class_id, COUNT(*) AS booked FROM bookings GROUP BY class_id) AS cnt`처럼 묶은 결과에 이름을 붙이면 `cnt.booked`를 보통 열처럼 비교할 수 있어요.

</details>

다시 볼 강의: [서브쿼리](../../41-sql-subquery)

### 6. 지우고, 넣고, 되돌려요

**목표**: `manage.sql`로 탈퇴 회원의 예약을 지우고 1월 수업을 만들어요. 예약 옮기기는 psql에서 해 보고 되돌려요.

**할 일**
1. 앞 단계에서 데이터를 바꿨다면 `schema.sql`과 `seed.sql`을 다시 넣고 시작해요.
2. `manage.sql`을 새로 만들어요.
3. 탈퇴한 회원의 예약을 고르는 `SELECT`를 `EXISTS`로 먼저 적고, 같은 조건으로 `DELETE`를 적어요.
4. 12월 수업 중 예약이 3건 이상 남은 수업만 1월(`'2027-01'`)에도 여는 `INSERT ... SELECT`를 적어요.
5. `manage.sql`을 한 번만 넣어요. 두 번 넣으면 1월 수업이 8개가 돼요. 다시 해 보려면 `schema.sql`과 `seed.sql`부터 넣어요.
6. psql로 들어가 조민재(7번)를 다이어트 소그룹(3번)에서 허리 재활(5번)로 옮겨 봐요. 세어 본 결과를 보고 되돌릴지 정하니 파일에 적지 않고 한 줄씩 쳐요. `BEGIN` 뒤에 예약 지우기와 넣기를 치고, 허리 재활의 예약 수와 정원을 세어요.
7. 예약 수가 정원을 넘으면 `ROLLBACK`하고, 조민재의 예약을 다시 조회해요.

**꼭 지킬 것**
- 지우기는 `EXISTS`로 회원 표의 상태를 물어봐요. 탈퇴 회원 번호를 손으로 적지 않아요.
- 1월 수업은 `INSERT ... SELECT` 한 문장으로 넣어요.
- 지우기를 먼저 하고 1월 수업을 넣어요. 순서가 바뀌면 열리는 수업이 달라져요.

**완료 기준**
- 지우기 전 `SELECT`가 4줄(예약 번호 9, 13, 22, 25)이고, 이어서 `DELETE 4`가 나와요.
- `INSERT 0 4`가 나오고, 1월 수업은 9~12번(근력 입문, 다이어트 소그룹, 주말 다이어트, 체형교정 기초)이에요.
- 트랜잭션 안에서 허리 재활은 예약 3명, 정원 2명이에요. `ROLLBACK` 뒤 조민재의 예약은 3번(출석 4)과 8번(출석 3) 수업 그대로예요.

![예약 옮기기 흐름: BEGIN, 지우기, 넣기, 예약 3명이 정원 2명을 넘음, ROLLBACK으로 모두 취소](./img/gym-pt-booking-transaction.png)

<details><summary>힌트</summary>

`INSERT INTO 표 (열, ...) SELECT ...`는 열과 칸을 이름이 아니라 적은 순서대로 짝지어요. `'2027-01'`처럼 표에 없는 글자를 `SELECT`하면 모든 줄에 같은 값이 들어가요. `BEGIN` 뒤에는 프롬프트가 `gym_pt=*#`로 바뀌어요. 이 표시가 보이는 동안은 아직 확정 전이에요.

</details>

다시 볼 강의: [다른 테이블 기준으로 추가·수정·삭제](../../42-sql-insert-select), [트랜잭션](../../43-sql-transaction)

### 7. 파이썬에서 예약을 저장해요

**목표**: `book.py`의 `book()` 함수가 세 가지를 검사하고, 다 통과한 예약만 저장해요.

**할 일**
1. 6단계를 마친 상태에서 이어 가요. 데이터베이스를 다시 넣지 않아요.
2. `book.py`를 만들고 `book(conn, member_id, class_id)` 함수를 적어요.
3. 수업 번호로 수업 이름, 정원, 지금 예약 수를 한 번에 꺼내요. 없는 수업이면 안내만 찍고 끝나요.
4. 이미 예약한 회원이면 안내만 찍고 끝나요.
5. 정원이 찼으면 안내만 찍고 끝나요.
6. 세 가지를 모두 지나면 `INSERT`로 예약을 넣고 몇 명째인지 찍어요.
7. 맨 아래에서 `book(conn, 3, 6)`, `book(conn, 3, 6)`, `book(conn, 10, 6)`, `book(conn, 4, 99)`를 차례로 불러요.
8. `uv run book.py`를 치고, psql에서 `SELECT * FROM bookings WHERE class_id = 6 ORDER BY booking_id;`를 쳐요.

**꼭 지킬 것**
- 바뀌는 값은 모두 `%s` 자리와 튜플로 넘겨요. f-string으로 SQL에 값을 끼우지 않아요.
- 안내 문구는 완성하면의 네 줄과 같게 적어요.

**완료 기준**
- `uv run book.py`가 완성하면의 네 줄을 그대로 찍어요.
- psql 조회 결과가 2줄이고, 새 줄은 `27 | 3 | 6 | 0`이에요. 예약 번호가 26이 아닌 까닭은 예시 답안에 있어요. 6단계의 예약 옮기기를 두 번 쳐 봤다면 28이에요.

![book() 검사 흐름: 수업이 있나, 이미 예약했나, 정원이 찼나를 차례로 묻고 다 통과하면 INSERT](./img/gym-pt-booking-bookpy-flow.png)

<details><summary>힌트</summary>

DSN은 `host=localhost port=5432 dbname=gym_pt user=postgres password=cafe1234`예요. 컨테이너를 켠 명령의 `-p` 왼쪽 숫자와 `POSTGRES_PASSWORD`와 짝이 맞아요. 값이 하나면 `(class_id,)`처럼 쉼표를 붙여요. `%s`는 따옴표로 감싸지 않아요. 같은 회원 번호로 다시 실행하면 "이미 예약했어요"가 나오니, 처음부터 다시 하려면 `schema.sql`과 `seed.sql`을 다시 넣어요.

</details>

다시 볼 강의: [파이썬에서 PostgreSQL 사용하기](../../44-python-postgres)

## 마무리 체크리스트

- [ ] `schema.sql`을 두 번 연달아 넣어도 오류 없이 표 네 개가 다시 만들어지고, `seed.sql` 끝이 `INSERT 0 25`예요
- [ ] 정원 12명 수업, 겹친 예약, 없는 회원 번호, 겹친 전화번호가 모두 `ERROR`로 막혀요
- [ ] 질문 1~10의 결과 줄 수가 2, 5, 8, 8, 3, 25, 1, 15, 10, 2줄이고 값이 예시 답안과 같아요(`ORDER BY`가 없는 질문은 줄 순서만 다를 수 있어요)
- [ ] `DELETE 4`로 탈퇴 회원 예약이 지워지고 `INSERT 0 4`로 1월 수업 4개가 생겼어요
- [ ] 예약 옮기기를 되돌린 뒤 조민재의 예약이 3번과 8번 수업 그대로예요
- [ ] `uv run book.py`가 네 줄을 찍고, 예약은 `27 | 3 | 6 | 0` 한 건만 저장돼요

## 더 해 보기

- 탈퇴한 회원 두 명을 `members`에서 지워 보세요. 예약을 지우기 전에 치면 어떤 오류가 나는지, 지운 뒤에는 어떻게 되는지 비교해 보세요.
- `book.py`에 한 가지 검사를 더해 보세요. 탈퇴한 회원은 예약할 수 없게 막아요.
- 트랜잭션 안에서 겹친 예약을 일부러 넣어 프롬프트가 `gym_pt=!#`로 바뀌는 걸 보고, 그 상태에서 `COMMIT`을 쳐 보세요.

## 예시 답안

다 해 본 뒤에 비교해 보세요. 열 이름이나 줄 바꿈이 달라도 결과가 같으면 괜찮아요. 파일은 [solution](./solution) 폴더에도 있어요. 출력은 실제로 실행해서 옮겼어요.

`schema.sql`

```sql
-- 헬스장 PT 예약 데이터베이스: 표 네 개
-- 다시 칠 때를 생각해 자식 표부터 지우고, 부모 표부터 만들어요
DROP TABLE IF EXISTS bookings, classes, trainers, members;

CREATE TABLE members (
    member_id INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name      VARCHAR(20) NOT NULL,
    phone     VARCHAR(20) UNIQUE,
    joined_on DATE        NOT NULL,
    status    VARCHAR(10) NOT NULL DEFAULT '이용중' CHECK (status IN ('이용중', '탈퇴'))
);

CREATE TABLE trainers (
    trainer_id INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       VARCHAR(20) NOT NULL,
    specialty  VARCHAR(20) NOT NULL
);

CREATE TABLE classes (
    class_id    INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trainer_id  INTEGER     NOT NULL REFERENCES trainers (trainer_id),
    title       VARCHAR(30) NOT NULL,
    class_month VARCHAR(7)  NOT NULL,
    days        VARCHAR(10) NOT NULL,
    start_time  TIME        NOT NULL,
    capacity    INTEGER     NOT NULL CHECK (capacity BETWEEN 1 AND 10),
    fee         INTEGER     NOT NULL CHECK (fee >= 0)
);

CREATE TABLE bookings (
    booking_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    member_id  INTEGER NOT NULL REFERENCES members (member_id),
    class_id   INTEGER NOT NULL REFERENCES classes (class_id),
    visits     INTEGER NOT NULL DEFAULT 0 CHECK (visits >= 0),
    UNIQUE (member_id, class_id)
);
```

```bash
docker exec -i my-pg psql -U postgres -d gym_pt < schema.sql
docker exec -i my-pg psql -U postgres -d gym_pt < seed.sql
```

```
DROP TABLE
CREATE TABLE
CREATE TABLE
CREATE TABLE
CREATE TABLE
INSERT 0 12
INSERT 0 5
INSERT 0 8
INSERT 0 25
```

처음 넣을 때는 지울 표가 없어서 `DROP TABLE` 위에 `NOTICE` 네 줄이 더 나와요.

규칙 시험(2단계)

```
gym_pt=# INSERT INTO classes (trainer_id, title, class_month, days, start_time, capacity, fee) VALUES (1, '대형 그룹', '2026-12', '토', '09:00', 12, 100000);
ERROR:  new row for relation "classes" violates check constraint "classes_capacity_check"
DETAIL:  Failing row contains (9, 1, 대형 그룹, 2026-12, 토, 09:00:00, 12, 100000).
gym_pt=# INSERT INTO bookings (member_id, class_id) VALUES (1, 1);
ERROR:  duplicate key value violates unique constraint "bookings_member_id_class_id_key"
DETAIL:  Key (member_id, class_id)=(1, 1) already exists.
gym_pt=# INSERT INTO bookings (member_id, class_id) VALUES (99, 1);
ERROR:  insert or update on table "bookings" violates foreign key constraint "bookings_member_id_fkey"
DETAIL:  Key (member_id)=(99) is not present in table "members".
gym_pt=# INSERT INTO members (name, joined_on) VALUES ('새회원', '2026-12-20') RETURNING member_id, name, status;
 member_id |  name  | status
-----------+--------+--------
        13 | 새회원 | 이용중
(1 row)

INSERT 0 1
gym_pt=# INSERT INTO members (name, phone, joined_on) VALUES ('또회원', '010-4101-2201', '2026-12-20');
ERROR:  duplicate key value violates unique constraint "members_phone_key"
DETAIL:  Key (phone)=(010-4101-2201) already exists.
```

`questions.sql` (질문 1~3)

```sql
-- 1. 이용 중인 회원 가운데 전화번호를 남기지 않은 사람은 누구예요?
SELECT member_id, name, joined_on
FROM members
WHERE status = '이용중' AND phone IS NULL;

-- 2. 12월 수업 중 수강료가 20만 원 이상인 수업을 비싼 순서로 보여 주세요.
SELECT title AS 수업, fee AS 수강료, capacity AS 정원
FROM classes
WHERE class_month = '2026-12' AND fee >= 200000
ORDER BY fee DESC;

-- 3. 수업마다 시간대(오전, 오후, 저녁)를 붙여 주세요.
SELECT class_id, title, start_time,
       CASE
           WHEN start_time < '12:00' THEN '오전'
           WHEN start_time < '18:00' THEN '오후'
           ELSE '저녁'
       END AS 시간대
FROM classes
ORDER BY start_time;
```

```
 member_id |  name  | joined_on
-----------+--------+------------
         3 | 박지후 | 2025-07-01
         7 | 조민재 | 2026-01-05
(2 rows)

     수업      | 수강료 | 정원
---------------+--------+------
 허리 재활     | 280000 |    2
 어깨 재활     | 260000 |    2
 근력 중급     | 250000 |    3
 근력 입문     | 220000 |    4
 체형교정 기초 | 200000 |    5
(5 rows)

 class_id |      title      | start_time | 시간대
----------+-----------------+------------+--------
        1 | 근력 입문       | 07:00:00   | 오전
        4 | 주말 다이어트   | 10:00:00   | 오전
        5 | 허리 재활       | 11:00:00   | 오전
        7 | 체형교정 기초   | 12:30:00   | 오후
        8 | 바른 자세       | 13:00:00   | 오후
        6 | 어깨 재활       | 15:00:00   | 오후
        2 | 근력 중급       | 19:00:00   | 저녁
        3 | 다이어트 소그룹 | 20:00:00   | 저녁
(8 rows)
```

`questions.sql` (질문 4~8)

```sql
-- 4. 수업마다 예약이 몇 건이고, 평균 몇 번 나왔어요?
SELECT class_id, COUNT(*) AS 예약수, ROUND(AVG(visits), 1) AS 평균출석
FROM bookings
GROUP BY class_id
ORDER BY class_id;

-- 5. 예약을 5건 이상 받은 트레이너는 누구예요?
SELECT t.name AS 트레이너, COUNT(*) AS 예약수
FROM bookings b
JOIN classes c ON b.class_id = c.class_id
JOIN trainers t ON c.trainer_id = t.trainer_id
GROUP BY t.name
HAVING COUNT(*) >= 5
ORDER BY 예약수 DESC;

-- 6. 회원 이름을 붙인 예약표에 출석 등급을 달아 주세요.
SELECT b.booking_id, m.name AS 회원, c.title AS 수업, b.visits AS 출석,
       CASE
           WHEN b.visits >= 6 THEN '꾸준'
           WHEN b.visits >= 3 THEN '보통'
           ELSE '분발'
       END AS 등급
FROM bookings b
JOIN members m ON b.member_id = m.member_id
JOIN classes c ON b.class_id = c.class_id
ORDER BY b.booking_id;

-- 7. 맡은 수업이 하나도 없는 트레이너가 있어요?
SELECT t.trainer_id, t.name, t.specialty
FROM trainers t
LEFT JOIN classes c ON t.trainer_id = c.trainer_id
WHERE c.class_id IS NULL;

-- 8. 연말 인사 문자를 보낼 명단: 트레이너와 이용 중인 회원을 한 명단으로
SELECT '트레이너' AS 구분, name FROM trainers
UNION ALL
SELECT '회원', name FROM members WHERE status = '이용중';
```

```
 class_id | 예약수 | 평균출석
----------+--------+----------
        1 |      4 |      4.5
        2 |      2 |      6.0
        3 |      5 |      3.8
        4 |      4 |      1.5
        5 |      2 |      3.5
        6 |      1 |      2.0
        7 |      4 |      3.5
        8 |      3 |      2.0
(8 rows)

 트레이너 | 예약수
----------+--------
 서하늘   |      9
 배수아   |      7
 강태오   |      6
(3 rows)

 booking_id |  회원  |      수업       | 출석 | 등급
------------+--------+-----------------+------+------
          1 | 김하준 | 근력 입문       |    8 | 꾸준
          2 | 이서아 | 근력 입문       |    6 | 꾸준
          3 | 강하린 | 근력 입문       |    3 | 보통
          4 | 한예준 | 근력 입문       |    1 | 분발
 …
         24 | 조민재 | 바른 자세       |    3 | 보통
         25 | 장우진 | 바른 자세       |    1 | 분발
(25 rows)

 trainer_id |  name  | specialty
------------+--------+-----------
          5 | 남궁별 | 필라테스
(1 row)

   구분   |  name
----------+--------
 트레이너 | 강태오
 트레이너 | 서하늘
 트레이너 | 문지호
 트레이너 | 배수아
 트레이너 | 남궁별
 회원     | 김하준
 회원     | 이서아
 …
 회원     | 한예준
 회원     | 오나은
(15 rows)
```

질문 6과 8은 가운데 줄을 줄였어요. 탈퇴한 정도윤과 장우진은 질문 6에는 나오고 질문 8에는 빠져요.

`questions.sql` (질문 9~10)

```sql
-- 9. 출석이 전체 평균보다 많은 예약은 누구의 어느 수업이에요?
SELECT m.name AS 회원, b.class_id, b.visits
FROM bookings b
JOIN members m ON b.member_id = m.member_id
WHERE b.visits > (SELECT AVG(visits) FROM bookings)
ORDER BY b.visits DESC, b.class_id;

-- 10. 자리가 다 찬 수업은 어디예요?
SELECT c.class_id, c.title, c.capacity, cnt.booked AS 예약수
FROM (
    SELECT class_id, COUNT(*) AS booked
    FROM bookings
    GROUP BY class_id
) AS cnt
JOIN classes c ON cnt.class_id = c.class_id
WHERE cnt.booked >= c.capacity
ORDER BY c.class_id;
```

```
  회원  | class_id | visits
--------+----------+--------
 김하준 |        1 |      8
 김하준 |        2 |      7
 이서아 |        3 |      7
 이서아 |        1 |      6
 윤채원 |        3 |      6
 김하준 |        7 |      6
 최윤서 |        2 |      5
 임소율 |        7 |      5
 조민재 |        3 |      4
 최윤서 |        5 |      4
(10 rows)

 class_id |   title   | capacity | 예약수
----------+-----------+----------+--------
        1 | 근력 입문 |        4 |      4
        5 | 허리 재활 |        2 |      2
(2 rows)
```

출석을 모두 더하면 84번이고 예약은 25건이라 평균은 3.36번이에요. 그래서 4번 이상 나온 예약만 남았어요.

`manage.sql`

```sql
-- 1. 탈퇴한 회원의 예약을 지워 자리를 비워요. 같은 WHERE로 SELECT부터 해요.
SELECT b.booking_id, b.member_id, b.class_id
FROM bookings b
WHERE EXISTS (
    SELECT 1 FROM members m
    WHERE m.member_id = b.member_id AND m.status = '탈퇴'
)
ORDER BY b.booking_id;

DELETE FROM bookings b
WHERE EXISTS (
    SELECT 1 FROM members m
    WHERE m.member_id = b.member_id AND m.status = '탈퇴'
)
RETURNING b.booking_id, b.member_id, b.class_id;

-- 2. 12월에 예약이 3건 이상 남은 수업만 1월에도 열어요.
INSERT INTO classes (trainer_id, title, class_month, days, start_time, capacity, fee)
SELECT trainer_id, title, '2027-01', days, start_time, capacity, fee
FROM classes
WHERE class_month = '2026-12'
  AND class_id IN (
      SELECT class_id FROM bookings
      GROUP BY class_id
      HAVING COUNT(*) >= 3
  )
ORDER BY class_id;

SELECT class_id, title, class_month, days, start_time
FROM classes
WHERE class_month = '2027-01'
ORDER BY class_id;
```

```
 booking_id | member_id | class_id
------------+-----------+----------
          9 |         5 |        3
         13 |         9 |        4
         22 |         5 |        7
         25 |         9 |        8
(4 rows)

 booking_id | member_id | class_id
------------+-----------+----------
          9 |         5 |        3
         22 |         5 |        7
         13 |         9 |        4
         25 |         9 |        8
(4 rows)

DELETE 4
INSERT 0 4
 class_id |      title      | class_month | days | start_time
----------+-----------------+-------------+------+------------
        9 | 근력 입문       | 2027-01     | 월수 | 07:00:00
       10 | 다이어트 소그룹 | 2027-01     | 월수 | 20:00:00
       11 | 주말 다이어트   | 2027-01     | 토   | 10:00:00
       12 | 체형교정 기초   | 2027-01     | 월수 | 12:30:00
(4 rows)
```

`RETURNING` 줄 순서는 다를 수 있어요. 탈퇴 회원 예약을 먼저 지웠기 때문에 체형교정 기초(4건에서 3건)는 열리고, 바른 자세(3건에서 2건)는 빠졌어요.

예약 옮기기 (psql에서 한 줄씩 친 모습)

```
gym_pt=# BEGIN;
BEGIN
gym_pt=*# DELETE FROM bookings WHERE member_id = 7 AND class_id = 3;
DELETE 1
gym_pt=*# INSERT INTO bookings (member_id, class_id) VALUES (7, 5);
INSERT 0 1
gym_pt=*# SELECT COUNT(*) AS 예약수, (SELECT capacity FROM classes WHERE class_id = 5) AS 정원 FROM bookings WHERE class_id = 5;
 예약수 | 정원
--------+------
      3 |    2
(1 row)

gym_pt=*# ROLLBACK;
ROLLBACK
gym_pt=# SELECT member_id, class_id, visits FROM bookings WHERE member_id = 7 ORDER BY class_id;
 member_id | class_id | visits
-----------+----------+--------
         7 |        3 |      4
         7 |        8 |      3
(2 rows)
```

정원 2명에 3명이 들어가서 되돌렸어요. 지우기도 함께 취소돼서 조민재는 다이어트 소그룹 예약과 출석 4번을 그대로 갖고 있어요.

`book.py`

```python
import psycopg
from psycopg.rows import dict_row

DSN = "host=localhost port=5432 dbname=gym_pt user=postgres password=cafe1234"

CLASS_SQL = """
SELECT c.title, c.capacity, COUNT(b.booking_id) AS booked
FROM classes c
LEFT JOIN bookings b ON b.class_id = c.class_id
WHERE c.class_id = %s
GROUP BY c.class_id, c.title, c.capacity
"""

FOUND_SQL = "SELECT booking_id FROM bookings WHERE member_id = %s AND class_id = %s"

INSERT_SQL = "INSERT INTO bookings (member_id, class_id) VALUES (%s, %s)"


def book(conn, member_id, class_id):
    c = conn.execute(CLASS_SQL, (class_id,)).fetchone()
    if not c:
        print(f"{class_id}번 수업은 없어요")
        return

    found = conn.execute(FOUND_SQL, (member_id, class_id)).fetchone()
    if found:
        print(f"{member_id}번 회원은 이미 「{c['title']}」을(를) 예약했어요")
        return

    if c["booked"] >= c["capacity"]:
        print(f"「{c['title']}」은(는) 정원 {c['capacity']}명이 다 찼어요")
        return

    conn.execute(INSERT_SQL, (member_id, class_id))
    print(f"{member_id}번 회원이 「{c['title']}」을(를) 예약했어요 ({c['booked'] + 1}/{c['capacity']}명)")


with psycopg.connect(DSN, row_factory=dict_row) as conn:
    book(conn, 3, 6)    # 박지후가 어깨 재활을 예약해요
    book(conn, 3, 6)    # 같은 예약을 한 번 더
    book(conn, 10, 6)   # 임소율도 어깨 재활을 예약해요
    book(conn, 4, 99)   # 없는 수업 번호
```

```bash
uv run book.py
```

```
3번 회원이 「어깨 재활」을(를) 예약했어요 (2/2명)
3번 회원은 이미 「어깨 재활」을(를) 예약했어요
「어깨 재활」은(는) 정원 2명이 다 찼어요
99번 수업은 없어요
```

psql에서 확인하면 새 예약이 저장돼 있어요.

```
gym_pt=# SELECT * FROM bookings WHERE class_id = 6 ORDER BY booking_id;
 booking_id | member_id | class_id | visits
------------+-----------+----------+--------
         18 |         8 |        6 |      2
         27 |         3 |        6 |      0
(2 rows)
```

새 예약 번호가 26이 아니라 27이에요. 6단계에서 되돌린 `INSERT`가 26번을 이미 썼기 때문이에요. 되돌려도 자동 번호는 돌아오지 않아요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
