# Drawing helpers copied from 209 (itself from 136, 130, 92 and 85): the Python highlighter, the editor box, arrows and labels.
# Run through gen.py, which sets OUT, RES and the colors.

def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade", bg="#F6F5F1"):
    return f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">'


def head(eyebrow, title, color=None):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color or RC}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:52px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def fade(order):
    return f' data-build-in="fade order {order}"'


def rise(order):
    return f' data-build-in="rise order {order}"'


def fly(order, src):
    return f' data-build-in="fly order {order}" data-from="{src}"'


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, mono=False, attrs=""):
    """A leader label '← text' centred on y. No box."""
    at = (fade(order) if order else "") + attrs
    ws = f"width:{w}px;white-space:normal;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y - size * 0.72:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.45;color:{color}", ("← " if lead else "") + text, at)


def note(x, y, w, text, color=None, size=26, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.5;color:{color or SUB};word-break:keep-all", text, attrs)


def tw(s, fs):
    """Rendered width of a code string: Hangul about one em, the rest 0.6 em (JetBrains Mono)."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in s)


def tint(order, x, y, w, h, color, alpha=0.20, r=6, dark=False):
    """A highlighter band. dark=True (terminal, editor) blends with screen, so the letters under it stay bright."""
    blend = ";mix-blend-mode:screen" if dark else ""
    c = color.lstrip("#")
    rr, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    at = fade(order) if order else ""
    return f'<div{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;border-radius:{r}px;background:rgba({rr},{g},{b},{alpha}){blend}"></div>'


def outline(order, x, y, w, h, color, width=4, r=10, attrs="", dash=False):
    at = (fade(order) if order else "") + attrs
    st = "dashed" if dash else "solid"
    return f'<div{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border:{width}px {st} {color};border-radius:{r}px"></div>'


def why(text, order=None):
    at = rise(order) if order else ""
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF6FA;border:2px solid #A9D7E6">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{RC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def arrow(x1, y1, x2, y2, color, order=None, width=5, head=18, dash=False, wipe=False):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45)
    hx2, hy2 = x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45)
    at = (WIPE(order) if wipe else fade(order)) if order else ""
    da = ' stroke-dasharray="12 10"' if dash else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/><path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')


def chip(x, y, text, color, attrs="", fs=26, mono=True, tid=None, bg="#FFFFFF"):
    idt = f' id="{tid}"' if tid else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 16px;border-radius:10px;background:{bg};border:3px solid {color};font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", text, idt + attrs)


def sat_label(x, y, text, color=None, attrs="", size=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-size:{size}px;font-weight:700;color:{color or GRAY};white-space:nowrap", e(text), attrs)


# ---------- TSX syntax colors (VS Code Dark Modern) ----------
ED_BG, ED_TAB, ED_LN = "#1F1F1F", "#181818", "#6E7681"
SY = {"kw": "#569CD6", "ctl": "#C586C0", "str": "#CE9178", "num": "#B5CEA8", "var": "#9CDCFE", "fn": "#DCDCAA", "punc": "#D4D4D4",
      "com": "#6A9955", "cls": "#4EC9B0", "tag": "#569CD6", "comp": "#4EC9B0", "attr": "#9CDCFE", "br": "#808080", "text": "#D4D4D4"}
CTL = {"import", "from", "export", "default", "return", "if", "else"}
KW = {"function", "const", "let", "true", "false", "null"}
JSRE = re.compile(r'//.*$|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|\d+|[A-Za-z_$][\w$]*|=>|\S')


def _sp(c, t):
    # spaces become &#160; here, not on the finished tag: replacing them there broke "<span style" and lost the color
    return f'<span style="color:{c}">{e(t).replace(" ", "&#160;")}</span>'


class TSX:
    """Colors TSX line by line the way VS Code does, keeping JSX state (inside a tag, in JSX text) across lines."""
    def __init__(self):
        self.mode, self.prev = "js", ""

    def line(self, s):
        out, i, n = [], 0, len(s)
        while i < n:
            ch = s[i]
            if ch == " ":
                j = i
                while j < n and s[j] == " ":
                    j += 1
                out.append("&#160;" * (j - i)); i = j; continue
            if self.mode in ("js", "text") and ch == "<" and i + 1 < n and (s[i + 1].isalpha() or s[i + 1] in "/>") and not (
                    self.mode == "js" and re.search(r"\w$", s[:i].rstrip()) and not re.search(r"\breturn$", s[:i].rstrip())):
                out.append(_sp(SY["br"], "<")); i += 1
                if i < n and s[i] == "/":
                    out.append(_sp(SY["br"], "/")); i += 1
                m = re.match(r"[A-Za-z][\w.]*", s[i:])
                if m:
                    nm = m.group(0)
                    out.append(_sp(SY["comp"] if nm[0].isupper() else SY["tag"], nm)); i += len(nm)
                self.mode = "tag"; continue
            if self.mode == "tag":
                if ch == ">":
                    out.append(_sp(SY["br"], ">")); i += 1; self.mode = "text"; continue
                if s.startswith("/>", i):
                    out.append(_sp(SY["br"], "/>")); i += 2; self.mode = "text"; continue
                if ch == '"':
                    if '"' not in s[i + 1:]:  # a line cut with … inside the attribute: the tag closes past the cut
                        out.append(_sp(SY["str"], s[i:])); i = n; self.mode = "text"; continue
                    j = s.index('"', i + 1) + 1
                    out.append(_sp(SY["str"], s[i:j])); i = j; continue
                if ch == "{":  # an attribute value in braces is JS: color it as JS up to the matching }
                    d, j = 0, i
                    while j < n:
                        d += (s[j] == "{") - (s[j] == "}")
                        if d == 0:
                            break
                        j += 1
                    inner = TSX()
                    out.append(_sp(SY["kw"], "{") + inner.line(s[i + 1:j]) + (_sp(SY["kw"], "}") if j < n else "")); i = j + 1; continue
                m = re.match(r"[A-Za-z][\w-]*", s[i:])
                if m:
                    out.append(_sp(SY["attr"], m.group(0))); i += len(m.group(0)); continue
                out.append(_sp(SY["punc"], ch)); i += 1; continue
            if self.mode == "text":
                rest = s[i:]
                if rest[:1] in (")", "}", ";"):
                    self.mode = "js"; continue
                j = i
                while j < n and s[j] not in "<{":
                    j += 1
                out.append(_sp(SY["text"], s[i:j])); i = j
                if j < n and s[j] == "{":
                    out.append(_sp(SY["kw"], "{")); i += 1
                continue
            m = JSRE.match(s, i)
            t = m.group(0)
            if t.startswith("//"):
                c = SY["com"]
            elif t[0] in "\"'":
                c = SY["str"]
            elif t[0].isdigit():
                c = SY["num"]
            elif t in CTL:
                c = SY["ctl"]
            elif t in KW:
                c = SY["kw"]
            elif re.match(r"[A-Za-z_$]", t):
                c = SY["fn"] if (t[0].isupper() or s[m.end():].lstrip().startswith("(")) else SY["var"]
            else:
                c = SY["punc"]
            out.append(_sp(c, t)); self.prev = t; i = m.end()
        return "".join(out)


def tsx_lines(lines):
    t = TSX()
    return [t.line(l) for l in lines]



# ---------- Python and SQL colors (VS Code Dark Modern) ----------
PY_CTL = {"import", "from", "return", "if", "elif", "else", "raise", "try", "except", "with", "as", "yield", "for", "while", "pass"}
PY_KW = {"def", "class", "None", "True", "False", "is", "not", "in", "and", "or", "lambda"}
PYRE = re.compile(r'#.*$|[rRbBfF]{0,2}"""|[fF]?"(?:[^"\\]|\\.)*"|[fF]?\'(?:[^\'\\]|\\.)*\'|\d+|@?[A-Za-z_][\w.]*|\S')


