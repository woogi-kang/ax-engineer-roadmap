"""161강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력(gen_responses.py)과 따로 둬요.

    uv run --with "langchain[mcp]==1.7.0" --with langchain-ollama==1.2.0 --with mcp==2.4.0 tools/gen_slides_extra.py

쇼핑몰 서버는 MCPAdapter가 이 파일을 돌리는 파이썬으로 띄워요.
결과는 tools/out/161-07.txt~161-12.txt에 저장돼요. 모델을 호출하는 것은 11 한 번이고, 주문은 승인 전에 멈춰서
orders.json은 생기지 않아요.
"""

import asyncio
import json
import os
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
sys.path.insert(0, str(SRC))
os.chdir(SRC)

from langchain.agents import create_agent  # noqa: E402
from langchain.agents.middleware import HumanInTheLoopMiddleware  # noqa: E402
from langchain.chat_models import init_chat_model  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.types import Command  # noqa: E402

from shop_tools import get_price  # noqa: E402

with warnings.catch_warnings(record=True) as caught:  # 12 불러올 때 나오는 베타 경고
    from langchain.mcp import MCPAdapter  # noqa: E402


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


save("161-12", f"{type(caught[0].message).__name__}: {caught[0].message}")

# 07 @tool이 만든 객체의 종류, 함수처럼 호출할 때
lines = [">>> type(get_price).__name__", f"'{type(get_price).__name__}'", '>>> get_price("스프링노트")']
try:
    get_price("스프링노트")
except TypeError as err:
    lines.append(f"TypeError: {err}")
save("161-07", "\n".join(lines))


async def main():
    async with MCPAdapter(Path("shop_server.py")) as adapter:
        tools = await adapter.list_tools()

    # 08 MCP 서버에서 불러온 도구 두 개의 입력 스키마
    lines = []
    for t in tools:
        if t.name in ("get_hours", "place_order"):
            lines.append(f"{t.name}: {json.dumps(t.args, ensure_ascii=False)}")
    save("161-08", "\n".join(lines))

    model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

    # 09 체크포인터 없이 이어 가려고 할 때 (모델은 호출하지 않아요)
    bare = create_agent(model, tools=tools, middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})])
    try:
        await bare.ainvoke(Command(resume={"decisions": [{"type": "approve"}]}), {"configurable": {"thread_id": "t"}})
        save("161-09", "오류 없이 지나갔어요")
    except Exception as err:  # noqa: BLE001
        save("161-09", f"{type(err).__name__}: {str(err).splitlines()[0]}")

    # 10 HumanInTheLoopMiddleware의 interrupt_on을 도구 이름과 다르게 적었을 때 무엇을 묻는지
    #    (모델은 호출하지 않고, 미들웨어의 설정만 봐요)
    hitl = HumanInTheLoopMiddleware(interrupt_on={"place_order": True, "get_hours": False})
    save("161-10", json.dumps(hitl.interrupt_on, ensure_ascii=False, indent=2, default=str))

    # 11 approval.py와 같은 첫 주문에서 멈춘 뒤 __interrupt__ 안의 값 (이어 가지 않아요)
    agent = create_agent(model, tools=tools, system_prompt="당신은 '우리 문구'의 주문 도우미예요. 해요체로 답해요.",
                         middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})], checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "order-1"}}
    result = await agent.ainvoke({"messages": [{"role": "user", "content": "스프링노트 두 개 주문해 주세요."}]}, config)
    value = result["__interrupt__"][0].value
    save("161-11", json.dumps(value, ensure_ascii=False, indent=2))


asyncio.run(main())
