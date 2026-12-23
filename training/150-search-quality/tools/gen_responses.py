"""150강 README의 응답 칸을 실제로 실행해서 만들어요.

4강의 pgvector 컨테이너(vdb)를 켜고, 이 폴더에서 실행해요. chunks 표가 없으면 store.py부터 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_responses.py

결과는 tools/out/150-NN.txt에만 저장해요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(name: str) -> str:
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC)
    return (done.stdout + done.stderr).strip()


def psql(sql: str) -> str:
    done = subprocess.run(["docker", "exec", "-i", "vdb", "psql", "-U", "postgres"], input=sql,
                          capture_output=True, text=True)
    return done.stdout.strip("\n").rstrip()  # 이미 켠 확장이라는 NOTICE는 stderr로 와서 빼요


save("150-01", run("filter.py"))
save("150-02", psql("CREATE EXTENSION IF NOT EXISTS pg_trgm;\n"
                    "SELECT source, no, round(word_similarity('스콘', content)::numeric, 2) AS score\n"
                    "FROM chunks ORDER BY score DESC LIMIT 3;"))
save("150-03", run("compare.py"))
save("150-04", run("rerank_demo.py"))
save("150-12", run("hybrid_rag.py"))   # 05~11은 gen_slides_extra.py가 만들어요
