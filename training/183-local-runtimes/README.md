# 로컬 LLM 시작하기 4강 · 실행 도구 고르기

> 가게 정보와 설정을 파일 하나에 묶어 우리 가게용 이름 `cafe-guide`를 만들어요. 그 이름에 터미널로도 묻고, 주소로도 물어요. 같은 모양의 주소를 여는 LM Studio, llama.cpp 같은 도구를 언제 쓰는지도 비교해요. 앞의 세 강의와 Docker와 데이터베이스 3강의 `curl`을 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/183-local-runtimes/local-runtimes-slides.html) · [PDF 받기](https://axroadmap.com/decks/183-local-runtimes/local-runtimes-slides.pdf) | [로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) | [LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요](../138-llm-how-it-works) |

<!-- /curriculum:top -->

> 터미널 출력은 2026-12-23에 Mac(M1 Max)의 Ollama 0.40.25와 `qwen3:4b-instruct-2507-q4_K_M`으로 실제로 받은 결과예요. Ollama가 아닌 도구는 돌려 보지 않고 같은 날 공식 문서를 읽고 적었어요.

## 학습 목표

- Modelfile에 바탕 모델, 설정, 늘 읽힐 글을 적고 `ollama create`로 이름을 만들어요.
- `/v1/chat/completions`로 묻고, 받은 JSON에서 답을 찾아요.
- 실행 도구를 바꿀 때 고칠 것과 다시 확인할 것을 말해요.
- 누가 무엇에 쓰는지 보고 도구를 권해요.
- 꺼진 포트, 틀린 이름, 다시 만들지 않은 Modelfile을 증상으로 알아봐요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| Ollama 설치하고 `qwen3:4b-instruct-2507-q4_K_M` 받기 | 로컬 LLM 시작하기 1강 |
| `num_ctx`가 무엇인지 알기 | 로컬 LLM 시작하기 3강 |
| `curl 주소`로 요청 보내기 | Docker와 데이터베이스 3강 |
| JSON의 중괄호와 대괄호 읽기 | 자바스크립트 7강 |
| `uv run`으로 파이썬 실행하기 | 터미널과 Git 10강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 가게를 모르는 답, 매번 정보를 붙이는 불편, 오늘의 큰 그림 |
| 2 · 가게용 이름 만들기 | 6~9 | Modelfile, `ollama create`, 다시 묻기, `ollama show` |
| 3 · 주소로 묻기 | 10~13 | `ask.json`, `curl`, 답 읽기, 주소만 바꾸는 코드 |
| 4 · 도구 비교 | 14~16 | 도구별 쓰임, 기본 주소, 다시 확인할 것 |
| 5 · 오류와 함정 | 17~20 | 다시 만들지 않은 이름, 꺼진 포트, 오타, 어색한 답 |
| 6 · 실제 상황 | 21~23 | 쉬는 날 바꾸기, 도구 권하기, 동료와 나누기 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    M["Modelfile"] -->|"ollama create"| G["cafe-guide"]:::hot
    R["터미널"] -->|"ollama run"| G
    C["curl, 파이썬"] -->|"http://localhost:<br/>11434/v1"| G
```

- **Modelfile**은 바탕 모델(`FROM`), 설정(`PARAMETER`), 질문보다 먼저 읽을 글(`SYSTEM`)을 적는 파일이에요. 모델을 새로 학습시키지는 않아요.
- **OpenAI 호환 주소**는 OpenAI의 Chat Completions와 같은 모양으로 묻고 답하는 주소예요. 여러 실행 도구가 이 모양을 따라 해서, 도구를 바꿔도 묻는 코드가 거의 그대로예요.

### 도구 고르기

| 도구 | 이럴 때 | 알아 둘 것 |
| --- | --- | --- |
| [Ollama](https://docs.ollama.com/) | 명령과 코드로 바로 쓸 때 | 이 과정의 기본 도구예요 |
| [LM Studio](https://lmstudio.ai/docs/app) | 화면에서 모델을 고르고 대화할 때 | GGUF와 MLX 모델을 받아요 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | 설정을 세밀하게 조절하거나 프로그램에 넣을 때 | GGUF 형식을 만든 프로젝트예요 |
| [MLX LM](https://github.com/ml-explore/mlx-lm) | Apple Silicon Mac에서 파이썬으로 쓸 때 | Windows에서는 읽기만 해요 |
| [Docker Model Runner](https://docs.docker.com/ai/model-runner/) | 이미 Docker로 개발할 때 | API에 인증이 없어서 포트를 밖에 열지 않아요 |
| [vLLM](https://docs.vllm.ai/en/latest/) | 여러 사람이 쓰는 GPU 서버를 만들 때 | [로컬 LLM 서빙](https://axroadmap.com/ax/local/) 자료에서 다뤄요 |

### 기본 주소

| 도구 | 서버 켜기 | 기본 주소 |
| --- | --- | --- |
| Ollama | 1강에서 켜 뒀어요 | `http://localhost:11434/v1` |
| LM Studio | `lms server start` | `http://localhost:1234/v1` |
| llama.cpp | `llama-server -hf 저장소이름` | `http://localhost:8080/v1` |
| MLX LM | `mlx_lm.server --model 모델이름` | `http://localhost:8080/v1` |
| Docker Model Runner | Docker Desktop 설정에서 TCP까지 켜기 | `http://localhost:12434/engines/v1` |

도구를 바꾸면 주소와 모델 이름을 고쳐요. Modelfile은 Ollama만 읽으니 가게 정보는 요청의 `messages` 맨 앞에 직접 넣어요. 정해진 모양으로 답받기와 도구 부르기는 뒤 과목에서 배우는데, 도구마다 되는 정도가 달라 바꿀 때마다 다시 확인해요.

## 실습

Windows는 Git Bash에서 같은 명령을 쳐요. 필수 실습은 Ollama만 써요.

### 1. 가게를 모르는 답 보기

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M '월요일에 가도 되나요?'
```

첫 두 줄만 옮겼어요. 뒤로 여덟 줄이 더 나왔어요.

```
물론이죠! 월요일에 가도 되요. 😊
월요일은 주말이 아니지만, 일주일의 시작이므로 특별한 행사나 계획이 있거나, 어떤 일정이 있다면 그에 맞춰 판단하시면 좋아요.
```

우리 가게는 월요일에 쉬어요. 모델은 그 사실을 모른 채 그럴듯하게 답했어요. 질문 앞에 가게 정보를 붙이면 맞게 답하지만, 물을 때마다 다시 붙여야 해요.

### 2. Modelfile 쓰기

연습 폴더를 만들고 들어가요.

```bash
mkdir ~/cafe-guide
cd ~/cafe-guide
```

VS Code로 이 폴더를 열고 `Modelfile`이라는 파일을 만들어요. 확장자는 붙이지 않아요.

```
FROM qwen3:4b-instruct-2507-q4_K_M
PARAMETER num_ctx 4096
PARAMETER temperature 0.2
SYSTEM """우리 카페의 안내 직원이에요. 아래 정보로만 두 문장 안에서 답해요.
영업시간: 화요일부터 일요일, 오전 10시부터 오후 8시까지. 월요일은 쉬어요.
주차: 가게 앞 두 대."""
```

`temperature`는 답을 고를 때 얼마나 흔들지 정해요. 자세한 뜻은 다음 과목에서 보고, 여기서는 안내 답이 자주 바뀌지 않게 낮춰 둬요.

### 3. 이름 만들고 다시 묻기

```bash
ollama create cafe-guide -f Modelfile
```

마지막 세 줄이에요. `success`가 나오면 됐어요.

```
creating new layer sha256:0371f06e81ac74cbd27e8f77f7a1237c25dc8241f35893eb915b4553e1294b92
writing manifest
success
```

```bash
ollama run cafe-guide '월요일에 가도 되나요?'
```

```
월요일은 쉬어요. 가도 안 됩니다.
```

쉬는 날은 맞혔는데 뒷문장은 손님에게 하기에 어색해요. 손님이 볼 곳에 붙이기 전에는 자주 묻는 질문을 미리 물어보고 답을 읽어 봐요.

`ollama ls`에는 두 이름이 모두 2.5GB로 나와요. 같은 모델 파일을 함께 쓰고 있어서 디스크를 두 배로 차지하지는 않아요. 묶인 설정과 글은 `ollama show`로 봐요.

```bash
ollama show cafe-guide
```

### 4. 주소로 묻기

같은 폴더에 `ask.json`을 만들어요. 한글이 든 JSON을 명령에 직접 적으면 따옴표에서 자주 막혀서 파일로 둬요.

```json
{
  "model": "cafe-guide",
  "messages": [{"role": "user", "content": "월요일에 가도 되나요?"}]
}
```

서버가 켜졌는지와 쓸 수 있는 이름을 먼저 확인해요. 답은 한 줄로 이어진 JSON이에요. `cafe-guide:latest`가 보이면 돼요.

```bash
curl -s http://localhost:11434/v1/models
```

이제 질문을 보내요. 뒤의 `json.tool`은 받은 JSON을 줄을 나눠 찍어요.

```bash
curl -s http://localhost:11434/v1/chat/completions -H 'Content-Type: application/json' -d @ask.json | uv run python -m json.tool --no-ensure-ascii
```

```
{
    "id": "chatcmpl-7YKHY5US23KS43AIJWZJ6H5WY6",
    "object": "chat.completion",
    "created": 1798002393,
    "model": "cafe-guide",
    "system_fingerprint": "fp_ollama",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "월요일은 쉬어요. 가도 안 됩니다."
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 95,
        "prompt_tokens_details": {
            "cached_tokens": 94
        },
        "completion_tokens": 15,
        "total_tokens": 110
    }
}
```

| 볼 곳 | 뜻 |
| --- | --- |
| `choices[0].message.content` | 답 글자예요 |
| `finish_reason` | `stop`이면 끝까지 쓴 답, `length`면 길이 제한에서 잘린 답이에요 |
| `usage` | 읽은 조각과 쓴 조각의 수예요. 가게 정보도 읽어서 95개예요 |

### 5. 코드에서 바뀌는 두 줄 찾기

읽기만 해요. 파이썬으로 부르는 법은 LLM API와 프롬프팅 2강에서 `ollama` 패키지로 직접 해요.

```python
from openai import OpenAI

