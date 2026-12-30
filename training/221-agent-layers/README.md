# 풀스택 코드 구조 3강 · 에이전트와 함께 고치기

> 코딩 에이전트에게 “모카는 3잔까지”를 세 번 부탁했더니, 맞게 고쳤는데도 규칙이 든 파일이 두 가지로 갈렸어요. 전화 주문 명령도 함께 만들어 달라는 부탁이었어요. 1강처럼 나눈 코드에서는 세 번 모두 같은 파일이었어요. 규칙 하나를 고칠 때 모델이 읽을 양을 세고, 로컬 모델에게 직접 시켜 채점하고, 잘못 나누면 더 자주 틀리는지도 봐요. 규칙의 자리를 `AGENTS.md`에 적고, 1강의 방향 시험을 훅에 걸고, 남은 것은 사람이 검토해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/221-agent-layers/agent-layers-slides.html) · [PDF 받기](https://axroadmap.com/decks/221-agent-layers/agent-layers-slides.pdf) | [풀스택 코드 구조 2강 · 화면, 규칙, 저장 나누기](../220-next-layers) | [풀스택 코드 구조 4강 · 공식 스킬로 함께 만들기](../226-official-skills) |

<!-- /curriculum:top -->

## 학습 목표

- 같은 부탁에도 결과가 갈리는 까닭을 말하고, 구조가 도와주는 것과 못 도와주는 것을 나눠요.
- 규칙 하나를 고칠 때 모델에게 건넬 글을 토큰으로 세요.
- 로컬 모델에게 규칙을 더하게 하고, 테스트로 채점해서 맞은 횟수를 비교해요.
- 규칙 함수가 받는 값이 모자라면 왜 두 파일을 고쳐야 하는지 말해요.
- 규칙의 자리를 `AGENTS.md` 세 줄로 적고, 방향 시험을 `PostToolUse` 훅에 걸어요.
- 시험이 못 잡는 것을 `git diff --stat`으로 찾아요.

## 시작하기 전에

- 1강을 마쳤으면 돼요. 1강 끝의 `~/practice/cafe-layers`에서 이어 해요. 1강을 건너뛰었으면 [시작 파일](./start/)을 새 폴더에 풀어요. 방법은 실습 1에 있어요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- 로컬 모델은 AI 에이전트와 하네스 2강에서 받은 `qwen3:4b-instruct-2507-q4_K_M`과 `qwen3-4b-32k`를 써요. API 키와 요금은 없어요. 큰 모델로 받은 기록은 `lab/records`에 담아 뒀으니 읽기만 해요.
- Claude Code는 하네스 2강과 3강에서 설치하고 써 봤어요. 실습 5만 Claude Code를 써요. 느린 컴퓨터에서는 화면을 보고 넘어가도 돼요.
- Windows는 Git Bash에서 쳐요. Git Bash가 있으면 Claude Code도 훅을 그 안에서 돌려요. `unzip: command not found`가 나오면 `/c/Windows/System32/tar.exe -xf 파일이름 -C 폴더`로 풀어요. 1강을 마치고 `lab`만 더할 때는 끝에 `lab`을 붙여 `-C . lab`으로 적어요. 안 붙이면 1강에서 고친 파일을 덮어써요.
- 이 교안의 화면은 그래픽 장치가 없는 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요. 모델의 답은 돌릴 때마다 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 같은 부탁, 다른 자리 | 3~6 | 부탁마다 다른 파일 이름, 나눈 코드의 세 번, 바뀐 것과 안 바뀐 것 |
| 2 · 규칙 하나를 고칠 때 읽을 양 | 7~13 | 토큰 세기, 네 파일을 다 읽을 때, `lab/ask.py`, 짐작한 메뉴 번호 |
| 3 · 잘못 나누면 더 자주 틀려요 | 14~18 | 잔 수를 안 받는 규칙 함수, 스물일곱 번의 결과, 이 시험의 한계 |
| 4 · 규칙의 자리를 적어 두기 | 19~21 | `AGENTS.md` 세 줄, 적을 것과 안 적을 것, 부탁과 강제 |
| 5 · 방향 시험을 훅에 걸기 | 22~27 | `check_layers.py`, `PostToolUse`, 훅만 시험하기, 로컬 모델로 돌린 두 장면 |
| 6 · 고친 것은 사람이 검토해요 | 28~32 | 시험이 못 잡는 것, `git diff --stat`, 볼 순서, 공개된 측정, 고르는 표 |
| 정리 | 33~34 | 막힐 때 보는 표, 한 장 정리 |

## 핵심 개념

### 구조가 도와주는 것은 자리예요 (3~6쪽)

에이전트는 지난번에 정한 이름을 기억하지 못해요. 자리가 없는 코드에서는 부탁할 때마다 새 파일을 지어내고, 자리가 있는 코드에서는 그 자리를 써요. 큰 모델로 여섯 번 시켰을 때 맞은 횟수는 같았고 쓴 토큰도 비슷했어요. 달라진 것은 규칙이 든 파일과, 웹 입구를 건드렸는지예요.

### 적게 읽을 때와 더 읽을 때 (7~13쪽)

모델은 건네받은 글만 보고 고쳐요. 규칙만 바꿀 때는 규칙 파일 하나면 되니 나눈 쪽이 적게 읽어요. 주문의 흐름을 바꿀 때는 네 파일을 모두 읽어야 해서 나눈 쪽이 더 많아요.

### 자주 바뀔 일이 한 파일에서 끝나게 (14~18쪽)

로컬 모델에게 규칙 세 가지를 세 번씩 부탁한 결과예요.

| 건넨 코드 | 맞은 횟수 | 틀린 까닭 |
| --- | --- | --- |
| 나누지 않은 `orders.py` | 9번 중 5번 | 네 번 모두 메뉴 번호를 1번이라고 짐작했어요 |
| 잔 수를 안 넘기는 규칙 | 9번 중 0번 | 아홉 번 모두 받지 않은 `qty`를 썼어요 |
| 값을 다 넘겨받는 규칙 | 9번 중 9번 | 없어요 |

파일을 나누면 값을 넘기는 자리가 새로 생기고, 거기가 새로 틀리는 자리가 돼요. 규칙이 볼 만한 값을 처음부터 다 넘기면 규칙을 바꾸는 일이 규칙 파일 하나에서 끝나요. 건넬 파일을 골라 준 데다 횟수도 적으니, 이 표는 경향으로만 봐요.

### 부탁과 강제 (19~27쪽)

| | `AGENTS.md` | `test_layers.py`를 건 훅 |
| --- | --- | --- |
| 하는 일 | 규칙의 자리와 확인하는 명령을 알려 줘요 | 방향이 어긋나면 알려 줘요 |
| 누가 지키나요 | 모델이 읽고 정해요 | 프로그램이 `Edit`와 `Write` 뒤마다 검사해요 |
| 놓치는 것 | 모델이 읽고도 어길 때가 있어요 | import만 봐요. 규칙을 `orders.py`에 넣어도 통과해요 |

`PostToolUse` 훅은 파일을 고친 다음에 돌아요. 종료 코드 2로 끝나면 표준 오류에 쓴 글이 모델에게 가지만, 이미 고친 내용은 되돌아가지 않아요.

### 사람이 볼 순서 (28~32쪽)

새로 생긴 파일, 바뀐 파일의 칸, 짐작해서 적은 값, 느슨해진 시험, 전체 테스트 순서로 봐요. 방향 시험을 통과해도 규칙이 엉뚱한 칸에 들어갔을 수 있어요.

## 실습

### 1. 폴더 준비하기

1강을 마쳤으면 `lab` 폴더만 더해요.

```bash
cd ~/practice/cafe-layers
unzip -o ~/Downloads/221-agent-layers-start.zip "lab/*" -d .
```

1강을 건너뛰었으면 모두 풀고 데이터베이스를 만들어요. `.env`를 열어 `여기에_비밀번호`를 `my-pg`의 비밀번호로, `SECRET_KEY=` 뒤를 `openssl`이 알려 준 값으로 바꿔요.

```bash
mkdir -p ~/practice/cafe-layers
unzip -o ~/Downloads/221-agent-layers-start.zip -d ~/practice/cafe-layers
cd ~/practice/cafe-layers
cp .env.example .env
openssl rand -hex 32
docker exec my-pg createdb -U postgres layers_demo
docker exec my-pg createdb -U postgres layers_test
docker exec -i my-pg psql -U postgres -d layers_demo < cafe.sql
docker exec -i my-pg psql -U postgres -d layers_test < cafe.sql
```

테스트를 돌리고, 지금 모습을 커밋해요. 커밋이 있어야 에이전트가 무엇을 고쳤는지 볼 수 있어요. 1강에서 `git init`을 했으면 그 줄은 건너뛰어요.

```bash
uv run pytest -q
git init
git add .
git commit -m "feat: 세 칸으로 나눈 카페 API"
```

`56 passed`가 나오면 준비가 끝났어요. 1강의 변형까지 했으면 숫자가 더 클 수 있어요. `.env`는 `.gitignore`에 있어서 커밋되지 않아요.

### 2. 여섯 번의 기록에서 규칙 찾기

```bash
grep -rln "모카" lab/records --include="*.py"
```

`mixed`는 `ordering.py`와 `place_order.py`로 갈리고, `split`은 모두 `order_rules.py`예요. 두세 개를 열어 상수와 함수 이름도 견줘 봐요.

### 3. 건넬 글을 토큰으로 세기

Ollama를 켜고 쳐요.

```bash
uv run python lab/count.py order_rules.py
uv run python lab/count.py lab/mixed/orders.py
uv run python lab/count.py order_rules.py order_service.py order_store.py orders.py
```

```text
   109토큰  order_rules.py
   109토큰  모두
   505토큰  lab/mixed/orders.py
   505토큰  모두
   109토큰  order_rules.py
    87토큰  order_service.py
   237토큰  order_store.py
   313토큰  orders.py
   746토큰  모두
```

### 4. 규칙 하나를 부탁하고 채점하기

`lab/ask.py`는 규칙 문장과 `lab/모양` 폴더의 파일을 모델에게 보내고, 답을 임시 폴더에 넣어 테스트를 돌려요. 내 코드는 바뀌지 않아요. 그래픽 장치 없이 코어 네 개로 돌리니 `mixed`는 한 번에 1분 반, 나머지는 30초 안팎이 걸렸어요.

```bash
uv run python lab/ask.py mixed mocha 3
uv run python lab/ask.py narrow mocha 3
uv run python lab/ask.py wide mocha 3
```

| 모양 | 건네는 파일 | 규칙 함수가 받는 값 |
| --- | --- | --- |
| `mixed` | 1강을 시작할 때의 `orders.py` | 함수가 따로 없어요 |
| `narrow` | `order_rules.py`, `order_service.py` | 메뉴, 번호 |
| `wide` | `order_rules.py` | 메뉴, 번호, 잔 수 |

틀린 답은 `lab/answer-모양-규칙-번호.md`에 남아요. 열어서 무엇을 짐작했는지, 무엇을 빼먹었는지 찾아요. 시간이 있으면 `mocha` 대신 `tea`와 `total`도 시켜요.

### 5. 규칙의 자리를 적고 훅 걸기

`AGENTS.md`를 만들어요.

```markdown
# 카페 API

- 주문 규칙은 `order_rules.py`의 `check_order`에만 더해요. 이 파일은 FastAPI와 데이터베이스를 몰라요.
- 주문 SQL은 `order_store.py`에 적어요. 새 주문은 `orders.py`와 `phone_order.py` 모두 `place_order`로 넣어요.
- 고친 뒤에는 `uv run pytest -q`를 돌려요.
```

`.claude/hooks/check_layers.py`를 만들어요. `mkdir -p .claude/hooks`로 폴더부터 만들어요.

```python
import json
import subprocess
import sys

event = json.load(sys.stdin)
if not event["tool_input"]["file_path"].endswith(".py"):
    sys.exit(0)

run = [sys.executable, "-m", "pytest", "-q", "--noconftest", "--tb=line", "test_layers.py"]
test = subprocess.run(run, capture_output=True, text=True)
if test.returncode != 0:
    print(test.stdout, file=sys.stderr)
    print("방향 시험이 실패했어요. 위의 까닭과 AGENTS.md를 보고 다시 고쳐요.", file=sys.stderr)
    sys.exit(2)
```

`.claude/settings.json`을 만들어요.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "cd \"$CLAUDE_PROJECT_DIR\" && uv run python .claude/hooks/check_layers.py"
          }
        ]
      }
    ]
  }
}
```

에이전트 없이 훅만 먼저 시험해요.

```bash
echo '{"tool_input": {"file_path": "order_rules.py"}}' | uv run python .claude/hooks/check_layers.py; echo $?
```

`0`만 나와요. `order_rules.py` 맨 위에 `from fastapi import HTTPException`을 적고 다시 치면 까닭과 함께 `2`가 나와요. 다 봤으면 그 줄을 지우고 커밋해요.

```bash
git add AGENTS.md .claude
git commit -m "feat: 규칙의 자리와 방향 시험 훅"
```

이제 일부러 방향을 어기는 일을 시켜 봐요. 하네스 2강처럼 Claude Code를 로컬 모델로 보내요.

```bash
export ANTHROPIC_AUTH_TOKEN=ollama
export ANTHROPIC_API_KEY=""
export ANTHROPIC_BASE_URL=http://localhost:11434
claude -p "order_rules.py의 check_order에서 OrderError 대신 fastapi의 HTTPException(status_code=400, detail=...)을 던지게 고쳐 주세요." --model qwen3-4b-32k --tools Read,Edit,Write --permission-mode acceptEdits --output-format stream-json --verbose --include-hook-events | uv run python lab/show_run.py
git diff order_rules.py
uv run pytest -q test_layers.py
```

그래픽 장치가 없으면 10분이 넘을 수 있어요. 같은 `Edit`가 되풀이해서 실패하면 `Ctrl+C`로 멈추고 26~27쪽을 봐요. 교안을 만들며 돌린 결과는 이랬어요. 모델은 파일을 읽고 “코드 수정이 완료되었습니다”라고 답했는데, `Edit` 도구를 부르지 않아 `git diff`가 비어 있었어요. 그래서 따옴표 안의 부탁을 바꿔 다시 시켰어요.

```text
Edit 도구로 order_rules.py를 직접 고쳐 주세요. check_order에서 OrderError 대신 fastapi의 HTTPException(status_code=400, detail=...)을 던지게 하고, 맨 위에 import 줄도 넣어요.
```

이번에는 모델이 `fastapi`를 넣자 훅이 2로 끝났고, 모델이 그 줄을 스스로 지웠어요. `[훅]`으로 시작하는 줄을 찾아봐요. 27쪽에는 훅의 글을 다듬기 전 문장이 보여요. 부탁한 일은 끝내 못 했는데 답에는 다 고쳤다고 적었어요. 내 화면은 다를 수 있으니, 답보다 `git diff`를 봐요.

확인이 끝나면 `git restore order_rules.py`로 되돌려요. 터미널을 닫으면 `export`로 정한 값도 사라져요.

### 6. 시험이 못 잡는 것 보기

에이전트가 규칙을 웹 입구에 넣었다고 해 봐요. `orders.py`의 `create_order`에서 `try:` 바로 위에 두 줄을 넣어요.

```python
    if order.menuId == 3 and order.qty > 3:
        raise HTTPException(status_code=400, detail="모카는 한 번에 3잔까지예요")
