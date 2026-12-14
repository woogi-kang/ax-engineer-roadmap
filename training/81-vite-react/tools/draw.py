# ---------- deck 81: constants and drawings (exec'd by gen.py after lib.py) ----------
RCT = "#087EA4"      # React chapters' eyebrow color (80-85)
NPMC, PKG, DIRC, DD, TPL = BL, PUR, GR, OR, TEAL   # pieces of the create command, the same on every slide
OXC, ESC = TEAL, PUR                               # Oxlint, ESLint
R = json.load(open(os.path.join(HERE, "out", "term.json")))
V = R["versions"]
T_BG, T_BAR, T_INK, T_DIM = "#181818", "#1F1F1F", "#CCCCCC", "#8B8B8B"
FG = {"default": T_INK, "green": "#0DBC79", "cyan": "#11A8CD", "red": "#F14C4C", "brightred": "#F14C4C", "brightblack": "#8B8B8B",
      "brightblue": "#3B8EEA", "blue": "#2472C8", "brown": "#E5E510", "yellow": "#E5E510", "magenta": "#BC3FBC", "white": "#E5E5E5", "brightgreen": "#23D18B", "brightyellow": "#F5F543", "brightcyan": "#29B8DB"}
T_TAB = 46
REAL = " 터미널 줄은 /Users/haneul에서 실제로 친 명령의 출력 그대로예요(Node.js v26.14.0, npm 11.21.3, create-vite 9.4.0, Vite 8.4.1). 터미널 창은 그 출력으로 그린 그림이에요."
SHOT = " 브라우저 화면은 Playwright Chromium으로 실제로 띄워 찍은 그림이에요. 창 테두리는 그린 그림이에요."


def color(fg):
    if re.fullmatch(r"[0-9a-fA-F]{6}", fg or ""):
        return "#" + fg
    return FG.get(fg, T_INK)


def trim(lines):
    """Drop blank lines at both ends and fold runs of blank lines into one."""
    out = []
    for l in lines:
        if not l and (not out or not out[-1]):
            continue
        out.append(l)
    while out and not out[-1]:
        out.pop()
    return out


def LN(key, a=None, b=None, after=None):
    """Lines of a recorded screen; after="text" keeps the lines from the first one containing text.
    The demo kept npm's cache in /tmp/npm-cache-81; on a student's Mac it is ~/.npm, so the log path says that."""
    L = [[[r[0].replace("/tmp/npm-cache-81", "/Users/haneul/.npm")] + r[1:] for r in l] for l in R[key]["lines"]]
    if after:
        k = next(i for i, l in enumerate(L) if after in "".join(r[0] for r in l))
        L = L[k:]
    return trim(L[a:b])


def ltext(l):
    return "".join(r[0] for r in l)


def run_html(r):
    t, fg, bold, dim = r
    c = color(fg)
    st = f"color:{T_DIM if (dim and fg == 'default') else c};" + ("font-weight:700;" if bold else "") + ("opacity:0.75;" if dim and fg != "default" else "")
    return f'<span style="{st}">{cells(t)}</span>'


def cells(t):
    """Symbols (box lines, dots, arrows) come from a fallback font in a different width; pin each to one terminal cell."""
    out = []
    for ch in t:
        if 0x2190 <= ord(ch) <= 0x2BFF:
            out.append(f'<span style="display:inline-block;width:0.6em;text-align:center;overflow:visible">{e(ch)}</span>')
        else:
            out.append(e(ch))
    return "".join(out)


def join100(L):
    """pyte wrapped long lines at 100 columns; put them back together so the panel can wrap them at a space."""
    out = []
    for l in L:
        if out and out[-1] and len(ltext(out[-1])) == 100 and l:
            out[-1] = out[-1] + l
        else:
            out.append(list(l))
    return out


def wrap_runs(l, cols):
    """Wrap one line of runs at the last space before cols (hanging indent of 2)."""
    if len(ltext(l)) <= cols:
        return [l]
    t = ltext(l)
    cut = t.rfind(" ", 0, cols)
    if cut < cols * 0.5:
        cut = cols
    head, tail, n = [], [], 0
    for r in l:
        a, b = n, n + len(r[0])
        if b <= cut:
            head.append(r)
        elif a >= cut:
            tail.append(r)
        else:
            head.append([r[0][:cut - a]] + r[1:])
            tail.append([r[0][cut - a:]] + r[1:])
        n = b
    if tail:
        tail[0] = [tail[0][0].lstrip(" ")] + tail[0][1:]
        tail = [["  ", "default", False, False]] + tail
    return [head] + wrap_runs(tail, cols)


