# RAG 6강 · 섞어 찾기, 거르기, 다시 고르기

> 뜻으로 찾는 벡터 검색은 "라스트 오더"처럼 낱말이 달라도 찾지만, "스콘"이나 "2만 원"처럼 정확한 낱말 하나로 물으면 엉뚱한 조각을 1등으로 가져와요. 이 강의에서는 조건으로 거르기(`WHERE`), 글자로 찾기(`pg_trgm`), 두 결과를 순위로 섞기(RRF), 모델에게 후보를 다시 점수 매기게 하기(리랭크)를 차례로 붙여서 찾기를 단단하게 만들어요. 4강의 pgvector 검색과 LLM 5강의 구조화 출력을 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/150-search-quality/search-quality-slides.html) · [PDF 받기](https://axroadmap.com/decks/150-search-quality/search-quality-slides.pdf) | [RAG 5강 · 찾은 조각으로 출처 달아 답하기](../149-rag-answer) | [RAG 7강 · RAG 평가하기](../151-rag-eval) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- `WHERE source = …`를 벡터 검색에 붙여 꼬리표로 찾을 범위를 줄여요.
- `pg_trgm`의 `word_similarity()`로 글자가 비슷한 조각을 찾고, 뜻으로 찾기와 어디서 갈리는지 비교해요.
- 두 검색 결과를 RRF(순위 섞기)로 합치고, 왜 점수가 아니라 순위로 섞는지 설명해요.
- 후보 조각마다 모델에게 0~3점을 받아 다시 줄 세우고(리랭크), 그 대가(느려짐)를 말해요.
- 모든 후보가 0점일 때 "모른다"로 이어 가요.
- 고친 찾기를 5강의 `build_prompt()`에 이어서 답을 받아요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `sorted(…, key=lambda …, reverse=True)` | 파이썬 프로그래밍 10·11강 |
| 딕셔너리 `get(키, 기본값)` | 파이썬 프로그래밍 4강 |
| `format=스키마`, `Literal` | LLM API와 프롬프팅 5강 |
| pgvector 컨테이너, `chunks` 표, `<=>` | 4강 |
| `build_prompt()`, `check()`, `NOT_FOUND` | 5강 |

4강의 `vdb` 컨테이너를 켜 둬요(`docker start vdb`). `chunks` 표가 없으면 실습 첫머리대로 파일을 둔 뒤 `uv run src/store.py`를 먼저 실행해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | "스콘"을 못 찾는 뜻으로 찾기, 오늘 붙일 장치 네 개 |
| 2 · 거르기 | 5~7 | `WHERE source = …`, 알레르기 안내 안에서만 찾기, 범위를 확실히 알 때만 |
| 3 · 글자로 찾기 | 8~11 | `pg_trgm`과 `word_similarity()`, 글자 세 개 묶음(`show_trgm`), "라스트 오더"의 0.14, `keyword_search()` |
| 4 · 섞기 | 12~15 | 여섯 질문 비교, `rrf()`, "10분"의 RRF 점수, 거리와 글자 점수의 단위 |
| 5 · 다시 고르기 | 16~19 | `rerank()`와 `Literal[0, 1, 2, 3]`, 세 질문의 점수, "10분"의 1등 바뀜, 모델을 부르는 횟수 |
| 6 · 비교와 오류 | 20~22 | 모두 0점일 때, 틀린 `source` 이름, `pg_trgm`을 안 켰을 때 |
| 7 · 실제 상황 | 23~24 | 질문 모양별로 꺼낼 장치, 부서와 권한으로 거르기 |
| 정리 | 25~27 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    Q["질문"] --> V["뜻으로 찾기<br/>pgvector #lt;=#gt;"] -->|"후보 5개"| R["RRF로<br/>섞기"]:::hot
    Q --> T["글자로 찾기<br/>pg_trgm"] -->|"후보 5개"| R
    R -->|"후보 5개"| S["모델이<br/>0~3점"] --> K["3개"]
```

`WHERE source = …`로 범위를 먼저 줄일 수도 있어요.

- **거르기**는 꼬리표로 찾을 범위를 정해요. 앱이 손님이 어느 화면에서 물었는지 알면 그 문서 안에서만 찾을 수 있어요.
- **글자로 찾기**는 메뉴 이름, 금액, 상품 코드처럼 정확한 낱말에 강해요. 대신 "라스트 오더"와 "마지막 주문"처럼 글자가 다르면 못 찾아요.
- **RRF**(Reciprocal Rank Fusion)는 각 검색에서 받은 순위를 `1 / (60 + 순위)`로 바꿔 더해요. 벡터 거리와 글자 점수는 단위가 달라 그대로 더할 수 없어서 순위만 써요.
- **리랭크**는 후보를 질문과 하나씩 짝지어 다시 점수를 매겨요. 검색보다 꼼꼼하지만 후보마다 모델을 한 번씩 불러서 느려요. 그래서 검색으로 후보를 먼저 줄이고, 리랭크는 몇 개에만 써요.

## 실습

파일은 [1강](../145-why-rag)에서 정한 대로 둬요. `llm-cafe` 안에 `src`와 `data`를 나란히 두고, `llm-cafe` 폴더에서 `uv run src/파일.py`로 쳐요.

이 강의 폴더의 [src](./src)에 든 파일을 모두 `llm-cafe/src`에 넣고, 같은 이름은 덮어써요. [data](./data)는 1강에서 받은 것과 같아서 없을 때만 넣어요. 이 강의에서 쓰는 파일만 그리면 이런 모양이에요.

```
llm-cafe/
├── data/
│   └── manual/            매뉴얼 여섯 개
└── src/
    ├── chunks.py          4강과 같아요
    ├── store.py           4강과 같아요
    ├── search.py          4강과 같아요
    ├── rag.py             5강과 같아요
    ├── hybrid.py          오늘 붙일 네 가지 장치가 함수로 들어 있어요
    ├── filter.py          실습 1
    ├── compare.py         실습 3. 3강의 compare.py와 이름만 같고 하는 일이 달라요. 덮어써요
    ├── rerank_demo.py     실습 4
    └── hybrid_rag.py      실습 5
```

네 가지 장치의 코드는 [src/hybrid.py](./src/hybrid.py)에서 볼 수 있어요.

### 1. 꼬리표로 거르기

`vector_search()`에 `source`를 주면 `WHERE source = %s`를 붙여 그 파일의 조각에서만 찾아요.

```python
sql = """SELECT id, source, no, content FROM chunks
         WHERE source = %s
         ORDER BY embedding <=> %s LIMIT %s"""
```

손님이 앱의 알레르기 안내 화면에서 "케이크 괜찮을까요?"라고 물었다고 해 봐요.

```bash
uv run src/filter.py
```

```
== 거르지 않고 ==
refund.md#3  케이크와 빵은 포장을 뜯지 않았다면 구매 다음 날까지 
seats.md#1  2층 창가 자리에는 콘센트가 있어요. 와이파이 이름은 
allergy.md#2  치즈 케이크와 스콘에는 밀과 달걀이 들어가요. 아몬드 

== 알레르기 안내에서만 (WHERE source = 'allergy.md') ==
allergy.md#2  치즈 케이크와 스콘에는 밀과 달걀이 들어가요. 아몬드 
allergy.md#3  레몬 에이드와 아메리카노에는 주요 알레르기 재료가 들어
allergy.md#1  라떼와 바닐라 라떼에는 우유가 들어가요. 우유 대신 귀
```

거르지 않으면 환불 안내가 1등이에요. "케이크"라는 낱말에 끌려서예요. 알레르기 안내 안에서만 찾으면 치즈 케이크에 밀과 달걀이 들어간다는 조각이 1등이 돼요. 거르기는 범위를 확실히 알 때만 써요. 너무 좁히면 답이 든 조각이 아예 빠져요.

### 2. 글자로 찾기

PostgreSQL에 들어 있는 `pg_trgm` 확장은 글자를 세 개씩 묶어 비교해요. `word_similarity(질문, 조각)`은 질문 글자가 조각 안 어딘가에 얼마나 비슷하게 들어 있는지를 0~1로 알려 줘요.

```bash
docker exec -it vdb psql -U postgres
```

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
SELECT source, no, round(word_similarity('스콘', content)::numeric, 2) AS score
FROM chunks ORDER BY score DESC LIMIT 3;
```

```
CREATE EXTENSION
   source   | no | score 
------------+----+-------
 allergy.md |  2 |  0.67
 allergy.md |  3 |  0.00
 allergy.md |  1 |  0.00
(3 rows)
```

"스콘"이 든 조각만 0.67이고 나머지는 0이에요. `keyword_search()`는 이 점수가 0.3보다 큰 조각만 가져와요.

이미 확장을 켠 데이터베이스에서는 `NOTICE:  extension "pg_trgm" already exists, skipping`이 함께 나와요. 켜져 있어서 건너뛰었다는 안내라 그대로 두면 돼요.

### 3. 두 검색을 섞기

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

`*result_lists`는 검색 결과 리스트를 몇 개든 받아요. 두 검색 모두에서 앞에 있는 조각은 점수를 두 번 받아 위로 올라가요.

```bash
uv run src/compare.py
```

```
질문 | 뜻으로 1등 | 글자로 1등 | 섞어서 1~3등
스콘 | seats.md#1 | allergy.md#2 | allergy.md#2, seats.md#1, points.md#1
2만 원 | allergy.md#1 | groups.md#3 | groups.md#3, allergy.md#1, groups.md#2
테라스 | seats.md#1 | seats.md#3 | seats.md#3, seats.md#1, allergy.md#1
10분 | groups.md#1 | refund.md#1 | groups.md#1, refund.md#1, hours.md#2
라스트 오더 | hours.md#2 | (없음) | hours.md#2, groups.md#1, points.md#2
영수증 없어도 환불 | refund.md#2 | seats.md#1 | refund.md#2, seats.md#1, refund.md#3
```

- **스콘, 2만 원, 테라스:** 뜻으로 찾기는 엉뚱한 조각이 1등이었지만, 글자로 찾기가 맞는 조각을 1등으로 가져와 섞은 결과도 맞아요.
- **라스트 오더:** 매뉴얼에는 "마지막 주문"이라고 적혀 있어서 글자로는 못 찾아요. 뜻으로 찾은 1등이 그대로 남았어요.
- **영수증 없어도 환불:** 글자로 찾기는 "영수증"이 든 와이파이 조각을 가져왔지만, 섞으면 뜻으로 찾은 환불 조각이 1등이에요.
- **10분:** 뜻으로 찾은 1등(단체 주문 "10잔")이 글자로 찾기에서도 2등이라 0.03252, 맞는 환불 조각("10분 안에")은 글자로 1등이지만 뜻으로 4등이라 0.03202예요. 두 쪽에서 고루 높은 조각이 이겨서 맞는 조각은 2등에 머물렀어요.

### 4. 모델에게 다시 고르게 하기

`rerank()`는 후보 조각마다 질문과 짝지어 모델에게 0~3점을 받아요. 점수는 `Literal[0, 1, 2, 3]` 스키마로 받아서 다른 값이 올 수 없어요.

```python
prompt = f"""[지시]
손님 질문에 답하는 데 아래 자료가 얼마나 쓸모 있는지 0~3점으로 매겨요.
3: 이 자료만으로 답할 수 있어요. 2: 답의 일부가 있어요. 1: 주제만 비슷해요. 0: 상관없어요.
..."""
```

```bash
uv run src/rerank_demo.py
```

```
질문: 10분
  섞은 후보 5개: groups.md#1, refund.md#1, hours.md#2, points.md#2, hours.md#1
  2점  refund.md#1  음료는 만든 뒤 10분 안에 맛이 이상하다고 말씀해 주
  0점  groups.md#1  음료 10잔 이상은 하루 전까지 전화로 미리 주문해 주
  0점  hours.md#2  마지막 주문은 문 닫기 30분 전까지 받아요.

질문: 견과류 알레르기 있어요
  섞은 후보 5개: allergy.md#3, refund.md#3, allergy.md#2, seats.md#1, allergy.md#1
  2점  allergy.md#2  치즈 케이크와 스콘에는 밀과 달걀이 들어가요. 아몬드 
  1점  allergy.md#3  레몬 에이드와 아메리카노에는 주요 알레르기 재료가 들어
  0점  refund.md#3  케이크와 빵은 포장을 뜯지 않았다면 구매 다음 날까지 

질문: 애기 데리고 가도 되나요?
  섞은 후보 5개: seats.md#3, refund.md#3, points.md#1, allergy.md#3, allergy.md#1
  1점  seats.md#3  반려동물은 1층 테라스 자리에서만 함께하실 수 있어요.
  0점  refund.md#3  케이크와 빵은 포장을 뜯지 않았다면 구매 다음 날까지 
  0점  points.md#1  음료 한 잔에 도장 하나를 찍어 드려요. 도장 열 개를
```

- **10분:** 섞기에서 2등이던 환불 조각에 2점, 단체 주문 조각에 0점을 줘서 순서가 바로잡혔어요.
- **견과류:** "알레르기"라는 낱말에 끌려 1등이던 조각 대신, 아몬드 쿠키에 견과류가 들어간다는 조각을 2점으로 올렸어요.
- **애기:** 유모차 문장이 든 조각이 1점으로 겨우 남았어요. 점수는 컴퓨터에 따라 달라요. 위 출력은 M1 Max에서 받았고, 클라우드 컴퓨터에서 돌렸을 때는 이 조각도 0점이라 셋 다 0점이었어요.

후보가 모두 0점이면 5강의 "없음" 문장으로 답하고 직원에게 넘길 수 있어요. 바로 아래 5번에서 만들어요.

리랭크는 질문 하나에 모델을 다섯 번 더 불러요. 실제 서비스에서는 리랭크 전용으로 만든 작은 모델을 쓰거나, 리랭크할 후보 수를 줄여요.

### 5. 고친 찾기로 답하기

5강의 `answer()`는 아직 4강의 `search()`로 조각을 골라요. 오늘 만든 찾기를 이어 주면 되는데, 두 함수가 주고받는 칸 순서가 달라요.

| 함수 | 한 줄의 칸 순서 |
| --- | --- |
| `rrf()`가 주는 줄 | `(id, source, no, content)` |
| `build_prompt()`가 읽는 줄 | `(source, no, content, distance)` |

둘 다 네 칸이라 그대로 넘겨도 오류가 안 나요. 대신 자료 칸이 아래처럼 망가져요. 문단 글이 있을 자리에 문단 번호만 들어갔어요. `check()`는 출처 이름만 견줘서 이 일을 잡지 못해요.

```
<doc id="2#allergy.md">
2
</doc>
```

[src/hybrid_rag.py](./src/hybrid_rag.py)의 `find()`는 섞고 다시 고른 뒤, 칸을 맞추고 0점인 조각을 빼요. `answer()`는 남은 조각이 없으면 모델을 부르지 않고 `NOT_FOUND`로 답해요.

```python
# find()의 마지막 줄
return [(row[1], row[2], row[3], None) for score, row in ranked if score > 0]

# answer()의 첫 두 줄
if not rows:
    return Answer(answer=NOT_FOUND, sources=[]), []
```

`build_prompt()`는 거리를 쓰지 않아서 그 자리는 `None`으로 채웠어요.

```bash
uv run src/hybrid_rag.py
```

질문마다 5강에서 넘긴 조각과 고친 뒤 넘긴 조각을 함께 찍어요. 아래는 M1 Max에서 받은 출력이에요.

```
질문: 10분
  5강에서 넘긴 조각: groups.md#1, hours.md#2, points.md#2
  고친 뒤 넘긴 조각: refund.md#1
답: 음료는 만든 뒤 10분 안에 맛이 이상하다고 말씀해 주시면 같은 메뉴로 한 번 다시 만들어 드려요.
출처: refund.md#1

질문: 애기 데리고 가도 되나요?
  5강에서 넘긴 조각: seats.md#3, refund.md#3, points.md#1
  고친 뒤 넘긴 조각: seats.md#3
답: 유모차는 1층 어디든 들어올 수 있어요.
출처: seats.md#3

질문: 아이스크림 팔아요?
  5강에서 넘긴 조각: refund.md#3, allergy.md#3, seats.md#1
  고친 뒤 넘긴 조각: (없음)
답: 매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요.
출처: (없음)
```

- **10분:** 답이 든 `refund.md#1`은 뜻으로 찾기에서 4등이라, 5강의 모델은 이 조각을 보지 못했어요. 이제는 이 조각만 넘어가서 맞는 답이 와요. 답 글자는 컴퓨터마다 다를 수 있어요. 출처가 `refund.md#1`이고 `[확인 필요]`가 없으면 잘 이어진 거예요.
- **애기:** 1점을 받은 유모차 조각만 넘어가서 답이 맞게 왔어요. 이 조각까지 0점이면 "없음" 문장으로 답해요. 점수 1점 차이로 답이 갈리니, 이런 질문은 7강의 평가셋에 넣어 두고 지켜봐요.
- **아이스크림:** 매뉴얼에 없는 메뉴라 후보가 모두 0점이에요. 모델에게 답을 시키지 않고 "없음" 문장으로 답해요. 5강에서는 상관없는 조각 3개가 그대로 넘어갔어요.

모델이 매긴 점수가 늘 맞지는 않아요. "주차할 곳 있어요?"도 매뉴얼에 없는데, 노트북 작업 시간을 안내한 `seats.md#2`가 1점을 받아 넘어갔어요. 그래도 답은 "없음"으로 왔어요. 0점을 빼는 일이 첫째 거름이고, 5강의 지시가 둘째 거름이에요.

`questions`에 "스콘"과 "2만 원"을 더해서 전과 뒤를 견줘 봐요. 7강과 8강은 앞에서 받은 답과 견주기 쉽게 5강의 `answer()`를 그대로 써요. 내 서비스에 붙일 때는 이 파일의 `find()`와 `answer()`를 써요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `WHERE source = %s ORDER BY embedding <=> %s` | 꼬리표로 거른 뒤 뜻으로 찾기 |
| `CREATE EXTENSION pg_trgm` | 글자 세 개씩 비교하는 확장 켜기 |
| `word_similarity(질문, content)` | 질문 글자가 조각에 얼마나 들어 있는지(0~1) |
| `1 / (60 + 순위)`를 더하기 | RRF로 여러 검색 결과 섞기 |
| `rerank(question, rows, keep=3)` | 모델이 0~3점을 매겨 다시 줄 세우기 |
| `(row[1], row[2], row[3], None)` | 섞은 줄을 `build_prompt()`의 칸 순서로 바꾸기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `psycopg.errors.UndefinedFunction: function word_similarity(unknown, text) does not exist` | `pg_trgm` 확장을 켜지 않았어요 | psql에서 `CREATE EXTENSION pg_trgm;` |
| 거른 뒤로 맞는 조각이 하나도 안 나와요 | 범위를 너무 좁혔거나 `source` 이름이 틀렸어요(`allergy` 대신 `allergy.md`) | `SELECT DISTINCT source FROM chunks;`로 이름을 확인해요 |
| 글자로 찾기 결과가 늘 비어 있어요 | 기준 0.3이 너무 높거나, 질문이 길어 글자가 흩어졌어요 | 기준을 낮추거나 질문에서 핵심 낱말만 넘겨요 |
| 출처가 `2#allergy.md`처럼 뒤집혀 나와요 | `rrf()`의 줄을 `build_prompt()`에 그대로 넘겼어요 | `hybrid_rag.py`의 `find()`처럼 `id`를 빼고 칸을 맞춰요 |
| 리랭크가 너무 느려요 | 후보 수만큼 모델을 불러요 | 후보를 5개 안으로 줄이고, 꼭 필요한 질문에만 써요 |
| `error: Failed to spawn: filter.py` | `src/`를 빼고 쳤거나 `llm-cafe`가 아닌 폴더에서 쳤어요 | `llm-cafe` 폴더에서 `uv run src/filter.py`로 쳐요 |
| `store.py`가 `IndexError: list index out of range`로 멈춰요 | `src`의 한 칸 위에 `data/manual`이 없어서 조각을 하나도 못 읽었어요 | `llm-cafe` 안에 `src`와 `data`를 나란히 둬요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
docker start vdb
uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 150-search-quality
```

- 질문은 실제로 돌려 보고 골랐어요(2026-12-21). 뜻으로 찾기가 틀리고 글자로 찾기가 맞는 질문(스콘, 2만 원, 테라스, 10분), 반대 질문(라스트 오더, 도장 유효기간, 영수증 없어도 환불)이 둘 다 나와요.
- 나머지 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요.
- 임베딩은 Docker Hub `ai/qwen3-embedding:0.6b-q8_0` GGUF로 만든 `qwen3-embedding:0.6b`, 저장소는 `pgvector/pgvector:pg18`(pgvector 1.0.0, PostgreSQL 18.7, `pg_trgm` 포함)이에요.
- PostgreSQL 전문 검색(`to_tsvector`)은 한국어 형태소를 나누지 못해서 쓰지 않았어요. 한국어 형태소 분석기, BM25, 리랭크 전용 모델(크로스 인코더), 질문 바꿔 쓰기(쿼리 확장)는 6강에서 다루지 않아요. 덱의 "실제 상황"에서 이름만 소개해요.

슬라이드에만 쓰는 출력(`show_trgm`과 "라스트 오더" 점수, "10분"의 RRF 점수, 거리와 글자 점수, 틀린 `source` 이름, `pg_trgm`이 없는 데이터베이스의 오류, 저장된 `source` 이름)은 `tools/gen_slides_extra.py`가 `tools/out/150-05.txt`~`150-11.txt`로 받아요(150-08은 비워 뒀어요). 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides search-quality-slides.html
node ../tools/export.js slides search-quality-slides.pdf
```

- 150-06에서 "10분"의 RRF 점수는 단체 주문 조각 0.03252, 환불 조각 0.03202로 같지 않았어요(뜻으로 1등·글자로 2등과 뜻으로 4등·글자로 1등). 덱은 실제 점수대로 설명해요.
- 리랭크에 걸리는 시간은 다른 작업이 같은 Ollama를 함께 쓰는 중이라 재지 않았어요. 덱은 질문 하나에 부르는 횟수(임베딩 1번, SQL 2번, 모델 5번)로 보여 줘요. Mac에서 `time uv run src/rerank_demo.py`로 재서 숫자를 더할 수 있어요.
- 150-04(`rerank_demo.py`)와 150-12(`hybrid_rag.py`)는 2026-12-23 M1 Max의 Ollama 0.40.25와 라이브러리 모델로 받았어요. 두 번 돌린 출력이 글자까지 같았어요. 클라우드 작업 컴퓨터에서 받은 점수는 10분 질문의 `refund.md#1`이 3점, 애기 질문의 `seats.md#3`이 0점이었고 나머지는 같았어요.
- 150-10은 `pg_trgm`을 켜지 않은 임시 데이터베이스 `tmp150_notrgm`을 만들어 받고, 받은 뒤 지웠어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: RAG 5강 · 찾은 조각으로 출처 달아 답하기](../149-rag-answer) · [커리큘럼](../README.md) · [다음: RAG 7강 · RAG 평가하기 →](../151-rag-eval)

<!-- /curriculum:nav -->
