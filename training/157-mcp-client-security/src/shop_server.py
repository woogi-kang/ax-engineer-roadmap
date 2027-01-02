import json
import sys
from pathlib import Path
from typing import Annotated, Literal

from mcp.server.mcpserver import AcceptedElicitation, Elicit, ElicitationResult, MCPServer, Resolve
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

mcp = MCPServer("shop", instructions="'우리 문구'의 상품 가격, 수령 창구 운영 시간, 주문을 다루는 서버예요.")

PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}
HOURS = {"평일": "오전 8시부터 오후 9시까지", "주말": "오전 10시부터 오후 8시까지"}
ORDERS_FILE = Path(__file__).resolve().parent / "orders.json"

Product = Literal["형광펜", "스프링노트", "볼펜"]


class Order(BaseModel):
    order_id: str
    product: str
    qty: int
    total: int


def load_orders() -> dict:
    if not ORDERS_FILE.exists():
        return {}
    return json.loads(ORDERS_FILE.read_text(encoding="utf-8"))


def save_orders(orders: dict) -> None:
    ORDERS_FILE.write_text(json.dumps(orders, ensure_ascii=False, indent=2), encoding="utf-8")


def next_order_id(orders: dict) -> str:
    """남은 주문에서 가장 큰 번호에 1을 더해요. 주문이 없으면 A1이에요."""
    numbers = [int(order_id[1:]) for order_id in orders]  # "A12"에서 12만 꺼내요.
    return f"A{max(numbers, default=0) + 1}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_price(product: str) -> str:
    """상품 이름을 받아 가격을 알려 줘요. 상품은 형광펜, 스프링노트, 볼펜이에요."""
    if product not in PRICES:
        raise ToolError(f"'{product}'은(는) 상품 목록에 없어요.")
    return f"{product}은(는) {PRICES[product]}원이에요."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_hours(day: Literal["평일", "주말"]) -> str:
    """평일 또는 주말의 수령 창구 운영 시간을 알려 줘요."""
    return HOURS[day]


@mcp.tool()
def place_order(product: Product, qty: Annotated[int, Field(ge=1, le=20, description="개수")]) -> Order:
    """주문을 하나 받아 저장하고, 주문 번호와 합계를 알려 줘요."""
    orders = load_orders()
    order = Order(order_id=next_order_id(orders), product=product, qty=qty, total=PRICES[product] * qty)
    orders[order.order_id] = order.model_dump()
    save_orders(orders)
    return order


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def find_order(order_id: str) -> Order:
    """주문 번호(예: A1)로 주문을 찾아요."""
    orders = load_orders()
    if order_id not in orders:
        raise ToolError(f"{order_id} 주문이 없어요.")
    return Order(**orders[order_id])


class Confirm(BaseModel):
    ok: bool = Field(description="정말 취소하면 true")


def ask_cancel(order_id: str) -> Elicit[Confirm]:
    """도구를 실행하기 전에 사람에게 물어볼 질문을 만들어요."""
    orders = load_orders()
    if order_id not in orders:
        raise ToolError(f"{order_id} 주문이 없어요.")
    order = orders[order_id]
    return Elicit(f"{order_id} 주문({order['product']} {order['qty']}개)을 정말 취소할까요?", Confirm)


@mcp.tool(annotations=ToolAnnotations(destructive_hint=True))
def cancel_order(order_id: str, answer: Annotated[ElicitationResult[Confirm], Resolve(ask_cancel)]) -> str:
    """주문 번호(예: A1)로 주문을 취소해요. 취소 전에 사람에게 한 번 더 물어요."""
    if not (isinstance(answer, AcceptedElicitation) and answer.data.ok):
        return f"{order_id} 주문을 취소하지 않았어요."
    orders = load_orders()
    del orders[order_id]
    save_orders(orders)
    return f"{order_id} 주문을 취소했어요."


@mcp.resource("products://today", mime_type="application/json")
def today_products() -> str:
    """오늘 파는 상품과 가격이에요."""
    return json.dumps(PRICES, ensure_ascii=False)


@mcp.resource("orders://{order_id}", mime_type="application/json")
def order_detail(order_id: str) -> str:
    """주문 하나의 내용이에요."""
    orders = load_orders()
    if order_id not in orders:
        raise ResourceNotFoundError(f"{order_id} 주문이 없어요.")
    return json.dumps(orders[order_id], ensure_ascii=False)


@mcp.prompt()
def review_reply(review: str, tone: str = "친절하게") -> str:
    """고객 리뷰에 관리자 답글을 쓰는 요청문이에요."""
    return f"""[역할]
당신은 '우리 문구' 관리자예요.

[지시]
아래 고객 리뷰에 {tone} 두 문장으로 답글을 써요. 상품 가격은 products://today 자료만 보고 말해요.

[자료]
<review>
{review}
</review>"""


if __name__ == "__main__":
    if "--http" in sys.argv:
        # 이 컴퓨터(127.0.0.1)에서 http://127.0.0.1:8000/mcp 로 열어요. --port 8001처럼 포트를 바꿀 수 있어요.
        port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8000
        mcp.run("streamable-http", host="127.0.0.1", port=port)
    else:
        mcp.run()
