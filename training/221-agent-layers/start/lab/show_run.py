"""claude -p … --output-format stream-json --verbose 의 출력을 읽기 쉽게 줄여요.

    claude -p "질문" --output-format stream-json --verbose | uv run python lab/show_run.py
"""

import json
import sys

requests = []  # 모델을 부를 때마다 보낸 입력 토큰. --include-partial-messages를 붙이면 채워져요.


def input_tokens(usage: dict) -> int:
    names = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
    return sum(usage.get(name) or 0 for name in names)


for line in sys.stdin:
    try:
        event = json.loads(line)
    except json.JSONDecodeError:
        continue  # JSON이 아닌 줄(경고 등)은 건너뛰어요.
    if event.get("type") == "system" and event.get("subtype") == "init":
        print(f"[시작] 쓸 수 있는 도구 {len(event['tools'])}개")
    elif event.get("subtype") == "hook_response":
        note = event["stderr"].strip().split("\n")[-1]
        print(f"[훅] {event['hook_name']}, 종료 코드 {event['exit_code']} {note}".rstrip())
    elif event.get("type") == "assistant":
        for block in event["message"]["content"]:
            if block["type"] == "tool_use":
                args = json.dumps(block["input"], ensure_ascii=False)
                print(f"[도구] {block['name']} {args[:160]}")
    elif event.get("type") == "user":
        for block in event["message"]["content"]:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                content = block["content"]
                if isinstance(content, list):
                    content = " ".join(part.get("text", "") for part in content)
                print("[결과]", str(content).strip().replace("\n", " / ")[:120])
    elif event.get("type") == "stream_event":
        part = event["event"]
        if part["type"] == "message_delta" and not event.get("parent_tool_use_id"):
            requests.append(input_tokens(part["usage"]))
    elif event.get("type") == "result":
        print("[답]", event["result"].strip())
        print(f"[기록] 주고받기 {event['num_turns']}번, 입력 합계 {input_tokens(event['usage']):,}토큰")
        if requests:
            print(f"[요청] 모델 호출 {len(requests)}번, 부를 때마다 입력 {' / '.join(f'{n:,}' for n in requests)}토큰")
