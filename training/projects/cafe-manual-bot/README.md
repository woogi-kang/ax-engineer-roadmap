# 매뉴얼에 답하는 봇

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| RAG | 응용 | 4시간 | RAG 1~8강 |

<!-- /curriculum:top -->

> 도자기 공방 "우리 공방"의 매뉴얼을 조각내 pgvector에 저장하고, 손님 질문에 출처를 달아 답하는 봇을 만들어요. 질문 10개로 채점해서 틀린 까닭을 찾고, 한 번에 하나씩 고치며 점수가 어떻게 움직이는지 적어요. 폴더 이름은 RAG 과목 내내 쓴 우리 카페 매뉴얼에서 따왔고, 이번에는 처음 보는 가게의 매뉴얼로 같은 봇을 처음부터 다시 만들어요. 공방과 매뉴얼, 질문은 모두 지어낸 연습 데이터예요.

## 완성하면

`chunks.py`가 매뉴얼을 자르고 `store.py`가 pgvector에 저장하면, `search.py`가 질문에 맞는 조각을 찾고 `rag.py`가 출처를 달아 답해요. `eval_bot.py`는 질문 10개로 채점해요.

![전체 흐름: 매뉴얼 4개를 chunks.py가 조각 15개로 자르고 store.py가 chunks 표에 저장해요. 질문이 오면 search.py가 조각을 3개까지 찾고, 조각이 있으면 rag.py가 답과 출처를 받아 check로 확인하고, 없으면 모델을 부르지 않고 없음으로 답해요. eval_bot.py가 질문 10개로 채점해요](./img/cafe-manual-bot-pipeline.png)

**기대 결과**
- 매뉴얼 4개를 60자씩 자르면 조각 16개, 문단으로 자르면 15개가 나오고, 표에도 그만큼 저장돼요.
- `check()`가 규칙을 어긴 답을 모두 잡아서 `시험 7/7`이 나와요.
- 처음 설정으로 채점하면 `답하기 5/10`이고, 세 가지를 고치면 `답하기 8/10`이 돼요. 문단으로 자르기는 점수를 올리지 못하고, 글자로 찾기는 맞던 질문 하나를 틀리게 해요.
- 7단계까지는 모델 없이 끝까지 가요. 8단계는 Ollama가 있는 사람만 해요.

**결과물**

| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `chunks.py`, `store.py` | `cafe-manual-bot/src/` | 매뉴얼을 자르고 표에 저장해요 |
| `search.py` | `cafe-manual-bot/src/` | 낱말로 찾기, 글자로 찾기 |
| `rag.py` | `cafe-manual-bot/src/` | 출처를 달아 답하고, 답을 코드로 확인해요 |
| `eval_bot.py` | `cafe-manual-bot/src/` | 질문 10개로 채점해요 |
| `scores.md` | `cafe-manual-bot/` | 무엇을 고쳤을 때 점수가 어떻게 바뀌었는지 적은 표 (직접 써요) |
| `ollama_bot.py` | `cafe-manual-bot/src/` | 임베딩과 진짜 모델로 바꾼 봇 (8단계를 한 사람만) |

7단계를 마치고 `uv run src/eval_bot.py`를 치면 맨 끝 표가 이렇게 나와요.

```text
== 글자로 찾기 ==
O 체험 한 번에 얼마예요? | 하루 체험은 한 사람에 35,000원이에요. | 찾은 조각: classes.md#1, classes.md#2, classes.md#3
O 초등학생도 물레 돌릴 수 있어요? | 물레는 초등학교 3학년부터 쓸 수 있어요. | 찾은 조각: classes.md#3, refund.md#1, studio.md#4
O 만든 컵은 언제 찾으러 가요? | 만든 날부터 4주쯤 지나면 찾아갈 수 있어요. | 찾은 조각: firing.md#1, firing.md#3, firing.md#4
X 굽다가 깨지면 어떻게 해요? | 매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요. | 찾은 조각: firing.md#4, classes.md#3, firing.md#2
O 택배비는 얼마예요? | 택배는 한 상자에 6,000원이에요. | 찾은 조각: firing.md#4
O 당일에 취소해도 환불돼요? | 체험은 당일에 취소하면 돌려드리지 않아요. | 찾은 조각: refund.md#1
O 월요일에 가도 돼요? | 월요일은 쉬어요. | 찾은 조각: studio.md#1, firing.md#1, studio.md#3
O 컵을 전자레인지에 돌려도 돼요? | 네, 금색 유약을 바른 그릇만 빼고 돌려도 돼요. | 찾은 조각: studio.md#3, refund.md#1, refund.md#2
O 주차할 곳 있어요? | 매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요. | 찾은 조각: (없음)
X 유약만 따로 살 수 있어요? | 네, 유약은 한 병에 8,000원이에요. | 찾은 조각: studio.md#3
찾기 7/8 · 없음 1/2 · 답하기 8/10
```

