"""Generates every slide of the deck "Windows·Mac 혼합 팀 설정" and slides/deck.json.

Story: kim works on a Mac, lee on Windows (Git Bash), in the team repo team-intro from 06.
lee changes one line of README.md in a Windows editor and git reports five; git add warns about
LF and CRLF. Part 1 shows the hidden CR, core.autocrlf (Windows true, Mac input), the warnings and
VS Code's end-of-line switch. Part 2 puts .gitattributes in the repo and runs git add --renormalize.
Part 3 renames Menu.tsx to menu.tsx in a Next.js team project (cafe-app): git does not notice on a
Mac, the Linux build fails, git mv fixes it. Part 4 is paths and the executable bit, one slide each.
Terminal output comes from tools/demo.sh (real git 2.43, Next.js from training/site), read from
tools/demo-output.txt. The VS Code window is a redrawn screen.

Layout rules (Stageshow, see tools/DESIGN.md): one focal object per slide (a terminal, a drawing or a
redrawn window), explanations on the picture with leader lines and underlines instead of side cards,
hairline rows instead of bordered cards, terminals sized to their longest line (tw()).
Highlights come from tools/highlight.py (tools/HIGHLIGHT.md): slam and shine on the cover, ring,
underline, box, line spotlight, run band with dimmed steps, spotlight, cursor clicks, zoom, value
change (text), shake on the failed build, slide-in satellite, stagger, delay, mark, pulse, part
progress. No typing effect and no wipe on text.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403  (spot, lspot, run, zoom, ring, underline, MARK, STAGGER, DIM, DELAY, shake ...)
pen_box = box

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY, TEAL = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180", "#0F7C8C"
KIM, LEE, GH = BL, GR, PUR
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96          # side gutter
CW = 0.615      # JetBrains Mono advance per em (0.6 in the font, Chromium draws it near 0.615)
TI = "~/practice/team-intro"
CA = "~/practice/cafe-app"


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


def tw(s, size, mono=True):
    """Width estimate in px. JetBrains Mono is 0.6em; Hangul falls back to Noto Sans KR at 0.92em."""
    w = 0.0
    for c in s:
        o = ord(c)
        if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F:
            w += 0.92
        elif mono:
            w += CW
        elif c == " ":
            w += 0.25
        elif c.isupper() or c.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


# ---------- real output (tools/demo.sh writes tools/demo-output.txt) ----------
def load_demo():
    blocks, cur, item = {}, None, None
    with open(os.path.join(HERE, "demo-output.txt"), encoding="utf-8") as f:
        for raw in f.read().split("\n"):
            line = raw.replace("\r", "")
            if line.startswith("### "):
                cur = blocks.setdefault(line[4:].strip(), [])
                item = None
            elif cur is None:
                continue
            elif line.startswith("$ "):
                item = [line[2:], []]
                cur.append(item)
            elif line.startswith("@rc"):
                item = None
            elif item is not None:
                item[1].append(line)
            elif line.startswith("# repo: "):
                cur.append(["#repo", [line[8:]]])
    return blocks


DEMO = load_demo()


def out(block, cmd, n=0):
    """Output lines of the n-th run of cmd in a block of demo-output.txt (tabs as 4 spaces)."""
    hits = [o for c, o in DEMO[block] if c == cmd]
    lines = list(hits[n])
    while lines and not lines[-1].strip():
        lines.pop()
    return [l.replace("\t", "    ") for l in lines]


def pick(lines, *needles):
    """The output lines that contain one of the needles, in their order (the rest left out)."""
    return [l for l in lines if any(nd in l for nd in needles)]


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
    return [p(f"position:absolute;left:{L}px;top:44px;width:900px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:54px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("줄 끝 문자", BL), ("레포 규칙", GR), ("대소문자", TEAL), ("경로와 권한", OR)]


def progress(n):
    """Part progress for a part's first slide: the four parts in a row, only the current one in color."""
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:28px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def caption(text, top=956, order=None, size=32, color=INK):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:{size}px;font-weight:700;line-height:1.4;color:{color}", text,
             ' id="caption"' + bi("rise", order))


def why(text, order=None):
    """The one-line "왜 이렇게 쓰나요?" box, bottom left on the slide where a new tool or setting first appears."""
    return (f'<div id="why"{bi("rise", order)} style="position:absolute;left:{L}px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;'
            f'align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF2FB;border:2px solid #B7CDEB">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{BL};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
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


def arrow(d, color, order=None, width=5, kind="draw"):
    mid = f"ah{zlib.crc32((d + color).encode()) % 99999}"
    return (f'<svg{bi(kind, order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" marker-end="url(#{mid})"/></svg>')


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def rows(x, y, w, data, cols, row_h, order_of=None, at_of=None, kind="fade"):
    """Hairline rows (no cards). cols: list of (x offset, width, style); data rows are lists of html strings."""
    o = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o.append(hair(x, yy, w))
        for (cx, cw, st), cell in zip(cols, r):
            o.append(p(f"position:absolute;left:{x + cx}px;top:{yy}px;width:{cw}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell}</span>", bi(kind, od) + (at_of(i) if at_of and od else "")))
    o.append(hair(x, y + len(data) * row_h, w))
    return o


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP, TPX = 44, 24, 32  # title bar height, top/bottom padding, side padding


def ty(top, i, size):
    """Top of line i inside a terminal placed at `top`."""
    return top + TP + TB + i * lh(size)


def tx(left, col, size):
    return left + TPX + col * size * CW


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def ltext(l):
    if l[0] == "$":
        return f"{l[1]} $ {l[2]}"
    return re.sub(r"<[^>]+>", "", l[1]) if len(l) > 3 or l[0] == "r" else l[1]


def twidth(lines, size, title=None):
    w = max(tw(ltext(l), size) for l in lines) + 2 * TPX + 28
    if title:
        w = max(w, tw(title, 20, mono=False) + 160)
    return int(w)


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> {e(l[2])}')
    if kind == "r":   # raw html, already escaped by the caller
        return p(st + f"color:{l[2] if len(l) > 2 else T_OUT}", l[1])
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    t = l[1]
    return p(st + f"color:{col}", e(t) if t else "&#160;")


def term(lines, left, top, w=None, size=28, tid="term", attrs="", title=None, h=None, shadow=None, extra=""):
    w = w or twidth(lines, size, title)
    hh = h or theight(len(lines), size)
    sh = f"box-shadow:{shadow};" if shadow else ""
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;box-sizing:border-box;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px {TPX}px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM};white-space:nowrap", e(title)) if title else "") + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o)


def cmdcol(prompt):
    return len(prompt) + 3


def col_of(line, sub):
    """Column (in mono cells) where sub starts in a terminal line; Hangul counts as 0.92/0.6 cells."""
    i = line.index(sub)
    return tw(line[:i], 1) / CW


def under(order, left, top, size, row, line, sub, color, pad=0):
    """A pen underline under sub in row `row` of a terminal at (left, top)."""
    c0 = col_of(line, sub)
    x1 = tx(left, c0, size)
    x2 = x1 + tw(sub, size)
    return underline(order, int(x1) - pad, int(x2) + pad, ty(top, row, size) + lh(size) - 5, color)


def ringat(order, left, top, size, row, line, sub, color=RED, width=5):
    """A pen loop hugging sub, so it does not cross the lines above and below. highlight.ring() pads the box by
    26 x 22 px and its loop reaches about 0.9 of its half width at the sides, so the box handed to it is set so the
    loop clears sub by about 10 px at the sides and 4 px above and below its line."""
    c0 = col_of(line, sub)
    x1 = tx(left, c0, size)
    w = tw(sub, size)
    rx = (w / 2 + 10) / 0.9
    bw = 2 * (rx - 26)
    return ring(order, int(x1 + w / 2 - bw / 2), ty(top, row, size) + 18, int(bw), lh(size) - 36, color, width)


WIN, MAC, LNX = "lee · Windows (Git Bash)", "kim · Mac 터미널", "배포 서버 · Linux"