class TT:
    """A drawn VS Code terminal panel holding real recorded lines.
    items: ("cmd", folder, command) | ("line", runs) | ("gap",). fs shrinks so the widest line fits."""
    def __init__(self, left, top, w, items, fs=24, lh=1.45, tid=None, attrs="", h=None, prompt=True, row_attrs=None, folder="~", minfs=20):
        self.left, self.top, self.w = left, top, w
        cols = max([len(it[2]) + len(it[1]) + 3 if it[0] == "cmd" else (len(ltext(it[1])) if it[0] == "line" else 0) for it in items] + [10])
        self.fs = max(minfs, min(fs, (w - 52) / (0.6 * cols)))
        fit = int((w - 52) / (0.6 * self.fs))
        if cols > fit:   # wrap at a space, the way the terminal would at this width
            items = [x for it in items for x in ([("line", w_) for w_ in wrap_runs(it[1], fit)] if it[0] == "line" else [it])]
        self.lh = self.fs * lh
        self.items, self.tid, self.attrs, self.prompt, self.folder = items, tid, attrs, prompt, folder
        self.row_attrs = row_attrs or {}
        y = top + T_TAB + 14
        self.ys = []
        for it in items:
            self.ys.append(y)
            y += self.lh * (0.5 if it[0] == "gap" else 1)
        self.end_y = y
        self.h = h or int(y - top + (self.lh + 18 if prompt else 16))

    def find(self, sub, nth=0):
        hits = [i for i, it in enumerate(self.items) if sub in (f"{it[1]} % {it[2]}" if it[0] == "cmd" else (ltext(it[1]) if it[0] == "line" else ""))]
        return hits[nth]

    def y(self, i):
        return self.ys[i]

    def cy(self, i):
        return self.ys[i] + self.lh / 2

    def x(self, col):
        return self.left + 24 + col * 0.6 * self.fs

    def col(self, i, sub):
        """x of the first character of sub in item i."""
        it = self.items[i]
        s = (f"{it[1]} % {it[2]}" if it[0] == "cmd" else ltext(it[1]))
        return self.x(s.index(sub))

    def under(self, order, i, sub, c=OR, width=5):
        x1 = self.col(i, sub)
        return underline(order, x1, x1 + len(sub) * 0.6 * self.fs, self.y(i) + self.lh - 2, c, width)

    def boxw(self, order, i, sub, c=OR, pad=6, n=1, chars=None):
        """Box around sub on item i; n rows tall; chars widens it to the longest of those rows."""
        x1 = self.col(i, sub)
        return box(order, x1 - pad, self.y(i) - 2, (chars or len(sub)) * 0.6 * self.fs + 2 * pad, self.lh * n + 4, c, 4, 8)

    def band(self, i, n=1):
        return (self.left, self.y(i) - 4, self.w, self.lh * n + 8)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        fs, lh = self.fs, self.lh
        tabs = "".join(p(f"font-family:{SANS};font-size:16px;letter-spacing:0.5px;line-height:{T_TAB - 2}px;color:{'#E7E7E7' if t == 'TERMINAL' else '#9D9D9D'};border-bottom:{'2px solid #E7E7E7' if t == 'TERMINAL' else '2px solid transparent'};white-space:nowrap", t)
                       for t in (("PROBLEMS", "OUTPUT", "DEBUG CONSOLE", "TERMINAL", "PORTS") if self.w >= 760 else ("PROBLEMS", "OUTPUT", "TERMINAL")))
        bar = (f'<div style="height:{T_TAB}px;background:{T_BAR};border-bottom:1px solid #2B2B2B;display:flex;flex-direction:row;align-items:flex-end;gap:24px;padding:0 22px">{tabs}'
               + p(f"margin-left:auto;align-self:center;font-family:{SANS};font-size:16px;color:#9D9D9D", "zsh") + '</div>')
        body = []
        base = f"position:absolute;left:24px;font-family:{MONO};font-size:{fs:.1f}px;line-height:{lh:.1f}px;white-space:pre;color:{T_INK}"
        for i, it in enumerate(self.items):
            ra = self.row_attrs.get(i, "")
            top_ = self.ys[i] - self.top
            if it[0] == "cmd":
                txt = f'<span style="color:{T_DIM}">{e(it[1])} %</span> <span style="color:#FFFFFF;font-weight:700">{e(it[2])}</span>'
            elif it[0] == "line":
                txt = "".join(run_html(r) for r in it[1]) or "&#160;"
            else:
                continue
            body.append(p(base + f";top:{top_:.0f}px", txt, ra))
        if self.prompt:
            last = self.prompt if isinstance(self.prompt, str) else self.folder
            body.append(p(base + f";top:{self.end_y - self.top:.0f}px", f'<span style="color:{T_DIM}">{e(last)} %</span> <span style="display:inline-block;width:0.6em;height:1.1em;vertical-align:-0.2em;background:#CCCCCC"></span>'))
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{T_BG};border-radius:14px;overflow:hidden;box-shadow:0 18px 40px rgba(29,35,48,0.12)">'
                + bar + "".join(body) + '</div>')