이 답은 AI가 쓴 문장이 아니에요. 받아서 쓰는 `fake_model.py`가 질문마다 사람이 적어 둔 답을 돌려줘요. 그래서 누가 돌려도 결과가 같고, 점수가 바뀌면 까닭은 내가 고친 코드에 있어요.

## 준비

- 도구: Docker와 uv를 써요. `docker --version`과 `uv --version`이 버전 번호를 찍으면 돼요. Ollama는 8단계에서만 써요.
- 컨테이너: [RAG 4강](../../148-pgvector)에서 만든 `vdb` 컨테이너를 켜요. `docker ps`의 `NAMES` 칸에 `vdb`가 보이면 켜진 거예요.

  ```bash
  docker start vdb
  ```

  `No such container`가 나오면 RAG 4강과 같은 명령으로 새로 만들어요. `docker logs --tail 3 vdb`에 `ready to accept connections`가 보일 때 다음으로 가요. `port is already allocated`가 나오면 5432번을 쓰는 다른 컨테이너(`my-pg` 등)를 `docker stop my-pg`로 끄고, `docker rm vdb` 뒤에 다시 쳐요.

  ```bash
  docker run -d --name vdb -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 -v vdb-data:/var/lib/postgresql pgvector/pgvector:pg18
  ```

- 데이터베이스: 이 프로젝트만 쓰는 `manual_bot`을 만들어요. RAG 강의에서 만든 `chunks` 표와 이름이 같아서, 따로 두지 않으면 `store.py`가 강의에서 저장한 표를 지워요. `CREATE DATABASE`가 찍히면 돼요.

  ```bash
  docker exec -it vdb psql -U postgres -c "CREATE DATABASE manual_bot;"
  ```

- 폴더: 새 프로젝트를 만들고 패키지를 넣어요. 명령은 모두 이 `cafe-manual-bot` 폴더에서 쳐요. `uv init`이 만든 `main.py`는 쓰지 않아요.

  ```bash
  uv init --no-package cafe-manual-bot
  cd cafe-manual-bot
  uv add "psycopg[binary]" pydantic
  mkdir -p src data/manual
  ```

- [시작 파일](./starter/) 열한 개를 받아요. 안에 든 `data`와 `src` 폴더를 `cafe-manual-bot` 폴더에 그대로 덮어써요.
- 매뉴얼: `data/manual/`에 네 개가 있어요. 고치지 않아요.
  - [classes.md](./starter/data/manual/classes.md): 수업과 예약
  - [firing.md](./starter/data/manual/firing.md): 가마와 작품 찾기
  - [refund.md](./starter/data/manual/refund.md): 취소와 환불
  - [studio.md](./starter/data/manual/studio.md): 공방 이용
- 받아서 그대로 쓰는 코드: `src/`에 두 개가 있어요.
  - [eval_set.py](./starter/src/eval_set.py): 채점 질문 10개와, 채점 코드를 시험하는 예시예요. 질문 두 개는 매뉴얼에 답이 없어요.
  - [fake_model.py](./starter/src/fake_model.py): 정해 둔 답만 돌려주는 가짜 모델이에요. 답이 없는 질문에 자료가 넘어오면 일부러 지어낸 답을 해요.
- 빈칸이 있는 코드: `src/`에 다섯 개가 있어요. 채울 자리에는 `# 1단계:`처럼 단계 번호를 적어 뒀어요.
  - [chunks.py](./starter/src/chunks.py): 1단계, 6단계
  - [store.py](./starter/src/store.py): 2단계, 7단계
  - [search.py](./starter/src/search.py): 3단계, 6단계, 7단계
  - [rag.py](./starter/src/rag.py): 4단계
  - [eval_bot.py](./starter/src/eval_bot.py): 5단계, 7단계
- 다 넣은 모양이에요.

  ```text
  cafe-manual-bot/
  ├── pyproject.toml
  ├── data/
  │   └── manual/     매뉴얼 네 개
  └── src/            파이썬 파일 일곱 개
  ```

- 확인한 환경: 이 글의 출력은 2026-12-23에 Python 3.14.1, psycopg 3.3.10, PostgreSQL 17.8, pgvector 0.8.6으로 돌린 값이에요. `vdb` 컨테이너는 PostgreSQL 18이라 같은 버전은 아니에요.

## 단계

### 1. 매뉴얼을 두 가지로 잘라요

**목표**: 같은 매뉴얼을 60자씩, 그리고 문단으로 잘라 무엇이 달라지는지 봐요.

**할 일**
1. `chunks.py`의 `split_fixed()`를 채워요. `size`글자씩 자르고, 앞 조각과 `overlap`글자를 겹쳐요.
2. `split_paragraphs()`를 채워요. 빈 줄로 나눈 문단 하나가 조각 하나예요.
3. 실행해서 두 방법의 조각 수와 둘째 조각을 비교해요.

   ```bash
   uv run src/chunks.py
   ```

