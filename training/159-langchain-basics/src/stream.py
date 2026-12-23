from langchain.chat_models import init_chat_model

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

# 답이 다 만들어질 때까지 기다리지 않고, 생기는 대로 조각(chunk)을 받아 바로 보여 줘요.
for chunk in model.stream("아메리카노, 라떼, 레몬 에이드를 쉼표로 이어 한 줄로 적어 주세요."):
    print(repr(chunk.content), end=" ", flush=True)
print()
