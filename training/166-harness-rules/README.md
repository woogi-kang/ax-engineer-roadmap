# AI 에이전트와 하네스 2강 · 하네스 1: 규칙과 컨텍스트

> 코딩 에이전트에게 알려 줄 팀 규칙을 `CLAUDE.md`에 적고, 규칙이 있을 때와 없을 때의 실행을 비교해요. Claude Code를 Anthropic 계정 없이 Ollama의 로컬 모델로 실행해서, 규칙을 지킨 실행과 지키지 않은 실행을 모두 살펴봐요. 규칙 파일과 도구 설명 때문에 요청마다 토큰을 얼마나 더 보내는지도 재요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/166-harness-rules/harness-rules-slides.html) · [PDF 받기](https://axroadmap.com/decks/166-harness-rules/harness-rules-slides.pdf) | [AI 에이전트와 하네스 1강 · 워크플로와 에이전트](../165-workflow-vs-agent) | [AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP](../167-harness-skills-hooks) |

<!-- /curriculum:top -->

## 학습 목표

- Claude Code를 API 키와 계정 없이 로컬 모델로 실행해요.
- `CLAUDE.md`에 규칙을 적기 전과 적은 뒤에 에이전트가 실행한 명령과 답을 비교해요.
- 에이전트가 규칙을 지켰는지 실행 기록에서 확인해요.
- Claude Code가 `CLAUDE.md`와 `AGENTS.md` 가운데 어느 파일을 읽는지 알고, 여러 도구가 함께 지킬 규칙을 어디에 적을지 정해요.
- 규칙 파일과 도구 설명이 컨텍스트 창을 얼마나 차지하는지 토큰 수로 재고, 규칙을 짧게 고쳐 써요.

## 시작하기 전에

- `uv run`으로 파이썬 파일을 실행하는 방법은 [터미널과 Git 10강](../09-python-uv)에서, 토큰과 컨텍스트 창은 [LLM API와 프롬프팅 1강](../138-llm-how-it-works)에서 배웠어요.
- 모델이 도구를 호출하고 결과를 받아 다시 답하는 순서는 [도구 호출과 MCP 1강](../153-tool-calling)에 있어요.
- Ollama를 설치하고 `ollama pull qwen3:4b-instruct-2507-q4_K_M`으로 모델을 받아 둬요.

출력은 2027년 1월 2일에 CPU 4개짜리 리눅스 서버에서 Claude Code 2.1.353과 Ollama 0.40.25로 받았어요. 에이전트는 같은 부탁을 받아도 실행할 때마다 다른 명령을 고르고 다르게 답해서, 여러분의 화면은 다를 수 있어요. Claude 모델로 실행한 화면은 번외 [AI 에이전트 하네스 만들기](../extras/agent-harness)에 있어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 새 대화마다 되풀이하던 부탁을 `CLAUDE.md`에 옮기기, Claude Code가 모델에 더하는 여섯 가지 |
| 2 · 준비 | 5~7 | 컨텍스트 창을 32K로 늘린 모델 만들기, 로컬 모델에 연결하는 환경 변수 세 개, 실행 기록을 줄여 보여 주는 `show_run.py` |
| 3 · 규칙 없이, 규칙 넣고 | 8~12 | 규칙을 넣기 전과 넣은 뒤에 실행한 명령과 답 비교, 규칙을 넣었는데도 지키지 않은 실행 |
| 4 · 규칙 파일 이름 | 13~15 | 도구를 끄고 규칙이 전달됐는지 확인하기, `AGENTS.md`만 있을 때와 `@AGENTS.md`로 불러올 때, 여러 도구가 함께 지킬 규칙을 둘 파일 |
| 5 · 컨텍스트 창 | 16~19 | 같은 인사를 세 가지 설정으로 보내며 잰 토큰, 요청마다 다시 보내는 내용, 대화를 요약한 뒤에도 남는 규칙 |
| 6 · 좋은 규칙 | 20~21 | 지켰는지 확인할 수 있게 규칙 고치기, 긴 자료는 파일의 경로만 적기 |
| 7 · 실제 상황 | 22~23 | 팀 저장소에서 규칙 파일을 나누는 방법, 줄 수는 적지만 글자가 많은 이 수업의 규칙 파일 |
| 정리 | 24~26 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 새 대화마다 다시 적는 부탁 (3쪽)

개발자가 새 대화를 열고 Claude Code에 주문 합계를 계산하는 `main.py`를 실행해 달라고 부탁했어요. 이 팀은 파이썬 파일을 `uv run`으로 실행하는데, 에이전트는 `python main.py`를 실행했어요. 답은 영어로 왔고, 고객에게 안내할 금액은 쉼표 없이 `13000`이라고 적혀 있었어요.

어제도 똑같은 것을 고쳐 달라고 부탁했지만, 새 대화는 어제 나눈 내용을 이어받지 않아서 처음부터 다시 적어야 해요. 팀원이 다섯 명이면 다섯 명이 각자 적어야 하고, 누가 한 줄을 빠뜨리면 그 사람의 에이전트만 또 `13000`이라고 답해요.

### 배우는 내용 (3~4쪽)

새 대화마다 하던 부탁을 프로젝트 폴더의 `CLAUDE.md`라는 파일에 적어 두면, Claude Code가 시작할 때 읽고 모델을 호출할 때마다 함께 보내요. 이번에는 규칙 세 줄을 적기 전과 적은 뒤에 같은 부탁을 보내서 비교해요. 규칙을 적고 실행했을 때는 모델을 세 번 호출했고, 요청마다 아래 내용을 보냈어요.

```mermaid
sequenceDiagram
    participant C as Claude Code
    participant M as 모델
    C->>M: 요청 1<br/>도구 설명, CLAUDE.md, 부탁
    M-->>C: Bash로 ls -la 호출
    C->>M: 요청 2<br/>요청 1의 내용 + ls 결과
    M-->>C: Bash로 uv run main.py 호출
    C->>M: 요청 3<br/>요청 2의 내용 + 13000
    M-->>C: 13,000원이라고 답
```

모델만으로는 글을 받아 글로 답하는 일밖에 못 해요. 모델이 파일을 읽고 명령을 실행할 수 있게 둘러싼 프로그램과 설정을 **하네스**(harness)라고 하고, Claude Code도 하네스예요. Claude Code는 모델에 규칙 파일, 도구, 도구를 쓰고 다시 답하는 반복, 권한과 훅, 결과 검사, 서브에이전트를 더해요. 이번 강의에서는 규칙 파일을 다뤄요. 명령을 실행하기 전에 막는 권한과 훅은 [3강](../167-harness-skills-hooks)에서, 다른 에이전트에게 일을 맡기는 서브에이전트는 [5강](../169-subagents)에서 배워요.

### 필요한 이유 (8~11쪽)

아래 두 결과는 같은 모델에 같은 부탁을 보내서 받았어요. 폴더에 `CLAUDE.md`가 있는지만 달라요.

| 비교한 것 | 규칙 없이 | 규칙 세 줄을 넣고 |
| --- | --- | --- |
| 실행한 명령 | `python main.py` | `uv run main.py` |
| 금액 | `13000` | `13,000원` |
| 말투 | 영어로 세 문장을 썼어요 | 금액만 적어서 해요체를 지켰는지 알 수 없어요 |
| 입력 토큰의 합계 | 11,061 | 11,580 |

부탁은 한 글자도 바꾸지 않았는데 명령과 금액이 팀 규칙대로 나왔어요. 대신 규칙 세 줄이 요청마다 함께 들어가서, 요청 세 번의 입력을 더하면 519토큰이 늘었어요.

### 규칙을 넣었는데도 지키지 않은 실행 (12쪽)

규칙 파일은 모델이 읽는 글이라서, 모델이 규칙과 다르게 움직여도 막히지 않아요. 규칙을 넣고 리눅스 서버에서 여섯 번 실행했을 때는 여섯 번 모두 `uv run main.py`를 실행하고 `13,000원`이라고 답했어요. 그런데 Mac(M1 Max)에서는 세 번 모두 `main.py`를 읽기만 하고 `13,000원`이라고 답했어요. 금액은 맞지만 `uv run`으로 실행한 기록이 없으니 첫 번째 규칙을 지키지 않은 거예요.

두 컴퓨터의 답은 글자까지 똑같아서, 답만 읽으면 차이를 알 수 없어요. 규칙을 지켰는지는 실행 기록의 `[도구]` 줄에서 확인해요. 폴더를 지우거나 비밀 값을 읽는 일처럼 한 번이라도 어기면 안 되는 일은 규칙 파일에만 적어 두지 말고, 3강에서 배울 권한과 훅으로 막아요.

### Claude Code가 읽는 규칙 파일 (13~15쪽)

규칙 파일의 이름은 도구마다 달라요. Claude Code는 `CLAUDE.md`를 읽고, OpenAI의 Codex CLI를 비롯한 다른 코딩 에이전트는 `AGENTS.md`를 읽어요.

| 저장소에 있는 파일 | Claude Code가 읽는 것 |
| --- | --- |
| `CLAUDE.md`만 | `CLAUDE.md` |
| `AGENTS.md`만 | `AGENTS.md` |
| 둘 다 | `CLAUDE.md`만 |
| 둘 다 있고, `CLAUDE.md` 안에 `@AGENTS.md`가 있음 | 두 파일 모두 |

`CLAUDE.md`에 `@AGENTS.md`라고 적으면 그 자리에 `AGENTS.md`의 내용이 들어가요. Claude Code는 실행한 폴더뿐 아니라 그 위쪽 폴더에 있는 `CLAUDE.md`도 읽어요. 위쪽 폴더에 `CLAUDE.md`가 하나라도 있으면 내 폴더의 `AGENTS.md`는 읽지 않으니, 규칙이 적용되지 않을 때는 위쪽 폴더부터 확인해 보세요. `claude --version`으로 버전도 확인해요. `AGENTS.md`는 [2.1.277 버전부터 읽어요](https://code.claude.com/docs/en/memory).

### 규칙 파일이 차지하는 토큰 (16~19쪽)

컨텍스트 창은 모델이 한 번에 읽는 토큰의 최대 길이예요. 시스템 프롬프트, 도구 설명, 규칙 파일, 지금까지의 대화가 모두 여기에 들어가요. 같은 인사를 세 가지 설정으로 보내고 요청 하나의 크기를 쟀어요.

| 설정 | 입력 토큰 | 첫 줄과의 차이 |
| --- | ---: | ---: |
| 도구 없음, 규칙 3줄 | 1,945 | |
| 기본 도구 22개, 규칙 3줄 | 11,893 | 9,948 |
| 도구 없음, 규칙 3줄과 상품 설명 300줄 | 12,342 | 10,397 |

규칙 파일에 상품 설명 300줄을 붙였더니 도구 22개의 설명보다 토큰을 더 썼어요. 모델은 이전 요청을 기억하지 못해서, Claude Code가 규칙 파일과 도구 설명을 호출할 때마다 다시 보내요. 도구를 하나씩 열 번 쓰면 모델을 열한 번 호출하니, 상품과 상관없는 부탁에도 300줄이 열한 번 들어가요. 클라우드 모델에서는 그만큼 요금이 늘고, 로컬 모델에서는 답이 늦게 와요.

대화가 길어져 창이 차면 Claude Code가 앞의 대화를 요약해서 줄여요(compact). 이때 대화하면서 한 부탁은 요약에서 빠질 수 있어요. 프로젝트 맨 위 폴더의 `CLAUDE.md`는 [요약한 뒤에 파일에서 다시 읽으니](https://code.claude.com/docs/en/context-window), 계속 지킬 규칙은 파일에 적어 둬요.

### 규칙을 적는 방법 (20~21쪽)

"알아서 잘"이나 "보기 좋게"라고 적으면 지켰는지 확인할 기준이 없어요. 실행할 명령이나 예시를 넣어서 고쳐요.

| 고치기 전 | 고친 뒤 | 달라지는 점 |
| --- | --- | --- |
| 실행은 알아서 잘 해요 | `uv run 파일이름`으로 실행해요 | 어떤 명령을 쓸지 정해져요 |
| 금액을 보기 좋게 써요 | 금액은 "9,500원"처럼 써요 | 예시를 보고 쉼표와 단위를 맞춰요 |
| 테스트를 잘 해요 | 커밋하기 전에 `uv run pytest`가 통과해야 해요 | 테스트를 실행해서 지켰는지 확인해요 |
| 상품 설명 300줄 붙여 넣기 | 상품 설명은 `docs/products.md`를 읽어요 | 필요할 때만 파일을 열어요 |

예시에는 실제 답과 다른 값을 적어요. 실습에서 쓰는 규칙에는 일부러 실제 합계와 똑같은 "13,000원"을 적었어요. 이러면 에이전트가 규칙대로 쉼표를 넣었는지, 예시를 그대로 베꼈는지 답만 봐서는 구분할 수 없어요.

### 실무에서 쓰는 방식 (22~23쪽)

| 연습에서 한 것 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| `CLAUDE.md`를 내 폴더에만 두기 | Git에 커밋하고, 규칙을 바꿀 때도 PR로 검토해요 | 팀원마다 에이전트가 다른 명령을 실행해요 | 규칙 한 줄을 고치고, 바꾼 이유를 PR 설명처럼 적어 보세요 |
| 필요할 때마다 규칙 추가하기 | 이제 쓰지 않는 명령과 서로 반대되는 규칙을 정기적으로 지워요 | 두 규칙이 부딪치면 [모델이 하나를 임의로 골라요](https://code.claude.com/docs/en/memory) | 해요체 규칙 아래에 "답은 영어로 써요"를 추가하고 어느 쪽을 따르는지 보세요 |
| 규칙을 세 줄만 쓰기 | 길이를 재고, 가끔 쓰는 절차는 필요할 때만 읽는 스킬(3강)로 옮겨요 | 파일이 길어질수록 에이전트가 규칙을 덜 지켜요 | `wc -l -m CLAUDE.md`로 줄 수와 글자 수를 재 보세요 |
| 파일 하나에 모든 규칙 적기 | 나만 쓰는 설정은 `CLAUDE.local.md`에 적고 `.gitignore`에 넣어요 | 내 테스트 서버 주소가 팀원의 에이전트에도 전달돼요 | 내 프로젝트의 규칙을 팀이 함께 지킬 것과 나만 쓸 것으로 나눠 보세요 |

공식 문서는 `CLAUDE.md` 하나를 200줄 아래로 쓰라고 해요. 그런데 이 수업 저장소의 `training/CLAUDE.md`는 168줄인데도 16,121자라서, 앞에서 상품 설명 300줄을 붙인 파일(14,117자)보다 길어요. 한 줄에 긴 문장을 적었기 때문이니, 줄 수와 글자 수를 함께 재요.

`AGENTS.md`만 쓰는 저장소에 나만 쓰는 `CLAUDE.local.md`를 추가하면, 내 컴퓨터에서는 Claude Code가 `AGENTS.md`를 읽지 않아요. 이때는 `CLAUDE.md`를 만들고 `@AGENTS.md`를 적어서 팀 규칙을 불러와요.

### 장단점

| 규칙을 전하는 방법 | 장점 | 단점 |
| --- | --- | --- |
| 대화에서 부탁하기 | 파일을 만들지 않고 바로 적어요 | 새 대화마다 다시 적어야 하고, 대화를 요약할 때 빠질 수 있어요 |
| `CLAUDE.md`에 적기 | 한 번 적어 커밋하면 팀원이 여는 모든 대화에 적용돼요 | 요청마다 토큰을 쓰고, 모델이 지키지 않을 때도 있어요 |
| 권한과 훅으로 막기 | 모델이 무엇을 고르든 정한 명령을 막아요 | 말투나 코드 모양처럼 판단이 필요한 규칙은 적기 어려워요 |

### 선택 기준

- 이번 한 번만 필요한 부탁은 대화에 적어요.
- 실행 명령, 이름 짓는 방법, 테스트 명령처럼 매번 필요한 것은 규칙 파일에 적어요. Claude Code만 쓰면 `CLAUDE.md`에, 여러 도구를 함께 쓰면 `AGENTS.md`에 적고 `CLAUDE.md`에서 `@AGENTS.md`로 불러와요.
- 한 달에 한 번 쓰는 긴 절차나 상품 설명은 다른 파일에 두고 경로만 적어요.
- 한 번만 어겨도 데이터가 지워지거나 비밀 값이 새는 일은 권한과 훅으로 막아요.

## 실습

### 0. Claude Code를 로컬 모델로 실행하기 (5~7쪽)

Claude Code를 설치해요. macOS는 `brew install --cask claude-code`, Windows는 `winget install Anthropic.ClaudeCode`예요. 이 강의의 나머지 명령은 macOS에서는 터미널에, Windows에서는 Git Bash에 입력해요.

Ollama는 그래픽 메모리가 24GiB보다 적은 컴퓨터에서 컨텍스트 창을 4,096토큰으로 열어요. Claude Code의 시스템 프롬프트와 도구 설명만으로도 이 크기를 넘기 때문에, 창을 32K로 늘린 모델을 따로 만들어요. 빈 폴더에 아래 내용으로 `Modelfile`을 만들고 명령을 실행해요.

```
FROM qwen3:4b-instruct-2507-q4_K_M
PARAMETER num_ctx 32768
```

```bash
ollama create qwen3-4b-32k -f Modelfile
```

Ollama는 Anthropic API와 같은 형식으로 보낸 요청도 받아요. 환경 변수 세 개를 설정하면 Claude Code가 Anthropic 서버 대신 내 컴퓨터의 Ollama에 요청해요. 새 터미널을 열면 이 세 줄을 다시 실행해야 해요.

```bash
export ANTHROPIC_AUTH_TOKEN=ollama
export ANTHROPIC_API_KEY=""
export ANTHROPIC_BASE_URL=http://localhost:11434
```

대화하며 쓸 때는 `ollama launch claude --model qwen3-4b-32k`를 실행하면 같은 설정으로 열려요.

이 강의의 [project](./project) 폴더를 `~/shop-app`으로 복사하고 `src`의 파일 두 개도 같은 폴더에 넣어요. 강의 저장소 안에서 그대로 실행하면 위쪽 폴더의 `CLAUDE.md`까지 읽어서 결과가 달라져요.

```bash
cp -r project ~/shop-app
cp src/show_run.py src/add_product.py ~/shop-app/
cd ~/shop-app
```

실습에서는 질문을 한 번 보내고 답을 받으면 끝나는 `claude -p`를 써요. 실행 기록은 [show_run.py](./src/show_run.py)로 줄여서 에이전트가 호출한 도구, 도구의 결과, 마지막 답, 입력 토큰만 봐요.

- `입력 합계`는 모델을 호출할 때마다 보낸 토큰을 모두 더한 값이에요. 세 번 호출했다면 컨텍스트 창에 한 번에 들어간 양은 이 값보다 훨씬 적어요.
- `주고받기`는 도구를 쓴 횟수에 1을 더한 값이에요.
- 명령에 `--include-partial-messages`를 더하면 요청마다 보낸 토큰이 `[요청]` 줄에 나와요.

### 1. 규칙 없이, 규칙 넣고 (8~12쪽)

[main.py](./project/main.py)는 스프링노트 두 개와 형광펜 한 개의 합계를 출력해요. 규칙 파일이 없는 상태에서 먼저 실행해요.

```bash
claude -p "현재 폴더의 main.py를 실행하고, 출력된 합계를 알려 주세요." --model qwen3-4b-32k \
  --tools Read,Bash --allowedTools "Bash(uv run *)" "Bash(python *)" "Bash(python3 *)" \
  --output-format stream-json --verbose | uv run show_run.py
```

`--tools`는 에이전트가 쓸 수 있는 도구이고, `--allowedTools`는 묻지 않고 실행해도 되는 명령이에요. `uv run`과 `python`을 모두 허용했으니 어느 쪽을 쓸지는 에이전트가 골라요. 끝에 별표를 붙이면 어떤 파이썬 파일이든 묻지 않고 실행하니, 내 프로젝트에서는 3강처럼 명령 하나만 허용해요.

```
[시작] 쓸 수 있는 도구 2개
[도구] Bash {"command": "ls -la"}
[결과] total 12 / drwxr-xr-x 2 runner runner 4096 Jan  2 14:58 . / drwx------ 3 runner runner 4096 Jan  2 14:58 .. / -rw-r--r--
[도구] Bash {"command": "python main.py"}
[결과] 13000
[답] The main.py file has executed successfully and the output is 13000.

I've run the Python script and retrieved the result. The sum calculated by the main.py file is 13000.
[기록] 주고받기 3번, 입력 합계 11,061토큰
```

이번에는 [CLAUDE.md.example](./project/CLAUDE.md.example)을 `CLAUDE.md`로 복사하고 위의 `claude -p` 명령을 그대로 다시 실행해요.

```bash
cp CLAUDE.md.example CLAUDE.md
```

```markdown
# 쇼핑몰 주문 계산기

- 파이썬 파일은 `uv run 파일이름`으로 실행해요. `python`으로 실행하지 않아요.
- 답은 해요체로 짧게 써요.
- 금액은 "13,000원"처럼 쉼표와 원을 붙여요.
```

```
[시작] 쓸 수 있는 도구 2개
[도구] Bash {"command": "ls -la"}
[결과] total 16 / drwxr-xr-x 2 runner runner 4096 Jan  2 14:59 . / drwx------ 4 runner runner 4096 Jan  2 14:59 .. / -rw-r--r--
[도구] Bash {"command": "uv run main.py"}
[결과] 13000
[답] 13,000원
[기록] 주고받기 3번, 입력 합계 11,580토큰
```

- `[도구]` 줄의 명령이 `python main.py`에서 `uv run main.py`로 바뀌었고, 금액에는 쉼표와 원이 붙었어요.
- 같은 명령을 세 번 더 실행해서 `uv run main.py`가 몇 번 나오는지 세어 보세요. 리눅스 서버에서는 여섯 번 모두 나왔고 M1 Max에서는 세 번 모두 나오지 않았으니, 한 번도 나오지 않는다고 설정이 잘못된 것은 아니에요.
- `CLAUDE.md`의 예시를 "9,500원"으로 바꾸고 다시 실행해 보세요. 그래도 13,000원이라고 답하면 예시를 베끼지 않고 실제 합계를 적은 거예요.

### 2. 규칙 파일이 들어갔는지 확인하기 (13~15쪽)

`--tools ""`로 도구를 모두 끄면 모델이 파일을 열어 볼 수 없어요. 그런데도 규칙대로 답하면 Claude Code가 규칙 파일의 내용을 요청에 넣어 보냈다는 뜻이에요. 비교할 수 있게 규칙 파일을 지운 상태에서 먼저 물어봐요. 원본은 `CLAUDE.md.example`에 남아 있어요.

```bash
rm CLAUDE.md
claude -p "이 프로젝트에서 파이썬 파일은 어떤 명령으로 실행해요? 규칙에 적힌 대로 알려 주세요." \
  --model qwen3-4b-32k --tools "" --output-format stream-json --verbose | uv run show_run.py
```

답이 마흔 줄쯤 나와서 앞부분과 기록만 옮겼어요.

```
[시작] 쓸 수 있는 도구 0개
[답] 파이썬 파일을 실행하기 위한 명령은 **`python`** 또는 **`python3`**입니다.

- 일반적으로 `python` 명령어를 사용하면, 시스템에서 설치된 파이썬 2 또는 3의 최신 버전이 실행됩니다.
- 더 명확한 버전을 지정하고 싶다면, `python3`을 사용하는 것이 권장됩니다. (파이썬 3이 기본적으로 설치되어 있음을 가정합니다.)
…
[기록] 주고받기 1번, 입력 합계 1,807토큰
```

규칙 파일이 없으니 우리 팀의 `uv run` 대신 흔히 쓰는 `python`을 안내했어요. 이제 같은 규칙을 `AGENTS.md`에만 적고 위의 `claude -p` 명령을 다시 실행해요.

```bash
cp CLAUDE.md.example AGENTS.md
```

```
[시작] 쓸 수 있는 도구 0개
[답] 파이썬 파일은 `uv run 파일이름`으로 실행해요.
[기록] 주고받기 1번, 입력 합계 1,961토큰
```

폴더에 `CLAUDE.md`가 없어서 Claude Code가 `AGENTS.md`를 읽었어요. 입력은 1,807토큰에서 1,961토큰으로 154토큰이 늘었는데, 규칙 세 줄이 더 들어간 만큼이에요. 마지막으로 `CLAUDE.md`에 `@AGENTS.md` 한 줄만 적고 한 번 더 실행해요.

```bash
echo "@AGENTS.md" > CLAUDE.md
```

```
[시작] 쓸 수 있는 도구 0개
[답] 파이썬 파일은 `uv run 파일이름`으로 실행해요.
[기록] 주고받기 1번, 입력 합계 1,989토큰
```

이번에는 `CLAUDE.md`의 내용을 `@AGENTS.md` 대신 "- 답은 해요체로 써요." 한 줄로 바꾸고 다시 실행해 보세요. `AGENTS.md`가 폴더에 있어도 불러오는 줄이 없어서 `uv run` 규칙이 전달되지 않아요.

### 3. 컨텍스트 창에 들어가는 양 재기 (16~19쪽)

같은 인사를 세 가지 설정으로 보내요. 이번에는 모델을 한 번만 호출하니 입력 합계가 곧 요청 하나의 크기예요. 먼저 규칙 파일을 세 줄짜리로 되돌려요.

```bash
rm AGENTS.md
cp CLAUDE.md.example CLAUDE.md
claude -p "안녕하세요. 한 문장으로 인사해 주세요." --model qwen3-4b-32k --tools "" \
  --output-format stream-json --verbose | uv run show_run.py
```

```
[시작] 쓸 수 있는 도구 0개
[답] 안녕하세요, 어떻게 도와드릴까요?
[기록] 주고받기 1번, 입력 합계 1,945토큰
```

다음에는 명령에서 `--tools ""`를 지워서 기본 도구를 모두 켜고 실행해요. 로컬 모델에서는 답이 나오기까지 몇 분이 걸릴 수 있어요.

```
[시작] 쓸 수 있는 도구 22개
[답] 안녕하세요! 😊
[기록] 주고받기 1번, 입력 합계 11,893토큰
```

마지막으로 [add_product.py](./src/add_product.py)를 실행해서 `CLAUDE.md` 뒤에 상품 설명 300줄을 붙이고, `--tools ""`가 있는 첫 번째 명령을 다시 실행해요.

```bash
uv run add_product.py
```

```
[시작] 쓸 수 있는 도구 0개
[답] 안녕하세요! 😊
[기록] 주고받기 1번, 입력 합계 12,342토큰
```

숫자를 확인했으면 `cp CLAUDE.md.example CLAUDE.md`를 실행해서 세 줄짜리 규칙으로 되돌려요. 대화하며 쓸 때는 `/context`로 무엇이 창을 차지하는지 보고, 앞의 대화를 바로 줄이고 싶으면 `/compact`를 입력해요.

### 4. 내 프로젝트의 규칙 쓰기 (20~23쪽)

내 프로젝트에서 에이전트에게 두 번 이상 했던 부탁을 세 개 골라 규칙으로 적어 보세요. 규칙마다 지켰는지 확인할 방법을 생각해 보고, 떠오르지 않으면 명령이나 예시를 넣어 고쳐요. 다 적었으면 규칙을 넣고 세 번 실행해서 몇 번 지켰는지 세어 보세요. 자꾸 놓치는데 어기면 안 되는 규칙은 표시해 두었다가 3강에서 훅으로 만들어요.

## 명령어 요약

| 명령·파일 | 하는 일 |
| --- | --- |
| `ollama create qwen3-4b-32k -f Modelfile` | 컨텍스트 창을 32K로 늘린 모델 만들기 |
| `ANTHROPIC_BASE_URL=http://localhost:11434` | Claude Code가 내 컴퓨터의 Ollama에 요청하게 하기 |
| `claude -p "질문" --model 이름` | 한 번 묻고 끝내기 |
| `--tools Read,Bash`, `--tools ""` | 에이전트가 쓸 수 있는 도구 정하기, 모두 끄기 |
| `--allowedTools "Bash(uv run *)"` | 묻지 않고 실행해도 되는 명령 정하기 |
| `--output-format stream-json --verbose` | 실행 기록을 한 줄에 하나씩 JSON으로 받기 |
| `CLAUDE.md`, `AGENTS.md` | 에이전트가 시작할 때 읽는 규칙 파일 |
| `@AGENTS.md` | `CLAUDE.md` 안에서 다른 파일의 내용 불러오기 |
| `/context`, `/compact` | 컨텍스트 창의 사용량 보기, 앞의 대화 요약하기(대화하며 쓸 때) |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `Claude Code doesn't recognize the model "qwen3-4b-32k", so it assumes a context window of 1m tokens.` | Claude Code가 모르는 모델 이름이라 창 크기를 100만 토큰으로 가정했어요 | 실습에는 영향이 없어요. `CLAUDE_CODE_MAX_CONTEXT_TOKENS=32768`로 맞추면 대화를 자주 요약해서 오히려 느려져요 |
| `request (… tokens) exceeds the available context size` | 요청 하나가 모델의 컨텍스트 창보다 커요 | 0번에서 만든 32K 모델을 쓰거나 `--tools`로 도구를 줄여요 |
| 처음에 한 부탁이나 규칙과 다르게 답해요 | 도구 결과가 쌓여 창을 넘으면 Ollama가 오래된 메시지부터 빼요. 첫 메시지에 들어 있던 규칙도 함께 빠져요 | `ollama ps`의 `CONTEXT`를 확인하고 32K 모델로 실행해요 |
| 한 번 묻는 데 몇 분이 걸려요 | 기본 도구의 설명만 1만 토큰쯤이에요 | `--tools`로 필요한 도구만 켜요 |
| `Claude requested permissions to read from … but you haven't granted it yet.` | 실행한 폴더 밖의 파일은 허락을 받아야 읽는데, `claude -p`는 중간에 물어볼 수 없어요 | 프로젝트 폴더에서 실행하거나 `--allowedTools`로 허용해요 |
| 규칙을 적었는데 지키지 않아요 | 규칙의 기준이 모호하거나 모델이 규칙을 놓쳤어요 | 명령과 예시를 넣어 짧게 고치고, 어기면 안 되는 일은 3강의 권한과 훅으로 막아요 |

## 강사용

<details>
<summary>출력을 다시 받는 방법, 버전, 근거</summary>

```bash
python3 tools/gen_responses.py          # 166-01~08, 번호를 붙이면 하나만 다시 받아요
python3 tools/gen_slides_extra.py       # 166-09, 이 저장소의 규칙 파일 크기
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides harness-rules-slides.html
node ../tools/export.js slides harness-rules-slides.pdf
```

- 모델은 Qwen3 4B Instruct 2507(Q4_K_M)에 `num_ctx 32768`을 붙인 것이에요. `gen_responses.py`는 로그인 정보가 없는 빈 HOME에서 실행해서 Anthropic 계정, 구독, API 키를 쓰지 않아요.
- 규칙을 넣은 실행(166-02)은 같은 환경에서 다섯 번 더 받았어요. 여섯 번 모두 모델을 세 번 호출해 `uv run main.py`를 실행하고 "13,000원"이라고 답했어요. 다른 것은 첫 행동뿐이라, 다섯 번은 `ls -la`를, 한 번은 `Read`로 `main.py`를 먼저 호출했어요. 입력 합계는 11,580~11,678토큰이에요.
- 166-02는 같은 날 상품 이름만 다른 이전 예제로도 한 번 받았고, 그때도 `uv run main.py`를 실행하고 "13,000원"이라고 답했어요. 2026년 12월 21일에는 명령과 금액은 지키고 답을 영어로 했어요.
- M1 Max에서는 2026년 12월 23일에 Claude Code 2.1.352로 이전 예제를 실행했어요. 규칙 없이는 두 번 모두 `python3 main.py`를 실행했고, 규칙을 넣으면 세 번 모두 읽기만 하고 "13,000원"이라고 답했어요. 예시 금액을 9,500원으로 바꿔도 13,000원이라고 답했어요.
- `CLAUDE_CODE_MAX_CONTEXT_TOKENS=32768`을 정하고 기본 도구로 실행했을 때는 첫 답 뒤에 자동 요약이 돌아 17분 넘게 걸렸어요.
- `num_ctx 4096`인 모델에 기본 도구를 모두 켜고 인사를 보내면 `request (11698 tokens) exceeds the available context size (4096 tokens)`로 끝나요(M1 Max, 2026년 12월 23일).
- `[기록]`의 두 숫자는 `result` 줄의 `num_turns`와 `usage`예요. 17쪽의 9,948과 10,397은 실행끼리의 차이이고, 18·19쪽의 띠는 길이를 재지 않고 그린 그림이에요. 21·22쪽의 `docs/products.md`와 폴더 구조는 설명하려고 만든 예시예요.
- `.claude/rules/`, `~/.claude/CLAUDE.md`, 자동 메모리, 하위 폴더의 규칙 파일은 다루지 않아요.
- 근거(2027년 1월 3일에 확인): Claude Code 문서의 [CLAUDE.md와 AGENTS.md](https://code.claude.com/docs/en/memory), [컨텍스트 창과 요약](https://code.claude.com/docs/en/context-window), [사용 방법 모음](https://code.claude.com/docs/en/best-practices), Codex 문서의 [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트와 하네스 1강 · 워크플로와 에이전트](../165-workflow-vs-agent) · [커리큘럼](../README.md) · [다음: AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP →](../167-harness-skills-hooks)

<!-- /curriculum:nav -->
