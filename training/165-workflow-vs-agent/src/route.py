from typing import Literal

from pydantic import BaseModel

from llm import ask


class Route(BaseModel):
    kind: Literal["주문", "불만", "기타"]


ROUTER = """손님 메시지를 하나로 나눠요.
- 주문: 메뉴를 사겠다는 말
- 불만: 받은 음식이나 서비스가 나빴다는 말
- 기타: 그 밖의 질문(영업시간, 반려동물, 주차 등)"""

HANDLERS = {
    "주문": "당신은 주문 담당이에요. 메뉴와 잔 수를 다시 확인하는 해요체 한 문장으로 답해요.",
    "불만": "당신은 사장님이에요. 사과하고 담당자가 연락한다고 해요체 한 문장으로 답해요. 예: 불편을 드려 죄송해요, 담당자가 곧 연락드릴게요.",
    "기타": "당신은 안내 담당이에요. 매장 전화번호로 문의해 달라고 해요체 한 문장으로 답해요.",
}

for message in ["라떼 두 잔 포장 주문할게요.", "어제 받은 케이크가 부서져 있었어요.", "강아지 데리고 가도 돼요?"]:
    route = Route.model_validate_json(ask(ROUTER, message, schema=Route))
    reply = ask(HANDLERS[route.kind], message)
    print(f"[{route.kind}] {message}")
    print("  →", reply)
