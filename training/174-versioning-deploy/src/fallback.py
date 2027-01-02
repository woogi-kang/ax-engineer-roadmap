import time

import httpx
import ollama

from config import BACKUP_MODEL

QUESTION = [{"role": "user", "content": "비 오는 날 쇼핑몰 고객에게 보낼 인사말을 한 문장으로 써 줘요."}]
LAST_REPLY = "지금 답이 늦어지고 있어요. 잠시 뒤 다시 물어봐 주세요."


def ask_with_fallback(plans: list) -> str:
    start = time.perf_counter()
    for model, timeout in plans:
        try:
            client = ollama.Client(timeout=timeout)
            response = client.chat(model=model, messages=QUESTION, options={"temperature": 0, "seed": 7})
            seconds = time.perf_counter() - start
            return f"  [{model}, {seconds:.1f}초] {response.message.content}"
        except (ollama.ResponseError, httpx.TransportError, ConnectionError) as error:
            print(f"  {model} 실패: {type(error).__name__}")
    seconds = time.perf_counter() - start
    return f"  [정해 둔 문장, {seconds:.1f}초] {LAST_REPLY}"


print("== 큰 모델이 없을 때")
print(ask_with_fallback([("qwen3:14b", 60), (BACKUP_MODEL, 60)]))
print("== 모델이 0.5초 안에 답하지 못할 때")
print(ask_with_fallback([(BACKUP_MODEL, 0.5)]))
