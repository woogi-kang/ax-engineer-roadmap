from common import ask, load_manual

QUESTIONS = ["생일인 달에 할인이 있나요?", "섬 지역인데 배송비가 더 붙어요?"]

manual = load_manual()
everything = "\n\n".join(manual.values())

for q in QUESTIONS:
    prompt = f"""아래 매뉴얼만 보고 고객 질문에 답해 주세요. 매뉴얼에 없으면 모른다고 답해요.

<manual>
{everything}
</manual>

질문: {q}"""
    answer, tokens = ask(prompt)
    print("질문:", q)
    print("답:", answer)
    print(f"[읽은 토큰 {tokens}]")
    print()
