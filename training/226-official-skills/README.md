# 풀스택 코드 구조 4강 · 공식 스킬로 함께 만들기

> 코딩 에이전트에게 FastAPI 공식 스킬을 읽히고 쿠폰 기능을 맡겼더니, 테스트는 통과했는데 새 파일만 말투가 달라요. 공식 스킬을 사람이 먼저 읽고, 필요한 것만 깔고, 불러 써 봐요. 우리 약속과 다른 곳은 하나로 정해서 적고, 3강에서 정한 규칙의 자리를 우리 스킬로 옮겨 적으며 과목을 마쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/226-official-skills/official-skills-slides.html) · [PDF 받기](https://axroadmap.com/decks/226-official-skills/official-skills-slides.pdf) | [풀스택 코드 구조 3강 · 에이전트와 함께 고치기](../221-agent-layers) | 준비 중 |

<!-- /curriculum:top -->

## 학습 목표

- 스킬이 이름과 설명, 본문, 참고 파일로 나뉘어 차례로 읽히는 것을 폴더에서 확인해요.
- 남이 쓴 스킬을 깔기 전에 누가 썼는지, 무엇을 실행하라고 하는지, 무엇을 밖으로 보내는지 봐요.
- `library-skills`와 `npx skills`로 FastAPI 스킬과 Next.js 스킬을 하나씩만 골라 깔아요.
- `/fastapi`로 스킬을 부르고, 읽은 것과 따른 것이 다를 수 있음을 기록에서 봐요.
- Next.js 개발 서버의 `/_next/mcp`에 직접 물어서 타입 검사가 못 찾는 고장을 찾아요.
- 공식 모양과 우리 모양 가운데 하나를 골라 `AGENTS.md`에 적고, 우리 스킬 `cafe-order-rule`을 써요.

## 시작하기 전에

- 이 과목 1~3강과 AI 에이전트와 하네스 3강(스킬과 훅)을 들었으면 돼요.
- 3강까지 한 `~/practice/cafe-layers`와 2강의 `~/practice/next-layers`를 이어 써요. [시작 파일](./start/)에는 같은 코드와 `ask-dev.mjs`가 들어 있어요. 풀면 같은 이름의 파일을 덮어쓰니, 따로 고쳐 본 것이 있으면 먼저 커밋해요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- Claude Code를 켜는 4, 5, 9단계에는 하네스 2강에서 이어 둔 Claude Code와 `qwen3-4b-32k`를 써요. API 키는 필요 없어요. Codex나 다른 도구를 구독하고 있으면 그 도구로 해도 돼요.
- Windows는 Git Bash에서 쳐요. `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요. 5단계와 9단계의 `claude -p` 앞에는 `MSYS_NO_PATHCONV=1`을 한 칸 띄워 붙여요. 안 붙이면 Git Bash가 `/fastapi`를 Windows 경로로 바꿔서 스킬을 못 불러요.
- 이 교안의 화면은 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요. 브라우저를 움직이는 `agent-browser`도 돌려 보지 않았어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 스킬을 읽혔더니 말투가 둘이에요 | 3~6 | 쿠폰 기록, 통과한 테스트, 세 번에 나눠 읽히는 스킬, 두 공식 스킬의 생김새 |
| 2 · FastAPI 스킬 열어 보고 깔기 | 7~12 | 패키지 속 `SKILL.md`, 깔기 전에 볼 세 가지, `library-skills`, 바로 가기 |
| 3 · 불러 쓰면 무엇이 달라지나 | 13~16 | `/fastapi`, 작은 모델과 큰 모델의 기록, Vercel의 측정 |
| 4 · Next.js 스킬은 일하는 순서예요 | 17~23 | 일곱 개의 스킬, `npx skills add`, `/_next/mcp`, 조용한 고장 두 가지 |
| 5 · 공식 모양과 우리 모양이 부딪히면 | 24~28 | 어긋나는 네 군데, 지키는 길, 바꾸는 길, 그대로인 안쪽 파일 |
| 6 · 우리 스킬 하나 쓰기 | 29~31 | `cafe-order-rule`, 불러 본 기록, 약속을 둘 자리 |
| 정리 | 32~35 | 막힐 때 보는 표, 네 강의 정리, 나눌 때와 그대로 둘 때, 명령 정리 |

## 핵심 개념

### 스킬은 세 번에 나눠 읽혀요 (5~6쪽)

| 읽히는 때 | 읽히는 것 | FastAPI 0.168.3의 양 |
| --- | --- | --- |
| 늘 | 이름과 설명 | 19낱말 |
| 쓸 때 | 본문 `SKILL.md` | 599낱말 |
| 본문이 가리킬 때 | 참고 파일 9개 | 3,455낱말 |

FastAPI 스킬은 권하는 코드 모양을 담은 지식이에요. Next.js 스킬은 일하는 순서예요. Next.js의 지식은 스킬이 아니라 `node_modules/next/dist/docs`에 문서로 들어 있어요.

### 깔기 전에 사람이 먼저 읽어요 (8~9쪽)

스킬은 글이지만 에이전트가 읽고 그대로 움직여요. 에이전트가 할 수 있는 일은 스킬도 시킬 수 있어요. 그래서 세 가지를 봐요.

- **누가 썼나요?** 레포 주소가 공식 문서에 적힌 것과 같은지 봐요.
- **무엇을 실행하라고 하나요?** 설치, 삭제, 배포 명령을 찾아요. 맨 위의 `allowed-tools`와 `hooks`, 본문의 `` !`명령` `` 줄, 참고 파일과 함께 든 실행 파일도 열어 봐요. `` !`명령` ``은 모델이 글을 읽기 전에 실행되고, `allowed-tools`에 적힌 도구는 묻지 않고 쓸 수 있게 돼요.
- **무엇을 밖으로 보내나요?** 내용을 보내는 주소와 끄는 방법을 찾아요.

FastAPI 스킬은 이미 설치한 패키지 안에 있어서 바로 열어 볼 수 있어요. Next.js 스킬은 GitHub에만 있으니, 이름을 확인하고 GitHub에서 `SKILL.md`를 읽은 다음에 깔아요.

### 바로 가기와 복사본 (12쪽, 18쪽)

`library-skills`는 바로 가기를 만들어요. FastAPI를 올리면 스킬도 그 버전으로 바뀌어요. `npx skills add`는 GitHub에서 복사해요. 언제 것을 받았는지는 `skills-lock.json`에 적히고, 새것으로 바꾸려면 `npx skills update`를 쳐요.

### 읽은 것과 따른 것은 달라요 (13~16쪽)

`/fastapi`로 부르면 모델에게 가는 글이 4,031토큰에서 5,236토큰으로 늘어요. 본문은 들어간 거예요. 그래도 4B 모델은 세 번 모두 옛 모양으로 답했어요. 큰 모델은 따랐고, 그 바람에 우리와 다른 말투까지 따라왔어요. 스킬을 깔았다고 끝난 것이 아니라서, 결과는 테스트와 사람이 봐요.

### 검사마다 볼 수 있는 고장이 달라요 (20~23쪽)

| 일부러 낸 고장 | `tsc` | `get_compilation_issues` | 개발 서버 터미널 |
| --- | --- | --- | --- |
| 없는 파일 불러오기 | 찾아요 | 찾아요 | 찾아요 |
| `MenuFilter`의 `"use client"` 지우기 | 조용해요 | 찾아요 | 찾아요 |
| `QtyButton`의 `"use client"` 지우기 | 조용해요 | 조용해요 | 찾아요 |

`get_compilation_issues`는 `/_next/mcp`에서 빌드 문제를 묻는 도구예요. 화면을 그릴 때 나는 오류는 여기에 안 나와요. 싼 검사부터 하고, 마지막에는 화면이나 서버 기록을 봐요.

### 모양은 바깥쪽 일이에요 (24~28쪽)

의존성을 적는 법이 공식 스킬과 우리 코드에서 달라요. 둘 다 돌아가니 하나로 정해서 적어 두면 돼요. 모양을 다 바꿔도 `order_rules.py`, `order_service.py`, `order_store.py`는 한 글자도 바뀌지 않아요. 안쪽은 바깥쪽을 몰라요.

## 실습

### 1. 시작 파일 준비하기

```bash
mkdir -p ~/practice
unzip -o ~/Downloads/226-official-skills-start.zip -d ~/practice
cd ~/practice/cafe-layers
git init
uv sync
```

`git init`은 되돌리기 쉽게 하려고 쳐요. 이미 커밋해 둔 폴더라면 건너뛰어요. 1강을 건너뛰었으면 [1강의 1단계](../219-fastapi-layers/#실습)처럼 `.env`와 데이터베이스를 먼저 만들어요. 1강의 압축을 푸는 줄은 빼요. 지금 상태를 커밋하고 테스트를 돌려요. `.env`는 `.gitignore`에 있어서 빠져요.

```bash
git add .
git commit -m "chore: 공식 스킬을 깔기 전"
uv run pytest -q
```

`56 passed`면 준비가 끝났어요.

### 2. FastAPI 스킬 열어 보기

FastAPI를 깔 때 함께 왔어요. Windows는 `.venv/lib/python3.15`를 `.venv/Lib`로 바꿔 쳐요.

```bash
ls .venv/lib/python3.15/site-packages/fastapi/.agents/skills/fastapi/*
code .venv/lib/python3.15/site-packages/fastapi/.agents/skills/fastapi/SKILL.md
```

`code`가 없다고 나오면 VS Code에서 그 파일을 열어요. `Annotated`가 처음 나오는 줄과 `fastapi deploy`가 적힌 줄을 찾아봐요. 위의 세 가지 질문에 한 줄씩 답을 적어요.

### 3. 찾아보고 하나만 잇기

```bash
uvx library-skills --check
uvx library-skills --skill fastapi --yes --claude
readlink .claude/skills/fastapi
```

첫 명령은 `fastapi`와 `fastapicloud`가 `new`라고 알려 주기만 해요. 둘째 명령은 `.agents/skills`와 `.claude/skills` 두 곳에 이어요. 셋째 명령의 답이 `.venv` 안을 가리키면 바로 가기예요. Windows에서 바로 가기를 못 만든다고 나오면 `--copy`를 붙여 복사해요.

### 4. 목록에 있는지 보기

Claude Code를 켜고 `/`를 쳐요. 하네스 2강처럼 `ollama launch claude --model qwen3-4b-32k`로 켜면 API 키가 없어도 돼요. 목록에 `/fastapi`가 보이면 `/exit`로 끝내요. 안 보이면 `--claude`를 빼먹은 거예요.

### 5. 불러 써 보기

하네스 2강에서 쓴 `export` 세 줄을 이 터미널에도 치고 부탁해요.

```bash
claude -p "/fastapi FastAPI로 메뉴 이름을 찾는 GET /menus/search 함수를 써 주세요. 쿼리 q는 없어도 되는 값이고, 있으면 한 글자 이상이어야 해요. 파일은 고치지 말고 코드만 답해 주세요." --model qwen3-4b-32k --tools Skill
```

`q`를 적은 줄이 `Annotated[…]`인지 `= Query(None, …)`인지 봐요. 교안을 만들 때 받은 세 번은 모두 옛 모양이었어요. 더 큰 모델을 쓰고 있으면 같은 문장으로 견줘 봐요.

### 6. Next.js 스킬 읽고 하나만 깔기

```bash
cd ~/practice/next-layers
cp .env.example .env.local
npm install
npx skills add vercel/next.js --list
```

`skills`를 받을지 물으면 `y`를 눌러요. `--list`는 스킬의 이름과 설명만 보여 주고 아무것도 깔지 않아요. `Found 8 skills` 아래에서 `next-dev-loop`를 찾아요.

깔기 전에 본문을 읽어요. 브라우저로 [GitHub의 next-dev-loop 폴더](https://github.com/vercel/next.js/tree/canary/skills/next-dev-loop)를 열어 함께 든 파일이 있는지 보고, `SKILL.md`를 받아 열어요.

```bash
curl -s -o read-first.md https://raw.githubusercontent.com/vercel/next.js/canary/skills/next-dev-loop/SKILL.md
code read-first.md
```

2단계처럼 세 가지 질문에 답을 적어요. 컴퓨터 전체에 프로그램을 까는 `npm i -g agent-browser@latest`가 한 줄 있고, 바로 아래에 사람에게 먼저 물으라고 적혀 있어요. 다 읽었으면 이 스킬 하나만 깔고, 깔린 것이 읽은 것과 같은지 확인해요.

```bash
npx skills add vercel/next.js --skill next-dev-loop -a claude-code -y
diff read-first.md .claude/skills/next-dev-loop/SKILL.md
rm read-first.md
```

빨간 `[SKILLS_AUDIT_SKIPPED]` 줄이 나와도 `Installed 1 skill`이 보이면 깔린 거예요. `diff`가 아무것도 출력하지 않으면 두 파일이 같아요. 다른 줄이 나오면 읽은 뒤에 레포가 바뀐 거라 그 줄을 마저 읽어요. `--skill`을 빼면 여덟 개가 한꺼번에 깔려요.

### 7. 개발 서버에 물어보기

카페 API가 메뉴를 주니 먼저 켜요. 첫 번째 터미널이에요.

```bash
cd ~/practice/cafe-layers
uv run fastapi run
```

두 번째 터미널에서 Next.js를 켜요.

```bash
cd ~/practice/next-layers
npm run dev
```

브라우저로 `http://localhost:3000/menu`를 한 번 열고, 세 번째 터미널에서 물어요.

```bash
cd ~/practice/next-layers
node ask-dev.mjs
```

`문제 0개`가 나와요. 이제 `components/MenuFilter.tsx`의 첫 줄 `"use client";`를 지우고 차례로 쳐요.

```bash
npx tsc --noEmit
npx eslint app components
node ask-dev.mjs
```

앞의 두 명령은 조용하고, 마지막 명령은 `문제 5개`와 파일 이름, 줄 번호를 보여 줘요. 지운 줄을 되돌리고, 이번에는 `components/QtyButton.tsx`의 첫 줄을 지워요. 화면을 새로 고치고 다시 물으면 `문제 0개`예요. `npm run dev`를 켠 터미널에는 `Attempted to call useCartStore() from the server`가 보여요. 첫 줄을 되돌리고, 두 서버를 `Ctrl+C`로 꺼요.

### 8. 모양을 정하기

둘 중 하나를 골라요. 이 과목의 코드는 1번으로 두었어요.

**1번, 우리 모양을 지켜요.** `cafe-layers/AGENTS.md` 맨 아래에 더해요.

```md
- 새 코드도 지금 있는 모양을 따라요. 의존성은
  `conn=Depends(get_conn, scope="function")`처럼 적어요.
  FastAPI 스킬의 `Annotated` 모양은 쓰지 않아요.
```

**2번, 공식 모양으로 바꿔요.** `db.py`에 `from typing import Annotated`와 `from psycopg import Connection`을 더하고, 맨 아래에 이름을 만들어요.

```python
ConnDep = Annotated[Connection, Depends(get_conn, scope="function")]
```

`auth.py`에도 같은 `Annotated` import를 더하고, `get_admin` 위에 이름을 만들어요.

```python
UserDep = Annotated[dict, Depends(get_user)]
```

`delivery.py`에도 `Annotated` import를 더해요. 그다음 다섯 파일에서 이렇게 바꿔요. `import` 줄의 `get_conn`은 `ConnDep`으로, `orders.py`의 `get_user`는 `UserDep`으로 바뀌어요.

| 지금 | 바꾼 뒤 |
| --- | --- |
| `conn=Depends(get_conn, scope="function")` | `conn: ConnDep` |
| `user=Depends(get_user)` | `user: UserDep` |
| `token=Depends(get_token)` | `token: Annotated[str, Depends(get_token)]` |
| `form: OAuth2PasswordRequestForm = Depends()` | `form: Annotated[OAuth2PasswordRequestForm, Depends()]` |
| `db.py`의 `turn=Depends(wait_turn, scope="function")` | `turn: Annotated[None, Depends(wait_turn, scope="function")]` |
| `delivery.py`의 `client=Depends(get_client, scope="lifespan")` | `client: Annotated[httpx2.AsyncClient, Depends(get_client, scope="lifespan")]` |

한 함수 안에서는 한꺼번에 바꿔요. `conn`만 바꾸면 `SyntaxError: parameter without a default follows parameter with a default`가 나와요. 다 바꾸고 확인해요.

```bash
cd ~/practice/cafe-layers
uv run pytest -q
git diff --stat
```

`56 passed`이고, 바뀐 파일은 `auth.py`, `db.py`, `delivery.py`, `menus.py`, `orders.py` 다섯 개예요. 안쪽 세 파일은 목록에 없어요. 이쪽을 골랐으면 `AGENTS.md` 맨 아래에도 정한 것을 적어요.

```md
- 의존성은 `conn: ConnDep`처럼 `Annotated` 모양으로 적어요.
```

### 9. 우리 스킬 쓰기

`cafe-layers/.claude/skills/cafe-order-rule/SKILL.md`를 만들어요.

```md
---
name: cafe-order-rule
description: 주문을 받을지 말지 정하는 조건을 더하거나 고칠 때 써요. 잔 수, 품절, 합계 같은 규칙이에요.
---

# 주문 규칙 고치기

1. `order_rules.py`의 `check_order`만 고쳐요. 거절은 `raise OrderError("손님에게 보일 말")`로 해요.
2. `test_order_rules.py`의 `test_reject` 목록에 막히는 경우를 한 줄 더해요.
3. `uv run pytest -q test_order_rules.py test_layers.py`를 돌려서 통과하는지 봐요.
4. 다른 파일은 고치지 않아요. 고쳐야 할 것 같으면 멈추고 사람에게 물어요.
```

커밋한 다음 불러 봐요. 3단계의 바로 가기도 함께 올라가요. 이 레포를 받은 사람은 `uv sync`를 먼저 하고, Windows에서는 3단계를 다시 해요. 5단계에서 `export` 세 줄을 친 터미널에서 해요. 새 터미널이면 세 줄부터 다시 쳐요.

```bash
cd ~/practice/cafe-layers
git add .
git commit -m "feat: 우리 스킬 더하기"
claude -p '/cafe-order-rule 모카는 한 번에 3잔까지만 받아요. 4잔부터는 "모카는 한 번에 3잔까지예요"로 거절해요.' --model qwen3-4b-32k --max-turns 10 --tools Skill,Read,Edit,Bash --allowedTools Edit "Bash(uv run pytest *)"
git status
git diff --stat
```

`--max-turns 10`은 열 번까지만 하고 멈추게 해요. 4B 모델에게 두 번 맡겼더니 두 번 다 `order_rules.py`만 열었지만, 바꿀 글을 파일과 다르게 적어서 아무것도 못 고쳤어요. 여러분 화면에서도 `git diff`가 비어 있으면 스킬에 적힌 순서대로 손으로 해요. `order_rules.py` 맨 아래에 두 줄을 더해요.

```python
    if menu["name"] == "모카" and qty > 3:
        raise OrderError("모카는 한 번에 3잔까지예요")
```

`test_reject` 목록 끝에는 한 줄을 더해요.

```python
        (MOCHA, 3, 4, "모카는 한 번에 3잔까지예요"),
```

```bash
uv run pytest -q test_order_rules.py test_layers.py
```

`9 passed`가 나와요. 다 봤으면 `git restore .`로 되돌려요.

### 변형: Next.js 쪽 스킬

`next-layers`에도 스킬을 하나 써요. 규칙은 `rules/order.ts`에만 더하고, `npm test`와 `npx eslint .`로 끝을 확인하고, 다른 파일을 고쳐야 할 것 같으면 멈추게 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uvx library-skills --check` | 설치한 패키지 속 스킬 찾아보기 |
| `uvx library-skills --skill fastapi --yes --claude` | FastAPI 스킬 하나만 잇기 |
| `npx skills add vercel/next.js --list` | 깔지 않고 스킬 이름과 설명만 보기 |
| `npx skills add vercel/next.js --skill next-dev-loop -a claude-code` | Next.js 스킬 하나만 복사하기 |
| `npx skills update` | 복사한 스킬을 새것으로 바꾸기 |
| `/fastapi`, `/cafe-order-rule` | 이름으로 불러 본문 읽히기 |
| `node ask-dev.mjs` | 개발 서버에 틀린 파일과 줄 묻기 |
| `node ask-dev.mjs get_routes` | 개발 서버가 아는 화면 목록 보기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `/fastapi`가 목록에 없어요 | `.agents/skills`에만 이었어요 | `--claude`를 붙여 다시 치기 |
| 스킬이 여덟 개나 깔렸어요 | `--skill`을 안 적었어요 | `npx skills remove`로 지우고 이름을 적어 다시 깔기 |
| 깔았는데 에이전트가 안 써요 | 설명만 보고 고르지 못했어요 | `/이름`으로 부르거나 `AGENTS.md`에 쓰라고 적기 |
| `fetch failed`, `ECONNREFUSED` | 개발 서버가 꺼졌어요 | `npm run dev`를 켜기 |
| `reading 'slice'` | 3000번을 다른 프로그램이 써서 개발 서버가 3001번으로 켜졌어요 | `PORT=3001 node ask-dev.mjs` |
| `422`와 `"loc":["query","conn"]` | `ConnDep`을 import하지 않았어요 | `from db import` 줄에 `ConnDep` 더하기 |
| `문제 0개`인데 화면이 이상해요 | 화면을 그릴 때 나는 오류예요 | `npm run dev`를 켠 터미널의 `⨯` 줄 보기 |
| `String to replace not found in file` | 모델이 바꿀 글을 파일과 다르게 적었어요 | `--max-turns`로 끊고 손으로 하거나 더 큰 모델 쓰기 |
| `parameter without a default follows …` | 두 모양을 한 함수에 섞었어요 | 그 함수의 의존성을 함께 바꾸기 |
| 스킬에 적힌 기능이 없대요 | 스킬과 패키지의 버전이 달라요 | `uvx library-skills`나 `npx skills update` |

## 강사용

<details>
<summary>자료 다시 만들기</summary>

`tools/sync_start.sh`는 `start`를 2강과 3강의 끝 코드로 다시 채우고 `ask-dev.mjs`를 더해요. 앞 강의의 코드가 바뀌면 먼저 돌려요. `demo.py`는 `LAB`의 빈 폴더에서 돌고, 데이터베이스 `skills_test`를 지우고 다시 만들어요.

```bash
bash tools/sync_start.sh
LAB=/tmp/lab226 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/quiz.py && python3 tools/practice.py
node ../tools/build_player.js slides official-skills-slides.html
```

- 9단계의 기록은 `bash tools/run_rule.sh <cafe-layers 폴더> <결과 폴더>`로 받고, `RULE_OUT=<결과 폴더> DEMO=rule python3 tools/demo.py`로 옮겨 적어요.
- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, library-skills 0.0.23, Node.js 26.15.1, Next.js 16.5.1, skills 1.13.1, Claude Code 2.1.358, Ollama 0.40.26. 2026년 12월 30일에 Linux에서 실행했어요. 경로는 `~/practice`, 포트는 3000으로 바꿔 적었어요.
- 3~4쪽과 15쪽은 큰 모델을 쓰는 코딩 에이전트에게 한두 번씩 맡긴 기록이고, 13~14쪽은 4B 모델의 기록이에요. `tools/records`에 있어요. 횟수가 적어서 비율로 말하지 않아요.
- 8단계의 1번 줄을 넣고 큰 모델에 쿠폰을 다시 맡겨 보지는 않았어요. 바꾼 파일 다섯 개는 `tools/style`에 있어요.
- 6단계의 `--list`와 `curl`은 2026년 12월 31일에 skills 1.13.1로 다시 실행했어요. 받은 `SKILL.md`는 12월 30일에 `npx skills add`로 깔아 `tools/out/res.json`에 옮겨 둔 파일과 한 글자도 다르지 않았어요. 두 명령을 같은 날 이어서 치고 `diff`한 것은 아니에요.
- 근거: [FastAPI의 AI 개발 문서](https://fastapi.tiangolo.com/ko/ai-development/), [Next.js 스킬](https://github.com/vercel/next.js/tree/canary/skills), [Vercel의 측정](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)을 2026년 12월 30일에 봤어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 풀스택 코드 구조 3강 · 에이전트와 함께 고치기](../221-agent-layers) · [커리큘럼](../README.md)

<!-- /curriculum:nav -->
