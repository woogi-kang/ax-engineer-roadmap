from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
SYSTEM = {"role": "system", "content": "당신은 '우리 문구'의 주문 도우미예요. 해요체로 한 문장만 답해요. 대화 기록에 주문이 없으면 '아직 주문하신 내용이 없어요.'라고 답해요."}


def chat(state: MessagesState) -> dict:
    reply = model.invoke([SYSTEM] + state["messages"])
    return {"messages": [reply]}  # 앞의 메시지를 덮어쓰지 않고 뒤에 붙여요.


builder = StateGraph(MessagesState)
builder.add_node("chat", chat)
builder.add_edge(START, "chat")
graph = builder.compile(checkpointer=InMemorySaver())


def say(thread_id: str, text: str) -> None:
    config = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke({"messages": [{"role": "user", "content": text}]}, config)
    print(f"[{thread_id}] 고객: {text}")
    print(f"[{thread_id}] 도우미: {result['messages'][-1].content}  (기록 {len(result['messages'])}개)")


say("chat-1", "스프링노트 한 개랑 지우개 하나 주세요.")
say("chat-1", "방금 뭐 주문했죠?")
say("chat-2", "방금 뭐 주문했죠?")