def _py_str(t, fstr):
    """A string; inside an f-string, {name} is code: braces blue, the name light blue."""
    if not fstr:
        return _sp(SY["str"], t)
    out, k = [], 0
    for m in re.finditer(r"\{([^{}]*)\}", t):
        out.append(_sp(SY["str"], t[k:m.start()]))
        out.append(_sp(SY["kw"], "{") + _sp("#4FC1FF" if m.group(1).isupper() else SY["var"], m.group(1)) + _sp(SY["kw"], "}"))
        k = m.end()
    out.append(_sp(SY["str"], t[k:]))
    return "".join(out)


class PY:
    """Colors Python line by line, keeping triple-quoted strings (the SQL in main.py) across lines."""
    def __init__(self):
        self.tri = None   # None, or True/False for an open f-string / plain triple-quoted string

    def line(self, s):
        out, i, n = [], 0, len(s)
        if self.tri is not None:
            j = s.find('"""')
            if j < 0:
                return _py_str(s, self.tri)
            out.append(_py_str(s[:j + 3], self.tri))
            i, self.tri = j + 3, None
        prev = ""
        while i < n:
            if s[i] == " ":
                j = i
                while j < n and s[j] == " ":
                    j += 1
                out.append("&#160;" * (j - i)); i = j; continue
            m = PYRE.match(s, i)
            t = m.group(0)
            if t.startswith("#"):
                out.append(_sp(SY["com"], t)); i = n; continue
            if t.endswith('"""'):
                pre = t[:-3]
                f = "f" in pre.lower()
                rest = s[m.end():]
                j = rest.find('"""')
                if pre:
                    out.append(_sp(SY["kw"], pre))
                if j < 0:
                    out.append(_py_str('"""' + rest, f)); self.tri = f; i = n; continue
                out.append(_py_str('"""' + rest[:j + 3], f)); i = m.end() + j + 3; continue
            if t[0] in "\"'" or (len(t) > 1 and t[0] in "fF" and t[1] in "\"'"):
                if t[0] in "fF":
                    out.append(_sp(SY["kw"], t[0]) + _py_str(t[1:], True))
                else:
                    out.append(_py_str(t, False))
                i = m.end(); continue
            if t[0].isdigit():
                c = SY["num"]
            elif t.startswith("@"):
                c = SY["fn"]
            elif t in PY_CTL:
                c = SY["ctl"]
            elif t in PY_KW:
                c = SY["kw"]
            elif re.match(r"[A-Za-z_]", t):
                parts = t.split(".")
                after = s[m.end():].lstrip()
                if prev in ("def",) or after.startswith("("):
                    if len(parts) > 1:
                        out.append(_sp(SY["var"], ".".join(parts[:-1]) + ".") if not parts[0][0].isupper() else _sp(SY["cls"], ".".join(parts[:-1]) + "."))
                    last = parts[-1]
                    out.append(_sp(SY["cls"] if last[0].isupper() else SY["fn"], last)); prev = t; i = m.end(); continue
                if len(parts) > 1 and parts[-1][:1].isupper():
                    out.append(_sp(SY["var"], ".".join(parts[:-1]) + ".") + _sp(SY["cls"], parts[-1])); prev = t; i = m.end(); continue
                if prev == "class" or t in ("int", "str", "bool", "list", "dict") or (t[0].isupper() and not t.isupper()):
                    c = SY["cls"]
                elif t.isupper() and len(t) > 1:
                    c = "#4FC1FF"
                else:
                    c = SY["var"]
            else:
                c = SY["punc"]
            out.append(_sp(c, t)); prev = t; i = m.end()
        return "".join(out)


