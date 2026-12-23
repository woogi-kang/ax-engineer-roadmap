"""Generates every slide of the deck "이슈로 업무 나누기" and slides/deck.json.

Story: the cafe-app team (kim, lee, park) first works from the group chat, and two people build the same
menu page. Then the same team works from issues: a good issue (title, checklist, done condition, template),
assignee and label, a branch named after the issue number, a PR whose description says Closes #3, and
the merge that closes the issue. A PR into dev closes nothing. The Projects board shows who does what.
Two real cases (an issue that is too big, a bug report), the trouble table and a one-page summary close it.

Terminal output comes from tools/demo.sh (real gh 2.89.0 and git 2.43.0 against tools/mock_github.py)
and is read back from tools/demo-output.txt. GitHub web screens are simplified redraws, made from the
docs.github.com pages named in the notes.

Layout rules (Stageshow, see tools/DESIGN.md): one focal object per slide, terms labelled on the picture
with leader lines, hairline rows instead of cards, terminals sized to their lines. Highlights come from
tools/highlight.py (tools/HIGHLIGHT.md): slam and shine on the cover, path dots, spotlight, line spotlight,
run band, underline, ring, pen box, mark pairs, link curves, stagger, dim, delay, shake once, zoom once,
pulse, text swap. No typing effect and no wipe on text.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, unicodedata, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403  (spot, lspot, run, zoom, MARK, STAGGER, DIM, DELAY, PATH, shake ...)

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180"
USER = {"kim": "#2459C9", "lee": "#1F8A4C", "park": "#B26A00"}
GH = "#5A3BB8"
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96          # side gutter
CW = 0.6        # JetBrains Mono advance width per em. Terminal sizes are multiples of 5 so size * CW is a whole pixel:
                # Chromium on Linux rounds every mono advance, and 26px text drifts half a letter by column 30.
WHY_BG = "#EAF6FA"


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


ORDER, SECTIONS = [], {}
BOXES = []   # (slide, what, x, y, w, h) estimates, checked at the end (nothing past 1920 x 1080, bottom right corner empty)
CUR = ["cover"]


def W(sid, parts, notes, section=None):
    for b in BOXES:
        if b[0] is None:
            b[0] = sid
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


PARTS = [("좋은 이슈", BL), ("담당자와 라벨", GR), ("PR로 닫기", PUR), ("보드", OR), ("실제 상황", RED)]


def progress(n):
    """Part progress for a part's first slide: the parts in a row, only the current one in color. Sits right of the eyebrow."""
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:24px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def caption(text, top=956, order=None, at=""):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text,
             ' id="caption"' + bi("rise", order) + at)


def why(text, order=None):
    """The one-line box for a concept's first appearance, always bottom left (bottom right stays empty)."""
    return (f'<div id="why"{bi("rise", order)} style="position:absolute;left:{L}px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;'
            f'flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:{WHY_BG};border:2px solid #A9D7E6">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:#1B6E8C;white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    plain = [html.unescape(re.sub(r"<[^>]+>", "", t)) for t in re.split(r"<br>", text)]
    ew = max(tw(t, size, mono) for t in plain)
    BOXES.append([None, "lab " + plain[0][:24], x, y, w or ew, len(plain) * size * 1.35, ew])
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}",
             text, i + bi(kind, order) + at)


SV = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    """A thin leader line from a label (x1, y1) to the thing it explains (x2, y2), ending in a dot."""
    d = f'<svg{bi("fade", order)} {SV}><circle cx="{x2:.0f}" cy="{y2:.0f}" r="7" fill="{color}"/></svg>' if dot else ""
    return (f'<svg{bi("draw", order)} {SV}><g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    k = zlib.crc32(d.encode()) % 99999
    mk = (f'<defs><marker id="ah{k}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{k})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    return (f'<svg{bi("fade" if dashed else "draw", order)} {SV}>{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h}px;background:{color}"></div>'


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def wide(ch):
    return unicodedata.east_asian_width(ch) in ("W", "F")


def cols(s):
    """Terminal columns: Hangul takes two, like in a real terminal."""
    return sum(2 if wide(c) else 1 for c in s)


def tw(s, size, mono=True):
    """Width estimate in px. In a terminal Hangul is drawn two columns wide (see tesc); in sans text it is 0.92em."""
    if mono:
        return cols(s) * CW * size
    w = 0.0
    for c in s:
        if wide(c):
            w += 0.92
        elif c == " ":
            w += 0.25
        elif c.isupper() or c.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


HG = 1.12   # Hangul is drawn 12% larger inside its two columns, so the letters of a word don't look spaced out


def tesc(s):
    """Escape terminal text and give every Hangul letter two columns, so gh's table columns stay lined up."""
    out = []
    for c in s:
        if wide(c):
            out.append(f'<span style="display:inline-block;width:{2 * CW / HG:.4f}em;font-size:{HG}em;text-align:center">{e(c)}</span>')
        else:
            out.append(e(c))
    return "".join(out)


def avatar(u, size=40):
    return (f'<span style="display:inline-block;width:{size}px;height:{size}px;border-radius:50%;background:{USER[u]};color:#FFFFFF;'
            f'font-size:{size * 0.5:.0f}px;font-weight:900;line-height:{size}px;text-align:center;flex:none">{u[0].upper()}</span>')


# ---------- real output (tools/demo.sh) ----------
def load():
    blocks, cur = {}, None
    with open(os.path.join(HERE, "demo-output.txt")) as f:
        for line in f.read().split("\n"):
            if line.startswith("### "):
                cur = line[4:].strip()
                blocks[cur] = {"out": []}
                continue
            if cur is None or line.startswith("== phase"):
                continue
            b = blocks[cur]
            m = re.match(r"^\$ \[(\w+) (\S+)\] (.*)$", line)
            if m and "cmd" not in b:
                b["user"], b["cwd"], b["cmd"] = m[1], m[2], m[3]
            elif re.match(r"^\[rc=\d+\]$", line):
                b["rc"] = int(line[4:-1])
            else:
                b["out"].append(line)
    for b in blocks.values():
        while b["out"] and not b["out"][0].strip():
            b["out"].pop(0)
        while b["out"] and not b["out"][-1].strip():
            b["out"].pop()
    return blocks


D = load()


def kind_of(t, rc):
    if t.startswith("✓"):
        return "g"
    if rc and (t.startswith("could not") or t.startswith("GraphQL:") or t.startswith("error") or t.startswith("fatal")):
        return "e"
    return "o"


def block(key, cmd=None, keep=None, wrap=None, squeeze=False):
    """Lines of one demo block: the prompt line, continuation lines when wrap splits the command, then the output.
    keep: indexes of output lines to show (others are cut, the notes say so). squeeze: drop blank output lines."""
    b = D[key]
    c = cmd or b["cmd"]
    assert c == b["cmd"] or wrap, key
    lines = []
    if wrap:
        assert " ".join(w.strip() for w in wrap) == b["cmd"], (key, wrap)
        for i, w in enumerate(wrap):
            last = i == len(wrap) - 1
            seg = w + ("" if last else " \\")
            lines.append(("$", b["cwd"], seg) if i == 0 else ("c", "  " + seg))
    else:
        lines.append(("$", b["cwd"], c))
    out = b["out"]
    if keep is not None:
        out = [out[i] for i in keep]
    for t in out:
        if squeeze and not t.strip():
            continue
        lines.append((kind_of(t, b.get("rc", 0)), t))
    return lines


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP, PADX = 44, 24, 32   # title bar height, top/bottom padding, side padding


def ty(top, i, size):
    """Top of line i inside a terminal placed at `top`."""
    return top + TP + TB + i * lh(size)


def tx(left, col, size):
    return left + PADX + col * size * CW


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def ltext(l):
    if l[0] == "$":
        return f"{l[1]} $ {l[2]}"
    return l[1]


def twidth(lines, size, minw=0):
    return max(minw, round(max(cols(ltext(l)) for l in lines) * CW * size + 2 * PADX + 8))


def tline(l, size, attrs=""):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{tesc(l[1])} $</span> {tesc(l[2])}', attrs)
    if kind == "c":
        return p(st + f"color:{T_CMD}", tesc(l[1]), attrs)
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    return p(st + f"color:{col}", tesc(l[1]) if l[1] else "&#160;", attrs)


def term(lines, left, top, size=28, w=None, tid="term", attrs="", title=None, shadow=None, extra="", line_attrs=None):
    need = twidth(lines, size)
    w = w or need
    hh = theight(len(lines), size)
    BOXES.append([None, "term " + tid, left, top, w, hh, need])
    sh = f"box-shadow:{shadow};" if shadow else ""
    la = line_attrs or {}
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{w:.0f}px;height:{hh}px;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px {PADX}px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM}", e(title)) if title else "") + '</div>']
    o += [tline(l, size, la.get(i, "")) for i, l in enumerate(lines)]
    o.append('</div>')
    return "".join(o)


def tpos(lines, text, line=None):
    """(line index, column) of the first `text` in the terminal lines, counting the prompt."""
    for i, l in enumerate(lines):
        if line is not None and i != line:
            continue
        s = ltext(l)
        k = s.find(text)
        if k >= 0:
            return i, cols(s[:k])
    raise KeyError(text)


def tspan(lines, left, top, size, text, line=None):
    """Box (x, y, w, h) around `text` inside a terminal."""
    i, c = tpos(lines, text, line)
    return tx(left, c, size), ty(top, i, size), cols(text) * CW * size, lh(size)


def title_of(u):
    return f"{u}의 터미널"


# ---------- GitHub web screens, simplified redraws ----------
def browser(x, y, w, h, url, inner, bid, attrs="", pad="28px 40px"):
    BOXES.append([None, "browser " + bid, x, y, w, h, w])
    return (f'<div id="{bid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;'
            f'overflow:hidden;box-shadow:{SH_HERO};display:flex;flex-direction:column">'
            '<div style="height:52px;flex:none;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
            + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
            + p(f"margin-left:14px;font-family:{SANS};font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", e(url))
            + f'</div><div style="flex:1;position:relative;padding:{pad}">{inner}</div></div>')


def state_pill(state, size=22):
    c, t = {"open": (GR, "Open"), "closed": (PUR, "Closed")}[state]
    return (f'<span style="display:inline-block;font-size:{size}px;font-weight:700;color:#FFFFFF;background:{c};border-radius:999px;padding:4px 18px;'
            f'line-height:1.3;white-space:nowrap">{t}</span>')


GH_LABEL = {"bug": ("#d73a4a", "#FFFFFF"), "enhancement": ("#a2eeef", "#1D2330"), "documentation": ("#0075ca", "#FFFFFF"),
            "accessibility": ("#1d76db", "#FFFFFF"), "duplicate": ("#cfd3d7", "#1D2330"), "good first issue": ("#7057ff", "#FFFFFF"),
            "help wanted": ("#008672", "#FFFFFF"), "invalid": ("#e4e669", "#1D2330"), "question": ("#d876e3", "#1D2330"), "wontfix": ("#ffffff", "#1D2330")}


def label_pill(name, size=22, attrs=""):
    bgc, fg = GH_LABEL[name]
    bd = "border:2px solid #D0D7DE;" if bgc == "#ffffff" else f"border:2px solid {bgc};"
    return (f'<span{attrs} style="display:inline-block;font-size:{size}px;font-weight:700;color:{fg};background:{bgc};{bd}border-radius:999px;'
            f'padding:2px 16px;line-height:1.35;white-space:nowrap">{e(name)}</span>')


def pill_w(name, size):
    """Width of label_pill(name, size): Noto Sans KR lowercase runs about 0.6em, plus padding and border."""
    return len(name) * 0.6 * size + 36


def checkbox(checked=False, size=26, color=GR, attrs=""):
    inner = f'<span style="color:#FFFFFF;font-size:{size * 0.8:.0f}px;font-weight:900;line-height:{size - 4}px">✓</span>' if checked else ""
    bg = color if checked else "#FFFFFF"
    bd = color if checked else "#8C959F"
    return (f'<span{attrs} style="display:inline-flex;align-items:center;justify-content:center;width:{size}px;height:{size}px;flex:none;box-sizing:border-box;'
            f'border:2px solid {bd};border-radius:6px;background:{bg}">{inner}</span>')


# =====================================================================================
# cover
# =====================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 15강</p>',
       f'<h1{SLAM(1)} style="font-size:108px;font-weight:900;line-height:1.15;color:#F6F5F1">이슈로<br>업무 나누기</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">누가 무엇을 하는지 이슈에 적고,<br>PR을 합치면 이슈가 닫혀요</p>']
