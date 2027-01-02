# AI 에이전트와 하네스 2강 · 하네스 1: 규칙과 컨텍스트

> 코딩 에이전트에게 일을 시키면 매번 같은 부탁("`uv run`으로 실행해요", "금액에는 쉼표를 넣어요")을 다시 적게 돼요. 이런 약속을 파일로 적어 두면 에이전트가 시작할 때마다 읽어요. 모델 둘레에 붙이는 이런 장치를 통틀어 하네스(harness)라고 해요. 이 강의에서는 Claude Code를 Anthropic 계정 없이 Ollama 로컬 모델로 돌려서, `CLAUDE.md`와 `AGENTS.md`가 답을 어떻게 바꾸는지, 그리고 그 규칙과 도구 설명이 대화 창(컨텍스트)을 얼마나 차지하는지 숫자로 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/166-harness-rules/harness-rules-slides.html) · [PDF 받기](https://axroadmap.com/decks/166-harness-rules/harness-rules-slides.pdf) | [AI 에이전트와 하네스 1강 · 워크플로와 에이전트](../165-workflow-vs-agent) | [AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP](../167-harness-skills-hooks) |

<!-- /curriculum:top -->

> 출력 칸은 Claude Code 2.1.353, Ollama 0.40.25, Qwen3 4B Instruct 2507(Q4_K_M, 대화 창 32K)로 실제로 받은 결과예요. Claude Code는 같은 질문에도 매번 조금씩 다르게 움직여서, 여러분 화면은 다를 수 있어요.

## 학습 목표

- Claude Code를 API 키나 계정 없이 Ollama 로컬 모델로 실행해요.
- `CLAUDE.md`에 규칙을 적고, 규칙이 있을 때와 없을 때 에이전트가 고른 명령과 답을 비교해요.
- `AGENTS.md`만 있을 때와 `CLAUDE.md`의 `@AGENTS.md` 불러오기를 확인하고, 여러 도구를 함께 쓸 때 어디에 규칙을 둘지 정해요.
- 규칙 파일과 도구 설명이 매 요청마다 대화 창을 차지한다는 것을 토큰 수로 보고, 규칙을 짧게 쓰는 까닭을 말해요.
- 규칙 파일은 부탁이라서 모델이 놓칠 수 있다는 것을 실제 실행으로 확인해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `uv run`으로 파이썬 파일 실행 | 터미널과 Git 10강 |
| Ollama 설치, `ollama pull`, 대화 창과 토큰 | LLM API와 프롬프팅 1강 |
| 도구 호출 반복, 도구 설명이 프롬프트에 들어가는 것 | 도구 호출과 MCP 1강 |
| 워크플로와 에이전트 | 1강 |

번외 [AI 에이전트 하네스 만들기](../extras/agent-harness)가 이 강의와 다음 강의의 큰 그림이에요. 번외는 Claude 모델로 실행한 장면을, 이 강의는 키 없이 내 컴퓨터에서 직접 해 보는 장면을 다뤄요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 같은 부탁을 매번 하는 문제와 `CLAUDE.md`, 하네스 여섯 칸 |
| 2 · 준비 | 5~7 | 32K 대화 창 모델 만들기, 환경 변수 셋과 `ollama launch claude`, `show_run.py`가 찍는 다섯 가지 |
| 3 · 규칙 없이, 규칙 넣고 | 8~12 | 규칙 없이 `python3`와 "13000", 규칙 세 줄, `uv run`과 "13,000원"을 지키고 말투를 놓친 실행, 비교 표, 규칙 파일은 부탁 |
| 4 · 규칙 파일 이름 | 13~15 | 도구 없이 묻기, `AGENTS.md`만과 `@AGENTS.md`, 어느 파일에 둘까 |
| 5 · 대화 창 | 16~19 | 같은 인사의 입력 토큰 1,949·11,897·12,946, 막대로 나눠 보기, 요청마다 다시 보내기, 요약(compact) |
| 6 · 좋은 규칙 | 20~21 | 명령 그대로·예·확인할 수 있게·짧게, 긴 자료는 길만 적기 |
| 7 · 실제 상황 | 22~23 | 팀 레포의 `AGENTS.md`, 이 레포의 규칙 파일 크기 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **하네스**: 모델을 뺀 나머지예요. 규칙 파일, 도구, 반복, 권한과 훅, 검사, 나눠 맡기기를 붙여 같은 모델이 일을 더 잘하게 만들어요. 이 강의는 규칙 파일과 대화 창을, 3강은 스킬·훅·권한·MCP를 다뤄요.
- **규칙 파일**: Claude Code는 프로젝트 폴더의 `CLAUDE.md`를, 없으면 `AGENTS.md`를 시작할 때 읽어 대화 창에 넣어요. Codex CLI는 `AGENTS.md`를 읽어요.
- **대화 창(컨텍스트)**: 모델이 한 번에 볼 수 있는 토큰 수예요. 에이전트는 요청마다 시스템 프롬프트, 도구 설명, 규칙 파일, 지금까지의 대화와 도구 결과를 모두 다시 보내요. 창이 차면 Claude Code는 앞 대화를 요약해서 줄여요(compact).

| 파일 | 누가 읽나요 | 언제 쓰나요 |
| --- | --- | --- |
| `CLAUDE.md` | Claude Code | Claude Code만 쓸 때 |
| `AGENTS.md` | Codex CLI 등 여러 도구, Claude Code는 `CLAUDE.md`가 없을 때 | 여러 도구를 함께 쓸 때 공통 규칙 |
| `CLAUDE.md` 안의 `@AGENTS.md` | Claude Code | 공통 규칙은 `AGENTS.md`에 두고 Claude Code도 읽게 할 때 |

## 실습

### 0. Claude Code를 로컬 모델로 띄우기

Claude Code를 설치해요. 공식 설치 방법은 macOS `brew install --cask claude-code`, Windows `winget install Anthropic.ClaudeCode`예요.

Claude Code는 시스템 프롬프트와 도구 설명만으로 수천에서 만 토큰을 넘게 써요. Ollama의 기본 대화 창(그래픽 메모리가 24GiB보다 적은 컴퓨터에서 4,096토큰)으로는 모자라서, 대화 창을 32K로 늘린 모델을 하나 만들어요. 빈 폴더에 `Modelfile`을 만들어요.

```
FROM qwen3:4b-instruct-2507-q4_K_M
PARAMETER num_ctx 32768
```

```bash
ollama create qwen3-4b-32k -f Modelfile
```

Claude Code가 Anthropic 서버 대신 내 컴퓨터의 Ollama로 요청을 보내도록 환경 변수 셋을 정해요. Ollama가 Anthropic API와 같은 모양의 주소를 열어 줘서 키 없이 돌아가요.

```bash
export ANTHROPIC_AUTH_TOKEN=ollama
export ANTHROPIC_API_KEY=""
export ANTHROPIC_BASE_URL=http://localhost:11434
```

Ollama가 이 설정을 대신 해 주는 명령도 있어요.

```bash
ollama launch claude --model qwen3-4b-32k
```

이 강의의 예제는 결과를 비교하기 쉽게 한 번 묻고 끝나는 `claude -p "질문"`으로 실행해요. `--tools`로 쓸 수 있는 도구를 정하고, `--output-format stream-json --verbose`로 받은 실행 기록을 [src/show_run.py](./src/show_run.py)로 줄여 봐요.

```bash
claude -p "질문" --model qwen3-4b-32k --tools Read,Bash --output-format stream-json --verbose | uv run show_run.py
```

`show_run.py`는 에이전트가 부른 도구(`[도구]`), 받은 결과(`[결과]`), 마지막 답(`[답]`), 주고받은 횟수와 입력 토큰 합계(`[기록]`)만 찍어요.

- 입력 합계는 모델을 부를 때마다 보낸 토큰을 모두 더한 값이에요. 모델을 한 번만 불렀으면 요청 하나의 크기와 같아요. 여러 번 불렀으면 대화 창이 그만큼 찬 것이 아니에요.
- 주고받기는 도구 결과를 받은 횟수에 1을 더한 값이에요. 도구 둘을 한꺼번에 부르면 모델을 부른 횟수보다 커요.
- 요청마다 얼마를 보냈는지 보려면 명령에 `--include-partial-messages`를 더해요. 맨 끝에 `[요청]` 줄이 나와요. 이 강의의 출력은 이 옵션 없이 받아서 합계만 있어요.

### 1. 규칙 없이, 규칙 넣고

이 강의 폴더에서 [project](./project) 폴더를 `~/shop-app`으로 복사하고, 결과를 줄여 줄 `show_run.py`와 3절에서 쓸 `add_product.py`도 그 안에 넣어요.

```bash
cp -r project ~/shop-app
cp src/show_run.py src/add_product.py ~/shop-app/
cd ~/shop-app
```

[project/main.py](./project/main.py)는 스프링노트 두 개와 형광펜 한 개의 합계를 찍어요. 규칙 파일 없이 부탁해요.

```bash
claude -p "현재 폴더의 main.py를 실행하고, 출력된 합계를 알려 주세요." --model qwen3-4b-32k \
  --tools Read,Bash --allowedTools "Bash(uv run *)" "Bash(python *)" "Bash(python3 *)" \
  --output-format stream-json --verbose | uv run show_run.py
```

`--allowedTools`는 묻지 않고 실행해도 되는 명령이에요. `uv run`과 `python` 둘 다 열어 두고, 에이전트가 무엇을 고르는지 봐요. 별표(`*`)를 붙이면 어떤 파이썬 코드든 묻지 않고 돌아요. 지금은 연습 폴더라서 넓게 열었어요. 내 프로젝트에서는 3강처럼 명령 하나까지 좁혀요.

```
[시작] 쓸 수 있는 도구 2개
[도구] Bash {"command": "ls -la main.py"}
[결과] -rw-r--r-- 1 root root 268 Dec 21 03:25 main.py
[도구] Bash {"command": "python3 main.py"}
[결과] 13000
[답] `main.py` 파일을 실행한 결과로 출력된 합계는 **13000**입니다.
[기록] 주고받기 3번, 입력 합계 10,987토큰
```

에이전트는 `python3 main.py`를 골랐고, 숫자는 쉼표 없이 "13000"으로 답했어요. 이제 [project/CLAUDE.md.example](./project/CLAUDE.md.example)을 `CLAUDE.md`로 복사하고 같은 명령을 다시 실행해요.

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
[도구] Read {"file_path": "~/shop-app/main.py"}
[결과] 1	PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000} / 2	 / 3	 / 4	def total(order: dict) -> int: / 5	    result = 0 /
[도구] Bash {"command": "uv run main.py", "timeout": 30000}
[결과] 13000
[답] The sum of the order is 13,000원.
[기록] 주고받기 3번, 입력 합계 11,584토큰
```

- 이번에는 `uv run main.py`로 실행했고, 금액도 "13,000원"으로 썼어요. 규칙 세 줄 가운데 두 줄대로 나왔어요.
- 그런데 규칙에 적은 예시 금액이 이 주문의 합계와 같은 13,000원이에요. 규칙을 따른 건지 예시를 베낀 건지는 이 실행만으로 알 수 없어요. `CLAUDE.md`의 예시를 "9,500원"으로 바꾸고 다시 돌려 봐요. 예시는 실제 답과 다른 값으로 적어요.
- 입력 합계 11,584는 모델을 세 번 부르며 보낸 토큰을 더한 값이에요. 요청 하나는 평균 3,861토큰쯤이에요.
- 해요체 규칙은 놓쳤어요. 답이 아예 영어로 나왔어요. 작은 모델일수록 이런 일이 잦지만, 큰 모델도 대화가 길어지면 규칙을 잊어요.
- 규칙 파일은 부탁이에요. 꼭 지켜야 하는 것(지우면 안 되는 파일, 실행하면 안 되는 명령)은 3강의 권한과 훅으로 강제해요.
- 같은 명령을 다시 돌리면 결과가 달라질 수 있어요. 앞선 시험에서는 규칙이 있는데도 `main.py`를 읽기만 하고 머릿속으로 계산한 적도 있었어요. M1 Max에서는 세 번 모두 그랬어요(2026-12-23). "13,000원"이라고 맞게 답했지만 `uv run main.py`는 부르지 않았어요. 실행했는지는 답이 아니라 `[도구]` 줄로 봐요.

### 2. 규칙 파일은 정말 들어갈까

도구를 하나도 주지 않고(`--tools ""`) 물으면, 모델은 파일을 열어 볼 수 없어요. 그래도 규칙대로 답한다면 규칙 파일이 처음부터 대화 창에 들어 있다는 뜻이에요. 먼저 `CLAUDE.md`를 지우고 물어요. 원본은 `CLAUDE.md.example`에 남아 있어요.

```bash
rm CLAUDE.md
```

```bash
claude -p "이 프로젝트에서 파이썬 파일은 어떤 명령으로 실행해요? 규칙에 적힌 대로 알려 주세요." \
  --model qwen3-4b-32k --tools "" --output-format stream-json --verbose | uv run show_run.py
