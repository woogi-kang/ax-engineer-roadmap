from typing import Literal, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)


class ReviewState(TypedDict):
    review: str
    label: str
    reply: str


class Label(BaseModel):
    label: Literal["좋음", "나쁨", "섞임"]


classifier = model.with_structured_output(Label)


def classify(state: ReviewState) -> dict:
    result = classifier.invoke(
        "쇼핑몰 리뷰를 좋음, 나쁨, 섞임 중 하나로 분류해요. 칭찬과 불만이 같이 있으면 섞임이에요.\n\n"
        f"<review>\n{state['review']}\n</review>"
    )
    return {"label": result.label}


def thank(state: ReviewState) -> dict:
    return {"reply": "좋은 리뷰 감사해요! 다음에도 예쁜 문구로 보답할게요."}


def apologize(state: ReviewState) -> dict:
    reply = model.invoke([
        {"role": "system", "content": "당신은 '우리 문구' 관리자예요. 답글은 해요체로, 두 문장만 써요. 예: 오래 기다리게 해서 죄송해요. 출고가 늦어질 때는 문자로 바로 알려 드릴게요."},
        {"role": "user", "content": f"이 리뷰에 사과하고 고칠 점 하나를 약속하는 답글을 써 주세요.\n\n<review>\n{state['review']}\n</review>"},
    ])
    return {"reply": reply.content}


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
graph = builder.compile()

if __name__ == "__main__":
    for review in ["상담원이 친절해요!", "주문하고 일주일을 기다렸어요.", "스프링노트는 튼튼한데 배송이 너무 느려요."]:
        result = graph.invoke({"review": review})
        print("리뷰:", result["review"])
        print("분류:", result["label"])
        print("답글:", result["reply"])
        print()
