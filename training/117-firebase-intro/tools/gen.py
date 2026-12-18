"""Generates every slide of the deck "Firebase 소개와 요금제" (Firebase 1강) and slides/deck.json.

Story: 112 ended with next-cafe (Next.js 16.5.1) keeping menus and orders in JSON files under data/. Part 1 shows that
for real (an order turns up in git status as a change to data/orders.json, /about has nowhere to leave a word) and
answers it with Firebase this time: one Firebase project holding Firestore (documents) and Authentication, which the
browser talks to through the web SDK, guarded by security rules. Part 2 installs firebase and firebase-tools (tag f117),
starts the Emulator Suite with the demo project id demo-next-cafe, writes one document from a node script and finds it
in the Emulator UI. Part 3 walks the products the course uses, the console steps (placeholders: a real Google account
is needed), lib/firebase/client.ts, the "손님 한마디" component and firestore.rules. Part 4 compares a Supabase row with
a Firestore document, Supabase with Firebase, Spark with Blaze (firebase.google.com/pricing, 2026-12-17) and why
Storage stays out (Blaze only since the September 2024 change). Part 5: Java older than 25, the 101-character write the
rule refuses, test-mode rules (open, then expired), the emulator not running, a second connect with another host.
Part 6: two terminals for daily work, keeping emulator data with --export-on-exit and --import, what 118~120 do.

Every code box is the file at tag f112 or f117 of the next-cafe repo or a tools/variants file (tools/out/res.json, by
tools/capture.sh and tools/collect.py). Terminal lines, emulator logs, error strings and browser pictures
(tools/out/shots, Playwright and Chromium) are what the Emulator Suite (firebase-tools 16.0.0, Java 25) and `next dev`
really gave. Console screens need a real Google account: they are labeled placeholders, listed in
tools/out/pending_shots.json.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references craft, framing, annotations,
motion, teaching, verify, review): one focal object per slide; labels sit on the subject; say it once (notes carry
the explanation); one color per role on every slide (browser green, Next server blue, Firebase orange-brown, documents
purple, Auth teal, error red); a comparison changes one thing. Highlights come from tools/HIGHLIGHT.md. No typing effect.
Usage: python3 tools/gen.py slides
"""
import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SHOTS = os.path.join(HERE, "out", "shots")
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
RC = "#8A4513"     # Firebase chapters' eyebrow color (a dark take on the Firebase orange)
FB = "#C25A0C"     # the Firebase project
BRW, NXS, DOC, AUTHC, ERRC = GR, BL, PUR, TEAL, RED   # one color per role on every slide
TERM = " 터미널 줄은 tools/capture.sh가 next-cafe(태그 f117, Node.js 26.14.0, firebase-tools 16.0.0)에서 실제로 실행해 받은 출력이고, 터미널 창은 그림이에요."
APP = " 앱 화면은 에뮬레이터에 붙인 next-cafe를 실제로 띄워 Chromium으로 찍었어요."
CONSOLE = " 점선 칸은 Firebase 콘솔 화면 자리예요. 실제 Google 계정이 있어야 찍을 수 있어서 강사가 따로 찍어 넣어요."
PRICE = " 요금과 한도는 firebase.google.com/pricing을 2026-12-17에 읽은 값이에요. 바뀔 수 있으니 수업 전에 한 번 더 확인해요."
PENDING = []      # (shot, what, where) still to be taken

exec(open(os.path.join(HERE, "base.py")).read())
_base_sec, CUR = sec, None


def sec(sid, transition="fade", bg="#F6F5F1"):
    global CUR
    CUR = sid
    return _base_sec(sid, transition, bg)


# ---------- code from the repo ----------
def L(state, f, a=None, b=None):
    src = RES["variants"][state][f] if state.startswith("e_") else RES["files"][state][f]
    return src.rstrip("\n").split("\n")[a:b]


LANG = {".ts": "TS", ".tsx": "TSX", ".mjs": "JS", ".json": "JSON", ".rules": "RULES", ".env": "ENV"}


