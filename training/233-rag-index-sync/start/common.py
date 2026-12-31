import os
from datetime import date, datetime, timedelta, timezone

import ollama
import psycopg
from pgvector.psycopg import register_vector

# 연습용 비밀번호라 기본값으로 적었어요. 실제 서비스에서는 환경 변수로만 넣어요.
DSN = os.environ.get("HELP_DSN", "postgresql://postgres:help1234@localhost:5433/postgres")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "qwen3-embedding:0.6b")
CHAT_MODEL = "qwen3:4b-instruct-2507-q4_K_M"
KST = timezone(timedelta(hours=9))


def connect():
    """autocommit=True면 문장 하나가 끝날 때마다 저장해요."""
    conn = psycopg.connect(DSN, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    return conn


def embed(texts: list[str], model: str = EMBED_MODEL) -> list:
    if not texts:
        return []
    return ollama.embed(model=model, input=texts).embeddings


def today_kst() -> date:
    return datetime.now(KST).date()
