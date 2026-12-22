"""Generates every slide of the deck "코드 리뷰와 PR 병합" and slides/deck.json.

Story: in 11 kim merged a PR with no review. Here park's PR goes into main the same way and brings a
broken link (prak.md), so lee has to fix main afterwards. Then the same team does it with a review:
kim opens PR #4 and asks lee, lee leaves a line comment, a multi-line comment and a suggestion and
asks for changes, kim commits the suggestion on the web and pushes one more commit to the same
branch, lee approves, kim merges. Last, the traps: a push rejected after Commit suggestion, a main
that needs one approval, and a draft PR.
Terminal output comes from tools/demo.sh: gh 2.89.0 and git 2.43 run for real against
tools/mock_github.py (a small stand-in for github.com, as in 11). The saved run is tools/demo-output.txt.
GitHub web pages are drawn again, simplified, and the notes say so.

Layout (Stageshow, tools/DESIGN.md): one hero per slide, labels attached with leaders and pills,
satellites overlap the hero's edge, terminals sized to their lines with tw().
Highlights (tools/HIGHLIGHT.md): slam and shine on the cover, path dots on the map, tag pills,
cursor clicks on drawn pages, zoom, keycaps, mark on changed letters, moving spotlight, run band,
line spotlight, changing text, shake on a failure, pulse, stagger, dim, delay. No typing, no wipe.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys

sys.dont_write_bytecode = True   # no __pycache__ in the shared tools/ folder
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403
pen_box = box

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith(".html"):
        os.remove(os.path.join(OUT, f))
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180"
KIM, LEE, PARK, GH = BL, GR, OR, PUR
WHO = {"kim": KIM, "lee": LEE, "park": PARK}
T_BG = "#1B2029"
TCOL = {"o": "#D8DEE9", "e": "#FF9C94", "g": "#7FD18B", "d": "#7D8696", "y": "#F2C46D", "c": "#F2C46D"}
SH_HERO = "0 18px 40px rgba(29,35,48,.16), 0 2px 6px rgba(29,35,48,.08)"
SH_SAT = "0 14px 36px rgba(29,35,48,.30)"
L = 96
WARN = []


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


def tw(s, size, mono=True):
    """Width estimate in px. JetBrains Mono is 0.6em, but Chromium rounds each advance to whole pixels
    (24px -> 14, 26px -> 16), so a mono letter is round(0.6 * size). Hangul falls back to Noto Sans KR at 0.92em."""
    adv = round(0.6 * size) / size
    w = 0.0
    for c in s:
        o = ord(c)
        if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F:
            w += 0.92
        elif mono:
            w += adv
        elif c == " ":
            w += 0.25
        elif c.isupper() or c.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    if sid not in ORDER:
        ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade"):
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:{L}px;top:44px;width:1100px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:52px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("리뷰 요청하기", KIM), ("리뷰 남기기", LEE), ("반영하고 합치기", KIM), ("함정과 규칙", RED)]


def progress(n):
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:26px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    if not w:
        right = x + tw(re.sub("<[^>]+>", "", text), size, mono)
        if right > 1824:
            WARN.append(f"label '{text[:30]}' ends at {right:.0f}")
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


def caption(text, top=930, order=None, w=1728, at=""):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:{w}px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption"' + bi("rise", order) + at)


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    sv = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
    d = (f'<svg{bi("fade", order)} {sv}><circle cx="{x2:.0f}" cy="{y2:.0f}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)} {sv}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"><path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    key = abs(hash(d)) % 99999
    mk = (f'<defs><marker id="ah{key}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{key})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    return (f'<svg{bi("fade" if dashed else "draw", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def code(text, color=INK, size=28):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:#ECEAE3;border-radius:8px;padding:2px 10px;white-space:nowrap">{e(text)}</span>'


def sync_icon(size, color):
    """GitHub's re-request icon (arrows going round), drawn as SVG: the ↻ glyph falls back to a tiny font."""
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" style="display:inline-block;vertical-align:-0.14em" fill="none" stroke="{color}" '
            f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20.5 3.5v5h-5"/></svg>')


def who_pill(x, y, who, text=None, order=None):
    c = WHO[who]
    t = text or who
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;height:40px;padding:0 16px;border-radius:20px;background:{c};font-size:23px;font-weight:700;"
             f"line-height:40px;color:#FFFFFF;white-space:nowrap", e(t), bi("pop", order))


def whybox(lines, order=None, w=None, top=None):
    """The "왜 이렇게 쓰나요?" note at the bottom left, the first time a new thing shows up."""
    size = 26
    w = w or round(max(tw(re.sub("<[^>]+>", "", s), size, mono=False) for s in lines) + 60)
    h = 44 + len(lines) * round(size * 1.45) + 20
    y = top if top is not None else 1004 - h
    if L + w > 1500:
        WARN.append(f"whybox width {w}")
    body = "".join(p(f"font-size:{size}px;font-weight:500;line-height:1.45;color:{INK};white-space:nowrap", s) for s in lines)
    return (f'<div id="why-box"{bi("rise", order)} style="position:absolute;left:{L}px;top:{y}px;width:{w}px;height:{h}px;border-left:6px solid {OR};'
            f'background:rgba(178,106,0,.07);border-radius:0 12px 12px 0;padding:14px 24px;display:flex;flex-direction:column">'
            + p(f"font-size:22px;font-weight:900;line-height:1.3;color:{OR};margin-bottom:6px", "왜 이렇게 쓰나요?") + body + '</div>'), y


# ---------- real output (tools/demo-output.txt) ----------
BLOCKS = []
with open(os.path.join(HERE, "demo-output.txt")) as f:
    cur = None
    for raw in f.read().splitlines():
        m = re.match(r"^\$ \[(\w+) (\S+)\] (.*)$", raw)
        if m:
            cur = {"who": m.group(1), "path": m.group(2), "cmd": m.group(3), "out": []}
            BLOCKS.append(cur)
        elif raw.startswith("[rc="):
            cur["rc"] = int(raw[4:-1])
            cur = None
        elif cur is not None:
            cur["out"].append(raw)


def run_out(cmd, who=None, nth=0, path=None):
    hits = [b for b in BLOCKS if b["cmd"] == cmd and (who is None or b["who"] == who) and (path is None or b["path"] == path)]
    if len(hits) <= nth:
        raise SystemExit(f"demo-output.txt has no run of {cmd!r} ({who}, {nth})")
    return hits[nth]["out"]


def out_lines(cmd, who=None, nth=0, path=None, keep=None, kinds=None):
    """Output lines as Term rows. keep: indexes to keep (others become one '…' row each gap)."""
    out = run_out(cmd, who, nth, path)
    rows, last = [], -1
    idx = keep if keep is not None else range(len(out))
    for i in idx:
        if i < 0:
            i = len(out) + i
        if last >= 0 and i > last + 1:
            rows.append(("d", "…"))
        k = (kinds or {}).get(i, "o")
        rows.append((k, out[i]))
        last = i
    return rows


P_TI = "~/practice/team-intro"


# ---------- terminal (sized to its lines) ----------
class Term:
    PT, PX, BAR = 24, 34, 36

    def __init__(self, lines, x, y, size=28, w=None, lh=1.5, tid="term", attrs="", room=0, bar=True, shadow=SH_HERO):
        self.x, self.y, self.size, self.tid, self.attrs, self.shadow = x, y, size, tid, attrs, shadow
        self.lp = round(size * lh)
        self.bar = self.BAR if bar else 0
        self.rows = [self._row(l) for l in lines]
        self.tws = [tw(r[1], size) for r in self.rows]
        self.w = w or round(max(self.tws) + 2 * self.PX + room)
        self.h = round(2 * self.PT + self.bar + len(self.rows) * self.lp)
        self.inner = []
        if x + self.w > 1824:
            WARN.append(f"{tid}: terminal right edge {x + self.w}")
        if max(self.tws) > self.w - 2 * self.PX + 2:
            WARN.append(f"{tid}: a line is {max(self.tws):.0f}px in a {self.w - 2 * self.PX}px box")

    def _row(self, l):
        kind = l[0]
        if kind == "$":
            path, c = l[1], l[2]
            hc = l[3] if len(l) > 3 else e(c)
            return kind, f"{path} $ {c}", f'<span style="color:#8FB3FF">{e(path)} $</span> ' + hc, TCOL["y"]
        t = l[1].replace("\t", "    ")
        hc = l[2] if len(l) > 2 else (e(t) if t else "&#160;")
        return kind, t, hc, TCOL[kind]

    tx = property(lambda s: s.x + s.PX)

    def top(self, i):
        return self.y + self.PT + self.bar + i * self.lp

    def cy(self, i):
        return self.top(i) + self.lp / 2

    def end(self, i):
        return self.tx + self.tws[i]

    def sx(self, i, sub):
        t = self.rows[i][1]
        return self.tx + tw(t[:t.index(sub)], self.size)

    def sw(self, sub):
        return tw(sub, self.size)

    def band(self, i, j=None, order=None, color="rgba(242,196,109,.17)"):
        j = i if j is None else j
        self.inner.append(f'<div{bi("fade", order)} style="position:absolute;left:{self.PX - 12}px;top:{self.PT + self.bar + i * self.lp:.0f}px;width:{self.w - 2 * self.PX + 24}px;height:{(j - i + 1) * self.lp:.0f}px;background:{color};border-radius:8px"></div>')

    def html(self):
        o = [f'<div id="{self.tid}"{self.attrs} style="position:absolute;left:{self.x}px;top:{self.y}px;width:{self.w}px;height:{self.h}px;background:{T_BG};border-radius:18px;padding:{self.PT}px {self.PX}px;font-family:{MONO};font-variant-ligatures:none;overflow:hidden;box-shadow:{self.shadow}">']
        if self.bar:
            o.append('<div style="display:flex;flex-direction:row;gap:10px;height:16px;margin-bottom:20px">'
                     + "".join(f'<div style="width:16px;height:16px;border-radius:8px;background:{c}"></div>' for c in ("#F28B82", "#F2C46D", "#7FD18B")) + '</div>')
        o += self.inner
        for kind, _, h, col in self.rows:
            wt = "font-weight:700;" if kind in ("$", "c") else ""
            o.append(p(f"position:relative;font-size:{self.size}px;line-height:{self.lp:.0f}px;height:{self.lp:.0f}px;white-space:pre;{wt}color:{col}", h))
        o.append('</div>')
        return "".join(o)

    # highlight helpers in slide coordinates
    def run_line(self, order, i, j=None):
        j = i if j is None else j
        return run(order, self.x + 10, self.top(i), self.w - 20, (j - i + 1) * self.lp)

    def lspot(self, order, i, j=None, bar=OR):
        j = i if j is None else j
        return lspot(order, self.x, self.y, self.w, self.h, self.top(i), (j - i + 1) * self.lp, bg=T_BG, bar=bar)

    def under(self, order, i, sub, color=OR):
        x = self.sx(i, sub)
        return underline(order, x, x + self.sw(sub), self.top(i) + self.lp - 4, color)

    def ring(self, order, i, sub, color=RED, pad=8):
        """A pen box tight around sub. ring() would run over the lines above and below."""
        x = self.sx(i, sub)
        return pen_box(order, round(x - pad), round(self.top(i) + 2), round(self.sw(sub) + 2 * pad), self.lp - 4, color, 4)


