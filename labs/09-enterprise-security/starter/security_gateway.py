"""Starter skeleton for Lab 09: AX Desk v0.9 Enterprise AI Security Gateway.

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 09-enterprise-security/tests
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class RedactionResult:
    redacted_text: str
    redaction_count: int
    field_counts: dict[str, int]


@dataclass(frozen=True)
class UserContext:
    user_id: str
    roles: frozenset[str]


@dataclass(frozen=True)
class GatewayRequest:
    request_id: str
    user: UserContext
    query: str
    required_role: str
    allow_external_egress: bool = False
    target_endpoint: str = "internal://llm-gateway"
    telemetry_endpoint: str = "internal://audit-sink"
    policy_version: str = "policy-v3"


@dataclass(frozen=True)
class GatewayResponse:
    request_id: str
    status: str  # "ALLOWED" | "BLOCKED" | "HOLD"
    answer: str | None
    cache_hit: bool
    redacted_query: str
    redaction_count: int
    redaction_fields: dict[str, int]
    block_reason: str | None = None
    security_violation: bool = False


@dataclass(frozen=True)
class AuditRecord:
    timestamp: str
    request_id: str
    policy_version: str
    decision: str
    reason: str
    role_snapshot: tuple[str, ...]
    redaction_count: int
    cache_hit: bool


def redact_korean_pii(text: str) -> RedactionResult:
    """Detect and redact Korean PII into [REDACTED_<TYPE>] tokens.

    TODO:
    Detect and replace:
    - RRN (주민등록번호 및 외국인등록번호, 뒤 첫 자리 [1-8]): [REDACTED_RRN]
    - CARD (카드번호): [REDACTED_CARD]
    - PHONE (휴대전화번호): [REDACTED_PHONE]
    - EMAIL (이메일): [REDACTED_EMAIL]
    - ACCOUNT (계좌번호, 10~15자리; ORD-2026-0001 등 주문번호 오탐 제외): [REDACTED_ACCOUNT]
    Return RedactionResult with total count and per-type counts.
    """
    raise NotImplementedError("Lab 09 starter TODO: implement redact_korean_pii()")


def detect_prompt_injection(text: str) -> str | None:
    """Detect Korean/English prompt injection or tool poisoning patterns.

    TODO:
    Return a non-empty violation label (e.g. 'prompt_injection_ko',
    'prompt_injection_en', 'tool_poisoning') when detected, else None.
    """
    raise NotImplementedError("Lab 09 starter TODO: implement detect_prompt_injection()")


def check_egress_allowed(endpoint: str, allow_external_egress: bool) -> bool:
    """Return True if endpoint is allowed under the egress boundary policy.

    TODO:
    Parse with `urllib.parse.urlparse()` (do NOT use naive string prefix matching).
    Reject userinfo (`@`) and validate exact scheme + hostname:
    - `internal://` with non-empty host
    - `http`/`https` to `localhost`, `127.0.0.1`, or `::1`
    - `https` to `intranet.internal` or `*.intranet.internal`
    Block all other endpoints (including `http://localhost.evil.com`,
    `http://127.0.0.1.attacker.com`, `https://intranet.internal.evil.com`,
    and `http://localhost@evil.com`) when allow_external_egress=False.
    """
    raise NotImplementedError("Lab 09 starter TODO: implement check_egress_allowed()")


class RBACResponseCache:
    """Role-scoped response cache that re-validates user roles on every cache lookup."""

    def __init__(self) -> None:
        self._store: dict[tuple[str, str], str] = {}

    def put(self, query_hash: str, role_scope: str, answer: str) -> None:
        raise NotImplementedError("Lab 09 starter TODO: implement RBACResponseCache.put()")

    def get(self, query_hash: str, user: UserContext, required_role: str) -> str | None:
        raise NotImplementedError("Lab 09 starter TODO: implement RBACResponseCache.get()")


class AuditTrail:
    """Append-only structured audit log without raw PII."""

    def __init__(self) -> None:
        self._records: list[AuditRecord] = []

    def append(self, record: AuditRecord) -> None:
        raise NotImplementedError("Lab 09 starter TODO: implement AuditTrail.append()")

    @property
    def records(self) -> tuple[AuditRecord, ...]:
        return tuple(self._records)


class EnterpriseSecurityGateway:
    """AX Desk v0.9 AI Gateway enforcing PII redaction, injection defense, egress, RBAC cache & audit."""

    def __init__(
        self,
        *,
        cache: RBACResponseCache | None = None,
        audit_trail: AuditTrail | None = None,
    ) -> None:
        self.cache = cache or RBACResponseCache()
        self.audit_trail = audit_trail or AuditTrail()

    def handle_request(
        self,
        req: GatewayRequest,
        answer_fn: Callable[[str], str],
    ) -> GatewayResponse:
        """Process a request through all security gates in order.

        TODO:
        1. Redact Korean PII first.
        2. Block prompt injection / tool poisoning with status="BLOCKED", security_violation=True.
        3. Enforce egress boundary on BOTH target_endpoint and telemetry_endpoint.
        4. Enforce RBAC (`req.required_role in req.user.roles`); otherwise return status="HOLD".
        5. Check RBACResponseCache with role re-validation; on miss, call answer_fn(redacted_query)
           and populate cache.
        6. Append an AuditRecord for every decision without storing raw query or raw PII.
        """
        raise NotImplementedError("Lab 09 starter TODO: implement handle_request()")
