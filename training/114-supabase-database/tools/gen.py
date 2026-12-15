"""Generates every slide of the deck "Supabase 2: 데이터베이스" (114) and slides/deck.json.

Story: 99 ended with data/menus.ts fetching the menus from the Python server of 92 (localhost:8000): switch it off and
/menu fails, change a price and someone edits menus.json. 113 made a Supabase project and put its URL and publishable key
in .env.local. Part 1 shows the Python server off (ECONNREFUSED in the dev terminal) and the big picture: the browser asks
Next, the Next server asks Supabase's Data API with supabase-js, the Data API reads the Postgres table under RLS. Part 2
makes the menus table in the SQL Editor (create table, insert, select), installs @supabase/supabase-js and @supabase/ssr,
writes lib/supabase/server.ts (createServerClient with cookies()) and the smallest page: supabase.from("menus").select()
(tsc: 'menus' is possibly 'null', then the error check). Part 3 goes through {data, error} and the filters eq, order and
limit, ilike next to their SQL, moves the query into data/menus.ts (getMenus) and follows tsc's "Did you mean
'sold_out'?" through three files. Part 4 compares 99's getMenus with today's and SQL with supabase-js. Part 5: RLS off
lets anyone with the publishable key insert, RLS on with no policy reads [] with no error, a select policy brings the
menus back while insert stays blocked (42501), a wrong table name (PGRST205), a wrong env name ("URL and Key are
required"), and an update with no WHERE (UPDATE 4 in the SQL Editor, "UPDATE requires a WHERE clause" from supabase-js).
Part 6: sold-out from the SQL Editor shows on the next load, getMenu with maybeSingle and notFound for the detail page,
the search box on the server with ?q= and ilike, and the kiosk's Route Handler unchanged.

Every code box is the file after Prettier 3.8.1 (tools/run.js saves each one with prettier --write). SQL results, script
output (node --env-file=.env.local try.mjs), dev-server lines, tsc messages and the words in the HTML the Next server sent
come from tools/run.js against a local Supabase stack (Supabase CLI, the same Postgres and Data API as the cloud) and the
project made by `npx create-next-app@latest next-cafe` (Next.js 16.5.1, React 19.3.1, Node.js 26.14.0), see
tools/out/res.json. Browser pictures are taken by tools/demo.js (Playwright Chromium); until a picture exists in
tools/out/shots/, the slide draws a dashed frame named after the missing file with the words the server sent.

Layout rules (Stageshow, tools/DESIGN.md): one focal object per slide; terms labelled on the subject; say it once (the
notes carry the explanation); one color per role: browser green, Next server blue, Supabase purple, data orange,
user/Auth teal, error red; a comparison changes one thing; motion has a cause. Highlights from tools/HIGHLIGHT.md, no
typing effect. New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left.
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
ST, STEP = RES["states"], RES["steps"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
RC = "#5A3BB8"     # Supabase chapters' eyebrow color
BRW, NXS, SBC, DATC, USRC, ERRC = GR, BL, PUR, OR, TEAL, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
TERM = " 터미널 줄은 그때 npm run dev가 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
NODE = " 출력은 같은 스크립트를 node --env-file=.env.local try.mjs로 실제로 실행한 결과예요."
SQLR = " 결과 칸은 같은 SQL을 Supabase의 Postgres에서 실제로 실행한 출력이고, SQL Editor 모양은 따라 그린 그림이에요."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
PEND = " 점선 칸은 브라우저 캡처가 들어갈 자리이고, 안의 글자는 Next 서버가 보낸 HTML에 실제로 들어 있던 글자예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="app/menu/page.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="app/menu/page.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "next-cafe › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def G(step, url="/menu"):
    return STEP[step]["get"][url]


def J(step, key):
    return next(j for j in STEP[step]["js"] if j["key"] == key)


def Q(step, key, nth=0, after=False):
    return [q for q in STEP[step]["after" if after else "sql"] if q["key"] == key][nth]


def tsc_items(state):
    out = ST[state]["tsc"].strip()
    return [m.groups() for m in re.finditer(r"^(\S+)\((\d+),(\d+)\): error (TS\d+): (.*)$", out, re.M)]


def dev_rows(text, keep=None, n=None):
    """Lines of the `npm run dev` terminal as term() rows."""
    rows = []
    for l in text.rstrip("\n").split("\n"):
        if keep and not keep(l):
            continue
        kind = "err" if (l.startswith("⨯") or "Error" in l) else ("dim" if l.startswith(" GET") else "out")
        rows.append((kind, l))
    return rows[:n] if n else rows


def js_rows(step, key, cmd=True):
    rows = [("cmd", "node --env-file=.env.local try.mjs")] if cmd else []
    for l in J(step, key)["out"].rstrip("\n").split("\n"):
        rows.append(("err" if ("code: '" in l or "message:" in l) else "out", l))
    return rows


# ---------- SQL Editor (Supabase Studio, drawn) ----------
SQLKW = {"create", "table", "primary", "key", "not", "null", "default", "insert", "into", "values", "select", "from", "where", "order",
         "by", "limit", "desc", "update", "set", "delete", "alter", "enable", "row", "level", "security", "policy", "on", "for", "to",
         "using", "generated", "always", "as", "identity", "ilike", "and", "true", "false"}
SQLTY = {"bigint", "text", "integer", "boolean", "timestamptz", "now"}


def sql_line(s):
    out = []
    for t in re.findall(r"'[^']*'|\"[^\"]*\"|--.*$|\w+|\s+|.", s):
        if t.startswith("'") or t.startswith('"'):
            c = SY["str"]
        elif t.startswith("--"):
            c = SY["com"]
        elif t.lower() in SQLKW:
            c = SY["kw"]
        elif t.lower() in SQLTY:
            c = SY["cls"]
        elif t.isdigit():
            c = SY["num"]
        else:
            c = SY["punc"]
        out.append(f'<span style="color:{c}">{e(t).replace(" ", "&#160;")}</span>')
    return "".join(out)


def sqled(x, y, w, sql, fs=26, attrs="", tid=None, title="SQL Editor"):
    """A dark SQL editor box (Studio's SQL Editor, drawn). Returns (html, height, line-center function)."""
    lines = sql.split("\n")
    lh = fs * 1.5
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    idt = f' id="{tid}"' if tid else ""
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:30px;font-family:{MONO};font-size:{fs}px;white-space:pre">{sql_line(l) or "&#160;"}</div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:#171717;display:flex;flex-direction:row;align-items:center;gap:14px;padding:0 22px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3ECF8E", "SQL") + p(f"font-family:{SANS};font-size:22px;color:#EDEDED", e(title))
           + p(f"margin-left:auto;padding:4px 16px;border-radius:6px;background:#3ECF8E;font-family:{SANS};font-size:19px;font-weight:700;color:#0B1F14", "Run") + '</div>')
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#1C1C1C;border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def psql_grid(out):
    """(header, rows, tag) parsed from psql's aligned output; tag is the command tag such as UPDATE 4 or (4 rows)."""
    ls = [l for l in out.rstrip("\n").split("\n") if l.strip()]
    if len(ls) >= 2 and set(ls[1].replace("+", "").strip()) == {"-"}:
        hd = [c.strip() for c in ls[0].split("|")]
        rows = [[c.strip() for c in l.split("|")] for l in ls[2:-1]]
        return hd, rows, ls[-1].strip()
    return None, [], " / ".join(l.strip() for l in ls)


