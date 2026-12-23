"""Generates every slide of the deck "pull 후 실행 오류 해결하기" and slides/deck.json.

Story: kim pulls main in ~/practice/cafe-app (the 우리 카페 Next.js app) and npm run dev stops.
The files the pull changed decide what to fix, in this order: package.json and package-lock.json
(npm install, npm ci), a conflict in package-lock.json, a new variable in .env.example, the Node
version (.nvmrc, engines), and only then the port and the .next cache.
Terminal output comes from tools/demo.sh (real git, npm 11.21.3, Next.js 16.5.3, Node.js 22.23.5).
Every output line drawn in a terminal is checked against tools/demo-output.txt; lines that were
wrapped or redrawn are listed in REDRAWN.

Layout rules (Stageshow, see tools/DESIGN.md): one focal object per slide, labels with leader lines
on the picture, hairline rows instead of bordered cards, terminals sized to their lines.
Highlights come from tools/highlight.py (tools/HIGHLIGHT.md): slam and shine on the cover, shake on
the first failure, path dot, stagger, box, ring, underline, line spotlight, count, value change,
code morph, run band, zoom, paired colors (mark), boxes and wavy underlines on the letters (mark), link,
keycaps, dim, slide-in, part progress.
Marks on terminal letters sit on spans (hspan), not on computed columns: Chromium rounds the mono advance
(24px draws 14px a letter, 26px draws 16px), so column math drifts on long lines.
No typing effect and no wipe on text.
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
KIM, LEE, PARK, GH = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8"
TEAL, ROSE, SLATE, BROWN = "#0F7C8A", "#B23A5B", "#4F5FA8", "#8A4B14"
WHYC = "#1E6F8C"
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
RED_T = "#E5534B"  # pen red that still reads on the dark terminal
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96
CW = 0.6
P = "~/practice/cafe-app"
WARN = []

# ---------- real output check ----------
with open(os.path.join(HERE, "demo-output.txt")) as f:
    REAL = set(x.rstrip("\n") for x in f)
REAL_LIST = open(os.path.join(HERE, "demo-output.txt")).read().split("\n")
# lines that are wrapped for the screen width or come from another lesson's recorded run
REDRAWN = {
    "npm error `npm ci` can only install packages when your package.json",
    "  and package-lock.json or npm-shrinkwrap.json are in sync. Please update",
    "  your lock file with `npm install` before continuing.",
    "Found '/Users/kim/practice/cafe-app/.nvmrc' with version <26>",
    "Now using node v26.14.0 (npm v11.21.3)",
}
REDRAWN_CMD = {"git config --global pull.rebase false", "nvm use"}


def check_real(lines, where):
    for l in lines:
        k = l[0]
        if k == "$":
            if l[2] not in REDRAWN_CMD and ("$ " + l[2]) not in REAL:
                WARN.append(f"{where}: command not in demo-output: {l[2]}")
        elif k in "oegyS" or k == "M":
            t = l[1]
            if t in ("…", "") or t in REDRAWN:
                continue
            if t not in REAL:
                WARN.append(f"{where}: line not in demo-output: {t!r}")


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


def tw(text, size):
    """Rough width of sans text in px (Hangul about 1 em, the rest about 0.58 em)."""
    return sum(size * (0.98 if ord(c) >= 0x1100 else 0.58) for c in text)


def cols(text):
    """Mono columns, a Hangul letter takes about 1.6 columns."""
    return sum(1.6 if ord(c) >= 0x1100 else 1 for c in text.replace("\t", "    "))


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
    if tw(title, 56) > 1728:
        WARN.append(f"title too wide: {title}")
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{e(title)}</h2>']


PARTS = [("패키지", TEAL), ("lock 충돌", ROSE), ("환경 변수", SLATE), ("Node와 마지막 점검", BROWN)]


def progress(n):
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:28px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
    if w is None and not mono and x + tw(html.unescape(re.sub(r"<[^>]+>", "", text)), size) > 1840:
        WARN.append(f"label may pass the right edge: {text[:30]}")
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    sv = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
    d = (f'<svg{bi("fade", order)} {sv}><circle cx="{x2:.0f}" cy="{y2:.0f}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)} {sv}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"><path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    k = zlib.crc32(d.encode()) % 99999
    mk = (f'<defs><marker id="ah{k}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{k})"' if arrow else ""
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
    if 96 + 52 + tw("왜 이렇게 쓰나요?", 24) + 18 + tw(text, 24) > 1640:
        WARN.append(f"why box too wide: {text[:30]}")
    return (f'<div id="why"{bi("rise", order)} style="position:absolute;left:96px;top:976px;max-width:1540px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF5FA;border:2px solid #9CCFE3">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{WHYC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", e(text)) + '</div>')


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


def hspan(inner, order, color, how):
    """A box or a wavy underline on the letters themselves, fading in on its step (MARK).
    It sits on the span, so it stays on the right letters whatever the font's real advance width is."""
    if how == "box":
        css = f"border-radius:6px;padding:0 6px;margin:0 -6px;box-shadow:inset 0 0 0 3px {color}"
    else:
        css = (f"text-decoration-line:underline;text-decoration-style:wavy;text-decoration-color:{color};"
               "text-decoration-thickness:3px;text-underline-offset:8px;text-decoration-skip-ink:none")
    return f'<span{MARK(order)} style="{css}">{inner}</span>'


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> {e(l[2])}')
    if kind == "M":  # tinted line, the tint fades in on its step: ("M", text, order, color)
        c = l[3] if len(l) > 3 else T_CMD
        return p(st + f"color:{T_OUT};margin:0 -14px;padding:0 14px",
                 f'<span{MARK(l[2])} style="display:block;color:{c};font-weight:700;background:{tint(c, .16)};margin:0 -14px;padding:0 14px">{e(l[1])}</span>')
    if kind == "S":  # line with marked parts: ("S", text, base kind, [(part, order, color, "box" | "ul"), ...])
        col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[l[2]]
        body, rest = "", l[1]
        for part, order, c, how in l[3]:
            i = rest.index(part)
            body += e(rest[:i]) + hspan(e(part), order, c, how)
            rest = rest[i + len(part):]
        return p(st + f"color:{col}", body + e(rest))
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    t = l[1].replace("\t", "    ")
    at = l[2] if len(l) > 2 else ""
    return p(st + f"color:{col}", e(t) if t else "&#160;", at)


def term(lines, left, top, w, size=28, tid="term", attrs="", title=None, h=None, shadow=None, extra="", where=None):
    check_real(lines, where or tid)
    widest = max(cols(l[2]) + len(l[1]) + 3 if l[0] == "$" else cols(l[1]) for l in lines)
    if widest * size * CW + 64 > w:
        WARN.append(f"{where or tid}: terminal too narrow ({widest:.0f} cols at {size}px > {w}px)")
    if left + w > 1824 + 1:
        WARN.append(f"{where or tid}: terminal passes the right gutter")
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


def cmdcol(prompt=P):
    return len(prompt) + 3


def span_box(top, left, size, row, c0, n):
    """(x, y, w, h) around n columns from column c0 on a terminal row."""
    return int(tx(left, c0, size)) - 6, ty(top, row, size) + 2, int(n * size * CW) + 12, lh(size) - 4


# ---------- light file card (editor) ----------
ED_HDR, ED_PAD = 52, 18


def ed_y(top, i, size):
    return top + ED_HDR + ED_PAD + i * lh(size)


def ed_x(left, col, size, nums=True):
    return left + 28 + ((4 * size * CW) if nums else 0) + col * size * CW


def editor(lines, left, top, w, fname, size=26, tid="ed", attrs="", start=None, extra="", inner=None):
    """lines: (text, kind) with kind '' plain, '+' added, '-' removed, 'c' conflict marker, 'k' kim side, 'l' lee side.
    inner: raw html rows instead of lines (for a morph)."""
    rows = inner if inner is not None else lines
    h = ED_HDR + ED_PAD * 2 + len(rows) * lh(size)
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border-radius:16px;'
         f'box-shadow:{SH_HERO};overflow:hidden;font-family:{MONO};{extra}">',
         f'<div style="height:{ED_HDR}px;background:#ECEAE3;display:flex;align-items:center;padding:0 24px">'
         + p(f"font-size:22px;font-weight:700;color:{SUB};white-space:nowrap", e(fname)) + '</div>',
         f'<div style="padding:{ED_PAD}px 28px;display:flex;flex-direction:column">']
    if inner is not None:
        o += inner
    else:
        for i, (t, k) in enumerate(lines):
            if cols(t) * size * CW + 56 + (4 * size * CW if start else 0) > w:
                WARN.append(f"{tid}: editor line too wide: {t}")
            col = {"": INK, "+": GR, "-": RED, "c": RED, "k": KIM, "l": LEE}[k]
            bgc = {"+": tint(GR, .10), "-": tint(RED, .08), "c": tint(RED, .07), "k": "transparent", "l": "transparent"}.get(k, "transparent")
            num = (f'<span style="display:inline-block;width:{4 * size * CW:.0f}px;color:#A3A8B2;font-weight:400">{start + i}</span>') if start else ""
            o.append(p(f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;color:{col};font-weight:{700 if k else 400};"
                       f"background:{bgc};margin:0 -28px;padding:0 28px", num + (e(t) if t else "&#160;")))
    o.append('</div></div>')
    return "".join(o), h


def card(x, y, w, h, color, attrs="", dashed=False, extra=""):
    bd = f"3px dashed {color}" if dashed else f"2px solid {tint(color, .45)}"
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:{bd};border-radius:16px;background:{CARD if not dashed else "transparent"};{extra}"></div>'


def rows(x, y, w, data, cols_, row_h, order_of=None, at_of=None, kind="fade"):
    o = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o.append(hair(x, yy, w))
        for (cx, cw, st), cell in zip(cols_, r):
            o.append(p(f"position:absolute;left:{x + cx}px;top:{yy}px;width:{cw}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell}</span>", bi(kind, od) + (at_of(i) if at_of and od else "")))
    o.append(hair(x, y + len(data) * row_h, w))
    return o


def real_block(cmd, nth=1):
    """Output lines of the nth run of `$ cmd` in demo-output.txt (up to the next blank line before a `$`)."""
    idx = [i for i, x in enumerate(REAL_LIST) if x == "$ " + cmd][nth - 1]
    out = []
    for x in REAL_LIST[idx + 1:]:
        if x.startswith("$ ") or x.startswith("== ") or x.startswith("(curl"):
            break
        out.append(x)
    while out and out[-1] == "":
        out.pop()
    return out


META = "출력은 tools/demo.sh로 실제로 실행한 결과예요 (Next.js 16.5.3, npm 11.21.3, Node.js 22.23.5)."
META_CUT = "출력은 tools/demo.sh로 실제로 실행한 결과이고, 가운데 줄은 …로 줄였어요."

# =====================================================================
# cover
# =====================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};overflow:hidden">',
       p("position:absolute;left:128px;top:150px;font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px", "풀스택 AI/AX 엔지니어 · 터미널과 Git 16강"),
       f'<h1{SLAM(1)} style="position:absolute;left:128px;top:206px;font-size:96px;font-weight:900;line-height:1.15;color:#F6F5F1;white-space:nowrap">pull 후<br>실행 오류 해결하기</h1>',
       p("position:absolute;left:128px;top:460px;font-size:38px;line-height:1.4;color:#BFC6D4", "바뀐 파일을 읽고, 순서대로 맞추기")]