rows_c = [("8", "장바구니에 메뉴 담기", "kim"), ("9", "장바구니 수량 바꾸기", "lee"), ("10", "주문하기 버튼", "park"), ("6", "장바구니 합계가 0원으로 보여요", "park")]
card = [f'<div id="cov-list" style="position:absolute;left:1020px;top:300px;width:700px;background:#262D3A;border-radius:20px;padding:28px 36px;display:flex;flex-direction:column">',
        p(f"font-size:24px;font-weight:700;color:#8A93A3;margin-bottom:12px", "kim/cafe-app · Issues")]
for i, (n, t, u) in enumerate(rows_c):
    bd = "border-top:1px solid #3A4252;" if i else ""
    lbl = "bug" if n == "6" else "enhancement"
    card.append(f'<div style="display:flex;flex-direction:row;align-items:center;gap:18px;height:84px;{bd}">'
                f'<span style="width:22px;height:22px;border-radius:50%;border:4px solid #7FD18B;flex:none"></span>'
                + p(f"flex:1;font-size:28px;font-weight:700;color:#F6F5F1;white-space:nowrap", f'{e(t)} <span style="color:#8A93A3;font-weight:500">#{n}</span>')
                + label_pill(lbl, 18) + avatar(u, 40) + '</div>')
card.append('</div>')
cov += card
cov.append(shine(2, "cov-list"))
W("cover", cov, "팀 프로젝트에서 누가 무엇을 하는지 정하는 법을 다루는 챕터예요. 7강에서 팀 레포를 만들고, 12강에서 gh issue create로 이슈를 한 번 만들어 봤어요. 이번에는 이슈를 할 일 목록으로 써요. 기능을 이슈로 쪼개고, 담당자를 정하고, 이름표(브랜치)와 PR에 이슈 번호를 적으면 PR을 합칠 때 이슈가 저절로 닫혀요. 예제는 kim, lee, park 셋이 만드는 우리 카페 주문 앱(cafe-app)이에요. PR 리뷰는 14강(코드 리뷰와 PR 병합)에서 따로 다뤄요. 오른쪽 목록은 GitHub 이슈 목록을 다시 그린 화면이에요.", ("intro", "들어가기"))

ORDER.append("toc")   # written last, after page numbers are known

# =====================================================================================
# why: the group chat and two PRs for the same page
# =====================================================================================
o = [sec("why")] + head("들어가기", "단톡방에서 정하면 같은 화면을 둘이 만들어요", INK)
CH_X, CH_Y, CH_W, CH_H = L, 220, 700, 640
msgs = [("kim", "메뉴 목록 화면 누가 할래요?", "월 10:02"), ("park", "저는 첫 화면 할게요", "월 10:05"), ("lee", "메뉴는 제가 해 볼게요", "월 23:41"),
        ("kim", "사진 몇 장 올렸어요", "화 09:12"), ("kim", "메뉴 화면 제가 만들어서 PR 올렸어요", "수 14:30")]
ch = [f'<div id="chat" style="position:absolute;left:{CH_X}px;top:{CH_Y}px;width:{CH_W}px;height:{CH_H}px;box-sizing:border-box;background:#B7C9D9;border-radius:24px;padding:28px;'
      f'box-shadow:{SH_HERO};display:flex;flex-direction:column;gap:12px;overflow:hidden">',
      p(f"font-size:24px;font-weight:700;line-height:32px;color:{INK}", "우리 카페 팀 (3)")]
for i, (u, t, at) in enumerate(msgs):
    note = (p(f"margin:30px 0 0 18px;font-size:24px;font-weight:700;line-height:1.3;color:{OR};white-space:nowrap", "밤에 올린 한 줄이<br>아침 대화에 묻혔어요", bi("fade", 1) + DELAY(200))
            if i == 2 else "")
    ch.append(f'<div id="msg{i}" style="display:flex;flex-direction:row;gap:14px;align-items:flex-start">{avatar(u, 42)}'
              f'<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:18px;font-weight:700;line-height:24px;color:{SUB}", f"{u} · {at}")
              + p(f"font-size:26px;font-weight:500;line-height:35px;color:{INK};background:#FFFFFF;border-radius:4px 16px 16px 16px;padding:10px 18px;white-space:nowrap", e(t)) + '</div>' + note + '</div>')
