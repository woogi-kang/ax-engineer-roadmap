# 로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기

> 2.5GB짜리 모델이 메모리를 41.5GB나 쓴 까닭을 곱셈으로 셈해요. 한 번에 볼 글의 길이를 직접 정하고, 압축 정도가 다른 파일을 견준 다음 내 컴퓨터에 맞는 조합을 골라요. 1강의 `ollama run`과 `ollama ps`, 2강의 모델 이름 읽기를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/182-model-size/model-size-slides.html) · [PDF 받기](https://axroadmap.com/decks/182-model-size/model-size-slides.pdf) | [로컬 LLM 시작하기 2강 · 모델은 어디서 찾나요](../181-find-models) | [로컬 LLM 시작하기 4강 · 실행 도구 고르기](../183-local-runtimes) |

<!-- /curriculum:top -->

> 터미널 출력은 2026-12-23에 Mac(M1 Max, 64GB)의 Ollama 0.40.25로 실제로 받은 결과예요. 메모리와 칸 수는 컴퓨터마다 달라요.

## 학습 목표

- 모델이 쓰는 메모리를 가중치와 컨텍스트로 나눠 셈해요.
- `ollama ps`의 `SIZE`, `PROCESSOR`, `CONTEXT`로 실제 상태를 확인해요.
- `/set parameter num_ctx`로 칸 수를 바꿔요.
- Q4와 Q8의 차이를 설명하고, 이름만 보고 파일 크기를 어림해요.
- 내 컴퓨터의 메모리에 들어가는 모델과 칸 수를 골라요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `ollama run`, `ls`, `ps`, `stop` 쓰기 | 로컬 LLM 시작하기 1강 |
| `4b`, `q4_K_M`이 든 모델 이름 읽기 | 로컬 LLM 시작하기 2강 |
| 함수와 `for`로 셈하기 | 파이썬 기초 |

모델은 1강에서 받은 `qwen3:4b-instruct-2507-q4_K_M` 하나면 돼요. 새로 받을 파일은 없어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 41.5GB를 쓴 모델, 메모리에 올라가는 두 덩어리 |
| 2 · 컨텍스트가 쓰는 메모리 | 5~8 | 조각 하나의 크기, `memory.py`, 셈과 실제 비교 |
| 3 · num_ctx 바꾸기 | 9~12 | 기본 칸 수, `/set parameter`, 칸이 모자랄 때 |
| 4 · 양자화 Q4와 Q8 | 13~15 | 눈금에 맞춰 적기, 파일 크기 비교와 어림 |
| 5 · 크기 고르기 | 16~19 | 내 메모리 보기, 조합 고르기, `a3b` 이름, `--verbose` |
| 6 · 함정과 실제 상황 | 20~23 | 작은 모델의 실수, CPU로 밀려난 모델, 문의 분류와 회의록 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```
모델이 쓰는 메모리 = 가중치          + 컨텍스트
                     파일 크기만큼     칸 수만큼
                     모델을 바꿔야     num_ctx로
                     달라져요          내가 정해요
```

- **가중치**는 모델 파일에 든 숫자예요. `ollama ls`의 `SIZE`와 거의 같은 크기로 메모리에 올라와요.
- **토큰**은 글을 잘게 나눈 조각이에요. 나누는 방법은 다음 과목인 LLM API와 프롬프팅 1강에서 봐요.
- **컨텍스트**는 모델이 한 번에 볼 수 있는 조각 수예요. 여기서는 칸이라고 불러요. 질문, 붙여 넣은 글, 앞 대화, 답이 모두 이 칸에 들어가요.
- **양자화**는 가중치의 숫자를 짧게 적어 파일을 줄이는 압축이에요. Q8은 숫자 하나를 8비트쯤, Q4는 4비트쯤으로 적어요.
- **MoE**는 가진 숫자 가운데 일부만 골라 계산하는 모델이에요. `30b-a3b`라면 메모리는 30B만큼, 계산은 3B만큼 써요.

칸 수를 정하지 않으면 Ollama가 그래픽 메모리를 보고 기본값을 골라요. 그래서 같은 모델을 켜도 사람마다 메모리가 달라요.

| 그래픽 메모리 | 기본 칸 수 | qwen3 4b Q4로 셈한 메모리 |
| --- | --- | --- |
| 24GiB보다 적음 | 4k (4,096칸) | 3.1GB |
| 24GiB부터 48GiB까지 | 32k (32,768칸) | 7.3GB |
| 48GiB 이상 | 256k (262,144칸) | 41.2GB |

## 실습

### 1. 메모리 셈하기

프로젝트 폴더를 만들어요.

```bash
uv init --no-package local-llm
cd local-llm
```

폴더 안에 `memory.py`를 만들어요. 위 네 숫자는 qwen3 4b의 설정이고, 다른 모델이면 달라요.

```python
LAYERS = 36        # 층 수
KV_HEADS = 8       # 층마다 있는 키·값 묶음 수
HEAD_SIZE = 128    # 묶음 하나의 숫자 개수
BYTES = 2          # 숫자 하나가 쓰는 바이트
WEIGHTS_GB = 2.5   # ollama ls의 SIZE


def context_gb(tokens):
    """컨텍스트 칸을 tokens개 잡을 때 드는 GB (키와 값이라 2를 곱해요)"""
    return tokens * LAYERS * KV_HEADS * HEAD_SIZE * 2 * BYTES / 1_000_000_000


for tokens in [4096, 16384, 32768, 262144]:
    extra = context_gb(tokens)
    print(f"{tokens:>7}칸: 컨텍스트 {extra:5.1f}GB + 가중치 {WEIGHTS_GB}GB = {extra + WEIGHTS_GB:5.1f}GB")
```

```bash
uv run memory.py
```

```
   4096칸: 컨텍스트   0.6GB + 가중치 2.5GB =   3.1GB
  16384칸: 컨텍스트   2.4GB + 가중치 2.5GB =   4.9GB
  32768칸: 컨텍스트   4.8GB + 가중치 2.5GB =   7.3GB
 262144칸: 컨텍스트  38.7GB + 가중치 2.5GB =  41.2GB
```

칸이 네 배면 컨텍스트 메모리도 네 배예요. 가중치는 그대로예요.

### 2. 내 컴퓨터의 칸 수 보기

모델에 한 번 묻고 나서 확인해요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "안녕"
```

```bash
ollama ps
```

칸 수를 4,096으로 둔 컴퓨터에서는 이렇게 나와요.

```
NAME                             ID              SIZE      PROCESSOR    CONTEXT    RUNNER      UNTIL
qwen3:4b-instruct-2507-q4_K_M    0edcdef34593    3.2 GB    100% GPU     4096       llamacpp    4 minutes from now
```

16,384로 두면 `SIZE`가 커져요.

```
NAME                             ID              SIZE      PROCESSOR    CONTEXT    RUNNER      UNTIL
qwen3:4b-instruct-2507-q4_K_M    0edcdef34593    5.0 GB    100% GPU     16384      llamacpp    4 minutes from now
```

셈은 3.1GB와 4.9GB였어요. 계산하는 동안 쓰는 자리가 더 있어서 실제 값이 조금 커요.

내 화면의 `CONTEXT` 숫자를 `memory.py`의 목록에 넣고 다시 셈해 보세요. `SIZE`와 비슷하게 나오면 맞아요.

### 3. 칸 수 바꾸기

질문 없이 모델 이름까지만 쳐서 대화 화면을 열어요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M
```

`>>>` 뒤에 `/set parameter num_ctx 8192`를 치고, `/show parameters`로 바뀐 값을 봐요.

```
>>> /set parameter num_ctx 8192
Set parameter 'num_ctx' to '8192'
>>> /show parameters
Model defined parameters:
  repeat_penalty                 1
  stop                           "<|im_start|>"
  stop                           "<|im_end|>"
  temperature                    0.7
  top_k                          20
  top_p                          0.8
User defined parameters:
  num_ctx                        8192
```

`안녕`이라고 한 번 묻고 `/bye`로 나온 다음 `ollama ps`를 쳐요. 새 칸 수는 다음 질문부터 쓰여서, 묻기 전에 보면 예전 숫자가 나와요.

```
NAME                             ID              SIZE      PROCESSOR    CONTEXT    RUNNER      UNTIL
qwen3:4b-instruct-2507-q4_K_M    0edcdef34593    3.9 GB    100% GPU     8192       llamacpp    4 minutes from now
```

`/set`으로 바꾼 값은 그 대화에서만 남아요. 저장하는 방법은 다음 강의에서 배워요.

### 4. 칸이 모자랄 때 알아보기

칸을 넘기면 넣은 방법에 따라 다르게 움직여요.

| 칸을 넘긴 때 | 일어난 일 |
| --- | --- |
| 대화 화면에서 이야기가 길어졌어요 | 오래된 대화부터 말없이 빠져요 |
| 대화 화면에 긴 글을 한 번에 붙였어요 | 글이 칸보다 길다는 오류가 나요 |
| 명령 뒤에 긴 글을 붙여 한 번 물었어요 | 앞부분이 말없이 빠진 채 답해요 |

안건 219개짜리 회의록을 만들어 1번 안건에만 상품 이름을 적고, 그 이름을 물었어요.

| 칸 수 | 읽은 조각 | 답 |
| --- | --- | --- |
| 4,096 | 2,050 | 질문에 해당하는 정보가 제공되지 않았습니다. 1번 안건에 대한 상품 이름은 언급되어 있지 않습니다. |
| 16,384 | 9,189 | 1번 안건에서 정한 상품 이름은 눈꽃스프링노트입니다. |

긴 글을 맡기기 전에는 맨 앞에만 있는 내용을 물어보세요. 모르면 칸을 늘리거나 글을 나눠요.

### 5. Q4와 Q8 견주기

같은 Qwen3 0.6B를 두 가지 압축으로 받아 크기를 봤어요. 비교하려고 받은 모델이라 따라 받지 않아도 돼요.

```
NAME                                    ID              SIZE      MODIFIED
hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0         54d053a1b435    639 MB    6 seconds ago
hf.co/unsloth/Qwen3-0.6B-GGUF:Q4_K_M    2c90981467c2    396 MB    30 seconds ago
```

파일 크기를 숫자 개수로 나누면 10억 개(1B)에 드는 크기가 나와요.

| 모델 | 숫자 개수 | 파일 | 10억 개에 |
| --- | --- | --- | --- |
| Qwen3 0.6B Q8_0 | 5.96억 | 0.639GB | 1.07GB |
| Qwen3 0.6B Q4_K_M | 5.96억 | 0.396GB | 0.66GB |
| Qwen3 4B Q4_K_M | 40억 | 2.5GB | 0.63GB |

이름의 B 숫자에 0.65를 곱하면 Q4 파일 크기가 어림돼요. `30b-a3b`는 앞의 30으로 셈해서 19.5GB예요. 라이브러리에는 19GB로 나와 있어요.

### 6. 내 조합 고르기

macOS는 Apple 상품의 이 Mac에 관하여, Windows는 작업 관리자의 성능 탭에서 메모리를 봐요. 처음에는 절반쯤을 모델 몫으로 잡아요. 절반은 강사가 시작점으로 쓰는 어림이라, 평소 쓰는 프로그램을 켠 채로 돌려 보고 조절해요.

| 내 메모리 | 모델 몫 | 들어가는 조합 | 셈 |
| --- | --- | --- | --- |
| 8GB | 4GB | qwen3 4b Q4, 4,096칸 | 3.1GB |
| 16GB | 8GB | qwen3 4b Q4, 32,768칸 | 7.3GB |
| 32GB | 16GB | qwen3 4b Q4, 65,536칸 | 12.2GB |

긴 글을 읽을 일이 없으면 칸을 늘리는 대신 더 큰 모델을 시험해 봐요. 내 컴퓨터의 메모리, 모델 몫, 모델 이름, 칸 수, 셈한 값을 한 줄로 적어 두세요. 다음 강의에서 이 칸 수를 써요.

### 7. 빠르기 재고 답도 보기

`--verbose`를 붙이면 답 아래에 시간이 나와요. 다른 프로그램을 닫고 세 번 재서 `eval rate`의 가운데 값을 적어요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M --verbose "우리 문구는 월요일에 쉬고, 화요일부터 일요일까지 오전 10시에 열어요. 월요일에 가도 되나요? 한 문장으로 답해 주세요."
```

아래는 다른 일로 바쁜 컴퓨터에서 잰 값이에요. 빠르기를 견줄 때는 쓰지 않아요.

```
아니요, 월요일은 쇼핑몰이 쉬므로 가도 안 됩니다.

total duration:       2.428561417s
load duration:        1.106254417s
prompt eval count:    62 token(s)
prompt eval duration: 269.91ms
prompt eval rate:     229.71 tokens/s
eval count:           23 token(s)
eval duration:        1.050104s
eval rate:            21.90 tokens/s
```

같은 질문에 0.6B 모델은 제대로 답하지 못했어요.

| 모델 | 파일 | 답 |
| --- | --- | --- |
| 0.6B Q4 | 396MB | 네, 월요일에 가도는 것이 좋습니다. |
| 0.6B Q8 | 639MB | 네, 월요일에 가도 되나요? |
| 4B Q4 | 2.5GB | 아니요, 월요일은 쇼핑몰이 쉬므로 가도 안 됩니다. |

한 문제로 순위를 정하지는 않아요. 작은 모델로 바꿀 때는 내 일에 쓰는 질문 여러 개로 답을 확인해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run memory.py` | 칸 수마다 쓸 메모리를 셈해요 |
| `ollama ls` | 파일 크기를 봐요. 가중치가 쓸 메모리예요 |
| `ollama ps` | 실제 메모리, CPU와 GPU, 칸 수를 봐요 |
| `/set parameter num_ctx 8192` | 대화 화면에서 칸 수를 바꿔요 |
| `/show parameters` | 대화 화면에서 지금 설정을 봐요 |
| `ollama run 모델이름 --verbose "질문"` | 답 아래에 시간과 빠르기를 보여 줘요 |
| `ollama stop 모델이름` | 메모리에서 내려요 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ollama ps`의 `SIZE`가 파일보다 훨씬 커요 | 칸을 많이 잡았어요 | `CONTEXT`를 보고 `num_ctx`를 줄여요 |
| `/set`을 했는데 `SIZE`가 그대로예요 | 새 설정은 다음 질문부터 쓰여요 | 한 번 묻고 다시 `ollama ps`를 쳐요 |
| 다시 켜니 `num_ctx`가 돌아갔어요 | `/set`은 그 대화에서만 남아요 | 다음 강의의 Modelfile로 저장해요 |
| `request (9189 tokens) exceeds the available context size (4096 tokens), try increasing it` | 붙인 글이 칸보다 길어요 | `num_ctx`를 늘리거나 글을 나눠요 |
| 긴 글의 앞 내용을 몰라요 | 칸이 모자라 앞부분이 빠졌어요 | `num_ctx`를 늘리거나 글을 나눠요 |
| `PROCESSOR`가 `48%/52% CPU/GPU`처럼 나오고 느려요 | 모델 일부가 그래픽 메모리 밖에 있어요 | 칸을 줄이거나 작은 모델로 바꿔요 |
| `a3b` 모델이 메모리에 안 들어가요 | 메모리는 앞 숫자(30b)만큼 써요 | 앞 숫자에 0.65를 곱해 봐요 |

그래픽 카드가 없는 노트북은 `100% CPU`로 나와도 정상이에요.

## 강사용

<details>
<summary>출력 다시 받기와 파일 구조</summary>

```bash
python3 tools/gen_responses.py
python3 tools/gen_responses.py talk
python3 tools/gen_responses.py talk8192
python3 tools/gen_responses.py quant
python3 tools/gen_responses.py long
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides model-size-slides.html
node ../tools/export.js slides model-size-slides.pdf
```

- 첫 장의 41.5GB는 칸 수를 정하지 않은 같은 Mac에서 `/api/ps`가 알려 준 `size` 41,484,728,401바이트예요. 같은 모델을 4,096칸으로 켜니 3.2GB였어요.
- 2번의 두 출력은 요청에 `num_ctx`를 넣어 켠 뒤 받았어요. 칸을 넘긴 시험은 Ollama 서버에 직접 요청해서 받았어요. `ollama run 모델 "글"`은 `/api/generate`, 대화 화면은 `/api/chat`을 써요. 대화 화면에 긴 글을 직접 붙이는 것은 해 보지 않아서, 오류 앞에 다른 글자가 더 붙을 수 있어요.
- 오래된 대화가 빠지는 것은 회의록을 네 번에 나눠 말한 뒤 `/api/chat`이 읽은 조각 수(2,363개)로 확인했어요. 출력 파일로는 남기지 않았어요.
- 기본 칸 수는 [Context length 문서](https://docs.ollama.com/context-length), `PROCESSOR`의 뜻은 [Ollama FAQ](https://docs.ollama.com/faq)에서 2026-12-23에 확인했어요. `48%/52% CPU/GPU`는 문서의 예이고, 강사 컴퓨터에서는 늘 `100% GPU`였어요.
- `qwen3:30b-a3b`는 받지 않았어요. 19GB는 [라이브러리 페이지](https://ollama.com/library/qwen3/tags)의 값이에요.
- 0.6B 두 개는 `--think=false`로 물었어요. Q8은 그래도 생각하는 글이 먼저 나와서 마지막 문장만 옮겼어요.
- 빠르기는 다른 작업이 많은 컴퓨터에서 재어 비교에 쓸 수 없어요.
- Windows에서는 돌려 보지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 2강 · 모델은 어디서 찾나요](../181-find-models) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 4강 · 실행 도구 고르기 →](../183-local-runtimes)

<!-- /curriculum:nav -->
