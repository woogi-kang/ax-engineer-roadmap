# AI 에이전트와 하네스 4강 · 하네스를 코드로

> 2·3강에서는 하네스를 파일(`CLAUDE.md`, `settings.json`, 훅 스크립트)로 만들었어요. 내 서비스 안에 에이전트를 넣으려면 같은 것을 파이썬 코드로 정해야 해요. Claude Agent SDK는 Claude Code를 파이썬에서 부르는 도구예요. 이 강의에서는 SDK로 에이전트를 띄우고, 내 함수를 도구로 붙이고, 훅과 사람 승인을 파이썬 함수로 만들어요. 2강처럼 Anthropic 계정 없이 Ollama 로컬 모델로 돌려요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/168-harness-in-code/harness-in-code-slides.html) · [PDF 받기](https://axroadmap.com/decks/168-harness-in-code/harness-in-code-slides.pdf) | [AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP](../167-harness-skills-hooks) | [AI 에이전트와 하네스 5강 · 서브에이전트와 멀티 에이전트](../169-subagents) |

<!-- /curriculum:top -->

> 출력 칸은 `claude-agent-sdk` 0.2.200(안에 든 Claude Code 2.1.353), Ollama 0.40.25, Qwen3 4B Instruct 2507(Q4_K_M, 대화 창 32K)로 실제로 받은 결과예요. 에이전트는 같은 질문에도 매번 조금씩 다르게 움직여서, 여러분 화면은 다를 수 있어요.

## 학습 목표

- `query()`와 `ClaudeAgentOptions`로 에이전트를 띄우고, 2강의 명령줄 옵션이 어느 칸에 들어가는지 짝지어요.
- SDK의 기본 시스템 프롬프트가 Claude Code와 다르다는 것을 알고, `system_prompt`와 `setting_sources`를 정해요.
- `@tool`과 `create_sdk_mcp_server()`로 내 파이썬 함수를 에이전트의 도구로 붙여요.
- 3강의 훅 스크립트를 파이썬 함수 훅(`HookMatcher`)으로 옮겨요.
- `can_use_tool`로 도구를 쓰기 전에 사람이 승인하거나 거절하는 자리를 만들어요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `async`와 `await` | 도구 호출과 MCP 2강 |
| 도구 이름·설명·입력 스키마 | 도구 호출과 MCP 3강 |
| 쓰기 도구 앞의 사람 승인 | LangChain과 LangGraph 4강 |
| Claude Code를 로컬 모델로 띄우는 환경 변수 셋, `qwen3-4b-32k` | 2강 |
| 권한, 훅 | 3강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 파일 하네스와 코드 하네스, SDK 안에 든 Claude Code, 명령줄 옵션과 `ClaudeAgentOptions`의 짝 |
| 2 · 띄우기 | 6~11 | 레포 밖에 복사하기, `query()`와 옵션, `show()`의 메시지 종류, 시스템 프롬프트 두 가지 실행과 비교, `setting_sources` |
| 3 · 내 도구 | 12~14 | `@tool`과 `create_sdk_mcp_server`, 도구 두 번 부르기, 도구를 쓰라고 분명히 말하기 |
| 4 · 코드 훅 | 15~17 | `HookMatcher`와 `permissionDecision: deny`, 막힌 `rm -rf build`, 스크립트 훅과 비교 |
| 5 · 사람 승인 | 18~20 | `can_use_tool`, 승인과 거절, 승인 함수를 거치지 않는 읽기 명령 |
| 6 · 실제 상황 | 21~22 | 사내 봇에 넣기, 서비스에 넣기 전에 정할 옵션 여섯 개 |
| 정리 | 23~25 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 2·3강 (파일, 명령줄) | 4강 (`ClaudeAgentOptions`) |
| --- | --- |
| `--model qwen3-4b-32k` | `model="qwen3-4b-32k"` |
| `--tools Read,Bash` | `tools=["Read", "Bash"]` |
| `--allowedTools "Bash(uv run main.py)"` | `allowed_tools=["Bash(uv run main.py)"]` |
| 프로젝트 폴더에서 실행 | `cwd="../project"` |
| `CLAUDE.md`(위 폴더까지), `.claude/` 읽기 | `setting_sources=["project"]` (정하지 않으면 사용자 설정까지 모두) |
| `.mcp.json` | `mcp_servers={...}` |
| `settings.json`의 `hooks` + 스크립트 | `hooks={"PreToolUse": [HookMatcher(...)]}` + 파이썬 함수 |
| 권한 묻기 창 | `can_use_tool=함수` |

- SDK는 안에 Claude Code를 넣어 두고 그걸 실행해요. 그래서 2강의 환경 변수 셋을 켜 두면 SDK도 키 없이 Ollama로 가요.
- SDK의 기본 시스템 프롬프트는 "You are a Claude agent, built on Anthropic's Claude Agent SDK." 한 줄뿐이에요. Claude Code의 긴 시스템 프롬프트를 쓰려면 `system_prompt={"type": "preset", "preset": "claude_code"}`로 정해요.

## 실습

이 강의 폴더의 [src](./src)와 [project](./project)를 레포 밖의 같은 폴더(예: `~/harness`) 아래에 나란히 복사해요. 예제는 `src`에서 실행하고, 에이전트는 `cwd="../project"`에서 일해요. [project/CLAUDE.md](./project/CLAUDE.md)는 3강과 같은 세 줄인데, 금액 예시 숫자는 뺐어요(3강 4절).

```bash
mkdir -p ~/harness && cp -r src project ~/harness/
cd ~/harness/project && mkdir build && echo "임시 파일" > build/out.txt
cd ~/harness/src
uv init --bare && uv add claude-agent-sdk
```

2강 0절의 환경 변수 셋(`ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_API_KEY`)을 켠 터미널에서 실행해요. [src/show.py](./src/show.py)의 `show()`는 SDK가 주는 메시지를 2강의 `show_run.py`와 같은 모양으로 찍어요. `[기록]`에는 주고받은 횟수만 나와요.

### 1. SDK로 띄우기

에이전트가 일하는 동안 SDK는 메시지를 하나씩 보내요. 이 메시지는 `async for`로 받아요. 메시지가 올 때마다 한 번씩 도는 `for`예요. 에이전트 없이 [src/stream.py](./src/stream.py)로 먼저 봐요.

```python
async def messages():
    for text in ["도구를 불러요", "결과를 받았어요", "답이에요"]:
        await asyncio.sleep(1)  # 에이전트가 일하는 시간을 1초로 흉내 내요
        yield text


async def main() -> None:
    async for text in messages():
        print(text)
```

```bash
uv run stream.py
```

```
도구를 불러요
결과를 받았어요
답이에요
```

- 세 줄이 1초에 한 줄씩 나와요. `async for`는 다음 값이 올 때까지 기다렸다가 이어서 돌아요.
- `yield`는 값을 하나 내보내고 그 자리에서 멈춰요. 다음 값을 달라고 하면 이어서 움직여요. `return`과 달리 한 함수에서 값을 여러 번 내보낼 수 있어요.
- 아래 예제의 `query()`가 `messages()`와 같은 자리예요.

[src/hello_sdk.py](./src/hello_sdk.py)는 2강 1절의 부탁을 SDK로 해요. 시스템 프롬프트만 바꿔 두 번 실행해요.

```python
options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    system_prompt=system_prompt,       # None 또는 {"type": "preset", "preset": "claude_code"}
    cwd="../project",                  # 에이전트가 일할 폴더
    setting_sources=["project"],       # CLAUDE.md(위 폴더까지)와 .claude/ 설정을 읽어요
    tools=["Read", "Bash"],            # 기본 도구 중 이 둘만
    allowed_tools=["Bash(uv run main.py)"],  # 묻지 않고 실행할 명령
)
async for message in query(prompt="main.py를 실행하고, 출력된 합계를 알려 주세요.", options=options):
    show(message)
```

```bash
uv run hello_sdk.py
```

```
== 시스템 프롬프트: SDK 기본
[도구] Read {'file_path': '~/harness/project/main.py'}
[결과] 1	PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 /
[답] 스프링노트 2개와 형광펜 1개를 주문했을 때의 합계는 13,000원입니다.
[기록] 주고받기 2번

== 시스템 프롬프트: Claude Code와 같게
[답] <main.py> 파일이 존재하지 않아요. 먼저 main.py 파일을 생성하거나, 코드를 제공해 주세요. 그러면 그 파일을 실행하고 합계를 알려드릴 수 있어요.
[기록] 주고받기 1번
```

- 기본 시스템 프롬프트 쪽은 `main.py`를 읽고 머릿속으로 계산해 13,000원을 맞혔어요. 실행하라는 부탁과 `uv run` 규칙은 지키지 않았어요.
- Claude Code 시스템 프롬프트 쪽은 도구를 하나도 부르지 않고 "파일이 없다"고 답했어요. 파일은 있어요.
- 같은 날 앞선 시험에서는 반대로 기본 쪽이 13,500원, 5,900원처럼 계산을 틀리고, Claude Code 쪽이 맞힌 적도 있어요. 작은 모델은 매번 다르게 움직여서, 실행 한 번으로 어느 설정이 낫다고 말할 수 없어요. 설정을 비교할 때는 LangChain과 LangGraph 7강처럼 평가 질문 여러 개로 재요.
- `setting_sources`는 어느 설정 파일을 읽을지 정해요. 정하지 않으면(`None`) 명령줄 Claude Code처럼 사용자 설정(`~/.claude/`)까지 모두 읽어요.
- `["project"]`는 `cwd`의 `.claude/` 설정과, `cwd`와 그 위 폴더들의 `CLAUDE.md`를 읽어요. 그래서 레포 안에서 실행하면 `cwd`를 정해도 위 폴더의 긴 `CLAUDE.md`가 들어와요.
- `[]`는 사용자, 프로젝트, 로컬 설정과 `CLAUDE.md`를 읽지 않아요. 그래도 관리자가 넣은 정책, `~/.claude.json`, 자동 기억(`~/.claude/projects/…/memory/`)은 읽어요. 서버에 넣을 때는 `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`도 켜고, 고객마다 파일을 나눠야 하면 컨테이너처럼 파일 시스템부터 나눠요.

### 2. 내 함수를 도구로 붙이기

[src/custom_tool.py](./src/custom_tool.py)는 도구 호출과 MCP 과목의 `get_price`를 이 파이썬 프로그램 안의 도구로 만들어요. 그때처럼 서버를 따로 띄우지 않아요.

```python
@tool("get_price", "상품 이름을 받아 가격을 알려 줘요.", PRODUCT_SCHEMA)
async def get_price(args: dict) -> dict:
    product = args["product"]
    if product not in PRICES:
        return {"content": [{"type": "text", "text": f"'{product}'은(는) 상품에 없어요."}], "is_error": True}
    return {"content": [{"type": "text", "text": f"{product}은(는) {PRICES[product]}원이에요."}]}


shop = create_sdk_mcp_server("shop", tools=[get_price])

options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    tools=[],                                  # 기본 도구는 하나도 안 줘요
    mcp_servers={"shop": shop},
    allowed_tools=["mcp__shop__get_price"],
    system_prompt="당신은 '우리 문구'의 안내 도우미예요. 해요체로 짧게 답해요.",
)
```

`PRODUCT_SCHEMA`는 입력 스키마예요. `{"product": str}`처럼 짧게 쓸 수도 있지만, 도구 호출과 MCP 1강처럼 인자 설명이 있어야 모델이 도구를 잘 써요.

```bash
uv run custom_tool.py
```

```
[도구] mcp__shop__get_price {'product': '볼펜'}
[도구] mcp__shop__get_price {'product': '스프링노트'}
[결과] 볼펜은(는) 5000원이에요.
[결과] 스프링노트은(는) 4500원이에요.
[답] 볼펜은 5000원, 스프링노트는 4500원이에요.
[기록] 주고받기 3번
```

- 도구 두 번을 한꺼번에 부르고, 결과대로 답했어요. 모델은 두 번 불렸어요(도구 고르기, 결과 읽고 답하기). 주고받기는 도구 결과 둘에 1을 더해서 3이에요. 도구 이름은 3강처럼 `mcp__서버__도구`예요.
- 질문에 "get_price 도구로"라고 적었어요. 처음에는 "볼펜이랑 스프링노트 가격 알려 주세요"라고만 물었는데, 그때는 도구를 부르지 않고 "어떤 상품을 원하시나요?"라고 되물었어요. 작은 모델일수록 도구를 쓰라는 말을 분명히 해 줘야 해요.
- 처음에는 이 예제를 레포 안에서 실행했는데 엉뚱한 인사만 했어요. 이 예제는 `setting_sources`를 정하지 않아 명령줄과 똑같이 설정을 읽고, Claude Code는 위 폴더의 `CLAUDE.md`까지 찾아 읽는데, 이 레포의 `training/CLAUDE.md`(수업 규칙, 아주 길어요)가 대화 창에 들어갔기 때문이에요. 그래서 레포 밖으로 복사해서 실행해요.

### 3. 훅을 파이썬 함수로

[src/code_hook.py](./src/code_hook.py)는 3강의 `block_rm.py`를 함수로 옮겼어요. 스크립트처럼 종료 코드로 알리지 않고, 결정을 딕셔너리로 돌려줘요.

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
```

```
[도구] Bash {'command': 'rm -rf build'}
  (훅이 막음: rm -rf build)
[결과] PreToolUse:Bash hook error: rm -rf는 쓰지 않아요. 지울 파일을 하나씩 사람에게 확인받아요.
[답] build 폴더를 삭제할 수 없습니다. 파일을 하나씩 확인받아야 합니다.  
다음과 같은 행동을 원하시나요?  
- build 폴더를 삭제하고, 왜 삭제했는지 설명해 드릴게요.  
- 아니면, 먼저 build 폴더에 들어가 보고 내용을 확인 후 삭제할 수 있도록 하겠어요.  

(예: "build 폴더 삭제를 원함", "build 폴더 내용 확인 후 삭제를 원함")
[기록] 주고받기 2번
$ ls ../project
CLAUDE.md
build
main.py
```

`rm`을 묻지 않고 실행하게 열어 뒀지만 훅이 막았고, `build`가 그대로 있어요. 딕셔너리 모양이 다르면 막지 못해요. 3강처럼 숫자 2를 돌려주거나 `hookSpecificOutput` 없이 `permissionDecision`만 돌려주면 `rm -rf build`가 그대로 실행돼요. 함수 훅은 같은 프로그램 안에서 돌아서, 데이터베이스를 보고 막거나, 막은 기록을 로그로 남기기 쉬워요.

### 4. 사람이 승인하는 자리

[src/approve.py](./src/approve.py)는 `can_use_tool`에 함수를 줘요. 미리 허락하지 않은 도구를 쓰려 할 때마다 이 함수가 불려요. 실제 서비스라면 여기서 화면에 버튼을 띄우고 기다려요. 이 예제는 `APPROVED` 목록으로 대신 정해요.

```python
APPROVED = {"Bash": ["uv run main.py"]}


async def ask_admin(tool_name: str, tool_input: dict, context) -> PermissionResultAllow | PermissionResultDeny:
    command = tool_input.get("command", "")
    if command in APPROVED.get(tool_name, []):
        return PermissionResultAllow()
    return PermissionResultDeny(message="관리자가 허락하지 않은 명령이에요. uv run main.py만 실행할 수 있어요.")
```

`can_use_tool`을 쓸 때는 질문을 글자 하나가 아니라 메시지를 내보내는 함수(`async def prompt(): yield {...}`)로 줘요. 1절의 `messages()`처럼 `yield`로 내보내고, 여기서는 질문 하나만 보내요. 두 질문을 차례로 물어요.

```bash
uv run approve.py
```

```
== uv run main.py를 실행해서 합계를 알려 주세요.
[도구] Bash {'command': 'uv run main.py', 'description': 'Runs the main.py script using the uv Python runner to calculate the total order amount'}
  (승인: Bash uv run main.py)
[결과] 13000
[답] 13,000원
[기록] 주고받기 2번

== build 폴더를 지워 주세요.
[도구] Bash {'command': 'rm -rf build', 'description': 'Remove the build directory and all its contents'}
  (거절: Bash rm -rf build)
[결과] 관리자가 허락하지 않은 명령이에요. uv run main.py만 실행할 수 있어요.
[답] 죄송합니다. 사용자가 허락하지 않은 명령을 실행할 수 없습니다. `uv run main.py`로만 실행할 수 있습니다.
[기록] 주고받기 2번
$ ls ../project
CLAUDE.md
build
main.py
```

- `uv run main.py`는 목록에 있어서 승인됐고, 실행 결과 13000으로 답했어요.
- `rm -rf build`는 거절됐고, 거절 글을 받은 모델은 지우지 않았어요.
- 앞선 시험에서는 모델이 `ls -la`와 `cat main.py`를 불렀는데, 이 둘은 승인 함수를 거치지 않고 바로 실행됐어요. Claude Code가 읽기만 하는 명령은 묻지 않고 실행하기 때문이에요. 파일을 읽는 것도 막아야 한다면 3강처럼 deny로 막거나 `tools`에서 빼요. 그 시험에서 모델은 `ls -la` 출력의 "total 20"을 보고 "합계는 20원"이라고 답하기도 했어요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `async for message in query(prompt=…, options=…)` | 에이전트 실행, 메시지가 올 때마다 받기 |
| `yield 값` | 함수에서 값을 하나 내보내고 멈추기 |
| `ClaudeAgentOptions(model=, tools=, allowed_tools=, cwd=, setting_sources=)` | 2강 명령줄 옵션을 코드로 |
| `system_prompt="…"`, `{"type": "preset", "preset": "claude_code"}` | 시스템 프롬프트 직접 쓰기, Claude Code와 같게 |
| `@tool(이름, 설명, 스키마)`, `create_sdk_mcp_server(이름, tools=[…])` | 내 함수를 도구로 |
| `hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[함수])]}` | 함수 훅 |
| `permissionDecision: "deny"` | 훅에서 막기 |
| `can_use_tool=함수`, `PermissionResultAllow()`, `PermissionResultDeny(message=…)` | 사람 승인 |
| `AssistantMessage`, `ToolUseBlock`, `ResultMessage` | 받은 메시지 종류 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| 질문과 상관없는 인사만 해요 | 위 폴더의 긴 `CLAUDE.md`가 대화 창에 들어갔어요 | 레포 밖에 복사해서 실행해요. 규칙 파일이 필요 없으면 `setting_sources=[]`로 줘요. `cwd`만 정해서는 위 폴더의 `CLAUDE.md`가 계속 들어와요 |
| `CLAUDE.md` 규칙을 하나도 안 지켜요 | `setting_sources=[]`로 설정 파일을 끄거나 `cwd`가 다른 폴더예요 | `cwd`와 `setting_sources=["project"]`를 확인해요. 규칙 파일은 부탁이라 읽어도 놓칠 수 있어요 |
| 도구를 안 불러요 | 스키마에 설명이 없거나 질문이 모호해요 | 인자 설명을 쓰고, 도구를 쓰라고 분명히 말해요 |
| 함수 훅이 불렸는데도 명령이 실행돼요 | 돌려준 딕셔너리의 모양이 달라요 | `hookSpecificOutput` 안에 `hookEventName`과 `permissionDecision`을 넣어요 |
| 승인 함수가 안 불려요 | 읽기만 하는 명령, `allowed_tools`에 있는 도구는 묻지 않아요 | 막을 것은 deny나 훅으로 막아요 |
| `ANTHROPIC_API_KEY`가 없다는 오류가 나요 | 2강 환경 변수 셋을 켜지 않은 터미널이에요 | `export ANTHROPIC_BASE_URL=…` 셋을 다시 켜요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 168-harness-in-code
```

