"""Checks the lesson without a browser: slides and deck.json, the README's 구성 table against the deck's parts, the README's code
against the start and end code (s137, s189) and step 8's (out/polish.json), and the quiz pages.
Usage: python3 tools/verify.py [experiment.json]"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
ROOT = os.path.dirname(CH)
FRAG = sys.argv[1] if len(sys.argv) > 1 else None
STEPS = os.path.join(ROOT, "131-fastapi-first", "tools", "shop-api-steps")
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

# README code: every line of a python or dotenv block is a line of s189 or s137 (the steps in between are cut from the two),
# and the whole files it prints are the s189 files.
src = {d: {f: open(os.path.join(STEPS, d, f)).read() for f in os.listdir(os.path.join(STEPS, d)) if f.endswith((".py", ".example"))} for d in ("s137", "s189")}
known = {l for files in src.values() for t in files.values() for l in t.split("\n")} | {"from db import PRODUCT_COLS, ORDER_COLS, get_conn", "from models import Product, ProductIn, Order, OrderIn"}
POL = json.load(open(os.path.join(HERE, "out", "polish.json")))["code"]["errors"]     # step 8 adds these to s189
known |= {l for t in POL.values() for l in t.split("\n")}
known |= {src["s189"][".env.example"].split("\n")[0].replace("여기에_비밀번호", "cafe1234")}
lab = readme.split("## 실습")[1].split("## 명령어 요약")[0]
blocks = re.findall(r"```(?:python|dotenv)\n(.*?)```", lab, re.S)
for b in blocks:
    bad += [f"README code line is in neither s137 nor s189: {l}" for l in b.split("\n") if l not in known]
for f in ("settings.py", ".env.example"):
    if src["s189"][f].rstrip("\n") + "\n" not in blocks:
        bad.append(f"README does not print the whole {f}")
ends = "\n".join(src["s189"].values())
for old, new in re.findall(r"^\| `(@app[^`]*)` \| `(@router[^`]*)` \|$", lab, re.M):
    if old + "\n" not in src["s137"]["main.py"] or new + "\n" not in ends:
        bad.append(f"README table row does not match the code: {old} / {new}")
print(len(blocks), "README code blocks,", readme.count("\n"), "README lines")

# quiz pages lie inside their parts
rng = {d: (a, b) for d, a, b in ranges}
for part in json.load(open(os.path.join(CH, "quiz.json")))["parts"]:
    a, b = rng.get(part["part"], (0, 0))
    bad += [f"quiz {q['id']}: page {q['page']} is outside {part['part']} {a}~{b}" for q in part["questions"] if not a <= q["page"] <= b]

# the prediction question (kept outside the lesson until it is merged)
if FRAG:
    e = json.load(open(FRAG))
    ref = json.load(open(os.path.join(ROOT, "site", "content", "experiments.json")))["136-fastapi-postgres"]
    e = e.get(os.path.basename(CH), e)
    if set(e) != set(ref):
        bad.append(f"experiment keys {sorted(e)} != {sorted(ref)}")
    if not 1 <= e["page"] <= len(order) or len(e["frames"]) < 2 or e["answer"] == e["wrong"]:
        bad.append("experiment: page, frames or answer")
    bad += [f"frame {f[0]}: wrong length" for f in e["frames"] if len(f) != 3 or len(f[1]) != len(e["labels"])]
    print("experiment page", e["page"], "=", order[e["page"] - 1])

print(len(order), "slides,", len(deck["sections"]), "sections:", ", ".join(f"{d} {a}~{b}" for d, a, b in ranges))
print("problems:", len(bad))
for b in bad:
    print(" -", b)
sys.exit(1 if bad else 0)
