from common import load_manual

QUESTIONS = ["생일인 달에 할인이 있나요?", "섬 지역인데 배송비가 더 붙어요?", "울릉도까지 배달되나요?"]

manual = load_manual()

for q in QUESTIONS:
    words = q.replace("?", "").split()
    scores = []
    for name, text in manual.items():
        hit = [w for w in words if w in text]
        scores.append((len(hit), name, hit))
    best = max(scores)
    print("질문:", q)
    if best[0] == 0:
        print("겹친 낱말이 있는 파일이 없어요.")
    else:
        print(f"가장 많이 겹친 파일: {best[1]} (겹친 낱말 {best[0]}개: {best[2]})")
    print()
