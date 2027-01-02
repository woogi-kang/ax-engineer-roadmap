from typing import Literal

from pydantic import BaseModel

from llm import ask


class Route(BaseModel):
    kind: Literal["주문", "불만", "기타"]


ROUTER = """고객 메시지를 하나로 나눠요.
- 주문: 상품을 사겠다는 말
- 불만: 받은 상품이나 서비스가 나빴다는 말
- 기타: 그 밖의 질문(운영 시간, 선물 포장, 배송 지역 등)"""

HANDLERS = {
    "주문": "당신은 주문 담당이에요. 상품과 개수를 다시 확인하는 해요체 한 문장으로 답해요.",
    "불만": "당신은 관리자예요. 사과하고 담당자가 연락한다고 해요체 한 문장으로 답해요. 예: 불편을 드려 죄송해요, 담당자가 곧 연락드릴게요.",
    "기타": "당신은 안내 담당이에요. 고객센터 전화번호로 문의해 달라고 해요체 한 문장으로 답해요.",
}

for message in ["스프링노트 두 개 택배로 주문할게요.", "어제 받은 스탬프가 부서져 있었어요.", "선물 포장도 해 주나요?"]:
    route = Route.model_validate_json(ask(ROUTER, message, schema=Route))
    reply = ask(HANDLERS[route.kind], message)
    print(f"[{route.kind}] {message}")
    print("  →", reply)
