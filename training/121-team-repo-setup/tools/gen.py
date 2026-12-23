"""Generates every slide of the deck "팀 저장소 처음 설정하기" and slides/deck.json.

Story: kim makes the team repo cafe-app (우리 카페, Next.js). First the accident (no .gitignore: lee clones
and gets .env.local with the DB password) and the mess (everyone pushes to main). Then the right order:
public repo, .gitignore with !.env.example and certs/, .env.example, README, PR template, first push,
collaborators, main protection (PR and one approval), one merge button and auto delete, and lee checking
that a clone runs. Traps: a tracked .env.local, admins bypassing the rule. Ends with a trouble table and a
checklist.

Terminal output comes from tools/demo.sh (real git 2.43 against tools/mock_github.py, which stands in for
github.com; only its answer to a push into a protected main is written from GitHub's docs and a real push log).
GitHub settings pages are redrawn; their labels follow docs.github.com.

Layout rules (Stageshow, see tools/DESIGN.md): one focal object per slide, terms labelled on the picture with
a leader line, hairline rows instead of cards, terminals sized to their lines (checked by fitw below).
Highlights come from tools/highlight.py (tools/HIGHLIGHT.md). No typing effect and no wipe on text.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403
pen_box = box

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180"
KIM, LEE, PARK, GH = BL, GR, OR, PUR
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
WHY_C = "#1A7A96"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96
RIGHT = 1824
CW = 0.6
WARN = []
GEO = []


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


def madv(size):
    """Advance of one JetBrains Mono character on screen: Chromium snaps 0.6em to whole pixels (26px -> 16px)."""
    return round(size * 0.6)


def mx(n, size):
    """x offset of column n in a mono line, as Chromium draws it."""
    return n * madv(size)


def tw(s, size, mono=True):
    """Width estimate in px. JetBrains Mono is 0.6em, snapped to whole pixels on screen; Hangul falls back to
    Noto Sans KR at about 0.92em (also snapped). The larger of the two is used so the PDF fits too."""
    w = 0.0
    for c in s:
        o = ord(c)
        if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F:
            w += max(0.92, round(size * 0.92) / size) if mono else 0.92
        elif mono:
            w += max(0.6, madv(size) / size)
        elif c == " ":
            w += 0.25
        elif c.isupper() or c.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


CUR = [""]


def fitw(x, w, what):
    if x + w > RIGHT + 1:
        WARN.append(f"{CUR[0]}: {what} ends at {x + w:.0f} (> {RIGHT})")


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    if sid not in ORDER:
        ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade"):
    CUR[0] = sid
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color):
    fitw(L, tw(re.sub("<[^>]+>", "", title), 56, False), "title")
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("공개 레포", PUR), (".gitignore", RED), ("같이 쓸 파일", BL), ("GitHub 설정", GR), ("확인과 정리", OR)]


def progress(n):
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:24px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def caption(text, top=956, order=None, at_delay=0):
    fitw(L, min(1728, tw(re.sub("<[^>]+>", "", text), 32, False)), "caption")
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text,
             ' id="caption"' + bi("rise", order) + (DELAY(at_delay) if at_delay else ""))


def why(text, order=None):
    """The "왜 이렇게 쓰나요?" line, bottom left on the slide where a new idea first appears (CLAUDE.md 2-3)."""
    w = 26 + tw("왜 이렇게 쓰나요?", 24, False) + 18 + tw(text, 24, False) + 26
    if w > 1480:
        WARN.append(f"{CUR[0]}: why box {w:.0f}px > 1480")
    return (f'<div id="why"{bi("rise", order)} style="position:absolute;left:{L}px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF6FA;border:2px solid #A9D7E6">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{WHY_C};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", e(text)) + '</div>')


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
    if w:
        fitw(x, w, f"label {text[:20]}")
    else:
        fitw(x, max(tw(re.sub("<[^>]+>", "", t), size, mono) for t in text.split("<br>")), f"label {text[:20]}")
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


SV = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    d = (f'<svg{bi("fade", order)} {SV}><circle cx="{x2:.0f}" cy="{y2:.0f}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)} {SV}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"><path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    k = zlib.crc32(d.encode()) % 99999
    mk = (f'<defs><marker id="ah{k}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{k})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    return (f'<svg{bi("fade" if dashed else "draw", order)} {SV}>'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def solid(hexcolor, a, under=BG):
    """hexcolor at alpha a over the slide background, as one solid color."""
    c = [int(hexcolor[k:k + 2], 16) for k in (1, 3, 5)]
    u = [int(under[k:k + 2], 16) for k in (1, 3, 5)]
    return "#" + "".join(f"{round(x * a + y * (1 - a)):02X}" for x, y in zip(c, u))


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def rows(x, y, w, data, cols, row_h, order_of=None, at_of=None, kind="fade", dim=None):
    o = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o.append(hair(x, yy, w))
        for (cx, cw, st), cell in zip(cols, r):
            o.append(p(f"position:absolute;left:{x + cx}px;top:{yy}px;width:{cw}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell}</span>",
                       bi(kind, od) + (at_of(i) if at_of and od else "") + (DIM(dim) if dim and od else "")))
    o.append(hair(x, y + len(data) * row_h, w))
    return o


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP = 44, 24


def ty(top, i, size):
    return top + TP + TB + i * lh(size)


def tx(left, col, size, pad=32):
    return left + pad + mx(col, size)


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def ltext(l):
    if l[0] == "$":
        return f"{l[1]} $ {l[2]}"
    return l[1]


def tneed(lines, size):
    return 64 + max(tw(ltext(l).expandtabs(8), size) for l in lines)


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> {e(l[2])}')
    t = l[1].expandtabs(8)
    if kind == "x":   # a line tinted on its step: ("x", text, color, attrs)
        c = l[2]
        return p(st + f"color:{T_OUT};margin:0 -14px;padding:0 14px",
                 f'<span{l[3] if len(l) > 3 else ""} style="display:block;color:{c};font-weight:700;background:{tint(c, .16) if c.startswith("#") else c};margin:0 -14px;padding:0 14px">{e(t)}</span>')
    if kind == "s":   # struck out on its step: ("s", text, attrs)
        return p(st + f"color:{T_OUT}", f'<span{l[2]} style="color:{T_DIM};text-decoration:line-through;text-decoration-thickness:3px;text-decoration-color:{T_ERR}">{e(t)}</span>')
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    return p(st + f"color:{col}", e(t) if t else "&#160;")


def term(lines, left, top, w=None, size=28, tid="term", attrs="", title=None, h=None, shadow=None, extra=""):
    need = tneed(lines, size)
    w = w or round(need + 8)
    if need > w:
        WARN.append(f"{CUR[0]}: terminal {tid} needs {need:.0f}px, has {w}")
    fitw(left, w, f"terminal {tid}")
    hh = h or theight(len(lines), size)
    if top + hh > 1040:
        WARN.append(f"{CUR[0]}: terminal {tid} bottom {top + hh}")
    GEO.append(f"{CUR[0]}: term {tid} x{left}-{left + w} y{top}-{top + hh} size{size} n{len(lines)}")
    sh = f"box-shadow:{shadow};" if shadow else ""
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px 32px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM}", e(title)) if title else "") + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o), w, hh


def tcol(l, sub):
    """Column of `sub` inside line l (ASCII before it), for pen marks."""
    t = ltext(l).expandtabs(8)
    i = t.index(sub)
    return i, i + len(sub)


# ---------- light code box (a file in the editor) ----------
def filebox(lines, left, top, w, size=26, fid="file", title=None, attrs="", colors=None, h=None, pad=20):
    """lines: list of html strings (already escaped). Returns html, line top(i), height.
    The box is border-box with a 2px border, so the height counts both borders."""
    lhh = round(size * 1.5)
    hh = h or 2 + 52 + pad + len(lines) * lhh + pad + 2
    fitw(left, w, f"file {fid}")
    o = [f'<div id="{fid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{CARD};border:2px solid {LINE};border-radius:16px;box-shadow:{SH_HERO};overflow:hidden">',
         f'<div style="height:52px;background:#ECEAE3;display:flex;align-items:center;padding:0 24px">' + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{SUB};white-space:nowrap", e(title or "")) + '</div>',
         f'<div style="padding:{pad}px 28px">']
    for ln in lines:
        o.append(p(f"height:{lhh}px;font-family:{MONO};font-size:{size}px;line-height:{lhh}px;white-space:pre;color:{INK}", ln or "&#160;"))
    o.append('</div></div>')
    return "".join(o), (lambda i: top + 2 + 52 + pad + i * lhh), hh, lhh


def gi_line(t, size=None):
    """A .gitignore / .env line: comments gray, rules bold."""
    if t.startswith("#"):
        return f'<span style="color:{GRAY}">{e(t)}</span>'
    if t.startswith("!"):
        return f'<span style="font-weight:700;color:{GR}">{e(t)}</span>'
    return f'<span style="font-weight:700">{e(t)}</span>'


# ---------- redrawn GitHub pages ----------
def browser(x, y, w, h, url, bid="gh", attrs=""):
    """Returns the opening html of a browser window; content area starts at (x, y + 52). Close with '</div></div>'."""
    fitw(x, w, f"browser {bid}")
    return (f'<div id="{bid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;overflow:hidden;box-shadow:{SH_HERO}">'
            '<div style="height:52px;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
            + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
            + p(f"margin-left:14px;font-family:{SANS};font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", e(url))
            + f'</div><div style="position:relative;width:{w}px;height:{h - 52}px">')


def at(x, y, inner, eid=None, attrs="", extra=""):
    i = f' id="{eid}"' if eid else ""
    return f'<div{i}{attrs} style="position:absolute;left:{x}px;top:{y}px;{extra}">{inner}</div>'


def gtext(t, size=24, color=INK, weight=400, mono=False):
    fam = f"font-family:{MONO};" if mono else ""
    return p(f"{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};white-space:nowrap", t)


def tick(size, color="#FFFFFF"):
    """A check mark drawn as a line, centred in a size x size box (the text glyph sits low and spills its box)."""
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" style="display:block">'
            f'<path d="M5.5 12.5 L10 17 L18.5 7.5" fill="none" stroke="{color}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def checkbox(on, size=28):
    if on:
        return f'<div style="width:{size}px;height:{size}px;flex:none;border-radius:6px;background:{BL}">{tick(size)}</div>'
    return f'<div style="width:{size}px;height:{size}px;flex:none;box-sizing:border-box;border-radius:6px;border:2px solid #A7ADB8;background:#FFFFFF"></div>'


def cbrow(x, y, on, label, sub=None, eid=None, size=26, attrs=""):
    inner = (f'<div style="display:flex;flex-direction:row;gap:16px;align-items:flex-start">{checkbox(on)}<div>'
             + gtext(e(label), size, INK, 700) + (gtext(e(sub), 20, GRAY) if sub else "") + '</div></div>')
    return at(x, y, inner, eid, attrs)


def radio(on):
    dot = f'<div style="width:14px;height:14px;border-radius:7px;background:{BL};margin:5px"></div>' if on else ""
    return f'<div style="width:28px;height:28px;flex:none;box-sizing:border-box;border-radius:14px;border:2px solid {BL if on else "#A7ADB8"};background:#FFFFFF">{dot}</div>'


def gh_button(text, bid=None, color=GR, size=22, attrs=""):
    i = f' id="{bid}"' if bid else ""
    return p(f"display:inline-block;font-size:{size}px;font-weight:700;color:#FFFFFF;background:{color};border-radius:10px;padding:8px 24px;white-space:nowrap", e(text), i + attrs)


def field(text, w, mono=True, size=22):
    return (f'<div style="width:{w}px;height:50px;box-sizing:border-box;border:2px solid #C9CED8;border-radius:8px;background:#F6F8FA;padding:0 14px;display:flex;align-items:center">'
            + gtext(e(text), size, INK, 700, mono) + '</div>')


def sidebar(items, sel, x0=0, y0=0, w=282):
    o = [f'<div style="position:absolute;left:{x0}px;top:{y0}px;width:{w}px;height:100%;border-right:2px solid #E4E1D9;padding:24px 0">']
    for t in items:
        if t.startswith("§"):
            o.append(p(f"padding:14px 24px 6px;font-size:18px;font-weight:700;color:{GRAY};white-space:nowrap", e(t[1:])))
            continue
        on = t == sel
        o.append(p(f"padding:8px 24px;font-size:22px;font-weight:{700 if on else 500};color:{INK};white-space:nowrap;"
                   + (f"border-left:5px solid {OR};background:#F2F0EA" if on else "border-left:5px solid transparent"), e(t)))
    o.append('</div>')
    return "".join(o)


SIDE = ["General", "§Access", "Collaborators", "§Code and automation", "Branches", "Rules", "Actions", "Webhooks", "§Security", "Secrets and variables"]


# ---------- real output (tools/demo.sh) ----------
def load_demo():
    scenes, cur, blk = {}, None, None
    with open(os.path.join(HERE, "demo-output.txt")) as f:
        for raw in f:
            line = raw.rstrip("\n").rstrip()
            if line.startswith("== "):
                cur = line[3:].split(":")[0]
                scenes[cur] = []
                blk = None
                continue
            m = re.match(r"^\$ \[(\w+) (\S+)\] (.*)$", line)
            if m:
                blk = {"who": m[1], "dir": m[2], "cmd": m[3], "out": [], "rc": None}
                scenes[cur].append(blk)
                continue
            m = re.match(r"^\[rc=(\d+)\]$", line)
            if m and blk:
                blk["rc"] = int(m[1])
                continue
            if blk is not None:
                blk["out"].append(line)
            else:
                scenes.setdefault(cur + "_raw", []).append(line)
    return scenes


DEMO = load_demo()


def D(scene, cmd, n=0):
    hits = [b for b in DEMO[scene] if b["cmd"] == cmd or b["cmd"].startswith(cmd)]
    assert len(hits) > n, (scene, cmd)
    return hits[n]


def kind_of(t):
    s = t.strip()
    if s.startswith(("remote: error", "error:", "fatal:", "! [")):
        return "e"
    if s.startswith(("hint:", "warning:")):
        return "d"
    return "o"


def T(scene, cmd, n=0, keep=None):
    """Terminal lines for one command: the prompt line and its real output."""
    b = D(scene, cmd, n)
    out = b["out"] if keep is None else [b["out"][i] for i in keep]
    return [("$", b["dir"], b["cmd"])] + [(kind_of(o), o) for o in out]


VERS = DEMO["versions_raw"] if "versions_raw" in DEMO else []
URL = "https://github.com/kim/cafe-app.git"
HOW = "터미널 출력은 tools/demo.sh에서 실제로 실행한 결과예요."
HOW_GH = "GitHub 화면은 docs.github.com의 메뉴 이름에 맞춰 다시 그린 화면이에요."

# ============================== cover ==============================
CUR[0] = "cover"
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 12강</p>',
       f'<h1{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.15;color:#F6F5F1">팀 저장소<br>처음 설정하기</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">비밀 값은 레포 밖에 두고<br>main은 PR로만 바꿔요</p>']
cl = T("gitignore-ours", "git status --short")
h_, cw_, chh = term(cl, RIGHT - round(tneed(cl, 28)) - 8, 300, size=28, tid="cov-term", extra="background:#262D3A")
cov.append(h_)
cov.append(shine(2, "cov-term"))
W("cover", cov, "팀 프로젝트 레포를 처음 만드는 분을 위한 챕터예요. 레포를 만든 사람이 첫 커밋 전에 한 번 해 두면 팀원 모두가 편해지는 세팅을 순서대로 모았어요. 6강에서 팀 레포를 같이 써 봤고, Next.js 9강에서 .env.local을 만들어 봤다면 바로 따라올 수 있어요. 예제는 Next.js로 만든 우리 카페 앱 cafe-app이에요. 오른쪽 화면은 세팅을 마친 뒤의 git status예요. 올라갈 파일만 남아 있어요. " + HOW, ("intro", "들어가기"))

ORDER.append("toc")

# ============================== why-env ==============================
o = [sec("why-env")] + head("들어가기", "레포를 받았더니 DB 비밀번호가 같이 왔어요", INK)
cl = T("why-env", "git clone") + [("$", "~/practice", "cd cafe-app")] + T("why-env", "ls -a") + T("why-env", "cat .env.local")
S = 28
TY = 236
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-lee", title="lee의 터미널")
o.append(h_)
li = next(i for i, l in enumerate(cl) if l[0] != "$" and ".env.local" in l[1])
c0, c1 = tcol(cl[li], ".env.local")
o.append(pen_box(1, tx(L, c0, S) - 10, ty(TY, li, S) + 3, mx(c1 - c0, S) + 20, lh(S) - 6, RED, 4))
LX = L + tw_ + 70
o.append(lab(LX, ty(TY, li, S) - 2, ".env.local이 같이 왔어요", RED, 30, order=1, at=DELAY(200)))
# the row goes on after .env.local (app, node_modules), so the leader starts past the row's last word
o.append(lead(LX - 16, ty(TY, li, S) + lh(S) // 2, tx(L, len(cl[li][1].expandtabs(8).rstrip()), S) + 30, ty(TY, li, S) + lh(S) // 2, RED, order=1))
ci = next(i for i, l in enumerate(cl) if l[0] == "o" and l[1].startswith("DATABASE_URL"))
o.append(lspot(2, L, TY, tw_, th_, ty(TY, ci, S), lh(S) * 2, bg=T_BG, bar=RED))
o.append(lab(LX, ty(TY, ci, S) + 40, "DB 주소와 비밀번호가<br>그대로 적혀 있어요", INK, 30, order=2, at=DELAY(200)))
o.append(caption("kim이 .gitignore 없이 git add .으로 올렸어요. 공개 레포라면 누구나 이 파일을 받아요.", TY + th_ + 60))
W("why-env", o, "레포를 대충 만들면 이런 일이 생겨요. kim이 프로젝트 폴더를 그대로 git add .으로 커밋해서 올렸고, lee가 clone했더니 .env.local이 같이 왔어요. cat으로 열면 데이터베이스 주소와 비밀번호가 그대로 보여요. 공개 레포라면 lee뿐 아니라 인터넷의 누구나 받을 수 있어요. 첫 클릭에 ls 결과의 .env.local, 둘째 클릭에 비밀번호 줄을 짚어요. 같은 커밋에 인증서 certs/x.cert와 node_modules, .next 폴더도 같이 올라갔어요. 비밀번호는 연습용으로 지어낸 값이에요. " + HOW, None)

# ============================== why-main ==============================
o = [sec("why-main")] + head("들어가기", "누구나 main에 올리면 기록이 이렇게 섞여요", INK)
cl = T("why-main", "git fetch origin") + T("why-main", "git log --oneline origin/main")
S = 30
TY = 230
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-kim", title="kim의 터미널")
o.append(h_)
LX = L + tw_ + 60
mi = next(i for i, l in enumerate(cl) if "Merge branch" in l[1])
wi = next(i for i, l in enumerate(cl) if l[1].endswith(" wip"))
for k, (ri, txt, col) in enumerate([(mi, "pull하다 생긴 merge 커밋", OR), (wi, "무엇을 했는지 모르는 메시지", RED)], 1):
    ln = ltext(cl[ri])
    o.append(pen_box(k, L + 18, ty(TY, ri, S) + 2, min(tw_ - 36, tw(ln, S) + 28), lh(S) - 4, col, 4))
    o.append(lab(LX, ty(TY, ri, S) + 4, txt, col, 28, order=k, at=DELAY(200)))
pl = T("why-main", "git push origin main", 3)[:3]  # park의 두 번째 push (거절)
ph, pw, phh = term(pl, 0, 0, size=24, tid="t-park")
PX, PY = RIGHT - pw, TY + th_ + 50
ph, pw, phh = term(pl, PX, PY, size=24, tid="t-park", title="park의 터미널", shadow=SH_SAT, attrs=SLIDE(3, 300, 0))
o.append(ph)
o.append(lab(L, PY + 30, "park의 \"fix: 급하게 고침\"은<br>pull부터 하라며 거절됐어요", PARK, 30, order=3, at=DELAY(300)))
o.append(caption("규칙이 없으면 서로 기다리지 않고 main에 바로 올려요.", 956))
W("why-main", o, "두 번째 장면이에요. 규칙 없이 셋이 main에 바로 push했어요. park이 wip라는 커밋을 먼저 올렸고, lee는 push가 거절되자 git pull origin main으로 합친 뒤 다시 올렸어요. 이때 Merge branch 'main' of ... 커밋이 생겼어요. 그 사이 park의 급한 수정은 fetch first로 거절돼 아직 못 올라갔어요. 누가 무엇을 바꿨는지 보려면 커밋을 하나씩 열어 봐야 해요. 이번 자료의 뒷부분에서 main을 PR로만 바꾸게 막아서 이 장면을 없애요. merge 커밋이 왜 생기는지는 6강과 8강에서 봤어요. " + HOW)

# ============================== map ==============================
o = [sec("map")] + head("들어가기", "첫 세팅은 레포를 만든 사람이 한 번에 해요", INK)
LANES = [("GitHub", GH, 330), ("kim 컴퓨터", KIM, 590), ("lee, park 컴퓨터", LEE, 850)]
for t, c, y in LANES:
    o.append(lab(L, y - 20, t, c, 28))
    o.append(f'<svg {SV}><path d="M330,{y} L{RIGHT},{y}" stroke="{tint(c, .35)}" stroke-width="3" stroke-dasharray="10 12" fill="none"/></svg>')
ST = [(420, 330, "공개 레포 만들기", "up"), (660, 590, ".gitignore", "down"), (930, 590, ".env.example<br>README · PR 템플릿", "down"),
      (1200, 590, "첫 push", "down"), (1440, 330, "초대 · main 보호<br>합치기 방식", "up"), (1680, 850, "clone해서 실행", "down")]
d = "M" + " L".join(f"{x},{y}" for x, y, _, _ in ST)
o.append(path_svg(d, "#B9B4A8", arrow=False, width=5, pid="mp"))
# the travelling dot is drawn under the station circles, so it passes beneath each number and ends hidden under 6
o.append(f'<div{PATH(1, "mp", 2600)} style="position:absolute;left:{ST[-1][0] - 24}px;top:{ST[-1][1] - 24}px;width:48px;height:48px;box-sizing:border-box;border-radius:50%;background:{OR};border:5px solid #FFFFFF;box-shadow:0 4px 12px rgba(29,35,48,.3)"></div>')
for i, (x, y, t, pos) in enumerate(ST, 1):
    c = GH if y == 330 else (KIM if y == 590 else LEE)
    o.append(f'<p style="position:absolute;left:{x - 32}px;top:{y - 32}px;width:64px;height:64px;border-radius:50%;background:{c};color:#FFFFFF;font-size:30px;font-weight:900;line-height:64px;text-align:center">{i}</p>')
    nl = t.count("<br>") + 1
    wmax = max(tw(re.sub("<[^>]+>", "", s), 26, False) for s in t.split("<br>"))
    ly = y + 46 if pos == "down" else y - 50 - nl * 35
    o.append(lab(round(x - wmax / 2 - 10), ly, t, INK, 26, w=round(wmax + 20), align="center"))
W("map", o, "첫 세팅은 레포를 만든 사람, 곧 관리자(Admin) 권한을 가진 사람이 한 번에 해요. 순서는 여섯 단계예요. GitHub에서 공개 레포를 빈 채로 만들고, 내 컴퓨터에서 .gitignore와 같이 쓸 파일 셋(.env.example, README, PR 템플릿)을 만든 뒤 첫 push를 해요. 그다음 GitHub 설정에서 팀원을 초대하고 main을 막고 합치기 방식을 정해요. 마지막으로 팀원 컴퓨터에서 clone해서 실제로 실행되는지 봐요. 점이 지나가는 길이 오늘 자료의 순서예요. main 보호는 첫 push 뒤에 켜요. 먼저 켜면 첫 push도 PR을 거쳐야 해요.")

# ============================== part 1: plans ==============================
EB1 = "1. 공개 레포로 만들기"
o = [sec("plans")] + head(EB1, "수업 프로젝트는 공개(Public) 레포로 만들어요", PUR)
o.append(progress(1))
RY, RH = 270, 120
C0, C1, C2 = L, 880, 1360
o.append(lab(C0, RY - 50, "무료 플랜에서", GRAY, 26))
rowsd = [("main 보호 규칙", "GitHub Free"), ("팀원 커밋을 배포", "Vercel Hobby"), ("누가 코드를 보나요", "")]
for i, (a_, b_) in enumerate(rowsd):
    y = RY + i * RH
    o.append(hair(L, y, 1728))
    o.append(lab(C0, y + 26, a_, INK, 34))
    if b_:
        o.append(lab(C0 + tw(a_, 34, False) + 24, y + 34, b_, GRAY, 26))
o.append(hair(L, RY + 3 * RH, 1728))
pub = [("돼요", GR, ""), ("돼요", GR, ""), ("누구나", INK, "")]
pri = [("안 돼요", RED, "Pro 이상"), ("안 돼요", RED, "Pro 이상"), ("초대한 사람만", INK, "")]
for cid, cx, title, vals, col in [("col-pub", C1, "공개 (Public)", pub, PUR), ("col-pri", C2, "비공개 (Private)", pri, GRAY)]:
    inner = [p(f"position:absolute;left:0;top:-50px;font-size:28px;font-weight:700;color:{col};white-space:nowrap", e(title))]
    for i, (v, c, s_) in enumerate(vals):
        inner.append(p(f"position:absolute;left:0;top:{i * RH + 26}px;font-size:34px;font-weight:700;color:{c};white-space:nowrap", e(v)
                       + (f' <span style="font-size:24px;color:{GRAY}">{e(s_)}</span>' if s_ else "")))
    o.append(f'<div id="{cid}" style="position:absolute;left:{cx}px;top:{RY}px;width:440px;height:{3 * RH}px">' + "".join(inner) + '</div>')
o.append(blur(1, "col-pub"))
o.append(blur_off(2))
QY = RY + 3 * RH + 40
o.append(lab(L, QY, "“Protected branches are available in public repositories with GitHub Free and GitHub Free for organizations.” · GitHub Docs", GRAY, 22, w=1728, weight=500))
o.append(lab(L, QY + 44, "“The Hobby Plan does not support collaboration for private repositories.” · Vercel Docs", GRAY, 22, w=1728, weight=500))
o.append(caption("그래서 레포는 공개로 두고, 비밀 값은 처음부터 레포 밖에 둬요.", 880, order=2))
o.append(why("비공개로 만들면 무료 플랜에서 main 보호와 팀원 배포를 둘 다 못 써요."))
W("plans", o, "수업 프로젝트는 공개 레포로 만들어요. 2026년 12월 기준으로 GitHub 무료 플랜(GitHub Free)은 공개 레포에서만 main 보호 규칙을 켤 수 있어요. 비공개 레포에서 쓰려면 Pro나 Team 같은 유료 플랜이 필요해요. Vercel 무료 플랜(Hobby)도 비공개 레포는 팀 작업을 지원하지 않아서, 팀원이 올린 커밋을 배포하려면 Pro가 필요해요. 공개 레포는 둘 다 무료예요. 대신 공개 레포는 누구나 코드를 읽으니까, 비밀번호 같은 값은 처음부터 레포에 넣지 않아야 해요. 첫 클릭에 공개 열을 남기고 나머지를 흐려요. 아래 두 줄은 GitHub Docs의 About protected branches와 Vercel Docs의 Troubleshooting project collaboration에서 그대로 옮겼어요. 플랜 내용은 바뀔 수 있으니 레포를 만들기 전에 두 문서를 한 번 더 봐요.", ("public", "공개 레포로 만들기"))

# ============================== public-rule ==============================
o = [sec("public-rule")] + head(EB1, "GitHub에는 코드와 이름만, 값은 각자 컴퓨터에 둬요", PUR)
ZY, ZH = 230, 640
o.append(f'<div style="position:absolute;left:{L}px;top:{ZY}px;width:820px;height:{ZH}px;border-radius:20px;background:{solid(GH, .07)}"></div>')
o.append(f'<div style="position:absolute;left:1004px;top:{ZY}px;width:820px;height:{ZH}px;border-radius:20px;background:{solid(KIM, .07)}"></div>')
o.append(lab(L + 40, ZY + 32, "GitHub · 누구나 봐요", GH, 32))
o.append(lab(1044, ZY + 32, "각자 컴퓨터 · 나만 봐요", KIM, 32))
GL = [("app/  package.json", "코드"), ("package-lock.json", "설치할 버전"), (".gitignore", "올리지 않을 목록"), (".env.example", "필요한 값의 이름만"), ("README.md", "실행 방법"), (".github/pull_request_template.md", "PR 본문 틀")]
PL = [(".env.local", "실제 값"), ("certs/x.cert", "DB 인증서"), ("node_modules/", "npm install이 만들어요"), (".next/", "npm run dev, build가 만들어요")]


def flist(items, x, fid, order):
    o_ = [f'<div id="{fid}"{STAGGER(order, 90)} style="position:absolute;left:{x}px;top:{ZY + 110}px;display:flex;flex-direction:column;gap:20px">']
    for name, note in items:
        fitw(x, tw(name, 28) + 24 + tw(note, 24, False), name)
        o_.append(f'<div style="display:flex;flex-direction:row;align-items:baseline;gap:20px;white-space:nowrap">'
                  + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", e(name)) + p(f"font-size:24px;color:{SUB}", e(note)) + '</div>')
    o_.append('</div>')
    return "".join(o_)


o.append(flist(GL, L + 40, "gl", 1))
o.append(flist(PL, 1044, "pl", 2))
o.append(path_svg(f"M600,{ZY + 110 + 3 * 58 + 19} C800,{ZY + 110 + 3 * 58 + 19} 850,{ZY + 129} 1016,{ZY + 129}", OR, order=3, dashed=True))
o.append(lab(1044, ZY + 400, "cp .env.example .env.local 뒤<br>값을 채워요", OR, 26, order=3, at=DELAY(300)))
o.append(caption("이름은 레포에 올리고, 값과 다시 생기는 폴더는 각자 컴퓨터에 둬요.", 920))
W("public-rule", o, "공개 레포의 규칙은 하나예요. GitHub에는 코드와 값의 이름만 올리고, 값은 각자 컴퓨터에 둬요. 왼쪽은 레포에 올라가서 팀원 누구나 받는 파일이에요. 오른쪽은 각자 컴퓨터에만 있는 것들이에요. .env.local과 인증서는 비밀 값이라서, node_modules와 .next는 명령 한 번이면 다시 생기고 크기만 커서 올리지 않아요. 둘을 잇는 것이 .env.example이에요. 팀원은 이 파일을 복사해 .env.local을 만들고 값을 채워요. 값은 어떻게 주고받나요? 16강(API 키와 환경 변수 관리)에서 따로 봐요.")

# ============================== part 2: status-before ==============================
EB2 = "2. 올리지 않을 파일 고르기"
o = [sec("status-before")] + head(EB2, "커밋하기 전에 git status로 먼저 봐요", RED)
o.append(progress(2))
cl = T("setup", "ls -a") + T("setup", "git status --short")
MK = {"?? .env.local": (RED, 1), "?? certs/": (RED, 1), "?? .next/": (GRAY, 2), "?? node_modules/": (GRAY, 2)}
cl = [("x", l[1], T_ERR if MK[l[1]][0] == RED else T_DIM, MARK(MK[l[1]][1])) if l[0] == "o" and l[1] in MK else l for l in cl]
S, TY = 30, 220
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-kim", title="kim의 터미널")
o.append(h_)
LX = L + tw_ + 80
notes_ = {"?? .env.local": "비밀 값", "?? certs/": "DB 인증서", "?? .next/": "npm run dev가 만들어요", "?? node_modules/": "npm install이 만들어요"}
for i, l in enumerate(cl):
    if l[0] == "x":
        c, od = MK[l[1]]
        y = ty(TY, i, S) + lh(S) // 2
        o.append(lead(LX - 14, y, tx(L, len(l[1]), S) + 30, y, RED if c == RED else GRAY, order=od))
        o.append(lab(LX, y - 20, notes_[l[1]], RED if c == RED else SUB, 28, order=od, at=DELAY(200)))
o.append(caption("?? 여덟 줄이 git add . 한 번에 다 올라가요.", 956))
W("status-before", o, "실제 세팅을 처음부터 해요. create-next-app은 원래 첫 커밋까지 만들어 주니, 실습에서는 --disable-git을 붙여 git 기록이 없는 상태에서 시작해요. kim의 cafe-app 폴더에는 코드 말고도 .env.local, certs, node_modules, .next가 있어요. git init 뒤 아무것도 숨기지 않고 git status --short를 치면 여덟 줄이 다 ??로 나와요. 이대로 git add .을 치면 첫 장면처럼 전부 올라가요. 첫 클릭에 비밀 값 두 줄을 빨갛게, 둘째 클릭에 다시 생기는 폴더 두 줄을 회색으로 표시해요. 연습 폴더라서 node_modules와 .next 안에는 작은 파일 하나씩만 넣었어요. 실제 Next.js 프로젝트는 node_modules만 수백 MB예요. " + HOW, ("ignore", "올리지 않을 파일 고르기"))

# ============================== next-default ==============================
o = [sec("next-default")] + head(EB2, "create-next-app의 .gitignore로는 두 군데가 모자라요", RED)
cl = T("gitignore-next", "git status --short") + T("gitignore-next", "git check-ignore -v")
S, TY = 26, 250
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-kim", title="kim의 터미널 · create-next-app이 만든 .gitignore 그대로")
o.append(h_)
LX = L + tw_ + 60
ri = next(i for i, l in enumerate(cl) if l[1] == "?? certs/")
o.append(pen_box(1, tx(L, 0, S) - 10, ty(TY, ri, S) + 2, mx(9, S) + 20, lh(S) - 4, RED, 4))
o.append(lab(LX, ty(TY, ri, S) - 4, "인증서가 그대로 올라가요", RED, 28, order=1, at=DELAY(200)))
o.append(lead(LX - 14, ty(TY, ri, S) + lh(S) // 2, tx(L, 9, S) + 30, ty(TY, ri, S) + lh(S) // 2, RED, order=1))
ei = next(i for i, l in enumerate(cl) if l[1].endswith(".env.example"))
o.append(pen_box(2, L + 18, ty(TY, ei, S) + 2, tw(cl[ei][1].expandtabs(8), S) + 30, lh(S) - 4, OR, 4))
o.append(lab(LX, ty(TY, ei, S) - 60, ".env.example까지<br>숨었어요. 팀원이 받을<br>이름 목록이에요", OR, 28, order=2, at=DELAY(200)))
o.append(caption("34번째 줄 .env*는 .env로 시작하는 파일을 다 숨기고, certs/는 목록에 없어요.", TY + th_ + 60))
W("next-default", o, "create-next-app이 만들어 준 .gitignore만으로는 두 군데가 모자라요. 이 .gitignore는 Next.js 9강에서 본 Next.js 16.5.1 기본 파일 그대로예요. 34번째 줄 .env*가 .env.local을 숨겨 줘서 반은 맞아요. 그런데 첫째, certs/는 목록에 없어서 인증서가 ??로 남아요. *.pem은 있지만 우리 인증서는 .cert로 끝나요. 둘째, .env*가 이름만 적은 .env.example까지 숨겨요. git status에 .env.example이 안 보이는 것이 그 때문이에요. check-ignore -v는 어느 파일이 몇 번째 줄 규칙에 걸렸는지 알려 줘요. certs/x.cert는 어떤 규칙에도 걸리지 않아서 출력에 없어요. " + HOW)

# ============================== gitignore ==============================
o = [sec("gitignore")] + head(EB2, "우리 팀 .gitignore는 네 묶음이에요", RED)
GI = open(os.path.join(HERE, "start", "gitignore.txt")).read().rstrip("\n").split("\n")
FS, GY = 21, 200
fh, fy, fhh, flh = filebox([gi_line(t) for t in GI], L, GY, 760, size=FS, fid="gi", title="cafe-app/.gitignore", pad=14)
o.append(fh)
groups, cur_ = [], None
for i, t in enumerate(GI):
    if t.startswith("#"):
        cur_ = [i, i]
        groups.append(cur_)
    elif t and cur_:
        cur_[1] = i
GT = [("비밀 값", ".env.local, 인증서. Next.js 9강의 .env*에<br>!.env.example과 certs/를 더했어요", RED),
      ("설치하면 다시 생겨요", "npm install이 만드는 node_modules", GRAY),
      ("빌드하면 다시 생겨요", "npm run dev, build가 만드는 .next 등", GRAY),
      ("각자 컴퓨터에만 있어요", "Vercel 연결 정보, Mac의 .DS_Store, 로그", GRAY)]
for k, ((a_, b_), (t1, t2, c)) in enumerate(zip(groups, GT), 1):
    y0 = fy(a_)
    o.append(lspot(k, L, GY, 760, fhh, y0, (b_ - a_ + 1) * flh, bg=CARD, bar=c))
    yc = y0 + (b_ - a_ + 1) * flh / 2
    o.append(lead(960, yc, L + 760 - 20, yc, c if c == RED else SUB, order=k))
    o.append(lab(980, yc - 44, t1, c if c == RED else INK, 32, order=k, at=DELAY(150) + DIM("gi")))
    o.append(lab(980, yc + 2, t2, SUB, 24, order=k, at=DELAY(250) + DIM("gi")))
o.append(lspot_off(5))
o.append(why("첫 커밋 전에 팀 규칙을 넣어 두면 누가 git add .을 쳐도 비밀 값이 올라가지 않아요."))
W("gitignore", o, "우리 팀 .gitignore는 네 묶음이에요. 묶음마다 주석을 달아 두면 나중에 팀원이 줄을 더할 때 어디에 넣을지 알아요. 첫 묶음이 가장 중요해요. .env*로 .env로 시작하는 파일을 다 숨기고, 다음 줄 !.env.example로 이름만 적은 파일 하나는 다시 올려요. certs/는 인증서 폴더 전체예요. 나머지 세 묶음은 명령 한 번이면 다시 생기거나 각자 컴퓨터에만 의미가 있는 것들이에요. node_modules와 .next 앞의 /는 프로젝트 맨 위 폴더의 것만 가리켜요. create-next-app의 기본 파일에서 필요한 줄만 남기고 줄 순서를 묶음으로 바꿨어요. 클릭할 때마다 한 묶음씩 짚어요.")

# ============================== negate ==============================
o = [sec("negate")] + head(EB2, "느낌표 한 줄로 .env.example만 다시 올려요", RED)
NS = 48
CB = f"position:absolute;left:{L}px;top:250px;width:600px;height:230px;box-sizing:border-box;padding:30px 40px;background:{CARD};border:2px solid {LINE};border-radius:16px;font-family:{MONO};font-size:{NS}px;font-weight:700;line-height:1.5;color:{INK};display:flex;flex-direction:column"
NL = round(NS * 1.5)
o.append(f'<div id="neg-a"{MORPH_FROM()} style="{CB}">' + p(f"white-space:pre;height:{NL}px;font-size:{NS}px;line-height:{NL}px", tok("e1", ".env*")) + '</div>')
o.append(f'<div id="neg-b"{MORPH(1, "neg-a")} style="{CB}">' + p(f"white-space:pre;height:{NL}px;font-size:{NS}px;line-height:{NL}px", tok("e1", ".env*"))
         + p(f"white-space:pre;height:{NL}px;font-size:{NS}px;line-height:{NL}px", tok("e2", f'<span style="color:{GR}">!</span>.env.example')) + '</div>')
# a pen box round the "!" only: the box is border-box (2px border, 30px padding), the second line starts one line down
o.append(pen_box(2, L + 2 + 40 - 10, 250 + 2 + 30 + NL + 8, madv(NS) + 14, NL - 16, GR, 4))
o.append(lab(L, 520, "! = 위 규칙에서 이 파일은 빼 줘요", GR, 32, order=2, at=DELAY(200)))
cl = T("gitignore-ours", "git check-ignore -v .env.local .env.example") + T("gitignore-ours", "git status --short")
S = 24
need = tneed(cl, S)
TX = RIGHT - round(need) - 8
h_, tw_, th_ = term(cl, TX, 250, size=S, tid="t-kim", title="kim의 터미널")
o.append(h_)
ni = next(i for i, l in enumerate(cl) if l[1].startswith(".gitignore:3:"))
o.append(pen_box(3, TX + 18, ty(250, ni, S) + 2, tw(cl[ni][1].expandtabs(8), S) + 30, lh(S) - 4, GR, 4))
si = next(i for i, l in enumerate(cl) if l[1] == "?? .env.example")
o.append(underline(4, tx(TX, 0, S), tx(TX, len(cl[si][1]), S), ty(250, si, S) + lh(S) - 4, GR))
o.append(lab(L, 640, "check-ignore -v는 마지막으로 맞은 규칙을 보여 줘요.<br>3번째 줄 느낌표 규칙이 맞았으니 숨지 않아요.", INK, 28, order=3, w=TX - L - 40))
o.append(lab(L, 780, "그래서 git status에 ?? .env.example이 다시 나와요.", GR, 28, order=4, w=TX - L - 40))
o.append(why("느낌표가 없으면 .env*가 .env.example까지 숨겨서 팀원이 받을 이름 목록이 사라져요."))
W("negate", o, ".env* 아래에 !.env.example 한 줄을 더하면 .env.example만 다시 올라가요. 느낌표는 위에서 숨긴 것 가운데 이 파일은 빼 달라는 뜻이에요. Next.js 9강에서 한 번 본 줄이에요. 순서가 중요해요. 느낌표 줄이 .env*보다 위에 있으면 아래 .env*가 다시 숨겨요. 오른쪽 check-ignore -v 결과에서 .env.example 줄은 숨겨진 것처럼 보이지만, 걸린 규칙이 느낌표로 시작해서 실제로는 숨지 않아요. 아래 git status에 ?? .env.example이 나오는 것으로 확인해요. " + HOW)

# ============================== status-after ==============================
o = [sec("status-after")] + head(EB2, "이제 올라갈 파일만 ??로 남아요", RED)
before = T("setup", "git status --short")
after = T("gitignore-ours", "git status --short")
GONE = {"?? .env.local", "?? .next/", "?? certs/", "?? node_modules/"}
NEW = {"?? .env.example", "?? .gitignore"}
before = [("s", l[1], MARK(1)) if l[0] == "o" and l[1] in GONE else l for l in before]
after = [("x", l[1], T_OK, MARK(2)) if l[0] == "o" and l[1] in NEW else l for l in after]
S, TY = 30, 280
hgt = theight(max(len(before), len(after)), S)
o.append(lab(L, TY - 52, ".gitignore 없이", GRAY, 30))
h_, _, _ = term(before, L, TY, 840, size=S, tid="t-before", h=hgt)
o.append(h_)
o.append(lab(984, TY - 52, "우리 팀 .gitignore 뒤", GR, 30))
h_, _, _ = term(after, 984, TY, 840, size=S, tid="t-after", h=hgt)
o.append(h_)
o.append(caption("비밀 값과 다시 생기는 폴더가 빠지고, .env.example과 .gitignore가 들어왔어요.", TY + hgt + 70))
W("status-after", o, "같은 폴더에서 .gitignore를 넣기 전과 뒤의 git status --short예요. 첫 클릭에 왼쪽에서 사라진 네 줄을 지우고, 둘째 클릭에 오른쪽에 새로 생긴 두 줄을 초록으로 표시해요. .env.local, .next, certs, node_modules가 빠졌어요. 대신 .gitignore 자기 자신과 .env.example이 생겼어요. 커밋하기 전에 이 목록을 한 번 더 읽는 습관이 가장 확실한 안전장치예요. " + HOW)

# ============================== part 3: env-example ==============================
EB3 = "3. 같이 쓸 파일 만들기"
o = [sec("env-example")] + head(EB3, ".env.example에는 이름만, .env.local에는 값을 적어요", BL)
o.append(progress(3))
EX = open(os.path.join(HERE, "start", "env.example.txt")).read().rstrip("\n").split("\n")
LO = open(os.path.join(HERE, "start", "env.local.txt")).read().rstrip("\n").split("\n")
PAIR = {"DATABASE_URL": BL, "DATABASE_SSL_CERT_PATH": PUR}


def env_line(t, order):
    if t.startswith("#") or "=" not in t:
        return f'<span style="color:{GRAY}">{e(t)}</span>'
    k, v = t.split("=", 1)
    c = PAIR[k]
    return (f'<span{MARK(order)} style="font-weight:700;color:{c};background:{tint(c, .12)};border-radius:6px">{e(k)}</span>='
            f'<span style="font-weight:700">{e(v)}</span>')


ES = 24
fh, fy1, fhh1, flh = filebox([env_line(t, 1) for t in EX], L, 210, 1728, size=ES, fid="ex", title=".env.example · GitHub에 올려요")
o.append(fh)
LOY = 210 + fhh1 + 40
lol = []
for t in LO:
    k, v = t.split("=", 1)
    if "cafe1234" in v:
        a_, b_ = v.split("cafe_user:cafe1234")
        # the password part is painted red on step 2 (a pen box would touch the "/" and "@" next to it)
        v_html = e(a_) + f'<span{MARK(2)} style="font-weight:700;color:{RED};background:{tint(RED, .12)};border-radius:6px">cafe_user:cafe1234</span>' + e(b_)
    else:
        v_html = e(v)
    lol.append(f'<span{MARK(1)} style="font-weight:700;color:{PAIR[k]};background:{tint(PAIR[k], .12)};border-radius:6px">{e(k)}</span>={v_html}')
fh, fy2, fhh2, _ = filebox(lol, L, LOY, 1728, size=ES, fid="lo", title=".env.local · 내 컴퓨터에만 있어요 (.gitignore가 숨겨요)")
o.append(fh)
px0 = L + 2 + 28 + mx(len("DATABASE_URL=postgresql://"), ES)
o.append(lab(px0 + mx(len("cafe_user:cafe1234@db.example.com:5432/cafe"), ES) + 48, fy2(0) + 2, "비밀번호는 여기에만", RED, 26, order=2))
o.append(caption("새 값이 생기면 .env.example에 이름부터 적어요. 서버에서만 읽는 값에는 NEXT_PUBLIC_을 붙이지 않아요.", LOY + fhh2 + 36))
o.append(why(".env.example이 있으면 팀원이 어떤 값을 채워야 하는지 묻지 않고 알아요."))
W("env-example", o, ".env.example과 .env.local은 이름이 같고 값만 달라요. 첫 클릭에 두 파일의 같은 이름을 같은 색으로 짝지어요. .env.example은 레포에 올라가니까 값은 비우고, 주석으로 무엇인지 적어 둬요. 인증서 경로 certs/x.cert처럼 비밀이 아니고 모두 같은 값은 그대로 적어도 돼요. .env.local에는 실제 값이 들어가요. 둘째 클릭에 비밀번호를 짚어요. 이 줄은 레포에 절대 올라가지 않아요. Next.js 9강에서 본 것처럼 NEXT_PUBLIC_이 붙은 값은 브라우저로 가는 JS 파일에 그대로 박혀요. 데이터베이스 주소처럼 서버에서만 쓰는 값에는 붙이지 않아요. 비밀번호와 주소는 연습용으로 지어낸 값이에요.", ("share", "같이 쓸 파일 만들기"))

# ============================== readme ==============================
o = [sec("readme")] + head(EB3, "README에는 받은 사람이 칠 명령 세 줄을 적어요", BL)
BX, BY, BW, BH = L, 210, 1200, 680
o.append(browser(BX, BY, BW, BH, "github.com/kim/cafe-app", "gh-readme"))
CX, CY = 48, 34
o.append(at(CX, CY, gtext("README", 20, GRAY, 700)))
o.append(at(CX, CY + 40, gtext("cafe-app", 44, INK, 700)))
o.append(at(CX, CY + 110, gtext("우리 카페 주문 앱이에요.", 26)))
o.append(at(CX, CY + 170, gtext("실행 방법", 34, INK, 700)))
CMDS = ["npm install", "cp .env.example .env.local", "npm run dev"]
CBY, CLH = CY + 230, 48
o.append(f'<div style="position:absolute;left:{CX}px;top:{CBY}px;width:{BW - 2 * CX}px;height:{len(CMDS) * CLH + 40}px;background:#F2F1EC;border-radius:12px"></div>')
for i, c in enumerate(CMDS):
    o.append(at(CX + 28, CBY + 20 + i * CLH, gtext(e(c), 28, INK, 700, True)))
NOTES_R = ["1. .env.local의 값은 팀 공유 볼트에서 받아 채워요.", "2. 인증서 파일도 볼트에서 받아 certs/x.cert에 둬요.", "3. http://localhost:3000 을 열어요."]
for i, t in enumerate(NOTES_R):
    o.append(at(CX, CBY + len(CMDS) * CLH + 70 + i * 42, gtext(e(t), 24)))
o.append('</div></div>')
RLX = BX + BW + 60
RL = [("node_modules를 다시 만들어요", GR), ("복사해서 값을 채울 파일을 만들어요", GR), ("http://localhost:3000에 띄워요", GR)]
for i, (t, c) in enumerate(RL):
    yy = BY + 52 + CBY + 20 + i * CLH
    o.append(run(i + 1, BX + CX + 10, yy - 2, BW - 2 * CX - 20, CLH))
    o.append(lab(RLX, yy + 6, t, INK, 26, order=i + 1, at=DELAY(200) + DIM("rd")))
o.append(run_off(4))
o.append(caption("받은 사람이 README만 보고 화면까지 띄우면 세팅이 끝난 거예요.", 930))
W("readme", o, "README에는 레포를 받은 사람이 순서대로 칠 명령 세 줄을 적어요. npm install로 node_modules를 다시 만들고, .env.example을 복사해 .env.local을 만든 뒤, npm run dev로 띄워요. 레포에 올리지 않은 것이 무엇이고 어떻게 다시 만드는지가 README에 다 있어야 해요. 아래 번호 목록에는 값과 인증서를 어디서 받아 어디에 두는지 적었어요. 볼트는 초대한 팀원만 여는 비밀번호 관리 도구의 공유 칸이에요. 고르는 법은 16강에서 봐요. 클릭할 때마다 명령 한 줄씩 짚어요. GitHub 첫 화면에 README가 이렇게 바로 보여요. 화면은 다시 그렸고, 내용은 tools/start/readme.txt 그대로예요.")

# ============================== pr-template ==============================
o = [sec("pr-template")] + head(EB3, "PR 템플릿을 넣어 두면 PR 본문이 미리 채워져요", BL)
PT = open(os.path.join(HERE, "start", "pr_template.txt")).read().rstrip("\n").split("\n")


def md_line(t):
    if t.startswith("##"):
        return f'<span style="font-weight:700;color:{BL}">{e(t)}</span>'
    return e(t)


fh, fyp, fhp, flp = filebox([md_line(t) for t in PT], L, 220, 780, size=22, fid="tpl", title=".github/pull_request_template.md")
o.append(fh)
RX, RY_, RW, RH_ = 940, 220, RIGHT - 940, 660
o.append(browser(RX, RY_, RW, RH_, "github.com/kim/cafe-app/compare/main...feature/lee-menu", "gh-pr", SLIDE(1, 300, 0)))
o.append(at(36, 26, gtext("Open a pull request", 30, INK, 700)))
o.append(at(36, 82, field("feat: 메뉴 페이지 추가", RW - 72, False, 22)))
o.append(f'<div style="position:absolute;left:36px;top:150px;width:{RW - 72}px;height:{RH_ - 52 - 150 - 90}px;box-sizing:border-box;border:2px solid #C9CED8;border-radius:8px;padding:14px 18px;overflow:hidden">')
for t in PT:
    o.append(p(f"height:32px;font-family:{MONO};font-size:19px;line-height:32px;white-space:pre;color:{INK}", md_line(t) or "&#160;"))
o.append('</div>')
o.append(at(RW - 36 - 250, RH_ - 52 - 70, gh_button("Create pull request")))
o.append('</div></div>')
o.append(link(2, L + 780, fyp(0) + flp / 2, RX + 36 - 4, RY_ + 52 + 150 + 2 + 14 + 16, BL))
o.append(caption("템플릿은 main에 올라간 뒤부터 새 PR에 나타나요.", 900))
o.append(why("템플릿이 있으면 PR마다 확인한 것을 같은 순서로 적어서 리뷰하는 사람이 덜 물어봐요."))
W("pr-template", o, "PR 템플릿은 .github 폴더의 pull_request_template.md 파일이에요. 이 파일이 main에 있으면 팀원이 PR을 열 때 본문 칸이 이 내용으로 미리 채워져요. 첫 클릭에 PR 화면이 들어오고, 둘째 클릭에 파일 첫 줄과 본문 첫 줄을 이어요. 우리 템플릿은 무엇을 했는지, 어떻게 확인했는지, 같이 볼 것 세 칸이에요. 확인 칸에 .env.example 체크를 넣어 두면 새 환경 변수를 빼먹는 일이 줄어요. GitHub Docs의 Creating a pull request template for your repository에 따르면 템플릿은 기본 브랜치에 합쳐진 뒤부터 쓸 수 있어요. 그래서 첫 커밋에 같이 넣어요. " + HOW_GH)

# ============================== compare ==============================
o = [sec("compare")] + head(EB3, "앞에서 본 .gitignore와 무엇이 다른가요", BL)
cols = [(0, 430, f"font-size:30px;font-weight:700;color:{INK}"), (450, 560, f"font-size:28px;color:{SUB}"), (1030, 698, f"font-size:28px;color:{SUB}")]
o.append(lab(L, 222, "어디서", GRAY, 26))
o.append(lab(L + 450, 222, "무엇을 숨겼나", GRAY, 26))
o.append(lab(L + 1030, 222, "누가, 언제", GRAY, 26))
data = [[e("4강 · diff"), f'{code(".env", size=26)} 한 줄', "나 혼자, 연습 저장소에서"],
        [e("Next.js 9강"), f'{code(".env*", size=26)} 아래 {code("!.env.example", size=26)}', "나 혼자, 환경 변수를 처음 쓸 때"],
        [f'<span style="color:{BL}">이번 자료</span>', f'{code(".env*", size=26)} {code("!.env.example", size=26)} {code("certs/", size=26)}<br>README, PR 템플릿까지',
         "레포를 만든 사람이 팀 모두를 위해, 첫 커밋 전에"]]
o += rows(L, 270, 1728, data, cols, 150, order_of=lambda i: i + 1, kind="rise", dim="cmp")
o.append(lab(L, 760, "다른 점은 시점이에요. 첫 커밋 전에 넣으면 git rm --cached로 되돌릴 일이 없어요.", INK, 32, order=3, at=DELAY(300)))
W("compare", o, "앞 챕터의 .gitignore와 비교해 봐요. 4강에서는 연습 저장소에 .env 한 줄을 적어 Git에서 빼는 법을 봤어요. Next.js 9강에서는 create-next-app이 만든 .env*에 !.env.example을 더했어요. 둘 다 나 혼자 쓰는 저장소였어요. 이번에는 레포를 만든 사람이 팀 모두가 받을 규칙을 첫 커밋 전에 넣어요. 무엇을 숨기는지는 같고, 넣는 시점과 받는 사람이 달라요. 이미 커밋한 뒤에 숨기려면 4강에서 본 git rm --cached가 필요해요. 그 장면은 5파트에서 다시 봐요.")

# ============================== part 4: new-repo ==============================
EB4 = "4. GitHub 설정"
o = [sec("new-repo")] + head(EB4, "GitHub에서 공개 레포를 빈 채로 만들어요", GR)
o.append(progress(4))
BX, BY, BW, BH = L, 210, 1160, 690
o.append(browser(BX, BY, BW, BH, "github.com/new", "gh-new"))
CX = 48
o.append(at(CX, 28, gtext("Create a new repository", 32, INK, 700)))
o.append(at(CX, 90, gtext("Owner", 20, GRAY, 700)))
o.append(at(CX + 300, 90, gtext("Repository name", 20, GRAY, 700)))
o.append(at(CX, 122, field("kim", 260)))
o.append(at(CX + 280, 128, gtext("/", 28, GRAY, 700)))
o.append(at(CX + 300, 122, field("cafe-app", 420)))
for i, (nm, sub_, on) in enumerate([("Public", "Anyone on the internet can see this repository.", True), ("Private", "You choose who can see and commit to this repository.", False)]):
    o.append(at(CX, 210 + i * 86, f'<div style="display:flex;flex-direction:row;gap:16px;align-items:flex-start">{radio(on)}<div>' + gtext(nm, 26, INK, 700) + gtext(e(sub_), 20, GRAY) + '</div></div>', "r-pub" if on else "r-pri"))
for i, (nm, v) in enumerate([("README", "Off"), (".gitignore", "No .gitignore"), ("License", "No license")]):
    o.append(at(CX, 400 + i * 52, f'<div style="display:flex;flex-direction:row;gap:20px;align-items:center">' + gtext(nm, 24, INK, 700) + gtext(e(v), 22, GRAY, 500) + '</div>'))
o.append(at(CX, 400 + 3 * 52 + 22, gh_button("Create repository", "b-create")))
o.append('</div></div>')
o.append(cursor(1, target="r-pub"))
o.append(cursor(3, target="b-create"))
o.append(cursor_off(4))
RLX = BX + BW + 60
o.append(lab(RLX, BY + 52 + 214, "Public을 골라요", GR, 30, order=1, at=DELAY(400)))
o.append(pen_box(2, BX + CX - 14, BY + 52 + 388, 470, 166, OR, 4))
o.append(lab(RLX, BY + 52 + 400, "셋 다 비워 둬요.<br>여기서 README를 만들면<br>첫 push가 거절돼요", OR, 28, order=2, w=RIGHT - RLX, at=DELAY(200)))
o.append(lab(L, 930, "터미널로는 11강의 " + code("gh repo create cafe-app --public --source=. --remote=origin", size=24) + " 이에요.", SUB, 26))
W("new-repo", o, "GitHub에서 New repository를 눌러 레포를 만들어요. 이름은 cafe-app, 공개 범위는 Public이에요. README, .gitignore, License는 모두 비워 둬요. 이미 내 컴퓨터에 프로젝트가 있으니까 GitHub 쪽은 커밋 없이 빈 레포여야 해요. 여기서 README를 만들면 GitHub에 내 컴퓨터에 없는 커밋이 하나 생겨서 첫 git push origin main이 fetch first로 거절돼요. 이 경우는 정리 표에서 다시 봐요. GitHub Docs도 기존 저장소를 가져올 때는 이 항목들을 고르지 말라고 적어 두었어요. 11강에서 배운 gh로 만들 때는 --push를 붙이지 않고 다음 장처럼 push를 따로 쳐요. 실제 화면에서는 공개 범위가 드롭다운으로 나올 수 있어요. " + HOW_GH, ("github", "GitHub 설정"))

# ============================== first-push ==============================
o = [sec("first-push")] + head(EB4, "첫 커밋을 만들고 git push origin main으로 올려요", GR)
cl = (T("first-push", "git add .") + T("first-push", "git commit") + T("first-push", "git remote add") + T("first-push", "git push origin main"))
S, TY = 26, 206
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-kim", title="kim의 터미널")
o.append(h_)
LX = L + tw_ + 60
ci = next(i for i, l in enumerate(cl) if l[0] == "$" and l[2].startswith("git commit"))
pi = next(i for i, l in enumerate(cl) if l[0] == "$" and l[2].startswith("git push"))
o.append(run(1, L + 12, ty(TY, ci, S), tw_ - 24, lh(S)))
o.append(lab(LX, ty(TY, ci + 3, S), "여덟 파일 가운데<br>.env.local, certs,<br>node_modules는 없어요", GR, 28, order=1, w=RIGHT - LX, at=DELAY(250)))
o.append(run(2, L + 12, ty(TY, pi, S), tw_ - 24, lh(S)))
o.append(lab(LX, ty(TY, pi, S) + 4, "GitHub에 main이<br>생겼어요", GR, 28, order=2, w=RIGHT - LX, at=DELAY(250)))
o.append(run_off(3))
W("first-push", o, "확인을 마쳤으니 첫 커밋을 만들어요. git add .으로 올리고 Conventional Commits 형식으로 chore: 팀 프로젝트 첫 세팅이라고 적어요. 커밋 결과에 create mode로 나온 여덟 파일이 레포에 들어간 전부예요. .env.local, certs, node_modules, .next는 없어요. 그다음 git remote add origin으로 GitHub 주소를 이어 주고 git push origin main으로 올려요. 처음 올리는 거라 [new branch]로 나와요. 첫 클릭에 commit, 둘째 클릭에 push 줄을 짚어요. 실제 GitHub는 처음 push할 때 브라우저 로그인 창이 뜰 수 있어요. 11강에서 gh auth login을 했다면 그대로 넘어가요. " + HOW + " GitHub 자리는 내 컴퓨터의 작은 서버가 대신했어요.")

# ============================== invite ==============================
o = [sec("invite")] + head(EB4, "팀원은 Settings › Collaborators에서 초대해요", GR)
BX, BY, BW, BH = L, 210, 1300, 640
o.append(browser(BX, BY, BW, BH, "github.com/kim/cafe-app/settings/access", "gh-access"))
o.append(sidebar(SIDE, "Collaborators"))
MX = 322
o.append(at(MX, 30, gtext("Manage access", 30, INK, 700)))
o.append(at(BW - 240, 28, gh_button("Add people", "b-add")))
for i, (who, c) in enumerate([("lee", LEE), ("park", PARK)]):
    y = 120 + i * 96
    o.append(hair(MX, y, BW - MX - 40))
    o.append(at(MX + 10, y + 24, f'<div style="display:flex;flex-direction:row;gap:18px;align-items:center">'
                f'<div style="width:46px;height:46px;border-radius:23px;background:{c};color:#FFFFFF;font-size:22px;font-weight:900;line-height:46px;text-align:center">{who[0]}</div>'
                + gtext(who, 26, INK, 700) + gtext("Pending invite", 20, GRAY, 500) + '</div>'))
o.append(hair(MX, 120 + 2 * 96, BW - MX - 40))
o.append('</div></div>')
o.append(cursor(1, target="b-add"))
o.append(cursor_off(2))
RLX = BX + BW + 50
o.append(lab(RLX, BY + 120, "GitHub 아이디로<br>찾아서 초대해요", GR, 28, order=1, w=RIGHT - RLX, at=DELAY(400)))
o.append(lab(RLX, BY + 300, "팀원은 메일이나<br>레포 주소 뒤 /invitations<br>페이지에서 수락해요", INK, 26, w=RIGHT - RLX))
o.append(caption("초대와 수락 순서는 6강에서 해 봤어요. 수락해야 push할 수 있어요.", 900))
W("invite", o, "팀원 초대는 6강에서 해 본 그대로예요. Settings의 Collaborators에서 Add people을 누르고 팀원의 GitHub 아이디를 찾아 초대해요. 팀원이 메일이나 레포 주소 뒤에 /invitations를 붙인 페이지에서 수락하기 전까지는 Pending invite로 남아 있고 push도 못 해요. 초대된 사람은 쓰기(Write) 권한을 받아요. 레포를 만든 사람은 관리자(Admin)예요. 이 차이가 5파트의 관리자 함정과 이어져요. " + HOW_GH)

# ============================== protect ==============================
o = [sec("protect")] + head(EB4, "main은 PR과 승인 1명을 거쳐야 바뀌게 막아요", GR)
BX, BY, BW, BH = L, 200, 1330, 728  # ends 48px above the why box
o.append(browser(BX, BY, BW, BH, "github.com/kim/cafe-app/settings/branch_protection_rules/new", "gh-rule"))
o.append(sidebar(SIDE, "Branches"))
MX = 322
o.append(at(MX, 26, gtext("Branch protection rule", 30, INK, 700)))
o.append(at(MX, 84, gtext("Branch name pattern *", 20, GRAY, 700)))
o.append(at(MX, 112, field("main", 360), "f-pat"))
o.append(at(MX, 182, gtext("Protect matching branches", 22, INK, 700)))
o.append(cbrow(MX, 226, True, "Require a pull request before merging", "All commits must be made to a non-protected branch and submitted via a pull request.", "cb-pr"))
o.append(cbrow(MX + 44, 318, True, "Require approvals", None, "cb-appr"))
o.append(at(MX + 88, 362, f'<div id="sel-n" style="display:flex;flex-direction:row;gap:16px;align-items:center">' + gtext("Required number of approvals before merging:", 20, SUB) + field("1 ▾", 80) + '</div>'))
o.append(cbrow(MX, 440, False, "Require status checks to pass before merging", None))
o.append(cbrow(MX, 494, False, "Do not allow bypassing the above settings", None, "cb-bypass"))
o.append(at(MX, 580, gh_button("Create")))
o.append('</div></div>')
o.append(spot(1, target="f-pat", pad=14, dim=0.45))
o.append(spot(2, target="cb-pr", pad=14, dim=0.45))
o.append(spot(3, target="sel-n", pad=14, dim=0.45))
o.append(spot_off(4))
RLX = BX + BW + 50
PL3 = [(1, "main에 적용해요", BY + 52 + 112), (2, "main은 PR로만 바뀌어요", BY + 52 + 226), (3, "Approve 1명이 있어야<br>Merge 버튼이 켜져요", BY + 52 + 352)]
for od, t, y in PL3:
    o.append(lab(RLX, y, t, GR, 28, order=od, w=RIGHT - RLX, at=DIM("pr")))
o.append(why("main을 막아 두면 모든 변경이 PR에서 한 번은 다른 사람 눈을 거쳐요."))
W("protect", o, "main 보호 규칙은 Settings의 Branches에서 Add classic branch protection rule을 눌러 만들어요. Branch name pattern에 main을 적고, Require a pull request before merging과 그 아래 Require approvals를 켠 뒤 승인 수를 1로 둬요. 클릭할 때마다 이 세 곳을 차례로 밝혀요. 이렇게 하면 GitHub Docs의 설명대로 팀원은 PR로만 main을 바꿀 수 있어요. 아래쪽 Do not allow bypassing the above settings는 5파트에서 다시 봐요. 같은 설정을 Settings의 Rules에서 ruleset으로도 만들 수 있어요. 수업에서는 메뉴가 단순한 classic 규칙을 써요. 규칙은 첫 push 뒤에 만들어요. " + HOW_GH)

# ============================== reject ==============================
o = [sec("reject")] + head(EB4, "막힌 main에 push하면 GH006으로 거절돼요", GR)
cl = T("protect", "git add app/menu.tsx") + T("protect", "git commit") + T("protect", "git push origin main")
S, TY = 24, 240
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-lee", title="lee의 터미널")
o.append(h_)
o.append(shake(1, "t-lee"))
LX = L + tw_ + 50
gi_ = next(i for i, l in enumerate(cl) if "GH006" in l[1])
ai_ = next(i for i, l in enumerate(cl) if "approving review" in l[1])
o.append(underline(2, tx(L, 15, S), tx(L, 72, S), ty(TY, gi_, S) + lh(S) - 4, RED))
o.append(lab(LX, ty(TY, gi_, S) - 28, "main이 보호돼 있어서<br>못 바꿔요", RED, 26, order=2, w=RIGHT - LX, at=DELAY(200)))
o.append(underline(3, tx(L, 15, S), tx(L, len(cl[ai_][1]), S), ty(TY, ai_, S) + lh(S) - 4, OR))
o.append(lab(LX, ty(TY, ai_, S) + 30, "쓰기 권한이 있는 사람<br>1명의 승인이 필요해요", OR, 26, order=3, w=RIGHT - LX, at=DELAY(200)))
o.append(lab(L, TY + th_ + 50, "remote:로 시작하는 줄은 GitHub가 보낸 말이고, ! [remote rejected]는 받기를 거절했다는 뜻이에요.", SUB, 28, w=1728))
o.append(caption("lee의 커밋은 lee 컴퓨터의 main에만 남아 있어요. 다음 장에서 옮겨요.", 900))
W("reject", o, "보호 규칙을 켠 뒤 lee가 평소처럼 main에서 커밋하고 push했어요. GitHub가 받기를 거절했어요. 첫 클릭에 터미널이 흔들리고, 둘째 클릭에 GH006 줄, 셋째 클릭에 승인 줄을 짚어요. GH006 줄은 보호된 이름표 main을 바꾸려다 실패했다는 뜻이고, 다음 줄은 쓰기 권한이 있는 사람 1명의 승인이 필요하다는 뜻이에요. 커밋은 사라지지 않았어요. lee 컴퓨터의 main에만 있어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요. 단, GitHub 자리를 대신한 작은 서버가 보내는 remote: 두 줄과 거절 이유는 GitHub Docs(About protected branches)의 GH006 문구와 GitHub 이슈 intuit/auto#1491에 실린 실제 push 기록을 그대로 옮겨 만들었어요. 나머지 줄은 git이 직접 찍었어요.")

# ============================== via-branch ==============================
o = [sec("via-branch")] + head(EB4, "커밋을 이름표로 옮겨 올리고 PR을 열어요", GR)
cl = T("to-branch", "git branch") + T("to-branch", "git reset --hard") + T("to-branch", "git checkout") + T("to-branch", "git push origin feature/lee-menu")
S, TY = 28, 230
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-lee", title="lee의 터미널")
o.append(h_)
o.append(lspot(1, L, TY, tw_, th_, ty(TY, 0, S), lh(S) * 3, bg=T_BG, bar=OR))
o.append(lspot(2, L, TY, tw_, th_, ty(TY, 3, S), lh(S) * 4, bg=T_BG, bar=GR))
o.append(lspot_off(3))
o.append(lab(L, TY + th_ + 40, "① 지금 커밋에 이름표를 붙이고 main은 한 칸 되돌려요", OR, 28, order=1, at=DIM("vb")))
o.append(lab(L, TY + th_ + 90, "② 그 이름표로 옮겨 가서 이름표를 올려요", GR, 28, order=2, at=DIM("vb")))
PX = L + tw_ + 60
PW = RIGHT - PX
o.append(browser(PX, 230, PW, 500, "github.com/kim/cafe-app/pull/1", "gh-pull", SLIDE(3, 300, 0)))
o.append(at(30, 26, gtext("feat: 메뉴 페이지 추가", 26, INK, 700)))
o.append(at(30, 72, gtext("main ← feature/lee-menu", 20, SUB, 500, True)))
o.append(f'<div style="position:absolute;left:30px;top:130px;width:{PW - 60}px;height:230px;box-sizing:border-box;border:2px solid {tint(RED, .5)};border-radius:10px;padding:18px 22px">'
         + gtext("Review required", 22, RED, 700) + p(f"font-size:18px;line-height:1.4;color:{SUB};margin-top:8px", "At least 1 approving review is required by reviewers with write access.")
         + p(f"font-size:20px;font-weight:700;color:{INK};margin-top:12px", "Merging is blocked") + '</div>')
o.append(at(30, 384, gh_button("Merge pull request", color="#94A3B8")))
o.append('</div></div>')
o.append(lab(PX, 760, "승인과 Approve 버튼은<br>13강 코드 리뷰에서 봐요", INK, 26, order=3, w=PW, at=DELAY(300)))
o.append(caption("처음부터 이름표에서 일하면 이 장면은 생기지 않아요.", 956))
W("via-branch", o, "거절된 커밋은 6강의 케이스 8과 같은 순서로 이름표에 옮겨요. 첫 클릭에 앞 세 줄을 밝혀요. git branch feature/lee-menu로 지금 커밋에 이름표를 붙이고, git reset --hard HEAD~1로 main을 한 칸 되돌려요. 둘째 클릭에 뒤 네 줄을 밝혀요. git checkout으로 이름표로 옮겨 가서 git push origin feature/lee-menu로 이름표를 올려요. 셋째 클릭에 오른쪽 PR 화면이 들어와요. PR을 열면 승인 1명이 있을 때까지 Merge 버튼이 막혀 있어요. 승인하는 법은 13강(코드 리뷰와 PR 병합)에서 봐요. 처음부터 이름표에서 일했다면 이 장은 필요 없어요. " + HOW + " 실제 GitHub는 이름표를 처음 올릴 때 remote: Create a pull request for 'feature/lee-menu' 같은 안내 줄을 더 보내요. 대신한 서버는 그 줄을 보내지 않아서 빠졌어요. PR 화면은 다시 그렸어요.")

# ============================== merge-settings ==============================
o = [sec("merge-settings")] + head(EB4, "합치기 버튼은 하나만 켜고, 합친 이름표는 자동으로 지워요", GR)
BX, BY, BW, BH = L, 200, 1300, 728  # ends 48px above the why box
o.append(browser(BX, BY, BW, BH, "github.com/kim/cafe-app/settings", "gh-gen"))
o.append(sidebar(SIDE, "General"))
MX = 322
o.append(at(MX, 26, gtext("Pull Requests", 30, INK, 700)))
o.append(at(MX, 76, gtext("When merging pull requests, you can allow any combination of merge commits, squashing, or rebasing.", 18, GRAY)))
MS = [("Allow merge commits", False), ("Allow squash merging", True), ("Allow rebase merging", False)]
for i, (t, on) in enumerate(MS):
    o.append(cbrow(MX, 136 + i * 70, on, t, None, f"cb-m{i}"))
o.append(cbrow(MX, 370, False, "Always suggest updating pull request branches", None))
o.append(cbrow(MX, 440, False, "Allow auto-merge", None))
o.append(cbrow(MX, 516, True, "Automatically delete head branches", "Deleted branches will still be able to be restored.", "cb-del"))
o.append('</div></div>')
ZX, ZY_ = BX + MX - 20, BY + 52 + 116
o.append(zoom(1, ZX, ZY_, 560, 210, pad=60, max_scale=2.2))
o.append(zoom_off(2))
o.append(pen_box(3, BX + MX - 16, BY + 52 + 504, 700, 90, OR, 4))
RLX = BX + BW + 50
o.append(lab(RLX, BY + 52 + 140, "하나만 켜요.<br>예시는 Squash예요.<br>무엇을 켤지는<br>팀이 정해요 (8강)", GR, 26, order=1, w=RIGHT - RLX, at=DELAY(400)))
o.append(lab(RLX, BY + 52 + 504, "합친 뒤 GitHub의<br>이름표를 지워요", OR, 26, order=3, w=RIGHT - RLX, at=DELAY(200)))
o.append(why("버튼이 하나뿐이면 PR마다 합치는 방식이 섞이지 않아서 main 기록이 한 모양으로 쌓여요."))
W("merge-settings", o, "합치기 방식과 이름표 정리는 Settings의 General에 있는 Pull Requests 칸에서 정해요. Allow merge commits, Allow squash merging, Allow rebase merging 가운데 하나만 켜면 PR의 Merge 버튼에 그 방식 하나만 나와요. 세 방식의 차이는 8강에서 봤어요. 여기서는 예시로 Squash만 켰지만 어느 것을 켤지는 팀이 정해요. 첫 클릭에 세 칸을 확대하고 둘째 클릭에 돌아와요. 셋째 클릭에 Automatically delete head branches를 짚어요. 켜 두면 PR을 합친 뒤 GitHub에 남은 feature 이름표를 자동으로 지워요. 지운 이름표는 PR 화면에서 되살릴 수 있어요. 내 컴퓨터의 이름표는 그대로라서 8강에서 본 git branch -D로 따로 지워요. 이 설정들은 관리자만 바꿀 수 있어요. " + HOW_GH)

# ============================== part 5: clone-check ==============================
EB5 = "5. 팀원 컴퓨터에서 확인하고 정리하기"
o = [sec("clone-check")] + head(EB5, "팀원 컴퓨터에서 clone부터 실행까지 해 봐요", OR)
o.append(progress(5))
cl = T("protect", "git clone") + [("$", "~/practice", "cd cafe-app")] + T("protect", "ls -a") + T("protect", "cp .env.example") + T("protect", "git status")
S, TY = 26, 210
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-lee", title="lee의 터미널")
o.append(h_)
li0 = next(i for i, l in enumerate(cl) if l[0] == "$" and l[2] == "ls -a")
si0 = next(i for i, l in enumerate(cl) if l[0] == "$" and l[2] == "git status")
o.append(lspot(1, L, TY, tw_, th_, ty(TY, li0, S), lh(S) * 4, bg=T_BG, bar=OR))
o.append(lspot(2, L, TY, tw_, th_, ty(TY, li0 + 4, S), lh(S) * (len(cl) - li0 - 4), bg=T_BG, bar=GR))
o.append(lspot_off(3))
LX = L + tw_ + 50
o.append(lab(LX, ty(TY, li0, S), "README와 .env.example은 왔고<br>.env.local, certs는 없어요", OR, 26, order=1, w=RIGHT - LX, at=DELAY(200) + DIM("cc")))
o.append(lab(LX, ty(TY, si0, S), "새로 만든 .env.local은<br>git이 숨겨요", GR, 26, order=2, w=RIGHT - LX, at=DELAY(200) + DIM("cc")))
DV = [("$", "~/practice/cafe-app", "npm run dev"), ("o", "▲ Next.js 16.5.1 (Turbopack)"), ("o", "- Local:         http://localhost:3000"), ("y", "- Environments: .env.local"), ("g", "✓ Ready in 223ms")]
dn = tneed(DV, 24)
DX, DY = RIGHT - round(dn) - 8, 720
h_, dw, dh = term(DV, DX, DY, size=24, tid="t-dev", title="npm install 뒤", shadow=SH_SAT, attrs=SLIDE(3, 300, 0))
o.append(h_)
o.append(lab(L, TY + th_ + 40, "Environments에 .env.local이 보이면<br>Next.js가 값을 읽은 거예요", INK, 32, order=3, w=DX - L - 60, at=DELAY(300)))
W("clone-check", o, "세팅이 맞았는지는 팀원 컴퓨터에서 확인해요. lee가 clone한 폴더에는 README.md와 .env.example, .gitignore, .github가 있고 .env.local과 certs는 없어요. 첫 클릭에 ls 결과를 밝혀요. README대로 cp .env.example .env.local을 치면 새 파일이 생기지만 git status는 깨끗해요. .gitignore가 숨겨 줬어요. 둘째 클릭에 cp와 git status 줄을 밝혀요. 값을 채우고 인증서를 certs 폴더에 넣은 뒤 npm install, npm run dev를 쳐요. 셋째 클릭에 오른쪽 화면이 들어와요. Environments: .env.local 줄이 보이면 Next.js가 값을 읽은 거예요. git 출력은 tools/demo.sh에서 실제로 실행한 결과예요. 오른쪽 npm run dev 화면은 Next.js 11강에서 Next.js 16.5.1로 실제로 실행한 결과를 옮겼고 Network 줄은 빼고 옮겼어요. 이 자료의 연습 폴더는 작은 파일만 넣어서 npm을 돌리지 않았어요.", ("check", "팀원 컴퓨터에서 확인하고 정리하기"))

# ============================== trap-tracked ==============================
o = [sec("trap-tracked")] + head(EB5, "이미 올린 .env.local은 .gitignore에 적어도 계속 따라와요", OR)
cl = []
for i, b in enumerate(DEMO["trap-tracked"]):
    if b["cmd"].startswith(("cp ", "echo ")):
        continue
    cl += [("$", b["dir"], b["cmd"])] + [(kind_of(x), x) for x in b["out"]]
S, TY = 30, 250
o.append(lab(L, TY - 50, "첫 장면의 레포에 우리 .gitignore를 넣고 .env.local 값을 바꾼 뒤", GRAY, 26))
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-kim", title="kim의 터미널")
o.append(h_)
LX = L + tw_ + 60
mi = next(i for i, l in enumerate(cl) if l[1] == " M .env.local")
o.append(pen_box(1, tx(L, 0, S) - 10, ty(TY, mi, S) + 2, mx(13, S) + 20, lh(S) - 4, RED, 4))
o.append(lab(LX, ty(TY, mi, S) - 6, "M: 아직 기록되는 파일이에요", RED, 28, order=1, w=RIGHT - LX, at=DELAY(200) + DIM("tt")))
ci1 = next(i for i, l in enumerate(cl) if l[0] == "$" and "check-ignore" in l[2])
o.append(lab(LX, ty(TY, ci1, S) - 6, "출력 없음: 기록되는 파일은<br>.gitignore를 보지 않아요", RED, 26, order=1, w=RIGHT - LX, at=DELAY(400) + DIM("tt")))
di = next(i for i, l in enumerate(cl) if l[1] == "D  .env.local")
o.append(underline(2, tx(L, 0, S), tx(L, 13, S), ty(TY, di, S) + lh(S) - 4, GR))
o.append(lab(LX, ty(TY, di, S) - 6, "기록에서만 빼요.<br>내 파일은 남아요 (4강)", GR, 28, order=2, w=RIGHT - LX, at=DELAY(200) + DIM("tt")))
o.append(caption("이미 push한 값은 기록에 남아요. 비밀번호부터 바꿔요.", 956, order=3))
W("trap-tracked", o, "첫 장면처럼 .env.local을 이미 올렸다면 .gitignore에 적어도 소용이 없어요. 첫 클릭에 git status의 M을 짚어요. Git이 이미 기록하는 파일이라서 고칠 때마다 바뀜(M)으로 나와요. check-ignore -v도 아무것도 찍지 않아요. 기록되는 파일에는 .gitignore가 통하지 않기 때문이에요. 4강에서 본 git rm --cached .env.local로 기록에서만 빼요. 둘째 클릭에 D 줄을 짚어요. 내 폴더의 파일은 그대로 있어요. 이걸 커밋하고 push하면 다음부터는 안 올라가요. 그래도 이전 커밋에는 비밀번호가 남아 있어서 누구나 볼 수 있어요. 그래서 데이터베이스 비밀번호를 새로 바꾸는 것이 먼저예요. 새 값을 나누는 법은 16강(API 키와 환경 변수 관리)에서 봐요. " + HOW)

# ============================== trap-admin ==============================
o = [sec("trap-admin")] + head(EB5, "관리자(Admin)는 기본으로 보호 규칙을 건너뛰어요", OR)
o.append(f'<div id="bypass" style="position:absolute;left:{L}px;top:230px;width:1728px;height:150px;box-sizing:border-box;background:{CARD};border:2px solid {LINE};border-radius:16px;padding:30px 40px;display:flex;flex-direction:row;gap:24px;align-items:flex-start">'
         f'<div style="width:40px;height:40px;flex:none;position:relative">'
         f'<div style="position:absolute;inset:0;box-sizing:border-box;border-radius:8px;border:3px solid #A7ADB8;background:#FFFFFF"></div>'
         f'<div{MARK(1)} style="position:absolute;inset:0;border-radius:8px;background:{BL}">{tick(40)}</div></div>'
         '<div>' + gtext("Do not allow bypassing the above settings", 32, INK, 700)
         + gtext("The above settings will apply to administrators and custom roles with the “bypass branch protections” permission.", 20, GRAY) + '</div></div>')
TBY = 450
o.append(lab(L + 520, TBY, "체크 안 함 (기본)", GRAY, 26))
o.append(lab(L + 1120, TBY, "체크함", BL, 26))
o.append(hair(L, TBY + 50, 1728))
for i, (who, role, c, v0, v1) in enumerate([("kim", "관리자 (Admin)", KIM, "main에 바로 올라가요", "막혀요"), ("lee, park", "쓰기 (Write)", LEE, "막혀요", "막혀요")]):
    y = TBY + 50 + i * 110
    o.append(lab(L, y + 30, who, c, 34))
    o.append(lab(L + 200, y + 38, role, SUB, 26))
    o.append(lab(L + 520, y + 34, v0, RED if v0.startswith("main") else INK, 30))
    o.append(lab(L + 1120, y + 34, v1, INK, 30, order=2))
    o.append(hair(L, y + 110, 1728))
o.append(pulse(3, "bypass"))
o.append(lab(L, 760, "“By default, the restrictions of a branch protection rule do not apply to people with admin permissions to the repository.” · GitHub Docs", GRAY, 22, w=1728, weight=500))
o.append(caption("팀 모두 같은 길로 올리려면 이 칸도 켜요. 급할 때 혼자 푸는 길이 사라지는 대신이에요.", 880))
W("trap-admin", o, "레포를 만든 kim은 관리자(Admin)예요. GitHub Docs에 따르면 보호 규칙은 기본으로 관리자에게 적용되지 않아요. 그래서 lee와 park은 막혀도 kim은 main에 바로 push할 수 있어요. 팀원이 보기에는 규칙이 있는데 kim만 예외인 셈이에요. 첫 클릭에 Do not allow bypassing the above settings를 켜요. 둘째 클릭에 kim의 칸이 막혀요로 채워져요. 이제 관리자도 PR을 거쳐요. 대신 승인해 줄 사람이 없으면 관리자도 급한 수정을 바로 못 올려요. 팀이 둘 중 하나를 정해요. 이 장은 GitHub Docs(About protected branches)의 설명으로 만들었어요. kim의 push 장면은 실행하지 않았어요. 체크 상자는 다시 그렸어요.")

# ============================== new-env ==============================
o = [sec("new-env")] + head(EB5, "새 환경 변수가 생기면 .env.example도 같은 PR에 넣어요", OR)
cl = T("new-env", "git diff") + T("new-env", "git add .env.example") + T("new-env", "git commit")
S, TY = 24, 250
o.append(lab(L, TY - 50, "park이 feature/park-menu-api 이름표에서 .env.example에 두 줄을 더했어요", GRAY, 26))
h_, tw_, th_ = term(cl, L, TY, size=S, tid="t-park", title="park의 터미널")
o.append(h_)
pls = [i for i, l in enumerate(cl) if l[0] == "o" and l[1].startswith("+") and not l[1].startswith("+++")]
cl2 = cl
for i in pls:
    pass
o.append(zoom(1, L, ty(TY, pls[0], S) - 10, tw_ * 0.6, lh(S) * len(pls) + 20, pad=50, max_scale=2.4))
o.append(zoom_off(2))
LX = L + tw_ + 60
o.append(lab(LX, ty(TY, pls[0], S) - 20, "이름과 주석만 더했어요.<br>비밀 값은 볼트에 넣어요", GR, 28, order=1, w=RIGHT - LX, at=DELAY(500)))
o.append(lab(LX, ty(TY, len(cl) - 2, S) - 30, "리뷰하는 사람은 이 줄을 보고<br>자기 .env.local에도 더해요", INK, 26, order=3, w=RIGHT - LX))
o.append(caption("코드가 새 값을 읽기 시작한 PR에 .env.example도 같이 넣어요.", 956))
W("new-env", o, "실제 상황 하나예요. park이 Next.js 9강에서 본 메뉴 서버 주소 MENU_API_URL을 쓰는 코드를 만들었어요. 코드만 올리면 다른 팀원은 pull한 뒤 값이 없어서 화면이 깨져요. 그래서 같은 PR에 .env.example 두 줄을 같이 넣어요. git diff의 + 줄이 바로 그 두 줄이에요. 첫 클릭에 + 줄을 확대하고 둘째 클릭에 돌아와요. MENU_API_URL은 비밀이 아니라서 PR 설명에 값을 적어도 돼요. DB 주소나 키 같은 비밀 값이면 팀 공유 볼트에 넣고, PR에는 볼트에 넣었다고만 적어요. PR 템플릿에 넣어 둔 .env.example 체크 칸이 이걸 떠올리게 해 줘요. 이름표는 git checkout -b feature/park-menu-api로 만들었어요. " + HOW)

# ============================== trouble ==============================
o = [sec("trouble")] + head(EB5, "막히면 이 표를 봐요", OR)
def kc(t):
    """A command inside the 할 일 column: mono and bold; the Korean words around it stay in the sans face."""
    return f'<span style="font-family:{MONO};font-size:21px;font-weight:700">{e(t)}</span>'


TRB = [("GH006: Protected branch update failed", "main은 PR로만 바뀌어요", "이름표로 옮겨 push한 뒤 PR (6강 케이스 8)"),
       ("! [rejected] main -> main (fetch first)", "GitHub에 내 컴퓨터에 없는 커밋이 있어요", "빈 레포로 다시 만들기. 그대로 쓰면<br>" + kc("git pull origin main")),
       ("fatal: refusing to merge unrelated histories", "GitHub에서 README를 만들어 기록이 둘이에요", kc("--allow-unrelated-histories") + " 붙여 pull<br>README.md 충돌은 내 것을 남겨요"),
       ("git status에 .env.example이 없어요", ".env*가 숨겼어요", ".gitignore에 " + kc("!.env.example")),
       (" M .env.local이 계속 나와요", "이미 커밋한 파일이에요", kc("git rm --cached .env.local") + ", 비밀번호 바꾸기"),
       ("PR 본문 칸이 비어 있어요", "템플릿이 아직 main에 없어요", "템플릿부터 main에 합치기"),
       ("kim은 main에 바로 올라가요", "관리자는 규칙을 건너뛰어요", kc("Do not allow bypassing") + " 켜기")]
for (gx, gt) in [(0, "보이는 것"), (620, "원인"), (1180, "할 일")]:
    o.append(lab(L + gx, 206, gt, GRAY, 24))
cols = [(0, 600, ""), (620, 540, f"font-size:24px;color:{SUB};line-height:1.3"), (1180, 548, f"font-size:24px;font-weight:700;color:{INK};line-height:1.35")]
data = []
for q, a_, c_ in TRB:
    isre = q.startswith(("GH006", "!", "fatal"))
    qh = (f'<span style="font-family:{MONO};font-size:22px;font-weight:700;color:{RED}">{e(q)}</span>' if isre
          else f'<span style="font-size:24px;font-weight:700;color:{INK}">{e(q)}</span>')
    data.append([qh, e(a_), c_ if "<span" in c_ else e(c_)])
o += rows(L, 246, 1728, data, cols, 96, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "막혔을 때 위에서부터 맞는 줄을 찾아요. 1번은 4파트에서 본 거절이에요. 2번과 3번은 GitHub에서 레포를 만들 때 README를 같이 만든 경우예요. 첫 push가 fetch first로 거절되고, pull하면 처음부터 기록이 따로 시작했다며 다시 거절돼요. GitHub에 README밖에 없으면 레포를 지우고 빈 레포로 다시 만드는 편이 쉬워요. 그대로 쓰려면 이때만 --allow-unrelated-histories를 붙여 합쳐요. README.md가 양쪽에 있어서 충돌이 나니, 6강처럼 내 내용을 남기고 add, commit한 뒤 push해요. pull이 Need to specify how to reconcile divergent branches로 멈추면 git config --global pull.rebase false를 한 번 쳐요. 4번은 2파트, 5번은 5파트 처음 장면이에요. 6번은 템플릿이 기본 브랜치에 있어야 쓸 수 있어서 생겨요. 7번은 바로 앞 장이에요. 1번에서 3번의 에러 문장은 tools/demo.sh에서 실제로 실행한 결과예요. 1번의 GitHub 쪽 문장은 문서와 실제 push 기록에서 옮겼어요.")

# ============================== checklist ==============================
o = [f'<section id="checklist" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">첫 세팅 체크리스트</h2>']
CUR[0] = "checklist"
CK = [("kim 컴퓨터에서", KIM, ["Public 빈 레포 만들기", ".gitignore에 .env* !.env.example certs/", ".env.example에 이름만", "README에 실행 명령 세 줄", ".github/pull_request_template.md", "git status 보고 push origin main"]),
      ("GitHub 설정에서", GH, ["Collaborators로 팀원 초대", "main: PR 필요, 승인 1명", "관리자도 막을지 팀이 정하기", "합치기 버튼 하나만 켜기", "Automatically delete head branches"]),
      ("팀원과 같이", LEE, ["clone 뒤 cp .env.example .env.local", "값은 팀 공유 볼트에서 받기", "npm install, npm run dev", "변경은 이름표에서 PR로", "새 값은 .env.example도 같이"])]
for i, (t, c, items) in enumerate(CK):
    x = L + i * 600
    if i:
        o.append(hair(x - 36, 220, 2, h=620))
    o.append(lab(x, 220, t, c, 32))
    inner = []
    for it in items:
        fitw(x, 40 + tw(it, 24, False), it)
        inner.append(f'<div style="display:flex;flex-direction:row;gap:14px;align-items:flex-start;width:552px">{checkbox(False, 26)}'
                     + p(f"font-size:24px;font-weight:500;line-height:1.35;color:{INK}", e(it)) + '</div>')
    o.append(f'<div{STAGGER(i + 1, 80)} style="position:absolute;left:{x}px;top:300px;display:flex;flex-direction:column;gap:30px">' + "".join(inner) + '</div>')
o.append(hair(L, 870, 1728))
o.append(lab(L, 900, "첫 커밋 전에 git status를 한 번 더 읽어요. 그게 가장 확실한 확인이에요.", INK, 32))
W("checklist", o, "첫 세팅을 세 묶음으로 모았어요. 클릭할 때마다 한 묶음씩 나와요. 레포를 만든 사람은 왼쪽과 가운데를 첫날 한 번에 끝내요. 오른쪽은 팀원 모두가 처음 한 번, 그리고 새 값이 생길 때마다 해요. 가운데 세 번째 줄은 앞에서 본 관리자 함정이에요. 끄든 켜든 팀이 알고 정하면 돼요. PR을 리뷰하고 Approve하는 법은 13강(코드 리뷰와 PR 병합), 값을 안전하게 주고받는 법은 16강(API 키와 환경 변수 관리)에서 이어서 봐요.")

# ============================== toc ==============================
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
CUR[0] = "toc"
parts = [(PUR, "공개 레포로 만들기", "무료 플랜과 공개 레포, 무엇을 어디에 둘지", "plans", "public-rule"),
         (RED, "올리지 않을 파일 고르기", "git status, create-next-app의 .gitignore, 우리 팀 규칙, 느낌표", "status-before", "status-after"),
         (BL, "같이 쓸 파일 만들기", ".env.example, README, PR 템플릿, 앞 챕터와 비교", "env-example", "compare"),
         (GR, "GitHub 설정", "빈 레포, 첫 push, 초대, main 보호와 GH006, 합치기 버튼", "new-repo", "merge-settings"),
         (OR, "팀원 컴퓨터에서 확인하고 정리하기", "clone 확인, 두 가지 함정, 새 환경 변수, 막힐 때 표, 체크리스트", "clone-check", "checklist")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h2, s_, a, b) in enumerate(parts, 1):
    y = 210 + (i - 1) * 128
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 24, str(i), c, 60, weight=900))
    t.append(lab(L + 110, y + 18, h2, INK, 36))
    t.append(lab(L + 110, y + 72, e(s_), SUB, 24))
    t.append(lab(L + 1428, y + 40, f"{page[a]}–{page[b]}쪽", GRAY, 30, w=300, align="right"))
t.append(hair(L, 210 + 5 * 128, 1728))
t.append(lab(L, 900, f"{page['why-env']}–{page['map']}쪽은 왜 필요한지와 전체 순서예요.", SUB, 28))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('첫 세팅은 순서가 중요해서 1파트부터 차례로 봐요. 이미 레포를 만들었다면 5파트의 함정 두 장과 막힐 때 표부터 봐도 돼요. 2, 3파트는 내 컴퓨터에서, 4파트는 GitHub 설정 화면에서 해요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "팀 저장소 처음 설정하기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
if os.environ.get("GEO"):
    print("\n".join(GEO))
for w_ in WARN:
    print("WARN", w_)
