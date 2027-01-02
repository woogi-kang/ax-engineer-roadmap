"""168강 README의 출력을 실제로 실행해서 만들어요.

166강처럼 Ollama에 qwen3-4b-32k를 만들어 두고 실행해요. Anthropic 계정이나 API 키는 쓰지 않아요.

    uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py          # 전부
    uv run --with claude-agent-sdk==0.2.200 tools/gen_responses.py 168-04   # 하나만 다시

예제는 저장소 밖 임시 폴더로 복사해서 실행해요. 저장소 안에서 실행하면 Claude Code가 위쪽 폴더의
training/CLAUDE.md(수업 규칙)까지 읽어서 결과가 달라져요. 결과는 tools/out/168-NN.txt에만 저장해요.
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
HOME = Path(tempfile.mkdtemp(prefix="sdk-home-"))  # 로그인 정보가 없는 빈 HOME

ENV = {
    "HOME": str(HOME),
    "PATH": "/opt/node22/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin",
    "ANTHROPIC_BASE_URL": "http://localhost:11434",
    "ANTHROPIC_AUTH_TOKEN": "ollama",
    "ANTHROPIC_API_KEY": "",
    "DISABLE_TELEMETRY": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
}


def run(script: str, list_after: bool = False) -> str:
    work = Path(tempfile.mkdtemp(prefix="sdk-"))
    shutil.copytree(LESSON / "src", work / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(LESSON / "project", work / "project")
    (work / "project" / "build").mkdir()
    (work / "project" / "build" / "out.txt").write_text("임시 파일\n", encoding="utf-8")
    done = subprocess.run([sys.executable, script], cwd=work / "src", env=ENV, capture_output=True, text=True, timeout=1500)
    lines = [line for line in (done.stdout + done.stderr).splitlines() if "unrecognized_model" not in line]
    text = "\n".join(lines).strip()
    if list_after:
        listed = subprocess.run(["ls"], cwd=work / "project", capture_output=True, text=True).stdout
        text += f"\n$ ls ../project\n{listed}"
    shutil.rmtree(work)
    return text.replace(str(work), "~/harness")


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id, flush=True)


CASES = {
    "168-01": lambda: run("hello_sdk.py"),
    "168-02": lambda: run("custom_tool.py"),
    "168-03": lambda: run("code_hook.py", list_after=True),
    "168-04": lambda: run("approve.py", list_after=True),
}

for case_id in sys.argv[1:] or CASES:
    save(case_id, CASES[case_id]())
shutil.rmtree(HOME)
