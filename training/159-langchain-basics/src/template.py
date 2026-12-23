from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

# LLM 4강의 네 칸 프롬프트를 틀로 만들어요. {review}가 빈칸이에요.
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 카페 사장님을 돕는 리뷰 정리 담당이에요."),
    ("human", """[지시]
손님 리뷰를 좋음, 나쁨, 섞임 중 하나로 나눠요. 좋은 점과 나쁜 점이 함께 있으면 섞임이에요.

[자료]
<review>
{review}
</review>

[출력 형식]
분류: (좋음|나쁨|섞임)"""),
])

filled = prompt.invoke({"review": "라떼는 고소한데 자리가 너무 좁아요."})
print("채운 틀:", [m.type for m in filled.to_messages()])

chain = prompt | model  # 틀을 채운 결과를 그대로 모델에 넘겨요.
reviews = ["라떼는 고소한데 자리가 너무 좁아요.", "주문하고 20분을 기다렸어요.", "직원분이 친절해요!"]
replies = chain.batch([{"review": r} for r in reviews])  # 여러 개를 한 번에 보내요.
for i, review in enumerate(reviews):
    print(review, "→", replies[i].content.strip())
