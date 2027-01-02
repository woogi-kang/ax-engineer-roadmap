from langchain.chat_models import init_chat_model

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

# 답이 끝날 때까지 기다리지 않고, 만들어지는 대로 조각(chunk)을 받아 화면에 출력해요.
for chunk in model.stream("형광펜, 스프링노트, 볼펜을 쉼표로 이어 한 줄로 적어 주세요."):
    print(repr(chunk.content), end=" ", flush=True)
print()