def cmd(folder, c):
    return ("cmd", folder, c)


def lines(L):
    return [("line", l) for l in join100(L)]


def img64(name):
    return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "out", name), "rb").read()).decode()


def browser(left, top, w, url, inner, h=None, tid=None, attrs="", img_h=None):
    """A quiet browser window: three gray dots, a rounded address pill, the page under it."""
    bar = 58
    body_h = img_h if img_h is not None else int(w * 760 / 1200)
    hh = h or bar + body_h
    idt = f' id="{tid}"' if tid else ""
    dots = "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:#D3D1CB"></div>' for _ in range(3))
    head_ = (f'<div style="height:{bar}px;flex:none;background:#F1F0EC;border-bottom:1px solid #E1DED6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">{dots}'
             + p(f"margin-left:24px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;border:1px solid #E1DED6;font-family:{MONO};font-size:20px;line-height:34px;color:{SUB};padding:0 18px;white-space:nowrap;overflow:hidden", e(url)) + '</div>')
    if inner.endswith(".png"):
        inner = f'<img src="{img64(inner)}" style="display:block;width:{w}px;height:{int(w * 760 / 1200)}px">'
    return (f'<div{idt}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:#FFFFFF;border-radius:14px;overflow:hidden;border:1px solid #DAD7CF;box-shadow:0 18px 40px rgba(29,35,48,0.12);display:flex;flex-direction:column">'
            + head_ + f'<div style="position:relative;flex:1;overflow:hidden">{inner}</div></div>')


def whybox(text, order=None):
    """The "왜 이렇게 쓰나요?" line: bottom left on every deck, one sentence on what goes wrong without it."""
    at = rise(order) if order else ' data-build-in="rise"'
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:978px;max-width:1500px;height:60px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {RCT};display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 24px">'
            + p(f"font-size:24px;font-weight:900;color:{RCT};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def chip(x, y, text, c, fs=26, attrs="", mono=True, tid=None, fill=False):
    idt = f' id="{tid}"' if tid else ""
    bg, fg = (c, "#FFFFFF") if fill else ("#FFFFFF", c)
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;height:{fs * 1.7:.0f}px;padding:0 16px;border-radius:{fs * 0.4:.0f}px;border:3px solid {c};background:{bg};font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;line-height:{fs * 1.7 - 6:.0f}px;color:{fg};white-space:nowrap", text, idt + attrs)


def qcard(x, y, w, en, ko, opts, pick, order=1):
    """A question card for one create-vite prompt: the English line, what it asks, each choice, the class's pick."""
    out = [p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(en), rise(order)),
           p(f"position:absolute;left:{x}px;top:{y + 56}px;width:{w}px;font-size:34px;font-weight:900;line-height:1.35;color:{RCT};word-break:keep-all", e(ko), rise(order))]
    yy = y + 150
    for k, (name, desc) in enumerate(opts):
        mine = name == pick
        c = GR if mine else GRAY
        out.append(f'<div{rise(order + 1)}{DELAY(k * 90)} style="position:absolute;left:{x}px;top:{yy}px;width:{w}px;display:flex;flex-direction:row;gap:22px;align-items:flex-start">'
                   + p(f"flex:none;width:200px;height:56px;box-sizing:border-box;border-radius:12px;border:3px solid {c};background:{'#EAF5EE' if mine else '#FFFFFF'};font-family:{MONO};font-size:26px;font-weight:700;line-height:50px;text-align:center;color:{c}", e(name))
                   + p(f"flex:1;font-size:26px;line-height:1.45;color:{INK if mine else SUB};word-break:keep-all;padding-top:6px", desc) + '</div>')
        yy += 150
    return out
