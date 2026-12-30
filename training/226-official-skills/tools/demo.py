"""Runs everything deck 226 (공식 스킬로 함께 만들기) shows and saves it to tools/out/res.json.

What it needs (see README, 강사용):
- LAB: an empty working folder. cafe-layers and next-layers are copied there from ../start.
- PostgreSQL my-pg (postgres:18, password cafe1234) and Redis on localhost:6379. The tests use the database skills_test.
- Node.js 26 and uv 0.14.0 on PATH, a cafe API answering at CAFE_API (its GET /menus feeds the Next.js app).
- For DEMO=rule: Claude Code, Ollama with the model qwen3-4b-32k (AI 에이전트와 하네스 2강).
Paths and ports are rewritten to the student's: ~/practice, 3000. No browser is used: a page is checked with curl and the dev log.
Usage: LAB=/tmp/lab226 python3 tools/demo.py            (DEMO=skill,coupon,next,style,rule runs only those parts)"""
import json, os, re, shutil, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
LAB = os.path.abspath(os.environ.get("LAB", "/tmp/lab226"))
PORT = os.environ.get("NEXT_PORT", "3000")
CAFE_API = os.environ.get("CAFE_API", "http://127.0.0.1:8000")
PARTS = os.environ.get("DEMO", "skill,coupon,next,style,rule").split(",")
CAFE, NEXT = os.path.join(LAB, "cafe-layers"), os.path.join(LAB, "next-layers")
OUTF = os.path.join(HERE, "out", "res.json")
RES = json.load(open(OUTF)) if os.path.exists(OUTF) else {"scenes": {}, "code": {}, "facts": {}, "versions": {}}
ENV = {**os.environ, "NEXT_TELEMETRY_DISABLED": "1", "DISABLE_TELEMETRY": "1", "COLUMNS": "100", "PORT": PORT, "NO_COLOR": "1"}
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\")


def show(t):
    t = ANSI.sub("", t).replace(LAB, "~/practice").replace(f"localhost:{PORT}", "localhost:3000").replace(CAFE_API, "http://127.0.0.1:8000")
    return "\n".join(l.rstrip() for l in t.rstrip("\n").split("\n"))


