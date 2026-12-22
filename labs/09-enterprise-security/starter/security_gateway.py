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
    # Set by the server route, never by the caller. True only when the answer is decided by
    # policy text alone. Per-user or per-customer answers must stay False (the default).
    shared_answer: bool = False


@dataclass(frozen=True)
class CacheKey:
    query_hash: str
    required_role: str
    roles: frozenset[str]
    policy_version: str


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
    """Detect Korean/English prompt injection and tool-call injection in the user query.

    This does not detect tool poisoning (instructions hidden in tool descriptions or
    tool results); the gateway never sees that text.

    TODO:
    Return a non-empty violation label (e.g. 'prompt_injection_ko',
    'prompt_injection_en', 'tool_call_injection') when detected, else None.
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
    `http://localhost@evil.com`, and `https://.intranet.internal` with an empty first label)
    when allow_external_egress=False.
    """
    raise NotImplementedError("Lab 09 starter TODO: implement check_egress_allowed()")


def build_cache_key(req: GatewayRequest, redacted: RedactionResult) -> CacheKey | None:
    """Return the cache key, or None when the answer must not be cached.

    TODO:
    - Return None when `req.shared_answer` is False (per-user or per-customer answers).
    - Return None when anything was redacted: two different phone numbers become the same text.
    - Otherwise fill CacheKey with the hash of the redacted query, `required_role`,
      ALL of the user's roles (not just `required_role`), and `policy_version`.
    """
    raise NotImplementedError("Lab 09 starter TODO: implement build_cache_key()")


class RBACResponseCache:
    """Response cache that re-validates the user's current roles on every lookup."""

    def __init__(self) -> None:
        self._store: dict[CacheKey, str] = {}

    def put(self, key: CacheKey, answer: str) -> None:
        raise NotImplementedError("Lab 09 starter TODO: implement RBACResponseCache.put()")

    def get(self, key: CacheKey, user: UserContext) -> str | None:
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
        2. Block prompt injection / tool-call injection with status="BLOCKED", security_violation=True.
        3. Enforce egress boundary on BOTH target_endpoint and telemetry_endpoint.
           Use "egress_blocked:target_endpoint" or "egress_blocked:telemetry_endpoint" as the reason.
        4. Enforce RBAC (`req.required_role in req.user.roles`); otherwise return status="HOLD".
        5. Build the cache key with build_cache_key(). If it is not None, check RBACResponseCache
           with role re-validation. On a miss, call answer_fn(redacted_query) and store the answer.
           If the key is None, call answer_fn every time and store nothing.
        6. Append an AuditRecord for every decision without storing raw query or raw PII.
        """
        raise NotImplementedError("Lab 09 starter TODO: implement handle_request()")
