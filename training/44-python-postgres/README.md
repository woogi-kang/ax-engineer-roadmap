# SQL 9강 · 파이썬에서 PostgreSQL 사용하기

> 지금까지 psql 창에 직접 치던 SQL을 파이썬 프로그램이 보내게 해요. psycopg로 `my-pg`의 `shop_demo`에 접속해서 강좌 목록을 받아 찍고, 수강 신청을 한 줄 넣어요. 터미널과 Git 10강의 uv, 파이썬 프로그래밍 2~14강의 파이썬, Docker와 데이터베이스 7강의 컨테이너, 3강부터 쓰는 스포츠 센터 데이터를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/44-python-postgres/python-postgres-slides.html) · [PDF 받기](https://axroadmap.com/decks/44-python-postgres/python-postgres-slides.pdf) | [SQL 8강 · 트랜잭션](../43-sql-transaction) | [데이터 분석 1강 · NumPy와 pandas 시작하기](../45-numpy-pandas) |

<!-- /curriculum:top -->

## 학습 목표

- `uv add "psycopg[binary]"`로 프로젝트에 psycopg를 넣고, DSN 한 줄로 접속해요.
- `conn.execute(SQL)` 뒤에 `fetchall()`과 `fetchone()`을 붙여 결과를 리스트와 튜플로 받아요.
- `row_factory=dict_row`를 붙여 `c["fee"]`처럼 열 이름으로 꺼내요.
- 바뀌는 값은 `%s` 자리와 튜플로 넘기고, f-string으로 붙이면 왜 위험한지(SQL 인젝션) 설명해요.
- 수강료를 `SELECT`로 꺼내서 `INSERT`에 넣는 신청 함수를 만들고, `with` 블록이 끝날 때 저장된다는 것을 psql로 확인해요.
- 접속, 설치, 값 넘기기에서 나는 오류를 읽고 고쳐요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `uv init --no-package`, `uv add`, `uv run main.py` | 터미널과 Git 10강 |
| 튜플과 리스트, `for`, f-string 포맷(`:>2`, `:,`) | 파이썬 프로그래밍 2강 |
| 딕셔너리(`c["fee"]`) | 파이썬 프로그래밍 4강 |
| `if`, 함수(`def`, `return`) | 파이썬 프로그래밍 6강, 8강 |
| 컨테이너 `my-pg`(비밀번호 `cafe1234`, `-p 5432:5432`), 데이터베이스 `shop_demo` | Docker와 데이터베이스 7강 |
| `JOIN`, `LEFT JOIN`, `COUNT`, 서브쿼리 | 4강~6강 |
| `BEGIN`, `COMMIT`, `ROLLBACK` | 8강 |

`my-pg` 컨테이너를 켜고, 스포츠 센터 데이터 [sports.sql](./sports.sql)을 받은 폴더에서 `shop_demo`에 다시 넣어요. 8강에서 수강료와 신청 기록을 바꿨으니, 전에 넣었어도 꼭 다시 넣고 시작해요. 그래야 아래 화면과 같은 값이 나와요.

```bash
docker start my-pg
docker exec -i my-pg psql -U postgres -d shop_demo < sports.sql
```

### 처음으로 돌리기

수강 신청을 넣는 18쪽부터는 신청 번호를 PostgreSQL이 만들어요. 19, 22, 30쪽의 프로그램은 바꾼 값을 정말 저장해서, 그대로 이어서 치면 뒤 장의 숫자가 화면과 달라져요. 아래 표의 자리에서는 `sports.sql`을 받은 폴더로 가서 두 명령을 차례로 치고, `sports-app` 폴더로 돌아와요. 데이터만 처음으로 돌아가고 `main.py`는 그대로 남아요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < sports.sql
docker exec my-pg psql -U postgres -d shop_demo -c "ALTER TABLE enrollments ALTER COLUMN enrollment_id ADD GENERATED ALWAYS AS IDENTITY (START WITH 188)"
```

`sports.sql`은 `enrollments` 표를 지우고 번호를 직접 적는 표로 다시 만들어요. 그래서 `sports.sql`을 넣을 때마다 둘째 명령도 다시 쳐요. 187번까지 들어 있으니 `START WITH 188`로 다음 번호부터 시작해요. 데이터를 다시 넣지 않고 둘째 명령만 한 번 더 치면 `column "enrollment_id" of relation "enrollments" is already an identity column` 오류가 나요. 이미 바뀌었다는 뜻이라 그대로 진행하면 돼요.

| 언제 | 돌리지 않으면 |
| --- | --- |
| 슬라이드 18쪽을 치기 전 | 번호 열이 아직 `IDENTITY`가 아니라서 `null value in column "enrollment_id"` 오류가 나요 |
| 슬라이드 21쪽을 치기 전 | 19쪽에서 넣은 신청이 남아서 21쪽이 188줄로 나와요. 27, 29, 30쪽도 화면과 달라요 |
| 30쪽을 한 번 더 실행하기 전 | 먼저 넣은 신청이 있어서 "이미 신청했어요"가 두 번 나와요 |
| 슬라이드를 따라 친 뒤 실습 4를 하기 전 | 30쪽에서 넣은 신청이 있고 번호도 이어져서 새 신청이 188번으로 들어가지 않아요 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3~5 | psql과 프로그램의 차이, 큰 그림, 일곱 줄짜리 첫 예제 |
| 1 · 준비하고 접속하기 | 6~8 | `uv add "psycopg[binary]"`, DSN 읽기, `with` 블록 |
| 2 · 결과 꺼내기 | 9~13 | `fetchall`과 튜플, `for`와 번호, `fetchone`과 `None`, `dict_row`, 강좌 목록 |
| 3 · %s로 값 넣기 | 14~17 | `%s` 자리와 튜플, 여러 개면 순서대로, SQL 인젝션 |
| 4 · 저장되는 순간 | 18~22 | 수강료 꺼내 `INSERT`, 번호는 `IDENTITY`, `with`가 끝날 때 commit, 오류면 rollback, `commit()` |
| 5 · 비교와 오류 | 23~28 | psql과 비교, 설치, 접속, 괄호, 값 넘기기, 열 이름 오류 |
| 6 · 실제 상황 | 29~31 | 남은 자리 목록, 신청 전에 막기, 신청 내역 영수증 |
| 정리 | 32~33 | 언제 무엇을 쓰는지 표, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant M as main.py
    participant P as psycopg
    participant D as PostgreSQL<br/>my-pg
    M->>P: SQL 글자
    P->>D: localhost:5432
    D-->>P: 결과 표
    P-->>M: 튜플의 리스트
```

- psql과 같은 서버, 같은 SQL이에요. 사람 대신 프로그램이 묻는 것만 달라요.
- 결과 줄 하나가 튜플 하나, 여러 줄은 리스트 하나예요. `dict_row`를 붙이면 줄 하나가 딕셔너리가 돼요.
- DSN은 `host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234`처럼 `이름=값`을 띄어 쓴 접속 주소예요. Docker와 데이터베이스 7강에서 컨테이너를 켠 명령과 짝이 맞아요.
- 바뀌는 값은 SQL에 직접 붙이지 않고 `%s` 자리에 튜플로 넘겨요. 값이 하나면 `(값,)`처럼 쉼표를 붙여요.
- 새 줄의 번호는 `IDENTITY` 열로 PostgreSQL이 만들게 해요. 가장 큰 번호를 `SELECT`로 구해 1을 더하면 동시에 신청한 두 명이 같은 번호를 받아요.
- psql은 문장마다 바로 저장해요. psycopg는 `with` 블록이 끝날 때 한 번에 저장(commit)하고, 블록 안에서 오류가 나면 모두 취소(rollback)해요.

## 실습

### 1. 프로젝트 만들기

```bash
uv init --no-package sports-app
cd sports-app
uv add "psycopg[binary]"
```

```
Initialized project `sports-app` at `/home/kim/sports-app`
Using CPython 3.13.18 interpreter at: /usr/local/bin/python3.13
Creating virtual environment at: .venv
Resolved 4 packages in 258ms
Downloading psycopg-binary (3.7MiB)
 Downloaded psycopg-binary
Prepared 2 packages in 275ms
Installed 2 packages in 2ms
 + psycopg==3.3.10
 + psycopg-binary==3.3.10
```

`uv init` 뒤에 `--no-package`를 꼭 붙여요. uv 0.12부터는 이 옵션을 빼면 `main.py` 대신 `src/` 폴더 구조가 생겨서 `uv run main.py`가 `Failed to spawn: main.py`로 멈춰요.

경로, 시간, 버전 숫자는 컴퓨터마다 달라요. 대괄호가 셸에서 다르게 읽히지 않게 `"psycopg[binary]"` 전체를 큰따옴표로 감싸요.

### 2. 접속 확인

`main.py`를 아래처럼 고치고 실행해요.

```python
import psycopg

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"

with psycopg.connect(DSN) as conn:
    row = conn.execute("SELECT current_database(), current_user").fetchone()
    print("연결 성공:", row)
```

```bash
uv run main.py
```

```
연결 성공: ('shop_demo', 'postgres')
```

`cafe1234`는 내 컴퓨터에서만 쓰는 연습용 비밀번호라서 코드에 적었어요. 진짜 비밀번호는 코드에 적지 않아요. 터미널과 Git 5강에서 `.env`를 `.gitignore`에 적어 숨긴 것처럼 코드 밖에 두고, GitHub에 올리지 않아요. 비밀 값을 코드 밖에 두는 방법은 LLM API와 프롬프팅 2강에서 다시 나와요.

### 3. 강좌 목록 찍기

```python
import psycopg
from psycopg.rows import dict_row

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"

LIST_SQL = """
SELECT c.course_id, s.sport_name, c.course_name, c.fee
FROM courses c
JOIN sports s ON c.sport_id = s.sport_id
ORDER BY c.course_id
"""


def list_courses(conn):
    for c in conn.execute(LIST_SQL):
        no = c["course_id"]
        fee = f"{c['fee']:,}원"
        print(f"{no:>2} | {c['sport_name']} | {fee:>8} | {c['course_name']}")


with psycopg.connect(DSN, row_factory=dict_row) as conn:
    list_courses(conn)
```

```
 1 | 수영 |  70,000원 | 수영 초급 아침반
 2 | 수영 |  70,000원 | 수영 초급 저녁반
 3 | 수영 |  80,000원 | 수영 중급 새벽반
 …
13 | 필라테스 | 150,000원 | 필라테스 기구 초급
14 | 필라테스 | 160,000원 | 필라테스 중급
```

`{no:>2}`와 `{fee:>8}`은 칸 수를 맞춰 오른쪽에 붙이라는 뜻이에요. 그래서 번호와 수강료의 끝이 나란해요.

### 4. 수강 신청 넣기

[처음으로 돌리기](#처음으로-돌리기)의 두 명령을 먼저 쳐요. 둘째 명령이 `enrollment_id`를 2강에서 배운 `IDENTITY` 열로 바꿔요.

```python
import psycopg
from psycopg.rows import dict_row

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"
MONTH = "2026-11"
MEMBER_ID = 10
COURSE_ID = 5

INSERT_SQL = """
INSERT INTO enrollments
  (member_id, course_id, enroll_month, status, pay_amount)
VALUES
  (%s, %s, %s, '신청', %s)
"""


def enroll(conn, member_id, course_id):
    # 신청한 강좌의 수강료 꺼내기
    sql = "SELECT fee FROM courses WHERE course_id = %s"
    row = conn.execute(sql, (course_id,)).fetchone()
    fee = row["fee"]

    conn.execute(INSERT_SQL, (member_id, course_id, MONTH, fee))
    print(f"{member_id}번 회원이 {course_id}번 강좌를 신청했어요 ({fee:,}원)")


with psycopg.connect(DSN, row_factory=dict_row) as conn:
    enroll(conn, MEMBER_ID, COURSE_ID)
```

```
10번 회원이 5번 강좌를 신청했어요 (60,000원)
```

psql에서 확인하면 188번 줄이 새로 생겼어요.

```bash
docker exec -it my-pg psql -U postgres -d shop_demo
```

```
shop_demo=# SELECT * FROM enrollments ORDER BY enrollment_id DESC LIMIT 2;
 enrollment_id | member_id | course_id | enroll_month | status | pay_amount
---------------+-----------+-----------+--------------+--------+------------
           188 |        10 |         5 | 2026-11      | 신청   |      60000
           187 |        39 |        14 | 2026-11      | 신청   |     160000
(2 rows)
```

누가 무엇을 신청하는지는 맨 위 `MEMBER_ID`와 `COURSE_ID`에 적어 둬요. 두 값을 바꿔 실행하면 다른 신청이 들어가요. 새 신청의 번호를 파이썬에서 바로 쓰려면 1강에서 배운 `RETURNING enrollment_id`를 `INSERT` 끝에 붙이고 `fetchone()`으로 받아요.

#### 번호를 직접 계산하면 생기는 일

`INSERT`에 `(SELECT MAX(enrollment_id) + 1 FROM enrollments)`를 적어 번호를 구할 수도 있어요. 혼자 실행할 때는 188번이 잘 들어가요. `sports.sql`만 다시 넣고 둘째 명령은 치지 않은 상태에서, psql 창 두 개로 10번과 11번 회원이 동시에 신청하는 상황을 만들면 한쪽이 실패해요.

1. 창 A에서 `BEGIN;`을 치고 10번 회원의 신청을 넣어요. 188번을 받았고 아직 `COMMIT` 전이에요.
2. 창 B에서 11번 회원의 신청을 넣어요. A의 신청은 아직 저장되지 않아서 B가 구한 가장 큰 번호도 187이에요. B도 188번을 넣으려다 A가 끝날 때까지 기다려요.
3. 창 A에서 `COMMIT;`을 치면 창 B에 오류가 나와요.

```
ERROR:  duplicate key value violates unique constraint "enrollments_pkey"
DETAIL:  Key (enrollment_id)=(188) already exists.
```

`IDENTITY` 열로 바꾸고 번호를 뺀 `INSERT`로 같은 순서로 실행하면 10번 회원은 188번, 11번 회원은 189번을 받고 두 신청이 모두 저장돼요. PostgreSQL이 번호를 하나 만들면 바로 다음 번호로 넘어가서, 두 창이 같은 번호를 받지 않아요.

한 번 나간 번호는 `ROLLBACK`해도 되돌아오지 않아요. 21쪽에서 취소된 신청이 188번을 썼기 때문에 30쪽의 신청은 189번으로 들어가요. 번호 사이가 비어도 줄을 구별하는 데는 문제가 없지만, 신청이 몇 건인지는 마지막 번호 대신 `COUNT(*)`로 세요.

30쪽 프로그램은 넣기 전에 이미 신청했는지 조회해요. 같은 회원의 요청 두 개가 동시에 조회하면 둘 다 신청이 없다고 나와서 같은 신청이 두 줄 들어갈 수 있어요. 여러 명이 함께 쓰는 서비스라면 `ALTER TABLE enrollments ADD UNIQUE (member_id, course_id, enroll_month)`로 막아요. 두 번째 신청은 `duplicate key` 오류를 받아요.

## 명령어 요약

| 명령, 코드 | 하는 일 |
| --- | --- |
| `uv add "psycopg[binary]"` | psycopg와 PostgreSQL 접속 부품을 같이 넣어요 |
| `with psycopg.connect(DSN) as conn:` | 접속하고, 블록이 끝나면 저장하고 닫아요 |
| `conn.execute(SQL).fetchall()` | 결과 줄을 모두 튜플의 리스트로 받아요 |
| `conn.execute(SQL).fetchone()` | 첫 줄 하나만 받아요. 줄이 없으면 `None`이에요 |
| `for row in conn.execute(SQL):` | 한 줄씩 꺼내요 |
| `psycopg.connect(DSN, row_factory=dict_row)` | 줄 하나를 딕셔너리로 받아 `row["fee"]`로 꺼내요 |
| `conn.execute("... WHERE course_id = %s", (5,))` | 바뀌는 값을 `%s` 자리에 넘겨요 |
| `conn.commit()`, `conn.close()` | `with` 없이 연결했을 때 직접 저장하고 닫아요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'psycopg'` | 이 프로젝트에 psycopg를 안 넣었어요 | `uv add "psycopg[binary]"` 뒤 `uv run main.py` |
| `ImportError: no pq wrapper available.` | `[binary]` 없이 넣어서 접속 부품(libpq)을 못 찾았어요 | `uv add "psycopg[binary]"` |
| `connection failed: ... port 5433 failed: Connection refused` | DSN의 포트가 컨테이너와 다르거나 컨테이너가 꺼졌어요 | `docker ps`로 확인하고 `-p` 왼쪽 숫자를 `port=`에 적어요. 아래에 `Multiple connection attempts failed`와 주소별 줄이 더 나올 수 있어요. `OperationalError` 줄만 읽으면 돼요 |
| `FATAL:  password authentication failed for user "postgres"` | 비밀번호가 `POSTGRES_PASSWORD`와 달라요 | `password=cafe1234` |
| `<bound method Cursor.fetchone of ...>`가 찍혀요 | `fetchone` 뒤 괄호를 뺐어요 | `fetchone()` |
| `TypeError: query parameters should be a sequence or a mapping, got str` | `(MONTH)`처럼 쉼표 없이 넘겨서 튜플이 아니에요 | `(MONTH,)` |
| `IndeterminateDatatype: could not determine data type of parameter $1` | `'%s'`처럼 `%s`를 따옴표로 감쌌어요 | `= %s`. 값은 따로 가니까 따옴표가 필요 없어요. 따옴표 안의 `%s`는 글자로 읽혀요 |
| `UndefinedColumn: column c.sports_id does not exist` | SQL의 열 이름이 표와 달라요 | `HINT`에 나온 `c.sport_id`로 고쳐요 |
| `OperationalError: the connection is closed` | `with` 블록 밖에서 `conn`을 썼어요 | SQL을 블록 안쪽으로 들여 써요 |
| `NotNullViolation: null value in column "enrollment_id" of relation "enrollments" violates not-null constraint` | `sports.sql`을 다시 넣고 번호 열을 `IDENTITY`로 바꾸지 않았어요 | [처음으로 돌리기](#처음으로-돌리기)의 둘째 명령을 쳐요 |
| `TypeError: 'NoneType' object is not subscriptable` | 없는 번호를 찾아 `fetchone()`이 `None`인데 칸을 꺼냈어요 | `if not row:`로 먼저 막아요(실제 상황 2) |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
sports.sql         수강생이 받는 스포츠 센터 데이터 (SQL 3강과 같은 파일)
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           이 챕터의 장 생성
  demo.py          실제 Docker, PostgreSQL 18, uv, psycopg로 모든 장면을 실행해 out.json에 저장
  ptyrun.py        psql을 터미널처럼 실행하는 도우미 (SQL 2강에서 가져옴)
  src/*.py         슬라이드에 넣은 파이썬 프로그램 (하나씩 ~/sports-app/main.py로 복사해 실행)
  out.json         슬라이드에 넣은 실제 출력
python-postgres-slides.html   배포용 HTML
python-postgres-slides.pdf    슬라이드 PDF
```

출력을 다시 만들려면 Docker를 켠 상태에서 `uv run --with pyte python tools/demo.py`를 쳐요. 장면 이름을 붙이면(`... demo.py enroll`) 그 장면만 다시 실행해요. 장면마다 `shop_demo`를 새로 만들고 `sports.sql`을 넣어서 시작해요. `enroll`, `rollback`, `dup`은 번호 열을 `IDENTITY`로 바꾸고 시작하고, `dup`은 21쪽 프로그램을 먼저 실행해서 188번이 비어 있어요. 동시에 신청한 두 창의 결과는 `race-max`(직접 계산)와 `race-identity` 장면이에요. 2026-12-31에 `postgres:18`(18.7), psycopg 3.3.11로 이 다섯 장면을 다시 실행했어요. `ADD GENERATED`와 번호가 비는 까닭은 PostgreSQL 18 문서의 [ALTER TABLE](https://www.postgresql.org/docs/18/sql-altertable.html)과 [Sequence Functions](https://www.postgresql.org/docs/18/functions-sequence.html)에서 확인했어요. `no pq wrapper` 장면은 libpq가 없는 깨끗한 `python:3.13-slim` 컨테이너에서 같은 uv로 실행했어요.

강의실 원본 코드와 달라진 곳: `sport_id`와 `sports_id`가 어긋난 것을 맞췄고, 쓰이지 않던 `LEFT JOIN`과 `DISTINCT`를 뺐고, `fetchone` 괄호를 붙였어요. 비워 둔 TODO 두 곳(수강료 꺼내기, 입력 받기)은 수강료 `SELECT`와 맨 위의 `MEMBER_ID`, `COURSE_ID`로 채웠어요. DSN의 포트는 Docker와 데이터베이스 7강처럼 5432로 적었어요. 상태 값은 3강 데이터에 맞춰 `'신청'`이에요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides python-postgres-slides.html
node ../tools/export.js slides python-postgres-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: SQL 8강 · 트랜잭션](../43-sql-transaction) · [커리큘럼](../README.md) · [다음: 데이터 분석 1강 · NumPy와 pandas 시작하기 →](../45-numpy-pandas)

<!-- /curriculum:nav -->