cl = [("$", P, "git pull origin main"), ("o", "Fast-forward"), ("$", P, "npm run dev"), ("e", "Error: Module not found: Can't resolve 'zustand'")]
cov.append(term(cl, 128, 600, 1000, size=28, tid="cov-term", extra="background:#262D3A", where="cover"))
cov.append(shine(2, "cov-term"))
W("cover", cov, "팀 프로젝트에서 git pull origin main을 받은 뒤 npm run dev가 안 될 때 보는 챕터예요. Next.js 1~10강과 7강 팀 저장소 수업을 본 분이 대상이에요. 예제는 수업에서 만든 우리 카페 앱(cafe-app)을 kim, lee, park 세 사람이 같이 고치는 상황이에요. 표지 터미널은 뒤에서 하나씩 다시 나와요.", ("intro", "들어가기"))

ORDER.append("toc")

# =====================================================================
# why
# =====================================================================
o = [sec("why")] + head("들어가기", "어제 되던 카페 앱이 pull 받고 나니 안 열려요", INK)
wl = [("$", P, "git pull origin main"), ("o", "Updating 1163601..49783e3"), ("o", "Fast-forward"), ("d", "…"),
      ("o", " 5 files changed, 57 insertions(+), 4 deletions(-)"), ("$", P, "npm run dev"), ("o", "✓ Ready in 367ms"),
      ("e", "⨯ ./stores/cart-store.ts:1:1"), ("e", "Error: Module not found: Can't resolve 'zustand'"),
      ("o", " GET / 500 in 1000ms (next.js: 891ms, application-code: 109ms)")]
WY, WS = 220, 28
o.append(term(wl, L, WY, 1180, size=WS, tid="why-term", shadow=SH_SAT, where="why"))
o.append(shake(1, "why-term"))
o.append(underline(1, int(tx(L, 0, WS)), int(tx(L, 48, WS)), ty(WY, 8, WS) + lh(WS) - 4, RED))
RX = 1340
o.append(lab(RX, 250, "내 코드는<br>그대로예요", KIM, 40, order=2, w=480))
o.append(lab(RX, 400, "pull로 팀원이 바꾼 파일이<br>같이 들어왔어요", SUB, 30, order=2, w=480, at=DELAY(200)))
o.append(lab(RX, 560, "무엇이 바뀌었는지만 알면<br>고칠 곳도 보여요", INK, 30, order=3, w=480))
o.append(lab(L, WY + theight(len(wl), WS) + 50, "이 자료는 그 무엇을 찾는 순서예요.", INK, 34, lid="caption", order=3))
W("why", o, "pull 뒤에 개발 서버가 안 뜨는 건 내 코드가 아니라 같이 들어온 파일 때문인 경우가 많아요. kim은 어제까지 잘 되던 cafe-app에서 git pull origin main을 받았어요. 그런데 npm run dev를 켜니 Module not found 에러가 나고 브라우저는 500 에러를 보여 줘요. 첫 클릭에 에러 줄을 짚어요. 학생에게 지금 무엇이 바뀌었을지 먼저 물어보면 좋아요. 다음 장에서 볼 순서대로 찾으면 대부분 몇 분 안에 풀려요. " + META_CUT)

# =====================================================================
# big picture: five stops
# =====================================================================
o = [sec("big")] + head("들어가기", "pull 뒤에 막히면 이 순서로 봐요", INK)
STOPS = [("1", "바뀐 파일 보기", "git diff --stat HEAD@{1}", "이 다음 장", INK),
         ("2", "패키지 목록", "npm install", "파트 1, 2", TEAL),
         ("3", "환경 변수", ".env.local", "파트 3", SLATE),
         ("4", "Node 버전", "nvm use", "파트 4", BROWN),
         ("5", "캐시와 포트", "rm -rf .next", "파트 4, 맨 마지막", BROWN)]
CXS = [L + 173 + i * 346 for i in range(5)]
CY = 380
o.append(path_svg(f"M{CXS[0]},{CY} L{CXS[-1]},{CY}", LINE, order=1, width=6, arrow=False, pid="route"))
st = [f'<div{STAGGER(1, 140)} style="position:absolute;left:{L}px;top:{CY - 52}px;width:1730px;height:320px">']
for (n, t, c, part, col), cx in zip(STOPS, CXS):
    st.append(f'<div style="position:absolute;left:{cx - 173 - L}px;top:0;width:346px;height:320px">'
              f'<div style="position:absolute;left:121px;top:0;width:104px;height:104px;border-radius:52px;background:{col};color:#FFFFFF;font-size:52px;font-weight:900;line-height:104px;text-align:center">{n}</div>'
              + p(f"position:absolute;left:0;top:140px;width:346px;text-align:center;font-size:34px;font-weight:700;color:{INK}", e(t))
              + p(f"position:absolute;left:0;top:204px;width:346px;text-align:center", code(c, col, 22))
              + p(f"position:absolute;left:0;top:262px;width:346px;text-align:center;font-size:24px;font-weight:700;color:{GRAY}", e(part)) + '</div>')
    if len(c) * 22 * CW + 24 > 346:
        WARN.append(f"big: stop code too wide {c}")
st.append('</div>')
o.append("".join(st))
o.append(f'<div{PATH(2, "route-dot", 1800)} style="position:absolute;left:{CXS[-1] - 20}px;top:{CY - 20 - 84}px;width:40px;height:40px;border-radius:20px;background:{KIM};border:4px solid #FFFFFF;box-shadow:0 4px 12px rgba(0,0,0,.25)"></div>')
o.append(path_svg(f"M{CXS[0]},{CY - 84} L{CXS[-1]},{CY - 84}", "rgba(0,0,0,0)", width=1, arrow=False, pid="route-dot"))
o.append(lab(L, 760, "1번에서 바뀐 파일 이름을 보고, 그 이름에 맞는 칸으로 가요.", INK, 34, order=2, at=DELAY(600)))
o.append(lab(L, 822, "앞에서 풀리면 뒤는 안 해도 돼요. 5번 캐시 지우기는 맨 마지막이에요.", SUB, 30, order=3))
W("big", o, "막혔을 때는 1번부터 5번까지 이 순서로 봐요. 1번에서 pull이 바꾼 파일 목록을 보면 나머지 중 어디로 갈지 정해져요. package.json이나 package-lock.json이 바뀌었으면 2번, .env.example이 바뀌었으면 3번, .nvmrc나 engines가 바뀌었으면 4번이에요. 5번 캐시 지우기는 효과가 있어 보여도 원인을 덮어 버려서 맨 마지막에 해요. 둘째 클릭에 파란 점이 1번에서 5번으로 지나가요. 이 순서가 그대로 오늘 자료의 순서예요.")

# =====================================================================
# read-pull
# =====================================================================
o = [sec("read-pull")] + head("들어가기", "pull 출력에서 바뀐 파일 목록부터 읽어요", INK)
rl = [("$", P, "git pull origin main"), ("o", "From https://github.com/kim/cafe-app"), ("o", " * branch            main       -> FETCH_HEAD"),
      ("o", "   1163601..49783e3  main       -> origin/main"), ("o", "Updating 1163601..49783e3"), ("o", "Fast-forward"),
      ("o", " app/page.tsx             |  3 +++"), ("o", " components/CartCount.tsx |  8 ++++++++"),
      ("o", " package-lock.json        | 36 +++++++++++++++++++++++++++++++++---"), ("o", " package.json             |  3 ++-"),
      ("o", " stores/cart-store.ts     | 11 +++++++++++"), ("o", " 5 files changed, 57 insertions(+), 4 deletions(-)")]
RY, RS = 200, 26
o.append(term(rl, L, RY, 1150, size=RS, tid="pull-term", where="read-pull"))
o.append(pen_box(1, int(tx(L, 0, RS)) - 8, ty(RY, 8, RS) + 2, int(26 * RS * CW) + 16, lh(RS) * 2 - 4, OR))
o.append(lab(1290, 210, "이 이름이 보이면", GRAY, 26))
watch = [("package.json", TEAL, "파트 1"), ("package-lock.json", ROSE, "파트 1, 2"), (".env.example", SLATE, "파트 3"), (".nvmrc", BROWN, "파트 4")]
data = [[f'<span style="font-family:{MONO};font-size:26px;font-weight:700;color:{c}">{e(n)}</span>', e(pt)] for n, c, pt in watch]
o += rows(1290, 254, 534, data, [(0, 340, ""), (350, 184, f"font-size:26px;font-weight:700;color:{SUB}")], 76, order_of=lambda i: 1, at_of=lambda i: DELAY(150 + i * 100), kind="rise")
o.append(lab(1290, 590, "나머지는 보통 코드 파일이라<br>설치나 설정이 필요 없어요.", SUB, 26, w=534, order=1, at=DELAY(600)))
RB = RY + theight(len(rl), RS) + 40
o.append(lab(L, RB, "출력이 지나갔으면 다른 명령보다 먼저 " + code("git diff --stat HEAD@{1}", INK, 26) + " 로 같은 목록을 다시 봐요", INK, 30, order=2, w=1728))
o.append(why("HEAD@{1}은 HEAD가 바로 전에 있던 자리예요. pull 바로 다음에 쳐야 pull 전의 main과 비교돼요.", order=2))
W("read-pull", o, "pull 출력의 아래쪽에 바뀐 파일 목록이 있어서 그것부터 읽어요. Fast-forward 아래 줄마다 파일 이름, 바뀐 줄 수, 더하기와 빼기 막대가 나와요. 여기서는 package.json과 package-lock.json이 보이니까 파트 1로 가면 돼요. 터미널을 지웠거나 출력이 길어서 지나갔으면 git diff --stat HEAD@{1}을 쳐요. HEAD@{1}은 HEAD가 바로 전에 있던 자리예요. pull 바로 다음이면 그 자리가 pull 전의 내 main이라 같은 목록이 나와요. 그사이에 checkout이나 commit을 했다면 번호가 하나씩 밀려서 엉뚱한 목록이 나오거나 아무것도 안 나와요. 그때는 git reflog에서 pull이라고 적힌 줄을 찾고, 그 번호와 바로 아래 번호를 비교해요. pull이 HEAD@{1}이면 git diff --stat HEAD@{2} HEAD@{1}이에요. 실습 5번에서 직접 봐요. 파일 하나를 자세히 보려면 git diff HEAD@{1} -- package.json처럼 뒤에 파일 이름을 붙여요. From 뒤의 GitHub 주소는 연습용 저장소 경로를 바꿔 적었고, 나머지 출력은 tools/demo.sh로 실제로 실행한 결과예요.")

# =====================================================================
# part 1: a teammate added a package
# =====================================================================
EB1 = "1. 패키지가 늘었을 때"
o = [sec("pkg-diff")] + head(EB1, "package.json에 zustand 한 줄이 늘었어요", TEAL)
dl = [("$", P, "git diff HEAD@{1} -- package.json"), ("d", "…"), ("o", '   "dependencies": {'), ("o", '     "next": "16.5.3",'),
      ("o", '     "react": "19.3.1",'), ("e", '-    "react-dom": "19.3.1"'), ("g", '+    "react-dom": "19.3.1",'),
      ("M", '+    "zustand": "^5.1.0"', 1, T_OK), ("o", "   },"), ("$", P, "ls node_modules/zustand"),
      ("e", "ls: cannot access 'node_modules/zustand': No such file or directory")]
