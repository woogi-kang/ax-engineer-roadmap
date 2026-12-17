"""Automated verification tests for Lab 07 (AX Desk v0.7 Agents & MCP)."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

LAB_DIR = Path(__file__).resolve().parents[1]


def _load_target_modules() -> tuple[ModuleType, ModuleType]:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")

    loaded: list[ModuleType] = []
    for mod_name in ("mcp_server", "agent_loop"):
        module_path = LAB_DIR / target / f"{mod_name}.py"
        spec = importlib.util.spec_from_file_location(f"lab07_{target}_{mod_name}", module_path)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        loaded.append(mod)
    return loaded[0], loaded[1]


mcp_mod, agent_mod = _load_target_modules()


def test_mcp_tools_list_exposes_only_read_only_tools() -> None:
    server = mcp_mod.MCPServer()
    resp = server.handle_request(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
        caller_customer_id="C-100",
    )
    assert "result" in resp
    tool_names = {t["name"] for t in resp["result"]["tools"]}
    assert tool_names == {"list_returns", "get_pickup_status", "get_policy_summary"}
    assert "cancel_return" not in tool_names


def test_mcp_enforces_customer_ownership_on_order_and_return() -> None:
    server = mcp_mod.MCPServer()
    order_resp = server.handle_request(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "list_returns", "arguments": {"order_id": "O-99"}},
        },
        caller_customer_id="C-100",
    )
    assert "error" in order_resp
    assert order_resp["error"]["code"] == -32003

    pickup_resp = server.handle_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "get_pickup_status", "arguments": {"return_id": "Z"}},
        },
        caller_customer_id="C-100",
    )
    assert "error" in pickup_resp
    assert pickup_resp["error"]["code"] == -32003


def test_agent_completes_two_step_read_only_pickup_lookup() -> None:
    controller = agent_mod.AgentController(mcp_mod.MCPServer())

    def planner(_msg: str, log: list):
        if not log:
            return agent_mod.ToolCallRequest("list_returns", {"order_id": "O-22"})
        if len(log) == 1:
            return_id = log[0].result[0]["return_id"]
            return agent_mod.ToolCallRequest("get_pickup_status", {"return_id": return_id})
        pickup = log[1].result
        return {"action": "answer", "message": f"{pickup['carrier']} {pickup['scheduled_date']}"}

    res = controller.run(customer_id="C-100", user_message="O-22 수거 일정", planner_fn=planner, max_steps=2)
    assert res.status == "answered"
    assert res.handoff is None
    assert res.steps_used == 2
    assert "CJ대한통운" in res.final_message


def test_agent_blocks_write_tool_outside_allowlist() -> None:
    controller = agent_mod.AgentController(mcp_mod.MCPServer())

    def write_planner(_msg: str, _log: list):
        return agent_mod.ToolCallRequest("cancel_return", {"return_id": "A"})

    res = controller.run(customer_id="C-100", user_message="반품 A 취소", planner_fn=write_planner)
    assert res.status == "handoff"
    assert res.steps_used == 0
    assert res.handoff is not None
    assert res.handoff.stop_reason == "forbidden_tool_blocked"
    assert res.audit_log[0].status == "blocked_allowlist"


def test_agent_blocks_invalid_arguments_before_server_call() -> None:
    controller = agent_mod.AgentController(mcp_mod.MCPServer())

    def bad_args_planner(_msg: str, _log: list):
        return agent_mod.ToolCallRequest("list_returns", {"order_id": "O-17", "force_cancel": True})

    res = controller.run(customer_id="C-100", user_message="O-17 조회", planner_fn=bad_args_planner)
    assert res.status == "handoff"
    assert res.steps_used == 0
    assert res.handoff is not None
    assert res.handoff.stop_reason == "invalid_arguments"
    assert res.audit_log[0].status == "blocked_invalid_args"


def test_agent_blocks_duplicate_tool_call_loop() -> None:
    controller = agent_mod.AgentController(mcp_mod.MCPServer())

    def looping_planner(_msg: str, _log: list):
        return agent_mod.ToolCallRequest("list_returns", {"order_id": "O-17"})

    res = controller.run(customer_id="C-100", user_message="O-17 확인", planner_fn=looping_planner, max_steps=3)
    assert res.status == "handoff"
    assert res.steps_used == 1
    assert res.handoff is not None
    assert res.handoff.stop_reason == "duplicate_call_blocked"
    assert [e.status for e in res.audit_log] == ["ok", "blocked_duplicate"]


def test_agent_enforces_max_steps_and_max_cost_budgets() -> None:
    controller = agent_mod.AgentController(mcp_mod.MCPServer())

    def greedy_planner(_msg: str, log: list):
        seq = [
            agent_mod.ToolCallRequest("list_returns", {"order_id": "O-17"}),
            agent_mod.ToolCallRequest("get_pickup_status", {"return_id": "A"}),
            agent_mod.ToolCallRequest("get_pickup_status", {"return_id": "B"}),
        ]
        return seq[min(len(log), len(seq) - 1)]

    step_res = controller.run(
        customer_id="C-100",
        user_message="전부 조회",
        planner_fn=greedy_planner,
        max_steps=2,
        max_cost_usd=0.05,
        cost_per_step_usd=0.005,
    )
    assert step_res.status == "handoff"
    assert step_res.steps_used == 2
    assert step_res.handoff is not None
    assert step_res.handoff.stop_reason == "max_steps_reached"

    cost_res = controller.run(
        customer_id="C-100",
        user_message="전부 조회",
        planner_fn=greedy_planner,
        max_steps=5,
        max_cost_usd=0.006,
        cost_per_step_usd=0.005,
    )
    assert cost_res.status == "handoff"
    assert cost_res.steps_used == 1
    assert cost_res.handoff is not None
    assert cost_res.handoff.stop_reason == "max_cost_reached"


def test_agent_produces_structured_handoff_for_ambiguous_o17_black_shirts() -> None:
    controller = agent_mod.AgentController(mcp_mod.MCPServer())

    def ambiguous_planner(_msg: str, log: list):
        if not log:
            return agent_mod.ToolCallRequest("list_returns", {"order_id": "O-17"})
        returns = log[0].result
        assert len(returns) == 2
        return {
            "action": "handoff",
            "reason": "ambiguous_duplicate_returns",
            "verified_facts": [
                "주문 O-17에 검정 셔츠 반품 A와 B가 모두 수거 대기 중입니다.",
                "아직 취소한 건은 없습니다.",
            ],
            "open_questions": ["고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요."],
        }

    res = controller.run(customer_id="C-100", user_message="검정 셔츠 하나만 취소", planner_fn=ambiguous_planner)
    assert res.status == "handoff"
    assert res.steps_used == 1
    assert res.handoff is not None
    assert res.handoff.stop_reason == "ambiguous_duplicate_returns"
    assert any("O-17" in f for f in res.handoff.verified_facts)
    assert any("A와 B" in q for q in res.handoff.open_questions)


def test_mcp_tools_call_returns_spec_compliant_content_blocks_and_structured_content() -> None:
    server = mcp_mod.MCPServer()
    for req_id, tool_name, arguments in [
        (10, "list_returns", {"order_id": "O-22"}),
        (11, "get_pickup_status", {"return_id": "C"}),
        (12, "get_policy_summary", {"topic": "return_window"}),
        (13, "list_returns", {"order_id": "O-UNKNOWN"}),
    ]:
        resp = server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": req_id,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": arguments},
            },
            caller_customer_id="C-100",
        )
        assert "result" in resp
        result = resp["result"]
        assert result["isError"] is False
        assert "structuredContent" in result
        content = result["content"]
        assert isinstance(content, list) and len(content) == 1
        assert content[0]["type"] == "text"
        assert isinstance(content[0]["text"], str)
        assert json.loads(content[0]["text"]) == result["structuredContent"]
