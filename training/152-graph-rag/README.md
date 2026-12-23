# RAG 8강 · 그래프 RAG

> 벡터 RAG는 질문과 비슷한 조각 3개를 가져와요. 그런데 "우유가 들어간 메뉴를 모두", "밀과 달걀이 둘 다 들어간 메뉴"처럼 여러 문서에 흩어진 사실을 빠짐없이 모아야 하는 질문은 조각 3개에 다 들어온다는 보장이 없어요. 이 강의에서는 모델이 매뉴얼에서 (메뉴, 관계, 재료) 사실을 뽑게 하고, 그 사실을 그래프 데이터베이스 Neo4j에 넣어 Cypher로 정확히 꺼내요. 꺼낸 사실로 답하게 한 뒤, 같은 질문을 5강의 벡터 RAG와 나란히 비교하고, 언제 그래프까지 켤 만한지 정해요. LLM 5강의 구조화 출력과 RAG 5강의 `answer()`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/152-graph-rag/graph-rag-slides.html) · [PDF 받기](https://axroadmap.com/decks/152-graph-rag/graph-rag-slides.pdf) | [RAG 7강 · RAG 평가하기](../151-rag-eval) | [도구 호출과 MCP 1강 · 도구 호출 직접 짜기](../153-tool-calling) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 노드(점), 관계(선), 라벨(`Menu`, `Ingredient`)로 사실을 그래프로 그려요.
- 공식 `neo4j` 이미지로 Neo4j를 켜고 `cypher-shell`에서 `CREATE`와 `MATCH`를 써요.
- 모델에게 Pydantic 스키마로 (메뉴, 관계, 재료) 사실을 뽑게 하고, `MERGE`로 그래프에 넣어요.
- `(m:Menu)-[:CONTAINS]->(:Ingredient {name: '우유'})` 같은 패턴으로 "모두", "둘 다" 질문에 답해요.
- 손님 질문에서 재료를 골라 그래프에 묻고, 꺼낸 사실로 답하게 해요.
- 벡터 RAG, SQL 표와 어떤 질문에서 갈리는지, 그래프 RAG가 어디서 틀릴 수 있는지 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `docker run -e -p -v` | Docker와 데이터베이스 6강 |
| Pydantic, `Literal`, `format=스키마` | LLM API와 프롬프팅 5강 |
| `answer()`, 정해 둔 "없음" 문장 | 5강 |
| 4강의 `vdb` 컨테이너와 `chunks` 표 | 4강 |

실습 5번은 `vdb`에도 붙어요. `docker start vdb`로 켜고, `chunks` 표가 없으면 실습 첫머리대로 파일을 둔 뒤 `uv run src/store.py`를 먼저 실행해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | "모두 알려 주세요"와 조각 3개, 표와 그래프, 오늘 만들 흐름 |
| 2 · Neo4j 켜기 | 6~7 | 공식 이미지와 `NEO4J_AUTH`, 7474와 7687(`curl`로 본 정보) |
| 3 · Cypher 맛보기 | 8~10 | 점·라벨·속성·선 읽기, `toy.cypher`의 `CREATE`와 `MATCH`, `CREATE`와 `MERGE` 두 번씩 |
| 4 · 모델로 사실 뽑기 | 11~13 | `Fact(menu, relation, ingredient)`, 뽑은 사실 11개, 매뉴얼과 맞춰 보기 |
| 5 · 그래프에 넣고 묻기 | 14~17 | `MERGE`와 `$` 값, 관계에 출처 달기, 그래프 전체 그림, "모두"와 "둘 다" 질문 |
| 6 · 벡터 RAG와 비교 | 18~24 | 질문에서 재료 고르기, `OPTIONAL MATCH`, 벡터 RAG와 나란히, 흩어진 메뉴와 조각 3개, 재료의 재료, 선이 없는 치즈 케이크, 규칙을 뺐을 때 지어낸 판단 |
| 7 · 막히는 곳 | 25~26 | `AuthError`, 소문자 관계 이름의 0줄 |
| 8 · 실제 상황 | 27~28 | 사람과 부서·부품과 공급처·규정끼리의 연결, 벡터 RAG와 언제 나눠 쓰나 |
| 정리 | 29~31 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```
allergy.md 조각 ──모델이 뽑기──▶ (라떼)-[들어감]->(우유), (라떼)-[바꿀 수 있음]->(귀리 음료), …
                                         │ MERGE
                                         ▼
                                   Neo4j 그래프
                                         │ MATCH (m:Menu)-[:CONTAINS]->(:Ingredient {name: '우유'})
                                         ▼
                              사실 목록 (출처 포함) ──모델이 답하기──▶ 손님에게 할 말
```

- **그래프**는 점(노드)과 선(관계)으로 사실을 담아요. 점에는 `Menu`, `Ingredient` 같은 라벨과 `name` 같은 속성이 붙고, 선에는 `CONTAINS` 같은 이름과 `source` 같은 속성이 붙어요.
- **Cypher**는 그래프에 묻는 말이에요. `(m:Menu)-[:CONTAINS]->(i:Ingredient)`처럼 그림 모양 그대로 패턴을 쓰면, 그 모양에 맞는 점과 선을 모두 찾아요.
- **그래프 RAG**는 문서를 미리 사실로 바꿔 두고, 질문이 오면 사실을 꺼내 답하게 해요. "모두", "몇 개", "둘 다" 질문에 빠짐없이 답하기 좋아요. 대신 사실을 뽑는 단계에서 모델이 놓치거나 잘못 뽑으면 그래프도 틀려요.
- 그래프에 선이 없다는 것은 "매뉴얼에 적혀 있지 않다"는 뜻이지 "들어가지 않는다"는 뜻이 아니에요. 치즈 케이크에 우유 선이 없다고 우유가 없다고 답하면 안 돼요.

## 실습

파일은 [1강](../145-why-rag)에서 정한 대로 둬요. `llm-cafe` 안에 `src`와 `data`를 나란히 두고, `llm-cafe` 폴더에서 `uv run src/파일.py`로 쳐요.

이 강의 폴더의 [src](./src)에 든 파일을 모두 `llm-cafe/src`에 넣고, 같은 이름은 덮어써요. [data](./data)는 1강에서 받은 것과 같아서 없을 때만 넣어요. 이 강의에서 쓰는 파일만 그리면 이런 모양이에요.

```
llm-cafe/
├── data/
│   └── manual/          매뉴얼 여섯 개
└── src/
    ├── chunks.py, store.py, search.py     5강과 같아요
    ├── rag.py                             5강과 같아요. 덮어쓰면 7강에서 고친 지시 한 줄은 빠져요
    ├── toy.cypher                         실습 2
    ├── extract.py                         실습 3
    ├── load.py, graph_ask.py              실습 4
    ├── graph_rag.py                       실습 5
    └── many_cards.py, hops.cypher         실습 6
```

```bash
uv add neo4j
```

### 1. Neo4j 켜기

Docker Hub의 공식 이미지 `neo4j`를 써요. `NEO4J_AUTH`로 처음 비밀번호를 정해요. 비밀번호는 8글자 이상이어야 해요.

```bash
docker run -d --name graph -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/cafe12345 -v graph-data:/data neo4j:2026.11
```

- 7474번은 브라우저 화면이에요. `http://localhost:7474`를 열고 같은 계정으로 들어가면 그래프를 그림으로 볼 수 있어요.
- 7687번은 프로그램이 붙는 곳이에요(`bolt://localhost:7687`).

### 2. Cypher 맛보기

[src/toy.cypher](./src/toy.cypher)를 `cypher-shell`에 붙여 넣어요. `--format plain`을 빼면 같은 결과가 표 모양으로 나와요.

```bash
docker exec -it graph cypher-shell -u neo4j -p cafe12345 --format plain
```

```
CREATE (:Menu {name: '라떼'})-[:CONTAINS]->(:Ingredient {name: '우유'});
CREATE (:Menu {name: '바닐라 라떼'});
MATCH (m:Menu {name: '바닐라 라떼'}), (i:Ingredient {name: '우유'})
CREATE (m)-[:CONTAINS]->(i);

MATCH (m:Menu)-[:CONTAINS]->(i:Ingredient {name: '우유'})
RETURN m.name AS menu, i.name AS ingredient;

MATCH (n) DETACH DELETE n;
```

```
menu, ingredient
"라떼", "우유"
"바닐라 라떼", "우유"
```

- `( )`는 점, `-[ ]->`는 화살표가 있는 선이에요. `:Menu`는 라벨, `{name: '라떼'}`는 속성이에요.
- 세 번째 문장은 이미 있는 두 점을 `MATCH`로 찾아 그 사이에 선만 새로 그어요. 그래서 라떼와 바닐라 라떼가 모두 나왔어요.
- `DETACH DELETE`는 점과 그 점에 붙은 선을 함께 지워요. `:exit`로 나와요.

### 3. 모델로 사실 뽑기

[src/extract.py](./src/extract.py)는 알레르기 안내 조각마다 모델에게 사실 목록을 받아요. 관계는 세 가지로만 고를 수 있게 막아요.

```python
class Fact(BaseModel):
    menu: str
    relation: Literal["들어감", "섞일 수 있음", "바꿀 수 있음"]
    ingredient: str
```

`Facts`는 이 `Fact`를 목록으로 담아요. `format`에는 `Facts`의 스키마를 넘겨요.

```bash
uv run src/extract.py
```

```
== allergy.md#1 ==
  (라떼) -[들어감]-> (우유)
  (바닐라 라떼) -[들어감]-> (우유)
  (라떼) -[바꿀 수 있음]-> (귀리 음료)
  (바닐라 라떼) -[바꿀 수 있음]-> (귀리 음료)
== allergy.md#2 ==
  (치즈 케이크) -[들어감]-> (밀)
  (치즈 케이크) -[들어감]-> (달걀)
  (스콘) -[들어감]-> (밀)
  (스콘) -[들어감]-> (달걀)
  (아몬드 쿠키) -[들어감]-> (견과류)
== allergy.md#3 ==
  (레몬 에이드) -[섞일 수 있음]-> (우유)
  (아메리카노) -[섞일 수 있음]-> (우유)
```

세 조각에서 사실 11개를 뽑았어요. 매뉴얼과 하나하나 맞춰 보면 빠진 것도, 지어낸 것도 없어요. 문서가 많아지면 이렇게 사람이 다 맞춰 볼 수 없으니, 7강처럼 몇 조각을 골라 평가셋으로 만들어 재요.

### 4. 그래프에 넣고 묻기

[src/load.py](./src/load.py)는 뽑은 사실을 `MERGE`로 넣어요. `MERGE`는 같은 점이나 선이 이미 있으면 새로 만들지 않아요. "우유"가 두 번 나와도 점은 하나예요.

```python
driver.execute_query(
    f"""MERGE (m:Menu {{name: $menu}})
        MERGE (i:Ingredient {{name: $ingredient}})
        MERGE (m)-[r:{REL[fact.relation]}]->(i)
        SET r.source = $source""",
    menu=fact.menu, ingredient=fact.ingredient, source=source,
)
```

- `$menu`처럼 `$`가 붙은 자리에는 값이 따로 들어가요. 4강의 `%s`와 같은 까닭으로 값을 문장에 직접 끼우지 않아요. 관계 이름은 `$`로 넘길 수 없어서 `REL` 딕셔너리로 정해 둔 세 가지(`CONTAINS`, `MAY_CONTAIN`, `CAN_SWAP`) 중에서만 골라 넣어요.
- 선마다 `source`(어느 조각에서 뽑았는지)를 달아 출처로 써요. 같은 사실이 두 조각에서 나오면 선은 하나고, `source`는 나중 조각으로 덮여요. 이 매뉴얼은 조각마다 사실이 달라서 괜찮지만, 문서가 겹치면 출처를 목록으로 모아야 해요.
- f-string 안의 `{{ }}`는 중괄호 글자 그대로를 뜻해요. Cypher의 `{name: $menu}`가 f-string의 `{ }`로 읽히지 않게 두 번 써요.

```bash
uv run src/load.py
```

`넣은 사실: 11 / 메뉴 수: 7`이 찍혀요.

[src/graph_ask.py](./src/graph_ask.py)는 세 가지 질문을 Cypher로 물어요.

```
MATCH (:Ingredient {name: '밀'})<-[:CONTAINS]-(m:Menu)-[:CONTAINS]->(:Ingredient {name: '달걀'})
RETURN m.name AS menu
```

"밀로 가는 선과 달걀로 가는 선을 둘 다 가진 메뉴"를 그림 모양 그대로 썼어요.

```bash
uv run src/graph_ask.py
```

```
== 우유가 들어가거나 섞일 수 있는 메뉴 ==
  {'menu': '라떼', 'relation': 'CONTAINS', 'source': 'allergy.md#1'}
  {'menu': '바닐라 라떼', 'relation': 'CONTAINS', 'source': 'allergy.md#1'}
  {'menu': '레몬 에이드', 'relation': 'MAY_CONTAIN', 'source': 'allergy.md#3'}
  {'menu': '아메리카노', 'relation': 'MAY_CONTAIN', 'source': 'allergy.md#3'}

== 우유 대신 바꿀 수 있는 메뉴 ==
  {'menu': '라떼', 'swap': '귀리 음료', 'source': 'allergy.md#1'}
  {'menu': '바닐라 라떼', 'swap': '귀리 음료', 'source': 'allergy.md#1'}

== 밀과 달걀이 모두 들어간 메뉴 ==
  {'menu': '치즈 케이크'}
  {'menu': '스콘'}
```

모델을 부르지 않고 데이터베이스가 찾은 결과라서, 몇 번을 물어도 같은 목록이 나와요.

### 5. 그래프 RAG와 벡터 RAG 비교

[src/graph_rag.py](./src/graph_rag.py)는 같은 질문을 두 방법으로 답해요. 벡터 RAG는 5강의 `answer()`예요. 그래프 RAG는 세 단계를 거쳐요.

첫째, 질문에서 재료를 골라요. 모델이 아무 이름이나 적지 못하게, 그래프에 있는 재료 다섯과 "없음" 가운데서만 고르게 막아요.

```python
class Pick(BaseModel):
    ingredient: Literal["우유", "귀리 음료", "밀", "달걀", "견과류", "없음"]
```

"없음"이면 그래프에 묻지 않고 5강에서 정한 "없음" 문장으로 답해요. 매뉴얼에 새우 이야기가 없는데 비슷한 재료를 골라 답하면 위험하니까요. 지시에도 바꿔 고르지 말라고 적었지만, M1 Max에서 새우 질문을 넣으니 모델이 "달걀"을 골랐어요. 그래서 `compare()`는 `ingredient not in question`도 함께 봐요. 고른 이름이 손님 질문에 없는 낱말이면 "없음"과 똑같이 답해요.

둘째, `graph_facts(재료)`로 그 재료와 이어진 메뉴를 꺼내고, 그 메뉴에서 한 칸 더 건너 바꿀 수 있는 재료까지 따라가요.

```python
cypher = """
    MATCH (m:Menu)-[r]->(:Ingredient {name: $ingredient})
    OPTIONAL MATCH (m)-[s:CAN_SWAP]->(alt:Ingredient)
    RETURN m.name AS menu, type(r) AS relation, r.source AS source,
           alt.name AS swap, s.source AS swap_source
    ORDER BY menu"""
```

`OPTIONAL MATCH`는 바꿀 재료가 없는 메뉴도 빼지 않고 남겨요. 셋째, 꺼낸 사실로 모델이 답을 쓰고, 그 뒤에 코드가 "매뉴얼에 적힌 메뉴만 알려 드려요. 다른 메뉴는 직원에게 확인해 주세요."를 붙여요. 치즈 케이크처럼 매뉴얼이 우유를 적지 않은 메뉴가 있어서, 모델에게 맡기지 않고 늘 붙게 했어요.

질문 세 개를 차례로 물어요. 아래는 M1 Max에서 받은 첫 질문의 출력이에요.

```bash
uv run src/graph_rag.py
```

```
질문: 우유 알레르기가 있어요. 조심해야 할 메뉴를 모두 알려 주세요.

== 벡터 RAG (5강) ==
레몬 에이드와 아메리카노는 주요 알레르기 재료가 없지만, 같은 작업대에서 우유를 다뤄서 아주 적은 양이 섞일 수 있어요. 라떼와 바닐라 라떼에는 우유가 들어가 있어요. sources: ['allergy.md#3', 'allergy.md#1']
출처: allergy.md#3, allergy.md#1

고른 재료: 우유
== 그래프에서 꺼낸 사실 ==
  라떼 -[들어감]-> 우유 (allergy.md#1)
  라떼 -[바꿀 수 있음]-> 귀리 음료 (allergy.md#1)
  레몬 에이드 -[섞일 수 있음]-> 우유 (allergy.md#3)
  바닐라 라떼 -[들어감]-> 우유 (allergy.md#1)
  바닐라 라떼 -[바꿀 수 있음]-> 귀리 음료 (allergy.md#1)
  아메리카노 -[섞일 수 있음]-> 우유 (allergy.md#3)

== 그래프 RAG ==
라떼, 바닐라 라떼는 우유를 들어가므로 조심해야 해요. 귀리 음료로 바꿀 수 있어요. 레몬 에이드와 아메리카노는 우유와 섞일 수 있어요.
매뉴얼에 적힌 메뉴만 알려 드려요. 다른 메뉴는 직원에게 확인해 주세요.
```

- 이 매뉴얼에서는 두 방법 모두 네 메뉴를 다 찾았어요. 알레르기 사실이 한 파일의 세 조각에 모여 있어서, 벡터 검색의 3개 안에 다 들어왔기 때문이에요.
- 그래프 RAG 답은 사실에 있는 것만 말했지만 "우유를 들어가므로"처럼 조사가 어색해요. 벡터 RAG 답에는 5강에서 본 `sources:`가 또 섞였어요. 7강에서 고친 지시 한 줄은 이 폴더의 `rag.py`에는 아직 넣지 않았어요.

둘째 질문은 견과류예요. "견과류"를 골라 `아몬드 쿠키 -[들어감]-> 견과류 (allergy.md#2)` 한 줄을 꺼냈고, 답도 아몬드 쿠키를 짚었어요. 그런데 답이 "포함합니다", "먹을 수 없습니다"처럼 해요체가 아니고 세 문장을 넘겨 네 문장이에요. 작은 모델은 지시가 많아지면 몇 개를 놓쳐요.

셋째 질문은 새우예요. `고른 재료: 달걀`이 찍히고 바로 "매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요."로 끝나요. 앞의 확인이 없을 때는 달걀이 든 스콘과 치즈 케이크를 꺼내 놓고 "새우 알레르기가 있으시면 조심해야 할 메뉴는 없습니다."라고 답했어요. 매뉴얼에는 새우 이야기가 아예 없으니 손님이 믿으면 위험한 말이에요. 대신 이 확인은 손님이 "호두"처럼 다른 낱말로 물어도 "없음"으로 답해요. 그런 낱말이 많으면 손님 말과 재료 이름을 잇는 표를 따로 둬요.

### 6. 언제 그래프까지 켜나

메뉴 설명이 카드 한 장에 하나씩 흩어져 있다고 해 봐요. [src/many_cards.py](./src/many_cards.py)는 찾기가 완벽해서 우유가 든 카드만 앞에 온다고 치고, 조각 몇 개로 메뉴를 몇 개까지 볼 수 있는지 세요. 모델은 부르지 않아요.

```bash
uv run src/many_cards.py
```

```
조각 3개를 넘기면: 3/6개 (라떼, 바닐라 라떼, 카페 모카)
조각 5개를 넘기면: 5/6개 (라떼, 바닐라 라떼, 카페 모카, 밀크티, 딸기 스무디)
사실에서 꺼내면: 6/6개 (라떼, 바닐라 라떼, 카페 모카, 밀크티, 딸기 스무디, 고구마 라떼)
```

아무리 잘 찾아도 넘긴 조각 수보다 많은 메뉴는 못 봐요. 사실로 뽑아 두면 뽑힌 메뉴는 모두 나와요. 뽑는 단계에서 놓친 메뉴는 여기서도 빠져요.

그런데 이 질문은 표로도 풀려요. 사실을 PostgreSQL 표에 담으면 "우유가 든 메뉴"는 `WHERE`, "밀과 달걀이 둘 다"는 `GROUP BY`와 `HAVING count(*) = 2`로 나와요. 그래프가 편해지는 자리는 몇 칸을 건너야 하는지 모를 때예요. [src/hops.cypher](./src/hops.cypher)는 초코 케이크 → 초콜릿 크림 → 생크림 → 우유처럼 재료의 재료가 이어진 메뉴를 하나 더해요. 실습 2처럼 `cypher-shell`에 붙여 넣어요. `load.py`를 다시 돌리면 이 메뉴는 지워져요.

```
MATCH (m:Menu)-[:CONTAINS]->{1,10}(:Ingredient {name: '우유'})
RETURN m.name AS menu ORDER BY menu;
```

`{1,10}`은 이 선을 한 칸부터 열 칸까지 따라가라는 뜻이에요. 파일에는 한 칸만 보는 질문이 먼저 있어서 목록이 두 번 나와요.

```
menu
"라떼"
"바닐라 라떼"
menu
"라떼"
"바닐라 라떼"
"초코 케이크"
```

한 칸만 보면 라떼와 바닐라 라떼 둘이고, `{1,10}`으로 쓰면 초코 케이크까지 셋이에요.

| 질문 | SQL 표 | 그래프 |
| --- | --- | --- |
| 우유가 든 메뉴를 모두 | `WHERE` 한 줄 | 한 칸 패턴 |
| 밀과 달걀이 둘 다 든 메뉴 | `GROUP BY`와 `HAVING` | 선 두 개 패턴 |
| 재료의 재료까지 따라가면 우유가 나오는 메뉴 | 표를 되풀이해 이어 붙이는 `WITH RECURSIVE` | 선 뒤에 `{1,10}` |

위 두 줄 같은 질문뿐이면 이미 켜 둔 PostgreSQL에 사실 표를 하나 두는 것으로 충분해요. 셋째 줄 같은 질문이 자주 나올 때 Neo4j를 켜요.

### 7. 그래프 RAG도 지어내요

`graph_answer()`의 지시에는 "[사실]에 없는 말(안전하다, 괜찮다 같은 판단)은 쓰지 않아요. 표나 꾸밈 없이 세 문장 안으로 써요."라는 줄이 있어요. 두 규칙이 든 이 줄을 빼고 우유 질문을 다시 물으니 표가 섞인 긴 답이 왔어요. 문제가 되는 줄만 옮기면 이래요.

```
다음 메뉴들은 **우유 대신 귀리 음료**로 바꿀 수 있어 안전합니다:
귀리 음료는 우유를 대체하는 안전한 선택이며, 알레르기 반응을 유발하지 않습니다.
| 레몬 에이드 | 우유와 섞일 수 있음 | 우유 없이 섭취 (대신 귀리 음료 추천) |
```

사실 목록은 정확했는데, 모델이 "귀리 음료는 알레르기 반응을 유발하지 않습니다", "레몬 에이드도 귀리 음료 추천"처럼 사실에 없는 판단을 덧붙였어요. 알레르기처럼 손님 몸에 닿는 답에서는 위험한 말이에요. 그래프가 사실을 정확히 꺼내 줘도, 마지막에 말을 만드는 건 모델이에요. 지시로 막고, 7강처럼 심판과 사람이 다시 봐요.

두 규칙을 함께 뺐으니 어느 쪽 탓인지는 짐작만 할 수 있어요. 답이 길어진 것은 "세 문장 안으로"가, 판단이 붙은 것은 "없는 말은 쓰지 않아요"가 빠진 탓일 거예요. 갈라 보려면 7강처럼 한 문장씩 빼고 다시 물어요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `CREATE (:Menu {name: '라떼'})-[:CONTAINS]->(:Ingredient {name: '우유'})` | 점 두 개와 선 하나 만들기 |
| `MATCH (m:Menu)-[:CONTAINS]->(i) RETURN m.name` | 패턴에 맞는 것 찾기 |
| `MERGE (m:Menu {name: $menu})` | 없을 때만 만들기 |
| `OPTIONAL MATCH …` | 맞는 게 없어도 앞의 결과를 남기기 |
| `-[:CONTAINS]->{1,10}` | 같은 선을 한 칸부터 열 칸까지 따라가기 |
| `MATCH (n) DETACH DELETE n` | 모두 지우기 |
| `GraphDatabase.driver(URI, auth=…)`, `driver.execute_query(cypher, 이름=값)` | 파이썬에서 Neo4j에 묻기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `neo4j.exceptions.AuthError: {neo4j_code: Neo.ClientError.Security.Unauthorized} {message: The client is unauthorized due to authentication failure.} {gql_status` | 비밀번호가 `NEO4J_AUTH`와 달라요 | `AUTH`를 맞춰요. 볼륨에 처음 정한 비밀번호가 남아 있으면 `NEO4J_AUTH`를 바꿔도 그대로예요 |
| `docker logs graph`에 `Invalid value for password` | 비밀번호가 8글자보다 짧아요 | 8글자 이상으로 다시 켜요 |
| 같은 메뉴가 두 개씩 생겨요 | `MERGE` 대신 `CREATE`로 넣었어요 | 다 지우고 `MERGE`로 다시 넣어요 |
| "라떼"와 "카페 라떼"가 다른 점이 돼요 | 모델이 이름을 다르게 뽑았어요 | 뽑기 지시에 "자료에 적힌 낱말 그대로"를 넣고, 같은 것을 하나로 맞추는 표를 둬요 |
| 우유 선이 없는 메뉴를 "우유 없음"이라고 답해요 | 선이 없는 것과 재료가 없는 것을 같게 봤어요 | `graph_answer()`의 `GUIDE`처럼 답 뒤에 안내 문장을 코드로 붙여요 |
| `graph_rag.py`가 `psycopg.OperationalError: connection failed`로 멈춰요 | `graph`만 켜고 `vdb`는 켜지 않았어요 | `docker start vdb` |
| 질문을 바꿔도 같은 재료의 메뉴만 나와요 | 재료를 코드에 적어 뒀어요 | `pick_ingredient(question)`이 고른 재료를 넘겨요 |
| `Failed to spawn: extract.py`나 `FileNotFoundError: … data/manual/allergy.md` | `src/`를 빼고 쳤거나, `src` 옆에 `data`가 없어요 | `src`와 `data`를 나란히 두고 `llm-cafe`에서 `uv run src/extract.py`로 쳐요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
docker start vdb
docker run -d --name graph -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/cafe12345 -v graph-data:/data neo4j:2026.11
uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic --with neo4j tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 152-graph-rag
python3 tools/gen_slides_extra.py   # gen_responses.py로 그래프를 채운 뒤
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides graph-rag-slides.html
node ../tools/export.js slides graph-rag-slides.pdf
```

- `gen_responses.py`는 152-06을 만들 때 `graph_rag.py`를 임시 폴더에 복사해 지시 한 줄(규칙 두 개)을 빼요.
- 152-05(우유), 152-15(견과류), 152-16(새우), 152-17(`hops.cypher`)은 2026-12-23 M1 Max의 Ollama 0.40.25(라이브러리 모델)와 `neo4j:2026.11` 컨테이너에서 받았어요. 이때 포트만 다른 번호로 바꿔 띄웠고 출력에는 포트가 나오지 않아요. 같은 명령을 두 번 돌린 답은 글자까지 같았어요. 6번의 SQL 세 가지는 PostgreSQL에서 돌려 확인했어요.
- 버전: 이미지 `neo4j:2026.11`(Neo4j Community 2026.11.0, 공식 이미지), 파이썬 `neo4j` 6.4.1, `pgvector/pgvector:pg18`, `ollama` 0.6.5, 서버 Ollama 0.40.25(2026-12-21). 나머지 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. @@REST@@
- 모델이 질문을 Cypher로 바꾸게 하기(Text2Cypher), 커뮤니티 요약을 만드는 Microsoft GraphRAG 방식, 그래프와 벡터를 한 데이터베이스에 두기(Neo4j 벡터 인덱스), LangChain의 그래프 도구는 8강에서 다루지 않아요. Text2Cypher는 모델이 쓴 쿼리를 그대로 실행하는 위험이 있어서, 여기서는 정해 둔 Cypher에 재료만 넘겨요.
- "현업에서는" 링크는 /ax/graph-rag예요. 슬라이드에만 쓰는 출력(그래프의 사실 11개와 출처, `CREATE`와 `MERGE` 두 번씩, 치즈 케이크의 선, 소문자 관계 이름, `curl localhost:7474`, `docker ps`)은 `tools/gen_slides_extra.py`가 `tools/out/152-08.txt`~`152-13.txt`로 받아요. 모델은 부르지 않아요. 그래프는 읽기만 하고, `CREATE`와 `MERGE` 비교는 연습용 라벨 `Practice`로 만든 뒤 `Practice` 노드만 지워요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.
- 덱의 "브라우저 화면"은 7474에 `curl`로 물은 정보로 대신했어요. 그래프 그림은 152-08에서 읽은 사실 11개로 그렸어요. 152-06에서 옮긴 줄은 이모지와 마크다운 표시를 빼고 글자만 옮겼어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: RAG 7강 · RAG 평가하기](../151-rag-eval) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 1강 · 도구 호출 직접 짜기 →](../153-tool-calling)

<!-- /curriculum:nav -->