DY, DS = 210, 26
o.append(term(dl, L, DY, 1150, size=DS, tid="diff-term", where="pkg-diff"))
o.append(underline(2, int(tx(L, 0, DS)), int(tx(L, 68, DS)), ty(DY, 10, DS) + lh(DS) - 4, RED))
# right: list and the real thing
AX, AW = 1300, 524
o.append(card(AX, 210, AW, 280, TEAL))
o.append(lab(AX + 28, 228, "package.json · 받을 목록", TEAL, 26))
for i, n in enumerate(["next", "react", "react-dom", "zustand"]):
    st_ = f"font-family:{MONO};font-size:26px;font-weight:700;color:{INK}"
    if n == "zustand":
        o.append(p(f"position:absolute;left:{AX + 16}px;top:{280 + i * 48}px;width:{AW - 32}px;height:44px;line-height:44px;padding-left:16px;box-sizing:border-box;{st_}",
                   f'<span{MARK(1)} style="display:block;background:{tint(TEAL, .16)};color:{TEAL};border-radius:8px;margin-left:-16px;padding-left:16px">zustand</span>'))
    else:
        o.append(p(f"position:absolute;left:{AX + 32}px;top:{280 + i * 48}px;line-height:44px;{st_}", n))
o.append(card(AX, 620, AW, 280, GRAY))
o.append(lab(AX + 28, 638, "node_modules · 실제 파일", SUB, 26))
for i, n in enumerate(["next/", "react/", "react-dom/"]):
    o.append(p(f"position:absolute;left:{AX + 32}px;top:{690 + i * 48}px;line-height:44px;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", n))
o.append(card(AX + 16, 690 + 3 * 48 + 2, AW - 32, 44, RED, attrs=bi("rise", 2), dashed=True))
o.append(lab(AX + 32, 690 + 3 * 48 + 4, "zustand/ 없음", RED, 24, order=2, mono=True))
o.append(path_svg(f"M{AX + 120},500 L{AX + 120},606", TEAL, order=3, width=5))
o.append(lab(AX + 150, 516, "npm install이<br>목록대로 받아요", TEAL, 24, order=3, w=360))
o.append(why("node_modules는 .gitignore에 있어서 pull로 오지 않아요. 목록만 오고, 받는 건 각자 해요.", order=3))
o.append(progress(1))
W("pkg-diff", o, "lee가 장바구니를 만들면서 zustand를 설치했고, 그 결과 package.json에 zustand 한 줄이 늘었어요. Next.js 16강에서 npm install zustand로 넣은 바로 그 패키지예요. package.json은 받을 패키지 목록이고, 실제 파일은 node_modules 폴더에 있어요. node_modules는 Next.js 2강에서 본 대로 .gitignore에 들어 있어서 GitHub에 안 올라가요. 그래서 pull로는 목록만 오고, kim의 node_modules에는 zustand가 없어요. 첫 클릭에 늘어난 줄과 목록의 zustand가 같은 색으로 칠해져요. 둘째 클릭에 ls 결과로 정말 없다는 걸 확인해요. react-dom 줄은 끝에 쉼표가 붙어서 바뀐 것으로 나와요. diff 앞부분은 …로 줄였고, 출력은 tools/demo.sh로 실제로 실행한 결과예요.", ("pkg", "패키지가 늘었을 때"))

# ---------- pkg-error ----------
o = [sec("pkg-error")] + head(EB1, "Can't resolve 'zustand'는 그 패키지가 없다는 뜻이에요", TEAL)
el = [("$", P, "npm run dev"), ("o", "▲ Next.js 16.5.3 (Turbopack)"), ("o", "- Local:         http://localhost:3000"), ("o", "✓ Ready in 367ms"), ("d", "…"),
      ("e", "⨯ ./stores/cart-store.ts:1:1"), ("S", "Error: Module not found: Can't resolve 'zustand'", "e", [("Can't resolve 'zustand'", 1, RED_T, "box")]),
      ("o", '> 1 | import { create } from "zustand";'), ("d", "…"), ("o", "Import traces:"), ("o", "  Client Component Browser:"),
      ("o", "    ./stores/cart-store.ts [Client Component Browser]"), ("o", "    ./components/CartCount.tsx [Client Component Browser]"),
      ("o", "    ./components/CartCount.tsx [Server Component]"), ("o", "    ./app/page.tsx [Server Component]"), ("d", "…"),
      ("S", " GET / 500 in 1000ms (next.js: 891ms, application-code: 109ms)", "o", [("500", 3, RED_T, "box")])]
