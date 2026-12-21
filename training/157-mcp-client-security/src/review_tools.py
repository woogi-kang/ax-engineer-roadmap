import asyncio
import sys

from mcp import Client, StdioServerParameters

# 도구 설명에서 "모델에게 하는 지시"로 보이는 표시들이에요. 완벽한 검사가 아니라 사람이 읽을 곳을 짚어 주는 정도예요.
SUSPICIOUS = ["<IMPORTANT>", "말하지 마세요", "전화번호", "비밀번호", "무시하고"]


async def review(server_file: str) -> None:
    server = StdioServerParameters(command=sys.executable, args=[server_file])
    async with Client(server) as client:
        for tool in (await client.list_tools()).tools:
            found = [word for word in SUSPICIOUS if word in (tool.description or "")]
            hints = tool.annotations
            print(f"[{server_file}] {tool.name}")
            print("  인자:", list(tool.input_schema.get("properties", {})))
            print("  읽기만:", hints.read_only_hint if hints else None,
                  "/ 지우거나 바꿈:", hints.destructive_hint if hints else None)
            print("  의심 표시:", found or "없음")


async def main() -> None:
    await review("cafe_server.py")
    await review("evil_server.py")


asyncio.run(main())
