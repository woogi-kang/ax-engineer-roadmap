"""Checks the lesson without a browser: every slide in deck.json exists, the README's 구성 table matches the deck's parts,
the README's code is s191's code, cafe.sql and test_auth.py are the s191 files, and nothing made on this machine
(paths, ports, user name) is left in the results.
Usage: python3 tools/verify.py"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
ROOT = os.path.dirname(CH)
S191 = os.path.join(ROOT, "131-fastapi-first", "tools", "cafe-api-steps", "s191")
bad = []

deck = json.load(open(os.path.join(CH, "slides", "deck.json")))
order = deck["order"]
missing = [s for s in order if not os.path.exists(os.path.join(CH, "slides", s + ".html"))]
bad += [f"no slide file {s}.html" for s in missing]
extra = [f[:-5] for f in os.listdir(os.path.join(CH, "slides")) if f.endswith(".html") and f[:-5] not in order]
bad += [f"slide file not in order: {s}" for s in extra]
for s in order:
    h = open(os.path.join(CH, "slides", s + ".html")).read()
    if "<aside>" not in h or "</section>" not in h:
        bad.append(f"{s}: no notes or no closing section")

# parts: deck sections -> page ranges
page = {s: i + 1 for i, s in enumerate(order)}
starts = sorted((page[v["start"]], k, v["description"]) for k, v in deck["sections"].items())
ranges = []
for i, (p, k, d) in enumerate(starts):
    end = starts[i + 1][0] - 1 if i + 1 < len(starts) else len(order)
    ranges.append((d, p, end))
readme = open(os.path.join(CH, "README.md")).read()
tbl = readme.split("## 구성")[1].split("## 핵심 개념")[0]
rows = [r for r in tbl.split("\n") if r.startswith("| ") and not r.startswith("| 파트") and not r.startswith("| ---")]
got = []
for r in rows:
    cells = [c.strip() for c in r.strip("|").split("|")]
    name = re.sub(r"^\d+ · ", "", cells[0])
    a, b = (int(x) for x in cells[1].split("~"))
    got.append((name, a, b))
if got != ranges:
    bad.append(f"README 구성 {got} != deck {ranges}")
if got and (got[0][1] != 1 or got[-1][2] != len(order)):
    bad.append("README 구성 does not run from the cover to the last slide")

# README code equals s191: auth.py's blocks join into the whole file, every other python line is a line of s191
def read(name):
    return open(os.path.join(S191, name)).read()


practice = readme.split("## 실습")[1].split("## 명령어 요약")[0]
blocks = re.findall(r"```python\n(.*?)```", practice, re.S)
auth = [b for b in blocks if b.startswith(("from datetime", "def get_user", '@router.post("/users"'))]
if "\n\n".join(auth) != read("auth.py"):
    bad.append("README auth.py blocks do not join into s191:auth.py")
lines = {l for f in os.listdir(S191) if f.endswith(".py") for l in read(f).split("\n")}
for b in blocks:
    for l in b.split("\n"):
        if l not in lines and "그대로" not in l:
            bad.append(f"README python line not in s191: {l}")
for f in ("cafe.sql", "test_auth.py"):
    if open(os.path.join(CH, f)).read() != read(f):
        bad.append(f"{f} differs from s191:{f}")
if readme.count("\n") >= 400:
    bad.append("README has 400 lines or more")

# no path, port or name of the machine that made the screens
made = [os.path.join(CH, "slides", f) for f in os.listdir(os.path.join(CH, "slides"))] + [os.path.join(HERE, "out", "res.json")]
made += [os.path.join(CH, f) for f in ("README.md", "quiz.json", "practice.json") if os.path.exists(os.path.join(CH, f))]
for f in made:
    t = re.sub(r"base64,[A-Za-z0-9+/=]+", "", open(f).read())
    home = re.escape(os.path.basename(os.path.expanduser("~")))
    for m in re.findall(rf"/private/\S{{0,40}}|scratchpad|/Users/(?!haneul)\w+|\b{home}\b", t):
        bad.append(f"{os.path.basename(f)}: local path or name {m}")
    if not f.endswith("README.md") and re.search(r"8043|55482", t):
        bad.append(f"{os.path.basename(f)}: real port")

print(len(order), "slides,", len(deck["sections"]), "sections:", ", ".join(f"{d} {a}~{b}" for d, a, b in ranges))
print("problems:", len(bad))
for b in bad:
    print(" -", b)
sys.exit(1 if bad else 0)
