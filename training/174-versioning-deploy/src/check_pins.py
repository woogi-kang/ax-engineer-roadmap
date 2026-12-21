import sys

import ollama

from config import MODEL, MODEL_ID

installed = {}
for model in ollama.list().models:
    installed[model.model] = model.digest[:12]

print(f"설정: {MODEL} {MODEL_ID}")
if MODEL not in installed:
    print("멈춤: 이 이름의 모델이 없어요.")
    sys.exit(1)

print(f"설치: {MODEL} {installed[MODEL]}")
if installed[MODEL] != MODEL_ID:
    print("멈춤: 이름은 같은데 모델 파일이 달라요. 평가를 다시 돌린 뒤 MODEL_ID를 바꿔요.")
    sys.exit(1)
print("확인: 평가했던 그 모델 파일이에요.")