class FEd(Ed):
    """Ed with the tab label taken from the file name (TS, TSX, JS, JSON, RULES, ENV)."""
    def html(self):
        h = Ed.html(self)
        ext = os.path.splitext(self.fname)[1] or ("." + self.fname.split(".")[-1])
        lab = "ENV" if self.fname.startswith(".env") else ("GIT" if self.fname == ".gitignore" else LANG.get(ext, "TSX"))
        cur = "TS" if self.fname.endswith(".ts") else ("JSON" if self.fname.endswith(".json") else ("ENV" if self.fname.startswith(".env") else "TSX"))
        return h.replace(f">{cur}<", f">{lab}<", 1)


def ed(state, f, left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "next-cafe › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 16)
    return FEd(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


# ---------- terminal rows from tools/out/res.json ----------
def mw(s, fs):
    """Width of monospace text: JetBrains Mono advances 0.6 em, which Chromium rounds to whole pixels; Hangul about one em."""
    return sum(fs if '가' <= ch <= '힣' else round(fs * 0.6) for ch in s)


def tx(term_x, s, sub, fs, cmd=True):
    """x where the substring sub starts in a term() row whose text is s."""
    return term_x + 24 + (mw("$ ", fs) if cmd else 0) + mw(s[:s.index(sub)], fs)


def kind_of(l):
    if l.startswith("✔"):
        return "ok"
    if l.startswith("⚠"):
        return "warn"
    if "Error" in l or "PERMISSION_DENIED" in l or "ERROR" in l or l.startswith("false for"):
        return "err"
    return "out"


def rows(key, cut=None, keep=None):
    """Lines of tools/out/res.json t[key] as term() rows; cut shortens each line, keep filters."""
    out = []
    for l in RES["t"][key].rstrip("\n").split("\n"):
        if keep and not keep(l):
            continue
        if l.startswith("[exit "):
            continue
        l = l.replace("\t", "    ")
        if cut and len(l) > cut:
            l = l[:cut - 1] + "…"
        out.append((kind_of(l), l))
    return out


def wrap(rows_, n):
    """Long lines split every n characters, the way a terminal of that width wraps them."""
    out = []
    for kind, l in rows_:
        while len(l) > n:
            out.append((kind, l[:n])); l = l[n:]
        out.append((kind, l))
    return out


def emu_rows(key, a=None, b=None):
    return [(kind_of(l), l) for l in RES["emu"][key][a:b]]


BOXC = set("┌─┬┐├┼┤└┴┘")


def debox(rows_):
    """The emulator's tables without their border lines: rows of only box-drawing characters go, │ becomes a space.
    Box-drawing characters fall back to another font whose width differs, so the borders would run past the window."""
    out = []
    for kind, l in rows_:
        if l.strip() and set(l.strip()) <= BOXC | {" "}:
            continue
        out.append((kind, l.replace("│", " ").rstrip()))
    return out


def stamp(l):
    """The SDK's log line without its time stamp."""
    return re.sub(r"^\[\d{4}-\d\d-\d\dT[^\]]+\]\s+", "", l)


# ---------- small pieces ----------
def caption(y, text_, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text_, rise(order) if order else "")


def say(x, y, w, text_, color=INK, size=28, order=None, weight=700, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;font-weight:{weight};line-height:1.45;color:{color};word-break:keep-all", text_, (fade(order) if order else "") + attrs)


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text_, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text_, attrs)


def badge(x, y, n, color, order=None, size=52):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.54:.0f}px;font-weight:900;line-height:{size}px;text-align:center", str(n), fade(order) if order else "")


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, subfs=22, dash=False):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px {"dashed" if dash else "solid"} {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:{subfs}px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def env_line(k, v):
    return f'<span style="color:{SY["var"]}">{e(k)}</span><span style="color:{SY["punc"]}">=</span><span style="color:{SY["str"]}">{e(v)}</span>' if k else ""


def code_card(x, y, w, lines, fs=26, attrs="", title=".env.local", lang="ENV", path=None):
    """A dark editor box whose lines are given as HTML. Returns (html, height, line center)."""
    lh = fs * 1.55
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;font-family:{MONO};font-size:{fs}px;white-space:pre;color:{SY["punc"]}">'
                   + p(f"width:60px;flex:none;padding-right:16px;box-sizing:border-box;text-align:right;font-family:{MONO};font-size:{fs * 0.8:.0f}px;color:{ED_LN}", str(k + 1))
                   + f'<span style="white-space:pre">{l or "&#160;"}</span></div>' for k, l in enumerate(lines))
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;min-width:240px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:17px;font-weight:900;color:#E5C07B", lang) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(title)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(path or "")) + '</div>')
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def table(x, y, w, cols, rows_, fs=26, rh=86, head_fs=22, colors=None, attrs="", mono_cols=(), weights=None):
    """A plain table on the slide. cols: (title, width). rows_: tuples of html strings."""
    out = [f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">']
    if any(t for t, _ in cols):
        out.append(f'<div style="height:52px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
                   + "".join(p(f"width:{cw}px;flex:none;font-size:{head_fs}px;font-weight:900;color:{SUB}", t) for t, cw in cols) + '</div>')
    for k, r in enumerate(rows_):
        out.append(f'<div style="min-height:{rh}px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                   + "".join(p(f"width:{cw}px;flex:none;box-sizing:border-box;padding-right:18px;font-family:{MONO if j in mono_cols else SANS};font-size:{fs}px;line-height:1.4;font-weight:{(weights or {}).get((k, j), 400)};color:{(colors or {}).get((k, j), INK)};word-break:keep-all", c) for j, (c, (_, cw)) in enumerate(zip(r, cols))) + '</div>')
    return "".join(out) + '</div>'


class Win:
    """A browser window showing rows y0..y1 (css px) of a real screenshot (css width cssw, scale 2), scaled to width w.
    pt(x, y) maps a point of the page (css px) onto the slide."""
    def __init__(self, x, y, w, shot, url, y0=0, y1=None, attrs="", tid=None, cssw=960):
        self.x, self.y, self.w, self.shot, self.url, self.y0, self.attrs, self.tid, self.cssw = x, y, w, shot, url, y0, attrs, tid, cssw
        im = Image.open(os.path.join(SHOTS, shot + ".png"))
        self.y1 = y1 or im.size[1] / 2
        self.s = w / cssw
        self.h = int(BAR + (self.y1 - self.y0) * self.s)

    def pt(self, x, y):
        return self.x + x * self.s, self.y + BAR + (y - self.y0) * self.s

    def rect(self, x, y, w, h, pad=6):
        a, b = self.pt(x, y)
        return a - pad, b - pad, w * self.s + 2 * pad, h * self.s + 2 * pad

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        uri = img_uri(os.path.join(SHOTS, self.shot + ".png"), (0, int(self.y0 * 2), self.cssw * 2, int(self.y1 * 2)))
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.y}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + f'</div><img src="{uri}" style="position:absolute;left:0;top:{BAR}px;width:{self.w}px;height:{self.h - BAR}px"></div>')


