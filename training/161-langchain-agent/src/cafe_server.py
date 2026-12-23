import json
from pathlib import Path
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

mcp = MCPServer("cafe", instructions="'우리 카페'의 메뉴 가격, 영업시간, 주문을 다루는 서버예요.")

PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}
HOURS = {"평일": "오전 8시부터 오후 9시까지", "주말": "오전 10시부터 오후 8시까지"}
ORDERS_FILE = Path(__file__).resolve().parent / "orders.json"

Menu = Literal["아메리카노", "라떼", "레몬 에이드"]


class Order(BaseModel):
    order_id: str
    menu: str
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
def get_price(menu: str) -> str:
    """메뉴 이름을 받아 가격을 알려 줘요. 메뉴는 아메리카노, 라떼, 레몬 에이드예요."""
    if menu not in PRICES:
        raise ToolError(f"'{menu}'은(는) 메뉴에 없어요.")
    return f"{menu}은(는) {PRICES[menu]}원이에요."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_hours(day: Literal["평일", "주말"]) -> str:
    """평일 또는 주말의 영업시간을 알려 줘요."""
    return HOURS[day]


@mcp.tool()
def place_order(menu: Menu, qty: Annotated[int, Field(ge=1, le=20, description="잔 수")]) -> Order:
    """주문을 하나 받아 저장하고, 주문 번호와 합계를 돌려줘요."""
    orders = load_orders()
    order = Order(order_id=next_order_id(orders), menu=menu, qty=qty, total=PRICES[menu] * qty)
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
