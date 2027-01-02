"""148강 슬라이드에만 쓰는 출력을 실제로 받아요. README에 넣는 출력(gen_responses.py)과 따로예요.
store.py가 만든 chunks 테이블을 읽기만 해요. 테이블을 만들거나 고치지 않아요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector tools/gen_slides_extra.py

    148-10  psql의 \\d chunks와 앞 네 줄 (content는 앞 18글자, embedding은 vector_dims로)
    148-11  송장 번호 질문의 거리(<=>)와 1 - 거리 (2강·3강의 코사인 유사도와 맞춰 보기)
    148-12  enable_seqscan을 그대로 둔 EXPLAIN (줄이 18개일 때 PostgreSQL이 고르는 방법)
    148-13  docker ps로 본 vdb 컨테이너 (이름, 이미지, 포트)

있는 파일은 덮지 않아요. 다시 받으려면 그 파일을 지우고 돌려요.
"""

import subprocess
from pathlib import Path

import ollama
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
DSN = "postgresql://postgres:shop1234@localhost:5432/postgres"
EMBED_MODEL = "qwen3-embedding:0.6b"


def save(case_id: str, text: str) -> None:
    path = OUT / f"{case_id}.txt"
    if path.exists():
        print("있어서 건너뜀", case_id)
        return
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def psql(sql: str) -> str:
    done = subprocess.run(["docker", "exec", "-i", "vdb", "psql", "-U", "postgres"], input=sql, capture_output=True, text=True)
    return (done.stdout + done.stderr).strip("\n").rstrip()


if not (OUT / "148-10.txt").exists():
    save("148-10", psql("\\d chunks\nSELECT id, source, no, left(content, 18) AS content, vector_dims(embedding) AS dims FROM chunks ORDER BY id LIMIT 4;"))

if not (OUT / "148-11.txt").exists() or not (OUT / "148-12.txt").exists():
    question = "송장 번호는 어디서 봐요?"
    q = Vector(ollama.embed(model=EMBED_MODEL, input=question).embeddings[0])
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        rows = conn.execute(
            "SELECT source, no, embedding <=> %s AS distance, 1 - (embedding <=> %s) AS similarity FROM chunks ORDER BY distance LIMIT 3",
            (q, q),
        ).fetchall()
        out = [f"질문: {question}", "  거리   1-거리  조각"]
        out += [f"  {dist:.3f}  {sim:.3f}  {src} {no}번" for src, no, dist, sim in rows]
        save("148-11", "\n".join(out))
        plan = conn.execute("EXPLAIN SELECT id FROM chunks ORDER BY embedding <=> %s LIMIT 3", (q,)).fetchall()
        save("148-12", "\n".join(line[:100] + " …" if len(line) > 100 else line for (line,) in plan))

# 148-13  docker ps로 vdb 컨테이너 보기 (읽기만 해요)
if not (OUT / "148-13.txt").exists():
    done = subprocess.run(["docker", "ps", "--filter", "name=^vdb$", "--format", "table {{.Names}}\t{{.Image}}\t{{.Ports}}"], capture_output=True, text=True)
    save("148-13", done.stdout + done.stderr)
