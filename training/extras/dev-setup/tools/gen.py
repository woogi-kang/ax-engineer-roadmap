"""Generates every slide of the extra deck "개발 환경 한 번에 준비하기" and slides/deck.json.

Story: a command that is spelled right still says `command not found`. The learner sees which lesson needs which
program (day one: Git and VS Code), reads and runs examples/check.sh, fills the missing lines one by one
(Git, VS Code, the GitHub browser login), then learns what ~/.zshrc is and gets Node (nvm) and JDK 25 later.
Terminal output is read from tools/out/*.txt, written by tools/demo.py (real runs in empty HOME folders).

Layout rules (Stageshow, see tools/DESIGN.md): one focal object per slide, labels on the picture with a leader
line, hairline rows instead of bordered cards, terminals sized to their lines, windows drawn with real chrome and
quiet bars around the one button the story needs. Highlights come from tools/highlight.py, a different one per scene.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from highlight import *  # noqa: F401,F403  (spot, lspot, run, zoom, MARK, STAGGER, DIM, DELAY, PATH, shake ...)
pen_box = box

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY, TEAL = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180", "#0B7285"
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96          # side gutter
CW = 0.6        # JetBrains Mono advance width per em


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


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
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("언제 무엇을", BL), ("점검 스크립트", GR), ("Git과 VS Code", PUR), ("GitHub 로그인", OR), ("Node와 JDK", TEAL)]


def progress(n):
    """Part progress for a part's first slide: the five parts in a row, only the current one in color."""
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:28px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def caption(text, top=956, order=None, at_delay=0):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text,
             ' id="caption"' + bi("rise", order) + (DELAY(at_delay) if at_delay else ""))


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


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    mk = (f'<defs><marker id="ah{zlib.crc32(d.encode()) % 99999}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{zlib.crc32(d.encode()) % 99999})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    # a dashed line cannot be drawn with the dash trick, so it fades in
    return (f'<svg{bi("fade" if dashed else "draw", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP = 44, 24  # title bar height, top/bottom padding


def ty(top, i, size):
    """Top of line i inside a terminal placed at `top`."""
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
    if kind == "m":
        if len(l) > 2:  # the tint fades in on its step (MARK); the span keeps the line's color before that
            return p(st + f"color:{T_OUT};margin:0 -14px;padding:0 14px", f'<span{l[2]} style="display:block;color:{T_CMD};font-weight:700;background:rgba(242,196,109,.14);margin:0 -14px;padding:0 14px">'
                     + e(l[1].replace("\t", "    ")) + '</span>')
        return p(st + f"color:{T_CMD};font-weight:700;background:rgba(242,196,109,.14);margin:0 -14px;padding:0 14px", e(l[1].replace("\t", "    ")))
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    t = l[1].replace("\t", "    ")
    return p(st + f"color:{col}", e(t) if t else "&#160;")


def term(lines, left, top, w, size=28, tid="term", attrs="", title=None, h=None, shadow=None, extra=""):
    hh = h or theight(len(lines), size)
    sh = f"box-shadow:{shadow};" if shadow else ""
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px 32px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM}", e(title)) if title else "") + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o)


def cmdcol(prompt):
    return len(prompt) + 3



# ---------- text width, real output, file panel, window, "why" box ----------
def tw(text, size):
    """Width of monospaced text; Hangul falls back to Noto Sans KR (0.92em)."""
    return sum(size * (0.92 if ord(c) > 0x1100 else CW) for c in text)


def out(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", name + ".txt")) as f:
        return f.read().rstrip("\n").split("\n")


STATE = {"있음": T_OK, "없음": T_ERR, "낮음": T_CMD}


def chk(name, a=0, b=None):
    """Lines a..b of a saved check.sh run, with the state word in color."""
    o = []
    for t in out(name)[a:b]:
        m = re.match(r"(  )(있음|없음|낮음)(.*)", t)
        if m:
            o.append(("r", f'  <span style="color:{STATE[m[2]]};font-weight:700">{m[2]}</span>{e(m[3])}'))
        elif t.startswith("["):
            o.append(("r", f'<span style="color:{T_PROMPT};font-weight:700">{e(t)}</span>'))
        else:
            o.append(("o", t))
    return o


def ses(name, a=0, b=None):
    """Lines of a saved terminal session: `~ % cmd` becomes the deck's `~ $ cmd` prompt."""
    o = []
    for t in out(name)[a:b]:
        m = re.match(r"(~\S*) % (.*)", t)
        o.append(("$", m[1], m[2]) if m else ("o", t))
    return o


def filebox(name, lines, left, top, w, size=28, fid="file", attrs="", h=None, nums=None):
    """A light editor panel for a file. lines: strings or (html, raw)."""
    hh = h or 76 + len(lines) * lh(size) + 28
    o = [f'<div id="{fid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">',
         f'<div style="height:60px;background:#ECEAE3;display:flex;align-items:center;padding:0 28px">' + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK};white-space:nowrap", e(name)) + '</div>',
         f'<div style="padding:16px 28px 0 0;font-family:{MONO}">']
    for i, t in enumerate(lines):
        body = t[0] if isinstance(t, tuple) else e(t)
        o.append(p(f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;color:{GRAY if body.startswith('#') else INK}",
                   f'<span style="display:inline-block;width:76px;padding-right:24px;text-align:right;color:#B4B0A6;font-size:{size - 6}px">{(nums[i] or "") if nums else i + 1}</span>{body or "&#160;"}'))
    o.append('</div></div>')
    return "".join(o)


def fy(top, i, size):
    """Top of line i inside a filebox placed at `top`."""
    return top + 76 + i * lh(size)


def window(title, left, top, w, h, body, wid="win", attrs="", shadow=SH_HERO, bar="#E9E7E0", z=""):
    dots = "".join(f'<div style="width:16px;height:16px;border-radius:8px;background:{c}"></div>' for c in ("#F28B82", "#F2C46D", "#7FD18B"))
    return (f'<div id="{wid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border-radius:18px;box-shadow:{shadow};overflow:hidden;{z}">'
            f'<div style="height:56px;background:{bar};display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 22px">{dots}'
            + p(f"margin-left:14px;font-size:24px;font-weight:700;color:{SUB};white-space:nowrap", e(title)) + f'</div>{body}</div>')


def bar_(x, y, w, h=16, c="#E4E1D9"):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{h // 2}px;background:{c}"></div>'


def btn(x, y, w, text, on=True, bid="", h=64, size=28, color=BL):
    i = f' id="{bid}"' if bid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;font-size:{size}px;font-weight:700;line-height:{h}px;text-align:center;white-space:nowrap;"
             + (f"background:{color};color:#FFFFFF" if on else f"background:#ECEAE3;color:{SUB}"), e(text), i)


def why(text, color=BL, top=944):
    """The course's one-line "why" box, always at the bottom left."""
    return (f'<div id="whybox" style="position:absolute;left:{L}px;top:{top}px;height:68px;background:{tint(color, .08)};border:2px solid {tint(color, .35)};border-radius:14px;padding:0 28px;'
            f'display:flex;flex-direction:row;align-items:center;gap:22px;white-space:nowrap">'
            + p(f"font-size:28px;font-weight:900;color:{color}", "왜 이렇게 쓰나요?") + p(f"font-size:28px;color:{INK}", text) + '</div>')


def num(n, x, y, color, order=None, size=56, at=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * .54:.0f}px;font-weight:900;line-height:{size}px;text-align:center",
             str(n), bi("fade", order) + at)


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


def m(text, color=INK, size=30):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap">{e(text)}</span>'


REAL = "출력은 tools/demo.py에서 실제로 실행한 결과예요."
CHECK_URL = "https://axroadmap.com/decks/extras/dev-setup/examples/check.sh"
NVM_URL = "https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh"
SETUP = "~/setup"

# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 번외</p>',
       f'<h1{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.15;color:#F6F5F1">개발 환경<br>한 번에 준비하기</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">어느 강의 전에 무엇까지 깔면 되는지<br>점검하면서 하나씩 채워요</p>']
cov.append(term([("$", SETUP, "bash check.sh")] + chk("missing", 0, 7) + [("d", "")], 1090, 270, 1000, size=30, tid="cov-term", extra="background:#262D3A"))
cov.append(shine(2, "cov-term"))
W("cover", cov, "첫 강의 전에 보는 준비 자료예요. 강의마다 흩어진 설치를 한 자리에 모았어요. 한 번에 다 깔지 않아도 돼요. 첫날에는 Git과 VS Code 두 가지만 있으면 돼요. 나머지는 점검 스크립트로 빠진 것을 보고, 필요한 강의 전에 채워요.", ("intro", "들어가기"))
ORDER.append("toc")

# ---------- part 1: when each program is needed ----------
EB1 = "1. 언제 무엇을 준비하나"
o = [sec("notfound")] + head(EB1, "철자가 맞는데도 command not found가 나와요", BL)
o.append(term(ses("notfound"), L, 210, 1060, size=44, tid="t-nf", title="터미널"))
o.append(shake(1, "t-nf"))
o.append(underline(1, int(tx(L, 0, 44)), int(tx(L, 27, 44)), ty(210, 1, 44) + lh(44) - 6, T_ERR))
o.append(lab(1210, 262, "nvm은 나중에 까는 프로그램이에요.<br>철자는 맞게 쳤어요.", INK, 34, w=620, order=1, at=DELAY(250)))
data = [[f'<b style="color:{BL}">1</b>', "아직 설치하지 않았어요", "설치하고 다시 쳐요"], [f'<b style="color:{BL}">2</b>', "설치하기 전에 열어 둔 터미널이에요", "터미널을 닫고 새로 열어요"],
        [f'<b style="color:{BL}">3</b>', "켤 때 읽는 설정 파일에 nvm 줄이 없어요", "설정 파일을 만들고 다시 설치해요"]]