def cmdlines(prompt, block, cmd, n=0, keep=None, kind="o"):
    lines = [("$", prompt, cmd)]
    outl = out(block, cmd, n)
    if keep is not None:
        outl = keep(outl)
    for l in outl:
        k = kind
        if l.startswith("warning:") or l.startswith("bash:") or "Permission denied" in l:
            k = "e"
        lines.append((k, l))
    return lines


# =====================================================================================
# cover
# =====================================================================================
WARN_LF = out("warn-lf", "git add lee.md")[0]          # warning: in the working copy of 'lee.md', LF will be ...
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 19강</p>',
       f'<h1{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.15;color:#F6F5F1">Windows·Mac<br>혼합 팀 설정</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">줄 끝 문자, 파일 이름 대소문자,<br>실행 권한을 팀 전체가 맞춰요</p>']
cl = [("$", "~/practice/team-intro", "git add lee.md"), ("e", "warning: in the working copy of 'lee.md',"), ("e", "LF will be replaced by CRLF"), ("e", "the next time Git touches it")]
cov.append(term(cl, 1032, 300, 760, size=27, tid="cov-term", extra="background:#262D3A", title="lee · Windows"))
cov.append(shine(2, "cov-term"))
W("cover", cov, "Windows와 Mac을 같이 쓰는 팀에서 자주 만나는 문제 세 가지를 모은 챕터예요. "
  "줄 끝 문자(LF와 CRLF), 파일 이름 대소문자, 스크립트 실행 권한이에요. "
  "1강, 2강, 6강을 마친 뒤에 봐요. "
  "6강에서 만든 team-intro 레포를 kim은 Mac에서, lee는 Windows Git Bash에서 같이 써요. "
  "오른쪽 경고는 이 자료를 만들 때 실제로 실행한 결과이고, 한 줄이 길어서 세 줄로 나눠 적었어요.", ("intro", "들어가기"))

ORDER.append("toc")   # written last, after page numbers are known

