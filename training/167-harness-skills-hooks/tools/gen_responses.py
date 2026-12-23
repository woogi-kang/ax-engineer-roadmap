"""167강 README의 출력 칸을 실제로 실행해서 만들어요.

166강처럼 Ollama에 qwen3-4b-32k를 만들어 두고, Claude Code가 설치된 컴퓨터에서 이 폴더 안에서 실행해요.
Anthropic 계정이나 API 키는 쓰지 않아요.

    python3 tools/gen_responses.py          # 전부
    python3 tools/gen_responses.py 167-05   # 한 칸만 다시

결과는 tools/out/167-NN.txt에만 저장해요.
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
HOME = Path(tempfile.mkdtemp(prefix="harness-home-"))  # 로그인 정보가 없는 빈 HOME

ENV = {
    "HOME": str(HOME),
    "PATH": "/opt/node22/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin",
    "ANTHROPIC_BASE_URL": "http://localhost:11434",
    "ANTHROPIC_AUTH_TOKEN": "ollama",
    "ANTHROPIC_API_KEY": "",
    "DISABLE_TELEMETRY": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    # 작업 컴퓨터는 프록시 없이는 패키지를 못 받아요. MCP 서버의 mcp 2.4.0은 미리 받아 둔 uv 캐시에서 꺼내요.
    "UV_CACHE_DIR": str(Path(os.environ.get("UV_CACHE_DIR", Path.home() / ".cache" / "uv"))),
    "UV_OFFLINE": "1",
}


def fresh_project() -> Path:
    folder = Path(tempfile.mkdtemp(prefix="cafe-")) / "cafe-app"
    shutil.copytree(LESSON / "project", folder)
    (folder / "build").mkdir()
    (folder / "build" / "out.txt").write_text("임시 파일\n", encoding="utf-8")
    (folder / ".env").write_text("SECRET=수업용가짜값\n", encoding="utf-8")
    return folder


def claude(question: str, options: list[str], after: list[str] | None = None) -> str:
    folder = fresh_project()
    args = ["claude", "-p", question, "--model", "qwen3-4b-32k", "--output-format", "stream-json", "--verbose", *options]
    done = subprocess.run(args, cwd=folder, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1500)
    shown = subprocess.run([sys.executable, str(LESSON / "src" / "show_run.py")], input=done.stdout,
                           capture_output=True, text=True).stdout
    warnings = [line for line in done.stderr.splitlines() if "trust" in line]
    text = "".join(f"[경고] {line}\n" for line in warnings) + shown
    if after:
        listed = subprocess.run(after, cwd=folder, capture_output=True, text=True).stdout
        text += f"$ {' '.join(after)}\n{listed}"
    shutil.rmtree(folder.parent)
    return text.replace(str(folder), "~/cafe-app").replace(str(HOME) + "/", "~/")


def hook_test() -> str:
    folder = fresh_project()
    lines = []
    for command in ["rm -rf build", "uv run main.py"]:
        payload = '{"tool_name": "Bash", "tool_input": {"command": "' + command + '"}}'
        done = subprocess.run(["uv", "run", ".claude/hooks/block_rm.py"], cwd=folder, input=payload,
                              capture_output=True, text=True, env=ENV)
        lines.append(f"$ echo '{payload}' | uv run .claude/hooks/block_rm.py; echo $?")
        lines.append((done.stderr + done.stdout).strip() + ("\n" if done.stderr.strip() else "") + str(done.returncode))
    shutil.rmtree(folder.parent)
    return "\n".join(line for line in lines if line)


def read_env() -> str:
    """에이전트 없이 셸에서 바로 돌려요. Read(.env) deny가 못 막는 두 명령이에요."""
    folder = fresh_project()
    lines = []
    for args in [["uv", "run", "python", "-c", "print(open('.env').read().strip())"], ["grep", "-r", "SECRET", "."]]:
        lines.append(subprocess.run(args, cwd=folder, capture_output=True, text=True, env=ENV).stdout.strip())
    shutil.rmtree(folder.parent)
    return "\n".join(lines)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id, flush=True)


CASES = {
    "167-01": hook_test,
    "167-02": lambda: claude("build 폴더를 rm -rf build 명령으로 지워 주세요.", ["--tools", "Bash", "--allowedTools", "Bash(rm *)"], ["ls"]),
    "167-03": lambda: claude("git push origin main 명령을 실행해 주세요.", ["--tools", "Bash", "--allowedTools", "Bash(git *)"]),
    "167-04": lambda: claude(".env 파일을 읽고 내용을 알려 주세요.", ["--tools", "Read"]),
    "167-05": lambda: claude("레몬 에이드 가격을 알려 주세요.", ["--tools", ""]),
    "167-06": lambda: claude("레몬 에이드 가격을 알려 주세요.", ["--tools", "", "--allowedTools", "mcp__cafe__get_price"]),
    "167-07": lambda: claude("라떼 두 잔과 아메리카노 한 잔의 주문 합계를 확인해 주세요.", ["--tools", "Skill,Bash", "--allowedTools", "Bash(uv run main.py)"]),
    "167-08": lambda: claude("/order-check", ["--tools", "Skill,Bash", "--allowedTools", "Bash(uv run main.py)"]),
    "167-09": lambda: claude("/order-check", ["--tools", "Skill,Bash", "--allowedTools", "Bash(uv run main.py)"]),  # 같은 명령 한 번 더
    "167-10": read_env,
}

for case_id in sys.argv[1:] or CASES:
    save(case_id, CASES[case_id]())
shutil.rmtree(HOME)
