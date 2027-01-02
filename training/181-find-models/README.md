# 로컬 LLM 시작하기 2강 · 모델은 어디서 찾나요

> 긴 모델 이름에서 크기와 압축 방식을 읽고, Hugging Face에서 찾은 모델을 Ollama로 받아 실행해요. 쇼핑몰 업무에 써도 되는 모델인지 모델 카드와 라이선스에서 확인하는 연습도 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/181-find-models/find-models-slides.html) · [PDF 받기](https://axroadmap.com/decks/181-find-models/find-models-slides.pdf) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) | [로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) |

<!-- /curriculum:top -->

> 터미널 출력은 2026-12-23에 Mac(M1 Max)의 Ollama 0.40.25로 받은 결과예요. 모델의 답은 실행할 때마다 달라요. 저장소에 있는 파일과 라이선스도 같은 날 읽은 내용이라, 지금은 바뀌었을 수 있어요.

## 학습 목표

- 모델 이름을 보고 크기, 용도, 압축 방식을 말해요.
- safetensors, GGUF, MLX 형식을 구분하고 Ollama로 받을 수 있는 저장소를 골라요.
- `hf.co/사용자/저장소:압축`으로 Hugging Face의 모델을 받아 실행해요.
- 모델 카드와 `ollama show`에서 원본, 기능, 라이선스를 찾아요.
- 내려받을 수는 있지만 업무에는 쓸 수 없는 모델의 예를 들어요.

## 시작하기 전에

- [1강](../180-why-local-llm)에서 Ollama를 설치하고 `qwen3:4b-instruct-2507-q4_K_M`을 받아 둬야 해요. `pull`, `run`, `ls`, `rm` 명령도 이어서 써요.
- 실습에서 모델 하나(639MB)를 더 받아요. Hugging Face 계정은 없어도 돼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 들어가기 | 3~5 | 파일 형식이 맞지 않아 받지 못한 모델, 모델을 찾는 곳, 받기 전에 확인할 네 가지 |
| 2 · 이름과 형식 읽기 | 6~8 | 모델 이름을 다섯 부분으로 나눠 읽기, 이름에 자주 나오는 표기, 파일 형식 세 가지 |
| 3 · 받아서 실행하기 | 9~11 | Hugging Face의 모델을 `hf.co` 이름으로 받기, 받은 모델에 질문하기 |
| 4 · 모델 카드와 라이선스 | 12~15 | 모델 카드에서 찾을 항목, `ollama show`로 정보 보기, 라이선스 비교, 조건에 동의해야 받는 모델 |
| 5 · 오류와 틀린 답 | 16~18 | 압축 이름을 잘못 적었을 때와 동의가 필요한 저장소에서 나는 오류, 작은 모델이 낱말을 잘못 읽은 답 |
| 6 · 업무에 적용하기 | 19~21 | 안내문을 쓸 모델 고르기, 추천받은 저장소 확인하기, 맥에서만 쓸 모델 고르기 |
| 정리 | 22~24 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 이름을 그대로 넣었는데 받지 못한 모델 (3, 8쪽)

`ollama pull hf.co/Qwen/Qwen3-0.6B`를 실행하자 `Repository is not GGUF` 오류가 나왔어요. 쇼핑몰의 상품 소개 글을 맡겨 볼 작은 모델을 찾는 중이었어요. 모델을 올리고 내려받는 사이트인 Hugging Face에서 Qwen3 0.6B를 골라, 페이지에 나온 이름을 그대로 적었는데도 받지 못한 거예요.

같은 Qwen3 0.6B라도 올라온 저장소가 여러 개예요. 만든 팀이 올린 원본도 있고, 다른 사람이 파일 형식을 바꾸거나 용량을 줄여서 올린 것도 있어요. Ollama는 그중 GGUF라는 형식의 파일만 이 방법으로 받는데, `unsloth`라는 사용자의 저장소 한 곳에만 GGUF 파일이 스물여섯 개 있어요. 이렇게 많은 파일 가운데 내 프로그램에서 실행되면서 회사 업무에 써도 되는 것을 골라야 해요.

### 배우는 내용 (4~5쪽)

모델을 받기 전에 이름, 파일 형식, 모델 카드, 라이선스를 차례로 확인하는 방법을 배워요. 모델 카드는 모델을 올린 사람이 저장소 첫 화면에 적는 소개 글이고, 라이선스는 그 모델을 어디까지 써도 되는지 적은 사용 조건이에요.

```mermaid
flowchart TB
    N["이름<br/>크기와 용도가 맞나요"] --> F["파일 형식<br/>GGUF 파일이 있나요"]
    F --> C["모델 카드<br/>원본과 기능이 적혀 있나요"]
    C --> L["라이선스<br/>업무에 써도 되나요"]:::hot
    L --> P["ollama pull로 받기"]
    P --> T["실제로 쓸 질문으로 시험하기"]
```

하나라도 맞지 않으면 그 모델은 받지 않고 다른 모델을 찾아요.

### 필요한 이유 (3, 11, 14, 16쪽)

확인하지 않고 모델을 받거나 쓰면 아래와 같은 일이 생겨요.

| 확인하지 않은 것 | 생긴 일 |
| --- | --- |
| 파일 형식 | 원본 저장소의 이름을 넣었더니 `Repository is not GGUF` 오류가 나고 모델을 받지 못했어요 |
| 압축 이름 | 저장소에 없는 `Q9_9`를 적었더니 `not a valid quantization scheme` 오류가 났어요 |
| 모델의 크기 | 파라미터가 6억 개인 작은 모델을 썼더니 라떼를 시간을 나타내는 말로 설명했어요 |
| 라이선스 | EXAONE 4.5는 누구나 바로 받을 수 있지만, 모르고 쇼핑몰 업무에 쓰면 라이선스를 어기게 돼요 |

파일 형식과 압축 이름이 틀리면 오류가 나서 바로 알 수 있어요. 답이 틀렸거나 라이선스를 어겼을 때는 아무 메시지도 나오지 않으니 직접 확인해야 해요.

### 모델 이름 읽기 (6~7쪽)

1강에서 받은 모델의 이름은 다섯 부분으로 나뉘어요.

```
qwen3 : 4b - instruct - 2507 - q4_K_M
이름    크기   용도      버전    압축
```

| 표기 | 뜻 |
| --- | --- |
| `4b`, `0.6B` | 모델 안에 저장된 숫자(파라미터)의 개수예요. b는 10억이라서 4b는 약 40억 개예요 |
| `30B-A3B` | 파라미터는 300억 개인데, 계산할 때는 한 번에 30억 개만 골라 써요. [3강](../182-model-size)에서 다뤄요 |
| `base` | 글을 이어 쓰는 것만 학습한 모델이에요. 질문에 답하지 않고 질문을 이어 쓸 때도 있어요 |
| `instruct`, `it`, `chat` | 사람의 지시를 따르도록 더 학습한 모델이에요. 처음 쓸 모델은 이 표기가 있는 것으로 골라요 |
| `thinking` | 답을 찾아가는 과정을 먼저 길게 쓰는 모델이라 답이 늦게 나와요. 이 글을 추론 과정이라고 불러요 |
| `2507` | 2025년 7월에 나온 버전이에요 |
| `Q4_K_M`, `Q8_0` | 파라미터 하나를 약 4비트나 약 8비트로 줄여서 저장했다는 뜻이에요. 이렇게 줄이는 방법을 양자화라고 해요 |

이름을 짓는 방법은 모델마다 조금씩 달라요. 모르는 표기가 나오면 모델 카드에서 찾아봐요.

### 파일 형식 구분하기 (8쪽)

같은 Qwen3 0.6B도 어떤 형식으로 저장하고 얼마나 압축했는지에 따라 파일 크기가 달라요. 실행할 수 있는 프로그램도 형식마다 달라요.

| 형식과 압축 | 저장소 | 크기 | 실행할 수 있는 곳 |
| --- | --- | ---: | --- |
| safetensors(만든 팀의 원본) | `Qwen/Qwen3-0.6B` | 1,503MB | 여러 도구에서 쓰지만, `ollama pull hf.co/…`로는 받지 못해요 |
| GGUF, Q8_0 | `Qwen/Qwen3-0.6B-GGUF` | 639MB | llama.cpp와 Ollama |
| GGUF, Q4_K_M | `unsloth/Qwen3-0.6B-GGUF` | 396MB | llama.cpp와 Ollama |
| MLX, 4bit | `mlx-community/Qwen3-0.6B-4bit` | 335MB | Apple Silicon Mac |

llama.cpp는 GGUF 파일을 읽어서 모델을 실행하는 프로그램이에요. Ollama도 안에서 llama.cpp를 쓰기 때문에, Hugging Face의 모델을 Ollama로 받으려면 저장소에 GGUF 파일이 있어야 해요. Apple Silicon Mac에서 쓰는 MLX 파일은 확장자가 원본과 똑같이 `safetensors`예요. 확장자만 보면 구분되지 않으니 저장소 이름이나 모델 카드에서 MLX인지 확인해요.

### 모델을 받는 곳 (4, 9쪽)

| 받는 곳 | 이름을 적는 방법 | 특징 |
| --- | --- | --- |
| Ollama 라이브러리 | `qwen3:4b-instruct-2507-q4_K_M` | Ollama에서 바로 실행되는 모델만 모아 둬서 형식을 확인하지 않아도 돼요 |
| Hugging Face | `hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0` | 원본과 변환본이 함께 있어서 형식과 압축을 직접 골라야 해요 |

Hugging Face의 모델은 `hf.co/사용자/저장소:압축` 순서로 적어요. 콜론 뒤의 압축을 빼면 저장소에 `Q4_K_M`이 있을 때 그 파일을 받아요. Ollama 말고 LM Studio나 Docker Model Runner로도 모델을 받을 수 있어요. 도구마다 무엇이 다른지는 [4강](../183-local-runtimes)에서 비교해요.

### 라이선스 확인하기 (14~15쪽)

파일을 누구나 내려받을 수 있는 모델이라도 어디까지 써도 되는지는 라이선스마다 달라요. 표의 내용은 2026-12-23에 원문에서 읽었어요.

| 모델 | 라이선스 | 쇼핑몰 업무에 쓸 때 확인할 조건 |
| --- | --- | --- |
| Qwen3, Qwen3.5, gpt-oss | Apache 2.0 | 상업적으로 써도 돼요. 모델을 다른 사람에게 넘길 때만 라이선스 글을 함께 전달해요 |
| EXAONE 4.5 | [EXAONE 라이선스](https://huggingface.co/LGAI-EXAONE/EXAONE-4.5-33B/raw/main/LICENSE) | 연구와 교육에만 쓸 수 있어서 쇼핑몰 업무에는 쓰지 못해요 |
| Kanana 2 decide | [Kanana Open License](https://huggingface.co/kakaocorp/kanana-2-v-decide-3b-2611/raw/main/LICENSE) | 내 서비스에는 쓸 수 있어요. 모델을 API로 되팔거나 기기에 넣어 팔려면 따로 계약해야 해요 |
| d1-omni | [LFM 라이선스](https://huggingface.co/LiquidAI/d1-Omni-2B-GGUF/raw/main/LICENSE) | 연 매출이 1,000만 달러 이상인 회사는 상업적으로 쓸 수 없어요 |

모델을 내 컴퓨터에서만 실행하더라도 쇼핑몰 업무에 쓰면 상업적 이용이에요. 라이선스는 바뀔 수 있어서, 서비스를 공개하기 전에 원문을 다시 읽고 회사 담당자에게도 확인받아요.

Hugging Face에 로그인해서 조건에 동의해야 받을 수 있는 모델도 있는데, 이런 모델을 gated 모델이라고 해요. 신청하면 보통 내 사용자 이름과 이메일 주소가 모델을 올린 사람에게 전달돼요. 회사 업무에 쓸 모델이라면 개인 계정으로 신청할지 회사 계정으로 신청할지 먼저 정해요.

### 받은 모델 시험하기 (11, 18쪽)

상품 소개 글에는 외래어가 자주 나와요. 그래서 639MB짜리 Qwen3 0.6B가 쉬운 외래어를 아는지 확인하려고 "라떼를 한 문장으로 소개해 주세요."라고 물었더니 이런 답이 나왔어요.

> 라테는 시각적으로 시간이 오래 지속되는 것을 나타내는 표현으로, 아침부터 오후까지 다양한 상황에서 사용됩니다.

커피 이야기는 한마디도 없어요. 답보다 먼저 출력된 추론 과정을 읽어 보니, 라떼를 영어 낱말 late(늦은)로 잘못 읽었어요. 게다가 추론 과정을 끄는 `--think=false`를 붙였는데도 이 글이 나왔어요. 옵션이 제대로 작동하는지도 모델마다 실행해 봐야 알 수 있어요.

한 번 받은 결과라서 다시 물으면 다른 답이 나올 수 있어요. 실제로 맡길 일에서 질문을 세 개쯤 골라 넣어 보고, 답이 틀리면 한 단계 큰 모델에 같은 질문을 해 봐요.

### 실무에서 쓰는 방식 (20, 24쪽)

| 연습에서 한 것 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 라이선스를 혼자 읽고 바로 받기 | 써도 되는 모델의 저장소, 라이선스, 확인한 날짜를 팀 문서에 목록으로 적어요 | 담당자가 바뀌면 그 모델을 써도 되는지 처음부터 다시 확인해야 해요 | 실습 6번의 표에 확인한 날짜를 한 줄 추가하기 |
| 모델의 이름과 압축만 적어 두기 | `ollama ls`에 나오는 ID도 적어 두고 서버마다 같은지 비교해요 | 올린 사람이 파일을 바꾸면, 이름이 같아도 서버마다 다른 모델을 쓰게 돼요 | 실습 2번에서 내 컴퓨터에 나온 ID가 `54d053a1b435`와 같은지 보기 |
| 필요할 때 Hugging Face에서 받기 | 받은 파일을 사내 저장소에도 보관해요 | 올린 사람이 저장소를 지우면 같은 모델을 다시 받지 못해요 | 실습 7번에서 모델을 지운 뒤 와이파이를 끄고 다시 받아 보기 |

파이썬 프로그램에서 모델을 받을 때는 Hugging Face가 만든 라이브러리인 `huggingface_hub`를 많이 써요. 따로 정하지 않으면 `main` 브랜치의 최신 파일을 받으니, 저장소가 바뀌어도 같은 파일을 쓰려면 [`revision`에 커밋 해시 전체를 적어요](https://huggingface.co/docs/huggingface_hub/guides/download).

파일 형식은 안전과도 관련이 있어요. 파이썬의 pickle 형식으로 저장한 모델은 파일을 여는 순간 그 안에 숨겨 둔 코드가 실행될 수 있어요. Hugging Face도 올라온 파일을 검사하지만 [모두 찾아내지는 못한다고 안내해요](https://huggingface.co/docs/hub/security-pickle). 그래서 `pytorch_model.bin` 같은 pickle 파일 대신 safetensors나 GGUF 파일을 골라요.

변환본을 쓸 때는 원본도 확인해요. 변환본의 모델 카드는 변환한 사람이 적은 글이라 라이선스가 빠졌거나 틀릴 수 있어요. 카드의 `base_model`에 적힌 원본을 찾아가 그 라이선스도 읽어요.

여러 모델에 같은 질문을 넣어 비교하는 방법은 [로컬 모델 골라 쓰기 3강](../186-compare-models)에서 배워요. 사내 저장소를 만드는 방법은 이 과정에서 다루지 않아요.

### 장단점 (4, 16쪽)

| 받는 곳 | 장점 | 단점 |
| --- | --- | --- |
| Ollama 라이브러리 | 형식을 확인하지 않고 받아도 바로 실행돼요 | 목록에 있는 모델과 압축만 받을 수 있어요 |
| 만든 팀이 올린 GGUF | 어떤 원본을 변환했는지, 라이선스가 무엇인지 분명해요 | 압축을 고를 수 없을 때가 있어요. Qwen의 0.6B 저장소에는 `Q8_0` 하나뿐이에요 |
| 다른 사람이 올린 변환본 | 내 컴퓨터에 맞는 압축을 골라 받을 수 있어요. unsloth의 저장소에는 파일이 스물여섯 개 있어요 | 어떻게 변환했는지, 원본의 라이선스가 무엇인지 직접 확인해야 해요 |

### 선택 기준 (19~21쪽)

쓰려는 모델이 Ollama 라이브러리에 있으면 거기서 받아요. 없으면 만든 팀이 올린 GGUF를 찾아보고, 그것도 없거나 필요한 압축이 없을 때 원본을 밝힌 변환본을 골라요.

- 쇼핑몰 안내문을 쓸 모델로 EXAONE 4.5 33B와 qwen3 4b instruct를 놓고 고른다면, 상업적 이용을 금지한 EXAONE을 먼저 빼요. qwen3 4b는 Apache 2.0이라 업무에 써도 되고, 파일도 2.5GB라서 노트북에서 실행해 볼 만해요.
- 저장소에 원본이나 라이선스가 적혀 있지 않으면, 지인이 추천한 모델이라도 업무에 쓰지 않아요.
- Apple Silicon Mac에서만 쓸 모델이라면 MLX 파일을 골라도 돼요. Windows를 쓰는 동료와 함께 쓰려면 GGUF를 골라요.

## 실습

### 1. 원본 저장소의 이름을 그대로 넣어 보기 (3쪽)

```bash
ollama pull hf.co/Qwen/Qwen3-0.6B
```

```
Error: pull model manifest: 400: {"error":"Repository is not GGUF or is not compatible with llama.cpp"}
```

저장소는 있지만, 그 안에 llama.cpp가 읽을 수 있는 GGUF 파일이 없어서 오류가 났어요.

### 2. GGUF 저장소에서 받기 (9~10쪽)

```bash
ollama pull hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0
```

```
verifying sha256 digest
writing manifest
success
```

이미 받은 컴퓨터에서 다시 실행한 결과라서 짧아요. 처음 받을 때는 진행 막대가 먼저 나와요. 긴 이름을 직접 적는 대신 모델 페이지의 Use this model 메뉴에서 Ollama를 골라 명령을 복사해도 돼요. 메뉴에 Ollama가 없으면 Hugging Face 설정의 Local Apps에서 켜요.

`ollama ls`를 실행하면 `hf.co`로 시작하는 이름이 목록에 추가돼 있어요. 아래에는 방금 받은 모델의 줄만 옮겼어요. ID는 모델의 내용으로 만든 값이라, 다른 컴퓨터에서 받은 모델과 같은지 비교할 때 써요.

```
NAME                                    ID              SIZE      MODIFIED
hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0         54d053a1b435    639 MB    5 seconds ago
```

### 3. 받은 모델에 질문하기 (11, 18쪽)

답하기 전에 쓰는 추론 과정은 `--think=false`로 꺼요.

```bash
ollama run hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0 --think=false '라떼를 한 문장으로 소개해 주세요.'
```

```
Okay, the user wants a sentence introducing "Late". Let me start by thinking about what "Late" typically refers to. …
(중간 생략)
</think>

라테는 시각적으로 시간이 오래 지속되는 것을 나타내는 표현으로, 아침부터 오후까지 다양한 상황에서 사용됩니다.
```

추론 과정을 껐는데도 영어로 된 추론 과정과 끝을 알리는 `</think>`가 출력됐어요. 내 업무에서 쓸 질문 세 개를 골라 이 모델과 1강의 `qwen3:4b-instruct-2507-q4_K_M`에 똑같이 물어보고, 답을 비교해 보세요.

### 4. 받은 모델의 정보 읽기 (13쪽)

```bash
ollama show qwen3:4b-instruct-2507-q4_K_M
```

```
  Model
    architecture        qwen3
    parameters          4.0B
    context length      262144
    embedding length    2560
    quantization        Q4_K_M
    template source     gguf_chat_template

  Capabilities
    tools
    thinking
    completion
```

뒤에 나오는 `Parameters`와 `License` 부분은 생략했어요. `parameters`에는 이름에서 읽은 4b가, `quantization`에는 q4_K_M이 나와 있어요. `context length`는 모델이 한 번에 읽을 수 있는 글의 최대 길이이고, 3강에서 메모리와 함께 다뤄요.

`Capabilities`에는 모델이 할 수 있는 일이 나와요. 여기에 `vision`이 있으면 사진도 입력할 수 있어요.

이 모델에는 `thinking`이 있지만 1강에서 질문했을 때는 추론 과정 없이 바로 답했어요. 목록에 나온 기능이라도 쓰기 전에 한 번 실행해 봐야 해요.

### 5. 라이선스 확인하기 (14쪽)

라이선스 원문은 길어서 `| head -3`을 붙여 앞의 세 줄만 봐요. 끝까지 읽으려면 이 부분을 빼고 실행해요. PowerShell에서는 `| head -3` 대신 `| Select-Object -First 3`을 붙여요.

```bash
ollama show qwen3:4b-instruct-2507-q4_K_M --license | head -3
```

```
                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/
```

### 6. 모델 카드에서 여섯 가지 찾기 (12쪽)

[Qwen/Qwen3-0.6B-GGUF](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF)를 열고 표의 왼쪽에 있는 항목을 찾아보세요. 오른쪽에는 2026-12-23에 읽은 값을 적어 뒀어요.

| 찾을 항목 | 읽은 값 |
| --- | --- |
| 올린 곳 | Qwen. 모델을 만든 팀이에요 |
| 원본 | `Qwen/Qwen3-0.6B` |
| 하는 일 | `text-generation`. 글을 만드는 모델이에요 |
| 파일 | `Qwen3-0.6B-Q8_0.gguf`, 639MB |
| 라이선스 | `apache-2.0` |
| 접근 조건 | 동의 없이 받을 수 있어요 |

관심 있는 모델을 하나 골라 같은 표를 채워 보세요. 채우지 못한 항목이 원본이나 라이선스라면 업무에 쓰지 마세요.

### 7. 시험한 모델 지우기

```bash
ollama rm hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0
```

1강에서 받은 `qwen3:4b-instruct-2507-q4_K_M`은 다음 강의에서도 쓰니 지우지 마세요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama pull hf.co/사용자/저장소:압축` | Hugging Face의 GGUF 모델 받기 |
| `ollama run hf.co/사용자/저장소:압축 "질문"` | 받은 모델에 질문하기 |
| `ollama run 모델이름 --think=false "질문"` | 추론 과정을 끄고 질문하기. 꺼지지 않는 모델도 있어요 |
| `ollama show 모델이름` | 크기, 압축, 기능 보기 |
| `ollama show 모델이름 --license` | 라이선스 원문 보기 |
| `ollama ls` | 받아 둔 모델의 이름과 ID 보기 |
| `ollama rm 모델이름` | 모델 파일 지우기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Repository is not GGUF or is not compatible with llama.cpp` | 저장소에 Ollama가 읽을 수 있는 GGUF 파일이 없어요 | 같은 모델을 GGUF로 올린 저장소를 찾아요 |
| `The specified tag is not a valid quantization scheme` | 콜론 뒤에 적은 압축이 저장소에 없어요 | 모델 페이지의 Files and versions에서 파일 이름을 보고 옮겨 적어요 |
| `realm host "huggingface.co" does not match original host "hf.co"` | 이 강의에서는 조건에 동의해야 하는 저장소를 로그인하지 않고 받을 때 나왔어요 | 모델 페이지에 접근을 신청하라는 안내가 있는지 확인해요 |
| `pull model manifest: file does not exist` | Ollama 라이브러리에 그 이름이 없어요 | Hugging Face의 모델이면 이름 앞에 `hf.co/`를 붙여요 |
| 답 앞에 긴 영어 글이 나와요 | 모델이 답하기 전에 추론 과정을 썼어요 | 이름에 `instruct`가 있는 모델을 써 봐요 |
| 질문과 관계없는 답이 나와요 | 모델이 너무 작을 수 있어요 | 한 단계 큰 모델에 같은 질문을 해요 |

## 강사용

<details>
<summary>출력 다시 받기와 확인한 문서</summary>

```bash
python3 tools/gen_responses.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides find-models-slides.html
node ../tools/export.js slides find-models-slides.pdf
```

- 출력은 2026-12-23에 Ollama 0.40.25로 받았어요. `ollama ls`에는 이 강의에 나오는 모델만 남겼어요.
- 파일 크기, 라이선스 이름, 동의가 필요한지는 같은 날 Hugging Face의 공개 API에서 읽었어요.
- `hf.co` 이름과 기본 압축은 [Hugging Face의 Ollama 문서](https://huggingface.co/docs/hub/ollama), 동의 절차는 [Gated models 문서](https://huggingface.co/docs/hub/models-gated)에서 확인했어요.
- "실무에서 쓰는 방식"에 쓴 [파일 받기 문서](https://huggingface.co/docs/huggingface_hub/guides/download)와 [pickle 검사 문서](https://huggingface.co/docs/hub/security-pickle), 표에 쓴 라이선스 원문 세 개는 2027-01-03에 다시 확인했어요.
- `realm host` 오류에 동의 이야기가 나오지 않는 이유는 확인하지 못했어요. 동의하고 로그인한 상태로 받는 것도 해 보지 않았어요.
- 0.6B 모델이 `--think=false`에도 추론 과정을 출력한 원인은 확인하지 못했어요. 라떼 답은 한 번 받은 결과예요.
- LM Studio와 Docker Model Runner로 받는 방법은 문서로만 확인했고, Windows에서는 실행해 보지 않았어요.
- 20쪽의 추천받은 저장소는 연습하려고 지은 예예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기 →](../182-model-size)

<!-- /curriculum:nav -->
