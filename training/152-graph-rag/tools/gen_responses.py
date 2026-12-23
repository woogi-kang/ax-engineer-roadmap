"""152강 README의 응답 칸을 실제로 실행해서 만들어요.

README 1번처럼 neo4j 컨테이너(graph)를 켜고, 4강의 pgvector 컨테이너(vdb)도 켠 뒤 이 폴더에서 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic --with neo4j tools/gen_responses.py

src/의 예제를 임시 폴더로 복사해 바꿔 가며 실행하고, 결과는 tools/out/152-NN.txt에만 저장해요.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

# 규칙 두 개가 한 줄에 있어요. 152-06은 이 줄을 통째로 뺀 결과예요.
STRICT = "[사실]에 없는 말(안전하다, 괜찮다 같은 판단)은 쓰지 않아요. 표나 꾸밈 없이 세 문장 안으로 써요.\n"


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(cwd: Path, args: list[str], stdin: str = "") -> str:
    done = subprocess.run(args, input=stdin, capture_output=True, text=True, cwd=cwd)
    return (done.stdout + done.stderr).strip("\n").rstrip()


toy = (SRC / "toy.cypher").read_text(encoding="utf-8")
# 빈 그래프에서 시작해야 연습 결과가 README와 같아요.
run(SRC, ["docker", "exec", "graph", "cypher-shell", "-u", "neo4j", "-p", "cafe12345", "MATCH (n) DETACH DELETE n"])
save("152-01", run(SRC, ["docker", "exec", "-i", "graph", "cypher-shell", "-u", "neo4j", "-p", "cafe12345"], toy))
save("152-02", run(SRC, [sys.executable, "extract.py"]))
save("152-03", run(SRC, [sys.executable, "load.py"]))
save("152-04", run(SRC, [sys.executable, "graph_ask.py"]))
answers = run(SRC, [sys.executable, "graph_rag.py"]).split("\n\n질문: ")
for case_id, text in zip(("152-05", "152-15", "152-16"), answers):   # 우유, 견과류, 새우 질문
    save(case_id, text if text.startswith("질문: ") else "질문: " + text)
save("152-14", run(SRC, [sys.executable, "many_cards.py"]))   # 모델과 데이터베이스는 쓰지 않아요
hops = (SRC / "hops.cypher").read_text(encoding="utf-8")
save("152-17", run(SRC, ["docker", "exec", "-i", "graph", "cypher-shell", "-u", "neo4j", "-p", "cafe12345"], hops))
run(SRC, ["docker", "exec", "graph", "cypher-shell", "-u", "neo4j", "-p", "cafe12345",
          "MATCH (n) WHERE n.name IN ['초코 케이크', '초콜릿 크림', '생크림'] DETACH DELETE n"])

work = Path(tempfile.mkdtemp())
try:
    for path in SRC.glob("*.py"):
        shutil.copy(path, work / path.name)
    code = (work / "graph_rag.py").read_text(encoding="utf-8")
    assert STRICT in code
    (work / "graph_rag.py").write_text(code.replace(STRICT, ""), encoding="utf-8")
    loose = run(work, [sys.executable, "graph_rag.py"])
    loose = loose.split("\n\n질문: ")[0]   # 우유 질문만
    save("152-06", loose[loose.index("== 그래프 RAG =="):])
finally:
    shutil.rmtree(work)

bad = (
    "from neo4j import GraphDatabase\n"
    "with GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'wrong-pass')) as d:\n"
    "    d.execute_query('RETURN 1')\n"
)
lines = [line for line in run(SRC, [sys.executable, "-c", bad]).splitlines() if line.startswith("neo4j.exceptions")]
save("152-07", "`" + lines[-1][:160] + "`")
