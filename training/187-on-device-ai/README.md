# 로컬 모델 골라 쓰기 4강 · 온디바이스 AI

> 고객의 브라우저에 쓸 수 있는 모델이 있으면 그 모델이 답하고, 없으면 우리 서버가 대신 답하는 문의 분류 페이지를 실행해요. 어디로 보내고 어디서 답했는지도 화면에 알려요. 아이폰과 안드로이드 앱에서 쓰는 코드는 실행하지 않고 읽기만 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/187-on-device-ai/on-device-ai-slides.html) · [PDF 받기](https://axroadmap.com/decks/187-on-device-ai/on-device-ai-slides.pdf) | [로컬 모델 골라 쓰기 3강 · 모델 비교하고 고르기](../186-compare-models) | [RAG 1강 · 왜 RAG인가](../145-why-rag) |

<!-- /curriculum:top -->

## 학습 목표

- 기기에 이미 들어 있는 모델과 앱에 넣어 배포하는 모델의 차이를 설명해요.
- `LanguageModel.availability()`에 사용할 언어를 넘겨서, 지금 쓸 수 있는 모델인지 확인해요.
- 모델을 쓸 수 없을 때 서버로 보낼지 기능을 숨길지 정하고, 서버로 보내는 코드를 실행해요.
- 문의를 보내기 전에 갈 곳을 알리고, 답을 받은 뒤에는 답한 곳을 화면에 적어요.
- 한국어 지원, 첫 다운로드, 운영체제 업데이트 때문에 생기는 문제를 찾아요.

## 시작하기 전에

- 브라우저 코드에서는 [자바스크립트 12강](../78-js-async)의 `fetch()`와 `await`를, 서버 코드에서는 [FastAPI 5강](../133-fastapi-body)의 POST 요청과 [6강](../134-fastapi-errors)의 `HTTPException`을 써요. 답의 형식은 [LLM API와 프롬프팅 5강](../142-structured-output)처럼 `format`에 스키마를 넘겨서 정해요.
- Ollama가 실행 중이고 `qwen3:4b-instruct-2507-q4_K_M`이 있어야 해요. 새로 받을 모델은 없어요.
- 터미널 출력과 화면은 2026년 12월 23일에 Mac(M1 Max)에서 Ollama 0.40.25, Chromium 160, Firefox 162로 받았어요. 내장 모델이 답하는 화면은 진짜 모델 대신 `src/fake-model.js`의 가짜 모델로 받았고, 그런 화면에는 "가짜 모델"이라고 적었어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 기기 안에서 답하는 모델 | 3~5 | 답한 곳이 다른 두 화면, 내장 모델과 앱에 넣는 모델, 페이지가 답할 곳을 고르는 순서 |
| 2 · 내장 모델 확인하기 | 6~9 | 기능이 있는지 확인하기, `availability()`의 네 값, 언어 조건, `create()`와 `prompt()` |
| 3 · 서버로 넘기기 | 10~14 | `server.py`, 서버 실행, 답할 곳 정하기, `response.ok`, 화면 안내 |
| 4 · 기기마다 쓰는 도구 | 15~18 | 도구 여섯 개, Swift와 Kotlin 코드 읽기, 내장 모델과 앱에 넣은 모델의 차이 |
| 5 · 오류와 주의할 점 | 19~23 | 한국어 지원, 첫 다운로드, 모델 업데이트, 503, `Failed to fetch` |
| 6 · 대비책 정하기 | 24~26 | 문의 분류, 일기 요약, 창고 태블릿 |
| 정리 | 27~29 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 브라우저 안의 모델로 문의를 나누려던 페이지 (3, 6쪽)

생활용품 쇼핑몰의 문의 페이지에 배송, 교환, 결제, 기타를 자동으로 고르는 기능을 넣으려고 해요. 모든 문의를 서버의 모델로 보내면 문의가 늘 때마다 서버도 늘려야 해요. 그래서 팀은 Chrome에 들어 있는 모델을 바로 호출하기로 했어요.

그런데 고객이 쓸 만한 브라우저로 열어 보니 이대로는 배포할 수 없었어요. Firefox 162에는 `LanguageModel`이라는 기능이 없어서 `ReferenceError: LanguageModel is not defined`가 나고 분류가 멈춰요. 기능이 있는 Chromium 160에서도 한국어로 쓸 수 있는지 확인하면 `unavailable`이 나와요. 고객이 어떤 기기로 들어올지 정할 수 없으니, 모델이 없는 경우까지 준비해야 해요.

### 배우는 내용 (5쪽)

온디바이스 AI는 고객의 휴대폰, 컴퓨터, 브라우저 안에서 모델을 실행하는 방식이에요. 실습에서는 쓸 수 있는 모델이 있는지 먼저 확인하고, 없으면 우리 서버로 문의를 보내는 페이지를 실행해요. 모델을 쓸 수 없을 때 대신 하는 일을 대비책(fallback)이라고 해요.

```mermaid
flowchart LR
    P["페이지에서<br/>모델 확인"]:::hot -->|"available"| D["기기 안의<br/>모델"] --> A["답과 답한 곳<br/>보여 주기"]
    P -->|"그 밖의 값"| S["우리 서버<br/>server.py"] --> A
```

### 필요한 이유 (6, 14쪽)

기기 안에서 답하면 문의 글이 서버로 가지 않고, 모델을 받은 뒤에는 인터넷이 끊겨도 쓸 수 있어요. 다만 모델이 없는 기기가 많아서, 확인하지 않고 호출하면 그 기기에서는 기능이 멈춰요. 아래는 세 브라우저에서 확인한 결과예요.

| 브라우저 | 내장 모델 기능이 있는지 | 확인하지 않고 호출하면 | 먼저 확인하면 |
| --- | --- | --- | --- |
| Firefox 162 | 없어요 | 오류가 나고 멈춰요 | 서버가 답해요 |
| Safari 엔진(WebKit 27.2) | 없어요 | 오류가 나고 멈춰요 | 서버가 답해요 |
| Chromium 160, 한국어 | 있어요 | 기능은 있어도 한국어로는 쓸 수 없어요 | 서버가 답해요 |

지금은 세 브라우저 모두 서버가 답해요. 나중에 Chrome이 한국어를 지원해서 `available`을 반환하면, 코드를 고치지 않아도 기기 안의 모델이 답해요.

### 내장 모델과 앱에 넣는 모델 (4, 15~18쪽)

운영체제나 브라우저에 이미 들어 있는 모델을 내장 모델이라고 해요. 앱에 모델 파일을 넣지 않아도 되지만, 어떤 모델을 쓸지는 Apple이나 Google이 정해요. 모델 파일을 앱에 넣거나, 앱을 처음 실행할 때 내려받게 하는 방법도 있어요. 이때는 [3강](../186-compare-models)처럼 직접 비교해서 고른 모델을 쓸 수 있지만, 파일 크기와 라이선스, 업데이트를 우리가 관리해야 해요.

| 도구 | 실행되는 곳 | 모델 | 알아 둘 점 |
| --- | --- | --- | --- |
| [Apple Foundation Models](https://developer.apple.com/documentation/foundationmodels/systemlanguagemodel) | iOS, macOS 26 이상 | 내장 모델 | 사용자가 Apple Intelligence를 켜야 해요 |
| [ML Kit GenAI](https://developers.google.com/ml-kit/genai) | Gemini Nano를 지원하는 Android | 내장 모델 | 보기에서 고르는 [Decisions API](https://developers.google.com/ml-kit/genai/decision/android)는 아직 시험 단계(알파)예요 |
| [Chrome Prompt API](https://developer.chrome.com/docs/ai/prompt-api) | 데스크톱 Chrome 148 이상 | 내장 모델 | 지원하는 언어에 한국어가 없어요 |
| [LiteRT-LM](https://developers.google.com/edge/litert-lm/overview) | Android, iOS, 웹, 데스크톱 | 직접 고른 모델 | 모델 파일을 앱과 함께 배포해요 |
| [WebLLM](https://github.com/mlc-ai/web-llm) | WebGPU를 지원하는 브라우저 | 직접 고른 모델 | 처음 방문할 때 모델을 내려받아요 |
| [Transformers.js](https://github.com/huggingface/transformers.js) | 브라우저 | 직접 고른 모델 | 처음 방문할 때 모델을 내려받아요 |

WebGPU는 웹 페이지에서 그래픽 카드를 쓰게 해 주는 브라우저 기능이에요. 표는 2026년 12월 23일에 공식 문서를 보고 정리했어요. 지원 범위는 자주 바뀌니 도입하기 전에 다시 확인해요.

### 쓸 수 있는 모델인지 확인하기 (6~9, 19쪽)

Chrome의 내장 모델은 `LanguageModel`이라는 이름으로 사용해요. 이 기능이 없는 브라우저도 있으니 `"LanguageModel" in window`가 `true`인지부터 확인하고, `true`이면 `availability()`로 모델의 상태를 확인해요.

| 반환값 | 뜻 | 페이지가 할 일 |
| --- | --- | --- |
| `available` | 지금 바로 쓸 수 있어요 | 기기 안의 모델로 답해요 |
| `downloadable` | 모델을 먼저 내려받아야 해요 | 받기 버튼을 보여 주고, 그동안 서버가 답해요 |
| `downloading` | 모델을 내려받고 있어요 | 다 받을 때까지 서버가 답해요 |
| `unavailable` | 기기나 요청한 조건을 지원하지 않아요 | 서버가 답해요 |

`availability()`에는 사용할 언어도 넘겨요. 같은 Chromium 160에서 언어를 적지 않으면 `downloadable`, 한국어를 적으면 `unavailable`이 나왔어요. 언어를 빠뜨리고 확인하면 한국어에는 쓸 수 없는 모델을 고객이 내려받게 돼요. [Chrome 문서](https://developer.chrome.com/docs/ai/prompt-api)에서도 확인할 때와 모델을 쓸 때 같은 옵션을 넘기라고 해요. 그래서 `app.js`에서는 `OPTIONS` 하나를 두 곳에서 함께 써요.

### 서버로 보내고 화면에 알리기 (10~14쪽)

`pickPlace()`는 `available`일 때만 기기를 고르고 나머지는 모두 서버로 보내요. 반대로 "`unavailable`이 아니면 기기"라고 쓰면, 아직 모델을 받지 않은 `downloadable`에서도 문의를 기기로 보내서 바로 답을 받지 못해요. 쓸 수 있는 값 하나만 적어 두면 나중에 새로운 상태가 생겨도 서버가 답해요.

화면에는 두 번 알려요. 분류하기를 누르기 전에는 문의가 어디로 갈지 적어서, 고객이 전화번호를 지우거나 보내지 않기로 정할 수 있게 해요. 답을 받은 뒤에는 실제로 답한 곳을 적어요. 기기와 서버에서 쓰는 모델이 서로 달라서, 답이 이상하다는 연락을 받으면 어느 모델이 답했는지부터 알아야 해요.

### 업데이트된 뒤에 달라지는 답 (21쪽)

내장 모델은 우리가 앱을 고치지 않아도 바뀌어요. Apple의 모델은 운영체제를 업데이트할 때 바뀌는데, 지금까지 나온 세 가지가 운영체제 26.0~26.3, 26.4, 27.0에 하나씩 들어 있어요. Chrome은 시작할 때 새 모델이 나왔는지 확인해서 내려받아요. 그래서 고객의 모델이 바뀐 날부터 같은 문의에도 답이 달라질 수 있어요. 새 버전이 나오면 [LLM API와 프롬프팅 6강](../143-prompt-eval-injection)의 평가셋을 다시 실행해서 맞힌 수를 비교해요.

### 실무에서 쓰는 방식 (21~22쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 내 컴퓨터 한 대에서 확인하기 | 고객이 많이 쓰는 기기에서 속도, 메모리, 맞힌 수를 재요 | 오래된 휴대폰에서 답이 늦게 나오는 것을 출시한 뒤에야 알아요 | 다른 컴퓨터의 Chrome에서 실습 5번의 값 비교하기 |
| 답한 곳을 화면에만 적기 | 답한 곳과 브라우저, 운영체제 버전을 서버에도 기록해요 | 업데이트한 고객에게서만 틀린 답이 늘어도 원인을 찾지 못해요 | `navigator.userAgent`를 콘솔에서 확인하기 |
| `/classify`에 횟수 제한 없이 요청받기 | 한 번에 보낼 수 있는 글의 길이와 고객마다 보낼 수 있는 횟수를 제한해요 | 주소를 알아낸 사람이 우리 서버의 모델을 계속 써요 | [LLM API와 프롬프팅 7강](../232-llm-call-failures)의 하루 한도 |
| "Ollama 서버가 꺼져 있어요"를 화면에 그대로 보여 주기 | 화면에는 잠시 뒤 다시 눌러 달라고 적고, 원인은 서버 기록에 남겨요 | 고객은 무엇을 해야 할지 모르고, 내부 도구의 이름까지 보게 돼요 | `server.py`의 `detail`을 안내 문장으로 바꾸기 |

- 같은 모델도 기기마다 속도가 달라요. [LiteRT-LM 문서](https://developers.google.com/edge/litert-lm/overview)에서 Gemma4-E2B를 CPU로 실행한 값을 보면, 1초에 Samsung S26 Ultra는 47토큰, iPhone 17 Pro는 25토큰, 소형 컴퓨터인 Raspberry Pi 5는 8토큰을 만들어요.
- [Chrome 문서](https://developer.chrome.com/docs/ai/understand-built-in-model-management)에 따르면 새 모델을 다 받은 Chrome은 쓰던 모델을 바로 바꾸고, 그 순간에 실행 중이던 요청은 실패할 수 있어요. 자바스크립트로는 모델 버전을 알 수 없으니, 답한 날짜와 브라우저 버전을 대신 기록해요.
- [Apple 문서](https://developer.apple.com/documentation/foundationmodels/updating-prompts-for-new-model-versions)에서는 이전 모델의 답을 기록해 두고 새 모델의 답과 비교하라고 안내해요. 새 모델에서만 답이 나빠졌다면 운영체제 버전마다 다른 프롬프트를 쓸 수 있어요.
- 앱에 넣은 모델은 파일에도 버전을 붙이고 일부 기기부터 바꿔요. 새 모델이 더 많이 틀리면 이전 파일로 되돌려요. 배포 순서는 [LLM 운영 5강](../174-versioning-deploy)과 같아요.

### 장단점 (18쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 내장 모델 | 글이 서버로 가지 않고, 앱에 큰 파일을 넣지 않아도 돼요 | 쓸 수 없는 기기가 많고, 모델이 언제 바뀔지 우리가 정하지 못해요 |
| 앱에 넣은 모델 | 평가셋으로 고른 모델을 그대로 쓰고, 바꾸는 날도 우리가 정해요 | 내려받는 파일이 크고, 메모리가 모자란 기기에서는 실행되지 않아요 |
| 서버의 모델 | 고객의 기기와 상관없이 같은 모델이 답해요 | 글을 서버로 보내야 하고, 인터넷이 끊기면 쓸 수 없어요 |

### 선택 기준 (24~26쪽)

- **문의 분류**: 서버를 대비책으로 둬요. 문의는 원래 상담원에게 보내는 글이라 서버로 보내도 괜찮아요. 다만 보내기 전에 화면에서 알려 줘요.
- **일기 요약**: 일기를 밖으로 보내지 않겠다고 약속한 앱이라면 서버로 넘기지 않아요. 모델이 없는 기기에서는 요약 버튼을 숨겨요.
- **인터넷이 자주 끊기는 창고의 태블릿**: 서버에 연결하지 못할 때가 많으니 고른 모델을 앱에 넣어요. 회사가 같은 제품을 사서 나눠 주면 한 대에서 시험한 결과를 나머지에도 쓸 수 있어요.
- 모든 고객이 같은 모델의 답을 받아야 하거나 작은 모델로는 정확도가 부족하면 온디바이스 대신 서버의 모델만 써요.

## 실습

### 1. 프로젝트 만들기

```bash
mkdir -p ~/practice && cd ~/practice
uv init --no-package on-device
cd on-device
uv add "fastapi[standard]" ollama
mkdir static
```

[server.py](./src/server.py)는 `on-device` 폴더에, [index.html](./src/static/index.html)과 [app.js](./src/static/app.js)는 `static` 폴더에 넣어요.

```
on-device/
├── server.py
└── static/
    ├── index.html
    └── app.js
```

### 2. 대비책 서버 실행하기 (10~11쪽)

```bash
uv run fastapi dev server.py
```

여러 줄 가운데 아래 두 줄이 보이면 서버가 실행된 거예요.

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

이 터미널은 그대로 두고, 새 터미널을 열어 문의를 보내요. Windows에서는 [FastAPI 5강](../133-fastapi-body)처럼 Git Bash에서 실행해요. 서버를 끌 때는 첫 번째 터미널에서 `Ctrl+C`를 눌러요.

```bash
curl -s http://127.0.0.1:8000/classify -H "Content-Type: application/json" -d '{"text": "같은 금액이 두 번 빠져나갔어요"}'
```

```
{"label":"결제"}
```

### 3. 서버 코드 읽기 (10쪽)

`server.py`는 앞 강의에서 쓰던 `ollama.chat()`을 `/classify` 주소에 연결한 서버예요. `Answer`에 분류 이름 네 개를 적고, 이 스키마를 `format`에 넘겨서 다른 답이 나오지 않게 해요.

```python
class Answer(BaseModel):
    label: Literal["배송", "교환", "결제", "기타"]
```

Ollama에 연결하지 못하면 503과 이유를 응답으로 보내요. 503은 서버가 지금 요청을 처리할 수 없다는 상태 코드예요.

```python
    except ConnectionError:
        raise HTTPException(status_code=503, detail="Ollama 서버가 꺼져 있어요")
```

마지막 줄이 있어서 같은 서버에서 `static` 폴더의 페이지도 열려요. 페이지와 서버의 주소가 같으니 `app.js`에서는 `/classify`만 적어도 돼요.

```python
app.mount("/", StaticFiles(directory="static", html=True))
```

### 4. 페이지에서 문의 분류하기 (14쪽)

브라우저에서 `http://127.0.0.1:8000`을 열고 분류하기를 눌러요. 첫 줄의 안내는 버튼을 누르기 전부터 보여요. Chromium 160에서는 이렇게 나왔어요.

```
내장 모델이 이 기기나 한국어를 지원하지 않아요. 문의는 우리 서버로 보내요.
배송
우리 서버에서 답했어요
```

### 5. 브라우저에서 모델 상태 확인하기 (6~8, 19쪽)

개발자 도구의 콘솔에 한 줄씩 입력해요. 상태만 확인하는 코드라서 모델을 내려받지 않아요.

```javascript
"LanguageModel" in window
```

`false`가 나오면 이 브라우저에는 기능이 없으니 여기까지만 해요. `true`가 나오면 언어를 적지 않고 한 번, 한국어를 적고 한 번 확인해요.

```javascript
await LanguageModel.availability()
```

```javascript
await LanguageModel.availability({
  expectedInputs: [{ type: "text", languages: ["ko"] }],
  expectedOutputs: [{ type: "text", languages: ["ko"] }],
})
```

자동 시험에 쓰는 Chromium 160에서는 `"downloadable"`과 `"unavailable"`이 차례로 나왔어요. 여러분의 Chrome에서는 기기 사양에 따라 다른 값이 나올 수 있어요.

### 6. 가짜 모델로 화면 확인하기 (3, 20쪽)

아직 한국어로 `available`이 나오는 브라우저를 구하기 어려워서, 화면이 바뀌는 순서는 가짜 모델로 확인해요. [fake-model.js](./src/fake-model.js)의 내용을 콘솔에 모두 붙여 넣고 분류하기를 눌러요. Chrome에서 붙여 넣기를 막는다는 안내가 나오면, 방금 내려받은 이 파일의 내용인지 확인한 다음, 안내에 적힌 문구를 콘솔에 입력하고 다시 붙여 넣어요.

```
내장 모델이 준비됐어요. 문의가 이 기기를 떠나지 않아요.
배송
내 기기에서 답했어요
```

가짜 모델은 어떤 문의를 넣어도 배송이라고 답해요. 이번에는 상태를 바꾸고 분류하기를 다시 눌러요.

```javascript
window.fakeStatus = "downloadable"
```

서버가 답하고, 모델을 내려받는 버튼이 나타나요. 버튼을 누르면 진행률이 올라간 다음 준비됐다는 안내로 바뀌어요. 새로고침하면 가짜 모델이 사라져요.

### 7. 답할 곳을 정하는 코드 읽기 (9, 12~13쪽)

```javascript
function pickPlace(status) {
  return status === "available" ? "device" : "server";
}
```

`askDevice()`는 `create()`로 모델과 대화할 세션을 열고 `prompt()`로 문의를 보내요. `responseConstraint`는 `ollama.chat()`의 `format`처럼 답의 형식을 정해요.

`askServer()`는 `fetch()`로 문의를 보낸 뒤 `response.ok`를 확인해요. 서버가 503으로 응답해도 `fetch()`는 오류를 내지 않기 때문에, 확인하지 않으면 화면에 `undefined`가 나와요.

### 8. 휴대폰 앱 코드 읽기 (16~17쪽)

아이폰과 Mac 앱도 [apple.swift](./src/apple.swift)처럼 `model.availability`를 먼저 확인해요. 쓸 수 없을 때는 이유도 함께 나와요. 아래는 Apple Intelligence를 켜지 않은 Mac(macOS 26.6)에서 실행했을 때의 출력이에요.

```
지금은 쓸 수 없어요 appleIntelligenceNotEnabled
```

Android의 ML Kit에서는 `checkStatus()`로 확인해요. Decisions API는 질문과 보기를 넘기면 고른 보기와 확률을 반환해서, [2강](../185-decision-models)의 decision 모델과 비슷하게 써요.

### 변형: 내 기능의 대비책 정하기 (24~26쪽)

만들고 싶은 기능 하나를 골라 네 질문에 답해 보세요. 일기 요약의 답을 예로 적었어요.

| 질문 | 일기 요약의 예 |
| --- | --- |
| 어떤 기기에서 쓰나요? | 고객의 휴대폰이라 기종을 정할 수 없어요 |
| 서버로 보내도 되나요? | 밖으로 보내지 않겠다고 약속해서 안 돼요 |
| 답이 틀리면 어떻게 되나요? | 원래 일기가 남아 있어서 다시 읽으면 돼요 |
| 모델이 없으면 무엇을 하나요? | 요약 버튼을 숨겨요 |

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `uv run fastapi dev server.py` | 대비책 서버 실행하기 |
| `"LanguageModel" in window` | 내장 모델 기능이 있는 브라우저인지 확인하기 |
| `LanguageModel.availability(OPTIONS)` | `OPTIONS`에 적은 언어로 지금 쓸 수 있는지 확인하기 |
| `LanguageModel.create(OPTIONS)` | 세션 열기. 모델이 없으면 내려받기 시작하기 |
| `session.prompt(text)` | 문의를 보내고 답 받기 |
| `session.destroy()` | 다 쓴 세션을 닫고 메모리 비우기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ReferenceError: LanguageModel is not defined` | 기능이 없는 브라우저에서 바로 사용했어요 | `"LanguageModel" in window`로 먼저 확인해요 |
| 항상 `unavailable`이 나와요 | 기기 사양이 모자라거나 한국어를 지원하지 않아요 | 서버가 대신 답하게 해요 |
| `서버 오류 503. Ollama 서버가 꺼져 있어요` | FastAPI는 실행 중이고 Ollama는 꺼져 있어요 | macOS에서는 `brew services start ollama`를 실행하고, Windows에서는 Ollama 앱을 열어요 |
| `Failed to fetch` | `index.html`을 더블클릭해서 열었거나 서버가 꺼져 있어요 | 서버를 실행하고 `http://127.0.0.1:8000`으로 들어가요 |
| `Field required` | 보낸 JSON에 `text`가 없어요 | `{"text": "문의"}` 형식으로 보내요 |
| 업데이트한 뒤 답이 달라졌어요 | 기기에 들어 있는 모델이 바뀌었어요 | 평가셋을 다시 실행해서 비교해요 |

## 강사용

<details>
<summary>출력 다시 받기와 확인한 범위</summary>

```bash
NODE_PATH=../site/node_modules python3 tools/gen_responses.py ~/practice/on-device
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides on-device-ai-slides.html
node ../tools/export.js slides on-device-ai-slides.pdf
```

- `gen_responses.py`는 8000번과 8766번 포트에서 서버를 실행했다가 끝나면 꺼요. 화면은 `tools/shots.cjs`가 Playwright로 찍어요.
- 진짜 Gemini Nano와 Apple 모델의 답은 받아 보지 못했어요. `askDevice()`는 가짜 모델로만 실행했어요.
- `apple.swift`는 Xcode로 컴파일해서 `appleIntelligenceNotEnabled`가 나오는 것까지 확인했어요. ML Kit 코드는 공식 문서의 예제를 줄인 것이고 실행하지 않았어요.
- 같은 날 이 Mac의 Chrome 159를 자동화 도구로 열어 물었을 때는 영어도 `unavailable`이었어요. 수강생마다 다른 값이 나올 수 있어요.
- Chrome 문서는 빈 저장 공간 22GB와 함께, GPU 메모리가 4GB보다 크거나 RAM 16GB와 CPU 코어 4개 이상일 것을 요구해요. 모델을 실제로 내려받는 실습은 넣지 않았어요. 이 조건과 지원 언어, LiteRT-LM의 속도는 2027년 1월 2일에 다시 확인했어요. LiteRT-LM 문서에는 속도를 잰 조건이 자세히 적혀 있지 않아요.
- Windows에서는 실행해 보지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 모델 골라 쓰기 3강 · 모델 비교하고 고르기](../186-compare-models) · [커리큘럼](../README.md) · [다음: RAG 1강 · 왜 RAG인가 →](../145-why-rag)

<!-- /curriculum:nav -->
