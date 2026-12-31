"""Runs this lesson's code for real and saves what it prints in tools/out/ (README and slides copy from there).

    uv run --with ollama --with pydantic tools/gen_outputs.py

It works in a throwaway copy, so the lesson folder stays clean.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LESSON = HERE.parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def work(*folders):
    """A copy of src-like folders (flat) and data/, the way ~/cafe-orders looks."""
    box = Path(tempfile.mkdtemp())
    for name in folders:
        for f in (LESSON / name).iterdir():
            if f.is_file():
                shutil.copy(f, box / f.name)
    if (LESSON / "data").exists():
        shutil.copytree(LESSON / "data", box / "data")
    return box


def run(case_id, box, *args, stdin=""):
    done = subprocess.run([sys.executable, *args], cwd=box, input=stdin, capture_output=True, text=True)
    text = done.stdout + done.stderr
    (OUT / f"{case_id}.txt").write_text(text.replace(str(box), "~/cafe-orders").rstrip() + "\n", encoding="utf-8")
    print("==", case_id, "exit", done.returncode, flush=True)
    return text


box = work("src")
which = sys.argv[1:] or ["practice", "new", "cells"]
if "practice" in which:
    run("211-01", box, "compare.py")
if "cells" in which:  # what the model wrote in the two orders it accepted by mistake
    (box / "cells.py").write_text("""from extract import read_order
for text in ["16일 오전 10시 아메리카노 12잔이요.", "모레 케이크 한 판 오전에 찾을 수 있어요?"]:
    print(text, read_order(text).model_dump_json())
""", encoding="utf-8")
    run("211-03", box, "cells.py")
if "new" in which:
    run("211-02", box, "compare.py", "new")
