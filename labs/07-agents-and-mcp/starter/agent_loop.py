"""Starter skeleton for Lab 07: Tool Guard & Agent Loop Controller (AX Desk v0.7).

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 07-agents-and-mcp/tests
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class ToolCallRequest:
    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class ToolCallAudit:
    step: int
    name: str
    arguments: dict[str, Any]
    status: str  # "ok" | "blocked_allowlist" | "blocked_invalid_args" | "blocked_duplicate" | "blocked_budget" | "server_error"
    result: Any
    cost_usd: float = 0.0


@dataclass(frozen=True)
class HandoffSummary:
    verified_facts: list[str]
    open_questions: list[str]
    actions_taken: list[str]
    stop_reason: str


@dataclass(frozen=True)
class AgentRunResult:
    status: str  # "answered" | "handoff"
    final_message: str
    handoff: HandoffSummary | None
    audit_log: list[ToolCallAudit] = field(default_factory=list)
    steps_used: int = 0
    total_cost_usd: float = 0.0


READ_ONLY_ALLOWLIST: frozenset[str] = frozenset(
    {"list_returns", "get_pickup_status", "get_policy_summary"}
)

TOOL_REQUIRED_ARGS: dict[str, set[str]] = {
    "list_returns": {"order_id"},
    "get_pickup_status": {"return_id"},
    "get_policy_summary": {"topic"},
}


class ToolGuard:
    """Enforces read-only allowlist, strict argument validation, and duplicate-call loop detection."""

    def __init__(self, allowlist: frozenset[str] = READ_ONLY_ALLOWLIST) -> None:
        self.allowlist = allowlist

    @staticmethod
    def canonical_key(call: ToolCallRequest) -> str:
        return f"{call.name}:{json.dumps(call.arguments, sort_keys=True, ensure_ascii=False)}"

    def validate(
        self,
        call: ToolCallRequest,
        seen_calls: set[str],
    ) -> tuple[bool, str | None]:
        """Validate a tool call before dispatching to the MCP server.

        TODO:
        1. If call.name not in self.allowlist -> return (False, "blocked_allowlist").
        2. Check arguments is a dict whose keys exactly match TOOL_REQUIRED_ARGS[call.name],
           and every value is a non-empty str -> else return (False, "blocked_invalid_args").
        3. If self.canonical_key(call) in seen_calls -> return (False, "blocked_duplicate").
        4. Otherwise return (True, None).
        """
        raise NotImplementedError("Lab 07 starter TODO: implement ToolGuard.validate()")


class AgentController:
    """Bounded agent loop controller that mediates between planner decisions and MCPServer."""

    def __init__(self, server: Any, guard: ToolGuard | None = None) -> None:
        self.server = server
        self.guard = guard or ToolGuard()

    def run(
        self,
        *,
        customer_id: str,
        user_message: str,
        planner_fn: Callable[[str, list[ToolCallAudit]], ToolCallRequest | dict[str, Any]],
        max_steps: int = 2,
        max_cost_usd: float = 0.02,
        cost_per_step_usd: float = 0.005,
    ) -> AgentRunResult:
        """Execute a bounded agent loop with strict ToolGuard and budget enforcement.

        TODO:
        1. Loop calling planner_fn(user_message, audit_log).
        2. If planner returns a dict:
           - action == "answer": return AgentRunResult(status="answered", ...)
           - action == "handoff": return AgentRunResult(status="handoff", handoff=HandoffSummary(...), ...)
        3. If planner returns a ToolCallRequest:
           - Enforce max_steps ("max_steps_reached") and max_cost_usd ("max_cost_reached") BEFORE calling.
           - Validate with self.guard.validate(call, seen_calls). On block, record audit and handoff immediately
             without calling the MCP server. Map the guard reason to HandoffSummary.stop_reason:
             blocked_allowlist -> "forbidden_tool_blocked", blocked_invalid_args -> "invalid_arguments",
             blocked_duplicate -> "duplicate_call_blocked".
           - Send JSON-RPC 2.0 "tools/call" to self.server.handle_request(..., caller_customer_id=customer_id).
           - Increment steps_used and total_cost_usd. On server error, record "server_error" and handoff.
           - On success, add canonical_key to seen_calls, extract `structuredContent` (or parse the
             MCP `content` text block JSON), and append an "ok" ToolCallAudit entry.
        """
        raise NotImplementedError("Lab 07 starter TODO: implement AgentController.run()")
