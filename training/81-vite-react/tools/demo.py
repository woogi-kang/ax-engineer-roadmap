"""Runs every terminal scene of deck 81 for real and saves the screens to out/term.json.

Each scene is a real command in a pseudo terminal (100 columns), answered key by key the way a student would,
read through pyte so colors stay (dim text is kept as "dim"). Folder: /Users/haneul (HOME), so paths read like
a Mac. Needs node 26 (the class version), npm, network (npm registry). Usage: python3 tools/demo.py
"""
import json, os, re, shutil, subprocess, sys, time
import pexpect, pyte

HOME = "/Users/haneul"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
COLS, ROWS = 100, 60
CACHE = "/tmp/npm-cache-81"


class Scr(pyte.Screen):
    def select_graphic_rendition(self, *attrs, private=False):
        attrs = list(attrs)
        if 22 in attrs:
            attrs.append(23)
        attrs = [3 if a == 2 else a for a in attrs]   # keep SGR 2 (dim) as "italics" so we can read it back
        super().select_graphic_rendition(*attrs)


def env():
    e = dict(os.environ)
    e.update(HOME=HOME, TERM="xterm-256color", COLUMNS=str(COLS), LINES=str(ROWS), npm_config_cache=CACHE,
             npm_config_update_notifier="false", npm_config_fund="true", FORCE_COLOR="1")
    for k in list(e):   # run as a student's terminal would: no CI, no AI-agent markers (oxlint shortens its report for agents)
        if k == "CI" or k.startswith(("CLAUDE", "AI_AGENT", "CCR_", "CODEX", "CURSOR_")):
            e.pop(k)
    return e


def runs(scr):
    """Screen lines as [[text, fg, bold, dim], ...], trailing blank lines dropped."""
    out = []
    for y in range(scr.lines):
        row = scr.buffer[y]
        cells = [row[x] for x in range(scr.columns)]
        line, cur = [], None
        for c in cells:
            k = (c.fg, c.bold, c.italics)
            if cur and cur[1:] == list(k):
                cur[0] += c.data
            else:
                cur = [c.data, c.fg, c.bold, c.italics]
                line.append(cur)
        while line and not line[-1][0].strip():
            line.pop()
        if line:
            line[-1][0] = line[-1][0].rstrip()
        out.append(line)
    while out and not out[-1]:
        out.pop()
    return out


class Run:
    def __init__(self, cmd, cwd):
        self.scr = Scr(COLS, ROWS)
        self.st = pyte.ByteStream(self.scr)
        self.t0 = time.time()
        self.child = pexpect.spawn("bash", ["-c", cmd], cwd=cwd, env=env(), dimensions=(ROWS, COLS))
        self.alive = True

    def pump(self, until=None, timeout=60, settle=1.0):
        end = time.time() + timeout
        last = time.time()
        while time.time() < end:
            try:
                d = self.child.read_nonblocking(65536, timeout=0.2)
                self.st.feed(d)
                last = time.time()
            except pexpect.TIMEOUT:
                pass
            except pexpect.EOF:
                self.alive = False
                return
            txt = "\n".join(self.scr.display)
            if until and re.search(until, txt) and (settle == 0 or time.time() - last > settle):
                return
            if not until and time.time() - last > settle:
                return
        raise SystemExit(f"timeout waiting for {until!r}:\n" + "\n".join(self.scr.display))

    def send(self, *keys):
        for k in keys:
            self.child.send({"ENTER": "\r", "DOWN": "\x1b[B", "UP": "\x1b[A", "CTRL_C": "\x03"}.get(k, k))
            time.sleep(0.4)

    def snap(self):
        return {"lines": runs(self.scr), "t": round(time.time() - self.t0, 1)}

    def finish(self, timeout=120):
        self.pump(None if not self.alive else None, timeout=timeout, settle=3600) if self.alive else None


def run_to_end(cmd, cwd, timeout=180):
    r = Run(cmd, cwd)
    t0 = time.time()
    while r.alive and time.time() - t0 < timeout:
        r.pump(timeout=timeout, settle=3600)
    s = r.snap()
    s["secs"] = round(time.time() - t0, 1)
    return s


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)


