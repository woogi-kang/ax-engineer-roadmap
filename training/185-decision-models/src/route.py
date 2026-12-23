from classify import classify

CUT = 0.8


def route(text):
    label, p, _ = classify(text)
    if p < CUT:
        return "직원 확인", label, p
    return label, label, p


if __name__ == "__main__":
    for text in [
        "주문한 원두가 아직도 안 왔어요. 언제 와요?",
        "컵이 깨져서 왔는데 바꾸지 말고 돈으로 돌려주세요.",
        "결제는 어제 했는데 아직 출발도 안 했네요.",
        "영업시간이 몇 시까지예요?",
    ]:
        box, label, p = route(text)
        print(f"[{box}] {label} {p:.3f} · {text}")
