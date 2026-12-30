"""Checks the lesson without a browser: every slide in deck.json exists, the README's 구성 table matches the deck's parts,
the README's code is lines of the files demo.py ran, start/ and tools/end differ only where the lesson changes them, quiz and practice
pages lie in their part, and nothing made on this machine (paths, home name) is left in the results. With a project folder as argument
(a student's ~/practice/cafe-layers after the README) it also compares that project with start/ plus tools/end.
Usage: python3 tools/verify.py [~/practice/cafe-layers]"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
START, END, STEPS = os.path.join(CH, "start"), os.path.join(HERE, "end"), os.path.join(HERE, "steps")
bad = []
text = lambda *p: open(os.path.join(*p), encoding="utf-8").read()

deck = json.loads(text(CH, "slides", "deck.json"))
order = deck["order"]
on_disk = {f[:-5] for f in os.listdir(os.path.join(CH, "slides")) if f.endswith(".html")}
bad += [f"no slide file {s}.html" for s in order if s not in on_disk] + [f"slide file not in order: {s}" for s in sorted(on_disk - set(order))]
for s in order:
    h = text(CH, "slides", s + ".html")
    if "<aside>" not in h or "</section>" not in h:
        bad.append(f"{s}: no notes or no closing section")
if text(CH, "fastapi-layers-slides.html").count("<section") < len(order):
    bad.append("fastapi-layers-slides.html has fewer slides than the deck: build it again")

# parts: deck sections -> page ranges
page = {s: i + 1 for i, s in enumerate(order)}
starts = sorted((page[v["start"]], v["description"]) for v in deck["sections"].values())
ranges = [(d, p, starts[i + 1][0] - 1 if i + 1 < len(starts) else len(order)) for i, (p, d) in enumerate(starts)]
readme = text(CH, "README.md")
tbl = readme.split("## 구성")[1].split("## 핵심 개념")[0]
got = []
for r in tbl.split("\n"):
    c = [x.strip() for x in r.strip("|").split("|")]
    if r.startswith("| ") and "~" in c[1]:
        a, b = (int(x) for x in c[1].split("~"))
        got.append((re.sub(r"^\d+ · ", "", c[0]), a, b))
if got != ranges:
    bad.append(f"README 구성 {got} != deck {ranges}")

# README code: whole files of a step, or lines of one
RES = json.loads(text(HERE, "out", "res.json"))
code = {k: v for k, v in RES["code"].items() if isinstance(v, str)}
for k, v in code.items():
    d, _, f = k.rpartition("/")
    src = {"start": START, "end": END}.get(d) or (os.path.join(HERE, d) if d.startswith("steps") else None)
    if src and text(src, f) != v:
        bad.append(f"res.json was made with another {k}: run demo.py again")
practice = readme.split("## 실습")[1].split("## 명령어 요약")[0]
whole = set()
for b in re.findall(r"```python\n(.*?)```", practice, re.S):
    names = [k for k, v in code.items() if v == b]
    whole |= set(names)
    if not names and not any(b in v for v in code.values()):
        bad.append("README python block is not in any file demo.py ran: " + b.strip().split("\n")[0])
for k in ("first_try.py", "steps/1-rules/order_rules.py", "end/order_store.py", "steps/3-service/order_service.py", "end/phone_order.py", "end/test_order_rules.py"):
    if k not in whole:
        bad.append(f"README has no whole {k}")
if text(CH, "test_layers.py") != text(END, "test_layers.py"):
    bad.append("the handed-out test_layers.py differs from tools/end")
if os.path.exists(os.path.join(START, ".env")):
    bad.append("start/ has an .env")

# a project made by following the README equals start/ with the files of tools/end on top
if len(sys.argv) > 1:
    proj = os.path.expanduser(sys.argv[1])
    want = {f: text(START, f) for f in os.listdir(START) if os.path.isfile(os.path.join(START, f)) and f != "uv.lock"}
    want |= {f: text(END, f) for f in os.listdir(END) if f.endswith(".py")}
    for f, v in sorted(want.items()):
        if not os.path.exists(os.path.join(proj, f)) or text(proj, f).rstrip() != v.rstrip():
            bad.append(f"{f} in {sys.argv[1]} differs")

# quiz and practice point at pages of the right part
part_of = lambda n: next(d for d, a, z in ranges if a <= n <= z)
for p_ in json.loads(text(CH, "quiz.json"))["parts"]:
    for q in p_["questions"]:
        if part_of(q["page"]) != p_["part"]:
            bad.append(f"quiz {q['id']}: page {q['page']} is not in {p_['part']}")
for c in json.loads(text(CH, "practice.json"))["cells"]:
    if part_of(c["page"]) != c["part"]:
        bad.append(f"practice {c['id']}: page {c['page']} is not in {c['part']}")
if readme.count("\n") >= 400:
    bad.append("README has 400 lines or more")

# no path or name of the machine that made the screens
made = [os.path.join(CH, "slides", s + ".html") for s in order] + [os.path.join(HERE, "out", "res.json")] + [os.path.join(CH, f) for f in ("README.md", "quiz.json", "practice.json")]
for f in made:
    t = re.sub(r"base64,[A-Za-z0-9+/=]+", "", text(f))
    for m in re.findall(r"/private/\S{0,40}|/tmp/\S{0,40}|/home/\S{0,40}|/root/\S{0,40}|/Users/(?!haneul)\w+", t):
        bad.append(f"{os.path.basename(f)}: local path {m}")

print(len(order), "slides,", len(ranges), "sections:", ", ".join(f"{d} {a}~{b}" for d, a, b in ranges))
print("problems:", len(bad))
for b in bad:
    print(" -", b)
sys.exit(1 if bad else 0)
