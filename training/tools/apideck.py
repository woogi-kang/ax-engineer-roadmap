"""Slide helpers for FastAPI 20강 on: llmdeck.py with the backend courses' colors, and readers for the results shoplab.py saved.

    from apideck import *
    use(__file__)                     # reads tools/out/res.json next to gen.py: SC (scenes), FACTS, CODE, V (versions)
    d = Deck(sys.argv[1], "느린 조회 찾아 고치기", subject="FastAPI", n=20, created="2026-12-30T06:00:00Z")
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import llmdeck
from llmdeck import *  # noqa: F401,F403
from llmdeck import _sp

llmdeck.RC = RC = SLATE          # backend chapters' eyebrow color
CLI, SRV, DB, RDC, CONN = BL, GR, "#8C5A2B", PUR, "#56657A"   # customer, our server, PostgreSQL, Redis, a connection
llmdeck.LT.update({DB: "#E0A872", CONN: "#AFC0D6"})
llmdeck.LANG["html"] = ("HTML", "#E37933", llmdeck.plain_line)
llmdeck.LANG["docker"] = ("DOCKER", "#1D63ED", llmdeck.plain_line)
llmdeck.LANG["nginx"] = ("NGINX", "#009639", llmdeck.plain_line)


def _yml(line):
    m = re.match(r"^(\s*(?:- )?)([\w.${}/-]+)(:)(\s.*|)$", line)
    if line.lstrip().startswith("#"):
        return _sp("com", line)
    if not m:
        return _sp("text", line) if line else "&#160;"
    return _sp("punc", m[1]) + _sp("kw", m[2]) + _sp("punc", m[3]) + (_sp("str", m[4]) if m[4] else "")


llmdeck.LANG["yml"] = ("YML", "#CB171E", _yml)


def _js(line):
    o, at = "", 0
    for m in re.finditer(r"(//.*$)|(\"[^\"]*\"|`[^`]*`)|\b(const|let|async|await|function|while|if|else|return|new|try|catch|throw|for|of|null|true|false)\b|(\b\d+\b)|(\w+)(?=\()", line):
        o += _sp("text", line[at:m.start()]) if m.start() > at else ""
        o += _sp(("com", "str", "kw", "num", "fn")[m.lastindex - 1], m[0])
        at = m.end()
    return (o + (_sp("text", line[at:]) if at < len(line) else "")) or "&#160;"


llmdeck.LANG["js"] = ("JS", "#D4B830", _js)
SC, FACTS, CODE, V = {}, {}, {}, {}
_ANSI = re.compile(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]")


def use(gen):
    with open(os.path.join(os.path.dirname(os.path.abspath(gen)), "out", "res.json"), encoding="utf-8") as f:
        r = json.load(f)
    SC.update(r["scenes"]); FACTS.update(r["facts"]); CODE.update(r["code"]); V.update(r["versions"])


def clean(t):
    """What a terminal shows: colors and links removed, progress lines collapsed to their last state."""
    return "\n".join(l.rstrip("\r").split("\r")[-1].rstrip() for l in _ANSI.sub("", t).replace("\r\n", "\n").split("\n")).rstrip("\n")


def out(scene, i=0):
    return clean(SC[scene][i]["out"])


def nums(scene, i=0, unit="초"):
    return [float(x) for x in re.findall(r"([\d.]+)" + unit, out(scene, i))]


PSQL = "shop_demo=# "


def cmd_row(scene, i=0, cmd=None):
    r = SC[scene][i]
    c = cmd or r["cmd"]
    if r.get("psql"):
        return [("cmd2", PSQL + c + ("" if c.startswith("\\") or c.endswith(";") else ";"))]
    return [("cmd", l) for l in c.split("\n")]


def rows(scene, i=0, kind="out", heads=False, keep=None, only=None, cmd=None):
    """[command] + output rows. curl -i answers get their status colored; its headers are dropped unless heads (or named in keep).
    only: just the output lines that hold one of these words (say so in the notes)."""
    o = []
    in_head = False
    for l in out(scene, i).split("\n"):
        if re.match(r"HTTP/[\d.]+ \d", l):
            in_head = True
            o.append(("err" if re.match(r"HTTP/[\d.]+ [45]", l) else "ok", l))
        elif in_head and re.match(r"[A-Za-z-]+: ", l):
            if heads or (keep and l.split(":")[0].lower() in keep):
                o.append(("hdr", l))
        elif in_head and not l.strip():
            in_head = False
        elif l.startswith("ERROR:"):
            o.append(("err", l))
        elif only is None or any(w in l for w in only):
            if l.strip() or not o or o[-1][1].strip():
                o.append((kind, l))
    return cmd_row(scene, i, cmd) + [r for r in o if r[1].strip() or r[0] != kind]


def plan(scene, i=0, cost=False, cmd=None):
    """An EXPLAIN answer without the QUERY PLAN head. Unless cost, the cost guesses, Buffers, Planning and Heap Blocks lines are cut
    (the notes say so)."""
    o, skip = [], False
    for l in out(scene, i).split("\n"):
        if "QUERY PLAN" in l or re.match(r"^-+$", l) or re.match(r"^\(\d+ rows?\)$", l):
            continue
        if not cost:
            if re.match(r"^\s*Planning:", l):
                skip = True
                continue
            if re.match(r"^\s*(Buffers|Planning Time|Index Searches|Heap Blocks|Recheck Cond|Workers|Worker \d|Sort Method)", l):
                continue
            l = re.sub(r"  \(cost=[^)]*\)", "", l)
            l = re.sub(r"\.00(?= loops)", "", l)
        o.append(("out", l[1:] if l.startswith(" ") else l))
    return cmd_row(scene, i, cmd) + o


def ms(scene, i=0):
    return float(re.search(r"Execution Time: ([\d.]+) ms", out(scene, i))[1])


def _edge(what, x, w):
    if x + w > RIGHT + 1:
        llmdeck.warn("edge", f"'{re.sub('<[^>]+>', '', what)[:30]}' ends at {x + w:.0f}, right of {RIGHT}")


def T(x, y, w, rs, fs=24, title="터미널", attrs="", min_fs=17, **k):
    """A terminal whose font shrinks to min_fs before long lines wrap."""
    _edge(title, x, w)
    return Term(x, y, w, rs, fit_fs(rs, w, fs, min_fs), title, attrs, **k)


def part_of(code, start, end=None, nth=0):
    """The lines of code from the one that starts with start to the one before end (or to the end of that block)."""
    ls = code.rstrip("\n").split("\n")
    a = [k for k, l in enumerate(ls) if l.startswith(start)][nth]
    if end is not None:
        z = next((k for k, l in enumerate(ls) if k > a and l.startswith(end)), len(ls))
    else:
        z = a + 1
        while z < len(ls) and (ls[z].startswith((" ", ")")) or not ls[z].strip() or ls[z - 1].startswith("@")):
            z += 1
    return "\n".join(ls[a:z]).rstrip("\n")


def C(x, y, w, code, title, fs=26, min_fs=17, lang=None, **k):
    """A code card whose font shrinks until its longest line fits."""
    lang = lang or {"py": "py", "sql": "sql", "yml": "yml", "yaml": "yml", "html": "html", "toml": "toml", "json": "json"}.get(title.split(".")[-1].split(" ")[0], "txt")
    while fs > min_fs and max(tw(l, fs) for l in code.split("\n")) > w - 60:
        fs -= 1
    k.setdefault("path", "shop-api")
    _edge(title, x, w)
    return Code(x, y, w, code, title, lang, fs, **k)


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


def note_box(x, y, w, text, color, order=None, size=28):
    """A plain line of text with a colored bar on its left. HTML allowed."""
    _edge(text, x, w)
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def big(x, y, w, num, unit, text, color, order=None, size=88):
    """One measured number, large, with a line under it."""
    n = p(f"font-size:{size}px;font-weight:900;line-height:1.1;color:{color};white-space:nowrap", f'{num}<span style="font-size:{size * 0.45:.0f}px">{unit}</span>')
    return f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;display:flex;flex-direction:column;gap:6px">{n}' + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", text) + '</div>'


def card(x, y, w, h, color, title, text, order=None, tsize=34, size=27):
    """A white card with a colored top edge."""
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;height:{h}px;box-sizing:border-box;border-top:8px solid {color};background:#FFFFFF;border-radius:0 0 16px 16px;padding:24px 32px;display:flex;flex-direction:column;gap:12px">'
            + p(f"font-size:{tsize}px;font-weight:900;color:{color};word-break:keep-all;line-height:1.35", title) + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def cyl(x, y, w, h, title, color, sub=None, attrs="", fill="#FFFFFF", fs=30):
    """A database drum."""
    ry = 22
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<svg viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;overflow:visible">'
            f'<path d="M4,{ry} L4,{h - ry} A{w / 2 - 4},{ry} 0 0 0 {w - 4},{h - ry} L{w - 4},{ry}" fill="{fill}" stroke="{color}" stroke-width="4"/>'
            f'<ellipse cx="{w / 2}" cy="{ry}" rx="{w / 2 - 4}" ry="{ry}" fill="{fill}" stroke="{color}" stroke-width="4"/></svg>'
            f'<div style="position:absolute;left:0;top:{ry * 2}px;width:{w}px;height:{h - ry * 3}px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
            + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title)
            + (p(f"font-family:{SANS};font-size:22px;color:{SUB};white-space:nowrap;text-align:center;line-height:1.4", sub) if sub else "") + '</div></div>')


def block(x, y, w, h, text, color, order=None, fs=24, attrs="", fg="#FFFFFF", r=10, sub=None):
    """A filled block with a short text (a request, a row, a stretch of time)."""
    s = p(f"font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap;line-height:1.3", text)
    if sub:
        s += p(f"font-size:{max(18, fs - 6)}px;color:{fg};white-space:nowrap;line-height:1.3", sub)
    return (f'<div{(rise(order) if order else "") + attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border-radius:{r}px;background:{color};'
            f'display:flex;flex-direction:column;align-items:center;justify-content:center">{s}</div>')


def say(x, y, t, color=INK, size=28, w=None, order=None, weight=700, align="left", mono=False):
    ws = f"width:{w}px;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}text-align:{align};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:{weight};line-height:1.45;color:{color}", t, fade(order) if order else "")


def pic(name, x, y, w, order=None, r=12, frame=LINE):
    """A picture demo.py saved in facts.pics (width, height, base64 JPEG), w wide."""
    iw, ih, data = FACTS["pics"][name]
    return f'<img{rise(order) if order else ""} src="data:image/jpeg;base64,{data}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w}px;height:{w * ih / iw:.0f}px;border-radius:{r}px;border:3px solid {frame};box-sizing:border-box">'


def lane(x, y, w, t, color, sub=None):
    """The head of a column in a sequence drawing."""
    return (f'<div style="position:absolute;left:{x - w // 2}px;top:{y}px;width:{w}px;height:78px;box-sizing:border-box;border-radius:14px;background:{color};display:flex;flex-direction:column;align-items:center;justify-content:center">'
            + p("font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap", t) + (p("font-size:20px;color:#FFFFFF;white-space:nowrap", sub) if sub else "") + '</div>')


def vline(x, y1, y2, color=LINE):
    return f'<div style="position:absolute;left:{x - 2}px;top:{y1}px;width:4px;height:{y2 - y1}px;background:{color}"></div>'


def step_on(x1, x2, y, t, color, order, size=25, dash=False):
    """An arrow between two columns with its text on top."""
    mid = (x1 + x2) / 2
    return arrow(x1, y, x2, y, color, order, 5, 18, dash=dash) + p(f"position:absolute;left:{mid:.0f}px;top:{y - size * 1.75:.0f}px;transform:translateX(-50%);font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", t, fade(order))


def fix(y, t, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + t, rise(order))


def lspots(ed, spots, first=1):
    """Line spotlights on a Code or Term, one click each; the last click clears them. spots: (needle or line number, how many lines, color).
    Returns the elements and the order of the clearing click."""
    o = []
    for k, (n, c, col) in enumerate(spots):
        i = n if isinstance(n, int) else ed.find(n)
        o.append(ed.lsp(first + k, i, c, col))
    o.append(lspot_off(first + len(spots)))
    return o, first + len(spots)


def real_note(*names):
    """The sentence of the notes that says where the output came from."""
    pk = V["packages"]
    more = "".join(f", {n} {pk[n]}" for n in names if n in pk)
    return f" 출력은 uv 0.14.0, Python 3.15.3, FastAPI {pk['fastapi']}, PostgreSQL {V['server'].split()[0]}{more}로 Linux에서 실제로 돌린 결과예요. 경로는 /Users/haneul로 바꿔 적었어요."


TIMEN = " 시간은 여러 번 재서 가운데 값을 적었어요. 컴퓨터마다 달라요."