def tag(t, i, text, color, order=None, at=None, gap=44):
    """A pill on terminal line i: dot right after the text, a short leader, then the words."""
    x0 = at if at is not None else t.end(i)
    cy = t.cy(i)
    pw = tw(text, 23, mono=False) + 30
    px = x0 + gap
    if px + pw > t.x + t.w - 14:
        WARN.append(f"{t.tid}: tag '{text}' ends at {px + pw:.0f}, terminal ends {t.x + t.w}")
    lc = {BL: "#6F9BF5", GR: "#5CC287", OR: "#E3A84A", RED: "#F07A72", GRAY: "#9AA3B5", PUR: "#A78BF2"}.get(color, color)
    return [f'<div{bi("fade", order)} style="position:absolute;left:{x0 + 12:.0f}px;top:{cy - 5:.0f}px;width:{gap - 12:.0f}px;height:10px">'
            f'<div style="position:absolute;left:0;top:0;width:10px;height:10px;border-radius:5px;background:{lc}"></div>'
            f'<div style="position:absolute;left:10px;top:4px;width:{gap - 22:.0f}px;height:2px;background:{lc}"></div></div>',
            p(f"position:absolute;left:{px:.0f}px;top:{cy - 20:.0f}px;height:40px;padding:0 15px;border-radius:10px;background:{color};font-family:{SANS};font-size:23px;font-weight:700;line-height:40px;color:#FFFFFF;white-space:nowrap", e(text), bi("pop", order))]


# ---------- GitHub page, drawn again (simplified) ----------
def browser(x, y, w, h, url, inner, bid, attrs="", shadow=SH_HERO):
    """Inner HTML is placed with absolute positions inside the page area (below the 52px address bar)."""
    if x + w > 1824:
        WARN.append(f"{bid}: browser right edge {x + w}")
    return (f'<div id="{bid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;overflow:hidden;box-shadow:{shadow}">'
            '<div style="position:absolute;left:0;top:0;width:100%;height:52px;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
            + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
            + p(f"margin-left:14px;font-family:{SANS};font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", e(url))
            + '</div>'
            f'<div style="position:absolute;left:0;top:52px;width:{w}px;height:{h - 52}px">{inner}</div></div>')


def gbtn(x, y, text, color=GR, size=22, bid=None, ghost=False, attrs=""):
    i = f' id="{bid}"' if bid else ""
    if ghost:
        st = f"color:{INK};background:#F3F2EE;border:1px solid #CFCBC1"
    else:
        st = f"color:#FFFFFF;background:{color}"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;height:{size * 2}px;padding:0 {size}px;border-radius:9px;{st};font-size:{size}px;font-weight:700;"
             f"line-height:{size * 2}px;white-space:nowrap", e(text), i + attrs)


def btn_w(text, size=22):
    return tw(text, size, mono=False) + 2 * size + 2


def pr_top(w, title, num, state="Open", state_color=GR, tab="Files changed"):
    """PR title, state badge and the tab row of a PR page."""
    o = [p(f"position:absolute;left:32px;top:22px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(title) + f' <span style="color:{GRAY};font-weight:500">#{num}</span>'),
         p(f"position:absolute;left:32px;top:76px;height:36px;padding:0 16px;border-radius:18px;background:{state_color};font-size:20px;font-weight:700;line-height:36px;color:#FFFFFF;white-space:nowrap", e(state))]
    tx_ = 32
    tabs = []
    for t in ("Conversation", "Commits", "Checks", "Files changed"):
        on = t == tab
        tabs.append(p(f"position:absolute;left:{tx_}px;top:132px;font-size:21px;font-weight:{700 if on else 500};color:{INK if on else SUB};white-space:nowrap;"
                      + (f"border-bottom:4px solid {OR};padding-bottom:10px" if on else ""), e(t), f' id="tab-{t.split()[0].lower()}"'))
        tx_ += tw(t, 21, mono=False) + 44
    o += tabs
    o.append(f'<div style="position:absolute;left:0;top:176px;width:{w}px;height:1px;background:#D8D5CC"></div>')
    return o


DIFF_RULES = [(7, " ", "- [kim](kim.md)"), (8, " ", "- [lee](lee.md)"), (9, " ", "- [park](park.md)"), (10, "+", ""), (11, "+", "## 모임 규칙"), (12, "+", ""),
              (13, "+", "- 모임은 매주 화요일 저녁 8시예요."), (14, "+", "- 늦으면 단톡방에 먼져 알려요."), (15, "+", "- 회의록은 돌아가며 써요.")]


NUMW = 96   # line-number column; the hover + sits at its left end, clear of the number


def diff_rows(x, y, w, rows, rh=44, size=22, sel=(), hl=None):
    """GitHub's diff table: line number, +, text. sel: line numbers drawn as selected (yellow)."""
    o = [p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:44px;background:#F3F2EE;border:1px solid #D8D5CC;border-radius:8px 8px 0 0;"
           f"font-family:{MONO};font-size:20px;font-weight:700;line-height:44px;padding:0 16px;color:{INK};white-space:nowrap", "README.md")]
    y0 = y + 44
    for k, (n, mark_, t) in enumerate(rows):
        yy = y0 + k * rh
        add = mark_ == "+"
        bgc = "#FFF5C2" if n in sel else ("#E6FFEC" if add else "#FFFFFF")
        nbg = "#FFE58A" if n in sel else ("#CCFFD8" if add else "#F7F6F2")
        o.append(f'<div id="ln-{n}" style="position:absolute;left:{x}px;top:{yy}px;width:{w}px;height:{rh}px;background:{bgc};border-left:1px solid #D8D5CC;border-right:1px solid #D8D5CC"></div>')
        o.append(p(f"position:absolute;left:{x}px;top:{yy}px;width:{NUMW}px;height:{rh}px;background:{nbg};font-family:{MONO};font-size:{size - 2}px;line-height:{rh}px;text-align:right;padding-right:14px;color:{GRAY}", str(n), f' id="num-{n}"'))
        o.append(p(f"position:absolute;left:{x + NUMW + 16}px;top:{yy}px;height:{rh}px;font-family:{MONO};font-size:{size}px;line-height:{rh}px;white-space:pre;color:{INK}",
                   (f'<span style="color:{GR}">+</span>' if add else " ") + " " + (hl.get(n, e(t)) if hl else e(t))))
    o.append(f'<div style="position:absolute;left:{x}px;top:{y0 + len(rows) * rh}px;width:{w}px;height:1px;background:#D8D5CC"></div>')
    return o, y0


def plus_btn(x, y, bid="plus", attrs=""):
    """The blue + that shows on the hovered line of Files changed."""
    return p(f"position:absolute;left:{x}px;top:{y}px;width:30px;height:30px;border-radius:7px;background:#2F6FEB;color:#FFFFFF;font-size:24px;font-weight:700;line-height:28px;text-align:center",
             "+", f' id="{bid}"' + attrs)


def comment_box(x, y, w, head_, body_lines, buttons, bid="cbox", attrs="", body_size=22, mono_body=False):
    rh = round(body_size * 1.5)
    h = 56 + len(body_lines) * rh + 30 + 60
    fam = f"font-family:{MONO};" if mono_body else ""
    o = [f'<div id="{bid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border:1px solid #C9C5BB;border-radius:10px;box-shadow:0 6px 18px rgba(29,35,48,.10)">',
         p(f"position:absolute;left:20px;top:14px;font-size:19px;font-weight:700;color:{SUB};white-space:nowrap", head_),
         f'<div style="position:absolute;left:20px;top:50px;width:{w - 40}px;height:{len(body_lines) * rh + 20}px;border:1px solid #D8D5CC;border-radius:8px;background:#FBFAF7;padding:10px 14px">'
         + "".join(p(f"{fam}font-size:{body_size}px;line-height:{rh}px;height:{rh}px;white-space:pre;color:{INK}", s) for s in body_lines) + '</div>']
    bt = []
    for t, kind in buttons:
        st = f"color:{INK};background:#F3F2EE;border:1px solid #CFCBC1" if kind == "ghost" else f"color:#FFFFFF;background:{GR}"
        bt.append(p(f"height:38px;padding:0 19px;border-radius:9px;{st};font-size:19px;font-weight:700;line-height:38px;white-space:nowrap", e(t), f' id="{bid}-{t.split()[0].lower()}"'))
    o.append(f'<div style="position:absolute;right:20px;top:{h - 58}px;display:flex;flex-direction:row;gap:14px">' + "".join(bt) + '</div>')
    o.append('</div>')
    return "".join(o), h


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 13강</p>',
       f'<h1{SLAM(1)} style="font-size:104px;font-weight:900;line-height:1.15;color:#F6F5F1">코드 리뷰와<br>PR 병합</h1>',
       '<p style="font-size:40px;line-height:1.45;color:#BFC6D4">합치기 전에 한 사람이 더 봐요.<br>댓글, 제안, 승인, 그리고 merge</p>']
CV = Term([("$", P_TI, "gh pr review 4 --approve"), ("g", run_out("gh pr review 4 --approve")[0]), ("$", P_TI, "gh pr merge 4 --merge"), ("g", run_out("gh pr merge 4 --merge")[0])],
          860, 330, size=24, tid="cov-term")
CV.shadow = "none"
cov.append(CV.html().replace(f"background:{T_BG}", "background:#262D3A", 1))
cov.append(who_pill(860, 270, "lee", "lee가 승인"))
cov.append(who_pill(1030, 270, "kim", "kim이 merge"))
cov.append(shine(2, "cov-term"))
W("cover", cov, "PR을 합치기 전에 다른 사람이 한 번 읽고 승인하는 흐름을 다루는 챕터예요. 6강에서 팀 레포를 만들고 11강에서 gh pr merge 2 --merge로 리뷰 없이 바로 합쳤어요. 이번에는 그 사이에 리뷰를 끼워요. 레포는 6강의 kim/team-intro, PR을 여는 사람은 kim, 리뷰하는 사람은 lee예요. 오른쪽 터미널 두 줄이 이번 자료의 끝 장면이에요. 터미널 출력은 tools/demo.sh로 실제 gh 2.89.0과 git 2.43을 연습용 GitHub(tools/mock_github.py)에 붙여 실행한 결과예요.", ("intro", "들어가기"))

ORDER.append("toc")   # written last, after page numbers are known

# ---------- why: merged without a look ----------
o = [sec("why")] + head("들어가기", "아무도 안 보고 합쳤더니 main에 고장 난 링크가 들어갔어요", INK)
MERGE3 = run_out("gh pr merge 3 --merge")[0]
GREP3 = run_out('grep -n "park" README.md')[0]
LOG3 = run_out("git log --oneline", "kim")
T = Term([("$", P_TI, "gh pr merge 3 --merge"), ("g", MERGE3), ("$", P_TI, "git pull origin main"), ("d", "…"), ("$", P_TI, 'grep -n "park" README.md'), ("o", GREP3)],
         L, 230, size=28, tid="t-why", w=1560)
o.append(who_pill(L, 182, "kim", "kim의 터미널"))
o.append(T.html())
o += tag(T, 1, "park의 PR #3, 리뷰 없이", GRAY, order=None)
o.append(T.ring(1, 5, "prak.md", RED, pad=4))
o.append(shake(2, "t-why"))
o.append(lab(T.sx(5, "prak.md") - 10, T.top(5) + T.lp + 26, "park.md인데 글자 두 개가 바뀌었어요", RED, 28, order=1, at=DELAY(300)))
# satellite: lee has to fix main afterwards
S = Term([("$", P_TI, "git log --oneline -3")] + [("o", l) for l in LOG3[:3]], 900, 640, size=22, tid="t-fix", shadow=SH_SAT,
         attrs=SLIDE(3, 0, 60))
