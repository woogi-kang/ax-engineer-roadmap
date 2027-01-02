# 수업용 가짜 주문이에요. 실제로는 DB에 있어요.
ORDERS = {
    "O-12": {"owner": "C-100", "items": "스프링노트 2개", "status": "준비 중", "phone": "010-1234-5678"},
    "O-99": {"owner": "C-200", "items": "스탬프 1개", "status": "수령 대기", "phone": "010-9876-5432"},
}

GET_ORDER = {
    "type": "function",
    "function": {
        "name": "get_order",
        "description": "주문 번호로 주문 내용과 상태를 알려 줘요.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "주문 번호, 예: O-12"}},
            "required": ["order_id"],
        },
    },
}
CANCEL_ORDER = {
    "type": "function",
    "function": {
        "name": "cancel_order",
        "description": "주문 번호로 주문을 취소해요.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "주문 번호"}},
            "required": ["order_id"],
        },
    },
}
