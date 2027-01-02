import json
from pathlib import Path
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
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


if __name__ == "__main__":
    mcp.run()
