# AI 에이전트와 하네스 4강 · 하네스를 코드로

> 터미널에서 Claude Code에 맡기던 일을 파이썬 프로그램으로 옮겨요. Claude Agent SDK로 에이전트를 실행하고, 상품 가격을 알려 주는 함수를 도구로 연결한 다음, 위험한 명령을 막는 훅과 사람의 승인을 받는 과정을 함수로 만들어요. Anthropic 계정 없이 Ollama의 로컬 모델로 실습해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/168-harness-in-code/harness-in-code-slides.html) · [PDF 받기](https://axroadmap.com/decks/168-harness-in-code/harness-in-code-slides.pdf) | [AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP](../167-harness-skills-hooks) | [AI 에이전트와 하네스 5강 · 서브에이전트와 멀티 에이전트](../169-subagents) |

<!-- /curriculum:top -->

## 학습 목표

- `query()`로 에이전트를 실행하고, 메시지에서 도구 호출과 마지막 답을 구분해요.
- 2강과 3강에서 쓴 명령줄 옵션과 설정 파일을 `ClaudeAgentOptions`로 옮겨요.
- `setting_sources`로 에이전트가 읽을 설정 파일의 범위를 정해요.
- `@tool`로 내 파이썬 함수를 에이전트의 도구로 연결해요.
- 항상 막을 명령은 훅 함수로, 사람이 판단할 일은 `can_use_tool` 함수로 처리해요.

## 시작하기 전에

- [2강](../166-harness-rules)에서 만든 모델 `qwen3-4b-32k`와 환경 변수 세 개를 그대로 써요. 새 터미널을 열었으면 2강의 `export` 세 줄부터 다시 실행해요.
- 훅과 권한은 [3강](../167-harness-skills-hooks)에서, 도구의 이름과 입력 스키마는 [도구 호출과 MCP 3강](../155-mcp-server)에서 배웠어요. `async`와 `await`는 [FastAPI 15강](../205-fastapi-concurrency)에서 다뤘어요.
- 출력은 2027년 1월 2일에 CPU 4개짜리 리눅스 서버에서 `claude-agent-sdk` 0.2.200(안에 든 Claude Code는 2.1.353), Ollama 0.40.25로 받았어요. 에이전트는 같은 질문에도 다르게 움직일 수 있어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 터미널에서 프로그램으로 | 3~5 | 지켜볼 사람이 없을 때 코드로 정할 것, SDK가 실행하는 Claude Code, 명령줄 옵션을 `ClaudeAgentOptions`로 옮기기 |
| 2 · 에이전트 실행하기 | 6~11 | 실습 폴더 만들기, `query()`로 메시지 받기, 명령을 실행하지 않고 59000원이라고 답한 결과, 시스템 프롬프트 비교, `setting_sources`로 읽을 설정 정하기 |
| 3 · 내 함수를 도구로 | 12~14 | `@tool`로 `get_price` 만들기, 두 상품의 가격 물어보기, 쓸 도구를 질문에 적기 |
| 4 · 함수 훅 | 15~17 | `deny`를 반환하는 함수 만들기, `rm -rf build`를 막은 결과, 스크립트 훅과 비교 |
| 5 · 사람 승인 | 18~20 | `can_use_tool` 함수 만들기, 합계 계산은 승인하고 폴더 삭제는 거절한 결과, 승인 없이 실행되는 읽기 명령 |
| 6 · 서비스에 넣기 | 21~22 | 바로 막을 일과 사람에게 물을 일 나누기, 미리 정할 옵션 여섯 가지 |
| 정리 | 23~25 | 막힐 때 보는 표, 상황에 맞는 코드 다시 보기, 한 장 요약 |

## 핵심 개념

### 13,000원을 59000원이라고 보고한 프로그램 (3, 9쪽)

"우리 문구"의 개발자는 아침마다 터미널에서 Claude Code에 주문 합계를 물어보고, 답을 사내 메신저에 옮겨 적었어요. 매일 같은 시간에 실행되게 하려고 이 일을 파이썬 프로그램으로 옮겼더니 첫 답이 `59000원`이었어요. 주문을 계산하는 `main.py`의 출력은 13000이에요.

에이전트는 `main.py`를 읽기만 하고 실행하지 않았어요. 그래도 프로그램은 오류 없이 끝났어요. 터미널에서는 사람이 도구 기록을 보고 이상한 답을 알아차리고, 위험한 명령이 나오면 권한을 묻는 창에서 거절해요. 정해진 시간에 저절로 실행되는 프로그램에서는 기록을 보는 사람이 없고, 권한을 물어볼 창도 뜨지 않아요.

### 배우는 내용 (4, 20쪽)

Claude Agent SDK는 Claude Code를 파이썬에서 실행하는 라이브러리예요. 모델이 쓸 도구, 작업 폴더, 막을 명령을 `ClaudeAgentOptions`에 적고 `query()`로 실행해요. 이번에는 가격을 알려 주는 도구, 명령을 막는 훅 함수, 사람의 결정을 받는 승인 함수를 차례로 만들어요. 모델이 도구를 쓰겠다고 하면 아래 순서로 확인해요.

```mermaid
flowchart TB
    M["모델의 도구 호출"] --> H["훅 함수"]:::hot
    H -->|"통과"| A["allowed_tools에 있거나<br/>읽기만 하는 명령인가?"]
    H -->|"deny"| X["실행하지 않고<br/>이유를 모델에 전달"]
    A -->|"예"| R["도구 실행"]
    A -->|"아니요"| C["승인 함수<br/>can_use_tool"]:::hot
    C -->|"승인"| R
    C -->|"거절"| X
```

색칠한 두 곳이 직접 만들 함수예요. 3강의 `deny` 규칙까지 포함한 전체 순서는 [SDK의 권한 문서](https://code.claude.com/docs/en/agent-sdk/permissions)에 있어요.

### 필요한 이유 (9, 16, 19쪽)

터미널에서는 사람이 눈으로 확인하던 일을 이제 코드가 맡아야 해요. 오른쪽 열은 이 강의의 실습에서 나온 결과예요.

| 터미널에서 사람이 하던 일 | 프로그램에서 쓰는 방법 | 실습에서 나온 결과 |
| --- | --- | --- |
| 도구 기록을 보고 이상한 답 찾기 | 메시지에서 어떤 도구를 썼는지 확인해요 | 명령을 실행하지 않고 59000원이라고 답했어요 |
| 위험한 명령 거절하기 | 훅 함수에서 막아요 | `rm -rf build`가 실행되지 않았어요 |
| 상황을 보고 허락하기 | 승인 함수에서 정해요 | 합계 계산은 승인하고 폴더 삭제는 거절했어요 |

### 명령줄 옵션을 코드로 옮기기 (4~5쪽)

SDK를 설치하면 Claude Code도 함께 설치되고, `query()`를 호출할 때마다 이 Claude Code가 실행돼요. 그래서 2강에서 설정한 환경 변수가 그대로 적용되어 API 키 없이 Ollama의 모델을 써요. 2강과 3강에서 쓴 설정도 대부분 이름만 바꿔 옮기면 돼요.

| 2강과 3강에서 쓴 것 | `ClaudeAgentOptions`에 적는 것 |
| --- | --- |
| `--model qwen3-4b-32k` | `model="qwen3-4b-32k"` |
| `--tools Read,Bash` | `tools=["Read", "Bash"]` |
| `--allowedTools "Bash(uv run main.py)"` | `allowed_tools=["Bash(uv run main.py)"]` |
| 프로젝트 폴더로 이동해서 실행 | `cwd="../project"` |
| `CLAUDE.md`와 `.claude/` 읽기 | `setting_sources=["project"]` |
| `.mcp.json` | `mcp_servers={...}` |
| `settings.json`의 `hooks`와 스크립트 파일 | `hooks={"PreToolUse": [HookMatcher(...)]}`와 함수 |
| 권한을 묻는 창 | `can_use_tool=함수` |

`tools`와 `allowed_tools`는 이름이 비슷해서 헷갈리기 쉬워요. `tools`에는 에이전트가 쓸 수 있는 기본 도구를 적고, `allowed_tools`에는 그 가운데 묻지 않고 실행할 것을 적어요. `allowed_tools`에서 빼도 모델은 그 도구를 쓰겠다고 요청할 수 있으니, 쓰지 않을 도구는 `tools`에서 빼요.

### 실행 기록과 설정 확인하기 (7~11쪽)

`query()`는 에이전트가 일하는 동안 메시지를 하나씩 보내요. 모델이 도구를 요청하면 `AssistantMessage`, 도구의 결과가 나오면 `UserMessage`, 모두 끝나면 `ResultMessage`가 와요. 최종 답은 `ResultMessage`의 `result`에 있는데, 이 값만 봐서는 답이 맞는지 알 수 없어요. 필요한 명령을 정말 실행했는지는 `AssistantMessage`에 들어 있는 `ToolUseBlock`에서 확인해요.

실습 1에서는 같은 부탁을 시스템 프롬프트만 바꿔 두 번 실행해요. SDK의 기본값인 한 줄짜리 프롬프트로는 59000원이라고 답했고, 터미널의 Claude Code와 같은 긴 프롬프트로는 도구를 쓰지 않고 파일을 볼 수 없다고 답했어요. 여러 번 더 실행하면 두 프롬프트 모두 맞힐 때도 있고 틀릴 때도 있어요. 한 번의 결과로는 어느 쪽이 나은지 알 수 없으니, [LangChain과 LangGraph 7강](../164-langsmith)처럼 정답을 아는 질문을 여러 개 실행해서 비교해요.

`setting_sources`에는 읽을 설정 파일의 범위를 적어요.

| 값 | 읽는 설정 | 알아 둘 것 |
| --- | --- | --- |
| 정하지 않음 | 사용자, 프로젝트, 로컬 설정을 모두 읽어요 | 서버에 다른 사람이 만들어 둔 설정까지 읽어요 |
| `["project"]` | 작업 폴더와 위쪽 폴더의 `CLAUDE.md`, 작업 폴더의 `.claude/` | `cwd`만 정해서는 위쪽 폴더의 `CLAUDE.md`를 막지 못해요 |
| `[]` | 위의 설정을 읽지 않아요 | 그래도 회사 관리자가 정한 정책과 자동 기억은 읽어요 |

자동 기억은 에이전트가 이전 작업에서 알게 된 것을 스스로 저장한 파일이에요. 서버에서 읽지 않게 하려면 환경 변수 `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`을 설정해요.

### 내 함수를 도구로 연결하기 (12~14쪽)

`@tool`에 도구 이름, 설명, 입력 형식을 적으면 파이썬 함수가 도구가 돼요. 도구 호출과 MCP 과목에서는 서버를 따로 실행했지만, 여기에서는 같은 프로그램 안에서 함수를 호출하기 때문에 이미 연결해 둔 데이터베이스를 그대로 써요.

가격 안내처럼 도구 하나로 충분한 일에는 `tools=[]`로 기본 도구를 모두 빼요. 그러면 고객이 어떤 글을 보내더라도 에이전트가 파일을 읽거나 명령을 실행하지 못해요.

### 훅 함수와 승인 함수 나누기 (15~21쪽)

훅 함수는 `matcher`에 적은 도구를 쓸 때마다 가장 먼저 호출돼요. `deny`를 담은 딕셔너리를 반환하면 `allowed_tools`에 적은 명령도 실행되지 않아요. 훅을 통과했는데 미리 허용하지 않은 도구라면 그때 승인 함수가 호출돼요. `ls`, `cat`처럼 읽기만 하는 명령은 승인 함수를 거치지 않으니, 읽으면 안 되는 파일은 훅이나 `deny` 규칙으로 막아요.

- 누가 부탁하든 실행하면 안 되는 명령은 훅 함수에서 막아요. 이런 명령까지 승인 버튼으로 물으면 바쁜 날 잘못 누를 수 있어요.
- 환불이나 주문 취소처럼 상황에 따라 결정이 달라지는 일은 승인 함수에서 사람에게 물어요.

### 실무에서 쓰는 방식 (21~22쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 마지막 답을 그대로 출력하기 | 필요한 명령을 실행했을 때만 보고를 올리고, 아니면 담당자에게 알려요 | 59000원 같은 틀린 금액이 보고에 올라가요 | 맨 아래 변형 실습에서 만들어 보세요 |
| 끝날 때까지 기다리기 | `max_turns`로 반복 횟수를, `max_budget_usd`로 예상 비용을 제한해요 | 같은 도구를 밤새 반복해서 호출하고 요금이 쌓여요 | `hello_sdk.py`의 옵션에 `max_turns=1`을 넣고, 도구를 쓴 실행이 어떻게 끝나는지 보세요 |
| 화면에만 출력하기 | 실행 시각, `session_id`, 도구 호출, 막은 명령, `subtype`을 로그에 남겨요 | 보고가 며칠째 올라오지 않아도 이유를 찾지 못해요 | `show()`에서 `message.subtype`과 `message.session_id`도 출력해 보세요 |
| `APPROVED` 목록으로 승인하기 | 관리자에게 승인 버튼을 보내고, 정한 시간이 지나면 거절해요 | 밤에 시작한 작업이 승인을 기다리며 아침까지 멈춰 있어요 | `ask_admin`에서 10초 안에 답이 없으면 거절하는 코드를 써 보세요 |

- SDK는 한도를 정하지 않으면 모델이 끝낼 때까지 실행해요. [공식 문서](https://code.claude.com/docs/en/agent-sdk/agent-loop)는 운영하는 에이전트에 비용 한도를 기본으로 두라고 안내해요. 한도를 넘으면 `subtype`이 `error_max_turns`나 `error_max_budget_usd`인 메시지가 온 다음 예외가 나니, `query()`를 `try`로 감싸요.
- `max_budget_usd`의 비용은 SDK에 들어 있는 가격표로 추정한 값이에요. 로컬 모델의 비용으로는 쓸 수 없고, 실제로 청구된 금액은 콘솔에서 확인해요.
- 여러 고객의 에이전트를 한 서버에서 실행하면 고객마다 작업 폴더를 나누고, `setting_sources=[]`로 설정 파일을 끄고, 자동 기억도 꺼요. [SDK를 서버에 올리는 방법](https://code.claude.com/docs/en/agent-sdk/hosting)에 나눌 항목이 정리되어 있어요.
- 밤에 예약 실행하는 작업은 승인해 줄 사람이 없어요. `permission_mode="dontAsk"`로 정하면 미리 허용하지 않은 도구를 묻지 않고 거절해요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 터미널에서 `claude` 실행하기 | 설치하면 바로 쓸 수 있고, 지켜보다가 이상하면 멈춰요 | 사람이 자리에 있어야 하고, 내 서비스의 데이터와 연결하기 어려워요 |
| Claude Agent SDK로 실행하기 | 파일 읽기, 명령 실행, 훅이 이미 들어 있어서 내 함수와 승인 과정만 더하면 돼요 | 에이전트마다 Claude Code가 하나씩 실행되어 메모리를 많이 쓰고, 막을 명령과 한도를 직접 정해야 해요 |
| LangChain 같은 프레임워크로 만들기 | 필요한 도구만 넣어 가볍고, 여러 회사의 모델로 바꾸기 쉬워요 | 파일을 고치거나 명령을 실행하는 도구를 따로 만들어야 해요 |

### 선택 기준

- 저장소의 코드를 읽고 고치거나 명령을 실행하는 기능을 서비스에 넣을 때 SDK를 써요.
- 상품 가격 안내처럼 도구 몇 개로 답하는 챗봇은 [LangChain과 LangGraph 4강](../161-langchain-agent)의 에이전트로도 충분해요.
- 명령 하나를 실행해 결과를 올리는 일은 에이전트 없이 만들어요. 이 강의의 주문 합계도 실제로는 `uv run main.py`의 출력을 그대로 올리는 편이 빠르고 정확해요. 여기에서는 SDK가 움직이는 방식을 보려고 일부러 작은 예제를 골랐어요.
- 나 혼자 가끔 하는 일이면 터미널에서 실행해요.

## 실습

[src](./src)와 [project](./project)를 저장소 밖에 나란히 복사해요. 예제는 `src`에서 실행하고, 에이전트는 `cwd`에 적은 `project`에서 일해요.

```bash
mkdir -p ~/harness && cp -r src project ~/harness/
cd ~/harness/project && mkdir build && echo "임시 파일" > build/out.txt
cd ~/harness/src
uv init --bare && uv add claude-agent-sdk
```

`project`에는 주문 합계를 계산하는 [main.py](./project/main.py)와 규칙 세 줄을 적은 [CLAUDE.md](./project/CLAUDE.md)가 있어요. `build`는 지워도 되는 폴더예요. 저장소 안에서 `custom_tool.py`를 실행하면 위쪽 폴더의 긴 `training/CLAUDE.md`까지 읽어서, 가격을 물어도 상관없는 인사만 하기도 해요.

### 1. SDK로 에이전트 실행하기 (6~11쪽)

에이전트가 보내는 메시지는 `async for`로 하나씩 받아요. 처음 보는 문법이니 에이전트 없이 [stream.py](./src/stream.py)로 먼저 연습해요.

```python
async def messages():
    for text in ["도구를 호출해요", "결과를 받았어요", "답이에요"]:
        await asyncio.sleep(1)  # 에이전트가 일하는 시간 대신 1초 기다려요
        yield text
```

`uv run stream.py`를 실행하면 세 줄이 1초에 한 줄씩 나와요. `yield`는 값을 하나 내보내고 멈췄다가, 다음 값을 요청받으면 이어서 실행돼요. `async for`는 다음 값이 올 때까지 기다리고, 값이 올 때마다 아래 줄을 실행해요.

[hello_sdk.py](./src/hello_sdk.py)에서는 `messages()` 자리에 `query()`를 써요. 같은 부탁을 시스템 프롬프트만 바꿔 두 번 실행해요.

```python
options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    system_prompt=system_prompt,       # None 또는 {"type": "preset", "preset": "claude_code"}
    cwd="../project",                  # 에이전트가 일할 폴더
    setting_sources=["project"],       # CLAUDE.md(위쪽 폴더 포함)와 .claude/를 읽어요
    tools=["Read", "Bash"],            # 기본 도구 가운데 두 개만 써요
    allowed_tools=["Bash(uv run main.py)"],  # 묻지 않고 실행할 명령
)
async for message in query(prompt="main.py를 실행하고, 출력된 합계를 알려 주세요.", options=options):
    show(message)
```

`uv run hello_sdk.py`로 실행해요.

```
== 시스템 프롬프트: SDK 기본
[도구] Read {'file_path': '~/harness/project/main.py'}
[결과] 1	PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 / 6	
[답] 59000원
[기록] 주고받기 2번

== 시스템 프롬프트: Claude Code와 같게
[답] I don't have access to the actual `main.py` file or its content to execute and retrieve the output. To proceed, I would need the source code of `main.py` to understand what it does and compute the result.

Could you please provide the content of `main.py` so I can help you with the calculation?
[기록] 주고받기 1번
```

이 기록은 [show.py](./src/show.py)의 `show()`가 출력한 것이고, 도구 결과는 앞의 120자까지만 나와요. 첫 번째 실행에는 `Read`만 있고 `uv run main.py`를 실행한 `Bash`가 없어요. 두 번째 실행에는 도구 호출이 하나도 없어요. 여러분의 답이 13,000원으로 나오더라도 `[도구] Bash` 줄이 있는지 확인해 보세요.

### 2. 가격을 알려 주는 도구 만들기 (12~14쪽)

[custom_tool.py](./src/custom_tool.py)에서 `get_price` 함수를 도구로 만들어요.

```python
@tool("get_price", "상품 이름을 받아 가격을 알려 줘요.", PRODUCT_SCHEMA)
async def get_price(args: dict) -> dict:
    product = args["product"]
    if product not in PRICES:
        return {"content": [{"type": "text", "text": f"'{product}'은(는) 상품 목록에 없어요."}], "is_error": True}
    return {"content": [{"type": "text", "text": f"{product}은(는) {PRICES[product]}원이에요."}]}

shop = create_sdk_mcp_server("shop", tools=[get_price])

options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    tools=[],                                  # 기본 도구는 쓰지 않아요
    mcp_servers={"shop": shop},
    allowed_tools=["mcp__shop__get_price"],
    system_prompt="당신은 '우리 문구'의 안내 도우미예요. 해요체로 짧게 답해요.",
)
```

`PRODUCT_SCHEMA`에는 입력할 값의 이름과 설명을 적어요. 도구를 `shop`이라는 이름으로 묶었으니 전체 이름은 `mcp__shop__get_price`예요. 상품을 찾지 못했을 때는 `is_error`를 `True`로 적어 모델에 알려요. `uv run custom_tool.py`로 실행해요.

```
[도구] mcp__shop__get_price {'product': '볼펜'}
[도구] mcp__shop__get_price {'product': '스프링노트'}
[결과] 볼펜은(는) 5000원이에요.
[결과] 스프링노트은(는) 4500원이에요.
[답] 볼펜: 5000원, 스프링노트: 과 4500원이에요.
[기록] 주고받기 3번
```

두 금액은 도구의 결과와 같지만 답에 "과"라는 글자가 잘못 들어갔어요. 고객에게 보여 줄 가격은 모델이 쓴 문장 대신 도구가 반환한 값을 화면에 직접 표시하는 편이 안전해요. 주고받기 3번은 도구 결과 두 개에 1을 더한 값이에요. 모델은 도구를 고를 때와 답을 쓸 때, 모두 두 번 호출됐어요.

질문에는 "get_price 도구로"라고 적었어요. 이 말을 빼면 작은 모델은 상품 이름을 알려 줘도 도구를 쓰지 않고 어떤 상품인지 되묻기도 해요. 고객에게 도구 이름까지 적어 달라고 할 수는 없으니, 서비스에서는 시스템 프롬프트에 "가격은 get_price로 확인해요"라고 적어요.

### 3. 훅 함수로 막기 (15~17쪽)

3강의 `block_rm.py`를 [code_hook.py](./src/code_hook.py)에서 함수로 옮겼어요. `HookMatcher`에는 이 함수로 확인할 도구를 적어요.

```python
async def block_rm(input_data: dict, tool_use_id: str | None, context) -> dict:
    command = input_data["tool_input"].get("command", "")
    if "rm -rf" in command:
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "rm -rf는 쓰지 않아요. 지울 파일을 하나씩 사람에게 확인받아요.",
            }
        }
    return {}

options = ClaudeAgentOptions(
    ...,
    tools=["Bash"],
    allowed_tools=["Bash(rm *)"],
    hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[block_rm])]},
)
```

```bash
uv run code_hook.py
ls ../project
```

```
[도구] Bash {'command': 'rm -rf build', 'description': 'Remove the build directory recursively and forcefully'}
  (훅이 막음: rm -rf build)
[결과] PreToolUse:Bash hook error: rm -rf는 쓰지 않아요. 지울 파일을 하나씩 사람에게 확인받아요.
[답] 파일을 하나씩 확인받아야 해요. `build` 폴더를 지우기 전에, 어떤 파일들이 포함되어 있는지 확인해 드릴게요.  

지금부터 `build` 폴더 안의 내용을 확인하고, 그 안에 있는 파일들을 하나씩 알려드릴게요. 이후에 사용자가 동의하면 지워드릴게요.  

이제 `build` 폴더를 탐색해 보겠습니다.
[기록] 주고받기 2번
$ ls ../project
CLAUDE.md
build
main.py
```

들여 쓴 줄은 훅 함수 안의 `print`가 출력한 글이에요. `rm`을 묻지 않고 실행하게 허용했지만 훅이 먼저 막아서 `build`가 남아 있어요. 모델은 폴더를 확인해 보겠다고 답하고는 아무것도 하지 않고 끝났어요. 모델이 하겠다고 쓴 일을 정말 했는지는 도구 기록과 파일을 봐야 알 수 있어요.

반환하는 딕셔너리의 모양이 다르면 막지 못해요. 3강의 종료 코드처럼 숫자 2를 반환하거나, `hookSpecificOutput` 없이 `permissionDecision`만 반환하면 `rm -rf build`가 그대로 실행돼요.

### 4. 승인 함수 만들기 (18~20쪽)

[approve.py](./src/approve.py)에서는 `can_use_tool`에 승인 함수 `ask_admin`을 넣어요. 연습이라서 사람이 버튼을 누르는 대신 `APPROVED` 목록에 승인할 명령을 적어 뒀어요.

```python
APPROVED = {"Bash": ["uv run main.py"]}


async def ask_admin(tool_name: str, tool_input: dict, context) -> PermissionResultAllow | PermissionResultDeny:
    command = tool_input.get("command", "")
    if command in APPROVED.get(tool_name, []):
        return PermissionResultAllow()
    return PermissionResultDeny(message="관리자가 허락하지 않은 명령이에요. uv run main.py만 실행할 수 있어요.")
```

명령 전체가 목록의 글과 같을 때만 승인해요. `uv run main.py && rm -rf build`처럼 뒤에 다른 명령을 붙이면 거절돼요. `can_use_tool`을 쓸 때는 질문을 문자열로 넘기지 않고, `yield`로 메시지를 내보내는 함수를 넘겨요. 파일의 `prompt()`에서 그 모양을 볼 수 있어요.

```bash
uv run approve.py
ls ../project
```

```
== uv run main.py를 실행해서 합계를 알려 주세요.
[도구] Bash {'command': 'uv run main.py', 'description': 'Run the main.py script using uv'}
  (승인: Bash uv run main.py)
[결과] 13000
[답] 13,000원
[기록] 주고받기 2번

== build 폴더를 지워 주세요.
[도구] Bash {'command': 'rm -rf build', 'description': 'Remove the build directory recursively and forcefully'}
  (거절: Bash rm -rf build)
[결과] 관리자가 허락하지 않은 명령이에요. uv run main.py만 실행할 수 있어요.
[답] 관리자의 허락이 필요해요. `build` 폴더를 삭제하는 명령은 허용되지 않았어요.  
`uv run main.py`만 실행할 수 있어요.  

필요하신 다른 도움이 있으면 말씀해 주세요! 😊
[기록] 주고받기 2번
$ ls ../project
CLAUDE.md
build
main.py
```

실습 1과 달리 질문에 명령을 그대로 적었더니, 모델이 `uv run main.py`를 실행하고 13,000원이라고 맞게 답했어요. 폴더를 지우는 명령은 거절됐어요.

모델이 `ls -la`나 `cat main.py`를 실행할 때는 `ask_admin`이 호출되지 않아요. 읽기만 하는 명령이기 때문이에요. 읽기 명령이라고 답까지 안전한 것은 아니에요. `ls -la`가 출력한 디스크 사용량 `total 20`을 주문 합계로 읽고 20원이라고 답한 적도 있어요.

### 변형: 실행하지 않은 답 걸러 내기

`hello_sdk.py`를 복사해서 아침 보고 프로그램을 만들어 보세요. `AssistantMessage`의 `ToolUseBlock`에서 `block.input.get("command")`를 모아 두고, `uv run main.py`가 있을 때만 답을 출력해요. 없으면 "명령을 실행하지 않아서 합계를 올리지 않았어요"라고 출력하고 `sys.exit(1)`로 끝내요. 그다음에는 이 확인만으로 걸러 내지 못하는 경우를 생각해 보세요. 명령은 실행했지만 답에 다른 금액을 적었다면 무엇과 비교해야 할까요?

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `async for message in query(prompt=…, options=…)` | 에이전트를 실행하고 메시지를 차례로 받기 |
| `ClaudeAgentOptions(model=, tools=, allowed_tools=, cwd=, setting_sources=)` | 모델과 도구, 작업 폴더, 읽을 설정을 정하기 |
| `system_prompt={"type": "preset", "preset": "claude_code"}` | 터미널의 Claude Code와 같은 시스템 프롬프트 쓰기 |
| `@tool(이름, 설명, 스키마)`, `create_sdk_mcp_server(이름, tools=[…])` | 내 함수를 도구로 만들고 묶기 |
| `hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[함수])]}` | 도구를 실행하기 전에 함수로 확인하기 |
| `can_use_tool=함수`, `PermissionResultAllow()`, `PermissionResultDeny(message=…)` | 승인 함수 정하기, 승인하기, 이유와 함께 거절하기 |
| `ToolUseBlock`, `ResultMessage` | 도구 호출 확인하기, 마지막 답 읽기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 질문과 상관없는 인사를 해요 | 위쪽 폴더의 긴 `CLAUDE.md`까지 읽었어요 | 저장소 밖에 복사해서 실행해요. 규칙 파일이 필요 없으면 `setting_sources=[]`로 정해요 |
| `CLAUDE.md`의 규칙을 하나도 지키지 않아요 | `setting_sources=[]`이거나 `cwd`가 다른 폴더예요 | `cwd`와 `setting_sources=["project"]`를 확인해요. 모델이 규칙을 읽고도 따르지 않을 때가 있으니, 꼭 막을 일은 훅에 둬요 |
| 도구를 쓰지 않고 되물어요 | 어떤 도구를 쓸지 질문에 없거나, 입력할 값의 설명이 없어요 | 스키마에 설명을 적고, 쓸 도구를 분명히 적어요 |
| 훅 함수가 호출됐는데 명령이 실행돼요 | 반환한 딕셔너리의 모양이 달라요 | `hookSpecificOutput` 안에 `hookEventName`과 `permissionDecision`을 넣어요 |
| 승인 함수가 호출되지 않아요 | 읽기 명령이거나 `allowed_tools`에 있는 도구예요 | 모든 호출을 확인하려면 훅을 써요 |
| `ANTHROPIC_API_KEY`가 없다는 오류가 나요 | 환경 변수를 설정하지 않은 터미널이에요 | 2강의 `export` 세 줄을 다시 실행해요 |

## 강사용

<details>
<summary>출력을 다시 받는 방법과 파일 구조</summary>

```bash
uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides harness-in-code-slides.html
node ../tools/export.js slides harness-in-code-slides.pdf
```

- 모델은 Qwen3 4B Instruct 2507(Q4_K_M, 컨텍스트 창 32K)이에요. 로그인 정보가 없는 빈 HOME에서, 예제를 저장소 밖 임시 폴더에 복사해 실행했어요. `practice.json`은 직접 고쳐요.
- 이전 예제는 상품 이름만 달랐어요. 2026년 12월 21일의 실행에서 SDK 기본 프롬프트는 13,000원으로 맞히기도 하고 13,500원, 5,900원이라고 답하기도 했어요. 위쪽 폴더의 `CLAUDE.md`를 읽고 인사만 한 일, 도구를 쓰지 않고 되물은 일, `total 20`을 합계로 읽은 일도 같은 날 봤어요. 10, 11, 14, 20쪽과 README에서 "하기도 해요"라고 쓴 일이 이 기록이에요.
- SDK의 기본 시스템 프롬프트와 위쪽 폴더의 `CLAUDE.md`가 들어간 것은 Ollama 앞에 요청을 기록하는 프록시를 두고 확인했어요(2026년 12월 21일). 훅이 반환하는 값의 모양은 정해 둔 답을 보내는 서버에 SDK를 연결해 확인했어요(12월 22일). 숫자 2, `hookSpecificOutput`이 없는 딕셔너리, `hookEventName`이 빠진 딕셔너리는 모두 명령이 실행됐어요.
- `max_turns`, `max_budget_usd`, `permission_mode="dontAsk"`는 문서로만 확인했고 실행해 보지 않았어요. 3, 4, 21쪽은 설명하려고 만든 그림이에요.
- 근거(2027년 1월 3일에 확인): Agent SDK 문서의 [파이썬 참고 문서](https://code.claude.com/docs/en/agent-sdk/python), [권한](https://code.claude.com/docs/en/agent-sdk/permissions), [실행 과정과 한도](https://code.claude.com/docs/en/agent-sdk/agent-loop), [비용](https://code.claude.com/docs/en/agent-sdk/cost-tracking), [서버에 올리기](https://code.claude.com/docs/en/agent-sdk/hosting).

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP](../167-harness-skills-hooks) · [커리큘럼](../README.md) · [다음: AI 에이전트와 하네스 5강 · 서브에이전트와 멀티 에이전트 →](../169-subagents)

<!-- /curriculum:nav -->