cols = [(0, 90, "font-size:56px;font-weight:900"), (100, 880, f"font-size:38px;font-weight:700;color:{INK}"), (1010, 718, f"font-size:32px;color:{SUB}")]
o += rows(L, 500, 1728, data, cols, 132, order_of=lambda i: 2, at_of=lambda i: DELAY(i * 120), kind="rise")
o.append(lab(L, 936, "세 가지 모두 이 번외에서 만나요. 지금은 이름만 봐 둬요.", SUB, 30))
o.append(progress(1))
W("notfound", o, "command not found는 터미널이 그 이름의 프로그램을 못 찾았다는 뜻이에요. 철자를 틀렸을 때도 나오는데, 그 장면은 터미널과 Git 1강에서 봐요. 여기서는 철자가 맞는데도 나와요. nvm은 React를 배우기 전에 까는 프로그램이에요. 까닭은 셋 가운데 하나예요. 아직 설치하지 않았거나, 설치하기 전에 열어 둔 터미널이거나, 터미널이 켤 때 읽는 설정 파일에 줄이 없어요. 2번과 3번은 설치를 해 놓고도 막히는 경우라 더 헷갈려요. 화면은 Mac의 zsh예요. Git Bash에서는 bash: nvm: command not found로 순서만 달라요. " + REAL, ("when", "언제 무엇을 준비하나"))

o = [sec("path")] + head(EB1, "터미널은 정해 둔 폴더에서만 이름을 찾아요", BL)
FX = [470, 800, 1130, 1460]
FN = ["/usr/bin", "/bin", "/usr/sbin", "/sbin"]
o.append(f'<div style="position:absolute;left:430px;top:236px;width:1394px;height:600px;border-radius:24px;background:{tint(BL, .06)}"></div>')
o.append(lab(470, 262, "PATH: 찾아볼 폴더를 차례로 적어 둔 목록", BL, 32))
for x, n in zip(FX, FN):
    o.append(f'<div style="position:absolute;left:{x}px;top:470px;width:290px;height:120px;border-radius:16px;background:{CARD};border:3px solid {BL if n == "/usr/bin" else "#CFCABF"};box-shadow:0 8px 24px rgba(29,35,48,.08);display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{INK}", n) + '</div>')
o.append(p(f"position:absolute;left:{L}px;top:356px;width:250px;height:84px;border-radius:14px;background:{T_BG};font-family:{MONO};font-size:38px;font-weight:700;line-height:84px;text-align:center;color:{T_CMD}", "git"))
o.append(p(f"position:absolute;left:{L}px;top:660px;width:250px;height:84px;border-radius:14px;background:{T_BG};font-family:{MONO};font-size:38px;font-weight:700;line-height:84px;text-align:center;color:{T_CMD}", "nvm"))


def dot(n, pid, x, y, color, ms=1300):
    return (f'<div{PATH(n, pid, ms)} style="position:absolute;left:{x - 15}px;top:{y - 15}px;width:30px;height:30px;border-radius:50%;'
            f'background:{color};border:5px solid #FFFFFF;box-shadow:0 4px 12px rgba(29,35,48,.3)"></div>')


o.append(path_svg("M356,398 L615,398 L615,456", GR, order=1, pid="p-git", arrow=False))
o.append(dot(1, "p-git", 615, 456, GR, 900))
o.append(lab(650, 376, "첫 폴더에 있어요. 실행해요", GR, 32, order=1, at=DELAY(700)))
o.append(path_svg("M356,702 L1724,702", RED, order=2, pid="p-nvm", arrow=False, dashed=False))
o.append(dot(2, "p-nvm", 1724, 702, RED, 1800))
for i, x in enumerate(FX):
    o.append(lab(x + 60, 612, "없어요", RED, 28, order=2, at=DELAY(350 + i * 380)))
o.append(lab(1090, 736, "command not found: nvm", RED, 36, order=2, mono=True, at=DELAY(1700)))
o.append(lab(L, 880, f"{m('command -v git', INK, 32)}를 치면 찾은 자리를 알려 줘요. Mac에서는 {m('/usr/bin/git', GR, 32)}이 나와요.", INK, 34, order=3))
o.append(lab(L, 938, "설치 프로그램은 이 목록에 폴더를 더해요. 목록은 터미널을 켤 때 한 번 읽어요.", SUB, 30, order=3))
W("path", o, "터미널은 컴퓨터 전체를 뒤지지 않고, 미리 정해 둔 폴더 몇 개에서만 이름을 찾아요. 그 폴더 목록을 PATH라고 불러요. git을 치면 첫 폴더 /usr/bin에서 찾아 바로 실행해요. nvm은 네 폴더 어디에도 없어서 command not found가 나와요. command -v git은 어느 폴더에서 찾았는지 알려 주는 명령이에요. 뒤에서 읽을 점검 스크립트도 이 명령으로 있는지 봐요. 설치 프로그램은 이 목록에 폴더를 더하는데, 목록은 터미널을 켤 때 읽어요. 그래서 설치한 뒤에는 터미널을 새로 열어요. PATH를 손으로 고치는 일은 이 번외에서 하지 않아요. 폴더 네 개는 점검을 돌린 Mac 셸의 기본값이에요. " + REAL)

o = [sec("when")] + head(EB1, "첫날에는 Git과 VS Code만 있으면 돼요", BL)
o.append(f'<div id="today" style="position:absolute;left:{L}px;top:214px;width:590px;height:700px;border-radius:26px;background:{BL};box-shadow:{SH_HERO}"></div>')
o.append(lab(L + 48, 256, "첫날", "#C9D9FF", 36))
o.append(lab(L + 48, 330, "Git", "#FFFFFF", 92, weight=900))
o.append(lab(L + 48, 462, "터미널에서 치는 기록 도구.<br>Windows는 Git Bash가 같이 깔려요", "#E3EBFF", 30))
o.append(lab(L + 48, 596, "VS Code", "#FFFFFF", 92, weight=900))
o.append(lab(L + 48, 728, "파일을 열고 고치는 편집기", "#E3EBFF", 30))
o.append(lab(L + 48, 832, "여기까지 하고 1강을 시작해요", "#FFFFFF", 32))
o.append(lab(760, 220, "그 뒤에는 강의를 시작하기 전에 하나씩", SUB, 32))
later = [("터미널과 Git 2강", "GitHub 로그인", "첫 push를 해요"), ("터미널과 Git 9강", "uv", "파이썬을 실행해요"), ("터미널과 Git 11강", "gh", "터미널에서 GitHub을 써요"),
         ("자바스크립트 1강", "Node.js", "main.js를 실행해요"), ("React 1강", "nvm", "Node 버전을 바꿔요"), ("Firebase 1강", "JDK 25", "에뮬레이터를 켜요")]
cols = [(0, 330, f"font-size:30px;color:{SUB}"), (340, 330, f"font-size:36px;font-weight:700;color:{INK}"), (690, 374, f"font-size:28px;color:{GRAY}")]
o += rows(760, 280, 1064, [[e(a), e(b), e(c)] for a, b, c in later], cols, 105, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 90))
W("when", o, "첫날에 필요한 것은 Git과 VS Code 두 가지예요. 여기까지만 하고 첫 강의를 시작해도 돼요. 오른쪽은 그 뒤에 언제 무엇이 필요한지예요. GitHub 로그인은 첫 push를 하는 터미널과 Git 2강, uv는 9강, gh는 11강, Node.js는 자바스크립트 1강, nvm은 React 1강, JDK 25는 Firebase 1강 전까지예요. 데이터베이스를 배우는 Docker Desktop과 LLM 과목의 Ollama는 그 강의에서 설치해요. 배우지 않는 과목의 프로그램은 깔지 않아도 돼요.")

# ---------- part 2: a script you read before you run ----------
EB2 = "2. 받은 스크립트를 읽고 실행하기"
o = [sec("script")] + head(EB2, "스크립트는 칠 명령을 차례로 적어 둔 파일이에요", GR)
o.append(filebox("hello.sh", ["echo 안녕하세요", "git --version"], L, 220, 760, size=40, fid="f-hello", h=330))
tl = [("$", "~", "bash hello.sh")] + [("o", t) for t in out("hello")]
o.append(term(tl, 960, 330, 864, size=36, tid="t-hello", shadow=SH_SAT, title="터미널"))
o.append(link(1, L + 76 + 20 + int(tw("echo 안녕하세요", 40)), fy(220, 0, 40) + 30, 976, ty(330, 1, 36) + 27, GR))
o.append(link(2, L + 76 + 20 + int(tw("git --version", 40)), fy(220, 1, 40) + 30, 976, ty(330, 2, 36) + 27, OR))
o.append(lab(L, 640, "bash 뒤에 파일 이름을 적으면<br>위에서부터 한 줄씩 대신 쳐 줘요.", INK, 40, w=1000))
o.append(lab(L, 780, "이름 끝의 .sh는 셸(터미널이 쓰는 말) 스크립트라는 표시예요.", SUB, 32))
o.append(why("명령이 스무 개여도 한 번만 쳐요. 빠뜨리거나 순서를 바꿀 일이 없어요.", GR))
o.append(progress(2))
W("script", o, "스크립트는 터미널에 칠 명령을 차례로 적어 둔 글자 파일이에요. hello.sh에는 두 줄이 있어요. bash hello.sh를 치면 bash가 파일을 위에서부터 읽으며 한 줄씩 실행해요. 첫 줄이 안녕하세요를, 둘째 줄이 Git 버전을 찍었어요. 손으로 두 번 친 것과 결과가 같아요. 셸은 내가 친 명령을 알아듣고 실행하는 프로그램이에요. Mac 터미널의 zsh, Git Bash의 bash가 셸이에요. " + REAL, ("script", "받은 스크립트를 읽고 실행하기"))

o = [sec("get")] + head(EB2, "받기, 읽기, 실행하기를 따로 해요", GR)
GS = 28
gl = [("$", SETUP, "curl -O " + CHECK_URL), ("$", SETUP, "cat check.sh"), ("$", SETUP, "bash check.sh")]
o.append(term(gl, L, 214, 1728, size=GS, tid="t-get", title="터미널"))
o.append(lspot(1, L, 214, 1728, theight(3, GS), ty(214, 0, GS), lh(GS), bg=T_BG, bar=BL))
o.append(lspot(2, L, 214, 1728, theight(3, GS), ty(214, 1, GS), lh(GS), bg=T_BG, bar=OR))
o.append(lspot(3, L, 214, 1728, theight(3, GS), ty(214, 2, GS), lh(GS), bg=T_BG, bar=GR))
o.append(lspot_off(4))
steps = [("받기", BL, "curl은 주소의 파일을 받아요.<br>-O(대문자 오)를 붙이면 같은 이름으로<br>지금 폴더에 저장해요.", "아직 아무것도 실행하지 않았어요"),
         ("읽기", OR, "cat으로 내용을 봐요.<br>길면 VS Code로 열어서<br>위에서부터 봐요.", "모르는 줄이 있어도 괜찮아요"),
         ("실행하기", GR, "무엇을 하는지 알고 나서<br>bash로 실행해요.", "여기서 처음으로 실행돼요")]