**꼭 지킬 것**
- 조각마다 `source`(파일 이름), `title`(맨 윗줄 제목), `no`(1부터 매긴 번호), `content`(글)를 붙여요. 받은 `fixed_chunks()`와 같은 모양이에요.
- `split_paragraphs()`는 `# 수업과 예약` 같은 제목 줄을 조각으로 세지 않아요.
- `SPLIT`은 아직 고치지 않아요. 60자로 시작해서 6단계에서 바꿔요.

**완료 기준**
- 첫 줄이 `겹쳐 자르기: ['가나다라', '라마바사', '사아자차', '차']`예요.
- `60자씩: 조각 16개, 통째로 든 문장 17/29`와 `문단: 조각 15개, 통째로 든 문장 29/29`가 나와요.
- 60자로 자른 둘째 조각은 `려요.`로 시작하고, 문단으로 자른 둘째 조각은 `정규반은`으로 시작해요. 둘 다 `'no': 2`예요.

![classes.md를 자른 모습. 60자씩 자르면 둘째 조각이 "려요."로 시작해 "물레는 초등학"에서 끊기고, 문단으로 자르면 정규반 문단이 통째로 들어가요. 통째로 든 문장은 29개 가운데 17개와 29개예요](./img/cafe-manual-bot-chunks.png)

<details><summary>힌트</summary>

`split_fixed()`는 시작 자리를 `while`로 옮기며 `text[start:start + size]`를 담아요. 겹치려면 시작 자리를 `size`보다 `overlap`만큼 덜 옮겨요. 문단은 `text.split("\n\n")`으로 나눠요. 나눈 것 가운데 첫 번째는 제목이라, 조각은 두 번째부터예요. 번호는 `enumerate(…, start=1)`로 매겨요.

조각이 19개로 나오면 제목 줄 네 개를 조각으로 센 거예요. 16개면 빈 줄이 아니라 줄바꿈 하나에서 나눴어요. `studio.md`에는 두 줄짜리 문단이 하나 있어요.

</details>

다시 볼 강의: [문서 나누기](../../147-chunking)

### 2. 조각을 pgvector에 저장해요

**목표**: 조각을 `chunks` 표에 한 줄씩 넣고, 몇 번을 다시 돌려도 줄 수가 그대로인지 확인해요.

**할 일**
1. `store.py`에서 아래 모양의 `chunks` 표를 만들어요.

   | 열 | 타입 | 담는 것 |
   | --- | --- | --- |
   | `id` | `bigserial PRIMARY KEY` | 저절로 매기는 번호 |
   | `source` | `text` | 파일 이름 |
   | `title` | `text` | 제목 |
   | `no` | `int` | 파일 안 조각 번호 |
   | `content` | `text` | 조각 글 |
   | `embedding` | `vector(1024)` | 벡터 자리. 8단계까지 비워 둬요 |

2. 조각마다 `INSERT` 한 번으로 `embedding`을 뺀 네 칸을 채워요.
3. 두 번 이어서 실행해요.

   ```bash
   uv run src/store.py
   uv run src/store.py
   ```

4. 표를 직접 들여다봐요.

   ```bash
   docker exec -it vdb psql -U postgres -d manual_bot -c "SELECT source, title, count(*) FROM chunks GROUP BY source, title ORDER BY source;"
   ```

**꼭 지킬 것**
- 값은 `%s` 자리에 넣어요. f-string으로 SQL에 끼워 넣지 않아요.

**완료 기준**
- 두 번 모두 `조각 수: 16`, `저장한 줄: 16`, `벡터가 빈 줄: 16`이에요.
- psql 표의 `count`가 위에서부터 4, 5, 3, 4이고, `title` 칸에 한글 제목이 들어 있어요.

<details><summary>힌트</summary>

`relation "chunks" does not exist`가 나오면 아직 `CREATE TABLE`을 적지 않은 거예요. `type "vector" does not exist`면 `CREATE EXTENSION` 줄이 지워졌어요. 확장은 데이터베이스마다 한 번씩 켜요. 강의에서 켠 것은 `postgres` 데이터베이스라 `manual_bot`에서는 다시 켜야 해요.

`INSERT`에 적은 칸 이름의 순서와 뒤에 넣는 튜플의 순서를 맞춰요. 조각은 딕셔너리라 `chunk["source"]`처럼 꺼내요.

</details>

다시 볼 강의: [pgvector에 저장하고 찾기](../../148-pgvector), [파이썬에서 PostgreSQL 사용하기](../../44-python-postgres)

### 3. 낱말로 찾아요

**목표**: 질문 낱말이 많이 든 조각부터 세 개를 골라요. 모델도 벡터도 쓰지 않는 출발점이에요.

