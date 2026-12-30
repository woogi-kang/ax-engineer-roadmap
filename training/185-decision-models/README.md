# 로컬 모델 골라 쓰기 2강 · 고르기만 하는 decision 모델

> 글을 쓰지 않고 선택지마다 확률을 돌려주는 모델을 써요. 가게 문의를 분류하면서 확률이 높은 문의는 담당에게 바로 보내고, 애매한 문의는 직원에게 넘겨요. LLM API와 프롬프팅 5강의 `format`과 `Literal`, 6강의 평가셋, 머신러닝 기초 7강의 기준 정하기를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/185-decision-models/decision-models-slides.html) · [PDF 받기](https://axroadmap.com/decks/185-decision-models/decision-models-slides.pdf) | [로컬 모델 골라 쓰기 1강 · 모델 종류와 멀티모달](../184-model-types) | [로컬 모델 골라 쓰기 3강 · 모델 비교하고 고르기](../186-compare-models) |

<!-- /curriculum:top -->

> 출력은 2026-12-23에 Mac(M1 Max)의 Ollama 0.40.25, `d3:2b`, 파이썬 `ollama` 0.6.5로 실제로 받은 결과예요. 확률의 끝자리는 컴퓨터마다 조금 다를 수 있어요.

## 학습 목표

- 답 글자만 받을 때와 확률까지 받을 때 무엇이 다른지 말해요.
- `--ask`, `--choice`, `--level`로 터미널에서 물어요.
- `ollama.systemone()`에 상황, 질문, 선택지를 넘기고 확률을 꺼내요.
- 평가셋으로 기준을 정하고, 확률이 낮은 문의를 직원에게 넘겨요.
- 그림을 넣어 예, 아니요를 물어요.
- decision 모델에 맡기지 않을 일을 골라내요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 파이썬에서 모델 부르기, `llm-cafe` 폴더 | LLM API와 프롬프팅 2강 |
| `format`과 `Literal`로 답의 모양 막기 | LLM API와 프롬프팅 5강 |
| 평가셋으로 채점하기 | LLM API와 프롬프팅 6강 |
| 확률에 기준 대기, 고르기용과 채점용 나누기 | 머신러닝 기초 7강 |

모델 파일이 약 3.1GB라 미리 받아 두면 좋아요. Ollama는 0.40.9 이상이어야 해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 라벨만 받을 때의 아쉬움, 선택지마다 확률, 큰 그림 |
| 2 · 터미널에서 묻기 | 6~9 | 모델 받기, `--ask`, `--choice`, `--level` |
| 3 · 파이썬으로 분류하기 | 10~14 | 선택지 딕셔너리, `ollama.systemone()`, 세 가지 질문, 질문 글의 영향 |
| 4 · 확률로 넘기기 | 15~19 | 기준별 표, 기준 정하기, 직원 확인, 안 본 문의로 재기 |
| 5 · 그림에 묻기 | 20~21 | base64로 그림 넣기, 상자와 영수증 |
| 6 · 비교와 함정 | 22~26 | 생성 모델과 비교, 빠진 선택지, 설명 고치기, 틀린 계산, 맡길 곳 |
| 정리 | 27~29 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    S["상황 (글, 그림)"] --> D["decision 모델"]:::hot
    Q["질문"] --> D
    O["선택지"] --> D
    D --> P["확률"]
    P -->|"기준 이상"| A["담당에게 바로"]
    P -->|"기준 미만"| H["직원이 확인"]
```

지금까지 쓴 모델은 글을 이어 써서 답했어요. **decision 모델**은 글을 만들지 않고, 적어 준 선택지마다 확률을 매겨요. 질문은 세 종류예요.

| 종류 | 물을 것 | 터미널 | 돌려주는 값 |
| --- | --- | --- | --- |
| `noul` | 예인지 아닌지 | `--ask`만 | 예일 확률 |
| `choice` | 이름 가운데 하나(2~26개) | `--choice 이름='설명'` | 고른 이름과 선택지마다 확률 |
| `score` | 순서가 있는 정도(2~10단계) | `--level '단계'` | 단계 점수와 단계마다 확률 |

확률은 모델이 얼마나 한쪽으로 기울었는지 보여 줘요. **확률이 높다고 답이 맞는 것은 아니에요.** 몇 개를 맞히는지는 정답이 있는 문의로 따로 재요.

## 실습

LLM API와 프롬프팅 2강에서 만든 `llm-cafe` 폴더에서 이어서 해요. 아래 파일을 받아 이 폴더에 나란히 두고, 그림 네 장은 `img` 폴더를 만들어 넣어요.

- 분류와 넘기기: [classify.py](./src/classify.py), [three.py](./src/three.py), [route.py](./src/route.py), [classify2.py](./src/classify2.py)
- 기준 정하기: [answers.json](./src/answers.json), [threshold.py](./src/threshold.py), [holdout.py](./src/holdout.py)
- 그림: [photo.py](./src/photo.py), [img/box_ok.png](./src/img/box_ok.png), [img/box_torn.png](./src/img/box_torn.png), [img/receipt_cafe.png](./src/img/receipt_cafe.png), [img/receipt_refund.png](./src/img/receipt_refund.png)

### 1. 모델 받기

버전부터 봐요. 0.40.9보다 낮으면 Ollama를 새 버전으로 올려요.

```bash
ollama --version
```

```bash
ollama pull d3:2b
```

받은 모델이 무엇을 할 수 있는지 확인해요.

```bash
ollama show d3:2b
```

`Capabilities` 칸에 이 두 줄이 있어요. `decision`은 고르기, `vision`은 그림 받기예요.

```
  Capabilities
    decision
    vision
```

### 2. 터미널에서 묻기

상황을 적고 `--ask`로 질문을 붙여요. Windows PowerShell에서는 `\`를 빼고 한 줄로 이어서 쳐요.

```bash
ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' --ask '환불이나 취소를 바라나요?'
```

```
yes  91%
```

`--choice`를 붙이면 그 안에서 골라요. 등호 앞은 답으로 받을 이름, 뒤는 모델이 읽는 설명이에요.

```bash
ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' \
    --ask '어느 담당에게 보낼까요?' \
    --choice 배송='배송 상태, 도착 예정일' \
    --choice 교환='다른 물건으로 바꾸기' \
    --choice 결제='결제 오류, 환불'
```

```
결제  100%
```

순서가 있는 정도는 `--level`로 낮은 단계부터 적어요.

```bash
ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' \
    --ask '얼마나 급한가요?' \
    --level '내일 답해도 돼요' \
    --level '오늘 안에 답해요' \
    --level '지금 바로 답해요'
```

```
지금 바로 답해요  63%  1.5 / 2
```

단계에는 0, 1, 2 번호가 붙어요. 1.5는 번호를 확률로 평균 낸 점수예요.

### 3. 파이썬으로 분류하기

`ollama.systemone()`은 예전 패키지에 없어요. 0.6.5 이상으로 올려요.

```bash
uv add "ollama>=0.6.5"
```

[classify.py](./src/classify.py)의 가운데 부분이에요. `LABELS`는 선택지 이름과 설명을 짝지은 딕셔너리예요.

```python
def classify(text):
    """문의 하나를 분류하고 (분류, 확률, 선택지별 확률)을 돌려줘요"""
    response = ollama.systemone(
        model=MODEL,
        state=text,
        questions={
            "label": {
                "type": "choice",
                "instructions": "이 손님 문의는 어느 분류에 맞나요?",
                "criteria": LABELS,
            }
        },
    )
    answer = response.answers["label"]
    return answer.choice, answer.probabilities[answer.choice], answer.probabilities
```

```bash
uv run classify.py
```

```
카드가 두 번 결제됐어요. 하나 취소해 주세요.
   결제 0.995 배송 0.000 교환 0.000 결제 0.995 기타 0.005
라떼잔 시켰는데 에스프레소잔이 왔네요. 라떼잔으로 다시 주세요.
   교환 0.714 배송 0.006 교환 0.714 결제 0.001 기타 0.280
배송이 너무 늦어서 그냥 취소하고 환불받을게요.
   배송 0.949 배송 0.949 교환 0.005 결제 0.031 기타 0.015
무료 배송이라더니 배송비 3천 원이 청구됐네요.
   배송 0.553 배송 0.553 교환 0.002 결제 0.034 기타 0.411
```

아래 두 문의는 돈 문제라 정답이 결제예요. 넷째는 확률이 낮아 의심할 수 있어요. 셋째는 0.949인데도 틀렸어요.

[three.py](./src/three.py)는 문의 하나에 세 종류의 질문을 한 번에 넣어요. 꺼낼 때는 질문 이름으로 찾고, 종류에 맞는 칸을 읽어요.

| 종류 | 꺼내는 코드 | 받은 값 |
| --- | --- | --- |
| `choice` | `response.answers["label"].choice` | 결제 |
| `noul` | `response.answers["refund"].noul` | 0.577 |
| `score` | `response.answers["hurry"].score` | 1.597 |

2번에서 "환불이나 취소를 바라나요?"는 91%였어요. 여기서는 "손님이 돈을 돌려받고 싶어 하나요?"라고 물어서 58%가 나왔어요. 질문 글을 고치면 확률이 달라지니, 정해 둔 기준도 다시 재요.

### 4. 기준 정하기

`answers.json`에는 문의 40개의 정답과, `d3:2b`가 고른 답과 확률이 들어 있어요. 모델을 다시 부르지 않고 기준만 바꿔 셀 수 있어요.

```bash
uv run threshold.py
```

```
기준   맡긴 문의   맞힌 문의   사람에게
0.00       40개       33개       0개
0.60       37개       33개       3개
0.80       31개       28개       9개
0.90       26개       24개      14개
0.95       17개       16개      23개

확률이 0.9 이상인데 틀린 문의
  0.958 기타 (정답 배송) 제주도는 며칠 걸리나요?
  0.949 배송 (정답 결제) 배송이 너무 늦어서 그냥 취소하고 환불받을게요.
```

기준을 올리면 틀린 답이 줄고 직원이 볼 문의가 늘어요. 직원이 볼 수 있는 양과 잘못 보냈을 때의 손해를 보고 정해요. 여기서는 맡긴 문의의 90% 이상을 맞히는 가장 낮은 기준인 0.8을 골랐어요.

이 90%는 후한 점수예요. 기준을 고른 문의로 다시 쟀기 때문이에요. [holdout.py](./src/holdout.py)는 40개를 섞어 20개로 기준을 고르고 나머지 20개로 재요. 섞는 순서를 200번 바꾸고, 기준을 찾은 164번을 평균 내요.

```bash
uv run holdout.py
```

```
40개로 고른 기준: 0.8 (31, 28)
20개씩 나눠 164번: 고른 쪽이 평균 5.9%p 높아요
```

문의 40개와 정답은 한 사람이 만든 작은 시험지예요. 우리 가게에 쓸 때는 실제 문의를 더 모으고, 기준을 고를 때 안 본 문의로 마지막 점수를 재요.

### 5. 애매한 문의를 직원에게 넘기기

[route.py](./src/route.py)는 확률이 `CUT`보다 낮으면 갈 곳을 직원 확인으로 바꿔요.

```bash
uv run route.py
```

```
[배송] 배송 0.987 · 주문한 원두가 아직도 안 왔어요. 언제 와요?
[직원 확인] 기타 0.649 · 컵이 깨져서 왔는데 바꾸지 말고 돈으로 돌려주세요.
[직원 확인] 결제 0.366 · 결제는 어제 했는데 아직 출발도 안 했네요.
[기타] 기타 0.998 · 영업시간이 몇 시까지예요?
```

가운데 두 문의는 모델이 고른 답이 틀렸어요. 기준에 걸려서 직원이 보게 됐어요.

### 6. 그림에 묻기

[photo.py](./src/photo.py)는 그림 파일을 base64 글자로 바꿔 `images`에 넣고, `noul`로 예일 확률을 받아요.

```bash
uv run photo.py
```

```
0.001 img/box_ok.png · 상자가 찢어지거나 구멍이 났나요?
0.952 img/box_torn.png · 상자가 찢어지거나 구멍이 났나요?
0.012 img/receipt_cafe.png · 환불이 끝났다는 표시가 있나요?
0.992 img/receipt_refund.png · 환불이 끝났다는 표시가 있나요?
```

수업용으로 그린 그림이라 배경이 깨끗하고 구멍이 뚜렷해요. 실제 파손 사진으로는 재지 않았어요. 손님 사진에 쓰기 전에 받은 사진을 모아서 재고, 보상은 직원이 정해요.

### 7. 함정 확인하기

맞는 선택지가 없는 문의를 넣어 봐요.

```bash
ollama run d3:2b '바닐라 라떼 원두는 몇 그램 넣어요?' \
    --ask '어느 담당에게 보낼까요?' \
    --choice 배송='배송 상태, 도착 예정일' \
    --choice 교환='다른 물건으로 바꾸기' \
    --choice 결제='결제 오류, 환불'
```

```
교환  85%
```

기준 0.8도 넘어요. 끝에 `--choice 기타='위 셋에 해당하지 않음'`을 더하면 이렇게 바뀌어요.

```
기타  97%
```

이번에는 셈이 필요한 질문이에요. 정답은 12,000원이에요.

```bash
ollama run d3:2b '커피 4,500원 두 잔과 쿠키 3,000원 한 개를 샀어요.' \
    --ask '모두 얼마인가요?' \
    --choice a='10,500원' --choice b='12,000원' \
    --choice c='13,500원' --choice d='15,000원'
```

```
a  95%
```

틀린 금액을 95%로 골랐어요. 계산은 파이썬에 맡겨요. 의료, 법률, 금융처럼 틀리면 크게 다치거나 손해 보는 판단도 맡기지 않아요.

[classify2.py](./src/classify2.py)는 선택지 설명을 고쳐서 다시 물어요. 배송비 문의는 결제 0.974로 맞았고, 늦어서 환불받겠다는 문의는 여전히 배송 0.918로 틀렸어요. 틀린 문의를 보면서 고쳤으니, 새 문의로 다시 재기 전에는 나아졌다고 말하지 않아요.

### 8. 글을 만드는 모델과 견주기

같은 문의 40개를 앞에서 쓰던 `qwen3:4b-instruct-2507-q4_K_M`에도 시켰어요.

| 견줄 것 | `d3:2b` | `qwen3:4b`와 `format=` |
| --- | --- | --- |
| 맞힌 문의 | 33개 | 33개 |
| 선택지 순서를 뒤집었을 때 | 33개, 달라진 답 0개 | 35개, 달라진 답 3개 |
| 돌려주는 것 | 선택지마다 확률 | 라벨 글자 |
| 까닭 쓰기, 답장, 요약 | 못 해요 | 할 수 있어요 |

맞힌 수가 같으니 decision 모델이 더 정확하다고 말할 수 없어요. 문의가 바뀌면 결과도 바뀌어요. 과목 끝 [미니 프로젝트](../projects/offline-inbox)의 꽃집 문의 40개에서는 `d3:2b`가 31개, `qwen3:4b`가 39개를 맞혔어요. 애매한 문의를 골라낼 확률이 필요하면 decision 모델을, 글이 필요하면 글을 만드는 모델을 써요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama pull d3:2b` | decision 모델을 받아요 |
| `ollama show d3:2b` | `Capabilities`에서 할 수 있는 일을 봐요 |
| `ollama run d3:2b '상황' --ask '질문'` | 예일 확률을 받아요 |
| `ollama run d3:2b '상황' --ask '질문' --choice 가='설명' --choice 나='설명'` | 선택지 가운데 하나를 골라요 |
| `ollama run d3:2b '상황' --ask '질문' --level '낮음' --level '높음'` | 단계 점수를 받아요 |
| `ollama.systemone(model=MODEL, state=text, questions=questions)` | 파이썬에서 물어요 |
| `response.answers["label"].probabilities` | 선택지마다 확률을 꺼내요 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `is not a decision model, so it can't answer --ask questions` | 글을 만드는 모델에 `--ask`로 물었어요 | `Capabilities`에 `decision`이 있는 모델을 써요 |
| `d3:2b answers questions about text` | `--ask` 없이 말을 걸었어요 | `--ask`로 질문을 붙여요 |
| `is not a llama.cpp decision model` | `ollama.systemone()`에 글을 만드는 모델을 넘겼어요 | `model="d3:2b"`로 고쳐요 |
| `module 'ollama' has no attribute 'systemone'` | 파이썬 패키지가 예전 버전이에요 | `uv add "ollama>=0.6.5"` |
| 엉뚱한 담당에게 높은 확률로 보내요 | 맞는 선택지가 없어요 | `기타`를 넣고 설명을 적어요 |
| 기준을 정했는데 자꾸 틀려요 | 질문이나 선택지 설명을 고쳤어요 | 평가셋으로 기준을 다시 재요 |

## 강사용

<details>
<summary>출력 다시 받기와 근거</summary>

```bash
python3 tools/gen_responses.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides decision-models-slides.html
node ../tools/export.js slides decision-models-slides.pdf
```

- `src/answers.json`과 8번의 표는 2026-12-23에 돌린 시험 기록이에요. 원본은 `scope/180-187-local-llm-trial/`에 있어요. 쉬운 문의 20개와 헷갈리는 문의 20개이고, `d3:2b`는 19개와 14개를 맞혔어요.
- `ollama show`의 앞부분과 7번 명령의 선택지 설명은 덱에서 줄여 보여 줘요.
- 질문 종류, 선택지 수, API 모양은 [Ollama decision 문서](https://docs.ollama.com/capabilities/decision), 크기와 라이선스(Apache 2.0)는 [d3 모델 페이지](https://ollama.com/library/d3)에서 확인했어요.
- decision 모델이 수학, 코드, 논리 문제에 약하다는 내용은 [arXiv 2609.26550](https://arxiv.org/abs/2609.26550)에 있어요. 선택지 순서를 바꾸면 답의 3.4%가 달라졌다는 결과는 [arXiv 2611.18655](https://arxiv.org/html/2611.18655)에 있고, 저자가 영어 모델 하나를 직접 잰 값이에요.
- 한국어용으로 카카오가 낸 `kanana-2-v-decide-3b-2611`도 있어요. 확인한 날 Ollama 목록에는 없어서 돌려 보지 않았어요.
- Windows에서 `d3:2b`를 실행해 보지 않았어요. 메모리 8GB 컴퓨터에서도 재지 않았어요.
- `module 'ollama' has no attribute 'systemone'`은 `ollama` 0.4.7에서 받은 메시지예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 모델 골라 쓰기 1강 · 모델 종류와 멀티모달](../184-model-types) · [커리큘럼](../README.md) · [다음: 로컬 모델 골라 쓰기 3강 · 모델 비교하고 고르기 →](../186-compare-models)

<!-- /curriculum:nav -->
