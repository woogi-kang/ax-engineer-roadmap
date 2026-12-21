"""Generates every slide of the deck "왜 React인가 (명령형에서 선언형으로)" and slides/deck.json.

A concept deck, written like a good docs page or tech blog post rather than a follow-along lab: pictures, a timeline and
comparison tables carry it, and code only appears where it shows the idea.

Story: part 1 opens on the cart students already know how to build from 74 and 75 (plain HTML and JS). One click has to
change three places on the screen; a "remove" written later forgets one, and the screen says 2 cups next to 15000 won.
With every feature the places to remember multiply. Part 2 names the two ways of working (say how, or say what), draws
UI = f(state), shows that the "how" part becomes React's job, and replays the exact same clicks on a React cart that gets
it right. Part 3 is the history of how pages changed their screen: documents, JavaScript, Ajax, jQuery, two-way binding
(the Facebook chat unread-count story behind Flux), redrawing everything with innerHTML (and the real input that loses
its focus), and React's answer: describe all of it, change little of it. Part 4: the three ideas React is made of
(components, splitting by feature instead of by technology, one-way data flow) against two-way binding. Part 5 puts the
four ways in one table and maps the 74-75 code to the 85-89 code. Part 6 is the price: about 68 KB more to download
(measured), a build step, and a new way of thinking; when React fits and when it does not. Part 7: other tools picked the
same answer, the recap, and three questions to check.

Every browser picture is a real Chromium screenshot (tools/demo.js): pages/cart and pages/search are plain HTML and JS
files after Prettier 3.8.1, pages/react-cart and pages/react-search are React 19.3.1 + TypeScript built by Vite 8.4
(tools/build_react.sh, tsc passes). The sizes come from the same files (tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/teaching, annotations, craft,
framing, motion read for this deck):
1. one focal object per slide: the diagram, the timeline, the table or one code box; a browser picture is a satellite
2. one color per idea on every slide: state (data) teal, the screen green, "change it yourself" (imperative) orange,
   "describe it" (declarative, React) blue, wrong red, cost purple
3. a comparison changes one thing (the same clicks on two carts; the same search box drawn two ways)
4. leaders and labels on the picture instead of cards of prose; the notes carry the explanation
5. the payoff (the right cart, the focus kept, one-way flow) gets the room
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SHOTS = os.path.join(HERE, "out", "shots")
SH = RES["shots"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
SLATE = "#3F5873"
RC = "#087EA4"     # React chapters' eyebrow color
# one color per idea on every slide
STC, UIC, IMP, DEC, BAD, COST = TEAL, GR, OR, BL, RED, PUR
SHOT = " 브라우저 화면은 이 파일들을 실제 Chromium으로 열고 버튼을 누르고 글자를 쳐서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
REACTN = " React 쪽은 React 19와 TypeScript로 만든 같은 화면을 Vite로 빌드해서 띄웠어요."

exec(open(os.path.join(HERE, "base.py")).read())


def F(rel):
    """Lines of a page file under tools/pages."""
    return open(os.path.join(HERE, "pages", rel)).read().rstrip("\n").split("\n")


def fed(rel, a, b, left=96, top=196, w=1000, fs=24, **kw):
    """A dark editor box showing lines a..b-1 of a page file."""
    lines = F(rel)[a:b]
    name = rel.split("/")[-1]
    lang = "JS" if name.endswith(".js") else ("TSX" if name.endswith(".tsx") else "HTML")
    kw.setdefault("min_fs", 17)
    folder = {"cart": "cafe-cart", "search": "menu-search", "react-cart": "react-cart › src", "react-search": "react-search › src"}[rel.split("/")[0]]
    return Ed(left, top, w, lines, fname=name, fs=fs, start=a + 1, path=kw.pop("path", folder), lang=lang, **kw)


def line_of(rel, needle, nth=0):
    return [k for k, l in enumerate(F(rel)) if needle in l][nth]


def dom(shot, kind):
    return SH[shot]["dom"][kind]


def r_of(shot, kind, start="", nth=0):
    return [x["rect"] for x in dom(shot, kind) if x["text"].startswith(start)][nth]


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, dash=False, mono=False):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    st = "dashed" if dash else "solid"
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px {st} {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=False, attrs="", bg="#F6F5F1"):
    """A short label sitting on a line (a badge on the stroke, annotations.md)."""
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, color=None, attrs="", fill="#FFFFFF", pad="28px 32px", left_bar=False):
    bd = f"border-left:8px solid {color};" if (color and left_bar) else (f"border:3px solid {color};" if color else "")
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:{pad};border-radius:18px;background:{fill};{bd}box-shadow:0 2px 0 #D9D6CE">'
            + inner + '</div>')


def codecard(x, y, w, code, fs=24, title=None, color=GRAY, attrs="", tid=None, note_=None):
    """Code on a light card, VS Code light colors. Returns (html, height)."""
    n = code.count("\n") + 1
    h = (60 if title else 0) + 2 * 26 + int(n * fs * 1.55) + (44 if note_ else 0)
    idt = f' id="{tid}"' if tid else ""
    s = (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
         + (p(f"font-size:24px;font-weight:700;color:{color};margin-bottom:18px;white-space:nowrap", title) if title else "")
         + p(f"font-family:{MONO};font-size:{fs}px;line-height:1.55;color:{INK};white-space:pre", light(code))
         + (p(f"margin-top:12px;font-size:22px;color:{SUB};white-space:nowrap", note_) if note_ else "") + '</div>')
    return s, h


def svgp(d, color, width=4, order=None, dash=False, wipe=False, pid=None, extra=""):
    """A free SVG path over the whole slide."""
    at = (WIPE(order) if wipe else fade(order)) if order else ""
    da = ' stroke-dasharray="12 10"' if dash else ""
    pi = f' id="{pid}"' if pid else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<path{pi}{da} d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{extra}/></svg>')


def hb(x, y, text, color, attrs="", fs=24):
    """A small pill naming a thing (a node label), white with a colored rim."""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 16px;border-radius:999px;background:#FFFFFF;border:3px solid {color};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", text, attrs)


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
