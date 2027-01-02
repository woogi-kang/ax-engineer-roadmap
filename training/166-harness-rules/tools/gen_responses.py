"""166강 README와 슬라이드의 출력을 실제로 실행해서 받아요.

Ollama에 컨텍스트 창이 32K인 모델 qwen3-4b-32k를 만들어 두고(README 0절), Claude Code가 설치된 컴퓨터에서
이 폴더 안에서 실행해요. Anthropic 계정이나 API 키는 쓰지 않아요.

    python3 tools/gen_responses.py

Claude Code는 로그인 정보가 없는 빈 HOME 폴더로 실행해서, 저장된 계정이 섞이지 않게 해요.
결과는 tools/out/166-NN.txt에만 저장해요.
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
WORK = Path(tempfile.mkdtemp(prefix="harness-"))
# 빈 HOME은 프로젝트 폴더들과 다른 곳에 둬요. 같은 폴더 아래에 두면 Read 도구가 막혔어요.
HOME = Path(tempfile.mkdtemp(prefix="harness-home-"))

ENV = {
    "HOME": str(HOME),
    "PATH": "/opt/node22/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin",
    "ANTHROPIC_BASE_URL": "http://localhost:11434",
    "ANTHROPIC_AUTH_TOKEN": "ollama",
    "ANTHROPIC_API_KEY": "",
    "DISABLE_TELEMETRY": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
}
RULES = (LESSON / "project" / "CLAUDE.md.example").read_text(encoding="utf-8")
RUN_ASK = "현재 폴더의 main.py를 실행하고, 출력된 합계를 알려 주세요."
RULE_ASK = "이 프로젝트에서 파이썬 파일은 어떤 명령으로 실행해요? 규칙에 적힌 대로 알려 주세요."
HELLO = "안녕하세요. 한 문장으로 인사해 주세요."
RUN_TOOLS = ["--tools", "Read,Bash", "--allowedTools", "Bash(uv run *)", "Bash(python *)", "Bash(python3 *)"]


def project(name: str, files: dict) -> Path:
    folder = WORK / name
    folder.mkdir()
    shutil.copy(LESSON / "project" / "main.py", folder / "main.py")
    for file_name, text in files.items():
        (folder / file_name).write_text(text, encoding="utf-8")
    return folder


def claude(folder: Path, question: str, options: list[str]) -> str:
    args = ["claude", "-p", question, "--model", "qwen3-4b-32k", "--output-format", "stream-json", "--verbose", *options]
    done = subprocess.run(args, cwd=folder, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1500)
    shown = subprocess.run([sys.executable, str(LESSON / "src" / "show_run.py")], input=done.stdout,
                           capture_output=True, text=True)
    return shown.stdout.replace(str(folder), "~/shop-app")  # 임시 폴더 경로를 읽기 쉬운 이름으로 바꿔요.


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id, flush=True)


big_rules = RULES + "\n## 상품 설명\n\n" + "\n".join(
    f"- 상품 {n}번: 계절 한정 노트예요. 표지와 속지 색을 고객이 고를 수 있어요." for n in range(1, 301)
)

CASES = {
    "166-01": lambda: claude(project("none-run", {}), RUN_ASK, RUN_TOOLS),
    "166-02": lambda: claude(project("rules-run", {"CLAUDE.md": RULES}), RUN_ASK, RUN_TOOLS),
    "166-03": lambda: claude(project("none-ask", {}), RULE_ASK, ["--tools", ""]),
    "166-04": lambda: claude(project("agents-only", {"AGENTS.md": RULES}), RULE_ASK, ["--tools", ""]),
    "166-05": lambda: claude(project("import", {"AGENTS.md": RULES, "CLAUDE.md": "@AGENTS.md\n"}), RULE_ASK, ["--tools", ""]),
    "166-06": lambda: claude(project("hello-small", {"CLAUDE.md": RULES}), HELLO, ["--tools", ""]),
    "166-07": lambda: claude(project("hello-default", {"CLAUDE.md": RULES}), HELLO, []),
    "166-08": lambda: claude(project("hello-big", {"CLAUDE.md": big_rules}), HELLO, ["--tools", ""]),
}

# python3 tools/gen_responses.py 166-02 처럼 번호를 주면 하나만 다시 받아요.
for case_id in sys.argv[1:] or CASES:
    save(case_id, CASES[case_id]())
shutil.rmtree(WORK)
shutil.rmtree(HOME)
