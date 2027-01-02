import ollama

EMBED_MODEL = "qwen3-embedding:0.6b"

response = ollama.embed(model=EMBED_MODEL, input=["제주와 섬 지역은 이틀 더 걸리고 배송비 3,000원이 더 붙어요."])
vector = response.embeddings[0]

print("숫자 개수:", len(vector))
print("앞 다섯 개:", vector[:5])