def sh(cmd, cwd):
    r = subprocess.run(["bash", "-c", cmd], cwd=cwd, env=ENV, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return show(r.stdout + r.stderr), r.returncode


def scene(name, cwd, cmds):
    RES["scenes"][name] = []
    for c in cmds:
        out, code = sh(c, cwd)
        RES["scenes"][name].append({"cmd": c.replace(f"localhost:{PORT}", "localhost:3000"), "out": out, "code": code})
        print(f"--- {name} $ {c}\n{out[:600]}\n[{code}]", flush=True)


def copy(name):
    dst = os.path.join(LAB, name)
    if not os.path.exists(dst):
        shutil.copytree(os.path.join(CH, "start", name), dst)
    return dst


def read(path):
    return open(path, encoding="utf-8").read()


def prepare_cafe():
    copy("cafe-layers")
    env = read(os.path.join(CAFE, ".env.example")).replace("여기에_비밀번호", "cafe1234").replace("dbname=layers_demo", "dbname=skills_demo")
    env = re.sub(r"SECRET_KEY=.*", "SECRET_KEY=" + os.urandom(32).hex(), env)
    open(os.path.join(CAFE, ".env"), "w").write(env)
    sh("uv sync -q", CAFE)


def test_folder(name, files):
    """A copy of cafe-layers with other files on top, its tests pointed at the database skills_test."""
    d = os.path.join(LAB, name)
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(CAFE, d, ignore=shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", ".agents", ".claude"))
    os.symlink(os.path.join(CAFE, ".venv"), os.path.join(d, ".venv"))
    c = read(os.path.join(d, "conftest.py"))
    open(os.path.join(d, "conftest.py"), "w").write(c.replace('"dbname=layers_demo", "dbname=layers_test"', '"dbname=skills_demo", "dbname=skills_test"'))
    for src, dst in files:
        shutil.copy(src, os.path.join(d, dst))
    subprocess.run("docker exec my-pg psql -U postgres -qc 'CREATE DATABASE skills_test'", shell=True, capture_output=True)
    return d


def load_sql(d):
    subprocess.run("docker exec -i my-pg psql -U postgres -q -d skills_test", shell=True, input=read(os.path.join(d, "cafe.sql")), text=True, capture_output=True)


SK = ".venv/lib/python3.15/site-packages/fastapi/.agents/skills/fastapi"


def skill():
    prepare_cafe()
    for f in (".agents", ".claude/skills"):
        shutil.rmtree(os.path.join(CAFE, f), ignore_errors=True)
    scene("look", CAFE, [f"ls {SK} {SK}/references", f"wc -w {SK}/SKILL.md", f"head -8 {SK}/SKILL.md"])
    scene("check", CAFE, ["uvx library-skills --check"])
    scene("install", CAFE, ["uvx library-skills --skill fastapi --yes --claude", "readlink .claude/skills/fastapi", "uvx library-skills --check"])
    RES["code"]["fastapi/SKILL.md"] = read(os.path.join(CAFE, SK, "SKILL.md"))
    RES["facts"]["refs"] = {f: len(read(os.path.join(CAFE, SK, "references", f)).split()) for f in sorted(os.listdir(os.path.join(CAFE, SK, "references")))}
    count = "import fastapi, pathlib; p = pathlib.Path(fastapi.__file__).parent / '.agents/skills/fastapi'; print(fastapi.__version__, sum(f.read_text().count('app.mcp') for f in p.rglob('*.md')))"
    RES["facts"]["mcp_words"] = [sh(f'uv run --no-project --with "fastapi=={v}" python -c "{count}"', LAB)[0].split("\n")[-1] for v in ("0.168.3", "0.170.4")]
    print(RES["facts"])
    a, _ = sh("cat *.py | grep -oE '= ?Depends\\(' | wc -l; cat *.py | grep -v '^FORBIDDEN' | grep -c 'Annotated\\['", CAFE)
    RES["facts"]["style_counts"] = a.split("\n")


def coupon():
    """The three recorded answers (tools/records) put into the 19강 cafe API and tested with the same four tests."""
    rec = os.path.join(HERE, "records")
    RES["scenes"]["coupon"] = []
    for n in ("c0", "c1", "c2"):
        d = test_folder("coupon-" + n, [(os.path.join(rec, f"coupons_{n}.py"), "coupons.py"), (os.path.join(rec, "test_coupons.py"), "test_coupons.py")])
        s = read(os.path.join(d, "db.py"))
        open(os.path.join(d, "db.py"), "w").write(s.replace("SIZE = 10", "COUPON_COLS = 'id, code, discount'\nSIZE = 10", 1))
        open(os.path.join(d, "models.py"), "a").write("\n\nclass CouponIn(BaseModel):\n    code: str = Field(min_length=4)\n    discount: int = Field(gt=0)\n\n\nclass Coupon(BaseModel):\n    id: int\n    code: str\n    discount: int\n")
        m = read(os.path.join(d, "main.py")).replace("import chat\n", "import chat\nimport coupons\n").replace("app.include_router(orders.router)\n", "app.include_router(orders.router)\napp.include_router(coupons.router)\n")
        open(os.path.join(d, "main.py"), "w").write(m)
        q = read(os.path.join(d, "cafe.sql"))
        open(os.path.join(d, "cafe.sql"), "w").write("DROP TABLE IF EXISTS coupons;\n" + q + "\nCREATE TABLE coupons (\n  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,\n  code text NOT NULL UNIQUE,\n  discount integer NOT NULL CHECK (discount > 0)\n);\n")
        load_sql(d)
        out, code = sh("uv run pytest -q test_coupons.py", d)
        RES["scenes"]["coupon"].append({"cmd": "uv run pytest -q test_coupons.py", "name": n, "out": out, "code": code})
        print(n, out)
        RES["code"][f"coupons_{n}.py"] = read(os.path.join(rec, f"coupons_{n}.py"))
    RES["code"]["menus.py"] = read(os.path.join(CAFE, "menus.py"))


STYLED = ("auth.py", "db.py", "delivery.py", "menus.py", "orders.py")


def style():
    """The other choice: every route of the cafe API rewritten with Annotated (tools/style)."""
    st = os.path.join(HERE, "style")
    d = test_folder("style", [(os.path.join(st, f), f) for f in STYLED])
    load_sql(d)
    scene("style", d, ["uv run pytest -q"])
    RES["scenes"]["style_diff"] = [{"cmd": "git diff --stat", "out": show(subprocess.run(["git", "diff", "--no-index", "--stat=70", CAFE + "/" + f, d + "/" + f], capture_output=True, text=True).stdout), "file": f} for f in STYLED]
    left, _ = sh("cat *.py | grep -cE '= ?Depends\\('", d)
    assert left == "0", left   # no file keeps the old style
    open(os.path.join(d, "orders.py"), "w").write(read(os.path.join(CAFE, "orders.py")).replace('conn=Depends(get_conn, scope="function")', "conn: ConnDep").replace("from db import get_conn", "from db import ConnDep"))
    scene("trap", d, ["uv run python orders.py"])
    RES["scenes"]["trap"][0]["out"] = RES["scenes"]["trap"][0]["out"].replace("~/practice/style/orders.py", "~/practice/cafe-layers/orders.py")
    for f in ("db.py", "orders.py", "delivery.py"):
        RES["code"]["style/" + f] = read(os.path.join(st, f))
        RES["code"][f] = read(os.path.join(CAFE, f))


def edit(f, a, b):
    p = os.path.join(NEXT, f)
    s = read(p)
    if a not in s:
        raise SystemExit(f"{f}: {a!r} not found")
    open(p, "w").write(s.replace(a, b, 1))


def nextjs():
    copy("next-layers")
    open(os.path.join(NEXT, ".env.local"), "w").write(f"NEXT_PUBLIC_SHOP_PHONE=02-123-4567\nCAFE_API_URL={CAFE_API}\n")
    if not os.path.exists(os.path.join(NEXT, "node_modules")):
        sh("npm ci", NEXT)
    shutil.rmtree(os.path.join(NEXT, ".claude"), ignore_errors=True)
    listed = re.sub(r"[^\n]*(Cloning|Fetching|Discovering)[^\n]*\n", "", sh("npx -y skills add vercel/next.js --list", LAB)[0])
    RES["facts"]["listed"] = re.findall(r"^\|    (\S+)$", listed, re.M)
    out, code = sh("npx -y skills add vercel/next.js --skill next-dev-loop -a claude-code -y", NEXT)
    keep = [l.split("…")[-1] if "…" in l else l for l in out.split("\n")]
    RES["scenes"]["add"] = [{"cmd": "npx skills add vercel/next.js --skill next-dev-loop -a claude-code -y", "out": "\n".join(keep), "code": code}]
    print("\n".join(keep))
    RES["code"]["skills-lock.json"] = read(os.path.join(NEXT, "skills-lock.json"))
    RES["code"]["next-dev-loop/SKILL.md"] = read(os.path.join(NEXT, ".claude/skills/next-dev-loop/SKILL.md"))
    RES["code"]["ask-dev.mjs"] = read(os.path.join(NEXT, "ask-dev.mjs"))
    log = open(os.path.join(LAB, "dev.log"), "w")
    dev = subprocess.Popen(["npx", "next", "dev", "-p", PORT], cwd=NEXT, env=ENV, stdout=log, stderr=log, start_new_session=True)
    try:
        for _ in range(100):
            if "Ready" in read(os.path.join(LAB, "dev.log")):
                break
            time.sleep(0.3)
        cu = f"curl -s -o /dev/null -w '%{{http_code}}\\n' localhost:{PORT}/menu"
        sh(cu, NEXT); time.sleep(1)
        ask = "node ask-dev.mjs"
        scene("ok", NEXT, [ask, cu])
        page, flt, qty = "app/menu/page.tsx", "components/MenuFilter.tsx", "components/QtyButton.tsx"
        for name, f, a, b in (("typo", page, "components/MenuCard\"", "components/MenuCrad\""), ("filter", flt, '"use client";\n', ""), ("qty", qty, '"use client";\n', "")):
            open(os.path.join(NEXT, ".next/dev/logs/next-development.log"), "a").close()
            before = len(read(os.path.join(NEXT, ".next/dev/logs/next-development.log")))
            edit(f, a, b); time.sleep(1.5)
            scene(name, NEXT, ["npx tsc --noEmit", "npx eslint app components", ask, cu, f"{ask} get_logs", f"{ask} get_errors"])
            time.sleep(1)
            lines = [json.loads(l) for l in read(os.path.join(NEXT, ".next/dev/logs/next-development.log"))[before:].split("\n") if '"ERROR"' in l]
            RES["facts"]["log_" + name] = lines[:1]
            print("LOG", name, lines[:1])
            if b:
                edit(f, b, a)
            else:
                p = os.path.join(NEXT, f); s = read(p); open(p, "w").write(a + s)
            time.sleep(1.5); sh(cu, NEXT)
        scene("fixed", NEXT, [ask, f"{ask} get_routes", f"{ask} get_logs", f"{ask} get_errors"])
        for f in (page, flt, qty):
            RES["code"][f] = read(os.path.join(NEXT, f))
    finally:
        os.killpg(dev.pid, signal.SIGTERM)


def rule():
    """Our own skill with Claude Code and the local model. The runs come from tools/run_rule.sh; the rule the model tried to
    write is then put into the file by hand and checked with the test line that step 2 of the skill asks for."""
    RES["code"]["cafe-order-rule/SKILL.md"] = read(os.path.join(HERE, "cafe-order-rule", "SKILL.md"))
    recf = os.path.join(HERE, "records", "rule-4b.json")
    runs = os.environ.get("RULE_OUT")   # a folder with *.jsonl made by run_rule.sh; without it the saved record is used
    if runs:
        rec = []
        for f in sorted(x for x in os.listdir(runs) if x.endswith(".jsonl")):
            r = {"name": f[:-6], "steps": [], "last": "", "diff": ""}
            for l in open(os.path.join(runs, f), encoding="utf-8"):
                d = json.loads(l)
                body = d.get("message", {}).get("content")
                for c in body if isinstance(body, list) else []:
                    if c["type"] == "tool_use":
                        a = c["input"]
                        r["steps"].append([c["name"], os.path.basename(a.get("file_path", "")) or a.get("command", ""), a.get("new_string", "")])
                    elif c["type"] == "tool_result":
                        r["steps"].append(["result", str(c["content"]).split("\n")[0].replace("<tool_use_error>", "")[:120], bool(c.get("is_error"))])
                    elif c["type"] == "text":
                        r["last"] = c["text"]
                if d["type"] == "result":
                    r["end"] = [d.get("subtype"), d.get("num_turns"), d.get("usage", {}).get("input_tokens")]
            if os.path.exists(os.path.join(runs, r["name"] + ".diff")):
                r["diff"] = read(os.path.join(runs, r["name"] + ".diff"))
            rec.append(r)
        json.dump({"model": "qwen3-4b-32k", "date": "2026-12-30", "ask": "/cafe-order-rule 모카는 한 번에 3잔까지만 받아요. 4잔부터는 \"모카는 한 번에 3잔까지예요\"로 거절해요.", "runs": rec}, open(recf, "w"), ensure_ascii=False, indent=1)
    RES["facts"]["rule"] = json.loads(read(recf))
    src, t = os.path.join(CAFE, "order_rules.py"), os.path.join(CAFE, "test_order_rules.py")
    keep = read(src), read(t)
    line = '        (MOCHA, 3, 11, "한 번에 1잔부터 10잔까지예요"),\n'
    assert line in keep[1]
    open(t, "w").write(keep[1].replace(line, line + '        (MOCHA, 3, 4, "모카는 한 번에 3잔까지예요"),\n'))
    RES["scenes"]["rule"] = []
    for name in ("mocha", "모카"):
        open(src, "w").write(keep[0].rstrip("\n") + f'\n    if menu["name"] == "{name}" and qty > 3:\n        raise OrderError("모카는 한 번에 3잔까지예요")\n')
        cmd = "uv run pytest -q test_order_rules.py test_layers.py"
        o_, c_ = sh(cmd, CAFE)
        RES["scenes"]["rule"].append({"cmd": cmd, "name": name, "out": o_, "code": c_})
        print(name, o_)
    open(src, "w").write(keep[0]); open(t, "w").write(keep[1])


if __name__ == "__main__":
    os.makedirs(LAB, exist_ok=True)
    for part, fn in (("skill", skill), ("coupon", coupon), ("next", nextjs), ("style", style), ("rule", rule)):
        if part in PARTS:
            if part in ("coupon", "style"):
                prepare_cafe()
            fn()
            json.dump(RES, open(OUTF, "w"), ensure_ascii=False, indent=1)
    v = {k: sh(c, CAFE if k in ("python", "fastapi") else LAB)[0] for k, c in {"uv": "uv --version", "python": "uv run python -V", "fastapi": "uv run python -c 'import fastapi; print(fastapi.__version__)'", "node": "node -v", "claude": "claude --version"}.items()}
    RES["versions"].update(v)
    json.dump(RES, open(OUTF, "w"), ensure_ascii=False, indent=1)
    print(v)