ch.append('</div>')
o += ch
wl = block("b-pr-list")
WS = 20
WX = 856
WY = 330
o.append(term(wl, WX, WY, WS, tid="why-term", shadow=SH_SAT, title=title_of("kim")))
WW = twidth(wl, WS)
o.append(lab(WX, WY - 56, "수요일에 kim이 PR 목록을 봤어요", SUB, 28))
o.append(spot(1, target="msg2", pad=10))
r3 = ty(WY, 4, WS)
o.append(spot(2, WX + 20, r3 - 4, WW - 40, 2 * lh(WS) + 8))
o.append(lab(WX, WY + theight(len(wl), WS) + 24, "제목이 같은 PR이 두 개, 메뉴 화면을 둘이 만들었어요", RED, 30, order=2, at=DELAY(250)))
o.append(spot_off(3))
o.append(caption("누가 맡았는지, 다 끝났는지가 대화 속에 흩어져 있어요.", 900, order=3))
W("why", o, "할 일을 단톡방에서 정하면 같은 일을 둘이 하거나 아무도 안 하는 일이 생겨요. lee가 월요일 밤에 메뉴를 하겠다고 적었지만 다음 날 대화에 묻혔고, kim도 같은 화면을 만들어 PR을 올렸어요. 오른쪽 gh pr list에 제목이 같은 PR 두 개가 보여요. 학생들에게 실제로 이런 일이 있었는지 물어봐도 좋아요. 이번 자료는 이걸 이슈 하나에 담당자 한 명으로 막는 방법이에요. 단톡방은 다시 그린 화면이고, gh pr list 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# =====================================================================================
# map: the whole loop on one line
# =====================================================================================
o = [sec("map")] + head("들어가기", "이슈 하나가 PR로 닫히기까지", INK)
ST = [("이슈", "#3 메뉴 목록 화면 만들기", "gh issue create", BL), ("담당자", "lee", "--assignee lee", GR),
      ("이름표", "feature/3-menu-list", "git checkout -b", GR), ("PR", "본문에 Closes #3", "gh pr create", PUR), ("합치기", "이슈 #3이 닫혀요", "gh pr merge", PUR)]
MX0, MSTEP, MY = 230, 365, 430
o.append(hair(MX0, MY - 1, MSTEP * 4, "#CFCABF", h=4))
TAGY = MY - 78   # centre line of the #3 tag, between the step names and the circles
dpath = f"M{MX0},{TAGY} L{MX0 + MSTEP * 4},{TAGY}"
o.append(f'<svg {SV}><path id="map-path" d="{dpath}" fill="none" stroke="none"/></svg>')
for i, (t, v, c_, col) in enumerate(ST):
    cx = MX0 + i * MSTEP
    od = max(1, i)   # the first two stations come in together
    o.append(f'<div{bi("pop", od)} style="position:absolute;left:{cx - 46}px;top:{MY - 46}px;width:92px;height:92px;border-radius:50%;background:{col};'
             f'color:#FFFFFF;font-size:38px;font-weight:900;line-height:92px;text-align:center">{i + 1}</div>')
    o.append(lab(cx - 170, MY - 160, t, col, 34, order=od, w=340, align="center"))
    o.append(lab(cx - 170, MY + 70, e(v), INK, 28, order=od, w=340, align="center", mono=i in (2,)))
    o.append(lab(cx - 170, MY + 126, e(c_), SUB, 24, order=od, w=340, align="center", mono=True))
o.append(f'<div{PATH(4, "map-path", 2000)} style="position:absolute;left:{MX0 + MSTEP * 4 - 34}px;top:{TAGY - 20}px;width:68px;height:40px;border-radius:999px;'
         f'background:{OR};color:#FFFFFF;font-family:{MONO};font-size:25px;font-weight:700;line-height:40px;text-align:center;white-space:nowrap">#3</div>')
o.append(hair(L, 720, 1728))
pp = [("1파트", "좋은 이슈 쓰기", BL), ("2파트", "담당자, 라벨", GR), ("3파트", "이름표, PR, 닫힘", PUR), ("4파트", "보드로 한눈에", OR)]
for i, (a, b, c_) in enumerate(pp):
    o.append(lab(L + i * 440, 752, a, c_, 26))
    o.append(lab(L + i * 440, 794, b, INK, 30))
o.append(caption("이슈 번호 #3 하나가 이름표, 커밋, PR 본문까지 따라가요.", 900, order=5))
W("map", o, "이 자료 전체가 이 한 줄이에요. 기능을 이슈로 적고, 담당자를 정하고, 이름표에 이슈 번호를 넣고, PR 본문에 Closes #3을 적어요. 그 PR을 main에 합치면 이슈 #3이 저절로 닫혀요. 마지막 클릭에서 #3 표시가 처음부터 끝까지 따라가는 걸 보여 주세요. 아래 줄은 파트 순서예요. 이슈를 보는 보드는 4파트에서 봐요. 그림은 흐름을 설명하려고 그린 도식이에요.")

# =====================================================================================
# part 1: a good issue
# =====================================================================================
EB1 = "1. 좋은 이슈 쓰기"


def absp(x, y, text, size, color=INK, weight=400, mono=False, pid=None, extra=""):
    """Text placed at (x, y) inside a redrawn page, line-height fixed so positions are known."""
    i = f' id="{pid}"' if pid else ""
    fam = f"font-family:{MONO};" if mono else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{fam}font-size:{size}px;font-weight:{weight};line-height:{round(size * 1.35)}px;color:{color};white-space:nowrap;{extra}", text, i)


o = [sec("anatomy")] + head(EB1, "좋은 이슈는 제목, 할 일, 완료 조건이 있어요", BL) + [progress(1)]
IPX, IPY, IPW, IPH = L, 220, 1120, 690
OX, OY = IPX + 1, IPY + 1 + 52          # origin of the page area inside the browser frame
TASKS = ["메뉴 데이터 만들기 (이름, 가격)", "/menu 화면에 카드로 보여 주기", "가격에 천 단위 쉼표 넣기"]
pg = [absp(44, 34, f'메뉴 목록 화면 만들기 <span style="color:{GRAY};font-weight:400">#3</span>', 44, INK, 700, pid="ip-title"),
      f'<div style="position:absolute;left:44px;top:106px">{state_pill("open", 24)}</div>',
      absp(160, 108, "kim opened this issue", 24, SUB),
      f'<div style="position:absolute;left:44px;top:170px;width:{IPW - 90}px;height:1px;background:#D8DEE4"></div>',
      absp(44, 196, "메뉴 목록 화면을 만들어요.", 28),
      absp(44, 262, "할 일", 34, INK, 700, pid="ip-tasks-h")]
for i, t_ in enumerate(TASKS):
    pg.append(f'<div style="position:absolute;left:44px;top:{324 + i * 54}px">{checkbox(False, 30)}</div>')
    pg.append(absp(92, 318 + i * 54, e(t_), 30, pid="ip-task%d" % i))
pg += [absp(44, 500, "완료 조건", 34, INK, 700, pid="ip-done-h"),
       absp(44, 562, "• /menu에서 메뉴 6개가 이름, 가격과 함께 보여요", 30, pid="ip-done")]
o.append(browser(IPX, IPY, IPW, IPH, "github.com/kim/cafe-app/issues/3", "".join(pg), "issue-page", pad="0"))
o.append(f'<div id="ip-tasks" style="position:absolute;left:{OX + 30}px;top:{OY + 254}px;width:620px;height:236px"></div>')
RX = 1300
ann = [(OY + 34 + 30, "제목", "무엇을 만드는지 한 줄로", "ip-title", OX + 44 + tw("메뉴 목록 화면 만들기 #3", 44, False) + 20),
       (OY + 372 + 20, "할 일", "체크박스로 잘게 나눠요", "ip-tasks", OX + 92 + max(tw(t_, 30, False) for t_ in TASKS) + 20),
       (OY + 562 + 20, "완료 조건", "보고 확인할 수 있는 기준", "ip-done", OX + 44 + tw("• /menu에서 메뉴 6개가 이름, 가격과 함께 보여요", 30, False) + 20)]
for i, (yy, t_, d, tgt, px) in enumerate(ann, 1):
    o.append(lab(RX, yy - 26, t_, BL, 34, order=i, at=DELAY(150)))
    o.append(lab(RX, yy + 24, d, SUB, 28, order=i, at=DELAY(250)))
    o.append(lead(RX - 16, yy - 4, px, yy - 4, BL, order=i))
    o.append(spot(i, target=tgt, pad=14))
o.append(spot_off(4))
o.append(why("할 일과 완료 조건이 적혀 있으면 맡은 사람이 어디까지 하면 되는지 알아요."))
W("anatomy", o, "좋은 이슈는 처음 보는 팀원이 읽어도 무엇을 어디까지 할지 알 수 있어요. 제목은 만들 것을 한 줄로 적어요. 할 일은 체크박스 목록으로 잘게 나눠서 하나씩 지워 가요. 완료 조건은 다 됐는지 판단하는 기준이라, 보고 확인할 수 있게 적어요. 예를 들어 메뉴 화면 만들기 대신 /menu에서 메뉴 6개가 보인다처럼요. 학생들에게 메뉴 화면 만들기라고만 적힌 이슈를 받으면 언제 끝났다고 할지 물어보세요. 이슈 화면의 담당자와 라벨 칸은 2파트에서 봐요. 그림은 GitHub 이슈 화면을 다시 그린 화면이에요.", ("issue", "좋은 이슈 쓰기"))

# ---------- checklist: Markdown and how it shows ----------
o = [sec("checklist")] + head(EB1, "할 일은 - [ ] 로 적으면 체크박스가 돼요", BL)
cl = block("cat-body")
CS = 25
CX, CY = L, 240
o.append(term(cl, CX, CY, CS, tid="cl-term", title=title_of("kim")))
CTW = twidth(cl, CS)
# right: rendered
RX0, RY0 = 1010, 240
rend = [f'<div id="cl-rend" style="position:absolute;left:{RX0}px;top:{RY0}px;width:814px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;'
        f'box-shadow:{SH_HERO};padding:34px 40px;display:flex;flex-direction:column;gap:14px">',
        p(f"font-size:26px;color:{INK}", "메뉴 목록 화면을 만들어요."),
        p(f"font-size:32px;font-weight:700;color:{INK};margin-top:6px", f'<span{MARK(1)} style="color:{BL}">할 일</span>')]
for i, s in enumerate(["메뉴 데이터 만들기 (이름, 가격)", "/menu 화면에 카드로 보여 주기", "가격에 천 단위 쉼표 넣기"]):
    rend.append(f'<div style="display:flex;flex-direction:row;gap:14px;align-items:center">'
                + (f'<span id="cb0"{MARK(2)} style="display:inline-flex;border-radius:8px;box-shadow:0 0 0 4px {tint(OR, .35)}">{checkbox(False, 28)}</span>' if i == 0 else
                   f'<span{MARK(2)} style="display:inline-flex;border-radius:8px;box-shadow:0 0 0 4px {tint(OR, .35)}">{checkbox(False, 28)}</span>')
                + p(f"font-size:26px;color:{INK};white-space:nowrap", e(s)) + '</div>')
rend += [p(f"font-size:32px;font-weight:700;color:{INK};margin-top:6px", f'<span{MARK(1)} style="color:{BL}">완료 조건</span>'),
         p(f"font-size:26px;color:{INK};white-space:nowrap", "• /menu에서 메뉴 6개가 이름, 가격과 함께 보여요"),
         '</div>']
o += rend
# marks on the left side, same colors
hx, hy, hw, hh_ = tspan(cl, CX, CY, CS, "## 할 일")
o.append(f'<div{MARK(1)} style="position:absolute;left:{hx - 6:.0f}px;top:{hy:.0f}px;width:{hw + 12:.0f}px;height:{hh_}px;border-radius:6px;background:{tint(BL, .35)}"></div>')
hx2, hy2, hw2, _ = tspan(cl, CX, CY, CS, "## 완료 조건")
o.append(f'<div{MARK(1)} style="position:absolute;left:{hx2 - 6:.0f}px;top:{hy2:.0f}px;width:{hw2 + 12:.0f}px;height:{hh_}px;border-radius:6px;background:{tint(BL, .35)}"></div>')
for k in range(3):
    i0, c0 = tpos(cl, "- [ ]", 4 + k)
    o.append(f'<div{MARK(2)} style="position:absolute;left:{tx(CX, c0, CS) - 6:.0f}px;top:{ty(CY, i0, CS):.0f}px;width:{5 * CW * CS + 12:.0f}px;height:{lh(CS)}px;'
             f'border-radius:6px;background:{tint(OR, .4)}"></div>')
i0, c0 = tpos(cl, "- [ ]", 4)
ly0 = ty(CY, i0, CS) + lh(CS) / 2
o.append(f'<svg{bi("fade", 2)} {SV}><circle cx="{CX + CTW + 10:.0f}" cy="{ly0:.0f}" r="7" fill="{OR}"/></svg>')
o.append(link(2, CX + CTW + 10, ly0, RX0 + 34, RY0 + 170, OR))
o.append(lab(L, CY + theight(len(cl), CS) + 30, "## 은 소제목, - [ ] 는 빈 체크박스, - [x] 는 체크한 칸이에요.", INK, 30, order=3, w=1728))
o.append(lab(L, CY + theight(len(cl), CS) + 84, "이슈 화면에서 칸을 누르면 체크되고, 본문의 [ ]가 [x]로 바뀌어요.", SUB, 28, order=3, w=1728))
o.append(why("할 일을 체크박스로 나누면 몇 개가 끝났는지 이슈만 보고 알아요."))
W("checklist", o, "할 일 목록은 Markdown 문법으로 적어요. 왼쪽은 이슈 본문으로 쓸 menu-list.md 파일이고, 오른쪽은 GitHub이 그 글을 보여 주는 모양이에요. 첫 클릭에 파란 ## 소제목 두 개, 둘째 클릭에 주황 - [ ] 세 줄이 오른쪽 체크박스가 되는 걸 짝지어 보여 주세요. 대괄호 안에 빈칸이 꼭 하나 있어야 해요. 체크박스는 이슈 화면에서 바로 눌러 체크할 수 있고, GitHub은 목록 중 몇 개가 끝났는지를 이슈 위쪽에 보여 줘요. 이 파일은 다음 장들에서 gh issue create --body-file로 이슈 본문에 넣어요. 왼쪽 출력은 tools/demo.sh에서 실제로 실행한 결과이고, 오른쪽은 다시 그린 화면이에요.")

# ---------- template ----------
o = [sec("template")] + head(EB1, "자주 쓰는 모양은 이슈 템플릿으로 저장해요", BL)
TPL = ["---", "name: 기능 만들기", "about: 화면이나 기능 하나를 맡을 때 써요", "title: ''", "labels: enhancement", "assignees: ''", "---", "",
       "## 할 일", "- [ ] ", "", "## 완료 조건", "- "]
TS = 25
TX, TY = L, 300
tl = [("o", s) for s in TPL]
TWW = 820
o.append(lab(TX, TY - 60, ".github/ISSUE_TEMPLATE/feature.md", INK, 30, mono=True))
o.append(term(tl, TX, TY, TS, w=TWW, tid="tpl-file", title="feature.md"))
o.append(lspot(1, TX, TY, TWW, theight(len(tl), TS), ty(TY, 0, TS), 7 * lh(TS), bg=T_BG, bar=BL))
o.append(lspot(2, TX, TY, TWW, theight(len(tl), TS), ty(TY, 8, TS), 5 * lh(TS), bg=T_BG, bar=BL))
o.append(lspot_off(3))
# right: the chooser that New issue shows
CHX, CHY, CHW = 1010, 260, 814
chooser = [p(f"font-size:30px;font-weight:700;color:{INK}", "Create new issue"),
           p(f"font-size:22px;color:{SUB};margin:6px 0 18px", "kim/cafe-app")]
for i, (n, a) in enumerate([("기능 만들기", "화면이나 기능 하나를 맡을 때 써요"), ("버그 제보", "고장 난 곳을 알릴 때 써요"), ("Blank issue", "")]):
    bd = "border-top:1px solid #D8DEE4;" if i else ""
    chooser.append(f'<div id="ch{i}" style="{bd}padding:18px 12px;display:flex;flex-direction:column;gap:6px">'
                   + p(f"font-size:28px;font-weight:700;color:{INK if i < 2 else SUB}", e(n)) + (p(f"font-size:22px;color:{SUB}", e(a)) if a else "") + '</div>')
o.append(browser(CHX, CHY, CHW, 520, "github.com/kim/cafe-app/issues/new/choose", "".join(chooser), "chooser", pad="28px 40px"))
ny = ty(TY, 1, TS) + lh(TS) / 2
o.append(f'<svg{bi("fade", 1)} {SV}><circle cx="{TX + TWW + 10:.0f}" cy="{ny:.0f}" r="7" fill="{BL}"/></svg>')
o.append(link(1, TX + TWW + 10, ny, CHX + 36, CHY + 52 + 28 + 100 + 30, BL))
o.append(lab(CHX, CHY + 560, "name과 about이 이 목록에 보여요.", BL, 28, order=1, at=DELAY(300)))
o.append(lab(CHX, CHY + 606, "본문 칸에는 아래쪽 내용이 미리 들어가요.", SUB, 28, order=2))
o.append(lab(CHX, CHY + 652, "기본 이름표(main)에 올려야 목록에 나와요.", OR, 28, order=3))
o.append(why("템플릿이 있으면 누가 이슈를 만들어도 같은 칸이 채워져 있어요."))
W("template", o, "이슈 템플릿은 레포의 .github/ISSUE_TEMPLATE 폴더에 두는 Markdown 파일이에요. 맨 위 --- 사이에 name과 about을 꼭 적어야 하고, title, labels, assignees는 비워 둬도 돼요. 첫 클릭은 위쪽 설정 부분이에요. name과 about은 New issue를 누르면 나오는 목록에 보여요. 둘째 클릭은 아래쪽으로, 이슈를 열면 본문 칸에 미리 들어가는 내용이에요. 템플릿은 기본 이름표인 main에 있어야 목록에 나와서, 만든 파일은 PR로 main에 합쳐요. 템플릿을 고르지 않고 빈 이슈로 쓸 수도 있어요. 레포 Settings의 Set up templates로 만들 수도 있어요. 폼 모양의 .yml 템플릿은 다루지 않아요. 파일 형식은 docs.github.com의 Configuring issue templates for your repository를 따랐고, 오른쪽은 다시 그린 화면이에요.")

# =====================================================================================
# part 2: assignee and label
# =====================================================================================
EB2 = "2. 담당자와 라벨"
o = [sec("create")] + head(EB2, "--assignee와 --label로 맡을 사람과 종류를 같이 적어요", GR) + [progress(2)]
cr_wrap = ['gh issue create --title "메뉴 목록 화면 만들기"', "--assignee lee --label enhancement", "--body-file ../menu-list.md"]
crl = block("create", wrap=cr_wrap)
CRS = 30
CRX, CRY = L, 250
o.append(term(crl, CRX, CRY, CRS, w=1728, tid="cr-term", title=title_of("kim")))
CRH = theight(len(crl), CRS)
marks = [("--assignee lee", "맡을 사람 (GitHub 아이디)", GR, 1), ("--label enhancement", "종류: 기능", BL, 2), ("--body-file ../menu-list.md", "본문은 앞에서 만든 파일", OR, 3)]
LBY = CRY + CRH + 70
for k, (t, d, col, od) in enumerate(marks):
    x, y, w, h = tspan(crl, CRX, CRY, CRS, t)
    o.append(underline(od, x, x + w, y + h - 4, col))
    lx = L + k * 590
    o.append(lab(lx, LBY, e(t.split()[0]), col, 30, order=od, mono=True, at=DELAY(200)))
    o.append(lab(lx, LBY + 48, d, SUB, 28, order=od, at=DELAY(250)))
x, y, w, h = tspan(crl, CRX, CRY, CRS, "https://github.com/kim/cafe-app/issues/3")
o.append(run(4, CRX + 12, y, 1704, h))
o.append(lab(x + w + 30, y, "#3이 만들어졌어요", T_OK, 28, order=4, extra=f"line-height:{h}px"))
o.append(why("만들 때 담당자를 같이 적으면 이슈가 생기는 순간부터 누가 맡았는지 보여요."))
W("create", o, "12강에서 쓴 gh issue create에 옵션 세 개를 더해요. --assignee는 이슈를 맡을 사람의 GitHub 아이디예요. --label은 이슈의 종류이고, 여기서는 기능이라는 뜻의 enhancement를 붙였어요. --body-file은 본문을 파일에서 읽어요. 앞 장에서 만든 menu-list.md의 할 일과 완료 조건이 그대로 본문이 돼요. 마지막 줄의 주소가 새 이슈예요. 이 레포에는 이슈 두 개가 먼저 있어서 #3이 됐어요. 담당자로 지정할 수 있는 사람은 레포에 쓰기 권한이 있는 사람, 즉 7강에서 Collaborators로 초대한 팀원이에요. 한 이슈에 여러 명을 넣을 수 있지만 한 명으로 정해야 누가 맡았는지 분명해요. 화면 폭 때문에 명령을 \\로 나눠 적었어요. 터미널에 이렇게 쳐도 한 줄로 실행돼요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("assign", "담당자와 라벨"))

# ---------- assignee filter ----------
o = [sec("assignee")] + head(EB2, "내가 맡은 이슈만 보려면 --assignee @me", GR)
al = block("list-lee")
ml = block("list-me")
AS = 25
AX, AY = L, 240
o.append(term(al, AX, AY, AS, tid="as-kim", title=title_of("kim")))
AH = theight(len(al), AS)
BY = AY + AH + 70
o.append(term(ml, AX, BY, AS, tid="as-lee", title=title_of("lee"), attrs=bi("rise", 2)))
x, y, w, h = tspan(al, AX, AY, AS, "lee", 0)
o.append(f'<div{MARK(1)} style="position:absolute;left:{x - 4:.0f}px;top:{y:.0f}px;width:{w + 8:.0f}px;height:{h}px;border-radius:6px;background:{tint(GR, .45)}"></div>')
x2, y2, w2, h2 = tspan(ml, AX, BY, AS, "@me", 0)
o.append(f'<div{MARK(2)} style="position:absolute;left:{x2 - 4:.0f}px;top:{y2:.0f}px;width:{w2 + 8:.0f}px;height:{h2}px;border-radius:6px;background:{tint(GR, .45)}"></div>')
ARX = AX + twidth(al, AS) + 60
o.append(lab(ARX, AY + 100, "kim이 볼 때", SUB, 26, order=1))
o.append(lab(ARX, AY + 140, "lee가 맡은 이슈", GR, 32, order=1))
o.append(lab(ARX, BY + 100, "lee가 볼 때", SUB, 26, order=2, at=DELAY(200)))
o.append(lab(ARX, BY + 140, "@me = 지금 로그인한 나", GR, 32, order=2, at=DELAY(200)))
o.append(pulse(3, "as-kim"))
o.append(lab(ARX, BY + 260, "두 결과가 같아요.<br>아침마다 @me로 내 일을 봐요.", INK, 30, order=3, w=600))
o.append(why("@me로 찾으면 자기 아이디를 적지 않아도 누가 쳐도 자기 일만 나와요."))
W("assignee", o, "gh issue list에 --assignee를 붙이면 그 사람이 맡은 이슈만 보여요. 위는 kim이 lee의 일을 찾은 거예요. 아래는 lee가 자기 컴퓨터에서 @me로 찾은 거예요. @me는 지금 gh에 로그인한 사람을 뜻해서, 팀원 누구나 같은 명령으로 자기 일을 볼 수 있어요. 두 결과가 같다는 걸 짚어 주세요. 필터를 쓰면 gh가 that matches your search라고 알려 줘요. 담당자를 나중에 바꾸려면 gh issue edit 3 --add-assignee 아이디를 써요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- labels ----------
o = [sec("labels")] + head(EB2, "라벨은 기능과 버그 두 개만 써도 충분해요", GR)
names = ["bug", "documentation", "duplicate", "enhancement", "good first issue", "help wanted", "invalid", "question", "wontfix", "accessibility"]
desc = {"bug": "버그 · 고장 난 곳", "enhancement": "기능 · 새로 만들 것"}
LX, LY, LCOL, LROW = L, 260, 4, 110
for i, n in enumerate(names):
    cx = LX + (i % LCOL) * 440
    cy = LY + (i // LCOL) * LROW
    keep = n in desc
    veil = (f'<div{bi("fade", 1)} style="position:absolute;left:-6px;top:-6px;right:-6px;bottom:-6px;border-radius:999px;background:{tint(BG, .82)}"></div>'
            if not keep else "")
    o.append(f'<div id="lb-{i}" style="position:absolute;left:{cx}px;top:{cy}px;display:flex">{label_pill(n, 30)}{veil}</div>')
o.append(lab(LX, LY - 60, "새 레포에 처음부터 있는 라벨 10개", SUB, 28))
for k, n in enumerate(["enhancement", "bug"]):
    i = names.index(n)
    cx = LX + (i % LCOL) * 440
    cy = LY + (i // LCOL) * LROW
    o.append(ring(2 + k, cx, cy, pill_w(n, 30), 49, RED if n == "bug" else BL))
o.append(hair(L, 640, 1728))
o.append(lab(L, 672, "기능", BL, 34, order=2))
o.append(lab(L + 130, 672, "--label enhancement", INK, 32, order=2, mono=True))
o.append(lab(L + 860, 672, "버그", RED, 34, order=3))
o.append(lab(L + 990, 672, "--label bug", INK, 32, order=3, mono=True))
o.append(hair(L, 750, 1728))
o.append(lab(L, 782, "마감이 있는 묶음은 Milestone", SUB, 28, order=4))
o.append(lab(L + 440, 780, '--milestone "1차 발표"', INK, 30, order=4, mono=True))
o.append(lab(L, 840, "라벨 목록은 gh label list로 봐요.", SUB, 28, order=4))
o.append(why("라벨이 적으면 누구나 같은 라벨을 골라요. 많으면 고를 때마다 헷갈려요."))
W("labels", o, "새 레포에는 bug, enhancement처럼 기본 라벨 10개가 이미 있어요. 우리 팀은 기능이면 enhancement, 버그면 bug 두 개만 써요. 첫 클릭에 나머지를 흐리게 하고 두 개만 남겨요. 라벨 이름은 영어 그대로 적어야 해요. 없는 이름을 적으면 오류가 나는데, 마지막 문제 해결 표에서 봐요. 라벨을 새로 만들려면 쓰기 권한이 필요해요. 마감이 있는 이슈 묶음은 Milestone으로 묶을 수 있어요. 레포의 Issues 탭 Milestones에서 먼저 만들고 --milestone 이름으로 붙여요. 짧은 팀 프로젝트라면 안 써도 돼요. 기본 라벨 목록은 docs.github.com의 Managing labels를 따랐고, 라벨 모양은 다시 그린 화면이에요.")

# ---------- view ----------
o = [sec("view")] + head(EB2, "맡은 이슈는 gh issue view 번호로 열어 봐요", GR)
vl = block("view", squeeze=True)
VS = 25
VX, VY = L, 215
VW = twidth(vl, VS) + 40
o.append(term(vl, VX, VY, VS, w=VW, tid="v-term", title=title_of("lee")))
VH = theight(len(vl), VS)
vann = [("Assignees: lee (lee)", "담당자", GR, 1), ("Labels: enhancement", "라벨", BL, 1), ("[ ] 메뉴 데이터 만들기 (이름, 가격)", "할 일 체크박스", OR, 2),
        ("https://github.com/kim/cafe-app/issues/3", "브라우저로 열려면 --web", PUR, 3)]
VLX = VX + VW + 70
for t, d, col, od in vann:
    x, y, w, h = tspan(vl, VX, VY, VS, t)
    o.append(lead(VLX - 14, y + h / 2, x + w + 14, y + h / 2, col, order=od))
    o.append(lab(VLX, y + h / 2 - 18, d, col, 26, order=od, at=DELAY(200)))
x, y, w, h = tspan(vl, VX, VY, VS, "Assignees: lee (lee)")
o.append(zoom(1, VX, VY + TP + TB, VW, 4 * lh(VS), pad=60, max_scale=2))
o.append(zoom_off(2))
o.append(lab(VLX, VY + VH + 30, "이슈 번호 하나면 터미널에서 다 봐요", INK, 30, order=3))
W("view", o, "gh issue view 번호는 이슈 하나를 터미널에 보여 줘요. lee가 맡은 #3을 열었어요. 첫 클릭에 위쪽을 크게 보여 주며 Open 상태, 담당자, 라벨을 짚어요. 둘째 클릭은 본문이에요. Markdown 체크박스가 [ ]로 보여요. 마지막 줄은 웹 주소예요. 브라우저에서 보고 싶으면 gh issue view 3 --web을 쳐요. 댓글까지 보려면 --comments를 붙여요. 빈 줄 몇 개를 줄여서 옮겼어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# =====================================================================================
# part 3: branch, PR and Closes
# =====================================================================================
EB3 = "3. 이름표와 PR로 닫기"
o = [sec("branch")] + head(EB3, "이름표와 커밋에 이슈 번호를 넣어요", PUR) + [progress(3)]
BN = [("feature/", "무슨 일 (3강의 타입)", GR), ("3", "이슈 번호", OR), ("-menu-list", "하는 일", BL)]
BX, BY0, BS = L + 200, 220, 70
cx = BX
spans = []
for k, (t, d, col) in enumerate(BN):
    w = tw(t, BS)
    spans.append(f'<span style="color:{col}">{e(t)}</span>')
    mid = cx + w / 2
    o.append(f'<div{bi("fade", k + 1)} style="position:absolute;left:{mid - 1:.0f}px;top:{BY0 + BS * 1.3 + 4:.0f}px;width:3px;height:34px;background:{col}"></div>')
    o.append(lab(mid - 200 - (50 if k == 0 else 0), BY0 + BS * 1.3 + 46, d, col, 28, order=k + 1, w=400, align="center", kind="pop"))
    cx += w
o.insert(len(o) - 2 * len(BN), p(f"position:absolute;left:{BX}px;top:{BY0}px;font-family:{MONO};font-size:{BS}px;font-weight:700;line-height:1.3;white-space:pre", "".join(spans)))
bl = block("branch") + block("add") + block("commit")
GS = 30
GX, GY = L, 470
o.append(term(bl, GX, GY, GS, tid="br-term", title=title_of("lee")))
x, y, w, h = tspan(bl, GX, GY, GS, "(#3)", 3)
o.append(box(4, x - 3, y + 3, w + 6, h - 6, OR, width=4))
GWW = twidth(bl, GS)
o.append(lab(GX + GWW + 50, y - 4, "커밋 메시지에도 (#3)", OR, 30, order=4, at=DELAY(200)))
o.append(lab(GX + GWW + 50, y + 44, "이슈 #3 화면에 이 커밋이<br>연결돼서 보여요", SUB, 26, order=4, w=420, at=DELAY(300)))
o.append(why("이름표에 번호가 있으면 이름표 목록만 봐도 어느 이슈의 작업인지 알아요."))
W("branch", o, "lee가 #3 작업을 시작해요. 3강에서 정한 타입/하는-일 규칙에 이슈 번호를 끼워서 feature/3-menu-list라고 지어요. 버그를 고치는 이름표라면 fix/6-cart-total처럼 써요. 커밋 메시지는 Conventional Commits 그대로 쓰고 끝에 (#3)을 붙였어요. #과 숫자를 적으면 GitHub이 그 커밋을 이슈 #3 화면에 연결해서 보여 줘요. 이렇게 적는 것만으로는 이슈가 닫히지 않아요. 닫는 건 다음 장의 PR 본문이에요. git add는 출력이 없어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("close", "이름표와 PR로 닫기"))

# ---------- PR with Closes ----------
o = [sec("pr-closes")] + head(EB3, "PR 본문에 Closes #3 을 적어요", PUR)
push = D["push"]["out"]
pl = block("push", keep=[len(push) - 2, len(push) - 1]) + block("pr-create")
PS = 25
PX, PY = L, 220
o.append(term(pl, PX, PY, PS, tid="pr-term", title=title_of("lee")))
x, y, w, h = tspan(pl, PX, PY, PS, '--body "Closes #3"')
o.append(ring(1, x, y, w, h, PUR))
PWW = twidth(pl, PS)
vl2 = block("pr-view", squeeze=True)
QS = 20
QX, QY = L, PY + theight(len(pl), PS) + 50
o.append(term(vl2, QX, QY, QS, tid="prv-term", title=title_of("kim"), attrs=bi("rise", 2)))
x2, y2, w2, h2 = tspan(vl2, QX, QY, QS, "Closes #3")
o.append(box(3, x2 - 8, y2 + 2, w2 + 16, h2 - 4, PUR))
QWW = twidth(vl2, QS)
xm, ym, wm, hm = tspan(vl2, QX, QY, QS, "into main")
o.append(underline(3, xm, xm + wm, ym + hm - 3, PUR))
NX = max(QX + QWW, PX + PWW) + 44
o.append(lab(NX, y2 - 34, "PR #4를 main에<br>합치면 #3이 닫혀요", PUR, 32, order=3, w=380, at=DELAY(250)))
o.append(lab(NX, QY + 8, "kim이 PR을 열어 봤어요", SUB, 26, order=2))
o.append(lab(NX, PY + 70, "이름표를 먼저 push", SUB, 26))
o.append(why("Closes를 적어 두면 합친 뒤에 이슈를 따로 찾아서 닫지 않아도 돼요."))
W("pr-closes", o, "12강에서처럼 이름표를 먼저 push하고 gh pr create를 쳐요. 이번에는 --body에 Closes #3을 적어요. Closes 뒤에 이슈 번호를 적으면 GitHub이 이 PR과 이슈 #3을 연결해요. 아래는 kim이 gh pr view 4로 PR을 연 모양이에요. lee wants to merge 1 commit into main이라고 PR이 main으로 간다는 걸 보여 줘요. PR과 이슈는 번호를 같이 써서 PR이 #4가 됐어요. 리뷰를 하고 합치는 과정은 14강(코드 리뷰와 PR 병합)에서 봐요. push 출력은 마지막 두 줄만 옮겼어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- merged: compare with 11 ----------
o = [sec("merged")] + head(EB3, "합치면 이슈가 닫혀요. Closes가 없으면 그대로예요", PUR)
lft = block("b-approve") + block("b-merge") + block("b-issue-list")
rgt = block("approve") + block("merge") + block("list-after")
MS = 18
lw = twidth(lft, MS)
rw = twidth(rgt, MS)
MW = max(lw, rw)
LXX, RXX, MYY = L, L + MW + 48, 290
o.append(lab(LXX, MYY - 64, "본문에 Closes가 없을 때 (12강처럼)", RED, 28))
o.append(term(lft, LXX, MYY, MS, w=MW, tid="m-left", title=title_of("kim")))
o.append(lab(RXX, MYY - 64, "본문에 Closes #3", GR, 28, order=2))
o.append(term(rgt, RXX, MYY, MS, w=MW, tid="m-right", title=title_of("kim"), attrs=bi("rise", 2)))
x, y, w, h = tspan(lft, LXX, MYY, MS, "#1  ")
o.append(spot(1, LXX + 12, y - 4, MW - 24, h + 8))
MH = theight(max(len(lft), len(rgt)), MS)
o.append(lab(LXX, MYY + MH + 30, "PR은 합쳤는데 이슈 #1이 열려 있어요.<br>누가 직접 닫아야 해요.", RED, 28, order=1, w=MW, at=DELAY(250)))
x, y, w, h = tspan(rgt, RXX, MYY, MS, "#2  ")
o.append(spot(3, RXX + 12, y - 4 - lh(MS), MW - 24, 3 * lh(MS) + 8))
o.append(lab(RXX, MYY + MH + 30, "#3이 목록에서 빠졌어요.<br>--state closed에서 보여요.", GR, 28, order=3, w=MW, at=DELAY(250)))
o.append(spot_off(4))
o.append(caption("두 터미널은 명령이 같아요. 다른 건 PR 본문 한 줄이에요.", 900, order=4))
W("merged", o, "합칠 때 이슈가 닫히는지는 PR 본문에 Closes가 있는지로 갈려요. 왼쪽은 이슈를 쓰기 전 장면이에요. PR을 합쳤지만 본문에 Closes가 없어서 이슈 #1이 Open으로 남았어요. 12강에서 이슈 #1과 PR #2를 만들었을 때도 이랬어요. 오른쪽은 Closes #3을 적은 PR #4를 합친 뒤예요. gh issue list에 #3이 없어요. gh issue list --state closed로 보면 #3이 닫힌 이슈에 나와요. 두 터미널은 명령이 같고 PR 본문만 달라요. 두 쪽 모두 kim이 14강에서처럼 리뷰하고 승인한 뒤에 합쳐요. 13강에서 합치기 버튼을 Squash 하나만 켰으니 --squash를 붙여요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- keywords ----------
o = [sec("keywords")] + head(EB3, "닫는 낱말은 close, fix, resolve 세 가지예요", PUR)
KW = [["close", "closes", "closed"], ["fix", "fixes", "fixed"], ["resolve", "resolves", "resolved"]]
KX, KY = L + 40, 250
for r, row in enumerate(KW):
    for c, k in enumerate(row):
        o.append(lab(KX + c * 330, KY + r * 96, f"{e(k)} #3", PUR if c == 1 else INK, 40, mono=True, order=1, at=DELAY((r * 3 + c) * 60)))
o.append(hair(KX + 1040, KY - 10, 2, h=300))
o.append(lab(KX + 1100, KY, "대문자, 콜론도 돼요", SUB, 28))
o.append(lab(KX + 1100, KY + 46, "CLOSES: #3", INK, 34, mono=True))
o.append(lab(KX + 1100, KY + 140, "기능은 Closes,", SUB, 28))
o.append(lab(KX + 1100, KY + 186, "버그는 Fixes를 많이 써요", SUB, 28))
o.append(hair(L, 600, 1728))
o.append(lab(L, 630, "이슈 여럿을 닫을 때는 번호마다 낱말을 붙여요", INK, 34, order=2))
o.append(lab(L, 700, f'Closes #8<span{MARK(3)} style="color:{GR};background:{tint(GR, .18)};border-radius:6px">, closes</span> #9', INK, 40, order=2, mono=True))
o.append(lab(L, 780, "다른 레포 이슈는 kim/other-repo#3 처럼 레포 이름을 붙여요.", SUB, 28, order=3))
o.append(lab(L, 830, "커밋 메시지의 Closes #3도 그 커밋이 main에 들어가면 닫혀요.", SUB, 28, order=3))
W("keywords", o, "GitHub이 알아듣는 닫는 낱말은 close, fix, resolve와 그 변형 아홉 개예요. 대문자로 적거나 뒤에 콜론을 붙여도 돼요. 뜻은 모두 같지만 기능은 Closes, 버그는 Fixes를 많이 써요. 이슈 여럿을 한 PR로 닫을 때는 번호마다 낱말을 붙여요. Closes #8, #9처럼 낱말을 한 번만 쓰지 말고 Closes #8, closes #9처럼 적어요. 공식 문서도 이슈마다 전체 문법을 쓰라고 해요. 커밋 메시지에 Closes #3을 적어도 그 커밋이 main에 들어가면 이슈가 닫혀요. 다만 앞 장처럼 (#3)만 적은 건 연결만 되고 닫지는 않아요. 낱말 목록과 규칙은 docs.github.com의 Linking a pull request to an issue를 따랐어요.")

# ---------- dev trap ----------
o = [sec("dev-trap")] + head(EB3, "main이 아닌 이름표로 합치면 닫히지 않아요", RED)
dl1 = block("dev-pr")
dl2 = block("dev-merge") + block("dev-view", keep=[0, 1, 2]) + block("dev-close")
DS = 25
DX, DY = L, 230
o.append(term(dl1, DX, DY, DS, tid="d1", title=title_of("park")))
x, y, w, h = tspan(dl1, DX, DY, DS, "--base dev")
o.append(underline(1, x, x + w, y + h - 4, RED))
o.append(lab(x, DY + theight(len(dl1), DS) + 12, "dev로 가는 PR", RED, 28, order=1))
DY2 = DY + theight(len(dl1), DS) + 66
OPEN_I = tpos(dl2, "Open •")[0]
o.append(term(dl2, DX, DY2, DS, tid="d2", title=title_of("kim"), line_attrs={OPEN_I: ' id="d-open"'}))
o.append(shake(2, "d-open"))
x, y, w, h = tspan(dl2, DX, DY2, DS, "Open")
o.append(box(2, x - 6, y + 2, w + 12, h - 4, RED))
D2W = twidth(dl2, DS)
o.append(lab(DX + D2W + 50, y - 10, "합쳤는데 #2가 Open", RED, 32, order=2, at=DELAY(300)))
x, y, w, h = tspan(dl2, DX, DY2, DS, "✓ Closed issue")
o.append(lab(DX + D2W + 50, y - 10, "직접 닫고 댓글로 남겨요", GR, 32, order=3))
o.append(caption("Closes는 기본 이름표(main)로 합칠 때만 동작해요.", 940, order=4))
W("dev-trap", o, "PR이 main이 아닌 이름표로 가면 본문의 Closes는 동작하지 않아요. 어떤 팀은 dev 이름표를 따로 두고 기능을 먼저 거기에 모아요. park이 --base dev로 PR #5를 만들고 Closes #2를 적었어요. 승인 1개 규칙은 main에만 걸어서 dev로는 바로 합쳐져요. 합치는 방식은 레포 전체 설정이라 여기서도 --squash예요. 합쳤지만 gh issue view 2를 보면 아직 Open이에요. 공식 문서는 PR이 기본 이름표를 향할 때만 본문의 낱말로 이슈를 연결하고, 다른 이름표를 향하면 낱말을 무시한다고 적어요. 이럴 때는 gh issue close 번호 --comment로 직접 닫고 어디에 합쳤는지 남겨요. 우리 과정처럼 main 하나로 PR을 받으면 신경 쓸 일이 없어요. 이슈 보기 출력은 앞 세 줄만 옮겼어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# =====================================================================================
# part 4: Projects board
# =====================================================================================
EB4 = "4. Projects 보드"
o = [sec("board")] + head(EB4, "Projects 보드로 누가 무엇을 하는지 한눈에 봐요", OR) + [progress(4)]
BX0, BY0, BWW, BHH = L, 220, 1728, 580
COLS = [("Todo", [("10", "주문하기 버튼", "park", "enhancement"), ("6", "장바구니 합계가 0원으로 보여요", "park", "bug")]),
        ("In Progress", [("8", "장바구니에 메뉴 담기", "kim", "enhancement"), ("9", "장바구니 수량 바꾸기", "lee", "enhancement")]),
        ("Done", [("3", "메뉴 목록 화면 만들기", "lee", "enhancement")])]
CWID, CGAP, CTOP, CH_, CARD_H = 520, 24, 120, 380, 104


def bcard(n, t_, u, lb, x, y, extra="", cid=None, attrs=""):
    i = f' id="{cid}"' if cid else ""
    return (f'<div{i}{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{CWID - 32}px;height:{CARD_H}px;box-sizing:border-box;background:#FFFFFF;'
            f'border:1px solid #D0D7DE;border-radius:10px;{extra}">'
            + absp(18, 12, f"cafe-app #{n}", 20, GRAY)
            + absp(18, 52, e(t_), 24, INK, 700)
            + f'<div style="position:absolute;right:16px;top:54px;display:flex;flex-direction:row;gap:10px;align-items:center">{label_pill(lb, 16)}{avatar(u, 30)}</div></div>')


inner = [absp(36, 20, "우리 카페 앱", 30, INK, 700), absp(36, 74, "Board", 22, INK, 700, extra=f"border-bottom:3px solid {OR};padding-bottom:6px"),
         absp(130, 74, "Table", 22, SUB), f'<div style="position:absolute;left:36px;top:112px;width:{BWW - 74}px;height:1px;background:#D8DEE4"></div>']
SLOT = []
for ci, (name, cards) in enumerate(COLS):
    cx0 = 36 + ci * (CWID + CGAP)
    inner.append(f'<div style="position:absolute;left:{cx0}px;top:{CTOP + 8}px;width:{CWID}px;height:{CH_}px;background:#F3F4F6;border-radius:14px"></div>')
    inner.append(absp(cx0 + 16, CTOP + 22, e(name), 24, INK, 700))
    for k, (n, t_, u, lb) in enumerate(cards):
        yk = CTOP + 70 + k * (CARD_H + 12)
        SLOT.append((n, cx0 + 16, yk))
        if n != "9":
            inner.append(bcard(n, t_, u, lb, cx0 + 16, yk))
o.append(browser(BX0, BY0, BWW, BHH, "github.com/users/kim/projects/1", "".join(inner), "board", pad="0"))
# card #9 starts in In Progress and slides to Done (morph: the same card, data-m="c9", in both places; the PDF shows Done)
OXB, OYB = BX0 + 1, BY0 + 1 + 52
c9x0, c9y = OXB + 36 + (CWID + CGAP) + 16, OYB + CTOP + 70 + CARD_H + 12
c9x1 = OXB + 36 + 2 * (CWID + CGAP) + 16
WRAP = f"position:absolute;top:{c9y}px;width:{CWID - 32}px;height:{CARD_H}px"
o.append(f'<div id="card9-from"{MORPH_FROM()} style="left:{c9x0}px;{WRAP}">'
         + bcard("9", "장바구니 수량 바꾸기", "lee", "enhancement", 0, 0, attrs=' data-m="c9"') + '</div>')
o.append(f'<div id="card9"{MORPH(2, "card9-from")} style="left:{c9x1}px;{WRAP}">'
         + bcard("9", "장바구니 수량 바꾸기", "lee", "enhancement", 0, 0, f"border:2px solid {OR};box-shadow:0 10px 24px rgba(29,35,48,.18);", attrs=' data-m="c9"') + '</div>')
o.append(lab(L, 826, "이슈를 닫거나 PR을 합치면 Done으로 옮겨져요 (기본 자동화)", OR, 30, order=2, at=DELAY(900)))
o.append(hair(L, 886, 1728))
o.append(lab(L, 906, "만들기", GRAY, 26))
o.append(lab(L + 130, 904, "내 프로필 › Projects › New project › Board", INK, 28))
o.append(lab(L + 980, 906, "넣기", GRAY, 26))
o.append(lab(L + 1060, 904, "Add item에 이슈 주소 붙여넣기", INK, 28))
o.append(why("보드에 이슈를 모으면 단톡방을 뒤지지 않고도 누가 어디까지 했는지 보여요.", order=3))
W("board", o, "GitHub Projects는 이슈를 카드로 모아 보는 보드예요. 칸은 Todo, In Progress, Done이고 카드를 끌어서 옮겨요. 카드마다 담당자 얼굴과 라벨이 보여서 누가 무엇을 하는지 한눈에 들어와요. 첫 클릭에서 lee의 #9 카드가 In Progress에서 Done으로 옮겨 가요. 새 프로젝트에는 이슈가 닫히거나 PR이 합쳐지면 Done으로 옮기는 자동화가 처음부터 켜져 있어서 손으로 옮기지 않아도 돼요. 만들기는 내 프로필의 Projects 탭에서 New project를 누르고 Board를 골라요. 이슈는 Add item에 이슈 주소를 붙여 넣어 넣어요. 상태를 정하기 전의 카드는 No Status 칸에 모여요. gh issue create에 --project 이름을 붙여 바로 넣을 수도 있는데, 먼저 gh auth refresh -s project로 권한을 더해야 해요. 보드는 docs.github.com의 Quickstart for Projects와 Using the built-in automations를 보고 다시 그린 화면이에요.", ("board", "Projects 보드"))

# =====================================================================================
# part 5: real cases and summary
# =====================================================================================
EB5 = "5. 실제 상황"
o = [sec("split")] + head(EB5, "이슈가 너무 크면 한 사람 몫으로 쪼개요", RED) + [progress(5)]
big = ["담기", "수량", "합계", "비우기", "주문 버튼", "빈 장바구니 안내", "새로고침해도 남기"]
o.append(lab(L, 230, f'장바구니 기능 만들기 <span style="color:{GRAY}">#7</span>', INK, 40))
o.append(lab(L, 290, "kim이 맡았지만 일주일이 지나도 시작을 못 했어요", SUB, 28))
cx = L
chips = []
for k, t in enumerate(big):
    chips.append(f'<span style="display:inline-block;font-size:28px;font-weight:700;color:{INK};background:#FFFFFF;border:2px solid {LINE};border-radius:12px;padding:8px 18px;margin-right:14px;white-space:nowrap">{e(t)}</span>')
o.append(p(f"position:absolute;left:{L}px;top:350px;white-space:nowrap", "".join(chips), STAGGER(1, 90)))
sl = block("split-close") + block("split-list", keep=[0, 1, 2, 3, 4, 5])
SS = 25
SX, SY = L, 450
o.append(term(sl, SX, SY, SS, tid="sp-term", title=title_of("kim"), attrs=bi("rise", 2)))
x, y, w, h = tspan(sl, SX, SY, SS, "#10  ")
SWW = twidth(sl, SS)
o.append(run(3, SX + 12, y, SWW - 24, 3 * lh(SS)))
o.append(lab(SX + SWW + 50, y - 8, "셋이 하나씩 맡았어요", GR, 30, order=3))
o.append(lab(SX + SWW + 50, y + 44, "본문에 #7에서 나눴어요", SUB, 26, order=3))
o.append(lab(SX + SWW + 50, SY + 110, "#7은 닫고 어디로<br>나눴는지 남겨요", INK, 28, order=2, w=440))
o.append(caption("할 일이 다섯 개를 넘거나 둘 이상이 손대야 하면 쪼갤 때예요.", 940, order=4))
W("split", o, "이슈 하나가 너무 크면 맡은 사람이 어디서 시작할지 몰라서 멈춰요. #7 장바구니 기능 만들기에는 일곱 가지가 들어 있어요. kim이 같은 방식으로 gh issue create를 세 번 쳐서 #8 담기, #9 수량, #10 주문 버튼으로 나누고 kim, lee, park이 하나씩 맡았어요. 새 이슈 본문에는 #7에서 나눴어요라고 적어서 연결해요. 원래 #7은 gh issue close 7 --comment로 닫고 어디로 나눴는지 남겨요. 한 사람이 며칠 안에 끝낼 크기, 완료 조건을 한두 줄로 적을 수 있는 크기면 알맞아요. 이슈 만드는 명령 세 개는 길어서 옮기지 않았어요. 아래 목록에는 다른 이슈 둘도 있어서 위쪽 세 줄만 짚어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.", ("real", "실제 상황과 정리"))

# ---------- bug report ----------
o = [sec("bug")] + head(EB5, "버그는 다시 해 볼 수 있게 적고 bug 라벨을 붙여요", RED)
BUG = ["## 어떻게 하면 생기나요", "1. /menu에서 아메리카노를 담아요", "2. /cart로 가요", "", "## 기대한 것", "합계 4,500원", "", "## 실제로 본 것", "합계 0원"]
bgl = [("o", s) for s in BUG]
BGS = 25
BGX, BGY = L, 290
BGW = 600
o.append(lab(BGX, BGY - 60, "~/practice/bug.md", INK, 28, mono=True))
o.append(term(bgl, BGX, BGY, BGS, w=BGW, tid="bug-file", title="bug.md"))
BGH = theight(len(bgl), BGS)
o.append(lspot(1, BGX, BGY, BGW, BGH, ty(BGY, 0, BGS), 3 * lh(BGS), bg=T_BG, bar=RED))
o.append(lspot(2, BGX, BGY, BGW, BGH, ty(BGY, 4, BGS), 5 * lh(BGS), bg=T_BG, bar=RED))
o.append(lspot_off(3))
bcr = block("bug-create", wrap=["gh issue create", '--title "장바구니 합계가 0원으로 보여요"', "--label bug --assignee park --body-file ../bug.md"])
bb = bcr + block("bug-branch")
BRS = 25
BRX, BRY = BGX + BGW + 40, 250
o.append(term(bb, BRX, BRY, BRS, tid="bug-term", title=title_of("park"), attrs=bi("rise", 3)))
BRH = theight(len(bb), BRS)
x, y, w, h = tspan(bb, BRX, BRY, BRS, "fix/6-cart-total", len(bb) - 2)
o.append(underline(4, x, x + w, y + h - 3, RED))
o.append(lab(BRX, BRY + BRH + 30, "고친 PR 본문에는", SUB, 28, order=4))
o.append(lab(BRX, BRY + BRH + 76, "Fixes #6", RED, 40, order=4, mono=True))
o.append(lab(BRX + 330, BRY + BRH + 84, "합치면 #6이 닫혀요", INK, 30, order=4))
o.append(lab(BGX, BGY + BGH + 30, "재현 순서, 기대한 것, 실제로 본 것", RED, 30, order=2, at=DELAY(200)))
W("bug", o, "버그 이슈는 다른 사람이 따라 해서 같은 버그를 볼 수 있게 적어요. park이 장바구니 합계가 0원으로 나오는 걸 찾았어요. 첫 클릭은 어떻게 하면 생기는지 순서예요. 둘째 클릭은 기대한 것과 실제로 본 것이에요. 두 값이 나란히 있으면 고친 뒤에 무엇을 확인할지 바로 알아요. 오류 메시지가 있으면 글자 그대로 붙여요. 이 모양을 버그 제보 템플릿으로 저장해 두면 편해요. 이슈는 bug 라벨로 만들고 #6이 됐어요. 고치는 이름표는 fix/6-cart-total이고, PR 본문에는 Fixes #6을 적어요. 화면 폭 때문에 명령을 \\로 나눠 적었어요. 출력은 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- trouble ----------
o = [sec("trouble")] + head("정리", "막히면 이 표를 봐요", RED)
el = D["err-label"]["out"][-1]
ev = D["err-view"]["out"][-1]
tr = [(el, "레포에 없는 라벨 이름이에요", "gh label list"),
      (ev, "없는 이슈 번호예요", "gh issue list"),
      ("PR을 합쳤는데 이슈가 Open이에요", "Closes가 없거나 PR이 main이 아닌 곳으로 갔어요", "gh issue close 번호"),
      ("--project로 보드에 바로 넣고 싶어요", "project 권한이 먼저 필요해요", "gh auth refresh -s project"),
      ("같은 이슈를 둘이 하고 있어요", "담당자를 안 정했어요", "gh issue edit 번호\n--add-assignee 아이디")]


def brk(t, at):
    """Escape t and break the line after `at` (long messages wrap where we choose, not mid-word)."""
    k = t.find(at)
    return e(t) if k < 0 else e(t[:k + len(at)]) + "<br>" + e(t[k + len(at):].lstrip())


def rows(x, y, w, data, cols_, row_h, order_of=None, at_of=None, kind="fade"):
    o_ = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o_.append(hair(x, yy, w))
        for (cx_, cw_, st), cell in zip(cols_, r):
            o_.append(p(f"position:absolute;left:{x + cx_}px;top:{yy}px;width:{cw_}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell}</span>",
                        bi(kind, od) + (at_of(i) if at_of and od else "")))
    o_.append(hair(x, y + len(data) * row_h, w))
    return o_


o.append(lab(L, 216, "보이는 것", GRAY, 26))
o.append(lab(L + 860, 216, "원인", GRAY, 26))
o.append(lab(L + 1320, 216, "칠 것", GRAY, 26))
cols_ = [(0, 840, "line-height:1.3"), (860, 440, f"font-size:26px;line-height:1.35;color:{SUB}"),
         (1320, 408, f"font-family:{MONO};font-size:24px;font-weight:700;line-height:1.35;color:{INK}")]
data = []
for q, a_, c_ in tr:
    if q.isascii() and q[0] != "-":
        qh = f'<span style="display:block;font-family:{MONO};font-size:22px;font-weight:700;line-height:1.45;color:{RED}">{brk(q, "pull request")}</span>'
    else:
        qh = f'<span style="font-size:28px;font-weight:700;color:{INK}">{e(q)}</span>'
    data.append([qh, e(a_), "<br>".join(e(x) for x in c_.split("\n"))])
o += rows(L, 266, 1728, data, cols_, 128, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 120), kind="rise")
W("trouble", o, "막혔을 때 위에서부터 맞는 줄을 찾아요. 1번은 --label에 레포에 없는 이름(feature)을 적었을 때예요. 라벨 이름은 gh label list로 확인하고 enhancement처럼 그대로 적어요. 2번은 없는 번호를 열었을 때예요. 3번은 3파트에서 본 두 경우예요. gh pr view로 PR 본문과 into main을 확인하고, 이미 합쳤다면 직접 닫아요. 4번은 gh issue create --help 맨 위에 적힌 안내예요. --project로 이슈를 보드에 바로 넣으려면 gh 로그인에 project 권한을 더해야 해요. 5번은 담당자를 나중에 넣는 명령이에요. 1번과 2번 오류는 tools/demo.sh에서 실제로 실행한 결과예요.")

# ---------- cheatsheet ----------
o = [f'<section id="cheatsheet" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("이슈 만들기", BL, [('gh issue create', "제목, 본문"), ("--assignee lee", "담당자"), ("--label bug", "종류 (enhancement, bug)"), ("--body-file 파일", "할 일, 완료 조건")]),
          ("이슈 보기", GR, [("gh issue list", "열린 이슈"), ("--assignee @me", "내 일만"), ("gh issue view 3", "이슈 하나"), ("--state closed", "닫힌 이슈")]),
          ("이슈 닫기", PUR, [("feature/3-menu-list", "이름표에 번호"), ('"feat: ... (#3)"', "커밋에 번호"), ('--body "Closes #3"', "PR 본문"), ("gh issue close 3", "직접 닫기")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 40, 230, 2, h=560))
    o.append(lab(x, 230, e(t), c, 34))
    for j, (k, d) in enumerate(rr):
        o.append(lab(x, 306 + j * 122, e(k), INK, 32, mono=True))
        o.append(lab(x, 356 + j * 122, e(d), SUB, 26))
o.append(hair(L, 830, 1728))
o.append(lab(L, 860, "이슈 하나에 담당자 한 명, 이름표에 번호, PR에 Closes.", INK, 36))
o.append(lab(L, 922, "Closes는 main으로 합칠 때만 이슈를 닫아요.", SUB, 30))
W("cheatsheet", o, "오늘 본 내용을 세 묶음으로 모았어요. 이슈를 만들 때 담당자, 라벨, 본문 파일을 같이 적고, 내 일은 --assignee @me로 봐요. 작업은 이슈 번호를 넣은 이름표에서 하고, PR 본문에 Closes 번호를 적어요. main으로 합치면 이슈가 닫혀요. 다른 이름표로 합쳤다면 직접 닫아요. 팀 프로젝트를 시작할 때 이 장을 띄워 두고 기능 목록을 이슈로 옮겨 보세요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [(BL, "좋은 이슈 쓰기", "제목, 할 일 체크박스, 완료 조건, 이슈 템플릿", "anatomy", "template"),
          (GR, "담당자와 라벨", "--assignee, @me, 라벨 두 개, gh issue view", "create", "view"),
          (PUR, "이름표와 PR로 닫기", "이름표 번호, Closes #3, 닫는 낱말, main이 아닐 때", "branch", "dev-trap"),
          (OR, "Projects 보드", "Todo, In Progress, Done과 자동으로 옮기기", "board", "board"),
          (RED, "실제 상황", "큰 이슈 쪼개기, 버그 제보", "split", "bug")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts_, 1):
    y = 216 + (i - 1) * 132
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 22, str(i), c, 64, weight=900))
    t.append(lab(L + 120, y + 18, h_, INK, 38))
    t.append(lab(L + 120, y + 76, e(s_), SUB, 26))
    pg = f"{page[a]}쪽" if a == b else f"{page[a]}–{page[b]}쪽"
    t.append(lab(L + 1428, y + 40, pg, GRAY, 32, w=300, align="right"))
t.append(hair(L, 216 + 5 * 132, 1728))
t.append(lab(L, 920, f"{page['why']}–{page['map']}쪽은 들어가기, {page['trouble']}–{page['cheatsheet']}쪽은 막힐 때 보는 표와 한 장 요약이에요.", SUB, 28))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('팀 협업 실전 묶음이라 필요한 파트부터 골라 봐도 돼요. 팀 프로젝트를 시작하기 전에 1, 2파트로 이슈를 만들고 나누는 법을 보고, 작업이 시작되면 3파트로 PR과 이슈를 이어요. 보드는 팀이 원할 때 4파트를 봐요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "이슈로 업무 나누기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
for sid, what, x, y, w, h, need in BOXES:
    bad = []
    if x + w > 1920 - 40 or x + need > 1920 - 40:
        bad.append(f"right edge {x + max(w, need):.0f}")
    if y + h > 1080 - 20:
        bad.append(f"bottom {y + h:.0f}")
    if x + max(w, need) > 1920 - 28 - 260 and y + h > 1080 - 16 - 60:
        bad.append("bottom-right corner")
    if need > w + 1:
        bad.append(f"text {need:.0f} wider than box {w:.0f}")
    if os.environ.get("GEN_BOXES"):
        print("BOX", sid, what, int(x), int(y), int(max(w, need)), int(h))
    if bad:
        print("CHECK", sid, what, int(x), int(y), int(w), int(h), "; ".join(bad))