**할 일**
1. `search.py`의 `word_search()`를 채워요. 조각마다 질문 낱말이 몇 개 들어 있는지 세요.
2. 많이 든 순서로 세워 `k`개만 돌려줘요.
3. 실행해요.

   ```bash
   uv run src/search.py
   ```

**꼭 지킬 것**
- 낱말이 하나도 없는 조각은 결과에 넣지 않아요. 찾은 것이 없으면 빈 리스트예요.
- 낱말 수가 같으면 먼저 저장한 조각이 앞에 와요.
- 돌려주는 줄은 `(id, source, no, content)` 모양 그대로예요. 센 낱말 수는 빼요.

**완료 기준**
- "수업에 빠지면 어떻게 해요?"의 결과가 `refund.md#3`, `classes.md#3`, `firing.md#2` 순서예요.
- "택배비는 얼마예요?" 아래에는 아무 줄도 없어요. 매뉴얼에는 `택배로`라고 적혀 있어서 `택배비는`과 글자가 달라요.
- "주차할 곳 있어요?"에는 주차와 상관없는 조각 세 개가 나와요. 모두 `있어요`가 들어 있어서 걸렸어요. 여기서는 고치지 않고, 5단계에서 점수로 확인해요.

<details><summary>힌트</summary>

RAG 1강의 `[w for w in words if w in text]`가 조각에 든 낱말 리스트예요. 그 길이가 낱말 수예요. `(낱말 수, row)`로 담아 두고 낱말 수로만 정렬한 뒤 `row`만 꺼내요.

맨 위가 `refund.md#3`이 아니면 정렬이 빠졌거나 순서가 거꾸로예요. 둘째 줄에 `studio.md`가 나오면 `key` 없이 정렬한 거예요. `key=lambda pair: pair[0]`처럼 비교할 칸을 정해 줘요.

</details>

다시 볼 강의: [왜 RAG인가](../../145-why-rag), [정렬 (sorted, max, min)](../../22-python-sorting)

### 4. 출처를 달아 답하고 확인해요

**목표**: 찾은 조각을 프롬프트에 붙여 답과 출처를 받고, 규칙을 어긴 답을 코드로 잡아요.

**할 일**
1. `rag.py`의 `build_prompt()`에서 조각마다 아래 모양을 만들어 `docs`에 이어 붙여요.

   ```text
   <doc id="studio.md#1">
   화요일부터 일요일까지 …
   </doc>
   ```

2. `check()`를 채워요. 어긴 규칙마다 까닭을 한 줄씩 담아 돌려줘요.

   | 규칙 | 어긴 답 |
   | --- | --- |
   | 출처는 넘겨준 조각 안에서만 골라요 | `studio.md#1`을 줬는데 `studio.md#9`를 적었어요 |
   | 없다고 했으면 그 말만 해요 | "없음" 문장 뒤에 "아마 열 거예요."를 붙였어요 |
   | 답했으면 출처를 달아요 | 답은 있는데 `sources`가 비었어요 |
   | 출처는 `sources` 칸에만 적어요 | 답 글자에 `sources: studio.md#1`이 섞였어요 |

3. `answer()`를 채워요. 찾고, 프롬프트를 만들고, `chat()`으로 답을 받고, `check()`로 확인해요.
4. 실행해요.

   ```bash
   uv run src/rag.py
   ```

**꼭 지킬 것**
- 찾은 조각이 하나도 없으면 모델을 부르지 않고 `NOT_FOUND`로 답해요.
- 모델은 `fake_chat`이라고 직접 적지 말고 매개변수 `chat`으로 불러요. 그래야 8단계에서 진짜 모델로 바꿔 끼워요.

**완료 기준**
- `시험 7/7`이 나와요.
- "체험 한 번에 얼마예요?"의 출처가 `classes.md#1`이고, "택배비는 얼마예요?"는 "없음" 문장과 `(없음)`이에요.
- 맨 끝 "출처를 틀리게 적는 가짜 모델"에서 `가져오지 않은 출처를 적었어요: studio.md#99`가 잡혀요.
- "주차할 곳 있어요?"에는 `네, 공방 앞에 두 대까지 세울 수 있어요.`가 `classes.md#3` 출처와 함께 나오고, `[확인 필요]`는 붙지 않아요. 매뉴얼에 없는 지어낸 답이에요.

![check()가 잡는 답과 못 잡는 답. 넘겨주지 않은 출처를 적은 답은 잡지만, 넘겨준 조각을 출처로 달고 지어낸 주차 답은 규칙 네 가지를 모두 지나가요](./img/cafe-manual-bot-check.png)

<details><summary>힌트</summary>

출처는 여러 개일 수 있으니 하나씩 돌며 `not in given`인지 물어요. "그 말만 했는지"는 두 가지를 함께 물어요. `NOT_FOUND`가 답에 들어 있는지, 그리고 답이 `NOT_FOUND`와 똑같은지예요.

