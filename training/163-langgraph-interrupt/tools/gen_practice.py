"""163강 실습 칸을 만들어요. 모델과 DB는 쓰지 않아요.

    uv run --with langchain==1.7.0 tools/gen_practice.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "162-langgraph-state" / "tools"))

from practice_cells import build  # noqa: E402


def head(todo: str) -> str:
    """칸이 길어서 할 일을 코드 맨 위에도 적어요."""
    return f"# 할 일: {todo}\n# 여기서는 작은 LangGraph 흉내로 돌아요. 내 컴퓨터의 langgraph에서도 같은 코드가 돌아요.\n"


IMPORTS = '''from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


'''

REFUND = '''class RefundState(TypedDict):
    order: str
    amount: int
    approved: bool


def ask_owner(state: RefundState) -> dict:
    decision = interrupt({"order": state["order"], "amount": state["amount"]})
    return {"approved": decision["action"] == "approve"}


def refund(state: RefundState) -> dict:
    print(f"환불 처리: {state['order']} {state['amount']:,}원")
    return {}


def after_ask(state: RefundState) -> str:
    return "refund" if state["approved"] else END


def build(checkpointer):
    builder = StateGraph(RefundState)
    builder.add_node("ask_owner", ask_owner)
    builder.add_node("refund", refund)
    builder.add_edge(START, "ask_owner")
    builder.add_conditional_edges("ask_owner", after_ask, ["refund", END])
    builder.add_edge("refund", END)
    return builder.compile(checkpointer=checkpointer)


'''

STOP = head("owner_check가 사장님께 주문과 개수를 보여 주고 멈추게 고쳐요.") + IMPORTS + '''class OrderState(TypedDict):
    order: str
    count: int
    approved: bool


def owner_check(state: OrderState) -> dict:
    # 지금은 묻지 않고 통과시켜요. 여기서 멈추고 사장님의 결정을 받아요.
    return {"approved": True}


builder = StateGraph(OrderState)
builder.add_node("owner_check", owner_check)
builder.add_edge(START, "owner_check")
graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "order-31"}}

result = graph.invoke({"order": "스콘", "count": 40}, config)
if "__interrupt__" in result:
    print("사장님 화면:", result["__interrupt__"][0].value)
    print("다음 노드:", graph.get_state(config).next)
    result = graph.invoke(Command(resume={"action": "reject"}), config)
print("승인:", result["approved"])
'''

EDIT = head("사장님이 환불 금액을 고쳐서 승인할 수 있게 ask_owner를 고쳐요.") + IMPORTS + REFUND + '''graph = build(InMemorySaver())
config = {"configurable": {"thread_id": "refund-8"}}
graph.invoke({"order": "케이크 2조각", "amount": 13000}, config)

# 한 조각은 이미 드셨어요. 사장님이 금액을 고쳐서 승인해요.
result = graph.invoke(Command(resume={"action": "edit", "amount": 6500}), config)
print("승인:", result["approved"])
'''

SHARED = head("두 프로그램이 같은 저장소(DISK)를 보게 고쳐요.") + IMPORTS + REFUND + '''# 프로그램 밖에 있는 저장소예요. 수업에서는 PostgreSQL이 이 자리에 있어요.
DISK = InMemorySaver()


def morning_program() -> None:
    graph = build(InMemorySaver())
    graph.invoke({"order": "라떼 2잔", "amount": 9000}, {"configurable": {"thread_id": "refund-2"}})
    print("아침 프로그램: 요청을 받고 끝났어요.")


def evening_program() -> None:
    graph = build(InMemorySaver())
    saved = graph.get_state({"configurable": {"thread_id": "refund-2"}})
    print("저녁 프로그램:", saved.values, saved.next)


morning_program()
evening_program()
'''

STOCK = head("재고를 한 번만 빼되, 사장님을 기다리는 동안에도 빠져 있게 고쳐요.") + IMPORTS + '''stock = {"스콘": 50}


class OrderState(TypedDict):
    count: int
    approved: bool


def reserve_and_wait(state: OrderState) -> dict:
    stock["스콘"] -= state["count"]  # 다른 손님에게 팔리지 않게 미리 빼 둬요.
    decision = interrupt({"count": state["count"]})
    return {"approved": decision["action"] == "approve"}


builder = StateGraph(OrderState)
builder.add_node("reserve_and_wait", reserve_and_wait)
builder.add_edge(START, "reserve_and_wait")
graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "order-31"}}

graph.invoke({"count": 20}, config)
print("기다리는 동안 재고:", stock["스콘"])
graph.invoke(Command(resume={"action": "approve"}), config)
print("승인한 뒤 재고:", stock["스콘"])
'''

GUARD = head("기다리는 건이 없으면 '기다리는 환불이 없어요'를 찍고 멈추게 approve를 고쳐요.") + IMPORTS + REFUND + '''graph = build(InMemorySaver())
graph.invoke({"order": "스콘 1개", "amount": 3500}, {"configurable": {"thread_id": "refund-3"}})


def approve(thread_id: str) -> None:
    config = {"configurable": {"thread_id": thread_id}}
    # 이어 가기 전에 여기서 확인해요.
    graph.invoke(Command(resume={"action": "approve"}), config)
    print(f"{thread_id}: 승인했어요")


approve("refund-3")
approve("refund-3")  # 버튼을 두 번 눌렀어요.
approve("refund-33")  # 번호를 잘못 눌렀어요.
'''

INBOX = head("환불 요청 세 건이 모두 대기 목록에 남게 thread_id를 고쳐요.") + IMPORTS + REFUND + '''graph = build(InMemorySaver())

REQUESTS = [
    {"number": 101, "name": "민지", "order": "케이크 1조각", "amount": 6500},
    {"number": 102, "name": "도윤", "order": "라떼 2잔", "amount": 9000},
    {"number": 103, "name": "민지", "order": "스콘 1개", "amount": 3500},
]


def thread_of(request: dict) -> str:
    return request["name"]


for request in REQUESTS:
    config = {"configurable": {"thread_id": thread_of(request)}}
    graph.invoke({"order": request["order"], "amount": request["amount"]}, config)

# 승인함: 겹치지 않는 thread_id마다 기다리는 환불을 찾아요.
total = 0
for thread_id in dict.fromkeys(thread_of(request) for request in REQUESTS):
    saved = graph.get_state({"configurable": {"thread_id": thread_id}})
    if saved.next:
        print("대기:", saved.values["order"], f"{saved.values['amount']:,}원")
        total += saved.values["amount"]
print(f"합계 {total:,}원")
'''

ASK = '    decision = interrupt({"order": state["order"], "amount": state["amount"]})\n'
SPLIT = [
    ('def reserve_and_wait(state: OrderState) -> dict:\n', 'def reserve(state: OrderState) -> dict:\n'),
    ('    decision = interrupt({"count": state["count"]})\n',
     '    return {}\n\n\ndef wait(state: OrderState) -> dict:\n    decision = interrupt({"count": state["count"]})\n'),
    ('builder.add_node("reserve_and_wait", reserve_and_wait)\nbuilder.add_edge(START, "reserve_and_wait")\n',
     'builder.add_node("reserve", reserve)\nbuilder.add_node("wait", wait)\nbuilder.add_edge(START, "reserve")\nbuilder.add_edge("reserve", "wait")\n'),
]
CHECK = "    # 이어 가기 전에 여기서 확인해요.\n"

CELLS = [
    {"id": "stop", "page": 7, "part": "2 · 멈추기", "title": "큰 주문은 사장님께 묻고 멈추기", "code": STOP,
     "goal": "owner_check에서 interrupt()로 order와 count를 넘기고, 돌려받은 결정의 action이 approve일 때만 approved를 True로 돌려줘요. 아래에서 사장님은 거절해요.",
     "answer": [('    return {"approved": True}\n', '    decision = interrupt({"order": state["order"], "count": state["count"]})\n    return {"approved": decision["action"] == "approve"}\n')],
     "wrong": {"결정을 안 봄": [('    return {"approved": True}\n', '    interrupt({"order": state["order"], "count": state["count"]})\n    return {"approved": True}\n')],
               "개수를 안 보냄": [('    return {"approved": True}\n', '    decision = interrupt({"order": state["order"]})\n    return {"approved": decision["action"] == "approve"}\n')]}},
    {"id": "edit", "page": 11, "part": "3 · 이어 가기", "title": "금액을 고쳐서 승인하기", "code": EDIT,
     "goal": "사장님이 edit을 골랐는데 환불이 안 됐어요. action이 edit이면 결정에 담긴 금액으로 바꾸고 승인하게 ask_owner를 고쳐요.",
     "answer": [(ASK, ASK + '    if decision["action"] == "edit":\n        return {"amount": decision["amount"], "approved": True}\n')],
     "wrong": {"금액만 돌려줌": [(ASK, ASK + '    if decision["action"] == "edit":\n        return {"amount": decision["amount"]}\n')],
               "승인만 함": [(ASK, ASK + '    if decision["action"] == "edit":\n        return {"approved": True}\n')]}},
    {"id": "shared", "page": 14, "part": "4 · DB에 저장", "title": "다른 프로그램에서도 보이게 저장하기", "code": SHARED,
     "goal": "저녁 프로그램이 아침에 받은 요청을 못 찾아요. 두 프로그램이 저마다 만든 메모리 대신 DISK를 쓰게 고쳐요.",
     "answer": [("def morning_program() -> None:\n    graph = build(InMemorySaver())", "def morning_program() -> None:\n    graph = build(DISK)"),
                ("def evening_program() -> None:\n    graph = build(InMemorySaver())", "def evening_program() -> None:\n    graph = build(DISK)")],
     "wrong": {"저녁만 고침": [("def evening_program() -> None:\n    graph = build(InMemorySaver())", "def evening_program() -> None:\n    graph = build(DISK)")]}},
    {"id": "stock", "page": 19, "part": "5 · 다시 실행 함정", "title": "재고가 두 번 빠지는 노드 나누기", "code": STOCK,
     "goal": "스콘 20개 주문인데 재고가 40개 빠졌어요. 기다리는 동안에도, 승인한 뒤에도 재고가 30이 되게 노드를 나눠요.",
     "answer": SPLIT,
     "wrong": {"interrupt 뒤로 옮김": [('    stock["스콘"] -= state["count"]  # 다른 손님에게 팔리지 않게 미리 빼 둬요.\n', ""),
                                  ('    decision = interrupt({"count": state["count"]})\n', '    decision = interrupt({"count": state["count"]})\n    stock["스콘"] -= state["count"]\n')]}},
    {"id": "guard", "page": 21, "part": "6 · 비교와 오류", "title": "두 번 누른 버튼과 잘못 누른 번호 막기", "code": GUARD,
     "goal": "두 번 누른 승인도 승인했다고 하고, 없는 번호는 KeyError로 멈춰요. get_state(config)로 기다리는 건이 있는지 먼저 봐요. 없으면 ‘번호: 기다리는 환불이 없어요’를 찍고 돌아가요.",
     "answer": [(CHECK, '    if not graph.get_state(config).next:\n        print(f"{thread_id}: 기다리는 환불이 없어요")\n        return\n')],
     "wrong": {"저장된 값만 봄": [(CHECK, '    if not graph.get_state(config).values:\n        print(f"{thread_id}: 기다리는 환불이 없어요")\n        return\n')]}},
    {"id": "inbox", "page": 24, "part": "7 · 실제 상황", "title": "사라진 환불 요청 찾기", "code": INBOX,
     "goal": "요청은 세 건인데 대기 목록에는 두 건만 있어요. 오류는 없어요. thread_of를 고쳐서 세 건, 합계 19,000원이 나오게 해요.",
     "answer": [('    return request["name"]\n', '    return f"refund-{request[\'number\']}"\n')],
     "wrong": {"모두 같은 이름": [('    return request["name"]\n', '    return "refund"\n')]}},
]

if __name__ == "__main__":
    build(HERE.parent, "tools/gen_practice.py", CELLS)
