"""Generates the commit-graph scenes for the conflict and Pull Request deck.

The story goes on from 03-git-branch: same repository, same hashes, same colours.

One idea per scene: a sentence title, the command in a terminal that is only as wide as its lines,
and the commit graph as the hero (nodes, edges, branch name tags, HEAD) drawn large on the slide
itself, with no panel behind it. What changed gets one short label with a leader line (NOTE table),
in place of a caption under the picture. Elements keep the same id across scenes so the magic
transition animates only what the command changed. Design rules: tools/DESIGN.md (Stageshow).
Terminal output was captured from git 2.43 (see README).
Usage: python3 tools/gen_branch.py slides
"""
import html, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import cursor, cursor_off, box, pulse, DELAY  # noqa: E402

OUT = sys.argv[1]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"

LANE = {"up": 640, "main": 820}           # node centre y
X0, STEP = 240, 226                       # node centre x of the first visible column
R = 36                                    # node radius
TAG_FS, TAG_H, TAG_GAP = 30, 44, 10       # branch name tags: font size, height, gap between stacked tags
ANCH = {}                                 # element boxes (x, y, w, h) of the scene being drawn, for NOTE

COL = {  # branch colours: (node/tag fill, light edge)
    "main": ("#2459C9", "#9DB8F2"),
    "green": ("#1F8A4C", "#9ED3B4"),
    "orange": ("#B26A00", "#E4C08A"),
    "gray": ("#7A8394", "#C3C8D2"),
}
TAG_KIND = {
    "main": "background:#2459C9;color:#FFFFFF",
    "green": "background:#1F8A4C;color:#FFFFFF",
    "orange": "background:#B26A00;color:#FFFFFF",
    "origin": "background:#E7DEFC;color:#4A2FA8;border:2px solid #8E6FEA",
}
TERM_COLORS = {"$": "#F2C46D", "o": "#D8DEE9", "g": "#7FD18B", "r": "#F28B82"}


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def cx(col, off):
    return X0 + (col - off) * STEP


def tag_w(text):
    return round(len(text) * TAG_FS * 0.6 + 36)


TERM_TOP, TERM_PAD, TERM_GAP = 196, 22, 4
CMD_SIZE, OUT_SIZE = 30, 24


def text_w(t, size):
    """Rough ink width of a terminal line: Latin letters are 0.6 em in JetBrains Mono, Hangul about 1 em."""
    return sum(size if ord(ch) > 0x2E80 else size * 0.6 for ch in t)


