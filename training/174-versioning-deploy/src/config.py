# 서비스가 쓰는 판을 한곳에 적어요. 바꿀 때는 이 파일만 고쳐 PR을 올려요.
MODEL = "qwen3:4b-instruct-2507-q4_K_M"
MODEL_ID = "7d17a4cf14ec"  # ollama list의 ID. 내 컴퓨터 값으로 바꿔요
BACKUP_MODEL = MODEL  # 큰 모델이 안 될 때 쓸 모델

STABLE_PROMPT = "v1"  # 지금 모두가 쓰는 판
CANARY_PROMPT = "v2"  # 일부 손님에게 먼저 내보내는 새 판
CANARY_PERCENT = 50  # 새 판을 받는 손님 비율(0이면 되돌리기). 실제로는 5~10에서 시작해요
