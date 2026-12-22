"""CLI benchmark script for Lab 05 (AX Desk v0.5): VRAM, SLA Latency, and TCO."""

from __future__ import annotations

from planner import GpuSpec, ModelSpec, compare_tco, estimate_latency, plan_vram  # type: ignore[import-not-found]


MODELS = [
    ModelSpec("Llama-3.1-8B (Q4)", 8.0, 4, num_layers=32, num_kv_heads=8, head_dim=128),
    ModelSpec("Llama-3.1-8B (Q8)", 8.0, 8, num_layers=32, num_kv_heads=8, head_dim=128),
    ModelSpec("Qwen2.5-32B (Q4)", 32.0, 4, num_layers=64, num_kv_heads=8, head_dim=128),
]

GPUS = [
    GpuSpec("RTX 4060 8GB", vram_gib=8.0, memory_bandwidth_gb_s=272.0, compute_tflops_fp16=121.0, monthly_cost_usd=150.0),
    GpuSpec("RTX 4090 24GB", vram_gib=24.0, memory_bandwidth_gb_s=1008.0, compute_tflops_fp16=330.0, monthly_cost_usd=450.0),
    GpuSpec("L40S 48GB", vram_gib=48.0, memory_bandwidth_gb_s=864.0, compute_tflops_fp16=362.0, monthly_cost_usd=1100.0),
]


def main() -> int:
    print("=== 1. VRAM Planning (seq_len=4096) ===")
    print("| 모델 | GPU | 동시요청 | 가중치(GB) | KV캐시(GB) | 여유(GB) | 총합(GB) | GPU 용량(GB) | 사용률 | 판정 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    scenarios = [
        (MODELS[0], GPUS[0], 1),
        (MODELS[0], GPUS[0], 4),
        (MODELS[0], GPUS[0], 6),
        (MODELS[1], GPUS[0], 1),
        (MODELS[0], GPUS[1], 4),
        (MODELS[1], GPUS[1], 4),
        (MODELS[2], GPUS[1], 4),
        (MODELS[2], GPUS[2], 4),
        (MODELS[2], GPUS[2], 8),
    ]
    for model, gpu, conc in scenarios:
        plan = plan_vram(model, gpu, seq_len=4096, concurrency=conc)
        print(
            f"| {model.name} | {gpu.name} | {conc} | {plan.model_weights_gb} | {plan.kv_cache_gb} "
            f"| {plan.activation_headroom_gb} | {plan.total_required_gb} | {plan.available_vram_gb} | {plan.utilization_pct}% | {plan.verdict} |"
        )

    print("\n=== 2. Concurrency & SLA Latency (prompt=1024, output=256, SLA<=3000ms) ===")
    print("| 모델 | GPU | 동시요청 | TTFT(ms) | TPOT(ms) | 총지연(ms) | 사용자당 tok/s | SLA |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    lat_scenarios = [
        (MODELS[0], GPUS[0], 1),
        (MODELS[0], GPUS[0], 4),
        (MODELS[0], GPUS[1], 4),
        (MODELS[1], GPUS[1], 4),
        (MODELS[2], GPUS[2], 4),
    ]
    for model, gpu, conc in lat_scenarios:
        est = estimate_latency(model, gpu, prompt_tokens=1024, output_tokens=256, concurrency=conc, sla_max_latency_ms=3000.0)
        verdict = "PASS" if est.meets_sla else f"FAIL ({est.sla_violation_reason})"
        print(
            f"| {model.name} | {gpu.name} | {conc} | {est.ttft_ms} | {est.tpot_ms} "
            f"| {est.total_latency_ms} | {est.per_user_tps} | {verdict} |"
        )

    print("\n=== 3. Build-vs-Buy TCO (RTX 4090 24GB + $500/mo ops vs External API $2.5/$10 per 1M) ===")
    print("| 일일 요청 | 월 요청 | 외부 API($/월) | 사내 GPU($/월) | 월 절감($) | 손익분기(건/일) | 권고 |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for daily in (1_000, 5_000, 10_000, 20_000):
        tco = compare_tco(
            daily_requests=daily,
            avg_input_tokens=1024,
            avg_output_tokens=256,
            api_input_per_1m_usd=2.50,
            api_output_per_1m_usd=10.00,
            gpu=GPUS[1],
            gpu_count=1,
            monthly_ops_overhead_usd=500.0,
        )
        print(
            f"| {tco.daily_requests:,} | {tco.monthly_requests:,} | ${tco.external_api_monthly_usd:,.2f} "
            f"| ${tco.self_hosted_monthly_usd:,.2f} | ${tco.monthly_savings_usd:,.2f} "
            f"| {tco.break_even_daily_requests:,} | {tco.recommendation} |"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
