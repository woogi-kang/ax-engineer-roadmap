"""LangSmith로 보내기 전에 전화번호를 가려요. 계정이 있을 때만 --env-file .env로 실행해요."""
from langchain.chat_models import init_chat_model
from langchain_core.tracers.langchain import LangChainTracer
from langsmith import Client
from langsmith.anonymizer import create_anonymizer

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
hide_phone = create_anonymizer([{"pattern": r"010-\d{4}-\d{4}", "replace": "<전화번호>"}])
MESSAGES = [
    {"role": "system", "content": "당신은 '우리 문구'의 방문 수령 예약 도우미예요. 해요체로 한 문장만 답해요."},
    {"role": "user", "content": "내일 오후 2시에 스탬프 방문 수령을 예약하고 싶어요. 010-1234-5678로 연락 주세요."},
]


def ask_hidden() -> str:
    client = Client(anonymizer=hide_phone)
    tracer = LangChainTracer(client=client)
    reply = model.invoke(MESSAGES, {"callbacks": [tracer]})
    client.flush()  # 뒤에서 보내던 기록을 마저 보낼 때까지 기다려요.
    return reply.content


if __name__ == "__main__":
    print(ask_hidden())
