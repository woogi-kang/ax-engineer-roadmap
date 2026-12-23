# Slides of deck 103, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. Vercel에 올리기"
VURL_HOST = "next-cafe-haneul.vercel.app"
RAW = "https://raw.githubusercontent.com/haneul/cafe-server/main"


def dom(st):
    return SP[st]["dom"]


def domp(st, text):
    return next(x["rect"] for k in ("p", "h1", "a", "button") for x in dom(st).get(k, []) if x["text"] == text)


def fit(b):
    """A Browser's html with its rise/fade attrs placed on the outer div."""
    return b.html()


def tlines(text, keep_from=None, keep_to=None, drop=()):
    """Lines of a real output, from the first line holding keep_from to the line holding keep_to (inclusive)."""
    ls = text.split("\n")
    a = next(i for i, l in enumerate(ls) if keep_from in l) if keep_from else 0
    b = next(i for i, l in enumerate(ls) if keep_to in l) + 1 if keep_to else len(ls)
    return [l for l in ls[a:b] if not any(d in l for d in drop)]


def rows_of(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        k = "ok" if l.startswith("✓") else ("err" if (l.startswith("⨯") or l.startswith("Error") or "error TS" in l or l.startswith("Failed")) else ("dim" if l.startswith(">") else "out"))
        r.append((k, l.replace("\t", "   ")))
    return r


def trunc(rows, w, fs):
    """Terminal rows cut with … where a line is wider than the window (the terminal would wrap it)."""
    room = w - 48
    out = []
    for k, l in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        if tw(l, fs) + pre > room:
            while l and tw(l + "…", fs) + pre > room:
                l = l[:-1]
            l = l + "…"
        out.append((k, l))
    return out


def srcview(x, y, w, lines, url, attrs="", fs=22, hl=None, order=None):
    """The browser's view-source page, light. hl: (line index, word, color) marked on its step."""
    lh = fs * 1.6
    rows = []
    for k, l in enumerate(lines):
        t = e(l).replace(" ", "&#160;")
        t = re.sub(r"(&lt;/?)([a-z0-9]+)", lambda m: m.group(1) + f'<span style="color:#881280">{m.group(2)}</span>', t)
        if hl and hl[0] == k:
            col = hl[2].lstrip("#")
            rgba = f"rgba({int(col[0:2], 16)},{int(col[2:4], 16)},{int(col[4:6], 16)},0.30)"
            t = t.replace(hl[1], f'<span{MARK(order)} style="background:{rgba};border-radius:4px;box-shadow:0 0 0 3px {hl[2]}">{hl[1]}</span>', 1)
        rows.append(p(f"height:{lh:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:#1F1F1F", t))
    h = int(BAR + 24 + len(lines) * lh + 20)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap", e(url))
            + f'</div><div style="padding:24px 26px 0 26px">' + "".join(rows) + '</div></div>'), h


def phone(x, y, w, h, url, inner, attrs=""):
    """A drawn phone with a mobile Chrome address bar."""
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:46px;background:#1D2330;padding:18px">'
            f'<div style="width:100%;height:100%;border-radius:32px;overflow:hidden;background:#FFFFFF;display:flex;flex-direction:column">'
            f'<div style="height:70px;flex:none;background:#F1F3F4;display:flex;align-items:center;padding:0 22px">'
            + p(f"flex:1;height:44px;border-radius:22px;background:#FFFFFF;border:1px solid #DADCE0;font-family:{SANS};font-size:21px;line-height:44px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + f'</div><div style="flex:1;position:relative">{inner}</div></div></div>')


def chrome_err(fs=26, host="localhost"):
    """Chrome's 'site can't be reached' page (Korean), drawn."""
    return (f'<div style="position:absolute;left:36px;top:60px;right:36px">'
            f'<div style="width:64px;height:52px;border:5px solid #5F6368;border-radius:8px;box-sizing:border-box;position:relative"><div style="position:absolute;left:14px;top:12px;width:8px;height:8px;background:#5F6368"></div><div style="position:absolute;right:14px;top:12px;width:8px;height:8px;background:#5F6368"></div></div>'
            + p(f"margin-top:34px;font-size:{fs + 6}px;font-weight:700;color:#202124;line-height:1.3", "사이트에 연결할 수 없음")
            + p(f"margin-top:18px;font-size:{fs - 2}px;color:#5F6368;line-height:1.5;word-break:keep-all", f"{host}에서 연결을 거부했습니다.")
            + p(f"margin-top:26px;font-family:{MONO};font-size:{fs - 8}px;color:#5F6368", "ERR_CONNECTION_REFUSED") + '</div>')


# ---------- drawn Vercel parts ----------
VBLK, VGR = "#171717", "#EDEDED"


def vfield(label_, value, w, mono=True, attrs="", tid=None, start=None, fs=21):
    idt = f' id="{tid}"' if tid else ""
    ds = f' data-start="{e(start)}"' if start is not None else ""
    return (f'<div{attrs} style="width:{w}px">' + p(f"font-family:{SANS};font-size:20px;font-weight:700;color:#666666;margin-bottom:8px", e(label_))
            + f'<p{idt}{ds} style="height:50px;box-sizing:border-box;border:2px solid #E5E5E5;border-radius:8px;padding:0 16px;font-family:{MONO if mono else SANS};font-size:{fs}px;line-height:46px;color:{VBLK};white-space:nowrap;overflow:hidden">{e(value)}</p></div>')


def vbtn(text, attrs="", dark=True, w=None, fs=22):
    ww = f"width:{w}px;" if w else ""
    return p(f"{ww}height:52px;box-sizing:border-box;padding:0 26px;border-radius:8px;background:{VBLK if dark else '#FFFFFF'};border:2px solid {VBLK if dark else '#E5E5E5'};font-family:{SANS};font-size:{fs}px;font-weight:700;line-height:48px;text-align:center;color:{'#FFFFFF' if dark else VBLK};white-space:nowrap", e(text), attrs)


def vlogo(size=30):
    return f'<svg viewBox="0 0 76 65" style="width:{size}px;height:{size * 65 / 76:.0f}px;flex:none"><path d="M38 0L76 65H0z" fill="{VBLK}"/></svg>'


def vtop(project=None):
    t = f'<div style="height:64px;border-bottom:1px solid #EAEAEA;display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 30px">' + vlogo(28)
    t += p(f"font-family:{SANS};font-size:22px;color:#999999", "/") + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:{VBLK}", "haneul")
    if project:
        t += p(f"font-family:{SANS};font-size:22px;color:#999999", "/") + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:{VBLK}", e(project))
    return t + '</div>'


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 10강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">빌드와 배포</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">내 컴퓨터에서만 열리던 카페를<br>누구나 여는 주소로 올려요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("npm run build", "#7FA6F2", "손님용으로 한 번 만들기"), ("GitHub", "#AEB9C9", "git push origin main"), ("Vercel", "#B9A6F2", "https://…vercel.app")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 9강까지 만든 next-cafe를 인터넷에 올려요. 지금까지는 npm run dev로 띄워서 내 컴퓨터에서만 봤어요. npm run build로 손님용 결과물을 만들고, npm start로 그 결과물을 실행해 봐요. 그다음 GitHub 레포를 Vercel에 연결해 누구나 여는 https 주소를 받고, 환경 변수를 등록해요. 끝으로 push만 하면 다시 배포되는 장면을 봐요. 이 덱은 수업 내용을 복습하도록 정리했어요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "친구에게 주소를 보냈더니, 친구 휴대폰에서는 안 열려요")
bw = Browser(96, 236, 600, "dev_menu", h_css=520, attrs=' id="mine"')
o.append(p(f"position:absolute;left:96px;top:190px;font-size:28px;font-weight:900;color:{MYC}", "내 노트북 · npm run dev"))
o.append(bw.html())
o.append(tag(96, 236 + bw.h + 40, "내 화면에서는 잘 열려요", MYC, None, 26, lead=False))
# chat bubble
o.append(p(f"position:absolute;left:770px;top:330px;width:420px;padding:22px 26px;border-radius:24px 24px 24px 6px;background:#FFE94A;font-size:28px;line-height:1.45;color:{INK};box-shadow:0 6px 18px rgba(29,35,48,.12)",
           f'우리 카페 메뉴판 만들었어!<br><span style="font-family:{MONO};font-size:24px;color:#2459C9;text-decoration:underline">localhost:3000/menu</span>', rise(1)))
