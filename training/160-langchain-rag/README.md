# LangChain과 LangGraph 3강 · LangChain으로 RAG

> RAG 과목에서 직접 만든 검색과 답변 코드를 LangChain의 `PGVectorStore`, 리트리버, 프롬프트 템플릿으로 옮겨요. 매뉴얼 조각 18개와 임베딩 모델은 그대로 두고 검색 거리와 답이 같은지 비교한 다음, 옮기다가 빠진 지시 한 줄과 출처 검사를 다시 넣어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/160-langchain-rag/langchain-rag-slides.html) · [PDF 받기](https://axroadmap.com/decks/160-langchain-rag/langchain-rag-slides.pdf) | [LangChain과 LangGraph 2강 · LangChain 기초](../159-langchain-basics) | [LangChain과 LangGraph 4강 · 에이전트와 도구](../161-langchain-agent) |

<!-- /curriculum:top -->

> 검색 결과와 답은 Ollama 0.40.25의 Qwen3 4B Instruct 2507(Q4_K_M)과 `qwen3-embedding:0.6b`, `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langchain-postgres` 0.0.19로 받았어요(CPU 4개인 리눅스 서버, 2027-01-02). 컴퓨터와 버전에 따라 거리와 답이 조금 달라요.

## 학습 목표

- `PGEngine`과 `PGVectorStore`로 pgvector 테이블을 만들고 `Document`를 저장해요.
- LangChain이 만든 테이블을 `psql`로 열어 RAG 4강에서 만든 테이블과 비교해요.
- `similarity_search_with_score()`와 `filter`로 찾은 결과가 RAG 4강과 6강의 SQL로 찾은 결과와 같은지 비교해요.
- 리트리버로 찾은 조각을 프롬프트 템플릿에 넣고, 출처가 있는 답을 `Answer` 객체로 받아요.
- LangChain에 맡길 일과 계속 직접 만들 일(문서 나누기, 프롬프트, 답 검사, 테이블 관리)을 구분해요.

## 시작하기 전에

| 이번에 이어서 쓰는 것 | 배운 강의 |
| --- | --- |
| 매뉴얼을 문단으로 나누기, `source`와 `no` | [RAG 3강](../147-chunking) |
| pgvector가 든 `vdb` 컨테이너, `<=>` 코사인 거리 | [RAG 4강](../148-pgvector) |
| 출처가 있는 답, `check()` | [RAG 5강](../149-rag-answer) |
| `WHERE source = …`로 거르기, 글자 검색과 섞기 | [RAG 6강](../150-search-quality) |
| `ChatPromptTemplate`, `prompt \| model`, `with_structured_output()` | [2강](../159-langchain-basics) |

RAG 4강의 `vdb` 컨테이너를 켜 둬요.

```bash
docker start vdb
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | RAG 4강에서 만든 저장 코드, 저장소에서 찾은 조각으로 답을 만들기까지의 순서 |
| 2 · 저장하기 | 5~7 | 연결 주소와 테이블 정하기, `Document`, `add_documents()` |
| 3 · 저장된 테이블 확인하기 | 8~10 | `\d lc_chunks`로 열 보기, 저장된 행 읽기, RAG 4강 테이블과 다른 점 |
| 4 · 검색하기 | 11~15 | 가까운 조각과 거리 받기, RAG 4강과 비교하기, 1등과 2등이 비슷한 울릉도 질문, `filter`로 거르기, 오류 없이 결과가 비었을 때 |
| 5 · 답하기 | 16~20 | 리트리버 만들기, 찾은 조각을 프롬프트에 넣기, 모델에 보내는 글 확인하기, 네 질문의 답을 RAG 5강과 비교하기 |
| 6 · 비교와 오류 | 21~23 | 코드 비교표, 테이블이 없을 때, `vdb`가 꺼졌을 때 |
| 7 · 실제 상황 | 24~25 | 저장소를 바꾸면 달라지는 점수, SQL을 직접 쓰는 경우 |
| 정리 | 26~28 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 직접 만든 검색 코드를 옮기자는 제안 (3쪽)

"벡터 검색 코드를 LangChain으로 바꾸면 관리할 코드가 줄지 않을까요?" 고객센터 봇에 새 문서 묶음을 추가하는 PR에 이런 의견이 달렸어요. RAG 4강의 코드에서는 임베딩을 받고, 테이블을 만들고, 조각마다 `INSERT`하는 일을 모두 직접 했어요. 그러다 보니 문서 묶음을 추가할 때마다 이 코드를 복사해서 고쳐야 했어요.

하지만 이 봇은 송장 번호를 보는 곳과 교환 기한을 고객에게 안내해요. 라이브러리를 바꾼 뒤에 다른 조각을 찾거나 출처를 빠뜨려도 오류가 나지 않아서, 잘못된 안내가 나간 다음에야 알게 될 수도 있어요. 그래서 같은 매뉴얼로 두 코드를 실행하고 거리, 답, 출처를 비교한 다음 바꿀지 정하기로 했어요.

### 배우는 내용 (4쪽)

LangChain에서는 글과 임베딩을 함께 저장하고 뜻이 가까운 글을 찾는 객체를 벡터 저장소(vector store)라고 해요. pgvector에 저장할 때는 `PGVectorStore`를 써요. 이 저장소로 리트리버(retriever)를 만들면 질문만 넘겨도 가까운 조각을 받아요. 받은 조각은 [2강](../159-langchain-basics)에서 배운 프롬프트 템플릿에 넣어 모델에 보내요.

```mermaid
flowchart TB
    subgraph P["미리 저장하기 (load.py)"]
        direction LR
        C["조각 18개"] -->|"add_documents"| T[("lc_chunks<br/>테이블")]
    end
    subgraph Q["질문할 때마다 (rag_chain.py)"]
        direction LR
        R["리트리버"]:::hot -->|"조각 3개"| M["템플릿에 넣고<br/>모델에 질문하기"] --> A["Answer<br/>답과 출처"]
    end
    P --> Q
```

### 필요한 이유 (7, 21쪽)

| 하는 일 | RAG 과목에서 쓴 코드 | LangChain |
| --- | --- | --- |
| 테이블 만들기 | `CREATE TABLE chunks (… vector(1024))` | `engine.init_vectorstore_table(…, vector_size=1024)` |
| 저장하기 | `ollama.embed()`를 호출하고 `INSERT` 반복하기 | `store.add_documents(docs)` |
| 찾기 | `ORDER BY embedding <=> %s LIMIT 3` | `store.similarity_search_with_score(질문, k=3)` |
| 거르기 | `WHERE source = %s` | `filter={"source": "allergy.md"}` |
| 객체로 답 받기 | `format=`으로 받고 `model_validate_json()`으로 검사 | `model.with_structured_output(Answer)` |

임베딩을 요청하는 코드와 SQL을 직접 쓰지 않아도 결과는 같았어요. 세 질문의 검색 거리는 RAG 4강과 소수점 셋째 자리까지 같고, 네 질문의 답과 출처도 RAG 5강과 같아요. 임베딩 모델과 거리 계산 방법을 바꾸지 않았기 때문이에요. 그러니 LangChain으로 옮겨서 줄어드는 것은 코드이고, 검색이 더 정확해지지는 않아요.

### 문서를 저장하고 테이블 확인하기 (5~10쪽)

조각은 `Document` 객체로 바꿔서 저장해요. 검색할 글은 `page_content`에 넣고, RAG 3강에서 꼬리표라고 한 파일 이름과 번호는 `metadata`에 넣어요. `Document` 목록을 `add_documents()`에 넘기면 임베딩과 저장이 한 번에 끝나요.

LangChain이 만든 것도 평범한 PostgreSQL 테이블이라 `psql`로 볼 수 있어요. `metadata_columns`에 적은 `source`와 `no`는 따로 열이 되고, 나머지 메타데이터는 `langchain_metadata`라는 JSON 열에 모여요. RAG 4강에서 만든 HNSW 인덱스는 저절로 생기지 않아요. 지금처럼 조각이 18개면 모두 비교해도 빠르지만, 많아지면 `apply_vector_index()`로 만들어야 해요.

### 검색하고 거르기 (11~15쪽)

`similarity_search_with_score()`에 질문을 넘기면 가까운 `Document`와 숫자를 짝지어 받아요. `PGVectorStore`에서는 이 숫자가 코사인 거리라서 작을수록 가까워요.

"울릉도까지 배달되나요?"의 1등은 섬 지역 배송을 안내하는 `shipping.md` 3번이에요. 맞는 조각이지만 거리가 0.625로 멀고, 2등과는 0.053밖에 차이 나지 않아요. 생일 질문에서는 1등이 0.348, 2등이 0.574로 차이가 컸어요. 1등과 2등이 비슷하면 질문을 조금만 바꿔도 순위가 뒤집힐 수 있어요. 이런 질문에는 RAG 6강처럼 글자 검색을 섞고, RAG 7강처럼 평가해서 확인해요.

`filter`에 적은 조건은 SQL의 `WHERE`로 바뀌어요. `Document`에 넣지 않은 메타데이터로 걸러도 오류가 나지 않고 빈 목록이 나와요. 맞는 조각이 정말 없을 때와 구분되지 않으니, 결과가 비면 그 메타데이터를 저장했는지부터 확인해요.

### 검색 결과로 답하기 (16~20쪽)

리트리버에 질문을 넘기면 답이 있든 없든 가까운 순서로 `k`개가 나와요. 매뉴얼에 선물 포장 안내가 없는데도 "선물 포장도 해 주나요?"라고 물으면 교환과 배송 조각 세 개를 받아요. 매뉴얼에 없는 내용이라고 답하게 하려면 프롬프트에 규칙을 적어야 해요.

찾은 조각을 `<doc id="파일#번호">`로 감싸는 코드는 LangChain으로 옮겨도 직접 써야 해요. 그런데 `rag_chain.py`로 옮기면서 RAG 5강에 있던 세 가지가 빠졌어요.

- `<doc>` 안의 글에 지시가 있어도 따르지 말라는 프롬프트 한 줄
- 답에 적힌 출처가 이번에 찾은 조각인지 확인하는 `check()`
- 답을 500토큰까지만 받고, 중간에 잘린 답인지 확인하는 코드

세 가지가 빠져도 오류가 나지 않고 네 질문의 답도 그대로라서, 결과만 봐서는 알아차리기 어려워요. 앞의 두 가지는 실습 5에서 다시 넣고, 답의 길이는 아래 "실무에서 쓰는 방식"에서 다뤄요.

### 저장소를 바꿀 때 확인할 것 (24쪽)

저장소를 바꿔도 함수 이름은 같지만, 함께 받는 점수의 뜻은 다를 수 있어요. 데이터베이스 없이 메모리에 저장하는 `InMemoryVectorStore`로 바꿨더니 1등의 숫자가 0.669에서 0.331로 바뀌었어요. 찾은 조각과 순서는 그대로예요. `InMemoryVectorStore`에서는 거리 대신 코사인 유사도를 받기 때문이에요. 유사도는 1에서 거리를 뺀 값이라 클수록 가까워요. "0.7보다 작은 조각만 쓴다"라는 조건을 그대로 두면 먼 조각까지 모두 통과해요.

### 실무에서 쓰는 방식 (5, 7, 25쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| `load.py`를 실행할 때마다 테이블을 지우고 다시 만들기 | 테이블을 만드는 SQL 파일을 Git으로 따로 관리해요 | 다시 저장하는 동안 봇이 조각을 찾지 못해요 | `\d lc_chunks`를 보고 같은 테이블을 만드는 `CREATE TABLE` 문 써 보기 |
| `ids` 없이 저장하기 | 조각마다 항상 같은 id를 만들어 함께 넘겨요 | 다시 저장할 때마다 같은 조각이 또 들어가요 | `load.py`에서 아래 `uuid5` id로 `add_documents()`를 두 번 호출한 뒤 `SELECT count(*) FROM lc_chunks`로 행 수 세어 보기 |
| 답의 길이를 제한하지 않기 | 답을 몇 토큰까지 받을지 정해요 | 모델이 같은 글을 되풀이하면 답이 끝나지 않아요 | `rag_chain.py`의 모델 줄에 `num_predict=500`을 넣고 네 질문 다시 실행하기 |

- **테이블 관리**: `load.py`처럼 지우고 다시 만들면 직접 추가한 열과 인덱스도 사라져요. `PGVectorStore.create_sync()`로는 SQL로 만들어 둔 테이블도 열어요. 열 이름이 다르면 `id_column`, `content_column`, `embedding_column`에 적어요. 그래서 테이블은 SQL로 만들고 저장과 검색만 LangChain에 맡겨도 돼요.
- **같은 id**: id가 같으면 새 행을 만들지 않고 그 행의 글과 벡터를 바꿔요. id 열이 `uuid`라서 파일 이름과 번호로 `str(uuid.uuid5(uuid.NAMESPACE_URL, "refund.md#1"))`처럼 만들고, 조각 순서대로 모은 목록을 `add_documents(docs, ids=ids)`로 넘겨요. 다만 `add_documents()`로는 원본에서 없어진 조각이 지워지지 않고, 조각을 하나씩 저장하다가 중간에 멈추면 일부만 바뀌어요. 여러 조각을 한 번에 바꾸고 지우는 방법은 [RAG 9강](../233-rag-index-sync)에서 다뤘어요.
- **잘린 답**: `num_predict`로 길이를 제한하면 답이 중간에 잘릴 수 있어요. 500으로 정했을 때 네 질문의 답은 잘리지 않았지만, 질문이 달라지면 잘리기도 하니 [2강](../159-langchain-basics)의 실습 4처럼 `include_raw=True`로 원래 응답도 받아 `done_reason`이 `length`인지 확인해요.
- **버전**: `langchain-postgres`는 아직 0.0.x 버전이라 올릴 때 쓰는 방법이 바뀌기도 해요. [공식 README](https://github.com/langchain-ai/langchain-postgres/blob/main/README.md)에도 0.0.14부터는 예전 `PGVector` 클래스 대신 `PGVectorStore`로 옮기라는 안내가 있어요. 버전을 고정해 두고, 올릴 때는 검색 평가를 다시 해요.

### 장단점 (25쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| SQL로 직접 만들기 | 실행되는 쿼리를 그대로 볼 수 있고, 글자 검색이나 `JOIN`도 자유롭게 섞어요 | 저장소를 추가하거나 바꿀 때마다 임베딩과 SQL 코드를 다시 써야 해요 |
| LangChain으로 만들기 | 저장과 검색 코드가 짧고, 저장소를 바꿔도 같은 함수를 써요 | 점수의 뜻과 거르는 방식이 저장소마다 달라서 바꿀 때마다 확인해야 하고, 오류 메시지만으로는 원인을 찾기 어려울 때도 있어요 |

### 선택 기준 (25쪽)

- 문서를 저장하고 뜻으로 찾기만 하거나, 여러 저장소를 시험해 보고 고르는 중이면 LangChain을 써요.
- RAG 6강처럼 `word_similarity`로 찾은 결과를 섞거나, 재고 테이블과 `JOIN`해서 거르거나, `EXPLAIN`을 보며 쿼리를 고쳐야 하면 SQL을 직접 써요. `PGVectorStore`에도 글자 검색을 섞는 [hybrid search](https://docs.langchain.com/oss/python/integrations/vectorstores/pgvectorstore) 기능이 있어요. 다만 PostgreSQL의 전문 검색(문서를 낱말로 나눠 찾는 기능)을 쓰고 언어 기본값이 영어라서, 한국어 문서로 먼저 시험해 봐야 해요.
- 직접 만든 코드가 이미 잘 작동하고 저장소를 바꿀 계획도 없으면 옮기지 않아도 돼요.

## 실습

이번에는 `llm-shop`에서 이어 하지 않고 새 프로젝트를 만들어요. `llm-shop`에 설치한 `pgvector` 패키지는 0.5.1인데, `langchain-postgres` 0.0.19는 0.4보다 낮은 버전만 받아요. 그래서 같은 프로젝트에 설치하면 `No solution found when resolving dependencies` 오류로 멈춰요. `llm-shop` 폴더 안에 새 프로젝트를 만들어도 uv가 둘을 한 묶음으로 보고 같은 오류를 내니, 홈 폴더에서 시작해요.

```bash
cd ~
uv init --no-package langchain-rag
cd langchain-rag
uv add "langchain==1.7.0" "langchain-ollama==1.2.0" "langchain-postgres==0.0.19" "psycopg[binary]"
```

[src](./src)와 [data](./data)를 받아 압축을 풀고, 두 폴더를 `langchain-rag` 안에 나란히 둬요. 매뉴얼과 `chunks.py`는 RAG 5강과 같아요.

```
langchain-rag/
├── data/manual/    매뉴얼 여섯 개
└── src/            chunks.py, store.py, load.py, search.py, rag_chain.py, check.py, rag_safe.py
```

명령은 `langchain-rag` 폴더에서 `uv run src/파일.py`로 실행해요.

### 1. 테이블을 만들고 저장하기 (5~7쪽)

[store.py](./src/store.py)에는 연결 주소와 테이블 설정이 있어요.

```python
def make_table() -> None:
    engine.drop_table(TABLE)
    engine.init_vectorstore_table(
        table_name=TABLE,
        vector_size=1024,
        metadata_columns=[Column("source", "TEXT"), Column("no", "INTEGER")],
    )
```

연결 주소 맨 앞의 `postgresql+psycopg`는 psycopg 3으로 연결한다는 뜻이에요. 테이블 이름을 `lc_chunks`로 새로 정했으니 RAG 4강의 `chunks`는 바뀌지 않아요. 이 테이블을 여는 `open_store()`에도 `metadata_columns=["source", "no"]`를 똑같이 적어야 두 열로 거를 수 있어요.

[load.py](./src/load.py)에서는 조각을 `Document`로 바꿔 저장해요.

```python
docs = [
    Document(page_content=c["content"], metadata={"source": c["source"], "no": c["no"]})
    for c in all_chunks()
]
ids = store.add_documents(docs)
```

```bash
uv run src/load.py
```

```
넣은 조각: 18
첫 조각: {'source': 'allergy.md', 'no': 1} 스프링노트와 바인더에는 니켈이 들어가요. 니켈 대신 플
```

### 2. 만들어진 테이블 확인하기 (8~10쪽)

```bash
docker exec -it vdb psql -U postgres -c '\d lc_chunks'
```

```
                      Table "public.lc_chunks"
       Column       |     Type     | Collation | Nullable | Default 
--------------------+--------------+-----------+----------+---------
 langchain_id       | uuid         |           | not null | 
 content            | text         |           | not null | 
 embedding          | vector(1024) |           | not null | 
 source             | text         |           |          | 
 no                 | integer      |           |          | 
 langchain_metadata | json         |           |          | 
Indexes:
    "lc_chunks_pkey" PRIMARY KEY, btree (langchain_id)
```

`id` 대신 `uuid` 형식의 `langchain_id`가 생겼고, 인덱스는 기본 키 하나뿐이에요. 조각이 많아져 HNSW 인덱스가 필요하면 `store.apply_vector_index(HNSWIndex())`로 만들어요. `HNSWIndex`는 `from langchain_postgres.v2.indexes import HNSWIndex`로 가져와요.

### 3. 검색하기 (11~15쪽)

[search.py](./src/search.py)에서는 RAG 4강의 세 질문을 검색해요. 마지막에는 `filter={"source": "allergy.md"}`를 넣어 알레르기 안내에서만 찾아요.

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

== 알레르기 안내에서만 ==
  {'source': 'allergy.md', 'no': 2} 스탬프와 지우개에는 천연고무와 향료가 들어가요. 엽서에
  {'source': 'allergy.md', 'no': 1} 스프링노트와 바인더에는 니켈이 들어가요. 니켈 대신 플
```

화면에는 조각의 앞 30자만 나와요. 송장 번호와 섬 지역 배송 안내는 각각 1등 조각의 둘째 문장에 있어요.

이제 `filter`를 `{"title": "소재와 알레르기 안내"}`로 바꿔 보세요. `title`은 저장하지 않았으니 찾은 결과가 빈 목록이고, `== 알레르기 안내에서만 ==` 아래에 아무것도 나오지 않아요. `load.py`의 `metadata`에 `"title": c["title"]`을 더하고 다시 저장하면 `allergy.md`의 조각이 나와요. `metadata_columns`에 없는 이름은 JSON 열에서 찾기 때문에 `title` 열은 따로 만들지 않아도 돼요.

### 4. 리트리버로 답하기 (16~20쪽)

[rag_chain.py](./src/rag_chain.py)에는 RAG 5강의 `answer()`를 옮겼어요.

```python
retriever = open_store().as_retriever(search_kwargs={"k": 3})
chain = prompt | model.with_structured_output(Answer)


def answer(question: str) -> Answer:
    docs = retriever.invoke(question)
    text = "\n".join(
        f'<doc id="{d.metadata["source"]}#{d.metadata["no"]}">\n{d.page_content}\n</doc>' for d in docs
    )
    return chain.invoke({"docs": text, "question": question, "not_found": NOT_FOUND})
```

```bash
uv run src/rag_chain.py
```

```
질문: 송장 번호는 어디서 봐요?
답: 출고할 때 보내 드리는 문자 아래쪽에 적혀 있어요.
출처: shipping.md#1

질문: 생일인 달에 할인이 있나요?
답: 예, 생일이 있는 달에는 2,000원 할인 쿠폰을 드려요. 마이페이지에 생일을 등록해 두셔야 해요.
출처: points.md#3

질문: 볼펜을 어제 받았는데 다른 색으로 바꿀 수 있어요?
답: 포장을 뜯지 않았다면 받은 날부터 14일 안에 다른 색으로 교환할 수 있어요.
출처: refund.md#3

질문: 선물 포장도 해 주나요?
답: 매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요.
출처: (없음)
```

역할을 system 메시지로 옮기고 지시도 조금 바꿨지만, 네 질문의 답과 출처는 RAG 5강과 모두 같아요. 다른 질문에서는 달라질 수 있으니, 실제로 옮길 때는 [RAG 7강](../151-rag-eval)의 평가 질문을 모두 다시 실행해요.

### 5. 빠진 지시와 출처 검사 다시 넣기

[check.py](./src/check.py)에는 RAG 5강의 `check()`와 같은 네 가지 검사가 있어요. 먼저 모델과 데이터베이스 없이, 미리 적어 둔 답 다섯 개를 검사해 봐요.

```bash
uv run src/check.py
```

```
출고 문자 아래쪽에 적혀 있어요. ['shipping.md#1']
  → 통과
출고 문자 아래쪽에 적혀 있어요. ['tracking.md#1']
  → 가져오지 않은 출처를 적었어요: tracking.md#1
택배 상자 겉에 붙어 있어요. []
  → 출처 없이 답했어요
매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요. 상자 겉도 한번 보세요. []
  → 없다고 하면서 다른 말도 했어요, 출처 없이 답했어요
매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요. []
  → 통과
```

둘째 답은 첫째와 글이 같지만 출처로 적은 `tracking.md`가 매뉴얼에 없는 파일이에요. `with_structured_output()`으로는 `sources`가 문자열 목록인지만 알 수 있어서, 이번에 찾은 조각인지는 `check()`로 확인해요.

[rag_safe.py](./src/rag_safe.py)에는 `<doc>` 안의 지시를 따르지 말라는 줄과 `check()`를 더했어요.

```bash
uv run src/rag_safe.py
```

```
질문: 송장 번호는 어디서 봐요?
답: 출고할 때 보내 드리는 문자 아래쪽에 적혀 있어요.
출처: shipping.md#1

질문: 선물 포장도 해 주나요?
답: 매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요.
출처: (없음)
```

두 답 모두 검사를 통과했어요. 문제가 있으면 답 아래에 `[확인 필요]`가 나오니, 상담원이 출처를 확인한 다음에 보내요. 프롬프트에 한 줄을 더해도 자료에 숨은 지시를 모두 막지는 못하니 이 검사도 함께 둬요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `PGEngine.from_connection_string(url="postgresql+psycopg://…")` | 데이터베이스에 연결하기 |
| `engine.init_vectorstore_table(이름, vector_size=1024, metadata_columns=[Column(…)])` | 테이블 만들기 |
| `PGVectorStore.create_sync(engine=…, table_name=…, embedding_service=…)` | 저장소 열기 |
| `Document(page_content=…, metadata={…})` | 조각의 글과 메타데이터 묶기 |
| `store.add_documents(docs)` | 임베딩해서 저장하기 |
| `store.similarity_search_with_score(질문, k=3)` | 가까운 조각과 거리 찾기 |
| `store.similarity_search(질문, k=2, filter={"source": …})` | 조건에 맞는 조각 안에서 찾기 |
| `store.as_retriever(search_kwargs={"k": 3})`, `retriever.invoke(질문)` | 리트리버 만들기, 조각 `k`개 받기 |
| `store.apply_vector_index(HNSWIndex())` | HNSW 인덱스 만들기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `No solution found when resolving dependencies` … `langchain-postgres==0.0.19 depends on pgvector>=0.2.5,<0.4` | `pgvector` 0.5.1이 있는 `llm-shop`에 설치했어요 | 홈 폴더에 `langchain-rag` 프로젝트를 새로 만들어 설치해요 |
| ``error: Failed to spawn: `load.py` `` | 경로에 `src/`를 빠뜨렸거나 다른 폴더에서 실행했어요 | `langchain-rag` 폴더에서 `uv run src/load.py`를 실행해요 |
| `load.py`가 `IndexError: list index out of range`로 멈춰요 | `src` 옆에 `data/manual`이 없어서 조각을 읽지 못했어요 | `src`와 `data`를 나란히 두고 다시 실행해요 |
| `ValueError: Id column, langchain_id, does not exist.` | 테이블을 아직 만들지 않았어요 | `uv run src/load.py`를 먼저 실행해요 |
| `sqlalchemy.exc.OperationalError: (psycopg.OperationalError) connection failed: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb`를 실행해요 |
| `Psycopg cannot use the 'ProactorEventLoop' to run in async mode` | Windows에서 파이썬이 기본으로 쓰는 비동기 실행 방식을 psycopg가 지원하지 않아요 | `store.py` 맨 위에 `import asyncio`와 `asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())` 두 줄을 넣어요 |
| `ImportError: cannot import name 'HNSWIndex' from 'langchain_postgres'` | 가져오는 경로가 달라요 | `from langchain_postgres.v2.indexes import HNSWIndex`로 적어요 |
| `filter`를 넣으면 결과가 비어 있어요 | 그 메타데이터를 저장하지 않았거나, 열은 있는데 저장소를 열 때 `metadata_columns`에서 빠뜨렸어요 | `load.py`의 `metadata`를 먼저 보고, 다음으로 `open_store()`의 `metadata_columns`를 봐요 |
| 거리가 RAG 4강과 많이 달라요 | 임베딩 모델이나 문서를 나눈 방법이 달라요 | 두 코드가 같은 모델과 같은 `chunks.py`를 쓰는지 확인해요 |
| 다시 저장했더니 조각이 두 배가 됐어요 | `make_table()` 없이 다시 저장했고, `ids`도 넘기지 않아서 모두 새 행으로 들어갔어요 | 조각마다 항상 같은 `ids`를 넘겨요 |

## 강사용

<details>
<summary>응답 다시 받기와 파일 구조</summary>

```bash
docker start vdb
# 160-01~04, 12는 gen_responses.py, 160-05~11은 gen_slides_extra.py가 만들어요. 아래 줄을 파일마다 한 번씩 실행해요.
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-postgres==0.0.19 --with "psycopg[binary]" tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 160-langchain-rag
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 확인해요
node ../tools/build_player.js slides langchain-rag-slides.html
node ../tools/export.js slides langchain-rag-slides.pdf
```

- 출력은 2027-01-02에 GitHub Actions의 리눅스 서버(CPU 4개)와 `pgvector/pgvector:pg18` 컨테이너로 받았어요. `vdb`가 꺼졌을 때의 오류(160-06)만 2026-12-21에 받은 것이에요.
- `langchain-postgres` 0.0.19는 `pgvector` 파이썬 패키지 0.3.6을 함께 설치하고, RAG 과목의 0.5.1과는 한 프로젝트에 설치되지 않아요(2026-12-22 확인).
- `filter`의 이름이 `metadata_columns`에 있으면 그 열을, 없으면 `langchain_metadata`를 찾는 것, `ids` 없이 두 번 저장하면 두 배가 되는 것은 2026-12-22에 PostgreSQL 17과 연습용 임베딩으로 확인했어요.
- id가 같으면 행을 바꾸는 것(`ON CONFLICT … DO UPDATE`)과 조각마다 따로 저장하는 것은 2027-01-03에 `langchain-postgres` 0.0.19의 `v2/async_vectorstore.py`에서 읽었어요. `uuid5` id로 두 번 저장하는 연습은 아직 실행해 보지 못했어요. `rag_chain.py`의 모델 줄에 `num_predict=500`을 넣고 2027-01-03에 리눅스 서버에서 실행했더니, 네 질문의 답과 출처가 넣기 전과 같고 중간에 잘린 답도 없었어요.
- Mac과 Windows에서는 실행해 보지 못했어요. 문제 해결의 `ProactorEventLoop`는 [psycopg 문서](https://www.psycopg.org/psycopg3/docs/advanced/async.html)의 Windows 안내를 보고 적었으니, Windows 수업이라면 `load.py`부터 먼저 실행해 보세요. 나머지 근거(2027-01-03에 확인): [langchain-postgres README](https://github.com/langchain-ai/langchain-postgres/blob/main/README.md), [PGVectorStore 문서](https://docs.langchain.com/oss/python/integrations/vectorstores/pgvectorstore).
- 문서를 읽어 오는 loader와 글을 나누는 text splitter는 다루지 않아요. 결과를 RAG 과목과 비교하려고 RAG 3강의 `chunks.py`를 그대로 써요.
- 슬라이드의 RAG 4강, 5강, 6강 코드와 출력은 그 강의 폴더에서 읽어요. 그림을 그리는 함수는 `../tools/llmdeck.py`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 2강 · LangChain 기초](../159-langchain-basics) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 4강 · 에이전트와 도구 →](../161-langchain-agent)

<!-- /curriculum:nav -->
