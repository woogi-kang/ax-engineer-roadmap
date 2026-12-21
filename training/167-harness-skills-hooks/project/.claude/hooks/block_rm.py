"""Claude Code가 Bash를 실행하기 직전에 불리는 훅이에요. rm -rf가 들어 있으면 막아요."""

import json
import sys

event = json.load(sys.stdin)  # Claude Code가 표준 입력으로 JSON을 넘겨요.
command = event.get("tool_input", {}).get("command", "")

if "rm -rf" in command:
    print(f"막음: '{command}'에 rm -rf가 있어요. 지울 파일을 하나씩 사람에게 확인받아요.", file=sys.stderr)
    sys.exit(2)  # 2로 끝내면 Claude Code가 도구를 실행하지 않고, 위 글을 모델에게 돌려줘요.

sys.exit(0)  # 0이면 그대로 실행해요.