def console_slot(x, y, w, h, shot, what, where, attrs=""):
    """A Firebase console screen: tools/out/shots/<shot>.png when the instructor has added it, else a labeled dashed frame."""
    p_ = os.path.join(SHOTS, shot + ".png")
    if os.path.exists(p_):
        im = Image.open(p_)
        hh = int(w * im.size[1] / im.size[0])
        return (f'<img{attrs} src="{img_uri(p_)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;border-radius:12px;'
                f'box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">')
    if shot not in [s for s, _, _, _ in PENDING]:
        PENDING.append((shot, what, where, CUR))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;border:4px dashed #B9B5AB;background:#EFEDE7;'
            f'display:flex;flex-direction:column;justify-content:center;align-items:center;gap:14px;padding:0 40px">'
            + p(f"font-size:30px;font-weight:900;color:{GRAY}", "콘솔 화면 자리")
            + p(f"font-size:26px;line-height:1.45;color:{SUB};text-align:center;word-break:keep-all", e(what))
            + p(f"font-size:22px;color:{FB};text-align:center;word-break:keep-all", e(where))
            + p(f"font-family:{MONO};font-size:18px;color:{GRAY}", e(f"tools/out/shots/{shot}.png")) + '</div>')


exec(open(os.path.join(HERE, "slides.py")).read())
with open(os.path.join(HERE, "out", "pending_shots.json"), "w") as f:
    json.dump([{"slide": PAGE.get(sid, 0), "id": sid, "shot": "tools/out/shots/" + s + ".png", "what": w, "where": wh} for s, w, wh, sid in PENDING], f, ensure_ascii=False, indent=1)
print("pending shots:", ", ".join(s for s, _, _, _ in PENDING) or "none")
