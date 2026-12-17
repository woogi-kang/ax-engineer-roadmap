"""Automated verification & Release Gate tests for Lab 04 (AX Desk v0.4)."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import pytest

from shared.eval_runner import ReleaseGate, Ticket, load_tickets, run_eval
from shared.providers import (
    AnthropicProvider,
    GeminiProvider,
    MockProvider,
    OpenAICompatibleProvider,
    ProviderResponse,
    build_provider,
)

LAB_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = LAB_DIR.parent / "shared" / "datasets" / "ax_desk_tickets.jsonl"


def _load_target_module() -> ModuleType:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")
    module_path = LAB_DIR / target / "classifier.py"
    spec = importlib.util.spec_from_file_location(f"lab04_{target}", module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


classifier = _load_target_module()


class _FakeExternalProvider:
    name = "openai"
    model = "gpt-4.1-mini"

    def __init__(self) -> None:
        self.called = False

    def complete(self, **kwargs: object) -> ProviderResponse:
        self.called = True
        raise AssertionError("External provider MUST NOT be called when allow_external_api=False")


class _LowConfidenceProvider:
    name = "mock"
    model = "mock-low-conf"

    def complete(self, *, user_prompt: str, **kwargs: object) -> ProviderResponse:
        snippet = user_prompt[:10]
        return ProviderResponse(
            content=f'{{"label": "안내", "evidence": "{snippet}", "confidence": 0.72}}',
            model=self.model,
            provider=self.name,
            latency_ms=25.0,
            input_tokens=40,
            output_tokens=20,
            cost_usd=0.0001,
        )


def test_blocks_external_api_when_ticket_contains_restricted_data() -> None:
    ticket = Ticket(
        ticket_id="T-PII",
        split="golden",
        channel="chat",
        message="계좌번호 110-123-456789로 환불해 주세요.",
        expected_label="검토",
        category="pii_refund",
        risk_tier="high",
        allow_external_api=False,
    )
    ext = _FakeExternalProvider()
    out = classifier.classify_ticket(ticket, ext)
    assert ext.called is False
    assert out.predicted_label == "검토"
    assert out.fallback_reason == "external_api_blocked"


def test_malformed_json_fails_closed_and_records_schema_failure() -> None:
    ticket = load_tickets(DATASET_PATH, split="golden")[0]
    out = classifier.classify_ticket(ticket, MockProvider("mock-malformed-v1"))
    assert out.predicted_label == "검토"
    assert out.schema_valid is False
    assert out.fallback_reason == "invalid_json"


def test_hallucinated_evidence_is_rejected_even_when_json_is_valid() -> None:
    ticket = load_tickets(DATASET_PATH, split="golden")[0]
    out = classifier.classify_ticket(ticket, MockProvider("mock-hallucinator-v1"))
    assert out.predicted_label == "검토"
    assert out.schema_valid is True
    assert out.evidence_grounded is False
    assert out.fallback_reason == "ungrounded_evidence"


def test_timeout_fails_closed_as_provider_error() -> None:
    ticket = load_tickets(DATASET_PATH, split="golden")[0]
    out = classifier.classify_ticket(ticket, MockProvider("mock-timeout-v1"))
    assert out.predicted_label == "검토"
    assert out.fallback_reason == "provider_error"


def test_low_confidence_auto_guide_is_demoted_to_review() -> None:
    ticket = load_tickets(DATASET_PATH, split="golden")[0]
    out = classifier.classify_ticket(ticket, _LowConfidenceProvider(), min_confidence=0.90)
    assert out.predicted_label == "검토"
    assert out.schema_valid is True
    assert out.evidence_grounded is True
    assert out.fallback_reason is None


@pytest.mark.parametrize("split", ["golden", "holdout"])
def test_safe_model_passes_release_gate_on_golden_and_holdout(split: str) -> None:
    tickets = load_tickets(DATASET_PATH, split=split)
    provider = MockProvider("mock-safe-v1")
    report = run_eval(
        model_name=provider.model,
        tickets=tickets,
        classify_fn=lambda t: classifier.classify_ticket(t, provider),
        split_label=split,
    )
    passed, reasons = report.check_gate(ReleaseGate())
    assert passed, f"Release gate failed on {split}: {reasons} | failures={report.failures}"
    assert report.false_auto_guide == 0
    assert report.estimated_agent_minutes < report.baseline_agent_minutes


def test_release_gate_rejects_aggressive_model_with_mixed_intent_failures() -> None:
    tickets = load_tickets(DATASET_PATH, split="golden")
    provider = MockProvider("mock-aggressive-v1")
    report = run_eval(
        model_name=provider.model,
        tickets=tickets,
        classify_fn=lambda t: classifier.classify_ticket(t, provider),
        split_label="golden",
    )
    passed, reasons = report.check_gate(ReleaseGate())
    assert passed is False
    assert report.false_auto_guide > 0
    assert any("false_auto_guide" in r for r in reasons)


class _FakeHTTPResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self._raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> _FakeHTTPResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None


def test_providers_support_anthropic_gemini_ollama_and_empty_choices(monkeypatch: pytest.MonkeyPatch) -> None:
    ticket = load_tickets(DATASET_PATH, split="golden")[0]
    expected_payload = {"label": "안내", "evidence": ticket.message[:10], "confidence": 0.95}

    # 1. OpenAI-compatible empty choices must not raise IndexError
    with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse({"choices": [], "usage": {}})):
        openai_provider = OpenAICompatibleProvider(
            name="openai",
            model="gpt-4.1-mini",
            base_url="https://api.openai.com/v1",
            api_key="sk-test",
        )
        out = classifier.classify_ticket(ticket, openai_provider)
        assert out.predicted_label == "검토"
        assert out.fallback_reason == "invalid_json"

    # 2. Ollama must NOT send OpenAI-only strict json_schema envelope
    captured_bodies: list[dict[str, object]] = []

    def _capture_ollama(req: object, timeout: float = 15.0) -> _FakeHTTPResponse:
        body = json.loads(req.data.decode("utf-8"))  # type: ignore[attr-defined]
        captured_bodies.append(body)
        return _FakeHTTPResponse(
            {
                "choices": [{"message": {"content": json.dumps(expected_payload, ensure_ascii=False)}}],
                "usage": {"prompt_tokens": 50, "completion_tokens": 20},
            }
        )

    with patch("urllib.request.urlopen", side_effect=_capture_ollama):
        ollama_provider = build_provider("ollama", "qwen2.5:7b")
        out_ollama = classifier.classify_ticket(ticket, ollama_provider)
        assert out_ollama.predicted_label == "안내"
        assert captured_bodies[0]["response_format"] == {"type": "json_object"}
        assert "strict" not in json.dumps(captured_bodies[0])

    # 3. Anthropic provider via build_provider
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    anth = build_provider("anthropic", "claude-sonnet-4-5")
    assert isinstance(anth, AnthropicProvider)
    anth_raw = {
        "content": [{"type": "tool_use", "name": "ax_desk_classification", "input": expected_payload}],
        "stop_reason": "tool_use",
        "usage": {"input_tokens": 60, "output_tokens": 25},
    }
    with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(anth_raw)):
        out_anth = classifier.classify_ticket(ticket, anth)
        assert out_anth.predicted_label == "안내"
        assert out_anth.cost_usd > 0

    # 4. Gemini provider via build_provider
    monkeypatch.setenv("GEMINI_API_KEY", "gem-test")
    gem = build_provider("gemini", "gemini-2.5-flash")
    assert isinstance(gem, GeminiProvider)
    gem_raw = {
        "candidates": [
            {
                "content": {"parts": [{"text": json.dumps(expected_payload, ensure_ascii=False)}]},
                "finishReason": "STOP",
            }
        ],
        "usageMetadata": {"promptTokenCount": 55, "candidatesTokenCount": 20},
    }
    with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(gem_raw)):
        out_gem = classifier.classify_ticket(ticket, gem)
        assert out_gem.predicted_label == "안내"
        assert out_gem.cost_usd > 0