`chat()`이 돌려주는 것은 JSON 글자예요. `Answer.model_validate_json(…)`으로 바꿔요. `check()`에 넘길 `given`은 `names(rows)`예요.

`프롬프트에 <doc id=…> 자료나 [질문] 칸이 없어요`라는 `ValueError`가 나오면 가짜 모델이 자료를 못 찾은 거예요. `docs`에 붙인 모양을 보거나, 조각이 없는데도 모델을 불렀는지 봐요.

</details>

다시 볼 강의: [찾은 조각으로 출처 달아 답하기](../../149-rag-answer)

### 5. 질문 10개로 채점해요

**목표**: 답 문장을 눈으로 읽는 대신, 출처와 필수 낱말로 10개를 한 번에 채점해요.

**할 일**
1. `eval_bot.py`의 `found()`를 채워요. 찾은 조각 가운데 정답 파일이면서 필수 낱말이 든 조각이 있으면 `True`예요.
2. `right()`를 채워요. 답이 있는 질문은 출처와 필수 낱말을 함께 봐요. 답이 없는 질문은 `NOT_FOUND`와 똑같아야 맞아요.
3. 실행해요.

   ```bash
   uv run src/eval_bot.py
   ```

4. `cafe-manual-bot` 폴더에 `scores.md`를 만들고 첫 점수를 적어요. 아래 표에서 시작하면 돼요.

   ```markdown
   | 고친 것 | 찾기 | 없음 | 답하기 | 새로 맞은 질문 | 새로 틀린 질문 |
   | --- | --- | --- | --- | --- | --- |
   | 처음 (60자, 낱말로 찾기) | | | | | |
   ```

**꼭 지킬 것**
- 정답은 `eval_set.py`에 적힌 대로 파일 이름으로 비교해요. 조각 번호는 자르는 법을 바꾸면 달라져요.
- 출처가 여러 개면 그중 하나만 정답 파일이어도 맞은 것으로 세요.
- 점수가 낮아도 질문이나 필수 낱말을 고치지 않아요.

**완료 기준**
- `채점기 시험 11/11`과 `조각 16개, 질문 10개`가 나와요.
- 마지막 줄이 `찾기 5/8 · 없음 0/2 · 답하기 5/10`이에요.
- 틀린 다섯 질문은 택배비, 당일 취소, 월요일, 주차, 유약이에요.

<details><summary>힌트</summary>

`찾기`는 정답이 든 조각을 가져왔는지, `답하기`는 마지막 답이 맞았는지를 세요. 둘을 나눠 두면 어디를 고칠지 알 수 있어요. 지금은 답이 있는 질문의 `찾기` 다섯 개가 그대로 `답하기` 다섯 개라, 찾기부터 고치면 돼요.

출처 `studio.md#1`에서 파일 이름만 떼려면 `split("#")`으로 나눈 첫 칸을 써요. `채점기 시험`이 11/11이 아니면 `eval_set.py` 아래쪽 예시의 맨 끝 칸(`True`, `False`)과 내 함수의 답을 하나씩 비교해 봐요.

`없음 0/2`는 모델 탓처럼 보여도 찾기에서 시작됐어요. 이 가짜 모델은 상관없는 조각이라도 하나 받으면 꼭 지어내요. 가장 나쁜 모델을 가정한 셈이라, `없음` 점수는 상관없는 조각을 얼마나 걸러 냈는지를 보여 줘요.

</details>

다시 볼 강의: [RAG 평가하기](../../151-rag-eval)

### 6. 자르는 법과 찾을 낱말을 고쳐요

**목표**: 한 번에 하나만 바꾸고 다시 채점해서, 어떤 변경이 어떤 질문을 움직였는지 적어요.

**할 일**
1. `chunks.py`의 `SPLIT`을 `split_paragraphs`로 바꾸고, 다시 저장한 뒤 채점해요.

   ```bash
   uv run src/store.py
   uv run src/eval_bot.py
   ```

2. `scores.md`에 점수와, `O`와 `X`가 바뀐 질문을 적어요.
3. `search.py`의 `pick_words()`를 채워요. 조각 `COMMON`개 이상에 든 낱말은 흔한 낱말로 보고 버려요.
4. `word_search()`의 `words = split_words(question)`을 `words = pick_words(question, rows)`로 바꾸고 다시 채점해요. 매뉴얼을 새로 자르지 않았으니 `store.py`는 돌리지 않아도 돼요.
5. `scores.md`에 한 줄 더 적어요.

**꼭 지킬 것**
- 1번과 3번을 한꺼번에 고치지 않아요. 같이 고치면 어느 쪽 덕분인지 알 수 없어요.
- 조각 어디에도 없는 낱말(0개)은 버리지 않아요. 7단계의 글자로 찾기가 그 낱말을 써요.