def py_lines(lines):
    t = PY()
    return [t.line(l) for l in lines]


SQL_KW = {"DROP", "TABLE", "IF", "EXISTS", "CREATE", "INTEGER", "GENERATED", "ALWAYS", "AS", "IDENTITY", "PRIMARY", "KEY", "TEXT", "NOT", "NULL",
          "CHECK", "BOOLEAN", "DEFAULT", "REFERENCES", "BETWEEN", "AND", "INSERT", "INTO", "VALUES", "FALSE", "TRUE", "SELECT", "FROM",
          "WHERE", "ORDER", "BY", "UPDATE", "SET", "DELETE", "RETURNING"}
SQLRE = re.compile(r"--.*$|'(?:[^']|'')*'|\d+|[A-Za-z_]\w*|\S")


def sql_lines(lines):
    out = []
    for s in lines:
        row, i = [], 0
        while i < len(s):
            if s[i] == " ":
                j = i
                while j < len(s) and s[j] == " ":
                    j += 1
                row.append("&#160;" * (j - i)); i = j; continue
            m = SQLRE.match(s, i)
            t = m.group(0)
            if t.startswith("--"):
                c = SY["com"]
            elif t[0] == "'":
                c = SY["str"]
            elif t[0].isdigit():
                c = SY["num"]
            elif t.upper() in SQL_KW:
                c = SY["kw"]
            elif re.match(r"[A-Za-z_]", t):
                c = SY["var"]
            else:
                c = SY["punc"]
            row.append(_sp(c, t)); i = m.end()
        out.append("".join(row))
    return out


