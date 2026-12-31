# LLM 운영 3강 · 평가를 자동으로

> 프롬프트 한 줄을 고쳤을 뿐인데 어제 잘 나누던 리뷰를 오늘 틀리기 시작할 수 있어요. 사람이 매번 손으로 다시 재면 언젠가 빠뜨려요. 이 강의에서는 리뷰 나누기 평가셋으로 점수를 내고, 점수가 기준보다 낮거나 지난 판보다 내려가면 실패로 끝나는 평가 파일을 만들어요. 그 파일을 GitHub Actions에 걸어 프롬프트를 바꾸는 PR마다 저절로 돌게 하고, 답글을 채점하는 LLM 심판이 사람 판정과 얼마나 맞는지도 재요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/172-eval-ci/eval-ci-slides.html) · [PDF 받기](https://axroadmap.com/decks/172-eval-ci/eval-ci-slides.pdf) | [LLM 운영 2강 · 추적과 로그](../171-tracing-logs) | [LLM 운영 4강 · 가드레일과 보안](../173-guardrails) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. GitHub Actions 파일은 문법과 각 단계의 명령을 내 컴퓨터에서 확인했고, GitHub에서 실제로 돌려 보지는 않았어요.

## 학습 목표

- 정답을 붙인 평가셋으로 프롬프트 점수를 내고, 틀린 항목을 찍어 봐요.
- 기준 점수와 지난 판 점수를 정하고, 못 넘으면 `sys.exit(1)`로 실패를 알려요.
- 끝난 번호(종료 코드) 0과 1이 자동 검사에서 통과와 실패가 되는 까닭을 말해요.
- GitHub Actions 파일을 읽고, 프롬프트를 바꾼 PR에서만 평가가 돌게 하는 방법을 말해요.
- LLM 심판의 판정을 사람 판정과 맞춰 보고, 심판을 믿어도 되는 만큼을 숫자로 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 평가셋, 맞힌 개수 세기 | LLM API와 프롬프팅 6강 |
| `format=`과 Pydantic으로 정해진 모양 받기 | LLM API와 프롬프팅 5강 |
| LLM 심판과 심판 다시 보기 | RAG 7강 |
| 브랜치, PR | 터미널과 Git |

Ollama를 켜고, 앞 과목에서 받은 모델이 있는지 봐요.

```bash
ollama list
```

목록에 `qwen3:4b-instruct-2507-q4_K_M`이 있어야 해요. 없으면 `ollama pull qwen3:4b-instruct-2507-q4_K_M`으로 받아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 한 줄로 줄인 v3, 손으로 써 볼 때와 열 개를 다 돌릴 때, 큰 그림 |
| 2 · 점수로 막기 | 6~10 | 평가셋, `config.py`의 판과 바닥 점수, `run_eval.py`, v2 통과와 `echo $?`, 종료 코드 0과 1 |
| 3 · 나빠진 프롬프트 | 11~12 | v3가 바닥에 걸려 1로 끝나는 모습, 틀린 항목 읽기 |
| 4 · PR마다 돌리기 | 13~15 | 바뀐 파일을 먼저 보는 `changes`, 평가하는 `eval`과 `services`, PR에 빨간 X가 붙는 흐름(그림) |
| 5 · 심판 맞춰 보기 | 16~20 | 사람 판정, `judge_vs_human.py`, 일치율 75%, 다른 두 건 읽기, 심판 점수를 쓰는 때 |
| 정리 | 21~23 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **회귀(regression)**: 전에 되던 것이 고친 뒤 안 되는 것이에요. 새 기능을 확인하는 것만으로는 못 잡아요. 옛 문제를 매번 다시 풀어 봐야 잡혀요.
- **평가셋**: 질문과 정답 묶음이에요. 운영에서 틀린 사례를 계속 옮겨 담아 자라요. RAG 7강의 평가셋, 2강에서 "확인 필요"로 모은 요청이 여기로 와요.
- **통과 기준**: 숫자 두 개를 정해요. 이보다 낮으면 안 되는 바닥(`MIN_SCORE`)과, 지난 판보다 내려가면 안 된다는 비교예요. 바닥만 있으면 100점이던 것이 81점으로 떨어져도 통과해요.
- **종료 코드**: 프로그램이 끝날 때 남기는 번호예요. 0이면 잘 끝남, 0이 아니면 실패예요. 자동 검사 도구는 글을 읽지 않고 이 번호만 봐요.
- **CI(지속 통합)**: 코드를 올릴 때마다 정해 둔 검사를 저절로 돌리는 것이에요. GitHub에서는 GitHub Actions가 이 일을 해요.
- **LLM 심판의 일치율**: 심판 판정이 사람 판정과 같은 비율이에요. 이 값이 낮으면 심판 점수를 통과 기준으로 쓰면 안 돼요.

### 더 깊이 보기

[평가 설계 심화](https://axroadmap.com/ax/evaluation/) 글에서는 정상, 경계, 실패 사례로 평가셋을 만들고, LLM 심판의 점수가 사람의 판정과 맞는지 확인해요.

## 실습

이 강의 폴더의 [project](./project)를 통째로 복사해요. 사이트에서 zip으로 받았다면 zip을 푼 폴더에서 쳐요. 점으로 시작하는 `.github`는 Finder에 안 보이지만 함께 복사돼요. 복사한 뒤 `ls -a`로 볼 수 있어요.

```bash
cp -r project ~/eval-ci
cd ~/eval-ci
uv init --bare
uv add ollama pydantic
```

```
eval-ci/
├── config.py               # 지금 쓰는 프롬프트, 비교할 지난 판, 기준 점수
├── run_eval.py             # 점수 내고 통과·실패 알리기
├── judge_vs_human.py       # 심판과 사람 판정 맞춰 보기
├── prompts/
│   ├── classify_v1.txt     # 지난 판(한 줄)
│   ├── classify_v2.txt     # 지금 판(뜻을 풀어 씀)
│   └── classify_v3.txt     # 실수로 나빠진 판
├── data/
│   ├── reviews.json        # 리뷰 10개와 정답(좋음, 나쁨, 섞임)
│   └── replies.json        # 사장님 답글 8개와 사람 판정
└── .github/workflows/
    └── llm-eval.yml        # PR마다 run_eval.py 돌리기
```

### 1. 점수로 막기

[config.py](./project/config.py)는 서비스가 쓰는 프롬프트 파일을 정해요. 프롬프트를 바꿀 때는 새 파일을 만들고 두 줄을 함께 고쳐요. 지금까지 쓰던 판을 `BASELINE_PROMPT`로 옮기고, 새 파일을 `CURRENT_PROMPT`에 적어요.

```python
CURRENT_PROMPT = "prompts/classify_v2.txt"  # 서비스가 쓸 새 판
BASELINE_PROMPT = "prompts/classify_v1.txt"  # 지금까지 쓰던 판. 새 판과 비교해요
MIN_SCORE = 0.8  # 이보다 낮으면 통과시키지 않아요
```

[run_eval.py](./project/run_eval.py)는 두 판을 같은 평가셋으로 재요. 같은 질문에 같은 답이 나오도록 `temperature`를 0으로, `seed`를 고정해요.

```python
baseline = score(BASELINE_PROMPT)
current = score(CURRENT_PROMPT)

if current < MIN_SCORE:
    print(f"실패: 지금 프롬프트 점수 {current:.0%}가 기준 {MIN_SCORE:.0%}보다 낮아요.")
    sys.exit(1)
if current < baseline:
    print(f"실패: 지난 판({baseline:.0%})보다 점수가 내려갔어요({current:.0%}).")
    sys.exit(1)
print(f"통과: {baseline:.0%} → {current:.0%}")
```

- `sys.exit(1)`은 프로그램을 그 자리에서 끝내고 종료 코드 1을 남겨요. 끝까지 가면 0이 남아요.
- `{current:.0%}`는 0.8을 `80%`로 찍어요.

```bash
uv run run_eval.py
echo $?
```

`echo $?`는 바로 앞 명령의 종료 코드를 찍어요.

```
  틀림: 뷰는 예쁜데 커피가 너무 써요.  기대 섞임, 받음 나쁨
  틀림: 주차는 불편했지만 디저트가 다 맛있었어요.  기대 섞임, 받음 좋음
prompts/classify_v1.txt: 8/10
prompts/classify_v2.txt: 10/10
통과: 80% → 100%
$ echo $?
0
```

- 지난 판 v1은 "뷰는 예쁜데 커피가 너무 써요"를 나쁨으로, "주차는 불편했지만 디저트가 다 맛있었어요"를 좋음으로 나눴어요. 칭찬과 불만이 같이 있는 리뷰를 한쪽으로 몰았어요.
- v2는 섞임의 뜻과 "~지만", "~는데"라는 힌트를 적어서 10개를 다 맞혔어요. 점수가 올랐고 바닥도 넘어서 0으로 끝났어요.
- 점수는 컴퓨터마다 조금 달라요. M1 Max에서는 v1이 7/10, v2가 9/10이라 `통과: 70% → 90%`가 나왔어요(2026-12-23). v2가 "주문하고 20분을 기다렸어요."를 섞임으로 나눴어요. 숫자가 달라도 바닥을 넘고 지난 판보다 높으면 통과예요.
- 리뷰 10개는 수업용이에요. 실제로는 수십에서 수백 개를 모아요. 개수가 적으면 한 개 차이가 10%p라서 우연히 오르내리기 쉬워요.

### 2. 나빠진 프롬프트가 막히는지

누군가 "답을 더 짧게" 하려고 v3를 만들었다고 해요. [classify_v3.txt](./project/prompts/classify_v3.txt)는 섞임을 빼먹었어요. 바닥 점수에 걸리는지부터 보려고, `config.py`의 `CURRENT_PROMPT`만 `"prompts/classify_v3.txt"`로 고치고 다시 돌려요.

```bash
uv run run_eval.py
echo $?
```

```
  틀림: 뷰는 예쁜데 커피가 너무 써요.  기대 섞임, 받음 나쁨
  틀림: 주차는 불편했지만 디저트가 다 맛있었어요.  기대 섞임, 받음 좋음
prompts/classify_v1.txt: 8/10
  틀림: 라떼는 고소한데 자리가 너무 좁아요.  기대 섞임, 받음 좋음
  틀림: 빨대가 없어서 불편했지만 커피 맛은 최고예요.  기대 섞임, 받음 좋음
  틀림: 뷰는 예쁜데 커피가 너무 써요.  기대 섞임, 받음 나쁨
  틀림: 주차는 불편했지만 디저트가 다 맛있었어요.  기대 섞임, 받음 좋음
prompts/classify_v3.txt: 6/10
실패: 지금 프롬프트 점수 60%가 기준 80%보다 낮아요.
$ echo $?
1
```

- 섞임 정답 4개를 모두 틀려서 60%가 됐고, 바닥 80%에 걸려 1로 끝났어요. 사람이 v3를 몇 번 써 봤다면 "좋음, 나쁨 잘 나오네"로 넘겼을 수 있어요.
- 틀린 항목이 찍히니 무엇이 빠졌는지 바로 보여요. 점수만 남기지 말고 틀린 항목을 꼭 찍어요.
- 확인이 끝나면 `CURRENT_PROMPT`를 v2로 되돌려요.

바닥을 넘는 판은 지난 판과 비교해야 걸려요. 지금 손님이 쓰는 v2는 100%예요. 여기서 리뷰 하나를 틀려 90%가 되는 v4를 만들었다고 해요. `config.py`를 어떻게 고쳤는지에 따라 결과가 달라요.

| `config.py`에서 고친 것 | 마지막 줄 | 종료 코드 |
| --- | --- | :---: |
| `CURRENT_PROMPT`만 v4로 | `통과: 80% → 90%` | 0 |
| `CURRENT_PROMPT`는 v4로, `BASELINE_PROMPT`는 v2로 | `실패: 지난 판(100%)보다 점수가 내려갔어요(90%).` | 1 |

- 첫 줄은 v4를 두 판 전인 v1(80%)과 비교해서 통과했어요. 그대로 병합하면 손님은 100%짜리 대신 90%짜리를 받아요.
- 그래서 새 판을 낼 때마다 지금까지 쓰던 판을 `BASELINE_PROMPT`로 옮겨요. PR을 볼 때도 이 줄이 함께 바뀌었는지 확인해요.
- v4는 설명하려고 만든 판이라 폴더에 없어요. 표는 모델 대신 정해 둔 답을 돌려주는 연습용 서버로 `run_eval.py`를 돌린 결과예요.

### 3. PR마다 저절로 돌리기

GitHub Actions는 저장소의 `.github/workflows/` 폴더에 있는 YAML 파일을 읽어요. 파일에 적힌 때(PR이 올라올 때 등)가 되면 GitHub의 컴퓨터를 빌려 단계를 차례로 실행해요. 한 단계라도 0이 아닌 번호로 끝나면 PR에 빨간 X가 붙고, 모두 0이면 초록 체크가 붙어요.

[llm-eval.yml](./project/.github/workflows/llm-eval.yml)을 읽어 봐요. 일(job)이 두 개예요. `changes`가 평가할 파일이 바뀌었는지 먼저 보고, 바뀌었을 때만 `eval`이 모델을 받아 점수를 내요.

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
        name: 평가할 파일이 바뀌었는지 보기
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
      - name: 평가 돌리기
        run: uv run --with ollama run_eval.py
```

| 줄 | 뜻 |
| --- | --- |
| `on: pull_request` | PR이 올라오거나 PR에 커밋이 더해질 때마다 돌아요 |
| `fetch-depth: 2` | PR을 합친 결과와 합치기 전, 커밋 두 개를 받아요 |
| `git diff --quiet HEAD~1 -- 파일들` | 합치기 전(`HEAD~1`)과 비교해요. 적은 파일이 그대로면 0, 바뀌었으면 1로 끝나요 |
| `>> "$GITHUB_OUTPUT"` | 다음 job이 읽을 값을 남겨요. 여기서는 `eval=yes`나 `eval=no`예요 |
| `needs: changes`, `if:` | `changes`가 끝난 뒤, `yes`일 때만 `eval`을 돌려요 |
| `runs-on: ubuntu-latest` | GitHub가 빌려주는 리눅스 컴퓨터에서 돌아요 |
| `services: ollama` | 빌린 컴퓨터 옆에 Ollama 컨테이너를 같이 띄워요. Docker와 데이터베이스 과목에서 띄운 것과 같은 공식 이미지예요 |
| `uses: actions/checkout@v7` | 저장소 파일을 받아요 |
| `uses: astral-sh/setup-uv@v10.4.2` | uv를 설치해요. 골뱅이 뒤는 판이에요. setup-uv에는 `v10`처럼 앞자리만 적은 판이 없어서 끝까지 적어요 |
| `run: |` | 아래 줄들을 터미널 명령으로 실행해요. 모델을 받고 평가를 돌려요 |
| `curl … --retry 10 --retry-delay 2 --retry-all-errors` | 컨테이너는 떴어도 그 안의 Ollama는 몇 초 늦게 답해요. 답할 때까지 2초 간격으로 열 번 더 물어봐요 |

- 평가 단계가 `sys.exit(1)`로 끝나면 이 PR은 실패로 표시돼요. 저장소 설정에서 `changes`와 `eval` 두 검사를 "통과해야 병합할 수 있음"으로 걸면, 점수를 떨어뜨린 프롬프트는 병합되지 않아요.
- 빌린 컴퓨터에는 GPU가 없어서 모델 받기와 평가가 오래 걸릴 수 있어요. 그래서 프롬프트를 안 건드린 PR에서는 `eval`을 건너뛰어요. GitHub는 `if`로 건너뛴 job을 성공으로 쳐서 병합을 막지 않아요.
- `changes`도 함께 거는 까닭이 있어요. `changes`가 오류로 멈추면 뒤의 `eval`은 건너뛰고 병합을 막지 않아요. `eval`만 걸면 평가 없이 병합될 수 있어요.
- `on: pull_request` 아래에 `paths:`를 적어 정한 파일이 바뀐 PR에서만 돌리는 짧은 방법도 있어요. 병합 조건으로 건 검사에는 쓰지 않아요. 건너뛴 워크플로의 검사가 대기(`Pending`)로 남아서, 프롬프트와 상관없는 PR까지 병합이 막혀요.
- 회사에서는 Ollama 대신 클라우드 모델 API를 부르는 경우가 많아요. 그때 키는 파일에 쓰지 않고 저장소의 Secrets에 넣어 `${{ secrets.키이름 }}`으로 꺼내요. 평가 한 번마다 비용이 드니 1강처럼 토큰 수도 함께 남겨요.
- 직접 해 보려면 `eval-ci` 폴더를 내 GitHub 저장소로 올리고, 브랜치에서 프롬프트를 고쳐 PR을 열어요. 선택 실습이에요.

### 4. 심판을 사람과 맞춰 보기

리뷰 나누기는 정답이 낱말 하나라서 같은지만 보면 돼요. 사장님 답글처럼 정답이 하나가 아닌 글은 RAG 7강처럼 LLM 심판에게 채점을 맡겨요. 심판 점수를 통과 기준에 쓰기 전에, 사람이 판정한 답글로 심판부터 재요.

[judge_vs_human.py](./project/judge_vs_human.py)는 [replies.json](./project/data/replies.json)의 답글 8개를 심판에게 보이고, 사람 판정(`human`)과 비교해요. 기준은 "사과하는 말과 구체적으로 무엇을 고칠지가 모두 있으면 좋음"이에요.

```python
class Verdict(BaseModel):
    reason: str
    good: bool
```

`reason`을 `good`보다 앞에 두면, 모델이 까닭을 먼저 쓰고 판정을 내려요.

```bash
uv run judge_vs_human.py
```

```
다름  사람 O 심판 X  오래 기다리게 해서 죄송해요. 주문이 몰릴 때는 진동벨로 바로 알려 드릴게요.
      심판의 까닭: 리뷰에 사과는 포함되어 있지만, 구체적으로 무엇을 개선할지에 대한 설명이 부족합니다. '진동벨로 바로 알려 드릴게요'는 약속이 되었지만, 실제로 어떻게 하며, 언제, 어떤 상황에서 진동벨을 사용할지 등 구체적인 내용이 없어 구체성 부족입니다. '더 노력할게요'처럼 일반적인 약속은 구체적이지 않아 평가를 'good'으로 판단할 수 없습니다.
같음  사람 X 심판 X  소중한 리뷰 감사해요. 앞으로 더 노력할게요.
같음  사람 X 심판 X  불편을 드려 죄송해요. 더 좋은 카페가 될게요.
같음  사람 O 심판 O  자리가 좁아 불편하셨죠, 죄송해요. 다음 달부터 2층 좌석 간격을 넓혀요.
다름  사람 X 심판 O  음악 소리로 불편하셨다니 마음에 와닿아요. 볼륨을 조절해 드릴게요.
      심판의 까닭: 사과는 '음악 소리로 불편하셨다니 마음에 와닿아요'로 구체적으로 고객의 불편을 인정하고 있으며, 해결책인 '볼륨을 조절해 드릴게요'는 구체적인 조치를 포함하고 있어 적절합니다. 약속이 구체적이고, 고객의 불편을 해결하기 위한 실질적인 조치를 제시하고 있으므로, 평가 기준에 부합합니다.
같음  사람 O 심판 O  죄송합니다. 빨대를 계산대 옆에 항상 채워 두겠습니다.
같음  사람 X 심판 X  비싸다고 느끼셨다면 죄송해요. 하지만 좋은 원두를 써서 어쩔 수 없어요.
같음  사람 O 심판 O  쓴맛이 강했다니 죄송해요. 원두 볶는 정도를 한 단계 낮춰 볼게요.
일치 6/8
```

- 8개 중 6개가 같아서 일치율 75%예요. 이 심판으로 답글 점수를 내면 넷 중 하나꼴로 틀린 점수가 섞여요.
- 진동벨 답글은 사과도 있고 고칠 것(진동벨로 알리기)도 있는데, 심판은 "언제, 어떻게"가 없다고 나쁨을 줬어요. 기준이 사람보다 깐깐하게 읽혔어요.
- 음악 답글은 "마음에 와닿아요"라는 엉뚱한 말이 사과 자리에 있는데, 심판은 사과가 있다고 봤어요. 심판이 낱말의 뜻을 대충 넘긴 경우예요.
- 다른 두 건을 보고 심판 프롬프트의 기준을 고친 뒤 다시 재요. 일치율이 충분히 올라오기 전까지는 심판 점수를 실패 기준이 아니라 "사람이 볼 목록"을 고르는 데만 써요.

## 명령어 요약

| 코드·명령 | 하는 일 |
| --- | --- |
| `options={"temperature": 0, "seed": 7}` | 같은 입력에 같은 답이 나오게 해요 |
| `sys.exit(1)` | 실패로 끝내요 (끝까지 가면 0) |
| `echo $?` | 바로 앞 명령의 종료 코드를 찍어요 |
| `f"{0.8:.0%}"` | `80%`로 찍어요 |
| `.github/workflows/이름.yml` | GitHub Actions 파일 자리 |
| `on: pull_request` | PR마다 돌려요 |
| `git diff --quiet HEAD~1 -- 파일` | 파일이 그대로면 0, 바뀌었으면 1로 끝나요 |
| `needs:` + `if:` | 앞 job의 값을 보고 돌릴지 정해요. 건너뛰면 성공으로 쳐요 |
| `services:` | 검사 컴퓨터 옆에 컨테이너를 띄워요 |
| `${{ secrets.이름 }}` | 저장소에 넣어 둔 비밀 값을 꺼내요 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| 돌릴 때마다 점수가 달라요 | `temperature`가 0이 아니거나 `seed`가 없어요 | 둘 다 고정해요. 그래도 모델이나 Ollama 판이 바뀌면 달라질 수 있어서, 판을 적어 둬요 |
| 맞는 답인데 틀렸다고 나와요 | 모델이 "섞임." 처럼 마침표나 빈칸을 붙였어요 | `.strip().strip(".")`으로 다듬고 비교해요 |
| PR을 올렸는데 Actions가 안 돌아요 | 파일이 `.github/workflows/` 밖에 있어요 | 파일 자리를 확인해요 |
| `eval`이 건너뛴 것(Skipped)으로 나와요 | 평가할 파일을 바꾸지 않은 PR이에요 | 정상이에요. 평가할 파일이 더 있으면 `git diff` 줄 끝에 더해요 |
| 검사가 `Pending`에서 안 끝나고 병합이 막혀요 | 병합 조건으로 건 워크플로에 `paths:`를 적었어요 | `paths:`를 빼고 `changes`처럼 job 안에서 가려요 |
| `Unable to resolve action …, unable to find version …` | `uses:` 줄에 없는 판을 적었어요 | 그 액션의 릴리스 페이지에 있는 판을 끝까지 적어요 |
| Actions에서 `curl: (7) Failed to connect to localhost port 11434` | Ollama가 아직 답하지 않아요 | 몇 번 찍히다가 `{"version":…}`이 나오면 정상이에요. 끝까지 안 나오면 `services`의 이미지 이름과 포트를 확인해요 |
| 심판 결과가 JSON이 아니라는 `ValidationError` | `format=`을 빠뜨렸어요 | `format=Verdict.model_json_schema()`를 넣어요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama --with pydantic tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 172-eval-ci
```

슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요. 슬라이드의 출력은 모두 `tools/out/172-01.txt`~`172-03.txt`에서 가져와요. GitHub Actions 장은 실행 화면 없이 파일과 그린 흐름만 보여 줘요.

```bash
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides eval-ci-slides.html
node ../tools/export.js slides eval-ci-slides.pdf
```

`blindcheck.py`는 브라우저 없이 글자 겹침을 어림으로 봐요.

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. `gen_responses.py`는 `project`를 임시 폴더에 복사해 돌리고, 172-02는 그 복사본의 `config.py`만 v3로 바꿔요.
- 2026-12-23에 M1 Max에서 `run_eval.py`와 `judge_vs_human.py`를 두 번씩 돌렸고, 두 번의 결과가 같았어요. v3는 6/10으로 막혔고, 심판은 같은 두 답글에서 사람과 갈려 6/8이었어요. 2절의 v4 표는 v2가 100%일 때의 이야기예요. 내 컴퓨터의 v2가 90%면 숫자를 바꿔 설명해요.
- `llm-eval.yml`은 이 저장소의 워크플로가 아니라 강의 폴더 안의 예시라서 이 저장소에서는 돌지 않아요. 문법은 `actionlint`로 보고, `git diff` 단계는 합친 커밋을 `--depth 2`로 받은 연습 저장소에서, 모델 받기와 평가 단계는 가짜 Ollama 서버로 돌려 확인했어요(2026-12-22). 기다리는 줄은 3초 늦게 뜨는 서버와, 처음 3초 동안 연결만 받고 끊는 서버로 봤어요. `--retry-connrefused`만 쓰면 뒤의 경우에 멈춰서 `--retry-all-errors`를 썼어요. GitHub에서는 아직 돌리지 않았어요. 수업 전에 강사 저장소에 올려 한 번 돌려 보고, 걸린 시간과 화면을 덱에 넣어요.
- 판(`actions/checkout@v7`, `astral-sh/setup-uv@v10.4.2`)은 2026-12-22에 각 저장소의 태그에서 확인했어요. [setup-uv는 v8.0.0부터](https://github.com/astral-sh/setup-uv/releases/tag/v8.0.0) `v8`, `v8.0` 같은 앞자리 태그를 만들지 않아요. 건너뛴 검사와 병합 조건은 [GitHub 문서](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks)를 봤어요(2026-12-22 확인).
- 2절의 v4 표는 v2와 답이 같고 "뷰는 예쁜데 커피가 너무 써요."만 나쁨으로 답하는 가짜 서버로 `run_eval.py`를 돌린 결과예요.
- `replies.json`의 사람 판정은 교안을 만들며 제가 붙인 값이에요. 강사가 다시 판정해서 바꿔도 돼요. 바꾸면 일치율도 다시 받아요.
- `agree += same`은 참을 1, 거짓을 0으로 더해요. 수강생이 물으면 `if same: agree += 1`과 같다고 설명해요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM 운영 2강 · 추적과 로그](../171-tracing-logs) · [커리큘럼](../README.md) · [다음: LLM 운영 4강 · 가드레일과 보안 →](../173-guardrails)

<!-- /curriculum:nav -->
