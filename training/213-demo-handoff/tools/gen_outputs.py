"""Runs this lesson's code for real and saves what it prints in tools/out/ (README and slides copy from there).

    uv run --with ollama --with pydantic --with pandas --with pytest tools/gen_outputs.py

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


CHOICES = "1\n1\n1\n\n\n\n\n2\n"


def typed(case_id):
    """A pipe does not show what was typed, so write the choices back after each prompt."""
    f = OUT / f"{case_id}.txt"
    parts = f.read_text(encoding="utf-8").split(" > ")
    text = parts[0] + "".join(" > " + c + part for c, part in zip(CHOICES.split("\n"), parts[1:]))
    f.write_text(text, encoding="utf-8")


box = work("start")
for name in ("demo.py", "effect.py"):
    shutil.copy(LESSON / "src" / name, box)
run("213-01", box, "demo.py", stdin=CHOICES)
typed("213-01")
(OUT / "213-02.txt").write_text((box / "bakery.txt").read_text(encoding="utf-8"), encoding="utf-8")
run("213-03", box, "effect.py")
shutil.copy(LESSON / "src" / "test_decide.py", box)
run("213-04", box, "-m", "pytest", "-p", "no:cacheprovider", "-q")
shutil.copy(LESSON / "src" / "decide.py", box)  # the code follows, the reply does not yet
run("213-07", box, "-m", "pytest", "-p", "no:cacheprovider", "-q")
new = work("src")
run("213-05", new, "-m", "pytest", "-p", "no:cacheprovider", "-q")
run("213-06", new, "demo.py", stdin=CHOICES)
typed("213-06")
