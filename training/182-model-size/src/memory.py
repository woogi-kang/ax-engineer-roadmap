"""모델이 쓸 메모리를 대략 계산해요. 실행: uv run memory.py"""

LAYERS = 36        # 모델의 층 수
KV_HEADS = 8       # 층마다 저장하는 키와 값의 묶음 수
HEAD_SIZE = 128    # 묶음 하나에 든 숫자의 개수
BYTES = 2          # 숫자 하나의 바이트 수
WEIGHTS_GB = 2.5   # ollama ls에 나온 SIZE


def context_gb(tokens):
    """컨텍스트 길이가 tokens개일 때 필요한 GB (키와 값을 모두 저장해서 2를 곱해요)"""
    return tokens * LAYERS * KV_HEADS * HEAD_SIZE * 2 * BYTES / 1_000_000_000


for tokens in [4096, 16384, 32768, 262144]:
    extra = context_gb(tokens)
    print(f"{tokens:>7}토큰: 컨텍스트 {extra:5.1f}GB + 가중치 {WEIGHTS_GB}GB = {extra + WEIGHTS_GB:5.1f}GB")
