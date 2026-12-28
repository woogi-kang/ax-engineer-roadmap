"""Runs this lesson's code for real and saves what it prints in tools/out/ (README and slides copy from there).

    uv run --with ollama --with pydantic --with pytest tools/gen_outputs.py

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
    (box / "pyproject.toml").write_text('[project]\nname = "cafe-orders"\nversion = "0.1.0"\n', encoding="utf-8")  # what uv init --bare leaves
    return box


def run(case_id, box, *args, stdin=""):
    done = subprocess.run([sys.executable, *args], cwd=box, input=stdin, capture_output=True, text=True)
    text = done.stdout + done.stderr
    (OUT / f"{case_id}.txt").write_text(text.replace(str(box), "~/cafe-orders").rstrip() + "\n", encoding="utf-8")
    print("==", case_id, "exit", done.returncode, flush=True)
    return text


box = work("start")
shutil.copy(LESSON / "src" / "test_decide.py", box)
run("212-01", box, "-m", "pytest", "-p", "no:cacheprovider")
fixed = work("src")
run("212-02", fixed, "-m", "pytest", "-p", "no:cacheprovider")
code = (fixed / "decide.py").read_text(encoding="utf-8")
(fixed / "decide.py").write_text(code.replace("total > LIMIT", "total >= LIMIT"), encoding="utf-8")
run("212-03", fixed, "-m", "pytest", "-p", "no:cacheprovider", "-q")
shutil.copy(LESSON.parent / "210-work-interview" / "src" / "manager.py", fixed)
shutil.copy(LESSON.parent / "210-work-interview" / "src" / "manager_card.md", fixed)
run("212-04", fixed, "manager.py", stdin="친절한 답장은 어떤 답장이에요?\n40개 주문에 시각이 빠져 있으면 누구에게 먼저 물어요?\n날짜가 이미 지난 주문이 오면 어떻게 해요?\n\n")
(OUT / "212-04.txt").write_text((fixed / "interview.md").read_text(encoding="utf-8").rstrip() + "\n", encoding="utf-8")
