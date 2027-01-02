# RAG 6강 · 섞어 찾기, 거르기, 다시 고르기

> "10일"이나 "2만 원"처럼 숫자로 물으면 벡터 검색이 엉뚱한 문단을 1등으로 가져와요. 글자를 비교하는 검색을 하나 더 만들어 두 결과를 순위로 섞고(RRF), 그래도 순서가 틀리면 모델이 후보를 읽고 점수를 매기게 해요(리랭크). 찾을 문서를 미리 좁히는 방법도 함께 써 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/150-search-quality/search-quality-slides.html) · [PDF 받기](https://axroadmap.com/decks/150-search-quality/search-quality-slides.pdf) | [RAG 5강 · 찾은 조각으로 출처 달아 답하기](../149-rag-answer) | [RAG 7강 · RAG 평가하기](../151-rag-eval) |

<!-- /curriculum:top -->

## 학습 목표

- `WHERE source = …`로 한 문서 안에서만 벡터 검색을 해요.
- `pg_trgm`의 `word_similarity()`로 글자가 비슷한 조각을 찾고, 벡터 검색과 결과가 달라지는 질문을 구분해요.
- 두 검색 결과를 RRF로 합치고, 점수 대신 순위를 더하는 이유를 설명해요.
- 후보마다 모델에게 0~3점을 받아 순서를 다시 정하고, 모델 호출이 몇 번 늘어나는지 계산해요.
- 고친 검색을 5강의 `build_prompt()`에 연결하고, 남은 후보가 없으면 모델에 묻지 않고 정해 둔 문장으로 답해요.

## 시작하기 전에

- [4강](../148-pgvector)의 `vdb` 컨테이너, `chunks` 테이블, `<=>` 연산자와 [5강](../149-rag-answer)의 `build_prompt()`, `check()`, `NOT_FOUND`를 이어서 써요. 컨테이너가 꺼져 있으면 `docker start vdb`로 켜요.
- 점수를 정해진 값으로만 받는 `Literal`은 [LLM API와 프롬프팅 5강](../142-structured-output)에서 배웠어요.
- 모델은 `qwen3:4b-instruct-2507-q4_K_M`, 임베딩 모델은 `qwen3-embedding:0.6b`예요. 강의의 출력은 2027년 1월 2일에 CPU가 4개인 Linux 컴퓨터에서 Ollama 0.40.25로 받았어요. 같은 모델이라도 컴퓨터에 따라 답의 표현과 점수가 조금 다를 수 있어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 숫자로 물었을 때 | 3~4 | "2만 원"으로 물었을 때 1등으로 나온 조각, 검색에 추가할 네 단계 |
| 2 · 범위 좁히기 | 5~7 | `WHERE source = …`로 거르기, 알레르기 안내에서만 찾기, 거르면 안 되는 질문 |
| 3 · 글자로 찾기 | 8~11 | `word_similarity()`로 점수 계산하기, 글자를 세 개씩 묶는 방법, "막판 수령"이 틀린 이유, `keyword_search()` |
| 4 · 순위로 섞기 | 12~15 | 질문 여섯 개의 결과 비교하기, `rrf()`, "10일"의 점수 계산, 거리와 글자 점수를 더할 수 없는 이유 |
| 5 · 모델로 다시 고르기 | 16~19 | `rerank()`, 모델이 세 질문에 매긴 점수, "10일"의 순서가 바뀐 과정, 늘어난 모델 호출 횟수 |
| 6 · 빈 결과와 오류 | 20~22 | 후보가 모두 0점일 때, 틀린 `source` 이름, 켜지 않은 `pg_trgm` |
| 7 · 질문에 맞게 쓰기 | 23~24 | 질문의 모양에 따라 방법 고르기, 볼 권한이 있는 문서에서만 찾기 |
| 정리 | 25~27 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### "10일"로 찾은 대량 주문 안내 (3쪽, 14쪽)

이름이 잘못 새겨진 상품을 다시 만들어 주는 기한이 10일이 맞는지 확인하려고, 상담원이 봇에 "10일"이라고만 입력했어요. 5강의 봇이 1등으로 찾은 것은 "10개 넘게 주문하려면"으로 시작하는 대량 주문 안내였어요. "받은 날부터 10일 안에"가 적힌 환불 안내는 모델에게 넘기는 3개 안에 없었어요.

"2만 원"도 마찬가지였어요. 예약금 2만 원을 돌려주지 않는다는 문단이 아니라, 1,000원부터 쓸 수 있는 적립금 안내가 1등이었어요. 정답이 든 문단이 모델에게 넘어가지 않으면 프롬프트를 아무리 고쳐도 맞는 답이 나오지 않아요.

### 배우는 내용 (4쪽)

벡터 검색은 뜻이 가까운 글을 찾고, 글자 검색은 질문의 글자가 들어 있는 글을 찾아요. 두 검색을 함께 쓰는 방법을 하이브리드 검색이라고 해요. 여기에 찾을 범위를 좁히는 `WHERE`와, 모델이 후보를 읽고 순서를 다시 정하는 리랭크를 추가해요. 범위 좁히기, 글자 검색, 순위로 섞기, 리랭크는 따로 쓸 수 있어서 필요한 것만 골라도 돼요.

```mermaid
flowchart TB
    Q["질문"] --> V["벡터 검색<br/>pgvector"] -->|"후보 5개"| R["순위로 섞기<br/>rrf()"]:::hot
    Q --> T["글자 검색<br/>pg_trgm"] -->|"후보 5개까지"| R
    R -->|"앞에서 5개"| S["모델이 0~3점 매기기<br/>rerank()"]
    S -->|"0점은 빼고 3개까지"| K["5강의 build_prompt()"]
```

### 필요한 이유 (12쪽)

검색 방법마다 놓치는 질문이 달라요. 질문 여섯 개에서 1등으로 나온 조각을 비교했고, 정답과 다른 조각은 굵게 표시했어요.

| 질문 | 정답 조각 | 벡터 검색 | 글자 검색 | 섞은 결과 |
| --- | --- | --- | --- | --- |
| 지우개 | `allergy.md#2` | allergy.md#2 | allergy.md#2 | allergy.md#2 |
| 2만 원 | `groups.md#3` | **points.md#1** | groups.md#3 | groups.md#3 |
| 편의점 | `shipping.md#3` | shipping.md#3 | shipping.md#3 | shipping.md#3 |
| 10일 | `refund.md#1` | **groups.md#1** | refund.md#1 | **groups.md#1** |
| 막판 수령 | `hours.md#2` | **allergy.md#2** | **hours.md#1** | **allergy.md#2** |
| 채팅으로 반품 신청 | `refund.md#2` | refund.md#2 | **groups.md#1** | refund.md#2 |

"2만 원"은 글자 검색으로, "채팅으로 반품 신청"은 벡터 검색으로 맞는 조각을 찾았고 섞은 결과도 맞았어요. "10일"은 섞어도 틀려서 리랭크까지 해야 고쳐져요. "막판 수령"은 두 검색이 모두 틀렸고, 섞은 결과의 3등 안에도 정답이 없어요. 여섯 질문은 차이가 드러나도록 고른 것이라 이 표만으로 어느 방법이 더 정확한지 말할 수는 없어요. 어느 쪽이 나은지는 [7강](../151-rag-eval)에서 질문 20개로 재요.

### 검색할 문서 좁히기 (5~7쪽)

고객이 알레르기 안내 화면에서 "필기구 괜찮을까요?"라고 물었어요. 모든 문서에서 찾으면 교환 안내가 1등이에요. "필기구"라는 말은 교환 안내에만 있고, 알레르기 안내에는 볼펜과 형광펜이라고 적혀 있어요. 하지만 어느 화면에서 물었는지 알면 `WHERE source = 'allergy.md'`를 붙여 그 문서에서만 찾을 수 있어요. 그러면 볼펜과 형광펜에 주요 알레르기 소재가 없다는 조각이 1등이 돼요.

`WHERE`에 맞지 않는 조각은 순위가 밀리는 정도가 아니라 결과에서 완전히 빠져요. 같은 화면에서 "필기구 교환돼요?"라고 물으면 정답이 든 `refund.md`를 찾지 못해요. 그러니 질문의 범위가 확실할 때만 걸러요.

### 글자를 세 개씩 묶어 비교하기 (8~11쪽)

`pg_trgm`은 PostgreSQL에 함께 들어 있는 확장이에요. 낱말 앞에 공백 두 개, 뒤에 공백 한 개를 붙인 다음 글자를 세 개씩 묶어요. "지우개"는 `␣␣지`, `␣지우`, `지우개`, `우개␣`로 묶음이 네 개예요(`␣`는 공백이에요). `word_similarity(질문, 글)`은 질문의 묶음이 글 안에 얼마나 들어 있는지를 0에서 1 사이로 계산해요.

매뉴얼에는 "지우개에는"이라고 적혀 있어서 네 묶음 중 세 개가 겹치고 점수는 0.75예요. "지나면"이나 "지역"이 든 조각도 `␣␣지` 하나가 겹쳐서 0.25가 나와요. `keyword_search()`에서는 이런 조각을 빼려고 점수가 0.3보다 큰 것만 가져와요.

글자 검색으로는 뜻이 같은 말을 찾지 못해요. "막판 수령"을 넣으면 여섯 묶음 중 "수령"의 세 개가 겹쳐서, 여는 시간을 적은 "수령 창구는 …" 문단이 0.50으로 1등이 돼요. 정답인 "문 닫기 30분 전까지"에는 "막판"도 "수령"도 없어요. "막판 수령"이라고 묻는 고객이 많다면, 검색 코드를 고치기 전에 매뉴얼에 "마지막 수령 시간"이라는 말부터 넣어 봐요.

### 두 결과를 순위로 합치기 (12~15쪽)

벡터 거리는 작을수록, 글자 점수는 클수록 질문과 가까워요. 조각끼리 벌어지는 폭도 달라서 두 값을 그대로 더할 수 없어요. RRF(Reciprocal Rank Fusion)로 섞을 때는 거리와 점수를 버리고 순위만 써요. 검색마다 `1 / (60 + 순위)`를 계산해서 조각별로 더하면, 두 검색에 모두 나온 조각이 앞으로 와요.

"10일"에서는 바로 이 점 때문에 정답이 2등으로 밀렸어요.

| 조각 | 벡터 검색 | 글자 검색 | RRF 점수 |
| --- | --- | --- | ---: |
| `groups.md#1` (10개 넘게) | 1등 | 2등 | 0.03252 |
| `refund.md#1` (10일 안에) | 5등 밖 | 1등 | 0.01639 |

정답은 글자 검색에서 1등이지만 벡터 검색의 후보 5개에 없어서 점수를 한 번만 받았어요. 순위만 보면 어느 조각이 질문에 맞는지 알 수 없으니, 이럴 때는 글을 직접 읽는 단계가 필요해요.

### 모델이 읽고 다시 고르기 (16~20쪽)

리랭크는 검색으로 추린 후보를 질문과 하나씩 짝지어 다시 점수를 매기는 일이에요. 여기서는 답을 쓸 때와 같은 모델에게 후보마다 0~3점을 받아요. "10일"의 정답인 환불 안내는 섞은 결과에서 2등이었는데, 2점을 받아 1등으로 올라왔어요.

점수가 항상 맞지는 않아요. 같은 질문에서 여는 시간을 적은 `hours.md#1`도 2점을 받았어요. 점수가 같으면 섞은 결과에서 앞에 있던 조각이 먼저 와서, 환불 안내가 1등이 됐어요. 후보 5개에 점수를 매기려면 모델을 다섯 번 더 호출하니 답도 그만큼 늦어져요.

5강에서는 질문과 상관없어도 항상 조각 3개를 넘겼는데, 이제 0점을 받은 조각은 빼고 넘겨요. "만년필 팔아요?"는 후보가 모두 0점이라, 답을 쓰는 요청은 보내지 않고 정해 둔 문장으로 답해요.

검색을 고쳐도 답이 틀릴 수 있어요. "울릉도까지 배달되나요?"라고 물었을 때는 섬 지역 배송비가 적힌 조각이 넘어갔는데도 모델이 매뉴얼에 없다고 답했어요. 문단에는 "제주와 섬 지역"이라고만 적혀 있어서, 4B 모델이 울릉도를 섬 지역으로 연결하지 못한 것으로 보여요. 매뉴얼에 울릉도를 적거나 더 큰 모델로 바꿔 보고, 나아졌는지 7강의 평가로 확인해요.

### 실무에서 쓰는 방식 (19쪽, 24쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 모든 질문을 리랭크하기 | 제한 시간을 정하고, 넘으면 섞은 순서를 그대로 써요 | 모델이 늦게 답하면 고객도 답을 그만큼 늦게 받아요 | `time uv run src/rerank_demo.py`로 걸린 시간 재기 |
| 화면에 맞는 문서 이름으로 거르기 | 서버가 로그인한 사용자의 권한으로 `WHERE`를 만들어요 | 볼 권한이 없는 문서가 답에 나와요 | [9강](../233-rag-index-sync) 실습 6번에서 공개 범위로 거르기 |
| 조각 18개의 점수를 모두 계산하기 | `pg_trgm` 인덱스를 만들고 `<%` 연산자로 찾아요 | 조각이 늘수록 글자 검색이 느려져요 | 아래 변형에서 `EXPLAIN`으로 비교하기 |
| 실습 결과만 보고 정한 기준 0.3과 후보 5개 | 정답을 적어 둔 질문으로 값을 바꿔 가며 재요 | 질문 하나를 고치려다 맞던 질문이 틀려요 | [7강](../151-rag-eval)의 질문 20개로 재기 |

- [pgvector 문서](https://github.com/pgvector/pgvector#hybrid-search)는 두 검색을 합치는 방법으로 RRF와 크로스 인코더를 소개해요. 크로스 인코더는 질문과 글을 함께 읽고 점수만 내도록 만든 모델이에요. `rerank()`에서 점수를 매기는 부분만 크로스 인코더로 바꿀 수도 있는데, 그 전에 한국어 질문으로 얼마나 맞는지 재 봐요.
- [pg_trgm 문서](https://www.postgresql.org/docs/current/pgtrgm.html)를 보면 인덱스는 `<%` 같은 연산자로 찾을 때 쓰여요. `<%`의 기준은 0.6이 기본이라, `pg_trgm.word_similarity_threshold`를 바꾸지 않으면 지금과 결과가 달라져요.

질문을 여러 문장으로 바꿔 써서 찾는 방법과, 한국어 문장을 조사와 어미까지 나눠 주는 형태소 분석기는 여기서 다루지 않아요. 벡터 DB를 고르는 기준과 권한으로 거를 때 생기는 문제는 [벡터 RAG와 벡터 DB 고르기](https://axroadmap.com/ax/vector-rag/)에 정리돼 있어요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 벡터 검색만 | 다른 말로 물어도 뜻이 가까운 글을 찾아요 | 숫자나 상품 코드처럼 짧은 질문에서 자주 틀려요 |
| 글자 검색만 | 임베딩 없이 SQL만으로 찾고, 왜 그 점수가 나왔는지 확인하기 쉬워요 | 말을 바꿔 물으면 찾지 못하고, 같은 글자가 든 다른 글을 가져와요 |
| 두 검색 섞기 | 한 검색에서 놓친 조각을 다른 검색으로 찾아요 | 한쪽에만 나온 정답은 순위가 밀릴 수 있어요 |
| 섞고 리랭크하기 | 모델이 내용을 읽고 순서를 고치고, 상관없는 후보는 빼요 | 질문마다 모델을 후보 수만큼 더 호출해요 |

### 선택 기준

- 상품 코드, 금액, 날짜로 묻는 질문이 많으면 글자 검색을 추가해요. 고객이 문장으로만 묻고 벡터 검색으로 잘 찾고 있다면 추가하지 않아도 돼요.
- 정답이 후보 5개 안에 있는데 순서가 자꾸 틀리면 리랭크를 추가해요. 후보 안에 정답이 없으면 리랭크로는 고칠 수 없으니 검색이나 문서부터 고쳐요.
- 답이 바로 나와야 하는 화면에서는 리랭크를 빼거나, 두 검색의 1등이 다를 때만 써요.

## 실습

### 1. 파일 놓고 확장 켜기

[src](./src)의 파일을 모두 `llm-shop/src`에 넣고, 이름이 같은 파일은 덮어써요. 3강의 `compare.py`도 새 파일로 바뀌어요. [data](./data)는 1강에서 받은 것과 같아서 없을 때만 넣어요.

```
llm-shop/src/
├── chunks.py, store.py, search.py    4강과 같아요
├── rag.py                            5강과 같아요
├── hybrid.py                         네 단계의 함수
├── filter.py                         실습 2
├── compare.py                        실습 4
├── rerank_demo.py                    실습 5
└── hybrid_rag.py                     실습 6
```

`pg_trgm`은 데이터베이스마다 한 번 켜요. 이미 켜져 있으면 `NOTICE`로 시작하는 안내가 나오고 그대로 진행돼요. 컨테이너를 새로 만들었다면 `uv run src/store.py`도 실행해요.

```bash
docker exec -it vdb psql -U postgres -c "CREATE EXTENSION IF NOT EXISTS pg_trgm;"
```

### 2. 알레르기 안내에서만 찾기 (5~7쪽)

`hybrid.py`의 `vector_search()`는 `source`를 받으면 `WHERE`를 붙여요.

```python
        sql = """SELECT id, source, no, content FROM chunks
                 WHERE source = %s
                 ORDER BY embedding <=> %s LIMIT %s"""
```

```bash
uv run src/filter.py
```

```
== 거르지 않고 ==
refund.md#3  필기구는 포장을 뜯지 않았다면 받은 날부터 14일 안에
hours.md#3  매달 첫째 월요일은 정기 휴무예요. 정기 휴무가 공휴일
allergy.md#3  볼펜과 형광펜에는 주요 알레르기 소재가 들어가지 않아요

== 알레르기 안내에서만 (WHERE source = 'allergy.md') ==
allergy.md#3  볼펜과 형광펜에는 주요 알레르기 소재가 들어가지 않아요
allergy.md#2  스탬프와 지우개에는 천연고무와 향료가 들어가요. 엽서에
allergy.md#1  스프링노트와 바인더에는 니켈이 들어가요. 니켈 대신 플
```

### 3. 글자 점수 확인하기 (8~11쪽)

`docker exec -it vdb psql -U postgres`로 들어가 "지우개"의 점수를 확인해요.

```sql
SELECT source, no, round(word_similarity('지우개', content)::numeric, 2) AS score
FROM chunks ORDER BY score DESC LIMIT 3;
```

```
   source    | no | score 
-------------+----+-------
 allergy.md  |  2 |  0.75
 points.md   |  2 |  0.25
 shipping.md |  3 |  0.25
(3 rows)
```

`'지우개'`를 `'막판 수령'`으로 바꾸면 `hours.md` 1번이 0.50으로 1등이에요. `SELECT show_trgm('지우개');`를 실행하면 묶음 네 개가 나와요. 한글 묶음은 `0x172243`처럼 뜻 없는 값으로 바뀌어 보여요.

### 4. 두 검색 섞기 (12~15쪽)

```python
def rrf(*result_lists: list[tuple], k: int = 60) -> list[tuple]:
    scores = {}
    rows = {}
    for results in result_lists:
        for rank, row in enumerate(results, start=1):
            chunk_id = row[0]
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)
            rows[chunk_id] = row
    order = sorted(scores, key=lambda chunk_id: scores[chunk_id], reverse=True)
    return [rows[chunk_id] for chunk_id in order]
```

`*result_lists`는 검색 결과를 몇 개든 받는다는 뜻이에요. 같은 조각이 두 결과에 모두 있으면 점수를 두 번 더해요.

```bash
uv run src/compare.py
```

```
질문 | 뜻으로 1등 | 글자로 1등 | 섞어서 1~3등
지우개 | allergy.md#2 | allergy.md#2 | allergy.md#2, hours.md#2, refund.md#3
2만 원 | points.md#1 | groups.md#3 | groups.md#3, points.md#1, shipping.md#1
편의점 | shipping.md#3 | shipping.md#3 | shipping.md#3, hours.md#2, points.md#1
10일 | groups.md#1 | refund.md#1 | groups.md#1, refund.md#1, shipping.md#2
막판 수령 | allergy.md#2 | hours.md#1 | allergy.md#2, hours.md#1, groups.md#1
채팅으로 반품 신청 | refund.md#2 | groups.md#1 | refund.md#2, groups.md#1, refund.md#1
```

`refund.md#1`이 "10일"에서 몇 등인지 확인해 보세요. 정답이 2등에 머문 이유는 [두 결과를 순위로 합치기](#두-결과를-순위로-합치기-1215쪽)의 표에 있어요.

### 5. 모델에게 점수 받기 (16~19쪽)

`rerank()`는 후보마다 아래 지시와 함께 질문과 글을 보내요. 점수의 타입을 `Literal[0, 1, 2, 3]`으로 정해서 네 값만 올 수 있어요.

```
고객 질문에 답하는 데 아래 자료가 얼마나 쓸모 있는지 0~3점으로 매겨요.
3: 이 자료만으로 답할 수 있어요. 2: 답의 일부가 있어요. 1: 주제만 비슷해요. 0: 상관없어요.
```

```bash
uv run src/rerank_demo.py
```

```
질문: 10일
  섞은 후보 5개: groups.md#1, refund.md#1, shipping.md#2, hours.md#2, hours.md#1
  2점  refund.md#1  이름을 새긴 상품은 반품할 수 없어요. 글자가 잘못 새
  2점  hours.md#1  수령 창구는 평일 오전 8시부터 오후 9시까지 열어요.
  1점  groups.md#1  같은 상품을 10개 넘게 주문하려면 하루 전까지 채팅으

질문: 송진 알레르기 있어요
  섞은 후보 5개: allergy.md#3, allergy.md#2, hours.md#2, refund.md#1, points.md#1
  2점  allergy.md#2  스탬프와 지우개에는 천연고무와 향료가 들어가요. 엽서에
  1점  allergy.md#3  볼펜과 형광펜에는 주요 알레르기 소재가 들어가지 않아요
  0점  hours.md#2  주문한 상품은 문 닫기 30분 전까지 찾을 수 있어요.

질문: 울릉도까지 배달되나요?
  섞은 후보 5개: shipping.md#3, shipping.md#1, shipping.md#2, hours.md#2, groups.md#1
  2점  shipping.md#3  편의점 택배는 상품 금액과 상관없이 배송비가 2,000
  0점  shipping.md#1  상품 금액이 30,000원 이상이면 배송비가 무료예요.
  0점  shipping.md#2  평일 오후 2시 전에 결제한 주문은 그날 출고해요. 주
```

"10일"과 "송진"은 1등이 바뀌었어요. 엽서에 송진이 들어간다는 문장은 `allergy.md#2`의 뒷부분에 있어서 화면에서는 잘렸어요. "울릉도"는 1등이 그대로이고 상관없는 두 조각이 0점을 받았어요.

### 6. 고친 검색으로 답하기 (20쪽)

새 검색을 5강의 `build_prompt()`에 연결할 때는 값의 순서를 맞춰야 해요.

| 함수 | 한 줄에 든 값의 순서 |
| --- | --- |
| `rrf()`의 결과 | `(id, source, no, content)` |
| `build_prompt()`에 넘길 값 | `(source, no, content, distance)` |

둘 다 값이 네 개라 그대로 넘겨도 오류가 나지 않아요. 그런데 프롬프트를 열어 보면 `<doc id="2#allergy.md">` 안에 문단의 글은 없고 번호만 들어 있어요. [src/hybrid_rag.py](./src/hybrid_rag.py)의 `find()`는 마지막 줄에서 순서를 맞추고 0점인 조각을 빼요. 거리는 쓰지 않아서 `None`을 넣어요.

```python
    return [(row[1], row[2], row[3], None) for score, row in ranked if score > 0]
```

`answer()`는 남은 조각이 없으면 모델에 요청하지 않고 `NOT_FOUND`를 반환해요.

```bash
uv run src/hybrid_rag.py
```

```
질문: 10일
  5강에서 넘긴 조각: groups.md#1, shipping.md#2, hours.md#2
  고친 뒤 넘긴 조각: refund.md#1, hours.md#1, groups.md#1
답: 글자가 잘못 새겨졌다면 받은 날부터 10일 안에 알려 주시면 한 번 다시 만들어 드려요.
출처: refund.md#1

질문: 울릉도까지 배달되나요?
  5강에서 넘긴 조각: shipping.md#3, shipping.md#1, shipping.md#2
  고친 뒤 넘긴 조각: shipping.md#3
답: 매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요.
출처: (없음)

질문: 만년필 팔아요?
  5강에서 넘긴 조각: refund.md#3, points.md#2, hours.md#2
  고친 뒤 넘긴 조각: (없음)
답: 매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요.
출처: (없음)
```

"10일"은 답이 든 조각이 넘어가서 맞는 답이 나왔어요. "울릉도"는 맞는 조각이 넘어갔는데도 없다고 답했고, 5강의 `check()`는 이 답을 문제로 잡지 못해요. 이런 질문은 적어 두었다가 7강에서 만들 평가 질문에 추가해요. 7강과 8강에서는 앞의 결과와 비교하기 쉽게 5강의 `answer()`를 계속 써요.

### 변형: 인덱스를 쓰는 글자 검색

psql에서 인덱스를 만들고 실행 계획을 비교해 보세요. 조각이 18개뿐이면 PostgreSQL이 인덱스를 쓰지 않고 테이블을 처음부터 읽을 수 있으니, `enable_seqscan`을 끄고 확인해요.

```sql
CREATE INDEX chunks_content_trgm ON chunks USING gin (content gin_trgm_ops);
SET enable_seqscan = off;
EXPLAIN SELECT source, no FROM chunks WHERE word_similarity('지우개', content) > 0.3;
EXPLAIN SELECT source, no FROM chunks WHERE '지우개' <% content;
```

두 번째 계획에 `chunks_content_trgm`이 나오는지 확인하고, 실습이 끝나면 `DROP INDEX chunks_content_trgm;`으로 지워요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `WHERE source = %s ORDER BY embedding <=> %s` | 한 문서 안에서 벡터 검색하기 |
| `CREATE EXTENSION IF NOT EXISTS pg_trgm` | 글자를 세 개씩 묶어 비교하는 확장 켜기 |
| `word_similarity(질문, content)` | 질문의 글자가 글에 얼마나 들어 있는지 0~1로 계산하기 |
| `1 / (60 + 순위)` | 검색마다 더하는 RRF 점수 |
| `rerank(question, rows, keep=3)` | 모델이 매긴 0~3점으로 후보를 다시 고르기 |
| `(row[1], row[2], row[3], None)` | 섞은 결과를 `build_prompt()`에 넘길 순서로 바꾸기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `UndefinedFunction: function word_similarity(unknown, text) does not exist` | `pg_trgm` 확장을 켜지 않았어요 | psql에서 `CREATE EXTENSION pg_trgm;`을 실행해요 |
| 거른 뒤에 조각이 하나도 나오지 않아요 | `source` 이름이 틀렸어요(`allergy.md` 대신 `allergy`) | `SELECT DISTINCT source FROM chunks;`로 이름을 확인해요 |
| 글자 검색의 결과가 비어 있어요 | 글자가 겹치지 않거나 기준 0.3보다 낮아요 | psql에서 점수를 먼저 보고, 질문에서 찾을 낱말만 넘겨요 |
| 출처가 `2#allergy.md`처럼 나와요 | `rrf()`의 결과를 `build_prompt()`에 그대로 넘겼어요 | `hybrid_rag.py`의 `find()`처럼 순서를 맞춰요 |
| 리랭크가 너무 느려요 | 후보 수만큼 모델을 호출해요 | 후보를 줄이고, 순서가 자주 틀리는 질문에만 써요 |
| `error: Failed to spawn: filter.py` | `src/`를 빠뜨렸거나 다른 폴더에서 실행했어요 | `llm-shop` 폴더에서 `uv run src/filter.py`를 실행해요 |
| `store.py`가 `IndexError: list index out of range`로 멈춰요 | `data/manual`을 찾지 못해 조각이 하나도 없어요 | `llm-shop` 안에 `src`와 `data`를 나란히 둬요 |

## 강사용

```bash
docker start vdb
uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_responses.py
uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_slides_extra.py
python3 tools/gen.py slides
node ../tools/build_player.js slides search-quality-slides.html
```

- 버전: Ollama 0.40.25, PostgreSQL 18.7, pgvector 1.0.0, `pg_trgm`, `qwen3:4b-instruct-2507-q4_K_M`, `qwen3-embedding:0.6b`. 2027년 1월 2일에 GitHub Actions의 CPU 4개짜리 Linux에서 실행했어요. Mac과 Windows에서는 지금 매뉴얼로 다시 실행해 보지 못했어요.
- `gen_responses.py`는 README의 출력(150-01~04, 12)을, `gen_slides_extra.py`는 슬라이드에만 쓰는 150-05~11을 받아요. 150-08은 비워 둔 번호예요. 150-10은 확장을 켜지 않은 임시 데이터베이스에서 받고 그 데이터베이스는 지워요.
- 리랭크에 걸린 시간은 재지 않아서 모델 호출 횟수로만 비교해요. 변형의 `EXPLAIN`은 실행해 보지 못했고, 인덱스를 쓰는 조건은 pg_trgm 문서에서 확인했어요.
- PostgreSQL 전문 검색(`to_tsvector`)은 한국어의 조사와 어미를 나누지 못해서 쓰지 않았어요. BM25, 질문 바꿔 쓰기, 크로스 인코더 실습도 다루지 않아요.
- 근거(2027년 1월 3일에 확인): [pgvector의 Hybrid Search](https://github.com/pgvector/pgvector#hybrid-search), [pg_trgm](https://www.postgresql.org/docs/current/pgtrgm.html).

---

<!-- curriculum:nav -->

[← 이전: RAG 5강 · 찾은 조각으로 출처 달아 답하기](../149-rag-answer) · [커리큘럼](../README.md) · [다음: RAG 7강 · RAG 평가하기 →](../151-rag-eval)

<!-- /curriculum:nav -->
