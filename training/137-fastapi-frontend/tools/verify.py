"""Checks that slides/deck.json, the slide files and README.md's 구성 table agree, and that the front-end files the
README and the slides show are the files in tools/front/end. Usage (chapter folder): python3 tools/verify.py"""
import json, os, re, sys

CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
deck = json.load(open(os.path.join(CH, "slides", "deck.json")))
order, sections = deck["order"], deck["sections"]
problems = []
for sid in order:
    f = os.path.join(CH, "slides", sid + ".html")
    if not os.path.exists(f):
        problems.append(f"missing slide file {sid}.html")
    elif "<aside>" not in open(f).read():
        problems.append(f"{sid}.html has no speaker notes")
extra = sorted(f[:-5] for f in os.listdir(os.path.join(CH, "slides")) if f.endswith(".html") and f[:-5] not in order)
if extra:
    problems.append(f"slide files not in order: {extra}")

# section ranges from deck.json: a section runs from its start to the slide before the next section's start
starts = sorted((order.index(v["start"]) + 1, v["description"]) for v in sections.values())
ranges = []
for k, (s, d) in enumerate(starts):
    e = starts[k + 1][0] - 1 if k + 1 < len(starts) else len(order)
    ranges.append((d, s, e))

readme = open(os.path.join(CH, "README.md")).read()
table = readme.split("## 구성", 1)[1].split("## 핵심 개념", 1)[0]
rows = [r for r in table.splitlines() if r.startswith("| ") and not r.startswith("| 파트") and not r.startswith("| ---")]
got = []
for r in rows:
    part, pages = [c.strip() for c in r.strip("|").split("|")][:2]
    name = part.split("·", 1)[-1].strip()
    a, _, b = pages.partition("~")
    got.append((name, int(a), int(b or a)))
if [(d, s, e) for d, s, e in ranges] != got:
    problems.append("README 구성 does not match deck.json:\n  deck  " + str(ranges) + "\n  readme " + str(got))
if got and (got[0][1] != 1 or got[-1][2] != len(order)):
    problems.append("README 구성 does not run from the cover to the last slide")

for key in ("<!-- curriculum:top -->\n<!-- /curriculum:top -->", "<!-- curriculum:nav -->\n<!-- /curriculum:nav -->"):
    if key not in readme:
        problems.append("README lacks the empty block " + key.split("\n")[0])

# the files gen.py drew from (out/res.json) are the end files
res = json.load(open(os.path.join(CH, "tools", "out", "res.json")))
for rel, text in res["files"].items():
    f = os.path.join(CH, "tools", "front", "end", rel)
    if open(f).read() != text:
        problems.append(f"tools/front/end/{rel} differs from the file demo.py ran")
for k, v in res["checks"].items():
    if not v.rstrip().endswith("exit=0"):
        problems.append(f"check {k} failed: {v[-200:]}")

print(f"{len(order)} slides, {len(ranges)} sections:", ", ".join(f"{d} {s}~{e}" for d, s, e in ranges))
print("\n".join(problems) if problems else "OK: deck.json, slide files, README 구성, front-end files and type checks agree")
sys.exit(1 if problems else 0)
