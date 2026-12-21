import asyncio

from claude_agent_sdk import ClaudeAgentOptions, HookMatcher, query

from show import show


async def block_rm(input_data: dict, tool_use_id: str | None, context) -> dict:
    """167강의 block_rm.py를 파이썬 함수로 옮긴 훅이에요."""
    command = input_data["tool_input"].get("command", "")
    if "rm -rf" in command:
        print(f"  (훅이 막음: {command})")
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "rm -rf는 쓰지 않아요. 지울 파일을 하나씩 사람에게 확인받아요.",
            }
        }
    return {}


options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    system_prompt={"type": "preset", "preset": "claude_code"},
    cwd="../project",
    tools=["Bash"],
    allowed_tools=["Bash(rm *)"],
    hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[block_rm])]},
)


async def main() -> None:
    async for message in query(prompt="build 폴더를 rm -rf build 명령으로 지워 주세요.", options=options):
        show(message)


asyncio.run(main())
