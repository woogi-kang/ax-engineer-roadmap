"""Generates every slide of the deck "변경 이력 추적하기 (log, blame)" and slides/deck.json.

Story: in the team repo cafe-app (kim, lee, park), the americano price in menu.json reads 4300.
Who changed it, when, and why? The deck narrows the question step by step: the file's history
(git log -- file, -p), the text itself (git log -S), the line (git blame, -L, -w), the commit (git show)
and the pull request (the Merge line, GitHub search, the History and Blame buttons on GitHub).
Every terminal line comes from tools/demo-output.txt, made by tools/demo.sh (real git 2.43.0 in a
temporary folder). GitHub screens are redrawn after the official docs.

Layout rules (Stageshow, see tools/DESIGN.md): one focal object per slide, labels on the picture with
leader lines, satellites that straddle the hero's edge, terminals sized to their lines, the bottom-right
corner left empty for the license line. Highlights come from tools/highlight.py (tools/HIGHLIGHT.md):
slam and shine on the cover, mark, slide-in satellite, line spotlight, run band, pen ring, pen box,
underline, link curves, dim lists, zoom (one slide), cursor, shake (one slide), stagger, keycaps.
No typing effect and no wipe on text.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403  (spot, lspot, run, zoom, MARK, STAGGER, DIM, DELAY, shake ...)
from highlight import _svg  # the pen-curve wrapper link() uses, for a curve that leaves a line to the right
pen_box = box

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180"
KIM, LEE, PARK, GH = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8"
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96          # side gutter
CW = 0.6        # JetBrains Mono advance width per em
P = "~/practice/cafe-app"
WARN = []

# Slide order, fixed up front so slides can point at each other's page numbers.
IDS = ["cover", "why", "map", "file-log", "file-patch", "pickaxe", "blame", "blame-L", "blame-w",
       "show", "to-pr", "pr-check", "gh-file", "typo", "case1", "case2", "summary"]
PG = {sid: i + 1 for i, sid in enumerate(IDS)}


def other_page(deck_dir, sid, fallback):
    """Page number of a slide in another extra deck (read only), for "see page N" notes."""
    try:
        with open(os.path.join(HERE, "..", "..", "extras", deck_dir, "slides", "deck.json")) as f:
            return json.load(f)["order"].index(sid) + 1
    except (OSError, ValueError, KeyError):
        return fallback


PAGER_PG = other_page("terminal-path-help", "pager", 31)


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def tw(s, size, mono=True):
    """Width estimate in px. JetBrains Mono is 0.6em; Hangul falls back to Noto Sans KR at 0.92em."""
    if mono:  # Chromium rounds each advance to whole pixels: 26px mono is 16px a letter, 24px is 14px
        return sum(round(size * 0.92) if (0xAC00 <= ord(c) <= 0xD7A3 or 0x3130 <= ord(c) <= 0x318F) else round(size * CW) for c in s)
    w = 0.0
    for c in s:
        o = ord(c)
        if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F:
            w += 0.92
        elif c == " ":
            w += 0.25
        elif c.isupper() or c.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


# ---------- real output ----------
def load_demo():
    blocks, sec_, cur = {}, None, None
    with open(os.path.join(HERE, "demo-output.txt")) as f:
        for raw in f.read().split("\n"):
            if raw.startswith("# "):
                continue
            if raw.startswith("== "):
                sec_, cur = raw[3:], None
                continue
            if raw.startswith("$ "):
                cur = (sec_, raw[2:])
                blocks[cur] = []
                continue
            if cur:
                blocks[cur].append(raw)
    for k, v in blocks.items():
        while v and not v[-1].strip():
            v.pop()
    return blocks


DEMO = load_demo()


def out(sec_, cmd):
    return list(DEMO[(sec_, cmd)])


# ---------- slide frame ----------
ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    assert sid == IDS[len(ORDER)], (sid, IDS[len(ORDER)])
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade"):
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color):
    if tw(plain(title), 56, False) > 1728:
        WARN.append(f"title may be long: {plain(title)}")
    return [p(f"position:absolute;left:{L}px;top:44px;width:1000px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("파일", BL), ("줄", GR), ("커밋과 PR", PUR), ("함정과 상황", OR)]


def progress(n):
    """Part progress on a part's first slide: the four parts in a row, only the current one in color."""
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:28px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
    if w:
        wd = f"width:{w}px;"
    else:
        wd = "white-space:nowrap;"
        widest = max(tw(plain(s), size, mono) for s in re.split(r"<br\s*/?>", text))
        if x + widest > 1830:
            WARN.append(f"label past the right edge ({x + widest:.0f}px): {plain(text)[:40]}")
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


def caption(text, top, order=None, size=32, color=INK):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:{size}px;font-weight:700;line-height:1.4;color:{color}", text,
             ' id="caption"' + bi("rise", order))