o.append(arrow(800, 520, 1150, 520, GRAY, 1, 4, 18, dash=True))
PH = phone(1250, 190, 470, 780, "localhost:3000/menu", chrome_err(), rise(2) + ' id="ph"')
o.append(PH)
o.append(ring(3, 1290, 430, 390, 120, ERRC, 6))
o.append(card(770, 640, 420, 250, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "localhost는 '지금 이 기기'라는 뜻이에요")
         + p(f"margin-top:12px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "친구 휴대폰은 자기 휴대폰의 3000번에 물어요. 거기에는 아무것도 없어요"), 4, ERRC))
W("why", o, "9강까지 만든 메뉴판을 친구에게 보여 주고 싶어요. 주소창의 localhost:3000/menu를 복사해서 메시지로 보냈어요. 친구가 누르면 사이트에 연결할 수 없음이 떠요. localhost는 어떤 서버 이름이 아니라 지금 이 기기 자신을 가리키는 이름이에요. 그래서 친구 휴대폰은 자기 휴대폰의 3000번 문을 두드리고, 거기에는 켜 둔 서버가 없어요. 내 노트북을 계속 켜 두고 주소를 알려 줘도 같은 와이파이가 아니면 닿지 않고, 노트북을 덮으면 가게 문도 닫혀요." + SHOT + " 휴대폰의 Chrome 오류 화면은 그림이에요.")

o = [sec("why2")] + head(P1, "npm run dev는 만드는 사람용이라 손님 앞에 두기 어려워요")
bd = Browser(96, 236, 420, "dev_off", h_css=900)
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{MYC}", "dev 서버에서 파이썬 서버가 꺼졌을 때"))
o.append(bd.html())
bx, by_ = bd.pt(10, 862)
o.append(ring(1, bx, by_ - 4, 150, 46, ERRC, 6))
o.append(tag(96 + 420 + 24, by_ + 18, "손님 화면에도 N 표시와 1 Issue", ERRC, 1, 24))
oh, ohh = shot_img(780, 236, 600, "dev_off-overlay", (16, 190, 1104, 930), rise(2))
o.append(oh)
o.append(tag(780, 236 + ohh + 34, "누르면 서버 주소와 오류가 다 보여요", ERRC, 2, 26, lead=False))
o.append(tag(780, 236 + ohh + 74, "connect ECONNREFUSED 127.0.0.1:8000", ERRC, 2, 22, lead=False, mono=True))
NX = 1440
o.append(sat_label(NX, 236, "/menu 처음 열 때 (이 노트북에서 잰 값)", GRAY, fade(3), 22))
for k, (v, unit, lab) in enumerate([(f"{SP['dev_menu']['loadMs'] / 1000:.2f}", "초", "화면이 뜨기까지"), (f"{SP['dev_menu']['bytes'] / 1000:.0f}", "KB", "받은 양")]):
    o.append(p(f"position:absolute;left:{NX}px;top:{290 + k * 190}px;font-size:84px;font-weight:900;color:{MYC};line-height:1", f'<span{COUNT(3 + k)}>{v}</span><span style="font-size:36px"> {unit}</span>'))
    o.append(p(f"position:absolute;left:{NX}px;top:{388 + k * 190}px;font-size:26px;color:{SUB}", lab, fade(3 + k)))
o.append(card(NX, 700, 384, 210, p(f"font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "저장하면 바로 바뀌게, 오류는 자세히 보이게 만든 서버예요"), 5, MYC))
W("why2", o, "그럼 노트북을 켜 둔 채 npm run dev를 손님에게 열어 주면 될까요? dev 서버는 만드는 사람을 돕는 서버예요. 왼쪽 아래의 N 표시와 1 Issue는 손님 화면에도 그대로 떠요. 누르면 오류 창이 열리고 서버 주소와 오류 내용이 다 보여요. 또 저장하면 바로 바뀌도록 페이지를 열 때마다 코드를 묶고, 고쳐 보기 좋게 큰 개발용 파일을 보내요. 이 노트북에서 /menu를 처음 열 때 " + f"{SP['dev_menu']['loadMs'] / 1000:.2f}초가 걸렸고 {kb(SP['dev_menu']['bytes'])}를 받았어요." + " 손님에게는 미리 만들어 둔 결과물을 줘야 해요." + SHOT + OVL)

# big picture
o = [sec("big")] + head(P1, "한 번 만들어(build) 실행하고(start), 그 일을 Vercel이 인터넷에서 해 줘요")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:900;color:{MYC}", "내 컴퓨터"))
o.append(outline(None, 96, 250, 1728, 230, MYC, 3, 18, dash=True))
L1 = [(136, "app/ · components/", "내 코드", MYC), (556, "npm run build", "한 번 만들기", BLD), (976, ".next/", "손님용 결과물", BLD), (1396, "npm start", "localhost:3000", BLD)]
for k, (x, t, s, c) in enumerate(L1):
    o.append(nbox(x, 300, 340, 130, t, c, s, k + 1 if k else None, fs=30))
for k in range(3):
    xa = L1[k][0] + 340 + 6
    o.append(arrow(xa, 365, L1[k + 1][0] - 8, 365, BLD, k + 1, 5, 18))
o.append(p(f"position:absolute;left:96px;top:540px;font-size:28px;font-weight:900;color:{VER}", "인터넷", fade(4)))
L2 = [(136, "GitHub", "git push origin main", GHC), (556, "Vercel", "install · build · start", VER), (976, "https://", "….vercel.app 주소", VER), (1396, "손님 휴대폰", "어디서나", BRW)]
for k, (x, t, s, c) in enumerate(L2):
    o.append(nbox(x, 600, 340, 150, t, c, s, 4 + k, fs=34))
o.append(arrow(306, 440, 306, 590, GHC, 4, 5, 18))
for k in range(3):
    o.append(arrow(L2[k][0] + 346, 675, L2[k + 1][0] - 8, 675, VER if k < 2 else BRW, 5 + k, 5, 18))
o.append(svgpath("big-p", "M306,440 L306,675 L1566,675"))
o.append(dot(306, 440, "push", GHC, PATH(8, "big-p", 2200), 22))
o.append(caption(810, "Vercel이 하는 일은 2, 3장에서 내 컴퓨터로 먼저 해 보는 일과 같아요", 8, SUB, 30))
W("big", o, "오늘의 큰 그림이에요. 위 줄은 내 컴퓨터예요. 코드를 npm run build로 한 번 만들면 .next 폴더에 손님용 결과물이 생기고, npm start가 그 결과물을 실행해요. 아래 줄은 인터넷이에요. 코드를 GitHub에 올리면 Vercel이 받아서 npm install, npm run build, 실행까지 대신하고 https로 시작하는 주소를 줘요. 손님은 어디서든 그 주소로 들어와요. Vercel이 하는 일은 2파트와 3파트에서 내 컴퓨터로 먼저 해 보는 일과 같아요. 그래서 내 컴퓨터에서 build가 되면 Vercel에서도 거의 같은 결과가 나와요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "npm run build로 손님용 결과물을 한 번 만들어요")
PROG = re.compile(r"workers \(\d+/\d+\)( \.\.\.)?\s*$")
B1 = [l for l in tlines(RES["build"]["out"], "▲", "Finalizing") if not (PROG.search(l) and not l.startswith("✓"))]
rows = rows_of(B1, "npm run build")
tb, tbh, tbl = term(96, 196, 1040, rows, 21, "next-cafe · npm run build")
o.append(tb)
idx = lambda s: next(i for i, (k, l) in enumerate(rows) if s in l)
for k, (s_, t, c, n) in enumerate([("Compiled successfully", "코드를 손님용으로 묶어요", BLD, 1), ("Finished TypeScript", "타입 검사도 해요 (React 4강)", BLD, 1),
                                   ("메뉴를 물어요", "7강의 use cache: 메뉴와 공지를 지금 받아 둬요", PUR, 2), ("Generating static pages", "미리 만들 수 있는 페이지는 HTML로", BLD, 1)]):
    o.append(tint(k + 1, 112, tbl(idx(s_)) - 16, 1008, 31.5 * n + 1, "#7EE787" if c == BLD else "#B9A6F2", 0.18))
    o.append(tag(1170, tbl(idx(s_)) + (16 if n == 2 else 0), t, c, k + 1, 27))
NY = 196 + tbh + 36
o.append(chip(96, NY, ".next/", BLD, rise(5), 30))
o.append(p(f"position:absolute;left:260px;top:{NY + 4}px;font-size:28px;line-height:1.5;color:{INK}", f'결과는 <b style="color:{BLD}">.next</b> 폴더에 ({RES["nextSize"].split()[0]}B) · BUILD_ID, server/, static/ …', fade(5)))
o.append(why("build는 개발용 도구를 빼고 미리 만들어 둬요. 손님이 열 때 할 일이 줄어요", 6))
W("min1", o, "npm run dev는 끄고 npm run build를 쳐요. package.json의 build 스크립트라서 next build가 실행돼요. 출력을 위에서부터 읽으면, 먼저 코드를 손님용으로 묶어요(Compiled successfully). 그다음 TypeScript로 타입 검사를 해요. React 4강에서 본 그 검사예요. 이어서 미리 만들 수 있는 페이지는 HTML로 만들어 둬요. 이때 7강에서 use cache를 붙인 getMenus와 Notice가 파이썬 서버에 메뉴와 공지를 한 번씩 물어요. 그래서 build할 때는 파이썬 서버가 켜져 있어야 해요. 끝나면 .next 폴더에 결과물이 생겨요. 이 노트북에서는 " + RES["nextSize"].split()[0] + "B였어요. build는 코드를 고칠 때마다 치는 명령이 아니라, 손님에게 내보낼 때 한 번 치는 명령이에요." + TERM + " 진행 숫자만 바뀌는 Generating 줄과 > 줄 둘은 줄였어요.")

o = [sec("min2")] + head(P2, "npm start로 그 결과물을 실행해요")
S1 = tlines(RES["startLog"], "▲", "Running next.config")
rows = rows_of(S1, "npm start")
ts_, tsh, tsl = term(96, 196, 980, rows, 24, "next-cafe · npm start")
o.append(ts_)
o.append(tag(96, 196 + tsh + 40, "dev와 같은 3000번이에요. 이번에는 .next를 실행해요", BLD, 1, 28, lead=False))
o.append(tint(2, 112, tsl(5) - 18, 948, 36, "#7EE787", 0.16))
o.append(tag(96, 196 + tsh + 90, f"/menu는 {SP['start_menu']['loadMs'] / 1000:.2f}초, {kb(SP['start_menu']['bytes'])}", BLD, 2, 28, lead=False))
bs = Browser(1280, 196, 440, "start_menu", h_css=900, attrs=rise(3))
o.append(bs.html())
o.append(tag(96, 196 + tsh + 140, "왼쪽 아래 N 표시도 없어요 (dev에는 있었어요)", BRW, 4, 28, lead=False))
W("min2", o, "build가 끝났으면 npm start를 쳐요. next start가 .next 폴더의 결과물을 실행해요. 주소는 dev와 같은 localhost:3000이에요. 브라우저로 /menu를 열면 메뉴 네 장이 똑같이 나와요. 달라진 점은 왼쪽 아래의 N 표시가 없다는 것이에요. 이 노트북에서 처음 여는 데 " + f"{SP['start_menu']['loadMs'] / 1000:.2f}초, 받은 양은 {kb(SP['start_menu']['bytes'])}" + "였어요. dev와 비교해 보세요. 손님에게 보여 줄 서버는 이 모양이에요." + TERM + SHOT)

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("route")] + head(P3, "build 끝의 표는 페이지마다 언제 만드는지 알려 줘요")
R1 = tlines(RES["build"]["out"], "Route (app)", "ƒ  (Dynamic)")
R1 = [l for l in R1 if l.strip()][:-3] + [""] + [l for l in R1 if l.startswith(("○  ", "◐  ", "ƒ  "))]
rows = rows_of(R1)
tr, trh, trl = term(96, 196, 1070, rows, 19, "npm run build 끝부분")
o.append(tr)
def has(l, sym):
    t = l.strip()
    return t.startswith(sym + "  ") or (len(t) > 2 and t[0] in "┌├└" and t[2:3] == sym)
for order, test, col in ((1, lambda l: has(l, "○") and "1h" not in l, BLD), (2, lambda l: has(l, "○") and "1h" in l, TEAL), (3, lambda l: has(l, "◐"), OR), (4, lambda l: has(l, "ƒ"), VER)):
    for i, (k, l) in enumerate(rows):
        if l and (test(l) or (order == 1 and False)):
            o.append(tint(order, 112, trl(i) - 14, 1038, 28, col, 0.28))
o.append(underline(2, 96 + 24 + tw("Route (app)                 ", 19), 96 + 24 + tw("Route (app)                 Revalidate  Expire", 19), trl(0) + 14, TEAL, 4))
CX3 = 1210
for k, (sym, name, what, ex, c) in enumerate([("○", "Static", "build 때 HTML을 다 만들어 둬요", "/ · /about · /kiosk", BLD),
                                               ("○ 1h", "Static + 다시 만들기", "build 때 메뉴까지 넣고, 1시간 지나면 다시 물어요 (7강)", "/menu · /api/menus", TEAL),
                                               ("◐", "Partial Prerender", "틀은 build 때, 내용은 손님이 열 때", "/menu/[id]", OR),
                                               ("ƒ", "Dynamic", "부를 때마다 그때 실행해요", "/api/revalidate/…", VER)]):
    y = 196 + k * 192
    o.append(card(CX3, y, 614, 172, p(f"font-size:27px;font-weight:900;color:{c}", f'<span style="font-family:{MONO};font-size:32px">{sym}</span>&#160; {name}')
                  + p(f"margin-top:6px;font-size:23px;line-height:1.4;color:{INK};word-break:keep-all", what)
                  + p(f"margin-top:6px;font-family:{MONO};font-size:20px;color:{SUB}", e(ex)), k + 1, c).replace("padding:24px 30px", "padding:18px 26px"))
W("route", o, "build 출력 끝에는 Route 표가 나와요. 주소마다 앞에 기호가 붙어요. 동그라미는 Static이에요. 홈, 소개, 키오스크처럼 받을 데이터가 없는 페이지는 build 때 HTML을 다 만들어 둬요. /menu와 /api/menus도 동그라미인데 오른쪽에 1h, 1d가 붙어 있어요. 7강에서 getMenus에 use cache와 cacheLife hours를 붙였죠. 그래서 build 때 메뉴까지 넣어 만들고, 1시간(Revalidate)이 지나면 다시 물어서 새로 만들어요. 하루(Expire) 넘게 아무도 안 열면 옛 값은 버려요. 반쯤 찬 동그라미 /menu/[id]는 틀만 build 때 만들고 내용은 손님이 열 때 채워요. f처럼 생긴 기호는 Dynamic이에요. 7강에서 만든 revalidate 주소처럼 부를 때마다 실행해요. 기호는 create-next-app 권장 설정(Cache Components)일 때 모양이에요." + TERM)

o = [sec("shell")] + head(P3, "○ /menu는 메뉴까지 든 HTML을 build 때 만들어 둬요")
SH_SRC = ['<nav class="…">…</nav>', '<main class="p-10">', '  <h1 class="…">메뉴</h1>', '  <p class="…">이번 주는 모카 원두를 바꿨어요.</p>', '  <h2 class="…"><a href="/menu/1">아메리카노</a></h2>', '  <p class="…">4500<!-- -->원</p>', '  …']
s1, sh1 = srcview(96, 236, 1000, SH_SRC, ".next/server/app/menu.html", fs=25, hl=(4, "아메리카노", TEAL), order=1)
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{BLD}", f'build가 만든 파일 (아메리카노: {RES["menuHtml"].count("아메리카노")}개)'))
o.append(s1)
o.append(tag(96, 236 + sh1 + 40, "메뉴 카드가 이미 들어 있어요", TEAL, 1, 28, lead=False))
SL = tlines(RES["startLog"], "▲", "Running next.config")
tp, tph, tpl = term(1160, 236, 664, rows_of(SL, "npm start") + [("dim", "(/menu를 두 번 열었어요)")], 20, "next-cafe · npm start", rise(2))
o.append(tp)
tq, tqh, _ = term(1160, 236 + tph + 24, 664, [("cmd", "uv run python -m http.server 8000"), ("dim", "(새 줄 없음)")], 20, "cafe-server", rise(3))
o.append(tq)
o.append(tag(1160, 236 + tph + 24 + tqh + 36, "손님이 열 때는 파이썬 서버에 묻지 않아요", PUR, 3, 26, lead=False))
o.append(card(96, 236 + sh1 + 90, 1000, 150, p(f"font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "그래서 build할 때 파이썬 서버(MENU_API_URL)에 닿아야 해요. 4파트에서 이 점 때문에 한 번 막혀요"), 4, PUR))
W("shell", o, "/menu를 조금 더 봐요. build가 만든 .next/server/app/menu.html을 열면 아메리카노와 4500원까지 들어 있어요. build 때 getMenus가 파이썬 서버에서 받아 둔 메뉴로 HTML을 다 만든 거예요. npm start로 띄우고 /menu를 두 번 열어도 파이썬 서버 터미널에는 새 줄이 없어요. 1시간이 지나거나 7강에서 만든 revalidate 주소를 불러야 다시 물어요. 거꾸로 말하면 build할 때 파이썬 서버에 닿아야 해요. 4파트에서 이 점 때문에 한 번 막혀요." + " 소스는 실제 파일에서 class 값과 script 줄을 …로 줄였어요." + TERM)

o = [sec("stale")] + head(P3, "npm start는 코드를 고쳐도 다시 build해야 바뀌어요")
HL = RES["homeEdited"].rstrip("\n").split("\n")
hi = next(i for i, l in enumerate(HL) if "8시부터" in l)
eh = ed("app/page.tsx", left=96, top=196, w=900, fs=24, lines=HL[hi - 7:hi + 2], a=hi - 7)
o.append(eh.html())
li = eh.find("8시부터")
o.append(eh.boxw(1, li, "8시부터 22시까지", OR))
o.append(tag(96, 196 + eh.h + 36, "9시 → 8시로 고치고 저장", MYC, 1, 26, lead=False))
b1 = Browser(1100, 196, 560, "start_home_edit", url="localhost:3000", h_css=220, attrs=rise(2))
o.append(b1.html())
o.append(box(3, *b1.rect(domp("start_home_edit", "매일 9시부터 21시까지 열어요"), 8), ERRC, 5, 10))
o.append(tag(1100, 196 + b1.h + 36, "새로고침해도 그대로 9시", ERRC, 3, 26, lead=False))
t3, t3h, _ = term(96, 640, 900, [("dim", "^C"), ("cmd", "npm run build"), ("ok", next(l.strip() for l in RES["build2"]["out"].split("\n") if "Compiled successfully" in l)), ("dim", "…"), ("cmd", "npm start")], 24, "next-cafe", rise(4))
o.append(t3)
b2 = Browser(1100, 640, 560, "start_home_rebuilt", url="localhost:3000", h_css=220, attrs=rise(5))
o.append(b2.html())
o.append(box(6, *b2.rect(domp("start_home_rebuilt", "매일 8시부터 22시까지 열어요"), 8), BRW, 5, 10))
o.append(arrow(1010, 740, 1090, 740, BLD, 5, 5, 18))
W("stale", o, "npm start로 띄워 둔 채 app/page.tsx의 영업시간을 9시에서 8시로 고치고 저장했어요. dev였다면 바로 바뀌었겠지만, 새로고침해도 9시 그대로예요. npm start는 코드 파일이 아니라 build 때 만든 .next를 실행하기 때문이에요. Ctrl+C로 끄고 npm run build를 다시 친 뒤 npm start를 켜면 그제야 8시가 나와요. 그래서 고치면서 볼 때는 dev, 다 고친 결과를 확인할 때는 build와 start예요." + PRET + SHOT + TERM)

o = [sec("devstart")] + head(P3, "같은 /menu를 dev와 start로 열어 비교해요")
DS = [("명령", "npm run dev", "npm run build → npm start"),
      ("/menu 처음 열 때", f"{SP['dev_menu']['loadMs'] / 1000:.2f}초", f"{SP['start_menu']['loadMs'] / 1000:.2f}초"),
      ("받은 양", kb(SP['dev_menu']['bytes']), kb(SP['start_menu']['bytes'])),
      ("왼쪽 아래 N 표시", "있어요", "없어요"),
      ("서버 오류가 나면", "빨간 창에 자세히", "error.tsx 화면만"),
      ("코드를 고치면", "저장하면 바로", "다시 build"),
      ("누구를 위해", "만드는 사람", "손님")]
rows_ = []
for k, (a_, b_, c_) in enumerate(DS):
    hd = k == 0
    num = k in (1, 2)
    rows_.append(f'<div style="height:{84 if not hd else 74}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFECE4;" if hd else ""}">'
                 + p(f"width:520px;padding-left:24px;font-size:28px;font-weight:{700 if hd else 400};color:{SUB}", e(a_))
                 + p(f"width:600px;font-size:{30 if not hd else 28}px;font-weight:700;color:{MYC};{('font-family:' + MONO) if hd else ''}", (f'<span{COUNT(1 + k)}>{e(b_)}</span>' if num else e(b_)))
                 + p(f"flex:1;font-size:{30 if not hd else 28}px;font-weight:700;color:{BLD};{('font-family:' + MONO) if hd else ''}", (f'<span{COUNT(1 + k)}>{e(c_)}</span>' if num else e(c_))) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(caption(820, "고치면서 볼 때는 dev, 손님에게 내보낼 때는 build와 start예요", 4, INK, 32))
o.append(note(96, 880, 1728, "시간과 양은 이 덱을 만든 노트북에서 /menu를 처음 열 때 잰 값이에요. 컴퓨터마다 달라요.", SUB, 24, fade(4)))
W("devstart", o, "같은 /menu를 두 방식으로 열어 비교해요. dev는 처음 열 때 " + f"{SP['dev_menu']['loadMs'] / 1000:.2f}초, {kb(SP['dev_menu']['bytes'])}였고 start는 {SP['start_menu']['loadMs'] / 1000:.2f}초, {kb(SP['start_menu']['bytes'])}였어요." + " dev는 열 때 코드를 묶고 개발용 파일까지 보내서 그래요. N 표시와 자세한 빨간 오류 창은 dev에만 있어요. 코드를 고치면 dev는 저장만 하면 되고 start는 다시 build해야 해요. 그래서 둘은 경쟁 관계가 아니에요. 만들면서는 dev를 쓰고, 손님에게 내보내기 전에 build와 start로 확인해요. 숫자는 이 노트북에서 잰 값이라 컴퓨터마다 달라요.")

# =====================================================================================================================
# Part 4: Vercel
# =====================================================================================================================
o = [sec("push")] + head(P4, "먼저 코드를 GitHub에 올려요. 비밀과 결과물은 집에 두고요")
GS_ = [l for l in RES["gitStatus"].rstrip("\n").split("\n")]
GS = [l for l in GS_ if not l.startswith("??") or ".env" in l]
GS_N = len(GS_) - len(GS)
GI = [l.replace("\t", "   ") for l in RES["gitIgnored"].rstrip("\n").split("\n")]
rows = [("cmd", "git status --short")] + [("out", l) for l in GS] + [("dim", f"?? … 새 파일과 폴더 {GS_N}줄 (app/api/, components/, data/, public/images/ …)")] + [("cmd", "git check-ignore -v .env.local .next node_modules")] + [("dim", l) for l in GI]
rows += [("cmd", "git add .gitignore .env.example next.config.ts app components data public"), ("cmd", 'git commit -m "feat: 메뉴 페이지와 서버 데이터"'),
         ("cmd", "gh repo create next-cafe --public --source=. --remote=origin"), ("cmd", "git push origin main")]
tg, tgh, tgl = term(96, 196, 1100, rows, 20, "next-cafe")
o.append(tg)
gi0 = next(i for i, r in enumerate(rows) if r[1].startswith("git check-ignore"))
o.append(tint(1, 112, tgl(gi0 + 1) - 15, 1068, 90, "#E3B341", 0.20))
o.append(tint(2, 112, tgl(gi0 + 4) - 15, 1068, 120, "#7EE787", 0.16))
CX4 = 1250
o.append(p(f"position:absolute;left:{CX4}px;top:196px;font-size:28px;font-weight:900;color:{GHC}", "GitHub로 가요", fade(2)))
for k, t in enumerate(["app/", "components/", "data/", "public/", ".env.example", ".gitignore", "package.json", "next.config.ts"]):
    o.append(chip(CX4 + (k % 2) * 290, 246 + (k // 2) * 66, t, GHC, fade(2), 22))
o.append(p(f"position:absolute;left:{CX4}px;top:540px;font-size:28px;font-weight:900;color:{MYC}", "내 컴퓨터에만 있어요", fade(1)))
for k, (t, why_) in enumerate([(".env.local", "비밀 값 (.env*)"), (".next/", "build 결과물"), ("node_modules/", "npm install로 다시")]):
    o.append(chip(CX4, 590 + k * 80, t, MYC, fade(1), 22))
    o.append(p(f"position:absolute;left:{CX4 + 250}px;top:{598 + k * 80}px;font-size:24px;color:{SUB}", why_, fade(1)))
o.append(why("GitHub에 올라간 코드가 배포의 출발점이에요. Vercel은 내 컴퓨터가 아니라 레포를 봐요", 3))
W("push", o, "Vercel은 내 컴퓨터가 아니라 GitHub 레포에서 코드를 가져가요. 그래서 먼저 next-cafe를 GitHub에 올려요. git status로 보면 9강까지 만든 파일이 바뀌었거나 새로 생겼어요. 9강의 .env.example은 목록에 있고 .env.local, .next, node_modules는 없어요. git check-ignore -v로 물어보면 create-next-app이 만든 .gitignore의 .env*, /.next/, /node_modules 줄 때문이라고 알려 줘요. 비밀 값과 build 결과물, 설치한 패키지는 올리지 않아요. 9강에서 .gitignore에 더한 !.env.example 줄 덕분에 변수 이름만 적힌 .env.example은 올라가요. 그다음은 터미널과 Git 2강과 12강에서 배운 순서예요. git add로 파일과 폴더를 담고 commit한 뒤, gh repo create로 레포를 만들고 git push origin main으로 올려요. 레포는 수업처럼 public으로 만들었어요. Vercel 무료 요금제(Hobby)는 개인 계정의 레포를 연결할 수 있어요." + " git status와 git check-ignore 줄은 실제 출력이에요. 아래 네 명령은 터미널과 Git 12강에서 본 출력이라 줄였어요. git status의 새 파일 줄(??)은 .env.example만 남기고 한 줄로 줄였어요.")

# Import
o = [sec("import")] + head(P4, "Vercel에서 GitHub 레포를 골라 Import해요")
ST = [("1", "vercel.com에 GitHub 계정으로 가입해요", "Hobby 요금제, 개인 연습용 무료"), ("2", "Add New… → Project", "새 프로젝트 만들기"), ("3", "next-cafe 옆 Import", "레포 목록에서 고르기")]
for k, (n, t, s) in enumerate(ST):
    y = 210 + k * 180
    o.append(badge(96, y, n, VER, k + 1))
    o.append(p(f"position:absolute;left:170px;top:{y + 4}px;width:520px;font-size:30px;font-weight:700;line-height:1.35;color:{INK};word-break:keep-all", e(t), fade(k + 1)))
    o.append(p(f"position:absolute;left:170px;top:{y + 92}px;font-size:24px;color:{SUB}", e(s), fade(k + 1)))
VX, VY, VW, VH = 760, 196, 1064, 740
inner = vtop() + f'<div style="padding:40px 50px">' + p(f"font-family:{SANS};font-size:40px;font-weight:900;color:{VBLK}", "New Project")
inner += f'<div style="margin-top:34px;border:2px solid #EAEAEA;border-radius:12px;overflow:hidden">' + p(f"padding:20px 28px;font-family:{SANS};font-size:26px;font-weight:700;color:{VBLK};border-bottom:1px solid #EAEAEA", "Import Git Repository")
for k, (rn, ago) in enumerate([("next-cafe", "1m ago"), ("my-cafe", "6d ago"), ("practice", "40d ago")]):
    inner += (f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 28px;border-bottom:1px solid #EAEAEA">'
              + f'<svg viewBox="0 0 16 16" style="width:30px;height:30px;flex:none"><path fill="{VBLK}" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
              + p(f"flex:1;font-family:{SANS};font-size:26px;font-weight:700;color:{VBLK}", e(rn)) + p(f"font-family:{SANS};font-size:22px;color:#888888;margin-right:24px", ago)
              + vbtn("Import", ' id="imp"' if k == 0 else "", True, 150) + '</div>')
inner += '</div></div>'
o.append(vwin(VX, VY, VW, VH, "vercel.com/new", inner, rise(1)))
o.append(cursor(3, VX + VW - 50 - 28 - 75 + 46, VY + BAR + 64 + 40 + 60 + 34 + 64 + 66))
W("import", o, "vercel.com에 들어가 GitHub 계정으로 가입해요. 개인 공부용은 무료인 Hobby 요금제로 충분해요. Hobby는 개인 용도로만 쓸 수 있으니, 실제 가게 사이트라면 유료 요금제를 확인해요. 처음 연결할 때 GitHub이 Vercel에 레포를 읽어도 되는지 물어요. 허락하면 Add New에서 Project를 고르고, 레포 목록에서 방금 올린 next-cafe 옆의 Import를 눌러요." + VDRAW + " 가입과 권한 화면은 계정마다 조금 달라서 넣지 않았어요.")

# Configure
o = [sec("configure")] + head(P4, "설정 화면은 대부분 알아서 채워져 있어요. Deploy를 눌러요")
VX, VY, VW, VH = 96, 196, 1100, 810
inner = vtop() + f'<div style="padding:34px 50px;display:flex;flex-direction:column;gap:24px">' + p(f"font-family:{SANS};font-size:36px;font-weight:900;color:{VBLK}", "Configure Project")
inner += vfield("Project Name", "next-cafe", 1000)
inner += f'<div id="fp">' + vfield("Framework Preset", "▲  Next.js", 1000) + '</div>'
inner += vfield("Root Directory", "./", 1000)
for t in ("Build and Output Settings", "Environment Variables"):
    inner += p(f"height:56px;border-top:1px solid #EAEAEA;font-family:{SANS};font-size:24px;font-weight:700;line-height:56px;color:{VBLK}", "›&#160;&#160;" + t)
inner += '<div id="dep">' + vbtn("Deploy", "", True, 1000, 24) + '</div></div>'
o.append(vwin(VX, VY, VW, VH, "vercel.com/new/import?…next-cafe", inner))
FY = VY + BAR + 64 + 34 + 54 + 24
o.append(box(1, VX + 44, 566, 1012, 54, VER, 5, 10))
o.append(tag(1240, FY + 82 + 24 + 57, "package.json을 보고 Next.js로 알아봐요", VER, 1, 26))
o.append(tag(1240, FY + 3 * 106 + 44, "npm run build, .next: 고칠 것 없어요", VER, 2, 26))
o.append(tag(1240, FY + 3 * 106 + 100, "여기서 넣어도 되지만 지금은 비워 둬요", VER, 3, 26))
o.append(cursor(4, VX + 800, VY + VH - 60))
W("configure", o, "Import를 누르면 설정 화면이 나와요. 프로젝트 이름은 레포 이름이 들어가 있어요. Framework Preset은 package.json에 next가 있어서 Next.js로 알아봐요. Root Directory는 레포 맨 위라서 ./ 그대로예요. Build and Output Settings를 펼치면 build 명령이 package.json의 npm run build로 되어 있어요. Environment Variables는 여기서 넣어도 되는데, 무엇이 빠지면 어떻게 되는지 보려고 일부러 비워 두고 Deploy를 눌러요." + VDRAW)

# the first deploy fails
ENVKEYS = [l.split("=", 1) for l in RES["envLocal"].strip().split("\n") if "=" in l]
ENVV = [(k, RAW if k == "MENU_API_URL" else v) for k, v in ENVKEYS]


def vlines(out):
    """Vercel build log lines: npm's peer-dependency warnings, funding lines and build progress lines left out."""
    keep = []
    for l in out.split("\n"):
        if l.startswith(("npm warn", "  run `npm fund`", "<claude")) or "packages are looking for funding" in l or l.startswith(("> next", "    at ", "  digest", "  [cause]", "      at ", "    code:", "  }", "}", "{", '  "')) or not l.strip() or re.match(r"^\s*[\[\]{}\"]", l):
            continue
        if PROG.search(l) and not l.startswith("✓"):
            continue
        keep.append(l)
    return keep


o = [sec("fail")] + head(P4, "첫 배포는 build에서 멈춰요. MENU_API_URL이 없어요")
FL = vlines(RES["vercelFail"]["out"])
a_ = next(i for i, l in enumerate(FL) if "Detected Next.js" in l)
FL = FL[a_:]
FL = [l for l in FL if not l.startswith(("- Cache", "- Partial", "✓ Running next.config", "  Creating", "  Running TypeScript", "  Finished", "  Collecting"))]
FL = [l for k, l in enumerate(FL) if not (l.startswith(("⨯ TypeError", "TypeError")) and any(x.startswith(("⨯ TypeError", "TypeError")) for x in FL[:k]))]
rows = trunc(rows_of(FL), 1200, 20)
tf, tfh, tfl = term(96, 196, 1200, rows, 20, "Vercel · Build Logs")
o.append(tf)
ifl = lambda s_: next(i for i, (k, l) in enumerate(rows) if s_ in l)
o.append(box(1, 96 + 24 + tw("⨯ TypeError: Failed to parse URL from ", 20) - 4, tfl(ifl("Failed to parse URL")) - 16, tw("undefined", 20) + 12, 32, ERRC, 4, 6))
o.append(tint(2, 112, tfl(ifl("Error occurred prerendering")) - 15, 1168, 30, "#FF7B72", 0.18))
o.append(tint(2, 112, tfl(ifl("exited with 1")) - 15, 1168, 30, "#FF7B72", 0.18))
dep = (f'<div style="padding:22px 28px">' + p(f"font-family:{SANS};font-size:22px;color:#666666", "Status")
       + p(f"font-family:{SANS};font-size:30px;font-weight:700;color:#E5484D", "● Error")
       + p(f"margin-top:10px;font-family:{SANS};font-size:21px;line-height:1.45;color:#666666;word-break:keep-all", "build가 실패하면 주소에 아무것도 나가지 않아요") + '</div>')
o.append(card(1340, 196, 484, 220, dep, 1, ERRC).replace("padding:24px 30px", "padding:0"))
em = ed("data/menus.ts", left=96, top=196 + tfh + 30, w=1200, fs=22, lines=[l for l in F("data/menus.ts") if "fetch(" in l], a=next(i for i, l in enumerate(F("data/menus.ts")) if "fetch(" in l))
o.append(em.html().replace('<div style="position:absolute', '<div' + rise(3) + ' style="position:absolute', 1))
o.append(em.boxw(3, 0, "process.env.MENU_API_URL", ERRC))
o.append(card(1340, 450, 484, 360, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "MENU_API_URL은 .env.local에 있었어요(9강)")
              + p(f"margin-top:12px;font-size:23px;line-height:1.5;color:{SUB};word-break:keep-all", ".env.local은 GitHub에 안 올라가서 Vercel에서는 undefined예요. build 때 메뉴를 받다가 멈췄어요"), 4, ERRC))
W("fail", o, "Deploy를 누르면 Vercel이 레포를 받아 npm install과 npm run build를 시작해요. 그런데 이번에는 상태가 Error로 끝나요. Build Logs를 열면 파이썬 서버에 메뉴를 물어요 바로 뒤에 Failed to parse URL from undefined/api/menus.json이 찍혀 있어요. 3파트에서 본 것처럼 /menu와 /api/menus는 build 때 메뉴를 받아 둬요. data/menus.ts는 9강에서 서버 주소를 process.env.MENU_API_URL로 읽게 바꿨고, 그 값은 .env.local에 적어 뒀어요. .env.local은 .gitignore 때문에 GitHub에 올라가지 않았으니 Vercel에서는 undefined예요. 그래서 /api/menus를 미리 만들다가 build가 멈췄어요. build가 실패한 배포는 주소에 나가지 않아요." + " 로그는 같은 프로젝트를 .env.local 없이 Vercel CLI 69.1.0의 vercel build로 실제로 돌린 출력이에요. Vercel이 배포할 때 하는 단계와 같아요. npm 경고 줄, 진행 줄, 겹친 오류 줄과 at 줄은 줄였어요." + VDRAW)

# localhost on Vercel
o = [sec("local")] + head(P4, "Vercel에 localhost:8000을 적으면 Vercel 서버가 자기 자신에게 물어요")
o.append(nbox(96, 260, 520, 200, "Vercel 서버", VER, "MENU_API_URL=http://localhost:8000", None, fs=36))
o.append(f'<svg{fade(1)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M520,250 C620,120 760,200 600,300" fill="none" stroke="{ERRC}" stroke-width="5" stroke-dasharray="12 10"/><path d="M612,282 L600,300 L622,300" fill="none" stroke="{ERRC}" stroke-width="5"/></svg>')
o.append(label(780, 178, "localhost = 나 자신", ERRC, 1, 26, mono=False))
OFF = RES["buildOff"]["out"]
o.append(p(f"position:absolute;left:96px;top:490px;width:620px;font-family:{MONO};font-size:21px;line-height:1.5;color:{ERRC}", "Error: connect ECONNREFUSED 127.0.0.1:8000<br>Error occurred prerendering page \"/api/menus\"", fade(2)))
o.append(nbox(1300, 260, 524, 200, "내 노트북", MYC, "python -m http.server 8000", None, fs=36))
o.append(p(f"position:absolute;left:1300px;top:490px;width:524px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "덮으면 꺼지고, 인터넷에서 바로 닿는 주소도 없어요", fade(2)))
o.append(arrow(640, 360, 1280, 360, GRAY, 2, 4, 18, dash=True))
o.append(label(960, 330, "닿지 않아요", GRAY, 2, 24, mono=False))
o.append(p(f"position:absolute;left:96px;top:640px;font-size:30px;font-weight:900;color:{BRW}", "그래서 menus.json과 notice.json을 누구나 닿는 https 주소에 둬요", rise(3)))
o.append(chip(96, 700, "cafe-server 레포 (GitHub)", GHC, rise(3), 24))
o.append(arrow(560, 724, 660, 724, GHC, 3, 4, 16))
o.append(chip(680, 700, RAW + "/api/menus.json", BRW, rise(3), 22))
o.append(note(96, 790, 1728, "GitHub에 올린 파일은 raw.githubusercontent.com 주소로 내용을 그대로 받을 수 있어요. 연습용 메뉴 파일을 둘 곳으로 충분해요. 실제 가게라면 백엔드 수업에서 만들 API 서버 주소를 넣어요.", SUB, 26, fade(4)))
W("local", o, "그럼 Vercel에 MENU_API_URL=http://localhost:8000을 넣으면 될까요? 안 돼요. localhost는 지금 이 기기라는 뜻이라서, Vercel 서버에서는 Vercel 서버 자신을 가리켜요. 거기에는 파이썬 서버가 없어서, 내 컴퓨터에서 파이썬 서버를 끄고 build했을 때와 같은 ECONNREFUSED로 build가 멈춰요. 내 노트북의 파이썬 서버는 노트북을 덮으면 꺼지고, 인터넷에서 바로 닿는 주소도 없어요. 그래서 메뉴와 공지 파일을 누구나 닿는 주소에 둬요. React 13강의 cafe-server 폴더를 GitHub 레포로 올리면 raw.githubusercontent.com 주소로 menus.json과 notice.json을 그대로 받을 수 있어요. 주소의 haneul은 예시 계정 이름이에요. 실제 서비스라면 백엔드 수업에서 만드는 API 서버 주소가 들어갈 자리예요." + " 빨간 오류 줄은 내 컴퓨터에서 파이썬 서버를 끄고 npm run build를 쳤을 때 실제로 찍힌 줄이에요.")

# env var
o = [sec("envvar")] + head(P4, "Settings의 Environment Variables에 등록하고 다시 배포해요")
VX, VY, VW, VH = 96, 196, 1260, 620
side = "".join(p(f"height:52px;padding-left:20px;border-radius:8px;font-family:{SANS};font-size:20px;line-height:52px;white-space:nowrap;color:{VBLK if t == 'Environment Variables' else '#666666'};font-weight:{700 if t == 'Environment Variables' else 400};background:{'#F2F2F2' if t == 'Environment Variables' else 'transparent'}", t)
               for t in ("General", "Domains", "Environment Variables", "Git", "Deployment Protection"))
form = p(f"font-family:{SANS};font-size:34px;font-weight:900;color:{VBLK}", "Environment Variables")
for k, (key, val) in enumerate(ENVV):
    form += f'<div style="display:flex;flex-direction:row;gap:16px;margin-top:{30 if k == 0 else 14}px">' + vfield("Name" if k == 0 else "", key, 300, tid=f"ek{k}", fs=19) + vfield("Value" if k == 0 else "", val, 560, tid=f"ev{k}", fs=15) + '</div>'
form += (p(f"margin-top:26px;font-family:{SANS};font-size:20px;font-weight:700;color:#666666", "Environments")
         + '<div style="display:flex;flex-direction:row;gap:30px;margin-top:10px">' + "".join(p(f"font-family:{SANS};font-size:22px;color:{VBLK}", f'<span style="display:inline-block;width:24px;height:24px;border-radius:5px;background:{VBLK};color:#FFFFFF;font-size:18px;line-height:24px;text-align:center;margin-right:10px">✓</span>{t}') for t in ("Production", "Preview", "Development")) + '</div>'
         + '<div style="margin-top:34px;width:160px">' + vbtn("Save", ' id="sv"', True, 160) + '</div>')
inner = vtop("next-cafe") + f'<div style="display:flex;flex-direction:row;padding:30px 30px"><div style="width:270px;flex:none;display:flex;flex-direction:column;gap:6px">{side}</div><div style="flex:1;padding-left:40px">{form}</div></div>'
o.append(vwin(VX, VY, VW, VH, "vercel.com/haneul/next-cafe/settings/environment-variables", inner))
o.append(spot(1, target="ek0", pad=10, r=10))
o.append(spot(2, target="ev0", pad=10, r=10))
o.append(spot_off(3))
o.append(cursor(3, target="sv"))
RX = 1410
o.append(p(f"position:absolute;left:{RX}px;top:196px;font-size:26px;font-weight:900;color:{VER}", "Deployments → ⋯ → Redeploy", fade(4)))
menu = "".join(p(f"height:56px;padding-left:24px;font-family:{SANS};font-size:22px;line-height:56px;color:{VBLK};background:{'#F2F2F2' if t == 'Redeploy' else '#FFFFFF'};font-weight:{700 if t == 'Redeploy' else 400}", t)
               for t in ("Inspect Deployment", "Redeploy", "Copy URL"))
o.append(f'<div{rise(4)} style="position:absolute;left:{RX}px;top:250px;width:414px;border:2px solid #EAEAEA;border-radius:12px;overflow:hidden;background:#FFFFFF;box-shadow:0 12px 30px rgba(0,0,0,.10)">{menu}</div>')
o.append(cursor(5, RX + 200, 250 + 56 + 28))
o.append(card(RX, 500, 414, 300, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "환경 변수는 새 배포부터 적용돼요")
              + p(f"margin-top:12px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "저장만 하면 실패한 배포는 그대로예요. 한 번 다시 배포해요"), 6, VER))
W("envvar", o, "프로젝트의 Settings에서 Environment Variables를 열어요. Name에는 코드에 적은 이름 그대로 MENU_API_URL, Value에는 menus.json이 있는 주소의 앞부분을 넣어요. 코드가 뒤에 /api/menus.json을 붙이니 끝에 /를 붙이지 않아요. " + ("9강에서 만든 NEXT_PUBLIC_SHOP_PHONE도 같이 넣어요. " if len(ENVV) > 1 else "") + "환경은 Production, Preview, Development 셋 다 골라 두고 Save를 눌러요. 공식 문서는 환경 변수를 바꾸면 새 배포부터 적용된다고 해요. 그래서 Deployments에서 실패한 배포 옆의 점 세 개를 눌러 Redeploy해요." + VDRAW)

# build log, success
o = [sec("vlog")] + head(P4, "다시 배포하면 Vercel이 npm install과 npm run build를 끝까지 쳐요")
VL = vlines(RES["vercelBuild"]["out"])
keep = []
for l in VL:
    if l.startswith(("- Environments", "- Cache", "- Partial", "✓ Running next.config", "  Creating", "  Running TypeScript", "  Finished", "  Collecting", "  Finalizing", "○  ", "◐  ", "ƒ  ")) or "up to date" in l or "added " in l:
        continue
    if l[:1] in "┌├└ " and l.strip() and "/menu " not in l and not l.startswith("Route"):
        continue
    keep.append(l)
rows = trunc(rows_of(keep), 1100, 21)
tv, tvh, tvl = term(96, 196, 1100, rows, 21, "Vercel · Build Logs")
o.append(tv)
iv = lambda s_: next(i for i, (k, l) in enumerate(rows) if s_ in l)
for k, (s_, n, t) in enumerate([("Installing dependencies", 1, "1  package.json대로 npm install"), ('Running "npm run build"', 1, "2  내 컴퓨터와 같은 build"), ("메뉴를 물어요", 2, "3  이번에는 GitHub의 menus.json에 물어요"), ("Route (app)", 2, "4  같은 Route 표"), ("Traced Next.js", 3, "5  Vercel 서버에 나눠 올리기")]):
    o.append(lspot(k + 1, 96, 196 + 52, 1100, tvh - 52, tvl(iv(s_)) - 16, n * 31.5 + 1, TERM_BG, VER))
    o.append(tag(1230, tvl(iv(s_)) + (16 if n == 2 else 31 if n == 3 else 0), t, VER, k + 1, 25))
o.append(lspot_off(6))
dep = (f'<div style="padding:22px 28px">' + p(f"font-family:{SANS};font-size:22px;color:#666666", "Status")
       + f'<p id="vst" data-start="● Building" style="font-family:{SANS};font-size:30px;font-weight:700;color:#0A7D32">● Ready</p>'
       + p(f"margin-top:14px;font-family:{SANS};font-size:22px;color:#666666", "Domains") + p(f"font-family:{MONO};font-size:22px;color:{VBLK}", VURL_HOST) + '</div>')
o.append(card(1230, 740, 594, 210, dep, 6, VER).replace("padding:24px 30px", "padding:0"))
o.append(text(6, "vst", "● Ready"))
W("vlog", o, "Redeploy를 누르면 Vercel이 처음부터 다시 해요. Build Logs를 열면 내 컴퓨터에서 본 줄이 그대로 나와요. 먼저 package.json대로 npm install을 하고, Next.js 16.5.1을 알아본 뒤 npm run build를 쳐요. 이번에는 파이썬 서버에 메뉴를 물어요 줄 다음에 오류가 없어요. MENU_API_URL이 GitHub의 menus.json 주소라서 받아 왔어요. 같은 Route 표가 나오고, 끝으로 결과물을 Vercel의 서버 함수와 정적 파일로 나눠 올려요. 1분쯤 지나 상태가 Ready가 되면 https 주소가 생겨요." + " 로그는 같은 프로젝트에서 MENU_API_URL을 공개 주소로 두고 Vercel CLI 69.1.0의 vercel build를 실제로 실행한 출력이에요. npm 경고와 설치 결과 줄, build 중간 줄, Route 표의 다른 주소는 줄였어요." + VDRAW + VURL)

# ok
o = [sec("ok")] + head(P4, "받은 주소로 열면 메뉴가 나와요. 내 노트북을 꺼 둬도요")
bo = Browser(96, 196, 600, "start_public", url=VURL_HOST + "/menu", h_css=600)
o.append(bo.html())
RX = 800
o.append(card(RX, 196, 1024, 250, p(f"font-size:30px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "이 화면을 찍을 때 내 노트북의 파이썬 서버는 꺼져 있었어요")
              + p(f"margin-top:12px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "메뉴와 공지는 GitHub의 파일에서 왔어요. 이제 노트북을 덮어도 가게가 열려 있어요"), 1, BRW))
o.append(phone(RX + 60, 500, 900, 260, VURL_HOST + "/menu", p(f"padding:30px;font-size:28px;font-weight:700;color:{BRW}", "친구에게 이 주소를 보내면 열려요"), rise(2)))
o.append(ring(3, RX + 100, 520, 600, 50, BRW, 5))
o.append(why("https 주소 하나로 누구나, 어디서나 열어요. 1장의 localhost와 달라요", 4))
W("ok", o, "Ready가 되면 받은 주소의 /menu를 열어요. 메뉴 네 장과 공지가 나와요. 이 화면을 찍을 때 내 노트북의 파이썬 서버는 꺼 둔 상태였어요. 메뉴와 공지는 GitHub에 올린 파일에서 왔어요. 이제 1장에서 친구에게 보냈던 localhost 대신 vercel.app 주소를 보내면 친구 휴대폰에서도 열려요." + " 화면은 MENU_API_URL을 raw.githubusercontent.com 주소로 두고 build한 뒤 파이썬 서버를 끈 채 npm start로 띄워 찍은 실제 화면이에요." + VURL + SHOT)
