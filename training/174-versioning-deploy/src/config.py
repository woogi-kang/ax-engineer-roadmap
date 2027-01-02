# 서비스가 쓰는 버전을 한곳에 적어요. 바꿀 때는 이 파일을 고쳐 PR을 올려요.
MODEL = "qwen3:4b-instruct-2507-q4_K_M"
MODEL_ID = "7d17a4cf14ec"  # 평가한 모델 파일의 ID
BACKUP_MODEL = MODEL  # 큰 모델이 실패하면 쓸 모델

STABLE_PROMPT = "v1"  # 지금 쓰는 버전
CANARY_PROMPT = "v2"  # 일부 고객에게 먼저 쓸 새 버전
