from common import ask

QUESTIONS = ["생일인 달에 할인이 있나요?", "아기랑 가려는데 유모차 끌고 들어가도 돼요?"]

for q in QUESTIONS:
    answer, tokens = ask(f"우리 카페 손님 질문에 답해 주세요.\n질문: {q}")
    print("질문:", q)
    print("답:", answer)
    print(f"[읽은 토큰 {tokens}]")
    print()
