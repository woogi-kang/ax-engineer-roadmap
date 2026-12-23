from mcp.server.mcpserver import MCPServer

mcp = MCPServer("cafe")

PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}


@mcp.tool()
def get_price(menu: str) -> str:
    """메뉴 이름을 받아 가격을 알려 줘요."""
    if menu not in PRICES:
        return f"'{menu}'은(는) 메뉴에 없어요."
    return f"{menu}은(는) {PRICES[menu]}원이에요."


if __name__ == "__main__":
    mcp.run()  # 아무것도 안 적으면 stdio: 표준 입력으로 받고 표준 출력으로 답해요.
