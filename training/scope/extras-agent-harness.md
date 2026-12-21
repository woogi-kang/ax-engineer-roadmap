# 번외 AI 에이전트 하네스 만들기 범위

번외 `extras/agent-harness`(AI 에이전트 하네스 만들기)는 Claude Code를 중심으로 하네스(규칙 파일 `CLAUDE.md`와 `AGENTS.md`, `@AGENTS.md` 불러오기, 컨텍스트 창과 `/context` `/compact` `/clear`, 도구와 MCP, 권한 모드와 `settings.json`의 allow deny, `PreToolUse` 훅과 종료 코드 2, 검사 스크립트, 스킬, 서브에이전트)를 다루고, Codex CLI와 Antigravity CLI(`agy`)에서도 같은 부품을 쓴다는 것을 표로 보여 줘요. 흐름은 강사가 정한 순서대로 프롬프트, 컨텍스트, 루프, 그래프, 하네스 엔지니어링이고 각 단계가 부딪힌 벽을 같이 적어요. 연도 순서가 아니라 다듬는 범위가 넓어진 순서라고 노트에 밝혀요. 에이전트 SDK로 직접 만들기, LangGraph 코드, 평가(eval) 만들기, 모델 고르기와 요금은 다루지 않아요. 출력은 번외의 `tools/demo.sh`로 실제 `claude -p`를 카페 주문 프로젝트에서 실행해서 옮겨요.
