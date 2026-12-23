# LangChain과 LangGraph 3강 · LangChain으로 RAG

> RAG 과목에서 직접 짠 일을 LangChain 부품으로 다시 해요. 같은 매뉴얼 조각 18개를 같은 `vdb` 컨테이너에 넣되, 표 만들기와 임베딩과 `INSERT`는 `PGVectorStore`가, 찾기는 리트리버가, 답과 출처는 2강의 프롬프트 틀과 구조화 출력이 맡아요. 결과는 RAG 4강의 거리, 5강의 답과 같게 나와요. 그래서 이 강의는 "새로 배우기"보다 "직접 짠 것과 나란히 놓고 무엇을 대신해 주는지 보기"예요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/160-langchain-rag/langchain-rag-slides.html) · [PDF 받기](https://axroadmap.com/decks/160-langchain-rag/langchain-rag-slides.pdf) | [LangChain과 LangGraph 2강 · LangChain 기초](../159-langchain-basics) | [LangChain과 LangGraph 4강 · 에이전트와 도구](../161-langchain-agent) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), 임베딩 모델 `qwen3-embedding:0.6b`, `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langchain-postgres` 0.0.19로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- `PGEngine`과 `PGVectorStore`로 pgvector 표를 만들고 `Document`를 넣어요.
- 만든 표를 `psql`로 열어 RAG 4강에서 손으로 만든 표와 비교해요.
- `similarity_search_with_score()`와 `filter`로 찾고, RAG 4강·6강의 SQL과 같은 일임을 확인해요.
- `as_retriever()`로 찾기를 부품으로 만들고, 프롬프트 틀과 구조화 출력에 이어 출처 달린 답을 받아요.
- 부품이 대신해 주는 것과 여전히 내가 정해야 하는 것(조각 나누기, 프롬프트, 검사)을 나눠 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 매뉴얼 조각 나누기, `source`와 `no` 꼬리표 | RAG 3강 |
| pgvector `vdb` 컨테이너, `<=>` 코사인 거리 | RAG 4강 |
| 출처 달린 답, "없음" 규칙 | RAG 5강 |
| `WHERE source = …`로 거르기 | RAG 6강 |
| `ChatPromptTemplate`, `prompt \| model`, `with_structured_output` | 2강 |

RAG 4강의 `vdb` 컨테이너가 꺼져 있으면 켜요.

```bash
docker start vdb
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | RAG 4강 코드 다시 보기, 부품 세 개(저장소, 리트리버, 체인) |
| 2 · 넣기 | 5~7 | `store.py`의 연결과 표 만들기, `Document`, `add_documents` |
| 3 · 표 열어 보기 | 8~10 | `\d lc_chunks`, `SELECT`로 읽은 줄, RAG 4강 표와 비교 |
| 4 · 찾기 | 11~15 | `similarity_search_with_score`, RAG 4강과 같은 거리, 애기 질문, `filter`와 `WHERE`, `Document`에 넣지 않은 꼬리표로 거르기 |
| 5 · 답하기 | 16~20 | `as_retriever`, 자료 칸 만들기, 모델이 받는 글, 네 질문의 답, 해요체 이탈 |
| 6 · 비교와 오류 | 21~23 | RAG 과목 코드와 나란히, 표 없음, `vdb` 꺼짐 |
| 7 · 실제 상황 | 24~25 | 저장소 바꿔 끼우기(`InMemoryVectorStore`), 손으로 짠 SQL이 나은 때 |
| 정리 | 26~28 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| RAG 과목 (직접) | LangChain |
| --- | --- |
| `CREATE TABLE chunks (… embedding vector(1024))` | `engine.init_vectorstore_table(…, vector_size=1024)` |
| `ollama.embed()` 뒤 `INSERT` | `store.add_documents(docs)` |
| `ORDER BY embedding <=> %s LIMIT 3` | `store.similarity_search_with_score(질문, k=3)` |
| `WHERE source = %s` | `filter={"source": "allergy.md"}` |
| `search()` 함수 | `store.as_retriever(search_kwargs={"k": 3})` |
| `format=Answer.model_json_schema()` 뒤 검사 | `prompt \| model.with_structured_output(Answer)` |

- **저장소(vector store)**: 조각을 임베딩과 함께 넣고 뜻으로 찾는 부품이에요. `PGVectorStore`는 pgvector용이고, 다른 벡터 DB용 저장소로 바꿔도 `add_documents`, `similarity_search` 이름은 같아요.
- **`Document`**: 조각 글자(`page_content`)와 꼬리표(`metadata`)를 묶은 객체예요. RAG 3강의 딕셔너리와 같은 정보예요.
- **리트리버(retriever)**: "질문을 넣으면 조각 목록이 나온다"는 모양만 약속한 부품이에요. 저장소가 바뀌어도 체인 쪽 코드는 그대로예요.

## 실습

이 강의는 `llm-cafe`에 이어 하지 않고 프로젝트를 새로 만들어요. RAG 과목에서 `llm-cafe`에 넣은 `pgvector`는 0.5.1인데, `langchain-postgres` 0.0.19는 0.4보다 낮은 판만 받아요. `llm-cafe`에서 설치하면 `No solution found when resolving dependencies` 오류로 멈춰요. `llm-cafe` 안에서 `uv init`을 해도 두 프로젝트가 묶여서 같은 오류가 나니, 홈 폴더로 나온 뒤 만들어요.

```bash
cd ~
uv init --no-package langchain-rag
cd langchain-rag
uv add "langchain==1.7.0" "langchain-ollama==1.2.0" "langchain-postgres==0.0.19" "psycopg[binary]"
```

파일은 RAG 과목과 같은 모양으로 둬요. 이 강의 폴더의 [src](./src)와 [data](./data)를 받아 풀면 `src`와 `data` 폴더가 나와요. 두 폴더를 통째로 `langchain-rag` 안에 나란히 넣어요. `data/manual`과 `src/chunks.py`는 RAG 5강과 같아요.

```
langchain-rag/
├── data/
│   └── manual/        매뉴얼 여섯 개
└── src/
    ├── chunks.py      매뉴얼을 조각으로 나눠요
    ├── store.py       연결, 표 만들기, 저장소 열기
    ├── load.py        조각 넣기 (실습 1)
    ├── search.py      찾기 (실습 3)
    ├── rag_chain.py   리트리버로 답하기 (실습 4)
    ├── check.py       답과 출처 검사 (실습 5)
    └── rag_safe.py    지시 줄과 검사를 더한 답하기 (실습 5)
```

명령은 `src` 안으로 들어가지 않고 `langchain-rag` 폴더에서 `uv run src/파일.py`로 쳐요. `chunks.py`가 `src`의 한 칸 위에서 `data/manual`을 찾아서, 파이썬 파일만 꺼내 놓으면 매뉴얼을 못 찾아요.

### 1. 표 만들고 넣기

[src/store.py](./src/store.py)는 연결, 표 만들기, 저장소 열기를 모아 둔 파일이에요.

```python
CONN = "postgresql+psycopg://postgres:cafe1234@localhost:5432/postgres"
TABLE = "lc_chunks"

engine = PGEngine.from_connection_string(url=CONN)
embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b")


def make_table() -> None:
    engine.drop_table(TABLE)
    engine.init_vectorstore_table(
        table_name=TABLE,
        vector_size=1024,
        metadata_columns=[Column("source", "TEXT"), Column("no", "INTEGER")],
    )


def open_store() -> PGVectorStore:
    return PGVectorStore.create_sync(
        engine=engine, table_name=TABLE, embedding_service=embeddings, metadata_columns=["source", "no"]
    )
```

- 연결 주소 앞의 `postgresql+psycopg`는 "psycopg 3으로 연결한다"는 뜻이에요. 주소, 비밀번호, 포트는 RAG 4강과 같아요.
- RAG 4강의 `chunks` 표는 건드리지 않게 새 이름 `lc_chunks`를 써요.
- `metadata_columns`에 적은 꼬리표는 따로 칸이 돼요. SQL에서 6강처럼 `WHERE source = …`로 바로 쓸 수 있어요. 적지 않은 꼬리표는 `langchain_metadata`라는 JSON 칸에 모여요.

[src/load.py](./src/load.py)는 조각을 `Document`로 바꿔 넣어요.

```python
docs = [
    Document(page_content=c["content"], metadata={"source": c["source"], "no": c["no"]})
    for c in all_chunks()
]
ids = store.add_documents(docs)  # 임베딩 만들기와 INSERT를 한 번에 해요.
```

```bash
uv run src/load.py
```

```
넣은 조각: 18
첫 조각: {'source': 'allergy.md', 'no': 1} 라떼와 바닐라 라떼에는 우유가 들어가요. 우유 대신 귀
```

RAG 4강에서 임베딩을 받고 `INSERT`를 반복하던 부분이 `add_documents()` 한 줄이 됐어요.

### 2. 만든 표 열어 보기

부품이 무엇을 만들었는지 `psql`로 확인해요.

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

- 칸 구성은 RAG 4강과 거의 같아요. `id` 대신 `langchain_id`(uuid), 꼬리표 칸 밖의 꼬리표를 담는 `langchain_metadata`가 더 있어요.
- 인덱스는 기본 키 하나뿐이에요. RAG 4강에서 직접 만든 HNSW 인덱스는 없어요. 조각 18개는 인덱스 없이도 빠르지만, 조각이 수만 개가 되면 아래처럼 만들어요. `HNSWIndex`는 `langchain_postgres`가 아니라 그 안의 `v2.indexes`에서 가져와요.

```python
from langchain_postgres.v2.indexes import HNSWIndex

store.apply_vector_index(HNSWIndex())
```

### 3. 찾기

[src/search.py](./src/search.py)는 RAG 4강의 세 질문을 그대로 물어요.

```python
for doc, distance in store.similarity_search_with_score(question, k=3):
    print(f"  {distance:.3f}  {doc.metadata['source']} {doc.metadata['no']}번  {doc.page_content[:30]}")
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

== 알레르기 안내에서만 ==
  {'source': 'allergy.md', 'no': 2} 치즈 케이크와 스콘에는 밀과 달걀이 들어가요. 아몬드 
  {'source': 'allergy.md', 'no': 3} 레몬 에이드와 아메리카노에는 주요 알레르기 재료가 들어
```

- 거리 숫자가 RAG 4강과 같아요(와이파이 0.510, 생일 0.366). 같은 임베딩 모델과 같은 `<=>` 코사인 거리를 쓰니까요. 부품은 SQL을 대신 써 줄 뿐 찾는 방법은 바꾸지 않아요.
- "애기" 질문은 4강처럼 1등은 맞지만 세 거리가 거의 붙어 있어요. 2등과 3등은 상관없는 조각이에요. 부품을 바꿔도 찾기의 약점은 그대로라서, RAG 6강의 섞기와 다시 고르기가 여전히 필요해요.
- `filter={"source": "allergy.md"}`는 6강의 `WHERE source = 'allergy.md'`와 같은 일이에요.
- `Document`에 넣지 않은 꼬리표로 거르면 오류 없이 빈 목록이 와요. `load.py`는 `title`을 넣지 않아서 `filter={"title": "알레르기 안내"}`의 결과가 `[]`예요. `load.py`의 `metadata`에 `"title": c["title"]`을 더하고 `uv run src/load.py`를 다시 실행하면 `allergy.md` 조각이 나와요. 이때 `title` 칸은 만들지 않아도 돼요.

### 4. 리트리버로 답하기

[src/rag_chain.py](./src/rag_chain.py)는 RAG 5강의 `answer()`를 부품으로 다시 짠 코드예요.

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

프롬프트 틀은 RAG 5강의 것을 옮겼어요. 역할 줄은 system 메시지로 가고, "없음" 문장은 `{not_found}` 빈칸이 됐어요. 그런데 옮기면서 두 가지가 빠졌어요. `<doc>` 안의 지시를 따르지 말라는 줄과, 답을 살피던 `check()`예요. 부품으로 바꿔도 이 둘은 저절로 생기지 않아요. 실습 5에서 다시 넣어요.

```bash
uv run src/rag_chain.py
```

```
질문: 와이파이 비밀번호는 어디서 봐요?
답: 영수증 아래쪽에 적혀 있어요.
출처: seats.md#1

질문: 생일인 달에 할인이 있나요?
답: 예, 생일이 있는 달에는 케이크 한 조각을 20% 할인해 드려요. 회원 앱에 생일을 등록해 두셔야 해요.
출처: points.md#3

질문: 케이크를 어제 샀는데 오늘 바꿀 수 있어요?
답: 포장을 뜯지 않았다면 구매 다음 날까지 교환 가능해요. 교환 가능하니 오늘은 가능합니다.
출처: refund.md#3

질문: 주차할 곳 있어요?
답: 매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요.
출처: (없음)
```

- 출처 네 개가 RAG 5강과 같아요. 주차 질문에는 정해 둔 문장으로 답했어요.
- 세 번째 답의 끝 문장이 "가능합니다"로 해요체를 벗어났어요. 5강에서는 같은 질문에 해요체로 답했어요. 같은 코드를 M1 Max에서 돌렸을 때는 "그래서 오늘은 교환할 수 있어요."로 끝났어요. 부품을 바꾸면 모델에 들어가는 글자가 조금 달라지고, 컴퓨터가 바뀌어도 답이 흔들려요. 그래서 RAG 7강처럼 평가 질문을 돌려서 바뀐 뒤에도 괜찮은지 확인해요.
- 자료 칸 만들기(`<doc id=…>`)와 출처 검사는 여전히 내 코드예요. 부품은 찾기와 묻기를 줄여 줄 뿐, 무엇을 넣고 무엇을 믿을지는 정해 주지 않아요.

### 5. 빠진 지시 줄과 출처 검사 넣기

[src/check.py](./src/check.py)는 RAG 5강의 `check()`와 같은 네 가지를 봐요. 모델과 DB 없이, 정해 둔 답 다섯 개로 먼저 돌려 봐요.

```bash
uv run src/check.py
```

```
영수증 아래쪽에 적혀 있어요. ['seats.md#1']
  → 통과
영수증 아래쪽에 적혀 있어요. ['wifi.md#1']
  → 가져오지 않은 출처를 적었어요: wifi.md#1
매장 벽에 붙어 있어요. []
  → 출처 없이 답했어요
매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요. 벽도 한번 보세요. []
  → 없다고 하면서 다른 말도 했어요, 출처 없이 답했어요
매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요. []
  → 통과
```

둘째 답은 글자만 보면 첫째와 똑같이 맞아요. 하지만 `wifi.md`라는 매뉴얼은 없어요. 구조화 출력은 `sources`가 글자 목록인지만 보니까, 가져온 조각의 출처와 견주는 일은 우리 코드가 해요.

[src/rag_safe.py](./src/rag_safe.py)는 이 검사와 지시 줄을 `rag_chain.py`에 더한 파일이에요.

```python
    given = [f'{d.metadata["source"]}#{d.metadata["no"]}' for d in docs]  # 이번에 가져온 출처예요.
    text = "\n".join(f'<doc id="{i}">\n{d.page_content}\n</doc>' for i, d in zip(given, docs))
    result = chain.invoke({"docs": text, "question": question, "not_found": NOT_FOUND})
    return result, check(result.answer, result.sources, given, NOT_FOUND)
```

```bash
uv run src/rag_safe.py
```

```
질문: 와이파이 비밀번호는 어디서 봐요?
답: 영수증 아래쪽에 적혀 있어요.
출처: seats.md#1

질문: 주차할 곳 있어요?
답: 매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요.
출처: (없음)
```

두 답 모두 검사에 걸리지 않아서 `[확인 필요]` 줄이 없고, 실습 4의 답과도 같아요. 컴퓨터에 따라 답 글자는 다를 수 있어요. `[확인 필요]`가 붙은 답은 손님에게 바로 보내지 말고 출처를 대조해요. 지시 줄을 넣어도 자료에 숨은 지시를 모두 막지는 못해요. 그래서 검사까지 함께 둬요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `PGEngine.from_connection_string(url="postgresql+psycopg://…")` | DB 연결 |
| `engine.init_vectorstore_table(표, vector_size=1024, metadata_columns=[Column(…)])` | 표 만들기 |
| `engine.drop_table(표)` | 표 지우기 |
| `PGVectorStore.create_sync(engine=…, table_name=…, embedding_service=…)` | 저장소 열기 |
| `Document(page_content=…, metadata={…})` | 조각과 꼬리표 묶기 |
| `store.add_documents(docs)` | 임베딩하고 넣기 |
| `store.similarity_search_with_score(질문, k=3)` | 조각과 거리 찾기 |
| `store.similarity_search(질문, k=2, filter={"source": …})` | 꼬리표로 거르고 찾기 |
| `store.as_retriever(search_kwargs={"k": 3})`, `retriever.invoke(질문)` | 리트리버 |
| `store.apply_vector_index(HNSWIndex())` | HNSW 인덱스 만들기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `No solution found when resolving dependencies` … `langchain-postgres==0.0.19 depends on pgvector>=0.2.5,<0.4` | `pgvector` 0.5.1이 들어 있는 `llm-cafe`에 설치했어요 | 홈 폴더에서 `langchain-rag` 프로젝트를 새로 만들어 설치해요 |
| ``error: Failed to spawn: `load.py` `` | `src/`를 빼고 쳤거나 다른 폴더에서 쳤어요 | `langchain-rag` 폴더에서 `uv run src/load.py`로 쳐요 |
| `load.py`가 `IndexError: list index out of range`로 멈추고, `search.py`는 질문만 찍어요 | `src`의 한 칸 위에 `data/manual`이 없어서 조각을 하나도 못 읽었어요 | `src`와 `data`를 나란히 두고 `uv run src/load.py`를 다시 실행해요 |
| `ValueError: Id column, langchain_id, does not exist.` | 표가 아직 없어요. 칸 이야기를 하지만 실제로는 표가 없다는 뜻이에요 | `uv run src/load.py`로 표부터 만들어요 |
| `sqlalchemy.exc.OperationalError: (psycopg.OperationalError) connection failed: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb` |
| `ImportError: cannot import name 'HNSWIndex' from 'langchain_postgres'` | 가져오는 자리가 달라요 | `from langchain_postgres.v2.indexes import HNSWIndex`로 적어요 |
| `filter`를 줬는데 결과가 비어요 | `Document`에 넣지 않은 꼬리표로 걸렀어요. 표에는 칸이 있는데 저장소를 열 때 `metadata_columns`에서 빠뜨려도 같은 일이 생겨요 | 먼저 `load.py`의 `metadata`에 그 꼬리표가 있는지 보고, 다음으로 `open_store()`의 `metadata_columns`를 봐요. `load.py`를 고쳤으면 다시 실행해요 |
| 거리가 RAG 4강과 달라요 | 임베딩 모델이나 조각 나누기가 달라요 | `qwen3-embedding:0.6b`와 RAG 3강의 `chunks.py`를 같이 써요 |
| `load.py`를 두 번 돌렸더니 조각이 두 배예요 | `add_documents`는 같은 글자도 새 줄로 넣어요 | 이 예제는 `make_table()`이 표를 지우고 다시 만들어요. 실제로는 조각마다 정해진 `ids`를 넘겨요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
docker start vdb
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-postgres==0.0.19 --with "psycopg[binary]" tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 160-langchain-rag
```

- 나머지 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너와 `pgvector/pgvector:pg18` 컨테이너(PostgreSQL 18.7, pgvector 1.0.0)에서 받았어요. 모델 파일은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`이에요. 2026-12-23에 M1 Max에서 `rag_safe.py`를 뺀 실습을 차례로 돌렸을 때도 넣은 조각 수와 찾은 순서, 답의 출처 네 개가 같았어요. 세 번째 답은 "오늘은 교환할 수 있어요"로 해요체를 지켰어요.
- `langchain-postgres`는 0.0.x라 이름이 자주 바뀌어요. 옛 `PGVector` 클래스 예제가 인터넷에 많지만 이 강의는 `PGEngine`과 `PGVectorStore`를 써요. 덱을 만들 때 최신 문서와 다시 맞춰요.
- `langchain-postgres` 0.0.19(2026-12-22 PyPI 최신)는 `pgvector` 파이썬 패키지 0.3.6을 함께 설치해요. RAG 과목에서 쓴 0.5.1과 한 프로젝트에 설치되지 않는 것을 같은 날 확인했어요.
- 문제 해결의 `ValueError`와 `OperationalError`는 2026-12-21에 실제로 낸 문구예요. `Document`에 넣지 않은 꼬리표로 거르면 빈 목록이 나오는 것, `add_documents`를 두 번 하면 같은 글자가 두 줄 들어가는 것도 확인했어요.
- `rag_safe.py`의 출력(160-12)은 2026-12-23에 M1 Max의 Ollama 0.40.25와 라이브러리 모델, `pgvector/pgvector:pg18` 컨테이너로 받았어요. 두 번 돌려 글자까지 같았어요. `check.py`의 출력은 실제로 돌린 것이고, 실습 4의 네 답은 네 검사에 걸리지 않아요.
- 거르기가 보는 순서는 2026-12-22에 PostgreSQL 17과 pgvector 0.8.6, 가짜 임베딩으로 확인했어요. `filter`의 이름이 저장소를 열 때 적은 `metadata_columns`에 있으면 그 칸을, 없으면 `langchain_metadata` JSON을 봐요. 그래서 칸을 만들지 않아도 `Document`에 넣은 꼬리표는 걸러져요.
- 문서 불러오기(loader)와 글자 나누기(text splitter) 부품은 다루지 않아요. 조각 나누기는 RAG 3강의 `chunks.py`를 그대로 써서 결과를 비교하기 쉽게 했어요.

슬라이드에만 쓰는 출력(표가 없을 때와 `vdb`가 꺼졌을 때의 오류, `psql`로 읽은 줄, 리트리버 종류와 주차 질문의 조각, 넣지 않은 꼬리표로 거르기, 채운 프롬프트, `InMemoryVectorStore`로 바꾼 결과)은 `tools/gen_slides_extra.py`가 `tools/out/160-05.txt`~`160-11.txt`로 받아요. `lc_chunks` 표는 읽기만 해요. 슬라이드 원본은 `tools/gen.py`가 만들고, RAG 4·5·6강의 코드와 출력은 그 강의 폴더에서 읽어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
docker start vdb
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-postgres==0.0.19 --with "psycopg[binary]" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides langchain-rag-slides.html
node ../tools/export.js slides langchain-rag-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 2강 · LangChain 기초](../159-langchain-basics) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 4강 · 에이전트와 도구 →](../161-langchain-agent)

<!-- /curriculum:nav -->
