"""Automated verification tests for Lab 05 (AX Desk v0.5 Local LLM Serving)."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

LAB_DIR = Path(__file__).resolve().parents[1]


def _load_target_module() -> ModuleType:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")
    module_path = LAB_DIR / target / "planner.py"
    spec = importlib.util.spec_from_file_location(f"lab05_{target}", module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


planner = _load_target_module()


@pytest.fixture
def llama_8b_q8():
    return planner.ModelSpec("Llama-3.1-8B-Q8", 8.0, 8, num_layers=32, num_kv_heads=8, head_dim=128)


@pytest.fixture
def llama_8b_q4():
    return planner.ModelSpec("Llama-3.1-8B-Q4", 8.0, 4, num_layers=32, num_kv_heads=8, head_dim=128)


@pytest.fixture
def gpu_8gb():
    return planner.GpuSpec("RTX 4060 8GB", vram_gb=8.0, memory_bandwidth_gb_s=272.0, compute_tflops_fp16=121.0, monthly_cost_usd=150.0)


@pytest.fixture
def gpu_24gb():
    return planner.GpuSpec("RTX 4090 24GB", vram_gb=24.0, memory_bandwidth_gb_s=1008.0, compute_tflops_fp16=330.0, monthly_cost_usd=450.0)


def test_8b_q8_ooms_on_8gb_gpu(llama_8b_q8, gpu_8gb) -> None:
    plan = planner.plan_vram(llama_8b_q8, gpu_8gb, seq_len=4096, concurrency=1)
    assert plan.fits is False
    assert plan.verdict == "OOM"
    assert plan.model_weights_gb == pytest.approx(8.80, abs=0.01)
    assert plan.kv_cache_gb == pytest.approx(0.54, abs=0.01)
    assert plan.headroom_gb < 0


def test_8b_q4_fits_single_user_on_8gb_but_ooms_at_4_concurrent(llama_8b_q4, gpu_8gb) -> None:
    single = planner.plan_vram(llama_8b_q4, gpu_8gb, seq_len=4096, concurrency=1)
    assert single.fits is True
    assert single.verdict == "FIT"

    concurrent = planner.plan_vram(llama_8b_q4, gpu_8gb, seq_len=4096, concurrency=4)
    assert concurrent.fits is False
    assert concurrent.verdict == "OOM"
    assert concurrent.kv_cache_gb == pytest.approx(2.15, abs=0.02)


def test_tight_verdict_above_85_percent_utilization(llama_8b_q4, gpu_8gb) -> None:
    # concurrency=2 => weights 4.40 + kv 1.07 + act 1.50 = 6.97 GB => 87.1% -> TIGHT
    plan = planner.plan_vram(llama_8b_q4, gpu_8gb, seq_len=4096, concurrency=2)
    assert plan.fits is True
    assert plan.verdict == "TIGHT"
    assert 85.0 < plan.utilization_pct <= 100.0


def test_invalid_quant_bits_raises_value_error(gpu_24gb) -> None:
    bad_model = planner.ModelSpec("Bad", 8.0, 6, num_layers=32, num_kv_heads=8, head_dim=128)
    with pytest.raises(ValueError):
        planner.plan_vram(bad_model, gpu_24gb)


def test_latency_returns_oom_violation_when_model_does_not_fit(llama_8b_q8, gpu_8gb) -> None:
    est = planner.estimate_latency(llama_8b_q8, gpu_8gb, prompt_tokens=1024, output_tokens=256, concurrency=1)
    assert est.meets_sla is False
    assert est.sla_violation_reason == "oom"


def test_latency_passes_sla_for_q4_and_fails_for_q8_at_4_concurrent_on_24gb(llama_8b_q4, llama_8b_q8, gpu_24gb) -> None:
    q4_est = planner.estimate_latency(
        llama_8b_q4, gpu_24gb, prompt_tokens=1024, output_tokens=256, concurrency=4, sla_max_latency_ms=3000.0
    )
    assert q4_est.meets_sla is True
    assert q4_est.sla_violation_reason is None
    assert q4_est.per_user_tps > 80.0
    assert q4_est.system_throughput_tps == pytest.approx(q4_est.per_user_tps * 4, rel=0.01)

    q8_est = planner.estimate_latency(
        llama_8b_q8, gpu_24gb, prompt_tokens=1024, output_tokens=256, concurrency=4, sla_max_latency_ms=3000.0
    )
    assert q8_est.meets_sla is False
    assert q8_est.sla_violation_reason == "latency_exceeded"
    assert q8_est.total_latency_ms > 3000.0


def test_tco_recommends_external_api_at_low_volume_and_self_hosted_above_break_even(gpu_24gb) -> None:
    low = planner.compare_tco(
        daily_requests=1_000,
        avg_input_tokens=1024,
        avg_output_tokens=256,
        api_input_per_1m_usd=2.50,
        api_output_per_1m_usd=10.00,
        gpu=gpu_24gb,
        gpu_count=1,
        monthly_ops_overhead_usd=500.0,
    )
    assert low.recommendation == "EXTERNAL_API"
    assert low.self_hosted_monthly_usd == pytest.approx(950.0, abs=0.01)
    assert low.monthly_savings_usd < 0
    assert low.break_even_daily_requests > 1_000

    at_break_even = planner.compare_tco(
        daily_requests=low.break_even_daily_requests,
        avg_input_tokens=1024,
        avg_output_tokens=256,
        api_input_per_1m_usd=2.50,
        api_output_per_1m_usd=10.00,
        gpu=gpu_24gb,
        gpu_count=1,
        monthly_ops_overhead_usd=500.0,
    )
    assert at_break_even.recommendation == "SELF_HOSTED"
    assert at_break_even.monthly_savings_usd >= 0


def test_tco_handles_zero_daily_requests_gracefully(gpu_24gb) -> None:
    zero = planner.compare_tco(
        daily_requests=0,
        avg_input_tokens=512,
        avg_output_tokens=128,
        api_input_per_1m_usd=2.50,
        api_output_per_1m_usd=10.00,
        gpu=gpu_24gb,
    )
    assert zero.monthly_requests == 0
    assert zero.external_api_monthly_usd == 0.0
    assert zero.cost_per_1k_self_hosted_usd == 0.0
    assert zero.recommendation == "EXTERNAL_API"
