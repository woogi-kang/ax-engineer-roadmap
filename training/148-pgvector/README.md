# RAG 4강 · pgvector에 저장하고 찾기

> 3강에서 만든 조각 18개와 그 벡터를 PostgreSQL에 넣어요. pgvector 확장을 켜면 표에 `vector(1024)` 칸을 만들고, `ORDER BY embedding <=> 질문벡터 LIMIT 3`처럼 SQL 한 줄로 가까운 조각을 찾을 수 있어요. 파이썬에서 `psycopg`로 붙어 저장과 검색을 하고, 조각이 많아질 때 쓰는 HNSW 인덱스도 만들어요. Docker와 데이터베이스 6강의 PostgreSQL 컨테이너, 2강의 `ollama.embed()`, 3강의 `split_paragraphs()`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/148-pgvector/pgvector-slides.html) · [PDF 받기](https://axroadmap.com/decks/148-pgvector/pgvector-slides.pdf) | [RAG 3강 · 문서 나누기](../147-chunking) | [RAG 5강 · 찾은 조각으로 출처 달아 답하기](../149-rag-answer) |

<!-- /curriculum:top -->

> 출력 칸은 pgvector 1.0.0(PostgreSQL 18.7)과 Ollama 0.40.25의 `qwen3-embedding:0.6b`로 실제로 실행한 결과예요. 거리 숫자는 버전과 컴퓨터에 따라 소수점 아래가 조금씩 달라요.

## 학습 목표

- pgvector 이미지로 PostgreSQL을 켜고 `CREATE EXTENSION vector`로 확장을 켜요.
- `vector(3)` 칸에 연습 벡터를 넣고, `<=>`(코사인 거리)와 `<->`(직선 거리)로 가까운 줄을 찾아요.
- `psycopg`로 파이썬에서 데이터베이스에 붙고, 조각과 벡터를 `INSERT`해요.
- 질문 벡터를 `Vector()`로 감싸 SQL에 넘기고, 가까운 조각 3개를 출처와 함께 꺼내요.
- HNSW 인덱스를 만들고 `EXPLAIN`으로 인덱스를 쓰는지 확인해요. 인덱스의 거리 방식과 검색의 거리 방식이 같아야 한다는 것을 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `docker run -e -p -v`, PostgreSQL 컨테이너, `psql` | Docker와 데이터베이스 6강 |
| `CREATE TABLE`, `INSERT`, `SELECT`, `ORDER BY`, `LIMIT` | SQL 1강 |
| `psycopg.connect()`, `%s`, `with` 블록 | SQL 9강 |
| `ollama.embed()`, 코사인 유사도 | 2강 |
| `split_paragraphs()`, 꼬리표 | 3강 |

파일은 [1강](../145-why-rag#파일을-놓는-자리)에서 정한 대로 둬요. `llm-cafe` 안에 `src`와 `data`를 나란히 두고, `llm-cafe` 폴더에서 `uv run src/파일.py`로 쳐요.

5432번 포트는 한 컨테이너만 쓸 수 있어요. `docker ps`의 PORTS 칸에 5432가 보이면(Docker와 데이터베이스 6강의 `pg`나 7강과 SQL 과목의 `my-pg`) `docker stop 이름`으로 먼저 꺼 둬요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 실행할 때마다 다시 임베딩하던 2·3강, 저장해 두고 질문만 임베딩하는 큰 그림 |
| 2 · pgvector 켜기 | 5~6 | `pgvector/pgvector:pg18` 컨테이너 `vdb`, `installed_version`이 빈 확장, `type "vector" does not exist`, `CREATE EXTENSION` |
| 3 · 3차원으로 연습 | 7~10 | `toy.sql`의 `vector(3)`, `ORDER BY`와 `LIMIT`, `<->`와 `<=>`, `expected 3 dimensions, not 2` |
| 4 · 파이썬에서 저장 | 11~13 | `psycopg`와 `pgvector` 패키지, `store.py`의 `register_vector()`·`%s`·`Vector()`, 표의 줄 18개 |
| 5 · 파이썬에서 찾기 | 14~17 | `search()`, 세 질문의 1등, 거리 0.510과 3강의 유사도 0.490, 애기 질문의 붙어 있는 거리 |
| 6 · 인덱스 | 18~21 | 다 훑기와 HNSW, `vector_cosine_ops`, 18줄에서는 `Seq Scan`, `<=>`는 `Index Scan`이고 `<->`는 `Disabled: true` |
| 7 · 오류와 실제 상황 | 22~23 | 리스트를 그대로 넘긴 `UndefinedFunction`, 문서가 수만 건일 때 챙길 것 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    subgraph P["미리 해 두기"]
        direction LR
        A["조각 18개"] -->|"embed"| B["벡터 18개"] -->|"INSERT"| T[("chunks 표")]
    end
    subgraph Q["질문이 올 때마다"]
        direction LR
        U["질문"] -->|"embed"| W["질문 벡터"] --> O["ORDER BY embedding<br/>#lt;=#gt; 질문 벡터<br/>LIMIT 3"]:::hot
    end
    P -->|"chunks 표에서"| Q
```

- **pgvector**는 PostgreSQL에 벡터 칸(`vector(차원)`)과 거리 연산자를 더하는 확장이에요. 벡터 전용 데이터베이스를 따로 두지 않고, 원래 쓰던 PostgreSQL 표에 꼬리표와 벡터를 같이 둬요.
- **거리 연산자**: `<=>`는 코사인 거리(1에서 코사인 유사도를 뺀 값), `<->`는 두 점 사이의 직선 거리예요. 둘 다 작을수록 가까워요. 2강의 코사인 유사도는 클수록 가까웠으니 방향이 반대예요.
- **인덱스**는 책 뒤의 찾아보기예요. 줄이 몇만 개가 되면 하나하나 다 재는 대신 HNSW 인덱스로 가까운 후보만 빠르게 훑어요. 대신 아주 가끔 진짜 1등을 놓칠 수 있어요(근사 검색).

### 더 깊이 보기

[벡터 RAG와 벡터 DB 고르기](https://axroadmap.com/ax/vector-rag/) 글에서는 권한 필터와 근사 인덱스를 함께 쓸 때 생기는 문제와 저장소를 고르는 기준을 다뤄요.

## 실습

[src](./src)의 파일을 받아 `llm-cafe`의 `src` 폴더에 넣어요. `data`는 1강에서 받은 것을 그대로 쓰고, 없으면 [data](./data)를 받아 `src` 옆에 둬요. `chunks.py`는 3강 것을 덮어써요. 3강의 `split_paragraphs()`에 매뉴얼 전체를 읽는 `all_chunks()`를 더하고 `split_fixed()`를 뺀 파일이라, 덮어쓴 뒤에는 3강의 `compare.py`가 돌지 않아요.

### 1. pgvector 켜기

pgvector 개발진이 올린 이미지 `pgvector/pgvector:pg18`을 써요. 공식 `postgres:18` 이미지에 pgvector 확장만 더 넣은 것이라, 6강에서 쓴 `-e`, `-p`, `-v`가 그대로 통해요. Docker Hub의 공식 이미지 표시는 없어요.

```bash
docker run -d --name vdb -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 \
  -v vdb-data:/var/lib/postgresql pgvector/pgvector:pg18
```

처음 켤 때는 데이터베이스를 준비하느라 몇 초 걸려요. `docker logs vdb`의 마지막 줄이 `database system is ready to accept connections`이면 들어가요.

```bash
docker exec -it vdb psql -U postgres
```

확장이 설치되어 있는지 봐요. `installed_version`이 비어 있으면 아직 켜지 않은 거예요.

```sql
SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name = 'vector';
```

```
  name  | default_version | installed_version 
--------+-----------------+-------------------
 vector | 1.0.0           | 
(1 row)
```

켜기 전에 `vector` 칸을 만들면 이렇게 거절해요.

```sql
CREATE TABLE t (v vector(3));
```

```
ERROR:  type "vector" does not exist
LINE 1: CREATE TABLE t (v vector(3));
                          ^
```

### 2. 3차원으로 연습하기

벡터 1,024개짜리는 눈으로 볼 수 없으니, 숫자 세 개짜리로 먼저 연습해요. [src/toy.sql](./src/toy.sql)을 psql에 붙여 넣어요.

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE toy (
    id   serial PRIMARY KEY,
    name text,
    v    vector(3)
);

INSERT INTO toy (name, v) VALUES
    ('라떼',     '[0.9, 0.1, 0.0]'),
    ('카페라떼', '[0.85, 0.15, 0.05]'),
    ('주차',     '[0.0, 0.2, 0.9]');

SELECT name, v <=> '[0.88, 0.12, 0.02]' AS distance
FROM toy
ORDER BY distance
LIMIT 2;
```

```
CREATE EXTENSION
CREATE TABLE
INSERT 0 3
   name   |       distance        
----------+-----------------------
 라떼     |  0.000562569122901313
 카페라떼 | 0.0013892535523014615
(2 rows)
```

벡터는 `'[숫자, 숫자, 숫자]'` 모양의 글자로 넣어요. 끝의 두 줄은 SQL 1강에서 쓴 `ORDER BY`와 `LIMIT`이에요. 이번에는 표에 있던 칸 대신 방금 잰 거리로 줄을 세워요. `ORDER BY distance`는 거리가 작은 줄부터 세우고, `LIMIT 2`는 앞에서 두 줄만 가져와요.

두 거리를 나란히 보면 순서는 같고 숫자 크기만 달라요.

```sql
SELECT name, v <-> '[0.88, 0.12, 0.02]' AS l2, v <=> '[0.88, 0.12, 0.02]' AS cosine FROM toy ORDER BY l2;
```

```
   name   |          l2          |        cosine         
----------+----------------------+-----------------------
 라떼     | 0.034641003531571755 |  0.000562569122901313
 카페라떼 |  0.05196151369891219 | 0.0013892535523014615
 주차     |   1.2470765737258394 |    0.9487202038182766
(3 rows)
```

칸을 `vector(3)`으로 만들었으니 숫자 개수가 다르면 넣을 수 없어요.

```sql
INSERT INTO toy (name, v) VALUES ('틀림', '[1, 2]');
```

```
ERROR:  expected 3 dimensions, not 2
```

`\q`로 psql에서 나와요.

### 3. 파이썬에서 저장하기

```bash
uv add ollama "psycopg[binary]" pgvector
```

- `psycopg`는 SQL 9강에서 쓴, 파이썬에서 PostgreSQL에 붙는 패키지예요. `[binary]`를 붙이면 따로 설치할 것 없이 바로 써요.
- `pgvector`는 파이썬의 벡터를 PostgreSQL의 `vector`로 바꿔 주는 패키지예요.

[src/store.py](./src/store.py)의 가운데 부분이에요.

```python
DSN = "postgresql://postgres:cafe1234@localhost:5432/postgres"

with psycopg.connect(DSN) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute("""
        CREATE TABLE chunks (
            id        bigserial PRIMARY KEY,
            source    text,
            title     text,
            no        int,
            content   text,
            embedding vector(1024)
        )
    """)
    for i, chunk in enumerate(chunks):
        conn.execute(
            "INSERT INTO chunks (source, title, no, content, embedding) VALUES (%s, %s, %s, %s, %s)",
            (chunk["source"], chunk["title"], chunk["no"], chunk["content"], Vector(vectors[i])),
        )
```

- `DSN`은 붙을 곳을 적은 주소예요. `계정:비밀번호@컴퓨터:포트/데이터베이스` 순서예요. 연습용 비밀번호라 코드에 적었지만, 실제 서비스에서는 환경 변수로 빼요.
- `with psycopg.connect(DSN) as conn:` 블록이 문제없이 끝나면 바뀐 내용을 저장(커밋)하고 연결을 닫아요. 중간에 오류가 나면 저장하지 않아요.
- SQL 안의 `%s`에는 값이 차례로 들어가요. f-string으로 값을 SQL에 직접 끼우지 않아요. 손님이 쓴 글자가 SQL 명령으로 읽힐 수 있어서예요.
- `register_vector(conn)`을 한 번 불러야 `Vector(...)`를 넣고 꺼낼 수 있어요.

```bash
uv run src/store.py
```

```
조각 수: 18 / 벡터 길이: 1024
저장한 줄: 18
```

### 4. 파이썬에서 찾기

[src/search.py](./src/search.py)의 `search()`는 질문을 벡터로 바꿔 SQL에 넘겨요.

```python
def search(conn, question: str, k: int = 3) -> list[tuple]:
    q = ollama.embed(model=EMBED_MODEL, input=question).embeddings[0]
    return conn.execute(
        """
        SELECT source, no, content, embedding <=> %s AS distance
        FROM chunks
        ORDER BY distance
        LIMIT %s
        """,
        (Vector(q), k),
    ).fetchall()
```

```bash
uv run src/search.py
```

```
질문: 와이파이 비밀번호는 어디서 봐요?
  0.510  seats.md 1번  2층 창가 자리에는 콘센트가 있어요. 와이파이 이름은 
  0.798  seats.md 3번  반려동물은 1층 테라스 자리에서만 함께하실 수 있어요.
  0.833  hours.md 2번  마지막 주문은 문 닫기 30분 전까지 받아요.

질문: 생일인 달에 할인이 있나요?
  0.366  points.md 3번  생일이 있는 달에는 케이크 한 조각을 20% 할인해 드
  0.574  hours.md 3번  매달 첫째 월요일은 정기 휴무예요. 정기 휴무가 공휴일
  0.679  refund.md 2번  이미 드신 음료는 환불하지 않아요. 결제를 잘못한 경우

질문: 애기 데리고 가도 되나요?
  0.673  seats.md 3번  반려동물은 1층 테라스 자리에서만 함께하실 수 있어요.
  0.688  refund.md 3번  케이크와 빵은 포장을 뜯지 않았다면 구매 다음 날까지 
  0.692  points.md 1번  음료 한 잔에 도장 하나를 찍어 드려요. 도장 열 개를
```

- 세 질문 모두 맞는 조각이 1등이에요. 1강의 낱말 검색이 "달에" 하나로 겨우 찾은 생일 질문, 아무것도 못 찾은 "애기" 질문도 찾았어요. 2강에서 문장 하나씩 비교할 때는 "애기" 질문의 1등을 놓쳤는데, 문단 조각에는 반려동물과 유모차 문장이 함께 들어 있어서 결과가 달라졌어요.
- 그런데 "애기" 질문의 1등(0.673)과 2등(0.688), 3등(0.692)은 거리 차이가 아주 작아요. 2등과 3등은 환불과 적립 안내라 상관이 없어요. 질문을 조금만 바꿔도 순서가 뒤집힐 수 있다는 뜻이에요. 섞어 찾기와 다시 고르기는 6강, 이런 질문이 얼마나 되는지 세는 방법은 7강에서 해요.

### 5. HNSW 인덱스

[src/explain.py](./src/explain.py)는 인덱스를 만들고, 같은 질문을 두 거리 연산자로 찾을 때 PostgreSQL이 어떻게 찾을지(`EXPLAIN`) 보여 줘요.

```python
conn.execute(
    "CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops)"
)
conn.execute("SET enable_seqscan = off")
```

- `vector_cosine_ops`는 "코사인 거리(`<=>`)로 찾을 때 쓰는 인덱스"라는 뜻이에요. 직선 거리용은 `vector_l2_ops`예요.
- 줄이 18개뿐이면 PostgreSQL은 인덱스보다 다 훑는 쪽(Seq Scan)을 골라요. 그게 더 빨라서예요. 연습이라 `SET enable_seqscan = off`로 훑기를 꺼서 인덱스를 쓰는지 봐요. 실제 서비스에서는 이 설정을 끄지 않아요.

```bash
uv run src/explain.py
```

```
== <=> 로 찾을 때 ==
Limit  (cost=76.14..76.84 rows=3 width=16)
  ->  Index Scan using chunks_embedding_idx on chunks  (cost=76.14..80.36 rows=18 width=16)
        Order By: (embedding <=> '[0.018384608,-0.047998883,-0.013797809,-0.09042233,0.03884964,-0.0 …

== <-> 로 찾을 때 ==
Limit  (cost=1.46..1.47 rows=3 width=16)
  ->  Sort  (cost=1.46..1.50 rows=18 width=16)
        Sort Key: ((embedding <-> '[0.018384608,-0.047998883,-0.013797809,-0.09042233,0.03884964,-0. …
        ->  Seq Scan on chunks  (cost=0.00..1.22 rows=18 width=16)
              Disabled: true
```

`<=>`는 `Index Scan using chunks_embedding_idx`로 인덱스를 써요. `<->`는 훑기를 꺼 놨는데도 `Seq Scan`(`Disabled: true`)으로 다 훑고 `Sort`로 줄을 세워요. 코사인용 인덱스로는 직선 거리 순서를 낼 수 없어서예요. 인덱스를 만들 때 고른 거리와 검색할 때 쓰는 연산자를 맞춰요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `CREATE EXTENSION IF NOT EXISTS vector` | pgvector 켜기. 데이터베이스마다 한 번 |
| `embedding vector(1024)` | 숫자 1,024개짜리 벡터 칸 |
| `a <=> b` / `a <-> b` | 코사인 거리 / 직선 거리. 작을수록 가까워요 |
| `ORDER BY embedding <=> %s LIMIT 3` | 가까운 줄 3개 |
| `psycopg.connect(DSN)` | 파이썬에서 데이터베이스에 붙기 |
| `register_vector(conn)`, `Vector(리스트)` | 벡터를 넣고 꺼낼 준비, 리스트를 벡터로 |
| `CREATE INDEX … USING hnsw (embedding vector_cosine_ops)` | 코사인 거리용 HNSW 인덱스 |
| `EXPLAIN SELECT …` | 어떻게 찾을지 계획 보기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ERROR:  type "vector" does not exist` | 확장을 켜지 않았어요 | `CREATE EXTENSION vector;`를 먼저 실행해요 |
| `ERROR:  extension "vector" is not available` | `postgres:18`처럼 pgvector가 없는 이미지로 켰어요 | `pgvector/pgvector:pg18` 이미지로 컨테이너를 다시 만들어요 |
| `ERROR:  expected 3 dimensions, not 2` | 칸의 차원과 넣은 숫자 개수가 달라요. 임베딩 모델을 바꿨을 때 자주 나요 | 모델의 벡터 길이를 확인하고 표를 그 길이로 다시 만들어요 |
| `psycopg.errors.UndefinedFunction: operator does not exist: vector <=> double precision[]` | 파이썬 리스트를 그대로 넘겨서 숫자 배열로 읽었어요 | `Vector(리스트)`로 감싸고 `register_vector(conn)`을 불러요 |
| `store.py`에서 `IndexError: list index out of range` | `data`가 `src` 옆에 없어서 매뉴얼을 하나도 못 읽고 조각이 0개예요 | `src`와 `data`를 `llm-cafe` 안에 나란히 두고 다시 실행해요 |
| ``error: Failed to spawn: `store.py` `` 아래에 `No such file or directory (os error 2)` | 명령에서 `src/`를 뺐어요. `src/store.py`라고 쳤는데도 나오면 지금 있는 폴더가 `llm-cafe`가 아니에요 | `llm-cafe` 폴더로 가서 `uv run src/store.py`로 쳐요 |
| `Bind for 0.0.0.0:5432 failed: port is already allocated` | 다른 컨테이너(`pg`나 `my-pg`)가 5432번을 쓰고 있어요 | `docker ps`로 찾아 `docker stop 이름`으로 꺼요. 만들다 만 `vdb`를 `docker rm vdb`로 지우고 `docker run`을 다시 쳐요. 끌 수 없으면 `-p 5433:5432`로 켜고 `DSN`의 포트도 5433으로 고쳐요 |
| `docker exec … psql`에서 `connection to server on socket … failed` | 데이터베이스가 아직 준비 중이에요 | 몇 초 기다렸다가 다시 쳐요. `docker logs vdb`로 준비됐는지 봐요 |
| `psycopg.OperationalError: connection failed: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb` |
| 인덱스를 만들었는데 `EXPLAIN`에 `Seq Scan`만 나와요 | 줄이 적어서 훑기가 더 빠르거나, 인덱스와 다른 거리 연산자로 찾았어요 | 줄 수가 적으면 그대로 둬요. 연산자와 `vector_…_ops`를 맞춰요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
docker run -d --name vdb -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 -v vdb-data:/var/lib/postgresql pgvector/pgvector:pg18
uv run --with ollama --with "psycopg[binary]" --with pgvector tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 148-pgvector
```

슬라이드에만 쓰는 출력(`\d chunks`와 앞 네 줄, 거리와 1 - 거리, 다 훑기를 끄지 않은 `EXPLAIN`, `docker ps`)은 `tools/gen_slides_extra.py`가 `tools/out/148-10.txt`~`148-13.txt`로 받아요. `store.py`가 만든 `chunks` 표를 읽기만 해요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama --with "psycopg[binary]" --with pgvector tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides pgvector-slides.html
node ../tools/export.js slides pgvector-slides.pdf
```

- `gen_responses.py`는 연습용 데이터베이스 `toydb`를 새로 만들어 SQL 장면을 찍고 지워요. `store.py`, `search.py`, `explain.py`는 `postgres` 데이터베이스에 `chunks` 표를 만들어요.
- 출력은 2026-12-21 클라우드 작업 컴퓨터에서 받았어요. 버전: 이미지 `pgvector/pgvector:pg18`(PostgreSQL 18.7, pgvector 1.0.0), 파이썬 `psycopg` 3.3.10, `pgvector` 0.5.1(numpy 없이 동작), `ollama` 0.6.5, 서버 Ollama 0.40.25, 임베딩 모델은 Docker Hub `ai/qwen3-embedding:0.6b-q8_0` GGUF로 만든 `qwen3-embedding:0.6b`.
- pgvector 이미지는 공식 이미지가 아니라 pgvector 개발진이 올린 이미지예요. training/CLAUDE.md에 예외로 적어요(31강의 `traefik/whoami`와 같은 방식).
- 임베딩 모델 문서는 검색 질문 앞에 지시 문장을 붙이라고 권하지만, 이 과목은 2강부터 질문을 그대로 넣어요. 6강에서 결과를 비교할 때 한 번 보여 줄 수 있어요.
- 데이터 관리(백업, 마이그레이션), IVFFlat 인덱스, `halfvec`, 여러 조건으로 거르기(6강), FastAPI에 붙이기는 4강에서 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: RAG 3강 · 문서 나누기](../147-chunking) · [커리큘럼](../README.md) · [다음: RAG 5강 · 찾은 조각으로 출처 달아 답하기 →](../149-rag-answer)

<!-- /curriculum:nav -->
