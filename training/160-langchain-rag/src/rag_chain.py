from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

from store import open_store

NOT_FOUND = "매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요."


class Answer(BaseModel):
    answer: str
    sources: list[str]


retriever = open_store().as_retriever(search_kwargs={"k": 3})
model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 '우리 문구'의 안내 도우미예요."),
    ("human", """[지시]
- 아래 [자료]만 보고 고객 질문에 해요체 두 문장 안으로 답해요.
- 답에 쓴 자료의 id를 sources에 모두 적어요. answer에는 고객에게 할 말만 써요.
- 자료에 답이 없으면 answer에 "{not_found}"라고 쓰고 sources는 비워요.

[자료]
{docs}

[질문]
{question}"""),
])
chain = prompt | model.with_structured_output(Answer)


def answer(question: str) -> Answer:
    docs = retriever.invoke(question)
    text = "\n".join(
        f'<doc id="{d.metadata["source"]}#{d.metadata["no"]}">\n{d.page_content}\n</doc>' for d in docs
    )
    return chain.invoke({"docs": text, "question": question, "not_found": NOT_FOUND})


if __name__ == "__main__":
    for question in ["송장 번호는 어디서 봐요?", "생일인 달에 할인이 있나요?",
                     "볼펜을 어제 받았는데 다른 색으로 바꿀 수 있어요?", "선물 포장도 해 주나요?"]:
        result = answer(question)
        print("질문:", question)
        print("답:", result.answer)
        print("출처:", ", ".join(result.sources) or "(없음)")
        print()
