from common import ask

QUESTIONS = ["생일인 달에 할인이 있나요?", "섬 지역인데 배송비가 더 붙어요?"]

for q in QUESTIONS:
    answer, tokens = ask(f"우리 문구 고객 질문에 답해 주세요.\n질문: {q}")
    print("질문:", q)
    print("답:", answer)
    print(f"[읽은 토큰 {tokens}]")
    print()
