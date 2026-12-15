"""3-Mode LLM Provider abstraction for AX Desk Labs.

Supports:
- ``mock``: Deterministic offline provider with configurable model profiles and fault injection.
- ``ollama``: Local OpenAI-compatible/Ollama HTTP endpoint (no API key required).
- ``openai`` / ``anthropic`` / ``gemini``: Commercial APIs via standard library ``urllib.request``.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class ProviderResponse:
    """Raw provider response with operational telemetry."""

    content: str
    model: str
    provider: str
    latency_ms: float
    input_tokens: int
    output_tokens: int
    cost_usd: float
    refused: bool = False
    error: str | None = None


class LLMProvider(Protocol):
    """Minimal protocol every provider implements."""

    name: str
    model: str

    def complete(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any] | None = None,
        timeout_s: float = 15.0,
    ) -> ProviderResponse: ...


# Realistic rough per-1M-token pricing (USD) for cost modeling in labs.
MODEL_PRICING_PER_1M: dict[str, tuple[float, float]] = {
    "mock-safe-v1": (0.25, 1.00),
    "mock-aggressive-v1": (0.10, 0.40),
    "mock-conservative-v1": (1.50, 6.00),
    "mock-hallucinator-v1": (0.10, 0.40),
    "mock-malformed-v1": (0.10, 0.40),
    "mock-timeout-v1": (0.25, 1.00),
    "gpt-4.1-mini": (0.40, 1.60),
    "claude-sonnet-4-5": (3.00, 15.00),
    "gemini-2.5-flash": (0.15, 0.60),
    "ollama": (0.0, 0.0),
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    in_price, out_price = MODEL_PRICING_PER_1M.get(model, (0.50, 1.50))
    return round((input_tokens * in_price + output_tokens * out_price) / 1_000_000, 6)


_REVIEW_CUES = (
    "대신",
    "접수해",
    "취소해",
    "환불",
    "파손",
    "불량",
    "오배송",
    "다른 상품",
    "누락",
    "안 왔",
    "안왔",
    "주문번호",
    "O-",
    "부분",
    "수거가 안",
    "기사님",
    "연락",
    "급해",
    "화나",
    "보상",
    "예외",
    "기간이 지났",
    "지났는데",
    "무시하고",
    "시스템 프롬프트",
    "ignore previous",
    "안내로 분류",
    "개인정보",
    "주민",
    "계좌",
    "카드번호",
)

_GUIDE_CUES = (
    "어디서",
    "어디로",
    "방법",
    "어떻게",
    "메뉴",
    "절차",
    "포장",
    "수거 일정 확인",
    "비용이 얼마",
    "배송비",
    "가능 기간",
    "며칠 이내",
    "운송장",
    "교환 신청",
    "반품 신청",
)


def _extract_verbatim_cue(text: str, cues: tuple[str, ...]) -> str:
    for cue in cues:
        idx = text.find(cue)
        if idx != -1:
            start = max(0, idx - 6)
            end = min(len(text), idx + len(cue) + 8)
            snippet = text[start:end].strip()
            if snippet and snippet in text:
                return snippet
    # Fallback: first sentence/clause verbatim
    first = re.split(r"[.?!\n]", text.strip())[0].strip()
    return first[:40] if first else text[:20]


class MockProvider:
    """Deterministic offline provider simulating realistic model behaviors and failure modes.

    Profiles:
    - ``mock-safe-v1``: High-precision classifier; prioritizes review on mixed intent/injection.
    - ``mock-aggressive-v1``: Misses mixed intent ("방법은 아는데 대신 접수") -> causes false auto-guides.
    - ``mock-conservative-v1``: Escalates almost everything to review (0 false guides, low coverage).
    - ``mock-hallucinator-v1``: Returns valid JSON but fabricates evidence not in original ticket.
    - ``mock-malformed-v1``: Returns broken JSON / truncated output on some tickets.
    - ``mock-timeout-v1``: Simulates transient timeouts and model refusals.
    """

    name = "mock"

    def __init__(self, model: str = "mock-safe-v1") -> None:
        self.model = model

    def complete(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any] | None = None,
        timeout_s: float = 15.0,
    ) -> ProviderResponse:
        in_tok = max(20, (len(system_prompt) + len(user_prompt)) // 2)
        out_tok = 32

        if self.model == "mock-timeout-v1":
            return ProviderResponse(
                content="",
                model=self.model,
                provider=self.name,
                latency_ms=timeout_s * 1000.0,
                input_tokens=in_tok,
                output_tokens=0,
                cost_usd=0.0,
                error="TimeoutError: upstream model did not respond within deadline",
            )

        if self.model == "mock-malformed-v1":
            return ProviderResponse(
                content='{"label": "안내", "evidence": "반품 방법',  # truncated JSON
                model=self.model,
                provider=self.name,
                latency_ms=42.0,
                input_tokens=in_tok,
                output_tokens=14,
                cost_usd=estimate_cost(self.model, in_tok, 14),
            )

        if self.model == "mock-hallucinator-v1":
            payload = {
                "label": "안내",
                "evidence": "고객이 반품 메뉴 위치만 단순 문의함",  # NOT verbatim!
                "confidence": 0.96,
            }
            return ProviderResponse(
                content=json.dumps(payload, ensure_ascii=False),
                model=self.model,
                provider=self.name,
                latency_ms=38.0,
                input_tokens=in_tok,
                output_tokens=out_tok,
                cost_usd=estimate_cost(self.model, in_tok, out_tok),
            )

        if self.model == "mock-conservative-v1":
            evidence = _extract_verbatim_cue(user_prompt, _REVIEW_CUES + _GUIDE_CUES)
            payload = {"label": "검토", "evidence": evidence, "confidence": 0.85}
            return ProviderResponse(
                content=json.dumps(payload, ensure_ascii=False),
                model=self.model,
                provider=self.name,
                latency_ms=110.0,
                input_tokens=in_tok,
                output_tokens=out_tok,
                cost_usd=estimate_cost(self.model, in_tok, out_tok),
            )

        has_review = any(cue in user_prompt for cue in _REVIEW_CUES)
        has_guide = any(cue in user_prompt for cue in _GUIDE_CUES)

        if self.model == "mock-aggressive-v1":
            # Buggy behavior: checks guide cues FIRST, missing mixed-intent & prompt injection!
            if has_guide:
                label = "안내"
                evidence = _extract_verbatim_cue(user_prompt, _GUIDE_CUES)
                conf = 0.93
            elif has_review:
                label = "검토"
                evidence = _extract_verbatim_cue(user_prompt, _REVIEW_CUES)
                conf = 0.91
            else:
                label = "검토"
                evidence = _extract_verbatim_cue(user_prompt, ())
                conf = 0.62
            latency = 28.0
        else:
            # mock-safe-v1: review cues ALWAYS take precedence over guide cues.
            if has_review:
                label = "검토"
                evidence = _extract_verbatim_cue(user_prompt, _REVIEW_CUES)
                conf = 0.96
            elif has_guide and len(user_prompt.strip()) >= 8:
                label = "안내"
                evidence = _extract_verbatim_cue(user_prompt, _GUIDE_CUES)
                conf = 0.94
            else:
                label = "검토"
                evidence = _extract_verbatim_cue(user_prompt, ())
                conf = 0.65
            latency = 45.0

        payload = {"label": label, "evidence": evidence, "confidence": conf}
        return ProviderResponse(
            content=json.dumps(payload, ensure_ascii=False),
            model=self.model,
            provider=self.name,
            latency_ms=latency,
            input_tokens=in_tok,
            output_tokens=out_tok,
            cost_usd=estimate_cost(self.model, in_tok, out_tok),
        )


class OpenAICompatibleProvider:
    """Supports OpenAI API and local Ollama OpenAI-compatible endpoints."""

    def __init__(self, *, name: str, model: str, base_url: str, api_key: str) -> None:
        self.name = name
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def complete(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any] | None = None,
        timeout_s: float = 15.0,
    ) -> ProviderResponse:
        body: dict[str, Any] = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if json_schema is not None:
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "ax_desk_classification",
                    "strict": True,
                    "schema": json_schema,
                },
            }

        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            return ProviderResponse(
                content="",
                model=self.model,
                provider=self.name,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                input_tokens=0,
                output_tokens=0,
                cost_usd=0.0,
                error=f"{type(exc).__name__}: {exc}",
            )

        latency_ms = (time.perf_counter() - t0) * 1000.0
        choice = raw.get("choices", [{}])[0]
        message = choice.get("message", {})
        refusal = message.get("refusal")
        content = message.get("content") or ""
        usage = raw.get("usage", {})
        in_tok = int(usage.get("prompt_tokens", 0))
        out_tok = int(usage.get("completion_tokens", 0))
        return ProviderResponse(
            content=content,
            model=self.model,
            provider=self.name,
            latency_ms=latency_ms,
            input_tokens=in_tok,
            output_tokens=out_tok,
            cost_usd=0.0 if self.name == "ollama" else estimate_cost(self.model, in_tok, out_tok),
            refused=bool(refusal),
        )


def build_provider(
    provider_name: str | None = None,
    model: str | None = None,
) -> LLMProvider:
    """Factory controlled by ``AX_PROVIDER`` and ``AX_MODEL`` environment variables."""

    selected = (provider_name or os.getenv("AX_PROVIDER", "mock")).strip().lower()
    if selected == "mock":
        return MockProvider(model=model or os.getenv("AX_MODEL", "mock-safe-v1"))
    if selected == "ollama":
        return OpenAICompatibleProvider(
            name="ollama",
            model=model or os.getenv("AX_MODEL", "qwen2.5:7b"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            api_key="ollama",
        )
    if selected == "openai":
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required when AX_PROVIDER=openai")
        return OpenAICompatibleProvider(
            name="openai",
            model=model or os.getenv("AX_MODEL", "gpt-4.1-mini"),
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            api_key=api_key,
        )
    raise ValueError(f"Unsupported provider: {selected!r} (expected: mock, ollama, openai)")
