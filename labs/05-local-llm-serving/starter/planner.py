"""Starter skeleton for Lab 05: AX Desk v0.5 Local LLM Serving Planner.

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 05-local-llm-serving/tests
"""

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


def plan_vram(
    model: ModelSpec,
    gpu: GpuSpec,
    *,
    seq_len: int = 4096,
    concurrency: int = 1,
) -> VramPlan:
    """Calculate VRAM breakdown and FIT/TIGHT/OOM verdict.

    TODO:
    1. Validate positive params_b, quant_bits in {4, 8, 16}, seq_len > 0, concurrency >= 1, gpu.vram_gib > 0.
    2. Compute:
       - model_weights_gb = model.params_b * (model.quant_bits / 8.0) * model.weight_overhead_factor
       - kv_cache_gb = (2 * model.num_layers * model.num_kv_heads * model.head_dim
                        * seq_len * concurrency * model.kv_bytes) / 1e9
       - total_required_gb = model_weights_gb + kv_cache_gb + model.activation_headroom_gb
       - available_vram_gb = gpu.vram_gib * 1024**3 / 1e9  (same 1e9-byte GB as the lines above)
    3. Compute headroom_gb, utilization_pct, fits, and verdict:
       - "OOM" if total_required_gb > available_vram_gb
       - "TIGHT" if utilization_pct > 85.0
       - "FIT" otherwise
    4. Round float fields to 2 decimal places.
    """
    raise NotImplementedError("Lab 05 starter TODO: implement plan_vram()")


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
    """Estimate TTFT, TPOT, throughput, and SLA pass/fail under concurrency.

    TODO:
    1. Validate prompt_tokens > 0, output_tokens > 0, concurrency >= 1, 0 < efficiency <= 1.0.
    2. Run plan_vram(model, gpu, seq_len=prompt_tokens + output_tokens, concurrency=concurrency).
       If not vram.fits, return LatencyEstimate with meets_sla=False and sla_violation_reason="oom".
    3. Estimate prefill TTFT (ms):
       prefill_flops = 2.0 * model.params_b * 1e9 * prompt_tokens * concurrency
       ttft_ms = (prefill_flops / (gpu.compute_tflops_fp16 * 1e12 * efficiency)) * 1000.0 + 15.0
    4. Estimate decode TPOT (ms):
       bytes_read_gb = vram.model_weights_gb + vram.kv_cache_gb
       contention = 1.0 + 0.04 * (concurrency - 1)
       tpot_ms = (bytes_read_gb / (gpu.memory_bandwidth_gb_s * efficiency)) * 1000.0 * contention
    5. Compute total_latency_ms, per_user_tps, system_throughput_tps, and SLA verdict.
    """
    raise NotImplementedError("Lab 05 starter TODO: implement estimate_latency()")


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
    """Compare monthly External API cost vs Self-Hosted GPU TCO and compute break-even volume.

    TODO:
    1. Validate non-negative daily_requests, positive token counts, gpu_count >= 1, days_per_month >= 1.
    2. Compute monthly_requests, external_api_monthly_usd, self_hosted_monthly_usd, monthly_savings_usd.
    3. Compute cost_per_1k_api_usd and cost_per_1k_self_hosted_usd.
       With zero monthly requests, cost_per_1k_self_hosted_usd is 0.0.
    4. Compute break_even_daily_requests using math.ceil and set recommendation to
       "SELF_HOSTED" if self_hosted_monthly_usd <= external_api_monthly_usd else "EXTERNAL_API".
    """
    raise NotImplementedError("Lab 05 starter TODO: implement compare_tco()")
