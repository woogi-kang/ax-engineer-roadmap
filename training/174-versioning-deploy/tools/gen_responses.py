"""174강 README의 출력을 실제로 실행해서 만들어요.

이 폴더에서 실행해요. src를 임시 폴더로 복사해서 실행해요(174-02는 config.py의 MODEL_ID를 설치된 모델의 ID로, 174-06은 canary.json의 비율을 0으로 바꿔요).

    uv run --with ollama --with langchain --with langchain-ollama tools/gen_responses.py

결과는 tools/out/174-NN.txt에만 저장해요.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def run(script: str, old: str = "", new: str = "", name: str = "config.py") -> str:
    work = Path(tempfile.mkdtemp(prefix="deploy-")) / "src"
    shutil.copytree(HERE.parent / "src", work)
    if old:
        target = work / name
        target.write_text(target.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    done = subprocess.run([sys.executable, script], capture_output=True, text=True, cwd=work, timeout=900)
    shutil.rmtree(work.parent)
    return (done.stdout + done.stderr).rstrip() + f"\n$ echo $?\n{done.returncode}"


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text + "\n", encoding="utf-8")
    print("저장", case_id)


save("174-01", run("check_pins.py"))
installed = re.search(r"설치: \S+ (\w+)", (OUT / "174-01.txt").read_text(encoding="utf-8")).group(1)
save("174-02", run("check_pins.py", 'MODEL_ID = "7d17a4cf14ec"', f'MODEL_ID = "{installed}"'))
save("174-03", run("fallback.py").rsplit("\n$ echo", 1)[0])
save("174-04", run("fallback_lc.py").rsplit("\n$ echo", 1)[0])
save("174-05", run("canary.py").rsplit("\n$ echo", 1)[0])
save("174-06", run("canary.py", '"percent": 50', '"percent": 0', "canary.json").rsplit("\n$ echo", 1)[0])