for i, (t, c, d, n) in enumerate(steps):
    x = L + i * 592
    o.append(num(i + 1, x, 480, c, order=i + 1))
    o.append(lab(x + 76, 480, t, c, 40, order=i + 1))
    o.append(lab(x, 572, d, INK, 32, order=i + 1, w=560, weight=400))
    o.append(lab(x, 736, n, SUB, 30, order=i + 1, w=560))
o.append(lab(L, 842, "Windows는 Git Bash에서 쳐요. 아직 없으면 다음 파트의 Git 설치부터 하고 와요.", PUR, 32))
o.append(why("스크립트는 내 권한으로 파일을 지울 수도 있어요. 읽을 틈을 두면 멈출 수 있어요.", GR))
W("get", o, "인터넷에서 받은 스크립트는 받기, 읽기, 실행하기를 나눠서 해요. 스크립트 안의 명령은 내가 직접 친 것과 똑같은 힘이 있어요. 파일을 지우는 줄이 있으면 정말 지워요. curl은 주소에 있는 파일을 받아 오는 명령이고, -O는 같은 이름으로 저장하라는 옵션이에요. 이때는 파일만 생겨요. cat으로 읽어 본 다음에 bash로 실행해요. 주소는 이 사이트의 점검 스크립트예요. 해설의 실습에서 그대로 복사해서 쳐요. Windows는 Git Bash가 Git과 같이 깔리니, 아직 없으면 다음 파트의 Git 설치를 먼저 해요.")

o = [sec("read")] + head(EB2, "실행하기 전에 없어야 할 말부터 찾아요", GR)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "check.sh")).read().split("\n")
h0 = next(i for i, t in enumerate(src) if t.startswith("has()"))
a0 = next(i for i, t in enumerate(src) if t.startswith("if [ $git = yes ]"))
nums = [h0 + 1, None] + [a0 + 1 + k for k in range(5)]
RS = 26
box_w = 1030
bh = 76 + len(nums) * lh(RS) + 28
o.append(filebox("check.sh", [src[n - 1] if n else "..." for n in nums], L, 210, box_w, size=RS, fid="f-check", nums=nums))
o.append(lspot(1, L, 210, box_w, bh, fy(210, 0, RS), lh(RS), bg=CARD, bar=BL))
o.append(lspot(2, L, 210, box_w, bh, fy(210, 3, RS), lh(RS), bg=CARD, bar=GR))
o.append(lspot_off(3))
o.append(lab(L, 210 + bh + 34, f"{m('has', BL, 32)}는 이름이 있는지만 봐요.", INK, 34, order=1))
o.append(lab(L, 210 + bh + 92, f"{m('git --version', GR, 32)}은 버전만 물어요.", INK, 34, order=2))
o.append(term([("$", "~/.../setup", t[2]) if t[0] == "$" else t for t in ses("check-read")], 1160, 210, 664, size=26, tid="t-grep", shadow=SH_SAT, title="터미널"))
o.append(lab(1160, 516, m("sudo", RED, 34) + " 관리자 권한으로 실행", INK, 32, order=3))
o.append(lab(1160, 576, m("install", RED, 34) + " 무언가를 설치", INK, 32, order=3, at=DELAY(120)))
o.append(lab(1160, 662, "두 낱말이 든 줄이 0줄이에요.<br>이 스크립트는 보기만 해요.", GR, 32, order=3, w=664, at=DELAY(240)))
o.append(lab(L, 836, f"{m('grep -c 낱말 파일', INK, 32)}은 그 낱말이 든 줄이 몇 줄인지 세요.", INK, 34))
o.append(why("백 줄을 다 이해하지 못해도, 설치나 권한을 쓰는 줄은 먼저 찾을 수 있어요.", GR))
W("read", o, "모르는 스크립트는 무엇을 바꾸는지부터 봐요. sudo는 관리자 권한으로 실행하는 말이고, install은 설치예요. grep -c는 파일에서 그 낱말이 든 줄을 세는 명령이에요. check.sh에서는 둘 다 0이 나와요. 왼쪽은 check.sh에서 Git을 보는 부분이에요. has는 스크립트 위쪽에서 만든 이름으로, 앞에서 본 command -v를 불러 있는지만 확인해요. 가운데 줄은 …로 줄였어요. 결과를 /dev/null로 보내는 것은 화면에 찍지 않고 버린다는 뜻이에요. 0줄이라고 해서 무조건 안전하다는 뜻은 아니에요. rm이나 curl처럼 지우고 받는 말도 같이 찾고, 받은 주소가 내가 아는 곳인지도 봐요. " + REAL)

o = [sec("first")] + head(EB2, "[첫날] 묶음의 없음부터 채워요", GR)
FS = 27
fl = [("$", SETUP, "bash check.sh")] + chk("no-git")
o.append(term(fl, L, 200, 1130, size=FS, tid="t-first", title="터미널"))
ft = lambda i: ty(200, i, FS)
o.append(spot(1, L + 16, ft(1) - 4, 1098, 3 * lh(FS) + 8, pad=0, r=12, dim=0.45))
o.append(spot(2, L + 16, ft(5) - 4, 1098, 3 * lh(FS) + 8, pad=0, r=12, dim=0.45))
o.append(spot(3, L + 16, ft(14) - 4, 1098, lh(FS) + 8, pad=0, r=12, dim=0.45))
o.append(spot_off(4))
for i, (row, t, d, c) in enumerate([(1, "오늘 채워요", "Git 한 줄이 없음이에요", BL), (5, "첫 push 전에 채워요", "터미널과 Git 2강에서 해도 돼요", OR), (9, "그 강의 전에 채워요", "지금은 없음이어도 괜찮아요", GRAY), (14, "낮음", "있지만 필요한 버전보다 낮아요", OR)]):
    y = ft(row) - 6
    o.append(lead(1300, y + 24, 1240, y + 24, c, dot=False))
    o.append(lab(1316, y, t, c, 34))
    o.append(lab(1316, y + 48, d, SUB, 28))
W("first", o, "없음이 여러 개 나와도 오늘 할 일은 맨 위 묶음뿐이에요. 이 화면은 Git이 없는 새 Mac처럼 만들어 돌린 결과예요. 첫날 묶음에서 Git 한 줄이 없음이라 맨 아래 줄이 1개가 빠졌다고 알려 줘요. 둘째 묶음은 첫 push 전까지, 셋째 묶음은 줄마다 적힌 강의 전까지 채우면 돼요. 낮음은 프로그램이 있지만 필요한 버전보다 낮다는 뜻이에요. JDK 줄의 1.8.0_511은 예전 Java예요. 버전 숫자는 컴퓨터마다 달라요. " + REAL)

# ---------- part 3: day one ----------
EB3 = "3. 첫날: Git과 VS Code"
o = [sec("git-mac")] + head(EB3, "Mac은 git --version을 치면 설치 창이 떠요", PUR)
o.append(term([("$", "~", "git --version")], L, 214, 1100, size=44, tid="t-gitm", title="터미널", h=440))
dlg = (bar_(56, 100, 470, 20, "#D5D1C7") + bar_(56, 140, 380, 16) + bar_(56, 172, 420, 16)
       + btn(240, 236, 180, "취소", on=False) + btn(440, 236, 180, "설치", bid="b-inst", color=PUR))
o.append(f'<div{SLIDE(1, 0, -60)} id="dlg" style="position:absolute;left:640px;top:360px;width:660px;height:330px;background:{CARD};border-radius:22px;box-shadow:{SH_SAT}">{dlg}</div>')
o.append(cursor(2, 640 + 530, 360 + 268))
o.append(cursor_off(3))
o.append(lab(1350, 400, "Git이 없으면<br>설치할지 묻는 창", INK, 34, order=1, at=DELAY(250)))
o.append(lab(1350, 520, "설치를 누르고<br>끝날 때까지 기다려요", PUR, 34, order=2, at=DELAY(250)))
o.append(lab(L, 742, "끝나면 터미널을 새로 열어 다시 쳐요. 버전이 나오면 준비됐어요.", INK, 34, order=3))
o.append(term([("$", "~", "git --version"), ("o", out("hello")[1])], L, 800, 900, size=32, tid="t-gitm2", attrs=bi("rise", 3)))
o.append(progress(3))
W("git-mac", o, "Mac은 터미널에서 git --version을 쳐요. Git이 없으면 설치할지 묻는 창이 떠요. 설치를 누르고 끝날 때까지 기다려요. 이 창은 Git이 든 애플의 개발 도구 묶음(Command Line Tools)을 받는 창이에요. 이미 있으면 창 없이 버전이 바로 나와요. 끝나면 터미널을 새로 열고 같은 명령을 한 번 더 쳐요. 숫자와 괄호 안 글자는 컴퓨터마다 달라요. 창은 버튼만 남기고 단순하게 그린 그림이에요. 설치 방법은 터미널과 Git 1강과 같고, git-scm.com 안내에서 2026-12-23에 확인했어요. " + REAL, ("dayone", "첫날: Git과 VS Code"))

o = [sec("git-win")] + head(EB3, "Windows는 기본값 그대로 Next를 눌러요", PUR)
rad = lambda y, on, t, s, w: (f'<div style="position:absolute;left:56px;top:{y + 4}px;width:28px;height:28px;border-radius:50%;border:3px solid {PUR if on else "#B4B9C3"};display:flex;align-items:center;justify-content:center">'
                             + (f'<div style="width:14px;height:14px;border-radius:50%;background:{PUR}"></div>' if on else "") + '</div>'
                             + p(f"position:absolute;left:104px;top:{y}px;font-size:26px;font-weight:{700 if on else 400};color:{INK if on else SUB};white-space:nowrap", e(t)) + bar_(104, y + 46, w))
body = (p(f"position:absolute;left:56px;top:92px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", "Adjusting your PATH environment")
        + p(f"position:absolute;left:56px;top:138px;font-size:24px;color:{SUB};white-space:nowrap", "How would you like to use Git from the command line?")
        + rad(204, False, "Use Git from Git Bash only", "", 560) + rad(300, True, "Git from the command line and also from 3rd-party software", "", 700)
        + rad(396, False, "Use Git and optional Unix tools from the Command Prompt", "", 620)
        + f'<div style="position:absolute;left:0;top:500px;width:1010px;height:2px;background:{LINE}"></div>'
        + btn(530, 528, 130, "Back", on=False, h=56, size=24) + btn(676, 528, 130, "Next", h=56, size=24, bid="b-next", color=PUR) + btn(822, 528, 130, "Cancel", on=False, h=56, size=24))
