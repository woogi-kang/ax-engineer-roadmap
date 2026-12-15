"""Generates every slide of the deck "Supabase 1: 왜 Supabase인가" (113) and slides/deck.json.
Story: 99 ended with next-cafe (Next.js 16.5.1) getting its menus from the Python server of 92 (menus.json on 8000).
Part 1 asks what the cafe app needs for sign-up and login, saved orders and menu photos, and lists what we would have
to build ourselves (a DB server as in 34, an API as in 92, password storage and sessions, a file server, a computer
that stays on). The big picture puts Supabase on the server side: one project gives Postgres, an API made from the
tables, Auth and Storage, and next-cafe reaches it with two values, a URL and a key. Part 2 is the smallest
example: make a project (cloud, the student's own account), copy the two values into .env.local, check with
git status that the file is not tracked, and see `npm run dev` say "Environments: .env.local". Part 3 goes through the
Product menu: Database, the auto API (one real curl), Authentication, Storage, then the six we only name. Part 4
compares building it ourselves with Supabase, the publishable and secret keys, and the Free and Pro plans
(supabase.com/pricing, 2026-12-14). Part 5: env.local without the dot, .env* taken out of .gitignore, a paused
free project. Part 6: why it fits a side project, the 114-116 road for next-cafe, sharing the names in .env.example.
No npm package is installed and no code changes in 113; @supabase/ssr and lib/supabase/server.ts come in 114.

Every terminal line is what the command printed (tools/terminal.py saves them in tools/out/term.json): next-cafe made
by `npx create-next-app@16.5.1 next-cafe --yes` with 99's last files, Node.js 26.14.0, git 2.43.0. The class uses a
cloud project; the commands here ran against a local Supabase stack (CLI 3.6.0), so the URL and key in .env.local
were the local ones. Cloud screens (sign-up, new project form, Connect, paused project) can only be captured in the
student's own account and local Studio screens need a browser: those slides show a "캡처 예정" frame until the file
is in tools/out/shots/ (tools/demo.js takes the Studio ones; the list is printed at the end). The Product menu
picture is the supabase.com menu as the course owner captured it on 2026-12-15.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, teaching read for
this deck):
1. one focal object per slide (the diagram, the terminal or the screen); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: browser green, Next server blue, Supabase purple, data orange,
   users and Auth teal, error red
5. a comparison changes one thing (build it yourself vs Supabase, publishable vs secret, Free vs Pro)
6. motion has a cause: the two values travel from Next to Supabase, rows come in as they are read
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""
import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
TERMRES = json.load(open(os.path.join(HERE, "out", "term.json")))
STEP = TERMRES["steps"]
SHOTS = os.path.join(HERE, "out", "shots")
SH = {}
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
RC = "#2F5D50"     # Supabase chapters' eyebrow color (a dark take on the Supabase green)
BRW, NXS, SUPA, DATA, AUTHC, ERRC = GR, BL, PUR, OR, TEAL, RED   # one color per role on every slide
TERM = " 터미널 줄은 tools/terminal.py가 실제 next-cafe(create-next-app 16.5.1, Node.js 26.14.0)에서 명령을 실행해 받은 출력을 옮겼고, 터미널 창은 그림이에요."
LOCAL = " Supabase에 보낸 요청은 수강생의 클라우드 프로젝트 대신 내 컴퓨터에 띄운 로컬 Supabase(CLI 3.6.0)로 보냈어요. 응답 모양은 같아요."
PRICE = " 요금과 한도는 supabase.com/pricing을 2026-12-14에 읽은 값이에요. 바뀔 수 있으니 수업 전에 한 번 더 확인해요."
PEND = " 회색 점선 칸은 아직 넣지 못한 화면 캡처 자리예요."
MENU = " 왼쪽 그림은 supabase.com의 Product 메뉴를 2026-12-15에 캡처한 실제 화면이에요."
exec(open(os.path.join(HERE, "base.py")).read())


# ---------- helpers of this deck ----------
def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None, size=52):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.54:.0f}px;font-weight:900;line-height:{size}px;text-align:center", str(n), fade(order) if order else "")


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, subfs=22):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:{subfs}px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def card(x, y, w, h, inner, order=None, border=LINE, attrs="", pad="24px 30px"):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:{pad};border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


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


def T(key, kind=None, skip=None, cmd=True):
    """A terminal step from tools/out/term.json as term() rows: the command, then its output lines."""
    s = STEP[key]
    rows = [("cmd", s["cmd"])] if cmd else []
    for l in s["out"].split("\n"):
        if skip and skip(l):
            continue
        rows.append(((kind(l) if kind else None) or "out", l.replace("\t", "        ")))
    return rows


def dev_rows(key):
    """`npm run dev` banner rows without the leading empty line and the two `>` lines npm prints."""
    return [("cmd", "npm run dev")] + [("dim" if l.startswith("-") and "Environments" not in l else ("ok" if l.startswith("✓") else "out"), l)
                                       for l in STEP[key]["out"].split("\n") if l and not l.startswith(">")]


PENDING = []


def shot(x, y, w, h, name, what, kind, attrs="", crop=None):
    """A screen capture from tools/out/shots/<name>.png scaled to w (crop in image px). Until the file exists, a gray
    dashed frame of w x h says which capture goes there; kind is "cloud" (the student's own Supabase account, taken
    by hand) or "studio" (local Supabase Studio, tools/demo.js)."""
    path = os.path.join(SHOTS, name + ".png")
    if os.path.exists(path):
        im = Image.open(path)
        c = crop or (0, 0, im.size[0], im.size[1])
        hh = int(w * (c[3] - c[1]) / (c[2] - c[0]))
        return (f'<img{attrs} src="{img_uri(path, crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;border-radius:12px;'
                f'box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'), hh
    PENDING.append((name, what, kind))
    src = "수강생 계정에서 직접 캡처" if kind == "cloud" else "tools/demo.js가 로컬 Studio에서 캡처"
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;border:4px dashed #B9B5AB;background:#EFEDE7;'
            f'display:flex;flex-direction:column;justify-content:center;align-items:center;gap:12px">'
            + p(f"font-size:30px;font-weight:900;color:{GRAY}", "캡처 예정")
            + p(f"font-size:26px;color:{SUB};text-align:center;width:{w - 80}px;word-break:keep-all", e(what))
            + p(f"font-family:{MONO};font-size:20px;color:{GRAY}", e(f"tools/out/shots/{name}.png · {src}")) + '</div>'), h


exec(open(os.path.join(HERE, "slides.py")).read())
