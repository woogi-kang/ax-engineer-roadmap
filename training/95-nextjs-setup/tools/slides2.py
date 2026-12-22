# Slides of deck 95: part 4 (dev server), the Vite comparison, part 5 (errors), part 6 (real situations), recap,
# table of contents and deck.json. Run through gen.py after slides.py.

P4, P5, P6 = "4 · 개발 서버 켜기", "5 · 오류와 함정", "6 · 실제 상황"
DEV = LN("dev")
NEXT96, NEXT97 = "3강", "4강"

# =====================================================================================================================
# Part 4
# =====================================================================================================================
o = [sec("dev")] + head(P4, "npm run dev가 켜지면 Local 주소를 열어요")
t = TT(96, 196, 1000, [cmd("next-cafe", "npm run dev")] + lines(DEV), 27, prompt=False, tid="dev-t")
o.append(t.html())
i_v = t.find("Next.js 16.5.1")
i_l = t.find("Local:")
i_n = t.find("Network:")
i_r = t.find("Ready in")
i_c = t.find("Cache Components enabled")
o.append(t.boxw(1, i_v, "▲", NXC, chars=len("▲ Next.js 16.5.1 (Turbopack)")))
o.append(tag(t.left + t.w + 26, t.cy(i_v), "버전과 번역 도구 Turbopack", NXC, 1, 26, w=700))
o.append(t.boxw(2, i_l, "- Local:", PAGEC, chars=len("- Local:         http://localhost:3000")))
o.append(tag(t.left + t.w + 26, t.cy(i_l), "내 컴퓨터에서 열 주소", PAGEC, 2, 26))
o.append(tag(t.left + t.w + 26, t.cy(i_n), "같은 와이파이의 휴대폰에서 열 주소", GRAY, 2, 26))
o.append(t.boxw(3, i_r, "✓ Ready", GR, chars=len("✓ Ready in 194ms")))
o.append(tag(t.left + t.w + 26, t.cy(i_r), "준비 끝, 이제 열어요", GR, 3, 26))
o.append(t.boxw(4, i_c, "- Cache", GRAY, n=4, chars=36))
o.append(tag(t.left + t.w + 26, t.cy(i_c + 1), "추천 기본값으로 켠 기능 목록", GRAY, 4, 26))
bd = Browser(1150, 740, 674, "home.png", "localhost:3000", h_css=240, y0=520, x0=0, w_css=800, attrs=rise(5), tid="dev-b")
o.append(bd.html())
o.append(ring(6, bd.left + 38 * bd.s - 20, bd.top + BAR + 202 * bd.s - 20, 40, 40, NXC, 5))
o.append(p(f"position:absolute;left:{t.left}px;top:{t.top + t.h + 40}px;width:1000px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "왼쪽 아래 N 버튼은 개발 서버에서만 보이는 Next.js 도구 버튼이에요. 오류가 나면 여기에 빨간 숫자가 붙어요.", rise(6)))
W("dev", o, "next-cafe 폴더에서 npm run dev를 쳤어요. React 2강의 Vite보다 줄이 조금 많아요. 맨 위 줄은 Next.js 16.5.1이 켜졌고, 파일을 번역하는 도구로 Turbopack을 쓴다는 뜻이에요. React 3강에서 Vite가 tsx 파일을 자바스크립트로 바꿔 줬던 일을 Next.js에서는 Turbopack이 해요. Local 줄의 localhost 3000번이 내 컴퓨터에서 열 주소예요. Network 줄은 같은 와이파이에 있는 휴대폰에서 열 때 쓰는 주소예요. Ready가 나오면 준비가 끝났어요. 그 아래 Cache Components와 Partial Prefetching, agentFeedback은 추천 기본값으로 켠 기능 목록이에요. 브라우저 왼쪽 아래의 N 버튼은 개발 서버에서만 보이는 Next.js 도구 버튼이에요. 오류가 나면 여기에 빨간 Issue 숫자가 붙어요. 끌 때는 React 2강처럼 터미널에서 Ctrl과 C를 눌러요." + REAL + NET + SHOT)

# ---- Fast Refresh ----
o = [sec("refresh")] + head(P4, "page.tsx를 저장하면 새로고침 없이 화면이 바뀌어요")
pe = R["page_edit"]
pel = flines(pe)
i_h1 = next(i for i, l in enumerate(pel) if "<h1" in l)
ee = ed("app/page.tsx", pe, 96, 196, 900, fs=22, a=i_h1 - 1, b=i_h1 + 4, start=i_h1)
o.append(ee.html())
o.append(ee.lsp(1, 2, 1, PAGEC))
tr = TT(96, ee.top + ee.h + 28, 900, lines(LN("dev_get", after=" GET / 200")), 22, prompt=False, minfs=18, tid="rf-t")
o.append(tr.html())
ic = tr.find("Compiled in")
o.append(tr.boxw(2, ic, "✓ Compiled", GR, chars=len("✓ Compiled in 16ms")))
o.append(tag(tr.left, tr.top + tr.h + 40, "저장하자마자 다시 번역하고 화면에 보냈어요", GR, 2, 26, lead=False))
RX0, RY0, RW, RH_ = 200, 100, 480, 380
CW, CH = 784, int(56 + RH_ * 784 / RW)
SHOT_W = 784
im_b = f'<img src="{shot_uri("home.png", RH_, RY0, RX0, RW)}" style="position:absolute;left:0;top:56px;width:{SHOT_W}px;height:{CH - 56}px">'
im_a = f'<img src="{shot_uri("home-after.png", RH_, RY0, RX0, RW)}" style="position:absolute;left:0;top:56px;width:{SHOT_W}px;height:{CH - 56}px">'
barh = (f'<div style="position:absolute;left:0;top:0;width:{SHOT_W}px;height:56px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px;box-sizing:border-box">'
        + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
        + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043", "localhost:3000") + '</div>')
o.append(compare("rf-cmp", 1040, 196, CW, CH, barh + im_b, barh + im_a, 50))
o.append(p(f"position:absolute;left:1040px;top:{196 + CH + 20}px;width:{CW}px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "가운데 막대를 끌어서 저장 전과 후를 비교해요. 왼쪽이 전, 오른쪽이 후예요.", rise(3)))
W("refresh", o, "page.tsx의 h1 글자를 우리 카페에 어서 오세요로 바꾸고 저장했어요. 브라우저는 새로고침하지 않았는데 제목이 바로 바뀌어요. React 2강에서 Vite의 HMR로 보던 것과 같은 일이고, Next.js에서는 Fast Refresh라고 불러요. 터미널에는 Compiled in 16ms 줄과 GET 빗금 200 줄이 새로 찍혀요. 저장하자마자 다시 번역하고 화면에 보냈다는 뜻이에요. 오른쪽 그림은 가운데 막대를 끌어 저장 전과 후를 비교하는 눌러 보기예요. 실제로 바꾼 것은 제목 한 줄뿐이라 나머지는 그대로예요." + PRET + REAL + " 브라우저는 처음 연 뒤 한 번도 새로 불러오지 않았어요(Playwright로 셌어요)." + SHOT)

# ---- build and start ----
o = [sec("build")] + head(P4, "올릴 때는 npm run build 뒤 npm start")
BL_ = LN("build")
DROPB = ("Running next.config", "- Cache Components", "- Partial Prefetching", "- Experiments", "✓ agentFeedback")
keepb = [l for l in BL_ if not re.match(r"\s*Generating static pages using 3 workers \([123]/4\)", ltext(l)) and not ltext(l).strip().startswith(DROPB)]
keepb = [l for k_, l in enumerate(keepb) if ltext(l).strip() or (k_ and ltext(keepb[k_ - 1]).strip())]
tb = TT(96, 196, 1000, [cmd("next-cafe", "npm run build")] + lines(keepb[3:]), 22, prompt=False, minfs=18, tid="bd-t")
o.append(tb.html())
irt = tb.find("Route (app)")
ist = tb.find("(Static)")
o.append(tb.boxw(1, irt, "Route", GEN, n=3, chars=20))
o.append(tag(tb.left + 400, tb.cy(irt + 1), "만든 페이지 목록", GEN, 1, 26))
o.append(tb.boxw(2, ist, "○", GEN, chars=len(ltext(tb.items[ist][1]).strip())))
ts = TT(1140, 196, 684, [cmd("next-cafe", "npm start")] + lines(LN("start")[3:7]), 22, prompt=False, attrs=rise(3), tid="st-t")
o.append(ts.html())
T2 = [("npm run dev", "만들면서 보기", "저장하면 바로 바뀌어요"), ("npm run build", "올릴 파일 만들기", ".next 폴더에 담겨요"), ("npm start", "만든 파일로 켜기", "고쳐도 안 바뀌어요")]
yy = ts.top + ts.h + 40
for k, (c_, a_, b_) in enumerate(T2):
    o.append(f'<div{rise(4)}{DELAY(k * 90)} style="position:absolute;left:1140px;top:{yy + k * 104}px;width:684px;height:92px;display:flex;flex-direction:row;align-items:center;gap:20px;border-bottom:2px solid {LINE}">'
             + p(f"width:250px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{PAGEC if k == 0 else GEN}", e(c_))
             + f'<div style="display:flex;flex-direction:column">' + p(f"font-size:26px;font-weight:700;color:{INK}", e(a_)) + p(f"font-size:22px;color:{SUB}", e(b_)) + '</div></div>')
o.append(why("build로 미리 만들어 두면 사람이 열 때마다 번역하지 않아서 빨라요", 5))
W("build", o, "수업 중에는 npm run dev만 쓰지만, 남에게 보여 줄 때는 두 명령을 써요. npm run build는 올릴 파일을 만드는 명령이에요. TypeScript 검사까지 하고, 끝에 만든 페이지 목록을 보여 줘요. 동그라미 표시는 미리 만들어 둔 정적 페이지라는 뜻이에요. 결과는 React 3강의 dist 폴더 대신 점 next 폴더에 담겨요. npm start는 그 결과물로 서버를 켜요. 주소는 똑같이 3000번이지만, 이제는 파일을 고쳐도 화면이 바뀌지 않아요. 다시 build해야 해요. React 3강의 Vite는 build 결과가 그냥 파일이라 서버 없이 올릴 수 있었고, Next.js는 next start라는 서버가 그 결과물을 보내 줘요. 배포는 뒤의 챕터에서 다뤄요." + REAL + " build 출력의 진행 줄 세 개(1/4~3/4)와 앞 장에서 본 기능 목록 네 줄은 빼고 보여 줘요. 6파트의 컴포넌트를 옮긴 다음에 친 build예요.")

# =====================================================================================================================
# compared with Vite
# =====================================================================================================================
o = [sec("vs")] + head("Vite 프로젝트와 비교", "같은 일을 하는 파일끼리 짝을 지었어요")
VS = [("만들기 명령", "npm create vite@latest", "npx create-next-app@latest", INK, INK),
      ("첫 HTML", "index.html", "app/layout.tsx", WEB, LAYC),
      ("화면을 그리는 코드", "src/main.tsx", "(없음, Next.js가 해요)", MAINC, GRAY),
      ("첫 화면 내용", "src/App.tsx", "app/page.tsx", APPC, PAGEC),
      ("CSS", "src/index.css", "app/globals.css", CSSC, CSSC),
      ("그림 파일", "public/", "public/", PUB, PUB),
      ("설정", "vite.config.ts", "next.config.ts", CFG, CFG),
      ("build 결과", "dist/", ".next/", GEN, GEN),
      ("개발 서버 주소", "localhost:5173", "localhost:3000", INK, INK)]
o.append(p(f"position:absolute;left:520px;top:196px;width:600px;font-size:28px;font-weight:900;color:{GRAY}", "Vite (React 2강, 3강의 my-cafe)"))
o.append(p(f"position:absolute;left:1180px;top:196px;width:640px;font-size:28px;font-weight:900;color:{NXC}", "Next.js (오늘의 next-cafe)"))
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:250px;width:1728px">'
         + "".join(f'<div style="height:76px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                   + p(f"width:424px;flex:none;font-size:27px;font-weight:700;color:{INK}", e(a_))
                   + p(f"width:660px;flex:none;font-family:{MONO};font-size:27px;font-weight:700;color:{c1}", e(v_))
                   + p(f"flex:1;font-family:{MONO if not n_.startswith('(') else SANS};font-size:27px;font-weight:700;color:{c2}", e(n_)) + '</div>'
                   for a_, v_, n_, c1, c2 in VS) + '</div>')
o.append(tint(2, 96, 250 + 76 * 2, 1728, 76, MAINC, 0.10))
o.append(caption("Next.js에는 main.tsx와 #root가 없어요. 틀은 layout, 내용은 page가 맡아요", 960, 2))
W("vs", o, "React 2강, 3강의 Vite 프로젝트와 오늘 만든 Next.js 프로젝트를 나란히 놓았어요. 같은 일을 하는 파일끼리 한 줄에 적었어요. 첫 HTML은 index.html 대신 layout.tsx가 맡고, 첫 화면 내용은 App.tsx 대신 page.tsx가 맡아요. CSS는 globals.css, 그림은 똑같이 public 폴더예요. 설정 파일은 vite.config.ts 대신 next.config.ts, build 결과는 dist 대신 점 next 폴더, 개발 서버 주소는 5173 대신 3000이에요. 가장 큰 차이는 셋째 줄이에요. Vite에서는 main.tsx가 App을 root 칸에 그리는 코드를 직접 적었는데, Next.js에는 그 파일이 없어요. Next.js가 layout과 page를 알아서 합쳐요.")

# ---- page source ----
o = [sec("source")] + head("Vite 프로젝트와 비교", "소스 보기에 화면 글자가 이미 들어 있어요")
raw82 = json.load(open(os.path.join(HERE, "..", "..", "82-react-structure", "tools", "out", "res.json")))["raw"]
r82 = raw82.rstrip("\n").split("\n")
b0 = next(i for i, l in enumerate(r82) if "<body>" in l)
seg82 = [l if len(l) <= 50 else l[:49] + "…" for l in r82[b0 - 1:]]


def srcpane(left, top, w, h, rows, fs=20, tid=None, attrs="", hl=None):
    lh = fs * 1.55
    out = []
    for i, l in enumerate(rows):
        html_ = e(l) if l else "&#160;"
        if hl and hl in l:
            html_ = e(l).replace(e(hl), f'<span style="background:#FFE9A8;color:{INK};font-weight:700">{e(hl)}</span>')
        out.append(p(f"position:absolute;left:24px;top:{60 + i * lh:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:#1F1F1F", html_))
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            + f'<div style="height:44px;background:#F1F3F4;border-bottom:1px solid #DADCE0">' + p(f"padding-left:20px;font-family:{SANS};font-size:19px;line-height:44px;color:#5F6368", "view-source:" + ("localhost:5173" if "root" in "".join(rows) else "localhost:3000")) + '</div>'
            + "".join(out) + '</div>')


o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{GRAY}", "Vite (React 3강)"))
o.append(srcpane(96, 244, 700, 300, seg82, 21, "src82"))
o.append(box(1, 96 + 24 + 4 * 0.6 * 21 - 6, 244 + 60 + 2 * 21 * 1.55 - 2, len('<div id="root"></div>') * 0.6 * 21 + 12, 21 * 1.55 + 4, RED, 4, 8))
o.append(p(f"position:absolute;left:96px;top:570px;width:700px;font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "빈 #root만 오고, 화면 글자는 브라우저가 JS를 실행한 뒤에 생겨요.", rise(1)))
raw = R["raw"]
hi = raw.find("우리 카페에 어서 오세요")
s0 = raw.rfind("<h1", 0, hi)
s1 = raw.find("</h1>", hi) + 5
import textwrap
hs = raw.find(">", s0) + 1
wr = (textwrap.wrap(raw[s0:hs], 62, break_on_hyphens=False) + [raw[hs:s1]]
      + textwrap.wrap(raw[s1:s1 + 110], 62, break_on_hyphens=False))
o.append(p(f"position:absolute;left:880px;top:196px;font-size:28px;font-weight:900;color:{NXC}", "Next.js (오늘)"))
o.append(srcpane(880, 244, 944, 60 + (len(wr) + 2) * 33 + 20, ["…"] + wr + ["…"], 21, "srcnx", rise(2), hl="우리 카페에 어서 오세요"))
o.append(p(f"position:absolute;left:880px;top:{244 + 60 + (len(wr) + 2) * 33 + 50}px;width:944px;font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "서버가 page.tsx를 미리 실행해서, 받은 HTML에 h1 글자가 이미 들어 있어요.", rise(2)))
o.append(caption("1강에서 본 차이를 내 프로젝트의 소스 보기로 확인할 수 있어요", 960, 3))
W("source", o, "두 프로젝트에서 브라우저의 소스 보기를 열어 비교했어요. 소스 보기는 서버가 보낸 HTML 그대로예요. 왼쪽 React 3강의 Vite 프로젝트는 body에 빈 root 칸과 script 한 줄뿐이었어요. 화면 글자는 브라우저가 자바스크립트를 실행한 다음에 생겼어요. 오른쪽 Next.js 프로젝트의 소스에는 h1 태그와 우리 카페에 어서 오세요 글자가 이미 들어 있어요. 서버가 page.tsx를 미리 실행해서 HTML로 만들어 보냈기 때문이에요. 1강에서 본 차이를 내 프로젝트에서 직접 확인한 거예요. 소스는 한 줄로 길게 붙어 있어서 글자가 있는 부분만 잘라 칸에 맞춰 접었어요." + " 오른쪽은 개발 서버에 curl로 받은 실제 HTML이고, 왼쪽은 React 3강의 실제 소스예요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("enode")] + head(P5, "Node 18에서는 npm run dev가 멈춰요")
tn = TT(96, 200, 1300, [cmd("next-cafe", "node -v")] + lines(LN("e_node18_v")) + [cmd("next-cafe", "npm run dev")] + lines(LN("e_node18")), 30, prompt=False, tid="en-t")
o.append(tn.html())
ie = tn.find("You are using")
o.append(tn.boxw(1, ie, "You are using", RED, chars=len(ltext(tn.items[ie][1]))))
o.append(shake(1, "en-t"))
o.append(tag(96, tn.top + tn.h + 46, "Next.js 16은 Node.js 20.9 이상이 있어야 켜져요", RED, 1, 30, lead=False))
tf = TT(96, tn.top + tn.h + 110, 1300, [cmd("next-cafe", "nvm use 26"), cmd("next-cafe", "npm run dev")] + lines(LN("dev")[3:7]), 28, prompt=False, attrs=rise(2), tid="en-f")
o.append(tf.html())
o.append(tag(tf.left + tf.w + 30, tf.cy(0), "React 1강의 nvm으로 수업 버전 26을 써요", GR, 2, 28, w=380))
W("enode", o, "create-next-app은 Node.js 18에서도 끝까지 만들어져요. 그런데 npm run dev를 치면 You are using Node.js 18.20.8 줄과 함께 멈춰요. Next.js를 쓰려면 Node.js 20.9 이상이 필요하다는 뜻이에요. React 1강에서 Vite 만들기가 Node 18에서 멈췄던 것과 같은 종류의 오류예요. React 1강에서 배운 nvm으로 수업 버전 26을 쓰면 돼요. nvm use 26을 쳐요. Windows의 nvm-windows도 같은 명령이고, 관리자 권한 없이 쳐도 돼요. Windows에서는 고른 버전이 새 터미널에도 남아요. 그다음 npm run dev를 다시 치면 켜져요." + REAL + " 아래 칸의 nvm use 줄은 nvm이 찍는 안내 한 줄을 빼고 보여 줘요. 위 칸은 Node.js 18.20.8로 실제로 실행했어요.")

o = [sec("ename")] + head(P5, "이름에 대문자를 쓰거나, 같은 폴더가 있으면 안 만들어져요")
tu = TT(96, 200, 1728, [cmd("~", "npx create-next-app@latest NextCafe --yes")] + lines(LN("e_upper")), 28, prompt=False, tid="eu-t")
o.append(tu.html())
iu = tu.find("capital")
o.append(tu.boxw(1, iu, "name can no longer contain capital letters", RED))
o.append(tag(96, tu.top + tu.h + 40, "폴더 이름은 소문자와 - 로: next-cafe", GR, 1, 28, lead=False))
EX = LN("e_exists")
xa = next(i for i, l in enumerate(EX) if "could conflict" in ltext(l))
xb = next(i for i, l in enumerate(EX) if "Either try" in ltext(l))
lst = [l for l in EX[xa + 1:xb] if ltext(l).strip()]
EX = EX[:xa + 1] + lst[:4] + [[[f"  ⋯ {len(lst) - 4}개 더", "default", False, True]]] + [[]] + EX[xb:]
te = TT(96, tu.top + tu.h + 100, 1100, [cmd("~", "npx create-next-app@latest next-cafe --yes")] + lines(EX), 22, prompt=False, minfs=18, attrs=rise(2), tid="ee-t")
o.append(te.html())
ie1 = te.find("could conflict")
ie2 = te.find("Either try")
o.append(te.boxw(2, ie1, "The directory", RED, chars=len(ltext(te.items[ie1][1]))))
o.append(te.boxw(3, ie2, "Either try", OR, chars=len(ltext(te.items[ie2][1]))))
o.append(p(f"position:absolute;left:1260px;top:{te.top + 20}px;width:560px;font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "이미 있는 next-cafe와 겹쳐요.", rise(2)))
o.append(p(f"position:absolute;left:1260px;top:{te.top + 90}px;width:560px;font-size:27px;line-height:1.5;color:{GR};font-weight:700;word-break:keep-all", "다른 이름을 쓰거나 원래 폴더를 지운 뒤 다시 쳐요.", rise(3)))
o.append(p(f"position:absolute;left:1260px;top:{te.top + 200}px;width:560px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "--yes는 질문 없이 기본값으로 만드는 옵션이에요. 오류 장면을 짧게 보이려고 붙였어요.", rise(3)))
W("ename", o, "만들기 명령에서 자주 나는 오류 두 가지예요. 위는 폴더 이름에 대문자를 쓴 경우예요. npm 이름 규칙 때문에 대문자를 쓸 수 없다는 뜻이에요. React 1강의 npm init에서 본 규칙과 같아요. 소문자와 줄표로 next-cafe처럼 적어요. 아래는 next-cafe 폴더가 이미 있는데 같은 이름으로 또 만든 경우예요. 겹칠 수 있는 파일 목록을 보여 주고 멈춰요. 마지막 줄의 안내대로 다른 이름을 쓰거나, 원래 폴더가 필요 없으면 지우고 다시 쳐요. 두 명령 끝의 --yes는 질문 없이 기본값으로 만드는 옵션이에요. 오류 장면을 짧게 보이려고 붙였어요." + REAL + " 겹치는 파일 목록은 앞의 네 줄만 남기고 접었어요.")

o = [sec("eport")] + head(P5, "서버를 두 번 켜면 3001번이 되거나 멈춰요")
tw_ = TT(96, 250, 1060, [cmd("next-cafe", "npm run dev")] + lines(LN("e_twice")[3:]), 21, prompt=False, minfs=18, tid="et-t")
o.append(tw_.html())
ia = tw_.find("Another next dev")
o.append(tw_.boxw(1, ia, "⨯ Another", RED, chars=len(ltext(tw_.items[ia][1]))))
ik = tw_.find("or run kill")
o.append(tw_.boxw(2, ik, "or run kill", OR, chars=len(ltext(tw_.items[ik][1]))))
o.append(sat_label(96, 196, "같은 프로젝트를 한 번 더", RED, "", 26))
tp = TT(1200, 250, 624, [cmd("test-cafe", "npm run dev")] + lines(LN("e_port")[3:7]), 20, prompt=False, minfs=18, attrs=rise(3), tid="ep-t")
o.append(tp.html())
o.append(sat_label(1200, 196, "다른 프로젝트", OR, rise(3), 26))
iw = tp.find("Port 3000")
o.append(tp.boxw(3, iw, "⚠", OR, chars=len("⚠ Port 3000 is in use")))
o.append(p(f"position:absolute;left:1200px;top:{tp.top + tp.h + 30}px;width:624px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "다른 프로젝트는 3001번으로 켜져요. 주소를 잘못 열지 않게 Local 줄을 봐요.", rise(3)))
o.append(p(f"position:absolute;left:1200px;top:{tp.top + tp.h + 160}px;width:624px;font-size:26px;line-height:1.5;color:{GR};font-weight:700;word-break:keep-all", "같은 프로젝트는 이미 켠 터미널을 찾아 그대로 쓰거나 Ctrl+C로 끄고 다시 켜요.", rise(4)))
W("eport", o, "터미널을 여러 개 열다 보면 서버를 두 번 켜는 일이 생겨요. 왼쪽은 next-cafe 서버가 켜져 있는데 같은 폴더에서 npm run dev를 또 친 경우예요. Another next dev server is already running, 이미 켜진 서버가 있다고 알려 주고 멈춰요. 이미 켠 서버의 주소와 번호도 알려 줘요. 그 터미널을 찾아 그대로 쓰거나, Ctrl과 C로 끄고 다시 켜요. 안내에 나온 kill 명령은 터미널을 못 찾을 때만 써요. 오른쪽은 다른 프로젝트를 켠 경우예요. 3000번을 이미 쓰고 있어서 3001번으로 켜요. React 2강의 Vite가 5174번으로 옮겼던 것과 같아요. 주소를 잘못 열지 않게 Local 줄을 꼭 봐요." + REAL + NET)

o = [sec("enoexport")] + head(P5, "export default를 빼면 화면 대신 빨간 창이 떠요")
nx = R["page_noexport"]
en = ed("app/page.tsx", nx, 96, 196, 960, fs=22)
o.append(en.html())
o.append(en.ringw(1, 0, "", "function Home()", RED, 4))
o.append(tag(en.left, en.top + en.h + 40, "앞에 export default가 없어요", RED, 1, 28, lead=False))
bn = Browser(1100, 196, 724, "noexport.png", "localhost:3000", h_css=170, y0=74, x0=110, w_css=720, tid="en-b")
o.append(bn.html())
o.append(box(2, *bn.rect([140, 180, 402, 26], 6), RED, 4, 8))
errl = next(x["message"] for x in R["devlog"] if x["level"] == "ERROR" and "default export" in x["message"])
tt_ = TT(1100, bn.top + bn.h + 30, 724, [("line", [[errl, "red", False, False]])], 19, prompt=False, minfs=15, attrs=rise(2))
o.append(tt_.html())
o.append(p(f"position:absolute;left:96px;top:{en.top + en.h + 110}px;width:960px;font-size:28px;line-height:1.5;color:{GR};font-weight:700;word-break:keep-all", "고치기: export default function Home() 로 다시 적어요", rise(3)))
o.append(p(f"position:absolute;left:96px;top:{en.top + en.h + 180}px;width:960px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "React 6강의 컴포넌트는 export default를 빼면 import에서 오류가 났어요. page.tsx는 import하는 곳이 없어도 Next.js가 default를 찾아요.", rise(3)))
W("enoexport", o, "page.tsx의 함수 앞에서 export default를 지우고 저장했어요. 브라우저에는 화면 대신 빨간 오류 창이 떠요. The default export is not a React Component, default로 내보낸 것이 React 컴포넌트가 아니라는 뜻이에요. 내보낸 것이 아예 없으니 컴포넌트를 찾지 못한 거예요. 터미널에도 같은 줄이 빨갛게 찍혀요. React 6강에서는 export default를 빼면 import하는 쪽에서 오류가 났어요. page.tsx는 우리가 import하지 않지만, Next.js가 이 파일을 열어서 default로 내보낸 함수를 찾아요. 그래서 page.tsx에는 export default가 꼭 있어야 해요. 지금 열어 보면 오류 창의 버전 옆에 (stale)이 붙어 있을 수 있어요. 더 새 버전의 Next.js가 나왔다는 표시라서 수업은 그대로 해도 돼요." + PRET + SHOT + " 오른쪽 아래 줄은 개발 서버 기록에 남은 실제 터미널 줄이에요.")

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("xcafe")] + head(P6, "우리 카페 첫 화면: page.tsx와 layout.tsx만 고쳐요")
pc = R["page_cafe"]
lc = R["layout_cafe"]
e1 = ed("app/page.tsx", pc, 96, 196, 1000, fs=18)
o.append(e1.html())
lcl = flines(lc)
im0 = next(i for i, l in enumerate(lcl) if "export const metadata" in l)
ihl = next(i for i, l in enumerate(lcl) if 'lang="ko"' in l)
e2 = ed("app/layout.tsx", lc, 96, e1.top + e1.h + 20, 1000, fs=18, a=im0, b=im0 + 4, start=im0 + 1)
o.append(e2.html())
e3 = ed("app/layout.tsx", lc, 96, e2.top + e2.h + 16, 1000, fs=18, a=ihl - 1, b=ihl + 1, start=ihl)
o.append(e3.html())
o.append(e2.under(2, 1, '  title: "', "우리 카페", LAYC))
o.append(e3.under(3, 1, '      lang="', "ko", LAYC))
bc = Browser(1150, 196, 674, "cafe.png", "localhost:3000", h_css=180, y0=0, x0=300, w_css=600, tab="우리 카페", tid="xc-b")
o.append(bc.html())
o.append(box(1, *bc.rect([420, 36, 360, 80], 10), PAGEC, 4, 8))
o.append(box(2, bc.left + 106, bc.top + 4, 308, 40, LAYC, 4, 10))
o.append(p(f"position:absolute;left:1150px;top:{bc.top + bc.h + 40}px;width:674px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "화면 글자는 page.tsx, 탭 이름과 lang은 layout.tsx예요.", rise(3)))
o.append(p(f"position:absolute;left:1150px;top:{bc.top + bc.h + 130}px;width:674px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "lang=\"ko\"는 HTML과 CSS 1강에서 html 태그에 적던 그 속성이에요. 화면 낭독기가 한국어로 읽어요.", rise(3)))
W("xcafe", o, "첫 실제 상황이에요. 템플릿 화면을 우리 카페 첫 화면으로 바꿔요. 화면 내용은 page.tsx를 고쳐요. React 5강의 Tailwind class로 배경과 제목, 영업시간 한 줄을 적었어요. 탭 이름은 layout.tsx의 metadata에서 title을 우리 카페로 바꿔요. description도 우리 카페 소개로 바꿨어요. html 태그의 lang은 en에서 ko로 바꿔요. HTML과 CSS 1강에서 배운 그 속성이에요. 저장하면 화면과 탭 이름이 바로 바뀌어요. React 3강에서는 탭 이름을 index.html의 title 태그에서 바꿨는데, Next.js에서는 layout.tsx의 metadata에서 바꿔요." + PRET + SHOT)

o = [sec("xcomp")] + head(P6, "React 6강에서 만든 컴포넌트를 옮겨 와 @/ 로 불러요")
pcm = R["page_comp"]
ecm = ed("app/page.tsx", pcm, 96, 196, 1000, fs=20)
o.append(ecm.html())
for k in range(3):
    o.append(ecm.under(1, k, 'import Header from "' if k == 0 else ('import MenuList from "' if k == 1 else 'import Footer from "'), "@/", OR))
o.append(tag(ecm.left, ecm.top + ecm.h + 34, "@/ 는 프로젝트 맨 위 폴더(next-cafe)예요", OR, 1, 26, lead=False))
FT0 = ecm.top + ecm.h + 84
o.append(sat_label(96, FT0, "next-cafe/", INK, rise(2), 26))
for k, (n_, c_, d) in enumerate([("app/", LAYC, 1), ("page.tsx", PAGEC, 2), ("components/", OR, 1), ("Header.tsx  MenuList.tsx  Footer.tsx  OrderButton.tsx", OR, 2)]):
    o.append(tree_row(96, FT0 + 36 + k * 40, n_, c_, d, 22, rise(2) + DELAY(k * 70)))
o.append(p(f"position:absolute;left:310px;top:{FT0 + 36 + 2 * 40}px;font-size:22px;line-height:50px;color:{SUB};white-space:nowrap", "← React 6강에서 만든 모양 그대로", rise(2)))
bcm = Browser(1150, 196, 674, "comp.png", "localhost:3000", h_css=725, y0=0, tid="xm-b")
o.append(bcm.html())
bad = Browser(1150, 740, 674, "badpath.png", "localhost:3000", h_css=170, y0=74, x0=110, w_css=720, attrs=rise(3), tid="xb-b")
o.append(bad.html())
o.append(box(3, *bad.rect([140, 180, 440, 26], 6), RED, 4, 8))
o.append(p(f"position:absolute;left:1150px;top:{bad.top - 40}px;font-size:22px;font-weight:700;color:{RED}", "@/component 로 s를 빠뜨리면", rise(3)))
o.append(why("@/ 로 적으면 page.tsx가 어느 폴더 깊이에 있든 ../ 를 세지 않고 같은 경로로 불러요", 4))
W("xcomp", o, "두 번째 실제 상황이에요. React 6강에서 Vite 프로젝트에 만든 Header, MenuList, Footer, OrderButton 컴포넌트를 Next.js로 옮겨요. next-cafe 맨 위에 components 폴더를 만들고, React 6강에서 만든 모양 그대로 네 파일을 넣었어요. React 14강까지 고친 my-cafe의 components를 복사하면 useState와 useEffect 때문에 빌드 오류가 나요. 그 까닭은 5강에서 봐요. 6강 모양 코드는 README 실습 7번에 있어요. page.tsx에서는 at 빗금 components로 불러요. at 빗금은 프로젝트 맨 위 폴더를 뜻하는 짧은 경로예요. 3파트의 tsconfig.json에 적혀 있던 별명이에요. React 6강처럼 점 점 빗금으로 적어도 되지만, 페이지가 폴더 안쪽으로 깊어지면 점 점을 몇 번 적을지 세야 해요. 저장하면 React 6강의 메뉴판이 그대로 나와요. 아래 작은 창은 components의 s를 빠뜨린 경우예요. Module not found, 그 경로를 찾을 수 없다는 빨간 창이 떠요. React 6강에서 본 Vite의 Failed to resolve import와 같은 오류예요." + PRET + SHOT)

o = [sec("xwhich")] + head(P6, "무엇을 바꾸려면 어느 파일을 열까요")
WH = [("첫 화면의 글자와 모양", "app/page.tsx", PAGEC),
      ("브라우저 탭 이름, html의 lang", "app/layout.tsx", LAYC),
      ("모든 페이지에 쓰는 CSS", "app/globals.css", CSSC),
      ("로고 그림 넣기", "public/ 에 파일을 두고 /이름", PUB),
      ("부품 더 받기, 명령 이름", "package.json (npm install)", CFG),
      ("Next.js 기능 켜고 끄기", "next.config.ts", CFG)]
for k, (q_, f_, c_) in enumerate(WH):
    y = 210 + k * 116
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:760px;height:96px;font-size:31px;font-weight:700;line-height:96px;color:{INK};border-bottom:2px solid {LINE}", e(q_), rise(1) + DELAY(k * 60)))
    o.append(arrow(880, y + 48, 960, y + 48, GRAY, 2, 4, 14))
    o.append(p(f"position:absolute;left:990px;top:{y}px;width:834px;height:96px;font-family:{MONO};font-size:30px;font-weight:700;line-height:96px;color:{c_};border-bottom:2px solid {LINE};white-space:nowrap", e(f_), rise(2) + DELAY(k * 90)))
o.append(caption("수업에서 고치는 파일은 대부분 app 폴더 안에 있어요", 960, 3))
W("xwhich", o, "마지막 실제 상황은 고칠 파일 고르기예요. 화면이 이상하거나 바꾸고 싶을 때 어느 파일부터 열지 정리했어요. 첫 화면의 글자와 모양은 page.tsx, 탭 이름과 lang은 layout.tsx, 모든 페이지에 쓰는 CSS는 globals.css예요. 로고 그림은 public에 두고 빗금 이름으로 불러요. 부품을 더 받으면 package.json이 바뀌고, Next.js 기능을 켜고 끄는 것은 next.config.ts예요. 수업에서 고치는 파일은 대부분 app 폴더 안에 있어요. React 3강의 고칠 파일 고르기와 나란히 보면 index.html 줄이 layout.tsx로 옮겨 온 것만 달라요.")

# =====================================================================================================================
# recap and cheat sheet
# =====================================================================================================================
o = [sec("recap")] + head("정리", "오늘 배운 것과 다음 챕터")
RC = [("npx create-next-app@latest 이름", "프로젝트 만들기. 추천 기본값 Yes"),
      ("npm run dev", "개발 서버 localhost:3000, 저장하면 바로 바뀌어요"),
      ("app/layout.tsx", "모든 페이지를 감싸는 틀: html, body, metadata"),
      ("app/page.tsx", "주소 / 의 화면. export default가 꼭 있어야 해요"),
      ("npm run build, npm start", "올릴 파일 만들고, 그 파일로 켜기"),
      ("@/", "프로젝트 맨 위 폴더에서 시작하는 짧은 경로")]
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:200px;width:1728px">'
         + "".join(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                   + p(f"width:640px;flex:none;font-family:{MONO};font-size:29px;font-weight:700;color:{[NXC, PAGEC, LAYC, PAGEC, GEN, OR][k]}", e(a_))
                   + p(f"flex:1;font-size:29px;line-height:1.35;color:{INK};word-break:keep-all", e(b_)) + '</div>' for k, (a_, b_) in enumerate(RC)) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:800px;width:1728px;height:120px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {NXC};display:flex;flex-direction:row;align-items:center;gap:30px;padding:0 36px">'
         + p(f"font-size:30px;font-weight:900;color:{NXC};white-space:nowrap", f"다음 {NEXT96}")
         + p(f"font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", "page.tsx를 폴더마다 두면 주소가 늘어나요. app/menu/page.tsx가 /menu가 되는 파일 기반 라우팅을 배워요.") + '</div>')
W("recap", o, "오늘 배운 것을 정리해요. npx create-next-app@latest 뒤에 폴더 이름을 적으면 프로젝트가 만들어지고, 질문은 추천 기본값 Yes로 넘어가요. npm run dev로 켠 개발 서버는 3000번이고, 저장하면 바로 바뀌어요. layout.tsx는 모든 페이지를 감싸는 틀이고 page.tsx는 주소 빗금의 화면이에요. page.tsx에는 export default가 꼭 있어야 해요. 남에게 보여 줄 때는 npm run build와 npm start를 써요. 컴포넌트는 at 빗금으로 시작하는 짧은 경로로 불러요. 다음 3강에서는 page.tsx를 폴더마다 두어서 주소를 늘리는 파일 기반 라우팅을 배워요. 3강은 오늘 만든 next-cafe의 page.tsx를 비우는 데서 시작해요.")

o = [sec("cheatsheet")] + head("한 장 요약", "Next.js 프로젝트 만들고 켜기")
tcs = TT(96, 196, 900, [cmd("~", "npx create-next-app@latest next-cafe"), ("line", [["  ↳ 추천 기본값 Yes, Enter", "default", False, True]]),
                        cmd("~", "cd next-cafe"), cmd("next-cafe", "npm run dev"), ("line", [["  ↳ http://localhost:3000, 끄기 Ctrl+C", "default", False, True]]),
                        cmd("next-cafe", "npm run build"), cmd("next-cafe", "npm start")], 27, prompt=False)
o.append(tcs.html())
o.append(p(f"position:absolute;left:96px;top:{tcs.top + tcs.h + 40}px;width:900px;font-size:27px;font-weight:900;color:{INK}", "이럴 땐"))
CSE = [("Node.js version >=20.9.0", "nvm use 26"), ("name can no longer contain capital letters", "소문자 이름"), ("contains files that could conflict", "다른 이름"),
       ("Another next dev server", "켜 둔 서버를 써요"), ("default export is not a React Component", "export default")]
for k, (a_, b_) in enumerate(CSE):
    yy = tcs.top + tcs.h + 90 + k * 52
    o.append(p(f"position:absolute;left:96px;top:{yy}px;width:620px;font-family:{MONO};font-size:20px;line-height:44px;color:{RED};white-space:nowrap;overflow:hidden;text-overflow:ellipsis", e(a_)))
    o.append(p(f"position:absolute;left:730px;top:{yy}px;width:270px;font-size:23px;font-weight:700;line-height:44px;color:{GR};white-space:nowrap", e(b_)))
TX2 = 1080
o.append(sat_label(TX2, 200, "next-cafe/", INK, "", 28))
for k, (n_, c_, d, lab) in enumerate([("app/", LAYC, 1, ""), ("layout.tsx", LAYC, 2, "틀, 탭 이름"), ("page.tsx", PAGEC, 2, "주소 / 의 화면"), ("globals.css", CSSC, 2, "모든 페이지 CSS"),
                                      ("public/", PUB, 1, "그림, /이름"), ("components/", OR, 1, "@/components/…"), ("next.config.ts", CFG, 1, "Next.js 설정"),
                                      ("package.json", CFG, 1, "부품과 명령"), (".next/", GEN, 1, "만든 결과, 손대지 않음")]):
    y = 250 + k * 70
    o.append(tree_row(TX2, y, n_, c_, d, 27))
    if lab:
        o.append(p(f"position:absolute;left:{TX2 + 400}px;top:{y}px;width:344px;font-size:24px;line-height:50px;color:{SUB};white-space:nowrap", e(lab)))
W("cheatsheet", o, "한 장 요약이에요. 왼쪽 위는 만들고 켜는 명령 순서, 왼쪽 아래는 오늘 본 오류 메시지와 고치는 법이에요. 오른쪽은 폴더 지도예요. 수업 중에 막히면 이 장을 열어 봐요.")

# =====================================================================================================================
# order, toc, deck.json
# =====================================================================================================================
PARTS = [("terminal", NXC, P1[4:], "why", "smallest"), ("list", CMD_CNA, P2[4:], "cmd", "install"), ("folder", LAYC, P3[4:], "map", "config"),
         ("play", PAGEC, P4[4:], "dev", "build"), ("alert-triangle", RED, P5[4:], "enode", "enoexport"), ("coffee", OR, P6[4:], "xcafe", "xwhich")]
SECTIONS["p2"] = {"description": "만들기 명령과 질문", "start": "cmd"}
SECTIONS["p3"] = {"description": "만들어진 폴더 읽기", "start": "map"}
SECTIONS["p4"] = {"description": "개발 서버 켜기", "start": "dev"}
SECTIONS["vs"] = {"description": "Vite 프로젝트와 비교", "start": "vs"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "enode"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "xcafe"}
SECTIONS["end"] = {"description": "정리", "start": "recap"}
want = ["cover", "toc", "why", "why2", "big", "smallest", "cmd", "defaults", "decode", "custom1", "custom2", "install",
        "map", "package", "layout", "page", "frame", "css", "config", "dev", "refresh", "build", "vs", "source",
        "enode", "ename", "eport", "enoexport", "xcafe", "xcomp", "xwhich", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:36px;font-weight:700;color:{INK};word-break:keep-all">{e(h)}</p><p style="font-size:28px;color:{GRAY};white-space:nowrap">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page["vs"]}–{page["source"]}쪽은 Vite 프로젝트와 비교, {page["recap"]}–{page["cheatsheet"]}쪽은 정리와 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 Next.js를 손으로 세우다 막히는 장면과 만들기 명령이 하는 일, 2파트는 create-next-app 명령과 질문을 하나씩 읽어요. 3파트는 만들어진 폴더의 package.json, layout.tsx, page.tsx, 설정 파일을 읽고, 4파트는 개발 서버와 build를 켜 봐요. 그다음 Vite 프로젝트와 나란히 비교하고, 5파트는 자주 나는 오류, 6파트는 우리 카페 첫 화면, React 6강 컴포넌트 옮기기, 고칠 파일 고르기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T03:00:00Z"}, "lists": "next", "title": "설치와 프로젝트 구조", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
