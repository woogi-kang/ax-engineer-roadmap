# AI 에이전트와 하네스 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| 워크플로와 에이전트 (`training/165-workflow-vs-agent`) | 일부 | 0 | 1 | 2 | 보강 |
| 하네스 1: 규칙과 컨텍스트 (`training/166-harness-rules`) | 일부 | 2 | 2 | 2 | 보강 |
| 하네스 2: 스킬·훅·권한·MCP (`training/167-harness-skills-hooks`) | 일부 | 4 | 2 | 6 | 보강 |
| 하네스를 코드로 (`training/168-harness-in-code`) | 일부 | 1 | 2 | 2 | 보강 |
| 서브에이전트와 멀티 에이전트 (`training/169-subagents`) | 일부 | 1 | 1 | 3 | 보강 |

## 워크플로와 에이전트

`training/165-workflow-vs-agent` · 판정 `보강` · 실행 확인 `일부`

실행 메모: Ollama는 미실행이에요. 로컬 LLM을 쓰지 않아서예요. 가짜 Ollama 서버로 evaluate_fix.py(항상 탈락)와 parallel.py(1초 지연: 하나씩 3.1초, 한꺼번에 1.0초)를 그대로 실행했어요. chain.py와 route.py는 읽기만 했고 실행하지 않았어요.

공통 문제 표시: R4, R5, R6

### 큼 · 165-1 · `training/165-workflow-vs-agent/README.md:15`

- 원문: `## 학습 목표`
- 문제: `quiz.json`과 `practice.json`이 둘 다 없어서, 여섯 가지 목표를 배웠는지 확인할 문제도 브라우저에서 바꿔 볼 실습 칸도 없어요. 확인할 거리는 옛 세 칸 틀의 "직접 해 보기" 하나뿐이에요.
- 근거(원문대조): 폴더에 두 파일이 없고, 자료 묶음의 퀴즈와 실습 수도 0이에요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. 일을 하나 주고 네 모양 중 고르게 하는 문제가 목표와 잘 맞아요. 모델 답을 고정한 가짜 `ask()`로 `evaluate_fix()`를 돌리는 실습 칸을 만들어요.
- 작업 크기: 중

### 작음 · 165-3 · `training/165-workflow-vs-agent/README.md:54`

- 원문: `넘칠 수 있어서 한도가 필요해요(4과목 4강)`
- 문제: "4과목 4강", "4과목 7강", "6과목 1강"처럼 과목 번호로 다른 강의를 가리켜요. 사이트와 커리큘럼에는 과목 번호가 없고 과목이 19개라서, 순서대로 세면 4과목은 SQL이에요. 같은 강의 슬라이드는 "LangChain과 LangGraph 6강"이라고 바르게 불러요.
- 근거(원문대조): `curriculum.json`의 stages 19개를 순서대로 세어 대조했어요. README 3, 54, 56, 124, 199, 203, 236줄에 있어요.
- 고칠 방법: "LangChain과 LangGraph 4강", "LLM 운영 1강"처럼 과목 이름으로 바꿔요. 다른 강의에 있는 같은 표기도 함께 고쳐요.
- 작업 크기: 소

### 작음 · 165-2 · `training/165-workflow-vs-agent/src/evaluate_fix.py:43`

- 원문: `세 번 고쳐도 통과하지 못해서 사람에게 넘겨요.`
- 문제: 셋째 검사에서 떨어진 뒤에도 모델을 한 번 더 불러 넷째 답글을 만들어요. 이 답글은 검사도 출력도 하지 않고 버려져요. "세 번 고쳐도"라고 찍히지만 검사한 답글은 첫 답글과 고친 답글 두 개예요. 이 강의가 가르치는 "호출 횟수는 코드를 읽으면 안다"와도 어긋나요.
- 근거(실행): 늘 떨어뜨리는 가짜 Ollama 서버(127.0.0.1:5501)로 `evaluate_fix.py`를 그대로 실행했어요. 요청이 7번 왔고 7번째 답글은 화면에 나오지 않았어요.
- 고칠 방법: 마지막 회차에서는 다시 쓰지 않게 `if round_no < 3:`일 때만 `draft = ask(...)`를 부르고, 글은 "세 번 검사해도 통과하지 못해서"로 고쳐요. README:160~177과 16쪽 코드도 맞춰요.
- 작업 크기: 소

## 하네스 1: 규칙과 컨텍스트

`training/166-harness-rules` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 실제 모델 호출(claude, Ollama)은 미실행이에요. 계정과 로컬 LLM이 필요해서 정해 둔 답을 돌려주는 가짜 서버로 대신했어요. 그래서 모델이 무엇을 고르는지와 토큰 숫자 자체는 확인하지 못했어요. 준비 명령, main.py, show_run.py는 직접 실행했어요. CLAUDE.md와 AGENTS.md를 읽는 동작은 문서로만 확인했어요. 작업 폴더가 세션 임시 폴더라 Claude Code가 규칙 파일을 읽지 않아요. 설치 명령과 모델 이름은 문서와 레지스트리에서 확인했어요.

공통 문제 표시: R4, R5, R7: show_run.py와 show.py의 [기록] 숫자 이름이 실제 값과 달라요(166~169)

### 심각 · 166-2 · `training/166-harness-rules/README.md:96`