S.band(1, order=3, color="rgba(255,156,148,.16)")
o.append(S.html())
o.append(who_pill(900, 592, "lee", "lee가 main에서 고친 커밋", order=3))
o.append(caption("PR을 연 park도, 합친 kim도 README를 다시 읽지 않았어요.", 930, order=4, w=840))
W("why", o, "리뷰 없이 합치면 작은 실수가 그대로 main에 들어가요. park이 README에 팀원 링크를 달면서 park.md를 prak.md로 잘못 적었어요. kim은 11강에서처럼 gh pr merge 3 --merge로 바로 합쳤고, git pull 뒤 grep으로 찾아보니 링크가 틀려 있어요. GitHub에서 이 링크를 누르면 없는 파일이라 열리지 않아요. 결국 lee가 main에서 fix 커밋을 하나 더 만들었어요. 학생들에게 물어보세요. 합치기 전에 누가 무엇을 봤으면 막을 수 있었을까요? 터미널 출력은 tools/demo.sh에서 실제로 실행한 결과예요. git pull 출력은 …로 줄였어요.")

# ---------- map: the review loop ----------
o = [sec("map")] + head("들어가기", "리뷰가 끼면 PR은 이렇게 한 바퀴 돌아요", INK)
NODES = [("open", 150, 330, "PR 열기", "kim", "gh pr create"), ("ask", 560, 330, "리뷰어 지정", "kim", "--reviewer lee"),
         ("review", 970, 330, "리뷰 남기기", "lee", "댓글 · 제안"), ("fix", 970, 640, "고쳐서 push", "kim", "같은 이름표"),
         ("again", 560, 640, "다시 요청", "kim", "↻"), ("ok", 1380, 330, "승인", "lee", "Approve"), ("merge", 1380, 640, "합치기", "kim", "gh pr merge")]
NW, NH = 330, 150
pos = {}
for k, (nid, x, y, t, who, sub) in enumerate(NODES):
    pos[nid] = (x, y)
    c = WHO[who]
    o.append(f'<div id="nd-{nid}" style="position:absolute;left:{x}px;top:{y}px;width:{NW}px;height:{NH}px;border-radius:18px;background:#FFFFFF;border:3px solid {c};box-shadow:0 8px 22px rgba(29,35,48,.08)">'
             + p(f"position:absolute;left:24px;top:20px;font-size:34px;font-weight:700;color:{INK};white-space:nowrap", e(t))
             + p(f"position:absolute;left:24px;top:78px;font-family:{MONO};font-size:24px;font-weight:700;color:{c};white-space:nowrap", sync_icon(30, c) if sub == "↻" else e(sub))
             + p(f"position:absolute;right:20px;top:20px;height:32px;padding:0 12px;border-radius:16px;background:{c};font-size:19px;font-weight:700;line-height:32px;color:#FFFFFF", who)
             + '</div>')
MID = lambda nid, dx=0, dy=0: (pos[nid][0] + NW / 2 + dx, pos[nid][1] + NH / 2 + dy)
o.append(path_svg(f"M{150 + NW},{405} L{556},{405}", GRAY, width=4))
o.append(path_svg(f"M{560 + NW},{405} L{966},{405}", GRAY, width=4))
o.append(path_svg(f"M{1135},{480} L{1135},{636}", RED, width=5, order=1, pid="mv-fix"))
o.append(path_svg(f"M{970},{715} L{560 + NW + 4},{715}", RED, width=5, order=1, pid="mv-again"))
o.append(path_svg(f"M{725},{640} C{725},{560} {980},{560} {1010},{484}", RED, width=5, order=1, pid="mv-back"))
o.append(lab(1160, 528, "Request changes", RED, 26, order=1, mono=True))
o.append(path_svg(f"M{970 + NW},{405} L{1376},{405}", GR, width=5, order=2, pid="mv-ok"))
o.append(path_svg(f"M{1545},{480} L{1545},{636}", GR, width=5, order=2, pid="mv-merge"))
o.append(lab(1570, 528, "Approve 뒤", GR, 26, order=2))
o.append(f'<div{PATH(2, "mv-ok", 1100)} style="position:absolute;left:{1376 - 15}px;top:{405 - 15}px;width:30px;height:30px;border-radius:50%;background:{GR};border:5px solid #FFFFFF;box-shadow:0 4px 12px rgba(29,35,48,.3)"></div>')
o.append(f'<div{PATH(1, "mv-fix", 900)} style="position:absolute;left:{1135 - 15}px;top:{636 - 15}px;width:30px;height:30px;border-radius:50%;background:{RED};border:5px solid #FFFFFF;box-shadow:0 4px 12px rgba(29,35,48,.3)"></div>')
o.append(lab(L, 860, "고칠 게 있으면 빨간 고리를 한 번 더 돌아요. 11강에서는 첫 칸에서 바로 합치기로 갔어요.", SUB, 30, w=1500))
W("map", o, "리뷰가 끼면 PR은 열기, 리뷰어 지정, 리뷰, 승인, 합치기 순서로 가요. 고칠 게 있으면 lee가 Request changes를 누르고, kim은 같은 이름표에 커밋을 더 올린 뒤 다시 리뷰를 요청해요. 이 빨간 고리는 고칠 게 없어질 때까지 몇 번이든 돌 수 있어요. 파란 칸은 kim, 초록 칸은 lee가 하는 일이에요. 11강에서는 PR 열기 다음에 바로 합치기였다는 것을 짚어 주세요. 이 자료의 1~3파트가 이 그림의 칸 순서와 같아요.")

# ---------- part 1: ask for a review ----------
EB1 = "1. 리뷰 요청하기"
o = [sec("pr-open")] + head(EB1, "PR을 열 때 리뷰어를 같이 적어요", KIM)
o.append(progress(1))
PUSH = run_out("git push origin feature/meeting-rules", "kim", 0)
CREATE = run_out('gh pr create --title "docs: 모임 규칙 추가" --body "README에 모임 규칙 세 줄을 적었어요" --reviewer lee')
VIEW4 = run_out("gh pr view 4", "kim", 0)
T = Term([("$", P_TI, "git push origin feature/meeting-rules"), ("d", "…"), ("o", PUSH[-1]),
          ("$", P_TI, 'gh pr create --title "docs: 모임 규칙 추가" \\'), ("c", '    --body "README에 모임 규칙 세 줄을 적었어요" \\'), ("c", "    --reviewer lee"),
          ("o", CREATE[0]), ("$", P_TI, "gh pr view 4"), ("o", VIEW4[0]), ("d", "…"), ("o", VIEW4[3])],
         L, 224, size=31, tid="t-open", room=20)
o.append(T.html())
o.append(T.under(1, 5, "--reviewer lee", OR))
o += tag(T, 5, "누가 봐 줄지", OR, order=1)
o.append(T.lspot(2, 10))
o += tag(T, 10, "lee에게 요청이 갔어요", GR, order=2)
wb, wy = whybox(["--reviewer는 PR을 열면서 리뷰어를 지정해요.", "lee의 gh pr status와 GitHub 알림에 이 PR이 떠요."], order=3)
o.append(wb)
W("pr-open", o, "PR을 만들 때 --reviewer lee를 붙이면 lee에게 리뷰 요청이 같이 가요. 브랜치(이름표)를 먼저 push하고 PR을 여는 순서는 11강과 같아요. gh pr view 4의 Reviewers 줄에 lee (Requested)가 보여요. 아직 아무 의견도 없다는 뜻이에요. 왜 사람을 지정할까요? 지정하지 않으면 누가 봐야 하는지 아무도 몰라서 결국 아무도 안 봐요. 리뷰어는 이 레포에 쓰기 권한이 있는 협업자(6강에서 초대)여야 해요. 화면 폭 때문에 gh pr create는 역슬래시(\\)로 세 줄에 나눠 적었어요. 한 줄로 쳐도 같아요. 출력은 tools/demo.sh에서 실제로 실행한 결과이고 push 출력과 gh pr view 가운데 줄은 …로 줄였어요.", ("ask", "1. 리뷰 요청하기"))

# reviewers on the web + what lee sees
o = [sec("reviewers")] + head(EB1, "웹에서는 오른쪽 Reviewers 칸에서 골라요", KIM)
BX, BY, BW, BH = L, 210, 980, 640
inner = pr_top(BW, "docs: 모임 규칙 추가", 4, tab="Conversation")
inner.append(p(f"position:absolute;left:32px;top:206px;width:600px;font-size:22px;line-height:1.5;color:{SUB}", "<b style=\"color:#1D2330\">kim</b> wants to merge 1 commit into <code>main</code> from <code>feature/meeting-rules</code>"))
inner.append(f'<div style="position:absolute;left:32px;top:300px;width:600px;height:150px;border:1px solid #D8D5CC;border-radius:10px">'
             + p(f"position:absolute;left:20px;top:16px;font-size:22px;color:{INK}", "README에 모임 규칙 세 줄을 적었어요") + '</div>')
SBX = 690
inner.append(f'<div style="position:absolute;left:{SBX - 24}px;top:196px;width:1px;height:380px;background:#D8D5CC"></div>')
inner.append(p(f"position:absolute;left:{SBX}px;top:206px;font-size:22px;font-weight:700;color:{INK}", "Reviewers"))
inner.append(p(f"position:absolute;left:{BW - 70}px;top:200px;width:36px;height:36px;font-size:26px;line-height:36px;text-align:center;color:{SUB}", "⚙", ' id="gear"'))
inner.append(p(f"position:absolute;left:{SBX}px;top:250px;font-size:21px;color:{GRAY}", "No reviews"))
inner.append(f'<div id="pick"{bi("rise", 2)} style="position:absolute;left:{SBX - 8}px;top:290px;width:{BW - SBX - 20}px;height:170px;background:#FFFFFF;border:1px solid #C9C5BB;border-radius:10px;box-shadow:0 8px 20px rgba(29,35,48,.12)">'
             + p(f"position:absolute;left:16px;top:12px;font-size:19px;font-weight:700;color:{SUB}", "Reviewers")
             + f'<div id="pick-lee" style="position:absolute;left:8px;top:52px;width:{BW - SBX - 36}px;height:48px;border-radius:8px;background:#EAF5EE"></div>'
             + p(f"position:absolute;left:24px;top:58px;font-size:22px;font-weight:700;color:{LEE}", "✓  lee")
             + p(f"position:absolute;left:24px;top:110px;font-size:22px;color:{INK}", "&#160;&#160;&#160; park") + '</div>')
