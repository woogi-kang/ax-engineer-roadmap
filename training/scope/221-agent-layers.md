# 221 에이전트와 함께 고치기 범위

221 `agent-layers`(에이전트와 함께 고치기, 풀스택 코드 구조 3강)는 코딩 에이전트에게 같은 부탁을 세 번 했더니 규칙이 든 파일의 이름이 갈린 장면에서 시작해요. 구조가 에이전트에게 도와주는 것과 못 도와주는 것을 세어 보고, 규칙의 자리를 `AGENTS.md`에 적고, 1강의 방향 시험을 훅에 걸어요. 1강 끝의 `~/practice/cafe-layers`를 이어 쓰고, 건너뛴 사람은 시작 파일을 받아요.

## 끝나면 할 수 있는 일

- 나눈 코드와 섞인 코드에서 에이전트의 맞은 횟수, 토큰, 고친 파일이 어떻게 달랐는지 말해요.
- 규칙 하나를 고칠 때 모델에게 건넬 글의 양을 토큰으로 세요.
- 로컬 모델에게 규칙을 부탁하고 테스트로 채점해요.
- 규칙 함수가 필요한 값을 다 받게 해서, 바뀔 일이 한 파일에서 끝나게 해요.
- `AGENTS.md`에 규칙의 자리를 세 줄로 적고, `test_layers.py`를 `PostToolUse` 훅에 걸어요.
- `git status`와 `git diff --stat`부터 보며 에이전트가 고친 코드를 검토해요.

## 앞에서 배운 것

- 이 과목 1강(219): `order_rules.py`, `order_service.py`, `order_store.py`, `phone_order.py`, `test_layers.py`.
- 하네스 2강(166): `CLAUDE.md`와 `AGENTS.md`, 컨텍스트와 토큰. 하네스 3강(167): 훅, 종료 코드 2, `settings.json`, `show_run.py`.
- LLM API 과목: Ollama의 `/api/chat`, `qwen3:4b-instruct-2507-q4_K_M`. Git 과목: `git diff`, `git status`.
- 여기서 처음 나오는 것: `PostToolUse`, pytest의 `--noconftest`, 모델 답을 테스트로 채점하기.

## 다루는 것

- 큰 모델 기록 여섯 벌(`lab/records`)에서 규칙이 들어간 자리와 이름 비교.
- 규칙 파일, 섞인 파일, 네 파일을 합친 토큰 수.
- 섞인 코드, 잔 수를 안 넘기는 규칙, 다 넘겨받는 규칙 세 모양에 규칙 세 가지를 세 번씩 부탁한 결과.
- 규칙 파일에 적을 것과 안 적을 것, 부탁과 강제.
- 훅이 돌려준 글을 받은 로컬 모델이 실제로 한 일, 방향 시험이 못 잡는 실수.
- 공개된 측정 네 가지와 읽을 때 조심할 점.

## 다루지 않는 것

- 에이전트 여러 개로 나눠 시키기, 유료 모델끼리 비교하기, 스킬 만들기(4강).
- 모델이 고친 코드를 되풀이해 시도하는 에이전트 만들기(하네스 4강), 커밋 훅과 CI에서 막기(Actions 강의).
- TypeScript 쪽 훅. 2강의 ESLint 규칙을 같은 자리에 걸 수 있다고만 말해요.

## 다음 강의로 넘기는 모양

`~/practice/cafe-layers`에 `AGENTS.md`, `.claude/settings.json`, `.claude/hooks/check_layers.py`, `lab/`이 늘어요. 카페 코드는 1강 끝과 같아요. 4강은 이 폴더에 공식 스킬을 깔아요.

## 근거

- 훅: Claude Code 문서의 [Hooks reference](https://code.claude.com/docs/en/hooks). `PostToolUse`에서 종료 코드 2는 표준 오류를 모델에게 보여 주고, 도구는 이미 실행된 뒤라고 적혀 있어요(2026-12-30 확인).
- 측정: [층별과 기능별 비교](https://github.com/m-jovanovic/ca-vs-vsa-agent-benchmark), [크기를 바꾼 비교](https://github.com/clickbytes/llm-architectures), [Constraint Decay](https://arxiv.org/html/2605.06445v2), [AGENTS.md 평가](https://arxiv.org/html/2602.11988v1), [코드 건강도와 토큰](https://arxiv.org/pdf/2610.21914). 모두 2026-12-30에 다시 확인했어요.
- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, pytest 9.2.0, Ollama 0.40.26, Claude Code 2.1.358.
