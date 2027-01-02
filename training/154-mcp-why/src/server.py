from mcp.server.mcpserver import MCPServer

mcp = MCPServer("shop")

PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}


@mcp.tool()
def get_price(product: str) -> str:
    """상품 이름을 받아 가격을 알려 줘요."""
    if product not in PRICES:
        return f"'{product}'은(는) 상품 목록에 없어요."
    return f"{product}은(는) {PRICES[product]}원이에요."


if __name__ == "__main__":
    mcp.run()  # 아무것도 안 적으면 stdio: 표준 입력으로 받고 표준 출력으로 답해요.
