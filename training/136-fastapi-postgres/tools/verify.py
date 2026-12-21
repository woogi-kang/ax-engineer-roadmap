"""Checks the lesson without a browser: every slide in deck.json exists, the README's 구성 table matches the deck's parts,
the README's main.py blocks are the s136 code line for line, cafe.sql is the s136 file, and the shared-list fragments
(curriculum.json, experiments.json) have the keys and shapes the site expects.
Usage: python3 tools/verify.py [path to the fragments folder]"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
ROOT = os.path.dirname(CH)
FRAG = sys.argv[1] if len(sys.argv) > 1 else None
REPO = os.environ.get("CAFE_REPO", "/home/claude/w/cafe-api")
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

# README code equals s136
s136 = subprocess.run(["git", "-C", REPO, "show", "s136:main.py"], capture_output=True, text=True).stdout
blocks = re.findall(r"```python\n(.*?)```", readme.split("## 실습")[1].split("### 4.")[0], re.S)
for b in blocks:
    if b not in s136:
        bad.append("README main.py block is not a slice of s136:main.py:\n" + b[:200])
sql = subprocess.run(["git", "-C", REPO, "show", "s136:cafe.sql"], capture_output=True, text=True).stdout
if open(os.path.join(CH, "cafe.sql")).read() != sql:
    bad.append("cafe.sql differs from s136:cafe.sql")

# fragments
if FRAG:
    cur = json.load(open(os.path.join(ROOT, "curriculum.json")))
    ref = next(c for c in cur["chapters"] if c["dir"] == "130-http-rest")
    mine = json.load(open(os.path.join(FRAG, "curriculum.json")))
    if set(mine) != set(ref):
        bad.append(f"curriculum keys {sorted(mine)} != {sorted(ref)}")
    if mine["track"] not in {c["track"] for c in cur["chapters"]}:
        bad.append("track is not an existing value")
    if mine["slides"] != "fastapi-postgres-slides.html" or mine["dir"] != os.path.basename(CH):
        bad.append("dir or slides name is wrong")
    ex = json.load(open(os.path.join(ROOT, "site", "content", "experiments.json")))
    ref = ex["130-http-rest"]
    e = json.load(open(os.path.join(FRAG, "experiments.json")))[os.path.basename(CH)]
    if set(e) != set(ref):
        bad.append(f"experiment keys {sorted(e)} != {sorted(ref)}")
    if not (isinstance(e["page"], int) and 1 <= e["page"] <= len(order)):
        bad.append("experiment page out of range")
    if len(e["frames"]) < 2:
        bad.append("experiment needs two frames or more")
    for f in e["frames"]:
        if len(f) != 3 or len(f[1]) != len(e["labels"]):
            bad.append(f"frame {f[0]}: {len(f[1])} values for {len(e['labels'])} labels")
    if e["answer"] == e["wrong"]:
        bad.append("answer equals wrong")
    print("experiment page", e["page"], "=", order[e["page"] - 1])

print(len(order), "slides,", len(deck["sections"]), "sections:", ", ".join(f"{d} {a}~{b}" for d, a, b in ranges))
print("problems:", len(bad))
for b in bad:
    print(" -", b)
sys.exit(1 if bad else 0)
