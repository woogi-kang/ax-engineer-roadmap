# 로컬 LLM 시작하기 4강 · 실행 도구 고르기

> 운영 시간 같은 안내를 질문마다 붙이는 대신 파일 하나에 적어 `shop-guide`라는 모델로 만들어요. 이 모델에 터미널과 HTTP 요청으로 질문해 보고, LM Studio나 llama.cpp 같은 다른 실행 도구로 바꿀 때 무엇을 고쳐야 하는지 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/183-local-runtimes/local-runtimes-slides.html) · [PDF 받기](https://axroadmap.com/decks/183-local-runtimes/local-runtimes-slides.pdf) | [로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) | [LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요](../138-llm-how-it-works) |

<!-- /curriculum:top -->

> 터미널 출력은 2027-01-02에 CPU 4개인 리눅스 서버에서 Ollama 0.40.25와 `qwen3:4b-instruct-2507-q4_K_M`으로 받은 결과예요. 답은 실행할 때마다 조금 달라요. Ollama가 아닌 도구는 실행하지 않았고, 명령과 주소를 2026-12-23에 공식 문서에서 옮겼어요.

## 학습 목표

- Modelfile에 바탕 모델, 설정, 안내를 적고 `ollama create`로 새 모델을 만들어요.
- `/v1/chat/completions`에 질문을 보내고, 받은 JSON에서 답과 답이 끝난 이유를 찾아요.
- 실행 도구를 바꿀 때 고칠 값 두 개와 다시 시험할 기능을 말해요.
- 쓰는 사람과 이미 쓰고 있는 도구를 보고 알맞은 실행 도구를 권해요.
- 안내를 고쳤는데 답이 그대로인 문제와 안내에 없는 내용을 지어내는 문제를 찾아요.

## 시작하기 전에

- [1강](../180-why-local-llm)에서 설치한 Ollama와 `qwen3:4b-instruct-2507-q4_K_M`을 써요. 한 번에 볼 글의 길이를 정하는 `num_ctx`는 [3강](../182-model-size)에서 배웠어요.
- `curl`로 요청을 보내는 법은 [Docker와 데이터베이스 3강](../31-nginx-basics), JSON을 읽는 법은 [자바스크립트 7강](../72-js-json), `uv run`은 [터미널과 Git 10강](../09-python-uv)에서 배웠어요.
- Windows에서는 Git Bash에서 같은 명령을 입력해요. 실습에는 Ollama만 있으면 돼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 들어가기 | 3~5 | 쉬는 날을 모르는 모델의 답, 질문마다 붙이는 안내, 이번에 만들 구조 |
| 2 · 쇼핑몰용 모델 만들기 | 6~9 | Modelfile 적기, `ollama create`, 같은 질문 다시 하기, `ollama show` |
| 3 · API로 질문하기 | 10~13 | 보낼 JSON, `curl` 요청, 받은 JSON에서 답 찾기, 바꿀 값 두 개 |
| 4 · 도구 비교 | 14~16 | 도구 여섯 가지, 기본 주소, 도구를 바꾼 뒤 시험할 것 |
| 5 · 오류와 틀린 답 | 17~20 | 다시 만들지 않은 모델, 꺼진 서버, 오타, 안내에 없는 질문 |
| 6 · 업무에 적용하기 | 21~23 | 쉬는 날 바꾸기, 세 사람에게 도구 권하기, 동료와 함께 쓰기 |
| 정리 | 24~26 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 사람마다 따로 붙이던 운영 안내 (3~4쪽)

"월요일에 가도 되나요?" 문구 쇼핑몰 "우리 문구"의 상담원이 수령 창구에 온다는 고객의 질문을 로컬 모델에 그대로 넣었어요. 답은 "물론이죠! 월요일에 가도 되요."였어요. 수령 창구는 월요일에 쉬는데, 모델은 우리 쇼핑몰의 운영 시간을 모르고 자연스러운 문장만 만들었어요.

그래서 상담원들은 운영 안내를 메모장에 저장해 두고 질문 앞에 붙이기 시작했어요. 답은 맞았지만 질문할 때마다 붙여야 했고, 쉬는 날이 바뀌면 모든 상담원이 각자의 메모를 고쳐야 했어요. 한 명이 빠뜨리면 그 사람이 보낸 답만 틀려요. 터미널을 쓰는 사람과 화면이 있는 프로그램을 쓰는 사람이 섞여 있어서, 명령 하나를 공유하는 것으로는 해결되지 않았어요.

### 배우는 내용 (5쪽)

Modelfile은 바탕이 될 모델, 설정, 모델이 질문보다 먼저 읽을 글을 적는 파일이에요. 이 파일로 우리 쇼핑몰용 모델 `shop-guide`를 만들고, 터미널과 API 두 가지 방법으로 질문해요. API는 다른 프로그램이 요청을 보내 기능을 쓰도록 열어 둔 주소와 그 형식을 말해요.

```mermaid
flowchart TB
    M["Modelfile<br/>모델, 설정, 안내"] -->|"ollama create"| G["shop-guide"]:::hot
    R["터미널<br/>ollama run"] --> S["Ollama 서버<br/>localhost:11434"]
    C["curl, 파이썬<br/>/v1/chat/completions"] --> S
    S --> G
```

Ollama는 OpenAI의 Chat Completions API와 같은 형식으로 요청을 받아요. LM Studio, llama.cpp 같은 도구도 이 형식을 지원해서, 도구를 바꿔도 질문을 보내는 코드는 거의 그대로 써요.

### 필요한 이유 (4, 8, 17쪽)

세 가지 방법으로 같은 질문을 했어요.

| 질문한 방법 | "월요일에 가도 되나요?"의 답 | 쉬는 날이 바뀌면 |
| --- | --- | --- |
| 모델에 질문만 보내기 | 물론이죠! 월요일에 가도 되요. 😊 | 바뀌기 전에도 틀린 답이에요 |
| 질문 앞에 안내 붙이기 | 월요일은 수령 창구가 쉬므로 가도 안 됩니다. | 저장해 둔 안내를 모두 찾아서 고쳐요 |
| 안내를 넣어 만든 `shop-guide` | 월요일은 쉬어요. 가실 수 없어요. | Modelfile만 고치고 모델을 다시 만들어요 |

설정을 함께 두려고 쓸 때도 있어요. OpenAI 형식의 요청에는 컨텍스트 길이를 정하는 항목이 없어서, [Ollama 문서](https://docs.ollama.com/openai)는 `num_ctx`를 Modelfile에 적어 새 모델을 만들라고 안내해요.

### Modelfile로 모델 만들기 (6~9쪽)

| 명령어 | 적는 것 | 이번에 적은 값 |
| --- | --- | --- |
| `FROM` | 바탕이 될 모델 | `qwen3:4b-instruct-2507-q4_K_M` |
| `PARAMETER` | 실행할 때 쓸 설정 | `num_ctx 4096`, `temperature 0.2` |
| `SYSTEM` | 질문보다 먼저 읽을 글 | 운영 시간, 쉬는 날, 주차, 답하는 방식 |

`temperature`는 답에 쓸 낱말을 얼마나 다양하게 고를지 정하는 값이에요. 낮추면 같은 질문에 비슷한 답이 나와서 안내용으로는 0.2로 낮췄어요. 낱말을 고르는 원리는 [다음 강의](../138-llm-how-it-works)에서 다뤄요.

`ollama create`는 모델을 새로 학습시키지 않아요. 바탕 모델의 파일은 그대로 쓰고 안내와 설정만 추가로 저장해요. `ollama ls`에는 `shop-guide`와 바탕 모델이 모두 2.5GB로 나오지만, 실제로는 모델 파일 하나를 함께 써서 디스크 사용량은 거의 늘지 않아요.

### API로 질문하기 (10~13쪽)

요청에는 모델 이름과 `messages`를 넣어요. `messages`는 대화를 순서대로 담는 배열이고, 메시지마다 누가 한 말인지(`role`)와 내용(`content`)을 적어요. 받은 JSON에서는 세 곳을 확인해요.

| 위치 | 이번에 받은 값 | 뜻 |
| --- | --- | --- |
| `choices[0].message.content` | 월요일은 쉬어요. 가실 수 없어요. | 고객에게 보여 줄 답이에요 |
| `choices[0].finish_reason` | `stop` | 답을 끝까지 만들었어요. `length`이면 길이 제한에 걸려 중간에 잘린 답이에요 |
| `usage` | 읽은 토큰 100개, 만든 토큰 15개 | 질문은 짧지만 `SYSTEM`의 안내도 읽어서 100개예요 |

실행 도구를 바꿀 때 코드에서 고치는 값은 API 주소와 모델 이름이에요. 질문을 넣는 코드와 답을 꺼내는 코드는 그대로 둬요.

### 실행 도구 비교하기 (14~16쪽)

| 도구 | 알맞은 상황 | 참고할 점 |
| --- | --- | --- |
| [Ollama](https://docs.ollama.com/) | 명령과 코드로 바로 쓸 때 | 이 과정에서 계속 쓰는 도구예요 |
| [LM Studio](https://lmstudio.ai/docs/app) | 화면에서 모델을 고르고 대화할 때 | GGUF와 MLX 모델을 실행해요 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | 실행 설정을 세밀하게 바꾸거나 내 프로그램에 넣을 때 | 2강에서 본 GGUF 형식을 만든 프로젝트예요 |
| [MLX LM](https://github.com/ml-explore/mlx-lm) | Apple Silicon Mac에서 파이썬으로 쓸 때 | Mac을 쓰지 않으면 건너뛰어도 돼요 |
| [Docker Model Runner](https://docs.docker.com/ai/model-runner/) | 이미 Docker로 개발하고 있을 때 | API에 인증이 없어요 |
| [vLLM](https://docs.vllm.ai/en/latest/) | 여러 사람이 쓰는 GPU 서버를 만들 때 | [로컬 LLM 서빙](https://axroadmap.com/ax/local/) 자료에서 다뤄요 |

서버를 켜는 방법과 기본 주소도 도구마다 달라요. 주소는 설정에서 바꿀 수 있는 기본값이에요.

| 도구 | 서버 켜기 | 기본 주소 |
| --- | --- | --- |
| Ollama | 1강에서 켰어요 | `http://localhost:11434/v1` |
| LM Studio | `lms server start` | `http://localhost:1234/v1` |
| llama.cpp | `llama-server -hf 저장소이름` | `http://localhost:8080/v1` |
| MLX LM | `mlx_lm.server --model 모델이름` | `http://localhost:8080/v1` |
| Docker Model Runner | Docker Desktop 설정에서 켜고 TCP 접속도 허용하기 | `http://localhost:12434/engines/v1` |

주소의 형식이 같아도 Modelfile은 Ollama에서만 쓰는 파일이에요. 다른 도구에서는 안내를 `messages`의 첫 메시지에 `role`을 `system`으로 적어 보내요. 정해진 형식으로 답을 받는 기능([구조화 출력](../142-structured-output))과 모델이 함수를 골라 쓰게 하는 기능([도구 호출](../153-tool-calling))은 도구마다 지원하는 범위가 달라서, 도구를 바꾸면 다시 시험해야 해요.

### 고친 안내와 안내에 없는 질문 (17, 20쪽)

Modelfile에서 쉬는 날을 화요일로 고치고 바로 "화요일에 가도 되나요?"라고 물었더니 "네, 화요일에 가도 되요."라고 답했어요. `shop-guide`에는 `ollama create`를 실행했을 때의 안내가 저장돼 있어서, 파일만 고치면 바뀌지 않아요. 오류도 나오지 않으니 고친 뒤에는 모델을 다시 만들고 바뀐 내용을 직접 물어봐요.

안내에 없는 내용을 물으면 모델이 답을 지어낼 수 있어요. 송장 번호를 물었더니 `shop-guide`는 "송장 번호는 창구에서 확인해드릴 수 있어요."라고 답했어요. 안내에는 송장 번호 이야기가 없고, 실제로는 상품을 출고할 때 보내는 문자에 적혀 있어요. `SYSTEM`에 "아래 정보로만 두 문장 안에서 답해요"라고 적었는데도 네 문장으로 답했어요. 글로 적은 규칙은 지켜지지 않을 때가 있으니, 고객에게 보여 주기 전에 안내에 있는 질문과 없는 질문을 모두 넣어 답을 읽어 봐요.

### 실무에서 쓰는 방식 (21, 23쪽)

| 연습에서 한 것 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 내 컴퓨터에서만 접속하기 | 다른 컴퓨터에 공개할 때는 Nginx 같은 프록시를 앞에 두고 로그인이나 토큰을 확인해요 | 주소를 아는 사람이 질문을 보내고 모델을 지울 수도 있어요 | 실습 4번의 `curl` 명령에 비밀번호나 키가 있는지 찾기 |
| 코드에 주소와 모델 이름 적기 | 환경 변수나 설정 파일에서 읽어요 | 서버를 옮길 때마다 코드를 고치고 다시 배포해요 | 실습 5번에서 도구에 따라 바뀌는 두 줄 찾기 |
| 내 폴더에 `Modelfile` 두기 | Git 저장소에 올리고 바꿀 때마다 검토를 받아요 | 누가 안내를 바꿨는지 모르고 예전 안내로 되돌리기도 어려워요 | 실습 6번에서 `git diff`로 바뀐 줄 보기 |
| 한 사람이 질문 하나씩 보내기 | 동시에 쓰는 사람 수를 확인하고, 많아지면 GPU 서버용 도구를 검토해요 | 요청이 몰리면 뒤에 온 사람은 앞의 답이 끝날 때까지 기다려요 | 터미널 두 개에서 동시에 질문하고 답이 나오는 순서 보기 |

- **인증**: [Ollama의 로컬 API에는 인증이 없어요](https://docs.ollama.com/api/authentication). 기본값은 내 컴퓨터(`127.0.0.1`)에서만 접속하는 것이라 괜찮지만, `OLLAMA_HOST`로 접속 범위를 넓히면 직접 막아야 해요. LM Studio도 기본으로는 인증하지 않고, 0.4.0부터 [설정에서 토큰을 요구하게](https://lmstudio.ai/docs/developer/core/authentication) 바꿀 수 있어요.
- **동시 요청**: Ollama가 모델 하나로 동시에 처리하는 요청은 [기본값이 1개](https://docs.ollama.com/faq)예요. `OLLAMA_NUM_PARALLEL`로 늘리면 필요한 메모리도 그만큼 늘어요.
- **다루지 않은 것**: 프록시에 로그인을 붙이는 방법과 GPU 서버를 운영하는 방법이에요.

### 장단점 (4, 7, 16쪽)

| 안내를 두는 곳 | 장점 | 단점 |
| --- | --- | --- |
| 질문 앞에 붙이기 | 준비할 것이 없고 어느 도구에서나 돼요 | 질문마다 붙여야 하고 사람마다 내용이 달라지기 쉬워요 |
| Modelfile | 안내와 설정이 파일 하나에 있고, 터미널과 API에서 같은 이름으로 써요 | 고칠 때마다 다시 만들어야 하고 Ollama에서만 써요 |
| 프로그램이 `messages`에 넣기 | 실행 도구를 바꿔도 되고 요청마다 다른 안내를 넣어요 | 요청을 보내는 프로그램을 만들고 관리해야 해요 |

### 선택 기준 (21~23쪽)

- 자주 바뀌지 않는 짧은 안내를 여러 사람이 Ollama로 함께 쓰면 Modelfile에 적어요.
- 주문 상태, 재고, 가격처럼 계속 바뀌는 값은 Modelfile에 적지 않아요. 질문을 받은 프로그램이 데이터베이스에서 조회해 `messages`에 넣어요.
- 터미널이 낯선 동료에게는 LM Studio를, Docker로 개발하는 동료에게는 Docker Model Runner를 먼저 권해요. 파이썬 코드로 이어지는 이 과정에서는 Ollama를 써요.
- 동료도 `shop-guide`를 쓰고 싶어 하면 서버를 공개하지 말고 `Modelfile`을 전달해요. 각자 컴퓨터에서 `ollama create`를 실행하면 같은 모델이 생겨요.

## 실습

### 1. 운영 시간을 모르는 모델에 질문하기 (3쪽)

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M '월요일에 가도 되나요?'
```

수령 창구는 월요일에 쉬니 틀린 답이에요. 앞의 두 줄만 옮겼고 뒤의 세 줄은 생략했어요.

```
물론이죠! 월요일에 가도 되요. 😊
월요일은 보통 한 주의 시작이니까, 새로운 일이나 계획을 하기에 좋아요.
```

### 2. Modelfile 적기 (6쪽)

연습 폴더를 만들고 이동해요.

```bash
mkdir ~/shop-guide
cd ~/shop-guide
```

VS Code로 폴더를 열고 확장자 없이 `Modelfile`이라는 파일을 만들어 아래 내용을 적어요. 여러 줄을 적을 때는 큰따옴표 세 개로 감싸요. 운영 시간은 이 실습에서 쓰려고 단순하게 정했어요.

```
FROM qwen3:4b-instruct-2507-q4_K_M
PARAMETER num_ctx 4096
PARAMETER temperature 0.2
SYSTEM """우리 문구 수령 창구의 안내 도우미예요. 아래 정보로만 두 문장 안에서 답해요.
운영 시간: 화요일부터 일요일, 오전 10시부터 오후 8시까지. 월요일은 쉬어요.
주차: 창구 앞 두 대."""
```

### 3. 모델을 만들고 다시 질문하기 (7~9쪽)

```bash
ollama create shop-guide -f Modelfile
```

마지막 세 줄이에요. `success`가 나오면 모델이 만들어졌어요.

```
creating new layer sha256:0371f06e81ac74cbd27e8f77f7a1237c25dc8241f35893eb915b4553e1294b92
writing manifest
success
```

1번과 같은 질문을 해요.

```bash
ollama run shop-guide '월요일에 가도 되나요?'
```

```
월요일은 쉬어요. 가실 수 없어요.
```

저장된 설정과 안내는 `ollama show`의 `Parameters`와 `System`에서 확인해요.

```bash
ollama show shop-guide
```

```
  Parameters
    temperature       0.2
    top_k             20
    top_p             0.8
    num_ctx           4096
    repeat_penalty    1
    stop              "<|im_start|>"
    stop              "<|im_end|>"

  System
    우리 문구 수령 창구의 안내 도우미예요. 아래 정보로만 두 문장 안에서 답해요.
    운영 시간: 화요일부터 일요일, 오전 10시부터 오후 8시까지. 월요일은 쉬어요.
    ...
```

앞뒤의 `Model`, `Capabilities`, `License`는 생략했어요. 직접 적지 않은 `top_k` 같은 설정은 바탕 모델에 들어 있던 값이에요.

### 4. API로 질문하기 (10~12쪽)

서버가 켜져 있는지 먼저 확인해요. 모델 목록이 한 줄짜리 JSON으로 나오고, 그 안에 `shop-guide:latest`가 있으면 돼요.

```bash
curl -s http://localhost:11434/v1/models
```

같은 폴더에 `ask.json`을 만들어요. 한글이 들어간 JSON을 명령에 직접 적으면 따옴표 때문에 오류가 나기 쉬워서 파일로 만들어요.

```json
{
  "model": "shop-guide",
  "messages": [{"role": "user", "content": "월요일에 가도 되나요?"}]
}
```

`-d @ask.json`은 파일의 내용을 요청 본문으로 보내고, `json.tool`은 받은 JSON을 읽기 좋게 여러 줄로 나눠요.

```bash
curl -s http://localhost:11434/v1/chat/completions -H 'Content-Type: application/json' -d @ask.json | uv run python -m json.tool --no-ensure-ascii
```

```
{
    "id": "chatcmpl-LH65YFG7527WN7G4NTEVKX6YA3",
    "object": "chat.completion",
    "created": 1798902054,
    "model": "shop-guide",
    "system_fingerprint": "fp_ollama",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "월요일은 쉬어요. 가실 수 없어요."
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 100,
        "prompt_tokens_details": {
            "cached_tokens": 99
        },
        "completion_tokens": 15,
        "total_tokens": 115
    }
}
```

터미널에서 질문했을 때와 같은 답이 `content`에 들어 있어요. `id`와 `created`는 요청할 때마다 달라요.

### 5. 도구를 바꿀 때 고칠 두 줄 찾기 (13쪽)

이 코드는 읽기만 해요. 파이썬에서 모델에 요청하는 코드는 [LLM API와 프롬프팅 2강](../139-llm-first-call)에서 직접 만들어요.

```python
from openai import OpenAI

BASE_URL = "http://localhost:11434/v1"  # Ollama
MODEL = "shop-guide"

client = OpenAI(base_url=BASE_URL, api_key="none")
response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "월요일에 가도 되나요?"}],
)
print(response.choices[0].message.content)
```

LM Studio로 바꾸면 `BASE_URL`은 `http://localhost:1234/v1`로, `MODEL`은 LM Studio에서 받은 모델의 이름으로 고쳐요. `openai` 패키지가 `api_key`에 빈 값을 받지 않아서 아무 글자나 적었고, Ollama는 이 값을 확인하지 않아요.

### 6. 쉬는 날 바꾸기 (17, 21쪽)

`Modelfile`에서 운영 시간을 적은 줄을 고치고 저장해요. 먼저 `git init`을 하고 원래 파일을 커밋해 두면 `git diff`로 바뀐 줄을 볼 수 있어요.

```
운영 시간: 수요일부터 월요일, 오전 10시부터 오후 8시까지. 화요일은 쉬어요.
```

모델을 다시 만들지 않고 질문하면 예전 안내대로 답해요.

```bash
ollama run shop-guide '화요일에 가도 되나요?'
```

```
네, 화요일에 가도 되요. 화요일부터 일요일까지 운영해요.
```

다시 만든 다음 같은 질문을 해요.

```bash
ollama create shop-guide -f Modelfile
ollama run shop-guide '화요일에 가도 되나요?'
```

```
화요일은 쉬어요. 가실 수 없어요.
```

바꾸지 않은 주차 안내도 그대로인지 `ollama run shop-guide '주차할 수 있나요?'`로 확인해요. 이어서 `ollama run shop-guide '제 송장 번호가 뭐예요?'`로 안내에 없는 내용을 묻고, 모델이 모른다고 하는지 답을 지어내는지 보세요.

### 7. 만든 모델 지우기 (23쪽)

```bash
ollama rm shop-guide
```

바탕 모델은 지워지지 않고, 다음 과목에서도 계속 써요. 이 모델을 동료와 함께 쓰려면 `Modelfile`을 보내요. `SYSTEM`에 적은 글은 받은 사람이 모두 읽을 수 있으니 비밀번호나 고객 정보는 적지 않아요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama create shop-guide -f Modelfile` | Modelfile로 모델 만들기. 파일을 고칠 때마다 다시 실행해요 |
| `ollama run shop-guide '질문'` | 만든 모델에 질문하기 |
| `ollama show shop-guide` | 저장된 설정과 안내 보기 |
| `ollama rm shop-guide` | 만든 모델 지우기 |
| `curl -s http://localhost:11434/v1/models` | 서버가 켜져 있는지와 쓸 수 있는 모델 이름 확인하기 |
| `curl -s 주소 -H 'Content-Type: application/json' -d @ask.json` | 파일에 적은 JSON을 요청으로 보내기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Failed to connect to localhost port 1234` | 1234번 포트에서 실행 중인 서버가 없어요 | 그 도구의 서버를 켜고 포트 번호를 확인해요 |
| `model 'shop-giude' not found` | `model`에 적은 이름이 틀렸어요 | `/v1/models`에 나온 이름을 복사해요 |
| `(line 1): command must be one of` | Modelfile 첫 줄의 명령어에 오타가 있어요 | 오류에 나온 번호의 줄에서 첫 단어를 고쳐요 |
| `Expecting value: line 1 column 1 (char 0)` | 서버가 꺼져 있어서 `json.tool`이 빈 입력을 받았어요 | Ollama를 켜고 다시 보내요 |
| 안내를 고쳤는데 답이 그대로예요 | Modelfile만 고치고 모델을 다시 만들지 않았어요 | `ollama create`를 다시 실행해요 |
| 운영 시간과 관계없는 답이 나와요 | 바탕 모델에 질문했어요 | 모델 이름을 `shop-guide`로 바꿔요 |

## 강사용

<details>
<summary>출력 다시 받기와 확인한 범위</summary>

```bash
python3 tools/gen_responses.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides local-runtimes-slides.html
node ../tools/export.js slides local-runtimes-slides.pdf
```

- 실습 파일은 `src/`에 있어요. `ask.py`는 openai 패키지 3.76.1로 실행해서 같은 답이 나오는지 확인했어요.
- `gen_responses.py`는 `shop-guide`를 만들고 지우지 않아요. 두 모델이 같은 파일을 쓰는 것은 `/api/show`에 나온 `FROM` 경로가 같은지 비교해서 확인했어요(2026-12-23, Mac). 이 저장소 안에서는 `.python-version` 때문에 `uv run python`이 멈출 수 있으니, 수강생처럼 저장소 밖의 폴더에서 실행해요.
- LM Studio, llama.cpp, MLX LM, Docker Model Runner, vLLM은 실행하지 않았어요. 명령과 주소는 2026-12-23에 [LM Studio](https://lmstudio.ai/docs/developer/openai-compat), [llama.cpp 서버](https://github.com/ggml-org/llama.cpp/tree/master/tools/server), [MLX LM 서버](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md), [Docker Model Runner](https://docs.docker.com/ai/model-runner/api-reference/) 문서에서 옮겼어요. 인증과 동시 요청의 기본값은 2027-01-03에 확인했어요. Windows에서는 실행해 보지 않았어요. 상담원들이 안내를 따로 저장하는 장면과 도구를 권하는 세 사람은 지어낸 예예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요 →](../138-llm-how-it-works)

<!-- /curriculum:nav -->
