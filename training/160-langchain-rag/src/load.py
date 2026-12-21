from langchain_core.documents import Document

from chunks import all_chunks
from store import make_table, open_store

make_table()
store = open_store()

docs = [
    Document(page_content=c["content"], metadata={"source": c["source"], "no": c["no"]})
    for c in all_chunks()
]
ids = store.add_documents(docs)  # 임베딩 만들기와 INSERT를 한 번에 해요.
print("넣은 조각:", len(ids))
print("첫 조각:", docs[0].metadata, docs[0].page_content[:30])
