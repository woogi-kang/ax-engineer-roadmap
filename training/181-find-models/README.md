# 로컬 LLM 시작하기 2강 · 모델은 어디서 찾나요

> Hugging Face에서 찾은 모델을 Ollama로 받아 실행해요. 긴 모델 이름에서 크기와 압축을 읽고, 내 일에 써도 되는지 라이선스까지 확인해요. 1강에서 설치한 Ollama와 `pull`, `run`, `ls`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/181-find-models/find-models-slides.html) · [PDF 받기](https://axroadmap.com/decks/181-find-models/find-models-slides.pdf) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) | [로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) |

<!-- /curriculum:top -->

> 터미널 출력은 2026-12-23에 Mac(M1 Max)의 Ollama 0.40.25로 실제로 받은 결과예요. 모델의 답은 칠 때마다 달라요. 저장소의 파일과 라이선스도 바뀔 수 있어요.

## 학습 목표

- 모델 이름에서 크기, 쓰임, 압축을 읽어요.
- safetensors, GGUF, MLX를 구분하고 Ollama로 받을 저장소를 골라요.
- `hf.co/사용자/저장소:압축`으로 Hugging Face의 모델을 받아 실행해요.
- 모델 카드와 `ollama show`에서 원본, 할 수 있는 일, 라이선스를 찾아요.
- 받을 수 있는 모델과 일에 써도 되는 모델이 다르다는 것을 예로 설명해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| Ollama 설치, `pull`, `run`, `ls`, `rm` | 로컬 LLM 시작하기 1강 |
| 1강 모델 `qwen3:4b-instruct-2507-q4_K_M` 받아 두기 | 로컬 LLM 시작하기 1강 |

오늘 받는 모델은 639MB예요. Hugging Face 계정은 없어도 돼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 그대로 넣었다가 막힌 이름, 모델이 모이는 곳, 읽는 순서 네 가지 |
| 2 · 이름과 형식 읽기 | 6~8 | 이름 조각 다섯 개, 자주 나오는 조각, 파일 형식 세 가지 |
| 3 · 받아서 실행하기 | 9~11 | `hf.co` 이름, 받기와 목록, 라떼 질문 |
| 4 · 카드와 라이선스 | 12~15 | 모델 카드, `ollama show`, 라이선스 네 가지, 동의가 필요한 모델 |
| 5 · 오류와 함정 | 16~18 | 없는 압축 이름, 동의가 필요한 저장소, 뜻이 틀린 답 |
| 6 · 실제 상황 | 19~21 | 가게 안내문, 추천받은 저장소, 맥에서만 쓸 모델 |
| 정리 | 22~24 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

### 이름 읽기

```
qwen3 : 4b - instruct - 2507 - q4_K_M
이름    크기   쓰임      나온 때  압축
```

| 조각 | 뜻 |
| --- | --- |
| `4b`, `0.6B` | 모델 안에 든 숫자(파라미터)의 개수예요. b는 10억이라 4b는 약 40억 개예요 |
| `30B-A3B` | 전체는 300억 개인데 한 번에 쓰는 것은 30억 개예요. 3강에서 봐요 |
| `base` | 글을 이어 쓰기만 배운 판이에요 |
| `instruct`, `it`, `chat` | 부탁을 따르게 다듬은 판이에요. 처음에는 이것을 골라요 |
| `thinking` | 답하기 전에 생각 글을 쓰는 판이에요 |
| `Q4_K_M`, `Q8_0` | 숫자 하나를 약 4비트, 약 8비트로 줄였다는 뜻이에요. 이렇게 줄이는 일을 양자화라고 해요 |

이름 짓는 법은 모델마다 달라요. 모르는 조각은 모델 카드에서 찾아요.

### 파일 형식

같은 Qwen3 0.6B가 세 가지 형식으로 올라와 있어요.

| 형식 | 저장소 | 크기 | 쓰는 곳 |
| --- | --- | ---: | --- |
| safetensors | `Qwen/Qwen3-0.6B` | 1,503MB | 원본이에요. 여러 도구가 읽어요 |
| GGUF, Q8_0 | `Qwen/Qwen3-0.6B-GGUF` | 639MB | llama.cpp와 Ollama |
| GGUF, Q4_K_M | `unsloth/Qwen3-0.6B-GGUF` | 396MB | llama.cpp와 Ollama |
| MLX, 4bit | `mlx-community/Qwen3-0.6B-4bit` | 335MB | Apple Silicon Mac |

MLX 파일도 확장자는 `safetensors`예요. 저장소 이름이나 카드에서 MLX인지 확인해요.

### 모델을 받는 곳

- **Hugging Face**에는 만든 곳이 올린 원본과 다른 사람이 형식을 바꾼 변환본이 함께 있어요. 모델 카드와 라이선스도 여기서 읽어요.
- Ollama 라이브러리는 바로 실행하게 묶어 둔 목록이에요. 이름에 `hf.co`가 없어요.
- LM Studio는 앱 안에서 Hugging Face 모델을 검색해 받아요. Docker Model Runner는 `docker model pull`로 받아요. 도구 비교는 4강에서 해요.

### 라이선스

가중치(모델 안의 숫자)를 공개했다는 말이 마음대로 써도 된다는 뜻은 아니에요. 아래는 2026-12-23에 원문에서 읽은 내용이에요.

| 모델 | 라이선스 | 읽은 내용 |
| --- | --- | --- |
| Qwen3, Qwen3.5, gpt-oss | Apache 2.0 | 상업 이용을 허락해요. 다른 사람에게 넘길 때 라이선스 글을 함께 전해요 |
| EXAONE 4.5 | [EXAONE 라이선스](https://huggingface.co/LGAI-EXAONE/EXAONE-4.5-33B/raw/main/LICENSE) | 연구와 교육용이에요. 상업 이용을 금지해요 |
| Kanana 2 decide | [Kanana Open License](https://huggingface.co/kakaocorp/kanana-2-v-decide-3b-2611/raw/main/LICENSE) | 내 서비스 운영은 돼요. API로 되팔거나 기기에 넣어 제공하려면 따로 계약해요 |
| d1-omni | [LFM 라이선스](https://huggingface.co/LiquidAI/d1-Omni-2B-GGUF/raw/main/LICENSE) | 연 매출 1,000만 달러를 기준으로 상업 이용을 제한해요 |

이 표는 어디를 읽는지 보여 주는 예예요. 서비스를 내기 전에는 원문을 다시 읽고 회사 담당자에게 확인해요.

## 실습

### 1. 원본 저장소 이름을 그대로 넣어 보기

```bash
ollama pull hf.co/Qwen/Qwen3-0.6B
```

```
Error: pull model manifest: 400: {"error":"Repository is not GGUF or is not compatible with llama.cpp"}
```

저장소는 있는데 형식이 안 맞아요. llama.cpp는 GGUF 파일을 읽어 답을 만드는 프로그램이고, Ollama도 이것을 써요.

### 2. GGUF 저장소에서 받기

이름은 `hf.co/사용자/저장소:압축` 순서로 적어요. 모델 페이지의 Use this model에서 Ollama를 고르면 명령을 복사할 수 있어요. 목록에 없으면 Hugging Face 설정의 Local Apps에서 켜요.

```bash
ollama pull hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0
```

```
verifying sha256 digest
writing manifest
success
```

이미 받은 컴퓨터에서 다시 친 결과라 짧아요. 압축을 안 적으면 저장소에 `Q4_K_M`이 있을 때 그 파일을 받아요. 이 저장소에는 `Q8_0` 하나만 있어요.

### 3. 라떼를 물어보기

`--think=false`는 답하기 전에 쓰는 생각 글을 끄는 옵션이에요.

```bash
ollama run hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0 --think=false '라떼를 한 문장으로 소개해 주세요.'
```

```
Okay, the user wants a sentence introducing "Late". Let me start by thinking about what "Late" typically refers to. …
(생각 글을 줄였어요)
</think>

라테는 시각적으로 시간이 오래 지속되는 것을 나타내는 표현으로, 아침부터 오후까지 다양한 상황에서 사용됩니다.
```

두 가지가 눈에 띄어요.

- 라떼를 영어 낱말 late(늦은)로 읽었어요. 0.6B는 아주 작아서 이런 일이 있어요.
- 생각을 껐는데도 생각 글과 `</think>`가 나왔어요. 받은 모델이 옵션대로 움직이는지도 직접 봐야 해요.

내 일에서 실제로 쓸 질문 세 개를 넣어 보고, 답이 엉뚱하면 한 단계 큰 모델로 같은 질문을 해요.

### 4. 받은 모델의 정보 읽기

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

아래쪽 `Parameters`와 `License` 칸은 줄였어요. `parameters`와 `quantization`은 이름에서 읽은 것과 같아요. `context length`는 한 번에 볼 수 있는 글의 길이이고, 3강에서 메모리와 함께 봐요. `Capabilities`에 `vision`이 있으면 사진도 받아요.

여기 `thinking`이 있어도 이 판은 생각 글 없이 답해요. 이 칸만 믿지 말고 한 번 물어보세요.

### 5. 라이선스 확인하기

```bash
ollama show qwen3:4b-instruct-2507-q4_K_M --license | head -3
```

```
                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/
```

`| head -3`은 앞의 세 줄만 보여 줘요. 빼면 원문이 끝까지 나와요.

### 6. 모델 카드 여섯 줄 채우기

[Qwen/Qwen3-0.6B-GGUF](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF)를 열어 찾아보세요. 오른쪽은 2026-12-23에 읽은 값이에요.

| 찾을 것 | 읽은 값 |
| --- | --- |
| 올린 곳 | Qwen. 모델을 만든 팀이에요 |
| 원본 | `Qwen/Qwen3-0.6B` |
| 하는 일 | `text-generation` |
| 파일 | `Qwen3-0.6B-Q8_0.gguf`, 639MB |
| 라이선스 | `apache-2.0` |
| 접근 | 동의 없이 받을 수 있어요 |

이제 관심 있는 모델 하나를 골라 같은 표를 채워요. 원본이나 라이선스 칸이 비면 일에는 쓰지 않아요.

### 7. 정리하기

시험이 끝난 모델은 지워서 디스크를 비워요.

```bash
ollama rm hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0
```

1강에서 받은 `qwen3:4b-instruct-2507-q4_K_M`은 다음 강의에서도 쓰니 남겨 둬요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama pull hf.co/사용자/저장소:압축` | Hugging Face의 GGUF 모델을 받아요 |
| `ollama run hf.co/사용자/저장소:압축 "질문"` | 받은 모델에 물어요 |
| `ollama run 모델이름 --think=false "질문"` | 생각 글을 끄고 물어요. 모델에 따라 안 꺼질 수 있어요 |
| `ollama show 모델이름` | 크기, 압축, 할 수 있는 일을 봐요 |
| `ollama show 모델이름 --license` | 라이선스 원문을 봐요 |
| `ollama ls` | 받아 둔 이름을 봐요 |
| `ollama rm 모델이름` | 모델 파일을 지워요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Repository is not GGUF or is not compatible with llama.cpp` | 저장소에 Ollama가 읽을 GGUF가 없어요 | 같은 모델을 GGUF로 올린 저장소를 찾아요 |
| `The specified tag is not a valid quantization scheme` | 쌍점 뒤에 적은 압축이 없어요 | 모델 페이지의 Files and versions에서 파일 이름을 보고 옮겨 적어요 |
| `realm host "huggingface.co" does not match original host "hf.co"` | 동의가 필요한 저장소를 로그인하지 않고 받을 때 나왔어요 | 모델 페이지를 열어 접근 신청 안내가 있는지 봐요 |
| `pull model manifest: file does not exist` | Ollama 라이브러리에 그 이름이 없어요 | Hugging Face 모델이면 `hf.co/`부터 적어요 |
| 답 앞에 긴 영어 글이 나와요 | 답하기 전에 쓴 생각 글이에요 | 생각 글을 쓰지 않는 `instruct` 판을 골라요 |
| 답이 엉뚱해요 | 모델이 너무 작을 수 있어요 | 한 단계 큰 모델로 같은 질문을 해요 |

## 강사용

<details>
<summary>출력 다시 받기와 확인한 곳</summary>

```bash
python3 tools/gen_responses.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides find-models-slides.html
node ../tools/export.js slides find-models-slides.pdf
```

- 출력은 2026-12-23에 Ollama 0.40.25로 받았어요. `ollama ls`는 이 강의에 나오는 모델만 남기고 걸러 냈어요.
- 파일 크기, 라이선스 이름, 동의가 필요한지는 같은 날 Hugging Face의 공개 API에서 읽었어요.
- `hf.co` 이름과 기본 압축은 [Hugging Face의 Ollama 문서](https://huggingface.co/docs/hub/ollama), 동의 절차는 [Gated models 문서](https://huggingface.co/docs/hub/models-gated)에서 확인했어요.
- `realm host` 오류가 왜 그 문장으로 나오는지는 확인하지 못했어요. 동의하고 로그인한 상태로 받는 일도 해 보지 않았어요.
- 0.6B 모델이 `--think=false`에도 생각 글을 찍은 원인은 확인하지 못했어요. 라떼 답은 한 번 받은 결과예요.
- LM Studio와 Docker Model Runner로 받는 길은 문서로만 확인했어요. Windows에서는 돌려 보지 않았어요.
- 실제 상황의 추천받은 저장소는 연습하려고 지은 예예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기 →](../182-model-size)

<!-- /curriculum:nav -->
