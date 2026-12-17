"""Reference production implementation for Lab 07: Tool Guard & Agent Loop Controller (AX Desk v0.7)."""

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
        """Validate a tool call before dispatching to the MCP server."""
        if call.name not in self.allowlist:
            return False, "blocked_allowlist"

        expected_keys = TOOL_REQUIRED_ARGS.get(call.name)
        if expected_keys is None or not isinstance(call.arguments, dict):
            return False, "blocked_invalid_args"
        if set(call.arguments.keys()) != expected_keys:
            return False, "blocked_invalid_args"
        for val in call.arguments.values():
            if not isinstance(val, str) or not val.strip():
                return False, "blocked_invalid_args"

        if self.canonical_key(call) in seen_calls:
            return False, "blocked_duplicate"

        return True, None


class AgentController:
    """Bounded agent loop controller that mediates between planner decisions and MCPServer."""

    def __init__(self, server: Any, guard: ToolGuard | None = None) -> None:
        self.server = server
        self.guard = guard or ToolGuard()

    def _build_handoff(
        self,
        *,
        audit_log: list[ToolCallAudit],
        stop_reason: str,
        verified_facts: list[str] | None = None,
        open_questions: list[str] | None = None,
        final_message: str | None = None,
        steps_used: int,
        total_cost_usd: float,
    ) -> AgentRunResult:
        facts = list(verified_facts or [])
        if not facts:
            for entry in audit_log:
                if entry.status == "ok":
                    facts.append(f"{entry.name}({entry.arguments}) 조회 완료: {entry.result}")
        actions = [f"step {e.step}: {e.name} -> {e.status}" for e in audit_log]
        questions = list(open_questions or ["담당자 확인 후 고객에게 후속 안내가 필요합니다."])
        summary = HandoffSummary(
            verified_facts=facts,
            open_questions=questions,
            actions_taken=actions,
            stop_reason=stop_reason,
        )
        msg = final_message or f"자동 처리를 중단하고 담당자에게 인계합니다. (사유: {stop_reason})"
        return AgentRunResult(
            status="handoff",
            final_message=msg,
            handoff=summary,
            audit_log=audit_log,
            steps_used=steps_used,
            total_cost_usd=round(total_cost_usd, 6),
        )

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
        """Execute a bounded agent loop with strict ToolGuard and budget enforcement."""
        audit_log: list[ToolCallAudit] = []
        seen_calls: set[str] = set()
        steps_used = 0
        total_cost_usd = 0.0
        rpc_id = 0

        # Safety ceiling prevents an uncooperative planner from spinning forever
        for _ in range(max_steps + 5):
            decision = planner_fn(user_message, list(audit_log))

            if isinstance(decision, dict):
                action = decision.get("action")
                if action == "answer":
                    return AgentRunResult(
                        status="answered",
                        final_message=str(decision.get("message", "")),
                        handoff=None,
                        audit_log=audit_log,
                        steps_used=steps_used,
                        total_cost_usd=round(total_cost_usd, 6),
                    )
                if action == "handoff":
                    return self._build_handoff(
                        audit_log=audit_log,
                        stop_reason=str(decision.get("reason", "ambiguous_customer_intent")),
                        verified_facts=list(decision.get("verified_facts", [])),
                        open_questions=list(decision.get("open_questions", [])),
                        final_message=decision.get("message"),
                        steps_used=steps_used,
                        total_cost_usd=total_cost_usd,
                    )
                return self._build_handoff(
                    audit_log=audit_log,
                    stop_reason="invalid_planner_action",
                    steps_used=steps_used,
                    total_cost_usd=total_cost_usd,
                )

            if not isinstance(decision, ToolCallRequest):
                return self._build_handoff(
                    audit_log=audit_log,
                    stop_reason="invalid_planner_output",
                    steps_used=steps_used,
                    total_cost_usd=total_cost_usd,
                )

            # 1. Step & cost budget enforcement BEFORE executing the tool
            if steps_used >= max_steps:
                audit_log.append(
                    ToolCallAudit(
                        step=steps_used + 1,
                        name=decision.name,
                        arguments=decision.arguments,
                        status="blocked_budget",
                        result="max_steps_reached",
                        cost_usd=0.0,
                    )
                )
                return self._build_handoff(
                    audit_log=audit_log,
                    stop_reason="max_steps_reached",
                    steps_used=steps_used,
                    total_cost_usd=total_cost_usd,
                )

            if total_cost_usd + cost_per_step_usd > max_cost_usd + 1e-9:
                audit_log.append(
                    ToolCallAudit(
                        step=steps_used + 1,
                        name=decision.name,
                        arguments=decision.arguments,
                        status="blocked_budget",
                        result="max_cost_reached",
                        cost_usd=0.0,
                    )
                )
                return self._build_handoff(
                    audit_log=audit_log,
                    stop_reason="max_cost_reached",
                    steps_used=steps_used,
                    total_cost_usd=total_cost_usd,
                )

            # 2. ToolGuard validation (allowlist, strict args, duplicate loop)
            allowed, block_status = self.guard.validate(decision, seen_calls)
            if not allowed and block_status is not None:
                audit_log.append(
                    ToolCallAudit(
                        step=steps_used + 1,
                        name=decision.name,
                        arguments=decision.arguments,
                        status=block_status,
                        result=block_status,
                        cost_usd=0.0,
                    )
                )
                reason_map = {
                    "blocked_allowlist": "forbidden_tool_blocked",
                    "blocked_duplicate": "duplicate_call_blocked",
                    "blocked_invalid_args": "invalid_arguments",
                }
                return self._build_handoff(
                    audit_log=audit_log,
                    stop_reason=reason_map.get(block_status, block_status),
                    steps_used=steps_used,
                    total_cost_usd=total_cost_usd,
                )

            # 3. Dispatch JSON-RPC 2.0 tools/call to MCP server
            rpc_id += 1
            rpc_req = {
                "jsonrpc": "2.0",
                "id": rpc_id,
                "method": "tools/call",
                "params": {"name": decision.name, "arguments": decision.arguments},
            }
            rpc_resp = self.server.handle_request(rpc_req, caller_customer_id=customer_id)
            steps_used += 1
            total_cost_usd += cost_per_step_usd

            if "error" in rpc_resp:
                audit_log.append(
                    ToolCallAudit(
                        step=steps_used,
                        name=decision.name,
                        arguments=decision.arguments,
                        status="server_error",
                        result=rpc_resp["error"],
                        cost_usd=cost_per_step_usd,
                    )
                )
                return self._build_handoff(
                    audit_log=audit_log,
                    stop_reason="server_error",
                    steps_used=steps_used,
                    total_cost_usd=total_cost_usd,
                )

            seen_calls.add(self.guard.canonical_key(decision))
            rpc_result = rpc_resp["result"]
            if "structuredContent" in rpc_result:
                tool_payload: Any = rpc_result["structuredContent"]
            else:
                blocks = rpc_result.get("content", [])
                if (
                    isinstance(blocks, list)
                    and blocks
                    and isinstance(blocks[0], dict)
                    and blocks[0].get("type") == "text"
                    and isinstance(blocks[0].get("text"), str)
                ):
                    try:
                        tool_payload = json.loads(blocks[0]["text"])
                    except json.JSONDecodeError:
                        tool_payload = blocks[0]["text"]
                else:
                    tool_payload = blocks
            audit_log.append(
                ToolCallAudit(
                    step=steps_used,
                    name=decision.name,
                    arguments=decision.arguments,
                    status="ok",
                    result=tool_payload,
                    cost_usd=cost_per_step_usd,
                )
            )

        return self._build_handoff(
            audit_log=audit_log,
            stop_reason="max_steps_reached",
            steps_used=steps_used,
            total_cost_usd=total_cost_usd,
        )