def scene(sec_id, eyebrow, title, term=None, caption="", transition="magic", eyebrow_color="#2459C9", hot=None, err=None, static=True, start=0):
    """term: list of (kind, text); kind "$" is a command, others are output colours.
    The terminal is on screen from the start (no typing: fewer clicks). One click draws the label for what
    changed, together with the red box when err (index of a terminal line) is set.
    static=False brings commands in one by one, kept for a scene that needs it."""
    o = [f'<section id="{sec_id}" data-transition="{transition}" style="background:#F6F5F1;color:#1D2330;font-family:{SANS};padding:96px;display:flex;flex-direction:column">']
    o.append(p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{eyebrow_color}", e(eyebrow), ' id="eyebrow"'))
    o.append(f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:#1D2330">{title}</h2>')
    n, prev = start, None
    err = ERR.get(sec_id) if err is None else err
    scene.lines = []
    if term:
        tw_ = max(text_w(("$ " if k == "$" else "") + t.replace("\t", "    "), CMD_SIZE if k == "$" else OUT_SIZE) for k, t in term)
        o.append(f'<div id="term" style="position:absolute;left:96px;top:{TERM_TOP}px;width:{min(1728, max(640, round(tw_ + 96)))}px;background:#1B2029;border-radius:20px;padding:{TERM_PAD}px 32px;display:flex;flex-direction:column;gap:{TERM_GAP}px;font-family:{MONO}">')
        y = TERM_TOP + TERM_PAD
        for kind, text in term:
            t = e(text).replace("\t", "&#160;" * 4)
            lead = len(t) - len(t.lstrip(" "))
            t = "&#160;" * lead + t.lstrip(" ")
            size = CMD_SIZE if kind == "$" else OUT_SIZE
            at = ""
            if not static:
                if kind == "$":
                    n += 1
                    at = f' data-build-in="fade order {n}"'
                else:
                    if prev == "$" or n == 0:
                        n += 1
                    at = f' data-build-in="fade order {n}"'
            prev = kind
            raw = ("$ " if kind == "$" else "") + text.replace("\t", "    ")
            scene.lines.append((128, y, text_w(raw, size), size * 1.35))
            y += size * 1.35 + TERM_GAP
            if kind == "$":
                o.append(p(f"font-size:{size}px;font-weight:700;line-height:1.35;white-space:nowrap;color:{TERM_COLORS['$']}", "$ " + t, at))
            else:
                o.append(p(f"font-size:{size}px;line-height:1.35;white-space:nowrap;color:{TERM_COLORS[kind]}", t, at))
        o.append('</div>')
    if err is not None:
        n += 1
        x, y, w, h = scene.lines[err]
        o.append(box(n, round(x - 10), round(y - 2), round(w + 20), round(h + 4), "#A33131"))
    scene.next = n if err is not None else n + 1   # the red box and the label come in on the same click
    ANCH.clear()
    scene.last = n
    return o


def graph(nodes, edges, tags, head=None, off=0, ghost_edges=()):
    """nodes: {hash: (col, lane, colour, kind)}  kind: n | merge | ghost (not made yet) | far (only on GitHub)
    edges: [(from_hash, to_hash)]   tags: [(name, hash, kind)] stacked in list order per node
    head: name of the tag HEAD points at
    With no commit on the upper row the graph sits in the middle of the free space; when a branch gets
    its own commit the main row moves down to make room (the magic transition carries it)."""
    o = []
    two = any(v[1] == "up" for v in nodes.values())
    LANE.update({"up": 600, "main": 780} if two else {"up": 520, "main": 680})
    if off:
        y = LANE["main"]
        o.append(f'<div id="e-past" style="position:absolute;left:112px;top:{y - 3}px;width:{X0 - R - 128}px;height:6px;border-top:6px dotted #C3C8D2"></div>')
    for a, b in edges:
        ca, la, colour_a, _ = nodes[a]
        cb, lb, colour_b, kb = nodes[b]
        x1, y1, x2, y2 = cx(ca, off), LANE[la], cx(cb, off), LANE[lb]
        light = COL[colour_a if (lb == "main" and la != "main") else colour_b][1]
        dashed = (a, b) in ghost_edges or kb in ("ghost", "far", "gone")
        if y1 == y2:
            st = f"border-top:6px dashed {light}" if dashed else f"background:{light}"
            o.append(f'<div id="e-{a}-{b}" style="position:absolute;left:{x1 + R}px;top:{y1 - 3}px;width:{x2 - x1 - 2 * R}px;height:6px;{st}"></div>')
        else:
            dash = ";border-style:dashed" if dashed else ""
            o.append(f'<x-connector id="e-{a}-{b}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="color:{light};border-width:6px{dash}"></x-connector>')
    for h, (col, lane, colour, kind) in nodes.items():
        x, y = cx(col, off), LANE[lane]
        fill = COL[colour][0]
        st = {"merge": f"background:#FFFFFF;border:9px solid {fill}",
              "ghost": f"background:#FDFCF9;border:5px dashed {fill}",
              "far": f"background:#FDFCF9;border:5px dashed {fill}",
              "gone": "background:#FDFCF9;border:5px dashed #C3C8D2"}.get(kind, f"background:{fill};border:4px solid {fill}")
        o.append(f'<div id="n-{h}" style="position:absolute;left:{x - R}px;top:{y - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;{st}"></div>')
        label = "?" if kind == "ghost" else h
        hc = "#6A7180" if kind in ("ghost", "far", "gone") else "#1D2330"
        o.append(p(f"position:absolute;left:{x - 80}px;top:{y + R + 4}px;width:160px;font-family:{MONO};font-size:28px;font-weight:700;line-height:1.2;text-align:center;color:{hc}", e(label), f' id="h-{h}"'))
        ANCH["n:" + h] = (x - R, y - R, 2 * R, 2 * R)
    stack = {}
    for name, h, kind, *pos in tags:
        col, lane, _, _ = nodes[h]
        if pos:                               # explicit (row, dx) when three tags share one commit
            i, dx = pos
        else:
            i, dx = stack.get(h, 0), 0
            stack[h] = i + 1
        x = cx(col, off) + dx
        w = tag_w(name)
        top = (LANE[lane] + R + 48 + i * (TAG_H + TAG_GAP)) if lane == "main" else (LANE[lane] - R - 16 - TAG_H - i * (TAG_H + TAG_GAP))
        tid = "t-" + name.replace("/", "-")
        o.append(p(f"position:absolute;left:{x - w // 2}px;top:{top}px;width:{w}px;height:{TAG_H}px;font-family:{MONO};font-size:{TAG_FS}px;font-weight:700;line-height:{TAG_H}px;text-align:center;border-radius:8px;{TAG_KIND[kind]}", e(name), f' id="{tid}"'))
        ANCH["t:" + name] = (x - w // 2, top, w, TAG_H)
        if name == head:
            hw = tag_w("◀ HEAD")
            o.append(p(f"position:absolute;left:{x - w // 2 + w + 10}px;top:{top}px;width:{hw}px;height:{TAG_H}px;font-family:{MONO};font-size:{TAG_FS}px;font-weight:700;line-height:{TAG_H}px;text-align:center;border-radius:8px;background:#1D2330;color:#F6F5F1", "◀ HEAD", ' id="t-head"'))
            ANCH["t:HEAD"] = (x - w // 2 + w + 10, top, hw, TAG_H)
    return o


def card(title, lines, top=TERM_TOP):
    """The file as it is now, in the right column beside the terminal. lines: [(text, colour_key)]  g = changed line."""
    c = {"o": "#1D2330", "g": "#1A7340", "b": "#1E3F8F", "x": "#9AA0AB"}
    bg = {"g": "#DDF2E5", "b": "#DCE7FB"}
    o = [f'<div id="card" style="position:absolute;left:1364px;top:{top}px;width:460px;background:#FFFFFF;border:2px solid #E1DED6;border-radius:18px;padding:24px 28px;display:flex;flex-direction:column;gap:10px">']
    o.append(p("font-size:26px;font-weight:700;color:#4A5262", e(title)))
    for text, k in lines:
        extra = f";background:{bg[k]};border-radius:6px;padding:0 10px;margin:0 -10px" if k in bg else ""
        deco = ";text-decoration:line-through" if k == "x" else ""
        o.append(p(f"font-family:{MONO};font-size:30px;line-height:1.4;white-space:nowrap;color:{c[k]}{extra}{deco}", e(text)))
    ANCH["card"] = (1364, top, 460, 24 * 2 + 36 + len(lines) * 52)
    o.append('</div>')
    return o


NOTE_FS = 32


def note(sec_id):
    """One short label beside what changed, tied to it by a leader line that is drawn on like a pen,
    after the command. NOTE[sec_id] = (text, anchor key in ANCH, side r/l/u/d)."""
    if sec_id not in NOTE:
        return []
    text, key, side = NOTE[sec_id][:3]
    k = scene.next
    ax, ay, aw, ah = ANCH[key]
    lines = text.count("<br>") + 1
    nh = round(NOTE_FS * 1.35 * lines)
    nw = round(max(text_w(t, NOTE_FS) for t in text.split("<br>"))) + 8
    gap, run = 10, 56
    if side == "r" and ax + aw + gap + run + 14 + nw > 1824:
        side = "ur"                           # no room on the right: above, reading rightwards from the leader
    if side == "r":
        x1, y1 = ax + aw + gap, ay + ah / 2
        x2, y2 = x1 + run, y1
        nx, ny = x2 + 14, y1 - nh / 2
    elif side == "l":
        x1, y1 = ax - gap, ay + ah / 2
        x2, y2 = x1 - run, y1
        nx, ny = x2 - 14 - nw, y1 - nh / 2
    elif side == "ur":                        # left edge just left of the leader, so it clears the column to the left
        x1, y1 = ax + aw / 2, ay - gap
        x2, y2 = x1, y1 - run
        nx, ny = x1 - 30, y2 - 10 - nh
    elif side == "u":
        x1, y1 = ax + aw / 2, ay - gap
        x2, y2 = x1, y1 - run
        nx, ny = x1 - nw / 2, y2 - 10 - nh
    else:
        x1, y1 = ax + aw / 2, ay + ah + gap
        x2, y2 = x1, y1 + run
        nx, ny = x1 - nw / 2, y2 + 10
    if len(NOTE[sec_id]) > 3:                 # optional nudge of the label (dx, dy) to clear a neighbour
        nx, ny = nx + NOTE[sec_id][3][0], ny + NOTE[sec_id][3][1]
    nx = max(96, min(1824 - nw, nx))
    ink = "#4A5262"
    return [f'<svg data-build-in="draw order {k}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<g fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"><path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/></g>'
            f'</svg>',
            f'<svg data-build-in="fade order {k}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="6" fill="{ink}"/></svg>',
            p(f"position:absolute;left:{nx:.0f}px;top:{ny:.0f}px;width:{nw}px;font-size:{NOTE_FS}px;font-weight:700;line-height:1.35;white-space:nowrap;color:#1D2330",
              text, f' id="note" data-build-in="fade order {k}"{DELAY(150)}')] + \
        ([pulse(k, "n-" + key[2:])] if sec_id in PULSE else [])


# The new merge commits get a tap with their label (pulse: at most 4 a deck).
PULSE = {"c4-resolve", "p2-merged"}


# The player shows the first sentence of a note in bold, so each note starts with the slide's point.
LEAD = {'c1-korean': '충돌을 보려고 feature/login-title에서 login.md 첫 줄을 바꿔요.', 'c4-resolve': '남길 내용으로 고치고 add, commit하면 충돌이 풀려요.', 'p0-branch': '팀에서는 새 작업마다 브랜치를 만들고 GitHub에 올려 PR로 합쳐요.', 'p1-push': 'git push origin 브랜치이름으로 브랜치째 GitHub에 올려요.', 'p2-merged': 'GitHub에서 합친 merge 커밋은 아직 GitHub에만 있어요.'}


def write(sec_id, parts, notes):
    if sec_id in LEAD:
        notes = LEAD[sec_id] + " " + notes
    parts = parts + note(sec_id)
    with open(os.path.join(OUT, f"{sec_id}.html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


# The label for what changed: (text, anchor, side[, (dx, dy)]). Anchors: n:<hash>, t:<branch name>, t:HEAD, card, zones.
_RZ, _P, _Q = "a4c0a4f", "4776218", "0e04baf"
NOTE = {"start": ("여기서 이어서 시작해요", "t:HEAD", "r"),
        "c1-korean": ("첫 줄을 # 로그인하기로", "card", "d"),
        "c2-main": ("같은 줄을 # 로그인 페이지로", "card", "d"),
        "c3-conflict": ("Git이 고르지 못하고 멈췄어요", "n:" + _RZ, "ur"),
        "c4-resolve": ("두 길을 잇는 merge 커밋", "n:" + _RZ, "ur"),
        "p0-branch": ("아직 내 컴퓨터에만 있어요", "n:" + _P, "r"),
        "p1-push": ("GitHub에도 생긴 브랜치", "t:origin/feature/login-button", "r"),
        "p2-merged": ("아직 GitHub에만 있는 커밋", "n:" + _Q, "ur"),
        "p3-fetch": ("origin/main만 앞으로", "n:" + _Q, "ur"),
        "p3-log": ("main보다 앞서 있으면 pull할 차례", "n:" + _Q, "ur"),
        "p3-pull": ("main이 origin/main과 같은 곳에", "n:" + _Q, "ur"),
        "p4-delete": ("내 컴퓨터의 이름표만 지웠어요", "n:" + _P, "r"),
        "p5-next": ("최신 main에서 새로 따요", "t:HEAD", "r")}
ERR = {"c3-conflict": 1}

# ---------- the story (hashes from a real run, see README) ----------
E_, F, G, M = "4e60a09", "29bd96c", "f0e6c3e", "486cb9c"
K, L, RZ, P, Q = "4ad88f3", "84f4952", "a4c0a4f", "4776218", "0e04baf"
DU, FK, FE = "docs/login-guide", "feature/login-title", "feature/login-button"

# ---------- 1. 충돌 ----------
EB5 = "충돌 시나리오 1 · 같은 줄"
RED = "#A33131"
n12 = {E_: (4, "main", "main", "n"), F: (5, "up", "gray", "n"), G: (5, "main", "main", "n"),
       M: (6, "main", "main", "merge")}
e12 = [(E_, F), (E_, G), (G, M), (F, M)]
o = scene("start", "충돌 풀기 · 이어서 시작", "3강이 끝난 모습에서 시작해요", [("$", "git log --oneline"), ("o", f"{M} (HEAD -> main) Merge branch '{DU}'"),
          ("o", f"{G} feat: 반가움 인사 추가"), ("o", f"{F} docs: README에 로그인 안내 추가"), ("o", f"{E_} feat: 비밀번호 입력 추가")])
o += graph(n12, e12, [("main", M, "main")], head="main", off=4)
o += card("지금 login.md", [("# 로그인", "o"), ("아이디", "o"), ("비밀번호", "o")])
write("start", o, "3강에서 쓰던 hello-git을 그대로 이어서 써요. 남은 브랜치는 main 하나이고, login.md는 세 줄이에요. 이번에는 이 파일의 같은 줄을 두 브랜치에서 다르게 고쳐서 합쳐 봐요. hello-git이 없으면 README의 시작하기 전에 있는 명령으로 같은 파일을 만들어요. log 출력 아래쪽 줄은 뺐어요.")

n13 = dict(n12); n13[K] = (7, "up", "green", "n")
e13 = e12 + [(M, K)]
o = scene("c1-korean", EB5, f"{FK}에서 제목을 바꿔요", [("$", f"git checkout -b {FK}"), ("$", 'printf "# 로그인하기\\n아이디\\n비밀번호\\n" > login.md'), ("$", "git add login.md"), ("$", 'git commit -m "feat: 로그인 제목 바꾸기"'),
          ("o", f"[{FK} {K}] feat: 로그인 제목 바꾸기")], "login.md 첫 줄을 # 로그인하기로 바꿨어요.", eyebrow_color=RED)
o += graph(n13, e13, [("main", M, "main"), (FK, K, "green")], head=FK, off=4)
o += card(f"{FK}의 login.md", [("# 로그인하기", "g"), ("아이디", "o"), ("비밀번호", "o")])
write("c1-korean", o, "login.md 첫 줄을 고친 뒤 add, commit 했어요. 그래프 왼쪽 점선은 앞의 커밋들이 이어진다는 뜻이에요. checkout 출력은 뺐어요.")

n14 = dict(n13); n14[L] = (7, "main", "main", "n")
e14 = e13 + [(M, L)]
o = scene("c2-main", EB5, "main에서는 같은 줄을 다르게", [("$", "git checkout main"), ("$", 'printf "# 로그인 페이지\\n아이디\\n비밀번호\\n" > login.md'), ("$", "git add login.md"), ("$", 'git commit -m "feat: 로그인 제목 다듬기"'),
          ("o", f"[main {L}] feat: 로그인 제목 다듬기")], "같은 줄을 양쪽에서 다르게 고쳤어요.", eyebrow_color=RED)
o += graph(n14, e14, [("main", L, "main"), (FK, K, "green")], head="main", off=4)
o += card("main의 login.md", [("# 로그인 페이지", "b"), ("아이디", "o"), ("비밀번호", "o")])
write("c2-main", o, "두 브랜치가 같은 파일의 같은 줄을 서로 다르게 고쳤어요. main에서는 첫 줄을 # 로그인 페이지로 바꿨어요.")

n15 = dict(n14); n15[RZ] = (8, "main", "main", "ghost")
e15 = e14 + [(L, RZ), (K, RZ)]
o = scene("c3-conflict", EB5, "합치려니 멈췄어요: 충돌", [("$", f"git merge {FK}"), ("r", "CONFLICT (content): Merge conflict in login.md"),
          ("o", "Automatic merge failed; fix conflicts and then commit the result.")],
          "Git이 두 제목 중 무엇을 남길지 몰라서 나에게 물어보는 거예요.", eyebrow_color=RED)
o += graph(n15, e15, [("main", L, "main"), (FK, K, "green")], head="main", off=4, ghost_edges=[(L, RZ), (K, RZ)])
write("c3-conflict", o, "충돌은 고장이 아니에요. Git이 고를 수 없는 부분만 표시해 두고 멈춘 상태예요. 다른 줄은 알아서 합쳐졌어요. 첫 줄 Auto-merging login.md는 뺐어요. 그만두고 싶으면 git merge --abort로 합치기 전으로 돌아가요.")

n16 = dict(n14); n16[RZ] = (8, "main", "main", "merge")
o = scene("c4-resolve", EB5, "고치고 add, commit하면 끝", [("$", 'printf "# 로그인하기\\n아이디\\n비밀번호\\n" > login.md'), ("$", "git add login.md"), ("$", 'git commit -m "fix: 로그인 제목 충돌 해결"'),
          ("o", f"[main {RZ}] fix: 로그인 제목 충돌 해결")], "이 커밋이 두 길을 잇는 merge 커밋이에요.", eyebrow_color=RED)
o += graph(n16, e15, [("main", RZ, "main"), (FK, K, "green")], head="main", off=4)
o += card("고친 login.md", [("# 로그인하기", "g"), ("아이디", "o"), ("비밀번호", "o")])
write("c4-resolve", o, "충돌 표시 세 줄을 지우고 # 로그인하기만 남겼어요. 화면의 printf는 파일을 통째로 새로 쓰는 방법이에요. 파일이 길면 에디터로 열어 표시 세 줄과 버릴 줄만 지우고 저장해요. add는 이 파일 충돌을 풀었다는 표시예요. 다 쓴 feature/login-title은 git branch -d feature/login-title로 지워요.")

# ---------- 2. GitHub에서 함께 ----------
EB6 = "GitHub에서 함께"
PUR = "#6B47D6"
n17 = {F: (5, "up", "gray", "n"), G: (5, "main", "main", "n"), M: (6, "main", "main", "merge"), K: (7, "up", "gray", "n"),
       L: (7, "main", "main", "n"), RZ: (8, "main", "main", "merge"), P: (9, "up", "orange", "n")}
e17 = [(G, M), (F, M), (M, K), (M, L), (L, RZ), (K, RZ), (RZ, P)]
o = scene("p0-branch", EB6, "새 브랜치에서 로그인 버튼을 만들어요", [("$", "git push origin main"), ("$", f"git checkout -b {FE}"), ("$", 'echo "로그인 버튼" >> login.md'), ("$", "git add login.md"), ("$", 'git commit -m "feat: 로그인 버튼 추가"'),
          ("o", f"[{FE} {P}] feat: 로그인 버튼 추가")], "아직 내 컴퓨터에만 있는 커밋이에요.", eyebrow_color=PUR)
o += graph(n17, e17, [("main", RZ, "main"), ("origin/main", RZ, "origin"), (FE, P, "orange")], head=FE, off=5)
write("p0-branch", o, f"먼저 충돌을 푼 main을 git push origin main으로 올려서 origin/main이 main과 같은 곳에 있어요. 여기까지는 혼자 쓰던 저장소라 main을 직접 올렸어요. 이제부터는 브랜치를 올리고 PR로 합쳐요. login.md에 로그인 버튼 줄을 더하고 커밋했어요. push와 checkout 출력, 1 file changed 줄은 뺐어요.")

o = scene("p1-push", EB6, "브랜치째 GitHub에 올려요", [("$", f"git push origin {FE}"), ("g", f" * [new branch]      {FE} -> {FE}")],
          "push할 때 main 대신 브랜치 이름을 끝까지 적어요.", eyebrow_color=PUR)
o += graph(n17, e17, [("main", RZ, "main"), ("origin/main", RZ, "origin"), (FE, P, "orange"), ("origin/feature/login-button", P, "origin")], head=FE, off=5)
write("p1-push", o, f"보라색 origin/ 이름표는 GitHub에 있는 브랜치 위치예요. 우리 과정 규칙대로 -u는 쓰지 않아요. 출력 앞부분(Enumerating objects..., remote: Create a pull request...)은 뺐어요.")

n18 = dict(n17); n18[Q] = (10, "main", "main", "far")
e18 = e17 + [(RZ, Q), (P, Q)]
o = scene("p2-merged", EB6, "GitHub에서 Merge하면 GitHub에만 커밋이 생겨요", None,
          "점선 커밋은 아직 GitHub에만 있어요. 내 컴퓨터는 몰라요.", eyebrow_color=PUR, start=2)
o.append(f'<div id="gh" style="position:absolute;left:96px;top:196px;width:1728px;height:200px;background:#FFFFFF;border:2px solid #D0D7DE;border-radius:20px;padding:28px 40px;display:flex;flex-direction:row;align-items:center;gap:40px">'
         f'<div style="flex:1;display:flex;flex-direction:column;gap:16px">' + p("font-size:36px;font-weight:700;color:#1D2330", 'feat: 로그인 버튼 추가 <span style="color:#6A7180">#1</span>')
         + f'<div style="display:flex;flex-direction:row;gap:12px;align-items:center">' + p(f"font-family:{MONO};font-size:26px;color:#1D2330;background:#DCE7FB;padding:2px 12px;border-radius:8px", "main")
         + p("font-size:28px;color:#6A7180", "←") + p(f"font-family:{MONO};font-size:26px;color:#1D2330;background:#FBEBD3;padding:2px 12px;border-radius:8px", e(FE)) + '</div></div>'
         + p("font-size:30px;font-weight:700;color:#FFFFFF;background:#1F8A4C;padding:16px 32px;border-radius:12px", "Merge pull request", ' id="gh-merge"') + p("font-size:30px;color:#6A7180", "→")
         + p("font-size:30px;font-weight:700;color:#FFFFFF;background:#1F8A4C;padding:16px 32px;border-radius:12px", "Confirm merge", ' id="gh-confirm"') + '</div>')
o += [cursor(1, target="gh-merge"), cursor(2, target="gh-confirm"), cursor_off(3)]
o += graph(n18, e18, [("main", RZ, "main"), ("origin/main", RZ, "origin"), (FE, P, "orange"), ("origin/feature/login-button", P, "origin")], head=FE, off=5)
write("p2-merged", o, f"Merge pull request를 누르면 Confirm merge 버튼이 나와요. Confirm merge까지 누르면 GitHub 안에서 merge 커밋({Q})이 생겨요. 메시지는 Merge pull request #1 from kim/{FE}예요. 내 컴퓨터로 가져오려면 pull해야 해요.")

o = scene("p3-fetch", EB6, "main으로 가서 fetch로 받아만 와요", [("$", "git checkout main"), ("o", "Switched to branch 'main'"), ("$", "git fetch origin"),
          ("o", f"   {RZ}..{Q}  main       -> origin/main")], "origin/main만 앞으로 갔어요. 내 main은 아직 그대로예요.", eyebrow_color=PUR)
o += graph(n18, e18, [("main", RZ, "main"), ("origin/main", Q, "origin"), (FE, P, "orange"), ("origin/feature/login-button", P, "origin")], head="main", off=5)
write("p3-fetch", o, f"PR이 합쳐졌으면 먼저 합친 쪽 브랜치인 main으로 옮겨 가요. fetch는 GitHub의 새 커밋을 받아서 origin/main 이름표만 옮기고, 내 main과 작업 폴더는 건드리지 않아요. 점선 {Q}는 받아 왔지만 아직 내 main에 합치지 않은 커밋이에요. 출력의 From 줄은 뺐어요.")

o = scene("p3-log", EB6, "GitHub 쪽 기록을 먼저 확인해요", [("$", "git log --oneline origin/main"), ("o", f"{Q} (origin/main) Merge pull request #1 from kim/{FE}"),
          ("o", f"{P} (origin/{FE}, {FE}) feat: 로그인 버튼 추가"), ("o", f"{RZ} (HEAD -> main) fix: 로그인 제목 충돌 해결")],
          "origin/main이 main보다 위에 있으면 pull할 차례예요.", eyebrow_color=PUR)
o += graph(n18, e18, [("main", RZ, "main"), ("origin/main", Q, "origin"), (FE, P, "orange"), ("origin/feature/login-button", P, "origin")], head="main", off=5)
write("p3-log", o, "2강에서 배운 비교 방법 그대로예요. git log --oneline origin/main은 GitHub 쪽 main 기록을 보여 줘요. 내 main(HEAD -> main)이 아래에 있으니 받아 올 커밋이 있다는 뜻이에요. origin/HEAD가 같이 보이기도 해요. GitHub의 기본 브랜치 표시라 지금은 넘어가요. 출력 아래쪽 줄은 뺐어요.")

n19 = dict(n18); n19[Q] = (10, "main", "main", "merge")
o = scene("p3-pull", EB6, "pull로 내 main을 맞춰요", [("$", "git pull origin main"), ("o", f"Updating {RZ}..{Q}"), ("g", "Fast-forward")],
          "main이 origin/main과 같은 곳에 섰어요.", eyebrow_color=PUR)
o += graph(n19, e18, [("main", Q, "main"), ("origin/main", Q, "origin"), (FE, P, "orange"), ("origin/feature/login-button", P, "origin")], head="main", off=5)
write("p3-pull", o, f"내 main에는 새 커밋이 없었으니 pull이 Fast-forward로 받아요. 작업 폴더의 login.md에도 로그인 버튼 줄이 생겨요. 출력의 From, FETCH_HEAD 줄과 파일 목록 줄은 뺐어요.")

o = scene("p4-delete", EB6, f"합쳐진 {FE}은 지워요", [("$", f"git branch -d {FE}"), ("o", f"Deleted branch {FE} (was {P}).")],
          "커밋은 main 기록 안에 남아요.", eyebrow_color=PUR)
o += graph(n19, e18, [("main", Q, "main"), ("origin/main", Q, "origin"), ("origin/feature/login-button", P, "origin")], head="main", off=5)
write("p4-delete", o, f"main에 합쳐졌으니 -d로 지워져요. 보라색 origin/{FE} 이름표는 내 컴퓨터가 기억하는 GitHub 쪽 위치라서 남아 있어요. GitHub에서 Delete branch를 누른 뒤 git fetch origin --prune 하면 정리돼요.")

FL = "feature/login-error"
o = scene("p5-next", EB6, "다음 일은 최신 main에서 새 브랜치로", [("$", f"git checkout -b {FL}"), ("o", f"Switched to a new branch '{FL}'")],
          "합치고, main으로 가서 받고, 새로 따요. 브랜치마다 이 순서를 반복해요.", eyebrow_color=PUR)
o += graph(n19, e18, [(FL, Q, "green", 0, 0), ("main", Q, "main", 1, -150), ("origin/main", Q, "origin", 1, 70), ("origin/feature/login-button", P, "origin")], head=FL, off=5)
write("p5-next", o, f"새 브랜치를 pull 하기 전의 main에서 따면 방금 합친 로그인 버튼 커밋이 없는 채로 시작해요. 그러면 나중에 충돌이 날 가능성이 커져요. 그래서 PR이 합쳐질 때마다 git checkout main, git fetch origin, git pull origin main 순서로 맞춘 뒤 다음 브랜치를 만들어요. 이 흐름이 다음 장의 GitHub Flow예요.")

print("ok")
