from langchain.chat_models import init_chat_model

from config import BACKUP_MODEL

main = init_chat_model("ollama:qwen3:14b", temperature=0, seed=7)
backup = init_chat_model(f"ollama:{BACKUP_MODEL}", temperature=0, seed=7)
model = main.with_fallbacks([backup])

response = model.invoke("비 오는 날 쇼핑몰 고객에게 보낼 인사말을 한 문장으로 써 줘요.")
print(response.response_metadata["model"], "→", response.content)
