"""163강의 직접 해 보기(practice.json)를 만들어요. 모델과 DB는 쓰지 않아요.

    uv run --with langchain==1.7.0 tools/gen_practice.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "162-langgraph-state" / "tools"))

from practice_cells import build  # noqa: E402


def head(todo: str) -> str:
    """코드가 길어서 할 일을 맨 위에도 적어요."""
    return f"# 할 일: {todo}\n# 브라우저에서는 LangGraph를 간단히 흉내 낸 코드로 실행해요. 내 컴퓨터의 langgraph에서도 그대로 실행돼요.\n"


IMPORTS = '''from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


'''

REFUND = '''class RefundState(TypedDict):
    order: str
    amount: int
    approved: bool


def ask_admin(state: RefundState) -> dict:
    decision = interrupt({"order": state["order"], "amount": state["amount"]})
    return {"approved": decision["action"] == "approve"}


def refund(state: RefundState) -> dict:
    print(f"환불 처리: {state['order']} {state['amount']:,}원")
    return {}


def after_ask(state: RefundState) -> str:
    return "refund" if state["approved"] else END


def build(checkpointer):
    builder = StateGraph(RefundState)
    builder.add_node("ask_admin", ask_admin)
    builder.add_node("refund", refund)
    builder.add_edge(START, "ask_admin")
    builder.add_conditional_edges("ask_admin", after_ask, ["refund", END])
    builder.add_edge("refund", END)
    return builder.compile(checkpointer=checkpointer)


'''

STOP = head("admin_check가 관리자에게 상품과 개수를 보여 주고 멈추게 고쳐요.") + IMPORTS + '''class OrderState(TypedDict):
    order: str
    count: int
    approved: bool


def admin_check(state: OrderState) -> dict:
    # 지금은 확인 없이 승인해요. 여기서 멈추고 관리자의 결정을 받아요.
    return {"approved": True}


builder = StateGraph(OrderState)
builder.add_node("admin_check", admin_check)
builder.add_edge(START, "admin_check")
graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "order-31"}}

result = graph.invoke({"order": "지우개", "count": 40}, config)
if "__interrupt__" in result:
    print("관리자 화면:", result["__interrupt__"][0].value)
    print("다음 노드:", graph.get_state(config).next)
    result = graph.invoke(Command(resume={"action": "reject"}), config)
print("승인:", result["approved"])
'''

EDIT = head("관리자가 환불 금액을 바꿔서 승인할 수 있게 ask_admin을 고쳐요.") + IMPORTS + REFUND + '''graph = build(InMemorySaver())
config = {"configurable": {"thread_id": "refund-8"}}
graph.invoke({"order": "스탬프 2개", "amount": 13000}, config)

# 고객이 한 개는 그대로 쓰기로 해서, 관리자가 한 개 값만 환불해요.
result = graph.invoke(Command(resume={"action": "edit", "amount": 6500}), config)
print("승인:", result["approved"])
'''

SHARED = head("두 프로그램이 같은 저장소(DISK)를 쓰게 고쳐요.") + IMPORTS + REFUND + '''# 두 프로그램이 함께 쓰는 저장소예요. 강의에서는 PostgreSQL을 썼어요.
DISK = InMemorySaver()


def morning_program() -> None:
    graph = build(InMemorySaver())
    graph.invoke({"order": "스프링노트 2개", "amount": 9000}, {"configurable": {"thread_id": "refund-2"}})
    print("아침 프로그램: 환불 요청을 받고 끝났어요.")


def evening_program() -> None:
    graph = build(InMemorySaver())
    saved = graph.get_state({"configurable": {"thread_id": "refund-2"}})
    print("저녁 프로그램:", saved.values, saved.next)


morning_program()
evening_program()
'''

STOCK = head("재고를 한 번만 빼고, 관리자를 기다리는 동안에도 빠져 있게 고쳐요.") + IMPORTS + '''stock = {"지우개": 50}


class OrderState(TypedDict):
    count: int
    approved: bool


def reserve_and_wait(state: OrderState) -> dict:
    stock["지우개"] -= state["count"]  # 다른 고객이 먼저 사지 않게 미리 빼 둬요.
    decision = interrupt({"count": state["count"]})
    return {"approved": decision["action"] == "approve"}


builder = StateGraph(OrderState)
builder.add_node("reserve_and_wait", reserve_and_wait)
builder.add_edge(START, "reserve_and_wait")
graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "order-31"}}

graph.invoke({"count": 20}, config)
print("기다리는 동안 재고:", stock["지우개"])
graph.invoke(Command(resume={"action": "approve"}), config)
print("승인한 뒤 재고:", stock["지우개"])
'''

GUARD = head("기다리는 요청이 없으면 '기다리는 환불이 없어요'를 출력하고 끝내게 approve를 고쳐요.") + IMPORTS + REFUND + '''graph = build(InMemorySaver())
graph.invoke({"order": "지우개 1개", "amount": 3500}, {"configurable": {"thread_id": "refund-3"}})


def approve(thread_id: str) -> None:
    config = {"configurable": {"thread_id": thread_id}}
    # 승인을 보내기 전에 여기서 확인해요.
    graph.invoke(Command(resume={"action": "approve"}), config)
    print(f"{thread_id}: 승인했어요")


approve("refund-3")
approve("refund-3")  # 승인 버튼을 두 번 눌렀어요.
approve("refund-33")  # 요청 번호를 잘못 적었어요.
'''

INBOX = head("환불 요청 세 건이 모두 대기 목록에 남게 thread_id를 고쳐요.") + IMPORTS + REFUND + '''graph = build(InMemorySaver())

REQUESTS = [
    {"number": 101, "name": "민지", "order": "스탬프 1개", "amount": 6500},
    {"number": 102, "name": "도윤", "order": "스프링노트 2개", "amount": 9000},
    {"number": 103, "name": "민지", "order": "지우개 1개", "amount": 3500},
]


def thread_of(request: dict) -> str:
    return request["name"]


for request in REQUESTS:
    config = {"configurable": {"thread_id": thread_of(request)}}
    graph.invoke({"order": request["order"], "amount": request["amount"]}, config)

# 승인함: thread_id마다 기다리는 환불이 있는지 확인해요.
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
CHECK = "    # 승인을 보내기 전에 여기서 확인해요.\n"

CELLS = [
    {"id": "stop", "page": 7, "part": "2 · 노드에서 멈추기", "title": "주문 개수가 많으면 관리자에게 확인받기", "code": STOP,
     "goal": "admin_check에서 interrupt()로 order와 count를 넘기세요. 반환된 결정의 action이 approve일 때만 approved를 True로 정해요. 이 예제의 관리자는 거절하니, 맞게 고치면 ‘승인: False’가 나와요.",
     "answer": [('    return {"approved": True}\n', '    decision = interrupt({"order": state["order"], "count": state["count"]})\n    return {"approved": decision["action"] == "approve"}\n')],
     "wrong": {"결정을 안 봄": [('    return {"approved": True}\n', '    interrupt({"order": state["order"], "count": state["count"]})\n    return {"approved": True}\n')],
               "개수를 안 보냄": [('    return {"approved": True}\n', '    decision = interrupt({"order": state["order"]})\n    return {"approved": decision["action"] == "approve"}\n')]}},
    {"id": "edit", "page": 11, "part": "3 · 이어서 실행하기", "title": "환불 금액을 바꿔서 승인하기", "code": EDIT,
     "goal": "관리자가 금액을 바꿔 edit를 보냈는데 환불이 안 됐어요. action이 edit이면 결정에 적힌 금액으로 바꿔서 승인하도록 ask_admin을 고치세요.",
     "answer": [(ASK, ASK + '    if decision["action"] == "edit":\n        return {"amount": decision["amount"], "approved": True}\n')],
     "wrong": {"금액만 바꿈": [(ASK, ASK + '    if decision["action"] == "edit":\n        return {"amount": decision["amount"]}\n')],
               "승인만 함": [(ASK, ASK + '    if decision["action"] == "edit":\n        return {"approved": True}\n')]}},
    {"id": "shared", "page": 14, "part": "4 · 상태를 DB에 저장하기", "title": "다른 프로그램에서 환불 요청 찾기", "code": SHARED,
     "goal": "저녁 프로그램이 아침에 받은 환불 요청을 찾지 못해요. 두 프로그램이 InMemorySaver를 따로 만들지 않고 DISK를 함께 쓰게 고치세요.",
     "answer": [("def morning_program() -> None:\n    graph = build(InMemorySaver())", "def morning_program() -> None:\n    graph = build(DISK)"),
                ("def evening_program() -> None:\n    graph = build(InMemorySaver())", "def evening_program() -> None:\n    graph = build(DISK)")],
     "wrong": {"저녁만 고침": [("def evening_program() -> None:\n    graph = build(InMemorySaver())", "def evening_program() -> None:\n    graph = build(DISK)")]}},
    {"id": "stock", "page": 19, "part": "5 · 다시 실행되는 노드", "title": "재고가 두 번 빠지지 않게 노드 나누기", "code": STOCK,
     "goal": "지우개 20개를 주문했는데 재고가 40개 줄었어요. 관리자를 기다리는 동안에도, 승인한 뒤에도 재고가 30이 되게 노드를 나누세요.",
     "answer": SPLIT,
     "wrong": {"interrupt 뒤로 옮김": [('    stock["지우개"] -= state["count"]  # 다른 고객이 먼저 사지 않게 미리 빼 둬요.\n', ""),
                                  ('    decision = interrupt({"count": state["count"]})\n', '    decision = interrupt({"count": state["count"]})\n    stock["지우개"] -= state["count"]\n')]}},
    {"id": "guard", "page": 21, "part": "6 · 비교와 오류", "title": "두 번 누른 승인과 틀린 요청 번호 확인하기", "code": GUARD,
     "goal": "이미 끝난 환불도 또 승인했다고 나오고, 없는 번호는 KeyError가 나요. 승인을 보내기 전에 get_state(config)로 기다리는 요청인지 확인하세요. 기다리는 요청이 아니면 ‘번호: 기다리는 환불이 없어요’를 출력하고 함수를 끝내요.",
     "answer": [(CHECK, '    if not graph.get_state(config).next:\n        print(f"{thread_id}: 기다리는 환불이 없어요")\n        return\n')],
     "wrong": {"저장된 값만 봄": [(CHECK, '    if not graph.get_state(config).values:\n        print(f"{thread_id}: 기다리는 환불이 없어요")\n        return\n')]}},
    {"id": "inbox", "page": 24, "part": "7 · 환불 승인함", "title": "대기 목록에서 사라진 환불 요청 찾기", "code": INBOX,
     "goal": "환불 요청은 세 건인데 대기 목록에는 두 건만 나와요. 오류는 없어요. 세 건 모두 나오고 합계가 19,000원이 되게 thread_of를 고치세요.",
     "answer": [('    return request["name"]\n', '    return f"refund-{request[\'number\']}"\n')],
     "wrong": {"모두 같은 이름": [('    return request["name"]\n', '    return "refund"\n')]}},
]

if __name__ == "__main__":
    build(HERE.parent, "tools/gen_practice.py", CELLS)
