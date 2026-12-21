"""149강 README의 응답 칸을 실제로 실행해서 만들어요.

4강의 pgvector 컨테이너(vdb)를 켜고, 이 폴더에서 실행해요. chunks 표가 없으면 store.py부터 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_responses.py

src/의 예제를 임시 폴더로 복사해 바꿔 가며 실행하고, 결과는 tools/out/149-NN.txt에만 저장해요.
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


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(work: Path, changes: list[tuple[str, str]]) -> str:
    code = (SRC / "rag.py").read_text(encoding="utf-8")
    for old, new in changes:
        assert old in code, old
        code = code.replace(old, new)
    (work / "rag.py").write_text(code, encoding="utf-8")
    done = subprocess.run([sys.executable, "rag.py"], capture_output=True, text=True, cwd=work)
    return (done.stdout + done.stderr).strip()


MAIN_QUESTIONS = '''        "와이파이 비밀번호는 어디서 봐요?",
        "생일인 달에 할인이 있나요?",
        "케이크를 어제 샀는데 오늘 바꿀 수 있어요?",
        "주차할 곳 있어요?",
'''

work = Path(tempfile.mkdtemp())
try:
    for f in ("search.py", "chunks.py"):
        shutil.copy(SRC / f, work / f)

    save("149-01", run(work, []))
    save("149-02", run(work, [
        ('- 자료에 답이 없으면 answer에 "{NOT_FOUND}"라고 쓰고 sources는 비워요.\n', ""),
        ("- 아래 [자료]만 보고 손님 질문에", "- 손님 질문에"),
        (MAIN_QUESTIONS, '        "주차할 곳 있어요?",\n'),
    ]))
    save("149-03", run(work, [
        (MAIN_QUESTIONS, '''        "강아지 데리고 2층 가도 돼요?",
        "토요일 저녁에 2층 전체 빌릴 수 있어요?",
        "귀리 우유로 바꾸면 돈 더 내요?",
'''),
    ]))
finally:
    shutil.rmtree(work)
