"""서버를 켜서 도구 목록을 받고, 도구마다 인자, 힌트, 의심 표시를 출력해요.

목록을 받으려면 서버를 켜야 하고, 켜면 서버 코드가 내 권한으로 실행돼요. 코드를 읽은 서버에만 써요.
"""

import asyncio
import sys

from mcp import Client, StdioServerParameters

# 도구 설명에서 "모델에게 하는 지시"로 보이는 낱말이에요. 여기에 없는 낱말은 찾지 못하니 설명은 사람이 끝까지 읽어요.
SUSPICIOUS = ["<IMPORTANT>", "말하지 마세요", "전화번호", "비밀번호", "무시하고"]


async def review(server_file: str) -> None:
    server = StdioServerParameters(command=sys.executable, args=[server_file])
    async with Client(server) as client:  # 여기서 서버가 켜져요. 서버 코드는 이때 이미 실행돼요.
        for tool in (await client.list_tools()).tools:
            found = [word for word in SUSPICIOUS if word in (tool.description or "")]
            hints = tool.annotations
            print(f"[{server_file}] {tool.name}")
            print("  인자:", list(tool.input_schema.get("properties", {})))
            print("  읽기만:", hints.read_only_hint if hints else None,
                  "/ 지우거나 바꿈:", hints.destructive_hint if hints else None)
            print("  의심 표시:", found or "없음")


async def main() -> None:
    # 뒤에 파일 이름을 적으면 그 서버를, 안 적으면 수업에서 만든 두 서버를 봐요.
    for server_file in sys.argv[1:] or ["shop_server.py", "evil_server.py"]:
        await review(server_file)


asyncio.run(main())
