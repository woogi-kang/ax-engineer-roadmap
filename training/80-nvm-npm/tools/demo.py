"""Runs every command the 80 deck shows, in a real terminal, and saves what it printed to out/NAME.txt.
nvm lives in /Users/haneul/.nvm (a clone of github.com/nvm-sh/nvm at a release tag, the same files the
install script puts there). Each step is a fresh `bash` with nvm loaded, the way a new terminal tab is after
the install script added its lines to ~/.zshrc. Practice folder: /Users/haneul/npm-practice.
The deck was captured with nvm v0.41.0; the `nvmv` step was rerun with v0.42.0 (2026-12-19, `python3 tools/demo.py nvmv`)
after checking that every other nvm command in the deck prints the same lines on both versions.
Usage (chapter folder): python3 tools/demo.py [name]"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run import run

H = "/Users/haneul"
P = H + "/npm-practice"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
only = sys.argv[1] if len(sys.argv) > 1 else None
res = {}
if only and os.path.exists(OUT + "/all.json"):
    res = json.load(open(OUT + "/all.json"))


def step(name, cmd, cwd=H, **kw):
    if only and name != only:
        return
    o = run(cmd, cwd, **kw)
    res[name] = {"cmd": cmd, "cwd": cwd, "out": o}
    print("=====", name, "$", cmd)
    print(o[-1500:])


def setup():
    if only:
        return
    run("nvm unalias default; nvm deactivate; nvm uninstall 18; nvm uninstall 22; nvm uninstall 26; nvm cache clear", H, timeout=120)
    for d in (P, H + "/my-cafe", H + "/friend-cafe", H + "/vite-test"):
        shutil.rmtree(d, ignore_errors=True)
    run("nvm install 18", H, timeout=300)  # part 1's computer already has Node 18


setup()
os.makedirs(H + "/vite-test", exist_ok=True)
# Part 1: an old Node can't run today's Vite
step("vite18", "npm create vite@latest my-cafe -- --template react-ts", H + "/vite-test", answers=[(r"Ok to proceed", "y\r")], node="18")
step("v18", "node -v", node="18")
if not only:  # part 2 starts on a computer with no nvm Node yet
    run("nvm unalias default; nvm deactivate; nvm uninstall 18; nvm cache clear", H, timeout=120)
# Part 2: nvm
step("nvmv", "nvm -v")
step("nonvm", 'PS1="$ " exec bash --norc --noprofile -i', nvm=False, answers=[(r"\$ ", "nvm -v\r"), (r"\$ ", "exit\r")], timeout=20)
step("install-18", "nvm install 18")
step("install-22", "nvm install 22")
step("install-lts", "nvm install --lts")
step("ls", "nvm ls", node="26")
step("use22", "nvm use 22 && node -v && npm -v")
step("which22", "which node", node="22")
step("use26", "nvm use 26 && node -v && npm -v")
step("which26", "which node", node="26")
step("newtab0", "node -v")
step("alias", "nvm alias default 26")
step("newtab", "node -v")
step("current", "nvm current")
os.makedirs(P, exist_ok=True)
step("nvmrc", "echo 26 > .nvmrc && cat .nvmrc && nvm use", P, node="22")
# Part 3: npm init
step("npmv", "node -v && npm -v", P, node="26")
step("init", "npm init", P, node="26", answers=[(r"package name:", "\r"), (r"version:", "\r"), (r"description:", "우리 카페 연습 프로젝트\r"),
                                                  (r"entry point:", "main.js\r"), (r"test command:", "\r"), (r"git repository:", "\r"),
                                                  (r"keywords:", "\r"), (r"author:", "haneul\r"), (r"license:", "\r"), (r"type:", "\r"), (r"Is this OK\?", "\r")])
step("cat-pkg0", "cat package.json", P, nvm=False)
os.makedirs(H + "/quick-init", exist_ok=True)
step("init-y", "npm init -y", H + "/quick-init", node="26")
os.makedirs(H + "/Cafe-Shop", exist_ok=True)
step("init-cap", "npm init", H + "/Cafe-Shop", node="26", answers=[(r"package name:", "Cafe Shop\r"), (r"package name:", "\x03")])
# Part 4: install, require, scripts
step("install", "npm install dayjs", P, node="26")
step("ls-after", "ls && ls node_modules", P, nvm=False)
step("cat-pkg1", "cat package.json", P, nvm=False)
MAIN = ('const dayjs = require("dayjs");\n\nconst today = dayjs("2026-12-07");\nconst open = today.add(30, "day");\n\nconsole.log("오늘:", today.format("YYYY-MM-DD"));\nconsole.log("30일 뒤 2호점 오픈:", open.format("YYYY-MM-DD"));\n')
for f in (P + "/main.js", OUT + "/main.js"):
    open(f, "w").write(MAIN)
step("run-main", "node main.js", P, node="26")
if not only:  # a single-step rerun skips the file edits between steps
    pk = json.load(open(P + "/package.json"))
    pk["scripts"] = {"start": "node main.js", "test": pk["scripts"]["test"]}
    open(P + "/package.json", "w").write(json.dumps(pk, indent=2, ensure_ascii=False) + "\n")
step("cat-pkg2", "cat package.json", P, nvm=False)
step("npm-start", "npm start", P, node="26")
step("npm-run-start", "npm run start", P, node="26")
step("npm-run", "npm run", P, node="26")
step("du", "du -sh node_modules", P, nvm=False)
step("rm-nm", "rm -rf node_modules && ls", P, nvm=False)
step("nomod", "node main.js", P, node="26")
step("reinstall", "npm install", P, node="26")
step("start-again", "npm start", P, node="26")
# errors
step("nopkg", "npm start", H, node="26")
step("nodev", "npm run dev", P, node="26")
step("typo", "npm install dayjss", P, node="26")
# real cases: a friend's project, then Vite on 26
F = H + "/friend-cafe"
if not only:
    os.makedirs(F, exist_ok=True)
    for f in ("package.json", "package-lock.json", "main.js"):
        shutil.copy(P + "/" + f, F + "/" + f)
    open(F + "/.nvmrc", "w").write("26\n")
    pf = json.load(open(F + "/package.json")); pf["name"] = "friend-cafe"; open(F + "/package.json", "w").write(json.dumps(pf, indent=2, ensure_ascii=False) + "\n")
    open(F + "/.gitignore", "w").write("node_modules\n")
step("friend-ls", "ls -a", F, nvm=False)
step("friend-use", "nvm use", F, node="22")
step("friend-install", "npm install", F, node="26")
step("friend-start", "npm start", F, node="26")
step("vite26", "npm create vite@latest my-cafe -- --template react-ts", H + "/vite-test", node="26", answers=[(r"Ok to proceed", "y\r"), (r"Use Vite|Install with npm|lint|◆", "\x03")], timeout=60)
json.dump(res, open(OUT + "/all.json", "w"), ensure_ascii=False, indent=1)
