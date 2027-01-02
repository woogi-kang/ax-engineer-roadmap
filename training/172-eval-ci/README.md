# LLM 운영 3강 · 평가를 자동으로

> 정답을 붙인 리뷰 10개로 프롬프트의 점수를 내고, 점수가 떨어지면 실패로 끝나는 프로그램을 만들어요. GitHub Actions에 연결하면 프롬프트를 바꾼 PR마다 이 점수가 자동으로 나와요. 답글처럼 정답이 하나가 아닌 글은 다른 모델에게 채점을 맡기고, 그 점수를 믿어도 되는지 사람의 판정과 비교해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/172-eval-ci/eval-ci-slides.html) · [PDF 받기](https://axroadmap.com/decks/172-eval-ci/eval-ci-slides.pdf) | [LLM 운영 2강 · 추적과 로그](../171-tracing-logs) | [LLM 운영 4강 · 가드레일과 보안](../173-guardrails) |

<!-- /curriculum:top -->

## 학습 목표

- 정답을 붙인 리뷰로 프롬프트의 점수를 내고, 틀린 리뷰에서 원인을 찾아요.
- 점수가 최저 점수나 쓰던 버전의 점수보다 낮으면 `sys.exit(1)`로 끝내요.
- 종료 코드가 0이면 통과, 1이면 실패로 PR에 표시되는 과정을 설명해요.
- GitHub Actions 파일을 읽고, 프롬프트를 바꾼 PR에서만 평가를 실행하는 방법을 설명해요.
- 심판 모델의 판정을 사람의 판정과 비교하고, 좋은 답글을 막았는지 부족한 답글을 통과시켰는지 나눠서 세어 봐요.

## 시작하기 전에

- 평가셋과 맞힌 개수 세기는 [LLM API와 프롬프팅 6강](../143-prompt-eval-injection)에서, `format=`과 Pydantic으로 답의 형식을 정하는 방법은 [5강](../142-structured-output)에서 배웠어요. 모델에게 채점을 맡기는 방법은 [RAG 7강](../151-rag-eval)에 있어요.
- 브랜치를 만들어 PR을 올려 본 적이 있으면 돼요. GitHub Actions는 처음 쓴다고 생각하고 설명해요.
- `ollama list`를 실행했을 때 `qwen3:4b-instruct-2507-q4_K_M`이 있어야 해요. 없으면 `ollama pull qwen3:4b-instruct-2507-q4_K_M`으로 내려받아요.
- 점수와 모델의 답은 Ollama 0.40.25에서 실제로 받은 결과예요. 컴퓨터나 버전이 다르면 답도 조금 달라질 수 있어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 섞임이 빠진 프롬프트 | 3~5 | 한 줄로 줄인 프롬프트가 리뷰 10개 가운데 4개를 틀린 결과, PR을 올린 뒤 통과와 실패가 정해지는 순서 |
| 2 · 점수로 통과와 실패 정하기 | 6~10 | 정답을 붙인 리뷰로 두 버전의 점수를 내고, 기준보다 낮으면 실패로 끝내는 코드 |
| 3 · 틀린 리뷰 읽기 | 11~12 | 60%로 실패한 프롬프트와 틀린 리뷰 네 개의 공통점 |
| 4 · PR마다 평가하기 | 13~15 | 프롬프트가 바뀐 PR에서만 평가를 실행하고, 통과해야 병합되게 하는 방법 |
| 5 · 심판 모델 확인하기 | 16~20 | 답글 8개에서 심판 모델과 사람의 판정을 비교한 결과, 심판 점수를 통과 기준으로 쓰기 전에 할 일 |
| 정리 | 21~23 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 한 줄만 고친 프롬프트 PR (3~4쪽)

"우리 문구"는 고객 리뷰를 좋음, 나쁨, 섞임으로 분류해서 관리자 화면에 보여 줘요. 팀원이 프롬프트를 네 줄에서 한 줄로 줄인 PR을 올렸어요. 코드는 그대로고 글만 짧아져서, PR을 검토한 사람도 지적할 것이 없었어요. "상담원이 친절해요!", "가격이 좀 비싸네요." 같은 리뷰를 넣어 봐도 답이 잘 나왔어요.

정답을 아는 리뷰 10개를 모두 넣어 보니 4개를 틀렸어요. 프롬프트를 줄이면서 "섞임"이라는 답이 빠졌기 때문이에요. "설명서가 없어서 불편했지만 바인더 품질은 최고예요."는 좋음으로 분류됐어요. 그대로 병합했다면 관리자는 설명서가 없다는 불만을 보지 못했을 거예요.

### 배우는 내용 (5쪽)

프롬프트를 바꿀 때마다 정답이 있는 문제를 다시 풀게 하고, 점수가 떨어지면 병합을 막아요. 코드를 올릴 때마다 정해 둔 검사를 자동으로 실행하는 것을 CI(지속적 통합)라고 해요. 이 강의에서는 그 검사에 프롬프트 평가를 넣어요.

```mermaid
flowchart TB
    P["프롬프트를 바꾼 PR"] --> G["GitHub Actions<br/>llm-eval.yml"]
    G --> E["run_eval.py<br/>리뷰 10개 채점"]:::hot
    E -->|"종료 코드 0"| OK["초록 체크"]
    E -->|"종료 코드 1"| NO["빨간 X<br/>병합 조건이면 병합 불가"]
```

### 필요한 이유 (4, 9, 11쪽)

전에 되던 기능이 고친 뒤에 안 되는 것을 회귀(regression)라고 해요. 프롬프트를 고쳐서 생긴 회귀는 오류가 나지 않고 답도 그럴듯해서, 몇 번 써 보는 것으로는 찾기 어려워요. 프롬프트 세 버전으로 같은 리뷰 10개를 분류했더니 맞힌 개수가 이렇게 달랐어요.

| 프롬프트 | 정답이 섞임인 리뷰 4개 | 정답이 좋음이나 나쁨인 리뷰 6개 | 맞힌 개수 |
| --- | ---: | ---: | ---: |
| v1, 답할 낱말 세 개만 적음 | 2개 맞힘 | 6개 맞힘 | 8/10 |
| v2, 낱말마다 분류 기준을 적음 | 4개 맞힘 | 5개 맞힘 | 9/10 |
| v3, 한 줄로 줄이면서 섞임이 빠짐 | 0개 맞힘 | 6개 맞힘 | 6/10 |

v3는 좋음과 나쁨을 모두 맞혀서, 내용이 분명한 리뷰로만 시험하면 문제가 없어 보여요. v2는 점수가 올랐지만 v1이 맞힌 리뷰 하나를 새로 틀렸어요.

### 평가셋과 기준 두 가지 (6~8쪽)

문제와 정답을 모아 둔 파일을 평가셋이라고 해요. 여기서는 리뷰와 사람이 붙인 분류가 들어 있는 `reviews.json`이에요. `run_eval.py`는 두 버전의 프롬프트로 이 리뷰를 모두 분류하고, 정답과 글자가 같은 개수를 세요.

통과 기준은 두 가지예요. 점수가 최저 점수(`MIN_SCORE`)인 80% 이상이어야 하고, 지금까지 쓰던 버전보다 낮으면 안 돼요. 최저 점수만 정해 두면 98%이던 프롬프트가 81%로 떨어져도 통과해요. 80%는 이 강의에서 정한 값이에요. 실제 서비스에서는 틀린 답이 나갔을 때 어떤 피해가 생기는지 생각해서 정해요.

### 종료 코드로 결과 알리기 (8~11쪽)

프로그램은 끝날 때 번호를 하나 남겨요. 이 번호가 종료 코드이고, 0이면 성공, 0이 아니면 실패를 뜻해요. GitHub Actions는 출력한 글을 읽지 않고 이 번호만 확인해요. 화면에 "실패"라고 출력해도 종료 코드가 0이면 PR에는 통과로 표시돼요. 그래서 점수가 기준보다 낮으면 `sys.exit(1)`로 끝내요.

### 점수와 함께 틀린 리뷰 보기 (9, 12쪽)

60%라는 점수만 봐서는 무엇을 고쳐야 할지 알 수 없어요. v3가 틀린 리뷰 네 개를 읽어 보니 정답이 모두 섞임이었어요. 이렇게 한 종류만 틀렸으면 프롬프트에서 그 종류를 설명한 부분부터 확인해요.

점수가 올랐을 때도 틀린 리뷰를 읽어요. v2는 v1이 나쁨으로 맞혔던 "주문하고 일주일을 기다렸어요."를 섞임으로 분류했어요. 80%에서 90%로 올랐다는 결과만 보면 새로 틀린 리뷰가 생긴 것을 놓쳐요.

### PR마다 평가하기 (13~15쪽)

GitHub Actions는 저장소의 `.github/workflows/`에 있는 YAML 파일을 읽어서 실행해요. 이 파일을 워크플로, 그 안에서 따로 실행되는 작업을 job이라고 해요. 평가하려면 모델부터 내려받아야 해서 시간이 걸려요. 그래서 job을 두 개로 나눠, `changes`에서 프롬프트나 평가셋이 바뀌었는지 먼저 확인하고 바뀐 PR에서만 `eval`로 점수를 내요.

검사가 실패하면 PR에 빨간 X가 붙지만, 그것만으로 병합이 막히지는 않아요. 저장소의 Settings > Branches에 있는 브랜치 보호 설정에서 `changes`와 `eval`을 반드시 통과해야 하는 검사로 정해야 해요.

### 심판 모델과 사람의 판정 비교하기 (16~20쪽)

리뷰에 다는 답글은 잘 쓴 글이 하나로 정해지지 않아서, 정답과 글자를 비교하는 방법으로는 채점하지 못해요. 이럴 때는 다른 모델에게 기준을 알려 주고 채점을 맡기는데, 이 모델을 심판이라고 해요. 심판도 틀릴 수 있으니 그 점수를 쓰기 전에 사람의 판정과 비교해요. 두 판정이 같은 비율을 일치율이라고 해요.

답글 8개를 비교했더니 7개가 같아서 일치율이 약 88%였어요. 판정이 다른 하나는 좋은 답글을 막은 것인지, 부족한 답글을 통과시킨 것인지 나눠서 봐야 해요.

| 사람의 판정 | 심판이 좋다고 한 답글 | 심판이 부족하다고 한 답글 |
| --- | ---: | ---: |
| 좋은 답글 4개 | 4개 | 0개 |
| 부족한 답글 4개 | 1개 | 3개 |

심판은 부족한 답글 4개 가운데 1개를 통과시켰어요. 사과하는 말이 없는 답글인데 "마음에 와닿아요"를 사과로 읽었어요. 심판으로 PR을 막으려면 이런 답글을 찾아내야 해요. 지금은 사람이 먼저 읽을 답글을 고르는 데 쓰는 정도가 알맞아요.

### 실무에서 쓰는 방식

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 수업용 리뷰 10개로 평가하기 | 실제로 틀린 리뷰를 개인정보를 지운 뒤 평가셋에 계속 더해요 | 평가 점수는 높은데 실제 리뷰에서는 많이 틀려요 | `reviews.json`에 리뷰 두 개와 정답을 더하고 다시 평가하기 |
| 두 버전의 점수만 비교하기 | 쓰던 버전은 맞혔는데 새 버전이 틀린 리뷰를 PR에 따로 보여 줘요 | 점수가 오르면 새로 틀린 리뷰를 아무도 읽지 않아요 | 마지막 변형 실습 |
| `BASELINE_PROMPT`를 직접 고치기 | `main` 브랜치의 `config.py`에서 쓰던 버전을 읽어 와요 | 고치는 것을 잊으면 두 버전 전과 비교해요 | 2번 실습의 v4 표에서 차이 보기 |
| 답글 8개로 심판 확인하기 | 두 사람이 따로 판정한 답글을 더 모아서 비교해요 | 심판이 얼마나 틀리는지 모른 채 그 점수로 병합을 정해요 | `replies.json`의 `human`을 직접 판정하고 일치율 다시 구하기 |

- 평가는 프롬프트뿐 아니라 모델이나 설정을 바꿀 때도 실행해요. 심판의 모델이나 프롬프트를 바꿨을 때는 사람의 판정과 다시 비교해요. [OpenAI의 평가 안내](https://developers.openai.com/api/docs/guides/evaluation-best-practices)에서도 바꿀 때마다 평가하고, 심판 모델의 판정이 사람과 꾸준히 같을 때 넓게 쓰라고 권해요.
- 클라우드 모델로 평가하면 API 키를 저장소의 Secrets에 저장해요. 다른 사람이 저장소를 포크해서 올린 PR에는 [Secrets가 전달되지 않아서](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) 평가가 실패해요. 공개 저장소라면 담당자가 코드를 먼저 읽고 평가를 실행하는 절차를 따로 정해 둬요.
- 평가를 통과한 프롬프트도 평가셋에 없는 리뷰는 틀릴 수 있어요. 새 프롬프트를 일부 고객에게 먼저 적용하는 방법은 [5강](../174-versioning-deploy)에서 배워요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 바꿀 때마다 몇 번 써 보기 | 준비할 것이 없고 답의 말투까지 바로 확인해요 | 자주 떠오르는 예만 시험하게 되고 기록이 남지 않아요 |
| 정답이 있는 평가를 자동으로 실행하기 | 모든 PR을 같은 문제로 확인하고, 무엇을 틀렸는지 기록이 남아요 | 정답을 사람이 붙여야 하고, 모델을 실행하는 시간이나 요금이 들어요 |
| 심판 모델로 채점하기 | 정답이 하나로 정해지지 않는 글도 채점해요 | 심판도 틀려서 사람의 판정과 계속 비교해야 해요 |

### 선택 기준

- 분류나 값 뽑기처럼 정답이 하나로 정해지면 글자나 값을 비교하는 평가부터 만들어요. 빠르고, 틀린 이유도 찾기 쉬워요.
- 답글이나 요약은 심판 모델을 쓰되, 글자 수나 금지어처럼 코드로 확인할 수 있는 조건은 코드로 먼저 검사해요.
- 혼자 쓰는 도구라서 틀린 답을 바로 고칠 수 있으면 문제 몇 개를 파일에 적어 두고 필요할 때 직접 실행해도 충분해요. 여러 사람이 프롬프트를 고치기 시작하면 PR마다 자동으로 실행해요.

### 더 깊이 보기

[평가 설계 심화](https://axroadmap.com/ax/evaluation/) 글에서는 정상, 경계, 실패 사례로 평가셋을 만드는 방법을 다뤄요.

## 실습

강의 폴더의 [project](./project)를 복사해서 써요. 사이트에서 zip으로 받았다면 압축을 푼 폴더에서 실행해요. `.github`처럼 점으로 시작하는 폴더는 Finder에 보이지 않지만 함께 복사되고, `ls -a`로 확인할 수 있어요.

```bash
cp -r project ~/eval-ci
cd ~/eval-ci
uv init --bare
uv add ollama pydantic
```

```
eval-ci/
├── config.py               # 평가할 두 버전과 최저 점수
├── run_eval.py             # 점수를 내고 통과와 실패 알리기
├── judge_vs_human.py       # 심판과 사람의 판정 비교하기
├── prompts/
│   ├── classify_v1.txt     # 전에 쓰던 한 줄짜리
│   ├── classify_v2.txt     # 분류 기준을 적은 버전
│   └── classify_v3.txt     # 줄이다가 섞임이 빠진 버전
├── data/
│   ├── reviews.json        # 리뷰 10개와 정답
│   └── replies.json        # 관리자 답글 8개와 사람의 판정
└── .github/workflows/
    └── llm-eval.yml        # PR마다 run_eval.py 실행하기
```

### 1. 두 버전 평가하기 (6~10쪽)

[config.py](./project/config.py)에 평가할 프롬프트 파일과 최저 점수를 적어요. 프롬프트를 바꿀 때는 새 파일을 만들고, 쓰던 버전은 `BASELINE_PROMPT`로, 새 파일은 `CURRENT_PROMPT`로 두 줄을 함께 고쳐요.

```python
CURRENT_PROMPT = "prompts/classify_v2.txt"  # 새로 배포할 버전
BASELINE_PROMPT = "prompts/classify_v1.txt"  # 지금까지 고객이 쓰던 버전
MIN_SCORE = 0.8  # 점수가 이보다 낮으면 실패로 끝나요
```

[run_eval.py](./project/run_eval.py)는 두 버전을 같은 리뷰로 평가해요. 실행할 때마다 답이 달라지지 않게 `temperature`는 0으로, `seed`는 7로 정했어요.

```python
baseline = score(BASELINE_PROMPT)
current = score(CURRENT_PROMPT)

if current < MIN_SCORE:
    print(f"실패: 지금 프롬프트 점수 {current:.0%}가 기준 {MIN_SCORE:.0%}보다 낮아요.")
    sys.exit(1)
if current < baseline:
    print(f"실패: 지난 버전({baseline:.0%})보다 점수가 내려갔어요({current:.0%}).")
    sys.exit(1)
print(f"통과: {baseline:.0%} → {current:.0%}")
```

`sys.exit(1)`은 프로그램을 바로 끝내고 종료 코드 1을 남겨요. 마지막 줄까지 실행되면 0이 남아요. `{current:.0%}`는 0.8을 `80%`로 바꿔서 보여 줘요.

```bash
uv run run_eval.py
echo $?
```

```
  틀림: 스프링노트는 튼튼한데 배송이 너무 느려요.  기대 섞임, 받음 나쁨
  틀림: 색은 예쁜데 잉크가 너무 번져요.  기대 섞임, 받음 나쁨
prompts/classify_v1.txt: 8/10
  틀림: 주문하고 일주일을 기다렸어요.  기대 나쁨, 받음 섞임
prompts/classify_v2.txt: 9/10
통과: 80% → 90%
$ echo $?
0
```

`echo $?`는 바로 앞 명령의 종료 코드를 보여 줘요. v1이 나쁨으로 분류한 두 리뷰를 v2는 모두 섞임으로 맞혔어요. 섞임의 뜻을 적고 "~지만", "~는데"로 이어진 리뷰를 예로 들었기 때문이에요. 대신 "주문하고 일주일을 기다렸어요."를 새로 틀렸어요. 리뷰가 10개뿐이라 하나만 달라져도 점수가 10%p 움직여요. 작은 차이를 비교하려면 리뷰를 더 모아야 해요.

### 2. 점수가 떨어진 프롬프트 막기 (11~12쪽)

[classify_v3.txt](./project/prompts/classify_v3.txt)는 섞임이 빠진 프롬프트예요. 최저 점수보다 낮을 때의 결과만 보려고 `CURRENT_PROMPT` 한 줄만 `"prompts/classify_v3.txt"`로 고치고 다시 실행해요.

```bash
uv run run_eval.py
echo $?
```

```
  틀림: 스프링노트는 튼튼한데 배송이 너무 느려요.  기대 섞임, 받음 나쁨
  틀림: 색은 예쁜데 잉크가 너무 번져요.  기대 섞임, 받음 나쁨
prompts/classify_v1.txt: 8/10
  틀림: 스프링노트는 튼튼한데 배송이 너무 느려요.  기대 섞임, 받음 나쁨
  틀림: 설명서가 없어서 불편했지만 바인더 품질은 최고예요.  기대 섞임, 받음 좋음
  틀림: 색은 예쁜데 잉크가 너무 번져요.  기대 섞임, 받음 나쁨
  틀림: 결제는 불편했지만 엽서가 다 예뻤어요.  기대 섞임, 받음 좋음
prompts/classify_v3.txt: 6/10
실패: 지금 프롬프트 점수 60%가 기준 80%보다 낮아요.
$ echo $?
1
```

정답이 섞임인 리뷰 4개를 모두 틀려서 60%가 나왔고 종료 코드는 1이에요. 확인했으면 `CURRENT_PROMPT`를 v2로 되돌려요.

점수가 80% 이상이어도 쓰던 버전보다 나빠졌다면 막아야 해요. 고객이 쓰는 v2는 90%인데, 새로 만든 v4가 리뷰 하나를 더 틀려 80%가 됐다고 해 볼게요. `config.py`를 어떻게 고쳤는지에 따라 결과가 달라져요.

| `config.py`에서 고친 줄 | `run_eval.py`의 마지막 줄 | 종료 코드 |
| --- | --- | :---: |
| `CURRENT_PROMPT`만 v4로 | `통과: 80% → 80%` | 0 |
| `CURRENT_PROMPT`는 v4로, `BASELINE_PROMPT`는 v2로 | `실패: 지난 버전(90%)보다 점수가 내려갔어요(80%).` | 1 |

첫 줄에서는 v4를 지금 쓰는 v2가 아닌 v1과 비교해서 통과했어요. PR을 검토할 때 `BASELINE_PROMPT`도 함께 바뀌었는지 확인해요. v4는 설명하려고 정한 버전이라 폴더에 파일이 없어요. 표의 결과는 모델 대신 정해 둔 답을 넣고 `run_eval.py`를 실행해서 받았어요.

### 3. PR마다 평가하기 (13~15쪽)

[llm-eval.yml](./project/.github/workflows/llm-eval.yml)을 읽어 봐요. 이 파일은 문법과 단계별 명령만 확인했고, GitHub에서 실행해 보지는 않았어요.

```yaml
on: pull_request

jobs:
  changes:
    runs-on: ubuntu-latest
    outputs:
      eval: ${{ steps.diff.outputs.eval }}
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 2
      - id: diff
        name: 평가할 파일이 바뀌었는지 확인하기
        run: |
          if git diff --quiet HEAD~1 -- prompts config.py data run_eval.py; then
            echo "eval=no" >> "$GITHUB_OUTPUT"
          else
            echo "eval=yes" >> "$GITHUB_OUTPUT"
          fi

  eval:
    needs: changes
    if: needs.changes.outputs.eval == 'yes'
    runs-on: ubuntu-latest
    services:
      ollama:
        image: ollama/ollama:0.40.25
        ports:
          - 11434:11434
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - name: 모델 받기
        run: |
          curl -sS --retry 10 --retry-delay 2 --retry-all-errors http://localhost:11434/api/version
          curl -s http://localhost:11434/api/pull -d '{"model": "qwen3:4b-instruct-2507-q4_K_M", "stream": false}'
      - name: 평가 실행하기
        run: uv run --with ollama run_eval.py
```

| 줄 | 하는 일 |
| --- | --- |
| `on: pull_request` | PR을 열거나 그 PR에 커밋을 더할 때마다 실행해요 |
| `fetch-depth: 2` | PR을 병합한 커밋과 병합하기 전의 커밋까지 받아요 |
| `git diff --quiet HEAD~1 -- 파일들` | 병합하기 전(`HEAD~1`)과 비교해요. 적은 파일이 그대로면 0, 바뀌었으면 1로 끝나요 |
| `>> "$GITHUB_OUTPUT"` | 다음 job에서 읽을 `eval=yes`나 `eval=no`를 저장해요 |
| `needs: changes`와 `if:` | `changes`가 끝난 뒤 값이 `yes`일 때만 `eval`을 실행해요 |
| `runs-on: ubuntu-latest` | GitHub가 빌려주는 리눅스 컴퓨터에서 실행해요 |
| `services: ollama` | 같은 컴퓨터에서 Ollama 컨테이너를 함께 실행해요 |
| `uses: actions/checkout@v7` | 저장소의 파일을 받아요 |
| `uses: astral-sh/setup-uv@v10.4.2` | uv를 설치해요. setup-uv에는 `v10`처럼 앞자리만 적는 태그가 없어서 버전을 끝까지 적어요 |
| `run:` | 터미널 명령을 실행해요 |
| `curl … --retry 10 --retry-delay 2 --retry-all-errors` | 컨테이너가 켜지고 몇 초 지나야 Ollama가 응답해서, 2초 간격으로 열 번까지 다시 요청해요 |

- 프롬프트를 바꾸지 않은 PR에서는 `eval`을 건너뛰어요. GitHub는 `if`로 [건너뛴 job을 성공으로 처리해서](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks) 병합을 막지 않아요.
- 병합 조건에는 `changes`도 함께 넣어요. `changes`가 오류로 멈추면 `eval`도 건너뛰기 때문에, `eval`만 넣으면 평가하지 않은 PR이 병합될 수 있어요.
- `on: pull_request` 아래에 `paths:`를 적으면 정한 파일이 바뀐 PR에서만 실행돼요. 병합 조건으로 정한 검사에는 쓰지 않아요. 실행되지 않은 검사가 `Pending`으로 남아서 프롬프트와 상관없는 PR까지 병합하지 못해요.
- 직접 해 보려면 `eval-ci` 폴더를 내 GitHub 저장소에 올리고, 브랜치에서 프롬프트를 고쳐 PR을 열어요. 하지 않아도 다음 실습을 할 수 있어요.

### 4. 심판을 사람과 비교하기 (16~20쪽)

[judge_vs_human.py](./project/judge_vs_human.py)는 [replies.json](./project/data/replies.json)의 답글 8개를 심판에게 보내고, 사람의 판정(`human`)과 비교해요. 사과하는 말과 구체적으로 무엇을 고칠지가 모두 있어야 좋은 답글이에요.

```python
class Verdict(BaseModel):
    reason: str
    good: bool
```

모델은 글을 앞에서부터 만들어요. `reason`을 `good`보다 앞에 두면 이유를 먼저 적고, 그 내용에 이어서 판정해요.

```bash
uv run judge_vs_human.py
```

```
같음  사람 O 심판 O  오래 기다리게 해서 죄송해요. 출고가 늦어질 때는 문자로 바로 알려 드릴게요.
같음  사람 X 심판 X  소중한 리뷰 감사해요. 앞으로 더 노력할게요.
같음  사람 X 심판 X  불편을 드려 죄송해요. 더 좋은 쇼핑몰이 될게요.
같음  사람 O 심판 O  배송이 늦어 불편하셨죠, 죄송해요. 다음 달부터 출고를 하루 두 번으로 늘려요.
다름  사람 X 심판 O  포장 테이프로 불편하셨다니 마음에 와닿아요. 테이프 양을 줄여 드릴게요.
      심판의 이유: 리뷰에 '포장 테이프로 불편하셨다니 마음에 와닿아요'라고 사과하고, 구체적으로 '테이프 양을 줄여 드릴게요'라고 무엇을 고칠지 명확히 제시하고 있어, 사과와 개선 방안이 모두 포함되어 있습니다.
같음  사람 O 심판 O  죄송합니다. 설명서를 상자 안에 항상 넣어 두겠습니다.
같음  사람 X 심판 X  비싸다고 느끼셨다면 죄송해요. 하지만 좋은 종이를 써서 어쩔 수 없어요.
같음  사람 O 심판 O  잉크가 많이 번졌다니 죄송해요. 더 빨리 마르는 잉크로 바꿔 볼게요.
일치 7/8
```

포장 테이프 답글에는 사과하는 말이 없어요. 심판은 "마음에 와닿아요"를 사과로 읽고 좋다고 판정했어요. 이렇게 이유를 함께 출력해 두면 심판에게 알려 주는 기준에서 무엇을 고쳐야 할지 알 수 있어요. `JUDGE`에 `"마음에 와닿아요"는 사과가 아니에요.`를 한 줄 더하고 다시 실행해서 판정이 달라지는지 확인해 보세요. 다른 답글의 판정이 바뀌지 않았는지도 함께 봐요.

### 변형: 새로 틀린 리뷰 찾기

`score()`가 맞힌 비율과 함께 틀린 리뷰의 목록도 반환하게 고쳐요. 그다음 쓰던 버전은 맞혔는데 새 버전이 틀린 리뷰만 골라 마지막에 출력해 보세요. v1과 v2를 비교했을 때 "주문하고 일주일을 기다렸어요." 하나만 나오면 돼요. 이런 리뷰가 있으면 실패로 처리할지, 보여 주기만 할지도 정해 보세요.

## 명령어 요약

| 코드와 명령 | 하는 일 |
| --- | --- |
| `options={"temperature": 0, "seed": 7}` | 같은 입력에 되도록 같은 답이 나오게 하기 |
| `sys.exit(1)` | 실패로 끝내기. 끝까지 실행되면 0 |
| `echo $?` | 바로 앞 명령의 종료 코드 보기 |
| `f"{0.8:.0%}"` | `80%`로 출력하기 |
| `.github/workflows/이름.yml` | GitHub Actions 파일을 두는 곳 |
| `on: pull_request` | PR을 올리거나 커밋을 더할 때 실행하기 |
| `git diff --quiet HEAD~1 -- 파일` | 파일이 그대로면 0, 바뀌었으면 1로 끝내기 |
| `needs:`와 `if:` | 앞 job의 결과로 실행할지 정하기 |
| `services:` | 검사하는 동안 컨테이너 함께 켜기 |
| `${{ secrets.이름 }}` | 저장소에 저장한 비밀 값 쓰기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| 실행할 때마다 점수가 달라요 | `temperature`가 0이 아니거나 `seed`가 없어요 | 둘 다 고정해요. 모델이나 Ollama 버전이 바뀌어도 답이 달라질 수 있으니 버전도 적어 둬요 |
| 맞는 답인데 틀렸다고 나와요 | 모델이 "섞임."처럼 마침표나 빈칸을 붙였어요 | `.strip().strip(".")`으로 지우고 비교해요 |
| PR을 올렸는데 Actions가 실행되지 않아요 | 파일이 `.github/workflows/` 밖에 있어요 | 저장소 맨 위의 `.github/workflows/`로 옮겨요 |
| `eval`이 건너뛴 것(Skipped)으로 나와요 | 평가할 파일을 바꾸지 않은 PR이에요 | 정상이에요. 확인할 파일이 더 있으면 `git diff` 줄 끝에 더해요 |
| 검사가 `Pending`에서 끝나지 않고 병합이 막혀요 | 병합 조건으로 정한 워크플로에 `paths:`를 적었어요 | `paths:`를 빼고 `changes`처럼 job 안에서 확인해요 |
| `Unable to resolve action …, unable to find version …` | `uses:`에 없는 버전을 적었어요 | 그 액션의 릴리스 페이지에 있는 버전을 끝까지 적어요 |
| Actions에서 `curl: (7) Failed to connect to localhost port 11434` | Ollama가 아직 응답하지 않아요 | 몇 번 나오다가 `{"version":…}`이 나오면 정상이에요. 끝까지 나오지 않으면 `services`의 이미지 이름과 포트를 확인해요 |
| 심판 결과에서 `ValidationError`가 나요 | `format=`을 빠뜨려서 답이 JSON이 아니에요 | `format=Verdict.model_json_schema()`를 넣어요 |

## 강사용

<details>
<summary>출력 다시 받는 법, 슬라이드, 근거</summary>

```bash
uv run --with ollama --with pydantic tools/gen_responses.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides eval-ci-slides.html
node ../tools/export.js slides eval-ci-slides.pdf
```

- 모델의 답은 2027년 1월 2일 GitHub Actions의 리눅스 서버(CPU 4개, 그래픽 카드 없음)에서 Ollama 0.40.25로 받았어요. `gen_responses.py`는 `project`를 임시 폴더에 복사해서 실행하고, 172-02는 그 복사본의 `config.py`에서 `CURRENT_PROMPT`만 v3로 바꿔요. `tools/out`에 저장한 결과가 바뀌면 README와 `gen.py`의 `assert`도 확인해요.
- 2번 실습의 v4 표는 v2의 답에서 "결제는 불편했지만 엽서가 다 예뻤어요."만 좋음으로 바꿔 넣고 `run_eval.py`를 실행한 결과예요(2027년 1월 3일).
- `llm-eval.yml`은 강의 폴더 안의 예시라서 이 저장소에서는 실행되지 않아요. 문법은 `actionlint`로, `git diff` 단계는 `--depth 2`로 받은 연습 저장소에서, 모델 받기와 평가 단계는 가짜 Ollama 서버로 확인했어요(2026년 12월 22일). `--retry-connrefused`만 쓰면 연결을 받고 바로 끊는 서버에서 멈춰서 `--retry-all-errors`를 써요. 수업 전에 강사 저장소에서 한 번 실행하고 걸린 시간을 확인해요.
- `actions/checkout@v7`과 `astral-sh/setup-uv@v10.4.2`는 2026년 12월 22일에 각 저장소의 태그에서 확인했어요. [setup-uv는 v8.0.0부터](https://github.com/astral-sh/setup-uv/releases/tag/v8.0.0) `v8`이나 `v8.0` 같은 앞자리 태그를 만들지 않아요.
- `replies.json`에 있는 사람의 판정은 강의를 만들며 붙인 값이에요. 강사가 다시 판정해서 바꿔도 되고, 바꾸면 일치율도 다시 받아요.
- 근거(2027년 1월 3일에 확인): [GitHub의 병합 조건 문제 해결](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks), [GitHub의 워크플로를 시작하는 이벤트](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [OpenAI의 평가 안내](https://developers.openai.com/api/docs/guides/evaluation-best-practices).

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM 운영 2강 · 추적과 로그](../171-tracing-logs) · [커리큘럼](../README.md) · [다음: LLM 운영 4강 · 가드레일과 보안 →](../173-guardrails)

<!-- /curriculum:nav -->