o.append(browser(BX, BY, BW, BH, "github.com/kim/team-intro/pull/4", "".join(inner), "page"))
o.append(cursor(1, target="gear"))
o.append(cursor(2, target="pick-lee"))
o.append(cursor_off(3))
PSL = run_out("gh pr status", "lee")
REQ = PSL[10][:PSL[10].index("]") + 1] + " …"
# lee's terminal sits beside the page, not on it, so no line runs over the page edge
SX3 = BX + BW + 36
ST = Term([("$", P_TI, "gh pr status"), ("o", PSL[1]), ("d", "…"), ("o", PSL[9]), ("o", REQ)], SX3, 400, size=21, tid="t-status", shadow=SH_SAT, attrs=SLIDE(3, 60, 0))
o.append(ST.html())
o.append(who_pill(SX3, 352, "lee", "lee의 터미널", order=3))
o.append(ST.lspot(4, 3, 4, bar=GR))
o.append(lab(SX3, ST.y + ST.h + 36, "kim이 웹에서 고르든 --reviewer로 적든,<br>lee 쪽에는 같은 요청이 떠요.", INK, 30, w=1824 - SX3, order=4))
W("reviewers", o, "PR 화면 오른쪽 Reviewers 옆 톱니를 눌러 리뷰어를 고를 수 있어요. 앞 장의 --reviewer와 같은 일이에요. PR을 이미 만든 뒤라면 gh pr edit 4 --add-reviewer lee로도 돼요. 리뷰를 부탁받은 lee는 gh pr status를 치면 맨 아래 Requesting a code review from you 밑에 이 PR이 보여요. GitHub 알림과 메일로도 와요. PR을 연 사람은 자기 PR의 리뷰어가 될 수 없어서 목록에 kim이 없어요. 브라우저 화면은 실제 GitHub PR 화면을 단순하게 다시 그린 그림이에요. gh pr status 출력은 tools/demo.sh에서 lee 계정으로 실제로 실행한 결과이고 가운데 줄은 …로 줄였어요.")

# ---------- part 2: leave a review ----------
EB2 = "2. 리뷰 남기기"
PX_, PY_, PW_, PH_ = L, 200, 1300, 800
o = [sec("files")] + head(EB2, "Files changed 탭에서 줄 위의 +를 눌러 댓글을 달아요", LEE)
o.append(progress(2))
inner = pr_top(PW_, "docs: 모임 규칙 추가", 4)
FROWS = DIFF_RULES[2:8]   # lines 9-14: the comment box opens right under 14
drows, dy0 = diff_rows(32, 200, PW_ - 64, FROWS)
inner += drows
ROW14 = dy0 + [n for n, _, _ in FROWS].index(14) * 44
inner.append(plus_btn(38, ROW14 + 7, attrs=bi("pop", 1)))
cb, ch = comment_box(32, ROW14 + 48, PW_ - 64, "lee · 14번 줄", ["먼져가 아니라 먼저예요."], [("Cancel", "ghost"), ("Comment", "ghost"), ("Start a review", "green")], attrs=bi("rise", 2))
inner.append(cb)
o.append(browser(PX_, PY_, PW_, PH_, "github.com/kim/team-intro/pull/4/files", "".join(inner), "page"))
o.append(cursor(1, PX_ + 53, PY_ + 52 + ROW14 + 22))
o.append(cursor_off(2))
o.append(lab(1440, 260, "한 줄 댓글", LEE, 34))
o.append(lab(1440, 312, "줄에 마우스를 올리면<br>파란 +가 나와요", SUB, 26, w=380))
o.append(lab(1440, 470, "Comment", INK, 28, mono=True, order=3))
o.append(lab(1440, 510, "바로 하나 올려요", SUB, 26, order=3))
o.append(lab(1440, 580, "Start a review", GR, 28, mono=True, order=3))
o.append(lab(1440, 620, "모아 뒀다가<br>한 번에 보내요", SUB, 26, w=380, order=3))
W("files", o, "리뷰는 PR의 Files changed 탭에서 바뀐 줄을 보며 해요. 초록 줄이 이번 PR에서 더한 줄이에요. 14번 줄에 마우스를 올리면 줄 번호 옆에 파란 +가 생기고, 누르면 그 줄 바로 아래에 댓글 칸이 열려요. Comment를 누르면 댓글이 바로 하나 올라가고, Start a review는 댓글을 모아 두었다가 마지막에 한 번에 보내요. 여러 군데를 볼 때는 Start a review가 알림이 덜 가요. PR 전체에 다는 댓글과 줄에 다는 댓글이 무엇이 다른지 먼저 물어봐도 좋아요. 줄 댓글은 어디를 말하는지 따로 적지 않아도 돼요. 브라우저 화면은 실제 GitHub Files changed 화면을 단순하게 다시 그린 그림이에요.", ("review", "2. 리뷰 남기기"))

# multi-line
o = [sec("multi")] + head(EB2, "여러 줄에 한 댓글은 첫 줄 번호를 누르고 Shift+클릭해요", LEE)
inner = pr_top(PW_, "docs: 모임 규칙 추가", 4)
MROWS = DIFF_RULES[3:]
drows, dy0 = diff_rows(32, 200, PW_ - 64, MROWS, sel=(13, 14, 15))
inner += drows
RI = {n: k for k, (n, _, _) in enumerate(MROWS)}
ROW15 = dy0 + RI[15] * 44
cb, ch = comment_box(32, ROW15 + 48, PW_ - 64, "lee · 13~15번 줄", ["규칙 끝에 모이는 장소도 한 줄 있으면 좋겠어요.", "처음 오는 사람이 어디로 가야 할지 몰라요."],
                     [("Cancel", "ghost"), ("Start a review", "green")], attrs=bi("rise", 3))
inner.append(cb)
o.append(browser(PX_, PY_, PW_, PH_, "github.com/kim/team-intro/pull/4/files", "".join(inner), "page"))
o.append(cursor(1, PX_ + 32 + 40, PY_ + 52 + dy0 + RI[13] * 44 + 22))
o.append(cursor(2, PX_ + 32 + 40, PY_ + 52 + dy0 + RI[15] * 44 + 22))
o.append(keys(2, 1440, 470, "Shift+클릭", size=28))
o.append(cursor_off(3))
o.append(pen_box(2, PX_ + 32, PY_ + 52 + dy0 + RI[13] * 44, PW_ - 64, 3 * 44, OR, 4))
o.append(lab(1440, 260, "여러 줄 댓글", LEE, 34))
o.append(lab(1440, 312, "1. 첫 줄 번호 13 클릭", SUB, 26, order=1))
o.append(lab(1440, 360, "2. 끝 줄 15에서", SUB, 26, order=2))
o.append(lab(1440, 580, "세 줄이 노랗게 묶이고<br>댓글이 그 아래 열려요", SUB, 26, w=380, order=3))
W("multi", o, "규칙 세 줄 전체에 하는 말은 세 줄을 묶어 한 댓글로 달아요. 첫 줄 번호 13을 누르고, Shift를 누른 채 15를 누르면 세 줄이 노랗게 묶여요. 끌어서 골라도 돼요. 그다음 마지막 줄의 파란 +를 누르면 댓글 칸이 열려요. lee는 규칙에 장소가 빠졌다고 적었어요. 이건 오타처럼 바로 고칠 글자가 아니라 kim이 직접 정해야 하는 내용이라 제안(다음 장)이 아니라 댓글로 남겨요. 브라우저 화면은 실제 GitHub 화면을 단순하게 다시 그린 그림이에요.")

# suggestion
o = [sec("suggestion")] + head(EB2, "고칠 글자가 분명하면 제안(suggestion)으로 남겨요", LEE)
SZ = 30
src = ["```suggestion", "- 늦으면 단톡방에 먼저 알려요.", "```"]
SX0, SY0 = L, 320   # centred between the title and the why box
o.append(lab(SX0, SY0 - 54, "lee가 댓글 칸에 쓴 글", GRAY, 26))
o.append(f'<div id="src" style="position:absolute;left:{SX0}px;top:{SY0}px;width:820px;height:{3 * 48 + 48}px;background:#FFFFFF;border:1px solid #C9C5BB;border-radius:12px;padding:24px 28px">'
         + p(f"font-family:{MONO};font-size:{SZ}px;line-height:48px;color:{PUR};font-weight:700", e(src[0]))
         + p(f"font-family:{MONO};font-size:{SZ}px;line-height:48px;color:{INK};white-space:pre", "- 늦으면 단톡방에 " + f'<span{MARK(1)} style="background:rgba(31,138,76,.22);border-radius:6px">먼저</span>' + " 알려요.")
         + p(f"font-family:{MONO};font-size:{SZ}px;line-height:48px;color:{PUR};font-weight:700", e(src[2])) + '</div>')
o.append(lab(SX0, SY0 + 220, "±가 있는 칸 아이콘을 누르면 그 줄이 이 모양으로 들어와요.<br>한 글자만 고쳐서 Comment를 눌러요.", SUB, 26, w=820))
RX0 = 1000
o.append(lab(RX0, SY0 - 54, "kim이 보는 모양", GRAY, 26, order=2))
o.append(f'<div id="sugg"{bi("rise", 2)} style="position:absolute;left:{RX0}px;top:{SY0}px;width:824px;height:350px;background:#FFFFFF;border:1px solid #C9C5BB;border-radius:12px;box-shadow:{SH_HERO}">'
         + p(f"position:absolute;left:24px;top:16px;font-size:22px;font-weight:700;color:{INK}", "lee <span style=\"font-weight:500;color:#6A7180\">· Suggested change</span>")
         + f'<div style="position:absolute;left:24px;top:64px;width:776px;height:48px;background:#FFEBE9"></div>'
         + p(f"position:absolute;left:36px;top:64px;font-family:{MONO};font-size:26px;line-height:48px;white-space:pre;color:{INK}", f'<span style="color:{RED}">-</span> - 늦으면 단톡방에 <span{MARK(3)} style="background:rgba(163,49,49,.25);border-radius:5px">먼져</span> 알려요.')
         + f'<div style="position:absolute;left:24px;top:112px;width:776px;height:48px;background:#E6FFEC"></div>'
         + p(f"position:absolute;left:36px;top:112px;font-family:{MONO};font-size:26px;line-height:48px;white-space:pre;color:{INK}", f'<span style="color:{GR}">+</span> - 늦으면 단톡방에 <span{MARK(3)} style="background:rgba(31,138,76,.28);border-radius:5px">먼저</span> 알려요.')
         + gbtn(24, 200, "Commit suggestion", GR, 21, bid="btn-commit")
         + gbtn(24 + btn_w("Commit suggestion", 21) + 14, 200, "Add suggestion to batch", GR, 21, ghost=True)
         + p(f"position:absolute;left:24px;top:276px;font-size:21px;color:{SUB}", "kim이 누르면 그대로 커밋이 돼요") + '</div>')
o.append(path_svg(f"M{SX0 + 830},{SY0 + 100} C{SX0 + 870},{SY0 + 100} {RX0 - 50},{SY0 + 110} {RX0 - 8},{SY0 + 110}", GRAY, order=2, width=4))
wb, wy = whybox(["말로 '먼저로 고쳐 주세요'라고 쓰면 kim이 다시 찾아 쳐야 해요.", "제안은 고친 줄 자체라서 kim은 버튼 한 번으로 받아들여요."], order=4)
o.append(wb)
W("suggestion", o, "고칠 글자가 분명하면 말 대신 고친 줄 자체를 제안으로 남겨요. 댓글 칸 위의 제안 아이콘(±가 있는 칸)을 누르면 그 줄이 ```suggestion 블록 안에 들어와요. 블록 안의 글자를 고치고 Comment를 누르면 끝이에요. kim의 화면에는 빨간 줄(지금)과 초록 줄(제안)이 나란히 보이고, Commit suggestion 버튼이 붙어요. 제안은 한두 줄짜리 오타, 이름, 숫자에 잘 맞아요. 장소처럼 kim이 정해야 하는 내용은 앞 장처럼 댓글로 남겨요. 브라우저 화면은 실제 GitHub 화면을 단순하게 다시 그린 그림이에요. 버튼 이름은 GitHub 문서(incorporating feedback)에서 확인했어요.")

