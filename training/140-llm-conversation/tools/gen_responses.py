"""140강 README에 싣는 모델의 답을 실제로 실행해서 받아요.

    uv run --with ollama tools/gen_responses.py

src/의 예제를 임시 폴더로 복사해 바꿔 가며 실행하고, 결과는 tools/out/140-NN.txt에만 저장해요.
"""

import shutil
import os
import subprocess
import tempfile
from pathlib import Path

# uv 경고 줄이 결과에 섞이지 않게 이 두 변수를 빼고 실행해요.
CLEAN_ENV = {k: v for k, v in os.environ.items() if k not in ("UV_NATIVE_TLS", "VIRTUAL_ENV")}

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
    done = subprocess.run(["uv", "run", "--with", "ollama", name], capture_output=True, text=True, cwd=work, env=CLEAN_ENV)
    return (done.stdout + done.stderr).strip().replace(str(work), "~")


work = Path(tempfile.mkdtemp())
try:
    save("140-01", run_variant(work, "forget.py"))
    save("140-02", run_variant(work, "chat.py"))
    save("140-03", run_variant(work, "chat.py",
                               'history = [{"role": "system", "content": SYSTEM}]',
                               'history = [{"role": "system", "content": ""}]'))
    save("140-04", run_variant(work, "chat.py", "KEEP = 6", "KEEP = 2"))
    # 140-02와 같은 코드를 한 번 더 실행해요. temperature 0이어도 답이 달라지는지 봐요.
    save("140-10", run_variant(work, "chat.py"))
finally:
    shutil.rmtree(work)
