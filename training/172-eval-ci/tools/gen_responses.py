"""172강 README의 응답 칸을 실제로 실행해서 만들어요.

이 폴더에서 실행해요. project 폴더를 임시 폴더로 복사해서 돌려요(172-02는 config.py를 바꿔요).

    uv run --with ollama --with pydantic tools/gen_responses.py

결과는 tools/out/172-NN.txt에만 저장해요.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(script: str, current_prompt: str | None = None) -> str:
    work = Path(tempfile.mkdtemp(prefix="eval-")) / "project"
    shutil.copytree(HERE.parent / "project", work)
    if current_prompt:
        config = work / "config.py"
        text = config.read_text(encoding="utf-8").replace("prompts/classify_v2.txt", current_prompt)
        config.write_text(text, encoding="utf-8")
    done = subprocess.run([sys.executable, script], capture_output=True, text=True, cwd=work, timeout=900)
    shutil.rmtree(work.parent)
    text = (done.stdout + done.stderr).strip("\n").rstrip()
    return f"{text}\n$ echo $?\n{done.returncode}"


save("172-01", run("run_eval.py"))
save("172-02", run("run_eval.py", current_prompt="prompts/classify_v3.txt"))
save("172-03", run("judge_vs_human.py").rsplit("\n$ echo", 1)[0])
