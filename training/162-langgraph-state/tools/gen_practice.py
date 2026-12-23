"""162강 실습 칸을 만들어요. 모델은 부르지 않고 규칙 함수로 분류해요.

    uv run --with langchain==1.7.0 tools/gen_practice.py
"""

from pathlib import Path

from practice_cells import build


def head(todo: str) -> str:
    """칸이 길어서 할 일을 코드 맨 위에도 적어요."""
    return f"# 할 일: {todo}\n# 여기서는 작은 LangGraph 흉내로 돌아요. 내 컴퓨터의 langgraph에서도 같은 코드가 돌아요.\n"


GRAPH = '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class ReviewState(TypedDict):
    review: str
    label: str
    reply: str


def classify(state: ReviewState) -> dict:
    # 모델 대신 낱말로 분류해요.
    good = "친절" in state["review"] or "고소" in state["review"]
    bad = "기다" in state["review"] or "좁아" in state["review"]
    if good and bad:
        return {"label": "섞임"}
    return {"label": "좋음" if good else "나쁨"}


def thank(state: ReviewState) -> dict:
    return {"reply": "좋은 리뷰 감사해요!"}


def apologize(state: ReviewState) -> dict:
    return {"reply": "불편을 드려 죄송해요."}


'''

WIRES = '''def route(state: ReviewState) -> str:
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
graph = builder.compile()

'''

COUNT = head("count 노드를 채워서 length에 글자 수를 담아요.") + '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class ReviewState(TypedDict):
    review: str
    label: str
    length: int


def classify(state: ReviewState) -> dict:
    # 모델 대신 낱말로 분류해요.
    return {"label": "나쁨" if "기다" in state["review"] else "좋음"}


def count(state: ReviewState) -> dict:
    # 여기서 리뷰의 글자 수를 length에 담아 돌려줘요.
    return {}


builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_node("count", count)
builder.add_edge(START, "classify")
builder.add_edge("classify", "count")
builder.add_edge("count", END)
graph = builder.compile()

print(graph.invoke({"review": "주문하고 20분을 기다렸어요."}))
'''

MIXED = head("섞임 리뷰가 mixed 노드로 가게 그래프를 고쳐요.") + GRAPH + '''def mixed(state: ReviewState) -> dict:
    return {"reply": "좋게 봐 주신 점은 지키고 아쉬운 점은 고칠게요."}


''' + WIRES + '''for review in ["직원분이 친절해요!", "20분을 기다렸어요.", "라떼는 고소한데 자리가 좁아요."]:
    result = graph.invoke({"review": review})
    print(result["label"], "→", result["reply"])
'''

STEPS = head("맨 아래 반복문이 '노드 이름 끝 돌려준 값'을 한 줄에 찍게 고쳐요.") + GRAPH + WIRES + '''for update in graph.stream({"review": "20분을 기다렸어요."}, stream_mode="updates"):
    print(update)
'''

CHAT = head("새 손님이 앞 손님의 주문을 듣지 않게 마지막 줄을 고쳐요.") + '''from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph


def chat(state: MessagesState) -> dict:
    # 모델 대신 규칙으로 답해요. 지금까지의 기록에서 주문을 찾아요.
    said = [m.content for m in state["messages"] if m.type == "human"]
    orders = [text for text in said if "주세요" in text]
    if "주세요" in said[-1]:
        reply = "네, 준비할게요."
    elif orders:
        reply = f"'{orders[-1]}'라고 하셨어요."
    else:
        reply = "아직 주문하신 내용이 없어요."
    return {"messages": [{"role": "assistant", "content": reply}]}


builder = StateGraph(MessagesState)
builder.add_node("chat", chat)
builder.add_edge(START, "chat")
graph = builder.compile(checkpointer=InMemorySaver())


def say(thread_id: str, text: str) -> None:
    config = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke({"messages": [{"role": "user", "content": text}]}, config)
    print(f"{text} → {result['messages'][-1].content} (기록 {len(result['messages'])}개)")


say("table-1", "라떼 한 잔 주세요.")
# 첫 손님이 나가고, 같은 자리에 새 손님이 앉았어요.
say("table-1", "방금 뭐 시켰죠?")
'''

