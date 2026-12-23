"""모델이 쓸 메모리를 어림해요. 실행: uv run memory.py"""

LAYERS = 36        # 층 수
KV_HEADS = 8       # 층마다 있는 키·값 묶음 수
HEAD_SIZE = 128    # 묶음 하나의 숫자 개수
BYTES = 2          # 숫자 하나가 쓰는 바이트
WEIGHTS_GB = 2.5   # ollama ls의 SIZE


def context_gb(tokens):
    """컨텍스트 칸을 tokens개 잡을 때 드는 GB (키와 값이라 2를 곱해요)"""
    return tokens * LAYERS * KV_HEADS * HEAD_SIZE * 2 * BYTES / 1_000_000_000


for tokens in [4096, 16384, 32768, 262144]:
    extra = context_gb(tokens)
    print(f"{tokens:>7}칸: 컨텍스트 {extra:5.1f}GB + 가중치 {WEIGHTS_GB}GB = {extra + WEIGHTS_GB:5.1f}GB")
