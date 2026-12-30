# LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요

> 로컬 LLM 시작하기에서 받은 작은 언어 모델에 터미널로 다시 물어봐요. 같은 질문에 답이 매번 달라지는 까닭, 모르는 것도 그럴듯하게 답하는 까닭을 토큰과 다음 토큰 고르기로 설명해요. 터미널과 Git 1강의 터미널, Docker와 데이터베이스 3강의 `curl`을 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/138-llm-how-it-works/llm-how-it-works-slides.html) · [PDF 받기](https://axroadmap.com/decks/138-llm-how-it-works/llm-how-it-works-slides.pdf) | [로컬 LLM 시작하기 4강 · 실행 도구 고르기](../183-local-runtimes) | [LLM API와 프롬프팅 2강 · 파이썬에서 모델 부르기](../139-llm-first-call) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요. 설치 출력과 모델 이름이 틀렸을 때의 오류 두 칸은 Mac에서 받은 결과예요.

## 학습 목표

- `ollama run`으로 같은 질문을 여러 번 하고 답이 달라지는 것을 봐요.
- 글이 토큰으로 잘린다는 것을 `--verbose`의 토큰 수로 확인해요.
- 모델은 다음 토큰을 하나씩 골라 이어 붙인다는 것과, `temperature`가 그 고르기를 얼마나 흔드는지 설명해요.
- 컨텍스트 창이 한 번에 볼 수 있는 토큰 수의 한계라는 것을 말해요.
- 모델이 모르는 사실을 지어내는 장면(환각)을 보고, 왜 생기는지 설명해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 터미널에서 명령 치기, 폴더 옮기기 | 터미널과 Git 1강 |
| `curl 주소`로 요청 보내기 | Docker와 데이터베이스 3강 |
| Ollama 설치, `pull`, `run`, `ls`, `ps` | 로컬 LLM 시작하기 1강 |
| JSON 읽기 (`{ }`, `[ ]`, 이름과 값) | 자바스크립트 7강 |
| `uv run 파일`로 파이썬 파일 실행하기 | 터미널과 Git 10강 |

### Ollama 확인

이 과목은 로컬 LLM 시작하기 1강에서 받은 `qwen3:4b-instruct-2507-q4_K_M`(약 2.5GB)을 계속 써요. 버전과 모델이 있는지 확인해요. 아직 설치하지 않았으면 [로컬 LLM 시작하기 1강](../180-why-local-llm)의 실습 1번을 먼저 해요.

```bash
ollama --version
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

```
ollama version is 0.40.25
pulling b72accf9724e: 100% ▕██████████████████▏  487 B
verifying sha256 digest
writing manifest
success
```

이미 받은 컴퓨터에서 다시 친 결과예요. `pull`은 받은 파일이 그대로인지 확인만 하고 `success`로 끝나요. 모델을 지웠다면 2.5GB를 다시 받느라 몇 분 걸려요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 같은 명령에 다른 답, 처음 듣는 카페의 영업시간, 큰 그림 |
| 2 · 내 컴퓨터에서 묻기 | 6~8 | 설치와 모델 확인, `run`과 모델 이름 읽기, `list`와 `ps` |
| 3 · 토큰 | 9~11 | `--verbose`의 토큰 수, 한국어와 영어 비교, 실제 답의 조각 |
| 4 · 다음 토큰 고르기 | 12~16 | 자리마다 바뀌는 후보표, `logprobs`, `temperature`와 `seed`, 0과 1.2 비교, 후보가 몰린 질문 |
| 5 · 컨텍스트 창과 환각 | 17~18 | `ollama show`와 `ps`의 컨텍스트 창, "모르면 모른다고" 한 줄 |
| 6 · 비교와 오류 | 19~21 | 검색 엔진·파이썬 함수와 비교, 서버 꺼짐, 없는 모델 이름 |
| 7 · 실제 상황 | 22~23 | 소개 문구 세 벌 받아 고르기, 일마다 맞는 방법 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    Q["#quot;라떼 한 잔 얼마예요?#quot;"] -->|"토큰으로 자르기"| T["라 / 떼 / 한 / 잔 / 얼마 / 예요 / ?"]
    T -->|"모델: 다음에 올 토큰의 확률표"| P["#quot;보통#quot; 31%<br/>#quot;카페#quot; 22%<br/>#quot;라떼#quot; 9% …"]:::hot
    P -->|"고르기 (temperature)"| N["#quot;보통#quot;"]
    N -->|"고른 토큰을 붙이고<br/>다시 처음부터"| T
    N -->|"끝 토큰이 나오면"| A["#quot;보통 4,500원 정도예요.#quot;"]
```

그림의 낱말 조각과 확률은 흐름을 보여 주려고 지은 예시예요. 실제 모델이 고른 후보와 확률은 실습 3번에서 봐요.

- **토큰**은 모델이 글을 읽고 쓰는 단위예요. 단어 하나가 토큰 하나는 아니고, 한글은 영어보다 토큰이 많이 나오는 편이에요.
- 모델은 답 전체를 한 번에 만들지 않아요. **다음 토큰 하나**를 고르고, 그 토큰을 붙인 글로 다시 다음 토큰을 골라요.
- **temperature**는 확률표에서 고를 때 얼마나 모험할지예요. 0에 가까우면 가장 높은 것만, 1에 가까우면 낮은 것도 자주 골라요.
- **컨텍스트 창**은 모델이 한 번에 볼 수 있는 토큰 수예요. 질문, 앞 대화, 붙인 자료, 답이 모두 이 안에 들어가야 해요.
- 모델은 "모른다"보다 "그럴듯한 다음 토큰"을 먼저 골라요. 학습에 없는 우리 카페 메뉴를 물으면 있어 보이는 답을 지어내요. 이걸 **환각**이라고 불러요. RAG 과목이 이 문제를 푸는 방법이에요.

## 실습

명령은 macOS 터미널에서 친 모양이에요. Windows는 Git Bash에서 쳐요. PowerShell에서는 여러 줄 `curl`이 그대로 돌지 않아요.

### 1. 처음 물어보기

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "아메리카노와 라떼의 차이를 두 문장으로 알려 주세요."
```

```
아메리카노는 커피 본연의 풍미를 강조한 단순한 블랙 커피로, 우유를 거의 넣지 않습니다.
라떼는 아메리카노에 우유를 넣어 부드러운 풍미를 제공하며, 우유의 비율이 높아서 입맛을 살짝 부드럽게 만듭니다.
```

같은 명령을 한 번 더 쳐 보세요. 문장이 조금 달라져요. 왜 그런지는 3번과 4번에서 봐요.

```
아메리카노는 커피 본연의 풍미를 살린 단순한 커피 음료로, 우유를 거의 넣지 않습니다. 라떼는 아메리카노에 우유를 넣어 부드러운 텍스처를 갖추고, 우유의 풍미와 커피의 냄새를 조화롭게 만듭니다.
```

### 2. 토큰 수 보기

`--verbose`를 붙이면 답 아래에 몇 토큰을 읽고 몇 토큰을 썼는지 나와요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M --verbose "라떼 한 잔 얼마예요? 한 문장으로 답해 주세요."
```

```
라떼 한 잔은 대체로 3,000~5,000원 사이입니다.

  total duration:       2.770883098s
load duration:        636.672µs
prompt eval count:    26 token(s)
prompt eval cached:   3 token(s)
prompt eval duration: 266.613999ms
prompt eval rate:     86.27 tokens/s
eval count:           26 token(s)
eval duration:        2.493305s
eval rate:            10.43 tokens/s
```

`prompt eval count`가 읽은 토큰 수, `eval count`가 쓴 토큰 수예요. 같은 뜻의 영어 질문과 비교해 보세요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M --verbose "How much is a cup of latte? Answer in one sentence."
```

```
A cup of latte typically costs between $2 and $5, depending on the location and establishment.

  total duration:       2.437250096s
load duration:        657.48µs
prompt eval count:    22 token(s)
prompt eval cached:   3 token(s)
prompt eval duration: 262.579999ms
prompt eval rate:     72.36 tokens/s
eval count:           22 token(s)
eval duration:        2.168079s
eval rate:            10.15 tokens/s
```

### 3. 다음 토큰 후보 보기

`"logprobs": true`와 `"top_logprobs": 5`를 붙이면, 모델이 답의 토큰마다 어떤 후보를 놓고 골랐는지 함께 돌려줘요. 받은 JSON을 파일에 저장하고, 짧은 파이썬 코드로 첫 토큰의 후보 다섯 개와 확률만 뽑아 찍어요.

먼저 연습 폴더를 만들어요.

```bash
mkdir ~/llm-lab
cd ~/llm-lab
```

이 폴더에 `top_tokens.py`를 만들고 아래 코드를 넣어요. 완성 코드는 [src/top_tokens.py](./src/top_tokens.py)에도 있어요.

```python
import json
import math

# curl로 받아 둔 answer.json에서 첫 토큰의 후보와 확률을 찍어요.
with open("answer.json", encoding="utf-8") as f:
    data = json.load(f)

first = data["logprobs"][0]
print("고른 토큰:", repr(first["token"]))
for cand in first["top_logprobs"]:
    # logprob은 확률에 로그를 씌운 값이라 math.exp로 되돌려요.
    print(f"  {repr(cand['token']):>6}  {math.exp(cand['logprob']):.1%}")
```

같은 폴더에서 요청을 보내 답을 `answer.json`에 저장하고, 방금 만든 파일을 실행해요.

```bash
curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "카페에서 제일 많이 팔리는 음료 이름 하나만 답하세요."}],
  "stream": false,
  "logprobs": true,
  "top_logprobs": 5,
  "options": {"temperature": 0}
}' > answer.json
uv run top_tokens.py
```

```
고른 토큰: '아'
     '아'  28.8%
     '라'  28.7%
     '카'  21.5%
      ''  8.2%
     '코'  4.6%