**완료 기준**
- 1번 뒤에는 `조각 15개`이고 `찾기 5/8 · 없음 0/2 · 답하기 5/10`이에요. 점수는 그대로인데 "당일에 취소해도 환불돼요?"가 `O`로, "굽다가 깨지면 어떻게 해요?"가 `X`로 바뀌어요.
- 4번 뒤에는 `찾기 5/8 · 없음 2/2 · 답하기 7/10`이에요. 주차와 유약 질문의 찾은 조각이 `(없음)`이에요.

<details><summary>힌트</summary>

채점 결과가 `조각 16개`로 나오면 `store.py`를 다시 돌리지 않은 거예요. `chunks.py`만 고치면 표에 든 조각은 그대로예요.

당일 취소는 60자로 자를 때 "당일에" 뒤가 잘려서 틀렸고, 문단으로 자르니 한 조각에 다 들어왔어요. "굽다가 깨지면" 질문은 거꾸로예요. 60자 조각에는 앞 문단의 끝 글자 "정리해요."가 섞여 있어서 질문의 "해요"와 우연히 맞았어요. 문단으로 자르면서 그 우연이 사라졌어요.

`pick_words()`는 낱말마다 `row[3]`에 그 낱말이 든 줄이 몇 개인지 세요. "있어요"는 조각 15개 가운데 5개에 들어 있어서 버려져요.

</details>

다시 볼 강의: [문서 나누기](../../147-chunking), [RAG 평가하기](../../151-rag-eval)

### 7. 글자로 찾기로 바꿔요

**목표**: `택배비는`과 `택배로`처럼 글자가 조금 다른 낱말도 찾고, 얻은 것과 잃은 것을 함께 적어요.

**할 일**
1. `store.py`의 `vector` 확장을 켜는 줄 아래에 `pg_trgm` 확장을 켜는 줄을 더하고 `store.py`를 다시 돌려요.
2. `search.py`의 `keyword_search()`를 RAG 6강 모양으로 채워요. 질문을 통째로 넣어 `word_similarity()`가 `CUT`보다 큰 조각을 찾아요. 맨 아래 목록에 `("글자로 찾기", keyword_search)`를 더하면 `uv run src/search.py`에서 찾은 조각을 눈으로 볼 수 있어요.
3. `eval_bot.py`의 `import`에 `keyword_search`를 더하고, 맨 아래에 `evaluate(conn, "글자로 찾기", keyword_search)` 한 줄을 더해 채점해요.
4. `keyword_search()`를 고쳐요. `pick_words()`로 고른 낱말마다 따로 찾고, 결과를 받은 `rrf()`로 섞어 `k`개를 돌려줘요. 다시 채점해요.
5. `CUT`을 0.5로 바꿔 채점해 보고, 0.3으로 되돌려요.
6. `scores.md`에 세 줄을 적고, 0.3과 0.5 가운데 내 가게라면 어느 쪽을 쓸지 까닭과 함께 적어요.

**꼭 지킬 것**
- 낱말마다 `LIMIT 5`로 가져오고, 점수가 같으면 `id`가 작은 조각이 앞에 오게 `ORDER BY … DESC, id`로 적어요.
- 5번을 마치면 `CUT`을 0.3으로 꼭 되돌려요. 마지막 완료 기준과 8단계는 0.3에서 이어져요.

**완료 기준**
- "글자로 찾기"의 점수가 고칠 때마다 이렇게 나와요.
  - 질문을 통째로 넣기: `찾기 2/8 · 없음 0/2 · 답하기 2/10`
  - 낱말마다 찾아 섞기 (`CUT` 0.3): `찾기 7/8 · 없음 1/2 · 답하기 8/10`
  - 낱말마다 찾아 섞기 (`CUT` 0.5): `찾기 6/8 · 없음 2/2 · 답하기 8/10`
- 0.3에서는 "유약만 따로 살 수 있어요?"가 다시 `X`가 되고, 0.5에서는 "택배비는 얼마예요?"가 `X`가 돼요.
- 되돌린 뒤 마지막 줄이 `찾기 7/8 · 없음 1/2 · 답하기 8/10`이에요.

![질문 10개를 설정 여섯 가지로 채점한 표. 처음 5점, 문단 5점, 흔한 낱말 빼기 7점, 글자로 통째로 찾기 2점, 낱말마다 0.3은 8점, 0.5도 8점이고, 설정마다 맞고 틀린 질문이 달라요](./img/cafe-manual-bot-scores.png)

<details><summary>힌트</summary>

`function word_similarity(unknown, text) does not exist`가 나오면 1번을 빠뜨렸거나 `store.py`를 다시 돌리지 않은 거예요.

