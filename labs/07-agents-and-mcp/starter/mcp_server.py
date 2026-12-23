"""Starter skeleton for Lab 07: MCP-style JSON-RPC 2.0 teaching server (AX Desk v0.7).

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 07-agents-and-mcp/tests
"""

from __future__ import annotations

from typing import Any

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "list_returns",
        "description": "List return requests associated with a customer order (read-only).",
        "inputSchema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_pickup_status",
        "description": "Retrieve courier pickup schedule for a return request (read-only).",
        "inputSchema": {
            "type": "object",
            "properties": {"return_id": {"type": "string"}},
            "required": ["return_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_policy_summary",
        "description": "Retrieve a read-only AX Desk policy summary by topic.",
        "inputSchema": {
            "type": "object",
            "properties": {"topic": {"type": "string"}},
            "required": ["topic"],
            "additionalProperties": False,
        },
    },
]


class MCPServer:
    """In-memory teaching server: JSON-RPC 2.0 with the shape of MCP tools/list and tools/call.

    Not a conforming MCP server. See "MCP 명세(2026-07-28판)와 다른 점" in this lab's README.
    """

    def __init__(self) -> None:
        self._orders: dict[str, dict[str, Any]] = {
            "O-17": {
                "customer_id": "C-100",
                "returns": [
                    {"return_id": "A", "order_id": "O-17", "item": "검정 셔츠", "status": "수거 대기"},
                    {"return_id": "B", "order_id": "O-17", "item": "검정 셔츠", "status": "수거 대기"},
                ],
            },
            "O-22": {
                "customer_id": "C-100",
                "returns": [
                    {"return_id": "C", "order_id": "O-22", "item": "네이비 니트", "status": "수거 예정"},
                ],
            },
            "O-99": {
                "customer_id": "C-200",
                "returns": [
                    {"return_id": "Z", "order_id": "O-99", "item": "울 코트", "status": "수거 완료"},
                ],
            },
        }
        self._pickups: dict[str, dict[str, Any]] = {
            "A": {
                "customer_id": "C-100",
                "return_id": "A",
                "order_id": "O-17",
                "carrier": "한진택배",
                "scheduled_date": "2026-07-03",
                "window": "오전 9시~12시",
            },
            "B": {
                "customer_id": "C-100",
                "return_id": "B",
                "order_id": "O-17",
                "carrier": "한진택배",
                "scheduled_date": "2026-07-03",
                "window": "오후 2시~5시",
            },
            "C": {
                "customer_id": "C-100",
                "return_id": "C",
                "order_id": "O-22",
                "carrier": "CJ대한통운",
                "scheduled_date": "2026-07-04",
                "window": "오후 1시~4시",
            },
            "Z": {
                "customer_id": "C-200",
                "return_id": "Z",
                "order_id": "O-99",
                "carrier": "로젠택배",
                "scheduled_date": "2026-07-02",
                "window": "수거 완료",
            },
        }
        self._policies: dict[str, str] = {
            "return_window": "단순 변심 반품은 상품 수령일로부터 7일 이내에 접수할 수 있습니다.",
            "packaging": "상품 택을 유지한 상태로 원래 포장 또는 안전 박스에 담아 주세요.",
            "shipping_fee": "단순 변심 반품 시 편도 배송비 3,000원이 환불 금액에서 차감됩니다.",
        }

    def handle_request(
        self,
        request: dict[str, Any],
        *,
        caller_customer_id: str,
    ) -> dict[str, Any]:
        """Handle an MCP-style JSON-RPC 2.0 request ('tools/list' or 'tools/call').

        TODO:
        1. Validate jsonrpc == "2.0" and extract request id & method.
        2. For method == "tools/list", return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOL_DEFINITIONS}}.
        3. For method == "tools/call":
           - Extract params["name"] and params["arguments"].
           - Enforce customer ownership for list_returns(order_id) and get_pickup_status(return_id).
             Return JSON-RPC error code -32003 if caller_customer_id does not match the resource owner.
           - Unknown order_id: return an empty list. Unknown return_id or policy topic: error code -32004.
           - Return the CallToolResult fields this lab uses:
             {"jsonrpc": "2.0", "id": req_id, "result": {
                 "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
                 "structuredContent": payload,
                 "isError": False,
             }}.
           - Return error code -32602 for unknown tools or invalid arguments.
        4. For unknown methods, return JSON-RPC error code -32601 ("Method not found").
        """
        raise NotImplementedError("Lab 07 starter TODO: implement MCPServer.handle_request()")
