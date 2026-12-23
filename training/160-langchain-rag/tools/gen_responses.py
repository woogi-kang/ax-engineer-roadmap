"""160강 README의 응답 칸을 실제로 실행해서 만들어요.

RAG 4강의 vdb 컨테이너를 켜고 이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-postgres==0.0.19 --with "psycopg[binary]" tools/gen_responses.py

결과는 tools/out/160-NN.txt에만 저장해요.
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


def run(args: list[str]) -> str:
    done = subprocess.run(args, capture_output=True, text=True, cwd=SRC, timeout=600)
    return (done.stdout + done.stderr).strip("\n").rstrip()


save("160-01", run([sys.executable, "load.py"]))
save("160-02", run(["docker", "exec", "vdb", "psql", "-U", "postgres", "-c", r"\d lc_chunks"]))
save("160-03", run([sys.executable, "search.py"]))
save("160-04", run([sys.executable, "rag_chain.py"]))
save("160-12", run([sys.executable, "rag_safe.py"]))   # 05~11은 gen_slides_extra.py가 만들어요
