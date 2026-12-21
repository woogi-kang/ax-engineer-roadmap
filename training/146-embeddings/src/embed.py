import ollama

EMBED_MODEL = "qwen3-embedding:0.6b"

response = ollama.embed(model=EMBED_MODEL, input=["유모차는 1층 어디든 들어올 수 있어요."])
vector = response.embeddings[0]

print("숫자 개수:", len(vector))
print("앞 다섯 개:", vector[:5])
