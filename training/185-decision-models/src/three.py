import ollama

from classify import LABELS, MODEL

response = ollama.systemone(
    model=MODEL,
    state="카드가 두 번 결제됐어요. 하나 취소해 주세요.",
    questions={
        "label": {
            "type": "choice",
            "instructions": "이 손님 문의는 어느 분류에 맞나요?",
            "criteria": LABELS,
        },
        "refund": {
            "type": "noul",
            "instructions": "손님이 돈을 돌려받고 싶어 하나요?",
        },
        "hurry": {
            "type": "score",
            "instructions": "얼마나 빨리 답해야 하나요?",
            "criteria": ["내일 답해도 돼요", "오늘 안에 답해요", "지금 바로 답해요"],
        },
    },
)
print("label ", response.answers["label"].choice, response.answers["label"].probabilities)
print("refund", response.answers["refund"].noul)
print("hurry ", response.answers["hurry"])
