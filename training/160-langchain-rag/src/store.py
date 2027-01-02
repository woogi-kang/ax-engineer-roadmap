from langchain_ollama import OllamaEmbeddings
from langchain_postgres import Column, PGEngine, PGVectorStore

# RAG 4강의 vdb 컨테이너를 그대로 써요. 주소 앞의 postgresql+psycopg는 "psycopg로 연결한다"는 뜻이에요.
CONN = "postgresql+psycopg://postgres:shop1234@localhost:5432/postgres"
TABLE = "lc_chunks"

engine = PGEngine.from_connection_string(url=CONN)
embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b")


def make_table() -> None:
    """테이블을 새로 만들어요. 검색할 때 거르기 쉽게 source와 no는 열로 따로 둬요."""
    engine.drop_table(TABLE)
    engine.init_vectorstore_table(
        table_name=TABLE,
        vector_size=1024,
        metadata_columns=[Column("source", "TEXT"), Column("no", "INTEGER")],
    )


def open_store() -> PGVectorStore:
    return PGVectorStore.create_sync(
        engine=engine, table_name=TABLE, embedding_service=embeddings, metadata_columns=["source", "no"]
    )