o.append(window("Git for Windows 설치 프로그램", L, 214, 1010, 612, body, wid="w-gfw"))
o.append(cursor(1, L + 741, 214 + 556))
o.append(cursor_off(2))
o.append(lab(1170, 250, "이런 화면이 여러 장 나와요.<br>고르지 말고 Next만 눌러요.", INK, 34, order=1, at=DELAY(250)))
menu = (f'<div style="position:absolute;left:28px;top:28px;width:540px;height:64px;border-radius:32px;background:#F1EFE9"></div>' + p(f"position:absolute;left:64px;top:40px;font-size:28px;color:{INK}", "git bash")
        + f'<div id="r-gb" style="position:absolute;left:28px;top:120px;width:540px;height:100px;border-radius:14px;background:{tint(PUR, .12)}"></div>'
        + f'<div style="position:absolute;left:52px;top:142px;width:56px;height:56px;border-radius:12px;background:{T_BG}"></div>' + p(f"position:absolute;left:64px;top:154px;font-family:{MONO};font-size:24px;font-weight:700;color:{T_OK}", "$_")
        + p(f"position:absolute;left:132px;top:150px;font-size:32px;font-weight:700;color:{INK}", "Git Bash") + bar_(52, 252, 380) + bar_(52, 288, 300))
o.append(f'<div{SLIDE(2, 0, 60)} style="position:absolute;left:1170px;top:430px;width:596px;height:340px;border-radius:20px;background:{CARD};box-shadow:{SH_SAT};overflow:hidden">{menu}</div>')
o.append(lab(1170, 380, "끝나면 시작 메뉴에서 Git Bash를 열어요", PUR, 32, order=2))
o.append(lab(L, 866, f"Git Bash를 열어 {m('git --version', INK, 32)}을 쳐요. 앞으로 터미널이라고 하면 Windows에서는 Git Bash예요.", INK, 34, order=3))
o.append(why("PATH 화면을 기본값으로 두면 VS Code 같은 다른 프로그램도 Git을 찾아요.", PUR))
W("git-win", o, "Windows는 git-scm.com에서 설치 파일을 받아 실행하고, 기본값 그대로 Next를 눌러요. 화면이 여러 장이라 겁이 날 수 있는데 고를 것은 없어요. 그림은 그 가운데 PATH를 묻는 화면이에요. 둘째 줄이 기본값이고 추천이라고 적혀 있어요. 끝나면 시작 메뉴에서 Git Bash를 찾아 열어요. 이 과정의 명령은 모두 Git Bash에서 쳐요. 명령 프롬프트나 PowerShell은 따로 말할 때만 써요. 2026-12-23에 공식 페이지에서 본 최신 버전은 2.56.1이에요. 화면 글자는 설치 프로그램 소스에서 확인했고, 그림은 단순하게 그렸어요. Windows 화면은 직접 띄워 보지 않았어요.")

o = [sec("vscode")] + head(EB3, "VS Code는 받은 파일을 옮기거나 실행해요", PUR)
app = lambda x, y, s=150: (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:32px;background:#0F6CBD;display:flex;align-items:center;justify-content:center">'
                           + p(f"font-family:{MONO};font-size:{s * .36:.0f}px;font-weight:900;color:#FFFFFF", "&lt;/&gt;") + '</div>')
body = (p(f"position:absolute;left:60px;top:300px;width:220px;text-align:center;font-size:26px;font-weight:700;color:{INK}", "Visual Studio Code")
        + f'<div style="position:absolute;left:560px;top:150px;width:170px;height:124px;border-radius:14px;background:#7DB7E8"></div><div style="position:absolute;left:560px;top:132px;width:80px;height:40px;border-radius:10px;background:#7DB7E8"></div>'
        + p(f"position:absolute;left:520px;top:300px;width:250px;text-align:center;font-size:26px;font-weight:700;color:{INK}", "Applications"))
o.append(lab(L, 212, "Mac", PUR, 38))
o.append(window(".dmg를 열면 나오는 창", L, 274, 836, 420, body, wid="w-dmg"))
o.append(path_svg("M400,480 C480,430 560,430 640,480", PUR, order=1, pid="p-drag", arrow=True))
o.append(app(L + 95, 274 + 130))
o.append(lab(L, 724, "아이콘을 Applications(응용 프로그램)로 끌어요.<br>창 안에서 바로 열지 않아요.", INK, 32, order=1, at=DELAY(300)))
o.append(lab(1000, 212, "Windows", PUR, 38))
body = (f'<div id="r-exe" style="position:absolute;left:32px;top:92px;width:760px;height:88px;border-radius:14px;background:{tint(PUR, .12)}"></div>'
        + f'<div style="position:absolute;left:56px;top:108px;width:56px;height:56px;border-radius:12px;background:#0F6CBD"></div>'
        + p(f"position:absolute;left:136px;top:118px;font-family:{MONO};font-size:26px;font-weight:700;color:{INK};white-space:nowrap", "VSCodeUserSetup-{버전}.exe")
        + "".join(f'<div style="position:absolute;left:56px;top:{204 + i * 68}px;width:44px;height:44px;border-radius:10px;background:#ECEAE3"></div>' + bar_(136, 218 + i * 68, w) for i, w in enumerate((420, 340, 460))))
o.append(window("다운로드", 1000, 274, 824, 420, body, wid="w-dl"))
o.append(cursor(2, 1000 + 330, 274 + 136))
o.append(cursor_off(3))
o.append(lab(1000, 724, "두 번 눌러 실행하고 안내대로 넘겨요.<br>관리자 권한이 필요 없는 파일이에요.", INK, 32, order=2, at=DELAY(300)))
o.append(lab(L, 868, f"{m('code.visualstudio.com', PUR, 34)}에서 받아요. 확장과 화면 설명은 터미널과 Git 5강에서 해요.", INK, 34))
W("vscode", o, "VS Code는 code.visualstudio.com에서 내 컴퓨터에 맞는 파일을 받아요. Mac은 받은 .dmg를 열고 Visual Studio Code를 Applications(응용 프로그램) 폴더로 끌어요. .dmg 창 안에서 바로 열면 나중에 못 찾아요. Windows는 받은 .exe를 실행하고 안내대로 넘겨요. 처음 켜면 한국어 언어 팩을 권하는 알림이 뜰 수 있어요. 언어 팩을 깔면 메뉴가 한국어로 나와요. 5강은 영어와 한국어 메뉴 이름을 같이 적어요. 설치 방법은 공식 문서에서 2026-12-23에 확인했어요. 그날 공식 문서의 최신 릴리스는 1.151이에요. 그림은 단순하게 그렸어요.")

o = [sec("again")] + head(EB3, "하나 채울 때마다 같은 명령을 다시 쳐요", PUR)
AS = 29
la = [("$", SETUP, "bash check.sh")] + chk("no-git", 0, 3) + [("d", "...")] + chk("no-git", 15)
ra = [("$", SETUP, "bash check.sh")] + chk("missing", 0, 3) + [("d", "...")] + chk("missing", 15)
ah = theight(len(la), AS)
o.append(lab(L, 216, "Git을 깔기 전", RED, 34))
o.append(term(la, L, 272, 850, size=AS, tid="t-before", h=ah))
o.append(lab(974, 216, "Git을 깐 뒤", GR, 34, order=1))
o.append(term(ra, 974, 272, 850, size=AS, tid="t-after", attrs=bi("rise", 1), h=ah))
o.append(box(2, int(tx(974, 1, AS)), ty(272, 2, AS) + 2, 720, lh(AS) - 4, T_OK))
o.append(underline(3, int(tx(974, 0, AS)), int(tx(974, 0, AS) + tw("첫날 준비가 끝났어요.", AS)), ty(272, 5, AS) + lh(AS) - 4, T_OK))
o.append(lab(L, 272 + ah + 50, "한 줄이 있음으로 바뀌고, 맨 아래 문장도 바뀌었어요.", INK, 40, order=2))
o.append(lab(L, 272 + ah + 122, "바뀌지 않으면 먼저 터미널을 새로 열고 다시 쳐요. 여기까지가 첫날이에요. 이제 1강을 시작해도 돼요.", SUB, 32, order=3, w=1728))
o.append(why("설치 화면이 끝났다는 말보다, 터미널이 찾는지 보는 쪽이 확실해요.", PUR))
W("again", o, "하나를 설치할 때마다 같은 점검을 다시 돌려서 줄이 바뀌었는지 봐요. 왼쪽은 Git이 없을 때, 오른쪽은 있을 때예요. 달라진 것은 Git 한 줄과 맨 아래 문장이에요. 둘째, 셋째 묶음은 …로 줄였어요. 설치했는데 줄이 그대로면 설치하기 전에 열어 둔 터미널일 수 있어요. 새로 열고 다시 쳐요. 여기까지가 첫날이에요. 다음 파트는 터미널과 Git 2강 전에 봐도 돼요. " + REAL)

# ---------- part 4: the GitHub login ----------
EB4 = "4. GitHub 첫 로그인"
o = [sec("denied")] + head(EB4, "GitHub 비밀번호를 넣으면 push가 거절돼요", OR)
DP = "~/first-push"
dl = [("$", DP, "git push origin main"), ("o", "Username for 'https://github.com': kim"), ("o", "Password for 'https://kim@github.com':"),
      ("e", "remote: Invalid username or token. Password authentication is"), ("e", "not supported for Git operations."),
      ("e", "fatal: Authentication failed for"), ("e", "'https://github.com/kim/first-push.git/'")]
