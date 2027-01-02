# 165~169 AI 에이전트와 하네스 범위

165~169 AI 에이전트와 하네스(1~5강)는 Anthropic 계정·API 키 없이 Claude Code 2.1.353과 `claude-agent-sdk` 0.2.200을 로컬 Ollama로 실행해요. 환경 변수 `ANTHROPIC_BASE_URL=http://localhost:11434`, `ANTHROPIC_AUTH_TOKEN=ollama`, `ANTHROPIC_API_KEY=""`(또는 `ollama launch claude`), 모델은 `num_ctx 32768`로 만든 `qwen3-4b-32k`예요. 예제는 `claude -p … --output-format stream-json --verbose`를 `show_run.py`로 줄여 보여 주고, `--tools`로 도구를 줄여요. 출력은 로그인 정보 없는 빈 HOME, 레포 밖 임시 폴더에서 받아요(레포 안에서는 `training/CLAUDE.md`까지 읽혀요). 165 워크플로 네 가지(이어 붙이기, 나눠 보내기, 동시에 보내기, 평가하고 고치기)를 `ollama`로 직접 만들기(`for … else`는 쓰지 않아요), 166 `CLAUDE.md`·`AGENTS.md`·`@AGENTS.md`와 컨텍스트 창 토큰, 167 PreToolUse 훅·`allow`/`deny`가 막는 것과 못 막는 것, 작업 폴더 신뢰(승인한 적 없는 폴더에서 `claude -p`는 프로젝트 `allow`를 무시하지만 훅과 `.mcp.json`은 묻지 않고 실행해요)·`.mcp.json`·`SKILL.md`, 168 `query()`·`ClaudeAgentOptions`·`@tool`과 `create_sdk_mcp_server`·`HookMatcher`·`can_use_tool`, 169 `.claude/agents/`·`AgentDefinition`·`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`을 다뤄요. 작은 로컬 모델이 규칙을 지키지 않거나 예시 숫자를 베낀 결과도 숨기지 않고, 글로 적은 규칙과 프로그램이 막는 규칙의 차이를 가르치는 데 써요. 규칙·스킬의 예시 숫자는 실제 답과 다른 값으로 써요.

## 강의마다 넣은 실무 방식

고른 기준은 `COURSE-WORKFLOW.md`의 "실무에서 쓰는 방식 고르기"예요. 문서는 날짜를 따로 적지 않았으면 2027-01-03에 확인했고, 링크는 강의 README에 있어요.

| 강의 | 넣은 것 | 뺀 것과 이유 | 확인한 공식 문서 |
| :---: | --- | --- | --- |
| 165 | 단계마다 제한 시간 두기, 관리자가 승인한 답글만 게시하기, 넘긴 리뷰를 대기 목록에 저장하기, 단계마다 기록하기 | 재시도는 232, 승인은 163, 기록은 171에 있어요. 여러 에이전트에게 나눠 맡기는 방식은 169에서 다뤄요 | Anthropic 효과적인 에이전트 만들기, Ollama FAQ |
| 166 | 규칙 파일을 커밋하고 PR로 검토하기, 안 쓰는 규칙 지우기, 길이 재기, 개인 설정은 `CLAUDE.local.md`로 나누기 | 가끔 쓰는 절차는 167의 스킬로 옮겨요. `.claude/rules/`, 자동 메모리, 하위 폴더의 규칙 파일은 다루지 않아요 | Claude Code의 CLAUDE.md, 컨텍스트 창, 사용 방법 모음, Codex의 AGENTS.md |
| 167 | 훅과 권한을 저장소에 커밋하기, 훅 테스트를 CI에서 실행하기, 샌드박스, 관리자가 배포하는 관리 설정 | 샌드박스와 관리 설정은 설명만 하고 실행하지 않아요. CI는 217에서 배웠어요. PostToolUse 훅과 권한 모드는 다루지 않아요 | Claude Code의 권한, 훅, 스킬, MCP, 샌드박스 설정, 사용 방법 모음 |
| 168 | 필요한 명령을 실행했는지 확인한 뒤 보고하기, 반복 횟수와 비용 한도, 실행 기록, 승인을 기다릴 시간 | `max_turns`, `max_budget_usd`, `dontAsk`는 문서로만 확인했어요. `ClaudeSDKClient`, 대화 이어 가기, 컨테이너 격리는 다루지 않아요 | Agent SDK의 파이썬 참고 문서, 권한, 실행 과정과 한도, 비용, 서버에 올리기 |
| 169 | 고칠 파일을 나누거나 `worktree`에서 일하기, `maxTurns`, 서브에이전트 파일을 커밋하고 검토하기, 서브에이전트의 토큰까지 더하기 | 비용 계산은 170에서 배워요. `isolation: worktree`, 에이전트 팀, 서브에이전트의 `memory`는 실습하지 않아요 | Claude Code의 서브에이전트와 `claude -p`, Anthropic 여러 에이전트로 만든 조사 기능 |