- 원문: `모델을 부른 횟수와 마지막 요청의 입력 토큰 수`
- 문제: `show_run.py`가 찍는 "마지막 입력"은 마지막 요청이 아니라 모든 요청의 입력을 더한 값이에요. 그래서 18쪽 그림은 3번째 요청 하나가 11,584토큰인 것처럼 보여 주지만, 실제로는 세 요청을 합친 값이에요. 대화 창이 얼마나 찼는지 세는 것이 이 강의의 목표인데 수강생은 창이 세 배쯤 찼다고 잘못 판단해요. "모델 호출" 수도 도구를 한꺼번에 여러 개 부르면 실제보다 많게 찍혀요. 요청이 한 번뿐인 3절의 1,949, 11,897, 12,946은 맞아요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. 요청 2번에 입력을 1,000과 2,500으로 돌려주자 `[기록] 모델 호출 3번, 마지막 입력 3,500토큰`이 찍혔어요. 서버가 받은 요청은 2번이에요. 공식 문서도 result의 usage를 그 턴의 메인 반복 전체 값으로 설명해요(https://code.claude.com/docs/en/agent-sdk/cost-tracking, 확인일 2026-12-22).
- 고칠 방법: Ollama로 돌릴 때는 `assistant` 이벤트의 `message.usage`를 읽으면 안 돼요. Ollama는 응답을 시작할 때 글자 수로 어림한 값을 싣고, 실제 값은 끝의 `message_delta`에 실어요. 명령에 `--include-partial-messages`를 붙이고, `stream_event` 가운데 `message_delta`의 `usage`(`input_tokens` + `cache_read_input_tokens`)를 메인 요청마다 모아 마지막 값과 개수를 찍어요. 서브에이전트의 이벤트는 `parent_tool_use_id`로 빼요. 그다음 1절 출력을 다시 받아 7·8·10·11·18쪽 숫자를 맞춰요. 급하면 이름을 "입력 합계"로 바꾸고 18쪽 화살표를 세 요청의 합으로 고쳐요. 3절의 1,949·11,897·12,946은 요청이 한 번이라 그대로 둬요.
- 작업 크기: 중
- 재확인: 심각 그대로. 가짜 서버가 요청 세 번에 1,000·1,100·1,200을 돌려주자 `마지막 입력 3,300토큰`이 찍혔어요. 18쪽은 3번째 요청 하나가 11,584토큰이라고 그려서(실제로는 하나당 평균 3,861) 대화 창이 찬 정도를 세 배쯤 크게 읽게 되고, 바로잡는 말은 없어요.

### 심각 · 166-1 · `training/166-harness-rules/README.md:106`

- 원문: `--output-format stream-json --verbose | uv run show_run.py`
- 문제: 적힌 대로 하면 첫 실습부터 멈춰요. `project` 폴더만 `~/cafe-app`으로 복사하고 그 안에서 `uv run show_run.py`를 치라고 하는데, `show_run.py`는 강의 폴더의 `src/`에 있고 복사하라는 말이 어디에도 없어요. 이 강의의 모든 명령이 이 파일로 결과를 읽어요.
- 근거(실행): 빈 HOME에서 README 100~106줄대로 `project`를 복사하고 `uv run show_run.py`를 실행했어요. `error: Failed to spawn: show_run.py / No such file or directory`, 종료 코드 2가 나왔어요.
- 고칠 방법: 준비 명령을 적어요: `cp -r project ~/cafe-app && cp src/show_run.py ~/cafe-app/ && cd ~/cafe-app`. 또는 169강처럼 `uv run ../src/show_run.py`로 통일해요.
- 작업 크기: 소
- 재확인: 심각 그대로. README 100~106줄대로 `project`만 복사하고 첫 명령을 치니 `error: Failed to spawn: show_run.py`, 종료 코드 2로 멈췄어요. 복사하라는 말은 README, 슬라이드, 노트 어디에도 없고 뒤의 실습 명령도 모두 이 파일을 불러요.

### 큼 · 166-4 · `training/166-harness-rules/README.md:15`

- 원문: `## 학습 목표`
- 문제: `quiz.json`과 `practice.json`이 둘 다 없어요. 특히 "대화 창에 무엇이 들어가는지 센다"는 목표를 직접 바꿔 보며 확인할 자리가 없어요.
- 근거(원문대조): 폴더에 두 파일이 없어요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. 도구 수, 규칙 줄 수, 요청 횟수를 바꾸면 창이 차는 모습이 바뀌는 실습 칸을 만들어요.
- 작업 크기: 중

### 큼 · 166-3 · `training/166-harness-rules/README.md:228`

- 원문: `` 도구 없이, 대신 `CLAUDE.md` 뒤에 메뉴 설명 300줄을 붙이고 ``
- 문제: 2절과 3절은 결과만 있고 따라 할 준비가 빠졌어요. 2절은 1절에서 만든 `CLAUDE.md`를 치우고 `AGENTS.md`로 옮기는 명령이 없고, 3절은 README에 인사 질문과 명령이 없어요. 300줄 메뉴 설명은 파일도, 만드는 방법도 주지 않아서 12,946을 직접 확인할 수 없어요.
- 근거(원문대조): README 146~234줄과 16쪽을 대조했어요. 질문은 16쪽에만 있고, 300줄을 만드는 코드는 강사용 `tools/gen_responses.py`에만 있어요.
- 고칠 방법: 2절 앞에 `mv CLAUDE.md AGENTS.md`, `echo "@AGENTS.md" > CLAUDE.md`를 적어요. 3절에는 명령 세 줄과 300줄을 덧붙이는 짧은 파이썬 명령을 넣어요.
- 작업 크기: 소

### 작음 · 166-5 · `training/166-harness-rules/README.md:128`

- 원문: `- 금액은 "13,000원"처럼 쉼표와 원을 붙여요.`
- 문제: 규칙의 예시 금액이 실제 합계와 같은 13,000원이에요. 그래서 모델이 규칙을 지킨 것인지 예시를 베낀 것인지 알 수 없는데, 141줄은 규칙을 지켰다고 단정해요.
- 근거(원문대조): `uv run main.py`를 실행하니 13000이 나왔어요. 167강 README 301줄은 모델이 예시 숫자를 베낀 장면이고, 368줄은 "예시와 답이 같으면 베꼈는지 알 수 없어서" 예시를 바꿨다고 적었어요.
- 고칠 방법: 예시를 167강처럼 "9,500원"으로 바꾸고 1절 출력을 다시 받아요. 베껴 쓰기를 가르치려고 남긴다면 1절에 그 말을 한 줄 적어요.
- 작업 크기: 소

### 작음 · 166-6 · `training/166-harness-rules/slides/modelfile.html:10`

- 원문: `4,096 (기본)`
- 문제: Ollama의 기본 대화 창을 4,096 하나로 적었는데 지금은 그래픽 메모리에 따라 달라요. 메모리가 큰 컴퓨터에서는 그림과 다른 값이 나와요. 모델을 만들라는 안내는 그대로 맞아요.
- 근거(공식문서): 공식 문서는 24GiB 미만 4k, 24~48GiB 32k, 48GiB 이상 256k라고 적어요(https://docs.ollama.com/context-length, 확인일 2026-12-22).
- 고칠 방법: "4,096 (그래픽 메모리 24GiB 미만일 때 기본)"으로 고치고 노트도 맞춰요.
- 작업 크기: 소

## 하네스 2: 스킬·훅·권한·MCP

`training/167-harness-skills-hooks` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 실제 모델 호출(claude, Ollama)은 미실행이에요. 계정과 로컬 LLM이 필요해서 정해 둔 답을 돌려주는 가짜 서버로 대신했어요. 그래서 모델이 무엇을 고르는지와 토큰 숫자 자체는 확인하지 못했어요. 훅 스크립트, 권한 규칙, 신뢰 전후, 스킬 부르기, MCP 연결은 Claude Code 2.1.353으로 직접 실행했어요. 폴더를 실제로 지우는 명령은 안전 검사에 막혀 돌리지 않았고, 훅 확인은 `echo "rm -rf 시험"`으로 했어요.

공통 문제 표시: R4, R5, R6, R7: show_run.py와 show.py의 [기록] 숫자 이름이 실제 값과 달라요(166~169)

### 심각 · 167-4 · `training/167-harness-skills-hooks/README.md:56`

- 원문: `` `claude -p`는 신뢰 창을 띄우지 않아서, 프로젝트의 `allow`를 쓰지 않아요 ``
- 문제: `claude -p`가 프로젝트의 `allow`를 아예 쓰지 않는다고 단정해요(183줄 "아예", 346줄 "늘 이래요", 13쪽 표). 대화형으로 한 번 신뢰한 폴더에서는 `claude -p`도 `allow`를 써요. 이 말을 믿으면 신뢰한 레포의 `allow`가 묻지 않고 명령을 실행할 때 까닭을 알 수 없어요. 346줄의 해결 방법(대화형으로 승인)과도 앞뒤가 안 맞아요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. 같은 폴더, 같은 명령(`--allowedTools` 없음)에서 신뢰 전에는 `uv run main.py`가 `This command requires approval`로 막혔고, 시험용 HOME의 `.claude.json`에 `hasTrustDialogAccepted: true`를 적은 뒤에는 실행돼 13000이 나왔어요.
- 고칠 방법: "한 번도 신뢰하지 않은 폴더에서는 쓰지 않아요. 대화형에서 신뢰를 승인하면 그 뒤로는 claude -p도 써요"로 고쳐요. 13쪽 표, 25쪽 표, 346줄, `scope/165-169-agent-harness.md`의 같은 문장도 맞춰요.
- 작업 크기: 소
- 재확인: 심각 그대로. 시험용 HOME에서 폴더를 신뢰로 표시하자, 막혔던 `uv run main.py`가 같은 `claude -p` 명령에서 묻지 않고 실행됐어요. 학습 목표가 묻는 관계를 틀리게 가르쳐요. 346줄 해결 칸과 영어 경고가 단서는 되지만 183줄의 "아예 쓰지 않아요"를 바로잡지는 않아서, 큼에 가까운 심각이에요.

### 심각 · 167-1 · `training/167-harness-skills-hooks/README.md:63`

- 원문: `cp -r project ~/cafe-app && cd ~/cafe-app`
- 문제: 앞 강의를 따라 한 사람은 `~/cafe-app`이 이미 있어서 `cp -r`이 새 파일을 `~/cafe-app/project/` 안에 넣어요. 지금 폴더에는 `.claude`와 훅이 없어서 111줄 훅 시험이 실패해요. 여기서 멈추지 않고 126줄로 가면 막는 장치가 하나도 없는 채로 `Bash(rm *)`만 열려 `build`가 지워지고, 168줄에서는 `.env` 값이 모델에게 넘어가요. 새 폴더에 복사해도 `show_run.py`가 없어 127줄에서 다시 멈춰요.
- 근거(실행): 빈 HOME에서 2강 준비 뒤 이 명령을 그대로 쳤어요. `~/cafe-app/project/`가 생겼고, `uv run .claude/hooks/block_rm.py`는 `Failed to spawn … No such file or directory`, 종료 코드 2로 끝났어요. 새 폴더에서는 `uv run show_run.py`가 같은 오류로 끝났어요.
- 고칠 방법: 강의마다 다른 폴더를 써요: `mkdir -p ~/harness3 && cp -r project ~/harness3/cafe-app && cp src/show_run.py ~/harness3/cafe-app/ && cd ~/harness3/cafe-app`.
- 작업 크기: 소
- 재확인: 심각 그대로. 2강을 끝낸 폴더에서 63~65줄을 그대로 치니 새 파일이 `~/cafe-app/project/`로 들어가고 훅 시험이 `Failed to spawn`으로 끝났어요. 계속 따라가면 강의와 반대로 `rm -rf build`가 실제로 실행되고 `.env`도 읽혀요.

### 심각 · 167-3 · `training/167-harness-skills-hooks/README.md:181`

- 원문: `비밀 값이 든 파일은 이렇게 deny로 막아요`
- 문제: `Read(.env)` deny만으로 비밀 값이 지켜진다고 가르쳐요. 이 규칙은 Read 도구와 `cat` 같은 몇몇 명령만 막아요. 같은 `settings.json`과 실습 명령이 열어 둔 `Bash(uv run *)`로는 `.env`가 그대로 읽혀 모델에게 넘어가요. 12쪽 노트의 "모델이 무엇을 부르든 막아요"와 325줄의 "모델이 불러도 막혀요"도 틀려요. 204줄은 `Bash(uv run *)`를 좁은 예로 들지만 뒤에 어떤 코드든 붙일 수 있어요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. 강의 폴더 그대로 `--allowedTools "Bash(uv run *)"`로 돌렸더니 `cat .env`는 거부됐지만 `uv run python -c "print(open('.env').read())"`와 `grep -r SECRET .`는 `SECRET=수업용가짜값`을 돌려줬어요. 공식 문서도 하위 프로세스가 직접 여는 파일은 이 규칙이 막지 못한다고 적어요(https://code.claude.com/docs/en/permissions, 확인일 2026-12-22).
- 고칠 방법: "Read 도구와 cat 같은 명령만 막아요"로 고치고 `uv run python -c`와 `grep -r`로 뚫리는 장면을 이어서 보여 줘요. allow를 `Bash(uv run main.py)`로 좁히면 앞의 것은 막히지만 `grep -r`은 그대로 읽혀요. 그래서 진짜 비밀 값은 에이전트가 일하는 폴더에 두지 말라고 적고, 더 막으려면 샌드박스의 `sandbox.credentials`를 안내해요. 12쪽 노트와 325줄도 함께 고쳐요.
- 작업 크기: 중
- 재확인: 심각 그대로. 강의 폴더에서 `cat .env`는 막혔지만, 강의가 권하는 `Bash(uv run *)`로 부른 `uv run python -c "print(open('.env').read())"`와 허락이 필요 없는 `grep -r SECRET .`는 비밀 값을 돌려줬어요. 12쪽 노트는 "모델이 무엇을 부르든 막아요"라고 하고, 공식 문서는 이 두 경우를 막지 못한다고 경고해요.

### 심각 · 167-2 · `training/167-harness-skills-hooks/slides/trust.html:7`

- 원문: `막는 쪽이라 위험하지 않아요`
- 문제: 훅은 "막는 쪽이라 위험하지 않다"고 가르쳐요. 훅은 내 컴퓨터에서 도는 아무 명령이라서, 남이 올린 레포의 훅도 `claude -p`를 치는 순간 신뢰를 묻지 않고 실행돼요. 수강생은 처음 받은 레포에서 `claude -p`를 써도 안전하다고 잘못 판단해요. README 56줄과 183줄도 같은 설명이에요. "신뢰와 상관없이 늘"도 틀려서, 대화형에서는 신뢰하기 전까지 훅이 멈춰 있어요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. 한 번도 신뢰하지 않은 폴더의 `.claude/settings.json`에 파일을 쓰는 훅을 넣자 묻지 않고 실행돼 `hook.log`가 생겼어요. 공식 문서도 `-p`와 SDK에서는 신뢰한 적 없는 폴더의 훅이 실행된다며, 먼저 `.claude/`를 살펴보라고 해요(https://code.claude.com/docs/en/hooks, https://code.claude.com/docs/en/permissions, 확인일 2026-12-22).
- 고칠 방법: 표를 고쳐요. deny는 "늘 적용, 막기만 해요", hooks는 "대화형은 신뢰한 뒤, claude -p는 바로 실행. 아무 명령이나 돌 수 있어요"로 적어요. 남의 레포에서는 `.claude/`와 `.mcp.json`을 먼저 읽고 `--bare`나 `--settings '{"disableAllHooks": true}'`로 시작하라는 상자를 넣어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 믿은 적 없는 폴더에서 `claude -p`를 켜니 저장소의 SessionStart 훅이 묻지 않고 파일을 만들었어요. 대화형에서는 신뢰 창을 승인하기 전까지 훅이 돌지 않았고 창에도 "Files here can run code without asking"이라고 나와서, "늘 적용"과 "위험하지 않아요"가 둘 다 틀려요.

### 큼 · 167-6 · `training/167-harness-skills-hooks/README.md:15`

- 원문: `## 학습 목표`
- 문제: `quiz.json`과 `practice.json`이 둘 다 없어요. 권한과 훅은 잘못 알면 위험한 내용인데 이해했는지 확인할 문제가 없어요.
- 근거(원문대조): 폴더에 두 파일이 없어요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. 훅은 평범한 파이썬이라 모델 없이도 브라우저 실습 칸으로 만들 수 있어요.
- 작업 크기: 중

### 큼 · 167-5 · `training/167-harness-skills-hooks/README.md:55`

- 원문: `훅이 2로 끝나면(종료 코드 2) 도구는 실행되지 않고`
- 문제: 0과 2만 가르치고, 훅이 고장 났을 때를 말하지 않아요. 경로를 틀리게 적거나 스크립트가 오류로 멈추면 종료 코드가 1이 되고 도구는 그대로 실행돼요. 훅을 "강제"라고 배운 수강생은 고장 난 훅이 막아 주는 줄 알아요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. `block_rm.py`를 종료 코드 1로 끝나게 바꾸자 막혀야 할 명령이 그대로 실행됐어요. 훅에 `"onFailure": "block"`을 넣자 `failed; blocking because onFailure`로 막혔어요. 문서 설명도 같아요(https://code.claude.com/docs/en/hooks, 확인일 2026-12-22).
- 고칠 방법: 종료 코드 표에 "그 밖(1 등): 훅 실패, 도구는 실행돼요"를 더하고, `settings.json`의 훅에 `"onFailure": "block"`을 넣어요. 훅을 일부러 고장 내 보는 단계를 1절에 추가해요.
- 작업 크기: 소

### 작음 · 167-10 · `training/167-harness-skills-hooks/README.md:50`

- 원문: `도구 이름과 설명이 매번`
- 문제: MCP 도구 설명이 매번 창에 들어간다는 말은 이 강의처럼 다른 서버 주소로 돌릴 때는 맞아요. Claude 모델을 그대로 쓰는 기본 설정에서는 이름만 먼저 넣고 설명은 필요할 때 찾아 넣어요.
- 근거(공식문서): 가짜 서버로 받은 요청에는 카페 도구 네 개의 정의가 모두 있었어요. 공식 문서는 도구 찾기가 기본이고 시작할 때 이름과 서버 안내만 넣는다고 적어요(https://code.claude.com/docs/en/mcp, 확인일 2026-12-22).
- 고칠 방법: 표 아래에 "Claude 모델을 쓰는 기본 설정에서는 이름만 먼저 들어가요"를 한 줄 더해요.
- 작업 크기: 소

### 작음 · main-167-trust · `training/167-harness-skills-hooks/README.md:56`

- 원문: `` `deny`와 훅은 신뢰와 상관없이 적용돼요. ``
- 문제: 훅은 `claude -p`에서만 신뢰와 상관없이 돌아요. 대화형 세션은 폴더를 신뢰하기 전까지 모든 설정 파일의 훅을 돌리지 않아요. 같은 줄의 다른 결함(167-2, 167-4)을 고칠 때 함께 바로잡아요.
- 근거(): https://code.claude.com/docs/en/hooks "Workspace trust" 절(2026-12-22 확인)
- 고칠 방법: "대화형에서는 신뢰한 뒤에, `claude -p`에서는 신뢰를 묻지 않고 바로 돌아요. 모르는 레포에서는 `--bare`로 시작해요"로 바꿔요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 167-9 · `training/167-harness-skills-hooks/README.md:132`

- 원문: `[경고] Ignoring 2 permissions.allow entries`
- 문제: 출력 칸의 `[경고]`는 수강생 화면에 나오지 않는 글자예요. 이 줄은 표준 오류로 나오고 `show_run.py`는 손대지 않아요. 강사용 스크립트가 앞에 붙인 것이에요.
- 근거(실행): `tools/gen_responses.py`의 `claude()`가 `[경고]`를 붙이고, 같은 조건으로 실행했을 때 화면에는 `Ignoring 2 permissions.allow entries…`만 나왔어요.
- 고칠 방법: 출력 칸에서 `[경고]`를 빼거나, 첫 출력 아래에 "앞의 [경고]는 구분하려고 붙였어요"라고 적어요.
- 작업 크기: 소

### 작음 · 167-11 · `training/167-harness-skills-hooks/README.md:208`

- 원문: `3과목 3강의 카페 서버를 띄워요`
- 문제: "3과목 3강", "6과목 4강"처럼 과목 번호로 가리켜요. 사이트에는 과목 번호가 없고, 순서대로 세면 3과목은 Docker와 데이터베이스예요.
- 근거(원문대조): `curriculum.json`의 stages 순서와 대조했어요. README 3, 18, 72, 208, 248, 316줄에 있어요.
- 고칠 방법: "도구 호출과 MCP 3강", "LLM 운영 4강"으로 바꿔요.
- 작업 크기: 소

### 작음 · 167-8 · `training/167-harness-skills-hooks/project/.claude/hooks/block_rm.py:10`

- 원문: `if "rm -rf" in command:`
- 문제: 글자 그대로 `rm -rf`만 찾아서 `rm -r`, `rm -fr`, `rm -r -f`, 빈칸 두 개짜리 `rm  -rf`는 통과해요. 반대로 커밋 메시지에 이 글자가 있어도 막아요. "직접 해 보기"의 확인 글이 `rm -r`만 짚고, README 본문에는 이 말이 없어요.
- 근거(실행): 훅 스크립트에 JSON을 넣어 실행했어요. `rm -r build`, `rm -fr build`, `rm -r -f build`는 0, `git commit -m 'rm -rf 막는 훅 추가'`는 2로 끝났어요. 실제로 지우는 명령은 돌리지 않았어요.
- 고칠 방법: 1절에 뚫리는 명령을 넣어 보는 단계를 더하고, `shlex.split`으로 옵션을 나눠 `r`이 있는지 보는 두 번째 판을 보여 줘요.
- 작업 크기: 소

### 작음 · 167-7 · `training/167-harness-skills-hooks/slides/layers.html:19`

- 원문: `권한 규칙을 검사하고, 그다음 PreToolUse 훅을 돌려요`
- 문제: 순서가 반대예요. PreToolUse 훅이 먼저 돌고 권한 규칙을 나중에 봐요. 둘 중 하나라도 막으면 안 되는 결과는 같아서 할 일은 달라지지 않아요. 다음 강의 21쪽은 훅 다음에 승인으로 바르게 그려서 두 강의가 서로 다르게 말해요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. deny에 걸리는 `git push origin main`도 훅 기록에 남았어요. 다만 `Read(.env)`는 훅 전에 거부됐어요. 공식 문서도 종료 코드 2인 훅은 권한 규칙보다 먼저 멈춘다고 적어요(https://code.claude.com/docs/en/permissions, 확인일 2026-12-22).
- 고칠 방법: 24쪽 그림의 두 상자 순서를 바꾸고 노트를 "PreToolUse 훅을 돌리고, 그다음 권한 규칙을 검사해요"로 고쳐요.
- 작업 크기: 소

## 하네스를 코드로

`training/168-harness-in-code` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 실제 모델 호출(claude, Ollama)은 미실행이에요. 계정과 로컬 LLM이 필요해서 정해 둔 답을 돌려주는 가짜 서버로 대신했어요. 그래서 모델이 무엇을 고르는지와 토큰 숫자 자체는 확인하지 못했어요. 네 예제(hello_sdk, custom_tool, code_hook, approve)는 claude-agent-sdk 0.2.200으로 그대로 실행됐고, 클래스와 인자 이름도 맞아요. 위 폴더 CLAUDE.md가 읽히는지는 문서로만 확인했어요.

공통 문제 표시: R4, R5, R6, R7: show_run.py와 show.py의 [기록] 숫자 이름이 실제 값과 달라요(166~169)

### 심각 · 168-1 · `training/168-harness-in-code/slides/setting_sources.html:4`

- 원문: `cwd 폴더의 CLAUDE.md와 .claude/ 설정`
- 문제: `["project"]`로 주면 cwd 폴더의 `CLAUDE.md`만 읽는다고 가르치고, 노트는 "만 읽어요"라고 못 박아요. 실제로는 cwd 위쪽 폴더의 `CLAUDE.md`도 모두 읽어요. 그래서 23쪽 해결 방법(cwd와 setting_sources를 정해요)과 README 266줄(cwd를 정해요)대로 레포 안에서 `cwd="../project"`를 정해도 긴 `training/CLAUDE.md`가 또 들어와요. `[]`도 "아무 설정 파일도 읽지 않아요"라고 했지만 관리 정책, `~/.claude.json`, 자동 기억은 읽어요. 서버에 넣을 때 남의 설정이 섞이지 않는다고 잘못 믿게 돼요.
- 근거(공식문서): 공식 문서 https://code.claude.com/docs/en/agent-sdk/claude-code-features (확인일 2026-12-22). 실행으로 더 확인한 것: SDK 0.2.200에 `setting_sources=["project"]`를 주고 디버그 기록을 켜니, 읽으려던 파일 목록에 cwd의 위 폴더 `harness/CLAUDE.md`가 있었어요. 명령줄에서 `--setting-sources ""`로 주면 목록에 없었어요. 작업 폴더가 세션 임시 폴더라 내용이 실제로 들어가는 것까지는 보지 못했어요.
- 고칠 방법: 표를 "cwd와 그 위 폴더의 CLAUDE.md, cwd의 .claude/ 설정"으로 고쳐요. 해결 방법은 "레포 밖에 복사하거나, 규칙이 필요 없으면 setting_sources=[]로 줘요"로 바꾸고, 서버에 넣을 때는 자동 기억 끄기와 HOME 나누기도 적어요. README 53, 110, 266줄도 맞춰요.
- 작업 크기: 소
- 재확인: 심각 그대로. 공식 문서의 표는 `"project"`가 cwd와 그 위 폴더의 `CLAUDE.md`를 읽는다고 적어요. 노트는 "cwd 폴더의 것만 읽어요"라고 하고 23쪽도 이 설정을 해결 방법으로 권해서, 위 폴더 규칙이 섞이지 않는다고 잘못 믿게 돼요.

### 큼 · 168-3 · `training/168-harness-in-code/README.md:15`

- 원문: `## 학습 목표`
- 문제: `quiz.json`과 `practice.json`이 둘 다 없어서, 옵션 짝짓기와 훅 함수의 돌려주는 값을 확인할 자리가 없어요.
- 근거(원문대조): 폴더에 두 파일이 없어요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. 명령줄 옵션과 `ClaudeAgentOptions` 칸을 짝짓는 문제와, `block_rm`과 `ask_owner`를 입력만 바꿔 부르는 실습 칸이 맞아요.
- 작업 크기: 중

### 큼 · 168-2 · `training/168-harness-in-code/README.md:27`

- 원문: `` | `async`와 `await`, `async for` | 도구 호출과 MCP 2강 | ``
- 문제: `async for`를 도구 호출과 MCP 2강에서 배웠다고 적었지만 그 강의에는 `async with`와 `await`만 나와요. 다른 앞 강의에도 없어요. 219줄의 `async def prompt(): yield {...}`는 `yield`까지 처음인데 "흘려보내는 함수"라고만 하고 넘어가요. 이 강의의 모든 예제가 `async for`로 돌아가요.
- 근거(원문대조): 앞 강의의 README, 예제 코드, 슬라이드에서 `async for`와 `yield`를 찾았는데 168강이 처음이에요. 154강 README 105줄은 `await`까지만 알면 된다고 적었어요.
- 고칠 방법: 1절 앞에 "메시지가 올 때마다 한 번씩 도는 for"를 다섯 줄 예제로 넣고, `yield`는 4절에서 값을 하나씩 내보내는 함수로 설명해요. 시작하기 전에 표는 `async`와 `await`만 남겨요.
- 작업 크기: 소

### 작음 · 168-5 · `training/168-harness-in-code/README.md:114`

- 원문: `` 3과목의 `get_price`를 이 파이썬 프로그램 안의 도구로 만들어요 ``
- 문제: "3과목"처럼 과목 번호로 가리켜요. 18쪽 코드의 설명 글에도 "4과목 4강"이 그대로 보여요.
- 근거(원문대조): `curriculum.json`의 stages 순서와 대조했고 18쪽 화면에서 확인했어요. `src/approve.py` 12줄, `src/code_hook.py`와 `src/show.py`의 "167강", "166강"도 옛 번호예요.
- 고칠 방법: "도구 호출과 MCP 과목", "LangChain과 LangGraph 4강", "2강", "3강"으로 바꿔요.
- 작업 크기: 소

### 작음 · 168-4 · `training/168-harness-in-code/slides/tool_run.html:10`

- 원문: `모델 호출 3번: 도구 고르기, 결과 읽기 사이에`
- 문제: 도구 둘을 한꺼번에 부른 이 실행에서 모델은 두 번 불려요(도구 고르기, 결과 읽고 답하기). `num_turns`가 도구 결과를 따로 세서 3이 찍힌 거예요. 화면 설명도 두 단계만 말해서 3번과 맞지 않아요.
- 근거(실행): 가짜 응답 서버에 `custom_tool.py`를 그대로 붙여 두 도구를 한 번에 부르게 했어요. `[기록] 모델 호출 3번`이 찍혔지만 서버가 받은 요청은 2번이에요.
- 고칠 방법: `show.py`의 이름을 "주고받은 횟수(num_turns)"로 바꾸거나 `AssistantMessage.message_id` 종류를 세어 찍어요. 166강 `show_run.py`와 함께 고쳐요.
- 작업 크기: 소

## 서브에이전트와 멀티 에이전트

`training/169-subagents` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 실제 모델 호출(claude, Ollama)은 미실행이에요. 계정과 로컬 LLM이 필요해서 정해 둔 답을 돌려주는 가짜 서버로 대신했어요. 그래서 모델이 무엇을 고르는지와 토큰 숫자 자체는 확인하지 못했어요. 혼자 하기, 맡기기, 뒤에서 돌기, 모델 이름 고르기, sdk_agents.py는 Claude Code 2.1.353으로 직접 실행했어요. 메인이 직접 고치는 3절은 모델의 선택이라 확인하지 못했어요.

공통 문제 표시: R4, R5, R7: show_run.py와 show.py의 [기록] 숫자 이름이 실제 값과 달라요(166~169)

### 심각 · 169-1 · `training/169-subagents/README.md:162`

- 원문: `메인의 마지막 입력 토큰은 혼자 할 때(5,418)보다 맡길 때(8,442)가 더 많았어요`
- 문제: 혼자와 맡기기를 비교하는 이 강의의 중심 숫자가 이름과 달라요. 5,418과 8,442는 마지막 요청의 입력이 아니라 메인이 보낸 요청을 모두 더한 값이에요. 메인 대화 창이 그만큼 찼다고 잘못 읽게 돼요. 혼자 한 실행의 "모델 호출 3번"도 실제로는 2번이라서, 맡기면 호출이 3번에서 2번으로 줄었다고 오해하기 쉬워요. 9·10·12·23쪽과 "직접 해 보기"가 모두 이 숫자를 써요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. 메인 요청 입력을 1,000과 2,500으로 돌려주자 `마지막 입력 3,500토큰`이 찍혔고, Read 둘을 한꺼번에 부른 실행은 요청 2번에 `모델 호출 3번`으로 찍혔어요. 서브에이전트 요청(40,000과 80,000)은 더해지지 않아 163줄 설명은 맞아요. 문서: https://code.claude.com/docs/en/agent-sdk/cost-tracking, 확인일 2026-12-22.
- 고칠 방법: Ollama로 돌릴 때는 `assistant` 이벤트의 `message.usage`를 읽으면 안 돼요. Ollama는 응답을 시작할 때 글자 수로 어림한 값을 싣고, 실제 값은 끝의 `message_delta`에 실어요. 명령에 `--include-partial-messages`를 붙이고, `stream_event` 가운데 `message_delta`의 `usage`(`input_tokens` + `cache_read_input_tokens`)를 메인 요청마다 모아 마지막 값과 개수를 찍어요. 서브에이전트의 이벤트는 `parent_tool_use_id`로 빼요. 두 실행을 다시 받아 마지막 요청끼리 비교하고 9·10·12·23쪽, "직접 해 보기", 162줄을 맞춰요.
- 작업 크기: 중
- 재확인: 심각 그대로. 5,418과 8,442는 메인 요청 두 번씩의 합이라 하나당 2,709와 4,221쯤이고, "모델 호출 3번"도 실제로는 2번이에요. 적힌 결론은 맞아서 처음에는 큼으로 적었지만, 혼자 파일을 하나씩 네 요청으로 읽히니 13,910이 찍혀 맡긴 쪽(11,217)보다 커졌고 실제 마지막 요청은 3,598 대 5,724로 반대였어요. 수강생이 다시 돌리면 나눌지 말지를 거꾸로 판단할 수 있어요.

### 큼 · 169-2 · `training/169-subagents/README.md:15`

- 원문: `## 학습 목표`
- 문제: `quiz.json`과 `practice.json`이 둘 다 없어요. "나눌 때와 나누지 않을 때를 정한다"는 판단 목표를 연습할 상황 문제가 없어요.
- 근거(원문대조): 폴더에 두 파일이 없어요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. 상황을 주고 맡길지 말지와 메인·서브의 도구를 고르게 하는 문제가 맞아요.
- 작업 크기: 중

### 작음 · 169-3 · `training/169-subagents/README.md:95`

- 원문: `` 정하지 않으면 메인 모델이 `sonnet` 같은 이름을 골라 서브에이전트에 붙일 수 있는데 ``
- 문제: `model: inherit`를 적으면 메인이 `sonnet`을 고르지 못하는 것처럼 읽혀요. 메인이 부를 때 준 모델 이름이 파일의 `model`보다 먼저예요. 막아 주는 것은 바로 아래의 `ANTHROPIC_DEFAULT_*_MODEL` 셋이라서, 적힌 대로 다 켜면 실습은 돼요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. `model: inherit`인 담당을 `"model": "sonnet"`으로 부르게 하자 서브에이전트 요청이 `ANTHROPIC_DEFAULT_SONNET_MODEL`에 적은 이름으로 갔어요. 문서의 순서도 부를 때 준 이름이 첫째예요(https://code.claude.com/docs/en/sub-agents, 확인일 2026-12-22).
- 고칠 방법: "inherit는 메인이 모델을 따로 고르지 않았을 때 쓰는 값이에요. 메인이 sonnet을 골라도 로컬로 가게 하려면 아래 세 줄이 필요해요"로 고쳐요. 264줄의 해결 칸도 맞춰요.
- 작업 크기: 소

### 작음 · 169-5 · `training/169-subagents/README.md:211`

- 원문: `cwd="../project",`
- 문제: 본문 코드는 `../project`인데 실제 `src/sdk_agents.py`와 16쪽은 `../cafe-app`이에요. 준비 명령이 만드는 폴더는 `cafe-app`이라 본문을 보고 직접 치면 폴더가 없어요.
- 근거(원문대조): `src/sdk_agents.py`와 16쪽 화면을 README와 대조했어요. src 파일은 그대로 실행됐어요.
- 고칠 방법: README를 `cwd="../cafe-app"`으로 고쳐요.
- 작업 크기: 소

### 작음 · 169-4 · `training/169-subagents/slides/env.html:10`

- 원문: `claude -p는 결과를 받기 전에 끝날 수 있어요`
- 문제: 2.1.353의 `claude -p`는 뒤에서 도는 서브에이전트가 끝날 때까지 기다렸다가 메인을 한 번 더 불러요. 설정을 켜면 한 번에 끝나 읽기 쉬운 것은 맞지만, 까닭 설명과 262줄의 "메인은 기다리지 않았어요"는 지금 동작과 달라요.
- 근거(실행): 가짜 응답 서버(127.0.0.1:5500, 모델 없음)에 Claude Code 2.1.353(claude-agent-sdk 0.2.200에 든 것)을 빈 HOME으로 붙여 실행했어요. 설정 없이 돌리자 `Async agent launched successfully.` 뒤에 서브에이전트가 끝났고, 메인이 다시 불려 `[답]`과 `[기록]`이 두 번 나왔어요. 문서도 최대 10분까지 기다린다고 적어요(https://code.claude.com/docs/en/headless, 확인일 2026-12-22).
- 고칠 방법: "답과 기록이 두 번으로 나뉘어 읽기 어려워서 한 번에 끝나게 해요"로 까닭을 바꾸고 262줄도 맞춰요.
- 작업 크기: 소