def results(x, y, w, out, fs=24, attrs="", tid=None, hl=None, hlc=None, order=None, rowh=None):
    """Studio's Results pane, drawn, holding a real psql output. hl: row indexes to tint on `order`."""
    hd, rows, tagline = psql_grid(out)
    rh = rowh or int(fs * 1.9)
    idt = f' id="{tid}"' if tid else ""
    if not hd:
        body = p(f"padding:22px 26px;font-family:{MONO};font-size:{fs}px;color:#1F8A4C;font-weight:700", e(tagline))
        h = 52 + int(fs * 1.5) + 44
    else:
        cw = [max(tw(c, fs) for c in [hd[i]] + [r[i] for r in rows]) + 48 for i in range(len(hd))]
        tot = sum(cw)
        cw = [c * (w - 4) / tot for c in cw] if tot > w - 4 else cw
        def row(cells, head=False, k=None):
            bg = "#F3F4F6" if head else "#FFFFFF"
            tint_ = ""
            if hl and k in hl:
                c = (hlc or DATC).lstrip("#")
                tint_ = f'<div{MARK(order) if order else ""} style="position:absolute;inset:0;background:rgba({int(c[0:2],16)},{int(c[2:4],16)},{int(c[4:6],16)},0.22)"></div>'
            return (f'<div style="position:relative;height:{rh}px;display:flex;flex-direction:row;align-items:center;background:{bg};border-bottom:1px solid #E5E7EB">{tint_}'
                    + "".join(p(f"position:relative;width:{cw[i]:.0f}px;flex:none;padding-left:24px;box-sizing:border-box;font-family:{MONO};font-size:{fs - (2 if head else 0)}px;font-weight:{700 if head else 400};color:{SUB if head else INK};white-space:nowrap", e(c)) for i, c in enumerate(cells)) + '</div>')
        body = row(hd, True) + "".join(row(r, k=k) for k, r in enumerate(rows)) + p(f"padding:10px 24px;font-family:{MONO};font-size:{fs - 4}px;color:{GRAY}", e(tagline))
        h = 52 + rh * (len(rows) + 1) + int((fs - 4) * 1.5) + 22
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            + f'<div style="height:52px;background:#F8F9FA;border-bottom:1px solid #E5E7EB;display:flex;align-items:center;padding:0 24px">'
            + p(f"font-family:{SANS};font-size:20px;font-weight:700;color:{INK}", "Results") + '</div>' + body + '</div>'), h