# review changes: comment / approve / request changes
o = [sec("review-submit")] + head(EB2, "다 봤으면 Review changes에서 셋 중 하나를 골라 보내요", LEE)
DX, DY, DWW = L, 210, 900
opts = [("Comment", "Submit general feedback without explicit approval.", "물어볼 것만 있어요. 합쳐도 되는지는 아직 말하지 않아요.", GRAY),
        ("Approve", "Submit feedback and approve merging these changes.", "이대로 합쳐도 돼요.", GR),
        ("Request changes", "Submit feedback that must be addressed before merging.", "고친 뒤에 다시 볼게요.", RED)]
d = [f'<div id="dlg" style="position:absolute;left:{DX}px;top:{DY}px;width:{DWW}px;height:700px;background:#FFFFFF;border:1px solid #C9C5BB;border-radius:14px;box-shadow:{SH_HERO}">',
     p(f"position:absolute;left:28px;top:20px;font-size:24px;font-weight:700;color:{INK}", "Finish your review"),
     f'<div style="position:absolute;left:28px;top:70px;width:{DWW - 56}px;height:110px;border:1px solid #D8D5CC;border-radius:8px;background:#FBFAF7">'
     + p(f"position:absolute;left:16px;top:14px;font-size:22px;color:{INK}", "오타 하나와 장소 한 줄을 댓글로 남겼어요") + '</div>']
