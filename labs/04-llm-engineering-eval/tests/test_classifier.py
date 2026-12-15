"""Automated verification & Release Gate tests for Lab 04 (AX Desk v0.4)."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from types import ModuleType

import pytest

from shared.eval_runner import ReleaseGate, Ticket, load_tickets, run_eval
from shared.providers import MockProvider, ProviderResponse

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