def md_lines(lines):
    """Markdown: headings blue, `code` orange, the rest plain."""
    return [_sp(SY["kw"], l) if l.startswith("#") else "".join(_sp(SY["str"] if t.startswith("`") else SY["punc"], t) for t in re.split(r"(`[^`]*`)", l) if t) for l in lines]


def json_lines(lines):
    """JSON: keys light blue, strings orange."""
    out = []
    for l in lines:
        row = ""
        for t in re.split(r'("(?:[^"\\]|\\.)*"(?:\s*:)?)', l):
            if t:
                row += _sp(SY["punc"] if not t.startswith('"') else SY["var"] if t.endswith(":") else SY["str"], t)
        out.append(row)
    return out


def side_pads(line, k, n, free, tight):
    """Room left and right of a boxed word: `free` next to a space or the line's end, `tight` next to another letter."""
    return (free if k == 0 or line[k - 1] == " " else tight), (free if k + n >= len(line) or line[k + n] == " " else tight)


ED_TABH, ED_PAD = 54, 18


class Ed:
    """A VS Code editor box; remembers its geometry so overlays can be placed on line i.
    squig = {line index: word}: a red wavy underline under the first such word on that line (VS Code's error mark)."""
    def __init__(self, left, top, w, lines, fname="App.tsx", fs=24, start=1, tid=None, attrs="", lh=1.5, h=None, folder="my-cafe",
                 unsaved=False, squig=None, extra_tabs=(), path=None, min_fs=15, clip=False, lang="TSX", nums=None):
        # shrink the font until the longest line fits (VS Code would cut it at the edge)
        while fs > min_fs:
            gut = int(fs * 0.6 * max(2, len(str(start + len(lines) - 1))) + 40)
            if max((tw(l, fs) for l in lines), default=0) + gut + 28 <= w:
                break
            fs -= 1
        if clip:  # a line still too long ends in … (the editor would cut it at the edge; the rest is the same code)
            room = w - int(fs * 0.6 * max(2, len(str(start + len(lines) - 1))) + 40) - 28
            cut = []
            for l in lines:
                if tw(l, fs) > room:
                    while l and tw(l + "…", fs) > room:
                        l = l[:-1]
                    l = l.rstrip() + "…"
                cut.append(l)
            lines = cut
        self.left, self.top, self.w, self.lines, self.fs, self.start, self.lh = left, top, w, lines, fs, start, lh
        self.gut = int(fs * 0.6 * max(2, len(str(start + len(lines) - 1))) + 40)
        self.h = h or int(ED_TABH + 2 * ED_PAD + len(lines) * fs * lh)
        self.tid, self.attrs, self.fname, self.folder, self.unsaved = tid, attrs, fname, folder, unsaved
        self.squig, self.extra_tabs, self.path, self.lang = squig or {}, extra_tabs, path, lang
        self.nums = nums   # line numbers to print when the lines are not next to each other in the file

    def ly(self, i):
        return self.top + ED_TABH + ED_PAD + i * self.fs * self.lh

    def cy(self, i):
        return self.ly(i) + self.fs * self.lh / 2

    def cx(self, i, prefix):
        return self.left + self.gut + tw(prefix, self.fs)

    def end(self, i):
        return self.cx(i, self.lines[i])

    def band(self, i, n=1):
        return (self.left + self.gut - 8, self.ly(i), self.w - self.gut, n * self.fs * self.lh)

    def lsp(self, order, i, n=1, bar=None):
        return lspot(order, self.left, self.top + ED_TABH, self.w, self.h - ED_TABH, self.ly(i), n * self.fs * self.lh, ED_BG, bar or RC)

    def tint(self, order, i, n=1, color=None, alpha=0.22):
        x, y, w, h = self.band(i, n)
        return tint(order, x, y, w, h, color or OR, alpha, dark=True)

    def find(self, needle, nth=0):
        hits = [k for k, l in enumerate(self.lines) if needle in l]
        return hits[nth]

    def word(self, i, w):
        """(x, y, w, h) of a word on line i."""
        x = self.cx(i, self.lines[i][:self.lines[i].index(w)])
        return x, self.ly(i), tw(w, self.fs), self.fs * self.lh

    def under(self, order, i, w, color=OR, width=5):
        x, y, ww, h = self.word(i, w)
        return underline(order, x, x + ww, y + h - 4, color, width)

    def boxw(self, order, i, w, color=RED, pad=3):
        x, y, ww, h = self.word(i, w)
        l, r = side_pads(self.lines[i], self.lines[i].index(w), len(w), pad + 1, 0)
        return box(order, x - l, y + 3, ww + l + r, h - 6, color, 4, 8)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lh = self.fs * self.lh
        rows = []
        syn = py_lines(self.lines) if self.lang == "PY" else (sql_lines(self.lines) if self.lang == "SQL" else md_lines(self.lines) if self.lang == "MD" else json_lines(self.lines) if self.lang == "JSON" else [_sp(SY["str"], l) for l in self.lines])
        for k, l in enumerate(self.lines):
            body = syn[k] if l else "&#160;"
            if k in self.squig:
                wd = e(self.squig[k])
                body = re.sub(r"(>[^<]*?)(" + re.escape(wd.replace(" ", "&#160;")) + ")", lambda m: m.group(1) + f'<span style="text-decoration:underline wavy #F14C4C;text-decoration-skip-ink:none;text-underline-offset:6px">{m.group(2)}</span>', body, count=1)
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">'
                        + p(f"width:{self.gut}px;flex:none;padding-right:14px;box-sizing:border-box;text-align:right;font-family:{MONO};font-size:{self.fs * 0.8:.0f}px;color:{ED_LN}", str(self.nums[k] if self.nums else self.start + k))
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{SY['punc']}", body) + '</div>')
        dot = '<div style="width:14px;height:14px;border-radius:50%;background:#FFFFFF;margin-left:6px"></div>' if self.unsaved else ""
        err = any(True for _ in self.squig)
        tabs = (f'<div style="height:{ED_TABH - 8}px;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
                + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3E9FD6", self.lang)
                + p(f"font-family:{SANS};font-size:22px;white-space:nowrap;color:{'#F14C4C' if err else '#FFFFFF'}", e(self.fname)) + dot + '</div>')
        for t in self.extra_tabs:
            tabs += (f'<div style="height:{ED_TABH - 8}px;padding:0 22px;display:flex;align-items:center;gap:10px">'
                     + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3E9FD6;opacity:.6", "TSX")
                     + p(f"font-family:{SANS};font-size:22px;color:#8B949E", e(t)) + '</div>')
        tab = (f'<div style="height:{ED_TABH}px;flex:none;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">' + tabs
               + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E;white-space:nowrap", e(self.path or self.folder)) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{ED_BG};border-radius:16px;overflow:hidden;display:flex;flex-direction:column">'
                + tab + f'<div style="padding:{ED_PAD}px 0;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def hover(x, y, w, msg, code, order=None, fs=21, attrs=""):
    """VS Code's error hover: message lines, then 'ts(1234)' in gray."""
    at = (rise(order) if order else "") + attrs
    lines = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;color:#CCCCCC;white-space:pre-wrap;word-break:break-word", e(l)) for l in msg.split("\n"))
    return (f'<div{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding:16px 20px;border-radius:8px;background:#252526;border:2px solid #454545;box-shadow:0 8px 24px rgba(0,0,0,.35)">'
            + lines + p(f"margin-top:6px;font-family:{MONO};font-size:{fs - 2}px;color:#8B949E", e(code)) + '</div>')


def tsc_msg(state, file_hint=None, nth=0):
    """(message, code) of one tsc line for a state, with the project's absolute path cut the way VS Code shows it short."""
    out = RES["states"][state]["tsc"]
    items = re.split(r"\n(?=src/)", out)
    if file_hint:
        items = [x for x in items if x.startswith(file_hint)]
    it = items[nth]
    m = re.match(r"(src/\S+)\((\d+),(\d+)\): error (TS\d+): (.*)", it, re.S)
    return m.group(5), f"ts({m.group(4)[2:]})", m.group(1), int(m.group(2)), int(m.group(3))


# ---------- VS Code explorer ----------
def explorer(x, y, w, items, fs=24, title="MY-CAFE", attrs="", tid=None, rowh=None):
    """items: (depth, name, kind 'dir'|'open'|'tsx'|'file', color or None, attrs). Returns (html, row y centers)."""
    rh = rowh or int(fs * 1.75)
    idt = f' id="{tid}"' if tid else ""
    rows, ys = [], []
    for k, it in enumerate(items):
        d, name, kind, col, a = (list(it) + [None, ""])[:5]
        yy = y + 52 + k * rh
        ys.append(yy + rh / 2)
        icon = {"dir": "›", "open": "⌄", "tsx": "TSX", "file": "·"}[kind]
        icol = "#C5C5C5" if kind in ("dir", "open") else ("#3E9FD6" if kind == "tsx" else "#8B949E")
        bg = f"background:rgba({int(col[1:3],16)},{int(col[3:5],16)},{int(col[5:7],16)},0.28);" if col else ""
        rows.append(f'<div{a or ""} style="position:absolute;left:0;top:{52 + k * rh}px;width:{w}px;height:{rh}px;{bg}display:flex;flex-direction:row;align-items:center;gap:10px;padding-left:{18 + d * 26}px;box-sizing:border-box">'
                    + p(f"width:{40 if kind == 'tsx' else 22}px;flex:none;font-family:{SANS};font-size:{16 if kind == 'tsx' else fs}px;font-weight:900;color:{icol};text-align:center", icon)
                    + p(f"font-family:{SANS};font-size:{fs}px;color:{'#FFFFFF' if col else '#CCCCCC'};font-weight:{700 if col else 400};white-space:nowrap", e(name)) + '</div>')
    h = 52 + len(items) * rh + 14
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#181818;border-radius:14px;overflow:hidden">'
            + p(f"position:absolute;left:20px;top:12px;font-family:{SANS};font-size:18px;font-weight:700;letter-spacing:1px;color:#BBBBBB", e(title))
            + "".join(rows) + '</div>'), ys, h


