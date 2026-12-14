"""Runs every terminal and browser scene of deck 95 for real and saves them to out/term.json and out/shots/.

Each terminal scene is a real command in a pseudo terminal (100 columns), answered key by key the way a student
would, read through pyte so colors stay (dim text is kept as "dim"). Folder: /Users/haneul (HOME), so paths read
like a Mac. Node.js 26.14.0 (the class version) at /opt/node26, Node.js 18.20.8 at /opt/node18 for the version
error; needs network (npm registry, Google Fonts for next/font). Browser shots: tools/shots.js (Playwright Chromium).
Usage: python3 tools/demo.py
"""
import json, os, re, shutil, subprocess, sys, time
import pexpect, pyte

HOME = "/Users/haneul"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
COLS, ROWS = 100, 60
CACHE = "/tmp/npm-cache-95"
NODE26, NODE18 = "/opt/node26/bin", "/opt/node18/bin"


class Scr(pyte.Screen):
    def select_graphic_rendition(self, *attrs, private=False):
        attrs = list(attrs)
        if 22 in attrs:
            attrs.append(23)
        attrs = [3 if a == 2 else a for a in attrs]   # keep SGR 2 (dim) as "italics" so we can read it back
        super().select_graphic_rendition(*attrs)


def env(node=NODE26):
    e = dict(os.environ)
    e["PATH"] = node + ":" + e["PATH"]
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
    def __init__(self, cmd, cwd, node=NODE26):
        self.scr = Scr(COLS, ROWS)
        self.st = pyte.ByteStream(self.scr)
        self.t0 = time.time()
        self.child = pexpect.spawn("bash", ["-c", cmd], cwd=cwd, env=env(node), dimensions=(ROWS, COLS))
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


def run_to_end(cmd, cwd, timeout=180, node=NODE26):
    r = Run(cmd, cwd, node)
    t0 = time.time()
    while r.alive and time.time() - t0 < timeout:
        r.pump(timeout=timeout, settle=3600)
    s = r.snap()
    s["secs"] = round(time.time() - t0, 1)
    return s


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)


def shot(name, url, *edit):
    subprocess.run(["node", os.path.join(HERE, "shots.js"), name, url, *edit], check=True)


def prettier(path):
    subprocess.run(f"npx -y prettier@3.10.2 --write {path}", shell=True, check=True, env=env(), capture_output=True)


def text_files(root):
    out = {}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ("node_modules", ".next", ".git")]
        for f in fn:
            pth = os.path.join(dp, f)
            try:
                out[os.path.relpath(pth, root)] = open(pth).read()
            except UnicodeDecodeError:
                out[os.path.relpath(pth, root)] = None
    return out


def ls_a(d):
    return run_to_end("ls -a -p", d)


def last_question(r):
    q = [l for l in r.scr.display if l.startswith("? ")]
    return q[-1].rstrip() if q else None


def clear_prefs():
    """create-next-app keeps the last answers in ~/.config and then offers "No, reuse previous settings";
    a student's first run has no saved answers, so every create scene starts without them."""
    shutil.rmtree(os.path.join(HOME, ".config", "create-next-app-nodejs"), ignore_errors=True)


