"""169강 README의 출력 칸을 실제로 실행해서 만들어요.

166강처럼 Ollama에 qwen3-4b-32k를 만들어 두고 실행해요. Anthropic 계정이나 API 키는 쓰지 않아요.

    uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py          # 전부
    uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py 169-03   # 한 칸만 다시

예제는 레포 밖 임시 폴더로 복사해서 돌려요. 결과는 tools/out/169-NN.txt에만 저장해요.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LESSON = HERE.parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
HOME = Path(tempfile.mkdtemp(prefix="sub-home-"))  # 로그인 정보가 없는 빈 HOME
LOCAL = "qwen3-4b-32k"

ENV = {
    "HOME": str(HOME),
    "PATH": "/opt/node22/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin",
    "ANTHROPIC_BASE_URL": "http://localhost:11434",
    "ANTHROPIC_AUTH_TOKEN": "ollama",
    "ANTHROPIC_API_KEY": "",
    "DISABLE_TELEMETRY": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    # 서브에이전트가 끝날 때까지 기다리게 해요(README 1절).
    "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS": "1",
    # 모델이 서브에이전트에 sonnet 같은 이름을 붙여도 로컬 모델로 가게 해요.
    "ANTHROPIC_DEFAULT_SONNET_MODEL": LOCAL,
    "ANTHROPIC_DEFAULT_OPUS_MODEL": LOCAL,
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": LOCAL,
}


def workdir() -> Path:
    work = Path(tempfile.mkdtemp(prefix="sub-"))
    shutil.copytree(LESSON / "src", work / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(LESSON / "project", work / "shop-app")
    return work


def claude(question: str, options: list[str], show_file: str | None = None) -> str:
    work = workdir()
    folder = work / "shop-app"
    args = ["claude", "-p", question, "--model", LOCAL, "--output-format", "stream-json", "--verbose", *options]
    done = subprocess.run(args, cwd=folder, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1500)
    text = subprocess.run([sys.executable, str(work / "src" / "show_run.py")], input=done.stdout,
                          capture_output=True, text=True).stdout
    if show_file:
        text += f"$ cat {show_file}\n" + (folder / show_file).read_text(encoding="utf-8")
    shutil.rmtree(work)
    return text.replace(str(folder), "~/shop-app")


def sdk(script: str) -> str:
    work = workdir()
    done = subprocess.run([sys.executable, script], cwd=work / "src", env=ENV, capture_output=True, text=True, timeout=1500)
    lines = [line for line in (done.stdout + done.stderr).splitlines() if "unrecognized_model" not in line]
    shutil.rmtree(work)
    return "\n".join(lines).replace(str(work / "shop-app"), "~/shop-app")


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id, flush=True)


CASES = {
    "169-01": lambda: claude("main.py와 products.md의 가격이 같은지 확인하고, 결과를 알려 주세요.", ["--tools", "Read"]),
    "169-02": lambda: claude("price-checker 에이전트에게 main.py와 products.md의 가격이 같은지 확인하게 하고, 결과를 알려 주세요.",
                             ["--tools", "Agent,Read"]),
    "169-03": lambda: claude("price-checker 에이전트에게 products.md의 스프링노트 가격을 4,500원으로 고치게 해 주세요.",
                             ["--tools", "Agent,Read,Edit", "--allowedTools", "Edit"], show_file="products.md"),
    "169-04": lambda: sdk("sdk_agents.py"),
}

for case_id in sys.argv[1:] or CASES:
    save(case_id, CASES[case_id]())
shutil.rmtree(HOME)