# ---------- browser and screenshots ----------
BAR = 56


def content_h(shot):
    im = Image.open(os.path.join(SHOTS, shot)).convert("RGB")
    w, h = im.size
    px = im.load()
    bg = px[4, h - 4]
    for yy in range(h - 1, 0, -1):
        if any(sum(abs(a - b) for a, b in zip(px[xx, yy], bg)) > 30 for xx in range(0, w, 3)):
            return yy / 2
    return 60


def img_uri(path, crop=None):
    im = Image.open(path)
    if crop:
        if crop[3] > im.size[1]:
            # the page is shorter than the crop: fill below with the page's own bottom colour, not black
            pad = Image.new(im.mode, (im.size[0], crop[3]), im.getpixel((2, im.size[1] - 1)))
            pad.paste(im, (0, 0))
            im = pad
        im = im.crop(crop)
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


class Browser:
    """A browser window with its address bar and a real Chromium screenshot (560 css px wide) scaled to w.
    pt(x, y) maps a point of the page (css px) onto the slide."""
    def __init__(self, left, top, w, state, url="localhost:5173", h_css=None, tid=None, attrs="", y0=0, img_attrs=""):
        self.left, self.top, self.w, self.state, self.url, self.y0 = left, top, w, state, url, y0
        self.h_css = h_css or (content_h(state + ".png") + 32 - y0)
        self.s = w / 560
        self.h = int(BAR + self.h_css * self.s)
        self.tid, self.attrs, self.img_attrs = tid, attrs, img_attrs

    def pt(self, x, y):
        return self.left + x * self.s, self.top + BAR + (y - self.y0) * self.s

    def rect(self, r, pad=6):
        x, y = self.pt(r[0], r[1])
        return x - pad, y - pad, r[2] * self.s + 2 * pad, r[3] * self.s + 2 * pad

    def vis(self, r):
        """True when the element r (css px) lies wholly inside the cropped screenshot."""
        return r[1] >= self.y0 and r[1] + r[3] <= self.y0 + self.h_css

    def img(self, state=None, attrs=""):
        st = state or self.state
        uri = img_uri(os.path.join(SHOTS, st + ".png"), (0, int(self.y0 * 2), 1120, int((self.y0 + self.h_css) * 2)))
        return f'<img{attrs} src="{uri}" style="position:absolute;left:0;top:{BAR}px;width:{self.w}px;height:{self.h - BAR}px">'

    def html(self, extra=""):
        idt = f' id="{self.tid}"' if self.tid else ""
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + '</div>' + self.img(attrs=self.img_attrs) + extra + '</div>')