def main():
    R = {}
    for d in ("next-cafe", "test-cafe", "by-hand", "NextCafe", "my-cafe", ".npm", ".config"):
        shutil.rmtree(os.path.join(HOME, d), ignore_errors=True)
    shutil.rmtree(CACHE, ignore_errors=True)
    shutil.rmtree(os.path.join(HERE, "out", "shots"), ignore_errors=True)
    R["versions"] = {k: subprocess.run(c, shell=True, capture_output=True, text=True, env=env()).stdout.strip()
                     for k, c in (("node", "node -v"), ("npm", "npm -v"), ("next", "npm view next version"),
                                  ("cna", "npm view create-next-app version"))}
    R["date"] = time.strftime("%Y-%m-%d")
    nc = os.path.join(HOME, "next-cafe")

    # 0. by hand: install next and run it with no files, then with only app/page.tsx
    bh = os.path.join(HOME, "by-hand")
    os.makedirs(bh)
    R["bh_init"] = run_to_end("npm init -y", bh)
    R["bh_install"] = run_to_end("npm install next react react-dom", bh)
    R["bh_dev0"] = run_to_end("npx next dev", bh, timeout=60)
    write(os.path.join(bh, "app", "page.tsx"), 'export default function Home() {\n  return <h1>우리 카페</h1>;\n}\n')
    r = Run("npx next dev", bh)
    r.pump(r"Ready in", timeout=90)
    shot("byhand", "http://localhost:3000/")
    r.pump(r"GET / 500", timeout=60)
    R["bh_dev1"] = r.snap()
    r.send("CTRL_C"); r.pump(None, timeout=15)
    R["bh_after"] = sorted(os.listdir(bh)) + ["app/" + x for x in sorted(os.listdir(os.path.join(bh, "app")))]

    # A. the class command: npx create-next-app@latest next-cafe, first time (Ok to proceed), recommended defaults
    clear_prefs()
    r = Run("npx create-next-app@latest next-cafe", HOME)
    r.pump(r"Ok to proceed"); R["c_ok"] = r.snap(); r.send("y", "ENTER")
    r.pump(r"recommended Next.js defaults", timeout=120); R["c_defaults"] = r.snap(); r.send("ENTER")
    r.pump(r"Installing dependencies", timeout=60, settle=0.3); R["c_installing"] = r.snap()
    while r.alive:
        r.pump(timeout=300, settle=3600)
    R["c_done"] = r.snap()
    R["files"] = text_files(nc)
    R["ls0"] = ls_a(nc)
    R["docs"] = run_to_end("ls node_modules/next/dist/docs", nc)

    # B. no name, then "No, customize settings": every question, answered with Enter (the default)
    clear_prefs()
    r = Run("npx create-next-app@latest", HOME)
    r.pump(r"project named"); R["b_name"] = r.snap()
    r.send(*"test-cafe"); r.pump(r"test-cafe", settle=0.5); R["b_name_typed"] = r.snap(); r.send("ENTER")
    r.pump(r"recommended Next.js defaults"); r.send("DOWN"); r.pump(r"customize", settle=0.6); R["b_custom"] = r.snap(); r.send("ENTER")
    R["b_q"] = []
    seen = set()
    for _ in range(20):
        r.pump(timeout=60, settle=1.5)
        if "Creating a new Next.js app" in "\n".join(r.scr.display):
            break
        q = last_question(r)
        if q and q not in seen:
            seen.add(q)
            R["b_q"].append(r.snap())
            r.send("ENTER")
    while r.alive:
        r.pump(timeout=300, settle=3600)
    R["b_done"] = r.snap()
    R["b_same"] = text_files(os.path.join(HOME, "test-cafe")) == {k: (v.replace("test-cafe", "next-cafe") if v else v) for k, v in R["files"].items()} or \
        sorted(text_files(os.path.join(HOME, "test-cafe"))) == sorted(R["files"])

    # C. creation errors: capital letters, the same folder again
    R["e_upper"] = run_to_end("npx create-next-app@latest NextCafe --yes", HOME)
    R["e_exists"] = run_to_end("npx create-next-app@latest next-cafe --yes", HOME)

    # D. Node 18
    R["e_node18_v"] = run_to_end("node -v", nc, node=NODE18)
    R["e_node18"] = run_to_end("npm run dev", nc, node=NODE18)

    # E. npm run dev, the first page, Fast Refresh, the page source
    page = os.path.join(nc, "app", "page.tsx")
    layout = os.path.join(nc, "app", "layout.tsx")
    orig_page, orig_layout = open(page).read(), open(layout).read()
    r = Run("npm run dev", nc)
    r.pump(r"Ready in", timeout=90); R["dev"] = r.snap()
    R["ls_dev"] = ls_a(nc)
    m = re.search(r"<h1[^>]*>([\s\S]*?)</h1>", orig_page)
    h1_inner = m.group(1)
    shot("home", "http://localhost:3000/", "edit", page, h1_inner, "\n            우리 카페에 어서 오세요\n          ")
    prettier(page)
    R["page_edit"] = open(page).read()
    r.pump(r"GET / 200", timeout=30); time.sleep(2); R["dev_get"] = r.snap()
    shot("source", "view-source:http://localhost:3000/")
    R["raw"] = subprocess.run("curl -s http://localhost:3000/", shell=True, capture_output=True, text=True).stdout

    # E2. the same project twice, and a second project while 3000 is taken
    R["e_twice"] = run_to_end("npm run dev", nc, timeout=60)
    r2 = Run("npm run dev", os.path.join(HOME, "test-cafe"))
    r2.pump(r"Ready in", timeout=90); R["e_port"] = r2.snap(); r2.send("CTRL_C"); r2.pump(None, timeout=15)

    # F. page.tsx without export default
    open(page, "w").write(open(os.path.join(HERE, "files", "noexport", "page.tsx")).read()); prettier(page)
    R["page_noexport"] = open(page).read()
    time.sleep(2)
    shot("noexport", "http://localhost:3000/")
    time.sleep(2); R["dev_noexport"] = r.snap()

    # G. the cafe first page: page.tsx and layout.tsx (title, lang)
    open(page, "w").write(open(os.path.join(HERE, "files", "cafe", "page.tsx")).read()); prettier(page)
    lay = orig_layout.replace('title: "Create Next App"', 'title: "우리 카페"').replace('description: "Generated by create next app"', 'description: "우리 카페 메뉴와 영업시간"').replace('lang="en"', 'lang="ko"')
    open(layout, "w").write(lay); prettier(layout)
    R["page_cafe"], R["layout_cafe"] = open(page).read(), open(layout).read()
    time.sleep(2)
    shot("cafe", "http://localhost:3000/")

    # H. 85's components moved in, imported with @/
    shutil.copytree(os.path.join(HERE, "files", "components85"), os.path.join(nc, "components"))
    for f in os.listdir(os.path.join(nc, "components")):
        prettier(os.path.join(nc, "components", f))
    open(page, "w").write(open(os.path.join(HERE, "files", "comp", "page.tsx")).read()); prettier(page)
    R["page_comp"] = open(page).read()
    R["components"] = {f: open(os.path.join(nc, "components", f)).read() for f in sorted(os.listdir(os.path.join(nc, "components")))}
    time.sleep(2)
    shot("comp", "http://localhost:3000/")
    # the same import with a wrong path
    open(page, "w").write(R["page_comp"].replace('"@/components/Header"', '"@/component/Header"'))
    time.sleep(2)
    shot("badpath", "http://localhost:3000/")
    time.sleep(2); R["dev_badpath"] = r.snap()
    open(page, "w").write(R["page_comp"])
    time.sleep(2)
    r.send("CTRL_C"); r.pump(None, timeout=15); R["dev_stop"] = r.snap()
    R["devlog"] = [json.loads(l) for l in open(os.path.join(nc, ".next", "dev", "logs", "next-development.log")) if l.strip()]

    # I. build and start (the cafe page with components)
    R["build"] = run_to_end("npm run build", nc, timeout=300)
    R["ls_build"] = ls_a(nc)
    r = Run("npm start", nc)
    r.pump(r"Ready in", timeout=60); R["start"] = r.snap()
    shot("start", "http://localhost:3000/")
    r.send("CTRL_C"); r.pump(None, timeout=15)

    # put next-cafe back the way create-next-app made it (96 starts from there)
    open(page, "w").write(orig_page); open(layout, "w").write(orig_layout)
    shutil.rmtree(os.path.join(nc, "components"))

    json.dump(R, open(os.path.join(OUT, "term.json"), "w"), ensure_ascii=False, indent=1)
    print("saved", len(R), "scenes")


if __name__ == "__main__":
    main()
