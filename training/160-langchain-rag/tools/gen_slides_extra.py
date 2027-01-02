"""160강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력(gen_responses.py)과 따로 둬요.

load.py로 lc_chunks 테이블을 만들어 둔 뒤 이 폴더에서 실행해요. 테이블은 읽기만 하고 바꾸지 않아요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-postgres==0.0.19 --with "psycopg[binary]" tools/gen_slides_extra.py

결과는 tools/out/160-05.txt~160-11.txt에 저장돼요. 대화 모델은 호출하지 않고 임베딩 모델만 호출해요.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
sys.path.insert(0, str(SRC))


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def last_line(code):
    """The last line of the traceback that names the error (SQLAlchemy adds a '(Background on this error …)' line after it)."""
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=SRC, timeout=120, stdin=subprocess.DEVNULL)
    lines = [l for l in (done.stdout + done.stderr).strip().splitlines() if not l.startswith("(Background on this error")]
    start = max(i for i, l in enumerate(lines) if re.match(r"^[\w.]+(Error|Exception)\b", l))
    return "\n".join(l.replace("\t", "    ") for l in lines[start:])


def psql(sql):
    done = subprocess.run(["docker", "exec", "vdb", "psql", "-U", "postgres", "-c", sql], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).rstrip()


# 05 테이블을 만들기 전에 저장소를 열 때 (없는 테이블 이름으로 열어 봐요)
save("160-05", last_line("from store import PGVectorStore, engine, embeddings\n"
                         "PGVectorStore.create_sync(engine=engine, table_name='lc_not_made', embedding_service=embeddings)"))

# 06 vdb가 꺼진 것과 같은 상황 (아무도 없는 포트)
save("160-06", last_line("from langchain_postgres import PGEngine\n"
                         "engine = PGEngine.from_connection_string(url='postgresql+psycopg://postgres:shop1234@localhost:5999/postgres')\n"
                         "engine.init_vectorstore_table(table_name='lc_chunks', vector_size=1024)"))

# 07 넣은 줄을 psql로 읽어 보기
save("160-07", psql("SELECT source, no, left(content, 16) AS content, langchain_metadata FROM lc_chunks ORDER BY source, no LIMIT 4"))

from store import open_store  # noqa: E402

store = open_store()
retriever = store.as_retriever(search_kwargs={"k": 3})

# 08 리트리버의 종류와, 매뉴얼에 없는 질문에도 조각 세 개를 반환하는 모습
docs = retriever.invoke("선물 포장도 해 주나요?")
lines = [f">>> type(retriever).__name__\n'{type(retriever).__name__}'", '>>> retriever.invoke("선물 포장도 해 주나요?")']
lines += [f"Document {d.metadata['source']}#{d.metadata['no']}  {d.page_content[:24]}" for d in docs]
save("160-08", "\n".join(lines))

# 09 Document에 넣지 않은 꼬리표(title)로 걸렀을 때
found = store.similarity_search("스탬프 괜찮을까요?", k=2, filter={"title": "소재와 알레르기 안내"})
save("160-09", f'>>> store.similarity_search("스탬프 괜찮을까요?", k=2, filter={{"title": "소재와 알레르기 안내"}})\n{found}')

# 10 rag_chain.py가 모델에 보내는 human 메시지 (송장 번호 질문)
import rag_chain  # noqa: E402

question = "송장 번호는 어디서 봐요?"
docs = rag_chain.retriever.invoke(question)
text = "\n".join(f'<doc id="{d.metadata["source"]}#{d.metadata["no"]}">\n{d.page_content}\n</doc>' for d in docs)
filled = rag_chain.prompt.invoke({"docs": text, "question": question, "not_found": rag_chain.NOT_FOUND})
save("160-10", filled.to_messages()[1].content)

# 11 저장소만 InMemoryVectorStore로 바꿔서 같은 질문 (임베딩 모델만 호출해요)
from langchain_core.documents import Document  # noqa: E402
from langchain_core.vectorstores import InMemoryVectorStore  # noqa: E402

from chunks import all_chunks  # noqa: E402
from store import embeddings  # noqa: E402

memory = InMemoryVectorStore(embedding=embeddings)
memory.add_documents([Document(page_content=c["content"], metadata={"source": c["source"], "no": c["no"]}) for c in all_chunks()])
lines = ["질문: 송장 번호는 어디서 봐요?"]
for doc, score in memory.similarity_search_with_score("송장 번호는 어디서 봐요?", k=3):
    lines.append(f"  {score:.3f}  {doc.metadata['source']} {doc.metadata['no']}번  {doc.page_content[:30]}")
save("160-11", "\n".join(lines))