o.append(term(dl, L, 214, 1400, size=34, tid="t-deny", title="터미널"))
o.append(shake(1, "t-deny"))
DT = lambda i: ty(214, i, 34)
o.append(underline(1, int(tx(L, 35, 34)), int(tx(L, 61, 34)), DT(3) + lh(34) - 5, T_ERR))
o.append(underline(1, int(tx(L, 0, 34)), int(tx(L, 13, 34)), DT(4) + lh(34) - 5, T_ERR))
o.append(lab(1530, 330, "비밀번호를 쳐도<br>화면에 안 보여요", SUB, 30, w=290))
o.append(lab(L, 750, "웹사이트에 들어갈 때 쓰는 비밀번호가 맞아도, git push에는 쓸 수 없어요.", INK, 38, order=2))
o.append(lab(L, 826, "대신 브라우저에서 로그인하고, 그 결과를 기억해 주는 프로그램을 둬요.", OR, 38, order=2, at=DELAY(200)))
o.append(lab(L, 920, "Username을 묻는 줄이 보이면 Ctrl+C로 나와서 이 파트의 준비부터 해요.", SUB, 32, order=3))
o.append(progress(4))
W("denied", o, "GitHub은 git push에서 계정 비밀번호를 받지 않아요. 준비 없이 push하면 터미널이 Username과 Password를 물어요. 맞는 비밀번호를 넣어도 Password authentication is not supported for Git operations라며 거절해요. 비밀번호를 칠 때 화면에 아무것도 안 나타나는 것은 원래 그래요. Username을 묻는 줄이 보이면 로그인 준비가 안 된 거예요. Ctrl+C로 나와요. 실제 GitHub에 틀린 로그인을 보내지 않으려고, 같은 답을 돌려주는 연습 서버를 이 컴퓨터에 켜고 돌렸어요. remote: 줄의 문장은 GitHub이 쓰는 문장이고, 주소는 github.com으로 맞췄어요. 긴 줄은 두 줄로 나눴어요. " + REAL, ("login", "GitHub 첫 로그인"))

o = [sec("who")] + head(EB4, "커밋에 남을 이름과 메일을 한 번 적어요", OR)
WS = 32
wl = [("$", "~", 'git config --global user.name <span style="color:#FFFFFF">"홍길동"</span>', "raw"), ("$", "~", 'git config --global user.email <span style="color:#FFFFFF">"gildong@example.com"</span>', "raw"),
      ("$", "~", "git config --global init.defaultBranch main")]
o.append(num(1, L, 214, OR))
o.append(lab(L + 76, 214, f"{m('github.com/signup', OR, 36)}에서 가입하고, GitHub이 보낸 메일로 주소를 확인해요.", INK, 38))
o.append(num(2, L, 310, OR, order=1))
o.append(lab(L + 76, 310, "내 이름과 가입한 메일로 바꿔 세 줄을 쳐요.", INK, 38, order=1))
o.append(term(wl, L + 76, 384, 1180, size=WS, tid="t-conf", attrs=bi("rise", 1), title="터미널"))
o.append(lab(L + 76, 652, "커밋을 하나 만들어 git log로 보면 그대로 남아 있어요.", INK, 34, order=2))
gl = [("$", DP, "git log"), ("o", "commit b7a4c86..."), ("r", f'Author: <span style="color:{T_CMD};font-weight:700">홍길동 &lt;gildong@example.com&gt;</span>')]
o.append(term(gl, L + 76, 712, 1180, size=WS, tid="t-log", attrs=bi("rise", 2), title="터미널"))
o.append(path_svg(f"M1374,470 C1530,520 1530,820 1374,{ty(712, 2, WS) + 24}", OR, order=2, pid="p-who"))
o.append(lab(1528, 590, "적은 글자가<br>커밋마다<br>남아요", OR, 36, order=2, at=DELAY(300)))
W("who", o, "가입한 다음에는 커밋에 적힐 이름과 메일을 내 컴퓨터에 한 번 적어 둬요. 계정은 github.com/signup에서 만들고 메일 확인까지 마쳐요. git config --global은 이 컴퓨터의 모든 저장소에 쓰는 설정이에요. 로그인은 아니에요. 그래서 이름을 적어도 push는 따로 로그인해야 해요. 이메일은 가입한 주소와 같게 적어야 GitHub이 내 커밋으로 알아봐요. 공개 저장소의 커밋에는 이 메일이 보여요. 명령의 뜻은 터미널과 Git 2강에서 다시 봐요. git log의 커밋 번호는 앞 일곱 자리만 남기고 줄였어요. " + REAL)

o = [sec("gcm")] + head(EB4, "로그인 창을 띄우는 GCM을 준비해요", OR)
files = [("gcm-osx-arm64-3.0.2.pkg", 1), ("gcm-osx-arm64-3.0.2.tar.gz", 0), ("gcm-osx-x64-3.0.2.pkg", 2), ("gcm-osx-x64-3.0.2.tar.gz", 0), ("gcm-win-x64-3.0.2.exe", 0)]
body = p(f"position:absolute;left:48px;top:84px;font-size:30px;font-weight:700;color:{INK}", "Assets")
for i, (n, k) in enumerate(files):
    y = 142 + i * 74
    body += f'<div style="position:absolute;left:48px;top:{y}px;width:864px;height:2px;background:{LINE}"></div>'
    body += p(f"position:absolute;left:64px;top:{y + 16}px;font-family:{MONO};font-size:30px;font-weight:{700 if k else 400};color:{ {0: '#A8ABB3', 1: OR, 2: INK}[k]};white-space:nowrap", n)
o.append(window("GCM 배포 페이지", L, 214, 960, 560, body, wid="w-rel"))
o.append(box(1, L + 44, 214 + 142 + 8, 560, 60, OR))
o.append(lead(1096, 214 + 142 + 38, 712, 214 + 142 + 38, OR, order=1))
o.append(lab(1112, 214 + 142 + 14, "M1부터 나온 Mac", OR, 34, order=1))
o.append(lead(1096, 214 + 290 + 38, 676, 214 + 290 + 38, INK, order=2))
o.append(lab(1112, 214 + 290 + 14, "인텔 Mac", INK, 34, order=2))
o.append(lab(1112, 224, "Windows는 Git for Windows에<br>들어 있어서 받지 않아요.", PUR, 32))
o.append(term([("$", "~", "uname -m"), ("o", "arm64")], 1112, 578, 712, size=32, tid="t-arch", attrs=bi("rise", 3)))
o.append(lab(1112, 782, "arm64면 위, x86_64면 아래 파일이에요", SUB, 30, order=3))
o.append(lab(L, 850, f"설치한 뒤 새 터미널에서 {m('git credential-manager --version', INK, 32)}에 번호가 나오면 준비됐어요.", INK, 34, order=4))
o.append(why("push할 때마다 토큰을 만들어 붙여 넣지 않아도 돼요. 로그인은 브라우저에서 해요.", OR))
W("gcm", o, "Git Credential Manager(GCM)는 git push 때 브라우저 로그인 창을 띄우고, 로그인을 기억해 두는 프로그램이에요. Windows는 Git for Windows를 깔 때 같이 들어와요. Mac은 GCM 배포 페이지의 Assets에서 .pkg 파일을 하나 받아 두 번 눌러 설치해요. 칩에 따라 파일이 달라요. uname -m을 쳐서 arm64가 나오면 arm64 파일, x86_64가 나오면 x64 파일이에요. 이름이 비슷한 .tar.gz는 받지 않아요. 목록은 2026-12-23의 최신 3.0.2에서 다섯 개만 옮겼어요. GCM은 이 컴퓨터에 설치하지 않았어요. 설치 화면과 버전 확인은 공식 문서로만 확인했어요. uname 출력은 실제로 실행한 결과예요.")

o = [sec("connect")] + head(EB4, "처음 push하면 로그인 창이 한 번 떠요", OR)
o.append(num(1, L, 214, OR))
o.append(lab(L + 72, 220, "터미널에서 push", INK, 32))
o.append(term([("$", "~/first-push", "git push origin main")], L, 290, 760, size=28, tid="t-conn", title="터미널", h=470))
body = (p(f"position:absolute;left:0;top:96px;width:560px;text-align:center;font-size:36px;font-weight:700;color:{INK}", "Connect to GitHub") + bar_(150, 160, 260)
        + btn(60, 220, 440, "Sign in with your browser", bid="b-sign", color=OR) + bar_(90, 330, 380) + bar_(90, 366, 300))
o.append(num(2, 700, 214, OR, order=1))
o.append(lab(772, 220, "창에서 브라우저 고르기", INK, 32, order=1))
o.append(window("Git Credential Manager", 660, 420, 560, 410, body, wid="w-conn", attrs=SLIDE(1, 0, 80), shadow=SH_SAT))
o.append(cursor(2, 660 + 280, 420 + 252))
body = (p(f"position:absolute;left:0;top:92px;width:520px;text-align:center;font-size:32px;font-weight:700;color:{INK}", "GitHub 로그인") + bar_(60, 156, 400, 52, "#F1EFE9") + bar_(60, 226, 400, 52, "#F1EFE9") + btn(60, 300, 400, "로그인하고 허용", color=GR))
o.append(num(3, 1310, 214, OR, order=3))
o.append(lab(1382, 220, "브라우저에서 로그인", INK, 32, order=3))
o.append(cursor_off(3))
o.append(window("github.com", 1290, 290, 520, 440, body, wid="w-gh", attrs=SLIDE(3, 80, 0), shadow=SH_SAT))
o.append(path_svg("M1550,750 C1540,910 560,930 480,790", GR, order=4, pid="p-back"))
o.append(lab(820, 896, "터미널로 돌아오면 push가 이어져요", GR, 34, order=4, extra=f"background:{BG};padding:0 16px;"))
W("connect", o, "GCM이 있으면 처음 push할 때 로그인 창이 한 번 떠요. 1번, git push origin main을 치면 터미널이 잠깐 멈추고 Connect to GitHub 창이 떠요. 2번, Sign in with your browser를 눌러요. 3번, 브라우저에서 GitHub에 로그인하고, 접근을 허용할지 물으면 허용해요. 브라우저 화면이 끝났다고 알려 주면 터미널로 돌아와요. push가 이어져 있어요. 창이 뜨지 않고 바로 올라가면 이 컴퓨터에 이미 로그인 정보가 있는 거예요. 창과 브라우저는 단추만 남기고 단순하게 그린 그림이에요. 계정이 필요해서 실제 로그인은 이 자료를 만들 때 해 보지 않았어요. 순서는 터미널과 Git 2강과 같아요.")

