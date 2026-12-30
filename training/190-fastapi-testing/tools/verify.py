"""Checks the lesson without a browser: every slide in deck.json exists and has notes, the README's 구성 table matches the deck's
parts, the README's code is the s190 code (or the experiment in stages.py) line for line, code shown on slides comes from stages.py by
construction (gen.py), quiz.json and practice.json point at pages inside their parts, practice.json only holds lines that demo.py saw,
and nothing from this machine (paths, real ports, container name) is left in what students read.
Usage: python3 tools/verify.py [experiment.json]"""
import getpass, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
ROOT = os.path.dirname(CH)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import stages as X

S190 = os.path.join(ROOT, "131-fastapi-first", "tools", "shop-api-steps", "s190")
rd = lambda *a: open(os.path.join(*a), encoding="utf-8").read()
bad = []

deck = json.loads(rd(CH, "slides", "deck.json"))
order = deck["order"]
files = {f[:-5] for f in os.listdir(os.path.join(CH, "slides")) if f.endswith(".html")}
bad += [f"no slide file {s}.html" for s in order if s not in files]
bad += [f"slide file not in order: {s}" for s in files - set(order)]
html = {s: rd(CH, "slides", s + ".html") for s in order if s in files}
for s, h in html.items():
    if not re.search(r"<aside>[^<]{40,}", h) or "</section>" not in h:
        bad.append(f"{s}: no notes or no closing section")
if len(order) > 40:
    bad.append(f"{len(order)} slides")

page = {s: i + 1 for i, s in enumerate(order)}
starts = sorted((page[v["start"]], v["description"]) for v in deck["sections"].values())
ranges = [(d, p, starts[i + 1][0] - 1 if i + 1 < len(starts) else len(order)) for i, (p, d) in enumerate(starts)]
readme = rd(CH, "README.md")
got = []
for r in readme.split("## 구성")[1].split("## 핵심 개념")[0].split("\n"):
    c = [x.strip() for x in r.strip("|").split("|")]
    if len(c) == 3 and re.fullmatch(r"\d+~\d+", c[1]):
        a, b = map(int, c[1].split("~"))
        got.append((re.sub(r"^\d+ · ", "", c[0]), a, b))
if got != ranges:
    bad.append(f"README 구성 {got} != deck {ranges}")
if readme.count("\n") >= 400:
    bad.append("README has 400 lines or more")

known = [X.FIRST, X.SWAP, X.ROLL, X.BAD_ORDERS, X.T_PUT] + [rd(S190, f) for f in ("conftest.py", "test_products.py", "test_orders.py")]
blocks = re.findall(r"```python\n(.*?)```", readme, re.S)
for b in blocks:
    if not any(b in k for k in known):
        bad.append("README code is not a slice of the lesson's code:\n" + b[:200])
for name, text in (("conftest.py", X.CONFTEST), ("test_products.py", X.T_PRODUCTS), ("test_orders.py", X.T_ORDERS)):
    if text != rd(S190, name) or text.strip("\n") + "\n" not in blocks:
        bad.append(f"{name}: README or stages.py differs from s190")

parts = {d: (a, b) for d, a, b in ranges}
quiz = json.loads(rd(CH, "quiz.json"))["parts"]
if [p["part"] for p in quiz] != [d for d, _, _ in ranges[1:-1]]:
    bad.append("quiz parts differ from the deck's parts")
for p in quiz:
    for q in p["questions"]:
        a, b = parts[p["part"]]
        if not a <= q["page"] <= b:
            bad.append(f"quiz {q['id']}: page {q['page']} outside {a}~{b}")
res = json.loads(rd(HERE, "out", "res.json"))
seen = {re.sub(r"\x1b\[[0-9;]*m", "", l).rstrip() for v in res["scenes"].values() for s in v for l in s["out"].split("\n")}
cells = json.loads(rd(CH, "practice.json"))["cells"]
for c in cells:
    a, b = parts[c["part"]]
    if not a <= c["page"] <= b:
        bad.append(f"practice {c['id']}: page outside its part")
    bad += [f"practice {c['id']}: not in res.json: {l}" for s in c["steps"] for l in s["out"] if l not in seen]

student = {"README": readme.split("## 강사용")[0], "quiz": rd(CH, "quiz.json"), "practice": rd(CH, "practice.json"), "res": rd(HERE, "out", "res.json"), **html}
for k, t in student.items():
    for w in (getpass.getuser(), "55481", "8042", "fastapi-lab", "/private/tmp", "scratchpad"):
        if w in t:
            bad.append(f"{k}: contains {w}")
if len(sys.argv) > 1:
    e = json.loads(rd(sys.argv[1]))[os.path.basename(CH)]
    ref = json.loads(rd(ROOT, "site", "content", "experiments.json"))["136-fastapi-postgres"]
    if set(e) != set(ref) or any(len(f[1]) != len(e["labels"]) for f in e["frames"]) or e["answer"] == e["wrong"]:
        bad.append("experiment.json has another shape")
    print("experiment page", e["page"], "=", order[e["page"] - 1])

print(len(order), "slides,", ", ".join(f"{d} {a}~{b}" for d, a, b in ranges))
print(len(blocks), "README code blocks,", sum(len(p["questions"]) for p in quiz), "questions,", len(cells), "practice cells")
print("problems:", len(bad))
for b in bad:
    print(" -", b)
sys.exit(1 if bad else 0)
