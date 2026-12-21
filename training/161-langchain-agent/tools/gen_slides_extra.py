"""161강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-mcp-adapters==0.3.2 tools/gen_slides_extra.py

카페 서버는 mcp 2.4.0이 설치된 파이썬으로 띄워요. 기본은 uv run --quiet --with mcp==2.4.0 이고,
MCP_PYTHON 환경 변수에 mcp 2.4.0 가상 환경의 파이썬을 주면 그걸로 띄워요(작업 컴퓨터는 이 방법을 썼어요).
결과는 tools/out/161-07.txt~161-12.txt에 저장돼요. 모델을 부르는 것은 11 한 번이고, 주문은 승인 전에 멈춰서
orders.json은 생기지 않아요.
"""

import asyncio
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
sys.path.insert(0, str(SRC))
os.chdir(SRC)

from langchain.agents import create_agent  # noqa: E402
from langchain.agents.middleware import HumanInTheLoopMiddleware  # noqa: E402
from langchain.chat_models import init_chat_model  # noqa: E402
from langchain_mcp_adapters.client import MultiServerMCPClient  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.types import Command  # noqa: E402

from cafe_tools import get_price  # noqa: E402

MCP_PYTHON = os.environ.get("MCP_PYTHON")
SERVER = ({"transport": "stdio", "command": MCP_PYTHON, "args": ["cafe_server.py"]} if MCP_PYTHON else
          {"transport": "stdio", "command": "uv", "args": ["run", "--quiet", "--with", "mcp==2.4.0", "cafe_server.py"]})
SERVER["env"] = dict(os.environ)  # 작업 컴퓨터의 프록시 설정을 서버에도 넘겨요(수강생 컴퓨터에서는 필요 없어요).
SERVERS = {"cafe": SERVER}


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


# 12 어댑터와 mcp 2.4.0을 한 프로젝트에 같이 설치하려 할 때 (uv pip compile로 풀이만 해 봐요)
import subprocess  # noqa: E402
import tempfile  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "req.in").write_text("langchain-mcp-adapters==0.3.2\nmcp==2.4.0\n", encoding="utf-8")
    done = subprocess.run(["uv", "pip", "compile", "req.in"], capture_output=True, text=True, cwd=tmp, timeout=120,
                          stdin=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if k != "UV_NATIVE_TLS"})
save("161-12", "\n".join(l.rstrip() for l in done.stderr.strip().splitlines() if not l.startswith("warning:")))

# 07 @tool이 만든 객체의 종류, 함수처럼 부를 때
lines = [">>> type(get_price).__name__", f"'{type(get_price).__name__}'", '>>> get_price("라떼")']
try:
    get_price("라떼")
except TypeError as err:
    lines.append(f"TypeError: {err}")
save("161-07", "\n".join(lines))


async def main():
    tools = await MultiServerMCPClient(SERVERS).get_tools()

    # 08 MCP 서버에서 불러온 도구 두 개의 입력 스키마
    lines = []
    for t in tools:
        if t.name in ("get_hours", "place_order"):
            lines.append(f"{t.name}: {json.dumps(t.args, ensure_ascii=False)}")
    save("161-08", "\n".join(lines))

    model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

    # 09 체크포인터 없이 이어 가려고 할 때 (모델은 부르지 않아요)
    bare = create_agent(model, tools=tools, middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})])
    try:
        await bare.ainvoke(Command(resume={"decisions": [{"type": "approve"}]}), {"configurable": {"thread_id": "t"}})
        save("161-09", "오류 없이 지나갔어요")
    except Exception as err:  # noqa: BLE001
        save("161-09", f"{type(err).__name__}: {str(err).splitlines()[0]}")

    # 10 HumanInTheLoopMiddleware의 interrupt_on을 도구 이름과 다르게 적었을 때 무엇을 묻는지
    #    (모델은 부르지 않고, 미들웨어가 들고 있는 설정만 봐요)
    hitl = HumanInTheLoopMiddleware(interrupt_on={"place_order": True, "get_hours": False})
    save("161-10", json.dumps(hitl.interrupt_on, ensure_ascii=False, indent=2, default=str))

    # 11 approval.py와 같은 첫 주문에서 멈춘 뒤 __interrupt__ 안의 값 (이어 가지 않아요)
    agent = create_agent(model, tools=tools, system_prompt="당신은 '우리 카페'의 주문 도우미예요. 해요체로 답해요.",
                         middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})], checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "order-1"}}
    result = await agent.ainvoke({"messages": [{"role": "user", "content": "라떼 두 잔 주문해 주세요."}]}, config)
    value = result["__interrupt__"][0].value
    save("161-11", json.dumps(value, ensure_ascii=False, indent=2))


asyncio.run(main())
