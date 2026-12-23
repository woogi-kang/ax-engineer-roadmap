# 새 프롬프트를 낼 때는 아래 두 줄을 함께 고치고 PR을 올려요.
CURRENT_PROMPT = "prompts/classify_v2.txt"  # 서비스가 쓸 새 판
BASELINE_PROMPT = "prompts/classify_v1.txt"  # 지금까지 쓰던 판. 새 판과 비교해요
MIN_SCORE = 0.8  # 이보다 낮으면 통과시키지 않아요
