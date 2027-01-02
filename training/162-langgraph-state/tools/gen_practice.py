"""162강의 직접 해 보기(practice.json)를 만들어요. 모델을 호출하지 않고 낱말로 분류해요.

    uv run --with langchain==1.7.0 tools/gen_practice.py
"""

from pathlib import Path

from practice_cells import build


def head(todo: str) -> str:
    """코드가 길어서 할 일을 맨 위에도 적어요."""
    return f"# 할 일: {todo}\n# 브라우저에서는 LangGraph의 일부 기능만 옮긴 코드로 실행해요. 내 컴퓨터의 langgraph에서도 결과가 같아요.\n"


GRAPH = '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class ReviewState(TypedDict):
    review: str
    label: str
    reply: str


def classify(state: ReviewState) -> dict:
    # 모델 대신 낱말로 분류해요.
    good = "친절" in state["review"] or "튼튼" in state["review"]
    bad = "기다" in state["review"] or "느려" in state["review"]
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

COUNT = head("count 노드가 리뷰의 글자 수를 length로 반환하게 고치세요.") + '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class ReviewState(TypedDict):
    review: str
    label: str
    length: int


def classify(state: ReviewState) -> dict:
    # 모델 대신 낱말로 분류해요.
    return {"label": "나쁨" if "기다" in state["review"] else "좋음"}


def count(state: ReviewState) -> dict:
    # 리뷰의 글자 수를 length로 반환하세요.
    return {}


builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_node("count", count)
builder.add_edge(START, "classify")
builder.add_edge("classify", "count")
builder.add_edge("count", END)
graph = builder.compile()

print(graph.invoke({"review": "주문하고 일주일을 기다렸어요."}))
'''

MIXED = head("섞임으로 분류된 리뷰가 mixed 노드로 가게 고치세요.") + GRAPH + '''def mixed(state: ReviewState) -> dict:
    return {"reply": "좋은 점을 알려 주셔서 감사해요. 아쉬운 점은 확인해 볼게요."}


''' + WIRES + '''for review in ["상담원이 친절해요!", "일주일을 기다렸어요.", "스프링노트는 튼튼한데 배송이 너무 느려요."]:
    result = graph.invoke({"review": review})
    print(result["label"], "→", result["reply"])
'''

STEPS = head("노드 이름, '끝', 노드가 반환한 값을 한 줄에 출력하게 고치세요.") + GRAPH + WIRES + '''for update in graph.stream({"review": "일주일을 기다렸어요."}, stream_mode="updates"):
    print(update)
'''

CHAT = head("새 고객에게 앞 고객의 주문을 말하지 않게 마지막 줄을 고치세요.") + '''from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph


def chat(state: MessagesState) -> dict:
    # 모델 대신 규칙으로 답해요. 저장된 대화에서 주문을 찾아요.
    said = [m.content for m in state["messages"] if m.type == "human"]
    orders = [text for text in said if "주세요" in text]
    if "주세요" in said[-1]:
        reply = "네, 주문받았어요."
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


say("chat-1", "스프링노트 한 개 주세요.")
# 첫 번째 고객의 상담이 끝나고, 다른 고객이 상담을 시작했어요.
say("chat-1", "방금 뭐 주문했죠?")
'''

BUGS = head("잘못 적은 이름 두 개를 찾아 고치세요.") + '''from typing import TypedDict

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

print(graph.invoke({"review": "상담원이 친절해요!"}))
'''

DESK = head("sort_question만 고쳐서 문의 다섯 개를 모두 맞는 담당에게 보내세요.") + '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class AskState(TypedDict):
    question: str
    topic: str
    answer: str


def sort_question(state: AskState) -> dict:
    # 모델 대신 낱말로 분류해요. 이 함수만 고치세요.
    if "돌려" in state["question"]:
        return {"topic": "환불"}
    return {"topic": "주문"}


def order_desk(state: AskState) -> dict:
    return {"answer": "주문 담당"}


def refund_desk(state: AskState) -> dict:
    return {"answer": "환불 담당"}


def other_desk(state: AskState) -> dict:
    return {"answer": "이용 안내"}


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

# 왼쪽은 고객의 문의, 오른쪽은 답해야 하는 담당이에요.
CASES = [
    ("줄 없는 스프링노트 두 개 살 수 있어요?", "주문 담당"),
    ("스탬프가 깨져서 돈을 돌려받고 싶어요.", "환불 담당"),
    ("수령 창구 앞에 주차할 수 있나요?", "이용 안내"),
    ("일요일에는 몇 시에 닫아요?", "이용 안내"),
    ("지우개 세 개 주문할게요.", "주문 담당"),
]
right = 0
for question, want in CASES:
    answer = graph.invoke({"question": question})["answer"]
    right += answer == want
    print("O" if answer == want else "X", question, "→", answer)
print(f"{right}/{len(CASES)}")
'''

