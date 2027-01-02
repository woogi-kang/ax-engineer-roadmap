"""142강 README에 넣는 출력을 실제로 실행해서 만들어요.

    uv run --with ollama --with pydantic tools/gen_responses.py

src/의 예제를 임시 폴더로 복사해 바꿔 가며 실행하고, 결과는 tools/out/142-NN.txt에만 저장해요.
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
WITH = ["uv", "run", "--with", "ollama", "--with", "pydantic"]


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(work: Path, name: str) -> str:
    done = subprocess.run(WITH + [name], capture_output=True, text=True, cwd=work, env=CLEAN_ENV)
    return (done.stdout + done.stderr).strip().replace(str(work), "~")


work = Path(tempfile.mkdtemp())
try:
    for f in ("plain.py", "order.py"):
        shutil.copy(SRC / f, work / f)

    plain = run(work, "plain.py")
    save("142-01", plain)
    save("142-05", "`" + plain.splitlines()[-1] + "`")

    (work / "schema.py").write_text(
        "import json\nfrom order import Order\n"
        "print(json.dumps(Order.model_json_schema(), ensure_ascii=False, indent=2))\n",
        encoding="utf-8",
    )
    save("142-02", run(work, "schema.py"))
    save("142-03", run(work, "order.py"))

    code = (work / "order.py").read_text(encoding="utf-8")
    line = "            format=Order.model_json_schema(),\n"
    assert line in code
    (work / "order.py").write_text(code.replace(line, ""), encoding="utf-8")
    save("142-04", run(work, "order.py"))
finally:
    shutil.rmtree(work)