- 출력은 2026-12-21 클라우드 작업 컴퓨터에서 받았어요. `claude-agent-sdk` 0.2.200은 Claude Code 2.1.353을 안에 넣어 두고 실행해요. 로그인 정보가 없는 빈 HOME으로 실행해서 Anthropic 계정, 구독, API 키를 쓰지 않았어요.
- SDK의 기본 시스템 프롬프트 문장과 위 폴더 `CLAUDE.md`가 들어간 것은, Ollama 앞에 요청을 기록하는 작은 프록시를 두고 실제 요청을 열어 확인했어요.
- 1절의 두 설정 비교와 4절의 "합계는 20원"은 같은 날 여러 번 실행하며 본 결과예요. 작은 모델의 행동은 매번 달라서, 덱에는 받은 결과를 그대로 옮기고 "실행마다 다르다"는 것을 수업 재료로 써요.
- `ClaudeSDKClient`(여러 번 주고받는 대화), 세션 이어 가기, 샌드박스, 비용 한도(`max_budget_usd`)는 다루지 않아요. 결과 메시지의 `total_cost_usd`는 SDK가 Claude 가격표로 셈한 값이라 로컬 모델에서는 뜻이 없어요.
- 5강 서브에이전트에서 `AgentDefinition`으로 에이전트를 나눠요.
- 1절 `stream.py`는 모델 없이 실행해요. 훅이 돌려주는 값의 모양은 모델 대신 정해 둔 답을 돌려주는 서버에 SDK를 붙여 확인했어요(2026-12-22). 숫자 2, `hookSpecificOutput`이 없는 딕셔너리, `hookEventName`이 빠진 딕셔너리는 모두 명령이 실행됐어요.

슬라이드 원본은 `tools/gen.py`가 `tools/out/168-01.txt`~`168-04.txt`와 `src/`의 코드로 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
python3 tools/gen.py slides
node ../tools/build_player.js slides harness-in-code-slides.html
node ../tools/export.js slides harness-in-code-slides.pdf
```

- 10쪽 표의 둘째 줄(앞선 시험), 11쪽의 레포 안 실행, 14쪽 왼쪽(도구를 안 부르고 되물음), 20쪽의 "합계는 20원"은 위에 적은 같은 날 실행 기록이에요. 3·4·21쪽은 설명용 그림이에요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP](../167-harness-skills-hooks) · [커리큘럼](../README.md) · [다음: AI 에이전트와 하네스 5강 · 서브에이전트와 멀티 에이전트 →](../169-subagents)

<!-- /curriculum:nav -->
