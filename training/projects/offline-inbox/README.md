# 인터넷 없이 도는 문의함

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 로컬 모델 골라 쓰기 | 응용 | 4시간 | 로컬 모델 골라 쓰기 1~4강 |

<!-- /curriculum:top -->

> 꽃집 "우리 꽃집"에 온 문의를 내 컴퓨터의 decision 모델로 나누고, 모델이 자신 없는 문의는 직원에게 넘겨요. 넘길 기준을 직접 정하고, 상자 사진을 판정하고, 다른 모델과 견준 까닭을 기록으로 남긴 다음, 와이파이를 끄고 처음부터 다시 돌려요. 가게와 문의, 상자 그림은 모두 지어낸 연습 데이터예요.

## 완성하면

`sort_inbox.py`가 문의마다 분류와 확률을 받고, `cut.py`에서 정한 기준으로 `route.py`가 자동으로 나눌 문의와 직원이 볼 문의를 파일 두 개에 담아요. 상자 사진은 `photos.py`가 판정하고, `compare.py`는 다른 모델과 견줘요.

![전체 흐름: 채점용 문의 20개를 sort_inbox.py가 분류하고 확률을 붙여요. 0.9 이상인 7개는 auto.csv로 가고 틀린 것이 없어요. 나머지 13개는 직원이 볼 review.csv로 가요. 상자 사진 6장은 photos.py가 보고, 확률이 0.05와 0.9 사이인 3장을 직원에게 넘겨요](./img/offline-inbox-pipeline.png)

**기대 결과**
- 연습용 문의 20개를 모두 모델에 맡기면 15개를 맞혀요.
- 기준을 0.9로 두면 맡긴 13개에서 틀린 답이 없고, 7개가 직원에게 가요.
- 같은 기준을 처음 보는 채점용 20개에 쓰면 7개를 맡기고 13개를 직원에게 넘겨요. 맡긴 7개에는 틀린 답이 없어요.
- 6단계까지는 Ollama 없이 끝까지 가요. 7단계는 Ollama와 `d3:2b`가 있는 사람만 해요.

**결과물**

| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `sort_inbox.py` | `offline-inbox/src/` | 문의를 나누고 확률을 붙여요 |
| `cut.py` | `offline-inbox/src/` | 기준마다 맡긴 수와 틀린 수를 세요 |
| `route.py` | `offline-inbox/src/` | 자동과 직원 확인으로 나눠 저장해요 |
| `photos.py` | `offline-inbox/src/` | 상자 사진을 판정해요 |
| `compare.py` | `offline-inbox/src/` | 두 모델의 답을 견줘요 |
| `auto.csv`, `review.csv` | `offline-inbox/data/` | 나눈 결과 |
| `card.md` | `offline-inbox/` | 모델 선택 기록 (직접 써요) |

4단계를 마치고 `uv run src/route.py`를 치면 이렇게 나와요.

```text
자동 7개, 직원 확인 13개
  0.503 기타 매주 월요일마다 사무실에 놓을 꽃을 맡기고 싶어요.
  0.602 배송 송장 번호로 찾아봐도 안 나와요.
  0.620 환불 받은 꽃이 사진과 너무 달라요. 환불해 주세요.
```

6단계까지 쓰는 답은 `recorded.json`에 있어요. `d3:2b`와 `qwen3:4b-instruct-2507-q4_K_M`에 2026-12-23에 실제로 물어 적어 둔 답이라, 누가 돌려도 결과가 같아요.

## 준비

- 도구: uv를 써요. Ollama와 `d3:2b`(약 3.1GB)는 7단계에서만 써요.
- 폴더: 새 프로젝트를 만들어요. 명령은 모두 이 `offline-inbox` 폴더에서 쳐요. `uv init`이 만든 `main.py`는 쓰지 않아요.

  ```bash
  uv init --no-package offline-inbox
  cd offline-inbox
  mkdir -p src data/photos
  ```

- 문의: [inbox.csv](./starter/data/inbox.csv)를 받아 `data/`에 넣어요. `split` 칸이 `연습`인 20개로 기준을 고르고, `채점`인 20개는 3단계까지 열어 보지 않아요.
- 사진: 여섯 장을 받아 `data/photos/`에 넣어요. [box1.png](./starter/data/photos/box1.png), [box2.png](./starter/data/photos/box2.png), [box3.png](./starter/data/photos/box3.png), [box4.png](./starter/data/photos/box4.png), [box5.png](./starter/data/photos/box5.png), [box6.png](./starter/data/photos/box6.png)
- 받아서 그대로 쓰는 파일: 세 개를 `src/`에 넣어요.
  - [labels.py](./starter/src/labels.py): 분류 이름과 설명, 사진에 물을 질문이에요.
  - [model.py](./starter/src/model.py): 모델에 묻는 함수 두 개예요. 처음에는 적어 둔 답을 돌려줘요.
  - [recorded.json](./starter/src/recorded.json): 적어 둔 답이에요.
