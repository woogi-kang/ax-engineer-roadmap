# 226 공식 스킬로 함께 만들기 범위

226 `official-skills`(공식 스킬로 함께 만들기, 풀스택 코드 구조 4강)는 코딩 에이전트에게 FastAPI 공식 스킬을 읽히고 쿠폰 기능을 맡겼더니, 테스트는 통과했는데 새 파일만 말투가 다른 장면에서 시작해요. 공식 스킬 두 개를 열어 보고, 하나씩만 깔고, 불러 써요. 우리 약속과 다른 곳은 하나로 정하고, 마지막에 우리 스킬을 하나 쓰며 과목을 마쳐요.

## 끝나면 할 수 있는 일

- 남이 쓴 스킬을 깔기 전에 누가 썼는지, 무엇을 실행하고 무엇을 보내는지 읽어요.
- `uvx library-skills`와 `npx skills add`로 필요한 스킬 하나만 깔고, 바로 가기와 복사본의 차이를 말해요.
- 이름으로 스킬을 부르고, 읽은 것과 따른 것을 나눠서 확인해요.
- `/_next/mcp`의 `get_compilation_issues`로 물어 `tsc`와 ESLint가 못 찾는 고장을 찾고, 그래도 못 찾는 고장은 서버 기록에서 봐요.
- 공식 모양과 우리 모양 가운데 하나를 골라 적거나, 한꺼번에 바꾸고 테스트로 확인해요.
- 일의 순서, 확인 명령, 멈출 때를 적은 우리 스킬을 써요.

## 앞에서 배운 것

- 이 과목 1~3강(219~221): `order_rules.py`, `test_layers.py`, `rules/order.ts`, `AGENTS.md`, `PostToolUse` 훅.
- 하네스 2강(166): Claude Code를 Ollama에 잇기, `qwen3-4b-32k`. 하네스 3강(167): `SKILL.md`, `.claude/skills`, `/이름`으로 부르기, 훅.
- 도구 호출과 MCP 과목: `tools/call` 요청. Next.js 과목: `"use client"`, 서버 컴포넌트.
- 여기서 처음 나오는 것: `library-skills`, `npx skills`, `skills-lock.json`, `/_next/mcp`, `Annotated`로 적는 의존성, 의존성에 이름 붙이기.

## 다루는 것

- 스킬이 세 번에 나눠 읽히는 양, FastAPI는 지식이고 Next.js는 순서인 까닭.
- 스킬을 깔기 전에 볼 세 가지, 바로 가기로 이은 스킬이 패키지와 함께 바뀌는 것.
- 스킬을 불렀을 때 늘어난 토큰, 4B 모델이 따르지 않은 기록, 큰 모델이 따른 기록, Vercel의 측정.
- 일부러 낸 고장 세 가지를 `tsc`, 개발 서버, 상태 코드, 서버 기록으로 본 결과.
- 공식 스킬과 카페 코드가 어긋나는 네 군데, 지키는 길과 바꾸는 길, 바꿔도 그대로인 안쪽 파일.
- `cafe-order-rule`과 4B 모델로 불러 본 기록, `AGENTS.md`와 스킬과 시험과 훅에 나눠 둘 것.
- 과목 정리: 네 강의에서 한 일, 나눌 때와 그대로 둘 때.

## 다루지 않는 것

- `agent-browser`로 화면을 보는 단계. 컴퓨터 전체에 까는 프로그램이고, 교안을 만들 때 돌려 보지 않았어요.
- 나머지 Next.js 스킬 여섯 개의 사용법. 이름과 하는 일만 표로 보여요.
- 스킬 안에 실행 파일을 넣기, 스킬을 플러그인으로 나눠 주기, 스킬 평가.
- 큰 모델끼리 비교하기. 기록은 한두 번씩이라 비율로 말하지 않아요.

## 과목의 끝

코드는 3강 끝에서 기능이 늘지 않아요. `cafe-layers`에 `.claude/skills` 두 개와 `AGENTS.md` 한 줄이, `next-layers`에 `.claude/skills/next-dev-loop`과 `skills-lock.json`이 늘어요. 시작 파일은 `tools/sync_start.sh`가 2강과 3강의 끝 코드로 채워요.

## 근거

- [FastAPI의 AI 개발 문서](https://fastapi.tiangolo.com/ko/ai-development/)와 설치된 FastAPI 0.168.3의 스킬 폴더, [Next.js의 skills 폴더](https://github.com/vercel/next.js/tree/canary/skills), [Vercel의 측정](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)을 2026-12-30에 읽었어요.
- 낱말 수, 토큰 수, 설치 화면, 고장 세 가지는 `tools/demo.py`가 2026-12-30에 Linux에서 실행한 결과이고 `tools/out/res.json`에 있어요. `--skill` 없이 깔면 8개가 깔리는 것도 실행해서 봤어요.
- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, library-skills 0.0.23, Node.js 26.15.1, Next.js 16.5.1, skills 1.13.1, Claude Code 2.1.358, Ollama 0.40.26.
- Mac과 Windows에서는 실행하지 않았어요. Windows에서 바로 가기를 못 만들 때의 `--copy`는 도구 설명에서만 봤어요.