def overlay_crop(state):
    """The red card of Vite's error screen, cut out of the 1100 x 700 screenshot."""
    path = os.path.join(SHOTS, state + "-overlay.png")
    im = Image.open(path).convert("RGB")
    px = im.load()
    W_, H_ = im.size
    bg = px[10, H_ - 10]
    top = next(yy for yy in range(H_) if px[W_ // 2, yy] != bg)
    bot = next(yy for yy in range(H_ - 1, 0, -1) if px[W_ // 2, yy] != bg)
    left = next(xx for xx in range(W_) if px[xx, H_ // 3] != bg)
    right = next(xx for xx in range(W_ - 1, 0, -1) if px[xx, H_ // 3] != bg)
    return path, (left, top, right + 1, bot + 1)


def vite_overlay(x, y, w, state, attrs=""):
    path, box_ = overlay_crop(state)
    cw, ch = box_[2] - box_[0], box_[3] - box_[1]
    h = int(w * ch / cw)
    return h, f'<img{attrs} src="{img_uri(path, box_)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:10px;box-shadow:0 18px 40px rgba(29,35,48,0.18)">'


# ---------- DevTools Console (light) ----------
def console(x, y, w, rows, fs=21, attrs=""):
    """rows: ('error'|'info', text, source). Drawn like Chrome's Console tab."""
    out = []
    for kind, text, src in rows:
        bg, col, bd = ("#FCEBEB", "#C5221F", "#F5C6C6") if kind == "error" else ("#FFFFFF", "#1F1F1F", "#E8EAED")
        ic = '<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none">✕</span>' if kind == "error" else ""
        out.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;padding:10px 18px;background:{bg};border-bottom:1px solid {bd}">{ic}'
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{col};word-break:break-word", e(text))
                   + (p(f"flex:none;margin-left:16px;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368;text-decoration:underline", e(src)) if src else "") + '</div>')
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Console' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Console' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Sources"))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>' + "".join(out) + '</div>')


def light(code):
    """TSX colors for a light card (tables, cheatsheet)."""
    s = "<br>".join(tsx_lines(code.split("\n")))
    for a, b in (("#D4D4D4", INK), ("#9CDCFE", "#001080"), ("#CE9178", "#A31515"), ("#B5CEA8", "#098658"), ("#DCDCAA", "#795E26"),
                 ("#569CD6", "#0000FF"), ("#C586C0", "#AF00DB"), ("#4EC9B0", "#267F99"), ("#808080", "#800000")):
        s = s.replace("color:" + a, "color:" + b)
    return s


# ---------- terminal window ----------
TERM_BG = "#1E1E1E"
TERM_COL = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341"}


def term(x, y, w, lines, fs=22, title="터미널", attrs="", tid=None):
    """lines: (kind, text). kind cmd gets a gray '$ ' in front. Returns (html, height, line-center function)."""
    lh = fs * 1.5
    h = int(52 + 16 + len(lines) * lh + 18)
    idt = f' id="{tid}"' if tid else ""
    rows = []
    for k, (kind, text) in enumerate(lines):
        pre = p(f"font-family:{MONO};font-size:{fs}px;color:#8B949E;white-space:pre", "$&#160;") if kind == "cmd" else ""
        rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                    + p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TERM_COL[kind]}", e(text).replace(" ", "&#160;")) + "</div>")
    html_ = (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
             f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
             + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
             + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB", e(title)) + '</div>'
             + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')
    return html_, h, (lambda i: y + 52 + 16 + i * lh + lh / 2)
