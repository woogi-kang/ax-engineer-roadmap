"""162강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력(gen_responses.py)과 따로 둬요.

이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py

결과는 tools/out/162-05.txt~162-15.txt에 저장돼요. 기존 162-01~04는 건드리지 않아요.

- 162-05 4강 create_agent가 안에서 만든 그래프의 Mermaid 문법 (모델을 호출하지 않아요)
- 162-06 invoke로 받은 마지막 상태 전체 (좋은 리뷰, 모델 1번)
- 162-07 stream_mode="values"로 실행해 단계마다 받은 상태 전체 (좋은 리뷰, 모델 1번)
- 162-08 틀린 키 lable이 오류 없이 버려질 때 (모델 없이)
- 162-09 고르는 함수가 add_conditional_edges 목록에 없는 이름을 반환할 때 (모델 없이)
- 162-10 START에서 나가는 엣지가 없을 때 (모델 없이)
- 162-11 체크포인터가 있는데 thread_id 없이 실행할 때 (README 4절과 같은 대화 그래프, 모델 없이)
- 162-12 실제 상황: 문의를 분류해 담당 노드로 나누기 (모델 3번)
- 162-13 실제 상황: chat-1의 상담 기록 전체 (모델 2번)
- 162-14 stream_mode="updates"로 본 좋은 리뷰 (모델 1번, 162-07과 같은 입력)
- 162-15 틀린 키 lable을 고르는 함수가 읽으려다 멈출 때 (모델 없이)
"""

import io
import sys
import traceback
from contextlib import redirect_stdout
from pathlib import Path
from typing import TypedDict

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE.parent.parent / "161-langchain-agent" / "src"))

from langchain.agents import create_agent  # noqa: E402
from langchain.chat_models import init_chat_model  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.graph import END, START, MessagesState, StateGraph  # noqa: E402

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)


def need(case_id: str) -> bool:
    """이미 받은 출력은 다시 받지 않아요(모델을 호출하는 출력은 오래 걸려서요)."""
    if (OUT / f"{case_id}.txt").exists():
        print("있어서 건너뛰어요", case_id)
        return False
    return True


def save(case_id: str, text: str) -> None:
    path = OUT / f"{case_id}.txt"
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def last_line(error: Exception) -> str:
    """터미널에 출력되는 오류의 마지막 부분이에요(오류 줄과 LangGraph가 붙인 메모 줄)."""
    return "".join(traceback.format_exception_only(type(error), error)).strip()


# 162-05: 4강 에이전트의 그래프
from shop_tools import get_hours, get_price  # noqa: E402

agent = create_agent(model, tools=[get_price, get_hours])
if need("162-05"):
    save("162-05", agent.get_graph().draw_mermaid())

# 162-06, 162-07: 5강 리뷰 그래프의 상태
from review_graph import graph  # noqa: E402

if need("162-06"):
    save("162-06", repr(graph.invoke({"review": "상담원이 친절해요!"})))
for case_id, mode in [("162-07", "values"), ("162-14", "updates")]:
    if need(case_id):
        buf = io.StringIO()
        with redirect_stdout(buf):
            for chunk in graph.stream({"review": "상담원이 친절해요!"}, stream_mode=mode):
                print(chunk)
        save(case_id, buf.getvalue())


class ReviewState(TypedDict):
    review: str
    label: str
    reply: str


# 162-08: 상태에 없는 키 이름
def classify(state: ReviewState) -> dict:
    return {"lable": "좋음"}


builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_edge(START, "classify")
builder.add_edge("classify", END)
if need("162-08"):
    save("162-08", repr(builder.compile().invoke({"review": "상담원이 친절해요!"})))


# 162-09: 목록에 없는 이름
def classify(state: ReviewState) -> dict:
    return {"label": "좋음"}


def thank(state: ReviewState) -> dict:
    return {"reply": "좋은 리뷰 감사해요! 다음에도 예쁜 문구로 보답할게요."}


def apologize(state: ReviewState) -> dict:
    return {"reply": "죄송해요."}


def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thanks"
    return "apologize"


builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_node("thank", thank)
builder.add_node("apologize", apologize)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, ["thank", "apologize"])
builder.add_edge("thank", END)
builder.add_edge("apologize", END)
try:
    builder.compile().invoke({"review": "상담원이 친절해요!"})
except Exception as error:  # noqa: BLE001
    if need("162-09"):
        save("162-09", last_line(error))


# 162-15: 틀린 키 lable 뒤에 갈림길이 있을 때
def classify(state: ReviewState) -> dict:
    return {"lable": "좋음"}


def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thank"
    return "apologize"


builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_node("thank", thank)
builder.add_node("apologize", apologize)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, ["thank", "apologize"])
builder.add_edge("thank", END)
builder.add_edge("apologize", END)
try:
    builder.compile().invoke({"review": "상담원이 친절해요!"})
except Exception as error:  # noqa: BLE001
    if need("162-15"):
        save("162-15", last_line(error))

# 162-10: START 엣지 빠짐
builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_edge("classify", END)
try:
    builder.compile()
except Exception as error:  # noqa: BLE001
    if need("162-10"):
        save("162-10", last_line(error))

# 162-11: thread_id 빠짐 (README 4절과 같은 대화 그래프)
SYSTEM = {"role": "system", "content": "당신은 '우리 문구'의 주문 도우미예요. 해요체로 한 문장만 답해요. 대화 기록에 주문이 없으면 '아직 주문하신 내용이 없어요.'라고 답해요."}


def chat(state: MessagesState) -> dict:
    reply = model.invoke([SYSTEM] + state["messages"])
    return {"messages": [reply]}


builder = StateGraph(MessagesState)
builder.add_node("chat", chat)
builder.add_edge(START, "chat")
graph = builder.compile(checkpointer=InMemorySaver())
try:
    graph.invoke({"messages": [{"role": "user", "content": "스프링노트 한 개 주세요."}]})
except Exception as error:  # noqa: BLE001
    if need("162-11"):
        save("162-11", last_line(error))


# 162-12: 문의를 분류해 담당 노드로 나누기 (src/desk_graph.py)
if need("162-12"):
    from desk_graph import graph as desk_graph

    lines = []
    for question in ["줄 없는 스프링노트 두 개 살 수 있어요?", "어제 받은 스탬프가 깨져서 돈을 돌려받고 싶어요.", "수령 창구 앞에 주차할 수 있나요?"]:
        lines.append(f"문의: {question}")
        for update in desk_graph.stream({"question": question}, stream_mode="updates"):
            for node, change in update.items():
                lines.append(f"[{node}] {change}")
        lines.append("")
    save("162-12", "\n".join(lines))

# 162-13: 상담 기록 (chat-1 두 번 뒤 messages 전체)
config = {"configurable": {"thread_id": "chat-1"}}
if need("162-13"):
    graph.invoke({"messages": [{"role": "user", "content": "스프링노트 한 개랑 지우개 하나 주세요."}]}, config)
    result = graph.invoke({"messages": [{"role": "user", "content": "방금 뭐 주문했죠?"}]}, config)
    save("162-13", "\n".join(f"{n}. [{m.type}] {m.content}" for n, m in enumerate(result["messages"], start=1)))
