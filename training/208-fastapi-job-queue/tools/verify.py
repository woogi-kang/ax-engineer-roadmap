"""Checks the lesson without a browser: every slide in deck.json exists, the README's 구성 table matches the deck's parts,
the README's code is code demo.py ran or s208's, the handed-out files are the right ones, quiz and practice pages lie in their part,
and nothing made on this machine (paths, ports, user name) is left in the results. With a project folder as argument (a student's
~/cafe-api after the README) it also compares that project with s208.
Usage: python3 tools/verify.py [~/cafe-api]"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
ROOT = os.path.dirname(CH)
S208 = os.path.join(ROOT, "131-fastapi-first", "tools", "cafe-api-steps", "s208")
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

# README code: every python block is a whole step of the lesson (tools/out/res.json holds the versions demo.py ran) or lines of s208
def read(name):
    return open(os.path.join(S208, name)).read()


RES = json.load(open(os.path.join(HERE, "out", "res.json")))
practice = readme.split("## 실습")[1].split("## 명령어 요약")[0]
blocks = re.findall(r"```python\n(.*?)```", practice, re.S)
whole = {k: v for k, v in RES["code"].items() if isinstance(v, str)}
names = [next((k for k, v in whole.items() if v == b), None) for b in blocks]
lines = {l for f in os.listdir(S208) if f.endswith(".py") for l in read(f).split("\n")} | {l for k in ("o/wait", "o/bg") for l in whole[k].split("\n")}
for b, n in zip(blocks, names):
    if n is None and any(l not in lines for l in b.split("\n")):
        bad.append("README python block is neither a step nor lines of s208: " + b.split("\n")[0])
for f in ("jobs.py", "report.py"):
    if "s208/" + f not in names:
        bad.append(f"README has no whole {f} of s208")
for f in ("receipt1", "w/first"):
    if f not in names:
        bad.append(f"README has no whole {f}")
for f in ("receipt.py", "worker.py", "orders.py", "jobs.py", "report.py", "models.py", "settings.py"):
    if whole["s208/" + f] != read(f):
        bad.append(f"res.json was made with another {f}: run demo.py again")
for f in ("conftest.py", "test_jobs.py", "test_report.py"):
    if open(os.path.join(CH, f)).read() != read(f):
        bad.append(f"{f} differs from s208:{f}")
for f in ("mail_server.py", "crash.py"):
    if open(os.path.join(CH, f)).read() != whole[f]:
        bad.append(f"{f} is not the file demo.py ran")

# a project made by following the README (python3 tools/verify.py ~/cafe-api): its files equal s208
if len(sys.argv) > 1:
    for f in sorted(os.listdir(S208)):
        if f in ("uv.lock", ".env.example") or f.startswith("__"):
            continue
        mine = os.path.join(os.path.expanduser(sys.argv[1]), f)
        if not os.path.exists(mine) or open(mine).read().rstrip() != read(f).rstrip():
            bad.append(f"{f} in {sys.argv[1]} differs from s208")

# quiz and practice point at pages of the right part
part_of = lambda n: next(d for d, a, z in ranges if a <= n <= z)
for p_ in json.load(open(os.path.join(CH, "quiz.json")))["parts"]:
    for q in p_["questions"]:
        if part_of(q["page"]) != p_["part"]:
            bad.append(f"quiz {q['id']}: page {q['page']} is not in {p_['part']}")
for c in json.load(open(os.path.join(CH, "practice.json")))["cells"]:
    if part_of(c["page"]) != c["part"]:
        bad.append(f"practice {c['id']}: page {c['page']} is not in {c['part']}")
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
    if not f.endswith("README.md") and re.search(r"\b8058\b|\b55498\b|\b9158\b|\b56398\b|lab18|redis18", t):
        bad.append(f"{os.path.basename(f)}: real port")

print(len(order), "slides,", len(deck["sections"]), "sections:", ", ".join(f"{d} {a}~{b}" for d, a, b in ranges))
print("problems:", len(bad))
for b in bad:
    print(" -", b)
sys.exit(1 if bad else 0)
