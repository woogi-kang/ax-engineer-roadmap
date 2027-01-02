import ollama

MODEL = "d3:2b"
LABELS = {
    "배송": "배송 상태, 도착 예정일, 배송지 변경, 배송 지연이나 분실",
    "교환": "받은 물건을 다른 물건이나 새 물건으로 바꾸고 싶음",
    "결제": "결제 오류, 이중 결제, 환불, 영수증, 할인과 쿠폰",
    "기타": "위 셋에 해당하지 않는 문의",
}


def classify(text):
    """문의 하나를 분류하고 고른 분류, 그 확률, 선택지마다의 확률을 반환해요"""
    response = ollama.systemone(
        model=MODEL,
        state=text,
        questions={
            "label": {
                "type": "choice",
                "instructions": "이 손님 문의는 어느 분류에 맞나요?",
                "criteria": LABELS,
            }
        },
    )
    answer = response.answers["label"]
    return answer.choice, answer.probabilities[answer.choice], answer.probabilities


if __name__ == "__main__":
    for text in [
        "카드가 두 번 결제됐어요. 하나 취소해 주세요.",
        "라떼잔 시켰는데 에스프레소잔이 왔네요. 라떼잔으로 다시 주세요.",
        "배송이 너무 늦어서 그냥 취소하고 환불받을게요.",
        "무료 배송이라더니 배송비 3천 원이 청구됐네요.",
    ]:
        label, p, every = classify(text)
        print(text)
        print("  ", label, f"{p:.3f}", " ".join(f"{k} {v:.3f}" for k, v in every.items()))
