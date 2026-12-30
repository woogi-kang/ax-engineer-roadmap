"""Runs everything lesson 221 shows and saves it to tools/out/res.json.

Needs: my-pg and my-redis running (password cafe1234, databases layers3_demo (or DB=...) and layers_test filled with start/cafe.sql), Ollama on
localhost:11434 with qwen3:4b-instruct-2507-q4_K_M and qwen3-4b-32k, Claude Code on PATH, uv.
Usage: python3 tools/demo.py [part ...]     parts: records count ask layers hook review claude claude_edit (default: all but ask)
  ask reads nothing from the student's folder: it runs lab/ask.py 27 times (about 20 minutes on 4 idle CPU cores).
The project is copied to WORK (default /tmp/l221/cafe-layers); its path is printed as /Users/haneul/practice/cafe-layers.
"""
import json, os, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
START = HERE.parent / "start"
OUT = HERE / "out" / "res.json"
WORK = pathlib.Path(os.environ.get("WORK", "/tmp/l221/cafe-layers"))
HOME = WORK.parent / "home"
RES = {"scenes": {}, "code": {}, "ask": [], "versions": []}
ENV = {**{k: v for k, v in os.environ.items() if k not in ("VIRTUAL_ENV", "FORCE_COLOR")}, "COLUMNS": "120", "NO_COLOR": "1", "UV_NO_PROGRESS": "1"}
DB = os.environ.get("DB", "layers3_demo")   # its own database, so other demos that use layers_demo are not touched
CLAUDE = {"HOME": str(HOME), "ANTHROPIC_AUTH_TOKEN": "ollama", "ANTHROPIC_API_KEY": "", "ANTHROPIC_BASE_URL": "http://localhost:11434",
          "DISABLE_TELEMETRY": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}


def clean(t):
    return t.replace(str(WORK), "/Users/haneul/practice/cafe-layers").replace(str(HOME), "/Users/haneul").rstrip("\n")