- 빈칸이 있는 코드: 다섯 개를 `src/`에 넣어요. 채울 자리에 `# 1단계:`처럼 단계 번호가 있어요.
  - [sort_inbox.py](./starter/src/sort_inbox.py): 1단계
  - [cut.py](./starter/src/cut.py): 2단계, 3단계
  - [route.py](./starter/src/route.py): 4단계
  - [photos.py](./starter/src/photos.py): 5단계
  - [compare.py](./starter/src/compare.py): 6단계
- 기록 양식: [card.md](./starter/card.md)를 `offline-inbox/`에 넣어요. 6단계에서 채워요.

## 단계

### 1. 문의를 나누고 확률을 붙여요

**목표**: 문의마다 고른 분류와 그 분류의 확률을 함께 남겨요.

**할 일**
1. `model.py`의 `ask_label()`이 무엇을 돌려주는지 읽어요. `{"예약": 0.99, "배송": …}` 모양의 딕셔너리예요.
2. `sort_inbox.py`의 `best()`를 채워요. 확률이 가장 높은 분류와 그 확률을 돌려줘요.
3. `sort_all()`을 채워요. `split`이 같은 문의만 묻고, 줄마다 `label`과 `p`를 더해요.
4. 실행해서 틀린 다섯 문의를 읽어요.

   ```bash
   uv run src/sort_inbox.py
   ```

**완료 기준**
- 첫 줄이 `O 0.990 예약 (정답 예약) 토요일 오전에 찾아갈 장미 꽃다발 하나 예약할게요.`예요.
- 마지막 줄이 `맞힌 문의 15/20`이에요.

<details><summary>힌트</summary>

딕셔너리에서 값이 가장 큰 키는 `max(probs, key=probs.get)`으로 골라요.

틀린 다섯 개 가운데 네 개가 `기타`로 갔어요. 분류 설명에 없는 말("화분 부탁드려요", "문 앞에 두셨다는데")로 온 문의예요.

</details>

다시 볼 강의: [고르기만 하는 decision 모델](../../185-decision-models)

### 2. 직원에게 넘길 기준을 골라요

**목표**: 기준을 올리면 틀린 답이 얼마나 줄고, 직원 일이 얼마나 느는지 표로 봐요.

**할 일**
1. `cut.py`의 `count()`를 채워요. 확률이 기준 이상인 문의 수와, 그 가운데 틀린 수를 돌려줘요.
2. 실행해서 표를 봐요.

   ```bash
   uv run src/cut.py
   ```

3. 맡긴 문의에 틀린 답이 없는 기준 가운데 가장 낮은 값을 `CUT`에 적어요.

**꼭 지킬 것**
- 이 단계에서는 `연습` 문의만 써요. `채점` 문의를 미리 보고 기준을 고르면, 3단계의 점수가 실제보다 좋게 나와요.

**완료 기준**
- 표가 이렇게 나오고 `CUT = 0.9`예요.

  ```text
  기준   맡김   틀림   직원에게
  0.00     20      5        0
  0.50     20      5        0
  0.60     18      3        2
  0.70     18      3        2
  0.80     16      2        4
  0.90     13      0        7
  0.95     10      0       10
  ```

![연습용 20개를 기준마다 나눈 막대. 기준 0에서는 맞힘 15, 틀림 5예요. 0.80에서는 맞힘 14, 틀림 2, 직원 4이고, 0.90에서는 맞힘 13, 틀림 0, 직원 7이에요](./img/offline-inbox-cut.png)

<details><summary>힌트</summary>

먼저 `[row for row in rows if row["p"] >= cut]`으로 맡긴 문의만 남기고, 그 리스트에서 틀린 것만 다시 골라요.

0.80과 0.90 사이에서 직원에게 넘어간 문의는 세 개예요. 둘은 틀린 답이고 하나는 맞은 답이에요. 기준을 올리면 맞은 답도 함께 넘어가요.

</details>

다시 볼 강의: [고르기만 하는 decision 모델](../../185-decision-models)

### 3. 처음 보는 문의로 한 번만 채점해요