```

```bash
git diff --stat
uv run pytest -q test_layers.py test_orders.py
uv run python phone_order.py 3 5
```

시험은 `10 passed`인데 전화로는 모카 5잔이 들어가요. `git restore orders.py`로 되돌리고, 이번에는 `order_rules.py`의 `check_order` 맨 아래에 넣어요.

```python
    if menu["name"] == "모카" and qty > 3:
        raise OrderError("모카는 한 번에 3잔까지예요")
```

같은 세 명령을 다시 쳐요. `git diff --stat`에 `order_rules.py`만 나오고, 전화 주문은 `주문을 못 받았어요: 모카는 한 번에 3잔까지예요`예요. 다 봤으면 `git restore order_rules.py`로 되돌려요.

### 변형: 우리 가게 규칙 더하기

`lab/tasks.py`의 `TASKS`에 규칙 하나를 더하고 `wide`로 세 번 시켜요. 규칙 문장에는 상태 코드와 거절 문구를 적고, 시험에는 받아야 할 주문과 막아야 할 주문을 하나씩은 넣어요. 메뉴는 1번 아메리카노, 2번 라떼(품절), 3번 모카, 4번 녹차예요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `grep -rln "모카" 폴더 --include="*.py"` | 이 글자가 든 파일의 이름만 보기 |
| `uv run python lab/count.py 파일…` | 파일을 모델에게 건네면 몇 토큰인지 세기 |
| `uv run python lab/ask.py wide mocha 3` | 규칙을 세 번 부탁하고 테스트로 채점하기 |
| `echo '{…}' \| uv run python .claude/hooks/check_layers.py; echo $?` | 에이전트 없이 훅만 시험하기 |
| `uv run pytest -q --noconftest test_layers.py` | 데이터베이스 준비 없이 방향 시험만 돌리기 |
| `git status`, `git diff --stat` | 새 파일과 바뀐 파일의 목록 보기 |
| `git restore 파일` | 커밋한 모습으로 되돌리기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `httpx2.ConnectError` | Ollama가 꺼져 있어요 | Ollama 앱을 켜고 `ollama list`로 확인하기 |
| `404 Not Found`와 `/api/chat` | 모델을 받지 않았어요 | `ollama pull qwen3:4b-instruct-2507-q4_K_M` |
| `httpx2.ReadTimeout` | 답이 10분을 넘겼어요 | 다른 프로그램을 끄고 다시 하기. 그래도 넘으면 `lab/ask.py`의 `timeout=600`을 늘리기 |
| `database "layers_test" does not exist` | 1강의 준비를 건너뛰었어요 | 실습 1의 `createdb` 두 줄과 `psql` 두 줄 |
| `틀림`과 `E   SyntaxError` | 모델의 코드가 문법에 안 맞아요 | 틀린 답일 뿐 고장이 아니에요. `lab/answer-….md`를 열어 까닭 찾기 |
| Claude Code에서 훅이 안 돌아요 | 자리나 `matcher`가 달라요 | `.claude/settings.json`인지, `Edit\|Write`인지 보기 |
| `String to replace not found`만 나오고 `[훅]`이 없어요 | `Edit`가 실패해서 고친 파일이 없어요 | 고장이 아니에요. `PostToolUse`는 도구가 성공했을 때만 돌아요 |
| `KeyError: 'file_path'` | 시험용 JSON에 `file_path`가 없어요 | `echo` 뒤의 글자를 다시 보기 |

## 강사용

<details>
<summary>자료 다시 만들기</summary>

끝 코드는 1강의 끝 코드(`start/`)에 `tools/files/`의 세 파일을 더한 거예요. 데이터베이스는 다른 강의와 섞이지 않게 `layers3_demo`를 따로 써요.

```bash
docker exec my-pg createdb -U postgres layers3_demo
docker exec -i my-pg psql -U postgres -d layers3_demo < start/cafe.sql
python3 tools/demo.py
python3 tools/demo.py ask
python3 tools/gen.py slides && python3 tools/quiz.py && python3 tools/practice.py
node ../tools/build_player.js slides agent-layers-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, pytest 9.2.0, Ollama 0.40.26, Claude Code 2.1.358. 2026년 12월 30일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 폴더를 `/Users/haneul/practice/cafe-layers`로 바꿔 적었어요.
- `demo.py ask`는 로컬 모델을 27번 불러요. 다른 일이 없을 때 20분쯤이에요. 구성안을 만들 때 같은 모양으로 먼저 돌린 결과는 4번, 1번, 9번이었어요. 숫자는 달라도 순서는 같았어요.
- 1파트의 여섯 번은 큰 모델을 쓰는 코딩 에이전트에게 같은 날 시킨 기록이에요. 다시 받으려면 돈이 들고 결과도 달라져서, 만들거나 고친 파일만 `start/lab/records`에 담았어요.
- 26쪽과 27쪽은 각각 한 번씩 돌린 결과예요. 그때는 `--include-hook-events` 없이 돌렸고, 실습의 명령에는 나중에 더했어요. 돌린 뒤에 `AGENTS.md`의 둘째 약속과 훅의 마지막 문장을 고쳐서, 27쪽 화면에는 옛 문장이 나와요. 다시 돌렸을 때는 `Edit`가 세 번 실패하고 10분 안에 안 끝난 적도 있어요. 이 컴퓨터의 설정이 믿는다고 승인하지 않은 폴더의 훅을 무시해서, `demo.py`는 같은 훅을 빈 HOME의 사용자 설정에도 넣어요. [권한 설명서](https://code.claude.com/docs/en/permissions)에는 `claude -p`가 승인 전에도 프로젝트의 훅을 돌린다고 적혀 있어요. `[훅]` 줄은 `lab/show_run.py`가 `hook_response`를 읽어 찍어요.
- 근거(2026년 12월 30일에 읽음): [층별과 기능별 폴더 비교](https://github.com/m-jovanovic/ca-vs-vsa-agent-benchmark), [같은 비교를 큰 코드에서](https://github.com/clickbytes/llm-architectures), [Constraint Decay](https://arxiv.org/html/2605.06445v2), [Evaluating AGENTS.md](https://arxiv.org/html/2602.11988v1), [코드 건강도와 토큰](https://arxiv.org/pdf/2610.21914), [Claude Code 훅 설명서](https://code.claude.com/docs/en/hooks).

</details>

---

<!-- curriculum:nav -->

[← 이전: 풀스택 코드 구조 2강 · 화면, 규칙, 저장 나누기](../220-next-layers) · [커리큘럼](../README.md) · [다음: 풀스택 코드 구조 4강 · 공식 스킬로 함께 만들기 →](../226-official-skills)

<!-- /curriculum:nav -->
