"""Checks and the replay cells shared by FastAPI 20강 on. No browser is needed.

tools/practice.py of a lesson:   from lessoncheck import *; practice(__file__, [cell("scan", "explain", "제목", [step("scan", 0, "설명")]), …])
tools/verify.py of a lesson:     from lessoncheck import *; verify(__file__, end="s214", files=("load.py", …), ports=(8064, 55414))
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STEPS = os.path.join(ROOT, "131-fastapi-first", "tools", "cafe-api-steps")
ANSI = re.compile(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]")


def _read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def step(scene, i=0, note=None, cwd="~/cafe-api", cut=None):
    """Step i of a scene in res.json. SQL typed in psql gets psql's prompt. cut keeps only the first lines (say so in the note)."""
    return (scene, i, note, cwd, cut)


def cell(cid, slide, title, steps):
    return {"id": cid, "slide": slide, "title": title, "steps": steps}


def parts_of(ch):
    deck = json.loads(_read(ch, "slides", "deck.json"))
    page = {s: i + 1 for i, s in enumerate(deck["order"])}
    starts = sorted((page[v["start"]], v["description"]) for v in deck["sections"].values())
    return deck, page, [(d, p, (starts[i + 1][0] - 1 if i + 1 < len(starts) else len(page))) for i, (p, d) in enumerate(starts)]


def practice(here, cells):
    here = os.path.dirname(os.path.abspath(here))
    ch = os.path.dirname(here)
    sc = json.loads(_read(here, "out", "res.json"))["scenes"]
    _, page, ranges = parts_of(ch)
    out = []
    for c in cells:
        n = page[c["slide"]]
        steps = []
        for scene, i, note, cwd, cut in c["steps"]:
            r = sc[scene][i]
            lines = [l.split("\r")[-1].rstrip() for l in ANSI.sub("", r["out"]).split("\n")]
            if cut and len(lines) > cut:
                lines = lines[:cut] + ["…"]
            d = {"cmd": r["cmd"], "out": lines, "cwd": cwd}
            if r.get("psql"):
                d["ps"] = "shop_demo=#"
                d["cmd"] += "" if d["cmd"].startswith("\\") or d["cmd"].endswith(";") else ";"
                del d["cwd"]
            if note:
                d["note"] = note
            steps.append(d)
        out.append({"id": c["id"], "page": n, "part": next(d for d, a, z in ranges if a <= n <= z), "title": c["title"], "steps": steps})
    name = os.path.basename(ch)
    with open(os.path.join(ch, "practice.json"), "w", encoding="utf-8") as f:
        json.dump({"v": 1, "kind": "replay", "source": f"{name}/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 실제로 돌린 결과예요.", "cells": out}, f, ensure_ascii=False, indent=1)
    print(len(out), "cells")


