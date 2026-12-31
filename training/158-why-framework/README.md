# LangChain과 LangGraph 1강 · 왜 프레임워크인가

> 앞의 세 과목에서 모델 부르기, RAG, 도구 호출 루프를 모두 직접 짰어요. 이제 같은 일을 LangChain으로 옮겨 보면서, 프레임워크가 대신해 주는 것과 가려 버리는 것을 봐요. 도구 호출과 MCP 1강의 루프 20줄이 `create_agent()` 한 줄이 되는 장면, 인터넷의 옛 예제가 1.0 이후 왜 돌아가지 않는지, LangChain·LangGraph·LangSmith가 각각 무엇을 맡는지를 정리해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/158-why-framework/why-framework-slides.html) · [PDF 받기](https://axroadmap.com/decks/158-why-framework/why-framework-slides.pdf) | [도구 호출과 MCP 5강 · MCP 클라이언트와 보안](../157-mcp-client-security) | [LangChain과 LangGraph 2강 · LangChain 기초](../159-langchain-basics) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0으로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 직접 짠 도구 호출 루프와 `create_agent()`가 같은 일을 한다는 것을 결과로 확인해요.
- 프레임워크가 대신해 주는 것(메시지 모양, 도구 설명 만들기, 루프, 모델 바꾸기)과 가려 버리는 것(무슨 일이 일어나는지)을 말해요.
- LangChain, LangGraph, LangSmith가 각각 맡는 일을 나눠요.
- 1.0에서 바뀐 점(`create_agent`, 옛 체인과 `AgentExecutor`는 `langchain-classic`으로)을 알고, 옛 예제를 만났을 때 알아봐요.
- 언제 직접 짜고 언제 프레임워크를 쓸지 기준을 세워요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 대화 리스트, `role` | LLM API와 프롬프팅 3강 |
| 도구 호출 루프, `tool_calls` | 도구 호출과 MCP 1강 |

```bash
uv add ollama "langchain==1.7.0" "langchain-ollama==1.2.0"
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 직접 짠 루프 다시 돌리기, 같은 일을 11줄로, 대신해 주는 것과 가려지는 것 |
| 2 · 같은 일, 두 코드 | 6~9 | 같은 답과 대화 전체, 메시지 네 종류, `init_chat_model`, `create_agent`와 `invoke` |
| 3 · 대신해 주는 것 | 10~13 | docstring으로 만든 도구 설명, 안에서 도는 루프(`stream_mode="updates"`), 칸 두 개짜리 그래프, 모델 회사 바꾸기 |
| 4 · 가려지는 것 | 14~16 | 콜백으로 센 모델 호출 두 번, 안 보이는 멈춤 조건, 프레임워크를 지나는 Traceback |
| 5 · 세 도구의 지도 | 17~18 | LangChain·LangGraph·LangSmith가 맡는 일, langchain이 같이 받아 오는 패키지 |
| 6 · 1.0에서 바뀐 것 | 19~21 | 옛 import가 깨지는 모습, 옛 이름이 간 곳, 옛 예제 알아보기 |
| 7 · 언제 무엇을 | 22~23 | 직접 짜기와 프레임워크, 버전 고정 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 이름 | 맡는 일 | 이 과목에서 |
| --- | --- | --- |
| LangChain | 모델, 메시지, 프롬프트, 검색기, 도구 같은 부품과 `create_agent` | 2~4강 |
| LangGraph | 상태, 노드, 엣지로 흐름을 그리고, 멈췄다가 이어 가고, 대화를 기억하는 실행기 | 5~6강 |
| LangSmith | 실행 기록(추적)을 남겨 보고, 데이터셋으로 평가하는 서비스 | 7강 |

- `create_agent()`는 안에서 LangGraph로 만든 흐름을 써요. 1강의 루프(모델 부르기 → 도구 실행 → 다시 부르기)가 그래프 하나로 들어 있어요.
- 프레임워크는 **모델을 바꾸기 쉽게** 해 줘요. 메시지, 도구, `create_agent`, `invoke` 줄은 그대로 두고 모델 줄만 고쳐요. 고칠 세 가지는 아래에 적었어요.
- 대신 무슨 일이 일어나는지 가려요. 모델을 몇 번 불렀는지, 어떤 글이 모델에게 갔는지는 직접 찍어 보거나 7강의 추적으로 봐야 해요.
- 앞의 세 과목을 먼저 직접 짠 까닭이 여기 있어요. 안에서 무슨 일이 일어나는지 알면, 프레임워크가 이상하게 굴 때 어디를 봐야 할지 알아요.

모델 회사를 바꿀 때는 세 가지를 고쳐요.

1. `init_chat_model`의 글자에서 콜론 앞 회사와 뒤의 모델 이름을 바꿔요. `"ollama:…"`가 `"anthropic:…"`이나 `"openai:…"`가 돼요.
2. 그 회사 패키지(`langchain-anthropic`, `langchain-openai`)를 `uv add`로 넣고 API 키를 준비해요.
3. 그 회사가 안 받는 설정을 빼요. 이 강의의 `seed=7`을 남기면 Anthropic은 모델을 부르는 순간 `TypeError`로 멈춰요. OpenAI의 `gpt-6.1-terra`와 `gpt-6-luna`도 이 강의처럼 도구를 함께 주면 같은 오류로 멈춰요. `temperature`를 안 받는 모델도 있어요. Claude 4.7과 그 뒤 모델은 `temperature=0`을 보내면 400 오류를 돌려줘요(2026-12-22 공식 문서 확인). 옮기기 전에 그 회사 문서에서 어떤 설정을 받는지 봐요.

### 더 깊이 보기

[에이전트 프레임워크](https://axroadmap.com/ax/agent-frameworks/) 글에서는 LangChain, LangGraph, LangSmith로 옮길 때 줄어드는 코드와 그대로 남는 일을 비교하고, 프레임워크를 쓰지 않을 때를 정해요.

## 실습

도구 호출과 MCP 과목까지 쓰던 `llm-cafe` 폴더에서 이어 해요. 폴더가 없으면 `uv init --no-package llm-cafe`로 만들고 그 안에서 위의 `uv add`를 쳐요.

[src](./src)를 받아 풀면 `src` 폴더가 나와요. 폴더째 두지 말고, 그 안의 파이썬 파일 세 개를 꺼내 `llm-cafe`에 바로 넣어요. `pyproject.toml`과 같은 자리예요. `cafe_tools.py`는 도구 호출과 MCP 1강과 같은 파일이라 덮어써도 돼요.

### 1. 직접 짠 루프

[src/raw_loop.py](./src/raw_loop.py)는 도구 호출과 MCP 1강의 루프예요.

```bash
uv run raw_loop.py
```

```
토요일은 오전 10시부터 오후 8시까지 영업해요. 레몬 에이드는 5000원이에요.
```

### 2. 같은 일을 LangChain으로

[src/lc_agent.py](./src/lc_agent.py)예요.

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from cafe_tools import get_hours, get_price

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
agent = create_agent(model, tools=[get_price, get_hours])

result = agent.invoke({"messages": [{"role": "user", "content": "토요일엔 몇 시까지 해요? 레몬 에이드 가격도 알려 주세요."}]})
for message in result["messages"]:
    print(f"[{message.type}]", message.content or message.tool_calls)
```

```bash
uv run lc_agent.py
```

```
[human] 토요일엔 몇 시까지 해요? 레몬 에이드 가격도 알려 주세요.
[ai] [{'name': 'get_hours', 'args': {'day': '주말'}, 'id': '73f04080-5c77-403a-a6bb-487d846f3f6c', 'type': 'tool_call'}, {'name': 'get_price', 'args': {'menu': '레몬 에이드'}, 'id': 'e34fe6aa-6d89-4f9e-b0c6-9b682085d792', 'type': 'tool_call'}]
[tool] 오전 10시부터 오후 8시까지
[tool] 레몬 에이드은(는) 5000원이에요.
[ai] 토요일은 오전 10시부터 오후 8시까지 영업해요. 레몬 에이드는 5000원이에요.
```

- 최종 답은 1번과 같아요. 같은 모델, 같은 도구, 같은 루프라서예요.
- `result["messages"]`에 대화 전체가 남아 있어요. `human`(사람), `ai`(모델), `tool`(도구 결과) 메시지가 1강에서 우리가 `messages`에 쌓던 순서 그대로예요.
- 루프, 도구 이름으로 함수 찾기, 도구 결과 메시지 만들기를 우리가 쓰지 않았어요. 함수의 docstring으로 도구 설명을 만드는 것도 LangChain이 했어요.

대신 언제 멈출지와 없는 도구가 오면 어떻게 할지가 우리 코드에서 안 보여요. 규칙이 없어진 것은 아니고, `langchain` 1.7.0 안에 이런 기본값이 있어요.

- 모델과 도구 칸을 합쳐 9,999번 지나면 `GraphRecursionError`로 멈춰요. 도구만 끝없이 고르는 가짜 모델로 돌려 보니 모델을 5,000번 부른 뒤에 멈췄어요. 직접 짠 루프는 다섯 번이었으니 차이가 커요. 4강에서 이 횟수를 우리 코드에 다시 적어요.
- 모델이 없는 도구를 고르면 멈추지 않고 모델에게 `Error: get_weather is not a valid tool, try one of [get_price, get_hours].`라고 알려 줘요. 모델은 이 글을 보고 다시 골라요.

### 3. 옛 예제가 안 도는 까닭

LangChain은 2025년 10월 1.0에서 크게 바뀌었어요. 그 전에 쓰인 블로그와 책의 코드를 그대로 쓰면 이렇게 돼요.

```
>>> from langchain.chains import RetrievalQA
ModuleNotFoundError: No module named 'langchain.chains'
>>> from langchain.agents import AgentExecutor
ImportError: cannot import name 'AgentExecutor' from 'langchain.agents'
>>> from langchain.llms import Ollama
ModuleNotFoundError: No module named 'langchain.llms'
```

- 옛 체인(`RetrievalQA`, `LLMChain`)과 `AgentExecutor`는 `langchain-classic`이라는 별도 패키지로 옮겨졌어요. 새 코드는 `create_agent`와 LangGraph로 써요.
- 모델 연결은 `langchain.llms` 대신 회사별 패키지(`langchain-ollama`, `langchain-anthropic`, `langchain-openai`)로 나뉘었어요.
- 예제를 찾을 때는 날짜와 버전을 먼저 봐요. 공식 문서(docs.langchain.com)를 기준으로 삼아요.

### 4. 언제 무엇을 쓸까

| 직접 짜기가 나을 때 | 프레임워크가 나을 때 |
| --- | --- |
| 모델 한 번 부르고 끝나는 기능 | 모델을 여러 회사 것으로 바꿔 가며 써야 할 때 |
| 무엇이 오가는지 하나하나 다뤄야 할 때 | 도구가 많고, 멈췄다가 이어 가고, 대화를 기억해야 할 때 |
| 의존 패키지를 줄여야 할 때 | 팀이 이미 LangChain으로 짜 둔 코드가 있을 때 |

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `init_chat_model("ollama:모델 이름")` | 회사와 모델을 글자 하나로 골라 모델 만들기 |
| `create_agent(model, tools=[함수, …])` | 도구 호출 루프를 가진 에이전트 |
| `agent.invoke({"messages": [...]})` | 에이전트 실행, 대화 전체를 돌려줘요 |
| `message.type` | `human`, `ai`, `tool`, `system` |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'langchain.chains'` | 1.0 전의 예제예요 | 새 코드는 `create_agent`로, 꼭 옛 코드가 필요하면 `langchain-classic` |
| ``ImportError: Initializing ChatOllama requires the langchain-ollama package. Please install it with `pip install langchain-ollama` `` | 회사별 패키지를 안 넣었어요 | `uv add langchain-ollama` |
| `TypeError: Messages.create() got an unexpected keyword argument 'seed'` (OpenAI는 `Responses.create()`) | 바꾼 회사가 `seed`를 안 받아요 | 모델 줄에서 `seed=7`을 빼요 |
| `httpx.ConnectError: [Errno 61] Connection refused` (리눅스는 111) | `lc_agent.py`를 돌렸는데 Ollama 서버가 꺼져 있어요. 이 줄 아래에 `During task with name 'model' …` 한 줄이 더 붙어요 | LLM 1강처럼 Ollama를 켜요 |
| `ConnectionError: Failed to connect to Ollama. Please check that Ollama is downloaded, running and accessible.` | `raw_loop.py`에서 만나는 같은 문제예요. `ollama` 패키지가 오류를 풀어서 알려 줘요 | LLM 1강처럼 Ollama를 켜요 |
| ``error: Failed to spawn: `raw_loop.py` `` | 파이썬 파일이 `src` 안에 있거나 다른 폴더에서 쳤어요 | 파일을 `llm-cafe`에 바로 꺼내 놓고 그 폴더에서 쳐요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 158-why-framework
```

- 버전(2026-12-21 PyPI): `langchain` 1.7.0, `langchain-core` 1.9.5, `langchain-ollama` 1.2.0, `langgraph` 1.3.5, `langchain-classic` 1.1.0.
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요.
- `langchain-classic`의 사용법, LCEL(`|`로 잇기), LangChain 바깥의 다른 프레임워크(LlamaIndex, Pydantic AI 등)는 1강에서 다루지 않아요. 다른 프레임워크는 /ax/agent-frameworks로 연결해요.
- 문제 해결의 `ImportError`와 `ConnectError` 문구는 같은 날 실제로 확인했어요(패키지를 숨긴 채 불러 보기, 닫힌 포트로 불러 보기). 맥의 61번과 `raw_loop.py`의 문구, 기본 멈춤 횟수, 없는 도구의 답은 2026-12-22에 `langchain` 1.7.0과 가짜 모델로 확인했어요.
- `seed`의 `TypeError`는 2026-12-22에 `langchain-anthropic` 1.9.2와 `langchain-openai` 1.8.11을 가짜 서버에 이어 확인했어요. 회사 API는 부르지 않았어요. 요청을 보내기 전에 회사 SDK가 막는 오류예요. `temperature`는 [Claude 모델 지원 중단 문서](https://platform.claude.com/docs/en/about-claude/model-deprecations)의 API parameter deprecations 표에서 확인했어요.

슬라이드에만 쓰는 출력(도구 설명 JSON, `stream_mode="updates"` 순서, 콜백으로 센 모델 호출, 그래프의 길, 회사 패키지가 없을 때와 Ollama가 꺼졌을 때의 오류, 설치된 버전과 함께 받는 패키지, 모델 객체 종류)은 `tools/gen_slides_extra.py`가 `tools/out/158-04.txt`~`158-13.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides why-framework-slides.html
node ../tools/export.js slides why-framework-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 5강 · MCP 클라이언트와 보안](../157-mcp-client-security) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 2강 · LangChain 기초 →](../159-langchain-basics)

<!-- /curriculum:nav -->
