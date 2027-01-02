"""171강 README의 출력을 실제로 실행해서 받아요.

RAG 4강의 vdb 컨테이너(chunks 테이블에 조각 18개)를 켜고 이 폴더에서 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic --with opentelemetry-sdk tools/gen_responses.py

결과는 tools/out/171-NN.txt에만 저장해요. src/requests.jsonl은 끝나면 지워요.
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
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC, timeout=900)
    return (done.stdout + done.stderr).strip("\n").rstrip()


log = SRC / "requests.jsonl"
log.unlink(missing_ok=True)
save("171-01", run("traced_rag.py"))
save("171-02", run("analyze.py"))
save("171-04", run("broken_answer.py"))
log.unlink(missing_ok=True)
