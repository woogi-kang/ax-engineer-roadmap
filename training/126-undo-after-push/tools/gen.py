"""Generates every slide of the deck "푸시한 커밋 되돌리기" and slides/deck.json.

Story: kim deletes lee.md by mistake and pushes; lee pulls and loses the file. Before push you may
rewrite (02 reset, 06 case 8); after push you add a new commit that undoes the old one (git revert).
Then: the editor and --no-edit, the record a revert leaves, several commits, a conflict, a merge
commit with -m 1, the GitHub PR Revert button, reset + push (rejected) and --force (erases lee's
commit) for comparison, revert of a revert, a pushed secret, and how to tell pushed from not pushed.
Terminal output comes from tools/demo-output.txt, written by tools/demo.sh (real git 2.43.0 in a
mktemp -d folder: one bare remote, one clone per person). The GitHub page is redrawn.

Layout rules (Stageshow, see tools/DESIGN.md): one focal object per slide, labels on the picture
with leader lines instead of side cards, hairline rows instead of bordered cards, terminals sized
to their lines, commit dots by person (kim blue, lee green, park orange, merge white) as in 06.
Highlights come from tools/highlight.py (tools/HIGHLIGHT.md): slam and shine on the cover, line
spotlight, run band, ring, pen box, underline, paired colors (mark), morph, path travel, cursor,
spotlight, zoom, link curves, keycaps, shake (once), pulse, slide-in window, stagger, dim, part
progress. No typing effect and no wipe on text.
New ideas get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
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
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 18px 44px rgba(29,35,48,.30)"
L = 96
CW = 0.6
WARN = []


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


def tw(s, size, mono=True):
    """Width estimate in px. JetBrains Mono is 0.6em; Hangul falls back to Noto Sans KR at 0.92em."""
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    w = 0.0
    for c in s:
        o = ord(c)
        if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F:
            w += 0.92
        elif mono:
            w += 0.6
        elif c == " ":
            w += 0.25
        elif c.isupper() or c.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


ORDER, SECTIONS = [], {}
CUR = [""]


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
    if tw(re.sub("<[^>]+>", "", title), 56, mono=False) > 1728:
        WARN.append(f"{CUR[0]}: title too long")
    return [p(f"position:absolute;left:{L}px;top:44px;width:1100px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("revert 한 번", BL), ("여러 커밋과 충돌", GR), ("merge 커밋과 PR", PUR), ("reset과 비교", RED), ("실제 상황", OR)]


def progress(n):
    """Part progress for a part's first slide: the parts in a row, only the current one in color."""
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:24px;font-size:20px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def caption(text, top=900, order=None, at_delay=0, size=32):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:{size}px;font-weight:700;line-height:1.4;color:{INK}", text,
             ' id="caption"' + bi("rise", order) + (DELAY(at_delay) if at_delay else ""))


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
    if not w:
        width = max(tw(t, size, mono) for t in text.split("<br>"))
        if x + width > 1824:
            WARN.append(f"{CUR[0]}: label past the gutter ({x + width:.0f}px): {text[:30]}")
    elif x + w > 1824:
        WARN.append(f"{CUR[0]}: label box past the gutter ({x + w}px): {text[:30]}")
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    """A thin leader line from a label (x1, y1) to the thing it explains (x2, y2), ending in a dot."""
    sv = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
    d = (f'<svg{bi("fade", order)} {sv}><circle cx="{x2}" cy="{y2}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)} {sv}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path d="M{x1},{y1} L{x2},{y2}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    mk = (f'<defs><marker id="ah{zlib.crc32(d.encode()) % 99999}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{zlib.crc32(d.encode()) % 99999})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    return (f'<svg{bi("fade" if dashed else "draw", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def why(text, order=None):
    """The "왜 이렇게 쓰나요?" line, bottom left, one line. The bottom-right corner stays empty."""
    if 26 + tw("왜 이렇게 쓰나요?", 24, False) + 18 + tw(text, 24, False) + 26 > 1480:
        WARN.append(f"{CUR[0]}: why line too long")
    return (f'<div id="why"{bi("rise", order)} style="position:absolute;left:{L}px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;'
            f'flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF6FA;border:2px solid #A9D7E6">'
            + p("flex:none;font-size:24px;font-weight:900;color:#3F5873;white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP = 44, 24


def ty(top, i, size):
    return top + TP + TB + i * lh(size)


def tx(left, col, size, pad=32):
    return left + pad + col * size * CW


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        cmd = l[2] if len(l) > 3 and l[3] == "raw" else e(l[2])
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> {cmd}')
    if kind == "r":
        return p(st + f"color:{l[2] if len(l) > 2 else T_OUT}", l[1])
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    t = l[1].replace("\t", "    ")
    return p(st + f"color:{col}", e(t) if t else "&#160;")


def line_text(l):
    if l[0] == "$":
        return f"{l[1]} $ {l[2]}"
    return l[1].replace("\t", "    ")


def term(lines, left, top, w, size=24, tid="term", attrs="", title=None, h=None, shadow=None, extra=""):
    for l in lines:
        if tw(line_text(l), size) > w - 64:
            WARN.append(f"{CUR[0]}: {tid} line too wide ({tw(line_text(l), size):.0f} > {w - 64}): {line_text(l)[:50]}")
    if left + w > 1824 and "cover" not in CUR[0]:
        WARN.append(f"{CUR[0]}: {tid} past the gutter")
    hh = h or theight(len(lines), size)
    if top + hh > 1040:
        WARN.append(f"{CUR[0]}: {tid} too tall (bottom {top + hh})")
    sh = f"box-shadow:{shadow};" if shadow else ""
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px 32px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM}", e(title)) if title else "") + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o)


def band(left, top, w, size, i, n=1):
    """(x, y, w, h) of lines i..i+n-1 inside a terminal, for lspot, run, ring and box."""
    return left + 16, ty(top, i, size), w - 32, lh(size) * n


def span_of(left, size, line, sub, pad=32):
    """x and width of `sub` inside a terminal line (for underline, ring, link)."""
    t = line_text(line)
    k = t.index(sub)
    return left + pad + tw(t[:k], size), tw(sub, size)


def hl(text, subs, size=None):
    """Escape a line and wrap each (sub, color, order) in a tint that fades in on its step (paired colors)."""
    out = e(text)
    for sub, color, order in subs:
        out = out.replace(e(sub), f'<span{MARK(order)} style="background:{tint(color, .55)};color:#FFFFFF;border-radius:5px">{e(sub)}</span>', 1)
    return out


# ---------- real output (tools/demo.sh -> tools/demo-output.txt) ----------
STEPS, EDITOR = {}, {}


def load():
    cur, ed = None, None
    with open(os.path.join(HERE, "demo-output.txt"), encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("=== "):
                cur = line[4:].split()[0]
                STEPS[cur] = []
                continue
            if cur is None or line.startswith("##### "):
                continue
            if line == "--- editor":
                ed = []
                continue
            if line == "--- /editor":
                EDITOR[cur] = ed
                ed = None
                continue
            if ed is not None:
                ed.append(line)
                continue
            # fixed demo dates make git print the author date under each new commit; a real terminal does not
            if line.startswith(" Date: "):
                continue
            STEPS[cur].append(line)


load()


def cmds(step):
    """[(command, [output lines])] of one demo step."""
    out = []
    for line in STEPS[step]:
        if line.startswith("$ "):
            out.append((line[2:], []))
        elif out:
            out[-1][1].append(line)
    while out and out[-1][1] and out[-1][1][-1] == "":
        out[-1][1].pop()
    for c, o in out:
        while o and o[-1] == "":
            o.pop()
    return out


def kind_of(l):
    if l.startswith(("error:", "fatal:", "CONFLICT", " ! [rejected]")):
        return "e"
    if l.startswith("hint:"):
        return "d"
    if l.startswith("-") and not l.startswith("---"):
        return "e"
    if l.startswith("+") and not l.startswith("+++"):
        return "g"
    return "o"


def C(step, n, prompt="team-intro", keep=None, show_cmd=None):
    """Lines of the n-th command of a step: the prompt line and its output.
    `ls` output is joined on one line as a terminal shows it. keep: slice or list of indexes of the output."""
    cmd, out = cmds(step)[n]
    if cmd.startswith("ls"):
        out = ["  ".join(out)]
    if keep is not None:
        out = out[keep] if isinstance(keep, slice) else [("…" if k is None else out[k]) for k in keep]
    lines = [("$", prompt, show_cmd or cmd)]
    for l in out:
        lines.append(("d", "  …") if l == "…" else (kind_of(l), l))
    return lines


def OUTL(step, n):
    return cmds(step)[n][1]


def check_real(lines, step):
    """Every output line on a slide must be in the demo output (lines with … or raw html excepted)."""
    allout = set(STEPS[step]) | {"  ".join(o) for c, o in cmds(step) if c.startswith("ls")}
    for l in lines:
        if l[0] in ("$", "r", "d"):
            continue
        if l[1] not in allout:
            WARN.append(f"{CUR[0]}: line not in demo step {step}: {l[1][:50]}")


# ---------- commit dots (as in 06: kim blue, lee green, park orange, merge white) ----------
def dot(x, y, color, kind="n", r=22, did=None, attrs="", label=None, lcolor=SUB, lsize=20):
    """kind n: filled; m: merge (white with gray ring); r: revert (filled with a back arrow); x: mistake (red ring);
    g: gone (dashed outline). The circle, its red ring and its hash label sit in one clear wrapper sized to hold them all,
    so nothing hangs outside a box (the wrapper carries the id and the build)."""
    i = f' id="{did}"' if did else ""
    if kind == "m":
        st = f"background:#FFFFFF;border:5px solid {GRAY};"
    elif kind == "g":
        st = f"background:transparent;border:4px dashed {GRAY};"
    else:
        st = f"background:{color};"
    pad = 9 if kind == "x" else 0
    lw = 172 if label else 0
    lhh = round(lsize * 1.4) if label else 0
    W_ = max(2 * r + 2 * pad, lw)
    H_ = pad + 2 * r + max(pad, (12 + lhh) if label else 0)
    cx = W_ // 2
    inner = ""
    if kind == "r":
        inner = f'<span style="position:absolute;left:0;top:0;width:{2 * r}px;line-height:{2 * r}px;text-align:center;font-size:{r + 4}px;font-weight:900;color:#FFFFFF">↶</span>'
    o = [f'<div{i}{attrs} style="position:absolute;left:{x - cx}px;top:{y - r - pad}px;width:{W_}px;height:{H_}px">']
    if kind == "x":
        o.append(f'<div style="position:absolute;left:{cx - r - pad}px;top:0;width:{2 * r + 2 * pad}px;height:{2 * r + 2 * pad}px;box-sizing:border-box;border-radius:50%;border:5px solid {RED}"></div>')
    o.append(f'<div style="position:absolute;left:{cx - r}px;top:{pad}px;width:{2 * r}px;height:{2 * r}px;box-sizing:border-box;border-radius:50%;{st}">{inner}</div>')
    if label:
        o.append(p(f"position:absolute;left:{cx - lw // 2}px;top:{pad + 2 * r + 12}px;width:{lw}px;line-height:{lhh}px;text-align:center;font-family:{MONO};font-size:{lsize}px;font-weight:700;color:{lcolor}", e(label)))
    o.append('</div>')
    return "".join(o)


def lane(x0, x1, y, name, color, order=None, size=26):
    gap = max(110, int(tw(name, size, False)) + 24)
    return (hair(x0 + gap, y - 1, x1 - x0 - gap, LINE, order, 3)
            + lab(x0, y - 18, name, color, size, order=order))


# ---------- why box text and parts ----------
P1, P2, P3, P4, P5 = (f"{i} · {t}" for i, (t, c) in enumerate(PARTS, 1))

# ======================================================================================
# cover
# ======================================================================================
CUR[0] = "cover"
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 18강</p>',
       f'<h1{SLAM(1)} style="width:760px;font-size:100px;font-weight:900;line-height:1.15;color:#F6F5F1">푸시한 커밋<br>되돌리기</h1>',
       '<p style="width:760px;font-size:40px;line-height:1.4;color:#BFC6D4">지우지 말고,<br>되돌리는 커밋을 하나 더 올려요</p>']
cl = C("noedit", 0)
cov.append(term(cl, 980, 380, 844, size=24, tid="cov-term", extra="background:#262D3A"))
check_real(cl, "noedit")
cov.append(shine(2, "cov-term"))
W("cover", cov, "push한 커밋을 되돌리는 방법을 모은 챕터예요. 2강에서 revert를 한 번 쳐 봤고, 7강 케이스 8에서 push 전이면 reset으로 고친다고 배웠어요. 7강은 이미 push했다면 팀에 알리라고 하고 끝났어요. 이 덱은 그다음 이야기예요. 2강, 7강, 8강, 9강을 마친 뒤에 봐요. 터미널은 tools/demo.sh로 실제 git 2.43.0에서 실행한 결과예요.", ("intro", "들어가기"))

ORDER.append("toc")

# ======================================================================================
# why: kim pushes a mistake, lee pulls it
# ======================================================================================
o = [sec("why")] + head("들어가기", "push한 실수는 팀원 컴퓨터에도 가 있어요", INK)
KS, KX, KW = 22, L, 840
LX, LW = 984, 840
kl = [("$", "team-intro", "rm lee.md")] + C("bad", 2) + C("bad", 3) + C("bad", 4)
ll = C("why", 0) + C("why", 1)
check_real(kl, "bad")
check_real(ll, "why")
TY = 250
o.append(lab(KX, 196, "kim", KIM, 30))
o.append(lab(KX + 80, 200, "lee.md를 지우고 push", SUB, 26))
o.append(term(kl, KX, TY, KW, size=KS, tid="t-kim", title="kim · ~/practice/team-intro"))
o.append(lab(LX, 196, "lee", LEE, 30, order=2))
o.append(lab(LX + 70, 200, "평소처럼 pull", SUB, 26, order=2))
o.append(term(ll, LX, TY, LW, size=KS, tid="t-lee", title="lee · ~/practice/team-intro", attrs=SLIDE(2, 120, 0)))
x, y, w_, h_ = band(KX, TY, KW, KS, 5)
o.append(pen_box(1, x, y, w_, h_, RED, 4))
o.append(shake(3, "t-lee"))
x, y, w_, h_ = band(LX, TY, LW, KS, 8)
o.append(pen_box(3, x, y, w_, h_, RED, 4))
x0, w0 = span_of(LX, KS, ll[-1], "README.md  kim.md")
o.append(underline(3, int(x0), int(x0 + w0), ty(TY, 10, KS) + lh(KS) - 4, RED))
o.append(lab(LX, TY + theight(len(ll), KS) + 14, "lee.md가 없어요", RED, 28, order=3))
o.append(caption("이제 kim 혼자 고칠 수 있는 실수가 아니에요. lee 컴퓨터의 기록도 같이 바뀌었어요.", 800, order=4, size=34))
W("why", o, "push한 실수는 GitHub과 팀원 컴퓨터에 이미 퍼져 있어요. kim이 안 쓰는 파일인 줄 알고 lee.md를 지우고 push했어요. lee는 아무것도 모른 채 평소처럼 pull했고, lee의 자기소개 파일이 사라졌어요. 학생들에게 물어봐요. kim이 지금 reset으로 커밋을 지우면 lee 컴퓨터의 커밋도 같이 지워질까요? 아니에요. lee 컴퓨터에는 이미 그 커밋이 있어요. 그래서 push한 뒤에는 고치는 방법이 달라져요. 두 터미널 모두 tools/demo.sh로 실제로 실행한 결과예요. 실습에서는 rm 대신 탐색기에서 지워도 같아요.")

# ======================================================================================
# big picture
# ======================================================================================
o = [sec("bigpic")] + head("들어가기", "push 전에는 고쳐 쓰고, push 뒤에는 하나 더 써요", INK)
o.append(lab(L, 220, "push 전", BL, 36))
o.append(lab(L, 272, "내 컴퓨터에만 있어요", SUB, 26))
o.append(lab(1000, 220, "push 뒤", RED, 36))
o.append(lab(1000, 272, "GitHub과 lee에게도 있어요", SUB, 26))
o.append(hair(930, 220, 2, LINE, h=620))
# left: one lane, X erased
LY = 520
o.append(lane(L, 860, LY, "kim", KIM))
o.append(dot(330, LY, LEE, label="d683da1"))
o.append(dot(500, LY, KIM, "x", label="1d726d0", lcolor=RED))
o.append(f'<div{bi("fade", 1)} style="position:absolute;left:466px;top:{LY - 34}px;width:68px;height:68px;border-radius:50%;background:{BG}"></div>')
o.append(dot(500, LY, GRAY, "g", attrs=bi("fade", 1)))
o.append(lab(L, 640, "git reset HEAD~1", INK, 28, mono=True, order=1))
o.append(lab(L, 690, "커밋만 취소하고, 고쳐서 다시 커밋해요 (2강)", SUB, 26, order=1))
# right: three lanes, R travels kim -> GitHub -> lee
RY = {"kim": 400, "gh": 540, "lee": 680}
RX0, RX1 = 1000, 1824
for k, nm, c in (("kim", "kim", KIM), ("gh", "GitHub", GH), ("lee", "lee", LEE)):
    o.append(lane(RX0, RX1, RY[k], nm, c))
    o.append(dot(1220, RY[k], LEE))
    o.append(dot(1360, RY[k], KIM, "x"))
o.append(lab(1290, RY["kim"] - 74, "1d726d0", RED, 22, mono=True))
RXR = 1500
o.append(dot(RXR, RY["kim"], KIM, "r", attrs=bi("pop", 2)))
o.append(lab(RXR + 40, RY["kim"] - 70, "git revert", KIM, 26, mono=True, order=2))
o.append(path_svg(f"M{RXR},{RY['kim']} L{RXR},{RY['gh']}", GRAY, order=3, width=3, arrow=False, dashed=True, pid="p-kg"))
o.append(dot(RXR, RY["gh"], KIM, "r", attrs=PATH(3, "p-kg", 900)))
o.append(lab(RXR + 40, (RY["kim"] + RY["gh"]) // 2 - 18, "push", GH, 26, mono=True, order=3))
o.append(path_svg(f"M{RXR},{RY['gh']} L{RXR},{RY['lee']}", GRAY, order=4, width=3, arrow=False, dashed=True, pid="p-gl"))
o.append(dot(RXR, RY["lee"], KIM, "r", attrs=PATH(4, "p-gl", 900)))
o.append(lab(RXR + 40, (RY["gh"] + RY["lee"]) // 2 - 18, "pull", LEE, 26, mono=True, order=4))
o.append(lab(1380, RY["lee"] + 40, "1d726d0을 거꾸로 한 새 커밋", KIM, 24, order=4))
o.append(lab(1000, 800, "지우지 않으니 세 곳의 기록이 계속 같아요.", INK, 30, order=5))
o.append(why("누구의 기록도 지우지 않아서, 다른 사람은 평소처럼 pull만 하면 돼요", 5))
W("bigpic", o, "push 전에는 고쳐 쓰고, push 뒤에는 되돌리는 커밋을 하나 더 써요. 이게 이 덱 전체의 규칙이에요. 왼쪽은 2강에서 본 장면이에요. 커밋이 내 컴퓨터에만 있으면 git reset HEAD~1로 커밋만 취소하고, 고쳐서 다시 커밋해요. 고친 내용은 파일에 그대로 남아요. --hard를 붙이면 내용까지 지워지니 여기서는 붙이지 않아요. 오른쪽은 이미 push한 경우예요. GitHub과 lee 컴퓨터에도 1d726d0이 있어요. 이때는 git revert로 1d726d0이 한 일을 거꾸로 하는 새 커밋을 만들고, 평소처럼 push해요. lee는 평소처럼 pull만 하면 돼요. 점 색은 7강처럼 커밋한 사람이에요. 빨간 고리는 실수한 커밋, 화살표 점은 되돌리는 커밋이에요. 그림은 개념을 보여 주려고 그린 것이고, 해시는 tools/demo.sh의 실제 값이에요.")

# ======================================================================================
# part 1: one revert
# ======================================================================================
o = [sec("find")] + head(P1, "되돌릴 커밋은 log에서 찾아요", BL)
o.append(progress(1))
FS, FX, FY, FW = 22, L, 196, 1240
fl = C("find", 0) + C("find", 1, keep=[0, 1, 2, 3, 4, 5, 6, 7, None, 12])
check_real(fl, "find")
o.append(term(fl, FX, FY, FW, size=FS, tid="t-find"))
FH = theight(len(fl), FS)
for k, (i, n, t) in enumerate([(1, 1, "맨 위가 방금 push한 커밋이에요"), (8, 10, "git show로 무엇을 바꿨는지 봐요.<br>lee.md의 한 줄을 통째로 지웠어요")], 1):
    o.append(lspot(k, FX, FY, FW, FH, ty(FY, i, FS), lh(FS) * n, bg=T_BG, bar=BL))
    o.append(lab(1380, ty(FY, i, FS), t, INK, 28, order=k, w=444, at=DIM("find")))
o.append(lspot_off(3))
x0, w0 = span_of(FX, FS, fl[1], "1d726d0")
o.append(pen_box(3, int(x0) - 8, ty(FY, 1, FS) + 1, int(w0) + 16, lh(FS) - 2, OR, 4))
o.append(lab(1380, 700, "되돌릴 커밋", SUB, 26, order=3))
o.append(lab(1380, 742, "1d726d0", OR, 48, mono=True, order=3))
W("find", o, "되돌리기 전에 어느 커밋인지부터 정확히 찾아요. git log --oneline 맨 위가 방금 push한 커밋이에요. 이름만 보고 확신이 없으면 git show 해시로 무엇을 바꿨는지 봐요. 빨간 줄은 지운 줄이에요. lee.md 한 줄을 통째로 지웠으니 이 커밋이 맞아요. 해시는 앞 7자리만 적어도 돼요. 질문: 실수한 커밋이 맨 위가 아니라 세 번째에 있다면요? 그래도 같은 방법으로 그 해시를 적으면 돼요. 2파트에서 해 봐요. git show의 index, ---, +++, @@ 줄은 …로 줄였어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("revert", "revert 한 번"))

# editor
o = [sec("edit")] + head(P1, "git revert만 치면 편집기가 열려요", BL)
ES, EY = 24, 196
el = [("$", "team-intro", "git revert 1d726d0")]
res = OUTL("edit", 0)
el += [("r", f'<span{bi("fade", 3)}>{e(l)}</span>') for l in res]
o.append(term(el, L, EY, 1180, size=ES, tid="t-edit"))
VS = 19
ED = EDITOR["edit"]
nbytes = len(("\n".join(ED) + "\n").encode("utf-8"))
vl = [("o", l) for l in ED] + [("d", "~"), ("o", f'".git/COMMIT_EDITMSG" {len(ED)}L, {nbytes}B')]
VY = EY + theight(len(el), ES) + 28
o.append(term(vl, L, VY, 1180, size=VS, tid="t-vim", title="vim", attrs=SLIDE(1, 0, 80), shadow=SH_SAT))
x0, y0 = L + 16, ty(VY, 0, VS)
o.append(underline(1, x0 + 16, int(x0 + 16 + tw(ED[0], VS)), y0 + lh(VS) - 3, OR))
o.append(lab(1340, VY + 70, "첫 줄이 메시지예요.<br>그대로 두고 닫아요.", INK, 28, order=1, w=484))
KC = "width:180px;box-sizing:border-box;font-family:{f};font-size:40px;font-weight:700;line-height:76px;text-align:center;padding:0 22px;border-radius:14px;background:#FFFFFF;box-shadow:inset 0 -6px 0 #DAD6CC,0 0 0 2px #DAD6CC;color:" + INK
kc = [f'<div{STAGGER(2, 220)} style="position:absolute;left:1340px;top:{VY + 200}px;width:484px;height:330px">']
for i, (k, d) in enumerate([("Esc", "입력 모드 끝내기"), (":wq", "저장하고 닫기"), ("Enter", "실행")]):
    kc.append(f'<div style="position:absolute;left:0;top:{i * 110}px;width:484px;height:82px">'
              + p("position:absolute;left:0;top:0;" + KC.format(f=MONO), e(k))
              + p(f"position:absolute;left:220px;top:22px;font-size:28px;font-weight:700;color:{SUB};white-space:nowrap", e(d)) + '</div>')
kc.append('</div>')
o.append("".join(kc))
o.append(pen_box(3, L + 16, ty(EY, 1, ES), 1180 - 32, lh(ES) * 3, GR, 4))
o.append(lab(1340, EY + 30, "닫으면 커밋이 생겨요", GR, 28, order=3))
W("edit", o, "git revert 해시만 치면 되돌리는 커밋의 메시지를 고치라고 편집기가 열려요. 7강에서 pull하다 만난 vim과 같은 화면이에요. 첫 줄 Revert \"chore: 안 쓰는 파일 정리\"가 메시지이고, 그 아래 This reverts commit 줄이 어느 커밋을 되돌렸는지 적어 둬요. 고칠 게 없으면 Esc, :wq, Enter로 저장하고 닫아요. 닫는 순간 커밋이 만들어지고 터미널에 결과 세 줄이 찍혀요. VS Code가 편집기로 설정된 사람은 탭이 열려요. 그 탭을 닫으면 돼요. 편집기 안의 글은 tools/demo.sh에서 git이 실제로 넘긴 파일 그대로이고, vim 창 모양과 아래 상태 줄은 다시 그린 화면이에요. 스크립트에는 터미널이 없어서 편집기가 열리게 --edit를 붙여 실행했어요.")

# --no-edit
o = [sec("noedit")] + head(P1, "--no-edit를 붙이면 편집기 없이 바로 끝나요", BL)
NS, NY = 28, 300
nl = C("noedit", 0, show_cmd='git revert <span id="ne-flag">--no-edit</span> 1d726d0') + C("noedit", 1)
nl[0] = ("$", "team-intro", 'git revert ' + f'<span{MARK(1)} style="background:{tint(BL, .55)};color:#FFFFFF;border-radius:6px">--no-edit</span>' + ' 1d726d0', "raw")
check_real(nl, "noedit")
o.append(lab(L, 220, "앞 장과 같은 명령에 --no-edit 하나만 더했어요", SUB, 28))
o.append(term(nl, L, NY, 1180, size=NS, tid="t-noedit"))
x0, w0 = span_of(L, NS, ("o", nl[1][1]), "5ba62c5")
o.append(pen_box(2, int(x0) - 8, ty(NY, 1, NS) + 1, int(w0) + 16, lh(NS) - 2, BL, 4))
o.append(lab(1340, ty(NY, 1, NS) - 20, "편집기를 닫은 뒤와<br>같은 결과예요", INK, 28, order=2, w=484))
x0, w0 = span_of(L, NS, nl[-1], "lee.md")
o.append(underline(3, int(x0), int(x0 + w0), ty(NY, 5, NS) + lh(NS) - 4, GR))
o.append(lab(1340, ty(NY, 5, NS) - 4, "lee.md가 돌아왔어요", GR, 30, order=3))
o.append(why("메시지를 고칠 일이 없으면 편집기를 열고 닫는 단계를 건너뛰어요", 4))
W("noedit", o, "--no-edit를 붙이면 git이 만든 메시지를 그대로 쓰고 편집기를 열지 않아요. 결과는 앞 장에서 편집기를 저장하고 닫은 것과 같아요. 이 덱에서는 앞으로 --no-edit를 붙여서 칠게요. 해시가 앞 장과 같은 5ba62c5인 것은 데모 스크립트가 두 번 모두 같은 시각으로 실행했기 때문이에요. 수업에서 치면 해시는 사람마다 달라요. ls를 보면 lee.md가 돌아왔어요. 지운 커밋을 지운 게 아니라, 지운 일을 거꾸로 하는 커밋을 하나 더 만든 거예요. 출력은 tools/demo.sh에서 실제로 실행한 결과이고, 터미널 창에서 보이는 모양대로 ls 결과는 가로로 옮겼어요.")

# record
o = [sec("record")] + head(P1, "되돌린 일도 커밋으로 남아요", BL)
RS, RYY, RW = 24, 196, 1240
rl = C("record", 0) + C("record", 1)
check_real(rl, "record")
o.append(term(rl, L, RYY, RW, size=RS, tid="t-record"))
RH = theight(len(rl), RS)
o.append(lspot(1, L, RYY, RW, RH, ty(RYY, 1, RS), lh(RS) * 2, bg=T_BG, bar=BL))
o.append(lab(1380, ty(RYY, 1, RS) - 8, "새 커밋 5ba62c5가 위에 쌓이고,<br>실수한 1d726d0도 그대로 있어요", INK, 26, order=1, w=444))
o.append(lspot_off(2))
hi = len(rl) - 1
x0, w0 = span_of(L, RS, rl[hi], "1d726d062879fdaabb29a240ee6a5ddaa57819a0")
o.append(underline(2, int(x0), int(x0 + w0), ty(RYY, hi, RS) + lh(RS) - 4, OR))
x1, w1 = span_of(L, RS, rl[2], "1d726d0")
o.append(underline(2, int(x1), int(x1 + w1), ty(RYY, 2, RS) + lh(RS) - 4, OR))
o.append(lab(1380, ty(RYY, hi, RS) - 60, "어느 커밋을 되돌렸는지<br>메시지에 적혀 있어요", OR, 26, order=2, w=444))
x2, w2 = span_of(L, RS, rl[2], "origin/main")
o.append(underline(3, int(x2), int(x2 + w2), ty(RYY, 2, RS) + lh(RS) - 4, GH))
o.append(lab(1380, ty(RYY, 3, RS) + 10, "origin/main은 아직 1d726d0이에요.<br>GitHub에는 아직 안 올라갔어요", GH, 26, order=3, w=444))
W("record", o, "revert는 기록을 지우지 않고 한 줄을 더해요. 위에서부터 읽으면 실수한 1d726d0이 있고, 그 위에 그것을 되돌린 5ba62c5가 있어요. 나중에 누가 봐도 무슨 일이 있었는지 알 수 있어요. git log -1로 메시지 전체를 보면 This reverts commit 뒤에 되돌린 커밋의 전체 해시가 적혀 있어요. 마지막으로 origin/main 표시를 봐요. 아직 1d726d0에 있으니 GitHub에는 안 올라간 상태예요. 다음 장에서 push해요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# push & pull
o = [sec("share")] + head(P1, "push하면 lee는 평소처럼 pull만 해요", BL)
SS, SY = 24, 260
pk = C("push", 0)
pl = C("pull", 0) + C("pull", 1)
check_real(pk, "push")
check_real(pl, "pull")
o.append(lab(L, 200, "kim", KIM, 30))
o.append(term(pk, L, SY, 760, size=SS, tid="t-push", title="kim"))
o.append(lab(900, 200, "lee", LEE, 30, order=1))
o.append(term(pl, 900, SY, 924, size=SS, tid="t-pull", title="lee", attrs=SLIDE(1, 120, 0)))
o.append(run(2, *band(900, SY, 924, SS, 8)))
x0, w0 = span_of(900, SS, pl[-1], "lee.md")
o.append(underline(2, int(x0), int(x0 + w0), ty(SY, 10, SS) + lh(SS) - 4, GR))
o.append(lab(900, SY + theight(len(pl), SS) + 14, "lee.md가 돌아왔어요", GR, 28, order=2))
o.append(run_off(3))
o.append(lab(L, 520, "lee가 따로 할 일", SUB, 26, order=3))
o.append(lab(L, 562, "없어요", INK, 56, order=3))
o.append(lab(L, 650, "reset도, --force도,<br>파일 복구도 하지 않아요", SUB, 28, order=3, w=740))
W("share", o, "되돌리는 커밋도 보통 커밋이라서 평소처럼 git push origin main으로 올려요. lee는 평소처럼 git pull origin main을 치면 돼요. 출력이 Fast-forward이고 create mode 100644 lee.md가 보여요. 지워졌던 파일이 다시 생긴 거예요. 질문: 만약 kim이 revert 대신 reset으로 커밋을 지웠다면 lee는 무엇을 해야 했을까요? 4파트에서 직접 해 봐요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ======================================================================================
# part 2: several commits, conflict
# ======================================================================================
o = [sec("multi")] + head(P2, "여러 커밋은 새것부터 차례로 적어요", GR)
o.append(progress(2))
MS_, MY, MW = 22, 196, 1240
A_, B_ = "32e9d32", "e062c30"
ml0 = C("multi", 0, prompt="team-intro", keep=[0, 1, None])
ml1 = C("multi", 1)
ml2 = C("multi", 2, keep=[0, 1, 2, 3, None])
check_real(ml0 + ml1 + ml2, "multi")
ml = []
for l in ml0:
    if l[0] == "o" and l[1].startswith(A_):
        ml.append(("r", hl(l[1], [(A_, BL, 1)]), T_OUT))
    elif l[0] == "o" and l[1].startswith(B_):
        ml.append(("r", hl(l[1], [(B_, OR, 2)]), T_OUT))
    else:
        ml.append(l)
ml.append(("$", "team-intro", "git revert --no-edit " + hl(A_, [(A_, BL, 1)]) + " " + hl(B_, [(B_, OR, 2)]), "raw"))
for l in ml1[1:]:
    if "Revert \"docs: 공지에 장소 적기\"" in l[1]:
        ml.append(("r", hl(l[1], [(l[1], BL, 1)]), T_OUT))
    elif "Revert \"feat: 공지 추가\"" in l[1]:
        ml.append(("r", hl(l[1], [(l[1], OR, 2)]), T_OUT))
    else:
        ml.append(l)
ml += ml2
o.append(term(ml, L, MY, MW, size=MS_, tid="t-multi"))
o.append(lab(1380, ty(MY, 5, MS_) - 10, "1", BL, 40, weight=900, order=1))
o.append(lab(1430, ty(MY, 5, MS_) - 2, "가장 새 커밋 먼저", INK, 28, order=1))
o.append(lab(1380, ty(MY, 7, MS_) - 10, "2", OR, 40, weight=900, order=2))
o.append(lab(1430, ty(MY, 7, MS_) - 2, "그다음 커밋", INK, 28, order=2))
o.append(lab(1380, ty(MY, 11, MS_), "커밋이 두 개 생겼어요.<br>한 커밋이 하나씩 되돌려요", SUB, 26, order=3, w=444))
o.append(pen_box(3, L + 16, ty(MY, 11, MS_), MW - 32, lh(MS_) * 2, GR, 4))
o.append(why("새것부터 되돌려야 뒤 커밋이 고친 줄과 부딪히지 않아요", 4))
W("multi", o, "되돌릴 커밋이 여러 개면 해시를 새것부터 차례로 적어요. park이 공지 파일을 만들고 장소를 한 줄 더 적었는데, 금요일 발표가 취소돼서 둘 다 되돌리기로 했어요. git은 적은 순서대로 하나씩 되돌리고, 하나마다 되돌리는 커밋을 따로 만들어요. 순서를 거꾸로 적으면 장소를 적은 줄이 아직 있는데 파일을 통째로 지우려다 충돌이 나요. 질문: 커밋 다섯 개를 되돌리려면 어떻게 적을까요? 해시 다섯 개를 새것부터 적어요. 첫 log는 아래쪽을, 마지막 log도 아래쪽을 …로 줄였어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("multi", "여러 커밋과 충돌"))

# conflict
o = [sec("conflict")] + head(P2, "되돌릴 줄을 뒤 커밋이 또 고쳤으면 충돌이 나요", GR)
CS, CY, CWD = 22, 196, 1060
cl = C("conflict", 1) + C("conflict", 3)
check_real(cl, "conflict")
o.append(term(cl, L, CY, CWD, size=CS, tid="t-conf"))
CH = theight(len(cl), CS)
o.append(lspot(1, L, CY, CWD, CH, ty(CY, 4, CS), lh(CS) * 2, bg=T_BG, bar=RED))
o.append(lspot(3, L, CY, CWD, CH, ty(CY, 6, CS), lh(CS) * 6, bg=T_BG, bar=GR))
o.append(lspot_off(4))
# README line history
HX = 1220
o.append(lab(HX, 196, "README.md 첫 줄이 바뀐 순서", SUB, 26, order=2))
hist = [("b860ab0", "# team-intro", GRAY, ""), ("4aab595", "# 깃벗 팀", KIM, "되돌릴 커밋"), ("d683da1", "# 깃벗 팀 (3명)", LEE, "뒤에 lee가 같은 줄을 또 고침")]
hs = [f'<div{STAGGER(2, 260)} style="position:absolute;left:{HX}px;top:250px;width:604px;height:400px">']
for i, (hsh, txt, c, note) in enumerate(hist):
    hs.append(f'<div style="position:absolute;left:0;top:{i * 120}px;width:604px;height:110px">'
              + f'<div style="position:absolute;left:0;top:0;width:604px;height:2px;background:{LINE}"></div>'
              + p(f"position:absolute;left:0;top:16px;font-family:{MONO};font-size:24px;font-weight:700;color:{c}", hsh)
              + p(f"position:absolute;left:150px;top:12px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(txt))
              + p(f"position:absolute;left:150px;top:60px;font-size:22px;font-weight:700;color:{c}", e(note)) + '</div>')
hs.append('</div>')
o.append("".join(hs))
o.append(lab(HX, 640, "4aab595를 되돌리려면 # 깃벗 팀을<br># team-intro로 바꿔야 하는데,<br>지금 줄은 # 깃벗 팀 (3명)이에요.", INK, 26, order=2, w=604))
o.append(lab(HX, 800, "어느 쪽으로 할지 git이 정하지 못해요.", RED, 26, order=2, w=604))
ST = OUTL("conflict", 4)
o.append(lab(L, CY + CH + 30, "git status를 치면", SUB, 26, order=4))
o.append(lab(L, CY + CH + 70, ST[3], INK, 26, mono=True, order=4))
o.append(lab(L, CY + CH + 112, "되돌리는 중이라는 뜻이에요. 다음 장에서 마저 끝내요.", SUB, 26, order=4))
W("conflict", o, "되돌릴 줄을 뒤 커밋이 또 고쳤으면 revert도 충돌이 나요. 팀 이름을 원래 team-intro로 돌리기로 해서 kim이 4aab595를 되돌렸어요. 그런데 그 뒤에 lee가 같은 줄 끝에 (3명)을 붙였어요. git은 # 깃벗 팀을 # team-intro로 바꾸려는데 지금 줄이 # 깃벗 팀 (3명)이라 어떻게 바꿀지 몰라요. 7강에서 같은 줄을 둘이 고쳐서 난 충돌과 같은 원리예요. hint는 고친 뒤 add하고 git revert --continue, 그만두려면 git revert --abort를 치라고 해요. git status에도 You are currently reverting commit 4aab595.가 보여요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# resolve
o = [sec("resolve")] + head(P2, "충돌 표시를 고치고 add, 그리고 --continue", GR)
RZ = 22
MK = OUTL("conflict", 5)
FBW = 1100
FB = "position:absolute;left:96px;top:210px;width:" + str(FBW) + "px;height:{h}px;box-sizing:border-box;background:#FFFFFF;border:2px solid #D2CEC4;border-radius:14px;padding:22px 30px;font-family:" + MONO + f";font-size:{RZ}px;line-height:{lh(RZ)}px"
ROW = f"white-space:pre;font-size:{RZ}px;line-height:{lh(RZ)}px;height:{lh(RZ)}px"
NOTE = f"font-family:{SANS};font-size:22px;font-weight:700;color:{RED}"
ha = 44 + lh(RZ) * 5
# the notes on the marker lines are morph tokens found only in the first block, so they fade out with the markers
fa = [f'<div id="fa"{MORPH_FROM()} style="{FB.format(h=ha)}">',
      p(f"{ROW};color:{RED}", e(MK[0]) + "   " + tok("n1", "← HEAD = 지금 내 main", NOTE)),
      p(f"{ROW};color:{INK}", tok("h", "#") + " " + tok("n", "깃벗 팀") + " " + tok("c", "(3명)")),
      p(f"{ROW};color:{RED}", e(MK[2])),
      p(f"{ROW};color:{INK}", tok("h2", "#") + " " + tok("t", "team-intro")),
      p(f"{ROW};color:{RED}", e(MK[4]) + "   " + tok("n2", "← 4aab595 바로 전 모습", NOTE)), '</div>']
o.append("".join(fa))
fb = [f'<div id="fb"{MORPH(2, "fa")} style="{FB.format(h=ha)}">',
      p(f"{ROW};color:{INK}", tok("h2", "#") + " " + tok("t", "team-intro") + " " + tok("c", "(3명)")), '</div>']
o.append("".join(fb))
if tw(MK[4], RZ) + 3 * RZ * CW + tw("← 4aab595 바로 전 모습", 22, False) > FBW - 64:
    WARN.append("resolve: marker line too wide")
o.append(lab(1260, 226, "표시 세 줄을 지우고<br>남길 내용만 적어요", GR, 28, order=1, w=564))
o.append(lab(L, 196 + ha + 26, "README.md · VS Code에서 고쳐 저장", SUB, 22))
RT = 520
rl_ = C("resolve", 1) + C("resolve", 2)
check_real(rl_, "resolve")
o.append(term(rl_, L, RT, 1100, size=24, tid="t-resolve", attrs=bi("rise", 3)))
o.append(lab(L, RT + theight(len(rl_), 24) + 20, "편집기가 열리면 6쪽처럼 저장하고 닫아요", SUB, 24, order=3))
AX = 1260
al = C("abort", 0) + C("abort", 2)
check_real(al, "abort")
o.append(lab(AX, RT - 50, "그만두고 싶으면", SUB, 26, order=4))
o.append(term(al, AX, RT, 564, size=24, tid="t-abort", attrs=bi("rise", 4)))
o.append(lab(AX, RT + theight(len(al), 24) + 20, "revert 전으로 돌아가요", SUB, 24, order=4))
o.append(why("충돌을 푼 뒤 되돌리기를 마저 끝낼지 그만둘지 git에게 알려 줘요", 5))
W("resolve", o, "충돌 표시가 있는 파일을 고치고, add하고, git revert --continue로 마저 끝내요. <<<<<<< HEAD 아래는 지금 내 main의 줄이고, >>>>>>> parent of 4aab595 위는 4aab595 바로 전의 줄이에요. 이름은 team-intro로 돌리고 (3명)은 남기기로 했으니 # team-intro (3명)으로 적고 표시 세 줄은 지워요. 7강에서 충돌을 푼 방법과 같아요. 마지막만 git commit 대신 git revert --continue예요. 이때 편집기가 열리고 메시지 아래에 # Conflicts: 줄이 보여요. 그대로 저장하고 닫으면 돼요. 손대기 전으로 돌아가고 싶으면 git revert --abort를 쳐요. 파일 내용은 실제 출력이고, 흰 칸은 VS Code에서 연 README.md를 다시 그린 것이에요. 실습 스크립트에서는 printf로 파일을 고쳤어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ======================================================================================
# part 3: merge commit and PR
# ======================================================================================
o = [sec("merge-err")] + head(P3, "PR로 합친 merge 커밋은 그냥 되돌리면 멈춰요", PUR)
o.append(progress(3))
GS_, GY, GW = 22, 196, 1380
gl = C("merge-pull", 1, keep=[0, 1, 2, None]) + C("merge-err", 0)
check_real(gl[:5], "merge-pull")
check_real(gl[5:], "merge-err")
o.append(term(gl, L, GY, GW, size=GS_, tid="t-merr"))
o.append(pen_box(1, L + 16, ty(GY, 6, GS_), GW - 32, lh(GS_) * 2, RED, 4))
for k, (sub, t, c, yy) in enumerate([("is a merge", "merge 커밋이에요", PUR, 640), ("no -m option was given", "어느 쪽을 기준으로 할지<br>알려 주지 않았어요", RED, 640)]):
    x0, w0 = span_of(L, GS_, gl[6], sub)
    o.append(underline(2 + k, int(x0), int(x0 + w0), ty(GY, 6, GS_) + lh(GS_) - 3, c))
    lx = (760, 1130)[k]
    cxx = int(x0 + w0 / 2)
    o.append(lead(cxx, yy - 10, cxx, ty(GY, 6, GS_) + lh(GS_) + 6, c, order=2 + k))
    o.append(lab(lx, yy, sub, c, 28, mono=True, order=2 + k))
    o.append(lab(lx, yy + 46, t, INK, 28, order=2 + k, w=600))
o.append(caption("PR을 Create a merge commit으로 합친 커밋은 부모가 둘이라 이 메시지가 나와요.", 860, order=4, size=30))
W("merge-err", o, "PR을 합친 merge 커밋을 그냥 revert하면 멈춰요. lee가 feature/menu 이름표에서 메뉴판을 만들고 PR #3을 올렸고, kim이 9강에서 본 Create a merge commit으로 합쳤어요. 그런데 메뉴판을 다음 주에 공개하기로 해서 되돌리려고 해요. git은 is a merge but no -m option was given이라며 멈춰요. merge 커밋에는 부모가 둘이라 어느 쪽을 기준으로 되돌릴지 알려 줘야 해요. 다음 장에서 부모 둘을 봐요. fatal: revert failed라도 아무것도 바뀌지 않았으니 걱정하지 않아도 돼요. PR #3 merge는 스크립트에서 git merge --no-ff로 GitHub과 같은 merge 커밋을 만들었어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("merge", "merge 커밋과 PR"))

# parents
o = [sec("parents")] + head(P3, "merge 커밋에는 부모가 둘이에요", PUR)
PS, PY, PW = 22, 196, 1230
P1H, P2H = "97cb7b9", "5404e6d"
pl_ = C("merge-err", 1)
check_real(pl_, "merge-err")
pl2 = []
for l in pl_:
    if l[1].startswith("Merge: "):
        pl2.append(("r", hl(l[1], [(P1H, BL, 1), (P2H, GR, 2)]), T_OUT))
    else:
        pl2.append(l)
o.append(term(pl2, L, PY, PW, size=PS, tid="t-parents"))
MY_, BY_ = 680, 820
o.append(lane(L, 1400, MY_, "main", INK))
o.append(lane(L, 1400, BY_, "feature/menu", LEE, size=22))
o.append(dot(560, MY_, KIM, label=P1H, lcolor=BL, attrs=bi("pop", 1)))
o.append(dot(560, BY_, LEE, label="d3901b1"))
o.append(dot(760, BY_, LEE, label=P2H, lcolor=GR, attrs=bi("pop", 2)))
o.append(path_svg(f"M582,{MY_} L1078,{MY_}", BL, order=1, width=6, arrow=False))
o.append(path_svg(f"M782,{BY_} C960,{BY_} 960,{MY_ + 10} 1082,{MY_ + 14}", GR, order=2, width=6, arrow=False))
o.append(dot(1100, MY_, GRAY, "m", r=26, label="4eb1e87", lcolor=INK))
o.append(lab(780, MY_ - 64, "1번 부모 = 합치기 전 main", BL, 26, order=1))
o.append(lab(1000, BY_ + 20, "2번 부모 = feature/menu의 끝", GR, 26, order=2))
o.append(lab(1440, 650, "-m 1", PUR, 56, mono=True, order=3))
o.append(lab(1440, 730, "1번 부모 쪽에서 보면 이 합치기가<br>가져온 변경을 빼 달라는 뜻이에요", INK, 24, order=3, w=384))
o.append(why("PR을 합친 커밋은 main이 1번 부모라서, PR을 되돌릴 때는 거의 늘 -m 1이에요", 4))
W("parents", o, "merge 커밋에는 부모가 둘이고, -m 1은 1번 부모를 기준으로 삼으라는 뜻이에요. git log -1로 보면 Merge: 줄에 해시가 둘 있어요. 앞의 97cb7b9가 1번 부모, 합치기 직전의 main이에요. 뒤의 5404e6d가 2번 부모, feature/menu 이름표가 가리키던 마지막 커밋이에요. -m 1을 주면 main 쪽에서 볼 때 이 합치기가 들여온 것, 곧 PR의 변경 전체를 빼요. PR을 GitHub에서 합치면 main이 늘 1번 부모라서 거의 언제나 -m 1이에요. -m 2를 주면 feature/menu 쪽을 기준으로 삼아서, 그동안 main에 들어온 변경을 빼 버려요. 터미널은 실제 출력이고, 아래 점 그림은 그 두 부모를 그린 것이에요. 9강에서 본 merge 커밋 그림과 같은 모양이에요.")

# -m 1
o = [sec("m1")] + head(P3, "-m 1로 되돌리면 PR이 들여온 파일이 빠져요", PUR)
QS, QY, QW = 22, 196, 1280
ql = C("merge-m1", 0, show_cmd="git revert -m 1 --no-edit 4eb1e87") + C("merge-m1", 1) + C("merge-m1", 2)
check_real(ql, "merge-m1")
o.append(term(ql, L, QY, QW, size=QS, tid="t-m1"))
QH = theight(len(ql), QS)
o.append(pen_box(1, L + 16, ty(QY, 3, QS), QW - 32, lh(QS), RED, 4))
o.append(lab(1420, ty(QY, 3, QS) - 10, "menu.md가 빠져요", RED, 28, order=1))
o.append(zoom(2, L, ty(QY, 11, QS) - 10, QW, lh(QS) * 2 + 20, pad=60, max_scale=1.8))
o.append(zoom_off(3))
x0, w0 = span_of(L, QS, ql[12], "97cb7b90ece193d80bfbeb1cc8dac8622646f961")
o.append(underline(3, int(x0), int(x0 + w0), ty(QY, 12, QS) + lh(QS) - 3, BL))
o.append(lab(1420, ty(QY, 11, QS) - 30, "1번 부모 97cb7b9를<br>기준으로 했다는 기록", BL, 26, order=3, w=404))
x1, w1 = span_of(L, QS, ql[-1], "README.md  kim.md  lee.md")
o.append(underline(4, int(x1), int(x1 + w1), ty(QY, len(ql) - 1, QS) + lh(QS) - 3, GR))
o.append(lab(1420, ty(QY, len(ql) - 1, QS) - 4, "메뉴판 전의 main", GR, 28, order=4))
W("m1", o, "-m 1을 붙이면 merge 커밋도 보통 커밋처럼 되돌아가요. 결과 줄을 보면 delete mode 100644 menu.md, PR이 들여온 파일이 빠졌어요. git log -1을 보면 메시지 끝에 reversing changes made to 97cb7b9…가 붙어요. 1번 부모를 기준으로 되돌렸다는 기록이에요. ls로 보면 메뉴판이 들어오기 전의 main과 같아요. lee의 feature/menu 이름표와 그 커밋 두 개는 지워지지 않고 그대로 있어요. 이 점이 5파트에서 다시 살릴 때 중요해요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# GitHub Revert button (redrawn)
o = [sec("button")] + head(P3, "GitHub PR 화면의 Revert 버튼으로도 할 수 있어요", PUR)
BX, BY, BW, BH = L, 196, 1000, 740


def chip(text, bg, color="#FFFFFF", size=22):
    return f'<span style="display:inline-block;font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:999px;padding:4px 18px;white-space:nowrap">{e(text)}</span>'


def btn(text, bid=None, primary=False, size=22, attrs=""):
    i = f' id="{bid}"' if bid else ""
    st = (f"color:#FFFFFF;background:{GR};border:1px solid {GR};" if primary else f"color:{INK};background:#F6F8FA;border:1px solid #D0D7DE;")
    return f'<span{i}{attrs} style="display:inline-block;font-size:{size}px;font-weight:700;{st}border-radius:10px;padding:8px 22px;white-space:nowrap">{e(text)}</span>'


def browser(x, y, w, h, url, inner, bid, attrs="", shadow=SH_HERO):
    return (f'<div id="{bid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;overflow:hidden;box-shadow:{shadow}">'
            '<div style="position:absolute;left:0;top:0;width:100%;height:52px;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
            + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
            + p(f"margin-left:14px;font-family:{SANS};font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", e(url))
            + f'</div><div style="position:absolute;left:0;top:52px;width:{w}px;height:{h - 52}px">{inner}</div></div>')


pg = []
pg.append(p(f"position:absolute;left:40px;top:28px;font-size:34px;font-weight:700;color:{INK};white-space:nowrap", 'feat: 메뉴판 추가 <span style="color:#8C959F;font-weight:400">#3</span>'))
pg.append(f'<div style="position:absolute;left:40px;top:92px;display:flex;flex-direction:row;align-items:center;gap:14px">' + chip("Merged", GH)
          + p(f"font-size:22px;color:{SUB};white-space:nowrap", "<b>kim</b> merged 2 commits into <code style=\"font-family:" + MONO + "\">main</code> from <code style=\"font-family:" + MONO + "\">feature/menu</code>") + '</div>')
pg.append(hair(40, 150, BW - 80, "#D8DEE4"))
tl_ = [(LEE, "lee", "added 2 commits"), (None, "", "feat: 메뉴판 추가 · d3901b1"), (None, "", "feat: 메뉴판에 가격 적기 · 5404e6d")]
for i, (c, who_, t) in enumerate(tl_):
    yy = 180 + i * 50
    if c:
        pg.append(f'<div style="position:absolute;left:40px;top:{yy}px;width:30px;height:30px;border-radius:50%;background:{c}"></div>')
        pg.append(p(f"position:absolute;left:84px;top:{yy - 2}px;font-size:22px;color:{SUB};white-space:nowrap", f"<b style=\"color:{INK}\">{who_}</b> {e(t)}"))
    else:
        pg.append(p(f"position:absolute;left:84px;top:{yy - 2}px;font-family:{MONO};font-size:20px;color:{INK};white-space:nowrap", e(t)))
MRY = 360
pg.append(f'<div id="mrow" style="position:absolute;left:40px;top:{MRY}px;width:{BW - 80}px;height:70px;display:flex;flex-direction:row;align-items:center;gap:14px">'
          + f'<div style="width:30px;height:30px;border-radius:50%;background:{GH}"></div>'
          + p(f"font-size:22px;color:{SUB};white-space:nowrap", f"<b style=\"color:{INK}\">kim</b> merged commit <code style=\"font-family:{MONO};color:{INK}\">4eb1e87</code> into <code style=\"font-family:{MONO};color:{INK}\">main</code>")
          + '<div style="flex:1"></div>' + btn("Revert", "btn-revert") + '</div>')
pg.append(f'<div style="position:absolute;left:40px;top:470px;width:{BW - 80}px;height:170px;box-sizing:border-box;border:1px solid #D0D7DE;border-radius:12px;padding:26px 30px;display:flex;flex-direction:row;align-items:center;gap:22px">'
          + f'<div style="width:48px;height:48px;flex:none;border-radius:50%;background:{GH};color:#FFFFFF;font-size:26px;font-weight:900;line-height:48px;text-align:center">✓</div>'
          + '<div style="flex:1">' + p(f"font-size:24px;font-weight:700;color:{INK}", "Pull request successfully merged and closed")
          + p(f"font-size:20px;color:{SUB};margin-top:6px", "You're all set — the feature/menu branch can be safely deleted.") + '</div>'
          + btn("Delete branch") + '</div>')
o.append(browser(BX, BY, BW, BH, "github.com/kim/team-intro/pull/3", "".join(pg), "pr3"))
rb = (BX + BW - 40 - 130, BY + 52 + MRY + 12, 130, 46)
o.append(cursor(1, rb[0] + rb[2] // 2, rb[1] + rb[3] // 2))
o.append(ring(1, *rb, RED, 5))
o.append(lab(1140, 220, "1 · 합쳐진 PR을 열고", INK, 28, order=1))
o.append(lab(1140, 262, "아래쪽 Revert를 눌러요", INK, 28, order=1))
o.append(cursor_off(2))
pg2 = []
pg2.append(p(f"position:absolute;left:32px;top:22px;font-size:26px;font-weight:700;color:{INK};white-space:nowrap", "Open a pull request"))
pg2.append(p(f"position:absolute;left:32px;top:66px;font-family:{MONO};font-size:19px;color:{SUB};white-space:nowrap", "base: main ← compare: revert-3-feature/menu"))
pg2.append(f'<div style="position:absolute;left:32px;top:108px;width:620px;height:50px;box-sizing:border-box;border:1px solid #D0D7DE;border-radius:10px;padding:0 16px;display:flex;align-items:center">'
           + p(f"font-size:22px;color:{INK};white-space:nowrap", 'Revert "feat: 메뉴판 추가"') + '</div>')
pg2.append(f'<div style="position:absolute;left:32px;top:170px;width:620px;height:60px;box-sizing:border-box;border:1px solid #D0D7DE;border-radius:10px;padding:12px 16px">'
           + p(f"font-size:20px;color:{INK};white-space:nowrap", "Reverts kim/team-intro#3") + '</div>')
pg2.append(f'<div style="position:absolute;right:32px;top:244px">' + btn("Create pull request", primary=True) + '</div>')
SX, SYY, SW, SH2 = 1140, 540, 684, 360
o.append(browser(SX, SYY, SW, SH2, "github.com/kim/team-intro/compare/…", "".join(pg2), "pr4", attrs=SLIDE(2, 300, 200), shadow=SH_SAT))
o.append(lab(1140, 480, "2 · 되돌리는 새 PR이 만들어져요", INK, 28, order=2))
o.append(lab(1140, 920, "PR #4를 합쳐야 main이 바뀌어요", PUR, 26, order=3))
o.append(pulse(3, "pr4"))
o.append(why("되돌리는 일도 PR로 올려서, 팀이 보고 나서 합쳐요", 4))
W("button", o, "GitHub에서는 합쳐진 PR 화면 아래쪽의 Revert 버튼으로 같은 일을 해요. 누르면 main에 바로 들어가지 않고, 되돌리는 커밋을 담은 새 PR이 만들어져요. 이 새 PR을 리뷰하고 Merge pull request로 합쳐야 main이 바뀌어요. 저장소에 쓰기 권한(write)이 있어야 버튼이 보여요. 안 보이면 레포를 만든 사람이나 관리자(Admin)에게 권한을 받아요. 리뷰하고 합치는 흐름은 14강(코드 리뷰와 PR 병합)에서 다뤄요. 화면은 GitHub 공식 문서(Reverting a pull request)의 순서를 보고 다시 그린 화면이에요. 새 PR의 이름표 revert-3-feature/menu, 제목, 본문 Reverts kim/team-intro#3은 GitHub이 보통 붙이는 이름이고, 문서에는 적혀 있지 않아서 실제 화면과 조금 다를 수 있어요.")

# after the button
o = [sec("button-after")] + head(P3, "Revert PR을 합치면 main에 커밋이 두 개 생겨요", PUR)
US, UY, UW = 20, 196, 1300
ul = C("button-pull", 0, keep=[None, 4, 5, 6, 7]) + C("button-pull", 1, keep=[0, 1, 2, 3, None]) + C("button-pull", 2)
check_real(ul, "button-pull")
ul2 = []
for l in ul:
    if l[0] == "o" and l[1].startswith("30f8e40"):
        ul2.append(("r", hl(l[1], [("30f8e40", PUR, 2)]), T_OUT))
    else:
        ul2.append(l)
o.append(term(ul2, L, UY, UW, size=US, tid="t-after", title="kim"))
UH = theight(len(ul2), US)
o.append(lspot(1, L, UY, UW, UH, ty(UY, 7, US), lh(US) * 2, bg=T_BG, bar=PUR))
o.append(lab(1440, ty(UY, 7, US) - 8, "PR #4를 합친 merge 커밋", INK, 26, order=1, w=384))
o.append(lab(1440, ty(UY, 8, US) + 20, "그 안의 되돌리는 커밋", PUR, 26, order=2, w=384))
o.append(lab(1440, ty(UY, 8, US) + 60, "15쪽에서 터미널로<br>만든 것과 같은 일이에요", SUB, 24, order=2, w=384))
o.append(lspot_off(3))
o.append(caption("버튼은 git revert -m 1을 GitHub에서 대신 해 주고, 그 결과를 PR로 감싸 줘요.", UY + UH + 40, order=3, size=30))
W("button-after", o, "Revert PR을 합치면 main에 커밋이 두 개 생겨요. 아래 30f8e40은 PR #3의 merge 커밋을 -m 1로 되돌린 커밋이고, 위 0edcbc2는 PR #4를 합친 merge 커밋이에요. 터미널에서 git revert -m 1을 치고 push한 것과 파일 결과는 같아요. 차이는 PR을 한 번 거친다는 것뿐이에요. 팀원은 평소처럼 pull하면 menu.md가 사라져요. pull 출력의 앞 네 줄과 log 아래쪽은 …로 줄였어요. 스크립트에서는 버튼이 하는 일을 이름표 만들기, git revert -m 1, push, merge --no-ff로 똑같이 따라 했어요. 그래서 해시가 15쪽 데모와 같아요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ======================================================================================
# part 4: compare with reset / --force
# ======================================================================================
o = [sec("reset-push")] + head(P4, "push한 커밋을 reset으로 지우면 push가 거절돼요", RED)
o.append(progress(4))
XS, XY, XW = 22, 196, 1240
xl = C("reset", 0, keep=[0, 1, None]) + C("reset", 1) + C("reset", 3)
check_real(xl, "reset")
o.append(term(xl, L, XY, XW, size=XS, tid="t-reset", title="kim · push한 뒤 reset을 쳤다면"))
o.append(run(1, *band(L, XY, XW, XS, 4, 2)))
o.append(run_off(2))
rj = [i for i, l in enumerate(xl) if "rejected" in l[1]][0]
x0, w0 = span_of(L, XS, xl[rj], "(non-fast-forward)")
o.append(pen_box(2, int(x0) - 8, ty(XY, rj, XS) + 1, int(w0) + 16, lh(XS) - 2, RED, 4))
LX2 = 1380
o.append(lane(LX2, 1824, 320, "GitHub", GH, order=2, size=24))
o.append(lane(LX2, 1824, 460, "kim", KIM, order=2, size=24))
o.append(dot(1560, 320, LEE, attrs=bi("fade", 2)))
o.append(dot(1700, 320, KIM, "x", attrs=bi("fade", 2)))
o.append(dot(1560, 460, LEE, attrs=bi("fade", 2)))
o.append(lab(LX2, 540, "GitHub이 한 칸 앞서 있어서<br>그대로 올리면 1d726d0이<br>사라져요. 그래서 막아요.", INK, 26, order=2, w=444))
o.append(lab(LX2, 700, "hint대로 pull 하면<br>1d726d0이 다시 내려와요.", SUB, 26, order=3, w=444))
o.append(lab(LX2, 800, "처음부터 revert가 맞아요.", RED, 28, order=3))
W("reset-push", o, "push한 커밋을 reset으로 지우면 내 컴퓨터만 바뀌고, push는 거절돼요. 1파트 처음으로 돌아가서 kim이 revert 대신 7강 케이스 8의 git reset --hard HEAD~1을 쳤다고 해 볼게요. 내 log에서는 1d726d0이 사라졌어요. 그런데 GitHub에는 아직 있어서 push하면 non-fast-forward로 거절돼요. 7강에서 lee의 push가 거절된 장면과 같은 메시지예요. hint대로 git pull origin main을 치면 1d726d0이 그대로 다시 내려와요. 결국 revert를 해야 해요. reset을 쳐 버렸다면 당황하지 말고 pull로 다시 받은 뒤 revert하면 돼요. 이 장과 다음 장은 1파트 직전 상태를 복사한 저장소에서 실행했어요. 첫 log는 아래쪽을 …로 줄였어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("reset", "reset과 비교"))

# --force
o = [sec("force")] + head(P4, "--force로 밀어 올리면 lee가 올린 커밋까지 지워져요", RED)
FY0 = {"gh": 300, "kim": 430, "lee": 560}
for k, nm, c in (("gh", "GitHub", GH), ("kim", "kim", KIM), ("lee", "lee", LEE)):
    o.append(lane(L, 1130, FY0[k], nm, c, size=26))
DX = [420, 620, 820]
o.append(dot(DX[0], FY0["gh"], LEE, label="d683da1"))
o.append(dot(DX[1], FY0["gh"], KIM, "x", did="g-x", label="1d726d0", lcolor=RED))
o.append(dot(DX[2], FY0["gh"], LEE, did="g-c", label="cbb1b7c", lcolor=GR))
o.append(dot(DX[0], FY0["kim"], LEE))
o.append(dot(DX[0], FY0["lee"], LEE))
o.append(dot(DX[1], FY0["lee"], KIM, "x"))
o.append(dot(DX[2], FY0["lee"], LEE))
o.append(lab(700, FY0["lee"] + 32, "lee가 lee.md를 다시 만들어 push", GR, 22))
for i, did in enumerate(("g-x", "g-c")):
    xx = DX[1 + i]
    o.append(f'<div{bi("fade", 2)} style="position:absolute;left:{xx - 34}px;top:{FY0["gh"] - 34}px;width:68px;height:68px;border-radius:50%;background:{BG}"></div>')
    o.append(dot(xx, FY0["gh"], GRAY, "g", attrs=bi("fade", 2)))
o.append(path_svg(f"M960,{FY0['kim'] - 20} L960,{FY0['gh'] + 26}", RED, order=1, width=5))
o.append(lab(978, (FY0["gh"] + FY0["kim"]) // 2 - 16, "push --force", RED, 24, mono=True, order=1))
o.append(lab(1260, 280, "GitHub에서 사라진 커밋", RED, 28, order=2))
o.append(lab(1260, 324, "1d726d0과 lee의 cbb1b7c", INK, 28, order=2))
o.append(lab(1260, 400, "lee는 fetch를 해 보고서야 알아요.", SUB, 26, order=3))
fk = C("force", 0)
fl_ = C("force-after", 0)
check_real(fk, "force")
check_real(fl_, "force-after")
o.append(term(fk, L, 700, 820, size=20, tid="t-force", title="kim", attrs=bi("rise", 1)))
o.append(term(fl_, 960, 700, 864, size=20, tid="t-fetch", title="lee", attrs=bi("rise", 3)))
o.append(pen_box(3, 960 + 16, ty(700, 2, 20), 864 - 32, lh(20), RED, 4))
o.append(caption("그래서 이 과정에서는 push한 커밋을 reset하거나 --force로 올리지 않아요.", 930, order=4, size=30))
W("force", o, "--force는 GitHub 기록을 내 기록으로 덮어써서, 그사이 다른 사람이 올린 커밋까지 지워요. 앞 장에서 거절된 kim이 hint 대신 git push --force origin main을 쳤다고 해 볼게요. 마침 그사이 lee가 사라진 lee.md를 다시 만들어 cbb1b7c로 push해 뒀어요. kim의 force push는 GitHub을 kim 컴퓨터와 똑같이 맞추니까 1d726d0뿐 아니라 lee의 cbb1b7c도 GitHub에서 사라져요. kim의 출력에는 forced update 한 줄뿐이라 kim은 lee 커밋이 지워진 줄도 몰라요. lee는 나중에 fetch를 해 보고서야 알아요. 7강에서도 --force는 쓰지 않는다고 했어요. 혼자 쓰는 저장소여도 이 과정에서는 revert만 써요. 실습은 1파트 직전 상태를 복사한 저장소에서 했고, 점 그림은 그 실행 결과를 그린 것이에요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ======================================================================================
# part 5: real situations
# ======================================================================================
o = [sec("rerevert")] + head(P5, "실제 상황 1 · 되돌린 PR을 다시 넣고 싶어요", OR)
o.append(progress(5))
VSZ, VY0, VW = 24, 196, 1180
vl_ = (C("remerge", 3) + C("remerge", 4) + C("rerevert", 1, show_cmd="git revert --no-edit 30f8e40")
       + C("rerevert", 3))
check_real(vl_[:4], "remerge")
check_real(vl_[4:], "rerevert")
o.append(term(vl_, L, VY0, VW, size=VSZ, tid="t-rerevert", title="lee"))
VH = theight(len(vl_), VSZ)
o.append(lspot(1, L, VY0, VW, VH, ty(VY0, 0, VSZ), lh(VSZ) * 4, bg=T_BG, bar=RED))
o.append(lab(1320, ty(VY0, 0, VSZ), "다시 merge해도", INK, 28, order=1))
o.append(lab(1320, ty(VY0, 0, VSZ) + 44, "Already up to date.", RED, 26, mono=True, order=1))
o.append(lab(1320, ty(VY0, 0, VSZ) + 90, "menu.md가 안 돌아와요", INK, 28, order=1))
o.append(lspot(2, L, VY0, VW, VH, ty(VY0, 4, VSZ), lh(VSZ) * 7, bg=T_BG, bar=GR))
x0, w0 = span_of(L, VSZ, vl_[5], "Reapply")
o.append(underline(2, int(x0), int(x0 + w0), ty(VY0, 5, VSZ) + lh(VSZ) - 4, GR))
o.append(lab(1320, ty(VY0, 5, VSZ) - 10, "되돌린 커밋 30f8e40을", INK, 28, order=2))
o.append(lab(1320, ty(VY0, 5, VSZ) + 34, "또 되돌리면 돌아와요", GR, 28, order=2))
o.append(lab(1320, ty(VY0, 5, VSZ) + 90, "Reapply = 다시 적용", SUB, 26, order=2))
o.append(lspot_off(3))
o.append(why("PR 커밋은 이미 main 기록 안에 있어서, 다시 합치는 게 아니라 되돌림을 되돌려요", 3))
W("rerevert", o, "되돌린 PR을 다시 넣을 때는 그 revert 커밋을 한 번 더 revert해요. 다음 주가 되어 메뉴판을 공개하기로 했어요. lee가 git merge feature/menu로 다시 합치려 하면 Already up to date.가 나오고 아무것도 안 바뀌어요. lee의 두 커밋은 이미 main 기록 안에 있거든요. git은 이미 합친 것으로 보고, 그 뒤에 되돌린 커밋이 변경을 빼고 있는 거예요. 그래서 되돌린 커밋 30f8e40을 다시 revert해요. git 2.43은 이런 커밋 메시지를 Reapply로 시작해요. 더 오래된 git에서는 Revert \"Revert ...\"로 보여요. GitHub에서는 PR #4 화면의 Revert 버튼이 같은 일을 해요. 메뉴판을 고쳐서 넣고 싶다면 이렇게 되살린 뒤에 고치는 커밋을 더 올려요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("real", "실제 상황과 정리"))

# secret
o = [sec("secret")] + head(P5, "실제 상황 2 · 비밀 값을 push했어요", OR)
ZS, ZY, ZW = 22, 250, 1180
zl = (C("secret", 4, prompt="cafe-app", show_cmd="git revert --no-edit 8dd0ac1") + C("secret", 5, prompt="cafe-app") + C("secret", 6, prompt="cafe-app")
      + C("secret", 7, prompt="cafe-app", keep=[0, 4, None, 12]))
check_real(zl, "secret")
o.append(lab(L, 196, "kim이 cafe-app에 결제 키를 담은 .env를 커밋하고 push했어요 (8dd0ac1)", SUB, 26))
o.append(term(zl, L, ZY, ZW, size=ZS, tid="t-secret", title="kim · ~/practice/cafe-app"))
lsl = [i for i, l in enumerate(zl) if l[0] == "o" and l[1].startswith(".  ..")][0]
x0, w0 = span_of(L, ZS, zl[lsl], zl[lsl][1])
o.append(underline(1, int(x0), int(x0 + w0), ty(ZY, lsl, ZS) + lh(ZS) - 4, GR))
o.append(lab(1320, ty(ZY, lsl, ZS) - 12, "내 폴더의 .env도<br>같이 없어졌어요", RED, 28, order=1))
kl_ = len(zl) - 1
o.append(spot(2, L + 16, ty(ZY, kl_, ZS), int(tw(zl[kl_][1], ZS)) + 40, lh(ZS), pad=10, r=10))
o.append(lab(1320, ty(ZY, kl_, ZS) - 34, "그런데 기록에는<br>키가 그대로 있어요", RED, 30, order=2, w=504))
o.append(spot_off(3))
ZB = ZY + theight(len(zl), ZS) + 36
o.append(lab(L, ZB + 4, "할 일", SUB, 26, order=3))
o.append(lab(L + 110, ZB, "1. 키를 새로 발급받아 옛 키를 못 쓰게 해요", INK, 30, order=3))
o.append(lab(L + 110, ZB + 50, "2. git rm --cached .env와 .gitignore로 빼요. 내 파일은 남아요", INK, 30, order=3))
o.append(lab(L + 110, ZB + 104, "자세한 순서는 17강 'API 키와 환경 변수 관리'를 봐요", SUB, 24, order=3))
W("secret", o, "비밀 값을 push했다면 revert만으로는 부족해요. 키를 새로 발급받는 게 먼저예요. revert하면 파일은 사라지지만, git show 8dd0ac1을 치면 키가 그대로 보여요. GitHub에서도 그 커밋을 열면 누구나 볼 수 있어요. 그래서 키를 발급한 서비스에서 옛 키를 폐기하고 새 키를 받아요. revert로 뺄 때는 하나 더 있어요. .env를 넣은 커밋을 되돌리는 거라 내 폴더의 .env도 같이 지워져요. 화면의 ls -a에도 없어요. 내 파일은 남기고 레포에서만 빼려면 17강처럼 git rm --cached .env를 치고 .gitignore에 .env를 적어 커밋해요. 이미 revert했다면 .gitignore에 .env부터 적고, .env를 새로 만들어 새 키를 넣어요. 기록에서까지 지우는 방법은 이 과정에서 다루지 않아요. 자세한 순서는 17강(API 키와 환경 변수 관리)을 봐요. 화면의 키는 데모용 가짜 값이에요. git show는 커밋 줄, 메시지, 키가 든 줄만 남기고 나머지는 …로 줄였어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# pushed or not
o = [sec("pushed")] + head(P5, "실제 상황 3 · push했는지 헷갈릴 때", OR)
KS2, KY2, KW2 = 28, 230, 1100
kk = C("pushed", 3, prompt="cafe-app") + C("pushed", 4, prompt="cafe-app")
check_real(kk, "pushed")
o.append(term(kk, L, KY2, KW2, size=KS2, tid="t-pushed", title="kim · ~/practice/cafe-app"))
x0, w0 = span_of(L, KS2, kk[3], "origin/main")
o.append(underline(1, int(x0), int(x0 + w0), ty(KY2, 3, KS2) + lh(KS2) - 4, GH))
o.append(lab(1240, ty(KY2, 3, KS2) - 120, "origin/main = 마지막으로<br>받아 온 GitHub의 main", GH, 26, order=1, w=584))
BXR = L + KW2 + 24
o.append(f'<div{bi("fade", 2)} style="position:absolute;left:{BXR}px;top:{ty(KY2, 2, KS2) + 4}px;width:8px;height:{lh(KS2) - 8}px;border-radius:4px;background:{GR}"></div>')
o.append(lab(BXR + 30, ty(KY2, 2, KS2) - 4, "위쪽: 내 컴퓨터에만 → reset 해도 돼요", GR, 28, order=2))
o.append(f'<div{bi("fade", 3)} style="position:absolute;left:{BXR}px;top:{ty(KY2, 3, KS2) + 4}px;width:8px;height:{lh(KS2) * 3 - 8}px;border-radius:4px;background:{RED}"></div>')
o.append(lab(BXR + 30, ty(KY2, 3, KS2) + 30, "여기부터: GitHub에도 → revert", RED, 28, order=3))
o.append(lab(L, KY2 + theight(len(kk), KS2) + 50, "먼저 git fetch origin으로 origin/main 표시를 새로 받아 와요.", INK, 32, order=4))
o.append(lab(L, KY2 + theight(len(kk), KS2) + 104, "push 전이면 2강과 7강 케이스 8처럼 reset으로 고쳐도 돼요.", SUB, 28, order=4))
W("pushed", o, "push했는지 헷갈리면 git fetch origin 뒤에 git log --oneline에서 origin/main 표시를 찾아요. origin/main은 마지막으로 받아 온 GitHub main의 위치예요. 그보다 위에 있는 커밋은 아직 내 컴퓨터에만 있어요. 이 커밋은 2강이나 7강 케이스 8처럼 reset으로 고쳐도 아무도 몰라요. origin/main이 붙은 커밋과 그 아래는 이미 GitHub에 있으니 revert해요. fetch를 먼저 하는 까닭은 다른 컴퓨터에서 push했을 수도 있어서예요. 질문: 0b7deba를 고쳐서 다시 커밋하고 싶다면 무엇을 칠까요? git reset HEAD~1이에요. 적어 둔 영업시간은 README.md에 남아요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# summary table
o = [sec("summary")] + head("정리", "push 전에는 reset, push 뒤에는 revert예요", INK)
o.append(lab(L + 300, 230, "push 전", BL, 34))
o.append(lab(L + 300, 278, "내 컴퓨터에만", SUB, 24))
o.append(lab(L + 1040, 230, "push 뒤", RED, 34))
o.append(lab(L + 1040, 278, "GitHub에도", SUB, 24))
cells = [("혼자 쓰는 레포", [("git reset HEAD~1", "고쳐서 다시 커밋해요 (2강). 내용은 남아요"), ("git revert --no-edit 해시", "+ git push origin main")]),
         ("팀 레포", [("git branch 이름 → git reset --hard", "7강 케이스 8. git status가 깨끗할 때만 쳐요"), ("git revert --no-edit 해시", "PR이면 -m 1이나 Revert 버튼")])]
for r, (rn, cc) in enumerate(cells):
    y = 360 + r * 230
    o.append(hair(L, y, 1728))
    o.append(lab(L, y + 40, rn, INK, 32, order=1 + r))
    for k, (cmd, d) in enumerate(cc):
        x = L + 300 + k * 740
        o.append(lab(x, y + 36, e(cmd), INK, 30, mono=True, order=1 + r))
        o.append(lab(x, y + 90, e(d), SUB, 26, order=1 + r))
o.append(hair(L, 360 + 2 * 230, 1728))
o.append(f'<div{bi("fade", 3)} style="position:absolute;left:{L + 1020}px;top:362px;width:708px;height:456px;background:{tint(RED, .06)};border-left:6px solid {RED}"></div>')
o.append(lab(L, 870, "혼자 쓰는 레포여도 push 뒤에는 revert예요. --force는 이 과정에서 쓰지 않아요.", INK, 32, order=3))
W("summary", o, "push 전이면 고쳐 쓰고, push 뒤면 되돌리는 커밋을 하나 더 써요. 혼자 쓰는 레포에서 push 전이면 2강의 git reset HEAD~1로 커밋만 취소하고 고쳐서 다시 커밋해요. 고친 내용은 파일에 남아요. 팀 레포에서 main에 잘못 커밋했는데 아직 push 전이면 7강 케이스 8처럼 이름표를 만들어 두고 git reset --hard HEAD~1을 쳐요. --hard는 커밋하지 않은 변경까지 지우니 git status가 깨끗한지 먼저 봐요. push 뒤에는 혼자든 팀이든 git revert --no-edit 해시를 치고 push해요. PR을 합친 merge 커밋이면 -m 1을 붙이거나 GitHub의 Revert 버튼을 써요. 혼자 쓰는 레포에서는 --force가 덜 위험하지만, 다른 컴퓨터에서 받아 둔 기록과 어긋나니 이 과정에서는 쓰지 않아요.")

# trouble
o = [sec("trouble")] + head("정리", "되돌리다 막히면 이 표를 봐요", RED)
tr = [("is a merge but no -m option was given", "merge 커밋이에요", "git revert -m 1 --no-edit 해시"),
      ("CONFLICT (content): Merge conflict in", "뒤 커밋이 같은 줄을 고쳤어요", "고치고 add, git revert --continue"),
      ("Your local changes to the following files", "되돌릴 파일을 고치던 중이에요", "커밋하거나 git stash 뒤 다시 revert"),
      ("! [rejected] ... (non-fast-forward)", "push한 커밋을 reset했어요", "git pull origin main 뒤 revert"),
      ("Already up to date.", "되돌린 PR을 다시 merge했어요", "git revert --no-edit 되돌린커밋"),
      ("편집기가 열리고 멈춰요", "메시지를 고치는 화면이에요", "Esc, :wq, Enter")]
o.append(lab(L, 216, "보이는 것", GRAY, 24))
o.append(lab(L + 700, 216, "까닭", GRAY, 24))
o.append(lab(L + 1160, 216, "칠 것", GRAY, 24))
for i, (q, a_, c_) in enumerate(tr):
    y = 262 + i * 108
    o.append(hair(L, y, 1728))
    isen = q.isascii()
    o.append(lab(L, y + 34, e(q), RED if isen else INK, 25 if isen else 28, mono=isen, order=1, at=DELAY(i * 120)))
    o.append(lab(L + 700, y + 34, e(a_), SUB, 28, order=1, at=DELAY(i * 120)))
    o.append(lab(L + 1160, y + 34, e(c_), INK, 26, mono=True, order=1, at=DELAY(i * 120)))
o.append(hair(L, 262 + len(tr) * 108, 1728))
W("trouble", o, "막혔을 때 메시지로 줄을 찾아요. 1번은 13쪽, 2번은 11쪽과 12쪽이에요. 충돌을 풀다 그만두려면 git revert --abort예요. 3번은 되돌릴 파일을 고치다가 커밋하지 않고 revert를 쳤을 때 나와요. 뒤에 would be overwritten by merge와 revert failed가 이어져요. 아무것도 바뀌지 않았으니, 고치던 것을 커밋하거나 8강의 git stash로 치우고 다시 쳐요. 4번은 17쪽이에요. 이미 reset을 쳤다면 pull로 다시 받은 뒤 revert하면 돼요. 5번은 20쪽이에요. 6번은 6쪽이고, VS Code가 편집기면 탭을 닫아요. 표의 영어 메시지는 실제 출력의 앞부분이에요.")

# ---------- toc ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
tr_path = os.path.join(OUT, "trouble.html")
with open(tr_path) as f:
    s = f.read()
s = (s.replace("13쪽", f"{page['merge-err']}쪽").replace("11쪽과 12쪽", f"{page['conflict']}쪽과 {page['resolve']}쪽")
     .replace("4번은 17쪽", f"4번은 {page['reset-push']}쪽").replace("5번은 20쪽", f"5번은 {page['rerevert']}쪽").replace("6번은 6쪽", f"6번은 {page['edit']}쪽"))
with open(tr_path, "w") as f:
    f.write(s)
for sid, a, b in (("resolve", "6쪽처럼", f"{page['edit']}쪽처럼"), ("button-after", "15쪽에서", f"{page['m1']}쪽에서")):
    pth = os.path.join(OUT, sid + ".html")
    with open(pth) as f:
        s = f.read()
    with open(pth, "w") as f:
        f.write(s.replace(a, b))
parts_ = [(BL, "revert 한 번", "커밋 찾기, 편집기와 --no-edit, 남는 기록, push와 pull", "find", "share"),
          (GR, "여러 커밋과 충돌", "새것부터 되돌리기, 충돌, --continue와 --abort", "multi", "resolve"),
          (PUR, "merge 커밋과 PR", "-m 1과 두 부모, GitHub의 Revert 버튼", "merge-err", "button-after"),
          (RED, "reset과 비교", "push 거절, --force가 지우는 것", "reset-push", "force"),
          (OR, "실제 상황", "되돌린 PR 다시 넣기, 비밀 값, push했는지 보기", "rerevert", "pushed")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts_, 1):
    y = 210 + (i - 1) * 132
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 26, str(i), c, 60, weight=900))
    t.append(lab(L + 120, y + 22, e(h_), INK, 38))
    t.append(lab(L + 120, y + 78, e(s_), SUB, 26))
    t.append(lab(L + 1428, y + 40, f"{page[a]}–{page[b]}쪽", GRAY, 30, w=300, align="right"))
t.append(hair(L, 210 + 5 * 132, 1728))
t.append(lab(L, 920, f"{page['why']}–{page['bigpic']}쪽은 들어가기, {page['summary']}–{page['trouble']}쪽은 정리 표예요.", SUB, 28))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('팀 협업 실전 묶음이라 필요한 파트부터 골라 봐도 돼요. 지금 push한 실수를 고쳐야 한다면 들어가기와 1파트만 봐도 돼요. PR을 되돌려야 하면 3파트, reset이나 --force를 쓰고 싶어지면 4파트를 봐요. 1파트와 2파트는 team-intro에서, 5파트의 두 장은 우리 카페 cafe-app에서 실행했어요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "푸시한 커밋 되돌리기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
for w_ in WARN:
    print("WARN", w_)
print(len(ORDER), "slides")