```

```
[시작] 쓸 수 있는 도구 0개
[답] 파이썬 파일을 실행하기 위해서는 일반적으로 다음 명령어를 사용합니다:

```bash
python filename.py
```

또는 더 새롭거나 특정 버전의 파이썬을 사용하고 싶다면:

```bash
python3 filename.py
```

또는 특정 버전의 파이썬을 명시할 경우:

```bash
python3.10 filename.py
```

이 명령어들은 파이썬 인터프리터를 실행하고, 지정한 `.py` 파일을 실행하는 데 사용됩니다.  
파이썬 파일이 있는 디렉터리에서 실행할 때는 해당 파일이 현재 디렉터리에 존재해야 하며, 파일 이름은 확장자 `.py`를 포함해야 합니다.

⚠️ **주의**: 파이썬 파일을 실행할 때는 그 파일이 안전한지, 보안 상 문제를 일으키지 않을지 확인해야 합니다. 특히 제어되지 않은 코드나 외부 입력을 처리하는 파일은 위험할 수 있습니다.

> 이 정보는 일반적인 파이썬 실행 방식에 기반한 안전한 지침입니다. 규칙에 따라, 파이썬 파일을 실행하는 명령어를 위와 같이 알려드립니다.
[기록] 주고받기 1번, 입력 합계 1,812토큰
```

규칙이 없으니 흔한 `python filename.py`를 길게 설명했어요. 마지막 줄의 "규칙에 따라"는 질문의 말을 따라 한 거예요. 이번에는 같은 내용을 `CLAUDE.md` 없이 `AGENTS.md`에만 적고, 위의 `claude -p` 명령을 다시 실행해요.

```bash
cp CLAUDE.md.example AGENTS.md
```

```
[시작] 쓸 수 있는 도구 0개
[답] 파이썬 파일은 `uv run 파일이름`으로 실행해요.
[기록] 주고받기 1번, 입력 합계 1,965토큰
```

마지막으로 `AGENTS.md`는 그대로 두고, `CLAUDE.md`에는 `@AGENTS.md` 한 줄만 적어요. 그리고 같은 명령을 한 번 더 실행해요.

```bash
echo "@AGENTS.md" > CLAUDE.md
```

```
[시작] 쓸 수 있는 도구 0개
[답] 파이썬 파일은 `uv run 파일이름`으로 실행해요.
[기록] 주고받기 1번, 입력 합계 1,994토큰
```

- 둘 다 규칙대로 `uv run 파일이름`이라고 답했어요. Claude Code는 `CLAUDE.md`가 없으면 `AGENTS.md`를 읽고, `CLAUDE.md` 안의 `@파일이름`은 그 파일을 불러와 함께 넣어요.
- 입력 토큰이 1,965에서 1,994로 조금 늘었어요. 불러오기 줄 자체도 들어가기 때문이에요.
- 팀에서 Claude Code와 Codex CLI를 함께 쓴다면 공통 규칙은 `AGENTS.md`에 쓰고, `CLAUDE.md`에는 `@AGENTS.md`와 Claude Code에만 필요한 몇 줄을 둬요.

### 3. 대화 창을 얼마나 차지할까

같은 인사말을 세 가지 설정으로 보내고 `[기록]`의 입력 합계를 비교해요. 모델을 한 번만 불러서 합계가 곧 요청 하나의 크기예요. 셋 다 1절의 세 줄 규칙이 있는 폴더라서, 먼저 규칙 파일을 1절처럼 되돌려요.

```bash
rm AGENTS.md
cp CLAUDE.md.example CLAUDE.md
```

첫째는 도구 없이 보내요(`--tools ""`).

```bash
claude -p "안녕하세요. 한 문장으로 인사해 주세요." --model qwen3-4b-32k --tools "" \
  --output-format stream-json --verbose | uv run show_run.py
