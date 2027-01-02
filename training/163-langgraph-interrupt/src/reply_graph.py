import json
from pathlib import Path
from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
POSTED = Path(__file__).resolve().parent / "posted.json"


class ReplyState(TypedDict):
    review: str
    reply: str
    approved: bool


def draft(state: ReplyState) -> dict:
    reply = model.invoke([
        {"role": "system", "content": "당신은 '우리 문구' 관리자예요. 답글은 해요체로, 두 문장만 써요. "
                                      "예: 오래 기다리게 해서 죄송해요. 출고가 늦어질 때는 문자로 바로 알려 드릴게요."},
        {"role": "user", "content": f"이 리뷰에 답글을 써 주세요.\n\n<review>\n{state['review']}\n</review>"},
    ])
    return {"reply": reply.content}


def review_by_admin(state: ReplyState) -> dict:
    # 그래프가 여기서 멈춰요. 관리자 화면에는 이 딕셔너리의 내용을 보여 줘요.
    decision = interrupt({"review": state["review"], "draft": state["reply"]})
    # 이어서 실행할 때 Command(resume=…)에 넣은 값이 decision에 들어와요.
    if decision["action"] == "edit":
        return {"reply": decision["reply"], "approved": True}
    return {"approved": decision["action"] == "approve"}


def post(state: ReplyState) -> dict:
    posted = json.loads(POSTED.read_text(encoding="utf-8")) if POSTED.exists() else []
    posted.append({"review": state["review"], "reply": state["reply"]})
    POSTED.write_text(json.dumps(posted, ensure_ascii=False, indent=2), encoding="utf-8")
    return {}


def after_review(state: ReplyState) -> str:
    if state["approved"]:
        return "post"
    return END


def build(checkpointer):
    builder = StateGraph(ReplyState)
    builder.add_node("draft", draft)
    builder.add_node("review_by_admin", review_by_admin)
    builder.add_node("post", post)
    builder.add_edge(START, "draft")
    builder.add_edge("draft", "review_by_admin")
    builder.add_conditional_edges("review_by_admin", after_review, ["post", END])
    builder.add_edge("post", END)
    return builder.compile(checkpointer=checkpointer)
