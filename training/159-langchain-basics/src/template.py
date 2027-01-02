from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

# LLM API와 프롬프팅 4강의 프롬프트를 템플릿으로 만들어요. {review} 자리에 리뷰가 들어가요.
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 쇼핑몰 관리자를 돕는 리뷰 정리 담당이에요."),
    ("human", """[지시]
고객 리뷰를 좋음, 나쁨, 섞임 중 하나로 나눠요. 좋은 점과 나쁜 점이 함께 있으면 섞임이에요.

[자료]
<review>
{review}
</review>

[출력 형식]
분류: (좋음|나쁨|섞임)"""),
])

filled = prompt.invoke({"review": "스프링노트는 튼튼한데 배송이 너무 느려요."})
print("채운 템플릿:", [m.type for m in filled.to_messages()])

chain = prompt | model  # 템플릿에 리뷰를 채운 다음 모델에 넘겨요.
reviews = ["스프링노트는 튼튼한데 배송이 너무 느려요.", "주문하고 일주일을 기다렸어요.", "상담원이 친절해요!"]
replies = chain.batch([{"review": r} for r in reviews])  # 리뷰 세 개를 한 번에 보내요.
for i, review in enumerate(reviews):
    print(review, "→", replies[i].content.strip())