**목표**: 고른 기준이 새 문의에서도 통하는지 봐요.

**할 일**
1. `cut.py`의 3단계 자리에 `sort_all("채점")`의 결과를 `count()`에 넣고 한 줄로 찍는 코드를 더해요.
2. `uv run src/cut.py`를 다시 돌려요.

**꼭 지킬 것**
- 결과가 마음에 안 들어도 `CUT`을 다시 고치지 않아요. 고치고 싶으면 새 문의를 더 모아야 해요.

**완료 기준**
- 마지막 줄이 `채점용 20개, 기준 0.9: 맡김 7, 틀림 0, 직원에게 13`이에요.

<details><summary>힌트</summary>

연습용에서는 13개를 맡겼는데 채점용에서는 7개만 맡겼어요. 틀린 답은 없지만 직원이 볼 문의가 예상보다 많아요. 문의 20개로 정한 기준은 이만큼 흔들려요.

</details>

다시 볼 강의: [모델 비교하고 고르기](../../186-compare-models)

### 4. 자동과 직원 확인으로 나눠 저장해요

**목표**: 직원이 바로 열어 볼 수 있는 목록을 만들어요.

**할 일**
1. `route.py`의 `where()`를 채워요. 기준 이상이면 `"자동"`, 아니면 `"직원 확인"`이에요.
2. 문의를 `auto`와 `review`에 나눠 담고, `review`는 확률이 낮은 문의가 앞에 오게 늘어놓아요.
3. 실행하고 `data/review.csv`를 열어 봐요.

   ```bash
   uv run src/route.py
   ```

**완료 기준**
- 첫 줄이 `자동 7개, 직원 확인 13개`예요.
- `review.csv`의 첫 문의가 "매주 월요일마다 사무실에 놓을 꽃을 맡기고 싶어요."예요.

<details><summary>힌트</summary>

딕셔너리 리스트는 `review.sort(key=lambda row: row["p"])`로 늘어놓아요.

</details>

다시 볼 강의: [고르기만 하는 decision 모델](../../185-decision-models)

### 5. 상자 사진을 판정해요

**목표**: 예일 확률 하나를 찢어짐, 멀쩡함, 직원 확인 셋으로 나눠요.

**할 일**
1. `photos.py`의 `judge()`를 채워요. 0.9 이상이면 `"찢어짐"`, 0.05 이하면 `"멀쩡함"`, 그 사이는 `"직원 확인"`이에요.
2. 실행하고, 사진을 직접 열어 확률과 견줘요.

   ```bash
   uv run src/photos.py
   ```

**꼭 지킬 것**
- 0.5를 기준으로 예와 아니요를 자르지 않아요. `box4.png`는 둥근 구멍이 났는데 확률이 0.1673이라, 0.5로 자르면 멀쩡한 상자가 돼요.

**완료 기준**
- `box1`, `box3`, `box5`는 `멀쩡함`, `box2`, `box4`, `box6`은 `직원 확인`이 나와요.

![상자 그림 여섯 장과 찢어졌을 확률. box1 0.0013, box3 0.0012, box5 0.0016은 멀쩡함이고, 크게 찢어진 box2 0.6168, 둥근 구멍이 난 box4 0.1673, 크게 찢어진 box6 0.6279는 직원 확인이에요](./img/offline-inbox-photos.png)

<details><summary>힌트</summary>

자동으로 `찢어짐`이 된 사진은 한 장도 없어요. 이 그림들에서는 모델이 멀쩡한 상자를 걸러 주고, 찢어진 상자는 사람이 확인해요. 진짜 사진에서는 숫자가 달라지니, 정답을 아는 사진으로 기준을 다시 골라야 해요.

</details>

다시 볼 강의: [고르기만 하는 decision 모델](../../185-decision-models), [모델 종류와 멀티모달](../../184-model-types)

### 6. 다른 모델과 견주고 까닭을 적어요

**목표**: 점수만 보지 않고, 우리 가게에 맞는 모델을 까닭과 함께 골라요.

**할 일**
1. `compare.py`를 채워요. 연습용과 채점용에서 두 모델이 맞힌 수를 세고, 서로 다르게 고른 문의를 찍어요.
2. 실행하고 다르게 고른 문의를 읽어요.

   ```bash
   uv run src/compare.py
   ```

3. `card.md`를 채워요. 고른 모델, 견준 점수, 고른 까닭, 사람이 보는 것, 아직 모르는 것을 적어요.

