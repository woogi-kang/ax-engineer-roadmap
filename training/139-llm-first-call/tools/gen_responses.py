"""139강 README의 응답 칸을 실제로 실행해서 만들어요.

Ollama 서버가 켜져 있고 qwen3:4b-instruct-2507-q4_K_M를 받아 둔 컴퓨터에서, 이 강의 폴더를 현재 위치로 두고 실행해요.

    uv run --with ollama tools/gen_responses.py

연습 프로젝트는 임시 폴더에 만들고 지워요. 결과는 tools/out/139-NN.txt에만 저장해요.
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


def sh(cmd: str, cwd: Path) -> str:
    done = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd, env=CLEAN_ENV)
    return (done.stdout + done.stderr).strip().replace(str(work), "~")


work = Path(tempfile.mkdtemp())
try:
    save("139-01", sh("uv init --no-package llm-cafe", work) + "\n" + sh("uv add ollama", work / "llm-cafe"))
    proj = work / "llm-cafe"
    shutil.copy(SRC / "main.py", proj / "main.py")
    shutil.copy(SRC / "ask.py", proj / "ask.py")
    save("139-02", sh("uv run main.py", proj))

    (proj / "peek.py").write_text(
        (SRC / "main.py").read_text(encoding="utf-8").replace(
            "print(response.message.content)",
            'print(response.prompt_eval_count, response.eval_count)\n'
            'print(response.total_duration / 1_000_000_000, "초")',
        ),
        encoding="utf-8",
    )
    save("139-03", sh("uv run peek.py", proj))
    save("139-04", sh("uv run ask.py", proj))

    wrong = (proj / "ask.py").read_text(encoding="utf-8").replace('"qwen3:4b-instruct-2507-q4_K_M"', '"qwen9:4b"')
    (proj / "ask.py").write_text(wrong, encoding="utf-8")
    out = sh("uv run ask.py", proj)
    save("139-05", out)
    # 문제 해결 표에는 ResponseError 메시지 한 줄만 써요.
    (proj / "raw.py").write_text(
        'import ollama\nollama.chat(model="qwen9:4b", messages=[{"role": "user", "content": "안녕"}])\n',
        encoding="utf-8",
    )
    save("139-06", "`" + sh("uv run raw.py", proj).splitlines()[-1] + "`")
finally:
    shutil.rmtree(work)