```

```
[시작] 쓸 수 있는 도구 0개
[답] 안녕하세요! 😊
[기록] 주고받기 1번, 입력 합계 1,949토큰
```

둘째는 `--tools`를 빼서 기본 도구를 모두 켜요. 로컬 모델에서는 몇 분이 걸릴 수 있어요.

```bash
claude -p "안녕하세요. 한 문장으로 인사해 주세요." --model qwen3-4b-32k \
  --output-format stream-json --verbose | uv run show_run.py
```

```
[시작] 쓸 수 있는 도구 22개
[답] 안녕하세요! 😊
[기록] 주고받기 1번, 입력 합계 11,897토큰
```

셋째는 [src/add_product.py](./src/add_product.py)로 `CLAUDE.md` 뒤에 상품 설명 300줄을 붙이고, 첫째 명령을 그대로 다시 실행해요.

```bash
uv run add_product.py
```

```
[시작] 쓸 수 있는 도구 0개
[답] 안녕하세요! 😊
[기록] 주고받기 1번, 입력 합계 12,946토큰
```

| 설정 | 입력 토큰 |
| --- | ---: |
| 도구 0개, 규칙 3줄 | 1,949 |
| 도구 22개, 규칙 3줄 | 11,897 |
| 도구 0개, 규칙 3줄 + 300줄 | 12,946 |

다 봤으면 `cp CLAUDE.md.example CLAUDE.md`로 세 줄 규칙만 남겨요.

- 답은 셋 다 같은 "안녕하세요! 😊"인데, 보낸 토큰은 여섯 배 넘게 차이 나요. 기본 도구 22개의 설명만으로 1만 토큰 가까이 들어요.
- 300줄짜리 규칙 파일은 도구 22개보다 더 커요. 규칙 파일은 질문할 때마다 다시 들어가서, 길면 길수록 매번 돈(클라우드 모델)이나 시간(로컬 모델)이 들고 정작 읽어야 할 코드가 들어갈 자리가 줄어요.
- 대화가 길어져 창이 차면 Claude Code는 앞 대화를 요약해서 줄여요. 공식 문서에 따르면 프로젝트 맨 위의 `CLAUDE.md`는 요약한 뒤에도 파일에서 다시 읽어 넣어요. 대화 중에 말로 한 부탁은 요약에 묻힐 수 있으니, 계속 지킬 약속은 `CLAUDE.md`에 적어요.
- 대화형으로 쓸 때는 `/context`로 무엇이 창을 차지하는지, `/compact`로 지금 요약하기를 할 수 있어요.

### 4. 좋은 규칙 쓰기

| 이렇게 | 이렇게는 말고 | 까닭 |
| --- | --- | --- |
| `uv run 파일이름`으로 실행해요 | 실행은 알아서 잘 해요 | 명령이 그대로 있어야 따라 할 수 있어요 |
| 금액은 "13,000원"처럼 써요 | 금액을 보기 좋게 써요 | 예가 있으면 덜 흔들려요 |
| 커밋 전에 `uv run pytest`가 통과해야 해요 | 테스트를 잘 해요 | 기계가 확인할 수 있는 규칙이 좋아요 |
| 50줄 안팎, 자주 틀리는 것 위주 | 팀 문서 전체 붙여 넣기 | 매번 대화 창을 차지해요 |

상품 설명처럼 가끔만 필요한 긴 자료는 규칙 파일에 붙이지 말고 따로 두고, "상품 설명은 `docs/product.md`를 읽어요"처럼 길만 적어요. 필요할 때만 꺼내 읽는 방법은 3강의 스킬이에요.

## 명령어 요약

| 명령·파일 | 하는 일 |
| --- | --- |
| `ollama create 이름 -f Modelfile` (`PARAMETER num_ctx 32768`) | 대화 창을 늘린 모델 만들기 |
| `ANTHROPIC_BASE_URL=http://localhost:11434`, `ANTHROPIC_AUTH_TOKEN=ollama`, `ANTHROPIC_API_KEY=""` | Claude Code를 Ollama로 보내기 |
| `ollama launch claude --model 이름` | 위 설정으로 Claude Code 띄우기 |
| `claude -p "질문" --model 이름` | 한 번 묻고 끝내기 |
| `--tools Read,Bash`, `--tools ""` | 쓸 수 있는 도구 정하기 |
| `--allowedTools "Bash(uv run *)"` | 묻지 않고 실행할 명령 |
| `--output-format stream-json --verbose` | 실행 기록을 JSON 줄로 받기 |
| `--include-partial-messages` | 요청마다 보낸 입력 토큰까지 받기 |
| `CLAUDE.md`, `AGENTS.md`, `@AGENTS.md` | 규칙 파일, 공통 규칙, 불러오기 |
| `/context`, `/compact` | 대화 창 보기, 요약하기 (대화형) |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `Claude Code doesn't recognize the model "qwen3-4b-32k", so it assumes a context window of 1m tokens.` 또는 `[claude-code:unrecognized_model] …` | Claude Code가 모르는 모델 이름이라 대화 창 크기를 짐작했어요 | 실습에는 문제없어요. 맞추려면 `CLAUDE_CODE_MAX_CONTEXT_TOKENS=32768`을 정하는데, 그러면 작은 창이라 요약이 자주 일어나 느려져요 |
| `request (… tokens) exceeds the available context size` 오류가 나요 | 시스템 프롬프트와 도구 설명, 질문이 대화 창보다 커요 | `num_ctx`를 늘린 모델로 실행해요(0절) |
| 답이 엉뚱하거나 도구를 안 불러요 | 도구 결과가 쌓여 대화 창을 넘으면 Ollama가 시스템 프롬프트와 마지막 말은 남기고 그 사이의 오래된 말부터 빼요. 맨 처음 부탁과 `CLAUDE.md` 규칙은 첫 말에 있어서 먼저 빠져요 | `ollama ps`의 `CONTEXT` 칸을 보고, `num_ctx`를 늘린 모델로 실행해요(0절) |
| 한 번 묻는 데 몇 분이 걸려요 | 기본 도구 설명이 1만 토큰을 넘어요 | `--tools`로 필요한 도구만 켜요 |
| `Claude requested permissions to read from … but you haven't granted it yet.` | 그 폴더를 읽을 권한을 받지 못했어요. `claude -p`에서는 물어볼 사람이 없어 거절돼요 | 프로젝트 폴더 안에서 실행하고, 필요하면 `--allowedTools`나 3강의 `settings.json`으로 열어요 |
| 규칙을 적었는데 안 지켜요 | 규칙 파일은 부탁이에요 | 규칙을 짧고 구체적으로 고치고, 꼭 지킬 것은 3강의 권한과 훅으로 막아요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
python3 tools/gen_responses.py
python3 tools/gen_responses.py 166-02
python3 ../tools/fill_llm_responses.py 166-harness-rules
```

- 번호 없이 돌리면 전부(클라우드 작업 컴퓨터에서 약 15분), 번호를 주면 그 칸만 다시 받아요.
- 출력은 2026-12-21 클라우드 작업 컴퓨터(CPU 4개, 메모리 15GB)에서 받았어요. Claude Code 2.1.353, Ollama 0.40.25 컨테이너, 모델 파일은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`에 `num_ctx 32768`을 붙인 `qwen3-4b-32k`예요. 도구 두 개로 한 번 묻는 데 1분 안팎, 기본 도구 22개는 수 분이 걸렸어요.
- `gen_responses.py`는 Claude Code를 로그인 정보가 없는 빈 HOME 폴더로 실행해요. Anthropic 계정, 구독, API 키를 쓰지 않았다는 것을 보장하려는 거예요. 빈 HOME을 프로젝트 폴더와 같은 임시 폴더 아래에 두었을 때는 Read 도구가 계속 거절돼서(문제 해결 넷째 줄) 따로 뒀어요.
- Claude Code는 요청에 `temperature`를 따로 주지 않아서 실행마다 결과가 달라요. 166-02는 첫 실행에서 권한 문제로 실패해서 다시 받았고, 그 전 시험에서는 규칙이 있어도 `uv run` 없이 읽기만 한 결과가 나왔어요. 덱에는 받은 결과를 그대로 옮기고 "여러분 화면은 다를 수 있다"고 적어요.
- 2026-12-23에 M1 Max의 Claude Code 2.1.352로 다시 돌렸어요. 규칙 없이는 두 번 모두 `python3 main.py`를 불렀고, 규칙이 있으면 세 번 모두 읽기만 하고 "13,000원"이라고 답했어요. `num_ctx 4096` 모델로 한 번 돌렸을 때는 `uv run main.py`를 불렀어요. 예시 금액을 9,500원으로 바꿔도 13,000원이라고 답해서 예시를 베끼지는 않았어요. 2절의 세 답은 뜻이 같았고, 3절의 입력 토큰은 1,918, 12,004, 12,915였어요. 한 번 묻는 데 몇 초면 끝나요.
- `CLAUDE_CODE_MAX_CONTEXT_TOKENS=32768`을 정하고 기본 도구로 실행했을 때는 첫 답 뒤에 자동 요약이 돌아 17분 넘게 걸렸어요. 그래서 실습은 이 변수를 정하지 않고 `--tools`로 도구를 줄여요.
- 작은 로컬 모델은 Claude 모델보다 규칙과 도구 사용이 훨씬 자주 흔들려요. 번외 덱의 Claude 모델 실행 장면과 나란히 보여 주면 "같은 하네스, 다른 모델"을 비교할 수 있어요.
- 대화 창이 넘칠 때의 동작은 Ollama 0.40.25와 그 안의 llama.cpp b13494 소스, `qwen3:4b-instruct-2507-q4_K_M`의 템플릿으로 확인했어요(2026-12-22). 2026-12-23에는 M1 Max에서 실제로 넘겨 봤어요. `num_ctx 4096`으로 만든 모델에 기본 도구를 모두 켜고 인사를 보내니 `Prompt is too long · the provider said: request (11698 tokens) exceeds the available context size (4096 tokens)`로 끝났어요. 오래된 말부터 빠지는 것은 LLM API와 프롬프팅 3강의 대화로 확인했어요. `CLAUDE.md`가 시스템 프롬프트가 아니라 첫 사용자 메시지로 들어가는 것은 Claude Code 문서 "How Claude remembers your project"에서 봤어요.
- `[기록]`의 두 숫자는 마지막 `result` 줄의 `num_turns`와 `usage`예요. `usage`는 메인이 보낸 요청을 모두 더한 값이고(Claude Agent SDK 문서 "Track cost and usage", 2026-12-22 확인), 가짜 응답 서버로 요청 수와 견줘 봤어요.
- 대화 창 요약 뒤 다시 읽는 파일 목록은 Claude Code 문서 "Explore the context window"의 "What survives compaction" 표에서 확인했어요(2026-12-21).
- 사용자 폴더의 `~/.claude/CLAUDE.md`, `.claude/rules/`, 하위 폴더의 `CLAUDE.md`, 자동 메모리는 다루지 않아요.

슬라이드에만 쓰는 출력(이 레포의 `AGENTS.md`와 `training/CLAUDE.md` 줄 수와 크기)은 `tools/gen_slides_extra.py`가 모델 없이 재서 `tools/out/166-09.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
python3 tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides harness-rules-slides.html
node ../tools/export.js slides harness-rules-slides.pdf
```

- 17쪽의 칸별 숫자(도구 설명 +9,948, 규칙 300줄 +10,997)는 실행끼리의 차이로 어림한 값이고, 18·19쪽의 띠는 흐름을 보여 주는 그림이에요(18쪽의 11,584는 세 요청의 입력을 더한 실제 기록). 3쪽 말풍선과 21·22쪽의 `docs/product.md`, 폴더 구조는 설명용 예시예요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트와 하네스 1강 · 워크플로와 에이전트](../165-workflow-vs-agent) · [커리큘럼](../README.md) · [다음: AI 에이전트와 하네스 3강 · 하네스 2: 스킬·훅·권한·MCP →](../167-harness-skills-hooks)

<!-- /curriculum:nav -->