# ---------- the browser: a real screenshot when tools/demo.js made one, else a dashed frame ----------
def sketch_rows(words):
    """Groups the words of /menu-like HTML into (title, [details]) rows: a link to /menu/N starts a card."""
    rows, cur = [], None
    for w_ in words:
        t = w_["text"]
        if t in ("홈", "메뉴", "소개") and not rows and cur is None:
            continue
        rows.append(t)
    return rows


def pend(x, y, w, h, shot, url, step=None, path="/menu", lines=None, attrs="", fs=26, tid=None):
    """A browser window. With tools/out/shots/<shot>.png: the picture (Browser). Without: a dashed frame named after the
    missing file, holding the visible words of the HTML the Next server sent for that request."""
    f = os.path.join(SHOTS, shot + ".png")
    if os.path.exists(f):
        b = Browser(x, y, w, shot, url=url, h_css=(h - BAR) * 560 / w, tid=tid, attrs=attrs)
        return b.html(), b.h
    PEND_LIST.append(shot)
    if lines is None:
        ws = [w_["text"] for w_ in G(step, path)["words"]]
        ws = [t for t in ws if t not in ("홈", "메뉴", "소개", "−", "+", "0잔", "0원") or ws.index(t) > 3]
        ws = [t for t in ws if t not in ("−", "+", "0잔", "0원", "메뉴를 불러오는 중이에요…", "메뉴를 찾는 중이에요…")]
        lines = ws
    idt = f' id="{tid}"' if tid else ""
    body = []
    for t in lines:
        if isinstance(t, tuple):
            t, style = t
        else:
            style = ""
        big = t in ("메뉴",) or style == "h1"
        col = ERRC if ("품절" in t or style == "err") else (INK if big else SUB)
        body.append(p(f"font-size:{fs + (14 if big else 0)}px;font-weight:{900 if big else 500};line-height:1.5;color:{col};white-space:nowrap", e(t)))
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + f'</div><div style="position:absolute;left:16px;top:{BAR + 14}px;right:16px;bottom:16px;border:3px dashed #B9BEC8;border-radius:10px;padding:18px 26px;box-sizing:border-box;overflow:hidden">'
            + p(f"font-family:{MONO};font-size:17px;color:{GRAY};margin-bottom:10px", e(f"화면 캡처 자리: {shot}.png"))
            + "".join(body) + '</div></div>'), h


PEND_LIST = []


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def jsed(key, step, left=96, top=196, w=900, fs=24, **kw):
    """The try.mjs script of a step as an editor box."""
    lines = J(step, key)["code"].rstrip("\n").split("\n")
    return Ed(left, top, w, lines, fname="try.mjs", fs=fs, path="next-cafe › try.mjs", **kw)


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