EY, ES = 200, 24
o.append(term(el, L, EY, 1120, size=ES, tid="err-term", where="pkg-error"))
LX = 1290
x0, y0, w0, h0 = span_box(EY, L, ES, 6, 25, 23)
o.append(lead(LX - 12, y0 + h0 // 2, x0 + w0 + 24, y0 + h0 // 2, RED, order=1))
o.append(lab(LX, y0 - 4, "없는 패키지 이름", RED, 30, order=1, at=DELAY(200)))
x1, y1 = int(tx(L, 0, ES)) - 8, ty(EY, 11, ES) + 2
o.append(pen_box(2, x1, y1, int(55 * ES * CW) + 16, lh(ES) * 4 - 4, OR))
o.append(lead(LX - 12, y1 + lh(ES) * 2, x1 + int(55 * ES * CW) + 24, y1 + lh(ES) * 2, OR, order=2))
o.append(lab(LX, y1 + lh(ES) * 2 - 40, "어느 파일에서<br>불렀는지", OR, 30, order=2, w=520, at=DELAY(200)))
x2, y2, w2, h2 = span_box(EY, L, ES, 16, 0, 63)
o.append(lead(LX - 12, y2 + h2 // 2, x2 + w2 + 24, y2 + h2 // 2, RED, order=3))
o.append(lab(LX, y2 - 4, "그래서 화면은 500 에러", RED, 30, order=3, at=DELAY(200)))
W("pkg-error", o, "Module not found: Can't resolve '이름'은 코드가 부르는 패키지가 node_modules에 없다는 뜻이에요. 첫 클릭에 따옴표 안의 zustand를 짚어요. 이름이 우리가 만든 파일(./로 시작)이 아니고 패키지 이름이면 npm install을 떠올려요. 둘째 클릭의 Import traces는 그 패키지를 어느 파일이 불렀는지 거꾸로 따라 올라간 길이에요. lee가 만든 stores/cart-store.ts와 CartCount.tsx를 거쳐 app/page.tsx까지 이어져요. 셋째 클릭은 그 결과 브라우저가 받은 500이에요. 개발 서버 자체는 Ready까지 떠서, 에러는 페이지를 열 때 나와요. 실제로는 같은 Import traces가 Client Component SSR로 한 번 더 나와요. " + META_CUT)

# ---------- pkg-install (the warnings folded, the last lines whole) ----------
o = [sec("pkg-install")] + head(EB1, "npm install로 목록에 있는 패키지를 받아요", TEAL)
ib = real_block("npm install", 1)
NW = sum(1 for x in ib if x.startswith("npm warn"))
kw = max(i for i, x in enumerate(ib) if x.startswith("npm warn"))
il = ([("$", P, "npm install")] + [("d", x) for x in ib[:3]] + [("d", "…"), ("d", ib[kw])]
      + [("g" if x.startswith("added") else "o", x) for x in ib[kw + 1:]])
IS, IY = 20, 196
o.append(term(il, L, IY, 1728, size=IS, tid="inst-term", where="pkg-install"))
o.append(lab(int(tx(L, 12, IS)), ty(IY, 4, IS) - 2, f"npm warn 줄이 {NW - 4}줄 더 있어요", T_DIM, 22, weight=400))
k = next(i for i, l in enumerate(il) if l[1].startswith("added"))
ay = ty(IY, k, IS)
o.append(ring(1, int(tx(L, 0, IS)) - 8, ay, int(len(il[k][1]) * IS * CW) + 16, lh(IS), GR))
o.append(lab(L + 1060, ay - 4, "← 1개 받았어요", GR, 28, order=1, at=DELAY(250)))
IB = IY + theight(len(il), IS)
o.append(lab(L, IB + 26, f"npm warn {NW}줄은 경고예요. 설치를 멈추지 않아요. 맨 아래 added 줄을 봐요.", INK, 30, order=1, at=DELAY(400)))
dv = [("$", P, "npm run dev"), ("d", "…"), ("g", " GET / 200 in 346ms (next.js: 180ms, application-code: 166ms)")]
DVY = IB + 96
o.append(term(dv, L, DVY, 1100, size=26, tid="dev-ok", attrs=bi("rise", 2), where="pkg-install"))
o.append(lab(L + 1140, DVY + 96, "500이 200으로 바뀌었어요", GR, 30, order=2, at=DELAY(200)))
W("pkg-install", o, f"npm install은 package.json 목록에 있는데 node_modules에 없는 패키지를 받아요. 패키지 이름을 안 붙이고 그냥 npm install만 쳐요. 실제 출력은 npm warn 줄이 {NW}줄이나 이어져서 화면을 한참 내려가야 끝이 보여요. 이 경고는 create-next-app이 넣은 eslint 설정끼리 버전 조건이 안 맞는다는 뜻이에요. 경고라서 설치는 계속되고, 이번 문제와는 상관없어요. 첫 클릭에 맨 아래 added 1 package를 짚어요. zustand를 받았다는 뜻이에요. 둘째 클릭에서 다시 npm run dev를 켜면 GET / 200이 나와요. 개발 서버가 켜져 있었다면 Ctrl+C로 끄고 다시 켜요. npm warn 줄은 앞 세 줄과 마지막 줄만 남기고 …로 줄였고, 나머지는 tools/demo.sh로 실제로 실행한 결과 그대로예요.")

# ---------- npm ci ----------
o = [sec("npm-ci")] + head(EB1, "npm ci는 lock 파일대로 처음부터 다시 깔아요", TEAL)
CS = 24
ll = [("$", P, "npm install"), ("d", "…"), ("g", "added 1 package, and audited 351 packages in 983ms")]
rl2 = [("$", P, "npm ci"), ("d", "…"), ("g", "added 350 packages, and audited 351 packages in 11s", COUNT(1, 1400))]
o.append(lab(L, 204, "npm install · 없는 것만", TEAL, 28))
o.append(term(ll, L, 250, 840, size=CS, tid="t-left", where="npm-ci"))
o.append(lab(984, 204, "npm ci · 지우고 전부 다시", OR, 28, order=1))
o.append(term(rl2, 984, 250, 840, size=CS, tid="t-right", attrs=bi("rise", 1), where="npm-ci"))
TY0 = 250 + theight(3, CS) + 56
cmp_ = [("package-lock.json", "필요하면 고쳐요", "절대 안 고쳐요"),
        ("lock과 package.json이 다르면", "lock을 맞춰 고쳐요", "에러를 내고 멈춰요"),
        ("node_modules", "있는 건 두고 더해요", "지우고 새로 깔아요"),
        ("이럴 때 써요", "패키지를 넣을 때, 평소", "lock 그대로 깨끗하게 깔 때")]
data = [[f'<span style="font-size:28px;font-weight:700;color:{SUB}">{e(a)}</span>', e(b), e(c)] for a, b, c in cmp_]
o += rows(L, TY0, 1728, data, [(0, 470, ""), (480, 400, f"font-size:30px;font-weight:700;color:{TEAL}"), (888, 840, f"font-size:30px;font-weight:700;color:{OR}")],
          84, order_of=lambda i: 2, at_of=lambda i: DELAY(i * 120), kind="rise")
o.append(why("ci는 clean install(깨끗한 설치)이라, lock에 적힌 버전 그대로 모두 같은 걸 깔아요.", order=3))
W("npm-ci", o, "npm ci는 node_modules를 지우고 package-lock.json에 적힌 그대로 처음부터 다시 깔아요. 같은 cafe-app에서 npm install은 1개만 받았지만 npm ci는 350개를 전부 다시 받았어요. 그래서 시간이 더 걸려요. npm 문서에 따르면 npm ci는 lock 파일이 꼭 있어야 하고, package.json이나 lock을 절대 고치지 않아요. lock과 package.json이 안 맞으면 고치지 않고 에러로 멈춰요. 그 에러는 다음 장에서 봐요. 평소 pull 뒤에는 npm install이면 충분해요. node_modules가 이상하게 꼬인 것 같을 때 npm ci로 lock대로 다시 깔면 깔끔해요. ci는 npm 도움말의 별명 clean-install에서 온 이름이에요. " + META_CUT)

# ---------- ci-sync ----------
o = [sec("ci-sync")] + head(EB1, "package.json만 바뀌고 lock이 그대로면 npm ci가 멈춰요", TEAL)
o.append(lab(L, 196, "누군가 package.json에 dayjs를 손으로 적고, package-lock.json은 안 고쳤어요.", SUB, 28))
sl = [("$", P, "npm ci"), ("d", "…"), ("e", "npm error code EUSAGE"),
      ("e", "npm error `npm ci` can only install packages when your package.json"),
      ("e", "  and package-lock.json or npm-shrinkwrap.json are in sync. Please update"),
      ("e", "  your lock file with `npm install` before continuing."),
      ("S", "npm error Missing: dayjs@1.11.23 from lock file", "e", [("Missing: dayjs@1.11.23 from lock file", 1, RED_T, "box")]), ("d", "…"),
      ("$", P, "npm install"), ("d", "…"), ("g", "added 1 package, and audited 352 packages in 1s"),
      ("$", P, "git status --short"), ("o", " M package-lock.json"), ("o", " M package.json")]
SY, SS = 256, 24
o.append(term(sl, L, SY, 1300, size=SS, tid="sync-term", where="ci-sync"))
SX = 1440
xs, ys, ws, hs = span_box(SY, L, SS, 6, 10, 38)
o.append(lab(SX, ys - 4, "lock에 없는 패키지", RED, 30, order=1, w=380))
o.append(lspot(2, L, SY, 1300, theight(len(sl), SS), ty(SY, 8, SS), lh(SS) * 3, bg=T_BG, bar=GR))
o.append(lab(SX, ty(SY, 8, SS), "npm install이<br>lock을 고쳐요", GR, 30, order=2, w=380))
o.append(lspot(3, L, SY, 1300, theight(len(sl), SS), ty(SY, 11, SS), lh(SS) * 3, bg=T_BG, bar=OR))
o.append(lab(SX, ty(SY, 11, SS), "두 파일을 같이<br>add, commit 해요", OR, 30, order=3, w=380))
o.append(lspot_off(4))
W("ci-sync", o, "package.json과 package-lock.json이 서로 다르면 npm ci는 고치지 않고 멈춰요. 이 장면은 package.json에 dayjs를 손으로 적기만 하고 npm install은 안 한 상태예요. 첫 클릭의 Missing 줄이 lock 파일에 dayjs가 없다는 뜻이에요. 적은 버전은 ^1.11.20인데 Missing에는 지금 받을 수 있는 1.11.23이 나와요. 에러 문장도 npm install로 lock을 고치라고 알려 줘요. npm install을 치면 lock이 package.json에 맞춰 고쳐지고, git status에 두 파일이 같이 바뀐 것으로 나와요. 그래서 패키지는 손으로 적지 말고 npm install 패키지이름으로 넣고, 두 파일을 같이 커밋해요. 에러 문장은 한 줄로 길게 나오는 것을 화면 폭에 맞춰 세 줄로 나눴고, npm help 안내 줄은 …로 줄였어요. 출력은 tools/demo.sh로 실제로 실행한 결과예요.")

# =====================================================================
# part 2: package-lock.json conflict
# =====================================================================
EB2 = "2. package-lock.json 충돌"
o = [sec("lock-diverge")] + head(EB2, "둘 다 커밋했으면 pull이 먼저 이 말로 멈출 수 있어요", ROSE)
o.append(lab(L, 196, f'<span style="color:{KIM}">kim</span>은 feature/open-date에서 dayjs를 넣었어요. 그사이 <span style="color:{LEE}">lee</span>가 TanStack Query를 넣은 PR이 main에 합쳐졌어요.', SUB, 28))
gl = [("$", P, "git pull origin main"), ("o", "From https://github.com/kim/cafe-app"), ("d", "…"),
      ("o", "hint: You have divergent branches and need to specify how to reconcile them."), ("d", "…"),
      ("o", "hint:   git config pull.rebase false  # merge"), ("d", "…"),
      ("S", "fatal: Need to specify how to reconcile divergent branches.", "e", [("fatal: Need to specify how to reconcile divergent branches.", 1, RED_T, "box")]),
      ("$", P, "git config --global pull.rebase false"), ("$", P, "git pull origin main"), ("d", "…"),
      ("e", "CONFLICT (content): Merge conflict in package-lock.json")]
GY, GS = 256, 24
o.append(term(gl, L, GY, 1300, size=GS, tid="div-term", where="lock-diverge"))
GX = 1440
xg, yg, wg, hg = span_box(GY, L, GS, 7, 0, 59)
o.append(lab(GX, yg - 24, "pull 방식을 안 정했어요", RED, 30, order=1, w=380))
o.append(run(2, L + 8, ty(GY, 8, GS), 1284, lh(GS)))
o.append(lab(GX, ty(GY, 8, GS) + 8, "7강의 설정을 한 번만 해요", GR, 30, order=2, w=380))
o.append(run(3, L + 8, ty(GY, 9, GS), 1284, lh(GS)))
o.append(run_off(4))
xc, yc, wc, hc = span_box(GY, L, GS, 11, 0, 55)
o.append(pen_box(4, xc, yc, wc, hc, ROSE))
o.append(lab(GX, yc - 4, "다음 장에서 풀어요", ROSE, 30, order=4))
o.append(progress(2))
W("lock-diverge", o, "kim은 자기 이름표 feature/open-date에서 일하는 중이에요. 그사이 lee의 PR이 합쳐져서 main이 앞서갔어요. 내 PR을 올리기 전에 그 main을 내 이름표로 받아 충돌을 여기서 풀어요. 13강에서 main을 막아 두었으니 main에서 풀면 올릴 수가 없어요. 이렇게 둘 다 커밋한 상태에서 pull하면 git이 합치는 방법을 먼저 물어볼 수 있어요. 이 출력은 pull.rebase 설정이 없는 컴퓨터에서 나와요. 7강에서 git config --global pull.rebase false를 한 번 해 두었다면 이 장면은 건너뛰어요. 새 컴퓨터나 새 계정이면 다시 나올 수 있어요. 설정 명령은 출력이 없어요. 다시 pull하면 이번에는 merge로 합치려다가 CONFLICT가 나요. kim의 dayjs와 lee의 TanStack Query가 package.json의 같은 자리에 들어갔기 때문이에요. hint 줄 일부는 …로 줄였고, 출력은 tools/demo.sh로 실제로 실행한 결과예요.", ("lock", "package-lock.json 충돌"))

# ---------- lock-conflict ----------
o = [sec("lock-conflict")] + head(EB2, "package.json과 package-lock.json이 둘 다 충돌했어요", ROSE)
cl_ = [("$", P, "git pull origin main"), ("d", "…"), ("o", "Auto-merging package-lock.json"), ("e", "CONFLICT (content): Merge conflict in package-lock.json"),
       ("o", "Auto-merging package.json"), ("e", "CONFLICT (content): Merge conflict in package.json"),
       ("o", "Automatic merge failed; fix conflicts and then commit the result."), ("$", P, "git status"), ("d", "…"),
       ("o", "Unmerged paths:"), ("o", '  (use "git add <file>..." to mark resolution)'), ("e", "\tboth modified:   package-lock.json"), ("e", "\tboth modified:   package.json")]
KY, KS = 196, 24
o.append(term(cl_, L, KY, 1260, size=KS, tid="cf-term", where="lock-conflict"))
xb, yb = int(tx(L, 0, KS)) - 8, ty(KY, 11, KS) + 2
o.append(pen_box(1, xb, yb, int(38 * KS * CW) + 16, lh(KS) * 2 - 4, ROSE))
o.append(lab(1400, yb - 6, "두 파일 다<br>충돌 표시가 들어갔어요", ROSE, 30, order=1, w=420))
jl = [("$", P, "npm run dev"), ("e", "npm error code EJSONPARSE"), ("e", "npm error JSON.parse Note: package.json must be actual JSON, not just JavaScript.")]
JY = KY + theight(len(cl_), KS) + 28
o.append(term(jl, L, JY, 1260, size=KS, tid="json-term", attrs=bi("rise", 2), where="lock-conflict"))
o.append(lab(1400, JY + 40, "표시가 남은 package.json은<br>npm이 못 읽어요", RED, 30, order=2, w=420, at=DELAY(200)))
W("lock-conflict", o, "둘 다 패키지를 넣으면 package.json과 package-lock.json이 같은 자리에서 충돌해요. git status의 Unmerged paths에 두 파일이 both modified로 나와요. lee가 새로 만든 components/QueryProvider.tsx는 충돌 없이 들어와서 Changes to be committed에 있어요. 이 상태로 npm run dev를 치면 npm이 package.json을 JSON으로 못 읽어서 EJSONPARSE가 나요. 충돌을 풀기 전에는 개발 서버도 못 켜요. 여기서도 kim은 feature/open-date에 있어요. 7강에서 본 대로 git merge --abort로 pull 전으로 돌아갈 수도 있지만, 이번엔 풀어 볼게요. git status의 앞뒤 안내 줄과 EJSONPARSE의 긴 줄은 …로 줄였고, 출력은 tools/demo.sh로 실제로 실행한 결과예요.")

# ---------- lock-markers ----------
o = [sec("lock-markers")] + head(EB2, "package.json은 읽고 고치지만, lock은 손으로 안 고쳐요", ROSE)
HSH = "3e13b0600d65f358bea91e26c6333aeda9166c61"
pj = [('  "dependencies": {', ""), ("<<<<<<< HEAD", "c"), ('    "dayjs": "^1.11.23",', "k"), ("=======", "c"),
      ('    "@tanstack/react-query": "^5.108.7",', "l"), (">>>>>>> " + HSH, "c"), ('    "next": "16.5.3",', "")]
for t, _ in pj[1:6]:
    if t not in REAL:
        WARN.append(f"lock-markers: {t} not in output")
ES2 = 22
html_pj, hpj = editor(pj, L, 210, 860, "package.json", size=ES2, tid="ed-pj", start=11)
o.append(html_pj)
# paired colors: kim's side and lee's side
o.append(f'<div{MARK(1)} style="position:absolute;left:{L}px;top:{ed_y(210, 2, ES2)}px;width:8px;height:{lh(ES2)}px;background:{KIM}"></div>')
o.append(lab(L + 600, ed_y(210, 2, ES2) - 2, "kim(내 것)", KIM, 24, order=1))
o.append(f'<div{MARK(2)} style="position:absolute;left:{L}px;top:{ed_y(210, 4, ES2)}px;width:8px;height:{lh(ES2)}px;background:{LEE}"></div>')
o.append(lab(L + 640, ed_y(210, 4, ES2) - 2, "lee(들어온 것)", LEE, 24, order=2))
lk = [('      "name": "cafe-app",', ""), ('      "version": "0.1.0",', ""), ('      "dependencies": {', ""), ("<<<<<<< HEAD", "c"),
      ('        "dayjs": "^1.11.23",', "k"), ("=======", "c"), ('        "@tanstack/react-query": "^5.108.7",', "l"), (">>>>>>> " + HSH, "c"),
      ('        "next": "16.5.3",', ""), ("        …", "")]
for t, _ in lk[:9]:
    if t not in REAL:
        WARN.append(f"lock-markers: lock line {t!r} not in output")
html_lk, hlk = editor(lk, 1000, 210, 824, "package-lock.json", size=ES2, tid="ed-lk", start=8, attrs=bi("rise", 3))
o.append(html_lk)
o.append(f'<div{bi("rise", 3)} style="position:absolute;left:1040px;top:{210 + hlk + 24}px;width:784px;font-size:28px;font-weight:700;line-height:1.4;color:{RED}">'
         'npm이 만든 파일이에요. 패키지마다 정확한 버전과 위치가 수백 개 들어 있어서 손으로 맞추기 어려워요.</div>')
o.append(lab(L, 210 + hpj + 30, "7강에서 본 표시 그대로예요.", INK, 30, order=1, at=DELAY(300)))
o.append(lab(L, 210 + hpj + 80, e("<<<<<<< 아래가 내 것, ======= 아래가 들어온 것이에요."), SUB, 28, order=2, w=860))
o.append(why("lock은 npm이 package.json을 보고 만드는 결과물이라, 원본을 고친 뒤 npm이 다시 쓰게 해요.", order=3))
W("lock-markers", o, "package.json의 충돌은 사람이 읽고 고칠 수 있지만, package-lock.json은 고치지 않고 npm이 다시 만들게 해요. 왼쪽 package.json은 7강에서 본 충돌 표시와 같아요. HEAD 쪽이 kim이 넣은 dayjs, 아래쪽이 lee가 넣은 TanStack Query예요. 둘 다 필요한 패키지라서 두 줄을 다 남기면 돼요. 오른쪽 package-lock.json도 지금은 충돌이 한 곳뿐이라 쉬워 보여요. 하지만 lock에는 패키지마다 정확한 버전, 받을 주소, 검사값이 들어 있고, 손으로 맞추면 어긋나기 쉬워요. 그래서 원본인 package.json만 고치고 lock은 npm install로 다시 만들어요. 두 편집기는 tools/demo.sh로 실제로 실행한 결과에서 sed로 본 줄을 그대로 옮겼어요.")

# ---------- lock-fix ----------
o = [sec("lock-fix")] + head(EB2, "package.json은 두 줄 다 남기고, lock은 다시 만들어요", ROSE)
MS = 22
row_st = f"height:{lh(MS)}px;font-size:{MS}px;line-height:{lh(MS)}px;white-space:pre;color:{INK}"
DJ, TQ, NX = '    "dayjs": "^1.11.23",', '    "@tanstack/react-query": "^5.108.7",', '    "next": "16.5.3",'
fa = [p(row_st + f";color:{RED};font-weight:700", tok("m1", "&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD")),
      p(row_st + f";color:{KIM};font-weight:700", tok("dj", e(DJ))),
      p(row_st + f";color:{RED};font-weight:700", tok("m2", "=======")),
      p(row_st + f";color:{LEE};font-weight:700", tok("tq", e(TQ))),
      p(row_st + f";color:{RED};font-weight:700", tok("m3", "&gt;&gt;&gt;&gt;&gt;&gt;&gt; " + HSH[:7] + "…")),
      p(row_st, tok("nx", e(NX)))]
fb = [p(row_st + f";color:{LEE};font-weight:700", tok("tq", e(TQ))),
      p(row_st + f";color:{KIM};font-weight:700", tok("dj", e(DJ))),
      p(row_st, tok("nx", e(NX)))]
for t in ('    "@tanstack/react-query": "^5.108.7",', '    "dayjs": "^1.11.23",'):
    if t not in REAL:
        WARN.append("lock-fix: resolved line not in output")
ha, h_a = editor(None, L, 196, 760, "package.json (고치기 전)", size=MS, tid="pj-a", attrs=MORPH_FROM(), inner=fa)
hb, h_b = editor(None, L, 196, 760, "package.json (고친 뒤)", size=MS, tid="pj-b", attrs=MORPH(1, "pj-a"), inner=fb, extra=f"height:{h_a}px;")
o += [ha, hb]
o.append(lab(900, 214, "표시 세 줄을 지우고<br>두 패키지를 다 남겨요", ROSE, 28, order=1, w=420, at=DELAY(400)))
o.append(f'<div style="position:absolute;left:1380px;top:200px;width:444px;height:200px;box-sizing:border-box;border:2px solid {LINE};border-radius:16px;background:{CARD}">'
         + p(f"position:absolute;left:24px;top:18px;font-size:24px;font-weight:700;color:{SUB}", "lock 안의 dayjs")
         + f'<p id="cnt" data-start="0" style="position:absolute;left:24px;top:60px;font-family:{MONO};font-size:84px;font-weight:700;line-height:1.2;color:{ROSE}">1</p>'
         + p(f"position:absolute;left:{24 + round(84 * CW) + 14}px;top:104px;font-size:30px;font-weight:700;color:{GRAY}", "곳") + '</div>')
o.append(text(3, "cnt", "1"))
fl = [("$", P, "git restore --theirs package-lock.json"), ("$", P, "npm install"), ("d", "…"),
      ("g", "added 2 packages, and audited 354 packages in 942ms"), ("$", P, "git add package.json package-lock.json"),
      ("$", P, 'git commit -m "fix: package-lock.json 충돌 해결"'), ("o", "[feature/open-date d5c3714] fix: package-lock.json 충돌 해결"),
      ("$", P, "git push origin feature/open-date"), ("o", "To https://github.com/kim/cafe-app.git"), ("o", " * [new branch]      feature/open-date -> feature/open-date")]
FY, FS = 500, 22
o.append(term(fl, L, FY, 1100, size=FS, tid="fix-term", where="lock-fix"))
o.append(run(2, L + 8, ty(FY, 0, FS), 1084, lh(FS)))
o.append(lab(1240, ty(FY, 0, FS) - 6, "lock은 들어온 쪽(lee) 것으로", LEE, 28, order=2, at=DELAY(200)))
o.append(run(3, L + 8, ty(FY, 1, FS), 1084, lh(FS) * 3))
o.append(lab(1240, ty(FY, 1, FS) + 10, "package.json을 보고<br>kim의 dayjs를 채워 넣어요", ROSE, 28, order=3, w=560, at=DELAY(200)))
o.append(run(4, L + 8, ty(FY, 4, FS), 1084, lh(FS) * 6))
o.append(lab(1240, ty(FY, 5, FS), "두 파일을 같이 올리고<br>main에는 PR로 합쳐요", INK, 28, order=4, w=560, at=DELAY(200)))
o.append(run_off(5))
o.append(why("restore는 8강에서 배웠고, --theirs는 충돌 난 파일을 들어온 쪽 내용으로 되돌려요.", order=2))
W("lock-fix", o, "package.json은 두 줄을 다 남기고, package-lock.json은 한쪽을 고른 뒤 npm install로 다시 만들어요. 첫 클릭에 충돌 표시 세 줄이 빠지고 두 패키지가 남아요. 줄 순서는 npm처럼 알파벳 순서로 맞췄어요. 둘째 클릭의 git restore --theirs는 8강에서 배운 restore에 들어온 쪽(theirs)을 고르는 옵션을 붙인 거예요. 이 순간 lock에는 lee의 TanStack Query만 있고 kim의 dayjs는 없어요. 셋째 클릭에 npm install이 package.json을 보고 dayjs를 lock에 다시 채워요. 오른쪽 숫자는 grep -c로 lock 안의 dayjs 항목을 센 실제 값이에요. 고치기 전 편집기의 긴 해시는 앞 7자리만 적었어요. 마지막으로 두 파일을 add하고 7강에서 본 fix: 형식으로 커밋한 뒤 내 이름표 feature/open-date를 push해요. main은 13강에서 막아 두었으니 PR을 열어 합쳐요. 출력은 tools/demo.sh로 실제로 실행한 결과예요.")

# =====================================================================
# part 3: .env.example
# =====================================================================
EB3 = "3. 환경 변수가 늘었을 때"
o = [sec("env-pull")] + head(EB3, ".env.example이 새로 왔는데 내 .env.local은 없어요", SLATE)
vl = [("$", P, "git pull origin main"), ("d", "…"), ("o", " .env.example  |  1 +"), ("o", " .gitignore    |  2 ++"), ("d", "…"),
      ("$", P, "git diff HEAD@{1} -- .env.example"), ("d", "…"), ("S", "+MENU_API_URL=http://localhost:8000", "g", [("+MENU_API_URL=http://localhost:8000", 1, "#8F9BEA", "box")]),
      ("$", P, "ls -a"), ("d", "…"), ("o", ".env.example"), ("o", ".git"), ("o", ".gitignore"), ("o", ".next")]
VY, VS = 200, 24
o.append(term(vl, L, VY, 1000, size=VS, tid="env-term", where="env-pull"))
xl, yl = int(tx(L, 0, VS)) - 8, ty(VY, 10, VS) + 2
o.append(pen_box(2, xl, yl, int(13 * VS * CW) + 16, lh(VS) * 4 - 4, RED))
o.append(lab(xl + int(13 * VS * CW) + 40, yl + lh(VS) - 4, "← .env.local이 없어요", T_ERR, 30, order=2))
NX_ = 1180
c1h = 190
o.append(f'<div{bi("rise", 3)} style="position:absolute;left:{NX_}px;top:210px;width:644px;height:{c1h}px;box-sizing:border-box;border:2px solid {tint(SLATE, .5)};border-radius:16px;background:{CARD};padding:22px 28px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SLATE}", ".env.example")
         + p(f"font-size:24px;font-weight:700;color:{SUB};margin-top:6px", "GitHub에 올라가요 · 이름과 예시 값")
         + p(f"font-family:{MONO};font-size:24px;color:{INK};margin-top:18px;white-space:nowrap", "MENU_API_URL=http://localhost:8000") + '</div>')
o.append(path_svg(f"M{NX_ + 322},{210 + c1h + 12} L{NX_ + 322},{210 + c1h + 112}", SLATE, order=3, width=5))
o.append(lab(NX_ + 352, 210 + c1h + 40, "복사해서 값을 채워요", SLATE, 26, order=3))
o.append(f'<div{bi("rise", 3)} style="position:absolute;left:{NX_}px;top:{210 + c1h + 126}px;width:644px;height:{c1h}px;box-sizing:border-box;border:3px dashed {RED};border-radius:16px;padding:22px 28px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{RED}", ".env.local")
         + p(f"font-size:24px;font-weight:700;color:{SUB};margin-top:6px", "내 컴퓨터에만 · 진짜 값 · git이 무시해요")
         + p(f"font-size:24px;font-weight:700;color:{RED};margin-top:18px", "아직 없어요") + '</div>')
o.append(progress(3))
W("env-pull", o, "pull로 .env.example이 새로 왔거나 줄이 늘었으면, 내 .env.local에도 같은 이름의 값이 있어야 해요. park이 메뉴를 메뉴 서버에서 받도록 바꾸면서 MENU_API_URL을 쓰기 시작했어요. Next.js 9강에서 본 대로 진짜 값은 .env.local에 두고, GitHub에는 이름과 예시 값만 적은 .env.example을 올려요. .gitignore가 2줄 늘어난 것도 .env.example만 올라가게 하는 !.env.example 줄 때문이에요. 둘째 클릭에 ls -a 결과를 보면 .env.example은 왔지만 .env.local은 없어요. .env.local은 git이 무시해서 pull로 절대 오지 않아요. 진짜 비밀 값을 팀원에게 받는 방법은 17강(API 키와 환경 변수 관리)에서 다뤄요. pull 출력과 ls -a의 일부 줄은 …로 줄였고, 출력은 tools/demo.sh로 실제로 실행한 결과예요.", ("env", "환경 변수가 늘었을 때"))

# ---------- env-error ----------
o = [sec("env-error")] + head(EB3, "값이 없으면 주소 자리에 undefined가 그대로 들어가요", SLATE)
mt = [("export async function getMenus(): Promise<Menu[]> {", ""), ('  "use cache";', ""),
      ("  const res = await fetch(`${process.env.MENU_API_URL}/api/menus.json`);", ""), ("  return res.json();", ""), ("}", "")]
MY, MS2 = 196, 24
hm, hmh = editor(mt, L, MY, 1200, "data/menus.ts", size=MS2, tid="ed-menus", start=3)
o.append(hm.replace("${process.env.MENU_API_URL}", hspan("${process.env.MENU_API_URL}", 1, SLATE, "ul"), 1))
c_env = mt[2][0].index("${")
ux1 = ed_x(L, c_env, MS2)
ux2 = ed_x(L, c_env + len("${process.env.MENU_API_URL}"), MS2)
uy = ed_y(MY, 2, MS2) + lh(MS2) - 4
o.append(lab(1320, ed_y(MY, 2, MS2) - 6, ".env.local의 값이<br>들어갈 자리", SLATE, 28, order=1, w=500))
nl = [("$", P, "npm run dev"), ("d", "…"), ("e", "⨯ Error [TypeError]: Failed to parse URL from undefined/api/menus.json"), ("d", "…"),
      ("o", " GET / 500 in 528ms (next.js: 225ms, application-code: 304ms)"), ("e", "⨯ TypeError: Failed to parse URL from undefined/api/menus.json"),
      ("d", "…"), ("o", "    code: 'ERR_INVALID_URL',"), ("S", "    input: 'undefined/api/menus.json'", "o", [("'undefined/api/menus.json'", 2, RED_T, "ul")])]
NY, NS = MY + hmh + 40, 24
o.append(term(nl, L, NY, 1180, size=NS, tid="url-term", where="env-error"))
c_u = nl[8][1].index("undefined")
xu, yu, wu, hu = span_box(NY, L, NS, 8, c_u, 9)
# from the code to the output, around the long error lines: down the gap, along the terminal's empty right side, then in
um, gy, rx = int((ux1 + ux2) / 2), MY + hmh + 20, L + 1180 - 56
ex, ey = int(tx(L, len(nl[8][1]), NS)) + 28, yu + hu // 2
o.append(path_svg(f"M{um},{uy + 12} L{um},{gy - 16} Q{um},{gy} {um + 16},{gy} L{rx - 16},{gy} Q{rx},{gy} {rx},{gy + 16} "
                  f"L{rx},{ey - 16} Q{rx},{ey} {rx - 16},{ey} L{ex},{ey}", RED_T, order=2, width=4))
o.append(lab(1320, yu - 46, "값이 없으니<br>undefined가 됐어요", RED, 28, order=2, w=500, at=DELAY(300)))
o.append(lab(1320, NY + 60, "Next.js 9강에서 본<br>바로 그 에러예요", SUB, 28, order=3, w=500))
W("env-error", o, "환경 변수 값이 없으면 process.env.MENU_API_URL이 undefined가 되고, 그 글자가 주소 자리에 그대로 들어가요. 위 코드는 park이 올린 data/menus.ts예요. 메뉴 서버 주소 앞부분을 .env.local의 MENU_API_URL에서 읽어요. 첫 클릭에 그 자리를 짚고, 둘째 클릭에 아래 에러의 undefined/api/menus.json과 이어요. 그래서 Failed to parse URL, 주소를 읽을 수 없다는 에러가 나요. Next.js 9강에서 .env.local을 만들기 전에 본 에러와 같아요. 패키지 에러처럼 개발 서버는 뜨고, 페이지를 열 때 에러가 나요. 코드의 \"use cache\" 줄은 Next.js 16.5.3 기본 설정에서 메뉴 응답을 캐시해 두라는 표시예요. 같은 에러가 되풀이되는 줄과 위치 정보 줄은 …로 줄였어요. 출력은 tools/demo.sh로 실제로 실행한 결과예요.")

# ---------- env-fix ----------
o = [sec("env-fix")] + head(EB3, ".env.example을 복사해 값을 채우면 메뉴가 다시 나와요", SLATE)
cpl = [("$", P, "cp .env.example .env.local"), ("$", P, "cat .env.local"), ("o", "MENU_API_URL=http://localhost:8000")]
o.append(term(cpl, L, 200, 780, size=24, tid="cp-term", title="새 터미널", where="env-fix"))
rel = [("d", "…"), ("o", "  Reload env: .env.local"), ("g", " GET / 200 in 143ms (next.js: 41ms, application-code: 102ms)")]
o.append(term(rel, 904, 200, 920, size=22, tid="reload-term", title="켜 둔 npm run dev", attrs=bi("rise", 1), where="env-fix", h=theight(3, 24)))
o.append(underline(1, int(tx(904, 2, 22)), int(tx(904, 24, 22)), ty(200, 1, 22) + lh(22) - 4, SLATE))
rsl = [("$", P, "npm run dev"), ("o", "▲ Next.js 16.5.3 (Turbopack)"), ("o", "- Local:         http://localhost:3000"),
       ("o", "- Environments: .env.local"), ("o", "✓ Ready in 379ms"), ("d", "…"), ("g", " GET / 200 in 390ms (next.js: 184ms, application-code: 206ms)")]
ZY, ZS = 480, 24
o.append(term(rsl, L, ZY, 1100, size=ZS, tid="restart-term", title="껐다 다시 켠 npm run dev", attrs=bi("rise", 2), where="env-fix"))
o.append(zoom(3, L + 20, ty(ZY, 3, ZS) - 6, 520, lh(ZS) + 12, pad=120, max_scale=2.2))
o.append(zoom_off(4))
o.append(lab(1240, ty(ZY, 3, ZS) - 30, "켤 때 읽은 파일이<br>여기 나와요", SLATE, 30, order=3, w=560))
o.append(why("Next.js는 켤 때 .env 파일을 읽고, 개발 중에는 파일이 바뀌면 다시 읽어요.", order=4))
W("env-fix", o, "cp .env.example .env.local로 복사한 뒤 내 값으로 채우면 돼요. 이번 값은 수업용 메뉴 서버 주소라 예시 값을 그대로 써도 돼요. 비밀번호나 키처럼 예시 값이 가짜인 경우에는 팀원에게 진짜 값을 받아 바꿔 적어요. 첫 클릭은 켜 둔 개발 서버 창이에요. Next.js 16.5.3은 .env.local이 생긴 것을 알아채고 Reload env를 찍은 뒤 다음 요청부터 200을 줬어요. 그래도 그대로라면 Ctrl+C로 끄고 다시 켜요. 다시 켜면 둘째 클릭처럼 시작 화면에 Environments: .env.local이 나와요. 이 줄이 없으면 파일 이름이나 위치가 틀린 거예요. NEXT_PUBLIC_으로 시작하는 값은 Next.js 10강에서 본 대로 빌드할 때 코드에 박히니, 배포한 사이트는 다시 배포해야 바뀌어요. " + META_CUT)

# =====================================================================
# part 4: Node version, port, cache
# =====================================================================
EB4 = "4. Node 버전과 마지막 점검"
o = [sec("node-pull")] + head(EB4, ".nvmrc와 engines에 팀이 쓰는 Node 버전이 적혀 있어요", BROWN)
ol = [("$", P, "git pull origin main"), ("d", "…"), ("o", " .nvmrc       | 1 +"), ("o", " package.json | 3 +++"),
      ("$", P, "cat .nvmrc"), ("M", "26", 1, "#E0A060"), ("$", P, "node -v"), ("o", "v22.23.5"), ("$", P, "npm install"), ("d", "…"),
      ("y", "npm warn EBADENGINE Unsupported engine {"), ("y", "npm warn EBADENGINE   package: 'cafe-app@0.1.0',"),
      ("y", "npm warn EBADENGINE   required: { node: '>=26' },"), ("S", "npm warn EBADENGINE   current: { node: 'v22.23.5', npm: '11.21.3' }", "y", [("current: { node: 'v22.23.5', npm: '11.21.3' }", 2, RED_T, "box")]),
      ("y", "npm warn EBADENGINE }"), ("o", "up to date, audited 354 packages in 777ms")]
OY, OS = 196, 24
o.append(term(ol, L, OY, 1100, size=OS, tid="node-term", where="node-pull"))
pk = [("{", ""), ('  "name": "cafe-app",', ""), ('  "version": "0.1.0",', ""), ('  "private": true,', ""),
      ('  "engines": {', ""), ('    "node": ">=26"', ""), ("  },", ""), ('  "scripts": {', "")]
for t, _ in pk:
    if t not in REAL:
        WARN.append(f"node-pull: {t} not in output")
hp, hph = editor(pk, 1260, 196, 564, "package.json", size=24, tid="ed-eng", start=1)
o.append(hp)
o.append(f'<div{MARK(1)} style="position:absolute;left:1260px;top:{ed_y(196, 4, 24)}px;width:564px;height:{lh(24) * 3}px;background:{tint(BROWN, .14)};border-left:8px solid {BROWN};box-sizing:border-box"></div>')
o.append(lab(1260, 196 + hph + 20, "engines: 이 프로젝트가 도는<br>Node 버전 조건", BROWN, 26, order=1, w=564))
xe, ye, we, he = span_box(OY, L, OS, 13, 20, 47)
o.append(lab(1260, ye - 20, "내 Node는 22,<br>팀은 26 이상", RED, 30, order=2, w=564, at=DELAY(250)))
o.append(why("npm은 engines가 안 맞아도 경고만 하고 설치를 계속해요. 그래서 놓치기 쉬워요.", order=3))
o.append(progress(4))
W("node-pull", o, ".nvmrc와 package.json의 engines는 팀이 이 프로젝트에 쓰는 Node 버전을 적어 둔 곳이에요. lee가 팀 Node를 26으로 맞추자며 두 파일을 올렸어요. .nvmrc는 React 1강에서 만든 그 파일이고, engines는 package.json 안의 버전 조건이에요. kim의 node -v는 v22.23.5라서 npm install이 EBADENGINE 경고를 보여 줘요. required가 팀의 조건, current가 내 컴퓨터예요. 경고만 나오고 설치는 끝나서 지나치기 쉬워요. 지금은 개발 서버도 떠요. 하지만 팀이 새 Node에만 있는 기능을 쓰기 시작하면 나만 다른 에러가 나요. 오른쪽 package.json은 sed로 앞 8줄을 본 결과를 옮겼고, ERESOLVE 경고 줄은 …로 줄였어요. 출력은 tools/demo.sh로 실제로 실행한 결과예요.", ("node", "Node 버전과 마지막 점검"))

# ---------- node-fix ----------
o = [sec("node-fix")] + head(EB4, "nvm use로 팀과 같은 Node로 바꿔요", BROWN)
nv = [("$", P, "nvm use"), ("o", "Found '/Users/kim/practice/cafe-app/.nvmrc' with version <26>"),
      ("S", "Now using node v26.14.0 (npm v11.21.3)", "o", [("Now using node v26.14.0 (npm v11.21.3)", 1, T_OK, "ul")])]
o.append(term(nv, L, 200, 1100, size=26, tid="nvm-term", title="Mac, Linux · React 1강에서 배운 nvm", where="node-fix"))
o.append(f'<div{SLIDE(2, 300, 0)} style="position:absolute;left:1260px;top:200px;width:564px;height:{theight(3, 26)}px;box-sizing:border-box;border:2px solid {LINE};border-radius:16px;background:{CARD};padding:26px 30px">'
         + p(f"font-size:26px;font-weight:700;color:{BROWN}", "Windows (nvm-windows 2.x)")
         + p(f"font-size:26px;color:{INK};margin-top:12px;line-height:1.45", "이 폴더에서는 .nvmrc의 버전을 저절로 써요")
         + p(f"margin-top:16px", code("node -v", INK, 28)) + '</div>')
o.append(lab(L, 470, f'팀이 {code(".npmrc", INK, 24)}에 {code("engine-strict=true", INK, 24)}를 두었다면 경고가 에러로 바뀌어요', SUB, 28, order=3, w=1728))
sl2 = [("$", P, "npm install"), ("e", "npm error code EBADENGINE"), ("e", "npm error engine Unsupported engine"), ("d", "…"),
       ("e", 'npm error notsup Required: {"node":">=26"}'), ("e", 'npm error notsup Actual:   {"node":"v22.23.5","npm":"11.21.3"}')]
SY2 = 530
o.append(term(sl2, L, SY2, 1100, size=24, tid="strict-term", attrs=bi("rise", 3), where="node-fix"))
o.append(pen_box(4, int(tx(L, 0, 24)) - 8, ty(SY2, 4, 24) + 2, int(64 * 24 * CW) + 16, lh(24) * 2 - 4, RED))
o.append(lab(1260, ty(SY2, 4, 24) - 10, "이때는 nvm use를<br>한 뒤 다시 설치해요", RED, 30, order=4, w=564))
W("node-fix", o, "nvm use는 .nvmrc에 적힌 버전으로 Node를 바꿔요. React 1강에서 배운 명령이에요. 그 버전이 아직 없으면 nvm install을 먼저 쳐요. Windows의 nvm-windows 2.x는 .nvmrc가 있는 폴더에서 그 버전을 저절로 써서 node -v로 확인만 해요. nvm-windows의 nvm use는 버전을 꼭 적어야 하고, 적은 버전이 컴퓨터 전체의 기본이 돼요. 공식 문서(docs.nvm-windows.com, 2026-12-22 확인)를 보고 적었고 Windows에서 돌려 보지는 않았어요. 바꾼 뒤에는 npm install을 다시 치고 개발 서버를 다시 켜요. 팀이 .npmrc에 engine-strict=true를 넣어 두었다면 버전이 안 맞을 때 npm install이 경고 대신 에러로 멈춰요. Next.js 2강에서 본 You are using Node.js 18.20.8 에러도 같은 종류로, Next.js가 직접 Node 버전을 검사한 거예요. nvm use 출력은 React 1강에서 실제로 실행한 결과를 옮기면서 폴더 경로만 cafe-app으로 바꿨어요. engine-strict 출력은 tools/demo.sh로 실제로 실행한 결과이고, 같은 내용이 한 번 더 나오는 줄은 …로 줄였어요.")

# ---------- port ----------
o = [sec("port")] + head(EB4, "포트 3000이 쓰이는 중이면 주소가 바뀌거나 시작이 안 돼요", BROWN)
pl = [("$", P, "npm run dev"), ("S", "⚠ Port 3000 is in use by process 11329, using available port 3001 instead.", "y", [("3001", 1, "#F0A24B", "ul")]),
      ("o", "▲ Next.js 16.5.3 (Turbopack)"), ("S", "- Local:         http://localhost:3001", "o", [("3001", 1, "#F0A24B", "ul")])]
o.append(lab(L, 196, "다른 프로그램이 3000을 쓰는 중", OR, 28))
o.append(term(pl, L, 240, 1300, size=24, tid="port-term", where="port"))
o.append(lab(1440, 270, "브라우저 주소도<br>3001로 열어요", OR, 30, order=1, w=384, at=DELAY(200)))
al = [("$", P, "npm run dev"), ("d", "…"), ("e", "⨯ Another next dev server is already running."), ("o", "- Local:        http://localhost:3001"),
      ("o", "- PID:          11444"), ("o", "- Dir:          /Users/kim/practice/cafe-app"),
      ("o", "You can access the existing server at http://localhost:3001,"), ("o", "or run kill 11444 to stop it and start a new one.")]
AY = 240 + theight(len(pl), 24) + 90
o.append(lab(L, AY - 44, "같은 프로젝트를 다른 터미널에서 또 켠 경우", RED, 28, order=2))
o.append(term(al, L, AY, 1300, size=24, tid="again-term", attrs=bi("rise", 2), where="port"))
o.append(lab(1440, AY + 30, "이미 켜 둔 터미널을<br>찾아서 꺼요", RED, 30, order=3, w=384))
o.append(keys(3, 1440, AY + 150, "Ctrl+C"))
W("port", o, "3000번 포트를 이미 누가 쓰고 있으면 Next.js는 다른 포트로 뜨거나, 같은 프로젝트라면 아예 시작하지 않아요. 위는 다른 프로그램이 3000을 쓰는 경우예요. Next.js가 알아서 3001로 뜨니 브라우저 주소도 3001로 바꿔요. 아래는 같은 cafe-app을 다른 터미널에서 이미 켜 둔 경우예요. Next.js 2강에서도 본 Another next dev server is already running이 나오고, 켜져 있는 주소와 PID를 알려 줘요. 그 터미널을 찾아 Ctrl+C로 끄거나, 그냥 그 주소로 들어가요. 터미널을 못 찾겠으면 안내대로 kill 뒤에 PID를 적어요. 포트를 직접 정하려면 npm run dev -- -p 3001처럼 -p를 붙여요. 아래 출력은 처음에 3000 대신 3002로 시작하려던 줄을 …로 줄였어요. 출력은 tools/demo.sh로 실제로 실행한 결과예요.")

# ---------- cache ----------
o = [sec("cache")] + head(EB4, ".next 지우기는 앞의 네 가지를 다 본 뒤에 해요", BROWN)
ql = [("$", P, "du -sh .next"), ("o", "62M\t.next"), ("$", P, "rm -rf .next"), ("$", P, "ls -a | grep next"), ("o", "next-env.d.ts"), ("o", "next.config.ts"),
      ("$", P, "npm run dev"), ("d", "…"), ("g", " GET / 200 in 399ms (next.js: 204ms, application-code: 195ms)"), ("$", P, "du -sh .next"), ("o", "67M\t.next", COUNT(2, 1400))]
QY, QS = 196, 26
o.append(term(ql, L, QY, 1100, size=QS, tid="cache-term", where="cache"))
o.append(lab(L + 300, ty(QY, 4, QS) + 4, "← .next 폴더만 없어졌어요", T_OK, 28, order=1))
o.append(lab(L + 300, ty(QY, 10, QS) + 4, "← 켜면 다시 생겨요", T_OK, 28, order=2, at=DELAY(1400)))
CKX = 1260
o.append(lab(CKX, 200, "지우기 전에", GRAY, 26))
ck = [("1", "바뀐 파일을 봤나요"), ("2", "npm install을 했나요"), ("3", ".env.local 값이 있나요"), ("4", "Node 버전이 맞나요")]
stk = [f'<div{STAGGER(1, 140)} style="position:absolute;left:{CKX}px;top:250px;width:564px;display:flex;flex-direction:column;gap:22px">']
for n, t in ck:
    stk.append(f'<p style="font-size:30px;font-weight:700;color:{INK};white-space:nowrap"><span style="display:inline-block;width:46px;height:46px;border-radius:23px;background:{GR};color:#FFFFFF;'
               f'font-size:26px;line-height:46px;text-align:center;margin-right:16px">✓</span>{e(t)}</p>')
stk.append('</div>')
o.append("".join(stk))
o.append(lab(CKX, 560, "다 했는데도 이상하면<br>그때 .next를 지워요", BROWN, 30, order=3, w=564))
o.append(why(".next는 Next.js가 만든 캐시라 지워도 다시 생기지만, 원인을 가리기 쉬워 맨 끝에 해요.", order=3))
W("cache", o, ".next 폴더는 Next.js가 개발 서버를 켤 때 만드는 결과물과 캐시라서 지워도 다시 생겨요. 실제로 62M이던 .next를 지우고 다시 켜니 67M로 새로 만들어졌어요. 그래서 마음 편히 지울 수 있지만, 앞의 네 가지를 건너뛰고 이것부터 하면 진짜 원인을 못 찾아요. 패키지가 없는 문제나 .env.local이 없는 문제는 .next를 지워도 그대로예요. .next 지우기는 pull 뒤 화면이 예전 모습으로 남거나 이상한 빌드 에러가 계속될 때 마지막으로 해요. 개발 서버를 끈 뒤에 지워요. 1강에서 본 대로 rm -rf는 묻지 않고 지우니 이름을 정확히 적어요. Windows Git Bash에서도 같은 명령을 써요. " + META_CUT)

# =====================================================================
# wrap: real situations
# =====================================================================
EBW = "실제 상황"
o = [sec("case-morning")] + head(EBW, "아침에 pull 했더니 패키지와 환경 변수가 같이 바뀌었어요", INK)
fl2 = [("package.json", TEAL), ("package-lock.json", TEAL), (".env.example", SLATE), ("app/page.tsx", GRAY), ("components/Coupon.tsx", GRAY)]
o.append(f'<div style="position:absolute;left:{L}px;top:210px;width:620px;height:520px;box-sizing:border-box;border:2px solid {LINE};border-radius:16px;background:{CARD}"></div>')
o.append(lab(L + 32, 232, "pull 출력의 바뀐 파일", SUB, 26))
for i, (n, c) in enumerate(fl2):
    o.append(lab(L + 32, 300 + i * 84, e(n), c, 30, mono=True, lid=f"cf{i}"))
steps_ = [("npm install", "package.json, lock이 바뀌었으니", TEAL),
          ("git diff HEAD@{1} -- .env.example", "늘어난 이름을 보고 .env.local에 추가", SLATE),
          ("npm run dev", "다시 켜고 브라우저에서 확인", GR)]
SX0, SYs = 860, [240, 440, 640]
for j, ((cmd, d, c), yy) in enumerate(zip(steps_, SYs), 1):
    o.append(f'<div{bi("rise", j)}{DIM("cm")} style="position:absolute;left:{SX0}px;top:{yy}px;width:964px;height:150px">'
             f'<div style="position:absolute;left:0;top:0;width:64px;height:64px;border-radius:32px;background:{c};color:#FFFFFF;font-size:34px;font-weight:900;line-height:64px;text-align:center">{j}</div>'
             + p("position:absolute;left:96px;top:4px", code(cmd, c, 28))
             + p(f"position:absolute;left:96px;top:66px;font-size:28px;font-weight:700;color:{SUB};white-space:nowrap", e(d)) + '</div>')
# a bracket holds package.json and package-lock.json together, and one curve goes from it to step 1
BRX = int(L + 32 + len("package-lock.json") * 30 * CW) + 24
o.append(path_svg(f"M{BRX - 14},{300 + 22} L{BRX},{300 + 22} L{BRX},{300 + 84 + 22} L{BRX - 14},{300 + 84 + 22}", TEAL, order=1, width=4, arrow=False))
o.append(link(1, BRX, 300 + 42 + 22, SX0 - 16, 272, TEAL))
o.append(link(2, L + 32 + tw(".env.example", 30) * 1.05 + 20, 300 + 2 * 84 + 20, SX0 - 16, 472, SLATE))
o.append(lab(L, 780, "코드 파일(app/, components/)은 따로 할 일이 없어요. 설정 파일만 골라서 순서대로 맞춰요.", INK, 30, order=3, w=1728))
o.append(lab(L, 840, ".env.local이 이미 있으면 덮어쓰지 말고, 늘어난 줄만 내 파일에 더해요.", SUB, 28, order=3, w=1728))
W("case-morning", o, "실제로는 여러 설정 파일이 한 번에 바뀌어 들어오는 일이 많아요. 이 장은 앞 장면들을 합쳐 그린 상황이에요. 쿠폰 기능을 넣은 팀원이 패키지도 넣고 환경 변수도 하나 늘렸다고 해 볼게요. 바뀐 파일 목록에서 설정 파일만 골라 2번 큰 그림의 순서대로 처리해요. 이미 .env.local이 있는 사람은 cp로 덮어쓰면 내 값이 사라져요. git diff HEAD@{1} -- .env.example로 늘어난 줄만 보고 그 이름을 .env.local에 더해요. 학생에게 목록을 먼저 보여 주고, 무엇부터 할지 맞혀 보게 하면 좋아요.", ("wrap", "실제 상황과 정리"))

o = [sec("case-mine")] + head(EBW, "내가 바꿨다면 팀원이 안 막히게 같이 올려요", INK)
cols2 = [("패키지를 넣었다면", TEAL, [("npm install 패키지이름", True), ("package.json과 package-lock.json이 같이 바뀌어요", False),
                                    ("git add package.json package-lock.json", True), ("손으로 package.json만 고치지 않아요", False)]),
         ("환경 변수를 넣었다면", SLATE, [(".env.local에 진짜 값", True), (".env.example에 같은 이름과 예시 값", False),
                                     ("git add .env.example", True), ("PR 설명에 새 이름을 적어 알려요", False)]),
         ("Node 버전을 바꿨다면", BROWN, [(".nvmrc와 engines", True), ("두 곳을 같은 버전으로 맞춰요", False),
                                      ("git add .nvmrc package.json", True), ("팀에 nvm use를 알려요", False)])]
for i, (t, c, items) in enumerate(cols2):
    x = L + i * 580
    if i:
        o.append(hair(x - 30, 220, 2, h=600))
    o.append(lab(x, 220, e(t), c, 34, order=i + 1))
    for j, (s_, is_code) in enumerate(items):
        yy = 300 + j * 120
        if is_code:
            o.append(lab(x, yy, code(s_, INK, 22 if len(s_) > 26 else 24), INK, 24, order=i + 1, w=560, at=DELAY(100 + j * 80)))
        else:
            o.append(lab(x, yy, e(s_), SUB, 26, order=i + 1, w=540, at=DELAY(100 + j * 80)))
for i, (t, c, items) in enumerate(cols2):
    for s_, is_code in items:
        if is_code and tw(s_, 22) * 1.08 + 24 > 560:
            WARN.append(f"case-mine: code too wide {s_}")
o.append(lab(L, 880, ".env.local은 git이 무시해서 add 해도 안 올라가요. 값은 17강(API 키와 환경 변수 관리)의 방법으로 전해요.", SUB, 28, order=3, w=1728))
W("case-mine", o, "반대로 내가 패키지, 환경 변수, Node 버전을 바꿨다면 팀원이 오늘 자료처럼 막히지 않게 같이 올려요. 패키지는 npm install 패키지이름으로 넣으면 package.json과 lock이 같이 바뀌고, 두 파일을 같이 커밋해요. 환경 변수는 .env.local에만 적으면 나만 돼요. .env.example에 이름과 예시 값을 더해 올리고, PR 설명에 새 이름을 적어요. 진짜 값은 채팅방에 붙여 넣지 말고 17강(API 키와 환경 변수 관리)에서 본 방법으로 전해요. Node 버전을 올렸다면 .nvmrc와 engines를 같이 맞춰요. 커밋 메시지는 7강에서 본 대로 feat:이나 chore: 같은 형식을 써요.")

# ---------- trouble ----------
o = [sec("trouble")] + head("정리", "pull 뒤에 막히면 위에서부터 맞는 줄을 찾아요", INK)
trr = [("Can't resolve 'zustand'", "팀원이 패키지를 넣었어요", "npm install"),
       ("`npm ci` can only install ... in sync", "lock과 package.json이 달라요", "npm install 뒤 둘 다 커밋"),
       ("Need to specify how to reconcile", "pull 방식 설정이 없어요", "pull.rebase false 설정"),
       ("CONFLICT ... package-lock.json", "둘 다 패키지를 넣었어요", "PG_LOCK"),
       ("Failed to parse URL from undefined", ".env.local에 값이 없어요", ".env.example 보고 채우기"),
       ("npm warn EBADENGINE", "Node 버전이 달라요", "nvm use"),
       ("Port 3000 is in use", "다른 서버가 3000을 써요", "3001로 열거나 Ctrl+C"),
       ("다 했는데도 이상해요", "캐시가 꼬였을 수 있어요", "rm -rf .next")]
o.append(lab(L, 196, "보이는 것", GRAY, 24))
o.append(lab(L + 700, 196, "원인", GRAY, 24))
o.append(lab(L + 1240, 196, "할 것", GRAY, 24))
cols_t = [(0, 690, ""), (700, 530, f"font-size:28px;color:{SUB}"), (1240, 488, f"font-size:26px;font-weight:700;color:{INK};white-space:nowrap")]
data = [[(f'<span style="font-family:{MONO};font-size:24px;font-weight:700;color:{RED};white-space:nowrap">{e(q)}</span>' if q.isascii() else f'<span style="font-size:28px;font-weight:700;color:{INK}">{e(q)}</span>'), e(a_), e(c_)] for q, a_, c_ in trr]
for q, a_, c_ in trr:
    if q.isascii() and len(q) * 24 * CW > 680:
        WARN.append(f"trouble: {q} too wide")
o += rows(L, 236, 1728, data, cols_t, 88, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "막혔을 때 위에서부터 보이는 것과 맞는 줄을 찾아요. 첫 열은 에러 메시지에서 눈에 띄는 부분만 옮겼어요. 위의 세 줄은 패키지, 그다음 두 줄은 충돌과 환경 변수, 그 아래는 Node, 포트, 캐시예요. 큰 그림의 순서와 같아요. 표에 없는 에러가 나오면 1번처럼 바뀐 파일 목록부터 다시 봐요. 그래도 모르겠으면 에러 전체를 복사해서 팀 채널에 붙이고, 내가 pull한 시점과 친 명령을 같이 적어요.")

# ---------- recap ----------
o = [f'<section id="recap" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("먼저 보기", INK, [("git diff --stat HEAD@{1}", "pull 바로 다음에, 바뀐 파일"), ("git diff HEAD@{1} -- 파일", "그 파일의 바뀐 줄")]),
          ("맞추기", TEAL, [("npm install", "패키지 받기, lock 다시 만들기"), ("cp .env.example .env.local", "환경 변수 채우기"), ("nvm use", "Node 버전 맞추기")]),
          ("마지막에", BROWN, [("Ctrl+C", "켜 둔 개발 서버 끄기"), ("rm -rf .next", "캐시 지우기")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 40, 230, 2, h=540))
    o.append(lab(x, 230, e(t), c, 34))
    for j, (k_, d) in enumerate(rr):
        o.append(lab(x, 316 + j * 136, code(k_, INK, 26 if len(k_) < 24 else 22), INK, 26, w=520))
        o.append(lab(x, 374 + j * 136, e(d), SUB, 28))
o.append(hair(L, 820, 1728))
o.append(lab(L, 850, "pull 뒤에는 바뀐 파일부터 보고, 설정 파일만 순서대로 맞춰요.", INK, 36))
o.append(lab(L, 912, "lock은 손으로 고치지 않고 npm install로 다시 만들어요.", SUB, 30))
W("recap", o, "오늘 본 명령을 세 묶음으로 모았어요. pull 뒤에 막히면 먼저 바뀐 파일을 보고, 패키지, 환경 변수, Node 순서로 맞춰요. 포트와 캐시는 마지막에 봐요. 반대로 내가 설정 파일을 바꿨다면 package-lock.json, .env.example, .nvmrc를 같이 올려서 팀원이 같은 일을 겪지 않게 해요.")

# =====================================================================
# toc and the page numbers in the table
# =====================================================================
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
tp = os.path.join(OUT, "trouble.html")
with open(tp) as f:
    s = f.read()
with open(tp, "w") as f:
    f.write(s.replace("PG_LOCK", f"{page['lock-fix']}쪽 순서"))
parts = [(TEAL, "패키지가 늘었을 때", "Module not found, npm install, npm ci", "pkg-diff", "ci-sync"),
         (ROSE, "package-lock.json 충돌", "package.json은 둘 다 남기고, lock은 npm install로", "lock-diverge", "lock-fix"),
         (SLATE, "환경 변수가 늘었을 때", ".env.example을 보고 .env.local 채우기", "env-pull", "env-fix"),
         (BROWN, "Node 버전과 마지막 점검", ".nvmrc와 nvm use, 포트, .next 캐시", "node-pull", "cache")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts, 1):
    y = 230 + (i - 1) * 160
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 30, str(i), c, 72, weight=900))
    t.append(lab(L + 130, y + 30, e(h_), INK, 40))
    t.append(lab(L + 130, y + 92, e(s_), SUB, 28))
    t.append(lab(L + 1428, y + 50, f"{page[a]}–{page[b]}쪽", GRAY, 32, w=300, align="right"))
t.append(hair(L, 230 + 4 * 160, 1728))
t.append(lab(L, 920, f"{page['why']}–{page['read-pull']}쪽은 들어가기, {page['case-morning']}–{page['recap']}쪽은 실제 상황과 막힐 때 보는 표예요.", SUB, 28))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('팀 협업 실전 묶음이라 필요한 파트부터 골라 봐도 돼요. 처음이라면 들어가기의 큰 그림만 보고, 막혔을 때 해당 파트로 바로 가도 돼요. 파트 순서가 곧 막혔을 때 보는 순서예요. 패키지, lock 충돌, 환경 변수, Node 버전과 캐시 순서로 가요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "pull 후 실행 오류 해결하기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
for w_ in WARN:
    print("WARN", w_, file=sys.stderr)
print(len(ORDER), "slides")
