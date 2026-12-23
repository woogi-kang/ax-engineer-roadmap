# 로컬 모델 골라 쓰기 4강 · 온디바이스 AI

> 손님의 기기 안에 쓸 모델이 있는지 확인하고, 없으면 우리 서버가 대신 답하는 웹 페이지를 켜 봐요. 어디서 답했는지도 화면에 적어요. 휴대폰 앱에서 쓰는 도구는 코드를 읽기만 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/187-on-device-ai/on-device-ai-slides.html) · [PDF 받기](https://axroadmap.com/decks/187-on-device-ai/on-device-ai-slides.pdf) | [로컬 모델 골라 쓰기 3강 · 모델 비교하고 고르기](../186-compare-models) | [RAG 1강 · 왜 RAG인가](../145-why-rag) |

<!-- /curriculum:top -->

> 터미널 출력과 화면은 2026-12-23에 Mac(M1 Max)에서 FastAPI, Ollama 0.40.25, `qwen3:4b-instruct-2507-q4_K_M`으로 실제로 받았어요. 브라우저는 Chromium 160과 Firefox 162예요. "흉내"라고 적은 화면은 진짜 내장 모델 대신 `src/fake-model.js`를 넣고 받았어요.

## 학습 목표

- 기기에 이미 든 모델과 앱에 넣는 모델을 구분해요.
- `LanguageModel.availability()`로 쓸 수 있는지 먼저 확인해요.
- 안 되는 기기에서는 우리 서버로 넘기거나 기능을 숨겨요.
- 문의가 어디로 가는지, 어디서 답했는지 화면에 알려요.
- 한국어, 첫 다운로드, 업데이트에서 생기는 문제를 미리 찾아요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 자바스크립트 `fetch()`와 `await` | 자바스크립트 12강 |
| FastAPI로 POST 요청 받기 | FastAPI 5강 |
| `HTTPException`으로 실패 알리기 | FastAPI 6강 |
| `format`에 스키마 넘기기 | LLM API와 프롬프팅 5강 |
| 고른 답과 확률을 주는 decision 모델 | 로컬 모델 골라 쓰기 2강 |

Ollama가 켜져 있고 `qwen3:4b-instruct-2507-q4_K_M`을 받아 두었어야 해요. 서버는 FastAPI 과목에서 만든 것과 같은 모양이라, 받은 파일을 켜고 새로운 줄만 읽어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 답한 곳이 다른 두 화면, 모델이 들어오는 두 길, 확인과 대비책 |
| 2 · 내장 모델 확인하기 | 6~9 | `in`, `availability()`의 네 값, 언어 조건, `create()`와 `prompt()` |
| 3 · 서버로 넘기기 | 10~14 | `server.py`, 서버 켜기, 고르는 함수, `response.ok`, 화면 안내 |
| 4 · 기기마다 쓰는 도구 | 15~18 | 도구 여섯 개, Swift와 Kotlin 읽기, 두 길 비교 |
| 5 · 오류와 함정 | 19~23 | 한국어, 첫 다운로드, 업데이트, 503, `Failed to fetch` |
| 6 · 실제 상황 | 24~26 | 문의 분류, 일기 요약, 매장 태블릿 |
| 정리 | 27~29 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```
                 ┌─ available ──▶ 내 기기의 모델 ─┐
페이지 ─ 확인 ──┤                                 ├─▶ 답과 답한 곳을 화면에
                 └─ 나머지 ─────▶ 우리 서버 ─────┘
```

- **온디바이스 AI**는 손님의 휴대폰이나 브라우저 안에서 모델이 도는 방식이에요. 기기에서 답하면 문의가 밖으로 나가지 않아요.
- **내장 모델**은 운영체제나 브라우저에 이미 든 모델이에요. 앱은 가볍지만 없는 기기가 많고, 어떤 모델인지 우리가 못 골라요.
- **대비책**은 모델이 없는 기기에서 할 일이에요. 서버로 보내도 되면 서버가 답하고, 보내면 안 되면 기능을 숨겨요.

기기 안에서 모델을 돌리는 도구는 두 갈래예요. 2026-12-23에 공식 문서에서 확인했어요.

| 도구 | 도는 곳 | 모델 | 알아 둘 것 |
| --- | --- | --- | --- |
| [Apple Foundation Models](https://developer.apple.com/documentation/foundationmodels/systemlanguagemodel) | iOS, macOS 26 이상 | 이미 있음 | Apple Intelligence를 켜야 해요 |
| [ML Kit GenAI](https://developers.google.com/ml-kit/genai) | Gemini Nano 지원 Android | 이미 있음 | [결정 기능](https://developers.google.com/ml-kit/genai/decision/android)은 알파예요 |
| [Chrome Prompt API](https://developer.chrome.com/docs/ai/prompt-api) | 데스크톱 Chrome 148 이상 | 이미 있음 | 한국어는 지원 언어에 없어요 |
| [LiteRT-LM](https://developers.google.com/edge/litert-lm/overview) | Android, iOS, 웹, 데스크톱 | 내가 고름 | 앱에 파일을 넣어요 |
| [WebLLM](https://github.com/mlc-ai/web-llm) | WebGPU가 되는 브라우저 | 내가 고름 | 첫 방문에 모델을 받아요 |
| [Transformers.js](https://github.com/huggingface/transformers.js) | 브라우저 | 내가 고름 | 첫 방문에 모델을 받아요 |

## 실습

### 1. 파일 받아서 놓기

`~/practice`에서 프로젝트를 만들고 패키지를 넣어요.

```bash
cd ~/practice
uv init --no-package on-device
cd on-device
uv add "fastapi[standard]" ollama
mkdir static
```

[server.py](./src/server.py)는 `on-device` 폴더에, [index.html](./src/static/index.html)과 [app.js](./src/static/app.js)는 `static` 폴더에 둬요.

```
on-device/
├── server.py
└── static/
    ├── index.html
    └── app.js
```

### 2. 서버 켜기

```bash
uv run fastapi dev server.py
```

기록이 여러 줄 나와요. 이 두 줄이 보이면 켜진 거예요.

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

이 창은 그대로 두고 새 터미널 창에서 물어봐요.

```bash
curl -s http://127.0.0.1:8000/classify -H "Content-Type: application/json" -d '{"text": "같은 금액이 두 번 빠져나갔어요"}'
```

```
{"label":"결제"}
```

끌 때는 서버 창에서 `Ctrl+C`를 눌러요.

### 3. server.py에서 필요한 줄만 읽기

```python
class Question(BaseModel):
    text: str


class Answer(BaseModel):
    label: Literal["배송", "교환", "결제", "기타"]
```

`Question`은 받을 글, `Answer`는 돌려줄 답의 모양이에요. `text`가 없는 요청은 FastAPI가 알아서 돌려보내요.

```python
@app.post("/classify")
def classify(question: Question):
```

`/classify` 주소로 POST 요청이 오면 바로 아래 함수를 불러요. 함수 안의 `ollama.chat()`은 앞 강의에서 쓰던 그대로예요.

```python
    except ConnectionError:
        raise HTTPException(status_code=503, detail="Ollama 서버가 꺼져 있어요")
```

Ollama가 꺼져 있으면 503과 이유를 돌려줘요. 503은 지금은 일을 할 수 없다는 상태 코드예요.

```python
app.mount("/", StaticFiles(directory="static", html=True))
```

`static` 폴더의 파일을 첫 주소에서 보여 줘요. 페이지와 서버의 주소가 같아서 `app.js`는 `/classify`라고만 적어도 돼요.

### 4. 페이지를 열어 문의 넣기

브라우저에서 `http://127.0.0.1:8000`을 열고 분류하기를 눌러요. Chromium 160에서는 이렇게 나왔어요.

```
내장 모델이 이 기기나 한국어를 지원하지 않아요. 문의는 우리 서버로 보내요.
배송
우리 서버에서 답했어요
```

첫 줄은 누르기 전부터 보여요. 문의가 어디로 갈지 알아야 손님이 안 보내기로 할 수 있어요.

### 5. 브라우저에 직접 물어보기

개발자 도구를 열고 콘솔에 한 줄씩 쳐요. 묻기만 하는 명령이라 모델을 받지 않아요.

```javascript
"LanguageModel" in window
```

`false`면 기능이 없는 브라우저예요. Firefox 162가 그랬어요. `true`면 이어서 물어요.

```javascript
await LanguageModel.availability()
```

```javascript
await LanguageModel.availability({
  expectedInputs: [{ type: "text", languages: ["ko"] }],
  expectedOutputs: [{ type: "text", languages: ["ko"] }],
})
```

시험용 Chromium 160은 첫 질문에 `"downloadable"`, 둘째 질문에 `"unavailable"`로 답했어요. 언어를 빼고 확인하면, 받아도 한국어에는 못 쓰는 모델을 손님에게 받게 해요. 여러분 Chrome의 값은 다를 수 있어요.

| 값 | 뜻 | 페이지가 할 일 |
| --- | --- | --- |
| `available` | 바로 쓸 수 있어요 | 내 기기에서 답해요 |
| `downloadable` | 모델을 먼저 받아야 해요 | 받기 단추를 보이고 서버로 답해요 |
| `downloading` | 받고 있어요 | 다 받을 때까지 서버로 답해요 |
| `unavailable` | 기기나 조건을 지원하지 않아요 | 서버로 답해요 |

### 6. 흉내 모델로 화면 바꿔 보기

지금은 한국어로 `available`을 받기 어려워요. 화면 흐름은 흉내로 봐요. [fake-model.js](./src/fake-model.js)의 내용을 콘솔에 모두 붙여 넣고 분류하기를 눌러요. Chrome이 붙여 넣기를 막으면 나오는 안내를 읽고, 직접 받은 이 파일일 때만 허용해요.

```
내장 모델이 준비됐어요. 문의가 이 기기를 떠나지 않아요.
배송
내 기기에서 답했어요
```

흉내라서 어떤 문의를 넣어도 배송이라고 답해요. 이제 상태를 바꾸고 분류하기를 다시 눌러요.

```javascript
window.fakeStatus = "downloadable"
```

이번에는 서버가 답하고 받기 단추가 나타나요. 단추를 누르면 진행률이 올라간 뒤 준비됐다는 안내로 바뀌어요. 새로고침하면 흉내가 사라져요.

### 7. app.js에서 고르는 줄 읽기

```javascript
function pickPlace(status) {
  return status === "available" ? "device" : "server";
}
```

기기에서 답하는 값 하나만 적었어요. 나중에 처음 보는 값이 와도 서버로 가서 화면이 멈추지 않아요.

`askDevice()`는 `create()`로 세션을 열고 `prompt()`로 물어요. `responseConstraint`는 `ollama.chat()`의 `format`처럼 답의 모양을 정해요. 확인할 때 쓴 `OPTIONS`를 `create()`에도 똑같이 넘겨요.

`askServer()`는 `response.ok`를 꼭 확인해요. `fetch()`는 서버가 503으로 답해도 오류를 내지 않아요.

### 8. 휴대폰 앱 코드 읽기

아이폰과 Mac 앱에서는 [apple.swift](./src/apple.swift)처럼 `model.availability`를 먼저 봐요. 안 되는 까닭이 함께 와요. Apple Intelligence를 켜지 않은 Mac(macOS 26.6)에서 돌린 결과예요.

```
지금은 쓸 수 없어요 appleIntelligenceNotEnabled
```

안드로이드의 ML Kit은 `checkStatus()`로 확인해요. 결정 기능인 Decisions API는 질문과 보기를 주면 고른 보기와 확률을 돌려줘요. 로컬 모델 골라 쓰기 2강의 decision 모델과 같은 방식이에요.

### 9. 모델이 바뀌는 때 챙기기

Apple 문서는 운영체제에 든 모델을 26.0~26.3, 26.4, 27.0의 세 가지로 적어요. 업데이트하면 우리 코드가 그대로여도 답이 달라질 수 있어요. 새 버전이 나오면 LLM API와 프롬프팅 6강의 평가셋을 다시 돌려요. 한 번에 넣을 수 있는 길이도 외워 적지 말고 `contextSize`로 읽어요.

### 10. 내 기능의 대비책 정하기

넣고 싶은 기능 하나를 골라 네 가지에 답해 보세요.

| 질문 | 일기 요약의 예 |
| --- | --- |
| 어떤 기기에서 쓰나요 | 손님 휴대폰. 고를 수 없어요 |
| 서버로 보내도 되나요 | 안 돼요. 밖에 안 보낸다고 약속했어요 |
| 틀리면 어떻게 되나요 | 원래 일기가 남아 있어요 |
| 모델이 없으면 | 요약 단추를 숨겨요 |

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv add "fastapi[standard]" ollama` | 서버에 필요한 패키지를 넣어요 |
| `uv run fastapi dev server.py` | 서버를 켜요. 끌 때 `Ctrl+C` |
| `"LanguageModel" in window` | 내장 모델 기능이 있는지 봐요 |
| `LanguageModel.availability(OPTIONS)` | 이 조건으로 쓸 수 있는지 물어요 |
| `LanguageModel.create(OPTIONS)` | 세션을 열어요. 모델이 없으면 받기 시작해요 |
| `session.prompt(text)` | 문의를 넣고 답을 받아요 |
| `session.destroy()` | 다 쓴 세션을 닫아요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ReferenceError: LanguageModel is not defined` | 기능이 없는 브라우저에서 바로 불렀어요 | `"LanguageModel" in window`로 먼저 확인해요 |
| 값이 늘 `unavailable`이에요 | 기기 사양이 모자라거나 한국어를 지원하지 않아요 | 서버 대비책으로 답해요 |
| `서버 오류 503. Ollama 서버가 꺼져 있어요` | FastAPI는 켜졌고 Ollama가 꺼졌어요 | macOS는 `brew services start ollama`, Windows는 Ollama 앱을 켜요 |
| `Failed to fetch` | `index.html`을 더블클릭해서 열었거나 서버가 꺼졌어요 | 서버를 켜고 `http://127.0.0.1:8000`으로 들어가요 |
| `Field required` | 보낸 JSON에 `text`가 없어요 | `{"text": "문의"}` 모양으로 보내요 |
| 업데이트 뒤 답이 달라졌어요 | 기기에 든 모델이 바뀌었어요 | 평가셋을 다시 돌려요 |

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

- `gen_responses.py`는 8000번과 8766번 포트에 서버를 켰다가 끝나면 멈춰요. 화면은 `tools/shots.cjs`가 Playwright로 찍어요.
- 진짜 Gemini Nano와 Apple 모델의 답은 받아 보지 못했어요. `askDevice()`는 흉내 모델로만 돌렸어요.
- `apple.swift`는 Xcode로 컴파일해 `appleIntelligenceNotEnabled`까지 확인했어요. ML Kit 코드는 공식 문서의 예제를 줄인 것이고 실행하지 않았어요.
- 같은 날 이 Mac의 Chrome 159를 자동화로 열어 물었을 때는 영어도 `unavailable`이었어요. 수강생 화면의 값이 서로 달라도 이상한 일이 아니에요.
- Chrome 문서는 빈 저장 공간 22GB, GPU 메모리 4GB 초과 또는 RAM 16GB와 CPU 코어 4개 이상을 요구해요. 모델을 실제로 받는 실습은 넣지 않았어요.
- Windows에서는 돌려 보지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 모델 골라 쓰기 3강 · 모델 비교하고 고르기](../186-compare-models) · [커리큘럼](../README.md) · [다음: RAG 1강 · 왜 RAG인가 →](../145-why-rag)

<!-- /curriculum:nav -->
