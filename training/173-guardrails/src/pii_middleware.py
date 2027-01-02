from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware
from langchain.chat_models import init_chat_model
from langchain.tools import tool

from guard import EMAIL_PATTERN, PHONE_PATTERN
from orders import ORDERS


@tool
def get_order(order_id: str) -> str:
    """주문 번호로 주문 내용과 상태를 알려 줘요."""
    order = ORDERS.get(order_id)
    if order is None:
        return "그런 주문이 없어요."
    return f"{order_id}: {order['items']}, {order['status']}, 연락처 {order['phone']}"


model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
question = "O-12 주문 상태 알려 주세요. 주문 내역은 minji@example.com으로 보내 주세요."


def run(title: str, email_guard: PIIMiddleware) -> None:
    agent = create_agent(
        model=model,
        tools=[get_order],
        system_prompt="쇼핑몰 주문 도우미예요. 도구로 확인한 내용만 짧게 답해요.",
        middleware=[
            email_guard,
            PIIMiddleware("phone", detector=PHONE_PATTERN, strategy="mask", apply_to_tool_results=True),
        ],
    )
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    print(f"== {title}")
    for message in result["messages"]:
        print(f"[{message.type}] {message.content or message.tool_calls[0]['name']}")
    print()


run("기본 이메일 찾기", PIIMiddleware("email", strategy="redact"))
run("내가 쓴 이메일 찾기", PIIMiddleware("email", detector=EMAIL_PATTERN, strategy="redact"))