```

첫 토큰 후보가 '아'(아메리카노), '라'(라떼), '카'(카페라떼)처럼 낱말의 첫 조각이에요. 모델은 "아메리카노"를 한 번에 고르지 않고 조각을 하나씩 골라 이어요. `''`로 보이는 후보는 한글 한 글자를 더 잘게 쪼갠 조각이라 혼자서는 글자로 보이지 않아요.

### 4. temperature 바꿔 보기

`ollama run`에는 temperature를 바꾸는 옵션이 없어서, Ollama 서버에 직접 요청을 보내요. Docker와 데이터베이스 3강에서 쓴 `curl`이에요. 끝의 `uv run python -m json.tool --no-ensure-ascii`는 한 줄로 온 JSON을 줄을 나눠 보기 좋게 찍고, 한글을 `\uC6B0`처럼 바꾸지 않고 그대로 보여 줘요.

```bash
curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "우리 카페 새 메뉴 이름을 하나만 지어 주세요. 이름만 답하세요."}],
  "stream": false,
  "options": {"temperature": 0, "seed": 7}
}' | uv run python -m json.tool --no-ensure-ascii
```

```
{
    "model": "qwen3:4b-instruct-2507-q4_K_M",
    "created_at": "2026-12-21T00:34:34.647514196Z",
    "message": {
        "role": "assistant",
        "content": "바닐리아"
    },
    "done": true,
    "done_reason": "stop",
    "total_duration": 555357599,
    "load_duration": 6027394,
    "prompt_eval_count": 30,
    "prompt_eval_cached_count": 29,
    "prompt_eval_duration": 113226000,
    "eval_count": 5,
    "eval_duration": 415764000
}
```

이 요청을 세 번 보내면 같은 이름이 나와요. 이번에는 `options` 줄을 아래처럼 바꿔요. `temperature`를 1.2로 올리고 `"seed": 7`은 지워요.

```json
  "options": {"temperature": 1.2}
