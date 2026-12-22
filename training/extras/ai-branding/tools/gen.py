"""Generates every slide of the extra deck "AI로 서비스 로고 만들기" and slides/deck.json.

Story: one made-up service, 모임콕 (friends pick a date together). A one-line request gives a map pin,
so the deck writes a brief first, learns six basics, gets three concepts from the logo-design skill,
picks one with four tests, asks for one concrete fix, sees what the fix lost, asks again with a direction and
a real font, lines up twelve results (six directions, two each) and picks number 10, exports the files and puts them in a Next.js page.
Every logo, reply and screen is a real run (tools/demo.sh, tools/demo-output.md); the files are in tools/assets.
Browser tab and chat card frames are drawn; what is inside them is the real file.

Layout (Stageshow, tools/DESIGN.md): one hero per slide, labels tied with thin leaders, no card grids.
Highlights (tools/HIGHLIGHT.md): slam and shine on the cover, path dot on the map, tints on the prompt,
moving hole on the concept sheet and the choice table, zoom on the PNG pixels, running line on the terminals,
stagger, fly, pen marks, morph of globals.css, drag-to-compare on the result. No typing, no text wipe.
Usage: python3 tools/gen.py slides
"""
import base64, html, json, os, re, sys

sys.dont_write_bytecode = True   # no __pycache__ in the shared tools/ folder
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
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
MAIN, NIGHT = "#FF4B26", "#141414"      # 모임콕 brand colors, from kit/brand.md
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
    return (f'<svg{bi("fade" if dashed or arrow else "draw", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def code(text, color=INK, size=28):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:#ECEAE3;border-radius:8px;padding:2px 10px;white-space:nowrap">{e(text)}</span>'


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




# ---------- pictures ----------
def uri(name):
    mime = "image/svg+xml" if name.endswith(".svg") else "image/png"
    with open(os.path.join(HERE, "assets", name), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def img(name, x, y, w, h, order=None, alt="", kind="pop", iid=None, attrs="", style=""):
    i = f' id="{iid}"' if iid else ""
    return (f'<img{i}{bi(kind, order)}{attrs} src="{uri(name)}" alt="{e(alt)}" '
            f'style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;display:block;{style}">')


def panel(x, y, w, h, inner="", pid=None, color=CARD, attrs="", r=18, shadow=SH_HERO, border=""):
    i = f' id="{pid}"' if pid else ""
    if x + w > 1824:
        WARN.append(f"panel {pid} right edge {x + w}")
    return (f'<div{i}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color};border-radius:{r}px;'
            f'box-shadow:{shadow};overflow:hidden;{border}">{inner}</div>')


def pill(x, y, text, color, order=None, size=26, kind="pop", at="", pid=None):
    i = f' id="{pid}"' if pid else ""
    h = round(size * 1.8)
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;height:{h}px;padding:0 {round(size * .7)}px;border-radius:{h // 2}px;background:{color};"
             f"font-size:{size}px;font-weight:700;line-height:{h}px;color:#FFFFFF;white-space:nowrap", e(text), i + bi(kind, order) + at)


def tabbar(w, title, icon, h=60):
    """The top of a browser window: one tab with its icon and title. icon is a file in assets."""
    ic = f'<img src="{uri(icon)}" alt="" style="width:26px;height:26px;border-radius:5px;display:block">'
    return (f'<div style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;background:#E4E1D8">'
            f'<div style="position:absolute;left:24px;top:10px;width:270px;height:{h - 10}px;background:#FFFFFF;border-radius:12px 12px 0 0;display:flex;flex-direction:row;align-items:center;gap:12px;padding:0 18px">'
            + ic + p(f"font-size:22px;font-weight:500;color:{INK};white-space:nowrap", e(title)) + '</div></div>')


EB = ["1 · 왜 필요한가", "2 · 브랜딩 기초 여섯 가지", "3 · AI에게 시안 받기", "4 · 고르고 고치기", "5 · 서비스에 넣기", "6 · 조심할 것과 정리"]
EC = [RED, BL, PUR, OR, GR, SUB]

# --- slides ---

# =====================================================================================================
# cover, toc (toc is written last)
# =====================================================================================================
o = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
     '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 번외</p>',
     f'<h1{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.12;color:#F6F5F1">AI로 서비스<br>로고 만들기</h1>',
     '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">디자이너 없이 브리프부터<br>우리 서비스 화면까지</p>']
for i in range(12):
    x, y = 1090 + i % 3 * 232, 96 + i // 3 * 232
    o.append(img(f"v{i + 1}-icon.svg", x, y, 192, 192, alt=f"모임콕 시안 {i + 1}번", iid=f"cov{i + 1}", style="border-radius:42px"))
o.append(box(2, 1090 - 14, 96 + 3 * 232 - 14, 220, 220, "#F2B27A", 6, 52))
o.append(shine(2, "cov10"))
W("cover", o, "오늘은 우리 서비스의 로고를 AI와 같이 만들어요. 오른쪽 열두 개는 이 자료를 만들면서 AI에게 실제로 받은 로고 시안이고, 동그라미 친 10번을 골랐어요. 모임콕은 친구들이 모일 날짜를 정해 주는 앱으로, 설명하려고 지어낸 서비스예요. 디자인 도구는 쓰지 않아요. 우리가 할 일은 무엇을 만들지 적고, 고르고, 고칠 곳을 말하는 거예요.", ("intro", "들어가기"))
ORDER.append("toc")

# =====================================================================================================
# part 1
# =====================================================================================================
o = [sec("why")] + head(EB[0], "한 줄만 부탁하면 AI가 우리 서비스를 짐작해요", EC[0])
o.append(p(f"position:absolute;left:{L}px;top:226px;height:84px;padding:0 34px;border-radius:42px 42px 8px 42px;background:{INK};font-size:36px;font-weight:700;line-height:84px;color:#FFFFFF;white-space:nowrap", "모임콕 로고 만들어 줘."))
o.append(img("plain-icon.svg", 1090, 226, 620, 620, 1, "AI가 그린 지도 핀 로고", iid="pin"))
o.append(p(f"position:absolute;left:{L}px;top:392px;width:800px;font-size:34px;font-weight:500;line-height:1.6;color:{INK}",
           f'서비스 내용을 몰라서 <span{MARK(2)} style="background:#F7D9D4;color:{RED};font-weight:700;border-radius:6px;padding:0 6px">약속을 잡고 사람을 모으는 서비스</span>라고 가정했어요.', bi("rise", 1)))
o.append(lab(L, 516, "AI가 로고와 함께 보낸 답", GRAY, 26, 1))
o.append(lab(L, 640, "보이는 것", GRAY, 28, 3))
o.append(lab(L + 230, 632, "장소를 찾는 지도 앱", RED, 40, 3))
o.append(lab(L, 722, "우리가 만든 것", GRAY, 28, 3, at=DELAY(150)))
o.append(lab(L + 230, 714, "날짜를 정하는 앱", GR, 40, 3, at=DELAY(150)))
o.append(lead(674, 660, 1210, 560, RED, 3))
o.append(caption("그림 솜씨가 모자란 게 아니라, 우리 서비스를 몰랐어요.", 910, 3))
W("why", o, "AI에게 이름만 알려 주면 나머지는 짐작으로 채워요. 모임콕 로고 만들어 줘라고만 부탁했더니 지도 핀이 나왔어요. 핀은 장소를 뜻하니 지도 앱처럼 보여요. 모임콕은 날짜를 정하는 앱이에요. AI도 답에서 서비스 내용을 몰라서 가정했다고 말했어요. 팀 프로젝트 이름으로 똑같이 한 줄만 보내 보면 어떤 짐작이 나오는지 바로 볼 수 있어요. 그림과 문장은 Claude Code로 실제로 실행한 결과예요.", ("p1", "왜 필요한가"))

o = [sec("why-brief")] + head(EB[0], "서비스 설명 몇 줄을 주니 다른 그림이 나와요", EC[0])
rows = [("하는 일", "친구들이 모일 날짜를 정해 주는 앱"), ("쓰는 사람", "단톡방에서 약속을 잡는 20~30대"), ("피할 것", "달력 그림, 말풍선")]
o.append(lab(L, 220, "이번에 함께 준 설명", GRAY, 28))
for i, (k, v) in enumerate(rows):
    y = 280 + i * 180
    o.append(hair(L, y, 760))
    o.append(lab(L, y + 34, k, RED, 30))
    o.append(lab(L, y + 84, v, INK, 40))
o.append(hair(L, 280 + 3 * 180, 760))
box_ = [("bo1.svg", 364, 142, "‘콕’ 글자 속에 찍은 점"), ("bo2.svg", 452, 120, "셋이 모두 겹치는 날"), ("bo3.svg", 456, 120, "ㅋ에 콕 찍은 점")]
for i, (f_, w_, h_, t) in enumerate(box_):
    y = 214 + i * 222
    hh = 150 if i else 176
    ww = hh * w_ / h_
    o.append(img(f_, 1000 - (0 if i else 24), y + (0 if i else -8), ww, hh, 1, t, kind="rise", attrs=DELAY(i * 150)))
    o.append(lab(1010, y + 158, t, SUB, 28, 1, at=DELAY(i * 150)))
o.append(caption("같은 AI예요. 바뀐 것은 우리가 준 설명뿐이에요.", 910, 2))
W("why-brief", o, "같은 AI에게 설명 몇 줄을 더 줬을 뿐인데 그림이 서비스 이야기를 하기 시작해요. 핀은 사라졌어요. 첫 번째는 콕이라는 글자 속에 점을 찍었고, 두 번째는 친구 셋이 모두 되는 날을 겹친 원으로 그렸어요. 세 번째는 ㅋ에 점을 찍었어요. 이 설명 묶음을 브리프라고 불러요. 화면에는 여섯 줄 중 세 줄만 옮겼어요. 앞 장과 같은 도구, 같은 모델로 스킬 없이 실행한 결과예요.")

o = [sec("map")] + head(EB[0], "우리가 정하고, AI가 그려요", EC[0])
YA, YB = 380, 690
o.append(f'<div style="position:absolute;left:{L}px;top:{YA - 110}px;width:1728px;height:220px;background:rgba(36,89,201,.07);border-radius:20px"></div>')
o.append(f'<div style="position:absolute;left:{L}px;top:{YB - 110}px;width:1728px;height:220px;background:rgba(255,75,38,.08);border-radius:20px"></div>')
o.append(lab(L + 34, YA - 26, "우리", BL, 38))
o.append(lab(L + 34, YB - 26, "AI", MAIN, 38))
st = [(360, YA, "브리프 쓰기", BL), (610, YB, "시안 세 개", MAIN), (860, YA, "하나 고르기", BL), (1090, YA, "고칠 곳 말하기", BL), (1340, YB, "고치고 파일 뽑기", MAIN), (1640, YA, "서비스에 넣기", BL)]
d_ = "M360,380 C485,380 485,690 610,690 C735,690 735,380 860,380 L1090,380 C1215,380 1215,690 1340,690 C1490,690 1490,380 1640,380"
o.append(path_svg(d_, "#A9AEBB", 1, 5, arrow=False, pid="flow"))
for i, (x, y, t, c) in enumerate(st):
    o.append(f'<div{bi("pop", 1)}{DELAY(150 + i * 130)} style="position:absolute;left:{x - 34}px;top:{y - 34}px;width:68px;height:68px;border-radius:34px;background:{c};border:6px solid #F6F5F1">'
             + p("font-size:30px;font-weight:900;line-height:56px;text-align:center;color:#FFFFFF", str(i + 1)) + '</div>')
    wd = 260
    o.append(p(f"position:absolute;left:{x - wd / 2:.0f}px;top:{y - 92 if y == YA else y + 44}px;width:{wd}px;font-size:30px;font-weight:700;line-height:1.3;text-align:center;color:{INK}", t, bi("fade", 1) + DELAY(200 + i * 130)))
o.append(f'<div{PATH(2, "flow", 2400)} style="position:absolute;left:1606px;top:{YA - 34}px;width:68px;height:68px;border-radius:34px;background:{BL};border:6px solid #F6F5F1">'
         + p("font-size:30px;font-weight:900;line-height:56px;text-align:center;color:#FFFFFF", "6") + '</div>')
o.append(caption("고르는 기준은 AI에게 맡기지 않아요. 그래서 기초부터 배워요.", 900, 2))
W("map", o, "로고 하나가 나오기까지 여섯 단계를 거치고, 그중 네 단계는 우리 일이에요. 위쪽 파란 줄이 우리가 하는 일이고 아래쪽 줄이 AI가 하는 일이에요. AI는 그리는 일을 몇 분 만에 해요. 대신 무엇을 만들지, 어느 것이 우리에게 맞는지는 몰라요. 2파트에서 그 판단에 필요한 기초 여섯 가지를 먼저 보고, 3파트부터 이 순서대로 따라가요.")

# =====================================================================================================
# part 2
# =====================================================================================================
o = [sec("brand")] + head(EB[1], "로고는 브랜드의 한 부분이에요", EC[1])
BW, BX, BY = 1000, 470, 214
BH = 60 + round(BW * 1080 / 1920)
o.append(panel(BX, BY, BW, BH, tabbar(BW, "모임콕", "icon.png") + f'<img src="{uri("after.png")}" alt="모임콕 화면" style="position:absolute;left:0;top:60px;width:{BW}px;height:{BH - 60}px;display:block">', "app"))
k = BW / 960
labs = [("로고", (BX + 128 * k, BY + 60 + 60 * k), (L, 296), 330, MAIN), ("말투", (BX + 128 * k, BY + 60 + 205 * k), (L, 456), 330, BL), ("색", (BX + 128 * k, BY + 60 + 460 * k), (L, 700), 330, OR)]
for i, (t, (px_, py_), (lx, ly), _, c) in enumerate(labs):
    o.append(lab(lx, ly - 26, t, c, 38, 1, at=DELAY(i * 150)))
    o.append(lead(lx + tw(t, 38, False) + 16, ly, px_ - 12, py_, c, 1))
for i, (t, (px_, py_), ly, c) in enumerate([("이름", (BX + 170, BY + 34), 250, INK), ("글꼴", (BX + 518 * k, BY + 60 + 152 * k), 420, PUR), ("쓰는 느낌", (BX + 831 * k, BY + 60 + 325 * k), 600, GR)]):
    o.append(lab(1590, ly - 26, t, c, 38, 1, at=DELAY(450 + i * 150)))
    o.append(lead(1576, ly, px_ + 12, py_, c, 1))
o.append(caption("이 모두가 모여 주는 인상이 브랜드예요. 서비스와 파비콘의 차이와 같아요.", 910, 2))
W("brand", o, "브랜드는 사람이 우리 서비스를 만날 때마다 쌓이는 인상이고, 로고는 그 인상을 떠올리게 하는 표시예요. 화면 하나에도 이름, 로고, 글꼴, 색, 콕콕 찍어 주세요 같은 말투, 쓸 때의 느낌이 같이 있어요. 개발로 치면 파비콘이 서비스 전부가 아닌 것과 같아요. 로고만 예쁘고 화면의 색과 글꼴이 제각각이면 같은 서비스로 보이지 않아요. 그래서 오늘은 로고에 색과 글꼴까지 묶어서 정해요. 화면은 Next.js로 만든 예제를 실제로 띄워 찍었어요.", ("p2", "브랜딩 기초"))

o = [sec("brief")] + head(EB[1], "브리프는 로고의 요구사항이에요", EC[1])
BR = [("# 브리프", ""), ("- 이름: 모임콕", ""), ("- 하는 일: 친구들이 모일 날짜를 정해 주는 앱", "그림의 소재"), ("- 쓰는 사람: 단톡방에서 약속을 잡는 20~30대", "누구 눈에 맞출지"),
      ("- 느낌: 가벼운, 또렷한, 다정한", "선과 색의 성격"), ("- 피할 것: 달력 그림, 말풍선", "뻔한 그림 막기"), ("- 쓸 곳: 브라우저 탭, 공유 카드, 발표 자료", "크기와 모양의 조건")]
FS, LH, CX_, CY_ = 32, 76, L, 214
CWD, CH = 1080, 7 * LH + 100
inner = p(f"position:absolute;left:36px;top:16px;font-family:{MONO};font-size:24px;font-weight:700;color:{GRAY}", "brief.md")
for i, (t, _) in enumerate(BR):
    k_, _, v_ = t.partition(":")
    tx = f'<span style="color:{BL};font-weight:700">{e(k_ + ":")}</span>{e(v_)}' if v_ else f"<b>{e(t)}</b>"
    inner += p(f"position:absolute;left:36px;top:{70 + i * LH}px;height:{LH}px;font-family:{MONO};font-size:{FS}px;line-height:{LH}px;color:{INK};white-space:pre", tx)
o.append(panel(CX_, CY_, CWD, CH, inner, "code"))
for i, (t, m) in enumerate(BR):
    if not m:
        continue
    cy = CY_ + 70 + i * LH + LH / 2
    o.append(lead(1238, cy, CX_ + 36 + tw(t, FS) + 14, cy, "#9AA3B5", 1))
    o.append(lab(1250, cy - 24, m, INK, 34, 1, at=DELAY((i - 2) * 120)))
wb, _ = whybox(["채팅에 적으면 새 대화마다 다시 적어요. 파일로 두면 팀이 같이 고치고 AI도 늘 같은 내용을 읽어요."], 2)
o.append(wb)
W("brief", o, "기능을 만들기 전에 요구사항을 적듯이, 로고를 만들기 전에 브리프를 적어요. 여섯 줄이면 돼요. 하는 일에서 그림의 소재가 나오고, 쓰는 사람과 느낌에서 선과 색의 성격이 나와요. 피할 것에는 누구나 먼저 떠올리는 그림을 적어요. 날짜 앱이면 달력, 채팅 앱이면 말풍선이에요. 쓸 곳을 적으면 AI가 작은 크기까지 생각해서 그려요. 팀이 다 같이 읽고 고개를 끄덕일 때까지 고쳐요. AI에게 대신 써 달라고 하지 않고 직접 써요.")

o = [sec("brief-words")] + head(EB[1], "누가 읽어도 같은 뜻이 되게 적어요", EC[1])
o.append(lab(L, 220, "읽는 사람마다 달라요", RED, 30))
o.append(lab(940, 220, "그림으로 옮길 수 있어요", GR, 30))
WD = [("느낌", "세련되고 힙하게", "가벼운, 또렷한, 다정한"), ("쓰는 사람", "모두가 쓰는 앱", "단톡방에서 약속을 잡는 20~30대"), ("피할 것", "촌스럽지 않게", "달력 그림, 말풍선"), ("쓸 곳", "여기저기", "브라우저 탭, 공유 카드, 발표 자료")]
for i, (k_, a_, b_) in enumerate(WD):
    y = 280 + i * 142
    o.append(hair(L, y, 1728))
    o.append(lab(L, y + 24, k_, GRAY, 26))
    o.append(lab(L, y + 62, a_, SUB, 38, weight=500))
    o.append(path_svg(f"M790,{y + 86} L880,{y + 86}", "#A9AEBB", i + 1, 4))
    o.append(lab(940, y + 58, b_, INK, 42, i + 1, kind="rise"))
o.append(hair(L, 280 + 4 * 142, 1728))
o.append(caption("‘힙하게’는 사람마다 다르게 읽어요. AI도 마찬가지예요.", 910, 4))
W("brief-words", o, "브리프는 짧아도 되지만 뜻이 하나로 읽혀야 해요. 세련되고 힙하게는 팀원 넷이 네 가지로 떠올려요. 가벼운, 또렷한, 다정한처럼 형용사 세 개로 줄이면 선을 굵게 할지, 끝을 둥글게 할지 정할 수 있어요. 모두가 쓰는 앱도 마찬가지예요. 우리 서비스를 가장 먼저 쓸 한 사람을 떠올리고 그 사람을 적어요. 팀마다 자기 브리프에서 왼쪽 같은 말을 하나씩 찾아 오른쪽처럼 바꿔 보게 해 주세요.")

o = [sec("types")] + head(EB[1], "로고는 네 종류에서 골라요", EC[1])
TY = [("v1-lockup.svg", 400, 148, "글자형", "이름을 그대로 써요", "이름이 짧을 때"), ("v10-symbol.svg", 290, 290, "이니셜형", "글자 하나만 써요", "이름이 길거나 탭에 넣을 때"),
      ("v5-symbol.svg", 260, 260, "그림형", "뜻을 도형으로 그려요", "이름이 이미 알려졌을 때"), ("v4-lockup.svg", 400, 134, "합친 형", "그림 옆에 이름을 붙여요", "처음 나온 서비스")]
for i, (f_, w_, h_, t, d1, d2) in enumerate(TY):
    x = L + i * 440
    cx = x + 200
    o.append(img(f_, cx - w_ / 2, 400 - h_ / 2, w_, h_, 1, t, kind="rise", attrs=DELAY(i * 130), iid=f"ty{i}"))
    o.append(hair(x, 580, 400, GR if i == 3 else LINE, h=4 if i == 3 else 2))
    o.append(lab(x, 604, t, GR if i == 3 else INK, 40))
    o.append(lab(x, 672, d1, SUB, 30, weight=500))
    o.append(lab(x, 736, "잘 맞는 때", GRAY, 24))
    o.append(p(f"position:absolute;left:{x}px;top:772px;width:400px;font-size:32px;font-weight:700;line-height:1.35;color:{INK}", d2))
o.append(pulse(2, "ty3"))
o.append(caption("처음이면 합친 형으로 만들어요. 그림만 떼어 탭 아이콘으로 써요.", 910, 2))
W("types", o, "로고 종류를 고르는 일은 화면 틀을 먼저 정하는 일과 비슷해요. 글자형은 이름 자체가 로고예요. 이니셜형은 한 글자만 남긴 거예요. 두 번째 그림은 콕의 ㅋ이에요. 그림형은 글자 없이 도형만 써서, 이름을 모르는 사람에게는 무엇인지 전해지지 않아요. 합친 형은 그림과 이름을 나란히 두는 방식이에요. 새 서비스는 이름부터 알려야 하니 합친 형이 무난하고, 좁은 자리에는 그림만 떼어 써요. 네 그림은 모두 뒤에서 AI에게 받을 모임콕 시안이에요.")

o = [sec("criteria")] + head(EB[1], "좋은 로고는 네 가지 테스트를 통과해요", EC[1])
CR = [("한 문장으로 설명돼요", "그림을 보고 ‘왜 이 모양이야?’에 한 문장으로 답해 봐요"), ("16px에서도 보여요", "브라우저 탭 크기로 줄여 봐요"), ("흑백이어도 알아봐요", "색을 빼고 봐요"), ("다른 서비스와 헷갈리지 않아요", "팀 밖 사람에게 무엇으로 보이는지 물어봐요")]
for i, (t, how) in enumerate(CR):
    y = 226 + i * 164
    o.append(hair(L, y, 1728))
    o.append(f'<div{bi("rise", i + 1)} style="position:absolute;left:{L}px;top:{y + 4}px;width:1300px;height:156px">'
             + p(f"position:absolute;left:0;top:36px;font-size:60px;font-weight:900;line-height:1.45;color:{BL}", str(i + 1))
             + p(f"position:absolute;left:110px;top:26px;font-size:42px;font-weight:700;line-height:1.3;color:{INK};white-space:nowrap", t)
             + p(f"position:absolute;left:110px;top:90px;font-size:30px;line-height:1.35;color:{SUB};white-space:nowrap", how) + '</div>')
o.append(hair(L, 226 + 4 * 164, 1728))
VX = 1640
o.append(img("v10-lockup.svg", VX - 150, 226 + 34, 300, 96, 1))
o.append(img("favicon.svg", VX - 8, 390 + 74, 16, 16, 2))
o.append(ring(2, VX - 8, 390 + 74, 16, 16, OR, 4))
o.append(img("v10-mono.svg", VX - 150, 554 + 34, 300, 96, 3))
o.append(img("b-symbol.svg", VX - 120, 718 + 34, 96, 96, 4))
o.append(img("v10-symbol.svg", VX + 14, 718 + 24, 116, 116, 4))
W("criteria", o, "예쁜지 묻기 전에 네 가지를 통과하는지 봐요. 코드가 테스트를 통과하는지 보는 것과 같아요. 첫째, 한 문장으로 설명돼야 해요. 생각이 두 개 들어가면 설명이 길어져요. 둘째, 브라우저 탭에 들어가는 16px에서도 보여야 해요. 오른쪽 동그라미 안의 작은 점이 실제 16px 크기예요. 셋째, 색을 빼도 알아볼 수 있어야 해요. 그래서 시안은 흑백으로 받아요. 넷째, 다른 서비스와 헷갈리지 않아야 해요. 이건 만든 사람 눈에는 잘 안 보이니 팀 밖 사람에게 물어봐요. 4파트에서 이 네 줄로 시안을 골라요.")

o = [sec("small")] + head(EB[1], "16px로 줄이면 남는 것과 사라지는 것이 보여요", EC[1])
SM = [("v1-lockup", "이름 전체", "글자가 뭉개져요", RED), ("v11-icon", "두 친구 얼굴", "표정이 사라져요", OR), ("v10-icon", "굵은 ㄱ과 점", "모양이 남아요", GR)]
for i, (f_, t, v, c) in enumerate(SM):
    x = L + i * 600
    o.append(f'<div style="position:absolute;left:{x}px;top:216px;width:528px;height:500px;background:#FFFFFF;border-radius:18px;box-shadow:{SH_HERO}"></div>')
    o.append(f'<img{bi("pop", i + 1)} src="{uri(f"px16-{f_}.png")}" alt="16px로 줄인 {t}" style="position:absolute;left:{x + 40}px;top:242px;width:448px;height:448px;image-rendering:pixelated;display:block">')
    o.append(img(f"{f_}.svg", x + 4, 752, 16, 16))
    o.append(lab(x + 40, 738, f"실제 크기 · {t}", GRAY, 28))
    o.append(lab(x, 790, v, c, 42, i + 1, kind="rise"))
o.append(caption("가로로 긴 이름은 탭에 넣지 않아요. 그림만 떼어서 넣어요.", 910, 3))
W("small", o, "큰 화면에서 멋진 그림이 탭 크기에서는 알아볼 수 없을 때가 많아요. 흰 칸은 세 시안을 가로세로 16칸으로 줄인 뒤 다시 28배 키운 모습이에요. 이름 전체는 글자가 무너졌어요. 두 친구 얼굴은 색 덩어리만 남고 눈과 입이 흩어져요. 굵은 도형 둘로 된 ㅋ은 모양이 남아요. 요즘 노트북 화면은 16px 자리에 점을 더 촘촘히 찍어서 이보다 또렷하게 보이지만, 여기서 읽히면 어디서든 읽혀요. 크롬으로 실제로 줄여서 찍은 그림이에요.")

o = [sec("color")] + head(EB[1], "색 둘, 글꼴 하나로 시작해요", EC[1])
o.append(f'<div{bi("pop", 1)} style="position:absolute;left:{L}px;top:220px;width:560px;height:320px;background:{MAIN};border-radius:20px">'
         + p(f"position:absolute;left:34px;top:28px;font-size:30px;font-weight:700;color:{NIGHT}", "대표색") + p(f"position:absolute;left:34px;top:216px;font-family:{MONO};font-size:46px;font-weight:700;color:{NIGHT}", "#FF4B26", ' id="hex1"') + '</div>')
o.append(f'<div{bi("pop", 1)}{DELAY(150)} style="position:absolute;left:{L}px;top:564px;width:560px;height:180px;background:{NIGHT};border-radius:20px">'
         + p("position:absolute;left:34px;top:24px;font-size:30px;font-weight:700;color:#FFFFFF", "보조색") + p(f"position:absolute;left:34px;top:92px;font-family:{MONO};font-size:38px;font-weight:700;color:#FFFFFF", "#141414", ' id="hex2"') + '</div>')
o.append(p(f"position:absolute;left:{L}px;top:764px;width:560px;font-size:46px;font-weight:700;line-height:1.3;font-family:Pretendard,{SANS};color:{INK}", "프리텐다드 Pretendard", bi("rise", 1) + DELAY(300)))
KT = ["/* app/globals.css */", ":root {", "  --main: #FF4B26;", "  --foreground: #141414;", "}"]
t = Term([("d", KT[0]), ("o", KT[1]), ("o", KT[2], f'  <span style="color:#FFB4A6">--main</span>: <span style="color:#FFB4A6" data-build-in="fly order 2" data-from="hex1">#FF4B26</span>;'),
          ("o", KT[3], f'  <span style="color:#C9D3FF">--foreground</span>: <span style="color:#C9D3FF" data-build-in="fly order 2" data-from="hex2">#141414</span>;'), ("o", KT[4])], 780, 220, 40, w=1044, tid="css")
o.append(t.html())
y0 = t.y + t.h + 40
o.append(lab(780, y0, "대표색", MAIN, 32, 3))
o.append(lab(910, y0, "버튼, 고른 날짜처럼 눈이 먼저 가야 할 곳에만 써요", INK, 32, 3, weight=500))
o.append(lab(780, y0 + 64, "보조색", NIGHT, 32, 3, at=DELAY(120)))
o.append(lab(910, y0 + 64, "글자와 어두운 바탕, 주홍 버튼 위 글자에 써요", INK, 32, 3, weight=500, at=DELAY(120)))
wb, wy = whybox(["화면마다 색을 직접 적으면 바꿀 때 모두 찾아 고쳐야 해요. 한 줄로 모으면 그 줄만 고쳐요."], 3)
o.append(wb)
W("color", o, "색과 글꼴은 적게 정할수록 화면이 한 서비스처럼 보여요. 대표색 하나, 보조색 하나, 글꼴 하나면 시작할 수 있어요. 대표색은 버튼처럼 눈이 먼저 가야 할 곳에만 써요. 곳곳에 다 쓰면 어디를 봐야 할지 알 수 없어요. 정한 색은 CSS 변수로 옮겨요. HTML과 CSS 12강에서 쓴 :root와 var()예요. 글꼴은 한글과 영문이 다 들어 있고 누구나 무료로 쓸 수 있는 프리텐다드를 골랐어요. 주홍 위에는 흰 글자 대신 먹색 글자를 올려요. 명암비가 흰 글자는 3.3 대 1, 먹색 글자는 5.5 대 1이라서 먹색만 웹 접근성 지침이 본문 글자에 권하는 4.5 대 1을 넘어요. 이 계산은 AI가 색을 정하면서 알려 줬어요.")

o = [sec("files")] + head(EB[1], "SVG는 원본 코드, PNG는 빌드 결과예요", EC[1])
o.append(f'<div style="position:absolute;left:{L}px;top:216px;width:1728px;height:540px;background:#FFFFFF;border-radius:18px;box-shadow:{SH_HERO}"></div>')
o.append(f'<img src="{uri("px32-v10-symbol.png")}" alt="32px PNG를 키운 모습" style="position:absolute;left:250px;top:246px;width:480px;height:480px;image-rendering:pixelated;display:block">')
o.append(img("v10-symbol.svg", 1190, 246, 480, 480, alt="같은 크기로 키운 SVG"))
o.append(hair(960, 256, 2, LINE, h=460))
o.append(lab(L, 780, "PNG", RED, 40, 1))
o.append(lab(L + 110, 786, "점을 찍어 저장해요. 키우면 계단이 보여요", INK, 32, 1, weight=500))
o.append(lab(984, 780, "SVG", GR, 40, 1))
o.append(lab(984 + 110, 786, "그리는 방법을 저장해요. 얼마든지 키워요", INK, 32, 1, weight=500))
o.append(zoom(2, 330, 450, 170, 200, pad=60, max_scale=3))
o.append(zoom_off(3))
o.append(caption("SVG를 보관하고, 탭 아이콘과 공유 카드에 넣을 PNG는 그때그때 뽑아요.", 900, 3))
W("files", o, "로고 원본은 SVG로 보관해요. 왼쪽은 32px짜리 PNG를 15배 키운 모습이고, 오른쪽은 같은 로고의 SVG예요. SVG는 여기서 저기까지 선을 그으라는 글자로 된 파일이라 얼마로 키워도 다시 그려져요. VS Code로 열면 코드가 보이고, 색도 글자를 고쳐서 바꿀 수 있어요. PNG는 정해진 크기로 구워 낸 결과라서, 탭 아이콘이나 공유 카드처럼 크기가 정해진 곳에 넣어요. PNG를 고치지 말고 SVG를 고친 뒤 다시 뽑아요.")

# =====================================================================================================
# part 3
# =====================================================================================================
APP = "~/my-team-app"
o = [sec("folder")] + head(EB[2], "프로젝트 폴더 안에 brand 폴더를 만들어요", EC[2])
t = Term([("$", "~", "cd my-team-app"), ("$", APP, "mkdir brand"), ("$", APP, "code .")], L, 214, 40, w=1040, tid="mk")
o.append(t.html())
o.append(run(1, t.x + 10, t.top(0), t.w - 20, t.lp * 2))
o.append(run(2, t.x + 10, t.top(2), t.w - 20, t.lp))
o.append(run_off(3))
o.append(p(f"position:absolute;left:{L}px;top:532px;width:1080px;font-size:35px;font-weight:500;line-height:1.6;color:{INK};white-space:nowrap", f"VS Code에서 {code('brand/brief.md', BL, 33)}를 만들고 브리프 여섯 줄을 적어요.", bi("rise", 2)))
o.append(panel(L, 612, 1040, 238, "".join(p(f"position:absolute;left:{36 + (k_ // 3) * 500}px;top:{24 + (k_ % 3) * 64}px;font-family:{MONO};font-size:32px;font-weight:700;line-height:1.5;color:{BL};white-space:pre", f"- {n_}:")
                                               for k_, n_ in enumerate(["이름", "하는 일", "쓰는 사람", "느낌", "피할 것", "쓸 곳"])), "tmpl", attrs=bi("rise", 2) + DELAY(150)))
TX = 1220
o.append(panel(TX, 214, 604, 520,
               "".join(p(f"position:absolute;left:{x}px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:{wt};line-height:1.4;color:{c};white-space:pre", tt)
                       for x, y, tt, c, wt in [(40, 32, "my-team-app/", INK, 700), (88, 102, "app/", GRAY, 400), (88, 162, "public/", GRAY, 400), (88, 222, "package.json", GRAY, 400), (88, 312, "brand/", INK, 700), (136, 376, "brief.md", BL, 700)]), "tree"))
o.append(box(3, TX + 66, 506, 440, 158, GR, 5, 14))
o.append(lab(TX, 762, "로고 작업은 모두 여기에 모아요", GR, 34, 3))
wb, _ = whybox(["브리프와 시안이 코드와 같은 레포에 남아서 팀원도 받아 볼 수 있어요. AI도 우리 프로젝트를 읽고 물어봐요."], 3)
o.append(wb)
W("folder", o, "로고 작업은 새 프로젝트를 만들지 않고 지금 하는 팀 프로젝트 폴더에서 해요. my-team-app은 우리 팀 폴더 이름으로 바꿔서 쳐요. 그 안에 brand 폴더를 하나 만들어요. 브리프, 시안, 완성된 로고를 모두 brand에 모으면 app 폴더의 코드와 섞이지 않아요. brand 폴더에 brief.md를 만들고 앞에서 다듬은 브리프를 팀이 직접 적어요. 프로젝트 폴더에서 해 보니 AI가 package.json을 읽고 거기 적힌 영문 이름을 써도 되는지 물었어요. 같은 순서로 로고 파일까지 만들어 봤을 때 바뀐 것은 brand 폴더뿐이었어요.", ("p3", "시안 받기"))

o = [sec("level")] + head(EB[2], "튜터가 Level1이면 단계부터 올려요", EC[2])
o.append(p(f"position:absolute;left:{L}px;top:214px;height:80px;padding:0 32px;border-radius:40px 40px 8px 40px;background:{INK};font-size:34px;font-weight:700;line-height:80px;color:#FFFFFF;white-space:nowrap", "우리 서비스 로고를 만들어 줘."))
t = Term([("o", "직접 만들어 볼 수 있게 도와드릴게요."), ("o", "아래 세 줄을 채워서 보내 주세요."), ("d", "1) 내가 해 본 것:"), ("d", "2) 기대한 결과:"), ("d", "3) 실제로 나온 결과나 오류:")], L, 330, 30, w=800, tid="gate")
o.append(t.html())
o.append(lab(L, 690, "Level1에서는 AI가 파일을 만들지 않아요", RED, 36))
SX = 1010
o.append(lab(SX, 214, "Claude Code 안에서", GRAY, 30, 1))
for i, (c_, d_) in enumerate([("/level 2 수업코드", "선생님이 알려 주는 코드를 적어요"), ("/exit", "한 번 나가요"), ("claude", "프로젝트 폴더에서 다시 켜요")]):
    y = 268 + i * 130
    o.append(f'<div{bi("rise", 1)}{DELAY(i * 160)} style="position:absolute;left:{SX}px;top:{y}px;width:814px;height:128px;border-top:2px solid {LINE}">'
             + p(f"position:absolute;left:0;top:28px;font-size:52px;font-weight:900;line-height:1.2;color:{PUR}", str(i + 1))
             + p(f"position:absolute;left:70px;top:16px;font-family:{MONO};font-size:36px;font-weight:700;line-height:1.4;color:{INK};white-space:nowrap", c_)
             + p(f"position:absolute;left:70px;top:70px;font-size:29px;line-height:1.4;color:{SUB};white-space:nowrap", d_) + '</div>')
o.append(hair(SX, 268 + 390, 814))
o.append(lab(SX, 690, "시작 줄에 ‘Level2 주니어’가 보이면 됐어요", GR, 36, 2))
o.append(lab(L, 800, "시작 줄에 claude-tutor가 없으면 튜터가 없는 폴더예요. 이 장은 건너뛰어요.", INK, 32, 2, weight=500))
wb, _ = whybox(["Level2는 파일을 만들기 전에 먼저 물어봐요. 읽고 허락해요. 로고가 끝나면 /level 1로 돌아와요."], 3)
o.append(wb)
W("level", o, "프로젝트 폴더에 튜터가 켜져 있고 Level1이면 먼저 Level2로 올려요. Level1은 숙제를 대신 하지 않도록 만들어 달라는 말을 돌려보내고 파일 만들기도 막아요. 왼쪽 글은 Level1 폴더에서 로고를 부탁했을 때 실제로 나온 답이에요. /level 뒤에 2와 수업에서 받은 코드를 적고, /exit로 나갔다가 다시 켜요. Level2에서는 AI가 명령을 실행하거나 파일을 만들기 전에 물어봐요. 시안 세 개를 받는 동안 허락을 두 번 눌렀어요. 튜터가 로고 스킬의 검사 도구를 막는 때가 있는데, 그래도 시안은 나와요. 그때는 16px로 줄인 모습을 직접 봐요. 로고 작업이 끝나면 /level 1로 내려요. 내릴 때는 코드가 필요 없어요. 강사용 메모: 수업 전에 Level2 코드를 팀에 알려 주세요.")

o = [sec("skill-what")] + head(EB[2], "스킬은 AI에게 건네는 작업 안내서예요", EC[2])
DOC = ["빠진 정보가 있으면 먼저 물어요", "종류가 다른 아이디어를 여럿 내고 셋만 골라요", "색 없이 검은색 SVG로 그려요", "그린 것을 눈으로 보고, 16px로 줄여 봐요", "시안 셋을 보여 주고 멈춰서 기다려요", "고른 뒤에 색을 입히고 파일을 뽑아요"]
o.append(panel(L, 214, 960, 600,
               f'<div style="position:absolute;left:0;top:0;width:960px;height:84px;background:#ECE8F8"></div>'
               + p(f"position:absolute;left:40px;top:18px;font-family:{MONO};font-size:34px;font-weight:700;line-height:1.4;color:{PUR}", "SKILL.md")
               + p(f"position:absolute;right:40px;top:24px;font-size:27px;line-height:1.4;color:{SUB}", "우리말로 줄여 옮겼어요")
               + "".join(p(f"position:absolute;left:40px;top:{112 + i * 78}px;width:880px;font-size:34px;font-weight:500;line-height:1.5;color:{INK};white-space:nowrap", f'<span style="color:{PUR};font-weight:900">{i + 1}</span>&#160;&#160;&#160;{e(x)}', f' id="d{i}"')
                         for i, x in enumerate(DOC)), "doc"))
o.append(lspot(1, L, 298, 960, 498, 214 + 104, 78, bg=CARD, bar=PUR))
o.append(lspot(2, L, 298, 960, 498, 214 + 104 + 4 * 78, 78, bg=CARD, bar=PUR))
o.append(lspot_off(3))
o.append(lab(1130, 224, "AI가 이미 아는 것", GRAY, 30))
o.append(lab(1130, 270, "SVG를 그리는 법", INK, 42))
o.append(lab(1130, 372, "안내서가 알려 주는 것", PUR, 30))
o.append(lab(1130, 418, "일하는 순서와 검사할 것", INK, 42))
o.append(hair(1130, 516, 694))
o.append(lab(1130, 546, "로고를 부탁하면 AI가 스스로 펴서 읽어요", INK, 32, 3))
t = Term([("g", "● Skill(logo-design:logo-design)"), ("o", "  ⎿  Loaded skill")], 1130, 612, 30, w=694, tid="load", bar=False, attrs=bi("rise", 3))
o.append(t.html())
wb, _ = whybox(["이 순서를 우리가 매번 채팅에 적지 않아도 돼요. 로고를 여러 번 만들어 본 사람이 적어 둔 순서를 그대로 빌려 써요."], 3)
o.append(wb)
W("skill-what", o, "스킬은 AI가 읽는 작업 안내서예요. 처음 온 아르바이트생에게 매장 안내서를 건네는 것과 비슷해요. 커피를 내릴 줄 아는 사람도 우리 매장에서 무엇을 먼저 하고 무엇을 검사하는지는 안내서를 봐야 알아요. AI도 SVG는 이미 그릴 줄 알아요. 스킬은 되묻기, 흑백으로 그리기, 작게 줄여 보기, 셋을 보여 주고 멈추기 같은 순서를 알려 줘요. 부탁할 때 스킬 이름을 적지 않아도 로고 이야기가 나오면 AI가 알아서 읽어요. 오른쪽 두 줄이 읽었다는 표시예요. 왼쪽 여섯 줄은 영어로 된 SKILL.md에서 뼈대만 골라 우리말로 줄였어요.")

o = [sec("skill-why")] + head(EB[2], "같은 부탁인데 스킬이 있으면 먼저 묻고 작게도 봐요", EC[2])
for x, t_, c_ in [(L, "스킬 없이", INK), (984, "스킬과 함께", PUR)]:
    o.append(lab(x, 204, t_, c_, 38))
o.append(panel(L, 264, 840, 440, f'<img src="{uri("without-skill.png")}" alt="스킬 없이 받은 시안 세 개" style="position:absolute;left:174px;top:7px;width:492px;height:426px;display:block">', "wo", color="#FFFFFF"))
o.append(panel(984, 264, 840, 440, f'<img src="{uri("with-skill.png")}" alt="스킬과 함께 받은 시안 세 개" style="position:absolute;left:18px;top:4px;width:804px;height:431px;display:block">', "wi", color="#F7F7F3"))
o.append(box(2, L + 174 + 402, 264 + 60, 78, 334, RED, 4, 12))
o.append(box(2, 984 + 30, 264 + 279, 780, 55, GR, 4, 12))
for i, (k_, a_, b_) in enumerate([("빠진 정보", "묻지 않고 바로 그렸어요", "그리기 전에 네 가지를 물었어요"), ("작은 크기", "A와 B는 이름까지 줄여서 안 보여요", "탭에 넣을 그림만 64, 32, 16px로 봐요")]):
    y = 728 + i * 58
    o.append(lab(L, y, a_, RED, 34, i + 1))
    o.append(lab(984, y, b_, GR, 34, i + 1))
wb, _ = whybox(["브리프와 부탁 문장은 똑같이 보냈어요. 시안 수도 셋으로 같아요. 달라진 건 묻기와 검사예요."], 3)
o.append(wb)
W("skill-why", o, "스킬을 설치하는 까닭은 우리가 빠뜨리기 쉬운 되묻기와 검사를 AI가 챙기게 하려는 거예요. 같은 프로젝트 폴더에서 같은 브리프와 같은 문장으로 한 번씩 부탁했어요. 빠진 정보가 있으면 물어보라고 적었는데도 스킬이 없을 때는 정보가 다 있다며 바로 그렸어요. 스킬이 있을 때는 표기, 콕의 뜻, 비교할 서비스, 더 피할 그림을 먼저 물었어요. 작은 크기도 달랐어요. 왼쪽은 A와 B에서 이름까지 통째로 줄여서 무엇인지 안 보여요. 오른쪽은 탭에 들어갈 그림만 줄여서 비교하기 쉬워요. 그림 솜씨는 크게 다르지 않아요. 스킬이 없어도 로고는 나와요. 한 번씩 실행한 결과라 다시 하면 달라질 수 있어요.")

o = [sec("skill-inside")] + head(EB[2], "설치하면 안내서와 도구, 참고 로고가 들어와요", EC[2])
IN_ = [("SKILL.md", "일하는 순서", "앞 장에서 본 안내서", PUR), ("references/", "참고서 14권", "브리프 질문, 로고 종류, 색과 글꼴", INK), ("scripts/", "파이썬 도구", "시안을 한 장에 모으기, SVG 검사, PNG로 뽑기", INK), ("templates/", "양식 두 개", "브랜드 규칙 문서와 발표 자료", INK), ("assets/", "회사 로고 1,400여 개", "비슷한 로고를 피하려고 AI가 찾아봐요", OR)]
for i, (f_, a_, b_, c_) in enumerate(IN_):
    y = 214 + i * 104
    o.append(hair(L, y, 1130))
    o.append(p(f"position:absolute;left:{L}px;top:{y + 28}px;font-family:{MONO};font-size:34px;font-weight:700;line-height:1.4;color:{c_};white-space:nowrap", f_))
    o.append(f'<div{bi("rise", 1)}{DELAY(i * 130)} style="position:absolute;left:{L + 310}px;top:{y}px;width:820px;height:102px">'
             + p(f"position:absolute;left:0;top:10px;font-size:34px;font-weight:700;line-height:1.3;color:{INK};white-space:nowrap", a_)
             + p(f"position:absolute;left:0;top:60px;font-size:27px;line-height:1.3;color:{SUB};white-space:nowrap", b_) + '</div>')
o.append(hair(L, 214 + 5 * 104, 1130))
o.append(underline(2, L, L + 142, 214 + 4 * 104 + 78, OR))
o.append(lab(L, 756, "회사 로고는 각 회사의 상표예요. 우리 로고에 옮겨 쓰지 않아요.", OR, 32, 2))
o.append(lab(1320, 224, "들어가는 곳", GRAY, 30, 3))
o.append(lab(1320, 270, "~/.claude/plugins", INK, 36, 3, mono=True))
o.append(lab(1320, 332, "내 컴퓨터에 40MB쯤 받아요", SUB, 30, 3, weight=500))
o.append(hair(1320, 408, 504, order=3))
o.append(lab(1320, 432, "들어가지 않는 곳", GRAY, 30, 3))
o.append(lab(1320, 478, "프로젝트 폴더", INK, 40, 3))
o.append(p(f"position:absolute;left:1320px;top:544px;width:504px;font-size:30px;font-weight:500;line-height:1.5;color:{SUB}", "git으로 나눠지지 않으니<br>쓸 팀원은 각자 설치해요", bi("fade", 3)))
wb, _ = whybox(["남이 만든 스킬은 AI가 그대로 따라 하는 지시문이에요. 누가 만들었고 무엇이 들었는지 보고 설치해요."], 3)
o.append(wb)
W("skill-inside", o, "설치하면 안내서 한 장만이 아니라 참고서, 파이썬 도구, 양식, 회사 로고 모음까지 다섯 가지가 들어와요. references에는 브리프 질문이나 로고 종류를 자세히 적은 문서 14개가 있고, AI가 필요할 때만 펴 봐요. scripts는 시안을 한 장에 모으거나 PNG로 뽑는 파이썬 파일이에요. 그래서 컴퓨터에 파이썬 3이 있어야 해요. assets에는 실제 회사 로고 1,400여 개가 있어요. 흔한 모양을 피하려고 AI가 찾아보는 자료라서 우리가 가져다 쓰지 않아요. 파일은 홈 폴더의 .claude/plugins에 들어가고 프로젝트에는 들어가지 않아요. 스킬을 만든 사람은 kaankiziltug이고 MIT 라이선스예요. 쓴 버전은 1.4.5예요. 크기는 받은 폴더를 재 본 값이에요.")

o = [sec("install")] + head(EB[2], "로고 스킬은 두 줄로 설치해요", EC[2])
t = Term([("$", APP, "claude plugin marketplace add kaankiziltug/logo-design-skill"), ("d", "…"), ("g", "√ Successfully added marketplace: logo-design-skill"),
          ("$", APP, "claude plugin install logo-design@logo-design-skill"), ("g", "√ Successfully installed plugin: logo-design@logo-design-skill")], L, 206, 32, w=1728, tid="inst")
o.append(t.html())
o.append(run(1, t.x + 10, t.top(0), t.w - 20, t.lp * 3))
o.append(run(2, t.x + 10, t.top(3), t.w - 20, t.lp * 2))
o.append(run_off(3))
o += tag(t, 2, "스킬이 있는 곳을 등록했어요", BL, 1, at=t.end(2) + 26)
o += tag(t, 4, "스킬을 내려받았어요", BL, 2, at=t.end(4) + 26)
y0 = t.y + t.h + 34
t3 = Term([("$", APP, "claude plugin details logo-design@logo-design-skill"), ("o", "  Skills (1)  logo-design"), ("o", "  Hooks (0)"), ("o", "  MCP servers (0)"), ("d", "Permissions"), ("o", "  Nothing pre-approved")], L, y0, 28, w=1210, tid="det", attrs=bi("rise", 3), bar=False)
o.append(t3.html())
o.append(p(f"position:absolute;left:1350px;top:{y0 + 20}px;width:474px;font-size:34px;font-weight:700;line-height:1.45;color:{INK}", "무엇이 들어왔는지<br>한 번 확인해요", bi("rise", 3)))
o.append(p(f"position:absolute;left:1350px;top:{y0 + 136}px;width:474px;font-size:29px;font-weight:500;line-height:1.5;color:{SUB}", "스킬 하나뿐이에요. 미리 허락된 것도 없어서 AI가 실행하기 전에 물어봐요.", bi("rise", 3)))
wb, _ = whybox(["플러그인은 스킬을 담아 나르는 상자예요. 그래서 명령에는 plugin이라고 적고, 안에서 로고 스킬이 나와요."], 3)
o.append(wb)
W("install", o, "명령 두 줄이면 설치가 끝나고, 한 사람이 한 번만 하면 돼요. 첫 줄은 스킬이 올라와 있는 GitHub 레포를 등록하고, 둘째 줄은 거기서 로고 스킬을 내려받아요. 셋째 명령은 안에 무엇이 들었는지 보여 줘요. 스킬 하나만 있고, 저절로 실행되는 훅이나 바깥 서비스에 연결하는 MCP 서버는 없어요. 확인했으면 프로젝트 폴더에서 claude를 켜요. 이미 켜 둔 Claude Code가 있으면 나갔다가 다시 켜요. 지우고 싶으면 claude plugin uninstall logo-design@logo-design-skill을 쳐요. 첫 명령과 셋째 명령의 출력은 줄여서 옮겼어요. 리눅스에서 Claude Code 2.1.355로 실행한 결과라 Windows와 Mac에서는 문구가 조금 다를 수 있어요.")

o = [sec("prompt")] + head(EB[2], "부탁에는 다섯 가지를 담아요", EC[2])
seg = [("brand/brief.md를 읽고", BL, "#DCE6FA", "브리프를 읽게 해요"), ("빠진 정보가 있으면 먼저 물어봐 줘", PUR, "#E6DFF8", "짐작을 막아요"), ("서로 다른 종류로", OR, "#F6E6CC", "비슷한 셋을 막아요"), ("시안 세 개를 흑백으로", GR, "#D9EFE1", "모양만 보고 골라요"), ("멈춰 줘", RED, "#F7DAD6", "고르는 건 우리예요")]


def sg(i):
    t_, c_, b_, _ = seg[i]
    return f'<span{MARK(i + 1)} style="background:{b_};color:{c_};border-radius:10px;padding:2px 10px">{t_}</span>'


o.append(panel(L, 216, 1728, 330,
               p(f"position:absolute;left:52px;top:34px;width:1624px;font-size:46px;font-weight:700;line-height:1.85;color:{INK}",
                 f"{sg(0)} 우리 서비스 로고를 brand 폴더에 만들어 줘.<br>{sg(1)}.<br>{sg(2)} {sg(3)} 보여 주고 {sg(4)}."), "ask"))
for i, (t_, c_, _, w_) in enumerate(seg):
    y = 584 + i * 64
    o.append(f'<div{bi("rise", i + 1)} style="position:absolute;left:{L}px;top:{y}px;width:1500px;height:60px">'
             + p(f"position:absolute;left:0;top:8px;width:700px;font-size:32px;font-weight:700;line-height:1.35;color:{c_};white-space:nowrap", t_)
             + p(f"position:absolute;left:740px;top:8px;font-size:32px;font-weight:500;line-height:1.35;color:{INK};white-space:nowrap", w_) + '</div>')
o.append(lab(L, 930, "프로젝트 폴더에서 Claude Code를 켜고 이 세 줄을 그대로 보내요.", GRAY, 28))
W("prompt", o, "부탁할 때는 무엇을 읽고, 어떻게 그리고, 어디서 멈출지까지 적어요. 브리프를 읽게 하면 짐작이 줄어요. brand 폴더에 만들어 달라고 적으면 코드 사이에 파일이 흩어지지 않아요. 먼저 물어보라고 적으면 빠진 정보를 AI가 찾아 줘요. 서로 다른 종류라고 적지 않으면 비슷한 그림 셋이 나오기 쉬워요. 흑백으로 받는 까닭은 색이 예쁘면 모양의 흠이 안 보이기 때문이에요. 멈춰 달라고 적으면 우리가 고르기 전에 색과 파일까지 다 만들어 버리지 않아요. 부탁 문장은 챕터 README 실습에 복사할 수 있게 적어 뒀어요.")

o = [sec("ask-back")] + head(EB[2], "AI가 되물으면 팀이 답해요", EC[2])
o.append(lab(L, 222, "AI가 물었어요", PUR, 30))
o.append(panel(L, 276, 1130, 410,
               p(f"position:absolute;left:40px;top:30px;font-size:38px;font-weight:700;line-height:1.35;color:{INK};white-space:nowrap", "날짜는 어떻게 정해지나요?")
               + p(f"position:absolute;left:40px;top:88px;font-size:28px;line-height:1.4;color:{GRAY};white-space:nowrap", "로고의 핵심 아이디어가 여기서 나옵니다.")
               + "".join(p(f"position:absolute;left:40px;top:{162 + i * 74}px;width:1050px;font-size:31px;line-height:1.4;color:{INK};white-space:nowrap", x, f' id="q{i}"')
                         for i, x in enumerate(["(가) 각자 되는 날을 콕콕 찍으면 가장 많이 겹치는 날을 알려 준다", "(나) 후보 날짜를 올리고 투표한다", "(다) 앱이 알아서 하루를 골라 준다"])), "qcard"))
o.append(pen_box(1, L + 24, 276 + 154, 1076, 62, BL, 5, 12))
o.append(p(f"position:absolute;left:1010px;top:640px;height:92px;padding:0 36px;border-radius:46px 46px 8px 46px;background:{INK};font-size:36px;font-weight:700;line-height:92px;color:#FFFFFF;white-space:nowrap;box-shadow:{SH_SAT}", "1번은 (가)야.", bi("rise", 1) + DELAY(250)))
o.append(lab(1300, 290, "함께 물은 것", GRAY, 28, 2))
o.append(lab(1300, 340, "영문 이름도 필요한가요?", INK, 34, 2))
o.append(lab(1300, 402, "헷갈리면 안 되는", INK, 34, 2, at=DELAY(120)))
o.append(lab(1300, 450, "서비스가 있나요?", INK, 34, 2, at=DELAY(120)))
o.append(caption("이 답에서 ‘콕 찍기’와 ‘겹치기’라는 그림 두 가지가 나왔어요.", 830, 2))
o.append(lab(L, 890, "잘 모르겠으면 ‘알아서 해 줘’라고 해도 돼요. 그러면 AI가 무엇을 가정했는지 적어 줘요.", SUB, 30, 2, weight=500))
W("ask-back", o, "AI의 질문은 브리프에서 빠진 요구사항이에요. 우리 브리프에는 날짜를 어떻게 정하는지가 없었어요. AI가 그 자리를 찾아서 보기 세 개로 물었어요. 여기서 고른 (가)가 로고 아이디어가 됐어요. 팀에서 답이 갈리면 로고 문제가 아니라 서비스를 서로 다르게 알고 있는 거예요. 그 자리에서 이야기해서 맞추고 브리프에도 한 줄 더해요. 질문은 실행할 때마다 달라요. 화면의 질문은 실제로 받은 답에서 옮겼고, 함께 물은 두 가지는 줄여 적었어요.")

o = [sec("concepts")] + head(EB[2], "종류가 다른 흑백 시안 세 개가 나와요", EC[2])
CW_, CHH = 1600 * .88, 984 * .88
o.append(f'<div id="sheet" style="position:absolute;left:{L}px;top:196px;width:1128px;height:584px;overflow:hidden;border-radius:18px;background:#F7F7F3;box-shadow:{SH_HERO}"><img src="{uri("concepts.png")}" alt="시안 세 개" style="position:absolute;left:-24px;top:-104px;width:1176px;height:723px;display:block"></div>')
CN = [("A", "콕 점", "ㅗ의 기둥을 콕 찍은 점으로"), ("B", "겹침", "가장 많이 겹친 곳이 까맣게"), ("C", "콕 ㅋ", "ㅋ의 가운데 획을 점으로")]
for i, (a_, n_, d_) in enumerate(CN):
    y = 216 + i * 190
    o.append(lab(1276, y, a_, PUR, 60, i + 1, weight=900, kind="rise"))
    o.append(lab(1346, y + 6, n_, INK, 40, i + 1, kind="rise"))
    o.append(p(f"position:absolute;left:1346px;top:{y + 68}px;width:470px;font-size:31px;line-height:1.4;color:{SUB}", d_, bi("rise", i + 1)))
sx0, sw0 = L - 24 + 60 * .735, 1176 * 475 / 1600
for i in range(3):
    o.append(spot(i + 1, round(L - 24 + (60 + 502.5 * i) * .735), 202, round(475 * .735), 572, pad=0, r=16, dim=.35))
o.append(spot_off(4))
o.append(box(4, L + 12, 572, 1100, 72, OR, 5, 12))
o.append(caption("시안마다 64, 32, 16px로 줄인 모습이 같이 나와요. 두 번째 테스트를 바로 할 수 있어요.", 850, 4))
W("concepts", o, "흑백 시안 세 개가 한 장으로 나와요. A는 이름 글자 속에 점을 찍은 글자형이에요. B는 원 세 개가 겹친 그림형이고, C는 ㅋ 하나만 쓴 이니셜형이에요. 셋 다 앞에서 답한 콕 찍기와 겹치기에서 나왔어요. 아래쪽에는 64, 32, 16px로 줄인 모습이 같이 있어요. AI는 C를 추천한다고 적었어요. 추천은 참고만 하고 다음 파트에서 우리가 골라요. 로고는 실행할 때마다 다르게 나와서, 같은 브리프를 써도 화면과 다른 그림이 나와요. 이 단계는 1분 남짓 걸렸어요.")

o = [sec("no-skill")] + head(EB[2], "Claude Code를 못 쓰면 AI 채팅으로 해요", EC[2])
o.append(f'<div id="chat" style="position:absolute;left:{L}px;top:214px;width:900px;height:584px;border-radius:32px 32px 8px 32px;background:{INK};box-shadow:{SH_HERO}">'
         + p("position:absolute;left:44px;top:36px;font-size:32px;font-weight:500;line-height:1.55;color:#BFC6D4;white-space:nowrap", "- 이름: 모임콕<br>- 하는 일: 친구들이 모일 날짜를 정해 주는 앱<br>- 쓰는 사람: 단톡방에서 약속을 잡는 20~30대<br>…")
         + p("position:absolute;left:44px;top:270px;width:812px;font-size:34px;font-weight:700;line-height:1.6;color:#FFFFFF", "위 브리프로 우리 서비스 로고를 만들어 줘.<br>빠진 정보가 있으면 먼저 물어봐 줘.<br>서로 다른 종류로 시안 세 개를<br>흑백으로 보여 주고 멈춰 줘.")
         + p("position:absolute;left:44px;top:492px;font-size:36px;font-weight:900;line-height:1.3;color:#F2C46D;white-space:nowrap", "SVG 코드로 줘.") + '</div>')
o.append(underline(2, L + 44, L + 280, 214 + 548, "#F2C46D"))
for i, (a_, b_, y) in enumerate([("브리프 여섯 줄을 붙여 넣어요", "채팅은 우리 폴더를 못 읽어요", 240), ("앞의 부탁 문장을 이어 적어요", "묻고, 셋을 그리고, 멈추게 해요", 440), ("SVG 코드로 달라고 해요", "logo.svg로 저장해서 브라우저로 열어요", 640)]):
    od = [None, 1, 2][i]
    o.append(lab(1080, y, str(i + 1), PUR, 56, od, weight=900))
    o.append(lab(1150, y + 2, a_, INK, 40, od))
    o.append(lab(1150, y + 66, b_, SUB, 31, od, weight=500))
o.append(caption("비교 그림과 작은 크기 확인은 스킬이 챙겨 주던 일이라, 여기서는 직접 부탁해요.", 850, 3))
W("no-skill", o, "스킬이 없어도 브리프가 있으면 오늘 순서를 그대로 따라올 수 있어요. 쓰던 AI 채팅에 브리프 여섯 줄을 붙여 넣고 부탁 문장을 이어서 보내요. 마지막에 SVG 코드로 달라고 적어요. SVG는 글자로 된 코드라서 채팅으로도 받을 수 있어요. 그림 파일을 만들어 주는 AI는 PNG로 주는 일이 많아서, 키우면 깨지고 고치기 어려워요. 받은 코드는 brand 폴더에 logo.svg로 저장해서 브라우저로 열어요. 16px로 줄인 모습과 셋을 나란히 놓은 그림은 따로 부탁해요. 다른 AI 채팅에서는 직접 실행해 보지 않았어요.")

# =====================================================================================================
# part 4
# =====================================================================================================
o = [sec("choose")] + head(EB[3], "네 가지 테스트로 하나를 골라요", EC[3])
cols = [("a-wordmark.svg", 210, 81, "A"), ("b-symbol.svg", 120, 120, "B"), ("c-symbol.svg", 120, 120, "C")]
CX0, CWW = 780, 348
for i, (f_, w_, h_, n_) in enumerate(cols):
    cx = CX0 + i * CWW + CWW / 2
    o.append(img(f_, cx - w_ / 2 + 24, 270 - h_ / 2, w_, h_, alt=f"시안 {n_}"))
    o.append(lab(cx - 150, 246, n_, OR, 40, weight=900))
TB = [("한 문장으로 설명돼요", "ooo"), ("16px에서도 보여요", "xwo"), ("흑백이어도 알아봐요", "ooo"), ("다른 서비스와 헷갈리지 않아요", "oxw")]
MK = {"o": ("통과", GR), "w": ("아슬아슬", OR), "x": ("탈락", RED)}
for i, (t_, v) in enumerate(TB):
    y = 356 + i * 100
    o.append(hair(L, y, 1728))
    o.append(lab(L, y + 26, t_, INK, 36))
    for j, c in enumerate(v):
        w_, cc = MK[c]
        cx = CX0 + j * CWW + CWW / 2 + 24
        o.append(p(f"position:absolute;left:{cx - 100:.0f}px;top:{y + 26}px;width:200px;font-size:36px;font-weight:700;line-height:1.35;text-align:center;color:{cc}", w_, bi("fade", 1) + DELAY(i * 160 + j * 60)))
o.append(hair(L, 356 + 400, 1728))
o.append(spot(2, CX0 + 2 * CWW + 6, 206, CWW - 6, 546, pad=4, r=18, dim=.3))
o.append(spot_off(3))
o.append(ring(3, CX0 + 2 * CWW + 24 + 98, 356 + 326, 150, 48, OR, 5))
o.append(caption("C를 골라요. 다만 ㅋ이 아니라 ㄱ이나 숫자 7로 읽혀요.", 810, 3))
o.append(lab(L, 876, "AI가 추천했어도 팀 밖 사람 세 명에게 “무슨 글자로 보여요?”라고 물어보고 정해요.", SUB, 32, 3, weight=500))
W("choose", o, "예쁜 순서로 고르지 않고 네 가지 테스트로 골라요. A는 뜻이 좋지만 탭 크기에서 뭉개져서 떨어져요. B는 가장 많이 겹치는 날이라는 뜻을 잘 담았지만, 원을 겹친 모양은 다른 서비스에서도 자주 봐서 기억에 남기 어려워요. C는 16px에서도 살아남아요. 대신 ㄱ 옆에 점이 있는 모양이나 숫자 7로 읽혀요. 이 약점은 AI도 스스로 적어 줬어요. 표의 통과와 탈락은 우리가 매긴 것이라, 다른 팀이 보면 다를 수 있어요. 팀에서 의견이 갈리면 표를 같이 채우고 이유를 말해 보게 해 주세요.", ("p4", "고르고 고치기"))

o = [sec("request")] + head(EB[3], "고칠 곳을 콕 집어 말하면 한 번에 고쳐져요", EC[3])
o.append(p(f"position:absolute;left:{L}px;top:216px;height:80px;padding:0 32px;border-radius:40px 40px 8px 40px;background:{GRAY};font-size:34px;font-weight:700;line-height:80px;color:#FFFFFF;white-space:nowrap", "더 예쁘게 고쳐 줘."))
for i, f_ in enumerate(["c1-dot.svg", "c2-bar.svg", "c3-tilt.svg"]):
    o.append(img(f_, L + i * 210, 540, 170, 170, 1, "새 후보", kind="rise", attrs=DELAY(i * 130)))
o.append(lab(L, 760, "후보가 셋 더 생겼어요", RED, 40, 1))
o.append(lab(L, 822, "다시 고르는 일부터 해야 해요", SUB, 32, 1, weight=500))
o.append(hair(800, 216, 2, LINE, h=660))
RX_ = 864
o.append(panel(RX_, 216, 960, 222,
               p(f"position:absolute;left:36px;top:22px;width:890px;font-size:32px;font-weight:500;line-height:1.68;color:{INK}",
                 f'<span{MARK(3)} style="background:#F7DAD6;border-radius:6px;padding:2px 4px">ㅋ이 아니라 ㄱ이나 숫자 7로 읽혀.</span> <span{MARK(3)} style="background:#DCE6FA;border-radius:6px;padding:2px 4px">가운데 점을 짧은 가로획으로 바꿔서</span> ㅋ으로 읽히게 해 줘. <span{MARK(3)} style="background:#D9EFE1;border-radius:6px;padding:2px 4px">획 굵기와 둥근 끝은 그대로 두고</span>, 고치기 전과 후를 나란히 보여 줘.'), "good", attrs=bi("rise", 2)))
for i, (t_, c_) in enumerate([("문제", RED), ("바꿀 곳", BL), ("그대로 둘 것", GR)]):
    o.append(pill(RX_ + [0, 104, 246][i], 462, t_, c_, 3, 24, at=DELAY(i * 120)))
o.append(img("c-symbol.svg", RX_ + 40, 560, 170, 170, 2, "고치기 전"))
o.append(path_svg(f"M{RX_ + 260},645 L{RX_ + 400},645", INK, 2, 5))
o.append(img("c-symbol-v2.svg", RX_ + 450, 560, 170, 170, 2, "고친 뒤", attrs=DELAY(300)))
o.append(lab(RX_, 760, "말한 곳만 바뀌었어요", GR, 40, 2))
o.append(lab(RX_, 822, "획 굵기와 둥근 끝은 그대로예요", SUB, 32, 2, weight=500))
W("request", o, "고쳐 달라는 말에는 문제, 바꿀 곳, 그대로 둘 것을 담아요. 왼쪽은 더 예쁘게 고쳐 달라고만 했을 때예요. AI는 무엇이 문제인지 몰라서 모서리까지 바꾼 후보 셋을 새로 그려 왔어요. 우리는 다시 고르는 일부터 해야 해요. 오른쪽은 어디가 문제이고 무엇을 바꿀지 적었을 때예요. 말한 곳만 바뀐 그림 하나가 왔어요. 그대로 둘 것을 적지 않으면 마음에 들던 부분까지 바뀌기도 해요. 버그를 알릴 때 증상과 위치를 적는 것과 같아요. 둘 다 같은 시안에서 실제로 부탁한 결과예요. 오른쪽 부탁 문장은 조금 줄였어요.")

o = [sec("tradeoff")] + head(EB[3], "고친 뒤에는 잃은 것도 확인해요", EC[3])
o.append(img("c-symbol.svg", L + 40, 240, 240, 240, alt="점이 있는 ㅋ"))
o.append(img("c-symbol-v2.svg", 540, 240, 240, 240, 1, "가로획 ㅋ"))
o.append(path_svg("M400,360 L500,360", "#A9AEBB", 1, 5))
o.append(lab(L + 40, 514, "콕 찍은 느낌", GR, 34))
o.append(lab(L + 40, 562, "ㄱ이나 7로 읽힘", RED, 34))
o.append(lab(540, 514, "ㅋ으로 읽힘", GR, 34, 1))
o.append(lab(540, 562, "콕 찍은 느낌이 사라짐", RED, 34, 1))
o.append(hair(960, 226, 2, LINE, h=390))
o.append(img("c-lockup-v2.svg", 1030, 262, 740, 220, 2, "고친 그림과 이름"))
o.append(lab(1030, 514, "이름은 AI가 선으로 그렸어요", INK, 34, 2))
o.append(lab(1030, 562, "획 사이가 고르지 않아서 어설퍼요", RED, 34, 2))
o.append(p(f"position:absolute;left:{L}px;top:690px;width:1728px;font-size:38px;font-weight:500;line-height:1.6;color:{INK}", "<b>한 군데가 문제면</b>&#160;&#160;그곳을 짚어서 두세 번까지 고쳐요.<br><b>전체가 마음에 안 들면</b>&#160;&#160;고치기를 멈추고 방향부터 다시 적어요.", bi("rise", 3)))
o.append(caption("모임콕은 다시 받기로 했어요. ‘콕 찍은 점’이라는 생각은 가져가요.", 890, 3))
W("tradeoff", o, "하나를 고치면 다른 하나를 잃을 때가 있으니 고친 뒤에 전체를 다시 봐요. 점을 가로획으로 바꾸니 ㅋ으로 잘 읽혀요. 대신 콕 찍은 느낌이 사라졌어요. 이건 AI도 답에 적어 줬어요. 이름과 같이 놓고 보니 다른 문제도 보였어요. AI가 한글을 선으로 하나하나 그려서 글자가 어설펐어요. 이런 건 한 군데를 고쳐서 나아지지 않아요. 우리도 이 로고를 버리고 다시 받았어요. 버린 시간이 아까워 보여도 1분 남짓이에요. 남길 것은 그림이 아니라 생각이에요. 콕 찍은 점은 다음 시안에서 다시 나와요.")

o = [sec("redo")] + head(EB[3], "방향과 글꼴을 적어 다시 부탁해요", EC[3])
seg2 = [("흑백에 가깝게, 차분하고 세련되게", OR, "#F6E6CC"), ("굵은 도형 하나에 포인트 색 하나", OR, "#F6E6CC"), ("손으로 그리지 말고", PUR, "#E6DFF8"), ("글꼴을 도형(path)으로 바꿔 줘", PUR, "#E6DFF8")]


def s2(i, od):
    t_, c_, b_ = seg2[i]
    return f'<span{MARK(od)} style="background:{b_};color:{c_};border-radius:8px;padding:2px 6px">{t_}</span>'


o.append(panel(L, 210, 900, 466,
               p(f"position:absolute;left:40px;top:26px;width:826px;font-size:33px;font-weight:700;line-height:1.78;color:{INK}",
                 f"brand/brief.md를 읽고 로고 시안을 brand 폴더에 새로 만들어 줘.<br>방향은 {s2(0, 1)}.<br>{s2(1, 1)}만 써 줘.<br>이름은 {s2(2, 2)}<br>node_modules/pretendard에 있는<br>{s2(3, 2)}."), "again"))
o.append(lab(1070, 214, "처음 받은 이름", GRAY, 30))
o.append(img("c-lockup-v2.svg", 1070, 262, 420, 125, alt="선으로 그린 이름"))
o.append(hair(1070, 416, 754))
o.append(lab(1070, 440, "다시 받은 시안 두 개", GR, 30, 3))
o.append(img("r1-lockup.svg", 1070, 496, 560, 188, 3, "다시 받은 시안 하나", kind="rise"))
o.append(img("r2-lockup.svg", 1070, 712, 560, 187, 3, "다시 받은 시안 둘", kind="rise", attrs=DELAY(200)))
o.append(lab(L, 712, "먼저 npm install pretendard로 글꼴을 받아 둬요", INK, 32, 2, weight=500))
wb, _ = whybox(["한글은 획이 많아서 선으로 그리면 간격이 어긋나기 쉬워요.", "글꼴을 도형으로 바꾸면 글꼴이 없는 컴퓨터에서도 똑같이 보여요."], 3)
o.append(wb)
W("redo", o, "다시 부탁할 때는 방향 한 줄과 글꼴 한 줄을 더 적어요. 방향에는 색을 얼마나 쓸지, 도형을 몇 개 쓸지처럼 그림으로 옮길 수 있는 말을 적어요. 글꼴은 이미 잘 만들어진 것을 쓰게 해요. 도형으로 바꾼다는 말은 글자를 그림으로 만든다는 뜻이에요. 프리텐다드는 5파트에서 화면 글꼴로도 쓰니 여기서 먼저 설치해요. 오른쪽 위는 처음 받은 이름이고 아래 두 개는 이 문장으로 받은 시안이에요. 글자부터 단단해졌어요. 이 부탁에는 57초가 걸렸어요. 끝에 시안 두 개를 앱 아이콘과 가로 로고까지 만들고 멈춰 달라는 말이 더 있는데 화면에서는 줄였어요. 전체 문장은 README에 있어요.")

DIRS = [("글자 로고", "이름이 주인공"), ("캐릭터", "표정이 있는 얼굴"), ("도형", "겹치는 색"), ("손끝", "누르는 동작"), ("흑백과 점 하나", "차분하고 또렷하게"), ("통통한 글씨", "밝고 장난스럽게")]
VR = {1: 2.696, 2: 2.551, 3: 3.106, 4: 2.985, 5: 2.809, 6: 2.738, 7: 2.952, 8: 2.764, 9: 3.025, 10: 3.132, 11: 3.601, 12: 2.419}
o = [sec("twelve")] + head(EB[3], "방향을 바꿔 가며 받으면 고를 것이 생겨요", EC[3])
CW2 = 288
EDGE = "outline:2px solid #DCD8CE;outline-offset:-2px;"   # 9 has a pale ground
for i, (t_, d_) in enumerate(DIRS):
    x = L + i * CW2
    o.append(lab(x + 4, 196, t_, OR, 32, i // 2 + 1 if i else 1))
    o.append(lab(x + 4, 240, d_, SUB, 25, i // 2 + 1 if i else 1, weight=500))
    for j in range(2):
        n = i * 2 + j + 1
        y = 296 + j * 304
        od = i // 2 + 1
        o.append(img(f"v{n}-icon.svg", x + 4, y, 180, 180, od, f"시안 {n}번", attrs=DELAY(i % 2 * 160 + j * 80), iid=f"tw{n}", style="border-radius:40px;" + EDGE * (n == 9)))
        o.append(lab(x + 200, y + 4, str(n), INK, 40, od, weight=900, kind="fade"))
        hh = min(68, 236 / VR[n])
        o.append(img(f"v{n}-lockup.svg", x + 4, y + 192 + (68 - hh) / 2, hh * VR[n], hh, od, f"시안 {n}번 로고", kind="fade"))
o.append(box(4, L + 4 * CW2 - 14, 296 + 304 - 14, 282, 290, GR, 6, 28))
o.append(caption("크기와 자리를 똑같이 맞춰서 한 장에 놓아야 로고끼리 비교돼요.", 920, 4))
W("twelve", o, "방향을 여섯 가지로 바꿔 두 개씩 받았더니 서로 다른 로고 열두 개가 나왔어요. 브리프는 모두 같아요. 바뀐 것은 방향을 적은 한 줄과 고르게 해 준 글꼴이에요. 같은 서비스도 방향에 따라 장난스럽게도, 차분하게도 보여요. 비교할 때는 아이콘 크기를 맞추고 한 장에 모아 번호를 붙여요. 번호가 있으면 팀에서 4번 모양에 9번 색처럼 말하기 쉬워요. 우리는 10번을 골랐어요. 다음 장에서 까닭을 봐요. 방향마다 새 대화로 부탁했고, 한 번에 2분에서 4분쯤 걸렸어요. 여기서는 무료 글꼴 여러 개를 폴더에 넣어 주고 AI가 고르게 했어요. 수업에서는 팀마다 방향 두 개면 충분해요.")

o = [sec("pick")] + head(EB[3], "10번과 나머지를 같은 조건으로 줄 세워요", EC[3])
PK = [(10, "둘 다 남아요", GR, "이름이 없으면 ㄱ처럼 보여요"), (4, "둘 다 남아요", GR, "10번보다 장난스러워요"), (1, "작으면 글자가 빽빽해요", OR, "콕으로 읽기 어려워요"), (5, "흑백에서 색이 비슷해요", OR, "겹친 색이 이 로고의 재미예요"), (11, "작으면 표정이 사라져요", RED, "친근함이 얼굴에서 나와요")]
XW = 316
for t_, y in [("원래", 262), ("16px", 460), ("흑백", 658)]:
    o.append(lab(L, y + 46, t_, GRAY, 30))
o.append(f'<div style="position:absolute;left:{L + 130}px;top:196px;width:{XW - 12}px;height:730px;background:#FFFFFF;border-radius:20px;box-shadow:{SH_HERO}"></div>')
for i, (n, v_, c_, d_) in enumerate(PK):
    x = L + 150 + i * XW
    o.append(lab(x, 208, f"{n}번", GR if n == 10 else INK, 34, weight=900))
    o.append(img(f"v{n}-icon.svg", x, 264, 176, 176, alt=f"시안 {n}번", style="border-radius:39px"))
    o.append(f'<img{bi("pop", 1)}{DELAY(i * 100)} src="{uri(f"px16-v{n}-icon.png")}" alt="16px로 줄인 {n}번" style="position:absolute;left:{x}px;top:460px;width:176px;height:176px;image-rendering:pixelated;display:block">')
    o.append(img(f"v{n}-icon.svg", x, 656, 176, 176, 2, f"흑백으로 바꾼 {n}번", attrs=DELAY(i * 100), style="border-radius:39px;filter:grayscale(1)"))
    o.append(p(f"position:absolute;left:{x}px;top:846px;width:{XW - 20}px;font-size:28px;font-weight:700;line-height:1.35;color:{c_};white-space:nowrap", v_, bi("rise", 3) + DELAY(i * 100)))
    o.append(p(f"position:absolute;left:{x}px;top:886px;width:{XW - 40}px;font-size:21px;line-height:1.35;color:{SUB};white-space:nowrap", d_, bi("rise", 3) + DELAY(i * 100)))
o.append(caption("둘이 남으면 팀이 정해요. 모임콕은 더 또렷한 10번을 골랐어요.", 952, 4, w=1500))
W("pick", o, "번호를 정하기 전에 후보를 같은 크기, 같은 조건으로 줄 세워요. 10번을 맨 앞에 두고, 느낌이 서로 다른 네 개를 비교 상대로 놓았어요. 가운데 줄은 16칸으로 줄인 뒤 11배 키운 모습이에요. 1번은 획이 많아서 콕으로 읽기 어렵고, 11번은 눈과 입이 흩어져요. 아래 줄은 색을 뺀 모습이에요. 5번은 겹친 색끼리 비슷해져서 재미가 줄어요. 10번과 4번은 두 조건에서 모두 모양이 남아요. 여기까지가 테스트로 거르는 일이고, 남은 둘 가운데 고르는 일은 팀이 해요. 우리는 브리프의 또렷한이라는 말에 맞고 포인트 색이 하나뿐인 10번을 골랐어요. 다정한을 더 중요하게 보는 팀이라면 4번을 골라도 돼요. 10번에는 약점도 있어요. 이름 없이 보면 ㅋ보다 ㄱ이나 추상 도형으로 읽힐 수 있다고 AI가 적었어요. 그래서 처음에는 그림 옆에 이름을 꼭 붙여요.")

TRY_JS = """
const $ = id => sec.querySelector('#' + id);
const show = n => {
  const b = $('ty-b' + n);
  $('ty-img').src = b.dataset.shot;
  $('ty-name').textContent = n + '번';
  for (let i = 1; i <= 12; i++) $('ty-b' + i).style.outline = i === n ? '6px solid #2459C9' : 'none';
};
for (let i = 1; i <= 12; i++) $('ty-b' + i).addEventListener('click', ev => { ev.stopPropagation(); ev.currentTarget.blur(); show(i); });
return { enter() { show(7); } };
"""
o = [sec("tryon")] + head(EB[3], "로고만 보지 말고 화면에 넣어서 비교해요", EC[3])
for x, t_, i_, n in [(L, "10번", "", 10), (984, "7번", ' id="ty-img"', 7)]:
    o.append(p(f"position:absolute;left:{x}px;top:200px;width:400px;font-size:36px;font-weight:900;line-height:1.35;color:{GR if n == 10 else BL}", t_, ' id="ty-name"' if n == 7 else ""))
    o.append(panel(x, 258, 840, 473, f'<img{i_} src="{uri(f"s{n}.png")}" alt="{n}번 로고를 넣은 화면" style="position:absolute;left:0;top:0;width:840px;height:473px;display:block">', f"ty-p{n}", color="#FFFFFF"))
o.append(p(f"position:absolute;left:{L}px;top:764px;width:1100px;font-size:32px;font-weight:700;line-height:1.35;color:{BL}", "아이콘을 누르면 오른쪽 화면이 그 로고로 바뀌어요"))
for i in range(12):
    n = i + 1
    ol = "outline:6px solid #2459C9;" if n == 7 else ""
    o.append(f'<button id="ty-b{n}" data-shot="{uri(f"s{n}.png")}" aria-label="{n}번 보기" style="position:absolute;left:{L + i * 146}px;top:830px;width:112px;height:112px;padding:0;border:0;border-radius:25px;overflow:hidden;cursor:pointer;background:none;outline-offset:4px;{ol}"><img src="{uri(f"v{n}-icon.svg")}" alt="" style="width:112px;height:112px;display:block;border-radius:25px;{EDGE * (n == 9)}"></button>')
    o.append(p(f"position:absolute;left:{L + i * 146}px;top:954px;width:112px;font-size:26px;font-weight:700;line-height:1.3;text-align:center;color:{GR if n == 10 else SUB}", str(n)))
o.append(f'<script type="text/slide-js">{TRY_JS}</script>')
W("tryon", o, "로고는 혼자 있을 때와 화면에 들어갔을 때 느낌이 달라서, 마지막에는 우리 화면에 넣어 봐요. 아래 아이콘을 누르면 오른쪽 화면이 바뀌어요. 왼쪽은 10번으로 고정돼 있어요. 바꾼 것은 로고 파일, 대표색, 글자 색뿐이고 나머지 코드는 같아요. 버튼 색을 정하기 쉬운 로고와 어려운 로고를 찾아보게 해 주세요. 색이 여러 개인 5번과 6번은 어떤 색을 버튼에 쓸지부터 정해야 해요. 3번은 버튼 글자가 덜 또렷해요. 열두 화면 모두 Next.js 예제에 로고를 넣고 실제로 찍었어요. PDF에서는 누를 수 없고 7번 화면만 보여요. 우리 팀도 후보가 둘 남으면 이렇게 넣어 보고 정해요.")

# =====================================================================================================
# part 5
# =====================================================================================================
o = [sec("kit")] + head(EB[4], "모양이 정해지면 파일로 뽑아 달라고 해요", EC[4])
o.append(p(f"position:absolute;left:{L}px;top:216px;width:700px;padding:26px 34px;border-radius:32px 32px 8px 32px;background:{INK};font-size:31px;font-weight:500;line-height:1.6;color:#FFFFFF",
           "두 번째 시안으로 확정할게. 대표색 하나와 보조색 하나를 고르고 이유를 말해 줘. 화면 글꼴은 Pretendard로 할게. brand/kit 폴더에 로고 SVG, 파비콘, icon.png(512x512), <span style=\"white-space:nowrap\">opengraph-image.png(1200x630)</span>를 만들어 줘. 색, 글꼴, 여백, 하지 말 것은 brand/kit/brand.md로 정리해 줘."))
KF = [("logo-on-white.svg", "밝은 바탕에 놓을 로고"), ("logo-on-dark.svg", "어두운 바탕에 놓을 로고"), ("icon.png", "브라우저 탭과 앱 아이콘"), ("opengraph-image.png", "링크를 보내면 뜨는 공유 카드"), ("brand.md", "한 쪽짜리 브랜드 규칙")]
o.append(lab(880, 216, "brand/kit/", GR, 36, mono=True))
for i, (f_, d_) in enumerate(KF):
    y = 280 + i * 116
    o.append(hair(880, y, 944))
    o.append(f'<div{bi("rise", 1)}{DELAY(i * 130)} style="position:absolute;left:880px;top:{y}px;width:944px;height:114px">'
             + p(f"position:absolute;left:0;top:32px;font-family:{MONO};font-size:31px;font-weight:700;line-height:1.5;color:{INK};white-space:nowrap", f_)
             + p(f"position:absolute;left:460px;top:33px;font-size:31px;line-height:1.5;color:{SUB};white-space:nowrap", d_) + '</div>')
o.append(hair(880, 280 + 5 * 116, 944))
o.append(img("logo-light.svg", L + 6, 706, 358, 130, 1))
o.append(f'<div{bi("fade", 1)} style="position:absolute;left:{L + 390}px;top:706px;width:310px;height:130px;background:{NIGHT};border-radius:16px"></div>')
o.append(img("logo-dark.svg", L + 402, 720, 281, 102, 1))
o.append(caption("함께 온 설명도 읽어요. 주홍 버튼에는 먹색 글자가 더 잘 읽힌다고 알려 줬어요.", 910, 2))
W("kit", o, "모양을 정한 뒤에야 색과 파일을 부탁해요. 순서를 바꾸면 모양을 고칠 때마다 파일을 전부 다시 만들어요. 로고는 밝은 바탕용과 어두운 바탕용 두 벌이 필요해요. 먹색 글자가 어두운 바탕에서는 안 보이기 때문이에요. 두 번째 시안이라고 적은 까닭은 10번이 그 대화에서 두 번째로 나온 시안이라서예요. icon.png와 opengraph-image.png는 Next.js가 정해 둔 이름이라 그대로 적었어요. brand.md는 다음 장에서 쓸 색과 글꼴, 하지 말 것을 적은 문서예요. 받은 로고는 크게 열어서 끝이 잘린 곳이 없는지도 봐요. 그림만 있는 로고 두 개와 파비콘 두 개도 같이 나왔는데 화면에는 줄였어요. 파일 이름은 실행할 때마다 조금 달라요. 부탁 문장도 조금 줄여 옮겼고, 전체는 README에 있어요.", ("p5", "서비스에 넣기"))

o = [sec("place")] + head(EB[4], "Next.js에서는 정해진 이름으로 놓으면 끝나요", EC[4])
TRX = [("app/", INK, 0, None), ("favicon.ico", RED, 1, "지워요"), ("icon.png", GR, 1, "탭 아이콘"), ("opengraph-image.png", GR, 1, "공유 카드"), ("layout.tsx", GRAY, 1, None), ("public/", INK, 0, None), ("logo.svg", GR, 1, "화면 머리에 넣을 로고")]
inner = ""
for i, (t_, c_, d_, m_) in enumerate(TRX):
    y = 34 + i * 66
    st_ = "text-decoration:line-through;" if m_ == "지워요" else ""
    od = 1 if m_ == "지워요" else (2 if c_ == GR else None)
    inner += p(f"position:absolute;left:{40 + d_ * 48}px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:700;line-height:1.5;{st_}color:{c_};white-space:nowrap", t_, bi("rise", od) if c_ == GR else "")
    if m_:
        inner += p(f"position:absolute;left:510px;top:{y + 2}px;font-size:29px;line-height:1.55;color:{SUB};white-space:nowrap", m_, bi("fade", od))
o.append(panel(L, 216, 840, 520, inner, "ptree"))
o.append(panel(1010, 216, 560, 60 + 60, tabbar(560, "모임콕", "icon.png", 60) + p(f"position:absolute;left:28px;top:72px;font-size:24px;color:{GRAY}", "localhost:3000"), "tab", attrs=bi("pop", 3)))
o.append(panel(1010, 380, 640, 336 + 110, f'<img src="{uri("og.png")}" alt="공유 카드 그림" style="position:absolute;left:0;top:0;width:640px;height:336px;display:block">'
               + p(f"position:absolute;left:28px;top:352px;font-size:30px;font-weight:700;color:{INK}", "모임콕") + p(f"position:absolute;left:28px;top:394px;font-size:25px;color:{SUB}", "친구들이 모일 날짜를 정해 주는 앱"), "ogc", attrs=bi("pop", 3) + DELAY(200)))
o.append(lead(764, 34 + 216 + 66 * 2 + 24, 1032, 250, GR, 3))
o.append(lead(764, 34 + 216 + 66 * 3 + 24, 1004, 480, GR, 3))
o.append(p(f"position:absolute;left:{L}px;top:776px;width:840px;font-size:30px;line-height:1.55;color:{SUB}", f"Vite로 만든 React라면 {code('public/', INK, 28)}에 넣고<br>{code('index.html', INK, 28)}의 {code('link rel=\"icon\"', INK, 28)} 주소를 바꿔요.", bi("fade", 3)))
o.append(caption("Next.js 8강에서 만든 공유 카드 자리에 우리 그림이 들어가요.", 920, 3))
W("place", o, "Next.js는 app 폴더에서 icon과 opengraph-image라는 이름을 찾아서 head에 자동으로 넣어 줘요. Next.js 8강에서 해 본 일이에요. 처음부터 있던 favicon.ico는 지워요. 남겨 두면 탭에 예전 그림이 뜰 수 있어요. 화면 머리에 넣을 로고는 public 폴더에 두고 /logo.svg로 불러요. 오른쪽 탭과 카드 틀은 그려 넣었고, 그 안의 아이콘과 그림은 실제 파일이에요. 진짜 메신저에서 카드를 보려면 배포한 주소가 있어야 하고, metadataBase에 그 주소를 적어요. 예제는 Next.js 16.5.1로 만들었어요.")

o = [sec("css")] + head(EB[4], "색과 글꼴은 globals.css에서 한 번만 바꿔요", EC[4])
A_ = Term([("d", "/* app/globals.css */"), ("o", ":root {"), ("o", "  --foreground: #171717;", f"  --foreground: {tok('fg1', '#171717')};"), ("o", "}"), ("o", "@theme inline {"), ("o", "  --color-foreground: var(--foreground);"), ("o", "}"), ("o", "body {"), ("o", "  font-family: Arial, sans-serif;", f"  font-family: {tok('ff1', 'Arial')}, sans-serif;"), ("o", "}")], L, 210, 30, w=1010, tid="css-a", attrs=MORPH_FROM())
B_ = Term([("d", "/* app/globals.css */"), ("o", ":root {"), ("o", "  --foreground: #141414;", f"  --foreground: {tok('fg2', '#141414', 'color:#C9D3FF')};"), ("o", "  --main: #FF4B26;", f"  {tok('mn', '--main: #FF4B26', 'color:#FFB4A6')};"), ("o", "}"), ("o", "@theme inline {"), ("o", "  --color-foreground: var(--foreground);"),
           ("o", "  --color-main: var(--main);", f"  {tok('cm', '--color-main: var(--main)', 'color:#FFB4A6')};"), ("o", "}"), ("o", "body {"), ("o", '  font-family: "Pretendard Variable", sans-serif;', f"  font-family: {tok('ff2', '&quot;Pretendard Variable&quot;', 'color:#7FD18B')}, sans-serif;"), ("o", "}")], L, 210, 30, w=1010, tid="css-b", attrs=MORPH(1, "css-a"))
A_.h = B_.h   # same box, so only the changed pieces move
o.append(A_.html())
o.append(B_.html())
RX_ = 1160
o.append(lab(RX_, 214, "화면에서는", GRAY, 28, 2))
o.append(lab(RX_, 258, "bg-main", MAIN, 40, 2, mono=True))
o.append(p(f"position:absolute;left:{RX_}px;top:326px;width:320px;height:84px;border-radius:16px;background:{MAIN};font-size:32px;font-weight:700;line-height:84px;text-align:center;color:{NIGHT};font-family:Pretendard,{SANS}", "되는 날 찍기", bi("pop", 2)))
o.append(lab(RX_, 468, "글꼴은 한 번 설치하고", GRAY, 28, 3))
t2 = Term([("$", "", "npm install pretendard", "npm install pretendard")], RX_, 512, 28, w=664, tid="npm", bar=False, attrs=bi("rise", 3))
t2.rows = [("$", "$ npm install pretendard", '<span style="color:#8FB3FF">$</span> npm install pretendard', TCOL["y"])]
o.append(t2.html())
o.append(lab(RX_, 624, "layout.tsx 맨 위에서 불러와요", GRAY, 28, 3))
o.append(p(f"position:absolute;left:{RX_}px;top:668px;width:664px;font-family:{MONO};font-size:25px;font-weight:700;line-height:1.55;color:{INK};background:#ECEAE3;border-radius:14px;padding:18px 24px", 'import "pretendard/dist/web/<br>variable/pretendardvariable-<br>dynamic-subset.css";', bi("rise", 3)))
wb, _ = whybox(["bg-blue-600을 화면마다 적으면 색을 바꿀 때 전부 찾아야 해요. bg-main으로 적으면 한 줄만 고쳐요."], 3)
o.append(wb)
W("css", o, "brand.md의 색과 글꼴을 globals.css에 한 번만 옮겨 적어요. :root에 --main을 만들고 @theme inline에 이어 주면 Tailwind에서 bg-main, text-main을 쓸 수 있어요. 그다음 화면의 bg-blue-600 같은 이름을 bg-main으로 바꿔요. 주홍 바탕에서는 먹색 글자가 잘 읽혀서 버튼의 text-white는 지웠어요. create-next-app이 넣어 둔 어두운 화면용 색 규칙은 예제에서 지웠어요. 남겨 두면 어두운 설정을 쓰는 컴퓨터에서 바탕이 까맣게 바뀌어요. Tailwind를 쓰지 않는 팀은 var(--main)으로 바로 불러요. import 문장은 길어서 화면에서 세 줄로 나눴지만 실제로는 한 줄이에요. 한 줄로 된 문장은 README에 있어요. 쓴 버전은 pretendard 1.3.9, Tailwind CSS 4.3.3이에요.")

o = [sec("result")] + head(EB[4], "같은 화면인데 이제 우리 서비스로 보여요", EC[4])
RW, RH = 1180, 60 + round(1180 * 1080 / 1920)


def shot(name, icon):
    return tabbar(RW, "모임콕", icon) + f'<img src="{uri(name)}" alt="" style="position:absolute;left:0;top:60px;width:{RW}px;height:{RH - 60}px;display:block">'


o.append(f'<div style="position:absolute;left:{L}px;top:206px;width:{RW}px;height:{RH}px;border-radius:16px;box-shadow:{SH_HERO}"></div>')
o.append(compare("cmp", L, 206, RW, RH, shot("before.png", "next-favicon.png"), shot("after.png", "icon.png"), 27.8))
CXX = 1340
o.append(lab(CXX, 220, "바뀐 것", GR, 34))
for i, t_ in enumerate(["탭 아이콘", "머리의 로고", "버튼과 고른 날짜의 색", "글자 색과 글꼴"]):
    o.append(hair(CXX, 290 + i * 92, 484))
    o.append(lab(CXX, 290 + i * 92 + 22, t_, INK, 34))
o.append(hair(CXX, 290 + 4 * 92, 484))
o.append(lab(CXX, 700, "바꾸지 않은 것", GRAY, 34))
o.append(lab(CXX, 756, "기능과 배치", SUB, 34, weight=500))
o.append(lab(L, 966, "파란 손잡이를 양옆으로 끌어 보세요. 왼쪽이 전, 오른쪽이 후예요.", GRAY, 28))
W("result", o, "기능은 그대로 두고 로고, 색, 글꼴만 넣었는데 화면의 인상이 달라졌어요. 파란 손잡이를 끌면 전과 후를 겹쳐 볼 수 있어요. 왼쪽은 create-next-app 기본 아이콘에 흔히 쓰는 파란 버튼이라 어떤 서비스인지 떠오르지 않아요. 오른쪽은 탭, 머리, 버튼이 모두 같은 색으로 이어져요. 발표에서도 이 두 화면을 나란히 보여 주면 무엇을 했는지 바로 전해져요. 두 화면 모두 Next.js 16.5.1로 만든 같은 페이지를 실제로 찍었고, 탭 모양은 그려 넣었어요.")

# =====================================================================================================
# part 6
# =====================================================================================================
o = [sec("rights")] + head(EB[5], "세상에 내놓기 전에 두 가지를 확인해요", EC[5])
CL = [("상표", BL, "비슷한 이름과 로고가 이미 있나요?", ["특허정보검색서비스 키프리스에서 이름을 찾아봐요", "소리가 비슷한 이름도 같이 찾아봐요", "등록뿐 아니라 심사 중인 것(출원)도 봐요"], "kipris.or.kr"),
      ("저작권", PUR, "우리가 만든 부분이 남아 있나요?", ["AI가 그린 그대로는 저작권 등록이 어려워요", "사람이 창작해 더한 부분은 인정될 수 있어요", "브리프, 고른 이유, 고친 기록을 남겨 둬요"], "copyright.or.kr")]
for i, (t_, c_, q_, ls, site) in enumerate(CL):
    x = L + i * 900
    o.append(lab(x, 216, t_, c_, 60, i + 1, weight=900))
    o.append(lab(x, 316, q_, INK, 40, i + 1))
    o.append(hair(x, 396, 828, c_, i + 1, h=4))
    for j, s_ in enumerate(ls):
        o.append(p(f"position:absolute;left:{x}px;top:{428 + j * 82}px;width:828px;font-size:34px;line-height:1.4;color:{INK}", s_, bi("rise", i + 1) + DELAY(j * 110)))
    o.append(lab(x, 696, site, c_, 34, i + 1, mono=True))
o.append(hair(959, 216, 2, LINE, h=540))
o.append(p(f"position:absolute;left:{L}px;top:800px;width:1728px;font-size:34px;font-weight:700;line-height:1.5;color:{RED}", "“OO 회사 로고처럼 만들어 줘”라고 부탁하지 않아요.", bi("rise", 3)))
o.append(p(f"position:absolute;left:{L}px;top:864px;width:1728px;font-size:31px;line-height:1.5;color:{SUB}", "수업 발표까지는 이만큼이면 돼요. 돈을 받고 팔 서비스라면 변리사에게 물어보고 상표를 출원해요.", bi("rise", 3)))
W("rights", o, "로고를 만들었다고 바로 우리 것이 되는 건 아니라서, 공개하기 전에 상표와 저작권을 확인해요. 상표는 남이 먼저 등록하거나 출원한 이름과 로고를 쓰지 않으려고 봐요. 키프리스는 무료로 검색할 수 있어요. 저작권은 문화체육관광부와 한국저작권위원회가 2025년에 낸 생성형 인공지능 활용 저작물의 저작권 등록 안내서를 바탕으로 했어요. 사람이 고치거나 골라 배열한 데 창작성이 있으면 그 부분은 등록될 수 있고, 크기나 색만 조금 바꾼 정도는 인정되기 어렵다고 해요. 이 장은 법률 자문이 아니에요. 강사용 메모: 안내서 원문과 키프리스 화면은 검색 결과 요약으로만 확인했어요. 수업 전에 두 사이트를 한 번 열어 보세요.", ("p6", "조심할 것과 정리"))

o = [sec("trouble")] + head(EB[5], "막히면 여기부터 봐요", EC[5])
TR_ = [("‘직접 만들어 볼 수 있게’가 떠요", "튜터가 Level1이에요", "/level 2로 올리고 다시 켜요"), ("뻔한 그림만 나와요", "하는 일이 두루뭉술해요", "서비스만의 동작 하나를 브리프에 더해요"),
       ("한글이 어색해요", "AI가 글자를 선으로 그렸어요", "프리텐다드를 도형으로 바꿔 달라고 해요"), ("탭 아이콘이 안 바뀌어요", "favicon.ico가 남았어요", "지우고 탭을 닫았다가 다시 열어요"),
       ("로고 끝이 잘려 보여요", "SVG의 틀이 그림보다 작아요", "잘린 곳을 짚어서 고쳐 달라고 해요"), ("그림을 확인 못 했다고 해요", "파이썬이나 크롬이 없어요", "SVG를 브라우저로 열어 직접 봐요")]
for x, t_ in [(L, "보이는 것"), (L + 560, "까닭"), (L + 1130, "할 일")]:
    o.append(lab(x, 214, t_, GRAY, 28))
for i, (a_, b_, c_) in enumerate(TR_):
    y = 266 + i * 108
    o.append(hair(L, y, 1728))
    for x, w_, t_, s_ in [(L, 540, a_, f"font-weight:700;color:{RED}"), (L + 560, 550, b_, f"color:{SUB}"), (L + 1130, 598, c_, f"font-weight:700;color:{INK}")]:
        o.append(p(f"position:absolute;left:{x}px;top:{y + 31}px;width:{w_}px;font-size:32px;line-height:1.4;white-space:nowrap;{s_}", t_, bi("rise", 1) + DELAY(i * 110)))
o.append(hair(L, 266 + 6 * 108, 1728))
W("trouble", o, "막혔을 때 왼쪽에서 맞는 줄을 찾고 오른쪽을 해 봐요. 첫 줄이 가장 자주 나올 거예요. 튜터가 Level1이면 만들어 달라는 말을 돌려보내요. 수업에서 받은 코드로 Level2로 올려요. 두 번째는 브리프 문제예요. 모임콕은 되는 날을 콕콕 찍는다는 동작이 그림이 됐어요. 세 번째는 스킬이 한글 글자 그리는 법까지는 알려 주지 않아서 생겨요. 4파트에서 한 것처럼 프리텐다드 글자를 도형으로 바꿔 달라고 하면 돼요. 네 번째는 브라우저가 예전 아이콘을 기억하고 있어서 그럴 때도 있어요. 다섯 번째는 처음 고친 로고에서 실제로 생긴 일이에요. 여섯 번째도 처음 실행했을 때 실제로 나온 말이에요. 파일은 만들어져 있으니 직접 열어 보면 돼요.")

o = [f'<section id="wrap" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">오늘 남길 것 네 가지</h2>']
WR = [("brand/brief.md", "팀이 직접 쓴 여섯 줄", BL), ("시안 세 개와 고른 이유", "네 가지 테스트 표", PUR), ("brand/kit 폴더", "로고, 아이콘, 공유 카드, brand.md", OR), ("로고가 들어간 서비스 화면", "전과 후 두 장", GR)]
o.append(f'<div{STAGGER(1, 140)} style="position:absolute;left:{L}px;top:214px;width:1010px;height:520px">'
         + "".join(f'<div style="position:absolute;left:0;top:{i * 130}px;width:1010px;height:126px;border-top:2px solid {LINE}">'
                   + p(f"position:absolute;left:0;top:28px;font-size:52px;font-weight:900;line-height:1.2;color:{c_}", str(i + 1))
                   + p(f"position:absolute;left:80px;top:18px;font-size:38px;font-weight:700;line-height:1.3;color:{INK};white-space:nowrap", a_)
                   + p(f"position:absolute;left:80px;top:70px;font-size:29px;line-height:1.35;color:{SUB};white-space:nowrap", b_) + '</div>' for i, (a_, b_, c_) in enumerate(WR)) + '</div>')
o.append(lab(1160, 220, "팀 발표는 세 문장으로", GRAY, 30, 2))
for i, s_ in enumerate(["우리 서비스는 ___를 해요.", "그래서 로고에 ___를 그렸어요.", "___ 때문에 다른 둘을 버렸어요."]):
    o.append(lab(1160, 290 + i * 90, s_, INK, 40, 2, at=DELAY(i * 150)))
gt = Term([("$", "", "")] * 4, 1160, 566, 24, w=664, tid="git", attrs=bi("rise", 3), bar=False)
gt.rows = [("$", c_, f'<span style="color:#8FB3FF">$</span> {e(c_)}', TCOL["y"]) for c_ in ["git add brand app public", "git add package.json package-lock.json", 'git commit -m "feat: 로고 추가"', "git push origin main"]]
o.append(gt.html())
o.append(caption("브랜드를 정하는 사람은 우리 팀이에요. AI는 그리는 손을 빌려줘요.", 830, 3))
o.append(lab(L, 890, "서비스가 바뀌면 브리프부터 고치고 같은 순서를 한 번 더 돌아요.", SUB, 32, 3, weight=500))
W("wrap", o, "오늘이 끝나면 팀마다 파일 네 묶음이 남아요. 발표는 세 문장이면 충분해요. 서비스가 하는 일, 그래서 그린 것, 다른 둘을 버린 까닭이에요. 버린 까닭을 말할 수 있으면 디자인을 배우지 않았어도 스스로 고른 거예요. 화면이 잘 나오면 팀 프로젝트에 직접 커밋하고 push해요. 프리텐다드를 설치했다면 package.json과 package-lock.json도 같이 올려요. 빼먹으면 팀원 컴퓨터에서 글꼴을 찾지 못해요. 팀 브랜치에서 일한다면 main 자리에 그 브랜치 이름을 적고 PR을 열어요. brand 폴더도 같이 올려요. 로고를 어떻게 정했는지 보여 주는 기록이 돼요. 튜터를 쓴다면 /level 1로 되돌려요.")

# ---------- toc ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
PT_ = [("왜 필요한가", "한 줄 부탁과 브리프의 차이, 여섯 단계", "why", "map"), ("브랜딩 기초 여섯 가지", "브랜드, 브리프, 종류, 테스트, 색과 글꼴, 파일", "brand", "files"), ("AI에게 시안 받기", "brand 폴더, 스킬이란, 설치, 부탁 문장, 흑백 시안 세 개", "folder", "no-skill"),
       ("고르고 고치기", "네 가지 테스트, 콕 집어 말하기, 시안 열두 개 비교", "choose", "tryon"), ("서비스에 넣기", "탭 아이콘, 공유 카드, 색과 글꼴", "kit", "result"), ("조심할 것과 정리", "상표와 저작권, 막힐 때, 남길 것", "rights", "wrap")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (h_, s_, a, b) in enumerate(PT_):
    y = 206 + i * 128
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 22, str(i + 1), EC[i], 60, weight=900))
    t.append(lab(L + 110, y + 14, h_, INK, 38))
    t.append(lab(L + 110, y + 76, s_, SUB, 27, weight=500))
    t.append(lab(L + 1428, y + 42, f"{page[a]}–{page[b]}쪽", GRAY, 30, w=300, align="right"))
t.append(hair(L, 206 + 6 * 128, 1728))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('기초를 먼저 짧게 보고, 팀 프로젝트 로고를 직접 만들어요. 90분 수업이면 1~2파트에 25분, 3~5파트 실습에 50분, 팀 발표와 6파트에 15분을 써요. 3파트부터는 화면을 한 장 보고 팀에서 같은 단계를 바로 따라 해요. 설명은 모임콕이라는 지어낸 서비스로 하고, 손은 팀 프로젝트로 움직여요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-22T09:30:00Z"}, "lists": "css", "title": "AI로 서비스 로고 만들기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
for w_ in WARN:
    print("WARN", w_)
print(len(ORDER), "slides")
