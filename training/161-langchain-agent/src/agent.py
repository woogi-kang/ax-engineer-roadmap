from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from cafe_tools import get_hours, get_price

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
agent = create_agent(
    model,
    tools=[get_price, get_hours],
    system_prompt="당신은 '우리 카페'의 안내 도우미예요. 도구로 확인한 내용만 해요체로 답해요.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "라떼랑 레몬 에이드 하나씩이면 얼마예요?"}]})
for message in result["messages"]:
    print(f"[{message.type}]", message.content or message.tool_calls)
