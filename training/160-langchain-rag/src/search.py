from store import open_store

store = open_store()

for question in ["송장 번호는 어디서 봐요?", "생일인 달에 할인이 있나요?", "울릉도까지 배달되나요?"]:
    print("질문:", question)
    for doc, distance in store.similarity_search_with_score(question, k=3):
        print(f"  {distance:.3f}  {doc.metadata['source']} {doc.metadata['no']}번  {doc.page_content[:30]}")
    print()

print("== 알레르기 안내에서만 ==")
for doc in store.similarity_search("스탬프 괜찮을까요?", k=2, filter={"source": "allergy.md"}):
    print(" ", doc.metadata, doc.page_content[:30])