o = [sec("pushed")] + head(EB4, "push가 되면 GitHub에 main이 생겨요", OR)
o.append(term([("$", DP, "git push origin main"), ("o", "To https://github.com/kim/first-push.git"), ("o", " * [new branch]      main -&gt; main".replace("&gt;", ">"))], L, 214, 1180, size=36, tid="t-push", title="터미널"))
PY = lambda i: ty(214, i, 36)
o.append(underline(1, int(tx(L, 21, 36)), int(tx(L, 33, 36)), PY(2) + lh(36) - 6, T_OK))
o.append(lead(1330, PY(2) + 27, int(tx(L, 34, 36)) + 12, PY(2) + 27, GR, order=1))
o.append(lab(1346, PY(2) - 18, "내 main이<br>GitHub의 main으로", GR, 34, order=1))
o.append(term([("$", SETUP, "bash check.sh"), ("d", "...")] + chk("push-ready", 4, 7), L, 540, 1180, size=34, tid="t-pr", title="터미널", attrs=bi("rise", 2)))
o.append(lab(1346, 660, "둘째 묶음도<br>모두 있음", OR, 40, order=2, at=DELAY(250)))
o.append(lab(L, 930, "GitHub 페이지를 새로 고치면 hello.md가 보여요. 다음 push부터는 로그인 창이 뜨지 않아요.", INK, 34, order=3))
W("pushed", o, "push가 되면 어느 주소로, 어느 브랜치가 올라갔는지 마지막 두 줄에 나와요. 그 앞에 지나가는 Enumerating objects 같은 줄은 진행 상황이라 화면에서는 뺐어요. To 줄은 보낸 저장소 주소예요. main -> main은 내 컴퓨터의 main이 GitHub의 main으로 올라갔다는 뜻이에요. new branch는 GitHub에 처음 생긴 브랜치라서 붙은 말이고, 다음 push부터는 나오지 않아요. 로그인은 GCM이 기억해 둬서 두 번째 push부터는 창이 뜨지 않아요. 점검을 다시 돌리면 둘째 묶음도 있음이에요. 둘째 묶음 위쪽은 …로 줄였어요. GitHub 자리는 이 컴퓨터의 빈 저장소로 대신하고 주소만 맞췄어요. GCM 줄은 설치하지 않으려고 버전만 답하는 가짜 명령으로 돌렸어요. 나머지는 실제 출력이에요.")

# ---------- part 5: ~/.zshrc, Node, JDK ----------
EB5 = "5. ~/.zshrc, Node, JDK"
o = [sec("zshrc")] + head(EB5, "~/.zshrc는 터미널을 열 때마다 읽는 파일이에요", TEAL)
o.append(p(f"position:absolute;left:{L}px;top:400px;width:330px;height:150px;border-radius:20px;background:{TEAL};color:#FFFFFF;font-size:38px;font-weight:700;line-height:1.35;display:flex;align-items:center;justify-content:center;text-align:center", "새 터미널을<br>열어요"))
o.append(path_svg("M440,475 L566,475", TEAL, order=1))
o.append(filebox("~/.zshrc", ["echo 안녕하세요"], 590, 330, 560, size=40, fid="f-rc", h=290, attrs=bi("rise", 1)))
o.append(lab(590, 640, "위에서부터 한 줄씩 실행해요", TEAL, 32, order=1, at=DELAY(250)))
o.append(path_svg("M1164,475 L1290,475", TEAL, order=2))
o.append(term([("o", out("zshrc-new")[0]), ("$", "~", "")], 1314, 330, 510, size=40, tid="t-rc", h=290, attrs=bi("rise", 2), title="터미널"))
o.append(lab(1314, 640, "그다음에 $가 나와요", TEAL, 32, order=2, at=DELAY(250)))
o.append(lab(L, 226, f"Mac 터미널의 셸은 zsh예요. {m('rc', TEAL, 34)}로 끝나는 파일은 켤 때 읽는 설정이에요.", INK, 34))
o.append(lab(L, 760, "이름이 점으로 시작해서 ls에는 안 나오고 ls -a에 나와요. 새 Mac에는 아직 없어요.", INK, 34, order=3))
o.append(lab(L, 824, "Windows의 nvm은 이 파일을 쓰지 않아요. 이 장과 다음 장은 읽기만 해요.", SUB, 32, order=3))
o.append(why("매번 치기 귀찮은 준비 명령을 한 번 적어 두면, 터미널을 열 때마다 대신 쳐 줘요.", TEAL))
o.append(progress(5))
W("zshrc", o, "~/.zshrc는 Mac 터미널을 새로 열 때마다 zsh가 읽는 글자 파일이에요. 파일에 적힌 명령을 위에서부터 실행한 다음에 프롬프트가 나와요. 여기서는 확인하려고 echo 안녕하세요 한 줄만 적었어요. 새로 연 터미널에 안녕하세요가 먼저 찍히고 $가 나와요. nvm 같은 프로그램은 자기를 불러오는 줄을 이 파일에 적어 둬요. 홈 폴더에 있고 이름이 점으로 시작해서 ls에는 안 보여요. 새 Mac에는 이 파일이 없어요. 없으면 만들면 돼요. Windows에서는 nvm-windows가 이 파일을 쓰지 않으니 읽기만 하고 넘어가요. " + REAL, ("later", "~/.zshrc, Node, JDK"))

o = [sec("oldnew")] + head(EB5, "줄을 더해도 열려 있던 터미널은 몰라요", TEAL)
OS = 30
ll = ses("zshrc-old")
rl = [("g", out("zshrc-new")[0]), ("$", "~", "")]
oh = theight(5, OS)
o.append(lab(L, 216, "줄을 더한 터미널", SUB, 34))
o.append(term(ll, L, 272, 980, size=OS, tid="t-old", h=oh))
o.append(lab(1130, 216, "그 뒤에 새로 연 터미널", TEAL, 34, order=2))
o.append(term(rl, 1130, 272, 694, size=OS, tid="t-new", attrs=bi("rise", 2), h=oh))
o.append(lspot(1, L, 272, 980, oh, ty(272, 3, OS), lh(OS), bg=T_BG, bar=T_CMD))
o.append(lspot_off(2))
o.append(lab(L, 272 + oh + 30, "cat은 파일에 적힌 글자를 보여 줄 뿐이에요.<br>인사말은 찍히지 않았어요.", INK, 34, order=1, w=980))
o.append(lab(1130, 272 + oh + 30, "켤 때 파일을 읽어서<br>인사말이 먼저 나왔어요.", TEAL, 34, order=2, w=694))
o.append(hair(L, 790, 1728))
o.append(lab(L, 816, "그래서 설치한 뒤에는 터미널을 닫고 새로 열어요.", INK, 44, order=3))
o.append(lab(L, 890, "command not found: nvm의 두 번째 까닭이 이거예요. 재설치하기 전에 새 터미널부터 열어 봐요.", SUB, 32, order=3))
W("oldnew", o, "설정 파일은 터미널을 켤 때 한 번 읽어요. 그래서 열려 있던 터미널은 새로 더한 줄을 몰라요. 왼쪽에서 echo와 꺾쇠 두 개로 ~/.zshrc 맨 끝에 한 줄을 더했어요. 꺾쇠 하나로 치면 원래 있던 줄이 모두 지워지니 꼭 두 개를 쳐요. cat으로 보면 줄은 들어갔는데 인사말은 찍히지 않았어요. 오른쪽은 그 뒤에 새로 연 터미널이에요. 첫 줄에 안녕하세요가 나왔어요. 설치 프로그램이 ~/.zshrc를 고쳤을 때도 같아요. 설치가 끝나면 터미널을 닫고 새로 열어요. " + REAL)

o = [sec("nvm-read")] + head(EB5, "nvm 설치 스크립트도 받아서 먼저 봐요", TEAL)
NS = 25
nl = [("$", SETUP, "curl -o nvm-install.sh " + NVM_URL), ("$", SETUP, "grep -c sudo nvm-install.sh"), ("o", "0"),
      ("$", SETUP, 'grep -n "Appending nvm" nvm-install.sh'), ("o", out("nvm-read")[5].strip())]
o.append(term(nl, L, 214, 1728, size=NS, tid="t-nread", title="터미널"))
NT = lambda i: ty(214, i, NS)
o.append(run(1, L + 20, NT(0), 1688, lh(NS)))
o.append(run(2, L + 20, NT(1), 1688, 2 * lh(NS)))
o.append(run(3, L + 20, NT(3), 1688, 2 * lh(NS)))
o.append(run_off(4))
data = [[f'<b style="color:{TEAL}">받기</b>', f"{m('-o 이름', INK, 32)}은 그 이름의 파일로 저장해요. 620줄짜리 글자 파일이에요"],
        [f'<b style="color:{TEAL}">권한</b>', "sudo가 한 줄도 없어요. 내 홈 폴더 안에만 설치해요"],
        [f'<b style="color:{TEAL}">고치는 파일</b>', "설정 파일에 nvm을 부르는 줄을 더해요(Appending)"]]
o += rows(L, 570, 1728, data, [(0, 300, "font-size:38px"), (310, 1418, f"font-size:36px;color:{INK}")], 100, order_of=lambda i: i + 1, kind="rise")
o.append(lab(L, 890, f"주소가 nvm 공식 문서에 적힌 것과 같은지도 봐요. {m('nvm-sh/nvm', TEAL, 32)}가 주인 이름이에요.", SUB, 32, order=3))
W("nvm-read", o, "check.sh에서 한 대로 nvm 설치 스크립트도 받아서 먼저 봐요. curl의 소문자 -o는 내가 정한 이름으로 저장하는 옵션이에요. 620줄을 다 읽지 않아도 세 가지는 바로 확인할 수 있어요. sudo가 한 줄도 없으니 관리자 권한을 쓰지 않아요. grep -n은 낱말이 든 줄을 줄 번호와 함께 보여 줘요. 566번째 줄에 설정 파일(NVM_PROFILE)에 nvm 줄을 더한다는 안내가 있어요. 그 파일이 앞 장에서 본 ~/.zshrc예요. 주소의 nvm-sh/nvm은 nvm을 만드는 사람들의 GitHub 저장소예요. 2026-12-23에 v0.42.0 파일을 받아서 확인했어요. " + REAL)

