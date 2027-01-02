# 프롬프트를 바꿀 때는 아래 두 줄을 함께 고치고 PR을 올려요.
CURRENT_PROMPT = "prompts/classify_v2.txt"  # 새로 배포할 버전
BASELINE_PROMPT = "prompts/classify_v1.txt"  # 지금까지 고객이 쓰던 버전
MIN_SCORE = 0.8  # 점수가 이보다 낮으면 실패로 끝나요