```

세 번 보내면 이름이 매번 달라져요. 아래는 두 경우 모두 `seed` 없이 받은 기록이에요.

```
temperature 0 · 1번째: 바닐리아
temperature 0 · 2번째: 바닐리아
temperature 0 · 3번째: 바닐리아
temperature 1.2 · 1번째: 자몽시원
temperature 1.2 · 2번째: 바나나 브라운지
temperature 1.2 · 3번째: 라벤더 민트
```

`seed`는 무작위로 고르기를 어디서 시작할지 정하는 번호예요. `"seed": 7`을 남겨 두면 1.2여도 후보를 고르는 순서가 같아서 세 번 다 같은 이름이 나와요. Ollama 문서도 `seed`를 정하면 같은 프롬프트에 같은 글을 만든다고 적어요(2026-12-22 확인).

### 5. 지어낸 답 보기

모델은 우리 카페를 모르는데도 영업시간을 그럴듯하게 답해요. 매뉴얼에 적힌 진짜 영업시간은 평일 오전 8시부터 오후 9시까지예요(RAG 과목에서 써요).

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "합정동 우리 카페 영업시간이 몇 시부터 몇 시까지예요? 한 문장으로 답해 주세요."
```

```
합정동 우리 카페의 영업시간은 평일 11:00~21:00입니다.
```

