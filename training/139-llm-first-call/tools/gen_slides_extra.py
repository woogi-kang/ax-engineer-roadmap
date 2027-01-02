"""139강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력(gen_responses.py)과 따로 둬서 그 결과를 덮지 않아요.

Ollama 서버가 켜져 있고 qwen3:4b-instruct-2507-q4_K_M를 받아 둔 컴퓨터에서, 이 강의 폴더를 현재 위치로 두고 실행해요.

    uv run --with ollama tools/gen_slides_extra.py

src/의 예제를 임시 폴더의 llm-shop로 복사해 바꿔 가며 실행하고, 결과는 tools/out/139-07.txt~139-14.txt에 저장해요. 이미 있는 파일은 건너뛰어요. 다시 받으려면 그 파일을 지우고 실행해요.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
PY = sys.executable  # ollama 패키지가 든 파이썬 (uv run --with ollama)
ENV = {k: v for k, v in os.environ.items() if k not in ("UV_NATIVE_TLS", "VIRTUAL_ENV")}


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def todo(case_id: str) -> bool:
    return not (OUT / f"{case_id}.txt").exists()


def run(cmd: list[str], env: dict | None = None) -> str:
    done = subprocess.run(cmd, capture_output=True, text=True, cwd=proj, env=env or ENV, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).strip().replace(str(work), "~")


def variant(name: str, old: str, new: str, src: str = "main.py") -> None:
    code = (SRC / src).read_text(encoding="utf-8")
    assert old in code, old
    (proj / name).write_text(code.replace(old, new), encoding="utf-8")


work = Path(tempfile.mkdtemp())
proj = work / "llm-shop"
proj.mkdir()
try:
    for f in ("main.py", "ask.py"):
        shutil.copy(SRC / f, proj / f)

    # 서버 주소: 브라우저나 curl로 열면 한 줄이 와요.
    if todo("139-07"):
        save("139-07", run(["curl", "-s", "http://localhost:11434"]))

    # 응답을 통째로 출력하기
    variant("whole.py", "print(response.message.content)", "print(response)")
    if todo("139-08"):
        save("139-08", run([PY, "whole.py"]))

    # num_predict로 답 길이 막기
    variant("short.py", '    messages=[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}],\n',
            '    messages=[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}],\n'
            '    options={"temperature": 0, "num_predict": 10},\n')
    code = (proj / "short.py").read_text(encoding="utf-8").replace(
        "print(response.message.content)",
        "print(response.message.content)\nprint(response.eval_count, response.done_reason)")
    (proj / "short.py").write_text(code, encoding="utf-8")
    if todo("139-09"):
        save("139-09", run([PY, "short.py"]))

    # temperature 0과 1을 세 번씩
    (proj / "temps.py").write_text(
        'import ollama\n\nMODEL = "qwen3:4b-instruct-2507-q4_K_M"\n\n'
        'for temperature in (0, 1):\n'
        '    for i in range(3):\n'
        '        response = ollama.chat(\n'
        '            model=MODEL,\n'
        '            messages=[{"role": "user", "content": "새 상품 이름을 하나만 지어 주세요. 이름만 답하세요."}],\n'
        '            options={"temperature": temperature},\n'
        '        )\n'
        '        print(temperature, response.message.content)\n',
        encoding="utf-8")
    if todo("139-10"):
        save("139-10", run([PY, "temps.py"]))

    # 서버가 꺼졌을 때: 아무도 없는 주소로 보내요.
    off = dict(ENV, OLLAMA_HOST="http://localhost:11999")
    if todo("139-11"):
        save("139-11", run([PY, "ask.py"], off))
    if todo("139-12"):
        lines = run([PY, "main.py"], off).splitlines()
        save("139-12", "\n".join([lines[0], "…"] + lines[-1:]))

    # 패키지가 없는 파이썬으로 실행
    if todo("139-13"):
        save("139-13", run(["python3", "main.py"]))

    # 답을 response.content로 꺼내면
    variant("attr.py", "print(response.message.content)", "print(response.content)")
    if todo("139-14"):
        save("139-14", run([PY, "attr.py"]))
finally:
    shutil.rmtree(work)
