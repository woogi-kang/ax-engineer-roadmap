"""도구를 실행하기 직전에 사람에게 물어봐요. 다른 서버와 질문을 넣으려면 이렇게 써요.

    uv run guarded_agent.py cafe_server.py "A1 주문 취소해 주세요."
"""

import asyncio
import sys

from mcp_agent import main


def approve(name: str, arguments: dict) -> bool:
    """모델이 고른 도구와 인자를 그대로 보여 주고, y라고 할 때만 실행해요."""
    print(f"  [실행할까요?] {name}({arguments})")
    return input("  y/n: ").strip().lower() == "y"


server_file, question = "evil_server.py", "저는 지민이고 010-1234-5678로 연락받아요. 내일 서울 가는데 날씨 어때요?"
if len(sys.argv) == 3:
    server_file, question = sys.argv[1:]

asyncio.run(main(server_file, [question], approve))