o = [sec("pipe")] + head(EB5, "curl ... | bash는 받기와 실행을 한 줄로 이어요", TEAL)
PS_ = 27
pl = [("$", "~", "touch ~/.zshrc"), ("$", "~", f'<span id="pp1">curl -o- {NVM_URL}</span> <span id="pp2" style="color:#FFFFFF">| bash</span>', "raw")]
o.append(term(pl, L, 214, 1728, size=PS_, tid="t-pipe", title="터미널"))
PT = lambda i: ty(214, i, PS_)
c1, c2 = 4, 4 + len("curl -o- " + NVM_URL)
o.append(underline(1, int(tx(L, 4, PS_)), int(tx(L, 18, PS_)), PT(0) + lh(PS_) - 4, OR))
o.append(underline(2, int(tx(L, c1, PS_)), int(tx(L, c2, PS_)), PT(1) + lh(PS_) - 2, T_PROMPT))
o.append(underline(3, int(tx(L, c2 + 1, PS_)), int(tx(L, c2 + 7, PS_)), PT(1) + lh(PS_) - 2, T_OK))
tri = [(OR, "touch ~/.zshrc", "설정 파일을 준비해요", "없으면 빈 파일을 만들고,<br>있으면 내용을 그대로 둬요", 1), (BL, "curl -o- 주소", "받아요", "파일로 저장하지 않고<br>화면 쪽으로 흘려보내요", 2), (GR, "| bash", "그대로 실행해요", "앞 명령이 내보낸 글자를<br>bash가 받아서 실행해요", 3)]
for i, (c, k, t, d, od) in enumerate(tri):
    x = L + i * 592
    o.append(lab(x, 470, e(k), c, 38, order=od, mono=True))
    o.append(lab(x, 540, t, INK, 40, order=od))
    o.append(lab(x, 606, d, SUB, 32, order=od, weight=400, w=560))
o.append(hair(L, 740, 1728))
o.append(lab(L, 768, "앞 장에서 받은 파일과 같은 파일이에요. 이 줄에는 읽을 틈이 없어요.", INK, 38, order=4))
o.append(lab(L, 832, "먼저 읽어 봤으니 이제 공식 문서의 두 줄을 그대로 쳐요.", SUB, 34, order=4))
o.append(why("문서마다 이 모양의 설치 줄이 나와요. 끝의 bash를 보면 바로 실행된다는 걸 알 수 있어요.", TEAL))
W("pipe", o, "curl 주소 뒤에 | bash가 붙으면 받은 스크립트를 저장하지 않고 바로 실행해요. 첫 줄 touch는 빈 파일을 만드는 명령이에요. ~/.zshrc가 이미 있으면 내용은 바뀌지 않아요. 둘째 줄의 -o-는 파일 대신 화면 쪽으로 내보내라는 옵션이고, 세로 막대 |는 앞 명령이 내보낸 글자를 뒤 명령에 넘겨요. 그래서 화면에 나오는 대신 bash가 받아서 실행해요. nvm 공식 문서에 있는 줄이고 React 1강과 같은 줄이에요. 앞 장에서 같은 파일을 받아 읽어 봤으니 그대로 쳐요. 처음 보는 사이트의 줄이라면 먼저 -o로 받아서 읽어요. 설치가 끝나면 터미널을 새로 열고 nvm -v를 쳐요. 설치는 이 컴퓨터에서 다시 하지 않았어요. React 1강을 만들 때 빈 홈 폴더에서 돌려 0.42.0이 나오는 것을 확인했어요.")

o = [sec("touch")] + head(EB5, "touch를 빼먹으면 nvm이 줄을 적을 곳이 없어요", TEAL)
TS = 26
tl1 = [("o", "=> Profile not found. Tried ~/.bashrc, ..."), ("d", ""), ("$", SETUP, "bash check.sh"), ("d", "...")] + chk("nvm-noline", 12, 13)
tl2 = [("$", "~", "tail -3 ~/.zshrc"), ("y", 'export NVM_DIR="$HOME/.nvm"'), ("o", '[ -s "$NVM_DIR/nvm.sh" ] && \\. ...'), ("o", '[ -s "$NVM_DIR/bash_completion" ] ...'), ("$", SETUP, "bash check.sh"), ("d", "...")] + chk("ready", 12, 13)
th_ = theight(7, TS)
o.append(lab(L, 216, "설치 명령만 쳤을 때", RED, 34))
o.append(term(tl1, L, 272, 980, size=TS, tid="t-notouch", h=th_))
o.append(lab(1104, 216, "touch부터 쳤을 때", GR, 34, order=2))
o.append(term(tl2, 1104, 272, 720, size=TS, tid="t-touch", attrs=bi("rise", 2), h=th_))
o.append(ring(1, int(tx(L, 3, TS)) + 16, ty(272, 0, TS) + 6, int(18 * TS * CW) - 34, lh(TS) - 12, T_ERR))
o.append(pulse(3, "t-touch"))
o.append(lab(L, 272 + th_ + 32, "nvm 폴더는 생겼는데 부르는 줄이 없어요.<br>새 터미널을 열어도 nvm을 못 찾아요.", INK, 34, order=1, w=980))
o.append(lab(1104, 272 + th_ + 32, "~/.zshrc 맨 아래에 세 줄이 들어가요.<br>새 터미널이 이 줄로 nvm을 불러요.", INK, 34, order=2, w=720))
o.append(hair(L, 790, 1728))
o.append(lab(L, 818, f"이미 이렇게 됐으면 {m('touch ~/.zshrc', TEAL, 36)}를 치고 설치 명령을 한 번 더 쳐요.", INK, 40, order=3))
o.append(lab(L, 890, "폴더가 남아 있어도 괜찮아요. 끝나면 터미널을 새로 열어요.", SUB, 32, order=3))
W("touch", o, "새 Mac에는 ~/.zshrc가 없어서, touch 없이 설치하면 nvm이 자기 줄을 적지 못해요. 이때 설치 화면에 Profile not found가 나와요. 뒤에 찾아본 파일 이름이 길게 이어지는데 …로 줄였어요. 폴더는 생겼으니 설치된 것 같지만, 새 터미널을 열어도 command not found예요. 점검 스크립트는 폴더와 줄을 따로 봐서 이 경우를 알려 줘요. touch를 치고 같은 설치 명령을 다시 치면 세 줄이 들어가요. 왼쪽 Profile not found 문장과 오른쪽 세 줄은 설치 스크립트에 있는 글자이고, 긴 줄은 …로 줄였어요. 점검 줄은 tools/demo.py에서 같은 상태의 홈 폴더를 만들어 실제로 돌린 결과예요.")

o = [sec("node")] + head(EB5, "nvm으로 Node 26을 받아요", TEAL)
o.append(lab(L, 216, "Mac", TEAL, 38))
o.append(term([("$", "~", "nvm install 26"), ("$", "~", "node -v"), ("o", next(t for t in out("ready") if "Node" in t).split()[-1])], L, 276, 820, size=36, tid="t-nm", title="새로 연 터미널"))
o.append(lab(1004, 216, "Windows", TEAL, 38, order=1))
o.append(term([("$", "~", "winget uninstall OpenJS.NodeJS.LTS"), ("$", "~", "winget install nvm-windows")], 1004, 276, 820, size=32, tid="t-nw", title="Git Bash", attrs=bi("rise", 1)))
o.append(term([("$", "~", "nvm env"), ("$", "~", "nvm install 26"), ("$", "~", "nvm use 26"), ("$", "~", "node -v")], 1004, 500, 820, size=32, tid="t-nw2", title="새로 연 Git Bash", attrs=bi("rise", 2)))
o.append(lab(L, 566, "v26으로 시작하면 돼요.<br>뒤의 숫자는 받은 날에 따라 달라요.", INK, 34, w=820))
o.append(lab(1004, 800, "nvm env의 Version 줄이 2로 시작하면 돼요.<br>첫 줄은 자바스크립트 1강에서 깐 Node를 지워요.", INK, 30, order=2, w=820))
o.append(lab(L, 700, "자바스크립트 1강만 들을 때는 그 강의의<br>한 줄 설치로도 충분해요.", SUB, 32, w=820))
o.append(why("프로젝트마다 필요한 Node 버전이 달라요. nvm은 여러 버전을 두고 바꿔 써요.", TEAL))
W("node", o, "nvm을 깔고 새 터미널을 열었으면 nvm install 26으로 Node를 받아요. 26은 이 과정의 기준 버전이에요. node -v가 v26으로 시작하면 끝이에요. Windows는 이름이 같은 다른 프로그램 nvm-windows를 써요. 자바스크립트 1강에서 깐 Node.js가 남아 있으면 먼저 지워요. 깔지 않았다면 첫 줄은 건너뛰어요. 그다음 Git Bash를 새로 열고 nvm env를 쳐서 Version 줄이 2로 시작하는지 봐요. Git Bash를 관리자 권한으로 열지 않아도 돼요. 버전을 바꾸는 연습은 React 1강에서 Node 18을 하나 더 받아서 해요. Mac에서 26을 먼저 받아 두었으면 그 강의에서 default가 18이 아니라 26으로 나와요. 2026-12-23에 nodejs.org의 26번대 최신은 v26.15.1이고, 장기 지원(LTS) 버전이에요. Mac의 node -v는 실제 출력이에요. Windows 명령은 공식 문서와 React 1강을 따라 적었고 실행해 보지 않았어요.")

o = [sec("jdk")] + head(EB5, "JDK는 번호 25를 붙여서 깔아요", TEAL)
hl_ = lambda t: f'<span{MARK(1)} style="color:{T_BG};background:{T_CMD};border-radius:6px;padding:0 6px">{t}</span>'
o.append(lab(L, 216, "Mac", TEAL, 38))
o.append(term([("$", "~", "brew install --cask temurin@" + hl_("25"), "raw")], L, 274, 1728, size=36, tid="t-jm"))
o.append(lab(L, 436, "Windows", TEAL, 38))
o.append(term([("$", "~", "winget install --id EclipseAdoptium.Temurin." + hl_("25") + ".JDK -e", "raw")], L, 494, 1728, size=36, tid="t-jw"))
o.append(lab(L, 668, "번호를 빼면 그날의 가장 새 버전이 깔려요. 수업은 25로 맞춰요.", INK, 36, order=1))
o.append(term([("$", "~", "java -version"), ("r", 'openjdk version "' + f'<span style="color:{T_OK};font-weight:700">25</span>.0.5.1"')], L, 748, 900, size=36, tid="t-jv", attrs=bi("rise", 2), title="새로 연 터미널"))
o.append(lab(1040, 806, "첫 숫자가 25 이상이면 돼요.<br>도중에 컴퓨터 암호를 물을 수 있어요.", INK, 34, order=2, w=784))
W("jdk", o, "JDK는 Java로 만든 프로그램을 돌리는 도구예요. Firebase의 에뮬레이터가 Java로 돌아서 Firebase 1강 전에 깔아요. Firebase를 배우지 않으면 깔지 않아도 돼요. 이름에 25를 붙이는 까닭이 있어요. Homebrew에서 번호 없는 temurin은 2026-12-23에 27이에요. 수업은 오래 고쳐 주는 25로 맞춰요. Firebase 공식 문서에는 JDK 25 이상이 필요하다고 적혀 있어요. Mac 명령은 Homebrew가 있어야 해요. brew --version에 버전이 나오지 않으면 brew.sh의 설치 명령부터 쳐요. 도중에 컴퓨터 암호를 물을 수 있어요. 이 컴퓨터에는 설치하지 않았어요. 명령은 Firebase 1강과 같고, winget 이름은 winget 공식 저장소에서 확인했어요. java -version 줄은 Firebase 1강의 예시예요.")