BASE_URL = "http://localhost:11434/v1"  # Ollama
MODEL = "cafe-guide"

client = OpenAI(base_url=BASE_URL, api_key="none")
response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "월요일에 가도 되나요?"}],
)
print(response.choices[0].message.content)
```

LM Studio로 바꾸면 `BASE_URL`은 `http://localhost:1234/v1`, `MODEL`은 LM Studio에서 받은 모델 이름이 돼요. 아래 코드는 그대로 둬요.

### 6. 쉬는 날 바꾸기

`Modelfile`의 영업시간 줄을 아래처럼 고치고 저장해요.

```
영업시간: 수요일부터 월요일, 오전 10시부터 오후 8시까지. 화요일은 쉬어요.
```

바로 물으면 예전 글로 답해요.

```bash
ollama run cafe-guide '화요일에 가도 되나요?'
```

```
네, 화요일에 가도 되요. 영업시간이 오전 10시부터 오후 8시까지이에요.
```

이름에는 만들 때의 글이 담겨 있어요. `create`를 다시 친 다음 물어요.

```bash
ollama create cafe-guide -f Modelfile
ollama run cafe-guide '화요일에 가도 되나요?'
```

```
아니요, 화요일은 쉬어요.
```

바뀌지 않은 주차 질문도 물어서 그대로인지 봐요.

