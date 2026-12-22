import asyncio

from claude_agent_sdk import ClaudeAgentOptions, query

from show import show

# 166강 0절의 환경 변수 셋(ANTHROPIC_BASE_URL 등)을 켜 둔 터미널에서 실행해요.
SYSTEM_PROMPTS = {
    "SDK 기본": None,  # 거의 비어 있는 시스템 프롬프트
    "Claude Code와 같게": {"type": "preset", "preset": "claude_code"},
}


async def main() -> None:
    for name, system_prompt in SYSTEM_PROMPTS.items():
        options = ClaudeAgentOptions(
            model="qwen3-4b-32k",
            system_prompt=system_prompt,
            cwd="../project",                  # 에이전트가 일할 폴더
            setting_sources=["project"],       # CLAUDE.md(위 폴더까지)와 .claude/ 설정을 읽어요
            tools=["Read", "Bash"],            # 기본 도구 중 이 둘만
            allowed_tools=["Bash(uv run main.py)"],  # 묻지 않고 실행할 명령
        )
        print(f"== 시스템 프롬프트: {name}")
        async for message in query(prompt="main.py를 실행하고, 출력된 합계를 알려 주세요.", options=options):
            show(message)
        print()


asyncio.run(main())