CELLS = [
    {"id": "count", "page": 7, "part": "2 · 상태와 노드", "title": "글자 수를 세는 노드 완성하기", "code": COUNT,
     "goal": "count 노드가 빈 딕셔너리를 반환해서 결과에 length가 없어요. 리뷰의 글자 수를 length로 반환하게 고쳐 보세요.",
     "answer": [("    return {}\n", '    return {"length": len(state["review"])}\n')],
     "wrong": {"숫자만 반환": [("    return {}\n", '    return len(state["review"])\n')],
               "키 이름이 다름": [("    return {}\n", '    return {"lenght": len(state["review"])}\n')]}},
    {"id": "mixed", "page": 11, "part": "3 · 엣지와 분기", "title": "섞임 리뷰를 처리하는 노드 추가하기", "code": MIXED,
     "goal": "mixed 함수만 만들어 두고 그래프에는 연결하지 않았어요. route, add_node, 갈 수 있는 노드의 목록, END로 가는 엣지를 고쳐서 섞임으로 분류된 리뷰를 mixed 노드로 보내 보세요.",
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
    {"id": "steps", "page": 14, "part": "4 · 한 걸음씩 보기", "title": "노드가 끝날 때마다 진행 상황 출력하기", "code": STEPS,
     "goal": "지금은 update 딕셔너리를 통째로 출력해요. 반복문 안을 고쳐 노드 이름, ‘끝’, 노드가 반환한 값을 한 줄에 출력해 보세요. 노드 이름은 update의 키에 있어요.",
     "answer": [("    print(update)", '    for node, change in update.items():\n        print(node, "끝", change)')],
     "wrong": {"키만 찍음": [("    print(update)", "    for node in update:\n        print(node)")],
               "values로 바꿈": [('stream_mode="updates"', 'stream_mode="values"')]}},
    {"id": "table", "page": 18, "part": "5 · 대화 기억", "title": "고객마다 대화 나누기", "code": CHAT,
     "goal": "두 번째 고객에게 첫 번째 고객의 주문을 말했어요. 두 번째 고객의 기록이 2개에서 시작하도록 마지막 줄을 고쳐 보세요.",
     "answer": [('say("chat-1", "방금 뭐 주문했죠?")', 'say("chat-2", "방금 뭐 주문했죠?")')],
     "wrong": {"두 줄을 같은 이름으로 바꿈": [('say("chat-1", "스프링노트 한 개 주세요.")', 'say("chat-9", "스프링노트 한 개 주세요.")'),
                                 ('say("chat-1", "방금 뭐 주문했죠?")', 'say("chat-9", "방금 뭐 주문했죠?")')]}},
    {"id": "bugs", "page": 22, "part": "6 · 비교와 오류", "title": "잘못 적은 이름 두 개 고치기", "code": BUGS,
     "goal": "이름을 잘못 적은 곳이 두 군데 있어요. 실행해서 KeyError에 나온 이름을 확인하고 한 곳씩 고쳐 보세요. 결과에 label과 reply가 모두 나오면 맞아요.",
     "answer": [('{"lable": "좋음"}', '{"label": "좋음"}'), ('return "thanks"', 'return "thank"')],
     "wrong": {"첫째만 고침": [('{"lable": "좋음"}', '{"label": "좋음"}')],
               "목록을 틀린 이름에 맞춤": [('{"lable": "좋음"}', '{"label": "좋음"}'), ('["thank", "apologize"]', '["thanks", "apologize"]')]}},
    {"id": "desk", "page": 25, "part": "7 · 실제 상황", "title": "다른 담당으로 간 문의 고치기", "code": DESK,
     "goal": "문의 다섯 개 중 두 개가 틀린 담당으로 가요. sort_question만 고쳐서 5/5를 만들어 보세요. 고친 뒤에는 원래 맞던 세 문의도 그대로 맞는지 확인해요.",
     "answer": [('    return {"topic": "주문"}\n', '    if "살 수" in state["question"] or "주문" in state["question"]:\n        return {"topic": "주문"}\n    return {"topic": "기타"}\n')],
     "wrong": {"주차만 막음": [('    return {"topic": "주문"}\n', '    if "주차" in state["question"]:\n        return {"topic": "기타"}\n    return {"topic": "주문"}\n')],
               "모두 기타로 보냄": [('    return {"topic": "주문"}\n', '    return {"topic": "기타"}\n')]}},
]

if __name__ == "__main__":
    build(Path(__file__).resolve().parent.parent, "tools/gen_practice.py", CELLS)
