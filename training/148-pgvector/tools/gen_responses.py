"""148강 README의 출력 칸을 실제로 실행해서 만들어요.

먼저 README 1번처럼 pgvector 컨테이너(vdb)를 켜고, 이 폴더에서 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector tools/gen_responses.py

연습용 데이터베이스 toydb를 새로 만들어 SQL 장면을 찍고, src/의 store.py, search.py, explain.py를 차례로 실행해요.
결과는 tools/out/148-NN.txt에만 저장해요.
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


def sh(args: list[str], stdin: str = "") -> str:
    done = subprocess.run(args, input=stdin, capture_output=True, text=True, cwd=SRC)
    return (done.stdout + done.stderr).strip("\n").rstrip()


def psql(sql: str, db: str = "toydb") -> str:
    return sh(["docker", "exec", "-i", "vdb", "psql", "-U", "postgres", "-d", db], stdin=sql)


sh(["docker", "exec", "vdb", "psql", "-U", "postgres", "-c", "DROP DATABASE IF EXISTS toydb"])
sh(["docker", "exec", "vdb", "psql", "-U", "postgres", "-c", "CREATE DATABASE toydb"])

save("148-01", psql("SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name = 'vector';"))
save("148-02", psql("CREATE TABLE t (v vector(3));"))
save("148-03", psql((SRC / "toy.sql").read_text(encoding="utf-8")))
save("148-04", psql("INSERT INTO toy (name, v) VALUES ('틀림', '[1, 2]');"))
save("148-09", psql("SELECT name, v <-> '[0.88, 0.12, 0.02]' AS l2, v <=> '[0.88, 0.12, 0.02]' AS cosine FROM toy ORDER BY l2;"))

save("148-05", sh([sys.executable, "store.py"]))
save("148-06", sh([sys.executable, "search.py"]))
save("148-07", sh([sys.executable, "explain.py"]))

# Vector()로 감싸지 않고 리스트를 그대로 넘겼을 때의 오류
bad = (
    "import psycopg\n"
    "from pgvector.psycopg import register_vector\n"
    "with psycopg.connect('postgresql://postgres:cafe1234@localhost:5432/postgres') as conn:\n"
    "    register_vector(conn)\n"
    "    conn.execute('SELECT id FROM chunks ORDER BY embedding <=> %s LIMIT 1', ([0.1] * 1024,))\n"
)
lines = [line for line in sh([sys.executable, "-c", bad]).splitlines() if line.startswith("psycopg.errors")]
save("148-08", "`" + lines[-1] + "`")

sh(["docker", "exec", "vdb", "psql", "-U", "postgres", "-c", "DROP DATABASE IF EXISTS toydb"])
