"""Runs this lesson's code for real and saves what it prints in tools/out/ (README and slides copy from there).

    uv run --with ollama --with pandas tools/gen_outputs.py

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
    """A copy of src-like folders (flat) and data/, the way ~/bulk-orders looks."""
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
    (OUT / f"{case_id}.txt").write_text(text.replace(str(box), "~/bulk-orders").rstrip() + "\n", encoding="utf-8")
    print("==", case_id, "exit", done.returncode, flush=True)
    return text


QUESTIONS = """업무 흐름을 전부 설명해 주세요.
단체 주문은 어디로 들어와요?
하루에 몇 건쯤 와요?
어제 처리한 주문 한 건을 처음부터 이야기해 주세요.
그다음에는요?
첫 답장은 얼마나 빨리 해요?
주문을 받으면 무엇을 어디에 적어요?
고객에게 다시 물어보는 일이 있어요?
고객이 빼먹는 일은 얼마나 자주 있어요?
혼자 정하지 못하고 다른 분께 여쭤보는 때가 있어요?
그런 주문은 얼마나 자주 와요?
최근에 거절한 주문이 있어요?
스탬프는 언제까지 받아요?
프로그램이 답하면 안 되는 질문이 있어요?
바꾸기, 취소, 불만은 누가 답해요?
적은 내용은 누가 받아요?
받은 분이 다시 묻는 일도 있어요?
답장 하나 쓰는 데 평균 몇 분 걸려요?
퀵은 몇 km까지 보내요?

"""
box = work("src")
run("210-01", box, "manager.py", stdin=QUESTIONS)
run("210-02", box, "baseline.py")
(OUT / "210-03.txt").write_text((box / "interview.md").read_text(encoding="utf-8"), encoding="utf-8")