for i, (t, en, ko, c) in enumerate(opts):
    y = 210 + i * 130
    sel = i == 2
    d.append(f'<div id="opt{i}" style="position:absolute;left:20px;top:{y - 10}px;width:{DWW - 40}px;height:116px"></div>')
    d.append(f'<div style="position:absolute;left:32px;top:{y + 6}px;width:24px;height:24px;border-radius:12px;border:2px solid #8E8A80;background:#FFFFFF">'
             + (f'<div style="position:absolute;left:4px;top:4px;width:12px;height:12px;border-radius:6px;background:{BL}"></div>' if sel else "") + '</div>')
    d.append(p(f"position:absolute;left:72px;top:{y}px;font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(t)))
    d.append(p(f"position:absolute;left:72px;top:{y + 40}px;font-size:19px;color:{GRAY};white-space:nowrap", e(en)))
d.append(gbtn(DWW - 28 - btn_w("Submit review", 22), 620, "Submit review", GR, 22))
d.append('</div>')
o.append("".join(d))
for i, (t, en, ko, c) in enumerate(opts):
    y = DY + 210 + i * 130
    o.append(spot(i + 1, target=f"opt{i}", pad=8, r=12, dim=0.35))
    o.append(lab(1060, y - 4, e(t), c, 32, order=i + 1, mono=True, at=DIM("rv")))
    o.append(lab(1060, y + 44, e(ko), INK, 28, order=i + 1, w=760, at=DIM("rv")))
o.append(spot_off(4))
o.append(caption("lee는 고칠 게 있으니 Request changes를 골랐어요.", 950, order=4, w=1500))
W("review-submit", o, "줄 댓글을 다 달았으면 Files changed 오른쪽 위 Review changes를 눌러 리뷰를 마쳐요. 고를 수 있는 건 셋이에요. Comment는 의견만 남기고 승인도 거절도 하지 않아요. Approve는 이대로 합쳐도 된다는 뜻이에요. Request changes는 고친 뒤에 다시 보겠다는 뜻이고, 4파트의 보호 규칙이 켜져 있으면 이 상태로는 합칠 수 없어요. lee는 오타와 장소 이야기가 있으니 Request changes를 골랐어요. 질문만 하나 있을 때는 셋 중 무엇을 고를지 학생들과 정해 보세요. 답은 Comment예요. PR을 연 사람은 자기 PR에 Approve와 Request changes를 할 수 없어요(GitHub 문서). 대화 상자는 실제 화면을 단순하게 다시 그린 그림이에요. 보기 아래 영어 설명은 GitHub 문서의 뜻에 맞춰 짧게 적어서 실제 화면 문구와 조금 다를 수 있어요.")

# gh pr checkout + gh pr review
o = [sec("gh-review")] + head(EB2, "터미널에서는 gh pr checkout으로 받아 보고 gh pr review로 보내요", LEE)
CO = run_out("gh pr checkout 4")
BR = run_out("git branch", "lee")
TL = run_out("tail -4 README.md")
RV = run_out('gh pr review 4 --request-changes -b "오타 하나와 장소 한 줄을 댓글로 남겼어요"')
T = Term([("$", P_TI, "gh pr checkout 4"), ("d", "…"), ("o", CO[-1]), ("$", P_TI, "git branch")] + [("o", l) for l in BR]
         + [("$", P_TI, "tail -3 README.md")] + [("o", l) for l in TL[1:]]
         + [("$", P_TI, 'gh pr review 4 --request-changes \\'), ("c", '    -b "오타 하나와 장소 한 줄을 댓글로 남겼어요"'), ("y", RV[0])],
         L, 220, size=27, tid="t-rev", w=1728)
o.append(who_pill(L, 172, "lee", "lee의 터미널"))
o.append(T.html())
o.append(T.run_line(1, 0, 2))
o.append(T.run_line(2, 3, 5))
o.append(T.run_line(3, 6, 9))
o.append(T.run_line(4, 10, 12))
o += tag(T, 2, "PR 이름표를 받아서 옮겨 왔어요", GR, order=1)
o += tag(T, 4, "지금 PR #4 이름표", GR, order=2)
o += tag(T, 8, "먼져", RED, order=3, at=T.sx(8, "먼져") + T.sw("먼져 알려요."))
o += tag(T, 12, "kim에게 알림", RED, order=4)
o.append(run_off(5))
wb, wy = whybox(["gh pr checkout 4는 PR의 이름표를 내 컴퓨터로 받아 옮겨 가요.", "눈으로만 읽지 않고 내 컴퓨터에서 직접 열어 보고 돌려 봐요."], order=5)
o.append(wb)
W("gh-review", o, "lee는 웹 대신 터미널로도 리뷰할 수 있어요. gh pr checkout 4는 PR #4의 이름표(feature/meeting-rules)를 받아 와서 그리로 옮겨 가요. 6강의 git fetch로 받아 오고 3강의 git checkout으로 옮겨 가는 일을 한 번에 해요. git branch로 지금 이름표를 보고, 파일을 열거나 프로그램을 직접 돌려 봐요. 코드라면 이 단계에서 실행해 보는 게 리뷰의 절반이에요. 리뷰 결과는 gh pr review로 보내요. --request-changes(-r), --approve(-a), --comment(-c) 중 하나를 고르고 -b로 남길 말을 적어요. 줄마다 다는 댓글과 제안은 gh에 없어서 웹에서 달아요. 출력은 tools/demo.sh에서 lee 계정으로 실제로 실행한 결과예요. tail은 실제로는 -4로 쳤고 빈 줄 하나를 뺐어요. checkout 출력은 …로 줄였어요.")

# ---------- part 3: apply and merge ----------
EB3 = "3. 반영하고 합치기"
VIEW4b = run_out("gh pr view 4", "kim", 1)
o = [sec("kim-read")] + head(EB3, "kim은 gh pr view로 리뷰 결과부터 읽어요", KIM)
o.append(progress(3))
T = Term([("$", P_TI, "gh pr view 4")] + [("o", l) for l in VIEW4b if l != ""], L, 220, size=26, tid="t-read")
o.append(who_pill(L, 172, "kim", "kim의 터미널"))
o.append(T.html())
ri = [r[1] for r in T.rows].index("Reviewers: lee (Changes requested)")
o.append(T.lspot(1, ri, bar=RED))
o += tag(T, ri, "고친 뒤 다시 봐 줄게요", RED, order=1)
ci = next(i for i, r in enumerate(T.rows) if r[1].startswith("lee requested changes"))
o.append(T.lspot(2, ci, ci + 1, bar=RED))
o += tag(T, ci + 1, "리뷰 본문", GRAY, order=2)
o.append(lspot_off(3))
o.append(lab(L, T.y + T.h + 40, "줄 댓글 두 개와 제안은 웹 Files changed와 Conversation 탭에서 봐요.", INK, 30, w=1500, order=3))
W("kim-read", o, "리뷰가 끝나면 kim에게 알림이 가요. gh pr view 4를 치면 Reviewers 줄이 lee (Changes requested)로 바뀌어 있고, 맨 아래에 lee의 리뷰 본문이 보여요. Changes requested는 고친 뒤 다시 보겠다는 뜻이에요. gh pr view는 리뷰 본문만 보여 주고 줄마다 단 댓글은 보여 주지 않아요. 그래서 오타 제안과 장소 댓글은 웹에서 읽어요. 출력은 tools/demo.sh에서 실제로 실행한 결과이고 빈 줄은 뺐어요.", ("apply", "3. 반영하고 합치기"))

# commit suggestion on the web
o = [sec("commit-suggestion")] + head(EB3, "제안은 Commit suggestion을 누르면 그대로 커밋돼요", KIM)
CX, CY = L, 220
o.append(f'<div id="sugg" style="position:absolute;left:{CX}px;top:{CY}px;width:900px;height:270px;background:#FFFFFF;border:1px solid #C9C5BB;border-radius:12px;box-shadow:{SH_HERO}">'
         + p(f"position:absolute;left:24px;top:16px;font-size:22px;font-weight:700;color:{INK}", "lee <span style=\"font-weight:500;color:#6A7180\">· Suggested change</span>")
         + f'<div style="position:absolute;left:24px;top:64px;width:852px;height:48px;background:#FFEBE9"></div>'
         + p(f"position:absolute;left:36px;top:64px;font-family:{MONO};font-size:26px;line-height:48px;white-space:pre;color:{INK}", f'<span style="color:{RED}">-</span> - 늦으면 단톡방에 먼져 알려요.')
         + f'<div style="position:absolute;left:24px;top:112px;width:852px;height:48px;background:#E6FFEC"></div>'
         + p(f"position:absolute;left:36px;top:112px;font-family:{MONO};font-size:26px;line-height:48px;white-space:pre;color:{INK}", f'<span style="color:{GR}">+</span> - 늦으면 단톡방에 먼저 알려요.')
         + gbtn(24, 200, "Commit suggestion", GR, 21, bid="btn-commit") + '</div>')
# the commit dialog opens beside the suggestion (no card sits on another card's edge)
DX2, DW2 = 1036, 788
o.append(f'<div id="cdlg"{bi("rise", 1)} style="position:absolute;left:{DX2}px;top:{CY}px;width:{DW2}px;height:270px;background:#FFFFFF;border:1px solid #C9C5BB;border-radius:12px;box-shadow:{SH_SAT}">'
         + p(f"position:absolute;left:24px;top:18px;font-size:21px;font-weight:700;color:{SUB}", "Commit message")
         + f'<div style="position:absolute;left:24px;top:58px;width:{DW2 - 48}px;height:52px;border:2px solid {BL};border-radius:8px"></div>'
         + p(f"position:absolute;left:40px;top:58px;font-family:{MONO};font-size:24px;line-height:52px;color:{INK};white-space:nowrap", "fix: 먼져를 먼저로 고치기")
         + p(f"position:absolute;left:24px;top:128px;font-size:19px;color:{GRAY}", "Co-authored-by: lee")
         + f'<div style="position:absolute;right:24px;top:196px">' + p(f"height:42px;padding:0 21px;border-radius:9px;color:#FFFFFF;background:{GR};font-size:21px;font-weight:700;line-height:42px;white-space:nowrap", "Commit changes", ' id="btn-changes"') + '</div></div>')
o.append(path_svg(f"M{CX + 24 + btn_w('Commit suggestion', 21) + 16},{CY + 221} C{CX + 520},{CY + 221} {DX2 - 90},{CY + 135} {DX2 - 12},{CY + 135}", GRAY, order=1, width=4))
o.append(cursor(1, target="btn-commit"))
o.append(cursor(2, target="btn-changes"))
o.append(cursor_off(3))
LOGS = run_out("git log --oneline -4", "kim", 0, path=P_TI)
LOG3b = run_out("git log --oneline -3", "kim")
PL = run_out("git pull origin feature/meeting-rules", "kim", 0, path=P_TI)
S = Term([("$", P_TI, "git pull origin feature/meeting-rules"), ("d", "…"), ("$", P_TI, "git log --oneline -3")] + [("o", l) for l in LOG3b],
         L, 600, size=26, tid="t-sugg", shadow=SH_SAT, attrs=SLIDE(3, 0, 60), bar=False)
o.append(S.html())
o.append(who_pill(L, 552, "kim", "kim의 터미널", order=3))
o.append(S.lspot(4, 3, bar=GR))
o.append(lab(DX2, CY + 300, "GitHub이 PR 이름표에 커밋을 하나 더 올렸어요", INK, 28, w=DW2, order=2, at=DELAY(400)))
W("commit-suggestion", o, "kim은 제안 아래 Commit suggestion을 누르고 커밋 메시지를 적은 뒤 Commit changes를 눌러요. GitHub이 PR의 이름표(feature/meeting-rules)에 커밋을 하나 만들어요. 제안을 남긴 lee는 Co-authored-by로 함께 쓴 사람에 들어가요. 제안이 여러 개면 Add suggestion to batch로 모았다가 한 커밋으로 넣어요. 중요한 점은 이 커밋이 GitHub에만 있고 kim의 컴퓨터에는 아직 없다는 거예요. 그래서 kim은 git pull origin feature/meeting-rules로 먼저 받아 와요. 그러지 않으면 4파트 첫 장처럼 push가 거절돼요. 웹 화면은 실제 GitHub 화면을 단순하게 다시 그린 그림이에요. 터미널 출력은 tools/demo.sh에서 실제로 실행한 결과예요. 데모에서는 웹 커밋을 따로 만든 clone에서 같은 모양(작성자 kim, Co-authored-by: lee)으로 push했어요.")

# push to the same branch updates the PR
o = [sec("push-update")] + head(EB3, "같은 이름표에 커밋을 더 push하면 PR이 따라 바뀌어요", KIM)
DF = run_out("git diff", "kim", 1)
CM = run_out("git add README.md && git commit -m 'docs: 모임 장소 추가'", "kim", 1)
PS = run_out("git push origin feature/meeting-rules", "kim", 1, path=P_TI)
T = Term([("$", P_TI, "echo '- 장소는 온라인 회의방이에요.' >> README.md"), ("$", P_TI, "git add README.md"), ("$", P_TI, "git commit -m 'docs: 모임 장소 추가'"), ("o", CM[0]),
          ("$", P_TI, "git push origin feature/meeting-rules"), ("d", "…"), ("o", PS[-2]), ("o", PS[-1])],
         L, 220, size=24, tid="t-push", w=1460)
o.append(T.html())
o.append(T.under(1, 4, "feature/meeting-rules", BL))
o += tag(T, 7, "PR을 새로 만들지 않아요", BL, order=2)
o.append(pulse(2, "t-push"))
# satellite: the PR's commit list
inner = pr_top(760, "docs: 모임 규칙 추가", 4, tab="Commits")
for i, (h_, m_, who) in enumerate([(LOGS[2][:7], "docs: 모임 규칙 추가", "kim"), (LOGS[1][:7], "fix: 먼져를 먼저로 고치기", "kim · lee"), (LOGS[0][:7], "docs: 모임 장소 추가", "kim")]):
    yy = 186 + i * 58
    new = i == 2
    inner.append(f'<div{bi("rise", 3) if new else ""} style="position:absolute;left:28px;top:{yy}px;width:704px;height:52px;border:1px solid #D8D5CC;border-radius:8px;background:{"#EEF3FD" if new else "#FFFFFF"}">'
                 + p(f"position:absolute;left:18px;top:0;font-size:22px;font-weight:700;line-height:50px;color:{INK};white-space:nowrap", e(m_))
                 + p(f"position:absolute;right:18px;top:0;font-family:{MONO};font-size:19px;line-height:50px;color:{GRAY}", e(h_)) + '</div>')
o.append(browser(1060, 610, 764, 420, "github.com/kim/team-intro/pull/4/commits", "".join(inner), "page", attrs=SLIDE(3, 60, 0), shadow=SH_SAT))
wb, wy = whybox(["PR은 '이 이름표를 main에 합쳐 달라'는 요청이에요.", "이름표가 앞으로 가면 PR도 같이 가요."], order=4)
o.append(wb)
W("push-update", o, "lee가 댓글로 남긴 장소 한 줄은 kim이 직접 고쳐서 같은 이름표에 push해요. 3강에서 배운 이름표(브랜치)는 커밋을 올릴 때마다 앞으로 가고, PR은 그 이름표를 가리키니 새 커밋이 PR에 저절로 붙어요. 새 PR을 만들 필요가 없어요. 학생들이 자주 묻는 질문이에요. 고친 걸 PR로 또 올려야 하나요? 아니요, 같은 이름표에 push하면 돼요. 오른쪽 Commits 탭에 커밋 세 개가 쌓였어요. 첫째는 kim, 둘째는 웹에서 받아들인 제안, 셋째가 방금 push한 커밋이에요. 터미널 출력은 tools/demo.sh에서 실제로 실행한 결과이고 push 출력 가운데는 …로 줄였어요. 데모에서는 add와 commit을 &&로 이어 한 번에 쳤어요. Commits 탭은 실제 화면을 단순하게 다시 그린 그림이에요.")

# re-request + resolve
o = [sec("rerequest")] + head(EB3, "고쳤으면 대화를 닫고 다시 리뷰를 요청해요", KIM)
BW2 = 1300
inner = pr_top(BW2, "docs: 모임 규칙 추가", 4, tab="Conversation")
inner.append(f'<div style="position:absolute;left:32px;top:200px;width:760px;height:300px;border:1px solid #D8D5CC;border-radius:10px">'
             + p(f"position:absolute;left:20px;top:14px;font-family:{MONO};font-size:19px;color:{GRAY}", "README.md · 13~15번 줄")
             + p(f"position:absolute;left:20px;top:54px;font-size:22px;font-weight:700;color:{LEE}", "lee")
             + p(f"position:absolute;left:20px;top:90px;font-size:22px;line-height:1.5;color:{INK};width:700px", "규칙 끝에 모이는 장소도 한 줄 있으면 좋겠어요.")
             + p(f"position:absolute;left:20px;top:150px;font-size:22px;font-weight:700;color:{KIM}", "kim")
             + p(f"position:absolute;left:20px;top:186px;font-size:22px;color:{INK}", f"{LOGS[0][:7]}에서 '온라인 회의방'으로 넣었어요.")
             + gbtn(20, 236, "Resolve conversation", GR, 19, ghost=True, bid="btn-resolve") + '</div>')
SX2 = 840
inner.append(f'<div style="position:absolute;left:{SX2 - 22}px;top:190px;width:1px;height:330px;background:#D8D5CC"></div>')
inner.append(p(f"position:absolute;left:{SX2}px;top:200px;font-size:22px;font-weight:700;color:{INK}", "Reviewers"))
inner.append(p(f"position:absolute;left:{SX2}px;top:250px;font-size:22px;font-weight:700;color:{LEE}", "lee"))
inner.append(p(f"position:absolute;left:{SX2 + 70}px;top:250px;font-size:20px;color:{RED};white-space:nowrap", "Changes requested", ' id="rv-state"'))
inner.append(p(f"position:absolute;left:{BW2 - 80}px;top:244px;width:40px;height:40px;font-size:28px;line-height:40px;text-align:center;color:{SUB}", sync_icon(28, SUB), ' id="btn-rereq"'))
o.append(browser(L, 210, BW2, 620, "github.com/kim/team-intro/pull/4", "".join(inner), "page"))
o.append(cursor(1, target="btn-resolve"))
o.append(cursor(2, target="btn-rereq"))
o.append(grow(2, "btn-rereq"))
o.append(cursor_off(3))
o.append(lab(1440, 260, "① Resolve conversation", GR, 28, order=1))
o.append(lab(1440, 302, "이 의견은 처리했어요", SUB, 26, order=1))
o.append(lab(1440, 400, "② 리뷰어 옆 " + sync_icon(28, BL), BL, 28, order=2))
o.append(lab(1440, 442, "lee에게 다시 알림", SUB, 26, order=2))
o.append(lab(L, 880, "답글에 무엇을 어떻게 고쳤는지 한 줄 남기면 lee가 바뀐 곳만 다시 보면 돼요.", INK, 30, w=1500, order=3))
W("rerequest", o, "고친 다음에는 lee에게 다 고쳤다고 알려요. 의견마다 어디서 어떻게 고쳤는지 답글을 달고, Resolve conversation을 눌러 대화를 접어요. PR을 연 사람이나 쓰기 권한이 있는 사람이 누를 수 있어요. 그다음 오른쪽 Reviewers에서 lee 옆의 다시 요청 아이콘(화살표가 도는 모양)을 누르면 lee에게 다시 리뷰 요청이 가요. 이 아이콘에는 글자가 없어서 처음엔 찾기 어려워요. gh로는 gh pr edit 4 --add-reviewer lee를 다시 쳐도 돼요. 브라우저 화면은 실제 GitHub 화면을 단순하게 다시 그린 그림이에요. 아이콘 위치는 GitHub 문서(incorporating feedback)의 설명을 따랐어요.")

# approve
o = [sec("approve")] + head(EB3, "lee가 다시 보고 승인하면 Reviewers가 Approved로 바뀌어요", KIM)
PL2 = run_out("git pull origin feature/meeting-rules", "lee")
AP = run_out("gh pr review 4 --approve")
VIEW4c = run_out("gh pr view 4", "kim", 2)
T = Term([("$", P_TI, "git pull origin feature/meeting-rules"), ("d", "…"), ("o", PL2[-2]), ("$", P_TI, "gh pr review 4 --approve"), ("g", AP[0])],
         L, 230, size=28, tid="t-ap", room=20)
o.append(who_pill(L, 182, "lee", "lee의 터미널"))
o.append(T.html())
o.append(T.run_line(1, 0, 2))
o += tag(T, 2, "바뀐 두 커밋을 받아 확인", GR, order=1)
o.append(T.run_line(2, 3, 4))
o.append(run_off(3))
S = Term([("$", P_TI, "gh pr view 4"), ("o", VIEW4c[0]), ("o", VIEW4c[1]), ("o", "Reviewers: lee (Approved)", f'Reviewers: lee (<span id="rv" data-start="Changes requested" style="color:#7FD18B;font-weight:700">Approved</span>)')],
         L, 640, size=22, tid="t-view", shadow=SH_SAT, attrs=SLIDE(3, 0, 60))
o.append(S.html())
o.append(who_pill(L, 592, "kim", "kim의 터미널", order=3))
o.append(text(4, "rv", "Approved"))
o.append(lab(L, S.y + S.h + 36, "승인은 이 커밋들까지 봤다는 표시예요.", INK, 30, order=4, w=1000))
W("approve", o, "lee는 바뀐 커밋을 받아 다시 확인하고 gh pr review 4 --approve로 승인해요. 웹이라면 Review changes에서 Approve를 고르면 돼요. kim이 gh pr view 4를 다시 치면 Reviewers 줄이 Changes requested에서 Approved로 바뀌어 있어요. 승인 뒤에 kim이 커밋을 더 올리면 어떻게 될까요? 보호 규칙에서 오래된 승인을 지우는 설정을 켜면 다시 승인을 받아야 해요(GitHub 문서의 stale review). 출력은 tools/demo.sh에서 실제로 실행한 결과예요. 마지막 장면의 Changes requested는 앞 장 kim-read의 실제 출력이고, 바뀐 글자 Approved는 이 장의 실제 출력이에요. pull 출력은 …로 줄였어요.")

# merge
o = [sec("merge")] + head(EB3, "승인을 받으면 11강처럼 gh pr merge로 합쳐요", KIM)
MG = run_out("gh pr merge 4 --merge")
LG5 = run_out("git log --oneline -5", "kim")
T = Term([("$", P_TI, "gh pr merge 4 --merge"), ("g", MG[0]), ("$", P_TI, "git checkout main"), ("$", P_TI, "git pull origin main"), ("d", "…"),
          ("$", P_TI, "git log --oneline -5")] + [("o", l) for l in LG5],
         L, 220, size=27, tid="t-merge", room=30)
o.append(T.html())
o.append(T.run_line(1, 0, 1))
o.append(T.run_line(2, 2, 4))
o.append(run_off(3))
o.append(T.lspot(3, 7, 9, bar=GR))
o += tag(T, 9, "lee가 본 커밋들", GR, order=3)
o.append(lspot_off(4))
o.append(lab(L, T.y + T.h + 40, "11강과 명령은 같아요. 다른 건 합치기 전에 한 사람이 더 봤다는 것뿐이에요.", INK, 30, w=1600, order=4))
W("merge", o, "승인을 받으면 합치는 명령은 11강과 같아요. gh pr merge 4 --merge로 합치고, main으로 돌아와 git pull origin main으로 받아요. git log에 Merge pull request #4 아래로 kim의 커밋, lee의 제안을 받아들인 커밋, 장소 커밋이 보여요. 리뷰가 낀 PR도 합치는 방법(merge, squash, rebase)은 8강에서 본 것과 같아요. 합친 뒤 이름표 정리는 3강에서 본 git branch -d로 해요. 출력은 tools/demo.sh에서 실제로 실행한 결과이고 pull 출력은 …로 줄였어요.")

# ---------- part 4: traps and rules ----------
EB4 = "4. 함정과 규칙"
TR = "~/practice/trap/team-intro"
CMt = run_out("git add README.md && git commit -m 'docs: 모임 장소 추가'", "kim", 0)
PSt = run_out("git push origin feature/meeting-rules", "kim", 0, path=TR)
PLt = run_out("git pull origin feature/meeting-rules", "kim", 0, path=TR)
o = [sec("trap-push")] + head(EB4, "Commit suggestion 뒤에 pull 없이 push하면 거절돼요", RED)
o.append(progress(4))
T = Term([("$", P_TI, "git commit -m 'docs: 모임 장소 추가'"), ("o", CMt[0]), ("$", P_TI, "git push origin feature/meeting-rules"),
          ("o", PSt[0]), ("e", PSt[1]), ("e", PSt[2]), ("d", "…"),
          ("$", P_TI, "git pull origin feature/meeting-rules"), ("d", "…"), ("o", PLt[-3])],
         L, 220, size=24, tid="t-trap", w=1690)
o.append(who_pill(L, 172, "kim", "kim의 터미널 (Commit suggestion을 누른 뒤)"))
o.append(T.html())
o.append(T.ring(1, 4, "[rejected]", RED))
o.append(shake(1, "t-trap"))
o += tag(T, 4, "GitHub에 내가 없는 커밋이 있어요", RED, order=1, at=T.end(4) + 6)
o.append(T.lspot(2, 7, 9, bar=GR))
o += tag(T, 9, "웹 커밋을 받아 합쳐요", GR, order=2)
o.append(lspot_off(3))
o.append(lab(L, T.y + T.h + 36, "받아 온 뒤에 다시 push해요. 웹에서 무언가 눌렀다면 터미널로 돌아와 pull부터 해요.", INK, 30, w=1600, order=3))
W("trap-push", o, "웹에서 Commit suggestion을 누른 뒤 pull 없이 push하면 거절돼요. GitHub의 PR 이름표에는 웹에서 만든 커밋이 있는데 kim의 컴퓨터에는 없어서예요. 메시지의 fetch first가 먼저 받아 오라는 뜻이에요. 6강에서 본 main의 push 거절과 같은 이유예요. git pull origin feature/meeting-rules로 받아 오면 서로 다른 줄을 고쳤으니 자동으로 합쳐져요. 이때 6강처럼 vim이 열리면 Esc, :wq, Enter로 닫아요. pull이 Need to specify how to reconcile divergent branches로 멈추면 6강의 git config --global pull.rebase false를 한 번 치고 다시 pull해요. 그다음 다시 push하면 돼요. 순서를 바꿔 앞 장처럼 pull부터 했으면 merge 커밋 없이 깔끔하게 이어져요. 출력은 tools/demo.sh에서 kim 폴더를 복사한 곳에서 실제로 실행한 결과예요. 편집기는 데모에서 GIT_MERGE_AUTOEDIT=no로 건너뛰었어요. push 힌트 줄과 pull 출력 가운데는 …로 줄였어요.", ("traps", "4. 함정과 규칙"))

# protected main: merge blocked until approved
o = [sec("protect")] + head(EB4, "main에 승인 1개 규칙이 켜져 있으면 승인 전엔 합칠 수 없어요", RED)
MB = run_out("gh pr merge 5 --merge", "kim", 0)
PS5 = run_out("gh pr status", "kim")
def split_at(t, word):
    k = t.index(word) + len(word)
    return t[:k], "  " + t[k:].lstrip()


MB0a, MB0b = split_at(MB[0], "mergeable:")
MB2a, MB2b = split_at(MB[2], "merge")
T = Term([("$", P_TI, "gh pr merge 5 --merge"), ("e", MB0a), ("e", MB0b), ("d", "…"), ("o", MB2a), ("o", MB2b),
          ("$", P_TI, "gh pr status"), ("d", "…"), ("o", PS5[3]), ("o", PS5[4]), ("o", PS5[5])],
         L, 220, size=27, tid="t-prot", room=20)
o.append(who_pill(L, 172, "kim", "kim의 터미널"))
o.append(T.html())
o.append(T.lspot(1, 1, 2, bar=RED))
o.append(T.lspot(2, 10, bar=RED))
o += tag(T, 10, "아직 승인 0개", RED, order=2)
o.append(T.lspot(3, 4, 5, bar=OR))
o.append(lspot_off(4))
o.append(lab(1260, 230, "kim은 레포를 만든 사람(관리자)이라", OR, 26, order=3, w=560))
o.append(lab(1260, 270, "--admin으로 건너뛸 수 있어요.", OR, 26, order=3, w=560))
o.append(lab(1260, 310, "규칙을 만든 사람도 지켜요.", INK, 26, order=3, w=560))
AP5 = run_out("gh pr review 5 --approve")
MG5 = run_out("gh pr merge 5 --merge", "kim", 1)
S = Term([("$", P_TI, "gh pr review 5 --approve"), ("g", AP5[0])], 700, 770, size=20, tid="t-ok5", shadow=SH_SAT, attrs=SLIDE(4, 0, 60), bar=False)
o.append(S.html())
o.append(who_pill(S.x + S.w + 16, 790, "lee", "lee가 승인", order=4))
S2 = Term([("$", P_TI, "gh pr merge 5 --merge"), ("g", MG5[0])], 700, 892, size=20, tid="t-mg5", shadow=SH_SAT, attrs=SLIDE(4, 0, 60) + DELAY(250), bar=False)
o.append(S2.html())
o.append(who_pill(S2.x + S2.w + 16, 912, "kim", "그다음 kim이 합치기", order=4))
o.append(lab(L, 800, "규칙을 켜는 법은<br>12강 '팀 저장소 처음 설정하기'에서 봐요.", SUB, 28, w=580))
W("protect", o, "main에 '합치기 전에 승인 1개' 규칙이 켜져 있으면 승인 전에는 합칠 수 없어요. gh pr merge가 the base branch policy prohibits the merge로 멈추고, gh pr status에는 Review required가 보여요. 웹에서는 PR 아래 합치기 칸이 막히고 무엇이 모자란지 알려 줘요. lee가 승인하면 같은 명령이 바로 돼요. 이 규칙은 리뷰를 잊지 않게 해 주는 안전장치예요. 레포를 만든 사람(관리자)은 기본으로 이 규칙을 건너뛸 수 있고, gh도 --admin을 안내해요. 하지만 그러면 규칙을 켠 의미가 없어요. GitHub Free에서는 공개 레포에서만 이 규칙을 쓸 수 있어요. 규칙을 켜는 화면은 12강 '팀 저장소 처음 설정하기'에서 다뤄요. 웹 합치기 칸의 정확한 문구는 GitHub 문서에서 확인하지 못해서 그리지 않았어요. 출력은 tools/demo.sh에서 연습용 GitHub에 규칙을 켠 상태로 실제로 실행한 결과예요. 긴 줄은 화면 폭 때문에 둘로 나눴고, --auto 안내 줄과 gh pr status 앞부분은 …로 줄였어요.")

# draft PR
o = [sec("draft")] + head(EB4, "아직 덜 됐으면 초안(Draft) PR로 열어 둬요", RED)
CR5 = run_out('gh pr create --draft --title "docs: kim 사진 자리 추가" --body "사진은 다음 주에 넣을게요"')
V5 = run_out("gh pr view 5", "kim", 0)
RD = run_out("gh pr ready 5")
ED = run_out("gh pr edit 5 --add-reviewer lee")
T = Term([("$", P_TI, 'gh pr create --draft --title "docs: kim 사진 자리 추가" \\'), ("c", '    --body "사진은 다음 주에 넣을게요"'), ("o", CR5[0]),
          ("$", P_TI, "gh pr view 5"), ("o", V5[0]), ("o", V5[1][:V5[1].index(" from ")] + " …"), ("d", "…"),
          ("$", P_TI, "gh pr ready 5"), ("g", RD[0]), ("$", P_TI, "gh pr edit 5 --add-reviewer lee"), ("o", ED[0])],
         L, 220, size=26, tid="t-draft", w=1500)
o.append(T.html())
o.append(T.under(1, 0, "--draft", OR))
o.append(T.ring(2, 5, "Draft", OR))
o += tag(T, 5, "아직 합칠 수 없어요", OR, order=2)
o.append(T.lspot(3, 7, 10, bar=GR))
o += tag(T, 8, "이제 봐 주세요", GR, order=3)
o.append(lspot_off(4))
o.append(browser(1220, 760, 604, 240, "github.com/kim/team-intro/pull/5", "".join([
    p(f"position:absolute;left:24px;top:24px;font-size:22px;font-weight:700;color:{INK};white-space:nowrap", "This pull request is still a work in progress"),
    gbtn(24, 92, "Ready for review", GR, 21, ghost=True, bid="btn-ready")]), "web5", attrs=SLIDE(4, 60, 0), shadow=SH_SAT))
o.append(cursor(4, target="btn-ready"))
wb, wy = whybox(["초안은 '아직 만드는 중'이라는 표시예요.", "합칠 수 없고, 리뷰 요청도 저절로 가지 않아요."], order=None, w=640)
o.append(wb)
W("draft", o, "일이 덜 끝났지만 방향을 먼저 보여 주고 싶으면 초안(Draft) PR로 열어요. gh pr create에 --draft를 붙이면 돼요. gh pr view 5 첫 줄 상태가 Open이 아니라 Draft로 보여요. 초안은 합칠 수 없고, 코드 담당자(CODEOWNERS)에게 리뷰 요청도 저절로 가지 않아요(GitHub 문서). 다 되면 gh pr ready 5로 리뷰 받을 준비가 됐다고 바꾸고, 리뷰어를 지정해요. 웹에서는 PR 아래 합치기 칸의 Ready for review 버튼이에요. 되돌릴 때는 gh pr ready 5 --undo예요. 초안으로 열어 두면 무엇이 좋은지 물어보세요. 빈 PR 화면이 미리 생겨서 진행 상황을 팀이 볼 수 있어요. 출력은 tools/demo.sh에서 실제로 실행한 결과이고, 긴 줄은 끝을 잘랐어요. 오른쪽 화면은 실제 GitHub 화면을 단순하게 다시 그린 그림이에요.")

# good and bad review comments
o = [sec("comments")] + head(EB4, "좋은 리뷰 댓글은 사람 말고 코드를 말하고, 이유와 제안이 있어요", RED)
pairs = [("오타 투성이네요.", "14번 줄 '먼져'는 '먼저'가 맞아요. 제안으로 남겼어요.", "어디, 무엇"),
         ("이건 별로예요.", "장소가 없으면 처음 온 사람이 헤매요. 한 줄 넣으면 어때요?", "이유"),
         ("왜 이렇게 했어요?", "화요일로 정한 이유가 있나요? 수요일이 더 많이 모일 것 같아요.", "질문과 제안"),
         ("LGTM", "규칙 세 줄 읽었어요. 링크와 오타 모두 확인했어요. 승인할게요.", "무엇을 봤는지")]
o.append(lab(L, 210, "이렇게 말고", RED, 28))
o.append(lab(700, 210, "이렇게", GR, 28))
o.append(lab(1600, 210, "담긴 것", GRAY, 26))
for i, (bad, good, why) in enumerate(pairs):
    y = 268 + i * 150
    o.append(hair(L, y, 1728))
    o.append(lab(L, y + 26, f'<span style="text-decoration:line-through;text-decoration-color:{RED};text-decoration-thickness:3px">{e(bad)}</span>', SUB, 30, order=i + 1, kind="fade", at=DIM("cm")))
    o.append(lab(700, y + 22, e(good), INK, 28, w=860, order=i + 1, kind="rise", at=DIM("cm") + DELAY(200)))
    o.append(lab(1600, y + 26, e(why), GR, 26, w=224, order=i + 1, at=DIM("cm") + DELAY(300)))
o.append(hair(L, 268 + 4 * 150, 1728))
o.append(lab(L, 900, "받는 쪽도 '내가 틀렸다'가 아니라 '이 줄을 고치자'로 읽어요.", INK, 30, w=1500, order=5))
W("comments", o, "리뷰 댓글은 사람이 아니라 코드를 말하고, 이유와 제안을 같이 적어요. 왼쪽처럼 쓰면 받는 사람은 어디를 고칠지 모르고 기분만 상해요. 오른쪽은 줄 번호나 내용을 짚고, 왜 그런지 말하고, 고칠 방법을 제안하거나 묻는 꼴이에요. 마지막 줄의 LGTM(Looks good to me)은 영어권에서 자주 쓰는 승인 인사인데, 무엇을 봤는지 한 줄 더 적으면 리뷰가 실제로 있었다는 기록이 돼요. 학생들에게 조별로 자기 PR에 달린 댓글 하나를 골라 오른쪽 꼴로 다시 써 보게 해 보세요.")

# ---------- summary ----------
EB5 = "정리"
o = [sec("trouble")] + head(EB5, "리뷰하다 막히면 이 표를 봐요", RED)
tr = [("! [rejected] ... (fetch first)", "웹에서 만든 커밋이 내게 없어요", "git pull origin 이름표"),
      ("the base branch policy prohibits the merge", "보호 규칙에 승인이 모자라요", "리뷰어에게 승인 받기"),
      ("- Review required", "아직 아무도 승인하지 않았어요", "gh pr edit --add-reviewer"),
      ("Draft • ...", "초안 PR이라 합칠 수 없어요", "gh pr ready 번호"),
      ("내 PR에 Approve가 안 눌려요", "PR을 연 사람은 승인할 수 없어요", "다른 사람에게 요청")]
o.append(lab(L, 216, "보이는 것", GRAY, 26))
o.append(lab(L + 820, 216, "원인", GRAY, 26))
o.append(lab(L + 1300, 216, "할 일", GRAY, 26))
for i, (q, a_, c_) in enumerate(tr):
    y = 266 + i * 120
    o.append(hair(L, y, 1728))
    st = (f'<span style="font-family:{MONO};font-size:24px;font-weight:700;color:{RED}">{e(q)}</span>' if q.isascii() else f'<span style="font-size:28px;font-weight:700;color:{INK}">{e(q)}</span>')
    o.append(p(f"position:absolute;left:{L}px;top:{y}px;width:800px;height:120px;display:flex;align-items:center", st, bi("rise", 1) + DELAY(i * 120)))
    o.append(p(f"position:absolute;left:{L + 820}px;top:{y}px;width:460px;height:120px;display:flex;align-items:center;font-size:28px;color:{SUB}", e(a_), bi("rise", 1) + DELAY(i * 120)))
    o.append(p(f"position:absolute;left:{L + 1300}px;top:{y}px;width:428px;height:120px;display:flex;align-items:center;font-family:{MONO};font-size:24px;font-weight:700;color:{INK}", e(c_), bi("rise", 1) + DELAY(i * 120)))
o.append(hair(L, 266 + 5 * 120, 1728))
W("trouble", o, "막혔을 때 위에서부터 맞는 줄을 찾아요. 1번은 4파트 첫 장, 웹에서 Commit suggestion을 누른 뒤 생겨요. 2번과 3번은 main에 승인 규칙이 켜져 있을 때 나와요. 관리자라면 --admin으로 건너뛸 수 있지만 쓰지 않기로 해요. 4번은 초안 PR이에요. 5번은 GitHub 문서에 적힌 규칙이에요. PR을 연 사람은 자기 PR에 Approve와 Request changes를 할 수 없어요. 1~4번 메시지는 tools/demo.sh에서 실제로 실행한 출력이에요. 2번은 앞부분 X Pull request kim/team-intro#5 is not mergeable:을 줄였어요.", ("wrap", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("PR을 연 사람", KIM, [("gh pr create --reviewer lee", "리뷰어와 함께 열기"), ("gh pr create --draft", "초안으로 열기"), ("gh pr ready 번호", "초안 끝"), ("git pull origin 이름표", "웹 커밋 받기")]),
          ("리뷰하는 사람", LEE, [("gh pr checkout 번호", "받아서 돌려 보기"), ("gh pr review 번호 -r -b \"...\"", "고쳐 주세요"), ("gh pr review 번호 --approve", "승인"), ("웹 Files changed", "줄 댓글, 제안")]),
          ("둘 다 확인", GH, [("gh pr status", "내 일 목록"), ("gh pr view 번호", "Reviewers 줄"), ("gh pr merge 번호 --merge", "승인 뒤 합치기")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 40, 210, 2, h=600))
    o.append(lab(x, 210, e(t), c, 32))
    for j, (k, d) in enumerate(rr):
        o.append(lab(x, 284 + j * 130, e(k), INK, 25, mono=True, w=520))
        o.append(lab(x, 328 + j * 130, e(d), SUB, 26))
o.append(hair(L, 840, 1728))
o.append(lab(L, 870, "열기 → 리뷰 → 고쳐서 같은 이름표에 push → 승인 → 합치기", INK, 34))
W("cheatsheet", o, "오늘 본 명령을 PR을 연 사람, 리뷰하는 사람, 둘 다로 나눠 모았어요. 줄마다 다는 댓글과 제안은 웹 Files changed에서만 할 수 있어요. 고친 것은 새 PR이 아니라 같은 이름표에 push해요. 웹에서 제안을 커밋했다면 터미널에서 pull부터 해요. 조별 프로젝트에서 PR 하나를 골라 이 순서를 한 바퀴 돌아 보게 해 보세요.")

# ---------- toc ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [(KIM, "리뷰 요청하기", "--reviewer, 웹 Reviewers 칸, gh pr status", "pr-open", "reviewers"),
          (LEE, "리뷰 남기기", "줄 댓글, 여러 줄 댓글, 제안, Review changes, gh pr review", "files", "gh-review"),
          (KIM, "반영하고 합치기", "Commit suggestion, 같은 이름표에 push, 다시 요청, 승인, merge", "kim-read", "merge"),
          (RED, "함정과 규칙", "push 거절, 승인 1개 규칙, 초안 PR, 좋은 댓글", "trap-push", "comments")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts_, 1):
    y = 220 + (i - 1) * 160
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 30, str(i), c, 72, weight=900))
    t.append(lab(L + 130, y + 30, h_, INK, 40))
    t.append(lab(L + 130, y + 92, e(s_), SUB, 28))
    t.append(lab(L + 1428, y + 50, f"{page[a]}–{page[b]}쪽", GRAY, 32, w=300, align="right"))
t.append(hair(L, 220 + 4 * 160, 1728))
t.append(lab(L, 910, f"{page['why']}–{page['map']}쪽은 들어가기, {page['trouble']}–{page['cheatsheet']}쪽은 막힐 때 보는 표와 한 장 요약이에요.", SUB, 28))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('팀 협업 실전 묶음이라 필요한 파트부터 골라 봐도 돼요. 6강과 11강을 마친 뒤 조별 프로젝트에서 PR을 처음 주고받기 전에 보면 좋아요. 1~3파트는 PR 한 개가 리뷰를 거쳐 합쳐지기까지를 순서대로 따라가요. 4파트는 수업에서 실제로 자주 막히는 곳이에요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "코드 리뷰와 PR 병합", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
for w_ in WARN:
    print("WARN", w_)
print(len(ORDER), "slides")
