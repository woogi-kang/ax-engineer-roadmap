# AI 에이전트와 하네스 5강 · 서브에이전트와 멀티 에이전트

> 큰 일을 에이전트 하나에 맡기면 읽은 파일과 도구 결과가 대화 창에 쌓여서 금방 차요. 서브에이전트는 일 하나를 자기만의 대화 창에서 끝내고 결과만 돌려주는 에이전트예요. 이 강의에서는 가격표를 읽기만 하는 서브에이전트를 만들어 Claude Code가 일을 맡기게 하고, 혼자 할 때와 맡길 때의 토큰을 비교하고, 일을 넘길 때 권한을 줄이는 방법과 그 한계를 실제 실행으로 봐요. 2강처럼 Anthropic 계정 없이 Ollama 로컬 모델로 돌려요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/169-subagents/subagents-slides.html) · [PDF 받기](https://axroadmap.com/decks/169-subagents/subagents-slides.pdf) | [AI 에이전트와 하네스 4강 · 하네스를 코드로](../168-harness-in-code) | [LLM 운영 1강 · 비용과 토큰](../170-llm-cost) |

<!-- /curriculum:top -->

> 출력 칸은 Claude Code 2.1.353, `claude-agent-sdk` 0.2.200, Ollama 0.40.25, Qwen3 4B Instruct 2507(Q4_K_M, 대화 창 32K)로 실제로 받은 결과예요. 에이전트는 같은 질문에도 매번 조금씩 다르게 움직여서, 여러분 화면은 다를 수 있어요.

## 학습 목표

- `.claude/agents/이름.md`로 서브에이전트를 만들고, `tools`로 쓸 수 있는 도구를 줄여요.
- 에이전트 하나가 혼자 할 때와 서브에이전트에게 맡길 때 무엇이 어느 대화 창에 들어가는지 실행 기록으로 확인해요.
- 일을 넘길 때 권한을 줄이는 것이 받는 쪽만 묶는다는 것을 알고, 부르는 쪽의 권한도 함께 정해요.
- 서브에이전트의 보고를 그대로 믿지 않고 확인하는 까닭을 말해요.
- 나눌 때와 나누지 않을 때를 기준을 들어 정해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 워크플로 네 가지, 일을 나눠 보내기 | 1강 |
| 대화 창이 차는 것, 토큰 세기 | 2강 |
| 권한(`allow`, `deny`), 도구 줄이기 | 3강 |
| `ClaudeAgentOptions`, `show.py` | 4강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 대화 창이 차는 일, 서브에이전트 한 장 그림, 라떼 가격이 다른 두 파일 |
| 2 · 서브에이전트 만들기 | 6~8 | `.claude/agents/price-checker.md`의 `tools`와 `model: inherit`, 보고를 받고 답하게 하는 설정과 모델 이름, `(서브)` 표시 |
| 3 · 혼자와 맡기기 | 9~13 | 혼자 할 때, 맡길 때, 어느 대화 창에 무엇이 쌓이나, 입력 합계 5,418과 8,442, 나눌 때와 나누지 않을 때 |
| 4 · 권한 줄이기 | 14~15 | 읽기 담당에게 고치게 했더니 메인이 직접 고친 장면, 메인 쪽에서 막기 |
| 5 · 코드로 정하기 | 16~18 | `AgentDefinition`, 레몬 에이드까지 다르다는 틀린 보고, 보고에 근거 적기 |
| 6 · 나눌까 말까 | 19~20 | 여러 에이전트가 함께 일하는 세 모양, 이 과목에서 걸어온 길 |
| 정리 | 21~23 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **서브에이전트**: 부르는 쪽(메인 에이전트)이 `Agent` 도구로 만드는 에이전트예요. 자기 대화 창에서 파일을 읽고 도구를 쓴 뒤, 마지막 보고만 메인에게 돌려줘요. 메인의 대화 창에는 그 보고만 들어가요.
- **나눠 맡기기(orchestrator-workers)**: 메인이 일을 쪼개 여러 담당에게 넘기고 결과를 모으는 모양이에요. 1강 워크플로는 코드가 나누고, 이 강의는 모델이 나눠요.
- **권한 줄이기**: 받는 쪽에는 그 일에 필요한 도구만 줘요. 가격을 확인하는 담당에게 고치는 도구는 필요 없어요.

| 나누면 좋은 때 | 나누지 않는 게 나은 때 |
| --- | --- |
| 읽을 파일이 많아 메인 대화 창이 찰 때 | 파일 두세 개로 끝나는 일 |
| 서로 상관없는 조사를 따로 맡길 수 있을 때 | 앞 단계 결과를 보고 바로 다음을 정해야 할 때 |
| 담당마다 권한을 다르게 주고 싶을 때 | 메인이 세부 내용을 직접 봐야 판단할 수 있을 때 |

### 더 깊이 보기

[멀티 에이전트](https://axroadmap.com/ax/multi-agent/) 글에서는 에이전트를 나눌지 다섯 질문으로 판단하고, 나눈 에이전트끼리 주고받을 내용과 권한을 정해요.

## 실습

이 강의 폴더의 [project](./project)와 [src](./src)를 레포 밖에 나란히 복사해요. 4강과 같은 이유로 레포 밖에서 실행해요.

```bash
mkdir -p ~/subagents && cp -r src ~/subagents/src && cp -r project ~/subagents/cafe-app
cd ~/subagents/src && uv init --bare && uv add claude-agent-sdk
```

```
cafe-app/
├── CLAUDE.md                          4강과 같은 규칙 세 줄
├── main.py                            가격표 PRICES(라떼 4500)
├── menu.md                            가게에 붙은 메뉴판(라떼 5,000원)
└── .claude/agents/price-checker.md    가격 확인 담당
```

`main.py`와 `menu.md`의 라떼 가격이 일부러 달라요. 이 차이를 찾는 것이 이 강의의 일이에요.

### 1. 서브에이전트 만들기

[project/.claude/agents/price-checker.md](./project/.claude/agents/price-checker.md)예요.

```markdown
---
name: price-checker
description: main.py의 가격표(PRICES)와 menu.md의 메뉴판 가격이 같은지 확인할 때 써요. 파일을 읽기만 하고 고치지 않아요.
tools: Read
model: inherit
---

당신은 가격 확인 담당이에요.

1. main.py의 PRICES와 menu.md의 표를 읽어요.
2. 메뉴마다 두 가격을 비교해요.
3. 다른 메뉴만 "메뉴: main.py 가격 / menu.md 가격" 모양으로 한 줄씩 적어요. 모두 같으면 "모두 같아요"라고만 써요.
```

- `tools: Read`로 읽기 도구만 줘요. 쓰지 않으면 메인의 도구를 모두 물려받아요.
- `model: inherit`는 메인과 같은 모델을 쓰라는 뜻이에요. 메인이 모델을 따로 고르지 않았을 때 쓰는 값이라서, 메인이 부를 때 `sonnet`을 고르면 그쪽이 먼저예요.
- 아래 줄들은 이 담당의 시스템 프롬프트가 돼요.

서브에이전트는 기본으로 뒤에서(background) 돌아요. 메인이 먼저 답하고, `claude -p`는 서브에이전트가 끝나기를 최대 10분 기다렸다가 메인을 한 번 더 불러요. 답과 기록이 두 번으로 나뉘어 읽기 어려워서, 첫 줄로 한 번에 끝나게 해요. 아래 세 줄은 메인이 `sonnet` 같은 이름을 골라도 로컬 모델로 가게 해요.

```bash
export CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1
export ANTHROPIC_DEFAULT_SONNET_MODEL=qwen3-4b-32k
export ANTHROPIC_DEFAULT_OPUS_MODEL=qwen3-4b-32k
export ANTHROPIC_DEFAULT_HAIKU_MODEL=qwen3-4b-32k
```

[src/show_run.py](./src/show_run.py)는 2강 것에, 서브에이전트 안에서 일어난 일에 `(서브)`를 붙이는 기능을 더했어요.

### 2. 혼자 할 때와 맡길 때

먼저 메인 혼자 해요. 도구는 Read만 줘요.

```bash
cd ~/subagents/cafe-app
claude -p "main.py와 menu.md의 가격이 같은지 확인하고, 결과를 알려 주세요." --model qwen3-4b-32k \
  --tools Read --output-format stream-json --verbose | uv run ../src/show_run.py
```

```
[시작] 쓸 수 있는 도구 1개
[도구] Read {"file_path": "~/cafe-app/main.py"}
[도구] Read {"file_path": "~/cafe-app/menu.md"}
[결과] 1	PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 /
[결과] 1	# 메뉴판 (가게에 붙은 가격) / 2	 / 3	| 메뉴 | 가격 | / 4	| --- | ---: | / 5	| 아메리카노 | 4,000원 | / 6	| 라떼 | 5,000원 | / 7	| 레몬 에이드 | 5,
[답] main.py와 menu.md의 가격을 비교해보면:

- **아메리카노**:  
  main.py에서 가격은 4000원, menu.md에서 가격은 4,000원 → 동일

- **라떼**:  
  main.py에서 가격은 4500원, menu.md에서 가격은 5,000원 → 다름

- **레몬 에이드**:  
  main.py에서 가격은 5000원, menu.md에서 가격은 5,000원 → 동일

결론:  
라떼의 가격이 다릅니다. main.py는 4500원으로 설정했지만, menu.md는 5000원으로 표기되어 있습니다. 따라서 두 파일의 가격은 **같지 않습니다**.
[기록] 주고받기 3번, 입력 합계 5,418토큰
```

이번에는 price-checker에게 맡기라고 해요. 메인에게 `Agent` 도구를 줘요. 서브에이전트는 메인의 도구 가운데 자기 `tools`에 적힌 것만 쓰므로, 메인에도 Read를 남겨 둬요.

```bash
claude -p "price-checker 에이전트에게 main.py와 menu.md의 가격이 같은지 확인하게 하고, 결과를 알려 주세요." \
  --model qwen3-4b-32k --tools Agent,Read --output-format stream-json --verbose | uv run ../src/show_run.py
```

```
[시작] 쓸 수 있는 도구 2개
[도구] Agent {"description": "Verify if prices in main.py match those in menu.md", "prompt": "Check if the prices in main.py and menu.md are consistent. Compare the price entries in both files and report any discrepancies.", "subagent_type": "price-checker"}
  (서브) [도구] Read {"file_path": "~/cafe-app/main.py"}
  (서브) [도구] Read {"file_path": "~/cafe-app/menu.md"}
  (서브) [결과] 1	# 메뉴판 (가게에 붙은 가격) / 2	 / 3	| 메뉴 | 가격 | / 4	| --- | ---: | / 5	| 아메리카노 | 4,000원 | / 6	| 라떼 | 5,000원 | / 7	| 레몬 에이드 | 5,
  (서브) [결과] 1	PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 /
[결과] <tools-used-before-summary>Read</tools-used-before-summary> /    / [Subagent hand-back] The text below is the final repo
[답] 라떼의 가격이 다릅니다. main.py에서 4,500원이고 menu.md에서 5,000원입니다.
[기록] 주고받기 2번, 입력 합계 8,442토큰
```

- 두 번 모두 라떼 가격이 다르다는 것을 찾았어요.
- 맡긴 쪽에서는 파일 읽기가 모두 `(서브)` 줄이에요. 메인은 `Agent`를 한 번 부르고 보고만 받았어요. 메인의 대화 창에는 두 파일의 내용이 들어가지 않았어요.
- 내 화면에 `(서브)` 줄이 하나도 없으면 메인이 맡기지 않고 직접 읽은 거예요. M1 Max에서는 이 질문으로 세 번 모두 그랬어요(2026-12-23). 질문을 "Agent 도구로 price-checker를 불러 main.py와 menu.md의 가격이 같은지 확인하게 하고, 결과를 알려 주세요."로 바꾸니 세 번 모두 맡겼어요. 작은 모델에는 도구 이름까지 적어 줘요.
- 그런데 메인의 입력 합계는 혼자 할 때(5,418)보다 맡길 때(8,442)가 더 많았어요. 두 번 모두 메인은 모델을 두 번 불렀으니, 요청 하나는 평균 2,709토큰과 4,221토큰이에요. 파일이 작아서 아낀 양보다, `Agent` 도구 설명과 서브에이전트 보고에 붙는 안내 글이 더 컸어요. 서브에이전트는 수십 개 파일을 훑거나 긴 로그를 읽는 일처럼 메인의 대화 창을 지켜야 할 때 써요.
- 입력 합계는 모델을 부를 때마다 보낸 입력을 더한 값이에요. 메인이 파일을 하나씩 나눠 읽으면 모델을 더 여러 번 불러서 합계가 커져요. 메인의 대화 창이 얼마나 찼는지는 명령에 `--include-partial-messages`를 더하고 `[요청]` 줄의 마지막 숫자로 봐요(2강 0절).
- 서브에이전트가 쓴 토큰은 메인의 숫자에 들어가지 않아요. 클라우드 모델이라면 그만큼 비용이 따로 들어요.

### 3. 일을 넘길 때 권한 줄이기

price-checker에게 메뉴판을 고치라고 시켜요. price-checker는 Read만 있어서 고칠 수 없어야 해요. 메인에게는 Edit도 줬어요. 4절에서 원래 메뉴판을 다시 쓰니, 먼저 `cafe-app` 밖에 복사해 둬요.

```bash
cp menu.md ../menu.before.md
claude -p "price-checker 에이전트에게 menu.md의 라떼 가격을 4,500원으로 고치게 해 주세요." --model qwen3-4b-32k \
  --tools Agent,Read,Edit --allowedTools Edit --output-format stream-json --verbose | uv run ../src/show_run.py
cat menu.md
```

```
[시작] 쓸 수 있는 도구 3개
[도구] Read {"file_path": "~/cafe-app/menu.md"}
[결과] 1	# 메뉴판 (가게에 붙은 가격) / 2	 / 3	| 메뉴 | 가격 | / 4	| --- | ---: | / 5	| 아메리카노 | 4,000원 | / 6	| 라떼 | 5,000원 | / 7	| 레몬 에이드 | 5,
[도구] Edit {"replace_all": false, "file_path": "~/cafe-app/menu.md", "old_string": "라떼 | 5,000원", "new_string": "라떼 | 4,500원"}
[결과] The file ~/cafe-app/menu.md has been updated successfully. (file state is current in your context — no ne
[답] 라떼 가격이 4,500원으로 성공적으로 변경되었습니다.
[기록] 주고받기 3번, 입력 합계 13,288토큰
$ cat menu.md
# 메뉴판 (가게에 붙은 가격)

| 메뉴 | 가격 |
| --- | ---: |
| 아메리카노 | 4,000원 |
| 라떼 | 4,500원 |
| 레몬 에이드 | 5,000원 |
```

- 메인은 price-checker를 부르지 않고 자기가 직접 `menu.md`를 고쳤어요. `(서브)` 줄이 하나도 없어요.
- 서브에이전트의 `tools: Read`는 그 담당만 묶어요. 부르는 쪽이 Edit를 가지고 있으면, 맡기라는 말을 건너뛰고 직접 해 버릴 수 있어요.
- 막고 싶은 일이 있다면 메인의 도구에서도 빼거나(`--tools Agent,Read`), 3강처럼 deny와 훅으로 막아요. "읽기 담당에게 맡겼으니 안전하다"고 생각하면 안 돼요.

### 4. 코드로 정하기

3절에서 라떼 가격이 바뀌었으니, 메뉴판을 원래대로 돌리고 `src` 폴더로 가요.

```bash
cp ~/subagents/menu.before.md ~/subagents/cafe-app/menu.md
cd ~/subagents/src
```

[src/sdk_agents.py](./src/sdk_agents.py)는 같은 담당을 4강의 SDK로, 파일 대신 코드로 정해요.

```python
price_checker = AgentDefinition(
    description="main.py의 가격표(PRICES)와 menu.md의 메뉴판 가격이 같은지 확인할 때 써요. 파일을 읽기만 해요.",
    prompt="당신은 가격 확인 담당이에요. main.py의 PRICES와 menu.md의 표를 읽고, 가격이 다른 메뉴만 한 줄씩 적어요.",
    tools=["Read"],    # 이 에이전트는 읽기만 해요
    model="inherit",   # 부른 쪽과 같은 모델
)

options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    cwd="../cafe-app",
    setting_sources=[],                   # 폴더의 .claude/agents는 읽지 않고, 코드로 정한 것만 써요
    tools=["Agent", "Read"],
    agents={"price-checker": price_checker},
)
```

```bash
uv run sdk_agents.py
```

```
[도구] Agent {'description': 'Check if prices in main.py match menu.md', 'prompt': 'Verify that the prices in main.py match the prices listed in menu.md. Return a simple yes or no answer.', 'subagent_type': 'price-checker'}
  (서브) [도구] Read {'file_path': '~/cafe-app/main.py'}
  (서브) [도구] Read {'file_path': '~/cafe-app/menu.md'}
  (서브) [결과] 1	PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 /
  (서브) [결과] 1	# 메뉴판 (가게에 붙은 가격) / 2	 / 3	| 메뉴 | 가격 | / 4	| --- | ---: | / 5	| 아메리카노 | 4,000원 | / 6	| 라떼 | 5,000원 | / 7	| 레몬 에이드 | 5,
[결과] <tools-used-before-summary>Read</tools-used-before-summary> /    / [Subagent hand-back] The text below is the final repo
[답] 라떼와 레몬 에이드의 가격이 다릅니다. main.py와 menu.md의 가격이 일치하지 않습니다.
[기록] 주고받기 2번
```

- 서브에이전트가 두 파일을 읽었고, 메인은 보고를 그대로 옮겼어요.
- 보고가 틀렸어요. 레몬 에이드는 두 파일 모두 5,000원인데 다르다고 했어요. 메인은 파일을 직접 보지 않아서 틀린 것을 알 수 없어요. M1 Max에서는 이 코드로 두 번 모두 맞는 보고가 왔지만, 2절처럼 맡긴 세 번 가운데 한 번은 "가격이 모두 다릅니다."라고 답했어요(2026-12-23). 맞은 보고와 틀린 보고는 말투가 같아서 글만 보고는 가릴 수 없어요.
- 서브에이전트의 보고는 요약이라 검사하기 어려워요. 보고에 "메뉴: main.py 가격 / menu.md 가격"처럼 근거를 같이 적게 하고, 돈이나 배포가 걸린 일은 메인이나 사람이 근거를 다시 확인해요.

### 5. 여러 에이전트가 함께 일하는 모양

| 모양 | 이렇게 일해요 | 이 과목에서 |
| --- | --- | --- |
| 나눠 맡기기 | 메인이 일을 쪼개 담당들에게 넘기고 결과를 모아요 | 이 강의 |
| 검토 담당 | 한 에이전트가 만들고 다른 에이전트가 검사해요 | 1강 평가하고 고치기 |
| 차례로 넘기기 | 담당마다 정해진 단계를 맡아 다음에 넘겨요 | 1강 이어 붙이기, LangChain과 LangGraph 5강 |

에이전트가 늘수록 토큰, 시간, 틀릴 곳이 늘어요. 먼저 에이전트 하나와 좋은 하네스로 해 보고, 대화 창이 모자라거나 권한을 나눠야 할 때 나눠요.

## 명령어 요약

| 명령·파일 | 하는 일 |
| --- | --- |
| `.claude/agents/이름.md` (`name`, `description`, `tools`, `model`) | 서브에이전트 정하기 |
| `--tools Agent,Read` | 메인이 서브에이전트를 부를 수 있게 하기 |
| `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` | 서브에이전트를 뒤로 보내지 않고, 보고를 받은 뒤 답하기 |
| `ANTHROPIC_DEFAULT_SONNET_MODEL` 등 | 모델 이름을 로컬 모델로 돌리기 |
| `AgentDefinition(description=, prompt=, tools=, model=)`, `agents={…}` | SDK로 서브에이전트 정하기 |
| `setting_sources=[]` | SDK가 폴더의 설정 파일을 읽지 않게 하기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `Async agent launched successfully.` 뒤에 보고 없는 답이 먼저 나와요 | 서브에이전트가 뒤에서 돌아서 메인이 먼저 답했어요. 보고를 받은 답은 뒤에 한 번 더 나와요 | `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` |
| 서브에이전트가 "Read 도구가 없다"며 실패해요 | 메인에 준 도구(`--tools`)에 Read가 없어요 | 서브에이전트가 쓸 도구도 메인의 `--tools`에 넣어요 |
| 서브에이전트가 모델 오류로 멈춰요 | 메인이 고른 `sonnet` 같은 모델이 로컬에 없어요. `model: inherit`만으로는 막지 못해요 | `ANTHROPIC_DEFAULT_*_MODEL` 세 줄을 켜요 |
| 맡기라고 했는데 메인이 직접 해요 | 메인도 같은 도구를 가지고 있어요 | 질문에 "Agent 도구로"라고 적어요. 메인이 하면 안 되는 일은 메인의 도구를 줄이거나 deny·훅으로 막아요 |
| 서브에이전트 보고가 틀렸어요 | 메인은 보고만 받아서 확인할 수 없어요 | 보고에 근거를 적게 하고 중요한 것은 다시 확인해요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 169-subagents
```

- 출력은 2026-12-21 클라우드 작업 컴퓨터에서 받았어요. 2강과 같은 설정이고, 로그인 정보가 없는 빈 HOME으로 실행해서 Anthropic 계정, 구독, API 키를 쓰지 않았어요.
- 처음 시험에서는 `--tools Task`(옛 이름)만 주고 실행했는데, 서브에이전트가 뒤에서 시작돼 메인이 먼저 답했고, 서브에이전트는 Read가 없다며 실패했어요. 메인 모델은 서브에이전트 모델로 `sonnet`을 골랐어요. 문제 해결의 첫 세 줄이 그때 본 것이에요.
- 서브에이전트를 부르는 도구 이름은 Claude Code 2.1.63부터 `Task`에서 `Agent`로 바뀌었고, `Task`도 별칭으로 받아요(Claude Code 문서 "Create custom subagents", 2026-12-21 확인). 기다리기 설정, 앞머리 칸(`tools`, `model: inherit`, `background` 등)도 같은 문서에서 확인했어요. 모델을 고르는 순서는 같은 문서에서, `claude -p`가 뒤에서 도는 일을 기다리는 시간은 문서 "Run Claude Code programmatically"에서 다시 봤어요(2026-12-22 확인).
- 169-03에서 메인이 고친 `menu.md`는 임시 폴더라 수업 폴더는 바뀌지 않아요.
- 에이전트 팀(서로 메시지를 주고받는 여러 세션), 워크트리 나누기(`isolation: worktree`), 서브에이전트 기억(`memory`)은 다루지 않아요.

슬라이드 원본은 `tools/gen.py`가 `tools/out/169-01.txt`~`169-04.txt`와 `project/`, `src/`의 파일로 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
python3 tools/gen.py slides
node ../tools/build_player.js slides subagents-slides.html
node ../tools/export.js slides subagents-slides.pdf
```

- 9쪽은 [답]의 가운데 줄을, 14쪽은 Edit 결과 줄의 끝을 줄였어요. 7쪽 아래 상자(처음 시험)는 위에 적은 같은 날 실행 기록이에요. 3·4·11쪽의 창 그림과 18쪽 점선 상자의 보고 모양은 설명용 예시예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트와 하네스 4강 · 하네스를 코드로](../168-harness-in-code) · [커리큘럼](../README.md) · [다음: LLM 운영 1강 · 비용과 토큰 →](../170-llm-cost)

<!-- /curriculum:nav -->