**꼭 지킬 것**
- 고른 까닭에 점수와 함께 내 가게의 사정을 하나 이상 적어요.
- "아직 모르는 것" 칸을 비우지 않아요. 문의 40개는 한 사람이 지어 만든 작은 시험지예요.

**완료 기준**
- `연습 20개: d3 15개, qwen3 20개`와 `채점 20개: d3 16개, qwen3 19개`가 나와요.
- `card.md`의 일곱 칸을 모두 채웠어요.

<details><summary>힌트</summary>

이 문의에서는 일반 모델인 `qwen3`가 더 많이 맞혔어요. 대신 `format=`으로 받은 답에는 확률이 없어서, 틀린 "일요일에도 문 여세요?"를 직원에게 넘길 방법이 없어요. 정답이 하나로 정해진 문제가 아니에요. `qwen3`를 골라도 까닭이 분명하면 돼요.

</details>

다시 볼 강의: [모델 비교하고 고르기](../../186-compare-models)

### 7. 와이파이를 끄고 다시 돌려요 (Ollama가 있을 때)

**목표**: 적어 둔 답 대신 내 컴퓨터의 모델이 인터넷 없이 답하게 해요.

**할 일**
1. 모델과 패키지를 받아요.

   ```bash
   ollama pull d3:2b
   uv add ollama
   ```

2. `model.py`의 `LIVE`를 `True`로 바꿔요.
3. 와이파이를 끄고 `route.py`와 `photos.py`를 다시 돌려요. 실행 명령에 `--offline`을 붙이면 uv도 인터넷을 찾지 않아요.

   ```bash
   uv run --offline src/route.py
   uv run --offline src/photos.py
   ```

4. 앞에서 나온 숫자와 다른 문의가 있으면 `card.md`의 "아직 모르는 것" 칸에 적어요.
5. 더 쓰지 않을 모델은 지워요.

   ```bash
   ollama rm d3:2b
   ```

**완료 기준**
- 와이파이가 꺼진 채로 `자동 …개, 직원 확인 …개` 줄이 나와요. 적어 둔 답을 받은 컴퓨터에서는 `자동 7개, 직원 확인 13개`로 앞과 같았어요. 바깥 연결을 막은 Ollama 서버에서 확인한 값이에요.

<details><summary>힌트</summary>

`could not connect to ollama server`가 나오면 서버가 꺼져 있어요. macOS는 `brew services start ollama`, Windows는 시작 메뉴에서 Ollama를 켜요.

</details>

다시 볼 강의: [로컬 LLM은 언제 쓰나요](../../180-why-local-llm), [고르기만 하는 decision 모델](../../185-decision-models)

## 마무리 체크리스트

- [ ] 연습용에서 `맞힌 문의 15/20`이 나와요
- [ ] 기준 표를 보고 `CUT`을 0.9로 정한 까닭을 말할 수 있어요
- [ ] 채점용 문의는 기준을 정한 뒤에 한 번만 봤어요
- [ ] `review.csv`에 문의 13개가 확률이 낮은 순서로 있어요
- [ ] 둥근 구멍이 난 상자가 `멀쩡함`이 아니라 `직원 확인`으로 가요
- [ ] `card.md`에 고른 까닭과 아직 모르는 것을 적었어요
- [ ] (Ollama가 있을 때) 와이파이를 끄고 다시 돌렸어요

## 더 해 보기

- 틀린 문의를 읽고 `labels.py`의 분류 설명을 고쳐요. 고친 설명은 `LIVE = True`일 때만 답에 반영돼요. 이미 본 채점용 문의 대신 새 문의 스무 개를 지어 채점해요.
- 직원이 `review.csv`를 보고 고친 분류를 `answer` 칸으로 모아, 다음 기준을 고를 때 쓸 문의를 늘려요.
- 내 휴대폰으로 찍은 상자 사진 여섯 장으로 5단계를 다시 해요. 얼굴이나 주소가 보이는 사진은 쓰지 않아요.

## 예시 답안

막힌 단계만 열어 봐요. `labels.py`, `model.py`, `recorded.json`, 문의와 사진은 시작 파일을 그대로 써서 여기에는 없어요.

- [sort_inbox.py](./solution/src/sort_inbox.py): 1단계
- [cut.py](./solution/src/cut.py): 2단계, 3단계
- [route.py](./solution/src/route.py): 4단계
- [photos.py](./solution/src/photos.py): 5단계
- [compare.py](./solution/src/compare.py): 6단계
- [card.md](./solution/card.md): 6단계. 고른 모델과 까닭은 달라도 괜찮아요

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