def main():
    R = {}
    for d in ("my-cafe", "quick-cafe", "lint-es", "admin-page", "friend-cafe", "test-cafe"):
        shutil.rmtree(os.path.join(HOME, d), ignore_errors=True)
    shutil.rmtree(CACHE, ignore_errors=True)
    R["versions"] = {k: subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()
                     for k, c in (("node", "node -v"), ("npm", "npm -v"))}

    # 0. without a tool: index.html that loads App.tsx, served the way 74 served main.js
    hand = os.path.join(HOME, "react-by-hand")
    shutil.rmtree(hand, ignore_errors=True)
    shutil.copytree(os.path.join(HERE, "hand"), hand)
    srv = subprocess.Popen(["python3", "-m", "http.server", "3000"], cwd=hand, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    subprocess.run(["node", os.path.join(HERE, "shots.js"), "why", "http://127.0.0.1:3000/index.html"], check=True)
    srv.terminate()

    # A. the class command, answered: y, Oxlint (Enter), DevTools No (Enter), Install and start now -> No
    r = Run("npm create vite@latest my-cafe -- --template react-ts", HOME)
    r.pump(r"Ok to proceed"); R["c_install"] = r.snap(); r.send("y", "ENTER")
    r.pump(r"Which linter"); R["c_linter"] = r.snap(); r.send("ENTER")
    r.pump(r"Add Vite DevTools"); R["c_devtools"] = r.snap(); r.send("ENTER")
    r.pump(r"Install with npm"); R["c_start"] = r.snap(); r.send("DOWN")
    r.pump(r"Install with npm", settle=0.6); R["c_start_no"] = r.snap(); r.send("ENTER")
    r.pump(r"npm run dev"); R["c_done"] = r.snap()
    R["tree0"] = sorted(os.listdir(os.path.join(HOME, "my-cafe")))
    R["pkg"] = open(os.path.join(HOME, "my-cafe", "package.json")).read()
    R["oxlintrc"] = open(os.path.join(HOME, "my-cafe", ".oxlintrc.json")).read()
    R["gitignore"] = open(os.path.join(HOME, "my-cafe", ".gitignore")).read()

    # B. without `--`: npm keeps --template for itself, create-vite only sees "react-ts"
    r = Run("npm create vite@latest test-cafe --template react-ts", HOME)
    r.pump(r"Select a framework"); R["nodash"] = r.snap(); r.send("CTRL_C"); r.pump(None, timeout=10)
    R["nodash_cancel"] = r.snap()
    r = Run("npm create vite@latest test-cafe", HOME)
    r.pump(r"Select a framework"); r.send("DOWN", "DOWN", "ENTER")
    r.pump(r"Select a variant"); R["variant"] = r.snap(); r.send("CTRL_C"); r.pump(None, timeout=10)
    shutil.rmtree(os.path.join(HOME, "test-cafe"), ignore_errors=True)

    # C. the same folder name again: create-vite asks what to do with a folder that is not empty
    r = Run("npm create vite@latest my-cafe -- --template react-ts", HOME)
    r.pump(r"not empty|Please choose"); R["notempty"] = r.snap(); r.send("CTRL_C"); r.pump(None, timeout=10)
    R["notempty_cancel"] = r.snap()

    # D. outside the project / before npm install
    R["dev_home"] = run_to_end("npm run dev", HOME)
    R["dev_noinstall"] = run_to_end("npm run dev", os.path.join(HOME, "my-cafe"))

    # E. npm install
    R["install"] = run_to_end("npm install", os.path.join(HOME, "my-cafe"))
    R["tree1"] = sorted(os.listdir(os.path.join(HOME, "my-cafe")))
    R["nm_count"] = len([x for x in os.listdir(os.path.join(HOME, "my-cafe", "node_modules")) if not x.startswith(".")])
    R["nm_size"] = subprocess.run("du -sh node_modules | cut -f1", shell=True, cwd=os.path.join(HOME, "my-cafe"), capture_output=True, text=True).stdout.strip()

    # F. npm run dev, browser shots (before / after editing App.tsx), a second server, Ctrl+C
    app = os.path.join(HOME, "my-cafe", "src", "App.tsx")
    orig = open(app).read()
    r = Run("npm run dev", os.path.join(HOME, "my-cafe"))
    r.pump(r"press h \+ enter"); R["dev"] = r.snap()
    subprocess.run(["node", os.path.join(HERE, "shots.js"), "hmr", "http://localhost:5173/", app], check=True)
    r.pump(r"hmr update", timeout=20); R["dev_hmr"] = r.snap()
    r2 = Run("npm run dev", os.path.join(HOME, "my-cafe"))
    r2.pump(r"press h \+ enter"); R["dev2"] = r2.snap(); r2.send("CTRL_C"); r2.pump(None, timeout=10)
    r.send("h", "ENTER"); r.pump(r"press q \+ enter|quit", timeout=10); R["dev_help"] = r.snap()
    r.send("CTRL_C"); r.pump(None, timeout=10); R["dev_stop"] = r.snap()
    open(app, "w").write(orig)
    time.sleep(1)
    subprocess.run(["node", os.path.join(HERE, "shots.js"), "down", "http://localhost:5173/"], check=True)

    # G. a linter: one unused variable; the app still runs, the linter points at it
    bad = orig.replace("function App() {\n", "function App() {\n  const price = 4500\n")
    open(app, "w").write(bad)
    R["lint_ox"] = run_to_end("npm run lint", os.path.join(HOME, "my-cafe"))
    open(app, "w").write(orig)
    R["lint_ox_ok"] = run_to_end("npm run lint", os.path.join(HOME, "my-cafe"))

    # H. the same project with ESLint
    r = Run("npm create vite@latest lint-es -- --template react-ts", HOME)
    r.pump(r"Which linter"); r.send("DOWN"); r.pump(r"Which linter", settle=0.6); R["c_linter_es"] = r.snap(); r.send("ENTER")
    r.pump(r"Add Vite DevTools"); r.send("ENTER")
    r.pump(r"Install with npm"); r.send("DOWN", "ENTER")
    r.pump(r"npm run dev")
    es = os.path.join(HOME, "lint-es")
    R["eslint_config"] = open(os.path.join(es, "eslint.config.js")).read()
    R["pkg_es"] = open(os.path.join(es, "package.json")).read()
    R["install_es"] = run_to_end("npm install", es)
    open(os.path.join(es, "src", "App.tsx"), "w").write(bad)
    R["lint_es"] = run_to_end("npm run lint", es)
    for k, d in (("time_ox", os.path.join(HOME, "my-cafe")), ("time_es", es)):
        ts = []
        for _ in range(5):
            t = time.time(); subprocess.run("node_modules/.bin/" + ("oxlint" if k == "time_ox" else "eslint ."), shell=True, cwd=d, capture_output=True, env=env()); ts.append(time.time() - t)
        R[k] = round(min(ts), 2)
    R["nm_count_es"] = len([x for x in os.listdir(os.path.join(es, "node_modules")) if not x.startswith(".")])
    R["nm_size_es"] = subprocess.run("du -sh node_modules | cut -f1", shell=True, cwd=es, capture_output=True, text=True).stdout.strip()

    # I. answer Yes to "Install with npm and start now?"
    r = Run("npm create vite@latest quick-cafe -- --template react-ts", HOME)
    r.pump(r"Which linter"); r.send("ENTER"); r.pump(r"Add Vite DevTools"); r.send("ENTER")
    r.pump(r"Install with npm"); r.send("ENTER")
    r.pump(r"Starting dev server", timeout=180, settle=0); R["c_yes_install"] = r.snap()
    r.pump(r"press h \+ enter", timeout=180); R["c_yes"] = r.snap(); r.send("CTRL_C"); r.pump(None, timeout=10)

    # J. one go, no questions
    R["oneshot"] = run_to_end("npm create vite@latest admin-page -- --template react-ts --no-interactive", HOME)
    R["tree_admin"] = sorted(os.listdir(os.path.join(HOME, "admin-page")))

    # K. a friend's project from git: no node_modules, npm install, npm run dev
    mc = os.path.join(HOME, "my-cafe")
    for c in ("git init -q -b main", "git add .", "git -c user.name=haneul -c user.email=haneul@example.com commit -q -m 'feat: 우리 카페 첫 화면'"):
        subprocess.run(c, shell=True, cwd=mc, check=True)
    R["git_status_ignored"] = subprocess.run("git status --short | wc -l; git check-ignore -v node_modules", shell=True, cwd=mc, capture_output=True, text=True).stdout
    R["clone"] = run_to_end(f"git clone {mc} friend-cafe", HOME)
    R["tree_friend"] = sorted(os.listdir(os.path.join(HOME, "friend-cafe")))
    R["install_friend"] = run_to_end("npm install", os.path.join(HOME, "friend-cafe"))
    shutil.rmtree(os.path.join(mc, ".git"))

    # L. my-cafe still running, then the friend's project: Vite takes the next port
    r = Run("npm run dev", mc); r.pump(r"press h \+ enter")
    r2 = Run("npm run dev", os.path.join(HOME, "friend-cafe")); r2.pump(r"press h \+ enter"); R["dev_port"] = r2.snap()
    r2.send("CTRL_C"); r2.pump(None, timeout=10); r.send("CTRL_C"); r.pump(None, timeout=10)

    json.dump(R, open(os.path.join(OUT, "term.json"), "w"), ensure_ascii=False, indent=1)
    print("saved", len(R), "scenes")


if __name__ == "__main__":
    main()
