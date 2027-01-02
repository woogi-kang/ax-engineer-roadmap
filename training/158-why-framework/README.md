# LangChain과 LangGraph 1강 · 왜 프레임워크인가

> 도구 호출과 MCP 1강에서 직접 만든 반복문을 LangChain의 `create_agent()`로 바꿔요. 같은 질문에 같은 답이 나오는지 비교하고, 몇 번 호출하면 멈추는지처럼 우리 코드에서 사라진 기준을 찾아봐요. 1.0 이전에 쓴 예제를 구분하는 방법도 익혀요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/158-why-framework/why-framework-slides.html) · [PDF 받기](https://axroadmap.com/decks/158-why-framework/why-framework-slides.pdf) | [도구 호출과 MCP 5강 · MCP 클라이언트와 보안](../157-mcp-client-security) | [LangChain과 LangGraph 2강 · LangChain 기초](../159-langchain-basics) |

<!-- /curriculum:top -->

## 학습 목표

- 직접 만든 반복문과 `create_agent()`에 같은 질문을 보내고 결과를 비교해요.
- `create_agent()` 안에서 모델과 도구가 실행되는 순서를 출력하고, 모델을 몇 번 호출했는지 세어 봐요.
- 멈추는 기준처럼 코드에 보이지 않는 기본값을 설명해요.
- LangChain, LangGraph, LangSmith가 각각 어떤 일을 하는지 구분해요.
- 1.0 이전 예제를 `import` 줄로 알아보고, 기능마다 프레임워크를 쓸지 정해요.

## 시작하기 전에

- 모델에 보내는 대화 리스트와 `role`은 [LLM API와 프롬프팅 3강](../140-llm-conversation), 도구 호출 반복문은 [도구 호출과 MCP 1강](../153-tool-calling)에서 배웠어요.
- Ollama에 `qwen3:4b-instruct-2507-q4_K_M` 모델이 있어야 해요. API 키와 계정은 필요 없어요.
- 도구 호출과 MCP 과목에서 쓰던 `llm-shop` 폴더를 이어서 써요. 폴더가 없으면 `uv init --no-package llm-shop`으로 만들고, 그 폴더에서 아래 패키지를 설치해요.

```bash
uv add ollama "langchain==1.7.0" "langchain-ollama==1.2.0"
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 직접 만든 반복문 실행하기, LangChain으로 바꾼 11줄짜리 코드, 프레임워크가 대신하는 일과 코드에 보이지 않게 되는 것 |
| 2 · 두 코드 비교하기 | 6~9 | 두 코드의 답과 대화 기록 비교하기, 메시지 네 종류, `init_chat_model()`, `create_agent()`와 `invoke()` |
| 3 · create_agent가 하는 일 | 10~13 | docstring으로 만든 도구 설명, 모델과 도구가 실행되는 순서, 노드와 엣지, 모델 회사를 바꿀 때 고칠 곳 |
| 4 · 코드에 보이지 않는 것 | 14~16 | 모델 호출 횟수 세기, 멈추는 기준, 길어진 오류 메시지 읽기 |
| 5 · 이름이 비슷한 세 가지 | 17~18 | LangChain, LangGraph, LangSmith가 하는 일, `langchain`과 함께 설치되는 패키지 |
| 6 · 1.0에서 바뀐 것 | 19~21 | 옛 `import` 줄에서 나는 오류, 옛 이름 대신 지금 쓰는 것, 날짜와 이름으로 옛 예제 구분하기 |
| 7 · 선택과 버전 고정 | 22~23 | 직접 만들 때와 프레임워크를 쓸 때, 버전을 적어 설치하기 |
| 정리 | 24~26 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 기능을 더할 때마다 길어지는 반복문 (3, 19쪽)

쇼핑몰 "우리 문구"의 상담 챗봇이 상품 가격과 수령 창구의 운영 시간만 답할 때는 도구 호출과 MCP 1강에서 만든 25줄짜리 반복문으로 충분했어요. 그런데 환불 전에 관리자의 승인을 기다리는 기능, 앞 대화를 기억하는 기능, 다른 회사의 모델을 써 보는 기능이 차례로 필요해졌어요. 모두 직접 만들려면 대화를 저장하고, 멈춘 곳을 기록하고, 회사마다 다른 호출 방식을 맞추는 코드까지 써야 해요.

개발자가 이런 기능을 갖춘 LangChain을 쓰기로 하고 블로그의 예제를 붙여 넣었더니, 첫 줄에서 `No module named 'langchain.chains'`라는 오류가 났어요. 2025년 10월에 나온 LangChain 1.0에서 많은 이름이 없어지거나 옮겨졌는데, 블로그의 예제는 그 전에 쓴 코드였어요.

### 배우는 내용 (4, 12쪽)

프레임워크는 자주 쓰는 처리 순서를 미리 만들어 둔 패키지예요. 우리는 그 안에서 실행할 함수와 설정을 넘겨요. LangChain의 `create_agent()`에는 모델을 호출하고 도구를 실행하는 반복문이 들어 있어요. 모델과 도구 함수를 넘기면 아래 순서로 답을 만들어요.

```mermaid
flowchart LR
    Q["질문"] --> M["model<br/>모델 호출하기"]:::hot
    M -->|"도구를 골랐으면"| T["tools<br/>도구 실행하기"]
    T -->|"실행 결과"| M
    M -->|"고르지 않았으면"| A["답"]
```

같은 일을 하는 두 코드를 실행해서 비교한 다음, `create_agent()` 안에서 일어나는 일을 출력해 봐요.

### 필요한 이유 (4, 15쪽)

"토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요."라는 질문을 두 코드에 보냈어요.

| 비교한 것 | 직접 만든 `raw_loop.py` | LangChain의 `lc_agent.py` |
| --- | --- | --- |
| 파일 길이 | 25줄 | 11줄 |
| 답 | 오전 10시부터 오후 8시까지, 볼펜 5,000원 | 글자까지 같아요 |
| 도구 결과를 모델에게 다시 보내기 | 반복문을 직접 써요 | `create_agent()`가 해요 |
| 멈추는 기준 | 모델을 다섯 번 호출하면 멈춰요 | 코드에 적혀 있지 않아서 기본값을 따로 찾아봐야 해요 |

반복문과 메시지를 만드는 코드가 없어져서 파일이 짧아졌어요. 그래도 어떤 도구를 줄지, 도구 설명을 어떻게 쓸지, 답이 맞는지는 프레임워크를 써도 우리가 정하고 확인해야 해요.

### 직접 만든 코드와 비교하기 (6~10쪽)

`init_chat_model("ollama:모델 이름")`은 모델 객체를 만들어요. 콜론 앞은 모델을 제공하는 곳, 뒤는 모델 이름이에요. 이 객체와 함수 두 개를 `create_agent()`에 넘기고 `invoke()`로 질문을 보내면, 질문부터 최종 답까지 쌓인 대화 전체를 딕셔너리로 받아요.

이 대화에는 메시지마다 딕셔너리 대신 객체가 들어 있고, 누가 보낸 메시지인지는 객체의 `type`에 적혀 있어요. 앞 과목에서 쓰던 `role`과 이름이 조금 달라요.

| 직접 만든 코드의 `role` | LangChain의 `type` | 내용 |
| --- | --- | --- |
| `user` | `human` | 사람이 보낸 질문 |
| `assistant` | `ai` | 모델의 답이나 도구 호출 |
| `tool` | `tool` | 도구를 실행한 결과 |
| `system` | `system` | 모델이 지킬 규칙 |

함수의 이름과 docstring, 타입 힌트는 모델이 읽는 도구 설명으로 바뀌어요. 모델은 이 설명만 보고 도구를 고르니 docstring에는 하는 일과 넣을 수 있는 값을 적어요.

### create_agent 안에서 실행되는 순서 (11~12, 14, 17쪽)

`create_agent()`는 LangGraph로 만든 그래프를 반환해요. 그래프에서 모델 호출처럼 일을 하나 맡은 단계를 노드(node), 다음에 실행할 노드를 정하는 연결을 엣지(edge)라고 해요. `stream_mode="updates"`를 쓰면 노드가 끝날 때마다 이름과 결과를 받을 수 있어요. 앞의 질문에서는 `model`, `tools`, `tools`, `model` 순서로 나왔어요.

우리 코드에는 `invoke()`가 한 번만 적혀 있지만 모델을 호출한 횟수는 두 번이에요. 첫 번째는 도구를 고를 때, 두 번째는 도구 결과를 읽고 답할 때예요. 도구를 차례로 여러 번 쓰면 호출 횟수도 늘고, 클라우드 모델에서는 요금도 늘어요.

`create_agent()`는 LangChain에 있고 실행은 LangGraph가 해요. 이름이 비슷한 LangSmith까지 세 가지를 구분해 두세요.

- **LangChain**: 모델, 메시지, 프롬프트, 검색기(리트리버), 도구를 같은 방식으로 쓰게 해 주는 패키지예요. 2~4강에서 배워요.
- **LangGraph**: 실행 순서와 갈림길을 그래프로 만들고, 중간에 멈췄다가 이어서 실행해요. `langchain`을 설치하면 함께 설치돼요. 5~6강에서 배워요.
- **LangSmith**: 실행 기록을 모아서 보여 주고 답을 평가하는 서비스예요. 7강에서 배워요.

### 코드에 보이지 않는 기본값 확인하기 (15~16쪽)

직접 만든 반복문에는 `max_steps=5`가 적혀 있어서 모델을 다섯 번 호출하면 멈춰요. `create_agent()` 줄에는 이런 숫자가 없어요. `langchain` 1.7.0은 노드를 9,999번 실행한 뒤에야 `GraphRecursionError`로 멈춰요. 도구만 계속 고르는 가짜 모델로 실행했더니 모델을 5,000번 호출한 뒤에 멈췄어요. [4강](../161-langchain-agent)에서 이 횟수를 우리 코드에 적어요.

모델이 목록에 없는 도구를 고르면 프로그램을 끝내지 않고, 모델에게 `Error: get_weather is not a valid tool, try one of [get_price, get_hours].`라는 글을 보내요. 모델은 이 글을 읽고 다시 골라요.

오류 메시지도 길어져요. Ollama를 끄고 실행하면 `langchain_core`, `langchain_ollama`, `httpx` 안의 파일 위치가 스무 줄 가까이 나와요. 맨 아래의 `httpx.ConnectError: [Errno 111] Connection refused`가 원인이에요. 에이전트로 실행했다면 그 아래에 `During task with name 'model' …` 줄이 하나 더 나오니 바로 윗줄을 읽어요.

### 모델 회사 바꾸기 (13쪽)

도구 함수와 `create_agent()`, `invoke()` 줄은 그대로 두고 아래 세 곳을 고쳐요.

1. `init_chat_model()`에 적은 회사와 모델 이름을 바꿔요. `"ollama:…"`가 `"anthropic:…"`이나 `"openai:…"`로 바뀌어요.
2. 그 회사의 패키지(`langchain-anthropic`, `langchain-openai`)를 설치하고 API 키를 환경 변수에 넣어요.
3. 그 회사가 받지 않는 설정을 빼요. `seed=7`을 남겨 두면 Anthropic 모델을 호출할 때 `TypeError`가 나요. OpenAI의 `gpt-6.1-terra`와 `gpt-6-luna`도 도구를 함께 보내면 같은 오류가 나요. `temperature`도 모두 받지는 않아요. [Claude API는 2026-10-21 버전에서 이 설정을 없앴고](https://platform.claude.com/docs/en/about-claude/model-deprecations), 그 전 버전도 Claude 4.7 이후 모델에 기본값이 아닌 값을 보내면 400 오류를 내요.

코드는 몇 줄만 바뀌어도 답은 달라질 수 있어요. 회사를 바꿀 때는 같은 질문들을 새 모델에 보내서 답을 비교해요.

### 1.0 이전 예제 구분하기 (19~21쪽)

| 옛 예제에 보이는 이름 | 지금 쓰는 것 |
| --- | --- |
| `RetrievalQA`, `LLMChain` | 검색기와 프롬프트를 연결하거나([3강](../160-langchain-rag)) `create_agent()`를 써요 |
| `AgentExecutor` | `create_agent()`를 써요 |
| `langchain.llms` | `langchain-ollama`처럼 회사마다 나뉜 패키지를 써요 |

옛 체인은 [`langchain-classic`이라는 패키지로 옮겨졌어요](https://docs.langchain.com/oss/python/migrate/langchain-v1). 회사에서 쓰던 옛 코드를 당장 실행해야 할 때만 이 패키지를 설치하고, 새로 만드는 코드는 표의 오른쪽을 써요.

### 실무에서 쓰는 방식 (23쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 두 패키지의 버전만 `==`로 적기 | `uv.lock`도 저장소에 넣고, 서버에서는 `uv sync --locked`로 설치해요 | 함께 설치되는 패키지는 설치한 날에 따라 버전이 달라져요 | `uv.lock`에서 `langchain-core`의 버전 찾기 |
| 새 버전이 나오면 바로 올리기 | 한 패키지씩 올리고, 평가 질문을 다시 실행한 다음 병합해요 | 답이 달라져도 어느 패키지 때문인지 알 수 없어요 | `uv lock --upgrade-package langchain-core`를 실행하고 `git diff uv.lock` 보기 |
| 여러 파일에서 LangChain 바로 쓰기 | `run(question)` 같은 우리 함수 안에서만 쓰고, 화면 코드는 이 함수를 호출해요 | 라이브러리를 바꿀 때 화면과 저장 코드까지 고쳐야 해요 | 실습 2번의 `run()` 만들기 |
| 멈추는 횟수를 정하지 않기 | 모델과 도구를 몇 번까지 호출할지 우리 코드에 적어요 | 같은 도구만 고르는 질문 하나가 모델을 수천 번 호출해요 | [4강](../161-langchain-agent)의 횟수 제한 |
| 화면에 메시지 출력하기 | 모델 호출 횟수, 걸린 시간, 토큰을 기록해요 | 느려지거나 요금이 늘어도 어느 단계 때문인지 찾지 못해요 | [7강](../164-langsmith)의 추적 |

앞의 설치 명령을 2026년 12월 21일과 2027년 1월 2일에 한 번씩 실행해 봤어요. 버전을 적은 두 패키지는 같았지만 `langchain-core`는 1.9.5 대신 1.9.8이, `langgraph`는 1.3.5 대신 1.3.6이 설치됐어요. `uv.lock`에는 이렇게 함께 설치된 패키지의 버전까지 적혀 있어요. [`--locked`](https://docs.astral.sh/uv/concepts/projects/sync/)를 붙이면 `uv.lock`이 `pyproject.toml`과 맞지 않을 때 고치지 않고 오류를 내요.

LangChain은 [호환되지 않는 변경을 2.0처럼 앞자리가 바뀌는 버전에서만 한다는 정책](https://docs.langchain.com/oss/python/release-policy)을 두고 있어요. 1.x 안에서 올리면 코드가 그대로 실행될 가능성이 크지만, 모델의 답까지 같다는 뜻은 아니에요. 그래서 올린 다음에는 평가 질문을 다시 실행해요.

### 장단점 (22쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 모델 API를 직접 호출하기 | 오가는 내용이 모두 코드에 보이고, 설치할 패키지가 적어요 | 재시도, 대화 저장, 승인 대기를 하나씩 만들어야 해요 |
| LangChain과 LangGraph 쓰기 | 모델을 바꾸기 쉽고, 승인 대기와 대화 기억 기능을 가져다 써요 | 기본값을 찾아봐야 하고, 오류 메시지가 길고, 버전을 관리해야 해요 |

### 선택 기준 (22쪽)

- 리뷰 한 건을 한 줄로 요약하는 기능은 모델을 한 번 호출하면 끝나요. `ollama.chat()`을 직접 써요.
- 도구 두세 개를 정해진 순서로 쓰는 기능도 반복문이나 일반 함수로 먼저 만들어 봐요.
- 환불 승인을 하루 넘게 기다리거나, 실행 중에 서버가 꺼져도 이어서 해야 하면 LangGraph를 써요.
- 팀에 LangChain으로 만든 코드가 이미 있으면 같은 방식을 따라요. 한 서비스 안에서도 기능마다 다르게 골라도 돼요.

프레임워크로 옮겼을 때 줄어드는 코드와 그대로 남는 일은 [에이전트 프레임워크](https://axroadmap.com/ax/agent-frameworks/)에서 더 비교해 볼 수 있어요.

## 실습

[src](./src)의 파이썬 파일 세 개를 `llm-shop` 바로 아래에 넣어요. `pyproject.toml`과 같은 위치예요. `shop_tools.py`는 도구 호출과 MCP 1강의 파일과 같으니 덮어써도 돼요. 모델의 답은 Ollama 0.40.25로 받았고, 버전과 컴퓨터가 다르면 답이 조금 달라질 수 있어요.

### 1. 직접 만든 반복문 실행하기 (3쪽)

[raw_loop.py](./src/raw_loop.py)는 도구 호출과 MCP 1강의 반복문이에요.

```bash
uv run raw_loop.py
```

```
토요일엔 수령 창구는 오전 10시부터 오후 8시까지 운영이에요. 볼펜은 5000원이에요.
```

### 2. LangChain으로 바꾸기 (4, 6~9쪽)

[lc_agent.py](./src/lc_agent.py)는 같은 도구와 모델을 `create_agent()`에 넘겨요.

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from shop_tools import get_hours, get_price

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
agent = create_agent(model, tools=[get_price, get_hours])

result = agent.invoke({"messages": [{"role": "user", "content": "토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요."}]})
for message in result["messages"]:
    print(f"[{message.type}]", message.content or message.tool_calls)
```

```bash
uv run lc_agent.py
```

```
[human] 토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요.
[ai] [{'name': 'get_hours', 'args': {'day': '주말'}, 'id': '5ef4e6b3-5f15-41ff-ad33-30c6f45e9354', 'type': 'tool_call'}, {'name': 'get_price', 'args': {'product': '볼펜'}, 'id': '79cf6b52-d6ba-4e59-86ca-10085bae9015', 'type': 'tool_call'}]
[tool] 오전 10시부터 오후 8시까지
[tool] 볼펜은(는) 5000원이에요.
[ai] 토요일엔 수령 창구는 오전 10시부터 오후 8시까지 운영이에요. 볼펜은 5000원이에요.
```

`[ai]` 줄이 두 번 나와요. 첫 번째는 글 없이 도구 두 개를 고른 답이고, 두 번째는 도구 결과를 읽고 쓴 최종 답이에요. 최종 답은 1번과 글자까지 같아요. `id`는 어떤 결과가 어떤 도구 호출의 것인지 구분하는 값이라 실행할 때마다 달라져요.

고객 화면에는 최종 답만 필요해요. `result = …` 줄부터 지우고 아래 코드를 넣으면, `raw_loop.py`의 `run()`과 똑같이 질문을 받아 답을 반환하는 함수가 돼요.

```python
def run(question: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"][-1].content


print(run("토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요."))
```

다른 파일이 `run()`만 호출하면 LangChain을 다른 라이브러리로 바꿔도 이 파일만 고치면 돼요.

### 3. 옛 예제의 오류 보기 (19쪽)

`uv run python`을 실행하고 아래 세 줄을 하나씩 입력해요.

```
>>> from langchain.chains import RetrievalQA
ModuleNotFoundError: No module named 'langchain.chains'
>>> from langchain.agents import AgentExecutor
ImportError: cannot import name 'AgentExecutor' from 'langchain.agents'
>>> from langchain.llms import Ollama
ModuleNotFoundError: No module named 'langchain.llms'
```

오류 위에 나오는 `Traceback` 줄은 빼고 옮겼어요. 예제를 찾으면 쓴 날짜와 `import` 줄부터 확인해요. 이 세 이름이 보이면 1.0 이전의 코드예요.

### 4. 안에서 실행되는 순서 보기 (11, 14쪽)

처음 받은 `lc_agent.py`의 `result = …` 줄부터 지우고 아래 코드를 넣어요.

```python
question = {"messages": [{"role": "user", "content": "토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요."}]}
for update in agent.stream(question, stream_mode="updates"):
    for node, value in update.items():
        kinds = ", ".join(m.type for m in value["messages"])
        print(f"{node:<6} → [{kinds}]")
```

```
model  → [ai]
tools  → [tool]
tools  → [tool]
model  → [ai]
```

`model`이 두 번 나왔으니 모델을 두 번 호출했어요. 질문에서 볼펜 이야기를 빼면 `tools`가 몇 줄로 줄어드는지 확인해 보세요.

### 변형: 프레임워크를 쓸지 정하기

"우리 문구"의 기능 세 가지를 놓고 직접 만들지, 프레임워크를 쓸지 이유와 함께 적어 보세요.

- 상품 리뷰를 긍정과 부정으로 나눠 저장하기
- 환불을 요청받고, 관리자가 다음 날 승인하면 이어서 처리하기
- 고객의 질문에 맞는 상품을 찾고, 재고를 확인하고, 주문까지 넣기

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `init_chat_model("ollama:모델 이름")` | 회사와 모델 이름으로 모델 객체 만들기 |
| `create_agent(model, tools=[함수, …])` | 도구를 쓰는 에이전트 만들기 |
| `agent.invoke({"messages": […]})` | 질문을 보내고 대화 전체 받기 |
| `result["messages"][-1].content` | 최종 답만 꺼내기 |
| `agent.stream(…, stream_mode="updates")` | 노드가 끝날 때마다 결과 받기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'langchain.chains'` | 1.0 이전의 예제예요 | 새 코드는 `create_agent()`로 만들고, 옛 코드를 실행해야 하면 `langchain-classic`을 설치해요 |
| ``ImportError: Initializing ChatOllama requires the langchain-ollama package. Please install it with `pip install langchain-ollama` `` | Ollama용 패키지가 없어요 | `uv add langchain-ollama`를 실행해요 |
| `TypeError: Messages.create() got an unexpected keyword argument 'seed'` (OpenAI는 `Responses.create()`) | 바꾼 회사가 `seed`를 받지 않아요 | 모델을 만드는 줄에서 `seed=7`을 지워요 |
| `httpx.ConnectError: [Errno 61] Connection refused` (리눅스는 111) | `lc_agent.py`를 실행했는데 Ollama가 꺼져 있어요 | Ollama 앱을 켜거나 다른 터미널에서 `ollama serve`를 실행해요 |
| `ConnectionError: Failed to connect to Ollama. Please check that Ollama is downloaded, running and accessible.` | `raw_loop.py`를 실행했는데 Ollama가 꺼져 있어요 | Ollama 앱을 켜거나 `ollama serve`를 실행해요 |
| ``error: Failed to spawn: `raw_loop.py` `` | 파일이 `src` 안에 있거나 다른 폴더에서 실행했어요 | 파일을 `llm-shop` 바로 아래로 옮기고 그 폴더에서 실행해요 |

## 강사용

<details>
<summary>다시 만드는 법과 출력의 출처</summary>

```bash
uv run --with ollama --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py
uv run --with ollama --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py
python3 tools/gen.py slides
node ../tools/build_player.js slides why-framework-slides.html
node ../tools/export.js slides why-framework-slides.pdf
```

- 응답은 2027년 1월 2일 GitHub Actions의 리눅스 서버(CPU 4개)에서 Ollama 0.40.25로 받았어요. 설치된 버전은 `langchain` 1.7.0, `langchain-core` 1.9.8, `langchain-ollama` 1.2.0, `langgraph` 1.3.6이에요.
- `gen_responses.py`가 `tools/out/158-01.txt`~`158-03.txt`를, `gen_slides_extra.py`가 `158-04.txt`~`158-13.txt`를 만들어요. 4번 실습의 코드는 `gen_slides_extra.py`에서 콜백을 빼고 옮긴 것이에요.
- 9,999번과 5,000번, 없는 도구를 골랐을 때의 글, `raw_loop.py`의 연결 오류는 2026년 12월 22일에 `langchain` 1.7.0과 가짜 모델로 확인했어요. `seed`의 `TypeError`는 같은 날 `langchain-anthropic` 1.9.2와 `langchain-openai` 1.8.11을 가짜 서버에 연결해 확인했고, 회사의 API는 호출하지 않았어요.
- 공식 문서는 2027년 1월 3일에 확인했어요.
- `langchain-classic`의 사용법과 LlamaIndex, Pydantic AI 같은 다른 프레임워크는 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 5강 · MCP 클라이언트와 보안](../157-mcp-client-security) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 2강 · LangChain 기초 →](../159-langchain-basics)

<!-- /curriculum:nav -->
