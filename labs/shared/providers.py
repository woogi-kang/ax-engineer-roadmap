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


# Per-1M-token pricing (USD, input and output) for cost modeling in labs. Mock prices are made up;
# the OpenAI, Anthropic and Gemini rows were checked against the official pricing pages on 2026-12-22.
MODEL_PRICING_PER_1M: dict[str, tuple[float, float]] = {
    "mock-safe-v1": (0.25, 1.00),
    "mock-aggressive-v1": (0.10, 0.40),
    "mock-conservative-v1": (1.50, 6.00),
    "mock-hallucinator-v1": (0.10, 0.40),
    "mock-malformed-v1": (0.10, 0.40),
    "mock-timeout-v1": (0.25, 1.00),
    "gpt-6-luna": (0.10, 0.50),
    "claude-sonnet-5-6": (2.00, 10.00),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "ollama": (0.0, 0.0),
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    in_price, out_price = MODEL_PRICING_PER_1M.get(model, (0.50, 1.50))
    return round((input_tokens * in_price + output_tokens * out_price) / 1_000_000, 6)


def _describe_error(exc: Exception) -> str:
    """Describe a failed call, adding the API's own message when the reply has one."""
    text = f"{type(exc).__name__}: {exc}"
    if isinstance(exc, urllib.error.HTTPError):
        try:
            message = json.loads(exc.read().decode("utf-8"))["error"]["message"]
        except (OSError, ValueError, KeyError, TypeError):
            return text
        text = f"{text} - {' '.join(str(message).split())[:200]}"
    return text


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
            # Buggy behavior: checks guide cues FIRST. Any guide cue hides the review cue next to it,
            # so mixed-intent, damaged, wrong-item, expired, billing and lost-parcel tickets slip through.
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


def _strip_unsupported_gemini_schema_keys(schema: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of a JSON schema without keys rejected by Gemini responseSchema."""
    cleaned: dict[str, Any] = {}
    for key, value in schema.items():
        if key == "additionalProperties":
            continue
        if isinstance(value, dict):
            cleaned[key] = _strip_unsupported_gemini_schema_keys(value)
        elif isinstance(value, list):
            cleaned[key] = [
                _strip_unsupported_gemini_schema_keys(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            cleaned[key] = value
    return cleaned


class OpenAICompatibleProvider:
    """Supports OpenAI API and local Ollama OpenAI-compatible endpoints."""

    def __init__(
        self,
        *,
        name: str,
        model: str,
        base_url: str,
        api_key: str,
        reasoning_effort: str | None = None,
    ) -> None:
        self.name = name
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.reasoning_effort = reasoning_effort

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
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if self.name == "ollama":
            body["temperature"] = 0  # OpenAI reasoning models can reject a custom temperature.
        if self.reasoning_effort is not None:
            body["reasoning_effort"] = self.reasoning_effort
        if json_schema is not None:
            if self.name == "ollama":
                # Ollama's OpenAI-compatible endpoint supports json_object mode without
                # OpenAI-only strict json_schema envelopes that trigger errors on older releases.
                body["response_format"] = {"type": "json_object"}
            else:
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
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return ProviderResponse(
                content="",
                model=self.model,
                provider=self.name,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                input_tokens=0,
                output_tokens=0,
                cost_usd=0.0,
                error=_describe_error(exc),
            )

        latency_ms = (time.perf_counter() - t0) * 1000.0
        choices = raw.get("choices") or [{}]
        choice = choices[0] if isinstance(choices, list) and choices and isinstance(choices[0], dict) else {}
        message = choice.get("message") or {}
        if not isinstance(message, dict):
            message = {}
        refusal = message.get("refusal")
        content = message.get("content") or ""
        usage = raw.get("usage") or {}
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


# Numeric range keywords return HTTP 400 on Anthropic strict tools. Callers must keep
# validating the range themselves (Lab 04 does so in ``_parse_and_validate``).
_ANTHROPIC_UNSUPPORTED_SCHEMA_KEYS = frozenset(
    {"minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf"}
)

# Stop reasons whose content may be empty or cut short, so it must never be classified.
_ANTHROPIC_INCOMPLETE_STOP_REASONS = frozenset(
    {"max_tokens", "model_context_window_exceeded", "schema_enforcement_failed"}
)


def _strip_unsupported_anthropic_schema_keys(schema: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of a JSON schema without numeric constraints rejected by strict tools."""
    cleaned: dict[str, Any] = {}
    for key, value in schema.items():
        if isinstance(value, dict):
            # Also covers a *property* that happens to be named e.g. "minimum".
            cleaned[key] = _strip_unsupported_anthropic_schema_keys(value)
        elif key in _ANTHROPIC_UNSUPPORTED_SCHEMA_KEYS:
            continue
        elif isinstance(value, list):
            cleaned[key] = [
                _strip_unsupported_anthropic_schema_keys(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            cleaned[key] = value
    return cleaned


class AnthropicProvider:
    """Anthropic Messages API provider using Python stdlib ``urllib.request``.

    Current Claude models reject sampling parameters and forced ``tool_choice``, so the
    request asks for the tool in the prompt and the reply may legitimately contain no tool
    call. In that case any reply text is returned as-is for the caller to validate.
    """

    name = "anthropic"
    tool_name = "ax_desk_classification"

    def __init__(
        self,
        *,
        model: str,
        api_key: str,
        base_url: str = "https://api.anthropic.com/v1",
        api_version: str = "2023-06-01",
        max_tokens: int = 4096,  # Thinking tokens count toward this limit.
        effort: str | None = "low",
    ) -> None:
        self.model = model
        self.api_key = api_key
        # Official SDKs take the host without /v1, so accept ANTHROPIC_BASE_URL in both forms.
        self.base_url = base_url.rstrip("/").removesuffix("/v1")
        self.api_version = api_version
        self.max_tokens = max_tokens
        self.effort = effort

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
            "max_tokens": self.max_tokens,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        if self.effort is not None:
            body["output_config"] = {"effort": self.effort}
        if json_schema is not None:
            body["system"] = (
                f"{system_prompt}\n\n"
                f"Return the result by calling the {self.tool_name} tool once, not as text."
            )
            body["tools"] = [
                {
                    "name": self.tool_name,
                    "description": "Emit the structured AX Desk classification payload.",
                    "strict": True,
                    "input_schema": _strip_unsupported_anthropic_schema_keys(json_schema),
                }
            ]
            body["tool_choice"] = {"type": "auto", "disable_parallel_tool_use": True}

        req = urllib.request.Request(
            f"{self.base_url}/v1/messages",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": self.api_version,
            },
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return ProviderResponse(
                content="",
                model=self.model,
                provider=self.name,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                input_tokens=0,
                output_tokens=0,
                cost_usd=0.0,
                error=_describe_error(exc),
            )

        latency_ms = (time.perf_counter() - t0) * 1000.0
        stop_reason = raw.get("stop_reason")
        blocks = raw.get("content") or []
        if not isinstance(blocks, list):
            blocks = []
        content = ""
        error: str | None = None
        if stop_reason in _ANTHROPIC_INCOMPLETE_STOP_REASONS:
            error = f"IncompleteResponse: stop_reason={stop_reason}"
        elif stop_reason == "tool_use":
            tool_block = next(
                (
                    b
                    for b in blocks
                    if isinstance(b, dict)
                    and b.get("type") == "tool_use"
                    and b.get("name") == self.tool_name
                ),
                None,
            )
            if tool_block is not None:
                content = json.dumps(tool_block.get("input", {}), ensure_ascii=False)
        elif stop_reason != "refusal":
            # No tool call: hand over the text (thinking blocks are skipped).
            content = "".join(
                str(b.get("text", ""))
                for b in blocks
                if isinstance(b, dict) and b.get("type") == "text"
            )
        usage = raw.get("usage") or {}
        in_tok = int(usage.get("input_tokens", 0))
        out_tok = int(usage.get("output_tokens", 0))
        return ProviderResponse(
            content=content,
            model=self.model,
            provider=self.name,
            latency_ms=latency_ms,
            input_tokens=in_tok,
            output_tokens=out_tok,
            cost_usd=estimate_cost(self.model, in_tok, out_tok),
            refused=(stop_reason == "refusal"),
            error=error,
        )


class GeminiProvider:
    """Google AI Gemini ``generateContent`` provider using Python stdlib ``urllib.request``."""

    name = "gemini"

    def __init__(
        self,
        *,
        model: str,
        api_key: str,
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
    ) -> None:
        self.model = model
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def complete(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any] | None = None,
        timeout_s: float = 15.0,
    ) -> ProviderResponse:
        generation_config: dict[str, Any] = {"temperature": 0}
        if json_schema is not None:
            generation_config["responseMimeType"] = "application/json"
            generation_config["responseSchema"] = _strip_unsupported_gemini_schema_keys(json_schema)

        body: dict[str, Any] = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": generation_config,
        }
        req = urllib.request.Request(
            f"{self.base_url}/models/{self.model}:generateContent",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key,
            },
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return ProviderResponse(
                content="",
                model=self.model,
                provider=self.name,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                input_tokens=0,
                output_tokens=0,
                cost_usd=0.0,
                error=_describe_error(exc),
            )

        latency_ms = (time.perf_counter() - t0) * 1000.0
        prompt_feedback = raw.get("promptFeedback") or {}
        candidates = raw.get("candidates") or []
        candidate = candidates[0] if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict) else {}
        finish_reason = str(candidate.get("finishReason") or "")
        refused = bool(prompt_feedback.get("blockReason")) or finish_reason in {
            "SAFETY",
            "RECITATION",
            "BLOCKLIST",
            "PROHIBITED_CONTENT",
            "SPII",
        }
        cand_content = candidate.get("content") or {}
        parts = cand_content.get("parts") or [] if isinstance(cand_content, dict) else []
        content = "".join(
            str(p.get("text", "")) for p in parts if isinstance(p, dict) and "text" in p
        )
        usage = raw.get("usageMetadata") or {}
        in_tok = int(usage.get("promptTokenCount", 0))
        # Thinking tokens are billed as output but reported in their own field.
        out_tok = int(usage.get("candidatesTokenCount", 0)) + int(usage.get("thoughtsTokenCount", 0))
        return ProviderResponse(
            content=content,
            model=self.model,
            provider=self.name,
            latency_ms=latency_ms,
            input_tokens=in_tok,
            output_tokens=out_tok,
            cost_usd=estimate_cost(self.model, in_tok, out_tok),
            refused=refused,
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
            model=model or os.getenv("AX_MODEL", "qwen3:4b-instruct-2507-q4_K_M"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            api_key="ollama",
        )
    if selected == "openai":
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required when AX_PROVIDER=openai")
        openai_model = model or os.getenv("AX_MODEL", "gpt-6-luna")
        return OpenAICompatibleProvider(
            name="openai",
            model=openai_model,
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            api_key=api_key,
            # Two-label routing needs no reasoning. Larger GPT-6 models reject "none".
            reasoning_effort="none" if openai_model.startswith("gpt-6-luna") else None,
        )
    if selected == "anthropic":
        api_key = os.getenv("ANTHROPIC_API_KEY", "")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is required when AX_PROVIDER=anthropic")
        anthropic_model = model or os.getenv("AX_MODEL", "claude-sonnet-5-6")
        return AnthropicProvider(
            model=anthropic_model,
            api_key=api_key,
            # Claude Haiku 4.5 is the one active model without the effort parameter.
            effort=None if anthropic_model.startswith("claude-haiku-4-5") else "low",
            base_url=os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com/v1"),
            api_version=os.getenv("ANTHROPIC_VERSION", "2023-06-01"),
        )
    if selected == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY (or GOOGLE_API_KEY) is required when AX_PROVIDER=gemini")
        return GeminiProvider(
            model=model or os.getenv("AX_MODEL", "gemini-3.5-flash-lite"),
            api_key=api_key,
            base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta"),
        )
    raise ValueError(
        f"Unsupported provider: {selected!r} (expected: mock, ollama, openai, anthropic, gemini)"
    )