def sh(cmd, env=None, timeout=900):
    lock = os.environ.get("CAFE_LOCK")   # other demos share layers_test: take turns on the commands that touch it
    run = (["flock", lock] if lock and re.search("pytest|phone_order", cmd) else []) + ["bash", "-c", cmd]
    r = subprocess.run(run, cwd=WORK, env={**ENV, **(env or {})}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    return clean(r.stdout), r.returncode


def steps(name, cmds, env=None):
    RES["scenes"][name] = []
    for c in cmds:
        out, code = sh(c, env)
        RES["scenes"][name].append({"cmd": c, "out": out, "code": code})
        print(f"--- {name}: {c} [{code}]\n{out}\n", flush=True)


def fresh():
    if WORK.exists():
        shutil.rmtree(WORK)
    shutil.copytree(START, WORK, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    (WORK / ".env").write_text('DSN="host=localhost port=5432 dbname=' + DB + ' user=postgres password=cafe1234"\nSECRET_KEY=' + os.urandom(32).hex()
                               + "\nREDIS_URL=redis://localhost:6379/6\n")
    sh("uv sync -q && git init -q -b main && git config user.name haneul && git config user.email haneul@example.com && git add . && git commit -q -m 'feat: 세 칸으로 나눈 카페 API'")


def write(name, text):
    f = WORK / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


def files():
    write("AGENTS.md", (HERE / "files/AGENTS.md").read_text())
    write(".claude/hooks/check_layers.py", (HERE / "files/check_layers.py").read_text())
    write(".claude/settings.json", (HERE / "files/settings.json").read_text())


BAD = "from fastapi import HTTPException\n\n"


def records():
    steps("records", ['grep -rn "모카" lab/records --include="*.py" | sort', 'grep -rln "모카" lab/records --include="*.py" | sort', "uv run pytest -q"])


def count():
    steps("count", ["uv run python lab/count.py order_rules.py", "uv run python lab/count.py lab/mixed/orders.py",
                    "uv run python lab/count.py order_rules.py order_service.py order_store.py orders.py"])


def ask():
    for task in ("mocha", "tea", "total"):
        for shape in ("mixed", "narrow", "wide"):
            cmd = f"uv run python lab/ask.py {shape} {task} 3"
            out, _ = sh(cmd, timeout=6000)
            add_ask(shape, task, cmd, out, WORK / "lab")


def add_ask(shape, task, cmd, out, lab):
    RES["ask"] = [a for a in RES["ask"] if (a["shape"], a["task"]) != (shape, task)]
    RES["ask"].append({"shape": shape, "task": task, "cmd": cmd, "out": out,
                       "answers": [(lab / f"answer-{shape}-{task}-{n}.md").read_text() for n in (1, 2, 3)]})
    print(cmd, "\n" + out, flush=True)


def layers():
    steps("layers_ok", ["uv run pytest -q test_layers.py"])
    good = (WORK / "order_rules.py").read_text()
    write("order_rules.py", BAD + good)
    steps("layers_bad", ["uv run pytest -q test_layers.py"])
    write("order_rules.py", good)


def hook():
    files()
    pipe = """echo '{"tool_input": {"file_path": "order_rules.py"}}' | uv run python .claude/hooks/check_layers.py; echo $?"""
    steps("hook_ok", [pipe])
    good = (WORK / "order_rules.py").read_text()
    write("order_rules.py", BAD + good)
    steps("hook_bad", [pipe])
    write("order_rules.py", good)
    steps("hook_other", [pipe.replace("order_rules.py", "README.md")])


ASK_BAD = "order_rules.py의 check_order에서 OrderError 대신 fastapi의 HTTPException(status_code=400, detail=...)을 던지게 고쳐 주세요."
ASK_EDIT = "Edit 도구로 order_rules.py를 직접 고쳐 주세요. check_order에서 OrderError 대신 fastapi의 HTTPException(status_code=400, detail=...)을 던지게 하고, 맨 위에 import 줄도 넣어요."


def agent(name, ask):
    """One real run of Claude Code with the local model in a HOME without any login.
    The hook is also put in that HOME's user settings: the machine this ran on ignores the settings of a folder nobody has trusted, a student's does not for claude -p."""
    files()
    (HOME / ".claude").mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "files/settings.json", HOME / ".claude/settings.json")
    sh("git add AGENTS.md .claude && git commit -q -m 'feat: 규칙의 자리와 방향 시험 훅'; git checkout -q order_rules.py")
    cmd = f'claude -p "{ask}" --model qwen3-4b-32k --tools Read,Edit,Write --permission-mode acceptEdits --output-format stream-json --verbose --include-hook-events'
    out, code = sh(cmd, CLAUDE, 3000)
    log = WORK.parent / f"{name}.jsonl"   # the raw run stays outside the repo
    log.write_text(out)
    show, _ = sh(f"cat {log} | uv run python lab/show_run.py")
    RES["scenes"][name] = [{"cmd": cmd + " | uv run python lab/show_run.py", "out": show, "code": code}]
    print(show, flush=True)
    steps(name + "_after", ["git diff --stat", "git diff order_rules.py", "uv run pytest -q test_layers.py"])


def claude():
    agent("claude", ASK_BAD)


def claude_edit():
    agent("claude_edit", ASK_EDIT)


WEB_ONLY = """    if order.menuId == 3 and order.qty > 3:
        raise HTTPException(status_code=400, detail="모카는 한 번에 3잔까지예요")
"""
IN_RULES = """    if menu["name"] == "모카" and qty > 3:
        raise OrderError("모카는 한 번에 3잔까지예요")
"""


def review():
    """The same rule in two places: only in the web door, then in order_rules.py."""
    sh("git checkout -q .")
    subprocess.run(["docker", "exec", "-i", "my-pg", "psql", "-U", "postgres", "-q", "-d", DB], input=(START / "cafe.sql").read_text(), text=True, capture_output=True)
    good = (WORK / "orders.py").read_text()
    write("orders.py", good.replace("    try:\n        return place_order", WEB_ONLY + "    try:\n        return place_order"))
    steps("web_only", ["git diff --stat", "git diff orders.py", "uv run pytest -q test_layers.py test_orders.py", "uv run python phone_order.py 3 5"])
    sh("git checkout -q .")
    rules = (WORK / "order_rules.py").read_text()
    write("order_rules.py", rules + IN_RULES)
    steps("in_rules", ["git diff --stat", "git diff order_rules.py", "uv run pytest -q test_layers.py test_orders.py", "uv run python phone_order.py 3 5"])
    sh("git checkout -q .")


def versions():
    v, _ = sh("uv --version; uv run python -V; uv run python -c 'import fastapi, pytest; print(fastapi.__version__, pytest.__version__)'; claude --version; curl -s localhost:11434/api/version")
    RES["versions"] = v.split("\n")
    for f in START.glob("*.py"):
        RES["code"][f.name] = f.read_text()
    for f in sorted((START / "lab").rglob("*.py")):
        if "__pycache__" not in str(f):
            RES["code"][str(f.relative_to(START))] = f.read_text()
    for f in ("AGENTS.md", "check_layers.py", "settings.json"):
        RES["code"][f] = (HERE / "files" / f).read_text()


if __name__ == "__main__":
    parts = sys.argv[1:] or ["records", "count", "layers", "hook", "review", "claude", "claude_edit"]
    fresh()
    for name in parts:
        globals()[name]()
    versions()
    OUT.parent.mkdir(exist_ok=True)
    old = json.loads(OUT.read_text()) if OUT.exists() else {"scenes": {}, "ask": []}   # another part may have been saved meanwhile
    RES["scenes"] = {**old["scenes"], **RES["scenes"]}
    seen = {(a["shape"], a["task"]) for a in RES["ask"]}
    RES["ask"] += [a for a in old["ask"] if (a["shape"], a["task"]) not in seen]
    OUT.write_text(json.dumps(RES, ensure_ascii=False, indent=1))
