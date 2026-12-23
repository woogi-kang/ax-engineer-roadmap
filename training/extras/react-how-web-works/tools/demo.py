"""Captures every real output of the extra deck "웹은 어떻게 동작하는가" into out/res.json.

- copies site/ to /Users/haneul/web-demo and serves it with `uv run python -m http.server 8000`
- curl -v (200), curl -I (404), curl -I with If-Modified-Since (304), the server's request log
- node's dns.lookup for a few names
- ssr/server.py on 8001: two requests, two different times
- the my-cafe Vite dev server (5173): the raw HTML curl gets
Browser facts (DOM, styles, boxes, timings) come from shoot.js.
Usage: python3 tools/demo.py
"""
import json, os, re, shutil, signal, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SITE = "/Users/haneul/web-demo"
SSR = "/Users/haneul/ssr-demo"
ENV = dict(os.environ, PATH="/tmp/n26/bin:" + os.environ["PATH"], HOME="/Users/haneul", NO_PROXY="localhost,127.0.0.1", no_proxy="localhost,127.0.0.1")
for k in ("HTTP_PROXY", "http_proxy"):
    ENV.pop(k, None)
res = {"term": {}, "log": {}}


def run(key, cmd, cwd=SITE, folder=None):
    """Runs cmd in a pseudo terminal (script -q), so curl prints what it prints in a terminal: no progress meter."""
    r = subprocess.run(["script", "-qec", cmd, "/dev/null"], cwd=cwd, env=dict(ENV, COLUMNS="100", LINES="50"), capture_output=True, text=True, timeout=60)
    out = re.sub(r"\x1b\[[0-9;]*m", "", re.sub(r"\r+\n", "\n", r.stdout).replace("\r", ""))
    res["term"][key] = {"cmd": cmd, "folder": folder or os.path.basename(cwd), "out": out.rstrip("\n")}
    print("$", cmd, "\n" + res["term"][key]["out"][:800], "\n")


shutil.rmtree(SITE, ignore_errors=True)
shutil.copytree(os.path.join(HERE, "site"), SITE)
os.makedirs(SSR, exist_ok=True)
shutil.copy(os.path.join(HERE, "ssr", "server.py"), SSR)
# fixed file times so Last-Modified is a plain date
t0 = time.mktime((2026, 12, 9, 10, 0, 0, 0, 0, -1))
for f in os.listdir(SITE):
    os.utime(os.path.join(SITE, f), (t0, t0))

srv = subprocess.Popen("uv run python -m http.server 8000", shell=True, cwd=SITE, env=dict(ENV, PYTHONUNBUFFERED="1"),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
time.sleep(3)
run("curl_v", "curl -v http://localhost:8000/")
run("curl_i", "curl -I http://localhost:8000/")
run("curl_404", "curl -I http://localhost:8000/menu.html")
lm = [l for l in res["term"]["curl_i"]["out"].splitlines() if l.startswith("Last-Modified")][0].split(": ", 1)[1].strip()
run("curl_304", f'curl -I -H "If-Modified-Since: {lm}" http://localhost:8000/style.css')
run("curl_css", "curl http://localhost:8000/style.css")
time.sleep(1)
os.killpg(srv.pid, signal.SIGINT)
log, _ = srv.communicate(timeout=10)
res["log"]["http_server"] = log
print(log)

run("dns", """node -e 'require("dns").lookup("github.com", (e, a) => console.log("github.com →", a))'""")
run("dns_none", """node -e 'require("dns").lookup("my-cafe.invalid", (e) => console.log(e.code))'""")

ssr = subprocess.Popen("uv run python server.py", shell=True, cwd=SSR, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
time.sleep(3)
run("ssr1", "curl http://localhost:8001/", cwd=SSR)
time.sleep(2)
run("ssr2", "curl http://localhost:8001/", cwd=SSR)
os.killpg(ssr.pid, signal.SIGTERM); ssr.wait()

vite = subprocess.Popen("npm run dev", shell=True, cwd="/Users/haneul/my-cafe", env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
time.sleep(6)
run("spa_curl", "curl http://localhost:5173/", cwd="/Users/haneul/my-cafe")
os.killpg(vite.pid, signal.SIGTERM); vite.wait()
json.dump(res, open(os.path.join(OUT, "res.json"), "w"), ensure_ascii=False, indent=1)

# ---------- browser shots (shoot.js) ----------
DOM_EVAL = r"""(() => {
  const rows = [];
  const walk = (n, d) => {
    if (n.nodeType === 1) {
      const r = n.getBoundingClientRect(), cs = getComputedStyle(n);
      rows.push({ d, tag: n.tagName.toLowerCase(), id: n.id, cls: n.className, text: n.children.length ? '' : n.textContent.trim(),
                  rect: [r.x, r.y, r.width, r.height].map(Math.round), display: cs.display, color: cs.color, fontSize: cs.fontSize, margin: cs.margin });
      for (const c of n.children) walk(c, d + 1);
    }
  };
  walk(document.documentElement, 0);
  const nav = performance.getEntriesByType('navigation')[0];
  const res = performance.getEntriesByType('resource').map((r) => ({ name: r.name.split('/').pop(), type: r.initiatorType, start: r.startTime, end: r.responseEnd }));
  const paint = performance.getEntriesByType('paint').map((p) => ({ name: p.name, t: p.startTime }));
  return { rows, nav: { responseEnd: nav.responseEnd, domInteractive: nav.domInteractive, dcl: nav.domContentLoadedEventEnd, load: nav.loadEventEnd }, res, paint,
           styleSheets: [...document.styleSheets[0].cssRules].map((r) => r.cssText) };
})()"""
SPA_EVAL = r"""(() => ({ rootHTML: document.querySelector('#root').innerHTML.length, rootKids: document.querySelector('#root').children.length,
  text: document.querySelector('#root').innerText.slice(0, 200) }))()"""
COUNT_EVAL = "document.querySelector('#count').textContent"
shots = [
    {"name": "web", "url": "http://localhost:8000/", "eval": DOM_EVAL},
    {"name": "web_click", "url": "http://localhost:8000/", "click": ["button", 3], "eval": COUNT_EVAL},
    {"name": "web_nojs", "url": "http://localhost:8000/", "js": False, "click": ["button", 3], "eval": COUNT_EVAL},
    {"name": "web_404", "url": "http://localhost:8000/menu.html"},
    {"name": "ssr", "url": "http://localhost:8001/"},
    {"name": "spa", "url": "http://localhost:5173/", "eval": SPA_EVAL, "height": 760},
    {"name": "spa_nojs", "url": "http://localhost:5173/", "js": False, "eval": SPA_EVAL, "height": 760},
    {"name": "dnsfail", "url": "http://my-cafe.invalid/", "headed": True},
]
json.dump(shots, open("/tmp/shots.json", "w"))
procs = [subprocess.Popen(c, shell=True, cwd=d, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
         for c, d in (("uv run python -m http.server 8000", SITE), ("uv run python server.py", SSR), ("npm run dev", "/Users/haneul/my-cafe"))]
time.sleep(7)
SENV = dict(ENV, LANGUAGE="ko")
for k in ("HTTPS_PROXY", "https_proxy"):
    SENV.pop(k, None)
subprocess.run(f"xvfb-run -a node {HERE}/shoot.js /tmp/shots.json {OUT}/shots", shell=True, env=SENV, cwd=HERE)
for pr in procs:
    os.killpg(pr.pid, signal.SIGTERM)