질문을 통째로 넣으면 "얼마예요"처럼 매뉴얼에 없는 글자까지 함께 재서 점수가 낮아져요. RAG 6강에서 잘 찾던 질문은 "스콘", "2만 원"처럼 짧았어요. 그래서 낱말로 나눠 재요. 나눴는데도 택배비 질문이 `(없음)`이면 `pick_words()`가 조각에 없는 낱말까지 버렸는지 봐요.

낱말마다 찾은 결과를 `result_lists`에 `append`로 모으면 리스트 안에 리스트가 들어 있는 모양이 돼요. `rrf(*result_lists)`처럼 별표를 붙이면 안에 든 리스트를 하나씩 풀어서 넘겨요.

답하기가 `9/10`으로 나오면 섞은 결과를 `k`개로 자르지 않은 거예요. 조각을 더 많이 넘겨서 오른 점수라서, 조각을 3개씩 넘긴 앞의 점수와 견줄 수 없어요.

0.3과 0.5는 점수가 같아도 틀리는 방식이 달라요. 0.3에서는 매뉴얼에 없는 유약 값을 지어내고, 0.5에서는 매뉴얼에 있는 택배비를 모른다고 해요. 손님이 어느 쪽에 더 곤란해질지 생각해 봐요.

</details>

다시 볼 강의: [섞어 찾기, 거르기, 다시 고르기](../../150-search-quality)

### 8. 임베딩과 진짜 모델로 바꿔요 (Ollama가 있을 때)

**목표**: 비워 둔 `embedding` 칸을 채우고, 찾기와 모델만 바꿔 끼워 같은 질문 10개로 다시 채점해요.

**할 일**
1. RAG 과목에서 받은 모델 두 개가 `ollama list`에 있는지 보고, 패키지를 넣어요.

   ```bash
   ollama list
   uv add ollama pgvector
   ```

2. `src/ollama_bot.py`를 새로 만들고 함수 네 개를 적어요.

   | 함수 | 하는 일 |
   | --- | --- |
   | `fill_vectors(conn)` | 저장된 조각을 모두 벡터로 바꿔 `UPDATE`로 `embedding` 칸을 채워요 |
   | `vector_search(conn, question, k=3)` | 질문 벡터와 코사인 거리(`<=>`)가 가까운 조각 `k`개 |
   | `mix_search(conn, question, k=3)` | 뜻으로 찾은 5개와 글자로 찾은 5개를 `rrf()`로 섞어 `k`개 |
   | `ollama_chat(prompt)` | 프롬프트를 진짜 모델에 보내고 받은 JSON 글자를 돌려줘요. `fake_chat()` 자리에 들어가요 |

3. 벡터를 채운 줄 수를 찍고, `evaluate()`를 두 번 불러요. 넷째로 넘기는 함수가 답할 모델이에요.

   ```python
   evaluate(conn, "뜻으로 찾기", vector_search, ollama_chat)
   evaluate(conn, "섞어 찾기", mix_search, ollama_chat)
   ```

4. 실행하고 `scores.md`에 두 줄을 더해요.

   ```bash
   uv run src/ollama_bot.py
   ```

**꼭 지킬 것**
- 모델 이름은 RAG 과목과 같게 `qwen3-embedding:0.6b`(1,024차원)와 `qwen3:4b-instruct-2507-q4_K_M`을 써요. 조각과 질문은 같은 임베딩 모델로 바꿔요.
- 답할 모델에는 `format=Answer.model_json_schema()`와 `options={"temperature": 0, "seed": 7}`을 줘요.
- `rag.py`와 `eval_bot.py`는 고치지 않아요.

**완료 기준**
- 첫 줄이 `벡터를 채운 줄: 15`예요.
- 두 채점이 모두 `찾기 …/8 · 없음 …/2 · 답하기 …/10` 줄까지 나와요. 아직 진짜 모델로 돌린 점수를 싣지 못했어요. 내 점수를 `scores.md`에 적어요.
  - 뜻으로 찾기와 진짜 모델: [TK: Ollama로 돌린 값]
  - 섞어 찾기와 진짜 모델: [TK: Ollama로 돌린 값]
- "굽다가 깨지면 어떻게 해요?"의 찾은 조각에 `firing.md#3`이 있는지 확인하고, 있든 없든 `scores.md`에 적어요. 매뉴얼에는 "굽는 동안", "깨질 수"라고 적혀 있어서 글자로는 찾지 못한 질문이에요.

<details><summary>힌트</summary>

`ollama.embed()`의 `input`에 글 리스트를 주면 `embeddings`에 벡터가 같은 순서로 담겨 와요. 줄 번호는 `all_rows(conn)`이 돌려주는 줄의 첫 칸이에요. 벡터는 `Vector(…)`로 감싸 넣고, 접속한 뒤 `register_vector(conn)`을 한 번 불러요.

뜻으로 찾기는 문턱이 없어서 어떤 질문에도 조각 세 개를 가져와요. 주차 질문에도 자료가 넘어가니, 이제 "없음"은 모델이 `[지시]`를 보고 스스로 답해야 해요.