def verify(here, end, files=(), ports=(), whole=(), extra_code=()):
    """Every slide exists, README's 구성 matches the deck, README's code is the lesson's own code, handed-out files equal the end code,
    quiz and practice pages lie in their part, and nothing made on this machine is left in the results. With a project folder as
    argument (a student's ~/cafe-api after the README) it also compares that project with the end code."""
    here = os.path.dirname(os.path.abspath(here))
    ch = os.path.dirname(here)
    endp = os.path.join(STEPS, end)
    bad = []
    deck, page, ranges = parts_of(ch)
    for s in deck["order"]:
        f = os.path.join(ch, "slides", s + ".html")
        if not os.path.exists(f):
            bad.append("no slide " + s)
        elif "<aside>" not in _read(f):
            bad.append(s + ": no notes")
        elif m := re.search(r"\{[^{}<>]*:[.,\d]*f?\}|\{\w+\[.*?\]\}", _read(f).split("<aside>")[1]):
            bad.append(f"{s}: a value was not filled in: {m[0]}")
    bad += ["slide not in order: " + f for f in os.listdir(os.path.join(ch, "slides")) if f.endswith(".html") and f[:-5] not in deck["order"]]
    if len(deck["order"]) > 40:
        bad.append(f"{len(deck['order'])} slides, more than 40")
    readme = _read(ch, "README.md")
    got = []
    for r in readme.split("## 구성")[1].split("\n## ")[0].split("\n"):
        if r.startswith("| ") and not r.startswith(("| 파트", "| ---")):
            c = [x.strip() for x in r.strip("|").split("|")]
            a, z = (int(x) for x in c[1].split("~"))
            got.append((re.sub(r"^\d+ · ", "", c[0]), a, z))
    if got != ranges:
        bad.append(f"README 구성\n    {got}\n    deck {ranges}")
    res = json.loads(_read(here, "out", "res.json"))
    known = {l for f in os.listdir(endp) if f.endswith((".py", ".sql", ".html", ".yml", ".toml")) for l in _read(endp, f).split("\n")}
    texts = [v for v in res["code"].values() if isinstance(v, str)]
    known |= {l for t in texts for l in t.split("\n")} | set(extra_code)
    lab = readme.split("## 실습")[1].split("## 명령어 요약")[0]
    for lang, body in re.findall(r"```(python|sql|yaml|html|toml|dockerfile)\n(.*?)```", lab, re.S):
        for l in body.rstrip("\n").split("\n"):
            if l not in known and l.strip() and not (lang == "sql" and any(l.rstrip(";") in t["cmd"] for s in res["scenes"].values() for t in s)):
                bad.append(f"README {lang} line is not in the lesson's code: {l}")
    for k, v in res["code"].items():
        if k.startswith(end + "/") and v != _read(endp, k.split("/", 1)[1]):
            bad.append(f"res.json was made with another {k}: run demo.py again")
    for f in files:
        mine = _read(ch, f)
        ref = _read(endp, f) if os.path.exists(os.path.join(endp, f)) else res["code"].get(f)
        if ref is None or mine != ref:
            bad.append(f"{f} differs from {end} or from the file demo.py ran")
    if len(sys.argv) > 1:
        for f in sorted(os.listdir(endp)):
            if f in ("uv.lock", ".env.example", "pyproject.toml") or f.startswith("__") or os.path.isdir(os.path.join(endp, f)):
                continue
            mine = os.path.join(os.path.expanduser(sys.argv[1]), f)
            if not os.path.exists(mine) or _read(mine).rstrip() != _read(endp, f).rstrip():
                bad.append(f"{f} in {sys.argv[1]} differs from {end}")
    part = lambda n: next(d for d, a, z in ranges if a <= n <= z)
    qs = json.loads(_read(ch, "quiz.json"))["parts"]
    ids = [q["id"] for p in qs for q in p["questions"]]
    if len(ids) != len(set(ids)):
        bad.append("two questions with one id")
    for p in qs:
        for q in p["questions"]:
            if part(q["page"]) != p["part"]:
                bad.append(f"quiz {q['id']}: page {q['page']} is not in {p['part']}")
            if len(q["notes"]) != len(q["choices"]) or q["notes"][q["answer"]] or not all(n for i, n in enumerate(q["notes"]) if i != q["answer"]):
                bad.append(f"quiz {q['id']}: notes")
    for c in json.loads(_read(ch, "practice.json"))["cells"]:
        if part(c["page"]) != c["part"]:
            bad.append(f"practice {c['id']}: page")
    if readme.count("\n") >= 400:
        bad.append(f"README has {readme.count(chr(10))} lines")
    home = re.escape(os.path.basename(os.path.expanduser("~")))
    made = [os.path.join(ch, "slides", f) for f in os.listdir(os.path.join(ch, "slides"))] + [os.path.join(here, "out", "res.json")] + [os.path.join(ch, f) for f in ("quiz.json", "practice.json", "README.md")]
    for f in made:
        t = re.sub(r"base64,[A-Za-z0-9+/=]+", "", _read(f))
        for m in set(re.findall(rf"/private/\S{{0,40}}|scratchpad|cafelab-|/Users/(?!haneul)\w+|/tmp/(?!pytest)\w+|/home/\w+|\b{home}@", t)):
            bad.append(f"{os.path.basename(f)}: local path or name {m}")
        if not f.endswith("README.md"):
            for n in ports:
                if re.search(rf"(?<![\d.]){n}\b", t):
                    bad.append(f"{os.path.basename(f)}: real port {n}")
        for w in ("—", "–"):
            if w in t and not f.endswith("res.json"):
                bad.append(f"{os.path.basename(f)}: {w}")
    print(len(deck["order"]), "slides:", ", ".join(f"{d} {a}~{z}" for d, a, z in ranges))
    print("problems:", len(bad))
    for x in bad:
        print(" -", x)
    sys.exit(1 if bad else 0)