o = [sec("low")] + head(EB5, "예전 Java가 있으면 낮음이라고 나와요", TEAL)
o.append(term([("$", SETUP, "bash check.sh"), ("d", "...")] + chk("missing", 13, 14), L, 214, 1300, size=36, tid="t-low", title="터미널"))
o.append(zoom(1, L + 20, ty(214, 2, 36), 1240, lh(36), pad=120, max_scale=1.5))
o.append(zoom_off(2))
vx = [(L, "1.8.0_511", "Java 8", RED, "예전 번호는 1.을 앞에 붙였어요"), (L + 900, "25.0.5.1", "Java 25", GR, "요즘 번호는 첫 숫자가 버전이에요")]
for x, v, n, c, d in vx:
    a = v.split(".")
    big = (f'<span style="color:#B4B0A6">1.</span><span style="color:{c}">8</span><span style="color:#B4B0A6">.0_511</span>' if v.startswith("1.") else f'<span style="color:{c}">25</span><span style="color:#B4B0A6">.0.5.1</span>')
    o.append(p(f"position:absolute;left:{x}px;top:500px;font-family:{MONO};font-size:92px;font-weight:700;white-space:nowrap", big, bi("rise", 2)))
    o.append(lab(x, 640, n, c, 48, order=2))
    o.append(lab(x, 716, d, SUB, 32, order=2))
o.append(lab(L, 830, "다른 프로그램이 쓰는 Java일 수 있어요. 지우지 말고 25를 하나 더 깔아요.", INK, 36, order=3))
o.append(lab(L, 896, f"그냥 두면 Firebase 1강에서 {m('no longer supports Java version before 25', RED, 28)}가 나와요.", SUB, 32, order=3))
W("low", o, "java -version이 1.8로 시작하면 25보다 훨씬 예전 버전인 Java 8이에요. 예전에는 버전 앞에 1.을 붙여서 1.8이 8번이에요. 지금은 첫 숫자가 바로 버전이에요. 이 화면은 이 컴퓨터에 남아 있던 Java 8로 돌린 실제 결과예요. 다른 프로그램이 깔아 둔 Java일 수 있으니 지우지 않고 25를 하나 더 깔아요. 깐 뒤에는 새 터미널에서 java -version을 다시 쳐요. 낮은 채로 두면 에뮬레이터를 켤 때 firebase-tools no longer supports Java version before 25가 나와요. 이 문장은 Firebase 1강의 문제 해결 표에서 옮겼어요. " + REAL)

o = [sec("ready")] + head(EB5, "필요한 강의까지 오면 이렇게 채워져 있어요", TEAL)
rdl = [("$", SETUP, "bash check.sh")] + chk("ready")
o.append(term(rdl, L, 200, 1130, size=FS, tid="t-ready", title="터미널"))
o.append(link(1, 1010, ft(1) + 20, 1300, ft(1) + 20, BL))
for i, (row, t, d, c) in enumerate([(1, "첫날", "1강 전", BL), (5, "첫 push 전", "2강 전", OR), (9, "강의마다 하나씩", "9강, 11강, 자바스크립트, React, Firebase", TEAL)]):
    if i:
        o.append(link(i + 1, 1010, ft(row) + 20, 1300, ft(row) + 20, c))
    o.append(lab(1320, ft(row) - 6, t, c, 38, order=i + 1))
    o.append(lab(1320, ft(row) + 48, d, SUB, 28, order=i + 1, w=504))
o.append(lab(1320, ft(15) - 10, "이 화면을 첫날에<br>만들 필요는 없어요.", INK, 34, order=3))
W("ready", o, "과목을 하나씩 지나는 동안 채워서, 나중에 이 화면이 되면 돼요. 첫날에 모두 있음으로 만들려고 애쓰지 않아도 돼요. 새 강의를 시작하기 전에 bash check.sh를 한 번 치고, 그 강의 이름이 적힌 줄이 없음이면 그때 채워요. 이 화면은 새로 설치하지 않으려고 GCM과 JDK 두 줄만 버전을 답하는 가짜 명령으로 돌렸어요. Git, VS Code, uv, gh, Node는 이 컴퓨터에 있는 프로그램이 답한 실제 버전이에요. 버전 숫자는 여러분 화면과 달라요.")

# ---------- summary ----------
EB6 = "정리"
o = [sec("trouble")] + head(EB6, "막히면 보이는 문장을 이 표에서 찾아요", RED)
tr = [("command not found: nvm", "옛 터미널이거나 설정 줄이 없어요", "새 터미널, touch 뒤 재설치"), ("=> Profile not found.", "~/.zshrc가 없었어요", "touch ~/.zshrc 뒤 재설치"),
      ("Username for 'https://github.com':", "로그인 창 준비가 안 됐어요", "Ctrl+C 뒤 GCM 준비"), ("Password authentication is not supported", "GitHub 비밀번호를 넣었어요", "GCM 준비 뒤 다시 push"),
      ("check.sh: No such file or directory", "파일이 다른 폴더에 있어요", "cd ~/setup"), ("설치했는데 그대로 없음", "터미널이 옛 목록을 봐요", "터미널 닫고 새로 열기")]
o += [lab(L, 212, "보이는 것", GRAY, 26), lab(L + 740, 212, "원인", GRAY, 26), lab(L + 1290, 212, "할 일", GRAY, 26)]
cols = [(0, 730, ""), (740, 540, f"font-size:30px;color:{SUB}"), (1290, 438, f"font-size:30px;font-weight:700;color:{INK}")]
data = [[(m(q, RED, 27) if q.isascii() else f'<span style="font-size:32px;font-weight:700;color:{INK}">{e(q)}</span>'), e(a_), e(c_)] for q, a_, c_ in tr]
o += rows(L, 260, 1728, data, cols, 112, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "막혔을 때 화면에 나온 문장을 왼쪽 칸에서 찾아요. 첫 줄은 새 터미널부터 열어 보고, 그래도 안 되면 touch ~/.zshrc 뒤에 설치 명령을 다시 쳐요. 넷째 줄은 앞에 remote: Invalid username or token.이 붙고 뒤에 for Git operations.가 이어져요. 다섯째 줄은 앞에 bash:가 붙어요. 스크립트를 받은 폴더로 옮겨 가서 다시 쳐요. 표에 없는 문장이 나오면 문장 전체를 복사해서 검색하거나 강의의 문제 해결 표를 봐요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("첫날", BL, [("bash check.sh", "빠진 것 보기"), ("git --version", "Git"), ("VS Code", "받아서 옮기거나 실행하기")]),
          ("첫 push 전", OR, [("git config --global", "이름과 메일"), ("GCM", "브라우저 로그인 준비"), ("git push origin main", "창에서 로그인")]),
          ("강의마다", TEAL, [("touch ~/.zshrc", "nvm을 깔기 전"), ("nvm install 26", "React 1강 전"), ("java -version", "Firebase 1강 전, 25 이상")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 40, 230, 2, h=480))
    o.append(lab(x, 230, e(t), c, 40))
    for j, (k, d) in enumerate(rr):
        o.append(lab(x, 330 + j * 128, e(k), INK, 36, mono=True))
        o.append(lab(x, 386 + j * 128, e(d), SUB, 30))
o.append(hair(L, 760, 1728))
o.append(lab(L, 796, "받은 스크립트는 받기, 읽기, 실행하기를 나눠서 해요.", INK, 40))
o.append(lab(L, 868, "설치한 뒤에는 터미널을 새로 열고, 버전이 나오는지 봐요.", INK, 40))
o.append(lab(L, 946, "첫날 묶음이 끝났으면 터미널과 Git 1강으로 가요.", SUB, 32))
W("cheatsheet", o, "첫날 할 일은 왼쪽 묶음 세 줄이에요. 가운데는 첫 push 전, 오른쪽은 그 강의를 시작하기 전에 해요. 어느 것이든 설치한 뒤에는 터미널을 새로 열고 버전이 나오는지 봐요. 점검 스크립트는 몇 번을 돌려도 아무것도 바꾸지 않아요. 첫날 묶음이 끝났으면 터미널과 Git 1강을 시작해요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(BL, "언제 무엇을 준비하나", "command not found의 까닭, 첫날에 필요한 두 가지", "notfound", "when"),
         (GR, "받은 스크립트를 읽고 실행하기", "check.sh를 받고, 읽고, 돌려서 결과 보기", "script", "first"),
         (PUR, "첫날: Git과 VS Code", "Mac과 Windows 설치, 다시 점검하기", "git-mac", "again"),
         (OR, "GitHub 첫 로그인", "가입, 이름과 메일, GCM, 첫 push", "denied", "pushed"),
         (TEAL, "~/.zshrc, Node, JDK", "켤 때 읽는 파일, nvm 설치, JDK 25", "zshrc", "ready")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">준비하는 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts, 1):
    y = 206 + (i - 1) * 140
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 24, str(i), c, 66, weight=900))
    t.append(lab(L + 130, y + 24, h_, INK, 38))
    t.append(lab(L + 130, y + 80, e(s_), SUB, 28))
    t.append(lab(L + 1428, y + 46, f"{page[a]}~{page[b]}쪽", GRAY, 32, w=300, align="right"))
t.append(hair(L, 206 + 5 * 140, 1728))
t.append(lab(L, 926, f"첫날에는 3파트까지만 해도 돼요. {page['trouble']}쪽은 막힐 때 보는 표, {page['cheatsheet']}쪽은 한 장 요약이에요.", INK, 32))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('첫날에는 1파트부터 3파트까지만 해요. 4파트는 터미널과 Git 2강의 첫 push 전에, 5파트는 React나 Firebase를 배울 때 다시 와서 봐요. 번외 자료라서 정해진 진도는 없어요. 이미 깔려 있는 프로그램은 점검 결과에 있음으로 나오니 건너뛰어요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T09:00:00Z"}, "lists": "css", "title": "개발 환경 한 번에 준비하기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