"모르면 지어내지 말고 모른다고 답해 주세요"를 붙이면 달라져요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "합정동 우리 카페 영업시간이 몇 시부터 몇 시까지예요? 모르면 지어내지 말고 모른다고 답해 주세요."
```

```
모릅니다.
```

한 줄 덧붙여서 모른다고 답하게 할 수는 있어요. 하지만 그렇다고 맞는 답을 알게 되지는 않아요. 맞는 답을 하게 하려면 매뉴얼을 찾아서 프롬프트에 넣어 줘야 해요. 그게 RAG 과목이에요.

### 6. 컨텍스트 창 크기 보기

5번에서 물어본 뒤 몇 분 안에 쳐 보세요. 모델이 메모리에서 내려가면 목록이 비어요.

```bash
ollama ps
```

```
NAME                             ID              SIZE      PROCESSOR          CONTEXT    RUNNER      UNTIL
qwen3:4b-instruct-2507-q4_K_M    7d17a4cf14ec    3.6 GB    29%/71% CPU/GPU    4096       llamacpp    4 minutes from now
```

`CONTEXT`가 지금 열어 둔 창이에요. 이 컴퓨터에서는 질문, 앞 대화, 자료, 답을 모두 합쳐 4096토큰까지 볼 수 있어요. Ollama는 그래픽 메모리가 크면 창을 더 크게 열어요. 24GB부터 32768, 48GB부터 262144예요([Ollama 문서](https://docs.ollama.com/context-length), 2026-12-22 확인). 내 숫자가 4096이 아니어도 괜찮아요. 이 과목에서 말하는 4096 자리에 내 값을 넣어 읽어요.

`ollama show qwen3:4b-instruct-2507-q4_K_M`의 `context length`는 이 모델이 가장 크게 열 수 있는 창이고 262144예요. 창을 크게 열수록 메모리를 많이 써서, 받은 컴퓨터에 맞춰 작게 여는 거예요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama pull 모델` | 모델 파일을 받아요 |
| `ollama run 모델 "질문"` | 한 번 묻고 답을 받아요. 따옴표를 빼면 대화 창이 열려요(`/bye`로 나가기) |
| `ollama run 모델 --verbose "질문"` | 토큰 수와 속도를 함께 보여 줘요 |
| `ollama list` | 받아 둔 모델 목록 |
| `ollama ps` | 지금 메모리에 올라온 모델과 열어 둔 창 크기(`CONTEXT`) |
| `ollama show 모델` | 모델 크기와 가장 크게 열 수 있는 창 |
| `curl http://localhost:11434/api/chat -d '...'` | 서버에 직접 요청해서 `temperature` 같은 옵션을 정해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Error: could not connect to ollama server, run 'ollama serve' to start it` | Ollama 서버가 꺼져 있어요 | macOS는 `brew services start ollama`, Windows는 시작 메뉴에서 Ollama를 켜요 |
| `Error: pull model manifest: file does not exist` | 받지 않은 모델 이름이에요 | `ollama list`로 이름을 확인하고 `ollama pull`로 받아요 |
| 답이 아주 느려요 | 메모리가 모자라 디스크를 같이 써요 | 다른 프로그램을 닫아요. 그래도 느리면 더 작은 `qwen3:1.7b`를 받아요. 답하기 전에 생각 글을 쓰는 판이라 `ollama run --think=false qwen3:1.7b "질문"`으로 꺼요. 답과 토큰 수는 교안과 달라지고, 다음 강의부터 코드의 `MODEL`도 이 이름으로 바꿔야 해요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

응답을 다시 받으려면 Ollama를 켜고 `qwen3:4b-instruct-2507-q4_K_M`를 받은 뒤 이 폴더에서 실행해요.

```bash
uv run --with ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 138-llm-how-it-works
```

`gen_responses.py`가 `tools/out/138-NN.txt`를 만들고, `fill_llm_responses.py`가 README의 `⟦응답 대기: 138-NN⟧` 줄을 그 내용으로 바꿔요.

슬라이드에만 쓰는 출력(`ollama list`, `ps`, `show`, 소개 문구 세 벌, 계산 질문, 답의 토큰 조각)은 `tools/gen_slides_extra.py`가 `tools/out/138-13.txt`~`138-18.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가, 실습 칸은 `tools/practice.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides llm-how-it-works-slides.html
node ../tools/export.js slides llm-how-it-works-slides.pdf
```

- Mac에서 확인할 것: `brew install ollama`와 `brew services start ollama` 출력, 서버가 꺼졌을 때와 없는 모델일 때의 실제 오류 문구, `--verbose` 출력 줄 이름.
- 버전: Ollama 0.40.25(2026-12-20 Docker Hub 이미지 기준).
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요. 설치 출력(138-01)과 없는 모델 오류(138-10) 두 칸은 같은 날 강사 Mac의 Ollama 0.40.25로 받았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 4강 · 실행 도구 고르기](../183-local-runtimes) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 2강 · 파이썬에서 모델 부르기 →](../139-llm-first-call)

<!-- /curriculum:nav -->
