"""151강 README의 응답 칸을 실제로 실행해서 만들어요.

4강의 pgvector 컨테이너(vdb)를 켜고, 이 폴더에서 실행해요. chunks 표가 없으면 store.py부터 실행해요.
답 평가는 질문마다 모델을 두 번 불러서 오래 걸려요(클라우드 작업 컴퓨터에서 한 번에 6분쯤).

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_responses.py

src/의 예제를 임시 폴더로 복사해 바꿔 가며 실행하고, 결과는 tools/out/151-NN.txt에만 저장해요.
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

OLD = "- 답에 쓴 자료의 id를 sources에 모두 적어요.\n"
NEW = "- 답에 쓴 자료의 id를 sources에 모두 적어요. answer에는 손님에게 할 말만 쓰고 id는 적지 않아요.\n"


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(cwd: Path, name: str) -> str:
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=cwd)
    return (done.stdout + done.stderr).strip()


save("151-01", run(SRC, "eval_search.py"))
save("151-02", run(SRC, "eval_answer.py"))

work = Path(tempfile.mkdtemp())
try:
    for path in SRC.glob("*.py"):
        shutil.copy(path, work / path.name)
    code = (work / "rag.py").read_text(encoding="utf-8")
    assert OLD in code
    (work / "rag.py").write_text(code.replace(OLD, NEW), encoding="utf-8")
    save("151-03", run(work, "eval_answer.py"))
finally:
    shutil.rmtree(work)