# =====================================================================================
# why: one line changed, git says five
# =====================================================================================
o = [sec("why")] + head("들어가기", "lee는 한 줄을 고쳤는데 git은 다섯 줄이 바뀌었대요", INK)
stat = out("why", "git diff --stat")
diff = out("why", "git diff")
hunk = diff[diff.index(next(l for l in diff if l.startswith("@@"))):]
wl = [("$", TI, "git diff --stat"), ("o", stat[0]), ("o", stat[1]), ("$", TI, "git diff")] + [("d" if l.startswith("@@") else ("e" if l.startswith("-") else "g"), l) for l in hunk]
WS, WX, WY = 27, L, 200
WW = twidth(wl, WS, WIN)
o.append(term(wl, WX, WY, WW, size=WS, tid="t-why", title=WIN))
o.append(ringat(1, WX, WY, WS, 2, stat[1], stat[1].strip()[16:], RED))
o.append(lab(WX + WW + 50, ty(WY, 2, WS) - 2, "+ 다섯 줄, - 다섯 줄", RED, 32, order=1, at=DELAY(200)))
row_lee = 4 + next(i for i, l in enumerate(hunk) if l.startswith("+- lee"))
WH = theight(len(wl), WS)
o.append(lspot(2, WX, WY, WW, WH, ty(WY, row_lee, WS), lh(WS), bg=T_BG, bar=GR))
o.append(lead(WX + WW + 40, ty(WY, row_lee, WS) + lh(WS) // 2, int(tx(WX, 26, WS)) + 20, ty(WY, row_lee, WS) + lh(WS) // 2, GR, order=2))
o.append(lab(WX + WW + 50, ty(WY, row_lee, WS) + lh(WS) // 2 - 22, "실제로 고친 줄은 이 한 줄이에요", GR, 32, order=2, at=DELAY(250)))
o.append(lspot_off(3))
SX = WX + WW + 50
sat = [("$", TI, "git add lee.md"), ("e", "warning: in the working copy"), ("e", "of 'lee.md', LF will be replaced"), ("e", "by CRLF the next time Git"), ("e", "touches it")]
SAT_W = 1824 - SX
o.append(lab(SX, 444, "새 파일을 add하면 이런 경고도 떠요", INK, 28, order=3))
o.append(term(sat, SX, 490, SAT_W, size=22, tid="t-warn", attrs=SLIDE(3, 0, 60), shadow=SH_SAT, title="lee · Windows"))
o.append(caption("두 장면 모두 줄 끝에 숨은 글자 하나 때문이에요.", 956, order=4))
W("why", o, "lee는 README.md에서 자기 줄 하나만 고쳤는데 git diff는 다섯 줄을 지우고 다섯 줄을 새로 쓴 것으로 보여 줘요. "
  "위아래 줄을 나란히 보면 글자는 똑같아 보여요. 눈에 안 보이는 줄 끝 글자가 바뀌었기 때문이에요. "
  "이대로 commit하면 기록에 lee가 파일 전체를 고친 것으로 남아요. 6강처럼 kim도 같은 파일을 고치고 있었다면 pull할 때 고치지 않은 줄까지 충돌할 수 있어요. "
  "오른쪽 아래 경고는 lee가 Git Bash에서 echo로 만든 파일을 add할 때 떠요. 1파트에서 둘 다 풀어요. "
  "출력은 tools/demo.sh에서 git 2.43으로 실제로 실행한 결과이고, Windows 편집기가 저장한 CRLF는 printf로 똑같이 만들었고, 경고는 화면 폭 때문에 나눠 적었어요.")

# =====================================================================================
# part 1: line endings
# =====================================================================================
EB1 = "1. 줄 끝 문자 LF와 CRLF"
o = [sec("picture")] + head(EB1, "줄 끝에는 보이지 않는 글자가 숨어 있어요", BL)
o.append(progress(1))


def glyph(x, y, name, esc, color, gid, attrs=""):
    return (f'<div id="{gid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:112px;height:84px;border-radius:14px;background:{color};display:flex;flex-direction:column;align-items:center;justify-content:center">'
            + p(f"font-family:{MONO};font-size:30px;font-weight:700;line-height:1.3;color:#FFFFFF", name)
            + p(f"font-family:{MONO};font-size:20px;font-weight:700;line-height:1.3;color:{tint('#FFFFFF', .8)}", esc) + '</div>')


RY = [232, 392]
for i, (who_, c, glyphs) in enumerate([("Mac · Linux", KIM, [("LF", "\\n", BL)]), ("Windows", LEE, [("CR", "\\r", OR), ("LF", "\\n", BL)])]):
    y = RY[i]
    o.append(f'<div{bi("rise", i + 1)} style="position:absolute;left:{L}px;top:{y}px;width:1100px;height:84px">'
             + p(f"position:absolute;left:0;top:18px;width:260px;font-size:34px;font-weight:700;line-height:1.35;color:{c}", e(who_))
             + p(f"position:absolute;left:280px;top:8px;font-family:{MONO};font-size:46px;font-weight:700;line-height:1.35;color:{INK};white-space:nowrap", "# team-intro")
             + "".join(glyph(660 + k * 130, 0, n, s, col, f"g{i}{k}") for k, (n, s, col) in enumerate(glyphs)) + '</div>')
o.append(lead(1180, RY[0] + 42, L + 660 + 112 + 14, RY[0] + 42, BL, order=3))
o.append(lab(1196, RY[0] + 42 - 21, "LF · 다음 줄로 (Line Feed)", BL, 30, order=3, at=DELAY(200)))
# CR: an elbow from under the CR glyph to its label on the right, below the row
CRX, CRY = L + 660 + 56, RY[1] + 84
o.append(f'<svg{bi("draw", 3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
         f'<g fill="none" stroke="{OR}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M{CRX},{CRY + 10} L{CRX},{CRY + 38} L{CRX + 26},{CRY + 38}"/></g></svg>'
         f'<svg{bi("fade", 3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"><circle cx="{CRX}" cy="{CRY + 10}" r="7" fill="{OR}"/></svg>')
o.append(lab(CRX + 38, CRY + 38 - 21, "CR · 줄 맨 앞으로 (Carriage Return)", OR, 30, order=3, at=DELAY(200)))
fl = out("cat", "file README.md")
ca = out("cat", "cat -A README.md")
PL = [("$", TI, "file README.md"), ("o", fl[0]), ("$", TI, "cat -A README.md"), ("o", ca[0]), ("o", ca[1]), ("d", "…")]
PS, PY = 28, 556
PW = twidth(PL, PS, WIN)
o.append(term(PL, L, PY, PW, size=PS, tid="t-cat", title=WIN))
o.append(under(4, L, PY, PS, 1, fl[0], "with CRLF line terminators", OR))
o.append(ringat(5, L, PY, PS, 3, ca[0], "^M", OR))
o.append(lab(L + PW + 50, ty(PY, 1, PS) - 1, "file이 줄 끝 종류를 알려 줘요", INK, 30, order=4))
o.append(lab(L + PW + 50, ty(PY, 3, PS) - 1, "cat -A에서 ^M이 CR,<br>$가 줄의 끝이에요", INK, 30, order=5, w=1824 - L - PW - 50))
o.append(why("Windows 편집기는 줄마다 CR을 하나 더 넣어서, Mac에서 보면 줄마다 다른 글자예요.", order=5))
W("picture", o, "엔터를 치면 파일에는 줄을 바꾸라는 글자가 들어가요. 화면에는 안 보여요. "
  "Mac과 Linux는 LF 하나, Windows는 CR과 LF 두 개를 넣어요. 타자기에서 종이를 맨 앞으로 돌리고(CR) 한 줄 올리던(LF) 동작에서 온 이름이에요. "
  "그래서 lee의 Windows 편집기가 저장한 README.md는 모든 줄 끝에 CR이 붙었고, git은 다섯 줄이 다 바뀌었다고 본 거예요. "
  "file 명령은 Git Bash와 Mac 터미널에 모두 있어요. cat -A는 Git Bash 명령이고, Mac에서는 cat -e로 같은 ^M과 $를 봐요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요. cat -A는 한글 줄을 기호로 바꿔 보여서 앞 두 줄만 남기고 그 부분은 빼고 옮겼어요.")

o = [sec("autocrlf")] + head(EB1, "Windows는 true, Mac은 input으로 맞춰요", BL)
# diagram: the working folder and the repository, per OS
DX0, DX1, DW0, DW1 = L + 300, 1260, 380, 380
for i, (who_, c, wf, back, n) in enumerate([("lee · Windows", LEE, "CRLF", "LF → CRLF", 1), ("kim · Mac", KIM, "LF", "바꾸지 않아요", 2)]):
    y = 222 + i * 196
    o.append(lab(L, y + 46, e(who_), c, 32))
    o.append(f'<div style="position:absolute;left:{DX0}px;top:{y}px;width:{DW0}px;height:140px;border-radius:16px;background:{CARD};box-shadow:{SH_HERO};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">'
             + p(f"font-size:26px;font-weight:700;color:{SUB}", "작업 폴더") + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:{c}", wf) + '</div>')
    o.append(f'<div style="position:absolute;left:{DX1}px;top:{y}px;width:{DW1}px;height:140px;border-radius:16px;background:{CARD};box-shadow:{SH_HERO};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">'
             + p(f"font-size:26px;font-weight:700;color:{SUB}", "저장소 (.git)") + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:{GH}", "LF") + '</div>')
    ax0, ax1 = DX0 + DW0 + 24, DX1 - 24
    o.append(arrow(f"M{ax0},{y + 50} L{ax1},{y + 50}", c, order=n))
    o.append(lab(ax0 + 8, y + 6, "add" + (" · CRLF → LF" if i == 0 else ""), c, 24, order=n, at=DELAY(300)))
    o.append(arrow(f"M{ax1},{y + 92} L{ax0},{y + 92}", GRAY if i else c, order=n, kind="draw"))
    o.append(lab(ax0 + 8, y + 102, "checkout · pull · " + back, GRAY if i else c, 24, order=n, at=DELAY(400)))
CS = 26
lc = cmdlines("~", "autocrlf-true", "git config --global core.autocrlf true")[:1] + [("$", TI, "git diff --stat")] + [("o", l) for l in out("autocrlf-true", "git diff --stat")]
kc = [("$", "~", "git config --global core.autocrlf input")]
CY = 640
CH = theight(len(lc), CS)
LW = twidth(lc, CS, WIN)
o.append(term(lc, L, CY, LW, size=CS, tid="t-lee", title=WIN, attrs=bi("rise", 3), h=CH))
KW = 1824 - (L + LW + 40)
o.append(term(kc, L + LW + 40, CY, KW, size=CS, tid="t-kim", title=MAC, attrs=bi("rise", 3)))
o.append(ringat(4, L, CY, CS, 2, out("autocrlf-true", "git diff --stat")[0], "2 +-", GR))
o.append(lab(L + LW + 40, CY + theight(1, CS) + 30, "3쪽의 10 +++++-----가<br>고친 한 줄, 2 +-로 줄었어요", GR, 30, order=4, w=KW))
o.append(why("core.autocrlf는 add할 때 CR을 떼어 주는 내 컴퓨터 설정이에요. 처음 한 번만 쳐요.", order=3))
W("autocrlf", o, "core.autocrlf는 git이 줄 끝을 바꿔 주는 설정이에요. 저장소에는 늘 LF로 넣는 게 목표예요. "
  "Windows는 true예요. add할 때 CRLF를 LF로 바꾸고, checkout이나 pull로 꺼낼 때 다시 CRLF로 바꿔요. Windows 편집기는 CRLF를 편하게 다뤄서 그래요. "
  "Mac은 input이에요. add할 때만 CRLF를 LF로 바꾸고 꺼낼 때는 그대로 둬요. "
  "GitHub 문서도 Windows는 true, Mac과 Linux는 input을 권해요. Git for Windows 설치 화면의 기본 선택(Checkout Windows-style, commit Unix-style)도 true라서, lee는 이미 true일 수 있어요. "
  "lee가 true로 바꾸고 같은 git diff --stat을 다시 치면 고친 한 줄만 나와요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

o = [sec("warn")] + head(EB1, "경고는 다음에 줄 끝을 바꾸겠다는 알림이에요", BL)
w1 = out("warn-lf", "git add lee.md")[0]
w2 = out("warn-crlf", "git add menu.txt")[0]
WS2 = 26
l1 = [("$", TI, 'echo "안녕하세요, lee예요" > lee.md'), ("$", TI, "git add lee.md"), ("y", w1)]
l2 = [("$", TI, "file menu.txt"), ("o", out("warn-crlf", "file menu.txt")[0]), ("$", TI, "git add menu.txt"), ("y", w2)]
Y1, Y2 = 250, 590
TWW = 1728   # the longest warning needs nearly the whole width
o.append(lab(L, Y1 - 50, "lee · Windows · autocrlf true · Git Bash의 echo는 LF로 저장해요", LEE, 28))
o.append(term(l1, L, Y1, TWW, size=WS2, tid="t-w1"))
o.append(lab(L, Y2 - 50, "kim · Mac · autocrlf input · 메신저로 받은 menu.txt는 CRLF예요", KIM, 28))
o.append(term(l2, L, Y2, TWW, size=WS2, tid="t-w2"))
o.append(under(1, L, Y1, WS2, 2, w1, "LF will be replaced by CRLF", LEE))
o.append(under(2, L, Y2, WS2, 3, w2, "CRLF will be replaced by LF", KIM))
o.append(under(3, L, Y1, WS2, 2, w1, "the next time Git touches it", OR))
o.append(under(3, L, Y2, WS2, 3, w2, "the next time Git touches it", OR))
o.append(caption("오류가 아니에요. add는 끝났고 저장소에는 LF로 들어가요.", 880, order=4))
o.append(lab(L, 936, "the next time Git touches it = 다음에 git이 이 파일을 꺼낼 때(checkout, pull)", SUB, 28, order=4))
W("warn", o, "이 경고는 오류가 아니라 알림이에요. add는 정상으로 끝났어요. "
  "위는 lee예요. autocrlf가 true라서, 지금 LF인 lee.md를 다음에 꺼낼 때 CRLF로 바꿔 두겠다는 뜻이에요. Git Bash의 echo는 LF로 저장하거든요. "
  "아래는 kim이에요. autocrlf가 input이라서, CRLF로 된 menu.txt를 저장소에는 LF로 넣겠다는 뜻이에요. "
  "두 경고 모두 저장소에는 LF가 들어가요. 그래서 걱정할 일은 없어요. "
  "경고를 안 보려면 다음 장처럼 편집기가 LF로 저장하게 맞춰요. 2파트의 .gitattributes를 넣어도 CRLF로 된 파일을 add하면 이 경고는 떠요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- VS Code status bar (redrawn) ----------
o = [sec("vscode")] + head(EB1, "VS Code 오른쪽 아래에서 줄 끝을 보고 바꿔요", BL)
VX, VY, VW, VH = L, 196, 1728, 680
SBH, TBH = 54, 54   # status bar and title bar heights
o.append(f'<div id="vsc" style="position:absolute;left:{VX}px;top:{VY}px;width:{VW}px;height:{VH}px;border-radius:16px;overflow:hidden;background:#FFFFFF;box-shadow:{SH_HERO}">'
         f'<div style="position:absolute;left:0;top:0;width:{VW}px;height:{TBH}px;background:#E8E6E1;display:flex;align-items:center;gap:10px;padding:0 18px">'
         '<div style="width:14px;height:14px;border-radius:7px;background:#C9CED8"></div><div style="width:14px;height:14px;border-radius:7px;background:#C9CED8"></div><div style="width:14px;height:14px;border-radius:7px;background:#C9CED8"></div>'
         + p(f"position:absolute;left:0;top:0;width:{VW}px;height:{TBH}px;line-height:{TBH}px;text-align:center;font-size:20px;font-weight:500;color:{SUB}", "README.md - team-intro - Visual Studio Code") + '</div>'
         f'<div style="position:absolute;left:0;top:{TBH}px;width:64px;height:{VH - TBH - SBH}px;background:#F0EEE9"></div>'
         f'<div style="position:absolute;left:64px;top:{TBH}px;width:260px;height:52px;background:#FFFFFF;border-bottom:3px solid {BL};display:flex;align-items:center;padding-left:22px;box-sizing:border-box">'
         + p(f"font-size:22px;font-weight:700;color:{INK}", "README.md") + '</div>'
         + "".join(p(f"position:absolute;left:96px;top:{134 + k * 50}px;font-family:{MONO};font-size:28px;line-height:1.6;color:{GRAY}", str(k + 1))
                   + p(f"position:absolute;left:160px;top:{134 + k * 50}px;font-family:{MONO};font-size:28px;line-height:1.6;color:{INK};white-space:pre", e(t))
                   for k, t in enumerate(["# team-intro", "", "- kim: 메뉴 화면", "- lee: 주문 화면, 영수증", "- park: 결제 화면"]))
         + f'<div style="position:absolute;left:0;top:{VH - SBH}px;width:{VW}px;height:{SBH}px;background:{BL};display:flex;align-items:center;justify-content:flex-end;gap:34px;padding-right:30px;box-sizing:border-box">'
         + "".join(p(f"font-size:22px;font-weight:500;color:#FFFFFF;white-space:nowrap", t) for t in ["줄 4, 열 18", "공백: 2", "UTF-8"])
         + p("font-size:22px;font-weight:700;color:#FFFFFF;white-space:nowrap;background:rgba(255,255,255,.18);border-radius:6px;padding:2px 10px", "LF", ' id="sb-eol" data-start="CRLF"')
         + p("font-size:22px;font-weight:500;color:#FFFFFF;white-space:nowrap", "Markdown") + '</div></div>')
# quick pick (opens at step 3, after the cursor has reached the status bar; the cursor waits for the zoom to go back)
QX, QY, QW = VX + 464, VY + TBH + 14, 800
o.append(f'<div id="qp"{bi("rise", 3)}{DELAY(1000)} style="position:absolute;left:{QX}px;top:{QY}px;width:{QW}px;border-radius:12px;background:#FFFFFF;box-shadow:{SH_SAT};padding:14px;box-sizing:border-box">'
         f'<div style="height:52px;border:2px solid {BL};border-radius:8px;display:flex;align-items:center;padding-left:16px;box-sizing:border-box">'
         + p(f"font-size:24px;color:{GRAY}", "Select End of Line Sequence") + '</div>'
         f'<div id="qp-lf" style="height:56px;margin-top:8px;border-radius:8px;background:{tint(BL, .12)};display:flex;align-items:center;padding-left:16px">' + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "LF") + '</div>'
         f'<div id="qp-crlf" style="height:56px;border-radius:8px;display:flex;align-items:center;padding-left:16px">' + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "CRLF") + '</div></div>')
o.append(zoom(1, VX + VW - 760, VY + VH - SBH - 30, 760, SBH + 40, pad=50, max_scale=2.2))
o.append(zoom_off(2))
o.append(cursor(3, target="sb-eol"))
o.append(cursor(4, target="qp-lf"))
o.append(text(4, "sb-eol", "LF"))
o.append(cursor_off(5))
o.append(caption("새 파일의 줄 끝은 VS Code 설정 files.eol이 정해요. 기본값 auto는 Windows에서 CRLF예요.", 920, order=5, size=30))
W("vscode", o, "VS Code는 열린 파일의 줄 끝을 맨 아래 상태 막대 오른쪽에 CRLF나 LF로 보여 줘요. "
  "lee 화면에 CRLF가 보이면 그 글자를 눌러요. 위에 Select End of Line Sequence 창이 뜨고 LF를 고른 뒤 저장하면 그 파일이 LF가 돼요. "
  "새로 만드는 파일은 설정의 files.eol이 정해요. 기본값 auto는 운영체제를 따라서 Windows는 CRLF, Mac은 LF로 만들어요. "
  "팀 전체에 LF를 쓰고 싶다면 설정에서 files.eol을 \\n으로 바꿀 수 있어요. 다만 이건 각자 해야 해서, 다음 파트의 레포 규칙이 더 확실해요. "
  "이 장에 실제로 실행한 결과는 없고, VS Code 화면은 실제 화면을 단순하게 다시 그린 그림이고, 상태 막대 문구와 files.eol 기본값은 VS Code 소스(files.contribution.ts)로 확인했어요.")

# =====================================================================================
# part 2: one rule in the repo
# =====================================================================================
EB2 = "2. 레포에서 줄 끝 맞추기"
o = [sec("attrs")] + head(EB2, "레포에 .gitattributes를 두면 모두 같은 규칙을 따라요", GR)
o.append(progress(2))
o.append(lab(L, 214, "각자 설정에만 맡기면", GRAY, 28))
cols = [(0, 260, f"font-size:30px;font-weight:700"), (290, 320, f"font-family:{MONO};font-size:28px;font-weight:700;color:{SUB}"), (630, 250, f"font-family:{MONO};font-size:28px;font-weight:700")]
data = [[f'<span style="color:{KIM}">kim · Mac</span>', "autocrlf input", f'<span style="color:{GR}">LF로 올라감</span>'],
        [f'<span style="color:{LEE}">lee · Windows</span>', "autocrlf true", f'<span style="color:{GR}">LF로 올라감</span>'],
        [f'<span style="color:{OR}">park · Windows</span>', "설정 안 함", f'<span style="color:{RED}">CRLF로 올라감</span>']]
o += rows(L, 262, 880, data, cols, 108)
o.append(pen_box(1, L - 12, 262 + 216 + 8, 904, 92, RED))
o.append(lab(L, 620, "한 명만 빠져도 저장소에 CRLF가 섞여요.<br>새 팀원이 올 때마다 설정을 챙겨야 해요.", INK, 32, w=860, order=1))
# the file
FX, FY, FW = 1020, 214, 804
ATTR = out("attrs", "cat .gitattributes")
o.append(f'<div id="attr-card" style="position:absolute;left:{FX}px;top:{FY}px;width:{FW}px;height:560px;border-radius:18px;background:{CARD};box-shadow:{SH_HERO};overflow:hidden">'
         f'<div style="height:56px;background:#ECEAE3;display:flex;align-items:center;padding-left:28px">' + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{SUB}", "team-intro/.gitattributes") + '</div></div>')
AY = [FY + 96, FY + 250, FY + 404]
notes_attr = ["모든 텍스트 파일을 저장소와<br>작업 폴더 모두 LF로", "Windows 배치 파일 .bat만<br>작업 폴더에서 CRLF로", "그림은 텍스트가 아니라서<br>줄 끝을 건드리지 않아요"]
for k, (ln, nt) in enumerate(zip(ATTR, notes_attr)):
    o.append(lab(FX + 40, AY[k], e(ln), INK, 38, mono=True, lid=f"al{k}"))
    o.append(lab(FX + 40, AY[k] + 58, nt, GR, 26, order=k + 2, w=FW - 80, weight=700))
    o.append(spot(k + 2, FX + 28, AY[k] - 8, FW - 56, 140, pad=6, r=12, dim=0.35))
o.append(spot_off(5))
o.append(why(".gitattributes는 커밋되는 파일이라서 clone한 사람 모두 같은 규칙을 받아요.", order=5))
W("attrs", o, "core.autocrlf는 각자 컴퓨터의 설정이에요. 그래서 park처럼 한 명만 설정을 안 해도 CRLF가 저장소에 들어가요. "
  "레포 맨 위에 .gitattributes 파일을 두면 git이 그 파일의 규칙을 각자 설정보다 먼저 따라요. 커밋해서 올리니 새 팀원도 clone만 하면 같은 규칙을 받아요. "
  "첫 줄의 별표는 모든 파일이에요. text=auto는 git이 텍스트인지 알아서 가리라는 뜻이고, eol=lf는 작업 폴더에서도 LF로 두라는 뜻이에요. "
  "Windows에서만 도는 .bat은 CRLF가 필요해서 따로 적어요. binary는 그림처럼 줄 끝을 바꾸면 깨지는 파일에 붙여요. "
  "GitHub 문서의 예시는 첫 줄이 * text=auto이고 eol은 적지 않아요. 이 자료는 Windows에서도 LF로 쓰도록 eol=lf까지 적었어요. "
  "파일 내용은 tools/demo.sh에서 cat으로 실제로 실행한 결과예요.")

o = [sec("renorm")] + head(EB2, "이미 올라간 파일은 git add --renormalize .로 고쳐요", GR)
RS = 25
before = out("eol-before", "git ls-files --eol")
st = out("attrs", "git status")
cm = out("attrs", 'git commit -m "chore: 줄 끝을 LF로 맞추기"')
after = out("attrs", "git ls-files --eol")
RL = ([("$", TI, "git ls-files --eol")] + [("o", l) for l in before]
      + [("$", TI, "git add .gitattributes"), ("$", TI, "git add --renormalize ."), ("$", TI, "git status"), ("d", "…")]
      + [("o", l) for l in pick(st, "Changes to be committed", "new file", "modified")]
      + [("$", TI, 'git commit -m "chore: 줄 끝을 LF로 맞추기"'), ("o", cm[0]), ("d", "…")]
      + [("$", TI, "git ls-files --eol")] + [("o", l) for l in after])
RX, RY0 = L, 196
RW = twidth(RL, RS, MAC)
RH = theight(len(RL), RS)
o.append(term(RL, RX, RY0, RW, size=RS, tid="t-renorm", title=MAC))
LX = RX + RW + 44
rsteps = [(0, 2, "규칙 전에는 저장소에 CRLF(i/crlf)가 있어요"), (2, 2, "규칙을 올리고 있던 파일을 다시 add해요"),
          (4, 5, "README.md가 바뀐 파일로 잡혀요"), (9, 3, "줄 끝만 바꾼 커밋을 따로 만들어요"), (12, 3, "저장소가 i/lf가 됐어요")]
for k, (r0, n, d) in enumerate(rsteps):
    yc = ty(RY0, r0, RS)
    o.append(run(k + 1, RX + 12, yc, RW - 24, lh(RS) * n))
    o.append(lab(LX, yc + lh(RS) * n // 2 - 19, d, INK, 28, order=k + 1, at=DIM("rn")))
o.append(run_off(6))
o.append(lab(L, RY0 + RH + 28, "i/는 저장소, w/는 내 작업 폴더예요. kim의 w/crlf는 README.md를 지우고 git restore로 다시 꺼내면 LF가 돼요.", SUB, 28, order=6, w=1728))
o.append(why("규칙 파일만 커밋하면 이미 올라간 파일은 그대로라서, 한 번 다시 add해요.", order=2))
W("renorm", o, ".gitattributes를 커밋해도 이미 저장소에 CRLF로 들어간 파일은 그대로예요. git add --renormalize .가 모든 파일을 새 규칙으로 다시 add해요. "
  "git ls-files --eol은 파일마다 줄 끝을 보여 줘요. i/는 저장소에 든 것, w/는 내 작업 폴더, attr/는 적용된 규칙이에요. "
  "lee가 autocrlf 없이 올린 README.md가 i/crlf로 보여요. kim이 규칙을 넣고 renormalize하자 README.md가 바뀐 파일로 잡혔어요. "
  "renormalize는 이미 git이 아는 파일만 다시 add해요. 새 파일 .gitattributes는 따로 add해요. "
  "커밋한 뒤 i/lf가 됐어요. kim 폴더의 README.md는 아직 w/crlf예요. 이름표를 옮기거나 다른 파일만 바뀐 pull을 받아도 그대로예요. git은 이 파일이 바뀔 때만 다시 꺼내거든요. 바로 맞추려면 rm README.md로 지우고 git restore README.md로 다시 꺼내요. "
  "이 커밋은 줄 끝만 바꾼 커밋이라 다른 작업과 섞지 않고 따로 만들어요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요. git status의 안내 줄과 커밋의 요약 줄은 그 부분은 빼고 옮겼어요.")

o = [sec("lee-after")] + head(EB2, "팀원은 pull만 하면 줄 끝이 맞춰져요", GR)
LS = 26
pl = out("lee-after", "git pull origin main")
le = out("lee-after", "git ls-files --eol")
ds = out("lee-after", "git diff --stat")
def wrapwarn(l):
    """The long warning line, cut after the file name part so it fits beside the labels."""
    k = l.index(", ") + 2
    return [("y", l[:k].rstrip()), ("y", "  " + l[k:])]


LL = ([("$", TI, "git pull origin main"), ("d", "…")] + [("o", l) for l in pick(pl, "Fast-forward", ".gitattributes |", "README.md ")]
      + [("$", TI, "git ls-files --eol")] + [("o", l) for l in le]
      + [("$", TI, "git diff --stat")] + sum([wrapwarn(l) if l.startswith("warning") else [("o", l)] for l in ds], []))
LY = 220
LW2 = twidth(LL, LS, WIN)
o.append(term(LL, L, LY, LW2, size=LS, tid="t-lee", title=WIN))
NX2 = L + LW2 + 56
o.append(spot(1, L + 20, ty(LY, 6, LS) - 4, LW2 - 40, lh(LS) * 2 + 8, pad=6, r=10, dim=0.45))
o.append(lead(NX2 - 12, ty(LY, 6, LS) + lh(LS), L + LW2 - 24, ty(LY, 6, LS) + lh(LS), GR, order=1))
o.append(lab(NX2, ty(LY, 6, LS) + lh(LS) - 20, "w/lf · lee 폴더도 LF가 됐어요", GR, 30, order=1, at=DELAY(200)))
o.append(spot_off(2))
o.append(lab(NX2, ty(LY, 8, LS) + 4, "park 줄 끝에 쿠폰을 더하고<br>Windows 편집기로 CRLF 저장했어요", INK, 28, order=2, w=1824 - NX2))
o.append(ringat(3, L, LY, LS, 11, ds[1], "2 +-", GR))
o.append(lab(NX2, ty(LY, 11, LS) - 4, "고친 한 줄만 나와요", GR, 30, order=3, w=1824 - NX2))
o.append(caption("lee의 autocrlf는 아직 true지만, git은 레포 규칙 eol=lf를 먼저 따라요.", 956, order=4))
W("lee-after", o, "lee는 따로 할 일 없이 pull만 했어요. 규칙 파일이 같이 내려와서 lee 폴더의 README.md도 LF(w/lf)로 바뀌었어요. "
  "그 뒤 lee가 Windows 편집기로 한 줄을 고쳐 CRLF로 저장해도, git diff --stat은 고친 한 줄만 보여 줘요. "
  "맨 위 경고는 앞에서 본 것과 같은 알림이에요. add하면 저장소에는 LF로 들어가요. "
  "lee의 core.autocrlf는 아직 true예요. .gitattributes의 eol 규칙이 있으면 git은 그 규칙을 먼저 따라요(git 공식 문서 gitattributes의 eol 항목). "
  "출력은 tools/demo.sh에서 실제로 실행한 결과이고, CRLF 저장은 printf로 똑같이 만들었어요. pull 출력의 앞부분과 요약 줄은 그 부분은 빼고 옮겼고, 긴 경고는 두 줄로 나눠 적었어요.")

# =====================================================================================
# part 3: file name case
# =====================================================================================
EB3 = "3. 파일 이름 대소문자"
o = [sec("case")] + head(EB3, "Mac과 Windows는 Menu.tsx와 menu.tsx를 같은 파일로 봐요", TEAL)
o.append(progress(3))
# Finder rename + import change
o.append(f'<div style="position:absolute;left:{L}px;top:214px;display:flex;flex-direction:row;align-items:center;gap:22px">'
         + code("components/Menu.tsx", INK, 32) + p(f"font-size:36px;font-weight:700;color:{GRAY}", "→")
         + code("components/", INK, 32).replace("components/</span>", 'components/<span' + MARK(1) + f' style="color:{TEAL};background:{tint(TEAL, .16)};border-radius:4px">m</span>enu.tsx</span>')
         + p(f"font-size:26px;font-weight:700;color:{SUB};margin-left:10px", "Finder에서 이름을 바꾸고 import도 menu로 고쳤어요") + '</div>')
cst = out("case-ignore", "git status")
CL = ([("$", CA, "git config core.ignorecase")] + [("o", l) for l in out("case-ignore", "git config core.ignorecase")]
      + [("$", CA, "git status"), ("d", "…")] + [("o", l) for l in pick(cst, "Changes not staged", "modified")] + [("d", "…")]
      + [("$", CA, "git ls-files components")] + [("o", l) for l in out("case-ignore", "git ls-files components")])
CS2, CY2 = 30, 310
CW2 = twidth(CL, CS2, MAC)
o.append(term(CL, L, CY2, CW2, size=CS2, tid="t-case", title=MAC))
o.append(ringat(2, L, CY2, CS2, 5, CL[5][1], "app/page.tsx", RED))
NX = L + CW2 + 48
o.append(lab(NX, ty(CY2, 4, CS2), "바꾼 Menu.tsx는<br>목록에 없어요", RED, 32, order=2, w=1824 - NX))
o.append(under(3, L, CY2, CS2, 8, CL[8][1], "components/Menu.tsx", TEAL))
o.append(lab(NX, ty(CY2, 8, CS2) - 20, "git과 GitHub은 아직<br>대문자 M으로 알아요", TEAL, 32, order=3, w=1824 - NX))
o.append(why("Mac과 Windows 디스크는 대소문자를 안 가려서, git clone이 core.ignorecase를 true로 켜 둬요.", order=1))
W("case", o, "kim이 Mac의 Finder에서 Menu.tsx를 menu.tsx로 바꾸고 import 줄도 menu로 고쳤어요. 그런데 git status에는 app/page.tsx만 나와요. "
  "Mac의 기본 디스크(APFS)와 Windows의 NTFS는 대소문자를 가리지 않아서 Menu.tsx와 menu.tsx가 같은 파일이에요. "
  "git clone은 이런 디스크를 알아보고 core.ignorecase를 true로 켜요. 이 값은 직접 바꾸지 않아요. "
  "git ls-files는 git이 기억하는 파일 이름을 보여 줘요. 여기에 아직 Menu.tsx가 남아 있어요. kim이 push하면 GitHub에도 Menu.tsx 그대로 올라가요. "
  "React 컴포넌트는 React 6강, Next.js는 Next.js 1강부터 배워요. 지금은 파일 이름 한 글자가 어떻게 되는지만 봐요. "
  "이 환경은 Linux라서 대소문자를 가리는 디스크라, core.ignorecase true와 하드 링크(두 이름이 한 파일을 가리키게)로 Mac 디스크를 흉내 내고 git을 돌렸고, 출력은 그렇게 실제로 실행한 결과예요. "
  "git status의 안내 줄은 그 부분은 빼고 옮겼어요.", ("case", "파일 이름 대소문자"))

o = [sec("deploy-fail")] + head(EB3, "Linux 배포 서버에서는 대문자 하나 때문에 빌드가 멈춰요", TEAL)
dfl = [o_ for c, o_ in DEMO["deploy-fail"] if c == "npm run build"][0]
repo_name = [o_ for c, o_ in DEMO["deploy-fail"] if c == "#repo"][0][0]
DL = [("$", "~/cafe-app", "npm run build")] + [("o", dfl[0]), ("d", "…")]
for l in dfl:
    if l.startswith(("> Build error", "Error:", "./app/page.tsx")) or l.startswith("> 1 |"):
        DL.append(("e", l))
DS, DY = 30, 214
DW = twidth(DL, DS, LNX)
o.append(term(DL, L, DY, DW, size=DS, tid="t-deploy", title=LNX))
o.append(shake(1, "t-deploy"))
row_err = next(i for i, l in enumerate(DL) if "Module not found" in l[1])
o.append(under(2, L, DY, DS, row_err, DL[row_err][1], "Can't resolve '@/components/menu'", OR))
DH = theight(len(DL), DS)
# kim's folder and a fresh clone
BY = DY + DH + 50
for k, (who_, c, rel, note) in enumerate([("kim의 폴더 (Finder로 바꿈)", KIM, "components/menu.tsx", "import와 이름이 같아서 통과"), ("새로 받은 폴더 (배포 서버, 팀원)", INK, "components/Menu.tsx", "레포의 옛 이름이라 못 찾음")]):
    x = L + k * 880
    o.append(lab(x, BY, e(who_), c, 28, order=3))
    o.append(lab(x, BY + 46, e(rel), INK, 40, order=3, mono=True, at=DELAY(150)))
    o.append(lab(x, BY + 108, e(note), SUB, 26, order=3, at=DELAY(250)))
o.append(lab(L + DW + 40, DY + 40, "레포에 있는 이름", GRAY, 26, order=2))
o.append(lab(L + DW + 40, DY + 82, e(repo_name.replace("components/", "components/<br>")).replace("&lt;br&gt;", "<br>"), TEAL, 30, order=2, mono=True, w=1824 - L - DW - 40))
W("deploy-fail", o, "kim의 Mac에서는 잘 돌았는데 배포 서버에서 빌드가 멈췄어요. Vercel 같은 배포 서버는 Linux에서 빌드해요. "
  "레포에는 components/Menu.tsx가 있는데 코드는 @/components/menu를 찾아요. Next.js는 대소문자까지 비교하니 둘이 다른 이름이라 Module not found가 나요. "
  "kim의 폴더에서는 Finder로 바꾼 이름이 이미 menu.tsx라서 import와 맞고 빌드가 통과해요. 레포에는 옛 이름이 남아 있으니 새로 받은 곳에서는 Mac이라도 멈춰요. 새 폴더에 clone해서 빌드해 보면 배포 전에 찾을 수 있어요. "
  "React 6강에서 만날 Vite의 Failed to resolve import도 같은 종류의 오류예요. 배포 자체는 Next.js 10강에서 해요. "
  "출력은 GitHub 대신 쓴 임시 레포를 Linux에 새로 clone해서 Next.js 16.4.6(Turbopack)으로 실제로 실행한 결과이고, 수업의 Next.js는 16.5.1이에요. "
  "빌드 로그 가운데 줄과 코드 미리보기 뒷줄은 그 부분은 빼고 옮겼어요. 임시 폴더 경로는 프로젝트 기준 ./app으로 줄였고, kim의 폴더에서 통과하고 새 폴더에서 멈추는 것은 Mac에서 Next.js 16.5.1로 따로 확인했어요.")

o = [sec("case-fix")] + head(EB3, "git mv로 바꿔야 git도 이름이 바뀐 걸 알아요", TEAL)
FL2 = ([("$", CA, "git mv components/Menu.tsx components/menu.tsx"), ("$", CA, "git status"), ("d", "…")]
       + [("g", l) for l in pick(out("case-fix", "git status"), "renamed")]
       + [("$", CA, 'git commit -m "fix: Menu.tsx 이름을 menu.tsx로 바꾸기"')] + [("o", l) for l in out("case-fix", 'git commit -m "fix: Menu.tsx 이름을 menu.tsx로 바꾸기"')]
       + [("$", CA, "git ls-files components")] + [("o", l) for l in out("case-fix", "git ls-files components")])
FS2, FY2 = 24, 200
FW2 = twidth(FL2, FS2, MAC)
o.append(term(FL2, L, FY2, FW2, size=FS2, tid="t-fix", title=MAC))
o.append(under(1, L, FY2, FS2, 3, FL2[3][1], FL2[3][1].strip(), GR))
rr = next(i for i, l in enumerate(FL2) if "rename " in l[1])
o.append(lspot(2, L, FY2, FW2, theight(len(FL2), FS2), ty(FY2, rr, FS2), lh(FS2), bg=T_BG, bar=GR))
o.append(lspot_off(3))
FH2 = theight(len(FL2), FS2)
okl = [o_ for c, o_ in DEMO["deploy-ok"] if c == "npm run build"][0]
OK = [("$", "~/cafe-app", "npm run build")] + [("g" if "Compiled" in l else "o", l) for l in okl if "Compiled" in l or "Next.js" in l]
# the build that passes sits right of the terminal, its bottom on the terminal's bottom
OKX = L + FW2 + 40
OKW = 1824 - OKX
assert OKW >= twidth(OK, 22, LNX), (OKW, twidth(OK, 22, LNX))
OY = FY2 + FH2 - theight(len(OK), 22)
o.append(lab(OKX, OY - 50, "push한 뒤 배포 서버에서 다시 빌드하면", INK, 28, order=3))
o.append(term(OK, OKX, OY, OKW, size=22, tid="t-ok", title=LNX, attrs=SLIDE(3, 0, 60), shadow=SH_SAT))
o.append(caption("Finder의 이름 바꾸기는 디스크만 바꾸고, git mv는 git이 기억하는 이름까지 바꿔요.", FY2 + FH2 + 60, order=4))
o.append(why("git mv는 파일 이름과 git이 기억하는 이름을 한 번에 바꿔요. 대소문자만 달라도 renamed로 잡혀요.", order=1))
W("case-fix", o, "파일 이름의 대소문자를 바꿀 때는 Finder나 탐색기 말고 터미널에서 git mv로 바꿔요. "
  "git mv 뒤 git status에 renamed가 나오면 git이 바뀐 이름을 알아챈 거예요. 커밋 요약에도 rename 줄이 생겨요. "
  "git ls-files에 소문자 menu.tsx가 보이면 push하고, 배포 서버에서 다시 빌드하면 통과해요. "
  "이미 Finder로 바꿔 버렸다면 이름을 원래대로 돌린 뒤 git mv로 다시 바꿔요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요. 빌드 출력은 Next.js 16.4.6으로 Linux에서 실행했고 가운데 줄은 그 부분은 빼고 옮겼어요.")

# =====================================================================================
# part 4: paths and the executable bit
# =====================================================================================
EB4 = "4. 경로와 실행 권한"
o = [sec("path")] + head(EB4, "경로는 /로 적고, 파일 이름에 특수 문자를 피해요", OR)
o.append(progress(4))
o.append(lab(L, 214, "같은 practice 폴더를 적는 법 (1강에서 본 홈 폴더)", GRAY, 28))
cols = [(0, 420, "font-size:30px;font-weight:700"), (440, 1288, f"font-family:{MONO};font-size:34px;font-weight:700;color:{INK}")]
SEP = lambda s: re.sub(r"[\\/]", lambda m: f'<span{MARK(1)} style="color:{RED if m.group(0) == chr(92) else GR}">{m.group(0)}</span>', s)
data = [[f'<span style="color:{LEE}">Windows 탐색기</span>', SEP("C:\\Users\\kim\\practice")],
        [f'<span style="color:{LEE}">Windows Git Bash</span>', SEP("/c/Users/kim/practice")],
        [f'<span style="color:{KIM}">Mac 터미널</span>', SEP("/Users/kim/practice")]]
o += rows(L, 262, 1728, data, cols, 92)
o.append(lab(L, 562, "코드와 명령에는 /만 써요. import \"@/components/menu\"도 /예요.", INK, 30, order=1))
o.append(hair(L, 640, 1728))
o.append(lab(L, 670, "Windows가 파일 이름에 못 쓰는 글자", GRAY, 28, order=2))
chars = ["\\", "/", ":", "*", "?", "\"", "&lt;", "&gt;", "|"]
o.append(f'<div{STAGGER(2, 60)} style="position:absolute;left:{L}px;top:722px;display:flex;flex-direction:row;gap:18px">'
         + "".join(f'<p style="width:84px;height:84px;border-radius:14px;background:{tint(RED, .1)};border:2px solid {tint(RED, .35)};font-family:{MONO};font-size:44px;font-weight:700;line-height:80px;text-align:center;color:{RED}">{c}</p>' for c in chars) + '</div>')
o.append(lab(1080, 730, e("회의:12-17.md  →  회의-12-17.md"), INK, 32, order=3, mono=True))
o.append(lab(1080, 784, "Mac에서는 만들어져도 Windows 팀원은<br>그 파일을 못 받아요", SUB, 28, order=3, w=744))
W("path", o, "경로를 적는 법은 운영체제마다 달라요. Windows 탐색기는 역슬래시, Git Bash와 Mac은 슬래시를 써요. "
  "코드의 import 경로, 설정 파일, README의 명령에는 슬래시만 적어요. Windows의 Node.js와 git도 슬래시를 알아들어요. "
  "파일 이름에는 아래 아홉 글자를 쓰지 않아요. Mac과 Linux에서는 콜론이 든 이름도 만들 수 있지만, Windows 팀원이 clone하면 그 파일을 만들지 못해요. "
  "글자는 Microsoft 문서 Naming Files, Paths, and Namespaces의 예약 문자 목록이에요. "
  "이 장에 실제로 실행한 결과는 없고, Windows에서 clone이 막히는 장면은 이 환경(Linux)에서 재현하지 못해서 출력을 넣지 않았어요.", ("path", "경로와 실행 권한"))

o = [sec("chmod")] + head(EB4, "Windows에서 올린 스크립트는 실행 권한이 빠져요", OR)
XS = 22
ca1 = out("chmod-lee", 'git commit -m "chore: 준비 스크립트 추가"')
TL1 = [("$", TI, "git add setup.sh"), ("$", TI, 'git commit -m "chore: 준비 스크립트 추가"')] + [("o", l) for l in ca1]
pk = out("chmod-kim", "git pull origin main")
TR1 = [("$", TI, "git pull origin main"), ("d", "…")] + [("o", l) for l in pick(pk, "create mode")] + [("$", TI, "./setup.sh"), ("e", out("chmod-kim", "./setup.sh")[0])]
cf = out("chmod-fix", 'git commit -m "fix: setup.sh에 실행 권한 주기"')
TL2 = [("$", TI, "git update-index --chmod=+x setup.sh"), ("$", TI, 'git commit -m "fix: setup.sh에 실행 권한 주기"')] + [("o", l) for l in cf]
pa = out("chmod-after", "git pull origin main")
TR2 = [("$", TI, "git pull origin main"), ("d", "…")] + [("o", l) for l in pick(pa, "mode change")] + [("$", TI, "./setup.sh"), ("g", out("chmod-after", "./setup.sh")[0])]
LWc = max(twidth(TL1, XS), twidth(TL2, XS))
RXc = L + LWc + 40
RWc = 1824 - RXc
assert RWc >= max(twidth(TR1, XS), twidth(TR2, XS)), (RWc, twidth(TR1, XS))
HH = theight(max(len(TL1), len(TR1), len(TL2), len(TR2)), XS)
T1, T2 = 252, 252 + HH + 96
o.append(lab(L, T1 - 46, "lee · Windows · core.filemode false", LEE, 26))
o.append(term(TL1, L, T1, LWc, size=XS, tid="t-c1", h=HH))
o.append(lab(RXc, T1 - 46, "kim · Mac", KIM, 26))
o.append(term(TR1, RXc, T1, RWc, size=XS, tid="t-c2", h=HH))
o.append(ringat(1, L, T1, XS, 4, TL1[4][1], "100644", OR))
o.append(under(2, RXc, T1, XS, 4, TR1[4][1], "Permission denied", RED))
o.append(lab(L, T2 - 46, "lee가 git에 직접 +x를 적어요", LEE, 26, order=3))
o.append(term(TL2, L, T2, LWc, size=XS, tid="t-c3", h=HH, attrs=bi("rise", 3)))
o.append(lab(RXc, T2 - 46, "kim이 pull하면", KIM, 26, order=3))
o.append(term(TR2, RXc, T2, RWc, size=XS, tid="t-c4", h=HH, attrs=bi("rise", 3)))
o.append(under(4, L, T2, XS, 4, TL2[4][1], TL2[4][1].strip(), GR))
o.append(why("Windows 디스크에는 실행 권한 칸이 없어서, git에 직접 +x를 적어 줘요.", order=3))
W("chmod", o, "lee가 Windows에서 만든 setup.sh를 kim이 Mac에서 ./setup.sh로 실행하자 Permission denied가 났어요. "
  "Windows 디스크에는 실행 권한이라는 칸이 없어서 git clone이 core.filemode를 false로 켜요. 그래서 lee가 올린 파일은 늘 100644(실행 안 됨)로 들어가요. "
  "100755가 실행할 수 있는 파일이에요. 1강의 ls -al에서 본 맨 앞 글자들(rwx)과 같은 정보예요. "
  "lee가 git update-index --chmod=+x로 git에 직접 실행 권한을 적고 커밋하면 mode change 100644 => 100755가 나와요. kim은 pull만 하면 바로 실행돼요. "
  "급할 때 kim은 bash setup.sh처럼 bash를 앞에 붙여서 실행할 수 있어요. 레포에는 그래도 +x를 올려 둬요. "
  "Mac 기본 셸 zsh는 같은 오류를 permission denied로 조금 다르게 적어요. "
  "출력은 tools/demo.sh에서 core.filemode false로 Windows를 흉내 내 실제로 실행한 결과예요. Permission denied 줄은 대화형 bash로 실행한 결과이고, pull 출력의 앞부분은 그 부분은 빼고 옮겼어요.")

# =====================================================================================
# checklist
# =====================================================================================
o = [f'<section id="checklist" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">팀 점검표</h2>',
     lab(L + 440, 104, "한 줄씩 확인하고 안 된 것부터 맞춰요", SUB, 30)]
CHK = [(BL, "Windows는 core.autocrlf true, Mac은 input이에요", "git config --global core.autocrlf"),
       (GR, "레포 맨 위에 .gitattributes가 있어요", "* text=auto eol=lf"),
       (GR, "저장소에 CRLF가 없어요 (i/crlf가 안 보여요)", "git ls-files --eol"),
       (TEAL, "파일 이름 대소문자는 git mv로 바꿔요", "git mv 옛이름 새이름"),
       (TEAL, "git이 아는 이름과 import 이름이 같아요", "git ls-files"),
       (OR, "스크립트는 실행 권한이 있어요 (100755)", "git ls-files -s 파일"),
       (OR, "경로는 /, 파일 이름에 \\ : * ? \" < > | 가 없어요", "")]
RH2 = 92
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:{L}px;top:220px;width:1728px;height:{RH2 * len(CHK)}px">')
for i, (c, t, cmd_) in enumerate(CHK):
    y = i * RH2
    o.append(f'<div style="position:absolute;left:0;top:{y}px;width:1728px;height:{RH2}px;border-top:2px solid {LINE}">'
             f'<div style="position:absolute;left:0;top:{RH2 / 2 - 20:.0f}px;width:40px;height:40px;box-sizing:border-box;border:4px solid {c};border-radius:8px"></div>'
             + p(f"position:absolute;left:72px;top:0;width:980px;height:{RH2}px;display:flex;align-items:center;font-size:32px;font-weight:700;color:{INK}", f"<span>{e(t)}</span>")
             + (p(f"position:absolute;left:1080px;top:0;width:648px;height:{RH2}px;display:flex;align-items:center;font-family:{MONO};font-size:28px;font-weight:700;color:{c};white-space:nowrap", f"<span>{e(cmd_)}</span>") if cmd_ else "")
             + '</div>')
o.append('</div>')
o.append(hair(L, 220 + RH2 * len(CHK), 1728))
o.append(lab(L, 900, "새 팀 레포라면 첫 커밋에 .gitattributes를 같이 넣어요. 레포를 처음 만드는 순서는 12강 '팀 저장소 처음 설정하기'에 있어요.", SUB, 28, w=1728))
W("checklist", o, "팀에 Windows와 Mac이 섞여 있으면 이 일곱 줄을 한 번씩 확인해요. "
  "위 셋은 줄 끝 문자예요. 각자 autocrlf를 맞추고, 레포에 .gitattributes를 두고, git ls-files --eol로 저장소에 CRLF가 남았는지 봐요. "
  "가운데 둘은 대소문자예요. 이름은 git mv로 바꾸고, git ls-files의 이름과 import 이름을 맞춰요. "
  "아래 둘은 실행 권한과 경로예요. "
  "pull 받은 뒤 프로젝트가 안 돌아가면 15강 'pull 후 실행 오류 해결하기'도 같이 봐요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(BL, "줄 끝 문자 LF와 CRLF", "숨은 CR, core.autocrlf, 경고 읽기, VS Code", "picture", "vscode"),
         (GR, "레포에서 줄 끝 맞추기", ".gitattributes, git add --renormalize .", "attrs", "lee-after"),
         (TEAL, "파일 이름 대소문자", "core.ignorecase, Linux 빌드 오류, git mv", "case", "case-fix"),
         (OR, "경로와 실행 권한", "/와 \\, 못 쓰는 글자, git update-index --chmod=+x", "path", "chmod")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts, 1):
    y = 230 + (i - 1) * 160
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 30, str(i), c, 72, weight=900))
    t.append(lab(L + 130, y + 30, e(h_), INK, 40))
    t.append(lab(L + 130, y + 92, e(s_), SUB, 28))
    pg = f"{page[a]}–{page[b]}쪽" if page[a] != page[b] else f"{page[a]}쪽"
    t.append(lab(L + 1428, y + 50, pg, GRAY, 32, w=300, align="right"))
t.append(hair(L, 230 + 4 * 160, 1728))
t.append(lab(L, 920, f"{page['why']}쪽은 들어가기, {page['checklist']}쪽은 팀 점검표예요.", SUB, 28))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('팀 협업 실전 묶음이라 필요한 파트부터 골라 봐도 돼요. 한 줄만 고쳤는데 파일 전체가 바뀌면 1, 2파트를, 배포에서 파일을 못 찾으면 3파트를, 스크립트가 실행되지 않으면 4파트를 봐요. 팀원 한 명이 레포 규칙을 맞추면 나머지는 pull만 하면 돼요.')}</aside>\n</section>\n")

SECTIONS.update({"eol": {"description": "줄 끝 문자 LF와 CRLF", "start": "picture"},
                 "repo": {"description": "레포에서 줄 끝 맞추기", "start": "attrs"},
                 "wrap": {"description": "정리", "start": "checklist"}})
SECTIONS = dict(sorted(SECTIONS.items(), key=lambda kv: ORDER.index(kv[1]["start"])))
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "Windows·Mac 혼합 팀 설정", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
