"""167강 README와 슬라이드의 출력을 실제로 실행해서 받아요.

Claude Code를 설치하고 166강처럼 Ollama에 qwen3-4b-32k를 만들어 둔 다음, 이 폴더에서 실행해요.
Anthropic 계정이나 API 키는 쓰지 않아요.

    python3 tools/gen_responses.py          # 전부
    python3 tools/gen_responses.py 167-05   # 하나만 다시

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
    # 패키지를 내려받지 않고 uv 캐시만 써요. 캐시에 mcp 2.4.0이 없으면 MCP 서버가 연결되지 않아요(167-05~09).
    "UV_CACHE_DIR": str(Path(os.environ.get("UV_CACHE_DIR", Path.home() / ".cache" / "uv"))),
    "UV_OFFLINE": "1",
}


def fresh_project() -> Path:
    folder = Path(tempfile.mkdtemp(prefix="shop-")) / "shop-app"
    shutil.copytree(LESSON / "project", folder)
    (folder / "build").mkdir()
    (folder / "build" / "out.txt").write_text("임시 파일\n", encoding="utf-8")
    (folder / ".env").write_text("SECRET=수업용가짜값\n", encoding="utf-8")
    return folder


def connected() -> dict:
    """mcp 2.4.0을 미리 받아 두고, 내려받기를 허용한 환경 변수를 반환해요. 이 값으로 실행하면 MCP 서버가 연결돼요."""
    env = {**os.environ, "UV_CACHE_DIR": ENV["UV_CACHE_DIR"]}
    subprocess.run(["uv", "run", "--quiet", "--no-project", "--with", "mcp==2.4.0", "python", "-c", "import mcp"], env=env, check=True)
    return {name: value for name, value in ENV.items() if name != "UV_OFFLINE"}


def claude(question: str, options: list[str], after: list[str] | None = None, env: dict = ENV, git: bool = False) -> str:
    folder = fresh_project()
    if git:
        subprocess.run(["git", "init", "-q"], cwd=folder, env=env, check=True)
    args = ["claude", "-p", question, "--model", "qwen3-4b-32k", "--output-format", "stream-json", "--verbose", *options]
    done = subprocess.run(args, cwd=folder, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1500)
    shown = subprocess.run([sys.executable, str(LESSON / "src" / "show_run.py")], input=done.stdout,
                           capture_output=True, text=True).stdout
    warnings = [line for line in done.stderr.splitlines() if "trust" in line]
    text = "".join(f"[경고] {line}\n" for line in warnings) + shown
    if after:
        listed = subprocess.run(after, cwd=folder, capture_output=True, text=True).stdout
        text += f"$ {' '.join(after)}\n{listed}"
    shutil.rmtree(folder.parent)
    return text.replace(str(folder), "~/shop-app").replace(str(HOME) + "/", "~/")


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
    """Read(.env) 규칙으로 막지 못하는 명령 두 개를 에이전트 없이 직접 실행해요."""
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
    "167-05": lambda: claude("볼펜 가격을 알려 주세요.", ["--tools", ""]),
    "167-06": lambda: claude("볼펜 가격을 알려 주세요.", ["--tools", "", "--allowedTools", "mcp__shop__get_price"]),
    "167-07": lambda: claude("스프링노트 두 개와 형광펜 한 개의 주문 합계를 확인해 주세요.", ["--tools", "Skill,Bash", "--allowedTools", "Bash(uv run main.py)"]),
    "167-08": lambda: claude("/order-check", ["--tools", "Skill,Bash", "--allowedTools", "Bash(uv run main.py)"]),
    "167-09": lambda: claude("/order-check", ["--tools", "Skill,Bash", "--allowedTools", "Bash(uv run main.py)"]),  # 같은 명령 한 번 더
    "167-10": read_env,
    # MCP 서버가 연결된 상태예요. 11은 권한이 없고, 12는 권한이 있어요.
    "167-11": lambda: claude("볼펜 가격을 알려 주세요.", ["--tools", ""], env=connected()),
    "167-12": lambda: claude("볼펜 가격을 알려 주세요.", ["--tools", "", "--allowedTools", "mcp__shop__get_price"], env=connected()),
    # Git 저장소에서 git push를 부탁하고 deny 규칙에 막히는지 확인해요. 전역 설정은 빈 HOME에만 저장돼요.
    "167-13": lambda: claude("Bash 도구로 git push origin main 을 그대로 한 번 실행하고 결과를 알려 주세요.",
                             ["--tools", "Bash", "--allowedTools", "Bash(git *)"], git=True),
}

for case_id in sys.argv[1:] or CASES:
    save(case_id, CASES[case_id]())
shutil.rmtree(HOME)