`X`가 나온 답은 문장을 직접 읽어 봐요. 진짜 모델이 "환불이 어려워요"처럼 같은 뜻을 다른 말로 쓰면, 필수 낱말 채점은 틀렸다고 세요. `store.py`를 다시 돌리면 `embedding` 칸이 비니, 그 뒤에는 `ollama_bot.py`도 다시 돌려요.

</details>

다시 볼 강의: [임베딩과 유사도](../../146-embeddings), [pgvector에 저장하고 찾기](../../148-pgvector), [섞어 찾기, 거르기, 다시 고르기](../../150-search-quality)

## 마무리 체크리스트

- [ ] 60자로 자르면 16개, 문단으로 자르면 15개가 나와요
- [ ] `store.py`를 두 번 돌려도 저장한 줄 수가 그대로예요
- [ ] `시험 7/7`과 `채점기 시험 11/11`이 나와요
- [ ] 찾은 조각이 없으면 모델을 부르지 않고 "없음" 문장으로 답해요
- [ ] `scores.md`에 처음 점수부터 여섯 줄이 있고, 점수가 그대로였던 변경과 새로 틀린 질문도 적었어요
- [ ] `CUT` 0.3과 0.5 가운데 하나를 고른 까닭을 적었어요
- [ ] 되돌린 뒤 `찾기 7/8 · 없음 1/2 · 답하기 8/10`이 나와요
- [ ] (Ollama가 있을 때) `벡터를 채운 줄: 15`와 두 채점 결과를 적었어요

## 더 해 보기

- 이 질문 10개를 보면서 고쳤으니 점수가 후하게 나와요. 매뉴얼을 보지 않은 친구에게 질문 다섯 개를 받아 `EVAL_SET`에 더하고, 코드를 고치지 않은 채 다시 채점해요. 가짜 모델은 새 질문의 답을 모르니 `찾기` 칸만 봐요.
- 조각 앞에 제목을 붙여(`가마와 작품 찾기` + 내용) 저장하고 점수를 비교해요.
- 매뉴얼에 "주차" 문단을 하나 지어 넣고 다시 저장해요. 주차 질문은 이제 답이 있는 질문이니 `EVAL_SET`과 `fake_model.py`의 정답도 함께 고쳐요.
- "돈이 드는 것을 모두 알려 주세요"를 물어봐요. 금액은 조각 네 개에 흩어져 있는데 한 번에 세 개만 가져와서, 적어도 하나는 빠져요. [RAG 8강](../../152-graph-rag)에서 본 SQL 표나 그래프로 옮기면 무엇이 쉬워지는지 적어 봐요.
- RAG 7강의 `runs.py`처럼 8단계의 채점을 세 번 돌려, 점수가 저절로 흔들리는 폭을 재요.

## 예시 답안

막힌 단계만 열어 봐요. `fake_model.py`, `eval_set.py`, 매뉴얼 네 개는 시작 파일을 그대로 써서 여기에는 없어요. 코드는 7단계까지 마친 모습이라, `SPLIT`은 `split_paragraphs`이고 `eval_bot.py`는 두 가지 찾기를 모두 채점해요.

- [chunks.py](./solution/src/chunks.py): 1단계, 6단계
- [store.py](./solution/src/store.py): 2단계, 7단계
- [search.py](./solution/src/search.py): 3단계, 6단계, 7단계
- [rag.py](./solution/src/rag.py): 4단계
- [eval_bot.py](./solution/src/eval_bot.py): 5단계, 7단계
- [ollama_bot.py](./solution/src/ollama_bot.py): 8단계. 진짜 Ollama 대신 모양만 같은 가짜 서버에 붙여 끝까지 도는 것을 확인했어요

`scores.md`는 이런 모양이에요. 까닭은 내 말로 적어요.

| 고친 것 | 찾기 | 없음 | 답하기 | 새로 맞은 질문 | 새로 틀린 질문 |
| --- | --- | --- | --- | --- | --- |
| 처음 (60자, 낱말로 찾기) | 5/8 | 0/2 | 5/10 | - | - |
| 문단으로 자르기 | 5/8 | 0/2 | 5/10 | 당일 취소 | 굽다가 깨지면 |
| 흔한 낱말 빼기 | 5/8 | 2/2 | 7/10 | 주차, 유약 | - |
| 글자로 찾기, 질문 통째로 | 2/8 | 0/2 | 2/10 | - | 체험, 컵 찾기, 당일 취소, 주차, 유약 |
| 글자로 찾기, 낱말마다 (0.3) | 7/8 | 1/2 | 8/10 | 체험, 컵 찾기, 택배비, 당일 취소, 월요일, 주차 | - |
| 글자로 찾기, 낱말마다 (0.5) | 6/8 | 2/2 | 8/10 | 유약 | 택배비 |

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
