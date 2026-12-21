from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain.chat_models import init_chat_model

from cafe_tools import get_price

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
QUESTION = "아메리카노, 라떼, 레몬 에이드 가격을 모두 알려 주세요."

for behavior in ["end", "continue"]:
    agent = create_agent(
        model,
        tools=[get_price],
        system_prompt="당신은 '우리 카페'의 안내 도우미예요. 가격은 반드시 get_price로 한 메뉴씩 확인해요.",
        middleware=[
            ToolCallLimitMiddleware(run_limit=2, exit_behavior=behavior),  # 도구는 한 번에 두 번까지
            ModelCallLimitMiddleware(run_limit=5),  # 모델은 다섯 번까지
        ],
    )
    print(f"== exit_behavior={behavior} ==")
    result = agent.invoke({"messages": [{"role": "user", "content": QUESTION}]})
    for message in result["messages"][2:]:  # 질문과 도구 요청 줄은 건너뛰어요.
        print(f"[{message.type}]", message.content)
    print()
