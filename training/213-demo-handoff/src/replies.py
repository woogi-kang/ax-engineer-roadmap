from decide import NO_DELIVERY
from extract import Order

NOTICE = {
    "소재 알레르기": "담당자가 직접 전화해요. 들어간 소재를 확인하기 전에 답하지 않아요.",
    "변경·취소·불만": "담당자가 앞 주문을 찾아 직접 답해요.",
    "스탬프 이틀 전 지남": "담당자가 직접 답해요. 스탬프는 찾는 날 이틀 전까지만 받아요.",
}


def lines(order: Order) -> str:
    return ", ".join(f"{item.product} {item.qty}개" for item in order.items)


def draft(order: Order, kind: str, why: str) -> str:
    """답장 초안이에요. 사람이 답할 글이면 초안 대신 할 일을 적어요."""
    if kind == "접수":
        return f"주문 확인했어요. {order.day} {order.time}, {lines(order)}, {order.way} 맞으실까요?"
    if why == NO_DELIVERY:
        return "3월 16일부터는 퀵을 보내지 않아요. 수령 창구로 찾으러 오실 수 있을까요?"
    if kind == "되묻기":
        return f"주문 고마워요. 빠진 것이 있어요. {why}도 알려 주세요."
    return NOTICE.get(why, f"관리자께 먼저 여쭤봐요. 합쳐서 {why}예요.")


def maker_line(order: Order) -> str:
    """제작 담당에게 줄 한 줄이에요. 수첩 사진 대신 이 글을 보내요."""
    return f"{order.day} | {order.time} | {lines(order)} | {order.way}"