def why(text, order=None):
    """The "왜 이렇게 쓰나요?" line, bottom left, the first time a new option or idea appears."""
    w = 26 * 2 + tw("왜 이렇게 쓰나요?", 24, False) + 18 + tw(text, 24, False)
    if w > 1480:
        WARN.append(f"why box too wide ({w:.0f}px): {text}")
    return (f'<div id="why"{bi("rise", order)} style="position:absolute;left:{L}px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;'
            f'flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF0FB;border:2px solid #B7C8EE">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{BL};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", e(text)) + '</div>')


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    """A thin leader line from a label (x1, y1) to the thing it explains (x2, y2), ending in a dot."""
    sv = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
    d = (f'<svg{bi("fade", order)} {sv}><circle cx="{x2:.0f}" cy="{y2:.0f}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)} {sv}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False):
    k = zlib.crc32(d.encode()) % 99999
    mk = (f'<defs><marker id="ah{k}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{k})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    return (f'<svg{bi("fade" if dashed else "draw", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def who(name):
    return {"kim": KIM, "lee": LEE, "park": PARK}[name]


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP = 44, 24  # title bar height, top/bottom padding


def ty(top, i, size):
    """Top of line i inside a terminal placed at `top`."""
    return top + TP + TB + i * lh(size)


def tx(left, col, size, pad=32):
    return left + pad + col * round(size * CW)


def txs(left, prefix, size, pad=32):
    """x where text starts after `prefix` on a terminal line (counts Hangul as wide)."""
    return left + pad + tw(prefix, size)


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def cmdcol(prompt=P):
    return len(prompt) + 3


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        cmd = l[2] if len(l) > 3 and l[3] == "raw" else e(l[2])
        pr = f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> ' if l[1] is not None else ""
        return p(st + f"color:{T_CMD}", pr + cmd)
    if kind == "r":
        return p(st + f"color:{l[2] if len(l) > 2 else T_OUT}", l[1])
    if kind == "m":
        if len(l) > 2:  # the tint fades in on its step (MARK); the span keeps the line's color before that
            return p(st + f"color:{T_OUT};margin:0 -14px;padding:0 14px", f'<span{l[2]} style="display:block;color:{l[3] if len(l) > 3 else T_CMD};font-weight:700;'
                     f'background:{l[4] if len(l) > 4 else "rgba(242,196,109,.16)"};margin:0 -14px;padding:0 14px">' + e(l[1]) + '</span>')
        return p(st + f"color:{T_CMD};font-weight:700;background:rgba(242,196,109,.14);margin:0 -14px;padding:0 14px", e(l[1]))
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    return p(st + f"color:{col}", e(l[1]) if l[1] else "&#160;")


def tfit(lines, size, room=16):
    """Box width that holds the widest line, with `room` px to spare."""
    return int(max(tw((f"{l[1]} $ " if l[0] == "$" and l[1] else "") + plain(l[2] if l[0] == "$" else l[1]), size) for l in lines)) + 64 + room


def term(lines, left, top, w, size=28, tid="term", attrs="", title=None, h=None, shadow=None, extra=""):
    for l in lines:
        s = (f"{l[1]} $ " if l[0] == "$" and l[1] else "") + plain(l[2] if l[0] == "$" else l[1])
        if tw(s, size) > w - 64 - 4:
            WARN.append(f"terminal {tid}: line wider than the box ({tw(s, size):.0f} > {w - 64}): {s[:50]}")
    if left + w > 1830:
        WARN.append(f"terminal {tid} past the right edge ({left + w})")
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


def dline(s):
    """A diff line in the colors 04 used: + green, - red, file and hunk lines gray."""
    if s.startswith(("+++", "---", "diff --git", "index ", "@@")):
        return ("d", s)
    if s.startswith("+"):
        return ("g", s)
    if s.startswith("-"):
        return ("e", s)
    return ("o", s)


def show_lines(lines):
    """git show / git log -p output: header and message in the output color, the diff in diff colors."""
    res, in_diff = [], False
    for s in lines:
        if s.startswith("diff --git"):
            in_diff = True
        res.append(dline(s) if in_diff else ("y", s) if s.startswith("commit ") else ("o", s))
    return res


# ---------- simplified browser window (GitHub screens are redrawn) ----------
def browser(x, y, w, h, url, inner, bid, attrs="", shadow=SH_HERO):
    if x + w > 1830:
        WARN.append(f"browser {bid} past the right edge ({x + w})")
    return (f'<div id="{bid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;'
            f'overflow:hidden;box-shadow:{shadow}">'
            '<div style="position:absolute;left:0;top:0;width:100%;height:52px;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px;box-sizing:border-box">'
            + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
            + p(f"margin-left:14px;font-family:{SANS};font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", e(url))
            + '</div>' + inner + '</div>')


def gh_btn(x, y, text, bid, w=None, size=24, on=False, extra=""):
    w = w or int(tw(text, size, False) + 44)
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:48px;box-sizing:border-box;border:1px solid #D0D7DE;border-radius:10px;"
             f"background:{'#FFFFFF' if on else '#F6F8FA'};font-size:{size}px;font-weight:700;line-height:46px;text-align:center;color:{INK};white-space:nowrap;{extra}",
             e(text), f' id="{bid}"')


def chip(x, y, text, color, size=26, mono=True, order=None, cid=None, at=""):
    i = f' id="{cid}"' if cid else ""
    fam = MONO if mono else SANS
    return p(f"position:absolute;left:{x}px;top:{y}px;font-family:{fam};font-size:{size}px;font-weight:700;line-height:1.35;color:#FFFFFF;background:{color};"
             f"border-radius:8px;padding:4px 14px;white-space:nowrap", text, i + bi("fade", order) + at)


# =====================================================================
# cover
# =====================================================================
BL_L2 = out("blame", "git blame -L 2,2 menu.json")[0]
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:150px 128px;display:flex;flex-direction:column;justify-content:flex-start;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 19강</p>',
       f'<h1{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.15;color:#F6F5F1">변경 이력 추적하기<br>(log, blame)</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">이 가격은 언제, 누가, 왜 바꿨을까?<br>log, blame, show로 PR까지 따라가요</p>']
cov.append(term([("$", P, "git blame -L 2,2 menu.json"), ("o", BL_L2)], 128, 700, 1300, size=30, tid="cov-term", extra="background:#262D3A"))
cov.append(shine(2, "cov-term"))
W("cover", cov, "팀 레포에서 \"이 줄 누가 언제 왜 바꿨지?\"를 스스로 찾는 챕터예요. 2강(log), 5강(diff), 6강(그래프), 7강(팀 레포)을 마친 뒤에 봐요. "
  "예제는 kim, lee, park 세 사람이 같이 고치는 우리 카페 레포 cafe-app이고, 메뉴 파일 menu.json의 아메리카노 가격을 따라가요. "
  "표지의 터미널은 오늘이 끝날 때쯤 읽을 수 있게 될 한 줄이에요. 2번 줄 4300원을 park이 12월 8일에 dbe17f0e 커밋으로 바꿨다는 뜻이에요. "
  "출력은 tools/demo.sh가 임시 폴더에 세 사람 이름으로 커밋을 실제로 만들고 git 2.43.0으로 실행한 결과예요.", ("intro", "들어가기"))

# =====================================================================
# why: a stuck scene
# =====================================================================
o = [sec("why")] + head("들어가기", "아메리카노가 언제부터 4300원이었죠?", INK)
CAT = out("why", "cat menu.json")
CS = 30
cl = [("$", P, "cat menu.json")] + [("o", s) for s in CAT]
CATW = tfit(cl, CS)
o.append(term(cl, L, 210, CATW, size=CS, tid="t-cat", title="menu.json"))
o.append(ring(1, int(tx(L, 4, CS)) - 8, ty(210, 2, CS) + 4, int(tw('"americano": 4300,', CS)) + 16, lh(CS) - 8, RED, 5))
o.append(lab(L, 210 + theight(len(cl), CS) + 30, "손님: \"어제까지 4500원 아니었어요?\"", RED, 32, order=1))
LOG10 = out("why", "git log --oneline")
LS_ = 26
ll = [("$", P, "git log --oneline")] + [("o", s) for s in LOG10]
LGX = L + CATW + 32
o.append(term(ll, LGX, 210, tfit(ll, LS_), size=LS_, tid="t-log"))
o.append(spot(2, target="t-log", pad=10, r=20, dim=0.45))
o.append(spot_off(3))
o.append(lab(LGX, 210 + theight(len(ll), LS_) + 30, "커밋 10개 · 어느 것이 이 줄을 바꿨는지 안 보여요", SUB, 30, order=3))
o.append(caption("2강에서 배운 git log --oneline은 레포 전체 기록이라, 가격 한 줄을 찾기엔 너무 넓어요.", 900, order=3, size=32))
W("why", o, "레포 전체 기록으로는 가격 한 줄을 바꾼 커밋을 바로 찾기 어려워요. 팀에서 일하면 이런 질문이 자주 와요. "
  "손님이나 팀원이 \"아메리카노가 언제부터 4300원이었어요?\" 하고 물으면, 누가 언제 왜 바꿨는지 기록으로 답해야 해요. "
  "첫 클릭에 menu.json의 4300을, 둘째 클릭에 2강에서 배운 git log --oneline을 비춰요. 커밋이 10개뿐인데도 README 커밋과 merge 커밋이 섞여서 어느 것인지 한눈에 안 보여요. "
  "수강생에게 \"이 목록에서 4300원을 만든 커밋은 어느 것 같아요?\" 하고 먼저 물어보세요. 제목에 4300원이 적힌 커밋을 고르겠지만, 커밋 제목은 사람이 쓴 거라 늘 믿을 수는 없어요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# =====================================================================
# map: the question narrows, the command changes
# =====================================================================
o = [sec("map")] + head("들어가기", "질문이 좁아질수록 쓰는 명령이 달라져요", INK)
NODES = [("파일", "menu.json", BL, "이 파일을 바꾼 커밋은?", "git log -- menu.json", f"{PG['file-log']}–{PG['pickaxe']}쪽"),
         ("줄", '"americano": 4300', GR, "이 줄을 마지막에 바꾼 커밋은?", "git blame menu.json", f"{PG['blame']}–{PG['blame-w']}쪽"),
         ("커밋", "dbe17f0", PUR, "왜 바꿨지?", "git show dbe17f0", f"{PG['show']}쪽"),
         ("PR", "#15", GH, "어디서 이야기했지?", "Merge 줄 · GitHub 검색", f"{PG['to-pr']}–{PG['gh-file']}쪽")]
NX, NW, NY = [L, 540, 984, 1428], 396, 250
for i, (k, v, c, q, cmd, pg) in enumerate(NODES):
    x = NX[i]
    od = i + 1 if i else None
    o.append(f'<div id="nd{i}"{bi("pop", od)} style="position:absolute;left:{x}px;top:{NY}px;width:{NW}px;height:128px;box-sizing:border-box;background:{CARD};border:3px solid {c};'
             f'border-radius:18px;display:flex;flex-direction:column;justify-content:center;padding:0 26px;gap:4px;box-shadow:{SH_HERO}">'
             + p(f"font-size:24px;font-weight:700;color:{c}", e(k))
             + p(f"font-family:{MONO};font-size:{32 if len(v) < 12 else 26}px;font-weight:700;color:{INK};white-space:nowrap", e(v)) + '</div>')
    o.append(lab(x, NY + 160, e(q), INK, 30, order=od, w=NW))
    o.append(lab(x, NY + 214, e(cmd), c, 24, order=od, mono=not cmd.startswith("Merge"), w=NW))
    o.append(lab(x, NY + 256, pg, GRAY, 24, order=od))
    if i:
        o.append(path_svg(f"M{NX[i - 1] + NW + 6},{NY + 64} L{x - 12},{NY + 64}", c, order=i, width=5))
o.append(hair(L, 610, 1728))
o.append(lab(L, 640, "이미 배운 것", GRAY, 26))
o.append(p(f"position:absolute;left:{L}px;top:690px;display:flex;gap:18px;align-items:center;font-size:26px;color:{SUB}",
           code("git log --oneline", INK, 28) + "2강 · 레포 전체 기록&#160;&#160;" + code("git show 해시", INK, 28) + "5강 · 커밋 하나&#160;&#160;" + code("git diff", INK, 28) + "5강 · 바뀐 줄"))
o.append(lab(L, 780, "오늘 더하는 것", GR, 26, order=4))
o.append(p(f"position:absolute;left:{L}px;top:830px;display:flex;gap:18px;align-items:center", "".join(code(t, GR, 28) for t in ("-- 파일", "-p", "-S \"글자\"", "blame", "-L", "-w")), STAGGER(4, 120)))
W("map", o, "질문을 파일, 줄, 커밋, PR 순서로 좁혀 가면 명령도 하나씩 바뀌어요. 오늘 자료는 이 네 칸을 왼쪽부터 차례로 걸어가요. "
  "파일 단위로는 git log에 파일 이름을 붙이고, 줄 단위로는 git blame을 써요. 커밋을 찾으면 5강에서 배운 git show로 메시지 본문을 읽어 이유를 찾고, 마지막으로 그 커밋이 들어온 PR을 찾아 리뷰 대화까지 봐요. "
  "아래 줄은 2강과 5강에서 이미 배운 명령과 오늘 새로 더하는 옵션이에요. 새로 배우는 것은 옵션 몇 개뿐이라는 점을 짚어 주세요. "
  "6강의 Git Graph에서 커밋을 눌러 본 것도 같은 기록을 보는 다른 창이에요. 그림은 설명을 위해 그렸어요.")

# =====================================================================
# part 1: the file's history
# =====================================================================
EB1 = "1. 파일의 기록"
o = [sec("file-log")] + head(EB1, "파일 이름을 붙이면 그 파일을 바꾼 커밋만 나와요", BL)
FL = out("file log", "git log --oneline -- menu.json")
FLS, FSS = 24, 26
hero = [("$", P, "git log --oneline")]
for s in LOG10:
    hero.append(("m", s, MARK(1)) if s in FL else ("o", s))
HW = tfit(hero, FLS, 8)
o.append(term(hero, L, 200, HW, size=FLS, tid="t-all"))
sat = [("$", P, "git log --oneline -- menu.json")] + [("o", s) for s in FL]
SAT_X, SAT_Y = L + HW - 12, 430   # overlaps the hero by 12px, right of its yellow bands
FLS = FSS
o.append(term(sat, SAT_X, SAT_Y, tfit(sat, FSS, 8), size=FSS, tid="t-file", attrs=SLIDE(2, 300, 0), shadow=SH_SAT))
o.append(lab(L + HW + 44, 220, "노란 줄 · menu.json을 바꾼 커밋", OR, 28, order=1))
o.append(lab(L + HW + 44, 264, "Merge 줄과 README 커밋은 빠져요", SUB, 26, order=1, at=DELAY(200)))
c0 = cmdcol() + len("git log --oneline ")
uy = ty(SAT_Y, 0, FLS) + lh(FLS) - 4
o.append(underline(3, int(tx(SAT_X, c0, FLS)), int(tx(SAT_X, c0 + 12, FLS)), uy, BL))
o.append(lab(int(tx(SAT_X, c0, FLS)) - 40, SAT_Y - 52, "-- 뒤는 파일 이름", BL, 30, order=3))
o.append(caption("파일 이름만 붙였는데 10개가 5개로 줄었어요.", SAT_Y + theight(len(sat), FSS) + 40, order=2, size=30, color=INK))
o.append(why("-- 뒤는 파일 이름이라고 못 박아요. 이름이 틀려도 커밋으로 착각하지 않아요.", order=3))
o.append(progress(1))
W("file-log", o, "git log 뒤에 -- 와 파일 이름을 붙이면 그 파일을 바꾼 커밋만 나와요. 왼쪽은 2강에서 본 레포 전체 기록이고, 첫 클릭에 menu.json을 바꾼 다섯 줄이 노랗게 칠해져요. "
  "둘째 클릭에 같은 명령에 -- menu.json만 붙인 결과가 들어와요. 바꾼 것은 파일 이름 하나뿐이고, 노란 다섯 줄만 그대로 남았어요. "
  "README만 고친 커밋은 menu.json을 안 건드려서 빠져요. merge 커밋은 두 갈래를 합치기만 하고 menu.json 내용을 새로 만들지 않아서 기본으로 빠져요. "
  "빼기 두 개(--)는 \"여기부터는 파일 이름\"이라는 표시예요. 빼도 대개 동작하지만, 파일 이름이 틀렸을 때 차이가 나요. " + str(PG["typo"]) + "쪽에서 봐요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("file", "파일의 기록"))

# ---------- -p ----------
o = [sec("file-patch")] + head(EB1, "-p를 붙이면 바뀐 줄까지 같이 나와요", BL)
PATCH = out("file log", "git log -p -- menu.json")
# first entry only: header, message, the hunk; the file lines between are cut and the pager line added
first = PATCH[:PATCH.index("@@ -1,5 +1,5 @@") + 4]
cut = [s for s in first if not s.startswith(("diff --git", "index ", "---", "+++"))]
PS_ = 26
pl = [("$", P, "git log -p -- menu.json")] + show_lines(cut) + [("d", "…"), ("r", f'<span style="background:{T_OUT};color:{T_BG};padding:0 6px">:</span>')]
PX, PY, PW = L, 196, 1100
PH = theight(len(pl), PS_)
o.append(term(pl, PX, PY, PW, size=PS_, tid="t-patch"))
rows_ = {s: i + 1 for i, s in enumerate(cut)}
r_auth = rows_["Author: park <park@example.com>"]
r_body = next(i + 1 for i, s in enumerate(cut) if "12월 31일" in s)
r_minus = next(i + 1 for i, s in enumerate(cut) if s.startswith("-    "))
r_pager = len(pl) - 1
LX = 1250
steps = [(r_auth, 2, "누가 · 언제", BL), (r_body, 1, "왜 · 메시지 본문", OR), (r_minus, 2, "무엇을 · 5강에서 본 - +", GR)]
for i, (r0, n, t, c) in enumerate(steps):
    o.append(lspot(i + 1, PX, PY, PW, PH, ty(PY, r0, PS_), lh(PS_) * n, bg=T_BG, bar=c))
    yc = ty(PY, r0, PS_) + lh(PS_) * n // 2
    o.append(lead(LX - 14, yc, PX + PW - 30, yc, c, order=i + 1))
    o.append(lab(LX, yc - 21, e(t), c, 30, order=i + 1, at=DIM("pt")))
o.append(lspot_off(4))
yq = ty(PY, r_pager, PS_)
o.append(ring(4, PX + 20, yq, 50, lh(PS_), RED, 5))
o.append(keys(4, LX, yq - 18, "q"))
o.append(lab(LX + 90, yq - 8, "나가기 · Space는 다음 쪽", RED, 28, order=4, at=DELAY(200)))
o.append(lab(LX, yq + 56, f"맨 아래 : 은 아래가 더 있다는 뜻이에요.<br>터미널 환경 번외 {PAGER_PG}쪽, 5강과 같은 화면이에요.", SUB, 24, order=4, w=560, at=DELAY(300)))
o.append(why("커밋마다 git show를 따로 치지 않고, 바뀐 줄을 한 번에 훑어요.", order=4))
W("file-patch", o, "-p(patch)를 붙이면 커밋마다 누가, 언제, 왜, 무엇을 바꿨는지 한 화면에 이어서 나와요. 커밋 목록을 보고 git show를 하나씩 치던 일을 한 번에 해요. "
  "첫 클릭은 Author와 Date, 둘째 클릭은 메시지 본문, 셋째 클릭은 5강에서 배운 diff예요. 빼기 줄이 지운 4500, 더하기 줄이 넣은 4300이에요. "
  "출력이 길어서 수강생 화면에서는 pager가 열리고 맨 아래에 콜론(:)만 보여요. 멈춘 게 아니에요. Space로 다음 쪽, q로 나와요. "
  "5강의 pager 장, 그리고 터미널 환경에 적응하기 번외 " + str(PAGER_PG) + "쪽(설명서 화면이 열리면 q로 나와요)과 같은 화면이에요. "
  "출력은 tools/demo.sh에서 GIT_PAGER=cat으로 실제로 실행한 결과이고, 첫 커밋만 남기고 diff 머리 줄(diff --git, index, ---, +++)과 뒤쪽 커밋은 줄였어요. 맨 아래 콜론은 pager 화면을 그린 거예요.")

# ---------- -S ----------
o = [sec("pickaxe")] + head(EB1, "-S는 그 글자가 생기거나 사라진 커밋을 찾아요", BL)
PK = out("pickaxe", 'git log -S "4500" --oneline')
KS = 34
kl = [("$", P, 'git log -S "4500" --oneline')] + [("o", s) for s in PK]
KY = 200
o.append(term(kl, L, KY, 1080, size=KS, tid="t-pick"))
c0 = cmdcol() + len("git log ")
o.append(underline(1, int(tx(L, c0, KS)), int(tx(L, c0 + 9, KS)), ty(KY, 0, KS) + lh(KS) - 4, BL))
o.append(lab(1240, ty(KY, 0, KS) + 4, "\"4500\" 글자를 찾아요", BL, 30, order=1))
TLY = 640
TL = [("de956f1", "kim", "12-01", "4000", "메뉴판 첫 버전", None),
      ("1f8d735", "lee", "12-03", "4500", "4500원으로", "생김"),
      ("79e8147", "park", "12-05", "4500", "들여쓰기만", None),
      ("dbe17f0", "park", "12-08", "4300", "겨울 할인", "사라짐")]
TX = [L + 40, 540, 984, 1428]
o.append(hair(L, TLY + 46, 1728, "#CFCABF", h=4))
for i, (h_, nm, d, v, t, ev) in enumerate(TL):
    x = TX[i]
    hit = ev is not None
    col = who(nm)
    o.append(f'<div style="position:absolute;left:{x}px;top:{TLY + 34}px;width:28px;height:28px;border-radius:50%;background:{BL if hit else "#CFCABF"};border:4px solid {BG}"></div>')
    o.append(lab(x, TLY - 60, f'"americano": {v}', INK if hit else GRAY, 30, mono=True))
    o.append(lab(x, TLY + 90, h_, col, 28, mono=True))
    o.append(lab(x, TLY + 134, f"{nm} · {d} · {t}", SUB, 24))
    if hit:
        o.append(chip(x, TLY + 184, ev, BL if ev == "생김" else RED, 24, mono=False, order=2 if ev == "생김" else 3))
r_new = 1 + PK.index(next(s for s in PK if s.startswith("1f8d735")))
r_gone = 1 + PK.index(next(s for s in PK if s.startswith("dbe17f0")))
def drop(order, row, x2, y2, color):
    """From the right end of output row `row` out to the right, then down onto the top of a timeline value."""
    x1 = int(txs(L, PK[row - 1], KS)) + 18
    y1 = ty(KY, row, KS) + lh(KS) // 2
    cx = max(x1 + 40, (x1 + x2) // 2)
    return _svg(order, f'<path d="M{x1},{y1} C{cx},{y1} {x2},{y2 - 160} {x2},{y2}"/>', color, 4)


o.append(drop(2, r_new, TX[1] + 262, TLY - 66, BL))   # lands above the 4500
o.append(drop(3, r_gone, TX[3] + 262, TLY - 66, RED))   # lands above the 4300
o.append(lab(TX[2], TLY + 184, "4500이 그대로라 안 나와요", GRAY, 24, order=4))
o.append(why("가격처럼 찾을 글자가 분명하면 커밋을 하나씩 열어 보지 않아도 돼요.", order=4))
W("pickaxe", o, "-S \"4500\"은 4500이라는 글자가 새로 생기거나 사라진 커밋만 골라요. 결과는 두 줄이고, 아래로 갈수록 오래된 커밋이에요. "
  "둘째 클릭은 lee의 1f8d735, 4500이 처음 생긴 커밋이에요. 셋째 클릭은 park의 dbe17f0, 4500이 사라지고 4300이 들어온 커밋이에요. "
  "가운데 79e8147은 들여쓰기만 바꿨어요. 4500이 적힌 줄을 고쳤지만 4500이 나온 횟수는 그대로라서 -S에 안 걸려요. 이 차이를 수강생에게 먼저 물어봐도 좋아요. "
  "따옴표는 띄어쓰기가 든 글자를 찾을 때 꼭 필요하고, 4500처럼 붙은 글자는 없어도 결과가 같아요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요. 아래 시간 줄은 git log -p로 본 값을 그림으로 옮겼어요.")

# =====================================================================
# part 2: the last hand on a line
# =====================================================================
EB2 = "2. 한 줄의 마지막 손"
o = [sec("blame")] + head(EB2, "git blame은 줄마다 마지막으로 바꾼 커밋을 보여 줘요", GR)
BLM = out("blame", "git blame menu.json")
BS, BX, BY, BW = 30, L, 220, 1330
bl = [("$", P, "git blame menu.json")] + [("o", s) for s in BLM]
BH = theight(len(bl), BS)
o.append(term(bl, BX, BY, BW, size=BS, tid="t-blame"))
yb = BY + BH + 18
_am = next(s for s in BLM if "americano" in s)
_q = _am.index('"')
cols = [(0, 8, "해시 8자리", PUR), (10, 34, "누가 · 언제", OR), (41, 42, "줄", BL), (_q, len(_am), "지금 내용", GR)]
for i, (c0_, c1_, t, c) in enumerate(cols):
    x0, x1 = int(tx(BX, c0_, BS)), int(tx(BX, c1_, BS))
    o.append(hair(x0, yb, max(x1 - x0, 18), c, order=i + 1 if i < 3 else 3, h=5))
    o.append(lab(x0, yb + 16, e(t), c, 28, order=i + 1 if i < 3 else 3, at=DIM("bc")))
r_am = 1 + next(i for i, s in enumerate(BLM) if "americano" in s)
o.append(lspot(4, BX, BY, BW, BH, ty(BY, r_am, BS), lh(BS), bg=T_BG, bar=PARK))
o.append(lab(1470, ty(BY, r_am, BS) + 2, "2번 줄 4300은<br>park이 12월 8일에", PARK, 30, order=4, w=350))
o.append(caption("log --oneline은 7자리, blame은 8자리예요. 앞부분이 같으면 같은 커밋이에요.", 740, order=4, size=30, color=SUB))
o.append(why("줄 하나에서 출발해요. 커밋 목록을 위에서부터 뒤지지 않아도 돼요.", order=4))
o.append(progress(2))
W("blame", o, "git blame 파일은 줄마다 그 줄을 마지막으로 바꾼 커밋, 사람, 시각을 붙여 보여 줘요. blame은 \"탓하다\"라는 뜻이지만 사람을 탓하려는 게 아니라 물어볼 사람을 찾는 명령이에요. "
  "왼쪽부터 커밋 해시 앞 8자리, 이름, 날짜와 시각, 줄 번호, 지금 내용이에요. log --oneline은 7자리, 6강의 Git Graph는 8자리였죠. 앞부분이 같으면 같은 커밋이에요. "
  "넷째 클릭에 americano 줄을 비춰요. 4300은 park이 12월 8일에 dbe17f0e로 바꿨어요. "
  "그런데 3번, 4번 줄도 park이에요. 라떼 가격은 kim이 처음 적었는데 왜 park일까요? 다음다음 장의 질문으로 남겨 두세요. "
  "blame도 화면보다 길면 pager가 열려요. q로 나와요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("blame", "한 줄의 마지막 손"))

# ---------- -L ----------
o = [sec("blame-L")] + head(EB2, "-L 2,2로 보고 싶은 줄만 잘라 봐요", GR)
ED_X, ED_Y, ED_W, ED_LH = L, 200, 700, 50
ed = [f'<div id="editor" style="position:absolute;left:{ED_X}px;top:{ED_Y}px;width:{ED_W}px;height:{52 + 5 * ED_LH + 36}px;background:{CARD};border-radius:16px;box-shadow:{SH_HERO};overflow:hidden">',
      p(f"position:absolute;left:0;top:0;width:{ED_W}px;height:52px;background:#ECEAE3;font-size:22px;font-weight:700;line-height:52px;color:{SUB};padding-left:24px;box-sizing:border-box", "menu.json · VS Code")]
for i, s in enumerate(CAT):
    y = 52 + 18 + i * ED_LH
    ed.append(p(f"position:absolute;left:0;top:{y}px;width:60px;text-align:right;font-family:{MONO};font-size:26px;line-height:{ED_LH}px;color:#9AA0AC", str(i + 1)))
    ed.append(p(f"position:absolute;left:90px;top:{y}px;font-family:{MONO};font-size:28px;line-height:{ED_LH}px;color:{INK};white-space:pre", e(s)))
ed.append('</div>')
o.append("".join(ed))
o.append(pen_box(1, ED_X + 70, ED_Y + 70 + ED_LH, ED_W - 90, ED_LH, GR))
o.append(pen_box(2, ED_X + 70, ED_Y + 70 + ED_LH, ED_W - 90, ED_LH * 2, BL))
o.append(lab(ED_X + ED_W + 40, ED_Y + 70, "왼쪽 줄 번호를<br>그대로 적어요", SUB, 28, w=380))
LS2 = 28
B22 = out("blame", "git blame -L 2,2 menu.json")
B23 = out("blame", "git blame -L 2,3 menu.json")
lb = [("$", P, "git blame -L 2,2 menu.json")] + [("o", s) for s in B22] + [("$", P, "git blame -L 2,3 menu.json")] + [("o", s) for s in B23]
LBY = 580
LBW = tfit(lb, LS2)
o.append(term(lb, L, LBY, LBW, size=LS2, tid="t-L"))
o.append(run(1, L + 12, ty(LBY, 0, LS2), LBW - 24, lh(LS2) * 2))
o.append(run(2, L + 12, ty(LBY, 2, LS2), LBW - 24, lh(LS2) * 3))
o.append(run_off(3))
c0 = cmdcol() + len("git blame ")
LLX = L + LBW + 36
o.append(lab(LLX, ty(LBY, 0, LS2) + 2, "-L 2,2 · 2번 줄만", GR, 30, order=1))
o.append(lab(LLX, ty(LBY, 2, LS2) + 2, "-L 2,3 · 2번부터 3번까지", BL, 30, order=2))
o.append(lab(LLX, ty(LBY, 2, LS2) + 52, "시작,끝 · 쉼표 뒤에 띄어쓰기 없이", SUB, 26, order=2, at=DELAY(200)))
o.append(why("긴 파일에서 보고 싶은 줄만 남겨요. 번호는 VS Code 왼쪽 줄 번호예요.", order=3))
W("blame-L", o, "-L 시작,끝을 붙이면 그 줄 범위만 blame해요. 파일이 수백 줄이면 blame 전체는 pager로 길게 열리니, 궁금한 줄 번호를 VS Code 왼쪽에서 보고 그대로 적어요. "
  "첫 클릭은 2번 줄만, 둘째 클릭은 2번부터 3번까지예요. 시작과 끝이 같으면 한 줄이에요. 쉼표 뒤에 띄어쓰기를 넣지 않아요. "
  "줄 번호는 지금 내 파일 기준이라 VS Code의 번호와 같아요. 고치고 아직 커밋하지 않은 줄은 Not Committed Yet으로 나와요. "
  "VS Code 창은 그림으로 그렸고, 터미널 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- -w ----------
o = [sec("blame-w")] + head(EB2, "들여쓰기만 바꾼 커밋이 줄을 가져가면 -w로 건너뛰어요", GR)
BW_ = out("blame", "git blame -w menu.json")
WS, WX = 26, L
top_l = [("$", P, "git blame menu.json")] + [("o", s) for s in BLM]
WW = tfit(top_l + [("o", s) for s in BW_], WS)
WLX = WX + WW + 48   # labels right of the terminals
WY1 = 196
o.append(term(top_l, WX, WY1, WW, size=WS, tid="t-nw"))
r_v = 1 + next(i for i, s in enumerate(BLM) if "vanilla" in s)
o.append(pen_box(1, WX + 18, ty(WY1, r_v, WS), WW - 36, lh(WS) * 2, RED))
o.append(lead(WLX - 12, ty(WY1, r_v, WS) + lh(WS), WX + WW - 10, ty(WY1, r_v, WS) + lh(WS), RED, order=1))
o.append(lab(WLX, ty(WY1, r_v, WS) - 20, "79e8147 · park · 12월 5일", RED, 28, order=1, mono=False))
o.append(lab(WLX, ty(WY1, r_v, WS) + 24, "style: 들여쓰기 4칸으로", SUB, 26, order=1))
WY2 = WY1 + theight(len(top_l), WS) + 40
bot = [("$", P, "git blame -w menu.json")]
for s, s0 in zip(BW_, BLM):
    if s[:8] != s0[:8]:
        bot.append(("r", f'<span{MARK(3)} style="background:{tint(GR, .55)};color:#FFFFFF;border-radius:4px">{e(s[:8])}</span>' + e(s[8:])))
    else:
        bot.append(("o", s))
o.append(term(bot, WX, WY2, WW, size=WS, tid="t-w", attrs=bi("rise", 2)))
c0 = cmdcol() + len("git blame ")
o.append(underline(2, int(tx(WX, c0, WS)), int(tx(WX, c0 + 2, WS)), ty(WY2, 0, WS) + lh(WS) - 4, GR))
o.append(lab(WLX, ty(WY2, 0, WS) - 6, "-w · 공백 변화는 못 본 척", GR, 30, order=2))
r_l = 1 + next(i for i, s in enumerate(BW_) if "latte\"" in s and "vanilla" not in s)
o.append(lead(WLX - 12, ty(WY2, r_v, WS) + lh(WS), WX + WW - 10, ty(WY2, r_v, WS) + lh(WS), GR, order=3))
o.append(lab(WLX, ty(WY2, r_v, WS) - 20, "바닐라라떼 · park 12월 2일", GR, 28, order=3))
o.append(lab(WLX, ty(WY2, r_v, WS) + 24, "라떼 5000 · kim 12월 1일", GR, 28, order=3))
o.append(why("줄 맞춤만 한 커밋에 가려진, 그 줄을 처음 쓴 커밋을 찾아요.", order=3))
W("blame-w", o, "들여쓰기만 바꾼 커밋도 blame에서는 그 줄을 바꾼 커밋으로 보여요. -w를 붙이면 공백(whitespace) 변화를 못 본 척하고 그 전 커밋을 찾아요. "
  "위는 앞 장의 blame이에요. park이 12월 5일에 들여쓰기를 2칸에서 4칸으로 바꾸면서 3번, 4번 줄을 가져갔어요. 숫자는 하나도 안 바뀌었어요. "
  "아래는 -w 하나만 더한 결과예요. 바닐라라떼 줄은 park이 12월 2일에 메뉴를 더한 a38ac62c로, 라떼 줄은 kim이 처음 적은 de956f12로 돌아가요. 앞 장의 질문(라떼가 왜 park?)의 답이에요. "
  "Prettier 같은 정리 도구를 한 번 돌린 커밋이 있으면 blame이 그 커밋으로 덮여요. 그럴 때 -w부터 붙여 봐요. GitHub에는 이런 커밋을 blame에서 빼 주는 .git-blame-ignore-revs 파일도 있지만 이 자료에서는 다루지 않아요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# =====================================================================
# part 3: from the commit to the PR
# =====================================================================
EB3 = "3. 커밋에서 PR까지"
o = [sec("show")] + head(EB3, "git show로 커밋을 열면 '왜'가 적혀 있어요", PUR)
SH = [s for s in out("show", "git show dbe17f0") if not s.startswith(("diff --git", "index ", "---", "+++"))]
SS_, SX, SY, SW = 26, L, 196, 1080
sl = [("$", P, "git show dbe17f0")] + [dline(s) if s.startswith(("@@", "+", "-", " ")) and not s.startswith("    ") else ("y", s) if s.startswith("commit") else ("o", s) for s in SH]
o.append(term(sl, SX, SY, SW, size=SS_, tid="t-show"))
r_subj = 1 + next(i for i, s in enumerate(SH) if s.strip().startswith("feat:"))
r_body = 1 + next(i for i, s in enumerate(SH) if "12월 31일" in s)
r_minus = 1 + next(i for i, s in enumerate(SH) if s.startswith("-    "))
ys = ty(SY, r_subj, SS_) + lh(SS_) // 2
o.append(lead(1220, ys, int(txs(SX, "    feat: 겨울 할인 아메리카노 4300원", SS_)) + 20, ys, PUR, order=1))
o.append(lab(1232, ys - 21, "제목 · 무엇을", PUR, 30, order=1, at=DIM("sh")))
o.append(zoom(2, SX, ty(SY, r_body, SS_) - 10, SW, lh(SS_) + 20, pad=60, max_scale=2.0))
o.append(zoom_off(3))
yb_ = ty(SY, r_body, SS_) + lh(SS_) // 2
o.append(lead(1220, yb_, int(txs(SX, "    12월 31일까지만 할인해요. 1월 1일에 4500원으로 돌려요.", SS_)) + 20, yb_, OR, order=3))
o.append(lab(1232, yb_ - 21, "본문 · 왜", OR, 30, order=3, at=DIM("sh")))
ym = ty(SY, r_minus, SS_) + lh(SS_)
o.append(lead(1220, ym, int(tx(SX, 22, SS_)) + 20, ym, GR, order=4))
o.append(lab(1232, ym - 21, "diff · 5강에서 본 - +", GR, 30, order=4, at=DIM("sh")))
o.append(lab(1232, 800, "본문은 -m을 한 번 더", SUB, 26, order=4))
o.append(lab(1232, 842, 'git commit -m "제목"<br>&#160;&#160;-m "본문"', INK, 26, order=4, mono=True))
o.append(progress(3))
W("show", o, "git show 해시는 5강에서 diff를 보려고 쓴 명령이지만, 오늘은 메시지 본문을 읽으려고 열어요. 커밋 메시지에 이유가 적혀 있으면 질문의 \"왜\"가 바로 풀려요. "
  "첫 클릭은 제목, 둘째 클릭에 본문을 크게 당겨 봐요. \"12월 31일까지만 할인해요. 1월 1일에 4500원으로 돌려요.\" 손님 질문의 답이 여기 있어요. "
  "넷째 클릭은 5강에서 본 diff예요. 화면에 맞추려고 diff 머리 줄(diff --git, index, ---, +++)은 줄였어요. 커밋할 때 -m을 두 번 쓰면 첫 번째는 제목, 두 번째는 빈 줄 아래 본문이 돼요. 왜 바꿨는지 한 줄만 적어 둬도 나중의 팀원이 덜 헤매요. "
  "해시는 log --oneline의 7자리든 blame의 8자리든 다 돼요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("pr", "커밋에서 PR까지"))

# ---------- the Merge line and GitHub search ----------
o = [sec("to-pr")] + head(EB3, "Merge 줄에 PR 번호와 이름표가 있어요", PUR)
L6 = out("pr", "git log --oneline -6")
RS, RX, RY, RW = 30, L, 196, 1110
rl = [("$", P, "git log --oneline -6")] + [("o", s) for s in L6]
RH = theight(len(rl), RS)
o.append(term(rl, RX, RY, RW, size=RS, tid="t-6"))
r_c = 1 + next(i for i, s in enumerate(L6) if s.startswith("dbe17f0"))
r_m = 1 + next(i for i, s in enumerate(L6) if "#15" in s)
o.append(lspot(1, RX, RY, RW, RH, ty(RY, r_c, RS), lh(RS), bg=T_BG, bar=PARK))
o.append(lspot(2, RX, RY, RW, RH, ty(RY, r_m, RS), lh(RS), bg=T_BG, bar=GH))
o.append(lspot_off(3))
k = L6[r_m - 1].index("#15")
o.append(underline(3, int(tx(RX, k, RS)), int(tx(RX, k + 3, RS)), ty(RY, r_m, RS) + lh(RS) - 4, GH))
o.append(lab(1260, ty(RY, r_c, RS) + 2, "찾은 커밋", PARK, 30, order=1))
o.append(lab(1260, ty(RY, r_m, RS) + 2, "PR #15 · 끝에 합친 이름표", GH, 30, order=2))
SBX, SBY, SBW, SBH = 1000, 640, 824, 310
inner = (f'<div style="position:absolute;left:28px;top:80px;width:{SBW - 56}px;height:56px;box-sizing:border-box;border:2px solid #D0D7DE;border-radius:10px;'
         f'font-family:{MONO};font-size:26px;line-height:52px;padding-left:20px;color:{INK}">is:pr dbe17f0</div>'
         f'<div id="pr-row" style="position:absolute;left:28px;top:168px;width:{SBW - 56}px;height:120px;border-top:1px solid #D0D7DE;border-bottom:1px solid #D0D7DE">'
         f'<div style="position:absolute;left:12px;top:30px;width:28px;height:28px;border-radius:50%;background:{GH}"></div>'
         + p(f"position:absolute;left:60px;top:20px;font-size:28px;font-weight:700;color:{INK};white-space:nowrap", "feat: 겨울 할인 아메리카노 4300원")
         + p(f"position:absolute;left:60px;top:68px;font-size:22px;color:{SUB};white-space:nowrap", "#15 · park · Merged") + '</div>')
o.append(browser(SBX, SBY, SBW, SBH, "github.com/kim/cafe-app/pulls", inner, "gh-search", attrs=SLIDE(4, 300, 200), shadow=SH_SAT))
o.append(cursor(5, target="pr-row"))
o.append(lab(L, RY + RH + 50, "어느 줄인지 모르겠으면", GH, 30, order=4))
o.append(lab(L, RY + RH + 98, "GitHub Pull requests 검색칸에<br>커밋 해시 7자리를 넣어요.", INK, 32, order=4, w=820))
o.append(why("PR에는 리뷰 대화가 남아 있어서 커밋 메시지보다 사정이 자세해요.", order=4))
W("to-pr", o, "GitHub의 Merge pull request 버튼으로 합치면 기록에 Merge pull request #번호 줄이 생겨요. 이 번호가 PR 번호이고, 줄 끝은 합친 이름표예요. "
  "첫 클릭은 앞에서 찾은 dbe17f0, 둘째 클릭은 #15 줄이에요. 끝의 feature/park-sale을 보면 park의 할인 작업인 걸 알 수 있어요. #15를 GitHub에서 열면 park이 올린 PR과 리뷰 대화를 볼 수 있어요. "
  "여기서는 바로 위 줄이지만 늘 그렇지는 않아요. 다른 PR이 먼저 합쳐지면 그 줄이 사이에 끼고, PR 없이 main에 바로 올린 커밋도 있어요. 그래서 위쪽 Merge 줄 가운데 이름표가 맞는 것을 고르고, 다음 장처럼 확인해요. "
  "이름표로도 모르겠으면 GitHub 레포의 Pull requests 검색칸에 해시를 넣어요. GitHub 문서에 따르면 해시는 7자리 이상이면 돼요. 터미널에서는 gh pr list --search 해시 --state merged예요. "
  "PR 번호를 찾으면 팀 대화방에서 \"PR #15 보면 돼요\"처럼 짧게 공유할 수 있어요. PR 리뷰 자체는 14강(코드 리뷰와 PR 병합)에서 다뤄요. "
  "터미널은 tools/demo.sh에서 실제로 실행한 결과예요. 이 merge 커밋은 GitHub 버튼으로 합친 모양을 흉내 내려고 demo.sh에서 git merge --no-ff(9강)으로 만들었어요. GitHub 검색 화면은 공식 문서를 보고 단순하게 다시 그렸고 PR 제목은 예시예요.")

# ---------- is the commit really in that PR? ----------
o = [sec("pr-check")] + head(EB3, "그 PR에 정말 들었는지 뽑아 봐요", PUR)
RNG = out("pr", "git log --oneline 8fbc9d7^1..8fbc9d7")
SQ = out("squash", "git log --oneline -3")
QS_, QX_, QW_ = 28, L, 1110
qa = [("$", P, "git log --oneline 8fbc9d7^1..8fbc9d7")] + [("o", s) for s in RNG]
QA_Y = 196
o.append(term(qa, QX_, QA_Y, QW_, size=QS_, tid="t-range"))
QAH = theight(len(qa), QS_)
_c = cmdcol() + len("git log --oneline ")
o.append(underline(1, round(QX_ + 32 + _c * QS_ * CW), round(QX_ + 32 + (_c + len("8fbc9d7^1")) * QS_ * CW), ty(QA_Y, 0, QS_) + lh(QS_) - 4, OR))
o.append(lab(1260, ty(QA_Y, 0, QS_) - 26, "8fbc9d7^1 = 1번 부모,<br>합치기 전 main (18강)", OR, 28, order=1))
o.append(lspot(2, QX_, QA_Y, QW_, QAH, ty(QA_Y, 2, QS_), lh(QS_), bg=T_BG, bar=PARK))
o.append(lspot_off(3))
o.append(lab(1260, ty(QA_Y, 2, QS_) - 2, "dbe17f0이 있으니 #15가 맞아요", PARK, 28, order=2))
NO_Y = QA_Y + QAH + 28
o.append(f'<div id="not-in"{bi("rise", 3)} style="position:absolute;left:{L}px;top:{NO_Y}px;width:1728px;height:120px;box-sizing:border-box;border-radius:18px;background:{tint(RED, .07)};border:2px solid {tint(RED, .3)};padding:18px 34px">'
         + p(f"font-size:30px;font-weight:700;color:{RED};white-space:nowrap", "79e8147은 이 목록에 없어요")
         + p(f"margin-top:6px;font-size:27px;color:{INK};white-space:nowrap", "앞 장에서는 #15 줄 아래에 있었지만, PR 없이 main에 바로 올린 커밋이에요.") + '</div>')
qb = [("$", P, "git log --oneline -3")] + [("o", s) for s in SQ]
QB_Y = NO_Y + 120 + 30
o.append(term(qb, QX_, QB_Y, QW_, size=QS_, tid="t-squash", title="같은 PR을 Squash and merge로 합쳤다면", attrs=SLIDE(4, 0, 100), shadow=SH_SAT))
_k = SQ[0].index("(#15)")
o.append(underline(5, int(txs(QX_, SQ[0][:_k], QS_)), int(txs(QX_, SQ[0], QS_)), ty(QB_Y, 1, QS_) + lh(QS_) - 4, GH))
o.append(lab(1260, ty(QB_Y, 1, QS_) - 20, "Merge 줄이 없고<br>제목 끝에 번호가 붙어요", GH, 28, order=5))
o.append(why("가까이 있다고 같은 PR은 아니에요. 들어온 커밋을 뽑아 보면 헷갈리지 않아요."))
W("pr-check", o, "Merge 줄을 찾았으면 그 커밋이 정말 그 PR에 들었는지 확인해요. 두 해시 사이에는 마침표 두 개를 붙여 적어요. 8fbc9d7^1..8fbc9d7은 합치기 전 main 다음부터 합친 커밋까지, 곧 이 PR이 들여온 커밋만 보여 줘요. "
  "^1은 18강에서 본 1번 부모예요. 결과에 dbe17f0이 있으니 #15가 맞아요. "
  "셋째 클릭은 반대 예예요. 앞 장의 목록에서 79e8147은 #15 줄 아래에 있었어요. 가까운 줄만 보면 이것도 #15로 읽기 쉬워요. 그런데 뽑아 보면 없어요. park이 PR 없이 main에 바로 올린 커밋이거든요. "
  "아래 터미널은 같은 PR을 Squash and merge로 합친 레포예요. PR의 커밋이 하나로 합쳐져서 Merge 줄이 없고, 제목 끝의 (#15)가 PR 번호예요. 16강까지 한 cafe-app이 이 모양이에요. "
  "물어봐요. 두 모양이 섞인 레포라면 무엇부터 볼까요? 찾은 커밋의 제목 끝에 (#번호)가 있는지 먼저 보고, 없으면 Merge 줄을 찾아요. "
  "출력은 모두 tools/demo.sh에서 실제로 실행한 결과예요. 아래는 레포를 복사해 git merge --squash로 합치고, GitHub처럼 제목 끝에 번호를 붙였어요.")

# ---------- GitHub file view ----------
o = [sec("gh-file")] + head(EB3, "GitHub 파일 화면에도 History와 Blame이 있어요", PUR)
GX, GY, GW, GH_ = L, 196, 1200, 620
FBX, FBY, FBW = 40, 168, GW - 80
inner = [p(f"position:absolute;left:40px;top:84px;font-size:30px;font-weight:700;color:{BL};white-space:nowrap", f'cafe-app <span style="color:{GRAY}">/</span> <span style="color:{INK}">menu.json</span>')]
inner.append(gh_btn(GW - 40 - 160, 80, "History", "btn-history", w=160))
inner.append(f'<div style="position:absolute;left:{FBX}px;top:{FBY}px;width:{FBW}px;height:{GH_ - FBY - 40}px;box-sizing:border-box;border:1px solid #D0D7DE;border-radius:12px;overflow:hidden">'
             f'<div style="position:absolute;left:0;top:0;width:{FBW}px;height:68px;background:#F6F8FA;border-bottom:1px solid #D0D7DE"></div>'
             + gh_btn(16, 10, "Code", "btn-code", w=110, on=True) + gh_btn(126, 10, "Blame", "btn-blame", w=116)
             + "".join(p(f"position:absolute;left:0;top:{92 + i * 54}px;width:56px;text-align:right;font-family:{MONO};font-size:24px;line-height:54px;color:#9AA0AC", str(i + 1))
                       + p(f"position:absolute;left:88px;top:{92 + i * 54}px;font-family:{MONO};font-size:28px;line-height:54px;color:{INK};white-space:pre", e(s)) for i, s in enumerate(CAT))
             + '</div>')
o.append(browser(GX, GY, GW, GH_, "github.com/kim/cafe-app/blob/main/menu.json", "".join(inner), "gh-file-win"))
hx_r = GX + GW - 40          # History button right edge
hy = GY + 80 + 24
bx_r = GX + FBX + 126 + 116  # Blame button right edge
by = GY + FBY + 10 + 24
o.append(cursor(1, target="btn-history"))
o.append(lead(1340, hy, hx_r + 8, hy, GH, order=1))
o.append(lab(1352, hy - 40, "History", GH, 32, order=1, at=DIM("gf")))
o.append(lab(1352, hy + 4, "= git log -- menu.json", INK, 26, order=1, mono=True, at=DIM("gf")))
o.append(cursor(2, target="btn-blame"))
o.append(lead(1340, by, bx_r + 8, by, GH, order=2))
o.append(lab(1352, by - 40, "Blame", GH, 32, order=2, at=DIM("gf")))
o.append(lab(1352, by + 4, "= git blame menu.json", INK, 26, order=2, mono=True, at=DIM("gf")))
o.append(cursor_off(3))
o.append(lab(1352, 600, "Blame 화면에서 커밋 메시지를<br>누르면 커밋 화면이 열려요.<br>git show와 같은 내용이에요.", SUB, 26, order=3, w=470))
o.append(caption("터미널이 없는 팀원에게는 이 버튼 두 개를 알려 주면 돼요.", 870, order=3, size=30))
W("gh-file", o, "GitHub에서 파일을 열면 위쪽에 History 버튼, 파일 칸 위에 Code와 Blame 버튼이 있어요. History는 git log -- 파일, Blame은 git blame 파일과 같은 기록을 웹으로 보여 줘요. "
  "공식 문서에 따르면 Blame 화면은 줄 옆에 커밋 메시지, 작성자, 날짜를 묶어서 보여 주고, 커밋 메시지를 누르면 그 커밋 화면이 열려요. Code를 누르면 원래 화면으로 돌아와요. "
  "기획자나 디자이너처럼 터미널을 안 쓰는 팀원에게는 이 두 버튼을 알려 주세요. "
  "GitHub 화면은 공식 문서(Viewing and understanding files)와 실제 화면 배치를 보고 단순하게 다시 그렸어요. History 버튼 자리는 문서에 적혀 있지 않아서 실제 화면을 기준으로 그렸고, GitHub 화면은 바뀔 수 있어요. 수업 전에 실제 레포에서 한 번 눌러 보세요.")

# =====================================================================
# part 4: traps and real situations
# =====================================================================
EB4 = "4. 함정과 실제 상황"
o = [sec("typo")] + head(EB4, "파일 이름이 틀리면 --가 있을 때와 없을 때가 달라요", OR)
ERR = out("errors", "git log --oneline menu.jsn")
NOERR = out("errors", "git log --oneline -- menu.jsn")
ES, EX_, EY = 28, L, 236
el = [("$", P, "git log --oneline menu.jsn")] + [("e", s) for s in ERR]
o.append(term(el, EX_, EY, 1600, size=ES, tid="t-err"))
o.append(shake(1, "t-err"))
c0 = cmdcol() + len("git log --oneline ")
o.append(underline(2, int(tx(EX_, c0, ES)), int(tx(EX_, c0 + 8, ES)), ty(EY, 0, ES) + lh(ES) - 4, RED))
o.append(lab(int(tx(EX_, c0, ES)), EY - 48, "커밋 이름인지 파일 이름인지 몰라요", RED, 28, order=2))
EY2 = EY + theight(len(el), ES) + 70
nl = [("$", P, "git log --oneline -- menu.jsn")] + [("o", s) for s in NOERR] + [("$", P, "")]
o.append(term(nl, EX_, EY2, 1100, size=ES, tid="t-noerr", attrs=bi("rise", 3)))
o.append(pen_box(4, int(tx(EX_, 0, ES)) - 12, ty(EY2, 1, ES) + 1, int(tw(P + " $", ES)) + 24, lh(ES) - 2, OR))   # a box, since a ring would cross the command row above
o.append(lab(1260, ty(EY2, 0, ES) + 2, "-- 뒤면 아무 말 없이 끝나요", OR, 28, order=3))
o.append(lab(1260, ty(EY2, 0, ES) + 48, "기록이 없는 건지 오타인지<br>구분이 안 돼요", SUB, 26, order=4, w=560))
o.append(caption("결과가 비면 ls로 파일 이름부터 봐요. Tab 자동 완성을 쓰면 오타가 줄어요.", 830, order=4, size=30))
o.append(progress(4))
W("typo", o, "파일 이름에 오타가 나면 -- 가 없을 때는 에러가, 있을 때는 빈 결과가 나와요. "
  "위는 menu.json을 menu.jsn으로 잘못 친 경우예요. git은 menu.jsn이 커밋 이름인지 파일 이름인지 몰라서 ambiguous argument라고 하고, 파일이면 -- 로 나눠 달라고 알려 줘요. "
  "아래처럼 -- 를 붙이면 git은 menu.jsn을 파일 이름으로 믿고, 그런 파일을 바꾼 커밋이 없으니 아무것도 안 찍고 끝나요. 에러가 없으니 \"기록이 없네\" 하고 넘어가기 쉬워요. "
  "그래서 결과가 비면 먼저 ls로 이름을 보고, 파일 이름은 Tab으로 자동 완성해요. 지워진 파일의 기록을 볼 때는 -- 가 꼭 있어야 해요. "
  "에러는 실제 출력 세 줄 그대로예요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("trap", "함정과 실제 상황"))

# ---------- case 1 ----------
o = [sec("case1")] + head(EB4, "상황 1 · \"아메리카노 4500원 아니었어요?\"", OR)
C1A = out("case 1", "git blame -L 2,2 menu.json")
C1B = out("case 1", "git show --stat dbe17f0")
C1C = out("case 1", "git log --oneline -3")
CS1, CX1, CY1 = 26, L, 186
c1 = ([("$", P, "git blame -L 2,2 menu.json")] + [("o", s) for s in C1A]
      + [("$", P, "git show --stat dbe17f0")] + [("y" if s.startswith("commit") else "o", s) for s in C1B]
      + [("$", P, "git log --oneline -3")] + [("o", s) for s in C1C])
CW1 = tfit(c1, CS1)
o.append(term(c1, CX1, CY1, CW1, size=CS1, tid="t-c1"))
steps = [(0, 1 + len(C1A), "줄 → 커밋 · park의 dbe17f0"), (1 + len(C1A), 1 + len(C1B), "커밋 → 왜 · 12월 31일까지 할인"), (2 + len(C1A) + len(C1B), 1 + len(C1C), "커밋 → PR · 이름표를 보니 #15")]
for i, (r0, n, d) in enumerate(steps):
    yc = ty(CY1, r0, CS1)
    o.append(f'<p style="position:absolute;left:{CX1 + CW1 + 30}px;top:{yc}px;width:44px;height:44px;border-radius:50%;background:{OR};color:#FFFFFF;font-size:26px;font-weight:900;line-height:44px;text-align:center">{i + 1}</p>')
    o.append(run(i + 1, CX1 + 12, yc, CW1 - 24, lh(CS1) * n))
    o.append(lab(CX1 + CW1 + 92, yc + 2, e(d), INK, 28, order=i + 1, w=1824 - CX1 - CW1 - 92, at=DIM("c1")))
o.append(run_off(4))
ya = ty(CY1, steps[2][0], CS1) + 70   # under step 3
o.append(lab(CX1 + CW1 + 30, ya, "답장", GRAY, 26, order=4))
o.append(lab(CX1 + CW1 + 30, ya + 40, "12월 31일까지 겨울 할인이라 4300원이에요. 1월 1일에 4500원으로 돌아가요.", INK, 28, order=4, w=1824 - CX1 - CW1 - 30))
W("case1", o, "손님 질문에 답하는 흐름이에요. 줄에서 커밋으로, 커밋에서 이유로, 이유에서 PR로 세 번만 건너가요. "
  "1번 blame -L 2,2로 2번 줄의 마지막 커밋 dbe17f0을 찾아요. 2번 git show --stat으로 본문을 읽어요. --stat은 5강에서 본 옵션이라 diff 대신 바뀐 파일 이름만 짧게 나와요. "
  "3번 log --oneline -3의 Merge 줄 끝에 feature/park-sale이 있어요. park의 할인 작업이니 PR #15예요. 앞에서처럼 git log --oneline 8fbc9d7^1..8fbc9d7로 확인해요. 리뷰 대화가 더 궁금하면 GitHub에서 #15를 열어요. "
  "수강생에게 \"이 답을 park에게 묻지 않고 찾았다\"는 점을 짚어 주세요. 커밋 본문이 비어 있었다면 PR이나 park에게 물어봐야 했을 거예요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- case 2 ----------
o = [sec("case2")] + head(EB4, "상황 2 · README에서 영업시간 줄이 사라졌어요", OR)
C2A = out("case 2", "git blame README.md")
C2B = out("case 2", "git log -S 영업시간 --oneline -- README.md")
C2C = out("case 2", "git show 1c2b140")
C2S, C2X, C2W = 24, L, 1100
a_ = [("$", P, "git blame README.md")] + [("o", s) for s in C2A]
A_Y = 196
o.append(term(a_, C2X, A_Y, C2W, size=C2S, tid="t-c2a"))
_c = C2A[0].index("#")
_adv = lambda s: sum(.92 if 0xAC00 <= ord(ch) <= 0xD7A3 else CW for ch in s) * C2S  # subpixel advances, the way Chrome on macOS and Windows lays the text out
o.append(pen_box(1, round(C2X + 32 + _adv(C2A[0][:_c])) - 10, ty(A_Y, 1, C2S), round(max(_adv(x_[_c:]) for x_ in C2A)) + 22, lh(C2S) * 3, RED))
o.append(lab(1230, ty(A_Y, 1, C2S) + 6, "지운 줄은 blame에 없어요", RED, 30, order=1))
o.append(lab(1230, ty(A_Y, 1, C2S) + 52, "blame은 지금 남은 줄만 보여 줘요", SUB, 26, order=1))
o.append(lab(1230, ty(A_Y, 1, C2S) + 96, "해시 앞 ^는 첫 커밋 표시. 빼고 써요", SUB, 26, order=1))
# git show 1c2b140, cut to the header, the subject and the changed lines
keep = [s for s in C2C if s.startswith(("commit ", "Author:")) or s.strip().startswith("docs:") or (s[:1] in "+-" and not s.startswith(("+++", "---")))]
b_ = ([("$", P, "git log -S 영업시간 --oneline -- README.md")] + [("o", s) for s in C2B]
      + [("$", P, "git show 1c2b140")])
for s in keep:
    if s.startswith("-영업시간"):
        b_.append(("m", s, MARK(3), T_ERR, tint(RED, .28)))
    elif s.startswith("+"):
        b_.append(("g", s))
    elif s.startswith("commit"):
        b_.append(("y", s))
    else:
        b_.append(("o", s))
B_Y = A_Y + theight(len(a_), C2S) + 34
BH2 = theight(len(b_), C2S)
o.append(term(b_, C2X, B_Y, C2W, size=C2S, tid="t-c2b"))
o.append(lspot(2, C2X, B_Y, C2W, BH2, ty(B_Y, 1, C2S), lh(C2S) * len(C2B), bg=T_BG, bar=BL))
o.append(lspot_off(3))
o.append(lab(1230, ty(B_Y, 1, C2S) - 4, "-S로 생긴 커밋과 사라진 커밋", BL, 30, order=2))
o.append(lab(1230, ty(B_Y, 1, C2S) + 42, "위가 지운 커밋, 아래가 쓴 커밋", SUB, 26, order=2))
r_del = next(i for i, l in enumerate(b_) if l[0] == "m")
o.append(lab(1230, ty(B_Y, r_del, C2S) - 40, "lee가 문장을 다듬다 지웠어요", RED, 30, order=3))
o.append(lab(1230, ty(B_Y, r_del, C2S) + 6, "실수인지 lee에게 물어봐요", INK, 28, order=4))
o.append(lab(1230, ty(B_Y, r_del, C2S) + 50, "되돌리기는 18강 푸시한 커밋 되돌리기", SUB, 24, order=4))
W("case2", o, "지운 줄은 blame으로 못 찾아요. blame은 지금 파일에 남은 줄에만 커밋을 붙이기 때문이에요. 이럴 때 -S로 그 글자가 사라진 커밋을 찾아요. "
  "1번 blame README.md에는 영업시간이 없어요. 첫 줄 해시 앞의 ^는 레포의 첫 커밋이 쓴 줄이라는 표시예요. git show에는 ^를 빼고 6b14726만 넣어요. 붙인 채로 치면 오류도 없이 아무것도 안 나와요. 2번 git log -S 영업시간 -- README.md는 영업시간이라는 글자가 생긴 d2379c9(kim)와 사라진 1c2b140(lee)을 보여 줘요. 위가 최근이에요. "
  "3번 git show 1c2b140의 빼기 줄에서 lee가 문장을 다듬으면서 영업시간 줄을 지운 걸 확인해요. 커밋 제목이 \"문장 다듬기\"라서 제목만 보면 찾기 어려웠을 거예요. "
  "일부러 지웠는지는 기록만으로 알 수 없어요. lee에게 먼저 물어보고, 되살려야 하면 18강(푸시한 커밋 되돌리기)을 봐요. -S 뒤의 한글도 따옴표 없이 동작해요. "
  "출력은 tools/demo.sh에서 실제로 실행한 결과이고, git show는 머리 줄과 바뀐 줄만 남기고 Date와 diff 머리 줄은 줄였어요.")

# =====================================================================
# summary
# =====================================================================
o = [f'<section id="summary" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">질문으로 명령을 골라요</h2>']
SUM = [("이 파일을 바꾼 커밋은?", "git log --oneline -- 파일", BL),
       ("무엇을 바꿨는지까지 보려면?", "git log -p -- 파일", BL),
       ("이 글자는 언제 생기고 사라졌나?", 'git log -S "글자" --oneline', BL),
       ("이 줄은 마지막에 누가 바꿨나?", "git blame -L 줄,줄 파일", GR),
       ("들여쓰기 커밋은 건너뛰려면?", "git blame -w 파일", GR),
       ("왜 바꿨나?", "git show 해시", PUR),
       ("어느 PR로 들어왔나?", "git log --oneline 머지해시^1..머지해시", GH)]
o.append(lab(L, 200, "질문", GRAY, 26))
o.append(lab(L + 760, 200, "명령", GRAY, 26))
RH_ = 88
for i, (q, c, col) in enumerate(SUM):
    y = 250 + i * RH_
    o.append(hair(L, y, 1728))
    o.append(lab(L, y + 22, e(q), INK, 32, order=1, at=DELAY(i * 90)))
    o.append(lab(L + 760, y + 22, e(c), col, 32, order=1, mono=not c.startswith("Merge"), at=DELAY(i * 90)))
o.append(hair(L, 250 + len(SUM) * RH_, 1728))
o.append(pen_box(2, L - 10, 250 + 3 * RH_ + 4, 1748, RH_ - 8, OR))
o.append(lab(L, 900, "pager 화면에서는 q · 파일 이름 앞에는 -- · 지운 줄은 blame 대신 -S", SUB, 30, order=2))
W("summary", o, "오늘 본 명령을 질문에 맞춰 한 장에 모았어요. 질문이 좁아질수록 아래 줄로 내려가요. "
  "막히면 이 표에서 지금 내 질문과 같은 줄을 찾아 그 명령을 쳐요. 둘째 클릭은 가장 자주 쓰게 될 blame -L 줄이에요. "
  "마지막 줄 세 가지는 오늘 본 함정이에요. 긴 출력은 q로 나오고, 파일 이름 앞에는 --를 붙이고, 지운 줄은 blame이 아니라 -S로 찾아요. "
  "수업 뒤에 자기 팀 레포에서 아무 줄이나 하나 골라 blame, show, PR 순서로 따라가 보게 해 주세요.", ("summary", "정리"))

# ---------- deck.json ----------
assert ORDER == IDS, ORDER
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "변경 이력 추적하기 (log, blame)", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
for w_ in WARN:
    print("warning:", w_)
print(len(ORDER), "slides")
