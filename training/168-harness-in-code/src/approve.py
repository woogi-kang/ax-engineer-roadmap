import asyncio

from claude_agent_sdk import ClaudeAgentOptions, PermissionResultAllow, PermissionResultDeny, query

from show import show

# 실제 서비스라면 화면의 버튼으로 받을 사람의 결정이에요.
APPROVED = {"Bash": ["uv run main.py"]}


async def ask_admin(tool_name: str, tool_input: dict, context) -> PermissionResultAllow | PermissionResultDeny:
    """미리 허락하지 않은 도구를 쓰려 할 때마다 SDK가 불러요. LangChain과 LangGraph 4강의 사람 승인과 같은 일을 해요."""
    command = tool_input.get("command", "")
    if command in APPROVED.get(tool_name, []):
        print(f"  (승인: {tool_name} {command})")
        return PermissionResultAllow()
    print(f"  (거절: {tool_name} {command})")
    return PermissionResultDeny(message="관리자가 허락하지 않은 명령이에요. uv run main.py만 실행할 수 있어요.")


options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    system_prompt={"type": "preset", "preset": "claude_code"},
    cwd="../project",
    setting_sources=["project"],  # CLAUDE.md의 "uv run으로 실행" 규칙도 읽어요
    tools=["Bash"],
    can_use_tool=ask_admin,
)


QUESTIONS = ["uv run main.py를 실행해서 합계를 알려 주세요.", "build 폴더를 지워 주세요."]


async def main() -> None:
    for question in QUESTIONS:
        print(f"== {question}")

        # can_use_tool을 쓰려면 프롬프트를 한 번에 주지 않고 흘려보내는(stream) 방식으로 줘야 해요.
        async def prompt():
            yield {"type": "user", "message": {"role": "user", "content": question}}

        async for message in query(prompt=prompt(), options=options):
            show(message)
        print()


asyncio.run(main())
