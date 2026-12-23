import time

import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

# 클라우드 모델 단가(달러, 100만 토큰당). Anthropic 가격 페이지, 2026-12-22 확인. 쓰기 전에 다시 확인해요.
PRICES = {
    "Haiku 5.5": {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01},
    "Sonnet 5.5": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
    "Opus 5.5": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
}

LOG: list[dict] = []  # 호출마다 한 줄씩 쌓아요


def ask(system: str, user: str, label: str, num_predict: int | None = None) -> str:
    """모델에 한 번 묻고, 토큰 수와 걸린 시간을 LOG에 남겨요."""
    options = {"temperature": 0, "seed": 7}
    if num_predict:
        options["num_predict"] = num_predict  # 답 토큰 수의 상한
    start = time.perf_counter()
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        options=options,
    )
    LOG.append({
        "label": label,
        "input": response.prompt_eval_count,
        "output": response.eval_count,
        "seconds": time.perf_counter() - start,
        "prompt_seconds": response.prompt_eval_duration / 1e9,  # 입력을 읽는 데 걸린 시간
    })
    return response.message.content


def cost(input_tokens: int, output_tokens: int, model: str) -> float:
    """토큰 수를 클라우드 모델 단가로 바꿔요(달러)."""
    price = PRICES[model]
    return (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000
