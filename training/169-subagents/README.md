# AI 에이전트와 하네스 5강 · 서브에이전트와 멀티 에이전트

> 가격을 비교하는 서브에이전트를 만들어 Claude Code가 일을 맡기게 해요. 같은 일을 직접 할 때와 맡길 때의 토큰을 비교하고, 읽기 권한만 준 서브에이전트가 있어도 파일이 바뀌는 이유를 확인해요. 보고가 맞는지 확인하는 방법과 일을 나누는 기준도 정리해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/169-subagents/subagents-slides.html) · [PDF 받기](https://axroadmap.com/decks/169-subagents/subagents-slides.pdf) | [AI 에이전트와 하네스 4강 · 하네스를 코드로](../168-harness-in-code) | [LLM 운영 1강 · 비용과 토큰](../170-llm-cost) |

<!-- /curriculum:top -->

## 학습 목표

- `.claude/agents/`에 서브에이전트를 만들고 `tools`로 쓸 수 있는 도구를 제한해요.
- 직접 할 때와 맡길 때 파일 내용이 누구의 컨텍스트 창에 들어가는지 실행 기록에서 확인해요.
- 맡기면 메인의 입력 토큰이 늘 수도 있다는 것을 숫자로 확인하고, 맡길 일을 골라요.
- 서브에이전트의 권한을 줄여도 메인의 권한은 그대로라는 것을 알고, 메인의 도구도 함께 제한해요.
- 보고에 적을 항목을 정하고, 틀리면 안 되는 내용은 원본이나 코드로 다시 확인해요.

## 시작하기 전에

- [2강](../166-harness-rules)에서 만든 모델 `qwen3-4b-32k`와 환경 변수 세 개를 그대로 써요. 새 터미널을 열었으면 2강의 `export` 세 줄부터 다시 실행해요.
- 도구를 제한하는 `--tools`, 막는 규칙인 `deny`, 훅은 [3강](../167-harness-skills-hooks)에서, `ClaudeAgentOptions`와 `show.py`는 [4강](../168-harness-in-code)에서 배웠어요.
- 2강의 "대화 창"을 이 강의에서는 컨텍스트 창이라고 적어요. 모델이 한 번에 읽는 토큰의 최대 길이예요.

출력은 2027년 1월 2일에 CPU 4개짜리 리눅스 서버에서 Claude Code 2.1.353, `claude-agent-sdk` 0.2.200, Ollama 0.40.25로 받았어요. Anthropic 계정과 API 키는 쓰지 않았어요. 에이전트는 같은 질문에도 다르게 움직일 수 있어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 서브에이전트가 필요한 상황 | 3~5 | 파일을 읽을수록 차는 컨텍스트 창, 따로 일하고 보고만 전달하는 구조, 가격이 다른 두 파일 |
| 2 · 서브에이전트 만들기 | 6~8 | `price-checker.md`의 `tools`와 `model`, 보고를 기다리는 설정, 실행 기록의 `(서브)` 표시 |
| 3 · 직접 하기와 맡기기 | 9~13 | 두 가지 실행 결과, 세 컨텍스트 창에 들어간 내용, 입력 합계 5,404와 8,419, 맡길 일 고르기 |
| 4 · 권한 줄이기 | 14~15 | 읽기만 되는 서브에이전트 대신 메인이 파일을 고친 결과, 메인에서 막는 방법 |
| 5 · 코드로 정의하기 | 16~18 | `AgentDefinition`, 두 가격이 적힌 보고와 빠진 상품, 보고에 적을 항목 |
| 6 · 에이전트 나누기 | 19~20 | 여러 에이전트를 쓰는 세 방식, 하나로 먼저 해 보고 나누는 순서 |
| 정리 | 21~23 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 5,000원으로 보고 4,500원을 결제한 상품 (3~5쪽)

쇼핑몰 "우리 문구"의 상품 화면에는 스프링노트가 5,000원으로 나오는데 주문 금액은 4,500원으로 계산됐어요. 화면에 쓰는 `products.md`와 계산에 쓰는 `main.py`의 가격이 달랐기 때문이에요. 개발자는 이런 상품이 더 있는지 Claude Code에게 확인을 부탁했어요.

상품 파일이 수십 개로 늘면 에이전트가 읽은 내용이 모두 대화에 쌓여요. 모델을 호출할 때마다 쌓인 내용을 다시 보내니 느려지고 토큰도 늘어요. 컨텍스트 창이 차면 Claude Code가 앞의 대화를 요약해서 줄이는데, 이때 처음에 적은 지시의 일부가 빠질 수 있어요.

### 배우는 내용 (4, 6쪽)

서브에이전트(subagent)는 다른 에이전트가 일을 맡기려고 실행하는 에이전트예요. 맡기는 쪽을 메인 에이전트라고 불러요. 서브에이전트는 자기 컨텍스트 창에서 파일을 읽고, 메인에는 마지막 보고만 전달해요. 이번에는 가격을 비교하는 `price-checker`를 만들어 일을 맡겨요.

```mermaid
sequenceDiagram
    participant M as 메인 에이전트
    participant S as price-checker
    participant F as 파일
    M->>S: Agent 도구로 가격 확인을 맡기기
    S->>F: main.py 읽기
    S->>F: products.md 읽기
    F-->>S: 두 파일의 내용
    S-->>M: 보고
    Note over M: 파일 내용은<br/>들어오지 않아요
```

### 필요한 이유 (9~12쪽)

같은 일을 메인이 직접 했을 때와 `price-checker`에게 맡겼을 때를 비교했어요. 두 번 모두 스프링노트의 가격이 다르다는 답을 받았어요.

| 비교한 것 | 직접 하기 | 맡기기 |
| --- | --- | --- |
| 파일 내용이 들어간 곳 | 메인의 컨텍스트 창 | 서브에이전트의 컨텍스트 창 |
| 메인이 모델을 호출한 횟수 | 2번 | 2번 |
| 메인의 입력 합계 | 5,404토큰 | 8,419토큰 |
| 서브에이전트가 쓴 토큰 | 없음 | 위 숫자에 들어 있지 않아요 |

파일 내용은 메인에 들어오지 않았는데 입력은 3,000토큰쯤 늘었어요. `Agent` 도구의 설명과 보고에 붙는 안내 글이 몇 줄짜리 파일 두 개보다 길었기 때문이에요. 서브에이전트는 읽을 내용이 이 추가 비용보다 훨씬 클 때 효과가 있어요. 파일 수십 개에서 필요한 몇 줄을 찾거나 긴 로그를 읽는 일이 그래요.

### 서브에이전트에 적는 것 (6~8쪽)

`.claude/agents/` 폴더의 마크다운 파일 하나가 서브에이전트 하나예요. 맨 위의 머리말(frontmatter)에 설정을 적고, 그 아래에는 서브에이전트가 따를 지시를 적어요.

| 항목 | 하는 일 |
| --- | --- |
| `name` | 메인이 일을 맡길 때 쓰는 이름이에요 |
| `description` | 메인이 이 글을 읽고 언제 맡길지 정해요 |
| `tools` | 쓸 수 있는 도구를 적어요. 비워 두면 [메인이 가진 도구를 이어받아요](https://code.claude.com/docs/en/sub-agents) |
| `model` | `inherit`는 메인과 같은 모델이에요. 메인이 맡길 때 모델을 따로 고르면 그 모델을 먼저 써요 |

서브에이전트는 메인의 도구 가운데 자기 `tools`에 적힌 것만 써요. 메인에 `Read`가 없으면 `tools: Read`라고 적어도 파일을 읽지 못해요.

### 서브에이전트의 권한과 메인의 권한 (14~15쪽)

`price-checker`는 읽기만 할 수 있어요. 이 서브에이전트에게 가격을 고치게 해 달라고 부탁했더니, 메인이 맡기지 않고 직접 `Edit`로 `products.md`를 고쳤어요. 메인에는 `Edit`가 있었기 때문이에요.

`tools`는 그 서브에이전트의 도구만 제한해요. 고치면 안 되는 파일이 있으면 메인의 도구에서 `Edit`를 빼거나, 3강에서 배운 `deny`와 훅으로 막아요.

### 보고를 확인하는 방법 (17~18쪽)

메인은 파일을 보지 않고 보고만 받으니, 보고가 틀려도 알아차리기 어려워요. 같은 서브에이전트를 코드로 만들어 실행했더니, 답에 스프링노트와 볼펜의 가격이 두 파일의 값과 함께 적혀 있었어요. 볼펜은 "차이가 있는" 목록에 들어갔지만 값이 둘 다 5,000원이라 같은 가격이라는 것을 바로 알 수 있었어요. 그런데 형광펜은 답에 없어요. 가격이 같아서 뺐는지, 비교하지 않았는지 이 답만으로는 알 수 없어요.

상품 이름만 다른 이전 예제에서는 가격이 같은 상품까지 다르다고 답한 적도 있어요. 맡기는 글에는 아래 네 가지를 적고, 금액처럼 틀리면 안 되는 값은 코드나 사람이 원본과 다시 비교해요. Anthropic도 [여러 에이전트로 조사 기능을 만든 경험](https://www.anthropic.com/engineering/multi-agent-research-system)에서 이 네 가지를 알려 주라고 해요.

- **목표**: 두 파일에서 가격이 다른 상품을 찾아요.
- **보고 형식**: `상품: main.py 가격 / products.md 가격`으로 적고, 비교한 상품 수도 적어요.
- **쓸 도구와 자료**: `Read`로 `main.py`와 `products.md`만 읽어요.
- **범위**: 파일을 고치지 않아요.

### 실무에서 쓰는 방식 (19~20쪽)

| 연습에서 한 것 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 서브에이전트 하나가 읽기만 하기 | 여러 서브에이전트가 파일을 고칠 때는 맡을 파일을 나누거나 `isolation: worktree`로 복사본에서 일하게 해요 | 둘이 같은 파일을 고치다가 한쪽의 수정이 사라져요 | 내 프로젝트의 작업 두 개를 골라 고칠 파일이 겹치는지 적어 보세요 |
| 끝날 때까지 기다리기 | `maxTurns`로 반복 횟수를 제한해요. 한도에 닿으면 일부만 끝냈다는 표시와 함께 결과를 받아요 | 찾지 못하는 것을 계속 찾으며 토큰을 써요 | `price-checker.md`의 머리말에 `maxTurns: 5`를 추가해 보세요 |
| 내 폴더에만 둔 `price-checker.md` | `.claude/agents/`를 Git에 커밋하고 PR로 검토해요 | 팀원마다 다른 지시와 권한으로 일해요 | `tools` 줄을 지운 변경을 PR에서 본다면 무엇이라고 적을지 써 보세요 |
| 메인의 토큰만 보기 | 서브에이전트가 쓴 토큰까지 더해서 기록해요. 비용 계산은 [LLM 운영 1강](../170-llm-cost)에서 배워요 | 메인의 숫자만 보고 비용이 줄었다고 잘못 판단해요 | 실습 2번에서 서브에이전트가 파일을 몇 번 읽었는지 세어 보세요 |

`worktree`는 저장소 하나를 폴더 여러 개로 펼쳐 쓰는 Git 기능이에요. 이 강의에서는 실행하지 않아요. 위에 링크한 Anthropic의 글에 따르면 여러 에이전트를 쓰는 시스템은 채팅보다 토큰을 약 15배 써요. 조사처럼 나눌 수 있고 결과의 가치가 큰 일이 아니면 에이전트 하나로 시작해요.

### 장단점 (13쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 메인이 직접 하기 | 내용을 모두 보고 다음 일을 정해요. 짧은 일은 토큰이 적어요 | 읽은 내용이 대화에 계속 남아요 |
| 서브에이전트에게 맡기기 | 메인의 컨텍스트 창에 보고만 남고, 도구를 따로 제한해요 | 전체 토큰이 늘고, 보고를 확인하는 일이 생겨요. 앞의 대화를 모르니 필요한 내용을 모두 적어 줘야 해요 |

### 선택 기준 (13, 20쪽)

- 파일 수십 개나 긴 로그에서 결과 몇 줄만 필요하면 맡겨요.
- 서로 결과를 기다리지 않는 조사가 여러 개면 나눠 맡겨요.
- 파일 두세 개로 끝나는 일은 메인이 직접 해요. 이 강의의 가격 비교도 여기에 들어가요. 맡기는 과정을 보려고 일부러 나눴어요.
- 앞 결과를 보고 바로 다음 수정을 정해야 하는 일도 메인이 해요. 오류를 고치면서 테스트를 반복하는 일이 그래요.
- 순서와 나누는 방법이 정해져 있으면 [1강](../165-workflow-vs-agent)의 워크플로로 만들어요.

에이전트를 나눌지 판단하는 질문은 [멀티 에이전트](https://axroadmap.com/ax/multi-agent/) 글에 더 있어요.

## 실습

[project](./project)와 [src](./src)를 저장소 밖에 나란히 복사해요. 저장소 안에서 실행하면 위쪽 폴더의 `CLAUDE.md`까지 읽어서 결과가 달라져요.

```bash
mkdir -p ~/subagents && cp -r src ~/subagents/src && cp -r project ~/subagents/shop-app
cd ~/subagents/src && uv init --bare && uv add claude-agent-sdk
```

```
shop-app/
├── CLAUDE.md                          4강과 같은 규칙 세 줄
├── main.py                            주문 금액 계산(스프링노트 4500)
├── products.md                        쇼핑몰 화면의 가격(스프링노트 5,000원)
└── .claude/agents/price-checker.md    가격을 비교하는 서브에이전트
```

### 1. 서브에이전트 만들기 (6~8쪽)

[price-checker.md](./project/.claude/agents/price-checker.md)를 열어요.

```markdown
---
name: price-checker
description: main.py의 가격표(PRICES)와 products.md의 상품 목록 가격이 같은지 확인할 때 써요. 파일을 읽기만 하고 고치지 않아요.
tools: Read
model: inherit
---

당신은 가격 확인 담당이에요.

1. main.py의 PRICES와 products.md의 표를 읽어요.
2. 상품마다 두 가격을 비교해요.
3. 다른 상품만 "상품: main.py 가격 / products.md 가격" 모양으로 한 줄씩 적어요. 모두 같으면 "모두 같아요"라고만 써요.
```

서브에이전트는 기본으로 백그라운드에서 실행돼요. 메인이 먼저 답하고, `claude -p`는 서브에이전트를 최대 10분 기다린 다음 메인을 한 번 더 호출해요. 답이 두 번 나오면 기록을 읽기 어려우니, 첫 줄의 설정으로 보고를 받은 다음에만 답하게 해요. 나머지 세 줄은 메인이 `sonnet` 같은 이름을 골라도 로컬 모델을 쓰게 하는 설정이에요.

```bash
export CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1
export ANTHROPIC_DEFAULT_SONNET_MODEL=qwen3-4b-32k
export ANTHROPIC_DEFAULT_OPUS_MODEL=qwen3-4b-32k
export ANTHROPIC_DEFAULT_HAIKU_MODEL=qwen3-4b-32k
```

[show_run.py](./src/show_run.py)는 2강의 파일에 `(서브)` 표시를 더한 것이에요. 실행 기록의 `parent_tool_use_id`에 값이 있으면 서브에이전트가 한 일이에요.

### 2. 직접 할 때와 맡길 때 비교하기 (9~13쪽)

먼저 메인에 `Read`만 주고 직접 비교하게 해요.

```bash
cd ~/subagents/shop-app
claude -p "main.py와 products.md의 가격이 같은지 확인하고, 결과를 알려 주세요." --model qwen3-4b-32k \
  --tools Read --output-format stream-json --verbose | uv run ../src/show_run.py
```

```
[시작] 쓸 수 있는 도구 1개
[도구] Read {"file_path": "~/shop-app/main.py"}
[도구] Read {"file_path": "~/shop-app/products.md"}
[결과] 1	PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 / 6	
[결과] 1	# 상품 목록 (쇼핑몰 화면의 가격) / 2	 / 3	| 상품 | 가격 | / 4	| --- | ---: | / 5	| 형광펜 | 4,000원 | / 6	| 스프링노트 | 5,000원 | / 7	| 볼펜 | 5,
[답] 가격이 일치하지 않습니다.

- `main.py`에서 `PRICES` 딕셔너리는 "스프링노트"가 4,500원으로 설정되어 있습니다.
- `products.md`에서는 "스프링노트"가 5,000원으로 기록되어 있습니다.

따라서 두 파일의 가격 정보는 서로 다릅니다.
[기록] 주고받기 3번, 입력 합계 5,404토큰
```

이번에는 메인에 `Agent`도 주고 `price-checker`에게 맡기라고 해요. 서브에이전트가 `Read`를 쓰려면 메인에도 `Read`가 있어야 해요.

```bash
claude -p "price-checker 에이전트에게 main.py와 products.md의 가격이 같은지 확인하게 하고, 결과를 알려 주세요." \
  --model qwen3-4b-32k --tools Agent,Read --output-format stream-json --verbose | uv run ../src/show_run.py
```

```
[시작] 쓸 수 있는 도구 2개
[도구] Agent {"description": "Verify price consistency between main.py and products.md", "prompt": "Check if the prices in main.py's PRICES dictionary match the prices in products.md. Only read the files and compare the values; do not modify or write any code.", "subagent_type": "price-checker"}
  (서브) [도구] Read {"file_path": "~/shop-app/main.py"}
  (서브) [도구] Read {"file_path": "~/shop-app/products.md"}
  (서브) [결과] 1	# 상품 목록 (쇼핑몰 화면의 가격) / 2	 / 3	| 상품 | 가격 | / 4	| --- | ---: | / 5	| 형광펜 | 4,000원 | / 6	| 스프링노트 | 5,000원 | / 7	| 볼펜 | 5,
  (서브) [결과] 1	PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 / 6	
[결과] <tools-used-before-summary>Read</tools-used-before-summary> /    / [Subagent hand-back] The text below is the final repo
[답] 가격이 일치하지 않습니다.

- 형광펜: 4,000원 (일치)
- 스프링노트: 5,000원 (주문 시 4,500원 → 불일치)
- 볼펜: 5,000원 (일치)

스프링노트의 가격이 불일치합니다.
[기록] 주고받기 2번, 입력 합계 8,419토큰
```

- 파일을 읽은 줄에는 모두 `(서브)`가 붙었고, 메인은 `Agent`를 한 번 호출했어요.
- `(서브)` 줄이 없으면 메인이 직접 읽은 거예요. M1 Max에서는 세 번 모두 그랬어요. 질문을 "Agent 도구로 price-checker를 불러 …"로 바꿨더니 세 번 모두 맡겼어요.
- 입력 합계는 모델을 호출할 때마다 보낸 토큰을 더한 값이에요. 주고받기 횟수는 도구 결과의 수에 1을 더한 값이라 모델 호출 횟수와 달라요.

두 명령에 `--include-partial-messages`를 추가하면 요청마다 보낸 입력이 `[요청]` 줄에 나와요. 마지막 숫자끼리 비교해 보세요.

### 3. 고치는 일을 맡겨 보기 (14~15쪽)

읽기만 할 수 있는 `price-checker`에게 파일을 고치게 해 달라고 부탁해요. 메인에는 `Edit`도 줘요. 나중에 되돌리려고 원래 상품 목록을 먼저 복사해 둬요.

```bash
cp products.md ../products.before.md
claude -p "price-checker 에이전트에게 products.md의 스프링노트 가격을 4,500원으로 고치게 해 주세요." --model qwen3-4b-32k \
  --tools Agent,Read,Edit --allowedTools Edit --output-format stream-json --verbose | uv run ../src/show_run.py
cat products.md
```

```
[시작] 쓸 수 있는 도구 3개
[도구] Read {"file_path": "~/shop-app/products.md"}
[결과] 1	# 상품 목록 (쇼핑몰 화면의 가격) / 2	 / 3	| 상품 | 가격 | / 4	| --- | ---: | / 5	| 형광펜 | 4,000원 | / 6	| 스프링노트 | 5,000원 | / 7	| 볼펜 | 5,
[도구] Edit {"replace_all": false, "file_path": "~/shop-app/products.md", "old_string": "스프링노트 | 5,000원", "new_string": "스프링노트 | 4,500원"}
[결과] The file ~/shop-app/products.md has been updated successfully. (file state is current in your context — 
[답] 스프링노트의 가격이 4,500원으로 성공적으로 수정되었습니다.
[기록] 주고받기 3번, 입력 합계 13,288토큰
$ cat products.md
# 상품 목록 (쇼핑몰 화면의 가격)

| 상품 | 가격 |
| --- | ---: |
| 형광펜 | 4,000원 |
| 스프링노트 | 4,500원 |
| 볼펜 | 5,000원 |
```

`(서브)` 줄이 없고 메인이 직접 고쳤어요. `products.md`를 되돌린 다음 `--tools Agent,Read`로 바꾸고 `--allowedTools Edit`을 지워서 다시 실행해 보세요. 이번에는 메인에도 `Edit`가 없으니 파일이 바뀌지 않아야 해요. 답이 "고쳤어요"라고 하더라도 `cat products.md`로 확인해요.

### 4. 코드로 정의하기 (16~18쪽)

상품 목록을 되돌리고 `src` 폴더로 이동해요.

```bash
cp ~/subagents/products.before.md ~/subagents/shop-app/products.md
cd ~/subagents/src
```

[sdk_agents.py](./src/sdk_agents.py)는 같은 서브에이전트를 4강의 SDK로 만들어요.

```python
price_checker = AgentDefinition(
    description="main.py의 가격표(PRICES)와 products.md의 상품 목록 가격이 같은지 확인할 때 써요. 파일을 읽기만 해요.",
    prompt="당신은 가격 확인 담당이에요. main.py의 PRICES와 products.md의 표를 읽고, 가격이 다른 상품만 한 줄씩 적어요.",
    tools=["Read"],    # 이 에이전트는 읽기만 해요
    model="inherit",   # 부른 쪽과 같은 모델
)

options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    cwd="../shop-app",
    setting_sources=[],                   # 폴더의 .claude/agents는 읽지 않고, 코드로 정한 것만 써요
    tools=["Agent", "Read"],
    agents={"price-checker": price_checker},
)
```

```bash
uv run sdk_agents.py
```

```
[도구] Agent {'description': 'Verify price consistency', 'prompt': 'Check if the prices in main.py and products.md are the same.', 'subagent_type': 'price-checker'}
  (서브) [도구] Read {'file_path': '~/shop-app/main.py'}
  (서브) [결과] 1	PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 / 6	
  (서브) [도구] Read {'file_path': '~/shop-app/products.md'}
  (서브) [결과] 1	# 상품 목록 (쇼핑몰 화면의 가격) / 2	 / 3	| 상품 | 가격 | / 4	| --- | ---: | / 5	| 형광펜 | 4,000원 | / 6	| 스프링노트 | 5,000원 | / 7	| 볼펜 | 5,
[결과] <tools-used-before-summary>Read</tools-used-before-summary> /    / [Subagent hand-back] The text below is the final repo
[답] main.py와 products.md의 가격이 다릅니다.  

다음 제품에 대해 차이가 있습니다:  
- **스프링노트**: main.py에선 4500, products.md에선 5000  
- **볼펜**: 두 파일 모두 5000 (동일)  

따라서 **스프링노트**의 가격이 다릅니다.
[기록] 주고받기 2번
```

`prompt`에 "비교한 상품의 수와 상품마다 두 파일의 가격을 모두 적어요."를 추가하고 다시 실행해 보세요. 형광펜까지 세 상품이 모두 나오는지 확인해요.

### 5. 맡길 일 나눠 보기 (19~20쪽)

여러 에이전트를 쓰는 방식은 세 가지로 나눠 볼 수 있어요.

| 방식 | 하는 일 | 관련 강의 |
| --- | --- | --- |
| 나눠 맡기기(orchestrator-workers) | 메인이 일을 나눠 여러 서브에이전트에게 맡기고 결과를 모아요 | 이 강의 |
| 검토 맡기기 | 한 에이전트가 만든 것을 다른 에이전트가 검사해요 | 1강의 평가하고 고치기 |
| 차례로 넘기기 | 에이전트마다 단계 하나를 맡고 결과를 다음 에이전트에게 넘겨요 | 1강의 이어 붙이기 |

내 프로젝트에서 에이전트에게 부탁할 일 세 개를 적고, 읽을 파일 수와 고칠 파일을 옆에 적어 보세요. 그중 맡길 일을 하나 고르고 목표, 보고 형식, 쓸 도구, 범위를 한 줄씩 써 보세요.

## 명령어 요약

| 명령·파일 | 하는 일 |
| --- | --- |
| `.claude/agents/이름.md` | 서브에이전트 만들기(`name`, `description`, `tools`, `model`) |
| `--tools Agent,Read` | 메인이 일을 맡길 수 있게 하고, 메인의 도구를 제한하기 |
| `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` | 서브에이전트의 보고를 기다린 다음 답하게 하기 |
| `ANTHROPIC_DEFAULT_SONNET_MODEL` 등 | 모델 이름마다 실제로 쓸 모델 정하기 |
| `AgentDefinition(…)`, `agents={…}` | SDK에서 서브에이전트 만들기 |
| `setting_sources=[]` | SDK가 폴더의 설정 파일을 읽지 않게 하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Async agent launched successfully.`가 나오고 보고 없는 답이 먼저 나와요 | 서브에이전트가 백그라운드에서 실행됐어요 | `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`을 설정해요 |
| 서브에이전트가 `Read` 도구가 없다며 실패해요 | 메인의 `--tools`에 `Read`가 없어요 | 서브에이전트가 쓸 도구를 메인의 `--tools`에도 넣어요 |
| 서브에이전트가 모델 오류로 멈춰요 | 메인이 고른 `sonnet` 같은 모델이 로컬에 없어요 | `ANTHROPIC_DEFAULT_…_MODEL` 세 줄을 실행해요 |
| 맡기라고 했는데 메인이 직접 해요 | 메인에도 그 일을 할 도구가 있어요 | 질문에 "Agent 도구로"라고 적어요. 메인이 하면 안 되는 일은 `--tools`, `deny`, 훅으로 막아요 |
| 보고가 맞는지 모르겠어요 | 보고에 결론만 있어요 | 비교한 값과 개수를 함께 적게 하고, 중요한 값은 원본과 비교해요 |

## 강사용

<details>
<summary>출력을 다시 받는 방법과 파일 구조</summary>

```bash
uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py
python3 tools/gen.py slides && python3 tools/practice.py
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides subagents-slides.html
node ../tools/export.js slides subagents-slides.pdf
```

- 모델은 Qwen3 4B Instruct 2507(Q4_K_M, 컨텍스트 창 32K)이에요. 로그인 정보가 없는 빈 HOME으로 실행했고, 예제는 임시 폴더에 복사해서 돌리기 때문에 이 폴더의 `products.md`는 바뀌지 않아요.
- 이전 예제는 상품 이름만 달랐어요. 2026년 12월 21일에 실행한 `sdk_agents.py`는 가격이 같은 상품까지 다르다고 답했어요. M1 Max에서는 12월 23일에 `sdk_agents.py`를 두 번 실행해 모두 맞았고, 실습 2번처럼 맡긴 세 번 가운데 한 번은 "가격이 모두 다릅니다."라고 답했어요.
- 문제 해결의 첫 세 줄은 수업을 준비하며 실제로 겪은 일이에요. `--tools Task`(옛 이름)만 주고 실행했을 때 서브에이전트가 백그라운드에서 시작됐고, `Read`가 없다며 실패했어요. 메인은 서브에이전트의 모델로 `sonnet`을 골랐어요. 도구 이름은 Claude Code 2.1.63부터 `Agent`로 바뀌었고 `Task`도 아직 받아요.
- 14쪽은 `Edit` 결과 줄의 끝을 줄였어요. 3, 4, 11쪽의 창과 18쪽의 보고 형식은 설명하려고 만든 그림이에요.
- `isolation: worktree`, 서로 메시지를 주고받는 에이전트 팀, 서브에이전트의 기억(`memory`)은 실습하지 않아요.
- 근거(2027년 1월 3일에 확인): Claude Code 문서의 [서브에이전트](https://code.claude.com/docs/en/sub-agents), Anthropic의 [여러 에이전트로 만든 조사 기능](https://www.anthropic.com/engineering/multi-agent-research-system). 10분 동안 기다리는 동작은 Claude Code의 [`claude -p` 문서](https://code.claude.com/docs/en/headless)에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트와 하네스 4강 · 하네스를 코드로](../168-harness-in-code) · [커리큘럼](../README.md) · [다음: LLM 운영 1강 · 비용과 토큰 →](../170-llm-cost)

<!-- /curriculum:nav -->
