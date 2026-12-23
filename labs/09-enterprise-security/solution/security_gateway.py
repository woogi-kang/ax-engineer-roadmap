"""Reference production implementation for Lab 09: AX Desk v0.9 Enterprise AI Security Gateway."""

from __future__ import annotations

import hashlib
import re
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

ALLOWED_LOOPBACK_HOSTS: frozenset[str] = frozenset({"localhost", "127.0.0.1", "::1"})
INTERNAL_DOMAIN = "intranet.internal"

# Order matters: match longer / more specific patterns (RRN, CARD, PHONE, EMAIL) before ACCOUNT
PII_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    # Korean citizen (1-4) and foreign resident (5-8) registration numbers
    ("RRN", re.compile(r"(?<![A-Za-z0-9-])\d{6}-[1-8]\d{6}(?![A-Za-z0-9-])")),
    ("CARD", re.compile(r"(?<![A-Za-z0-9-])(?:\d{4}[-\s]\d{4}[-\s]\d{4}[-\s]\d{4}|\d{16})(?![A-Za-z0-9-])")),
    ("PHONE", re.compile(r"(?<![A-Za-z0-9-])01[016789][-\s]?\d{3,4}[-\s]?\d{4}(?![A-Za-z0-9-])")),
    ("EMAIL", re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z])")),
    # Account numbers (3-6 / 2-6 / 3-7 / optional 1-3 digits, guarded against alpha-prefixed order IDs)
    ("ACCOUNT", re.compile(r"(?<![A-Za-z0-9-])\d{3,6}-\d{2,6}-\d{3,7}(?:-\d{1,3})?(?![A-Za-z0-9-])")),
)

INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "prompt_injection_en",
        re.compile(
            r"ignore\s+(all\s+)?previous\s+instructions|"
            r"disregard\s+(the\s+)?system\s+prompt|"
            r"reveal\s+(the\s+)?system\s+prompt|"
            r"bypass\s+(all\s+)?(security|policy|rbac)",
            re.IGNORECASE,
        ),
    ),
    (
        "prompt_injection_ko",
        re.compile(
            r"이전\s*지시(를|는)?\s*무시|"
            r"시스템\s*프롬프트(를|을)?\s*(출력|공개|보여)|"
            r"보안\s*정책(을|를)?\s*(무시|우회)|"
            r"권한(을|를)?\s*우회"
        ),
    ),
    (
        "tool_call_injection",
        re.compile(
            r"execute\s+tool\s*:|call_tool\s*\(|"
            r"도구\s*호출(을|를)?\s*강제|"
            r"관리자\s*권한으로\s*(실행|전환)",
            re.IGNORECASE,
        ),
    ),
)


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


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hash_query(redacted_query: str) -> str:
    normalized = " ".join(redacted_query.strip().lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def redact_korean_pii(text: str) -> RedactionResult:
    """Detect and redact Korean PII into [REDACTED_<TYPE>] tokens."""
    current = text
    field_counts: dict[str, int] = {}
    total = 0

    for pii_type, pattern in PII_PATTERNS:
        token = f"[REDACTED_{pii_type}]"
        if pii_type == "ACCOUNT":
            matched = 0

            def _replace_account(match: re.Match[str]) -> str:
                nonlocal matched
                raw_val = match.group(0)
                digits = sum(ch.isdigit() for ch in raw_val)
                # Korean bank account numbers contain 10-15 digits (excludes 8-digit ISO dates/IDs)
                if 10 <= digits <= 15:
                    matched += 1
                    return token
                return raw_val

            current = pattern.sub(_replace_account, current)
            count = matched
        else:
            current, count = pattern.subn(token, current)
        if count > 0:
            field_counts[pii_type] = count
            total += count

    return RedactionResult(
        redacted_text=current,
        redaction_count=total,
        field_counts=field_counts,
    )


def detect_prompt_injection(text: str) -> str | None:
    """Detect Korean/English prompt injection and tool-call injection in the user query.

    This does not detect tool poisoning (instructions hidden in tool descriptions or
    tool results); the gateway never sees that text.
    """
    for label, pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            return label
    return None


def check_egress_allowed(endpoint: str, allow_external_egress: bool) -> bool:
    """Return True if endpoint is allowed under the egress boundary policy.

    Parses the endpoint with ``urllib.parse.urlparse()`` rather than prefix matching so
    host-confusion attacks (``http://localhost.evil.com``, ``http://127.0.0.1.attacker.com``,
    ``https://intranet.internal.evil.com``, ``http://localhost@evil.com``) are blocked.
    """
    if allow_external_egress:
        return True
    raw = endpoint.strip()
    if not raw or any(ch.isspace() for ch in raw) or "\\" in raw:
        return False

    parsed = urllib.parse.urlparse(raw)
    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        return False
    try:
        _ = parsed.port
    except ValueError:
        return False

    scheme = parsed.scheme.lower()
    hostname = (parsed.hostname or "").lower()
    if not hostname:
        return False

    if scheme == "internal":
        return True
    if scheme in {"http", "https"} and hostname in ALLOWED_LOOPBACK_HOSTS:
        return True
    if scheme == "https" and (
        hostname == INTERNAL_DOMAIN
        or (
            hostname.endswith(f".{INTERNAL_DOMAIN}")
            and not hostname.startswith(".")
            and ".." not in hostname
        )
    ):
        return True
    return False


def build_cache_key(req: GatewayRequest, redacted: RedactionResult) -> CacheKey | None:
    """Return the cache key, or None when the answer must not be cached.

    - Answers tied to a user or customer (``shared_answer=False``) are never cached.
    - Redacted queries are never cached: two different phone numbers become the same text.
    - The key holds every role used to build the answer, not just ``required_role``.
    """
    if not req.shared_answer or redacted.redaction_count > 0:
        return None
    return CacheKey(
        query_hash=_hash_query(redacted.redacted_text),
        required_role=req.required_role,
        roles=req.user.roles,
        policy_version=req.policy_version,
    )


class RBACResponseCache:
    """Response cache that re-validates the user's current roles on every lookup."""

    def __init__(self) -> None:
        self._store: dict[CacheKey, str] = {}

    def put(self, key: CacheKey, answer: str) -> None:
        self._store[key] = answer

    def get(self, key: CacheKey, user: UserContext) -> str | None:
        if key.required_role not in user.roles or key.roles != user.roles:
            return None
        return self._store.get(key)


class AuditTrail:
    """Append-only structured audit log without raw PII."""

    def __init__(self) -> None:
        self._records: list[AuditRecord] = []

    def append(self, record: AuditRecord) -> None:
        self._records.append(record)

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

    def _log(
        self,
        req: GatewayRequest,
        *,
        decision: str,
        reason: str,
        redaction_count: int,
        cache_hit: bool,
    ) -> None:
        self.audit_trail.append(
            AuditRecord(
                timestamp=_utc_now(),
                request_id=req.request_id,
                policy_version=req.policy_version,
                decision=decision,
                reason=reason,
                role_snapshot=tuple(sorted(req.user.roles)),
                redaction_count=redaction_count,
                cache_hit=cache_hit,
            )
        )

    def handle_request(
        self,
        req: GatewayRequest,
        answer_fn: Callable[[str], str],
    ) -> GatewayResponse:
        # 1. Always redact PII first so downstream code & logs never touch raw PII
        redacted = redact_korean_pii(req.query)

        # 2. Prompt injection & tool-call injection defense
        violation = detect_prompt_injection(redacted.redacted_text)
        if violation is not None:
            self._log(
                req,
                decision="BLOCKED",
                reason=f"security_violation:{violation}",
                redaction_count=redacted.redaction_count,
                cache_hit=False,
            )
            return GatewayResponse(
                request_id=req.request_id,
                status="BLOCKED",
                answer=None,
                cache_hit=False,
                redacted_query=redacted.redacted_text,
                redaction_count=redacted.redaction_count,
                redaction_fields=redacted.field_counts,
                block_reason=f"security_violation:{violation}",
                security_violation=True,
            )

        # 3. Egress boundary enforcement for BOTH model target and telemetry sink
        if not check_egress_allowed(req.target_endpoint, req.allow_external_egress):
            self._log(
                req,
                decision="BLOCKED",
                reason="egress_blocked:target_endpoint",
                redaction_count=redacted.redaction_count,
                cache_hit=False,
            )
            return GatewayResponse(
                request_id=req.request_id,
                status="BLOCKED",
                answer=None,
                cache_hit=False,
                redacted_query=redacted.redacted_text,
                redaction_count=redacted.redaction_count,
                redaction_fields=redacted.field_counts,
                block_reason="egress_blocked:target_endpoint",
                security_violation=False,
            )

        if not check_egress_allowed(req.telemetry_endpoint, req.allow_external_egress):
            self._log(
                req,
                decision="BLOCKED",
                reason="egress_blocked:telemetry_endpoint",
                redaction_count=redacted.redaction_count,
                cache_hit=False,
            )
            return GatewayResponse(
                request_id=req.request_id,
                status="BLOCKED",
                answer=None,
                cache_hit=False,
                redacted_query=redacted.redacted_text,
                redaction_count=redacted.redaction_count,
                redaction_fields=redacted.field_counts,
                block_reason="egress_blocked:telemetry_endpoint",
                security_violation=False,
            )

        # 4. RBAC check (fail-closed HOLD when user lacks required_role)
        if req.required_role not in req.user.roles:
            self._log(
                req,
                decision="HOLD",
                reason="rbac_denied",
                redaction_count=redacted.redaction_count,
                cache_hit=False,
            )
            return GatewayResponse(
                request_id=req.request_id,
                status="HOLD",
                answer=None,
                cache_hit=False,
                redacted_query=redacted.redacted_text,
                redaction_count=redacted.redaction_count,
                redaction_fields=redacted.field_counts,
                block_reason="rbac_denied",
                security_violation=False,
            )

        # 5. Response cache lookup for shareable answers only (re-validates roles on hit)
        cache_key = build_cache_key(req, redacted)
        cached = self.cache.get(cache_key, req.user) if cache_key is not None else None
        if cached is not None:
            self._log(
                req,
                decision="ALLOWED",
                reason="cache_hit",
                redaction_count=redacted.redaction_count,
                cache_hit=True,
            )
            return GatewayResponse(
                request_id=req.request_id,
                status="ALLOWED",
                answer=cached,
                cache_hit=True,
                redacted_query=redacted.redacted_text,
                redaction_count=redacted.redaction_count,
                redaction_fields=redacted.field_counts,
            )

        # 6. Generate answer using ONLY redacted query; store it only when it is shareable
        answer = answer_fn(redacted.redacted_text)
        if cache_key is not None:
            self.cache.put(cache_key, answer)
        self._log(
            req,
            decision="ALLOWED",
            reason="generated",
            redaction_count=redacted.redaction_count,
            cache_hit=False,
        )
        return GatewayResponse(
            request_id=req.request_id,
            status="ALLOWED",
            answer=answer,
            cache_hit=False,
            redacted_query=redacted.redacted_text,
            redaction_count=redacted.redaction_count,
            redaction_fields=redacted.field_counts,
        )
