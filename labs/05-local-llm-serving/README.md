# Lab 05 · AX Desk `v0.5` — 로컬 LLM 서빙, VRAM 설계 및 TCO 분석

> 대응 강의: [05강 · 오픈 모델과 로컬 LLM](https://axroadmap.com/ax/local/) (Tier 2 · Engineering Track)

## 목표

AX Desk의 민감 문의(외부 API 전송 불가)를 사내 GPU 서버에서 서빙하기 전에, **VRAM 용량(가중치 + KV 캐시 + 활성화 여유)**, **동시 요청 기준 SLA 지연(TTFT·TPOT)**, **외부 API 대비 Build-vs-Buy 손익분기점(TCO)**을 코드로 계산하고 검증한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **정확한 VRAM 용량 계산 (`plan_vram`)**
   - 가중치 용량(GB): `params_b * (quant_bits / 8) * weight_overhead_factor` (SI 기준 `10억 바이트 = 1GB`).
   - KV 캐시(GB): `(2 * num_layers * num_kv_heads * head_dim * seq_len * concurrency * kv_bytes) / 1e9`.
   - 활성화·워크스페이스 여유(`activation_headroom_gb`)를 더해 `total_required_gb`를 산출한다.
   - GPU 용량도 같은 단위로 바꾼다: `available_vram_gb = gpu.vram_gib * 1024**3 / 1e9`. 제품 이름의 8GB는 8GiB라서 8.59GB다. 실제 장비는 `nvidia-smi`가 보여 주는 MiB를 1024로 나눠 `vram_gib`에 넣는다.
   - `utilization_pct = total_required_gb / available_vram_gb * 100` 기준으로 판정한다:
     - `total_required_gb > available_vram_gb` → `fits=False`, `verdict="OOM"`
     - `utilization_pct > 85.0` → `fits=True`, `verdict="TIGHT"`
     - 그 외 → `fits=True`, `verdict="FIT"`
2. **동시성·SLA 지연 추정 (`estimate_latency`)**
   - 먼저 `plan_vram`으로 `seq_len = prompt_tokens + output_tokens` 기준 OOM 여부를 검사한다. OOM이면 `meets_sla=False`, `sla_violation_reason="oom"`을 반환한다.
   - 프리필(TTFT)은 GPU FP16 연산량(`compute_tflops_fp16 * efficiency`) 기준으로, 디코드(TPOT)는 메모리 대역폭(`memory_bandwidth_gb_s * efficiency`)과 배치 경합 계수(`1 + 0.04 * (concurrency - 1)`) 기준으로 산출한다.
   - `total_latency_ms = ttft_ms + tpot_ms * output_tokens`가 `sla_max_latency_ms` 이하일 때만 `meets_sla=True`로 판정한다.
3. **Build-vs-Buy TCO 및 손익분기점 (`compare_tco`)**
   - 일일 요청 수(`daily_requests`), 평균 입출력 토큰, 외부 API 단가(`$/1M tokens`), 사내 GPU 월 비용 + 운영 인건비(`monthly_ops_overhead_usd`)를 비교한다.
   - 외부 API 월 비용이 사내 운영 월 비용 이상이 되는 최소 일일 요청 수(`break_even_daily_requests`)를 올림 정수로 계산한다.
   - `self_hosted_monthly_usd <= external_api_monthly_usd`이면 `"SELF_HOSTED"`, 아니면 `"EXTERNAL_API"`를 권고한다.

## 실행 방법

레퍼런스 구현(`solution`)을 검증하고 VRAM, 동시성 SLA, TCO 표를 출력한다.

```bash
cd labs
pytest 05-local-llm-serving/tests
python3 05-local-llm-serving/solution/run_benchmark.py
```

직접 구현할 때는 `starter`의 TODO를 채우며 같은 테스트를 하나씩 통과시킨다. `labs` 폴더에서 실행한다.

```bash
AX_LAB_TARGET=starter pytest 05-local-llm-serving/tests
```
