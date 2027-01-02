# 로컬 LLM 시작하기 4강 · 실행 도구 고르기

> 운영 시간 같은 안내를 질문마다 붙이는 대신 파일 하나에 적어 `shop-guide`라는 모델로 만들어요. 이 모델에 터미널과 HTTP 요청으로 질문해 보고, LM Studio나 llama.cpp 같은 다른 실행 도구로 바꿀 때 무엇을 고쳐야 하는지 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/183-local-runtimes/local-runtimes-slides.html) · [PDF 받기](https://axroadmap.com/decks/183-local-runtimes/local-runtimes-slides.pdf) | [로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) | [LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요](../138-llm-how-it-works) |

<!-- /curriculum:top -->

> 터미널 출력은 CPU가 4개인 리눅스 서버에서 Ollama 0.40.25로 `qwen3:4b-instruct-2507-q4_K_M`을 실행해서 받았어요. 답은 실행할 때마다 조금 달라요. Ollama가 아닌 도구는 실행하지 않고 공식 문서에서 명령과 주소를 옮겼어요.

## 학습 목표

- Modelfile에 바탕으로 쓸 모델과 설정, 안내를 적고 `ollama create`로 새 모델을 만들어요.
- `/v1/chat/completions`에 질문을 보내고, 받은 JSON에서 답과 답이 끝난 이유를 찾아요.
- 실행 도구를 바꿀 때 코드에서 무엇을 고치고, 어떤 기능을 다시 시험해야 하는지 설명해요.
- 쓰는 사람과 이미 쓰고 있는 도구를 보고 알맞은 실행 도구를 권해요.
- 안내를 고쳤는데도 답이 그대로인 이유를 찾고, 안내에 없는 내용을 물었을 때 모델이 답을 지어내는지 확인해요.

## 시작하기 전에

- [1강](../180-why-local-llm)에서 설치한 Ollama와 `qwen3:4b-instruct-2507-q4_K_M`을 써요. 한 번에 볼 글의 길이를 정하는 `num_ctx`는 [3강](../182-model-size)에서 배웠어요.
- `curl`로 요청을 보내는 법은 [Docker와 데이터베이스 3강](../31-nginx-basics), JSON을 읽는 법은 [자바스크립트 7강](../72-js-json), `uv run`은 [터미널과 Git 10강](../09-python-uv)에서 배웠어요.
- Windows에서는 Git Bash에서 같은 명령을 입력해요. 실습에는 Ollama만 있으면 돼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 들어가기 | 3~5 | 쉬는 날을 모르는 모델의 답, 질문마다 안내를 붙이는 불편, 이번에 만들 구조 |
| 2 · 쇼핑몰용 모델 만들기 | 6~9 | Modelfile 적기, 모델 만들기, 같은 질문 다시 하기, 저장된 안내 보기 |
| 3 · API로 질문하기 | 10~13 | 질문을 JSON으로 적기, `curl`로 보내기, 답 찾기, 도구를 바꿀 때 고칠 값 두 개 |
| 4 · 도구 비교 | 14~16 | 도구 여섯 가지의 쓰임, 도구마다 다른 주소, 도구를 바꾼 뒤 시험할 것 |
| 5 · 오류와 틀린 답 | 17~20 | 파일만 고치고 모델을 다시 만들지 않았을 때, 꺼진 서버, 오타, 안내에 없는 질문 |
| 6 · 업무에 적용하기 | 21~23 | 쉬는 날이 바뀌었을 때, 세 사람에게 도구 권하기, 동료와 함께 쓰기 |
| 정리 | 24~26 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 사람마다 따로 붙이던 운영 안내 (3~4쪽)

문구 쇼핑몰 "우리 문구"의 고객이 주문한 상품을 찾으러 월요일에 가도 되냐고 물었어요. 상담원이 이 질문을 로컬 모델에 그대로 넣었더니 "물론이죠! 월요일에 가도 되요."라는 답이 나왔어요. 그런데 수령 창구는 월요일에 쉬어요. 모델은 우리 쇼핑몰의 운영 시간을 모르면서 그럴듯한 답을 만들었어요.

그래서 상담원들은 운영 안내를 메모장에 저장해 두고 질문 앞에 붙이기 시작했어요. 답은 맞았지만, 쉬는 날이 바뀔 때마다 모든 상담원이 각자의 메모를 고쳐야 했어요. 한 명이 빠뜨리면 그 사람만 고객에게 틀린 답을 보내요. 쓰는 프로그램도 저마다 달라서, 터미널 명령 하나를 만들어 나눠 주는 것으로는 해결되지 않았어요.

### 배우는 내용 (5쪽)

Modelfile은 어떤 모델을 바탕으로 쓸지, 어떤 설정으로 실행할지, 질문보다 먼저 읽을 글은 무엇인지 적는 파일이에요. 이 파일로 우리 쇼핑몰용 모델 `shop-guide`를 만들어요. 그런 다음 터미널에서 질문하고, 다른 프로그램이 요청을 보낼 때 쓰는 API로도 질문해요.

```mermaid
flowchart TB
    M["Modelfile<br/>모델, 설정, 안내"] -->|"ollama create"| G["shop-guide"]:::hot
    R["터미널<br/>ollama run"] --> S["Ollama 서버<br/>localhost:11434"]
    C["curl, 파이썬<br/>/v1/chat/completions"] --> S
    S --> G
```

Ollama의 `/v1/chat/completions`는 OpenAI가 만든 Chat Completions API와 요청 형식이 같아요. LM Studio나 llama.cpp 같은 도구도 이 형식을 지원해서, 도구를 바꿔도 질문을 보내는 코드는 거의 고치지 않아요.

### 필요한 이유 (4, 8, 17쪽)

같은 질문을 세 가지 방법으로 했어요.

| 질문한 방법 | "월요일에 가도 되나요?"의 답 | 쉬는 날이 바뀌면 |
| --- | --- | --- |
| 모델에 질문만 보내기 | 물론이죠! 월요일에 가도 되요. 😊 | 쉬는 날을 몰라서 계속 틀려요 |
| 질문 앞에 안내 붙이기 | 월요일은 수령 창구가 쉬므로 가도 안 됩니다. | 상담원마다 저장해 둔 안내를 모두 고쳐요 |
| 안내를 넣어 만든 `shop-guide` | 월요일은 쉬어요. 가실 수 없어요. | Modelfile만 고치고 모델을 다시 만들어요 |

API로 질문하면서 컨텍스트 길이를 바꿀 때도 Modelfile을 써요. OpenAI 형식의 요청에는 이 길이를 정하는 항목이 없어요. 그래서 [Ollama 문서](https://docs.ollama.com/openai)는 `num_ctx`를 Modelfile에 적어 새 모델을 만들라고 안내해요.

### Modelfile로 모델 만들기 (6~9쪽)

| 명령어 | 적는 것 | 이번에 적은 값 |
| --- | --- | --- |
| `FROM` | 바탕이 될 모델 | `qwen3:4b-instruct-2507-q4_K_M` |
| `PARAMETER` | 실행할 때 쓸 설정 | `num_ctx 4096`, `temperature 0.2` |
| `SYSTEM` | 모델이 질문보다 먼저 읽을 글 | 운영 시간, 쉬는 날, 주차, 답하는 방식 |

`temperature`는 답에 쓸 낱말을 얼마나 다양하게 고를지 정하는 값이에요. 낮출수록 같은 질문에 비슷한 답이 나와요. 운영 안내는 물을 때마다 크게 달라지면 곤란해서 0.2로 낮췄어요. 낱말을 고르는 원리는 [다음 강의](../138-llm-how-it-works)에서 다뤄요.

`ollama create`를 실행해도 모델을 다시 학습시키지는 않아요. 바탕 모델의 파일을 그대로 쓰고, 안내와 설정만 새로 저장해요. `ollama ls`에는 `shop-guide`와 바탕 모델이 둘 다 2.5GB로 나오지만, 같은 파일을 함께 쓰기 때문에 디스크 사용량은 거의 늘지 않아요.

### API로 질문하기 (10~13쪽)

요청에는 모델 이름과 `messages`를 넣어요. `messages`는 대화를 순서대로 적는 배열이에요. 메시지마다 누가 한 말인지를 `role`에, 말한 내용을 `content`에 적어요. 답으로 받은 JSON에서는 세 곳을 확인해요.

| 위치 | 이번에 받은 값 | 뜻 |
| --- | --- | --- |
| `choices[0].message.content` | 월요일은 쉬어요. 가실 수 없어요. | 고객에게 보여 줄 답이에요 |
| `choices[0].finish_reason` | `stop` | 답을 끝까지 만들었다는 뜻이에요. `length`이면 길이 제한에 걸려 중간에 잘렸어요 |
| `usage` | 읽은 토큰 100개, 만든 토큰 15개 | 질문은 짧지만 `SYSTEM`에 적은 안내까지 읽어서 100개가 됐어요 |

실행 도구를 바꿀 때는 코드에서 API 주소와 모델 이름만 고쳐요. 질문을 넣는 부분과 답을 꺼내는 부분은 그대로 둬요.

### 실행 도구 비교하기 (14~16쪽)

| 도구 | 알맞은 상황 | 참고할 점 |
| --- | --- | --- |
| [Ollama](https://docs.ollama.com/) | 명령과 코드로 바로 쓸 때 | 이 과정에서 계속 쓰는 도구예요 |
| [LM Studio](https://lmstudio.ai/docs/app) | 화면에서 모델을 고르고 대화할 때 | GGUF 형식과 Apple의 MLX 형식을 모두 실행해요 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | 실행 설정을 세밀하게 바꾸거나 내 프로그램에 넣을 때 | 2강에서 본 GGUF 형식을 만든 프로젝트예요 |
| [MLX LM](https://github.com/ml-explore/mlx-lm) | Apple Silicon Mac에서 파이썬으로 쓸 때 | Mac을 쓰지 않으면 건너뛰어도 돼요 |
| [Docker Model Runner](https://docs.docker.com/ai/model-runner/) | 이미 Docker로 개발하고 있을 때 | API에 인증이 없어요 |
| [vLLM](https://docs.vllm.ai/en/latest/) | 여러 사람이 쓰는 GPU 서버를 만들 때 | [로컬 LLM 서빙](https://axroadmap.com/ax/local/) 자료에서 다뤄요 |

서버를 켜는 방법과 주소도 도구마다 달라요. 아래 주소는 기본값이고, 포트는 설정에서 바꿀 수 있어요.

| 도구 | 서버 켜기 | 기본 주소 |
| --- | --- | --- |
| Ollama | 1강에서 설치하고 켜 뒀어요 | `http://localhost:11434/v1` |
| LM Studio | `lms server start` | `http://localhost:1234/v1` |
| llama.cpp | `llama-server -hf 저장소이름` | `http://localhost:8080/v1` |
| MLX LM | `mlx_lm.server --model 모델이름` | `http://localhost:8080/v1` |
| Docker Model Runner | Docker Desktop 설정에서 켜고 TCP 접속도 허용하기 | `http://localhost:12434/engines/v1` |

요청 형식은 같아도 Modelfile은 Ollama에서만 써요. 다른 도구에서는 `messages`의 첫 메시지에 안내를 적고 `role`을 `system`으로 정해서 보내요. 정해진 형식으로 답을 받는 기능([구조화 출력](../142-structured-output))과 모델이 함수를 골라 쓰게 하는 기능([도구 호출](../153-tool-calling))은 도구마다 지원하는 범위가 달라요. 이 기능을 쓰고 있었다면 도구를 바꾼 뒤에 다시 시험해요.

### 고친 안내와 안내에 없는 질문 (17, 20쪽)

Modelfile에서 쉬는 날을 화요일로 고치고 바로 "화요일에 가도 되나요?"라고 물었더니 "네, 화요일에 가도 되요."라고 답했어요. `shop-guide`에는 `ollama create`를 실행했을 때의 안내가 저장돼 있어서, 파일만 고치면 답이 바뀌지 않아요. 안내를 고쳤으면 모델을 다시 만들고, 바뀐 내용을 질문해서 새 안내대로 답하는지 확인해요.

안내에 없는 내용을 물으면 모델이 답을 지어낼 수 있어요. 송장 번호를 물었더니 `shop-guide`는 "송장 번호는 창구에서 확인해드릴 수 있어요."라고 답했어요. 안내에는 송장 번호 이야기가 없어요. 실제로는 상품을 출고할 때 보내는 문자에 적혀 있으니, 이 답을 믿은 고객은 창구까지 헛걸음하게 돼요. `SYSTEM`에 "아래 정보로만 두 문장 안에서 답해요"라고 적었는데도 안내에 없는 말을 넣어 네 문장으로 답했어요. 모델은 글로 적은 규칙을 따르지 않을 때가 있어요. 고객에게 보여 주기 전에 안내에 있는 내용과 없는 내용을 모두 질문하고 답을 읽어 봐요.

### 실무에서 쓰는 방식 (21, 23쪽)

| 연습에서 한 것 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 내 컴퓨터에서만 접속하기 | 서버를 함께 쓸 때는 Nginx 같은 프록시를 앞에 두고 로그인이나 토큰을 확인해요 | 주소를 아는 사람이면 누구나 모델을 쓰고 지울 수도 있어요 | 실습 4번의 `curl` 명령에 비밀번호나 키가 들어 있는지 찾기 |
| 코드에 주소와 모델 이름 적기 | 주소와 모델 이름을 환경 변수에서 읽어요 | 서버를 옮길 때마다 코드를 고쳐서 다시 배포해야 해요 | 실습 5번의 코드에서 환경 변수로 옮길 두 줄 찾기 |
| 내 폴더에 `Modelfile` 두기 | Git 저장소에 올리고, 안내를 바꿀 때마다 동료가 검토해요 | 틀린 안내로 바뀌었을 때 예전 내용으로 되돌리기 어려워요 | 실습 6번에서 `git diff`로 바뀐 줄 보기 |
| 혼자 질문을 하나씩 보내기 | 동시에 쓰는 사람이 많으면 vLLM 같은 GPU 서버용 도구를 검토해요 | 뒤에 질문한 사람은 앞사람의 답이 끝날 때까지 기다려요 | 터미널 두 개에서 동시에 질문하고 답이 나오는 순서 보기 |

- [Ollama의 로컬 API에는 인증이 없어요](https://docs.ollama.com/api/authentication). 따로 설정하지 않으면 내 컴퓨터(`127.0.0.1`)에서만 접속되니 괜찮지만, `OLLAMA_HOST`를 바꿔 다른 컴퓨터의 접속을 허용하면 인증을 직접 붙여야 해요. LM Studio도 기본 설정에서는 인증을 하지 않아요. 0.4.0 버전부터는 [토큰이 있는 요청만 받도록 설정](https://lmstudio.ai/docs/developer/core/authentication)할 수 있어요.
- Ollama는 모델 하나로 요청을 [한 번에 하나씩](https://docs.ollama.com/faq) 처리하는 것이 기본이에요. `OLLAMA_NUM_PARALLEL`로 동시에 처리할 수를 늘리면 컨텍스트 메모리도 그만큼 늘어요.
- 프록시에 로그인을 붙이는 방법과 GPU 서버를 운영하는 방법은 이 강의에서 다루지 않아요.

### 장단점 (4, 7, 16쪽)

| 안내를 두는 곳 | 장점 | 단점 |
| --- | --- | --- |
| 질문 앞에 붙이기 | 따로 준비하지 않아도 어느 도구에서나 바로 써요 | 사람마다 저장해 둔 안내가 달라지기 쉬워요 |
| Modelfile | 안내를 한 번 적어 두면 터미널과 API에서 모두 같은 안내로 답해요 | Ollama에서만 쓰고, 고칠 때마다 모델을 다시 만들어요 |
| 프로그램이 `messages`에 넣기 | 실행 도구를 바꿔도 그대로 쓰고, 요청마다 안내를 다르게 넣어요 | 요청을 보내는 프로그램을 만들고 관리해야 해요 |

### 선택 기준 (21~23쪽)

- 여러 사람이 Ollama를 쓰고, 안내가 짧고 자주 바뀌지 않으면 Modelfile에 적어요.
- 주문 상태, 재고, 가격처럼 계속 바뀌는 값은 Modelfile에 적지 마세요. 고객이 질문할 때마다 프로그램이 데이터베이스에서 조회해 `messages`에 넣어야 해요.
- 터미널이 낯선 동료에게는 LM Studio를, Docker로 개발하는 동료에게는 Docker Model Runner를 권해요. 이 과정에서는 다음 과목부터 파이썬 코드로 모델을 쓰기 때문에 Ollama를 계속 써요.
- 동료도 `shop-guide`를 쓰고 싶어 하면 서버를 공개하지 말고 `Modelfile`을 전달해요. 각자 컴퓨터에서 `ollama create`를 실행하면 같은 모델이 생겨요.

## 실습

### 1. 운영 시간을 모르는 모델에 질문하기 (3쪽)

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M '월요일에 가도 되나요?'
```

수령 창구는 월요일에 쉬니 틀린 답이에요. 다섯 줄 가운데 앞의 두 줄만 옮겼어요.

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

VS Code로 폴더를 열고 확장자 없이 `Modelfile`이라는 파일을 만들어 아래 내용을 적어요. `SYSTEM`의 글은 여러 줄이라서 큰따옴표 세 개로 감싸요. 운영 시간은 실습용으로 단순하게 정했어요.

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

출력의 마지막 세 줄이에요. `success`가 나오면 모델이 만들어졌어요.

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

앞뒤의 `Model`, `Capabilities`, `License`는 생략했어요. `top_k`처럼 우리가 적지 않은 설정은 바탕 모델에 원래 들어 있었어요.

### 4. API로 질문하기 (10~12쪽)

서버가 켜져 있는지 먼저 확인해요. 한 줄짜리 JSON으로 모델 목록이 나오고, 그 안에 `shop-guide:latest`가 있으면 준비가 끝났어요.

```bash
curl -s http://localhost:11434/v1/models
```

같은 폴더에 `ask.json`을 만들어요. JSON을 명령에 직접 적으면 셸마다 따옴표를 다르게 처리해서 오류가 나기 쉬워요. 그래서 파일에 적어요.

```json
{
  "model": "shop-guide",
  "messages": [{"role": "user", "content": "월요일에 가도 되나요?"}]
}
```

`-d @ask.json`을 붙이면 파일의 내용을 요청 본문으로 보내요. 받은 JSON은 한 줄이라 읽기 어려워서, 뒤에 `json.tool`을 이어 여러 줄로 나눠요.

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

이 코드는 실행하지 않고 읽기만 해요. 파이썬으로 모델에 요청하는 코드는 [LLM API와 프롬프팅 2강](../139-llm-first-call)에서 직접 만들어요.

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

LM Studio로 바꾸면 `BASE_URL`은 `http://localhost:1234/v1`로, `MODEL`은 LM Studio에서 받은 모델의 이름으로 고쳐요. Ollama는 `api_key`를 확인하지 않지만, 비워 두면 `openai` 패키지에서 오류가 나서 아무 글자나 적었어요.

### 6. 쉬는 날 바꾸기 (17, 21쪽)

`git init`을 하고 지금의 `Modelfile`을 커밋해 둬요. 그러면 고친 뒤에 `git diff`로 바뀐 줄을 볼 수 있어요. 이제 운영 시간을 적은 줄을 아래처럼 고치고 저장해요.

```
운영 시간: 수요일부터 월요일, 오전 10시부터 오후 8시까지. 화요일은 쉬어요.
```

모델을 다시 만들지 않고 질문하면 아직 예전 안내대로 답해요.

```bash
ollama run shop-guide '화요일에 가도 되나요?'
```

```
네, 화요일에 가도 되요. 화요일부터 일요일까지 운영해요.
```

이제 모델을 다시 만들고 같은 질문을 해요.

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

바탕 모델은 지워지지 않아요. 다음 과목에서도 쓰니 남겨 두세요. `shop-guide`를 동료와 함께 쓰려면 `Modelfile`을 보내요. 받은 사람은 `SYSTEM`에 적은 글을 모두 읽을 수 있으니 비밀번호나 고객 정보는 적지 마세요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama create shop-guide -f Modelfile` | Modelfile로 모델 만들기. 파일을 고칠 때마다 다시 실행해요 |
| `ollama run shop-guide '질문'` | 만든 모델에 질문하기 |
| `ollama show shop-guide` | 모델에 저장된 설정과 안내 보기 |
| `ollama rm shop-guide` | 만든 모델 지우기 |
| `curl -s http://localhost:11434/v1/models` | 서버가 켜져 있는지와 쓸 수 있는 모델 이름 확인하기 |
| `curl -s 주소 -H 'Content-Type: application/json' -d @ask.json` | 파일에 적은 JSON을 요청으로 보내기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Failed to connect to localhost port 1234` | 1234번 포트에서 실행 중인 서버가 없어요 | 그 도구의 서버를 켜고 포트 번호를 확인해요 |
| `model 'shop-giude' not found` | `model`에 적은 이름의 모델이 없어요 | `/v1/models`에 나온 이름을 복사해요 |
| `(line 1): command must be one of` | Modelfile 첫 줄의 명령어에 오타가 있어요 | 오류에 나온 번호의 줄에서 첫 단어를 고쳐요 |
| `Expecting value: line 1 column 1 (char 0)` | 서버가 꺼져 있어서 `json.tool`이 빈 입력을 받았어요 | Ollama를 켜고 다시 보내요 |
| 안내를 고쳤는데 답이 그대로예요 | 파일만 고치고 모델을 다시 만들지 않았어요 | `ollama create`를 다시 실행해요 |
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
- LM Studio, llama.cpp, MLX LM, Docker Model Runner, vLLM은 실행하지 않았어요. 출력은 2027-01-02에 받았고, 다른 도구의 명령과 주소는 2026-12-23에 [LM Studio](https://lmstudio.ai/docs/developer/openai-compat), [llama.cpp 서버](https://github.com/ggml-org/llama.cpp/tree/master/tools/server), [MLX LM 서버](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md), [Docker Model Runner](https://docs.docker.com/ai/model-runner/api-reference/) 문서에서 옮겼어요. 인증과 동시 요청의 기본값은 2027-01-03에 확인했어요. Windows에서는 실행해 보지 않았어요. 상담원들이 안내를 따로 저장하는 장면과 도구를 권하는 세 사람은 지어낸 예예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 3강 · 내 컴퓨터에 맞는 크기](../182-model-size) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요 →](../138-llm-how-it-works)

<!-- /curriculum:nav -->