BUGS = head("오타 두 개를 찾아 고쳐요.") + '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class ReviewState(TypedDict):
    review: str
    label: str
    reply: str


def classify(state: ReviewState) -> dict:
    return {"lable": "좋음"}


def thank(state: ReviewState) -> dict:
    return {"reply": "좋은 리뷰 감사해요!"}


def apologize(state: ReviewState) -> dict:
    return {"reply": "불편을 드려 죄송해요."}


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
graph = builder.compile()

print(graph.invoke({"review": "직원분이 친절해요!"}))
'''

DESK = head("sort_question만 고쳐서 5/5를 만들어요.") + '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class AskState(TypedDict):
    question: str
    topic: str
    answer: str


def sort_question(state: AskState) -> dict:
    # 모델 대신 낱말로 분류해요. 이 함수만 고쳐요.
    if "돌려" in state["question"]:
        return {"topic": "환불"}
    return {"topic": "주문"}


def order_desk(state: AskState) -> dict:
    return {"answer": "주문 담당"}


def refund_desk(state: AskState) -> dict:
    return {"answer": "환불 담당"}


def other_desk(state: AskState) -> dict:
    return {"answer": "매장 안내"}


def pick_desk(state: AskState) -> str:
    return {"주문": "order_desk", "환불": "refund_desk"}.get(state["topic"], "other_desk")


builder = StateGraph(AskState)
builder.add_node("sort_question", sort_question)
for desk in [order_desk, refund_desk, other_desk]:
    builder.add_node(desk.__name__, desk)
    builder.add_edge(desk.__name__, END)
builder.add_edge(START, "sort_question")
builder.add_conditional_edges("sort_question", pick_desk, ["order_desk", "refund_desk", "other_desk"])
graph = builder.compile()

# 왼쪽은 손님 문의, 오른쪽은 답해야 하는 담당이에요.
CASES = [
    ("아이스 라떼 두 잔 포장돼요?", "주문 담당"),
    ("케이크가 상해서 돈을 돌려받고 싶어요.", "환불 담당"),
    ("가게 앞에 주차할 수 있나요?", "매장 안내"),
    ("일요일에는 몇 시에 닫아요?", "매장 안내"),
    ("스콘 세 개 주문할게요.", "주문 담당"),
]
right = 0
for question, want in CASES:
    answer = graph.invoke({"question": question})["answer"]
    right += answer == want
    print("O" if answer == want else "X", question, "→", answer)
print(f"{right}/{len(CASES)}")
'''

