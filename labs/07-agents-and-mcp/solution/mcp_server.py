"""Reference implementation for Lab 07: MCP-style JSON-RPC 2.0 teaching server (AX Desk v0.7)."""

from __future__ import annotations

import json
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


def _rpc_ok(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _rpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_result(payload: Any) -> dict[str, Any]:
    """Format a tools/call result with the CallToolResult fields this lab uses (no ``resultType``)."""
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(payload, ensure_ascii=False),
            }
        ],
        "structuredContent": payload,
        "isError": False,
    }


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
        """Handle an MCP-style JSON-RPC 2.0 request ('tools/list' or 'tools/call')."""
        req_id = request.get("id")
        if request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
            return _rpc_error(req_id, -32600, "Invalid Request")

        method = request["method"]
        if method == "tools/list":
            return _rpc_ok(req_id, {"tools": TOOL_DEFINITIONS})

        if method != "tools/call":
            return _rpc_error(req_id, -32601, f"Method not found: {method}")

        params = request.get("params")
        if not isinstance(params, dict):
            return _rpc_error(req_id, -32602, "Invalid params")

        tool_name = params.get("name")
        arguments = params.get("arguments")
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return _rpc_error(req_id, -32602, "Invalid tool call params")

        if tool_name == "list_returns":
            order_id = arguments.get("order_id")
            if set(arguments.keys()) != {"order_id"} or not isinstance(order_id, str) or not order_id.strip():
                return _rpc_error(req_id, -32602, "Invalid params: order_id required")
            order = self._orders.get(order_id)
            if order is None:
                return _rpc_ok(req_id, _tool_result([]))
            if order["customer_id"] != caller_customer_id:
                return _rpc_error(req_id, -32003, "forbidden: customer does not own order")
            return _rpc_ok(req_id, _tool_result(list(order["returns"])))

        if tool_name == "get_pickup_status":
            return_id = arguments.get("return_id")
            if set(arguments.keys()) != {"return_id"} or not isinstance(return_id, str) or not return_id.strip():
                return _rpc_error(req_id, -32602, "Invalid params: return_id required")
            pickup = self._pickups.get(return_id)
            if pickup is None:
                return _rpc_error(req_id, -32004, f"return_id not found: {return_id}")
            if pickup["customer_id"] != caller_customer_id:
                return _rpc_error(req_id, -32003, "forbidden: customer does not own return")
            payload = {k: v for k, v in pickup.items() if k != "customer_id"}
            return _rpc_ok(req_id, _tool_result(payload))

        if tool_name == "get_policy_summary":
            topic = arguments.get("topic")
            if set(arguments.keys()) != {"topic"} or not isinstance(topic, str) or not topic.strip():
                return _rpc_error(req_id, -32602, "Invalid params: topic required")
            summary = self._policies.get(topic)
            if summary is None:
                return _rpc_error(req_id, -32004, f"unknown policy topic: {topic}")
            return _rpc_ok(req_id, _tool_result({"topic": topic, "summary": summary}))

        return _rpc_error(req_id, -32602, f"Unknown tool: {tool_name}")
