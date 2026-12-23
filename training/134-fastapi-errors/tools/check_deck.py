"""Checks this chapter without a browser: every slide in deck.json exists and has notes, part starts match sections,
and the README's 구성 table covers page 1 to the last page with the ranges of deck.json's sections.
Usage: python3 tools/check_deck.py"""
import json, os, re, sys

CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
deck = json.load(open(os.path.join(CH, "slides", "deck.json")))
order = deck["order"]
errs = []
for sid in order:
    f = os.path.join(CH, "slides", sid + ".html")
    if not os.path.exists(f):
        errs.append("missing slide " + sid)
    elif "<aside>" not in open(f).read():
        errs.append("no notes " + sid)
page = {sid: i + 1 for i, sid in enumerate(order)}
starts = sorted(page[s["start"]] for s in deck["sections"].values())
md = open(os.path.join(CH, "README.md")).read()
table = md.split("## 구성", 1)[1].split("\n## ", 1)[0]
rngs = []
for row in table.strip().split("\n")[2:]:
    cell = [c.strip() for c in row.strip("|").split("|")][1]
    a, b = (cell.split("~") + [cell])[:2]
    rngs.append((int(a), int(b)))
if rngs[0][0] != 1 or rngs[-1][1] != len(order):
    errs.append(f"README ranges {rngs[0][0]}..{rngs[-1][1]} != 1..{len(order)}")
for (a, b), (c, d) in zip(rngs, rngs[1:]):
    if c != b + 1:
        errs.append(f"gap or overlap {a}~{b} then {c}~{d}")
if [a for a, _ in rngs] != starts:
    errs.append(f"README part starts {[a for a, _ in rngs]} != deck sections {starts}")
if "k" "ant" in (md + "".join(open(os.path.join(CH, "slides", s + ".html")).read() for s in order)).lower():
    errs.append("old course name found")
print(f"{len(order)} slides, {len(deck['sections'])} sections, README parts {rngs}")
print("\n".join(errs) if errs else "all good")
sys.exit(1 if errs else 0)
