"""146강 README에 넣을 결과를 실제로 실행해서 만들어요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/146-NN.txt에만 저장해요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def py(code: str) -> str:
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=SRC)
    return (done.stdout + done.stderr).strip()


def run(name: str) -> str:
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC)
    return (done.stdout + done.stderr).strip()


save("146-01", run("embed.py"))
save("146-02", run("similarity.py"))
save("146-03", "`" + py('import ollama; ollama.embed(model="qwen9-embedding:0.6b", input=["안녕"])').splitlines()[-1] + "`")
# 이 오류 문구에는 ` 가 들어 있어서 `` 두 개로 감싸요.
save("146-04", "`` " + py('import ollama; print(len(ollama.embed(model="qwen3:4b-instruct-2507-q4_K_M", input=["안녕"]).embeddings[0]))').splitlines()[-1] + " ``")
