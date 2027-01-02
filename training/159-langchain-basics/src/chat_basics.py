from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

reply = model.invoke([
    SystemMessage("당신은 '우리 문구'의 주문 도우미예요. 해요체로 한 문장만 답해요."),
    HumanMessage("스프링노트를 소개해 주세요."),
])
print("종류:", type(reply).__name__)
print("답:", reply.content)
print("토큰:", reply.usage_metadata)