CELLS = [
    {"id": "count", "page": 7, "part": "2 · 상태와 노드", "title": "글자 수를 세는 노드 채우기", "code": COUNT,
     "goal": "count 노드가 리뷰의 글자 수를 length에 담아 돌려주게 고쳐요. 세 키가 모두 보이면 수업 출력과 같아져요.",
     "answer": [("    return {}\n", '    return {"length": len(state["review"])}\n')],
     "wrong": {"숫자만 돌려줌": [("    return {}\n", '    return len(state["review"])\n')],
               "키 이름이 다름": [("    return {}\n", '    return {"lenght": len(state["review"])}\n')]}},
    {"id": "mixed", "page": 11, "part": "3 · 엣지와 분기", "title": "섞인 리뷰를 전용 노드로 보내기", "code": MIXED,
     "goal": "mixed 함수는 만들어 뒀는데 그래프에 없어요. 섞임 리뷰가 mixed 노드로 가게 노드, 고르는 함수, 갈 수 있는 이름 목록을 고쳐요.",
     "answer": [('        return "thank"\n', '        return "thank"\n    if state["label"] == "섞임":\n        return "mixed"\n'),
                ('builder.add_node("apologize", apologize)\n', 'builder.add_node("apologize", apologize)\nbuilder.add_node("mixed", mixed)\n'),
                ('["thank", "apologize"]', '["thank", "apologize", "mixed"]'),
                ('builder.add_edge("apologize", END)\n', 'builder.add_edge("apologize", END)\nbuilder.add_edge("mixed", END)\n')],
     "wrong": {"목록을 빠뜨림": [('        return "thank"\n', '        return "thank"\n    if state["label"] == "섞임":\n        return "mixed"\n'),
                          ('builder.add_node("apologize", apologize)\n', 'builder.add_node("apologize", apologize)\nbuilder.add_node("mixed", mixed)\n')],
               "노드를 빠뜨림": [('        return "thank"\n', '        return "thank"\n    if state["label"] == "섞임":\n        return "mixed"\n'),
                          ('["thank", "apologize"]', '["thank", "apologize", "mixed"]')],
               "고르는 함수를 안 고침": [('builder.add_node("apologize", apologize)\n', 'builder.add_node("apologize", apologize)\nbuilder.add_node("mixed", mixed)\n'),
                               ('["thank", "apologize"]', '["thank", "apologize", "mixed"]')]}},
    {"id": "steps", "page": 14, "part": "4 · 한 걸음씩 보기", "title": "노드가 끝날 때마다 진행 상황 찍기", "code": STEPS,
     "goal": "지금은 딕셔너리를 통째로 찍어요. 노드 이름, 끝, 노드가 돌려준 값을 한 줄에 찍게 반복문 안을 고쳐요. 노드 이름은 update의 키예요.",
     "answer": [("    print(update)", '    for node, change in update.items():\n        print(node, "끝", change)')],
     "wrong": {"키만 찍음": [("    print(update)", "    for node in update:\n        print(node)")],
               "values로 바꿈": [('stream_mode="updates"', 'stream_mode="values"')]}},
    {"id": "table", "page": 18, "part": "5 · 대화 기억", "title": "새 손님에게 앞 주문을 말하지 않기", "code": CHAT,
     "goal": "새 손님이 앞 손님의 주문을 들었어요. 새 손님의 기록이 2개에서 시작하게 마지막 줄을 고쳐요.",
     "answer": [('say("table-1", "방금 뭐 시켰죠?")', 'say("table-1-0002", "방금 뭐 시켰죠?")')],
     "wrong": {"두 줄을 같은 이름으로 바꿈": [('say("table-1", "라떼 한 잔 주세요.")', 'say("table-9", "라떼 한 잔 주세요.")'),
                                 ('say("table-1", "방금 뭐 시켰죠?")', 'say("table-9", "방금 뭐 시켰죠?")')]}},
    {"id": "bugs", "page": 22, "part": "6 · 비교와 오류", "title": "오타 두 개 찾기", "code": BUGS,
     "goal": "글자 하나씩 틀린 곳이 두 군데예요. 실행하고, KeyError에 찍힌 이름을 단서로 한 곳씩 고쳐요. label과 reply가 모두 보이면 끝이에요.",
     "answer": [('{"lable": "좋음"}', '{"label": "좋음"}'), ('return "thanks"', 'return "thank"')],
     "wrong": {"첫째만 고침": [('{"lable": "좋음"}', '{"label": "좋음"}')],
               "목록을 오타에 맞춤": [('{"lable": "좋음"}', '{"label": "좋음"}'), ('["thank", "apologize"]', '["thanks", "apologize"]')]}},
    {"id": "desk", "page": 25, "part": "7 · 실제 상황", "title": "엉뚱한 담당으로 간 문의 고치기", "code": DESK,
     "goal": "문의 두 개가 엉뚱한 담당으로 가요. sort_question만 고쳐서 5/5를 만들어요. 맞던 문의가 틀리지 않는지도 봐요.",
     "answer": [('    return {"topic": "주문"}\n', '    if "포장" in state["question"] or "주문" in state["question"]:\n        return {"topic": "주문"}\n    return {"topic": "기타"}\n')],
     "wrong": {"주차만 막음": [('    return {"topic": "주문"}\n', '    if "주차" in state["question"]:\n        return {"topic": "기타"}\n    return {"topic": "주문"}\n')],
               "모두 기타로 보냄": [('    return {"topic": "주문"}\n', '    return {"topic": "기타"}\n')]}},
]

if __name__ == "__main__":
    build(Path(__file__).resolve().parent.parent, "tools/gen_practice.py", CELLS)
