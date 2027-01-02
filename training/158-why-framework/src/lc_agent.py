from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from shop_tools import get_hours, get_price

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
agent = create_agent(model, tools=[get_price, get_hours])

result = agent.invoke({"messages": [{"role": "user", "content": "토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요."}]})
for message in result["messages"]:
    print(f"[{message.type}]", message.content or message.tool_calls)