### 7. 정리하기

연습이 끝나면 만든 이름을 지워요. 바탕 모델은 다음 과목에서 계속 쓰니 남겨 둬요. `cafe-guide`를 지워도 바탕 모델은 그대로예요.

```bash
ollama rm cafe-guide
```

동료와 나누고 싶다면 `Modelfile`을 건네요. 동료가 바탕 모델을 받고 `create`를 치면 같은 이름이 생겨요. 내 서버를 밖에 열면 주소를 아는 사람은 비밀번호 없이 물을 수 있어요. `SYSTEM`에 적은 글은 받은 사람이 모두 볼 수 있으니 비밀번호는 적지 않아요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama create cafe-guide -f Modelfile` | 이름을 만들어요. Modelfile을 고칠 때마다 다시 쳐요 |
| `ollama run cafe-guide '질문'` | 만든 이름에 물어요 |
| `ollama show cafe-guide` | 묶인 설정과 글을 봐요 |
| `ollama rm cafe-guide` | 만든 이름을 지워요 |
| `curl -s http://localhost:11434/v1/models` | 서버가 켜졌는지와 모델 이름을 봐요 |
| `curl -s 주소 -H 'Content-Type: application/json' -d @ask.json` | 파일에 적은 질문을 보내요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Failed to connect to localhost port 1234` | 그 포트에 켜진 서버가 없어요 | 도구의 서버를 켜고 포트 번호를 확인해요 |
| `model 'cafe-giude' not found` | `model` 칸의 이름이 틀렸어요 | `/v1/models`에 나온 이름을 복사해요 |
| `(line 1): command must be one of` | Modelfile 첫 줄의 명령에 오타가 있어요 | 알려 준 줄의 첫 단어를 고쳐요 |
| `Expecting value: line 1 column 1 (char 0)` | 서버가 꺼져서 `json.tool`이 빈 답을 받았어요 | Ollama를 켜고 다시 보내요 |
| 고쳤는데 답이 그대로예요 | Modelfile만 고치고 다시 만들지 않았어요 | `ollama create`를 다시 쳐요 |
| 가게와 상관없는 답이 나와요 | 바탕 모델 이름으로 물었어요 | `cafe-guide`로 물어요 |

## 강사용

<details>
<summary>출력 다시 받기와 파일 구조</summary>

```bash
python3 tools/gen_responses.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides local-runtimes-slides.html
node ../tools/export.js slides local-runtimes-slides.pdf
```

- 실습 파일은 `src/`에 있어요. `ask.py`는 openai 패키지 3.76.1로 돌려서 같은 답이 나오는지 확인했어요. 수강생은 읽기만 해요.
- `gen_responses.py`는 `cafe-guide`를 만들고 남겨 둬요. 지울 때는 `ollama rm cafe-guide`를 쳐요.
- 두 이름이 같은 모델 파일을 쓰는 것은 `/api/show`가 알려 준 `FROM` 경로가 같은지 견줘서 확인했어요.
- 이 저장소 안에서는 `.python-version` 때문에 `uv run python`이 멈출 수 있어요. 수강생처럼 저장소 밖 폴더에서 쳐요.
- LM Studio, llama.cpp, MLX LM, Docker Model Runner, vLLM은 실행하지 않았어요. 주소와 명령은 2026-12-23에 [LM Studio](https://lmstudio.ai/docs/developer/openai-compat), [llama.cpp 서버](https://github.com/ggml-org/llama.cpp/tree/master/tools/server), [MLX LM 서버](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md), [Docker Model Runner](https://docs.docker.com/ai/model-runner/api-reference/) 문서에서 옮겼어요.
- Windows에서는 돌려 보지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요 →](../138-llm-how-it-works)

<!-- /curriculum:nav -->
