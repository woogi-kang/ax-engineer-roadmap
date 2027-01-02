"""163강 README에 넣을 출력을 실제로 실행해서 받아요.

RAG 4강의 vdb 컨테이너를 켜고 이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_responses.py

결과는 tools/out/163-NN.txt에만 저장해요. src/posted.json은 끝나면 지워요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

COUNT_SQL = "SELECT thread_id, count(*) FROM checkpoints GROUP BY thread_id;"


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args: list[str]) -> str:
    done = subprocess.run(args, capture_output=True, text=True, cwd=SRC, timeout=900)
    return (done.stdout + done.stderr).strip("\n").rstrip()


def psql(*commands: str) -> str:
    args = ["docker", "exec", "vdb", "psql", "-U", "postgres"]
    for command in commands:
        args += ["-c", command]
    return run(args)


# 앞서 돌린 기록이 있으면 숫자가 달라지니 review-42 기록을 먼저 지워요. 테이블이 없을 때의 오류는 무시해요.
for table in ["checkpoint_writes", "checkpoint_blobs", "checkpoints"]:
    psql(f"DELETE FROM {table} WHERE thread_id = 'review-42';")

posted = SRC / "posted.json"
posted.unlink(missing_ok=True)

save("163-01", run([sys.executable, "run_memory.py"]))
save("163-02", posted.read_text(encoding="utf-8"))
save("163-03", run([sys.executable, "pitfall.py"]))
save("163-04", run([sys.executable, "pg_start.py"]))
save("163-05", run([sys.executable, "pg_resume.py"]))
save("163-06", psql(r"\dt checkpoint*", COUNT_SQL))
posted.unlink(missing_ok=True)
