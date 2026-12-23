"""Generates every slide of the deck "API 키와 환경 변수 관리" and slides/deck.json.

Story: kim pastes DATABASE_URL into the class chat, then commits .env.local to the team repo cafe-app.
The deck sorts secret values from plain ones (NEXT_PUBLIC_ goes to the browser, 102 and 114), splits
"code in the repo" from "values outside it" (.env.example, a team vault, Vercel environment variables,
103), shows GitHub push protection (GH013) and what it does not catch, then the order after a leak:
change the key first (Supabase database password), put the new value in the vault and Vercel, take the file
out of git (git rm --cached from 04), and only then does each person write the new value in .env.local.
Old commits still hold the old value, which is why the key comes first.

Terminal output: tools/demo.sh (real git 2.54 in a temporary folder, saved to tools/demo-output.txt).
The NEXT_PUBLIC_ build output and the 28P01 error come from chapter 114's real runs
(114-supabase-database/tools/out). The chat window, the Proton Pass, Vercel and Supabase screens and the GH013
push message are redrawn from official docs; the notes of each slide say where the words come from.

Layout rules (Stageshow, tools/DESIGN.md): one focal object per slide, labels attached with leader
lines, hairline rows instead of cards, terminals sized to their lines, nothing past x=1824.
Highlights (tools/HIGHLIGHT.md): slam and shine on the cover, ring, count, line spotlight, slide-in
satellite, path dots, mark, pen box, stagger with delay, cursor, shake, zoom, dim, text change, pulse,
underline, part progress. No typing effect and no wipe on text.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403  (spot, ring, lspot, zoom, MARK, STAGGER, DIM, DELAY, PATH, shake ...)
pen_box = box

OUT = sys.argv[1] if len(sys.argv) > 1 else "slides"
if not os.path.isabs(OUT):
    OUT = os.path.join(TOOLS, "..", OUT)
os.makedirs(OUT, exist_ok=True)

SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180"
KIM, LEE, PARK, GH = BL, GR, OR, PUR          # people and GitHub keep one color each through the deck
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96          # side gutter
RIGHT = 1824    # nothing goes past this x
WARN = []
P = "~/practice/cafe-app"


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


def tw(s, size, mono=True):
    """Width estimate in px. Chromium rounds each glyph advance to whole pixels, so in monospace text an ASCII
    character is round(0.6 * size) px (16px at 26px, 14px at 24px) and Hangul (Noto Sans KR) round(0.92 * size) px.
    ● falls back to a 1em glyph."""
    if mono:
        a, h = round(0.6 * size), round(0.92 * size)
        return float(sum(h if (0xAC00 <= ord(c) <= 0xD7A3 or 0x3130 <= ord(c) <= 0x318F) else size if c == "●" else a for c in s))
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


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    if sid not in ORDER:
        ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade"):
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color):
    if tw(plain(title), 56, False) > 1728:
        WARN.append(f"title too wide: {title}")
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("비밀 가려내기", BL), ("나눠 주기", GR), ("push protection", PUR), ("새어 나갔을 때", RED)]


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


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at=""):
    if w is None:
        width = max(tw(plain(t), size, mono) for t in text.split("<br>"))
        if x + width > RIGHT + 2:
            WARN.append(f"label past {RIGHT}: x={x} w={width:.0f} {plain(text)[:40]}")
    elif x + w > RIGHT + 2:
        WARN.append(f"label box past {RIGHT}: x={x} w={w} {plain(text)[:40]}")
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3, at=""):
    """A thin leader line from a label (x1, y1) to the thing it explains (x2, y2), ending in a dot."""
    sv = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
    d = (f'<svg{bi("fade", order)}{at} {sv}><circle cx="{x2}" cy="{y2}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)}{at} {sv}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path d="M{x1},{y1} L{x2},{y2}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None, at=""):
    mk = (f'<defs><marker id="ah{zlib.crc32(d.encode()) % 99999}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{zlib.crc32(d.encode()) % 99999})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    # a dashed line cannot be drawn with the dash trick, so it fades in
    return (f'<svg{bi("fade" if dashed else "draw", order)}{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def pring(order, x, y, w, h, color=RED, px=26, py=22):
    """highlight.ring() with its padding set: px, py px outside the box instead of 26, 22."""
    return ring(order, x - (px - 26), y - (py - 22), w + 2 * (px - 26), h + 2 * (py - 22), color)


def lbox(order, x, y, w, h, color=RED):
    """A pen box hugging one terminal line: lines sit too close together for a ring (HIGHLIGHT.md)."""
    return pen_box(order, x - 3, y + 1, w + 6, h - 2, color, width=4, r=6)


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def chip(text, color=INK, size=28, bg="#ECEAE3", cid=None, strike=False, extra=""):
    i = f' id="{cid}"' if cid else ""
    st = "text-decoration:line-through;text-decoration-thickness:4px;" if strike else ""
    return (f'<span{i} style="display:inline-block;font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.3;color:{color};background:{bg};'
            f'border-radius:10px;padding:6px 16px;white-space:nowrap;{st}{extra}">{e(text)}</span>')


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def why(text, order=None):
    """The "왜 이렇게 쓰나요?" line, bottom left, the first time a new idea appears."""
    w = 26 * 2 + tw("왜 이렇게 쓰나요?", 24, False) + 18 + tw(text, 24, False)
    if w > 1480:
        WARN.append(f"why box too wide ({w:.0f}px): {text}")
    return (f'<div id="why"{bi("rise", order)} style="position:absolute;left:{L}px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;'
            f'flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF6FA;border:2px solid #A9D7E6">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:#1C6E8C;white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", e(text)) + '</div>')


def rows(x, y, w, data, cols, row_h, order_of=None, at_of=None, kind="fade", ids=None):
    """Hairline rows (no cards). cols: list of (x offset, width, style); data rows are lists of html strings."""
    o = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o.append(hair(x, yy, w))
        rid = f' id="{ids[i]}"' if ids else ""
        cells = []
        for (cx, cw, st), cell in zip(cols, r):
            cells.append(p(f"position:absolute;left:{cx}px;top:0;width:{cw}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell}</span>"))
        o.append(f'<div{rid}{bi(kind, od)}{(at_of(i) if at_of and od else "")} style="position:absolute;left:{x}px;top:{yy}px;width:{w}px;height:{row_h}px">' + "".join(cells) + '</div>')
    o.append(hair(x, y + len(data) * row_h, w))
    return o


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP, TX = 44, 24, 32  # title bar height, top/bottom padding, side padding


def ty(top, i, size):
    """Top of line i inside a terminal placed at `top`."""
    return top + TP + TB + i * lh(size)


def tx(left, prefix, size):
    """x where the text after `prefix` starts in a terminal line."""
    return round(left + TX + tw(prefix, size))


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def ltext(l):
    """The plain text of a terminal line, to measure it."""
    if l[0] == "$":
        return f"{l[1]} $ {plain(l[2]) if len(l) > 3 and l[3] == 'raw' else l[2]}"
    return plain(l[1]) if l[0] == "r" else l[1].expandtabs(8)


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        cmd = l[2] if len(l) > 3 and l[3] == "raw" else e(l[2])
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> {cmd}')
    if kind == "r":     # raw html (spans with ids for highlights)
        return p(st + f"color:{l[2] if len(l) > 2 else T_OUT}", l[1])
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    t = l[1].expandtabs(8)
    return p(st + f"color:{col}", e(t) if t else "&#160;")


def term(lines, left, top, w=None, size=28, tid="term", attrs="", title=None, tcolor=None, h=None, shadow=None, extra=""):
    need = max(tw(ltext(l), size) for l in lines) + 2 * TX + 8
    if w is None:
        w = round(need)
    elif need > w:
        WARN.append(f"terminal {tid}: lines need {need:.0f}px, box is {w}px")
    if left + w > RIGHT + 2:
        WARN.append(f"terminal {tid} past {RIGHT}: {left}+{w}")
    hh = h or theight(len(lines), size)
    sh = f"box-shadow:{shadow};" if shadow else ""
    ttl = ""
    if title:
        dot = f'<span style="display:inline-block;width:14px;height:14px;border-radius:7px;background:{tcolor};margin-right:10px;vertical-align:1px"></span>' if tcolor else ""
        ttl = p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM};white-space:nowrap", dot + e(title))
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;box-sizing:border-box;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px {TX}px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + ttl + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o), w


# ---------- real output (tools/demo.sh) ----------
DEMO = {}


def load_demo():
    cur = None
    with open(os.path.join(TOOLS, "demo-output.txt"), encoding="utf-8") as f:
        for raw in f:
            s = raw.rstrip("\n")
            if s.startswith("=== "):
                cur = s[4:].split(":")[0]
                DEMO[cur] = []
            elif cur is None or s.startswith("##### "):
                continue
            elif s.startswith("$ "):
                DEMO[cur].append((s[2:], []))
            elif DEMO[cur]:
                DEMO[cur][-1][1].append(s)
    for k in DEMO:
        for _, out in DEMO[k]:
            while out and out[-1] == "":
                out.pop()


load_demo()


def out(step, cmd):
    for c, o in DEMO[step]:
        if c == cmd:
            if cmd == "ls -a":   # the terminal window shows ls across, the saved output has one name per line
                return ["  ".join(o)]
            return o
    raise KeyError(f"{step}: {cmd}")


def sh(step, cmds, prompt=P, kinds=None):
    """Terminal lines for commands of one demo step, each followed by its real output."""
    lines = []
    for c in cmds:
        lines.append(("$", prompt, c))
        for t in out(step, c):
            k = (kinds or {}).get(t, "o")
            lines.append((k, t))
    return lines


H1 = re.search(r"\(root-commit\) (\w+)\]", "\n".join(out("leak", 'git commit -m "feat: 메뉴 화면 첫 버전"'))).group(1)
H2 = re.search(r"\[main (\w+)\]", "\n".join(out("untrack", 'git commit -m "chore: .env.local을 기록에서 빼고 .env.example 추가"'))).group(1)
OLDPW, NEWPW = "old-pass-1111", "new-pass-2222"
assert OLDPW in out("teammate", "cat .env.local")[2]


def find(lines, needle):
    for i, l in enumerate(lines):
        if needle in ltext(l):
            return i
    raise KeyError(needle)


def mark_at(lines, i, needle, size, left, top, prefix_from_line=True):
    """Box (x, y, w, h) of `needle` inside terminal line i."""
    t = ltext(lines[i])
    k = t.index(needle)
    x = tx(left, t[:k], size)
    return x, ty(top, i, size), round(tw(needle, size)), lh(size)


# =====================================================================================
# cover
# =====================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 16강</p>',
       f'<h1{SLAM(1)} style="font-size:96px;font-weight:900;line-height:1.15;color:#F6F5F1">API 키와<br>환경 변수 관리</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">값은 레포 밖에서 나누고,<br>새면 키부터 바꿔요</p>']
cl = sh("after", ["git check-ignore -v .env.local", "git status --short"]) + [("d", "")]
ct, cw = term(cl, 964, 0, size=25, tid="cov-term", extra="background:#262D3A")
ct, cw = term(cl, RIGHT - cw, 540 - theight(len(cl), 25) // 2, size=25, tid="cov-term", extra="background:#262D3A")
cov.append(ct)
cov.append(shine(2, "cov-term"))
W("cover", cov, "DB 주소나 API 키 같은 비밀 값을 팀원과 어떻게 나누는지, 새어 나갔을 때 무엇부터 하는지 모은 챕터예요. "
  "순서대로 듣는 중이면 지금은 6쪽까지와 3파트, 실습 1번부터 4번까지만 봐요. 2강과 4강만 알면 돼요. .env.local은 Next.js 9강, Vercel은 Next.js 10강, DATABASE_URL은 Supabase 2강에서 나와요. 나머지는 Next.js 10강까지 마친 뒤 돌아와서 봐요. "
  "팀 레포 cafe-app 하나로 kim, lee, park 세 사람이 같이 작업하는 장면이에요. "
  "오른쪽 터미널은 .env.local이 .gitignore에 걸려서 git status에 안 나오는 모습이에요. 이 자료의 끝에서 만드는 상태예요. "
  "터미널 출력은 tools/demo.sh로 임시 폴더에서 실제로 실행한 결과예요.", ("intro", "들어가기"))

ORDER.append("toc")   # written last, after page numbers are known

# =====================================================================================
# why-chat: a redrawn group chat
# =====================================================================================
o = [sec("why-chat")] + head("들어가기", "DB 주소를 단체방에 붙이면 방에 있는 모두가 봐요", INK)
CH_X, CH_Y, CH_W, CH_H = 96, 200, 1160, 740
o.append(f'<div id="chat" style="position:absolute;left:{CH_X}px;top:{CH_Y}px;width:{CH_W}px;height:{CH_H}px;background:#EEF1F5;border-radius:24px;box-shadow:{SH_HERO};overflow:hidden">'
         f'<div style="height:84px;background:#FFFFFF;display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 36px;border-bottom:1px solid #DDE2EA">'
         + p(f"font-size:30px;font-weight:700;color:{INK}", "수업 단체방") + p(f"font-size:28px;font-weight:700;color:{GRAY}", "32") + '</div></div>')


def bubble(x, y, who, color, body, mine=False, bid=None, w=None, mono=False, size=28, lhr=1.45):
    i = f' id="{bid}"' if bid else ""
    fam = f"font-family:{MONO};" if mono else ""
    bg = tint(KIM, .14) if mine else "#FFFFFF"
    nm = "" if mine else p(f"position:absolute;left:{x}px;top:{y}px;font-size:24px;font-weight:700;color:{color}", e(who))
    yy = y if mine else y + 36
    wd = f"width:{w}px;box-sizing:border-box;" if w else "white-space:nowrap;"
    return nm + p(f"position:absolute;left:{x}px;top:{yy}px;{wd}{fam}font-size:{size}px;line-height:{lhr};color:{INK};background:{bg};border-radius:20px;padding:16px 24px", body, i)


o.append(bubble(CH_X + 40, CH_Y + 120, "lee", LEE, "로컬에서 DB 연결이 안 돼요. 주소 좀 알려 주세요"))
URL1 = "DATABASE_URL=postgresql://postgres.abcd:"
URL3 = "@pooler.example.com:6543/postgres"   # the password gets a line of its own, so the ring has room
BW = round(max(tw(URL1, 26), tw(URL3, 26))) + 48 + 8
BX = CH_X + CH_W - 40 - BW
BY = CH_Y + 270
BLH = 1.8   # roomy lines so the ring around the password stays off the lines above and below
BL_ = round(26 * BLH)
o.append(bubble(BX, BY, "kim", KIM, f'{e(URL1)}<br><span id="pw">{e(OLDPW)}</span><br>{e(URL3)}', mine=True, bid="paste", w=BW, mono=True, size=26, lhr=BLH))
o.append(lab(BX - 130, BY + 32 + 3 * BL_ - 40, "읽음 31", GRAY, 24, kind="count", order=2, lid="read", extra="font-weight:700"))
o.append(bubble(CH_X + 40, BY + 190, "park", PARK, "저도 이거 그대로 쓸게요"))
o.append(bubble(CH_X + 40, BY + 330, "lee", LEE, "고마워요. 캡처해 둘게요"))
pwx = BX + 24
o.append(pring(1, pwx, BY + 16 + BL_, round(tw(OLDPW, 26)), BL_, RED, px=20, py=2))
PWY = BY + 16 + round(BL_ * 1.5)
o.append(lead(1396, PWY, BX + BW + 14, PWY, RED, order=1, at=DELAY(300)))
o.append(lab(1410, PWY - 22, "비밀번호가<br>그대로 보여요", RED, 32, order=1, at=DELAY(300)))
o.append(lab(1410, PWY + 120, "읽은 사람 31명,<br>알림 미리보기,<br>캡처에 남아요", INK, 32, order=2, at=DELAY(200)))
o.append(lab(1410, PWY + 320, "메시지를 지워도<br>되돌릴 수 없어요", GRAY, 28, order=3))
W("why-chat", o, "급할 때 DB 주소를 단체방에 붙이는 일이 생각보다 자주 생겨요. "
  "DATABASE_URL에는 접속 비밀번호가 그대로 들어 있어요. Supabase 2강에서 본 Supabase 연결 문자열이에요. "
  "방에 있는 사람은 모두 읽을 수 있고, 알림 미리보기나 캡처, 다른 기기에도 남아요. 나중에 메시지를 지워도 이미 본 사람에게서 되찾을 수는 없어요. "
  "수강생에게 물어봐요. 지금 단체방에서 비밀번호처럼 보이는 걸 본 적이 있나요? "
  "이 단체방 화면은 특정 메신저가 아니라 흔한 모양을 단순하게 다시 그린 그림이에요. 주소와 비밀번호는 지어낸 예시예요.")

# =====================================================================================
# why-commit: kim commits .env.local, lee clones it
# =====================================================================================
o = [sec("why-commit")] + head("들어가기", ".env.local까지 커밋하면 clone하는 사람 모두가 받아요", INK)
kl = sh("leak", ["git add .", 'git commit -m "feat: 메뉴 화면 첫 버전"', "git push origin main"])
KS = 24
KX, KY = L, 196
kt, kw = term(kl, KX, KY, size=KS, tid="kim-term", title="kim의 터미널", tcolor=KIM, shadow=SH_HERO)
o.append(kt)
r_env = find(kl, "create mode 100644 .env.local")
r_push = find(kl, "[new branch]")
KH = theight(len(kl), KS)
o.append(lspot(1, KX, KY, kw, KH, ty(KY, r_env, KS), lh(KS), bg=T_BG, bar=OR))
lx = KX + kw + 48
o.append(lab(lx, ty(KY, r_env, KS) - 6, "비밀 값이 든 파일도<br>같이 기록돼요", OR, 30, order=1, at=DELAY(150)))
o.append(lspot(2, KX, KY, kw, KH, ty(KY, r_push, KS), lh(KS), bg=T_BG, bar=OR))
o.append(lab(lx, ty(KY, r_push, KS) - 6, "GitHub에 올라갔어요", OR, 30, order=2, at=DELAY(150)))
o.append(lspot_off(3))
ll = sh("teammate", ["ls -a", "cat .env.local"])
LS_ = 24
lt_w = round(max(tw(ltext(l), LS_) for l in ll)) + 2 * TX + 8
LX_, LY_ = RIGHT - lt_w, KY + KH - 10
lt, _ = term(ll, LX_, LY_, size=LS_, tid="lee-term", title="lee의 터미널 · git clone 다음", tcolor=LEE, shadow=SH_SAT, attrs=SLIDE(3, 0, 120))
o.append(lt)
r_pw = find(ll, OLDPW)
x, y, w_, h_ = mark_at(ll, r_pw, OLDPW, LS_, LX_, LY_)
o.append(lbox(4, x, y, w_, h_, RED))
if LY_ + theight(len(ll), LS_) > 1000:
    WARN.append("why-commit: lee terminal too low")
W("why-commit", o, "이번엔 단체방 대신 레포로 새는 경우예요. .gitignore가 없는 새 레포에서 git add .을 치면 .env.local도 같이 담겨요. "
  "커밋 결과의 create mode 줄에 .env.local이 보여요. push하면 GitHub에 올라가요. "
  "lee가 이 레포를 clone하면 .env.local이 같이 오고, cat으로 열면 kim의 DB 비밀번호가 그대로 보여요. "
  "레포가 공개면 GitHub를 보는 누구나, 비공개여도 레포에 초대된 사람과 앞으로 clone할 사람 모두가 받아요. "
  "git add 바로 전에 git status --short를 쳤다면 ?? .env.local이 먼저 보였을 거예요. "
  "터미널 출력은 tools/demo.sh로 임시 폴더에서 실제로 실행한 결과예요. GitHub 대신 로컬 저장소를 썼고, 주소만 github.com으로 바꿔 적었어요. ls는 터미널 창에서 보이는 모양대로 가로로 옮겼어요.")

# =====================================================================================
# map: code goes through the repo, values go around it
# =====================================================================================
o = [sec("map")] + head("들어가기", "코드는 레포로, 값은 레포 밖 길로 나눠요", INK)
GH_X, GH_Y, GH_W, GH_H = L, 300, 470, 440
VA_X, VA_Y, VA_W, VA_H = 1354, 300, 470, 440
o.append(lab(GH_X, 232, "코드 · git clone, pull", GRAY, 28))
o.append(lab(VA_X, 232, "값 · 레포 밖에서 따로", OR, 28))
ghc = [chip("app/"), chip("package.json"), chip(".gitignore"), chip(".env.example", GR, bg=tint(GR, .12)),
       chip(".env.local", RED, bg=tint(RED, .08), cid="map-struck", strike=True)]
o.append(f'<div id="map-gh" style="position:absolute;left:{GH_X}px;top:{GH_Y}px;width:{GH_W}px;height:{GH_H}px;box-sizing:border-box;background:{CARD};border:3px solid {GH};border-radius:20px;'
         f'padding:28px 32px;display:flex;flex-direction:column;gap:16px;align-items:flex-start;box-shadow:{SH_HERO}">'
         + p(f"font-size:30px;font-weight:700;color:{GH};white-space:nowrap", "GitHub · kim/cafe-app") + "".join(ghc) + '</div>')
vrows = "".join(
    f'<div style="display:flex;flex-direction:row;gap:16px;align-items:center">{chip(k, size=24)}{p(f"font-size:30px;font-weight:700;color:{GRAY};letter-spacing:2px", "••••••")}</div>'
    for k in ("DATABASE_URL", "MENU_API_URL"))
o.append(f'<div id="map-vault" style="position:absolute;left:{VA_X}px;top:{VA_Y}px;width:{VA_W}px;height:{VA_H}px;box-sizing:border-box;background:{CARD};border:3px solid {OR};border-radius:20px;'
         f'padding:28px 32px;display:flex;flex-direction:column;gap:20px;align-items:flex-start;box-shadow:{SH_HERO}">'
         + p(f"font-size:30px;font-weight:700;color:{OR};white-space:nowrap", "팀 공유 볼트") + vrows
         + p(f"font-size:24px;line-height:1.4;color:{SUB}", "비밀번호 관리 도구에서<br>팀원만 볼 수 있는 곳") + '</div>')
DESTS = [("kim 노트북", KIM, ".env.local"), ("lee 노트북", LEE, ".env.local"), ("park 노트북", PARK, ".env.local"), ("Vercel", INK, "환경 변수")]
DX, DW, DH = 760, 400, 120
for i, (nm, c, v) in enumerate(DESTS):
    y = 236 + i * 172
    o.append(f'<div id="dest{i}" style="position:absolute;left:{DX}px;top:{y}px;width:{DW}px;height:{DH}px;box-sizing:border-box;background:{CARD};border:2px solid {LINE};border-radius:16px;'
             f'padding:14px 22px;display:flex;flex-direction:column;gap:10px">'
             + p(f"font-size:24px;font-weight:700;color:{c};white-space:nowrap", e(nm))
             + f'<div style="display:flex;flex-direction:row;gap:12px">{chip("코드", GRAY, 22)}{chip(v, OR, 22, tint(OR, .12))}</div></div>')
    my = y + DH // 2 + 18
    o.append(path_svg(f"M{GH_X + GH_W},{GH_Y + GH_H // 2} C{GH_X + GH_W + 100},{GH_Y + GH_H // 2} {DX - 100},{my} {DX - 4},{my}", "#A9A49A", order=1, width=4))
    o.append(path_svg(f"M{VA_X},{VA_Y + VA_H // 2} C{VA_X - 100},{VA_Y + VA_H // 2} {DX + DW + 100},{my} {DX + DW + 4},{my}", OR, order=2, width=4, dashed=True,
                      pid=f"val{i}", arrow=False))
o.append(f'<div{PATH(2, "val0", 1300)} style="position:absolute;left:{DX + DW + 4 - 13}px;top:{236 + DH // 2 + 18 - 13}px;width:26px;height:26px;border-radius:50%;'
         f'background:{OR};border:5px solid #FFFFFF;box-shadow:0 4px 12px rgba(29,35,48,.3)"></div>')
# chip tops: border 3 + padding 28 + title 42 + gap 16, then 48.4 (28px x 1.3 + 12) + gap 16 per chip
o.append(pring(3, GH_X + 3 + 32, round(GH_Y + 3 + 28 + 42 + 16 + 4 * 64.4), round(tw(".env.local", 28)) + 32, 48, RED, px=14, py=4))
o.append(lab(GH_X + 260, GH_Y + GH_H + 24, "레포에 안 넣어요", RED, 28, order=3))
o.append(why("레포는 받는 사람이 많고 기록이 오래 남아요. 값은 언젠가 바꾸니까 따로 둬요."))
W("map", o, "이 자료 전체의 그림이에요. 왼쪽 GitHub 레포에는 코드와 .gitignore, 값 칸이 빈 .env.example만 들어가요. .env.local은 레포에 넣지 않아요. "
  "가운데 네 곳이 앱을 돌리는 곳이에요. 세 사람의 노트북과 Vercel이에요. 회색 선은 코드가 가는 길이고, git clone과 pull로 받아요. "
  "주황 점선은 값이 가는 길이에요. 레포를 거치지 않고, 팀원만 볼 수 있는 공유 볼트에서 각자 받아요. Vercel에는 환경 변수 화면에 따로 넣어요. "
  "볼트는 팀 공유 기능이 있는 비밀번호 관리 도구를 뜻해요. 학교나 회사에서 정한 도구가 있으면 그걸 쓰고, 없으면 2파트에서 무료 볼트를 하나 만들어 봐요. "
  "물어봐요. 값이 코드와 같은 길로 가면 무엇이 곤란할까요? 레포를 받는 사람 모두가 값까지 받고, 값을 바꿀 때마다 커밋이 하나씩 쌓여요.")

# =====================================================================================
# part 1: what is secret
# =====================================================================================
EB1 = "1. 비밀 값 가려내기"
o = [sec("sort", "magic")] + head(EB1, "남이 알면 곤란한 값이 비밀 값이에요", BL)
o.append(progress(1))
COLS = [(0, 560, f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:nowrap"),
        (580, 470, f"font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap"),
        (1070, 470, f"font-size:28px;line-height:1.35;color:{INK}"),
        (1560, 168, "font-size:28px;font-weight:900;justify-content:center")]
o += [lab(L + c[0], 226, t, GRAY, 24) for c, t in zip(COLS, ["이름", "값 예시", "남이 알면?", "판정"])]


def verdict(secret, order):
    if secret:
        return f'<span{MARK(order)} style="color:{RED};background:{tint(RED, .12)};border-radius:10px;padding:4px 16px">비밀</span>'
    return f'<span style="color:{GRAY}">아니에요</span>'


DATA = [["MENU_API_URL", "http://localhost:8000", "내 컴퓨터 주소라 쓸 데가 없어요", verdict(False, 1)],
        ["NEXT_PUBLIC_SHOP_PHONE", "02-123-4567", "화면에 이미 보여요", verdict(False, 1)],
        ["DATABASE_URL", "postgres…:" + OLDPW + "@…", "DB를 읽고 고치고 지울 수 있어요", verdict(True, 1)],
        ["API 키, 토큰", "ghp_…, sk_…", "내 이름으로 돈이 나가거나 레포가 바뀌어요", verdict(True, 1)]]
for r in DATA:
    if tw(r[1], 24) > 470:
        WARN.append(f"sort: example too wide {r[1]}")
o += rows(L, 280, 1728, [[e(a), e(b), e(c), d] for a, b, c, d in DATA], COLS, 140, ids=[f"srow{i}" for i in range(4)])
o.append(pen_box(2, L - 12, 280 + 2 * 140 + 8, 1752, 124, RED))
o.append(lab(L, 880, "헷갈리면 비밀로 다뤄요.", INK, 34))
o.append(why("비밀로 다뤄서 손해 볼 일은 거의 없고, 반대로 다루면 되돌리기 어려워요."))
W("sort", o, "먼저 어떤 값이 비밀인지 가려요. 기준은 하나예요. 남이 이 값을 알면 곤란한 일이 생기나요? "
  "MENU_API_URL은 Next.js 9강에서 쓴 내 컴퓨터 주소라 남이 알아도 쓸 데가 없어요. 가게 전화번호는 이미 화면에 보여요. "
  "DATABASE_URL에는 비밀번호가 들어 있어서 DB를 마음대로 읽고 지울 수 있어요. GitHub 토큰(ghp_로 시작)이나 결제, AI 서비스의 API 키는 내 이름으로 레포를 고치거나 돈을 쓸 수 있어요. "
  "첫 클릭에 판정 칸이 칠해지고, 둘째 클릭에 이번 자료에서 계속 쓸 DATABASE_URL 줄을 짚어요. "
  "물어봐요. Supabase의 프로젝트 주소(PROJECT-REF)만 있으면 비밀일까요? 주소만으로는 접속이 안 되지만, 헷갈리면 비밀로 다루면 돼요.", ("secret", "비밀 값 가려내기"))

o = [sec("next-public")] + head(EB1, "NEXT_PUBLIC_이 붙은 값은 브라우저로 나가요", BL)
LN1, LN2 = 280, 420
SV_X, SV_W, BR_X = 820, 380, 1420
o.append(f'<div style="position:absolute;left:{SV_X}px;top:228px;width:{SV_W}px;height:300px;border-radius:18px;background:{tint(GRAY, .08)};border:2px solid {LINE}"></div>')
o.append(f'<div id="browser-col" style="position:absolute;left:{BR_X}px;top:228px;width:{RIGHT - BR_X}px;height:300px;border-radius:18px;background:{tint(RED, .06)};border:2px solid {tint(RED, .25)}"></div>')
o.append(lab(SV_X + 28, 244, "서버에서만 읽어요", GRAY, 26))
o.append(lab(BR_X + 28, 244, "브라우저 JS에 들어가요", RED, 26))
o.append(lab(L, LN1, chip("DATABASE_URL", INK, 30), kind="fade"))
o.append(lab(L, LN2, chip("NEXT_PUBLIC_DATABASE_URL", RED, 30, tint(RED, .08)), kind="fade"))
c1 = L + round(tw("DATABASE_URL", 30)) + 40
c2 = L + round(tw("NEXT_PUBLIC_DATABASE_URL", 30)) + 40
o.append(path_svg(f"M{c1},{LN1 + 30} L{SV_X + SV_W - 60},{LN1 + 30}", "#A9A49A", width=5))
o.append(path_svg(f"M{c2},{LN2 + 30} L{RIGHT - 80},{LN2 + 30}", RED, order=1, width=5, pid="np-path", arrow=False))
o.append(f'<div{PATH(1, "np-path", 1300)} style="position:absolute;left:{RIGHT - 80 - 15}px;top:{LN2 + 30 - 15}px;width:30px;height:30px;border-radius:50%;'
         f'background:{RED};border:5px solid #FFFFFF;box-shadow:0 4px 12px rgba(29,35,48,.3)"></div>')
o.append(lab(BR_X + 28, LN2 + 54, "개발자 도구로 누구나 봐요", RED, 26, order=1, at=DELAY(900)))
gl = [("$", "~/next-cafe", "grep -o 'postgresql://[^\"]*' .next/static/chunks/*.js"),
      ("o", ".next/static/chunks/2pc2-jr6-yb35.js:postgresql://postgres:pos●●●●●@127.0.0.1:56322/postgres")]
GS = 26
GY = 640
gt, gw = term(gl, L, GY, size=GS, tid="np-term", title="Supabase 2강에서 next build 뒤에 찾아본 결과", shadow=SH_HERO)
o.append(gt)
x, y, w_, h_ = mark_at(gl, 1, "postgresql://postgres:pos●●●●●", GS, L, GY)
o.append(underline(2, x, x + w_, y + h_ - 4, RED))
o.append(lab(L, GY + theight(2, GS) + 34, "NEXT_PUBLIC_은 공개해도 되는 값에만 붙여요. 비밀 값에는 붙이지 않아요.", INK, 34, order=2))
W("next-public", o, "Next.js 9강에서 본 규칙을 비밀 값 쪽에서 다시 봐요. NEXT_PUBLIC_으로 시작하는 환경 변수는 next build 때 브라우저로 가는 JS 파일 안에 글자 그대로 들어가요. "
  "이름 앞에 NEXT_PUBLIC_을 붙이는 순간, 앱을 여는 누구나 개발자 도구에서 그 값을 볼 수 있어요. "
  "아래 터미널은 Supabase 2강에서 일부러 NEXT_PUBLIC_DATABASE_URL을 만들고 빌드한 뒤 .next/static 안을 찾아본 결과예요. 연결 문자열이 JS 파일에 들어 있어요. "
  "브라우저에서 DB에 바로 붙어야 할 것 같으면 이름을 바꾸지 말고, 서버 코드에서 DB를 읽게 만들어요. Supabase 2강의 방식이에요. "
  "터미널 출력은 Supabase 2강에서 Next.js 16.5.1로 실제로 실행한 결과예요. 비밀번호 부분은 그때 가린 그대로 옮겼어요.")

# =====================================================================================
# part 2: handing values out
# =====================================================================================
EB2 = "2. 값 나눠 주기"
o = [sec("env-example", "magic")] + head(EB2, "레포에는 이름만 적은 .env.example을 올려요", GR)
o.append(progress(2))
pl = sh("newcomer", ["ls -a", "cat .env.example", "cp .env.example .env.local", "git status --short"]) + [("d", "")]
PS = 26
PX, PY = L, 196
pt, pw = term(pl, PX, PY, size=PS, tid="park-term", title="park의 터미널 · git clone 다음", tcolor=PARK, shadow=SH_HERO)
o.append(pt)
x, y, w_, h_ = mark_at(pl, 1, ".env.example", PS, PX, PY)
o.append(lbox(1, x, y, w_, h_, GR))
r_db = find(pl, "[YOUR-PASSWORD]")
x, y, w_, h_ = mark_at(pl, r_db, "[YOUR-PASSWORD]", PS, PX, PY)
o.append(underline(2, x, x + w_, y + h_ - 4, OR))
PH = theight(len(pl), PS)
o.append(lab(L, PY + PH + 30, "복사한 뒤 [YOUR-PASSWORD] 자리에 볼트의 값을 넣어요", OR, 30, order=2))
GI_W, GI_H = 440, 284
GI_X, GI_Y = RIGHT - GI_W, PY + PH + 22   # under the terminal, not over its corner
o.append(f'<div id="gi-card"{SLIDE(3, 0, 80)} style="position:absolute;left:{GI_X}px;top:{GI_Y}px;width:{GI_W}px;height:{GI_H}px;box-sizing:border-box;background:{CARD};border-radius:18px;'
         f'box-shadow:{SH_SAT};padding:24px 32px;display:flex;flex-direction:column;gap:8px">'
         + p(f"font-size:24px;font-weight:700;color:{GRAY}", ".gitignore")
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{INK}", ".env*")
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{GR}", "!.env.example")
         + p(f"font-size:24px;color:{SUB};white-space:nowrap", "! = 이 파일만 빼고 무시해요")
         + p(f"font-size:26px;font-weight:700;color:{GR};white-space:nowrap", "그래서 git status가 조용해요") + '</div>')
o.append(why(".env.example은 어떤 값이 필요한지 이름으로 알려 주고, 값은 레포 밖에 둬요."))
W("env-example", o, "레포에는 값 대신 이름만 적은 .env.example을 올려요. 새로 들어온 park이 clone하면 .env.local은 없고 .env.example만 있어요. "
  "cat으로 열면 어떤 이름이 필요한지 보여요. 비밀이 아닌 값은 그대로 적어 두고, 비밀번호 자리는 [YOUR-PASSWORD]처럼 자리 표시만 해요. Supabase 2강의 .env.example과 같은 모양이에요. "
  "cp로 .env.local을 만들고 자리 표시를 진짜 값으로 바꿔요. 값은 다음 장의 방법으로 받아요. "
  ".gitignore의 .env*가 .env로 시작하는 파일을 모두 무시하고, !.env.example이 그중 .env.example만 다시 올리게 해요. 그래서 마지막 git status --short가 아무것도 안 보여요. Next.js 9강에서 본 create-next-app의 .gitignore와 같은 줄이에요. "
  "레포를 처음 만들 때 .gitignore와 .env.example을 같이 올리는 순서는 12강 '팀 저장소 처음 설정하기'에서 다뤄요. "
  "터미널 출력은 tools/demo.sh로 임시 폴더에서 실제로 실행한 결과예요. ls는 터미널 창에서 보이는 모양대로 가로로 옮겼어요.", ("share", "값 나눠 주기"))

o = [sec("ways")] + head(EB2, "값을 건네는 길을 비교해 봐요", GR)
WC = [(0, 600, f"font-size:30px;font-weight:700;color:{INK}"),
      (620, 440, f"font-size:28px;line-height:1.35;color:{SUB}"),
      (1080, 440, f"font-size:28px;line-height:1.35;color:{SUB}"),
      (1540, 188, "font-size:28px;font-weight:900")]
o += [lab(L + c[0], 214, t, GRAY, 24) for c, t in zip(WC, ["방법", "누가 보나요", "남는 곳", "판정"])]
WD = [["단체방, 공개 채널에 붙여넣기", "방에 있는 모두, 나중에 들어온 사람", "대화 기록, 알림, 캡처", f'<span style="color:{RED}">안 돼요</span>'],
      ["1:1 메시지로 주고 바로 지우기", "받는 사람 한 명", "지우기 전까지 양쪽 기록", f'<span style="color:{OR}">급할 때만</span>'],
      ["팀 공유 볼트(비밀번호 관리 도구)", "볼트에 초대한 팀원만", "볼트 한 곳, 바꾸면 모두 새 값", f'<span style="color:{GR}">팀 기본</span>'],
      ["Vercel 프로젝트 환경 변수", "배포된 서버, 프로젝트 멤버", "Vercel 설정, 저장 뒤 숨김", f'<span style="color:{BL}">배포 값</span>']]
o += rows(L, 260, 1728, [[e(a), e(b), e(c), d] for a, b, c, d in WD], WC, 150, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 180), kind="rise",
          ids=[f"wrow{i}" for i in range(4)])
o.append(pen_box(2, L - 12, 260 + 2 * 150 + 8, 1752, 134, GR))
o.append(lab(L, 890, "레포와 단체방은 값이 가는 길에서 빼요.", INK, 34))
o.append(why("볼트는 값을 한 곳에 두고 사람을 넣고 빼요. 값을 바꿔도 고칠 곳이 하나예요."))
W("ways", o, "값을 건네는 방법 네 가지를 나란히 놓았어요. 단체방이나 누구나 들어오는 채널은 안 돼요. 앞에서 본 것처럼 누가 봤는지 모르고, 기록이 남아요. "
  "1:1 메시지는 급할 때만 써요. 받은 사람이 .env.local에 넣자마자 양쪽에서 지워요. 앱에 따라 지운 메시지도 상대 기기나 백업에 남을 수 있어서 기본 방법으로는 쓰지 않아요. "
  "팀이 오래 쓸 기본 방법은 비밀번호 관리 도구의 팀 공유 볼트예요. 팀원을 초대하고, 팀을 떠나면 권한을 거둬요. 값을 바꾸면 볼트 한 곳만 고치면 돼요. 어떤 도구든 팀 공유 기능이 있으면 돼요. 다음 장에서 무료 볼트를 하나 만들어 봐요. "
  "배포된 앱이 쓸 값은 사람에게 건네는 대신 Vercel 프로젝트의 환경 변수에 넣어요. "
  "물어봐요. 우리 팀은 지금 어떤 길로 값을 나누고 있나요?")

o = [sec("vault")] + head(EB2, "무료 볼트를 만들어 팀원을 불러요", GR)
PX, PY, PW, PH = L, 196, 1240, 750
pv_inner = (f'<div style="display:flex;flex-direction:row;height:100%">'
            f'<div style="width:300px;flex:none;border-right:1px solid #E4E1D8;padding:36px 28px;display:flex;flex-direction:column;gap:20px">'
            + p(f"font-size:22px;font-weight:700;color:{GRAY}", "Vaults")
            + p(f"font-size:24px;color:{SUB}", "Personal")
            + f'<div id="pv-vault" style="background:#EEECE6;border-radius:8px;padding:6px 12px;margin:0 -12px;display:flex;flex-direction:row;justify-content:space-between">'
            + p(f"font-size:24px;font-weight:700;color:{INK}", "cafe-app") + p(f"font-size:24px;font-weight:900;color:{INK}", "⋮", ' id="pv-dots"') + '</div>'
            + p(f"font-size:22px;font-weight:700;color:{GR};margin-top:10px;white-space:nowrap", "Create vault", ' id="pv-create"')
            + '</div><div style="flex:1;padding:40px 48px;display:flex;flex-direction:column;gap:22px;align-items:flex-start">'
            + p(f"font-size:32px;font-weight:700;color:{INK}", "cafe-app .env.local")
            + f'<div id="pv-note" style="width:100%;box-sizing:border-box;border:1px solid #DDD9CF;border-radius:14px;padding:26px 30px;display:flex;flex-direction:column;gap:8px">'
            + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{INK};white-space:nowrap", "DATABASE_URL=")
            + p(f"font-family:{MONO};font-size:22px;color:{INK};white-space:nowrap", f'postgresql://postgres.abcd:<span style="color:{OR};font-weight:700">{OLDPW}</span>@…')
            + '</div></div></div>')
o.append(f'<div id="pass" style="position:absolute;left:{PX}px;top:{PY}px;width:{PW}px;height:{PH}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;overflow:hidden;box-shadow:{SH_HERO};display:flex;flex-direction:column">'
         '<div style="height:52px;flex:none;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
         + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
         + p(f"margin-left:14px;font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", "pass.proton.me")
         + f'</div><div style="flex:1">{pv_inner}</div></div>')
SHX, SHY, SHW, SHH = PX + 380, PY + 350, 780, 350
seg3 = "".join(p(f"font-size:22px;font-weight:700;padding:9px 20px;white-space:nowrap;color:{'#FFFFFF' if i == 0 else SUB};background:{GR if i == 0 else '#FFFFFF'}", t)
               for i, t in enumerate(["Can view", "Can edit", "Can manage"]))
o.append(f'<div id="pv-share"{SLIDE(3, 0, 60)} style="position:absolute;left:{SHX}px;top:{SHY}px;width:{SHW}px;height:{SHH}px;box-sizing:border-box;background:{CARD};border-radius:16px;box-shadow:{SH_SAT};'
         f'padding:30px 36px;display:flex;flex-direction:column;gap:22px;align-items:flex-start">'
         + p(f"font-size:28px;font-weight:700;color:{INK}", "Share cafe-app")
         + f'<div style="width:100%;height:60px;box-sizing:border-box;border:2px solid #C9CED8;border-radius:10px;padding:0 20px;display:flex;align-items:center">'
         + p(f"font-size:25px;color:{LEE};font-weight:700", "lee@example.com") + '</div>'
         + f'<div id="pv-access" style="display:flex;flex-direction:row;border:2px solid #C9CED8;border-radius:10px;overflow:hidden">{seg3}</div>'
         + p(f"align-self:flex-end;font-size:24px;font-weight:700;color:#FFFFFF;background:{INK};border-radius:10px;padding:9px 28px;white-space:nowrap", "Share vault", ' id="pv-go"')
         + '</div>')
PLX = PX + PW + 44
o.append(cursor(1, target="pv-create"))
o.append(lab(PLX, 236, "1. Create vault로<br>cafe-app 볼트를 만들어요", INK, 30, order=1, at=DELAY(150)))
o.append(cursor(2, target="pv-note"))
o.append(lab(PLX, 366, "2. 메모 하나에<br>.env.local 값을 넣어요", OR, 30, order=2, at=DELAY(150)))
o.append(cursor(3, target="pv-dots"))
o.append(lab(PLX, 546, "3. ⋮에서 Share를 눌러<br>팀원의 메일을 적어요", GR, 30, order=3, at=DELAY(150)))
o.append(cursor(4, target="pv-go"))
o.append(lab(PLX, 676, "4. 볼 수만 있으면 되는<br>사람은 Can view로 둬요", GR, 30, order=4, at=DELAY(150)))
o.append(why("무료 볼트로도 나까지 세 명이 같이 봐요. 팀을 떠난 사람은 여기서 빼요."))
W("vault", o, "팀 공유 볼트를 처음 만드는 순서예요. 예로 Proton Pass의 무료 요금제를 써요. 볼트를 두 개까지 만들고, 볼트 하나를 나까지 세 명이 같이 볼 수 있어요. "
  "첫째, Create vault를 눌러 팀 레포와 같은 이름의 볼트를 만들어요. 둘째, 그 볼트에 메모를 하나 만들고 .env.local에 넣을 줄을 그대로 적어요. 셋째, 볼트 이름 옆의 ⋮에서 Share를 누르고 lee의 메일을 적어요. "
  "넷째, 권한을 고르고 Share vault를 눌러요. 값을 읽기만 할 사람은 Can view, 값을 고칠 사람은 Can edit로 둬요. "
  "lee는 메일이나 앱의 알림에서 초대를 받고 Join shared vault를 눌러요. 계정이 없으면 무료 계정부터 만들어요. 그다음 메모를 열어 자기 .env.local에 옮겨 적어요. "
  "두 사람이면 Bitwarden의 무료 조직도 돼요. 두 명이 공유 폴더 두 개까지 같이 써요. 팀이 더 크면 유료 요금제가 필요해요. 학교나 회사에서 정한 도구가 있으면 그걸 먼저 써요. "
  "값을 바꾸면 이 메모만 고쳐요. 팀을 떠난 사람은 ⋮의 Manage access에서 Remove access로 빼고, 그 사람이 본 키도 바꿔요. 이미 본 값은 되찾을 수 없어요. "
  "이 화면은 Proton Pass 공식 문서의 버튼 이름으로 줄여서 다시 그린 그림이에요. 실제 화면은 모양이 달라요. 무료 요금제의 한도는 2026년 12월 22일에 proton.me와 bitwarden.com에서 확인했어요.")

o = [sec("vercel-env")] + head(EB2, "배포 값은 Vercel 프로젝트 환경 변수에 넣어요", GR)
BRX, BRY, BRW, BRH = L, 200, 1240, 740


def field(label, value, fid, mono=True, w=900, dots=False):
    val = p(f"font-family:{MONO if mono else SANS};font-size:28px;font-weight:700;color:{INK if not dots else GRAY};letter-spacing:{'3px' if dots else '0'}", e(value))
    return (f'<div style="display:flex;flex-direction:column;gap:8px">' + p(f"font-size:22px;font-weight:700;color:{SUB}", e(label))
            + f'<div id="{fid}" style="width:{w}px;height:64px;box-sizing:border-box;border:2px solid #C9CED8;border-radius:10px;background:#FFFFFF;padding:0 20px;display:flex;align-items:center">{val}</div></div>')


seg = (f'<div style="display:flex;flex-direction:column;gap:8px">' + p(f"font-size:22px;font-weight:700;color:{SUB}", "Type")
       + '<div style="display:flex;flex-direction:row;border:2px solid #C9CED8;border-radius:10px;overflow:hidden;width:360px">'
       + p(f"width:180px;height:56px;font-size:24px;font-weight:700;line-height:56px;text-align:center;color:{SUB};background:#FFFFFF", "Config")
       + p(f"width:180px;height:56px;font-size:24px;font-weight:700;line-height:56px;text-align:center;color:#FFFFFF;background:{INK}", "Secret", ' id="seg-secret"')
       + '</div></div>')
save = p(f"font-size:26px;font-weight:700;color:#FFFFFF;background:{INK};border-radius:10px;padding:12px 40px;white-space:nowrap", "Save", ' id="v-save"')
VSB, VFW = 320, 780   # sidebar wide enough for "Environment Variables", field width
inner = (f'<div style="display:flex;flex-direction:row;height:100%">'
         f'<div style="width:{VSB}px;flex:none;border-right:1px solid #E4E1D8;padding:36px 28px;display:flex;flex-direction:column;gap:22px">'
         + p(f"font-size:24px;color:{SUB}", "General") + p(f"font-size:24px;color:{SUB}", "Domains")
         + p(f"font-size:24px;font-weight:700;color:{INK};background:#EEECE6;border-radius:8px;padding:6px 12px;margin:0 -12px;white-space:nowrap", "Environment Variables")
         + p(f"font-size:24px;color:{SUB}", "Git") + '</div>'
         f'<div style="flex:1;padding:40px 48px;display:flex;flex-direction:column;gap:28px;align-items:flex-start">'
         + p(f"font-size:34px;font-weight:700;color:{INK}", "Environment Variables")
         + field("Name", "DATABASE_URL", "v-key", w=VFW) + field("Value", "••••••••••••••••••••", "v-val", w=VFW, dots=True) + seg + save + '</div></div>')
o.append(f'<div id="vercel" style="position:absolute;left:{BRX}px;top:{BRY}px;width:{BRW}px;height:{BRH}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;overflow:hidden;box-shadow:{SH_HERO};display:flex;flex-direction:column">'
         '<div style="height:52px;flex:none;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
         + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
         + p(f"margin-left:14px;font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", "vercel.com/kim/cafe-app/settings/environment-variables")
         + f'</div><div style="flex:1">{inner}</div></div>')
# rough positions of the controls inside the redrawn window (for the cursor and leaders)
KEY_Y = BRY + 52 + 40 + 46 + 28 + 38      # top of the Key box
VAL_Y = KEY_Y + 64 + 28 + 38              # top of the Value box
SEG_Y = VAL_Y + 64 + 28 + 38              # top of the Config | Secret switch
SAVE_Y = SEG_Y + 60 + 28                  # top of Save
CX0 = BRX + VSB + 48
o.append(cursor(1, target="v-val"))
o.append(cursor(2, target="seg-secret"))
o.append(lead(1380, SEG_Y + 28, CX0 + 360 + 14, SEG_Y + 28, GR, order=2, at=DELAY(250)))
o.append(lab(1392, SEG_Y + 6, "Secret은 저장하면<br>다시 볼 수 없어요", GR, 30, order=2, at=DELAY(250)))
o.append(cursor(3, target="v-save"))
o.append(lead(1380, SAVE_Y + 30, CX0 + 160, SAVE_Y + 30, OR, order=3, at=DELAY(250)))
o.append(lab(1392, SAVE_Y + 10, "바꾼 값은 새 배포부터<br>적용돼요. Redeploy해요", OR, 30, order=3, at=DELAY(250)))
o.append(lead(1380, VAL_Y + 32, CX0 + VFW + 14, VAL_Y + 32, INK, order=1, at=DELAY(250)))
o.append(lab(1392, VAL_Y - 10, "볼트의 값을<br>붙여 넣어요", INK, 30, order=1, at=DELAY(250)))
W("vercel-env", o, "배포된 앱은 사람이 아니라 Vercel 서버가 값을 읽어요. 그래서 Vercel 프로젝트의 Settings > Environment Variables에 넣어요. Next.js 10강에서 본 화면이에요. "
  "Name에 DATABASE_URL, Value에 볼트에 있는 값을 붙여 넣어요. Type을 Secret으로 두면 저장한 뒤에는 화면에서 값을 다시 볼 수 없어요. "
  "환경 변수를 바꿔도 이미 배포된 버전에는 적용되지 않고 새 배포부터 적용돼요. 그래서 값을 바꾸면 Next.js 10강에서 본 Redeploy를 눌러요. "
  "보통 Vercel 프로젝트를 만든 사람이 넣어요. 다른 팀원은 값을 볼트에서 받으면 돼요. "
  "Vercel 화면은 vercel.com/docs/environment-variables 문서를 바탕으로 줄여서 다시 그린 그림이에요. 실제 화면에는 환경 선택처럼 칸이 더 있어요.")

# =====================================================================================
# part 3: push protection
# =====================================================================================
EB3 = "3. GitHub push protection"
o = [sec("push-block", "magic")] + head(EB3, "토큰 모양의 값은 GitHub가 push를 막아요", PUR)
o.append(progress(3))
bl = [("$", P, "git push origin main"),
      ("e", "remote: error: GH013: Repository rule violations found for refs/heads/main."),
      ("o", "remote:"),
      ("o", "remote: - GITHUB PUSH PROTECTION"),
      ("o", "remote:   —————————————————————————————————————————"),
      ("o", "remote:     Resolve the following violations before pushing again"),
      ("o", "remote:"),
      ("y", "remote:     - Push cannot contain secrets"),
      ("o", "remote:"),
      ("o", "remote:       —— GitHub Personal Access Token ——————————————————————"),
      ("o", "remote:        locations:"),
      ("o", "remote:          - commit: 8728dbe67"),
      ("o", "remote:            path: lib/github.ts:4"),
      ("d", "remote:   …"),
      ("o", "To https://github.com/kim/cafe-app.git"),
      ("e", " ! [remote rejected] main -> main (push declined due to repository rule violations)"),
      ("e", "error: failed to push some refs to 'https://github.com/kim/cafe-app.git'")]
BS = 22
BX_, BY_ = L, 190
bt, bw = term(bl, BX_, BY_, size=BS, tid="block-term", title="kim의 터미널 · 다시 그린 화면", tcolor=KIM, shadow=SH_HERO)
o.append(bt)
o.append(shake(1, "block-term"))
x, y, w_, h_ = mark_at(bl, 1, "GH013:", BS, BX_, BY_)
o.append(lbox(1, x, y, w_, h_, RED))
rr = find(bl, "Push cannot contain secrets")
x, y, w_, h_ = mark_at(bl, rr, "Push cannot contain secrets", BS, BX_, BY_)
o.append(underline(2, x, x + w_, y + h_ - 2, OR))
ALX = BX_ + bw + 40
o.append(lab(ALX, y - 20, "비밀이 들어 있어서<br>push할 수 없어요", OR, 30, order=2, at=DELAY(200)))
r0, r1 = find(bl, "GitHub Personal Access Token"), find(bl, "path: lib/github.ts:4")
o.append(zoom(3, BX_ + 20, ty(BY_, r0, BS) - 6, bw - 40, (r1 - r0 + 1) * lh(BS) + 12, pad=60, max_scale=1.9))
o.append(zoom_off(4))
o.append(lab(ALX, ty(BY_, r0, BS) + 20, "어떤 비밀이<br>어느 커밋, 어느 줄에", PUR, 30, order=4))
o.append(lab(ALX, ty(BY_, find(bl, "[remote rejected]"), BS) - 40, "push 전체가<br>거절돼요", RED, 30, order=4, at=DELAY(150)))
o.append(why("공개 레포는 누구나 읽어서, 올라가는 순간 토큰이 새요. 그래서 올라가기 전에 막아요."))
W("push-block", o, "GitHub에는 push protection이라는 안전장치가 있어요. 공개 레포에 GitHub 토큰처럼 형식이 정해진 비밀이 든 커밋을 push하면 GitHub가 받기 전에 거절해요. 개인 계정에서는 기본으로 켜져 있어요. "
  "메시지 첫 줄의 GH013은 저장소 규칙에 걸렸다는 오류 번호예요. Push cannot contain secrets 줄이 이유이고, 아래에 어떤 종류의 비밀이 어느 커밋, 어느 파일의 몇째 줄에 있는지 나와요. 한 번에 다섯 개까지 보여 줘요. "
  "고치는 방법은 그 커밋들에서 비밀을 빼는 거예요. 정리 장에서 git reset HEAD~1로 하는 방법을 봐요. "
  "메시지 안에 막힌 비밀을 그래도 올리는 링크가 같이 나와요. 진짜 비밀이면 쓰지 않아요. "
  "이 화면은 GitHub 공식 문서의 push protection 예시(토큰 종류, locations, commit, path 줄)와 실제 출력을 옮긴 Microsoft TechWorkshop 자료의 GH013 줄을 합쳐 다시 그린 그림이에요. 커밋 번호 8728dbe67은 공식 문서 예시 값이고, 우회 링크가 있는 줄은 …으로 줄였어요. "
  "출처: docs.github.com의 Working with push protection from the command line 문서, microsoft.github.io의 TechWorkshop 자료예요.", ("scan", "GitHub push protection"))

o = [sec("push-limit")] + head(EB3, "push protection이 모든 비밀을 잡지는 않아요", PUR)
CL_X, CR_X, CY0 = L, 980, 230
o.append(lab(CL_X, CY0, "막아요", GR, 36))
o.append(lab(CR_X, CY0, "기본 설정으로는 못 막아요", RED, 36))
LEFT_I = ["GitHub 토큰(ghp_…)", "형식이 정해진 서비스 키<br>(지원 목록에 있는 것)", "공개 레포에 push할 때"]
RIGHT_I = ["DB 주소 안의 비밀번호", "형식 없는 비밀번호", "비공개 레포(유료 기능을 켜야 해요)", "단체방, 메신저, 캡처"]
o.append(f'<div{STAGGER(1, 140)} style="position:absolute;left:{CL_X}px;top:{CY0 + 76}px;width:820px;display:flex;flex-direction:column">'
         + "".join(f'<p style="border-top:2px solid {LINE};padding:20px 0;font-size:30px;line-height:1.35;color:{INK}">{t}</p>' for t in LEFT_I) + '</div>')
o.append(f'<div id="limit-right"{STAGGER(2, 140)} style="position:absolute;left:{CR_X}px;top:{CY0 + 76}px;width:844px;display:flex;flex-direction:column">'
         + "".join(f'<p style="border-top:2px solid {LINE};padding:20px 0;font-size:30px;line-height:1.35;color:{INK}">{t}</p>' for t in RIGHT_I) + '</div>')
ul = sh("leak", ["git push origin main"], kinds={" * [new branch]      main -> main": "g"})
US = 24
ut_w = round(max(tw(ltext(l), US) for l in ul)) + 2 * TX + 8
UX, UY = RIGHT - ut_w, 670
utt, _ = term(ul, UX, UY, size=US, tid="limit-term", title="DATABASE_URL이 든 첫 커밋", tcolor=KIM, shadow=SH_SAT, attrs=SLIDE(3, 0, 100))
o.append(utt)
o.append(lab(L, ty(UY, 0, US) + lh(US) // 2 - 43, "DB 주소가 든 커밋은<br>그대로 올라가요", RED, 32, order=3))
o.append(lead(L + 340, ty(UY, 0, US) + lh(US) // 2, UX - 10, ty(UY, 0, US) + lh(US) // 2, RED, order=3))
o.append(lab(L, 920, "push protection은 마지막 안전망이에요. 처음부터 .gitignore로 막아요.", INK, 32))
W("push-limit", o, "push protection을 믿고 아무거나 올리면 안 돼요. 기본으로 막는 것은 GitHub가 형식을 아는 비밀, 예를 들어 ghp_로 시작하는 GitHub 토큰이나 여러 클라우드, 결제 서비스의 키예요. "
  "DB 연결 문자열이나 형식 없는 비밀번호는 패턴 목록에서 일반 패턴으로 분류돼요. 조직에서 따로 켜야 검사하고, 개인 공개 레포의 기본 설정으로는 막히지 않아요. "
  "비공개 레포의 push protection은 기본으로 꺼져 있고, GitHub Secret Protection이라는 유료 기능이 있어야 켤 수 있어요. 단체방이나 캡처로 새는 것은 당연히 못 막아요. "
  "오른쪽 아래 터미널은 처음에 .env.local을 push한 장면이에요. DATABASE_URL이 들어 있어도 아무 경고 없이 올라갔어요. "
  "이 터미널은 tools/demo.sh로 임시 폴더의 로컬 저장소에 실제로 실행한 결과예요. GitHub의 검사 범위는 docs.github.com의 push protection 개념 문서와 Supported secret scanning patterns 표에서 확인했어요.")

# =====================================================================================
# part 4: after a leak
# =====================================================================================
EB4 = "4. 새어 나갔을 때"
o = [sec("order", "magic")] + head(EB4, "새어 나갔으면 키부터 바꿔요", RED)
o.append(progress(4))
STEPS = [("1", "키를 바꿔요", "DB 비밀번호 다시 만들기, 토큰 다시 발급하기. 옛 값은 이제 못 써요."),
         ("2", "볼트와 Vercel에 새 값을 넣어요", "각자 .env.local은 아직 그대로 둬요. 팀원에게 이 순서를 알려요."),
         ("3", "파일을 기록에서 빼고 push해요", "한 사람이 git rm --cached로 빼고 .gitignore에 적어요 (4강)."),
         ("4", "각자 pull한 뒤 .env.local을 새로 만들어요", "cp .env.example .env.local을 치고 볼트의 새 값을 넣어요.")]
for i, (n, h_, d) in enumerate(STEPS):
    y = 206 + i * 134
    at = DIM("order-steps")
    o.append(f'<div{bi("rise", i + 1)}{at} style="position:absolute;left:{L}px;top:{y}px;width:1728px;height:120px">'
             + p(f"position:absolute;left:0;top:10px;width:88px;height:88px;border-radius:50%;background:{RED};color:#FFFFFF;font-size:48px;font-weight:900;line-height:88px;text-align:center", n)
             + p(f"position:absolute;left:136px;top:6px;font-size:40px;font-weight:700;color:{INK};white-space:nowrap", e(h_))
             + p(f"position:absolute;left:136px;top:66px;font-size:30px;color:{SUB};white-space:nowrap", e(d)) + '</div>')
o.append(f'<div id="order-trap"{bi("rise", 5)} style="position:absolute;left:{L}px;top:770px;width:1728px;height:150px;box-sizing:border-box;border-radius:18px;background:{tint(RED, .07)};border:2px solid {tint(RED, .3)};padding:24px 36px">'
         + p(f"font-size:32px;font-weight:700;color:{RED}", "3번만 하면?")
         + p(f"margin-top:8px;font-size:30px;color:{INK};white-space:nowrap", "옛 값은 지난 커밋, 받은 사람의 컴퓨터, 캡처에 그대로 있어요. 아직 접속되는 비밀번호예요.") + '</div>')
o.append(why("이미 본 사람에게서 값을 되찾을 수는 없어요. 대신 그 값을 못 쓰게 만들어요."))
W("order", o, "새어 나갔다는 걸 알았을 때의 순서예요. 이 순서가 이 자료에서 가장 중요해요. "
  "많은 사람이 3번, 파일 지우기부터 해요. 그런데 파일을 지워도 옛 값은 지난 커밋과 이미 clone한 컴퓨터, 단체방 캡처에 남아 있어요. "
  "그래서 1번, 키를 바꿔요. 새 비밀번호를 만들면 옛 값은 남아 있어도 접속이 안 되는 글자가 돼요. "
  "2번에서는 새 값을 볼트와 Vercel에만 넣어요. 3번은 다시 새지 않게 막는 일이에요. 4번에서 비로소 각자 .env.local에 새 값을 적어요. "
  "왜 .env.local이 마지막일까요? 3번 전에는 .env.local이 아직 git 기록 대상이에요. 그때 새 값을 적고 평소처럼 git add .을 치면 방금 바꾼 비밀번호가 또 올라가요. 실제로 해 보면 커밋에 새 비밀번호가 그대로 들어가요. "
  "1번과 4번 사이에는 팀원의 npm run dev가 DB에 접속하지 못해요. 그래서 시작하기 전에 팀에 알리고 한 번에 끝내요. "
  "단체방에 붙인 경우는 3번 대신 메시지를 지워요. .env.local이 원래 기록 대상이 아니었으니 4번에서는 비밀번호만 고치면 돼요. "
  "GitHub 문서도 민감한 정보가 커밋됐으면 기록을 고치기 전에 먼저 그 비밀을 폐기하거나 교체하라고 해요.", ("leak", "새어 나갔을 때"))

o = [sec("rotate")] + head(EB4, "Supabase에서 DB 비밀번호를 다시 만들어요", RED)
SX, SY, SW, SH = L, 196, 1280, 750
sb_inner = (f'<div style="display:flex;flex-direction:row;height:100%">'
            f'<div style="width:300px;flex:none;border-right:1px solid #E4E1D8;padding:36px 28px;display:flex;flex-direction:column;gap:20px">'
            + p(f"font-size:22px;font-weight:700;color:{GRAY}", "DATABASE")
            + p(f"font-size:24px;color:{SUB}", "Tables")
            + p(f"font-size:24px;font-weight:700;color:{INK};background:#EEECE6;border-radius:8px;padding:6px 12px;margin:0 -12px", "Settings")
            + '</div><div style="flex:1;padding:44px 52px;display:flex;flex-direction:column;gap:24px;align-items:flex-start">'
            + p(f"font-size:34px;font-weight:700;color:{INK}", "Database Settings")
            + '<div style="width:100%;box-sizing:border-box;border:1px solid #DDD9CF;border-radius:14px;padding:32px 36px;display:flex;flex-direction:column;gap:18px;align-items:flex-start">'
            + p(f"font-size:28px;font-weight:700;color:{INK}", "Database password")
            + p(f"font-size:24px;line-height:1.4;color:{SUB}", "You can use this password to connect directly to your Postgres database.")
            + p(f"font-size:24px;font-weight:700;color:{INK};background:#FFFFFF;border:2px solid #C9CED8;border-radius:10px;padding:10px 26px;white-space:nowrap", "Reset database password", ' id="sb-reset"')
            + '</div></div></div>')
o.append(f'<div id="supabase" style="position:absolute;left:{SX}px;top:{SY}px;width:{SW}px;height:{SH}px;background:{CARD};border:1px solid #D2CEC4;border-radius:16px;overflow:hidden;box-shadow:{SH_HERO};display:flex;flex-direction:column">'
         '<div style="height:52px;flex:none;background:#EEECE6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
         + "".join('<div style="width:13px;height:13px;border-radius:7px;background:#C9CED8"></div>' for _ in range(3))
         + p(f"margin-left:14px;font-size:20px;font-weight:500;color:{SUB};background:#FFFFFF;border-radius:9px;padding:4px 16px;white-space:nowrap", "supabase.com/dashboard/project/abcd")
         + f'</div><div style="flex:1">{sb_inner}</div></div>')
MW, MH = 700, 290
MX, MY = SX + 440, SY + 444   # under "Reset database password", so the dialog does not cover the button
o.append(f'<div id="sb-modal"{SLIDE(2, 0, 60)} style="position:absolute;left:{MX}px;top:{MY}px;width:{MW}px;height:{MH}px;box-sizing:border-box;background:{CARD};border-radius:16px;box-shadow:{SH_SAT};'
         f'padding:30px 36px;display:flex;flex-direction:column;gap:22px">'
         + p(f"font-size:28px;font-weight:700;color:{INK}", "Reset database password")
         + f'<div style="height:60px;box-sizing:border-box;border:2px solid #C9CED8;border-radius:10px;padding:0 20px;display:flex;align-items:center">'
         + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{GRAY};letter-spacing:3px", "••••••••••••••") + '</div>'
         + '<div style="display:flex;flex-direction:row;gap:16px;justify-content:flex-end">'
         + p(f"font-size:24px;font-weight:700;color:{SUB};border:2px solid #C9CED8;border-radius:10px;padding:8px 24px", "Cancel")
         + p(f"font-size:24px;font-weight:700;color:#FFFFFF;background:#3ECF8E;border-radius:10px;padding:8px 24px", "Reset password", ' id="sb-confirm"')
         + '</div></div>')
o.append(cursor(1, target="sb-reset"))
o.append(cursor(3, target="sb-confirm"))
o.append(cursor_off(4))
o.append(p(f"position:absolute;left:{SX + SW - 560}px;top:{SY + 80}px;font-size:24px;font-weight:700;color:{INK};background:#FFFFFF;border-radius:12px;box-shadow:{SH_SAT};padding:16px 26px;white-space:nowrap",
           "Successfully updated database password", ' id="sb-toast"' + bi("rise", 4)))
o.append(lab(1424, MY + 40, "새 비밀번호를 정하고<br>Reset password", INK, 30, order=2, at=DELAY(200)))
o.append(lab(1424, MY + 200, "이 순간부터 옛 비밀번호로는<br>접속이 안 돼요", RED, 30, order=4, at=DELAY(200)))
o.append(why("키를 바꾸면 새어 나간 옛 값이 남아 있어도 쓸 수 없는 글자가 돼요."))
W("rotate", o, "1번, 키 바꾸기예요. Supabase 대시보드에서 프로젝트를 열고 Database 메뉴의 Settings로 가요. Database password 칸의 Reset database password를 눌러요. "
  "새 비밀번호를 정하고 Reset password를 누르면 Successfully updated database password가 떠요. 새 비밀번호는 바로 볼트에 적어 둬요. 이 창을 닫으면 다시 볼 수 없어요. "
  "Supabase 문서에 따르면 비밀번호를 바꿔도 서비스는 멈추지 않고, Supabase 안의 서비스는 알아서 새 값으로 바뀌어요. 우리가 Vercel이나 .env.local에 직접 적어 둔 값은 손으로 바꿔요. 어느 것부터 바꾸는지는 다음 장에서 봐요. "
  "바꾼 직후에 공유 풀러로 접속하면 잠깐 28P01 오류가 날 수 있어요. 문서도 새 비밀번호로 다시 시도하라고 해요. "
  "GitHub 토큰이 샜다면 GitHub의 Settings > Developer settings에서 그 토큰을 지우고 새로 만들어요. "
  "이 화면은 Supabase 문서(How do I reset my Supabase database password, Postgres Roles)와 대시보드 소스의 문구를 바탕으로 줄여서 다시 그린 그림이에요. 실제 화면은 메뉴 위치나 모양이 조금 다를 수 있어요.")

o = [sec("new-value")] + head(EB4, "새 값은 볼트와 Vercel에 먼저 넣어요", RED)
VC_X, VC_Y, VC_W, VC_H = L, 330, 560, 200
o.append(f'<div id="nv-card" style="position:absolute;left:{VC_X}px;top:{VC_Y}px;width:{VC_W}px;height:{VC_H}px;box-sizing:border-box;background:{CARD};border:3px solid {OR};border-radius:20px;'
         f'box-shadow:{SH_HERO};padding:32px 36px;display:flex;flex-direction:column;gap:18px">'
         + p(f"font-size:26px;font-weight:700;color:{GRAY}", "DATABASE_URL의 비밀번호")
         + p(f"font-family:{MONO};font-size:44px;font-weight:700;color:{OR}", NEWPW, f' id="nv-pw" data-start="{OLDPW}"') + '</div>')
o.append(text(1, "nv-pw", NEWPW))
ND = [("팀 공유 볼트", "한 곳을 고치면 팀원 모두 새 값을 봐요", OR),
      ("Vercel 환경 변수", "고친 뒤 Redeploy (Next.js 10강)", INK),
      ("각자 .env.local", "아직이에요. 기록에서 뺀 뒤 4번에서 적어요", GRAY)]
NDX, NDW = 900, RIGHT - 900
for i, (h_, d, c) in enumerate(ND):
    y = 220 + i * 160
    o.append(f'<div id="nd{i}"{bi("rise", 2)}{DELAY(i * 220)} style="position:absolute;left:{NDX}px;top:{y}px;width:{NDW}px;height:140px;box-sizing:border-box;border-top:2px solid {LINE};padding:20px 0 20px 28px">'
             + p(f"font-size:34px;font-weight:700;color:{c};white-space:nowrap", e(h_))
             + p(f"margin-top:6px;font-size:28px;color:{SUB};white-space:nowrap", e(d)) + '</div>')
    o.append(path_svg(f"M{VC_X + VC_W + 10},{VC_Y + VC_H // 2} C{VC_X + VC_W + 120},{VC_Y + VC_H // 2} {NDX - 120},{y + 44} {NDX - 24},{y + 44}", OR if i < 2 else "#B9BEC9", order=2, width=4,
                      dashed=i == 2, at=DELAY(i * 220)))
el = [("e", '⨯ error: password authentication failed for user "postgres"'),
      ("d", "    at getMenus (data/menus.ts:37:20)"),
      ("d", "  …"),
      ("o", "  severity: 'FATAL',"),
      ("e", "  code: '28P01',")]
ES = 24
et_w = round(max(tw(ltext(l), ES) for l in el)) + 2 * TX + 8
EX_, EY_ = L, 976 - theight(len(el), ES) - 8
et, _ = term(el, EX_, EY_, size=ES, tid="nv-err", title="옛 값을 그대로 쓰면 (Supabase 2강의 npm run dev)", shadow=SH_SAT, attrs=SLIDE(3, 0, 100))
o.append(et)
x, y, w_, h_ = mark_at(el, 4, "'28P01'", ES, EX_, EY_)
o.append(lbox(4, x, y, w_, h_, RED))
o.append(lab(EX_ + et_w + 40, EY_ + 100, "4번을 마치기 전까지는<br>팀원의 화면에 이 오류가 떠요.", INK, 30, order=4))
W("new-value", o, "2번, 새 값 나누기예요. 비밀번호가 old-pass-1111에서 new-pass-2222로 바뀌었다고 해 볼게요. "
  "새 값이 들어갈 곳은 세 군데인데, 지금 넣는 곳은 두 군데예요. 먼저 팀 공유 볼트의 값을 고쳐요. "
  "Vercel 환경 변수도 고치고 Redeploy해요. 고치기만 하면 이미 배포된 버전은 옛 값을 계속 써요. "
  "각자 .env.local은 아직 고치지 않아요. 이 파일이 git 기록 대상인 동안 새 값을 적으면 git add . 한 번에 새 비밀번호까지 올라가요. 다음 장에서 기록 대상에서 뺀 뒤에 적어요. "
  "아래 빨간 오류는 옛 비밀번호로 접속할 때 나오는 메시지예요. password authentication failed, 오류 코드 28P01이에요. 4번을 마치기 전까지 팀원의 npm run dev에서 이 오류가 보여요. 4번을 마친 뒤에도 보이면 새 값을 아직 안 넣었거나, 고친 뒤 npm run dev를 다시 켜지 않은 거예요. "
  "오류 화면은 Supabase 2강에서 틀린 비밀번호로 npm run dev를 실제로 실행한 결과에서 몇 줄만 골라 옮겼어요. 가운데는 …으로 줄였어요.")

o = [sec("untrack")] + head(EB4, "이제 .env.local을 git 기록 대상에서 빼요", RED)
tl = sh("untrack", ["git rm --cached .env.local", "git status --short", "git check-ignore -v .env.local", "git add .gitignore .env.example",
                    'git commit -m "chore: .env.local을 기록에서 빼고 .env.example 추가"', "git push origin main"])
TS = 24
TX_, TY_ = L, 190
tt, tw_ = term(tl, TX_, TY_, size=TS, tid="untrack-term", title="kim의 터미널", tcolor=KIM, shadow=SH_HERO)
o.append(tt)
TH = theight(len(tl), TS)
if TY_ + TH > 950:
    WARN.append(f"untrack terminal too tall: {TY_ + TH}")
UL = tw_ + TX_ + 44
SPOTS = [("git rm --cached .env.local", "파일은 두고<br>기록 대상에서만 빼요 (4강)"),
         (".gitignore:1:.env*", "이제 .gitignore가<br>막아 줘요"),
         ("delete mode 100644 .env.local", "다음 커밋부터<br>레포에 없어요"),
         (f"{H1}..{H2}", "GitHub에도<br>올렸어요")]
for k, (needle, note) in enumerate(SPOTS, 1):
    r = find(tl, needle)
    o.append(lspot(k, TX_, TY_, tw_, TH, ty(TY_, r, TS), lh(TS), bg=T_BG, bar=RED))
    o.append(lab(UL, ty(TY_, r, TS) - 8, note, RED if k < 4 else GR, 30, order=k, at=DELAY(150) + DIM("untrack-notes")))
o.append(lspot_off(5))
W("untrack", o, "3번, 파일을 git 기록 대상에서 빼요. 4강에서 본 git rm --cached예요. 내 컴퓨터의 .env.local 파일은 그대로 두고, git이 더는 추적하지 않게 해요. "
  "git status --short의 D는 다음 커밋에서 레포에서 지워진다는 뜻이에요. .gitignore와 .env.example은 새 파일이라 ??로 보여요. "
  "git check-ignore -v는 .gitignore 몇째 줄이 이 파일을 막는지 알려 줘요. 첫째 줄 .env*가 막고 있어요. 원래 .gitignore가 있던 레포라면 덮어쓰지 말고 빠진 줄만 더해요. "
  "커밋 결과에 delete mode .env.local이 보이고, push까지 해요. git add .이 아니라 파일 이름을 적어서 add했어요. "
  "여기서 다시 물어봐요. 지금 .env.local은 GitHub에서 완전히 사라졌을까요? 다음 두 장에서 확인해요. "
  "터미널 출력은 tools/demo.sh로 임시 폴더에서 실제로 실행한 결과예요. push까지 마친 뒤에 kim도 자기 .env.local에 새 비밀번호를 적어요. 그때는 git status에 아무것도 안 떠요.")

o = [sec("lee-pull")] + head(EB4, "팀원은 pull한 뒤 .env.local을 새로 만들어요", RED)
pl2 = sh("lee pull", ["git pull origin main", "ls -a"])
QS = 24
QX, QY = L, 190
qt, qw = term(pl2, QX, QY, size=QS, tid="lee-pull-term", title="lee의 터미널", tcolor=LEE, shadow=SH_HERO)
o.append(qt)
r = find(pl2, "delete mode 100644 .env.local")
x, y, w_, h_ = mark_at(pl2, r, "delete mode 100644 .env.local", QS, QX, QY)
o.append(lbox(1, x, y, w_ + 14, h_, RED))
rl = len(pl2) - 1
x2, y2, w2, h2 = mark_at(pl2, rl, pl2[rl][1], QS, QX, QY)
o.append(underline(2, x2, x2 + w2, y2 + h2 - 2, OR))
QL = QX + qw + 44
o.append(lab(QL, y - 46, "kim이 지운 기록을 받으면<br>lee의 파일도 지워져요", RED, 30, order=1, at=DELAY(150)))
o.append(lab(QL, y2 + 2, ".env.local이 없어요", OR, 30, order=2, at=DELAY(150)))
nl = [("$", P, "cp .env.example .env.local")]
NS = 26
nt_w = round(tw(ltext(nl[0]), NS)) + 2 * TX + 8
NX_, NY_ = RIGHT - nt_w, QY + theight(len(pl2), QS) - 12
nt, _ = term(nl, NX_, NY_, size=NS, tid="lee-fix", title="다시 만들고, 볼트의 새 값을 넣어요", tcolor=LEE, shadow=SH_SAT, attrs=SLIDE(3, 0, 80))
o.append(nt)
if NY_ + theight(1, NS) > 1000:
    WARN.append("lee-fix too low")
W("lee-pull", o, "4번, 각자 .env.local을 새로 만드는 일이에요. kim의 커밋을 lee가 pull하면 어떻게 될까요? 실제로 해 보니 lee 컴퓨터의 .env.local도 지워졌어요. "
  "git 입장에서는 kim이 .env.local을 레포에서 지웠으니, 받는 쪽에서도 지우는 게 맞아요. lee가 그 파일을 고친 적이 없으면 말없이 지워져요. 고친 적이 있으면 pull이 멈추고 덮어쓸 수 없다는 오류를 내요. "
  "그럴 때는 mv .env.local .env.local.old로 이름을 바꿔 두고 다시 pull해요. .env로 시작하는 이름이어야 .gitignore의 .env*에 걸려서 올라가지 않아요. 필요한 값을 옮긴 뒤에는 지워요. "
  "그다음 .env.example을 복사해서 다시 만들고 볼트의 새 값을 넣어요. 개발 서버는 켜질 때 읽은 값을 계속 쓰니까 npm run dev도 껐다 켜요. Supabase 2강에서 본 거예요. "
  "그래서 키를 바꾸고 파일을 뺄 때는 팀원에게 미리 알려요. pull하면 .env.local이 지워지니 볼트에서 새 값을 받아 다시 만들라고요. "
  "터미널 출력은 tools/demo.sh로 임시 폴더에서 실제로 실행한 결과예요. ls는 터미널 창에서 보이는 모양대로 가로로 옮겼어요.")

o = [sec("history")] + head(EB4, "지난 커밋에는 옛 비밀번호가 그대로 있어요", RED)
hl = sh("history", ["git log --oneline -- .env.local", "git show HEAD~1:.env.local"])
HS = 26
HX, HY = L, 190
ht, hw = term(hl, HX, HY, size=HS, tid="hist-term", title="kim의 터미널", tcolor=KIM, shadow=SH_HERO)
o.append(ht)
r = find(hl, OLDPW)
x, y, w_, h_ = mark_at(hl, r, OLDPW, HS, HX, HY)
o.append(lbox(1, x, y, w_, h_, RED))
HB = HY + theight(len(hl), HS)
rs = find(hl, "git show HEAD~1")
o.append(lab(HX + hw + 36, ty(HY, rs, HS) - 6, "HEAD~1 =<br>하나 전 커밋", GRAY, 26))
HC = [(0, 560, f"font-size:32px;font-weight:700;color:{INK}"), (600, 1128, f"font-size:28px;line-height:1.4;color:{SUB}")]
HD = [["기록에서 지우기<br>(git filter-repo 등)", "이미 clone한 컴퓨터, fork, 캡처에는 남아요.<br>모두의 기록을 force push로 바꿔야 해서 이 수업에서는 다루지 않아요."],
      [f'<span style="color:{GR}">키 바꾸기</span>', "옛 값이 어디에 남아 있어도 접속이 안 돼요. 그래서 이게 1번이에요."]]
o += rows(L, HB + 80, 1728, HD, HC, 150, order_of=lambda i: 2 + i, ids=["hrow0", "hrow1"], kind="rise")
o.append(pulse(4, "hrow1"))
W("history", o, ".env.local을 기록 대상에서 뺐지만, 지난 커밋 안에는 옛 파일이 그대로 있어요. git log에 파일 이름을 붙이면 그 파일을 건드린 커밋만 보여요. "
  "git show HEAD~1:.env.local은 하나 전 커밋에 있던 .env.local의 내용을 보여 줘요. old-pass-1111이 그대로 보여요. GitHub의 커밋 화면에서도 똑같이 볼 수 있어요. "
  "git filter-repo 같은 도구로 기록 자체를 고쳐 쓸 수는 있어요. 하지만 이미 clone한 컴퓨터와 fork에는 남고, 고친 기록을 올리려면 force push가 필요해서 팀원 모두가 영향을 받아요. 그래서 이 수업에서는 다루지 않아요. "
  "GitHub 문서도 기록을 고치기 전에 먼저 비밀을 폐기하거나 교체하라고 해요. 그래서 키 바꾸기가 1번이에요. "
  "터미널 출력은 tools/demo.sh로 임시 폴더에서 실제로 실행한 결과예요.")

# =====================================================================================
# wrap up
# =====================================================================================
o = [sec("cases")] + head("정리", "이럴 땐 이렇게 해요", INK)
CC = [(36, 524, f"font-size:32px;font-weight:700;color:{INK};line-height:1.35"), (600, 1128, f"font-size:28px;line-height:1.45;color:{SUB}")]
CD = [["새 팀원 park이 들어왔어요", f"볼트에 초대해요. park은 clone한 뒤 {chip('cp .env.example .env.local', INK, 24)}을 치고 볼트의 값을 넣어요. 바꿀 키는 없어요."],
      ["단체방에 DB 주소를 붙였어요", "메시지를 지우고 Supabase에서 비밀번호를 다시 만들어요. 새 값을 볼트와 Vercel에 넣고, 각자 .env.local을 고쳐요."],
      ["push가 GH013으로 막혔어요", f"GitHub에는 안 올라갔어요. 토큰이 든 커밋이 마지막 하나면 {chip('git reset HEAD~1', INK, 24)}(2강)으로 풀고, 토큰을 빼고 다시 커밋해요."]]
o += rows(L, 230, 1728, CD, CC, 200, order_of=lambda i: i + 1, ids=[f"crow{i}" for i in range(3)], kind="rise")
for i in range(3):
    o.append(f'<div{bi("fade", i + 1)}{DIM("cases")} style="position:absolute;left:{L}px;top:{230 + i * 200 + 2}px;width:8px;height:196px;background:{[PARK, RED, PUR][i]}"></div>')
o.append(lab(L, 880, "막힌 순간이나 새었다는 걸 안 순간에 레포를 만든 사람에게 먼저 알려요.", INK, 32))
W("cases", o, "실제로 자주 생기는 세 장면이에요. "
  "새 팀원이 오면 볼트에 초대하는 것으로 끝나요. 새어 나간 게 아니라서 키를 바꿀 필요는 없어요. "
  "단체방에 붙였으면 메시지 지우기와 비밀번호 다시 만들기를 같이 해요. 지우기만 하면 이미 본 사람이 있어요. "
  "push가 GH013으로 막혔다면 GitHub에는 올라가지 않았어요. 토큰이 든 커밋이 마지막 하나면 2강에서 본 git reset HEAD~1로 커밋을 풀어요. 파일은 그대로 남으니 토큰을 빼고, 필요하면 .gitignore에 적고 다시 커밋해요. 여러 커밋에 들어 있으면 그 커밋 모두에서 빼야 해요. 혼자 하기 어려우면 멈추고 물어봐요. "
  "어떤 경우든 혼자 조용히 고치지 말고 레포를 만든 사람이나 관리자(Admin)에게 먼저 알려요. 키를 바꾸면 모두가 새 값을 받아야 하거든요.", ("wrap", "정리"))

o = [sec("checklist")] + head("정리", "비밀 값 점검표", INK)
CK = [".gitignore에 .env*와 !.env.example이 있어요",
      "레포에는 .env.example만 있고, 비밀번호 자리는 비어 있어요",
      "비밀 값 이름에 NEXT_PUBLIC_이 붙어 있지 않아요",
      "값은 팀 공유 볼트에서 나누고, 단체방에는 붙이지 않아요",
      "배포 값은 Vercel 환경 변수에 넣고, 바꾸면 Redeploy해요",
      "새어 나가면 키 바꾸기, 볼트와 Vercel, 기록에서 빼기, 각자 .env.local 순서로 해요"]
o.append(f'<div{STAGGER(1, 120)} style="position:absolute;left:{L}px;top:220px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="display:flex;flex-direction:row;align-items:center;gap:28px;height:104px;border-top:2px solid {LINE}">'
                   f'<div style="width:40px;height:40px;flex:none;box-sizing:border-box;border:4px solid {INK};border-radius:8px"></div>'
                   + p(f"font-size:34px;font-weight:700;color:{INK};white-space:nowrap", e(t)) + '</div>' for t in CK) + '</div>')
o.append(hair(L, 220 + 6 * 104, 1728))
o.append(lab(L, 900, chip("git check-ignore -v .env.local", INK, 28) + "  로 1번 줄을 바로 확인할 수 있어요.", SUB, 28))
W("checklist", o, "오늘 내용을 점검표 여섯 줄로 모았어요. 팀 레포를 만든 날, 새 팀원이 온 날, 배포 전에 한 번씩 위에서부터 확인해요. "
  "첫 줄은 git check-ignore -v .env.local로 바로 확인돼요. 아무것도 안 나오면 .gitignore가 .env.local을 막지 못하는 상태예요. "
  "레포를 처음 만들 때 이 점검표의 앞 두 줄을 같이 해 두는 방법은 12강 '팀 저장소 처음 설정하기'에서 이어서 봐요. "
  "팀원이 떠날 때는 볼트 권한을 거두고, 그 사람이 알던 중요한 키를 바꿔 두면 안전해요.")

# =====================================================================================
# toc (page numbers from ORDER)
# =====================================================================================
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(BL, "비밀 값 가려내기", "남이 알면 곤란한 값, NEXT_PUBLIC_", "sort", "next-public"),
         (GR, "값 나눠 주기", ".env.example, 무료 볼트 만들기, Vercel 환경 변수", "env-example", "vercel-env"),
         (PUR, "GitHub push protection", "GH013 메시지, 잡지 못하는 비밀", "push-block", "push-limit"),
         (RED, "새어 나갔을 때", "키 바꾸기, 기록에서 빼기, 새 값 받기", "order", "history")]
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
t.append(lab(L, 920, f"{page['why-chat']}–{page['map']}쪽은 들어가기, {page['cases']}–{page['checklist']}쪽은 상황별 정리와 점검표예요.", SUB, 28))
with open(os.path.join(OUT, "toc.html"), "w", encoding="utf-8") as f:
    f.write("\n".join(t) + f"\n<aside>{e('팀 협업 실전 묶음이라 필요한 파트부터 골라 봐도 돼요. 팀 프로젝트를 시작할 때는 1, 2파트를, 이미 값이 새었다면 4파트부터 봐요. 순서대로 듣는 중이라 .env.local과 Vercel이 처음이면 6쪽까지와 3파트만 먼저 보고, Next.js 10강까지 마친 뒤 나머지로 돌아와요. 4파트의 순서가 이 자료에서 가장 중요해요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T09:00:00Z"}, "lists": "css", "title": "API 키와 환경 변수 관리", "order": ORDER,
        "sections": {**{"intro": SECTIONS["intro"]}, **{k: v for k, v in SECTIONS.items() if k != "intro"}},
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w", encoding="utf-8") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
for w in WARN:
    print("WARN", w)
