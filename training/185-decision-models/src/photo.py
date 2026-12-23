import base64

import ollama

MODEL = "d3:2b"


def yes(path, question):
    """그림을 보고 예일 확률을 돌려줘요"""
    with open(path, "rb") as f:
        image = base64.b64encode(f.read()).decode()
    response = ollama.systemone(
        model=MODEL,
        state="손님이 보낸 그림이에요.",
        images=[image],
        questions={"q": {"type": "noul", "instructions": question}},
    )
    return response.answers["q"].noul


if __name__ == "__main__":
    for path, question in [
        ("img/box_ok.png", "상자가 찢어지거나 구멍이 났나요?"),
        ("img/box_torn.png", "상자가 찢어지거나 구멍이 났나요?"),
        ("img/receipt_cafe.png", "환불이 끝났다는 표시가 있나요?"),
        ("img/receipt_refund.png", "환불이 끝났다는 표시가 있나요?"),
    ]:
        print(f"{yes(path, question):.3f} {path} · {question}")
