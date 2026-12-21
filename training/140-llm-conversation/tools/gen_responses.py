"""140강 README의 응답 칸을 실제로 실행해서 만들어요.

    uv run --with ollama tools/gen_responses.py

src/의 예제를 임시 폴더로 복사해 바꿔 가며 실행하고, 결과는 tools/out/140-NN.txt에만 저장해요.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run_variant(work: Path, name: str, old: str = "", new: str = "") -> str:
    code = (SRC / name).read_text(encoding="utf-8")
    if old:
        assert old in code, old
        code = code.replace(old, new)
    (work / name).write_text(code, encoding="utf-8")
    done = subprocess.run(["uv", "run", "--with", "ollama", name], capture_output=True, text=True, cwd=work)
    return (done.stdout + done.stderr).strip()


work = Path(tempfile.mkdtemp())
try:
    save("140-01", run_variant(work, "forget.py"))
    save("140-02", run_variant(work, "chat.py"))
    save("140-03", run_variant(work, "chat.py",
                               'history = [{"role": "system", "content": SYSTEM}]',
                               'history = [{"role": "system", "content": ""}]'))
    save("140-04", run_variant(work, "chat.py", "KEEP = 6", "KEEP = 2"))
    out = run_variant(work, "chat.py", '"role": "user", "content": text', '"role": "bot", "content": text')
    save("140-05", "`" + out.splitlines()[-1] + "`")
finally:
    shutil.rmtree(work)
