"""Reference production implementation for Lab 05: AX Desk v0.5 Local LLM Serving Planner."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    name: str
    params_b: float
    quant_bits: int
    num_layers: int
    num_kv_heads: int
    head_dim: int
    kv_bytes: int = 2
    weight_overhead_factor: float = 1.10
    activation_headroom_gb: float = 1.50


@dataclass(frozen=True)
class GpuSpec:
    name: str
    vram_gib: float  # "8GB" on the box is 8 GiB. Use nvidia-smi MiB / 1024 for a real card.
    memory_bandwidth_gb_s: float
    compute_tflops_fp16: float
    monthly_cost_usd: float


@dataclass(frozen=True)
class VramPlan:
    model_weights_gb: float
    kv_cache_gb: float
    activation_headroom_gb: float
    total_required_gb: float
    available_vram_gb: float
    headroom_gb: float
    utilization_pct: float
    fits: bool
    verdict: str  # "FIT" | "TIGHT" | "OOM"


@dataclass(frozen=True)
class LatencyEstimate:
    concurrency: int
    ttft_ms: float
    tpot_ms: float
    total_latency_ms: float
    per_user_tps: float
    system_throughput_tps: float
    meets_sla: bool
    sla_violation_reason: str | None  # "oom" | "latency_exceeded" | None


@dataclass(frozen=True)
class TcoComparison:
    daily_requests: int
    monthly_requests: int
    external_api_monthly_usd: float
    self_hosted_monthly_usd: float
    monthly_savings_usd: float
    cost_per_1k_api_usd: float
    cost_per_1k_self_hosted_usd: float
    break_even_daily_requests: int
    recommendation: str  # "EXTERNAL_API" | "SELF_HOSTED"


VALID_QUANT_BITS = {4, 8, 16}
BYTES_PER_GIB = 1024**3


def plan_vram(
    model: ModelSpec,
    gpu: GpuSpec,
    *,
    seq_len: int = 4096,
    concurrency: int = 1,
) -> VramPlan:
    """Calculate VRAM breakdown and FIT/TIGHT/OOM verdict."""
    if model.params_b <= 0:
        raise ValueError("params_b must be positive")
    if model.quant_bits not in VALID_QUANT_BITS:
        raise ValueError(f"quant_bits must be one of {sorted(VALID_QUANT_BITS)}, got {model.quant_bits}")
    if seq_len <= 0:
        raise ValueError("seq_len must be positive")
    if concurrency < 1:
        raise ValueError("concurrency must be >= 1")
    if gpu.vram_gib <= 0:
        raise ValueError("gpu.vram_gib must be positive")

    model_weights_gb = model.params_b * (model.quant_bits / 8.0) * model.weight_overhead_factor
    kv_cache_gb = (
        2
        * model.num_layers
        * model.num_kv_heads
        * model.head_dim
        * seq_len
        * concurrency
        * model.kv_bytes
    ) / 1e9
    activation_gb = model.activation_headroom_gb
    total_required_gb = model_weights_gb + kv_cache_gb + activation_gb
    # Weights and KV cache are counted in 1e9-byte GB, so convert the GPU capacity to the same unit.
    available_vram_gb = gpu.vram_gib * BYTES_PER_GIB / 1e9
    headroom_gb = available_vram_gb - total_required_gb
    utilization_pct = (total_required_gb / available_vram_gb) * 100.0
    fits = total_required_gb <= available_vram_gb

    if not fits:
        verdict = "OOM"
    elif utilization_pct > 85.0:
        verdict = "TIGHT"
    else:
        verdict = "FIT"

    return VramPlan(
        model_weights_gb=round(model_weights_gb, 2),
        kv_cache_gb=round(kv_cache_gb, 2),
        activation_headroom_gb=round(activation_gb, 2),
        total_required_gb=round(total_required_gb, 2),
        available_vram_gb=round(available_vram_gb, 2),
        headroom_gb=round(headroom_gb, 2),
        utilization_pct=round(utilization_pct, 2),
        fits=fits,
        verdict=verdict,
    )


def estimate_latency(
    model: ModelSpec,
    gpu: GpuSpec,
    *,
    prompt_tokens: int = 1024,
    output_tokens: int = 256,
    concurrency: int = 1,
    sla_max_latency_ms: float = 3000.0,
    efficiency: float = 0.65,
) -> LatencyEstimate:
    """Estimate TTFT, TPOT, throughput, and SLA pass/fail under concurrency."""
    if prompt_tokens <= 0 or output_tokens <= 0:
        raise ValueError("prompt_tokens and output_tokens must be positive")
    if concurrency < 1:
        raise ValueError("concurrency must be >= 1")
    if not (0.0 < efficiency <= 1.0):
        raise ValueError("efficiency must be in (0.0, 1.0]")

    vram = plan_vram(
        model,
        gpu,
        seq_len=prompt_tokens + output_tokens,
        concurrency=concurrency,
    )
    if not vram.fits:
        return LatencyEstimate(
            concurrency=concurrency,
            ttft_ms=0.0,
            tpot_ms=0.0,
            total_latency_ms=0.0,
            per_user_tps=0.0,
            system_throughput_tps=0.0,
            meets_sla=False,
            sla_violation_reason="oom",
        )

    prefill_flops = 2.0 * model.params_b * 1e9 * prompt_tokens * concurrency
    effective_flops = gpu.compute_tflops_fp16 * 1e12 * efficiency
    ttft_ms = (prefill_flops / effective_flops) * 1000.0 + 15.0

    bytes_read_gb = vram.model_weights_gb + vram.kv_cache_gb
    effective_bw_gb_s = gpu.memory_bandwidth_gb_s * efficiency
    contention = 1.0 + 0.04 * (concurrency - 1)
    tpot_ms = (bytes_read_gb / effective_bw_gb_s) * 1000.0 * contention

    total_latency_ms = ttft_ms + tpot_ms * output_tokens
    per_user_tps = 1000.0 / tpot_ms
    system_throughput_tps = per_user_tps * concurrency
    meets_sla = total_latency_ms <= sla_max_latency_ms
    reason = None if meets_sla else "latency_exceeded"

    return LatencyEstimate(
        concurrency=concurrency,
        ttft_ms=round(ttft_ms, 2),
        tpot_ms=round(tpot_ms, 2),
        total_latency_ms=round(total_latency_ms, 2),
        per_user_tps=round(per_user_tps, 2),
        system_throughput_tps=round(system_throughput_tps, 2),
        meets_sla=meets_sla,
        sla_violation_reason=reason,
    )


def compare_tco(
    *,
    daily_requests: int,
    avg_input_tokens: int,
    avg_output_tokens: int,
    api_input_per_1m_usd: float,
    api_output_per_1m_usd: float,
    gpu: GpuSpec,
    gpu_count: int = 1,
    monthly_ops_overhead_usd: float = 500.0,
    days_per_month: int = 30,
) -> TcoComparison:
    """Compare monthly External API cost vs Self-Hosted GPU TCO and compute break-even volume."""
    if daily_requests < 0:
        raise ValueError("daily_requests must be >= 0")
    if avg_input_tokens <= 0 or avg_output_tokens <= 0:
        raise ValueError("avg_input_tokens and avg_output_tokens must be positive")
    if gpu_count < 1 or days_per_month < 1:
        raise ValueError("gpu_count and days_per_month must be >= 1")

    monthly_requests = daily_requests * days_per_month
    cost_per_request_api = (
        (avg_input_tokens / 1_000_000.0) * api_input_per_1m_usd
        + (avg_output_tokens / 1_000_000.0) * api_output_per_1m_usd
    )
    external_api_monthly = monthly_requests * cost_per_request_api
    self_hosted_monthly = gpu.monthly_cost_usd * gpu_count + monthly_ops_overhead_usd
    monthly_savings = external_api_monthly - self_hosted_monthly

    cost_per_1k_api = cost_per_request_api * 1000.0
    cost_per_1k_self = (
        (self_hosted_monthly / monthly_requests) * 1000.0 if monthly_requests > 0 else 0.0
    )
    break_even_daily = (
        math.ceil(self_hosted_monthly / (cost_per_request_api * days_per_month))
        if cost_per_request_api > 0
        else 0
    )
    recommendation = (
        "SELF_HOSTED" if self_hosted_monthly <= external_api_monthly else "EXTERNAL_API"
    )

    return TcoComparison(
        daily_requests=daily_requests,
        monthly_requests=monthly_requests,
        external_api_monthly_usd=round(external_api_monthly, 2),
        self_hosted_monthly_usd=round(self_hosted_monthly, 2),
        monthly_savings_usd=round(monthly_savings, 2),
        cost_per_1k_api_usd=round(cost_per_1k_api, 4),
        cost_per_1k_self_hosted_usd=round(cost_per_1k_self, 4),
        break_even_daily_requests=break_even_daily,
        recommendation=recommendation,
    )
