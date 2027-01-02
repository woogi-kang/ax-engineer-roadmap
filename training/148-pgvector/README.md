# RAG 4강 · pgvector에 저장하고 찾기

> 3강에서 만든 조각 18개와 벡터를 PostgreSQL에 저장하고, SQL로 질문과 가까운 조각 세 개를 찾아요. 벡터를 저장하는 열과 거리를 계산하는 연산자는 pgvector라는 확장이 더해 줘요. 조각이 많아져 검색이 느려질 때 쓰는 HNSW 인덱스도 만들고, PostgreSQL이 언제 인덱스를 쓰는지 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/148-pgvector/pgvector-slides.html) · [PDF 받기](https://axroadmap.com/decks/148-pgvector/pgvector-slides.pdf) | [RAG 3강 · 문서 나누기](../147-chunking) | [RAG 5강 · 찾은 조각으로 출처 달아 답하기](../149-rag-answer) |

<!-- /curriculum:top -->

## 학습 목표

- pgvector가 들어 있는 PostgreSQL 컨테이너를 켜고 `CREATE EXTENSION vector`로 확장을 켜요.
- `vector(3)` 열에 벡터를 저장하고 `<=>`(코사인 거리)와 `<->`(직선 거리)로 가까운 행을 찾아요.
- 파이썬에서 `psycopg`로 조각과 벡터를 저장해요.
- 질문 벡터를 SQL에 넘겨서 가까운 조각 세 개를 출처와 함께 가져와요.
- HNSW 인덱스를 만들고, `EXPLAIN`으로 인덱스를 쓰는지 확인해요.

## 시작하기 전에

- [3강](../147-chunking)의 `split_paragraphs()`와 꼬리표, [2강](../146-embeddings)의 `ollama.embed()`와 코사인 유사도를 이어서 써요.
- PostgreSQL 컨테이너와 `psql`은 [Docker와 데이터베이스 6강](../34-docker-postgres), `ORDER BY`와 `LIMIT`은 SQL 1강, `psycopg`와 `%s`는 [SQL 9강](../44-python-postgres)에서 배웠어요.
- 파일은 [1강](../145-why-rag#파일을-놓는-자리)에서 정한 대로 `llm-shop` 안에 `src`와 `data`를 나란히 두고, `llm-shop` 폴더에서 명령을 실행해요.
- 5432번 포트는 컨테이너 하나만 쓸 수 있어요. `docker ps`의 PORTS 열에 5432가 보이면 `docker stop 이름`으로 그 컨테이너를 먼저 꺼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 들어가기 | 3~4 | 실행할 때마다 다시 임베딩하는 프로그램, 한 번 저장하고 질문만 임베딩하는 구조 |
| 2 · pgvector 켜기 | 5~6 | 컨테이너 `vdb`, 확장을 켜기 전에 나는 오류, `CREATE EXTENSION` |
| 3 · 3차원 벡터로 연습하기 | 7~10 | `vector(3)` 열, 거리로 정렬하기, 두 가지 거리, 차원이 다를 때의 오류 |
| 4 · 파이썬에서 저장하기 | 11~13 | 패키지 세 개, `store.py`, `chunks` 테이블의 18행 |
| 5 · 파이썬에서 찾기 | 14~17 | `search()`, 세 질문의 1등, 거리와 유사도, 거리 기준을 정하기 어려운 이유 |
| 6 · HNSW 인덱스 | 18~21 | 모두 비교하기와 일부만 비교하기, 18행일 때의 실행 계획, 연산자와 인덱스 맞추기 |
| 7 · 오류와 실무에서 확인할 것 | 22~23 | 리스트를 그대로 넘긴 오류, 문서가 많은 서비스에서 할 일 |
| 정리 | 24~26 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 켤 때마다 모든 조각을 임베딩하는 봇 (3쪽)

매뉴얼 여섯 개로 만든 고객센터 봇에 상품 설명서와 지난 공지까지 넣기로 했어요. 지금 봇은 켤 때마다 모든 조각을 임베딩해서 파이썬 리스트에 담아요. 조각이 18개일 때는 몇 초면 끝나요. [9강](../233-rag-index-sync)에서 잰 속도(조각 23개에 2.70초)로 계산하면, 조각이 1만 개일 때는 20분 가까이 걸려요.

그동안 봇은 고객의 질문에 답하지 못해요. 프로그램이 꺼지면 벡터가 모두 사라지니, 새 버전을 배포하거나 서버를 다시 켤 때마다 같은 시간을 또 기다려야 해요.

### 배우는 내용 (4쪽)

pgvector는 PostgreSQL에 벡터 자료형과 거리 연산자를 더하는 확장이에요. 확장은 PostgreSQL에 기능을 추가하는 묶음이고, 데이터베이스마다 켜서 써요. `store.py`는 조각과 벡터를 한 번 저장하고, `search.py`는 질문이 올 때마다 질문 하나만 임베딩해서 가까운 조각을 찾아요.

```mermaid
flowchart TB
    subgraph P["store.py: 한 번 실행"]
        direction LR
        A["조각 18개"] -->|"embed"| B["벡터 18개"] -->|"INSERT"| T[("chunks 테이블")]
    end
    subgraph Q["search.py: 질문마다 실행"]
        direction LR
        U["질문"] -->|"embed"| W["질문 벡터"] -->|"SELECT"| O["거리가 가까운<br/>조각 3개"]:::hot
    end
    P -->|"저장한 벡터"| Q
```

### 필요한 이유 (3, 13쪽)

리스트에 담아 두면 프로그램을 켤 때마다 조각을 모두 임베딩하고, 서버가 여러 대일 때는 서버마다 같은 일을 되풀이해요. 데이터베이스에 저장해 두면 질문 하나만 임베딩하면 돼요. 여러 서버가 같은 벡터를 함께 쓰고, 문서 하나가 바뀌면 그 문서의 행만 지우고 다시 넣을 수 있어요.

### 벡터를 저장하고 거리로 정렬하기 (7~10쪽)

`vector(1024)` 열에는 숫자 1,024개로 된 벡터를 저장해요. 괄호 안의 수를 차원이라고 해요. 벡터의 숫자 개수가 차원과 다르면 `expected 3 dimensions, not 2`처럼 오류가 나고 저장되지 않아요.

두 벡터의 거리는 연산자로 계산해요.

| 연산자 | 계산하는 것 | 읽는 방법 |
| --- | --- | --- |
| `a <=> b` | 코사인 거리. 1에서 코사인 유사도를 뺀 값이에요 | 작을수록 방향이 비슷해요 |
| `a <-> b` | 직선 거리. 두 점 사이의 거리예요 | 작을수록 위치가 가까워요 |

2강의 코사인 유사도는 클수록 가까웠지만 거리는 작을수록 가까워요. 그래서 `ORDER BY embedding <=> 질문벡터 LIMIT 3`으로 작은 값부터 세 개를 가져와요.

### 거리를 읽을 때 주의할 점 (16~17쪽)

`search.py`로 질문 세 개를 찾으면 모두 답이 든 조각이 1등으로 나와요. "울릉도까지 배달되나요?"는 매뉴얼과 겹치는 단어가 없는데도 제주와 섬 지역 배송을 적은 문단을 찾았어요. 그런데 1등의 거리는 질문마다 많이 달라요.

| 질문 | 답이 든 1등 조각 | 답이 없는 2등 조각 |
| --- | ---: | ---: |
| 생일인 달에 할인이 있나요? | 0.348 | 0.574 (휴무 안내) |
| 울릉도까지 배달되나요? | 0.625 | 0.678 (무료 배송 기준) |
| 송장 번호는 어디서 봐요? | 0.669 | 0.715 (수령 시간) |

"0.6보다 먼 조각은 버린다"고 정하면 답이 든 조각 두 개를 버리고 휴무 안내는 남겨요. 거리 하나로 거르지 말고, [6강](../150-search-quality)에서 단어로 찾은 결과와 합치고 [7강](../151-rag-eval)에서 여러 질문으로 점수를 재서 정해요.

### HNSW 인덱스 (18~21쪽)

인덱스가 없으면 PostgreSQL은 모든 행의 거리를 계산하고 정렬해요. 가장 가까운 조각을 빠뜨리지 않지만 행이 늘면 계산도 그만큼 늘어요. HNSW 인덱스는 가까운 벡터끼리 미리 이어 둔 그래프예요. 검색할 때 이어진 벡터를 따라가며 일부만 계산하니 빠르지만, 더 가까운 행을 놓칠 수 있어요. 이런 검색을 근사 검색이라고 해요.

인덱스를 만들었다고 늘 쓰는 것은 아니에요. 이번 실습의 `EXPLAIN`에서 확인할 수 있어요.

- **행이 적을 때**: 18행을 모두 읽는 예상 비용이 1.22로 아주 적어서, 인덱스가 있어도 `Seq Scan`으로 모두 읽어요.
- **연산자가 다를 때**: `vector_cosine_ops`로 만든 인덱스는 `<=>`로 찾을 때만 써요. `<->`로 찾으면 쓰지 못해요.

### 실무에서 쓰는 방식 (23쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| `LIMIT 3`의 결과를 그대로 쓰기 | HNSW로 찾은 결과와 모두 비교한 결과가 얼마나 같은지 재요 | 답이 든 조각이 빠져도 오류가 나지 않아서 몰라요 | `search.py`의 SQL보다 먼저 `SET enable_indexscan = off`를 실행해서 비교하기 |
| `CREATE INDEX` | 서비스 중에는 `CREATE INDEX CONCURRENTLY`로 만들어요 | 인덱스를 만드는 동안 새 조각을 저장하지 못하고 기다려요 | psql에서 이름을 다르게 정해 만들어 보기 |
| 볼륨 하나에만 저장 | 정기적으로 백업하고, 다른 데이터베이스에 복원해 봐요 | 디스크가 고장 나면 모두 다시 임베딩할 때까지 답하지 못해요 | `docker exec vdb pg_dump -U postgres postgres > vdb.sql` |
| `-p 5432:5432`로 켜기 | `-p 127.0.0.1:5432:5432`로 내 컴퓨터에서만 접속하게 해요 | 같은 네트워크의 다른 컴퓨터가 데이터베이스에 접속할 수 있어요 | `docker ps`의 PORTS 열에서 `0.0.0.0` 찾기 |

- **인덱스를 만들 때**: [pgvector 문서](https://github.com/pgvector/pgvector)는 처음에 데이터를 모두 넣은 다음 인덱스를 만드는 쪽이 빠르고, 운영 중에는 쓰기를 막지 않게 `CONCURRENTLY`로 만들라고 해요. `vector` 열의 HNSW 인덱스는 2,000차원까지 만들 수 있어요.
- **인덱스를 쓰는 SQL**: `ORDER BY`에 거리 연산자의 결과를 작은 값부터 적어야 해요. 유사도로 바꿔 `ORDER BY 1 - (embedding <=> %s) DESC`라고 쓰면 순서는 같아도 인덱스를 쓰지 못해요.
- **백업하는 방법**: `pg_dump`는 서비스 중에도 실행할 수 있어요. 다만 [PostgreSQL 문서](https://www.postgresql.org/docs/current/app-pgdump.html)는 간단한 경우가 아니면 운영 데이터베이스의 정기 백업으로는 알맞지 않다고 해요. 클라우드의 관리형 데이터베이스에서는 매일 자동으로 백업하게 정해 둘 수 있어요([AWS와 GCP 7강](../198-cloud-storage-db)).
- **포트와 비밀번호**: [Docker 문서](https://docs.docker.com/engine/network/port-publishing/)는 포트를 열면 기본으로 컴퓨터 밖에서도 접속할 수 있다고 알려 줘요. 실습에서는 비밀번호를 코드에 적었지만 서비스에서는 환경 변수나 비밀 값 저장소에서 읽어요([AWS와 GCP 8강](../199-cloud-iam-secrets)).

문서가 바뀌었을 때 달라진 조각만 고치는 방법과 권한에 따라 `WHERE`로 거르는 방법은 [9강](../233-rag-index-sync)에서 만들어요. `WHERE`와 HNSW를 함께 쓸 때 결과가 모자라게 나오는 문제도 거기서 다뤄요.

### 장단점 (18, 23쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 파이썬 리스트 | 설치할 것이 없고 코드가 짧아요 | 프로그램을 켤 때마다 모두 임베딩해요 |
| PostgreSQL과 pgvector | 주문이나 회원 데이터와 함께 SQL로 조회하고, 백업과 권한도 같은 방법으로 관리해요 | 검색이 몰리면 같은 데이터베이스를 쓰는 주문 처리까지 느려질 수 있어요 |
| 벡터 전용 데이터베이스 | 벡터 검색만 따로 늘리거나 줄여요 | 새 데이터베이스를 운영하고, 원래 데이터와 맞추는 일이 늘어요 |

### 선택 기준 (20, 25쪽)

- 이미 PostgreSQL을 쓰는 서비스라면 pgvector부터 써요. 저장소를 고르는 기준은 [벡터 RAG와 벡터 DB 고르기](https://axroadmap.com/ax/vector-rag/)에서 더 볼 수 있어요.
- 조각이 적거나 검색 시간이 충분히 짧으면 HNSW 인덱스를 만들지 않아요. 모두 비교하면 가까운 조각을 놓치지 않아요.
- 검색 시간을 재서 목표보다 느리면 HNSW 인덱스를 만들고, 빠지는 조각이 얼마나 되는지 함께 재요.
- 한 번 실행하고 끝나는 실험이라면 파이썬 리스트로 충분해요.

## 실습

[src](./src)의 파일을 받아 `llm-shop`의 `src` 폴더에 넣어요. `data`는 1강에서 받은 것을 그대로 쓰고, 없으면 [data](./data)를 받아 `src` 옆에 둬요. `chunks.py`는 3강의 파일을 덮어써요. `split_fixed()`를 빼고 매뉴얼 전체를 읽는 `all_chunks()`를 더한 파일이라, 덮어쓰면 3강의 `compare.py`는 실행되지 않아요.

### 1. pgvector 켜기 (5~6쪽)

`pgvector/pgvector:pg18`은 pgvector를 만든 사람들이 공식 `postgres:18` 이미지에 확장을 넣어 올린 이미지예요. Docker Hub의 공식 이미지는 아니에요.

```bash
docker run -d --name vdb -e POSTGRES_PASSWORD=shop1234 -p 5432:5432 \
  -v vdb-data:/var/lib/postgresql pgvector/pgvector:pg18
```

처음 켤 때는 데이터베이스를 준비하는 데 몇 초 걸려요. `docker logs vdb`의 마지막 줄이 `database system is ready to accept connections`이면 `docker exec -it vdb psql -U postgres`로 psql에 들어가요.

확장이 설치돼 있는지 확인해요. `installed_version`이 비어 있으면 아직 켜지 않은 거예요.

```sql
SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name = 'vector';
```

```
  name  | default_version | installed_version 
--------+-----------------+-------------------
 vector | 1.0.0           | 
(1 row)
```

켜기 전에 `CREATE TABLE t (v vector(3));`을 실행하면 오류가 나요.

```
ERROR:  type "vector" does not exist
LINE 1: CREATE TABLE t (v vector(3));
                          ^
```

### 2. 3차원 벡터로 연습하기 (7~10쪽)

숫자 세 개짜리 벡터로 먼저 연습해요. [src/toy.sql](./src/toy.sql)의 내용을 psql에 붙여 넣어요. 확장도 이때 켜요.

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE toy (
    id   serial PRIMARY KEY,
    name text,
    v    vector(3)
);

INSERT INTO toy (name, v) VALUES
    ('노트',       '[0.9, 0.1, 0.0]'),
    ('스프링노트', '[0.85, 0.15, 0.05]'),
    ('휴무',       '[0.0, 0.2, 0.9]');

SELECT name, v <=> '[0.88, 0.12, 0.02]' AS distance
FROM toy
ORDER BY distance
LIMIT 2;
```

```
CREATE EXTENSION
CREATE TABLE
INSERT 0 3
    name    |       distance        
------------+-----------------------
 노트       |  0.000562569122901313
 스프링노트 | 0.0013892535523014615
(2 rows)
```

같은 세 행을 두 가지 거리로 계산해 봐요.

```sql
SELECT name, v <-> '[0.88, 0.12, 0.02]' AS l2, v <=> '[0.88, 0.12, 0.02]' AS cosine FROM toy ORDER BY l2;
```

```
    name    |          l2          |        cosine         
------------+----------------------+-----------------------
 노트       | 0.034641003531571755 |  0.000562569122901313
 스프링노트 |  0.05196151369891219 | 0.0013892535523014615
 휴무       |   1.2470765737258394 |    0.9487202038182766
(3 rows)
```

`INSERT INTO toy (name, v) VALUES ('틀림', '[1, 2]');`처럼 숫자를 두 개만 넣으면 `ERROR:  expected 3 dimensions, not 2`가 나오고 저장되지 않아요. 확인했으면 `\q`로 psql에서 나와요.

### 3. 파이썬에서 저장하기 (11~13쪽)

```bash
uv add ollama "psycopg[binary]" pgvector
```

파이썬의 `pgvector` 패키지는 파이썬의 벡터를 PostgreSQL의 `vector` 값으로 바꿔요. 데이터베이스에 켠 확장과 이름이 같지만 따로 설치해야 해요. [src/store.py](./src/store.py)에서 테이블을 만들고 저장하는 부분이에요.

```python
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

- 파일 위쪽의 `DSN`은 데이터베이스의 주소예요. `계정:비밀번호@컴퓨터:포트/데이터베이스` 순서로 적어요.
- `register_vector(conn)`을 연결마다 한 번 실행해야 `Vector(...)`를 넘길 수 있어요.
- `with psycopg.connect(DSN)` 블록이 오류 없이 끝나면 커밋하고, 중간에 오류가 나면 테이블을 지운 것까지 모두 취소해요.

```bash
uv run src/store.py
```

```
조각 수: 18 / 벡터 길이: 1024
저장한 줄: 18
```

### 4. 파이썬에서 찾기 (14~17쪽)

[src/search.py](./src/search.py)의 `search()`는 질문을 벡터로 바꿔 SQL에 넘겨요.

```python
def search(conn, question: str, k: int = 3) -> list[tuple]:
    """질문을 벡터로 바꿔, 코사인 거리가 가까운 조각 k개를 가져와요."""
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
질문: 송장 번호는 어디서 봐요?
  0.669  shipping.md 1번  상품 금액이 30,000원 이상이면 배송비가 무료예요.
  0.715  hours.md 2번  주문한 상품은 문 닫기 30분 전까지 찾을 수 있어요.
  0.786  groups.md 1번  같은 상품을 10개 넘게 주문하려면 하루 전까지 채팅으

질문: 생일인 달에 할인이 있나요?
  0.348  points.md 3번  생일이 있는 달에는 2,000원 할인 쿠폰을 드려요.
  0.574  hours.md 3번  매달 첫째 월요일은 정기 휴무예요. 정기 휴무가 공휴일
  0.724  shipping.md 2번  평일 오후 2시 전에 결제한 주문은 그날 출고해요. 주

질문: 울릉도까지 배달되나요?
  0.625  shipping.md 3번  편의점 택배는 상품 금액과 상관없이 배송비가 2,000
  0.678  shipping.md 1번  상품 금액이 30,000원 이상이면 배송비가 무료예요.
  0.700  shipping.md 2번  평일 오후 2시 전에 결제한 주문은 그날 출고해요. 주
```

거리의 끝자리는 컴퓨터에 따라 조금 달라요. 송장 번호 질문의 거리 0.669는 유사도로 바꾸면 0.331이고, 3강에서 다른 컴퓨터로 받은 0.336과 비슷해요. 문단은 앞 30글자만 출력해서, 울릉도 질문의 1등에는 섬 지역이라는 말이 보이지 않아요. 파일을 열어 `shipping.md`의 셋째 문단을 읽어 보세요.

### 5. HNSW 인덱스 (18~21쪽)

[src/explain.py](./src/explain.py)는 인덱스를 만들고, 두 연산자로 찾을 때의 실행 계획을 출력해요. 실행 계획은 PostgreSQL이 어떤 방법으로 행을 찾을지 정한 순서이고, `EXPLAIN`으로 봐요.

```python
conn.execute(
    "CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops)"
)
# 18행은 모두 읽는 비용이 더 적어서, 연습할 때만 Seq Scan을 꺼요.
conn.execute("SET enable_seqscan = off")
```

`SET enable_seqscan = off`는 모든 행을 읽는 방법을 되도록 쓰지 않게 해요. 18행일 때도 인덱스를 쓰는 모습을 보려고 연습에서만 켜는 설정이에요.

```bash
uv run src/explain.py
```

```
== <=> 로 찾을 때 ==
Limit  (cost=76.14..76.84 rows=3 width=16)
  ->  Index Scan using chunks_embedding_idx on chunks  (cost=76.14..80.36 rows=18 width=16)
        Order By: (embedding <=> '[0.027607925,-0.09145564,-0.012877525,-0.0952574,-0.005472042,-0.0 …

== <-> 로 찾을 때 ==
Limit  (cost=1.46..1.47 rows=3 width=16)
  ->  Sort  (cost=1.46..1.50 rows=18 width=16)
        Sort Key: ((embedding <-> '[0.027607925,-0.09145564,-0.012877525,-0.0952574,-0.005472042,-0. …
        ->  Seq Scan on chunks  (cost=0.00..1.22 rows=18 width=16)
              Disabled: true
```

`<=>`로 찾으면 `Index Scan using chunks_embedding_idx`가 나와요. `<->`로 찾으면 쓸 수 있는 인덱스가 없어서, 꺼 둔 `Seq Scan`을 그대로 쓰고 `Disabled: true`라고 알려 줘요.

`SET` 줄을 지우고 다시 실행하기 전에, `<=>`의 계획이 어떻게 바뀔지 예상해 보세요. 18행을 모두 읽는 비용이 더 적어서 이번에는 `Seq Scan`이 나와요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `CREATE EXTENSION IF NOT EXISTS vector` | pgvector 켜기. 데이터베이스마다 한 번 |
| `embedding vector(1024)` | 숫자 1,024개로 된 벡터를 담는 열 |
| `a <=> b`, `a <-> b` | 코사인 거리, 직선 거리 |
| `ORDER BY embedding <=> %s LIMIT 3` | 가까운 행 3개 가져오기 |
| `register_vector(conn)`, `Vector(리스트)` | 이 연결에서 벡터 주고받기, 리스트를 벡터로 바꾸기 |
| `CREATE INDEX … USING hnsw (embedding vector_cosine_ops)` | 코사인 거리로 찾을 때 쓰는 HNSW 인덱스 만들기 |
| `EXPLAIN SELECT …` | 실행 계획 보기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ERROR:  type "vector" does not exist` | 확장을 켜지 않았어요 | `CREATE EXTENSION vector;`를 먼저 실행해요 |
| `ERROR:  extension "vector" is not available` | pgvector가 없는 `postgres:18` 이미지로 켰어요 | `pgvector/pgvector:pg18`로 컨테이너를 다시 만들어요 |
| `ERROR:  expected 3 dimensions, not 2` | 열의 차원과 벡터의 숫자 개수가 달라요 | 임베딩 모델의 벡터 길이로 테이블을 다시 만들어요 |
| `psycopg.errors.UndefinedFunction: operator does not exist: vector <=> double precision[]` | 파이썬 리스트를 그대로 넘겼어요 | `register_vector(conn)`을 실행하고 `Vector(리스트)`로 넘겨요 |
| `store.py`에서 `IndexError: list index out of range` | 매뉴얼을 찾지 못해서 조각이 0개예요 | `src`와 `data`를 `llm-shop` 안에 나란히 둬요 |
| ``error: Failed to spawn: `store.py` `` 아래에 `No such file or directory (os error 2)` | 명령에서 `src/`를 뺐거나 다른 폴더에 있어요 | `llm-shop` 폴더에서 `uv run src/store.py`를 실행해요 |
| `Bind for 0.0.0.0:5432 failed: port is already allocated` | 다른 컨테이너가 5432번을 쓰고 있어요 | 그 컨테이너를 `docker stop`으로 끄고, `docker rm vdb` 다음에 `docker run`을 다시 실행해요. 끌 수 없으면 `-p 5433:5432`로 켜고 `DSN`의 포트를 5433으로 바꿔요 |
| `docker exec … psql`에서 `connection to server on socket … failed` | 데이터베이스가 아직 준비 중이에요 | 몇 초 뒤에 다시 실행해요 |
| `psycopg.OperationalError: connection failed: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb`를 실행해요 |
| `EXPLAIN`에 `Seq Scan`만 나와요 | 행이 적거나, 인덱스와 다른 연산자로 찾았어요 | 행이 적으면 그대로 두고, 많으면 연산자와 `vector_…_ops`를 맞춰요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
uv run --with ollama --with "psycopg[binary]" --with pgvector tools/gen_responses.py
uv run --with ollama --with "psycopg[binary]" --with pgvector tools/gen_slides_extra.py   # 있는 파일은 건너뛰어요
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides pgvector-slides.html
node ../tools/export.js slides pgvector-slides.pdf
```

- 출력은 2027년 1월 2일에 GitHub Actions의 Linux 서버(CPU 4개)에서 pgvector 1.0.0(PostgreSQL 18.7), Ollama 0.40.25, `qwen3-embedding:0.6b`, Python 3.13으로 받았어요. Mac과 Windows에서는 실행해 보지 못했어요.
- `gen_responses.py`는 연습용 데이터베이스 `toydb`를 만들어 SQL 출력을 받고 지워요. `store.py`, `search.py`, `explain.py`는 `postgres` 데이터베이스의 `chunks` 테이블을 써요. `gen_slides_extra.py`는 그 테이블을 읽기만 해요.
- `pgvector/pgvector` 이미지는 공식 이미지가 아니라서 수업 규칙의 예외예요. `scope/145-152-rag.md`에 적어 뒀어요.
- "1만 개에 20분 가까이"는 9강에서 CPU 4개인 Linux로 잰 2.70초(23개)를 조각 수에 비례해 계산한 값이에요. 직접 재지 않았어요.
- 실무 방식의 `CREATE INDEX CONCURRENTLY`, `pg_dump`, `127.0.0.1` 포트는 문서로 확인했고 이 강의의 컨테이너에서 실행해 보지는 않았어요. 본문의 링크는 2027년 1월 3일에 확인했어요.
- 이 임베딩 모델의 문서는 질문 앞에 지시 문장을 붙이라고 권하지만, 이 과목에서는 2강부터 질문을 그대로 넣어요. IVFFlat 인덱스와 `halfvec`은 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: RAG 3강 · 문서 나누기](../147-chunking) · [커리큘럼](../README.md) · [다음: RAG 5강 · 찾은 조각으로 출처 달아 답하기 →](../149-rag-answer)

<!-- /curriculum:nav -->
