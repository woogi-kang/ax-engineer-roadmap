# ---------- cover, setup, part 1 (why), part 2 (the create command and its questions) ----------

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7FD4F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 2강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">Vite로<br>프로젝트 만들기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">명령 한 줄로 프로젝트를 만들고<br>내 컴퓨터에서 켜 봐요</p>']
CL = 1010
cov.append(f'<div{rise(2)} style="position:absolute;left:{CL}px;top:250px;width:780px;height:96px;border-radius:16px;background:#11151C;border:2px solid #2B3242;display:flex;align-items:center;padding:0 28px">'
           + p(f"font-family:{MONO};font-size:22px;font-weight:700;white-space:nowrap;color:#E6E6E6",
               '<span style="color:#8FB4F5">npm create</span> <span style="color:#B9A2F0">vite@latest</span> <span style="color:#7FD99A">my-cafe</span> <span style="color:#E0A24A">--</span> <span style="color:#7FD4C9">--template react-ts</span>') + '</div>')
for k, (q, a) in enumerate([("Which linter to use?", "Oxlint"), ("Add Vite DevTools?", "No"), ("Install with npm and start now?", "No")]):
    y = 390 + k * 78
    cov.append(p(f"position:absolute;left:{CL}px;top:{y}px;font-family:{MONO};font-size:24px;line-height:52px;color:#BFC6D4;white-space:nowrap",
                 f'<span style="color:#7FD99A">◇</span>  {e(q)}  <span style="color:#7FD99A;font-weight:700">{a}</span>', rise(3) + DELAY(k * 120)))
cov.append(f'<div{rise(4)} style="position:absolute;left:{CL}px;top:660px;width:780px;height:150px;border-radius:16px;background:#F6F5F1;overflow:hidden">'
           f'<div style="height:44px;background:#E9E7E1;display:flex;align-items:center;padding:0 20px">'
           + p(f"font-family:{MONO};font-size:20px;color:{SUB}", "localhost:5173") + '</div>'
           + p(f"font-size:44px;font-weight:900;color:{INK};text-align:center;line-height:106px", "우리 카페") + '</div>')
cov.append(shine(5, "cov-h1"))
W("cover", cov, "Vite라는 도구로 React 프로젝트를 만들고 내 컴퓨터에서 켜 보는 시간이에요. 오른쪽 위 한 줄이 오늘의 주인공 명령이에요. 명령을 치면 질문 세 개가 나오는데, 무슨 뜻인지 하나씩 읽고 골라요. 다 만들면 npm install로 부품을 받고, npm run dev로 서버를 켜서 브라우저에 화면을 띄워요. 끝에는 코드 검사기 oxlint와 eslint를 같은 실수에 돌려서 비교해요.")
ORDER.append("toc")

# =====================================================================================================================
# setup
# =====================================================================================================================
o = [sec("setup")] + head("들어가기", "1강에서 맞춘 Node 26으로, 홈 폴더에서 시작해요", RCT)
st = TT(96, 230, 860, [cmd("~", "node -v"), ("line", [[V["node"], "default", False, False]]), cmd("~", "npm -v"), ("line", [[V["npm"], "default", False, False]]), cmd("~", "pwd"), ("line", [["/Users/haneul", "default", False, False]])], 30, attrs=rise(1))
o.append(st.html())
o.append(tag(96, st.top + st.h + 44, "node가 v26으로 시작하면 준비 끝이에요. 다르면 1강의 nvm use 26", GRAY, 1, 26, lead=False))
STEPS = [("VS Code 터미널 열기", "Terminal > New Terminal · Windows Ctrl+` · Mac control+`"), ("홈 폴더로 가기", "cd ~ 를 치고 pwd로 확인해요"),
         ("프로젝트 폴더는 만들지 않기", "오늘 명령이 my-cafe 폴더를 직접 만들어요"), ("다 만든 뒤 my-cafe 폴더 열기", "File > Open Folder로 열면 파일이 왼쪽에 보여요")]
for i, (t_, s2) in enumerate(STEPS):
    y = 240 + i * 160
    o.append(f'<div{rise(2 + i)} style="position:absolute;left:1040px;top:{y}px;width:790px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + num(i + 1, RCT, 40) + '<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:32px;font-weight:700;color:{INK};word-break:keep-all", e(t_)) + p(f"font-size:24px;color:{GRAY};word-break:keep-all", e(s2)) + '</div></div>')
W("setup", o, "오늘은 1강에서 nvm으로 맞춘 Node 26을 써요. VS Code에서 Terminal 메뉴의 New Terminal로 터미널을 열고 node -v를 쳐서 v26으로 시작하는지 봐요. 다른 버전이면 1강에서 배운 nvm use 26으로 바꿔요. npm -v도 숫자가 나오면 돼요. 이번에는 폴더를 미리 만들지 않아요. 홈 폴더에서 명령을 치면 그 명령이 my-cafe 폴더를 만들어 줘요. 다 만든 뒤에 VS Code로 my-cafe 폴더를 열어요." + REAL)

# =====================================================================================================================
# part 1: why
# =====================================================================================================================
o = [sec("why-hand")] + head("1 · 왜 필요한가", "자바스크립트 8강처럼 script로 App.tsx를 불렀더니 첫 줄에서 멈췄어요", RCT)
HTML_L = open(os.path.join(HERE, "hand", "index.html")).read().rstrip("\n").split("\n")
TSX_L = open(os.path.join(HERE, "hand", "App.tsx")).read().rstrip("\n").split("\n")
ed1 = Ed(96, 210, 800, HTML_L, fname="index.html", fs=21, folder="react-by-hand")
ed2 = Ed(96, 672, 800, TSX_L, fname="App.tsx", fs=25, folder="react-by-hand")
o += [ed1.html(), ed2.html()]
o.append(ed1.ringw(1, 8, '    <script src="', 'App.tsx', OR))
bw = browser(976, 210, 848, "127.0.0.1:3000/index.html", "why.png", img_h=250)
o.append(bw)
CON_Y = 210 + 58 + 250 + 18
o.append(f'<div style="position:absolute;left:976px;top:{CON_Y}px;width:848px;height:184px;background:#FFFFFF;border:1px solid #DAD7CF;border-radius:14px;overflow:hidden">'
         f'<div style="height:44px;background:#F1F0EC;border-bottom:1px solid #E1DED6;display:flex;align-items:flex-end;gap:28px;padding:0 20px">'
         + p(f"font-size:18px;line-height:40px;color:{GRAY}", "Elements") + p(f"font-size:18px;line-height:40px;color:{INK};border-bottom:2px solid #1A73E8", "Console") + p(f"font-size:18px;line-height:40px;color:{GRAY}", "Sources") + '</div>'
         + f'<div id="con-err"{fade(2)} style="position:absolute;left:0;top:44px;width:848px;height:88px;background:#FCEBEB;border-bottom:1px solid #F4C7C7;display:flex;flex-direction:row;align-items:flex-start;gap:14px;padding:14px 20px;box-sizing:border-box">'
         + p(f"flex:none;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-top:3px", "×")
         + p(f"flex:1;font-family:{MONO};font-size:20px;line-height:1.5;color:#C5221F", "Uncaught SyntaxError: Missing initializer in const declaration")
         + p(f"flex:none;font-family:{MONO};font-size:18px;line-height:1.6;color:{GRAY};text-decoration:underline", "App.tsx:1") + '</div>'
         + p(f"position:absolute;left:20px;top:142px;font-size:22px;color:{GRAY}", "F12 개발자 도구의 Console 탭") + '</div>')
o.append(tag(1000, 210 + 58 + 125, "빈 화면", GRAY, 2, 30, lead=False))
o.append(ed2.ringw(3, 0, "const shop", ": string", RED))
o.append(ed2.under(4, 3, "  return ", "<h1>{shop}</h1>", RED))
o.append(tag(ed2.left + ed2.w + 28, ed2.cy(0), "TypeScript, 4강에서 배워요", RED, 3, 26))
o.append(tag(ed2.left + ed2.w + 28, ed2.cy(3), "JSX, 다음 챕터부터 배워요", RED, 4, 26))
o.append(caption("브라우저는 자바스크립트만 읽어요. 그 앞에서 번역해 줄 도구가 필요해요.", order=5))
W("why-hand", o, "브라우저는 자바스크립트만 읽어요. 자바스크립트 8강에서 main.js를 script 태그로 불렀던 것처럼 App.tsx를 불러 봤어요. 화면은 비어 있고, F12 Console에 SyntaxError가 떠요. 첫 줄의 콜론 string은 TypeScript 문법이라 자바스크립트로는 틀린 줄이에요. 그 줄을 지워도 다음에 나오는 h1 태그 모양에서 또 멈춰요. JSX라는 React의 문법이에요. 둘 다 이번 주에 배울 거예요. 그러니 브라우저에 보내기 전에 자바스크립트로 바꿔 주는 번역기가 있어야 해요. React 부품도 받아 와야 하고, 고칠 때마다 다시 번역해서 새로고침해 주는 서버도 필요해요. 이걸 다 손으로 맞추는 대신 Vite를 써요."
  + " 페이지는 연습용 서버(python3 -m http.server 3000)로 띄워 Playwright Chromium에서 열었어요. 오류 글은 그때 받은 실제 메시지이고, Console 칸은 그 글로 그린 그림이에요.", ("p1", "왜 필요한가"))

# ---- big picture ----
o = [sec("big")] + head("1 · 큰 그림", "Vite가 내 코드를 번역해서 브라우저에 보내 줘요", RCT)


def node(x, y, w, h, title, sub, c, nid=None, attrs="", mono_sub=False):
    idt = f' id="{nid}"' if nid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:3px solid {c};display:flex;flex-direction:column;justify-content:center;gap:10px;padding:0 30px">'
            + p(f"font-size:34px;font-weight:900;color:{c};word-break:keep-all", title)
            + p(f"font-family:{MONO if mono_sub else SANS};font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", sub) + '</div>')


o.append(node(700, 214, 520, 120, "npm 저장소", "인터넷에 있는 패키지 창고", GRAY, attrs=rise(1)))
o.append(node(700, 420, 520, 130, "node_modules", "react, react-dom, vite, typescript, oxlint …", NPMC, attrs=rise(2), mono_sub=True))
o.append(node(96, 640, 500, 250, "내 코드", "src/App.tsx<br>TypeScript와 JSX로 써요", DIRC, attrs=rise(1)))
o.append(node(700, 640, 520, 250, "Vite 개발 서버", "TSX를 JS로 번역하고<br>저장하면 바로 다시 보내요", PKG, nid="vitebox", attrs=rise(3)))
o.append(node(1324, 640, 500, 250, "브라우저", "localhost:5173<br>자바스크립트만 읽어요", RCT, attrs=rise(4)))
o.append(arrow(960, 336, 960, 414, NPMC, 2, 5))
o.append(arrow(960, 552, 960, 634, NPMC, 3, 5))
o.append(arrow(600, 765, 694, 765, PKG, 3, 5))
o.append(arrow(1224, 765, 1318, 765, PKG, 4, 5))
o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path id="flow" d="M346,640 C346,560 960,600 960,640 L960,890 C960,940 1574,940 1574,890" fill="none" stroke="none"/></svg>')
o.append(f'<div{PATH(5, "flow")} style="position:absolute;left:1562px;top:878px;width:24px;height:24px;border-radius:50%;background:{OR}"></div>')
o.append(chip(96, 560, "① npm create vite", DIRC, 24, rise(1)))
o.append(chip(1240, 456, "② npm install", NPMC, 24, rise(2)))
o.append(chip(820, 912, "③ npm run dev", PKG, 24, rise(3)))
o.append(p(f"position:absolute;left:1240px;top:224px;width:560px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "①은 폴더와 파일을, ②는 부품을, ③은 서버를 맡아요", rise(5)))
W("big", o, "오늘 배우는 것을 그림 한 장으로 봐요. 왼쪽 아래가 내가 쓰는 코드예요. TypeScript와 JSX로 써요. 브라우저는 오른쪽 끝에 있고 자바스크립트만 읽어요. 그 사이에서 Vite 개발 서버가 번역을 맡아요. 저장할 때마다 바로 다시 번역해서 브라우저에 보내요. React와 Vite 같은 부품은 위쪽 npm 저장소에서 받아서 node_modules 폴더에 넣어요. 명령은 세 개예요. 1번 npm create vite가 폴더와 파일을 만들고, 2번 npm install이 부품을 받고, 3번 npm run dev가 서버를 켜요. 주황 점은 내 코드가 Vite를 거쳐 브라우저로 가는 길이에요.")

# =====================================================================================================================
# part 2: the command and its questions
# =====================================================================================================================
o = [sec("minimal")] + head("2 · 만들기 명령과 선택 화면", "명령 네 줄이면 브라우저에 React 화면이 떠요", RCT)
ROWS = [("npm create vite@latest my-cafe -- --template react-ts", "질문 세 개에 답하면 폴더가 생겨요"),
        ("cd my-cafe", "만들어진 폴더로 들어가요"),
        ("npm install", ltext(LN("install")[0])),
        ("npm run dev", "➜  Local:   http://localhost:5173/")]
for i, (c_, r_) in enumerate(ROWS):
    y = 222 + i * 176
    o.append(f'<div{rise(1 + i)}{DIM("rows")} style="position:absolute;left:96px;top:{y}px;width:840px;display:flex;flex-direction:row;align-items:flex-start;gap:22px">'
             + num(i + 1, RCT, 36) + '<div style="display:flex;flex-direction:column;gap:10px;padding-top:6px">'
             + p(f"font-family:{MONO};font-size:23px;font-weight:700;color:{INK};white-space:nowrap", e(c_))
             + p(f"font-family:{MONO if i != 1 else SANS};font-size:21px;color:{GRAY};white-space:nowrap", e(r_)) + '</div></div>')
o.append(browser(984, 230, 840, "localhost:5173", "vite.png", attrs=rise(5)))
o.append(tag(984, 230 + 58 + 532 + 46, "Vite와 React가 만들어 둔 첫 화면", GRAY, 5, 26, lead=False))
o.append(caption("한 줄씩 무슨 뜻인지, 무엇을 고르는지를 이번 파트와 다음 파트에서 풀어요.", order=6))
W("minimal", o, "먼저 전체를 한 번에 봐요. 명령 네 줄이에요. 첫 줄이 프로젝트를 만들고, 질문 세 개에 답하면 Done이 나와요. cd로 만들어진 my-cafe 폴더에 들어가요. npm install로 필요한 부품 28개를 받아요. npm run dev를 치면 주소가 나오고, 그 주소를 브라우저로 열면 오른쪽 화면이 떠요. Vite와 React가 미리 만들어 둔 연습용 첫 화면이에요. 이제부터 한 줄씩 뜻을 풀어요." + REAL + SHOT)

# ---- anatomy of the command ----
o = [sec("anatomy")] + head("2 · 만들기 명령과 선택 화면", "명령 한 줄을 다섯 조각으로 나눠 읽어요", RCT)
PIECES = [("npm create", NPMC, "만드는 도구를 받아서 바로 실행해요", "up"), ("vite@latest", PKG, "create-vite의 가장 새 판", "down"),
          ("my-cafe", DIRC, "만들 폴더 이름", "up"), ("--", DD, "여기부터는 create-vite에게", "down"), ("--template react-ts", TPL, "React + TypeScript 틀", "up")]
FS_C = 44
CX0, CY0 = 216, 470
x = CX0
spans = []
for k, (t_, c_, lab, side) in enumerate(PIECES):
    w_ = tw(t_, FS_C)
    spans.append(f'<span style="color:{c_}">{e(t_)}</span>')
    mid = x + w_ / 2
    if side == "up":
        o.append(f'<div{fade(k + 1)} style="position:absolute;left:{mid - 1.5:.0f}px;top:{CY0 - 84}px;width:3px;height:70px;background:{c_}"></div>')
        o.append(p(f"position:absolute;left:{mid - 260:.0f}px;top:{CY0 - 150}px;width:520px;text-align:center;font-size:28px;font-weight:700;color:{c_};white-space:nowrap", lab, fade(k + 1)))
    else:
        o.append(f'<div{fade(k + 1)} style="position:absolute;left:{mid - 1.5:.0f}px;top:{CY0 + 80}px;width:3px;height:70px;background:{c_}"></div>')
        o.append(p(f"position:absolute;left:{mid - 260:.0f}px;top:{CY0 + 160}px;width:520px;text-align:center;font-size:28px;font-weight:700;color:{c_};white-space:nowrap", lab, fade(k + 1)))
    o.append(underline(k + 1, x, x + w_, CY0 + 70, c_, 6))
    x += w_ + tw(" ", FS_C)
o.insert(3, p(f"position:absolute;left:{CX0}px;top:{CY0}px;font-family:{MONO};font-size:{FS_C}px;font-weight:700;line-height:66px;white-space:nowrap", " ".join(spans)))
tn = TT(96, 760, 760, [cmd("~", "npm create vite@latest my-cafe -- --template react-ts")] + lines(LN("c_linter", after="> npx")[:2]), 22, prompt=False, attrs=rise(6))
o.append(tn.html())
o.append(tn.boxw(6, tn.find("> 'cva'"), "'cva' my-cafe --template react-ts", NPMC))
o.append(note(900, 790, 900, "npm이 실제로 친 명령이에요. npm create vite는 npx create-vite와 같고, cva는 create-vite의 짧은 이름이에요.", SUB, 26, rise(6)))
o.append(whybox("손으로 만들 파일과 설정 열 몇 개를 명령 한 줄이 대신 만들어 줘요", 7))
W("anatomy", o, "명령 한 줄을 다섯 조각으로 읽어요. npm create는 프로젝트를 만드는 도구를 내려받아서 바로 실행하라는 뜻이에요. 그 도구 이름이 vite 쪽이에요. 정확히는 create-vite라는 패키지이고, 골뱅이 latest는 가장 새 판을 쓰라는 뜻이에요. my-cafe는 새로 만들 폴더 이름이에요. 빼기 두 개는 경계선이에요. 그 뒤 옵션은 npm이 아니라 create-vite에게 넘기라는 표시예요. 마지막 --template react-ts는 React와 TypeScript 틀로 만들라는 옵션이에요. 아래 터미널은 실제로 친 결과의 첫 두 줄이에요. npm이 이 명령을 npx와 cva로 바꿔서 실행한 게 보여요. cva는 create-vite의 짧은 이름이에요." + REAL)

# ---- -- ----
o = [sec("dashdash")] + head("2 · 만들기 명령과 선택 화면", "-- 를 빼면 --template을 npm이 가져가요", RCT)
tl = TT(96, 214, 840, [cmd("~", "npm create vite@latest my-cafe -- --template react-ts")] + lines(LN("c_linter", after="> npx")), 22, prompt=False, minfs=19)
tr = TT(984, 214, 840, [cmd("~", "npm create vite@latest test-cafe --template react-ts")] + lines(LN("nodash", after="> npx")), 22, lh=1.28, prompt=False, minfs=19)
o += [tl.html(), tr.html()]
o.append(tl.boxw(1, tl.find("> 'cva'"), "--template react-ts", GR))
o.append(tl.boxw(2, tl.find("Which linter"), "Which linter to use?", GR))
o.append(tr.boxw(3, tr.find("> 'create-vite'"), "react-ts", RED))
o.append(tr.boxw(4, tr.find("Select a framework"), "Select a framework:", RED))
o.append(p(f"position:absolute;left:96px;top:{max(tl.top + tl.h, 0) + 24}px;width:840px;font-size:26px;font-weight:700;line-height:1.45;color:{GR};word-break:keep-all", "create-vite가 --template을 받아서 바로 린터를 물어요", rise(2)))
o.append(p(f"position:absolute;left:96px;top:{tl.top + tl.h + 90}px;width:840px;font-size:26px;font-weight:700;line-height:1.45;color:{RED};word-break:keep-all", "react-ts만 남아서 프레임워크부터 다시 물어요", rise(4)))
o.append(p(f"position:absolute;left:96px;top:{tl.top + tl.h + 170}px;width:840px;font-size:24px;line-height:1.5;color:{GRAY};word-break:keep-all", f'npm 11은 이때 맨 위에 경고 두 줄도 찍어요. 그중 하나가 <span style="font-family:{MONO}">Unknown cli config "--template"</span>이에요.', rise(4)))
o.append(whybox("-- 가 없으면 npm이 옵션을 가져가서, 고른 틀이 사라지고 질문이 처음부터 나와요", 5))
W("dashdash", o, "빼기 두 개가 왜 필요한지 직접 비교했어요. 바뀐 것은 빼기 두 개 하나뿐이에요. 왼쪽은 빼기 두 개를 넣었어요. npm이 친 명령을 보면 cva 뒤에 --template react-ts가 그대로 붙어서, create-vite가 틀을 알고 바로 린터를 물어요. 오른쪽은 빼기 두 개를 뺐어요. npm은 --template을 자기 옵션으로 알고 가져가 버려요. create-vite에게는 react-ts라는 글자만 남아서, 프레임워크부터 다시 물어요. 오류는 안 나지만 고른 틀이 사라진 거예요. npm 11은 맨 위에 react-ts를 그냥 글자로 읽었다는 경고와 --template을 모르는 옵션이라는 경고 두 줄도 찍어요. 이렇게 되면 Ctrl+C로 멈추고 빼기 두 개를 넣어서 다시 쳐요. 빼기 두 개는 npm으로 다른 도구를 실행할 때 옵션을 그 도구에게 넘기는 약속이에요." + REAL)

# ---- what react-ts stands for ----
o = [sec("variant")] + head("2 · 만들기 명령과 선택 화면", "react-ts는 React와 TypeScript를 고른 것과 같아요", RCT)
tv = TT(96, 214, 1040, [cmd("~", "npm create vite@latest test-cafe")] + lines(LN("variant", after="│")), 24, prompt=False, minfs=19)
o.append(tv.html())
o.append(tv.boxw(1, tv.find("│  React"), "React", TPL))
o.append(tv.boxw(2, tv.find("● TypeScript"), "TypeScript", TPL))
o.append(chip(1220, 330, "react", TPL, 40, rise(1)))
o.append(p(f"position:absolute;left:1420px;top:330px;font-size:40px;font-weight:700;line-height:66px;color:{TPL}", "= React", rise(1)))
o.append(chip(1220, 470, "-ts", TPL, 40, rise(2)))
o.append(p(f"position:absolute;left:1340px;top:470px;font-size:40px;font-weight:700;line-height:66px;color:{TPL}", "= TypeScript", rise(2)))
o.append(note(1220, 610, 600, "--template을 빼면 이 두 질문이 나와요. 옵션 하나로 두 질문을 건너뛴 거예요.", SUB, 28, rise(3)))
o.append(note(1220, 790, 600, "JavaScript 틀은 react, TypeScript 틀은 react-ts예요. 수업은 react-ts를 써요.", GRAY, 24, rise(4)))
W("variant", o, "--template을 아예 빼고 쳐 봤어요. 그러면 프레임워크를 고르라고 하고, React를 고르면 다시 어떤 판을 쓸지 물어요. 맨 위가 TypeScript예요. 그러니 react-ts는 React를 고르고 TypeScript를 고른 것과 같아요. 옵션 하나로 질문 두 개를 건너뛴 거예요. TypeScript는 자바스크립트에 타입을 붙인 언어이고 4강에서 배워요. React Compiler나 RSC 같은 다른 보기는 오늘 다루지 않아요." + REAL)

# ---- first run: Ok to proceed ----
o = [sec("proceed")] + head("2 · 만들기 명령과 선택 화면", "처음 한 번은 create-vite를 받아도 되는지 물어요", RCT)
tp = TT(96, 214, 1100, [cmd("~", "npm create vite@latest my-cafe -- --template react-ts")] + lines(LN("c_linter")[:3]), 30, prompt=False)
o.append(tp.html())
o.append(tp.boxw(1, tp.find("create-vite@9.4.0"), "create-vite@9.4.0", PKG))
o.append(tag(tp.left + 360, tp.cy(tp.find("create-vite@9.4.0")), "@latest가 고른 판", PKG, 1, 28))
o.append(tp.boxw(2, tp.find("Ok to proceed"), "Ok to proceed? (y) y", OR))
o.append(keys(3, 1240, 400, "y"))
o.append(keys(3, 1330, 400, "Enter"))
o.append(tag(1240, 500, "y를 치고 Enter", OR, 3, 28, lead=False))
tp2 = TT(96, 620, 1100, [cmd("~", "npm create vite@latest lint-es -- --template react-ts")] + lines(LN("c_linter_es", after="> npx")[:2]), 24, prompt=False, attrs=rise(4))
o.append(tp2.html())
o.append(tag(tp2.left + tp2.w + 30, tp2.cy(1), "다음부터는 묻지 않아요", GRAY, 4, 28))
o.append(caption("npm이 create-vite를 내려받아 두고, 다음부터는 받아 둔 것을 써요.", order=5))
W("proceed", o, "이 컴퓨터에서 처음 치면 맨 먼저 이 질문이 나와요. create-vite 9.4.0을 설치해도 되냐는 뜻이에요. latest라고 적은 자리에 그때 가장 새 판 번호가 들어가요. y를 치고 Enter를 눌러요. npm이 이 도구를 내려받아 두고 실행해요. 두 번째부터는 받아 둔 것을 써서 이 질문 없이 바로 시작해요. 아래 칸이 그렇게 두 번째로 쳤을 때예요. 새 판이 나오면 다시 한 번 물을 수 있어요." + REAL)

# ---- reading the prompt ----
o = [sec("prompt-ui")] + head("2 · 만들기 명령과 선택 화면", "선택 화면은 화살표 키로 옮기고 Enter로 정해요", RCT)
tq = TT(96, 230, 1000, lines(LN("c_linter", after="Which linter")), 40, prompt=False)
o.append(tq.html())
o.append(tq.boxw(1, tq.find("Which linter"), "◆", TPL, pad=4))
o.append(tag(tq.left + tq.w + 30, tq.cy(tq.find("Which linter")), "◆ 지금 묻는 질문", TPL, 1, 30))
o.append(tq.boxw(2, tq.find("Oxlint"), "●", GR, pad=4))
o.append(tag(tq.left + tq.w + 30, tq.cy(tq.find("Oxlint")), "● 지금 고른 보기", GR, 2, 30))
o.append(tag(tq.left + tq.w + 30, tq.cy(tq.find("ESLint")), "○ 고르지 않은 보기", GRAY, 2, 30))
o.append(tq.boxw(3, tq.find("navigate"), "↑/↓", OR, pad=4))
o.append(keys(3, 1160, 640, "↓"))
o.append(keys(3, 1250, 640, "Enter"))
o.append(tag(1160, 740, "↓로 옮기고 Enter로 정해요", OR, 3, 28, lead=False))
o.append(note(96, 800, 1000, "답한 질문은 ◇ 로 바뀌고, 고른 답이 아래에 남아요. 마우스로는 고를 수 없어요.", SUB, 28, rise(4)))
W("prompt-ui", o, "질문 화면 읽는 법이에요. 마름모가 꽉 찬 줄이 지금 묻는 질문이에요. 아래 보기 중 동그라미가 꽉 찬 것이 지금 골라진 보기예요. 처음에는 첫 보기가 골라져 있어요. 아래 화살표 키를 누르면 다른 보기로 옮겨 가고, Enter를 누르면 정해져요. 마우스로 눌러도 안 골라지니 키보드를 써요. 답한 질문은 속이 빈 마름모로 바뀌고 고른 답이 아래 줄에 남아요. 다음 장부터 이 질문 세 개를 하나씩 봐요." + REAL)


# ---- the three questions ----
def qslide(sid, title, key, after, en, ko, opts, pick, notes, extra=None, sec_=None):
    o = [sec(sid)] + head("2 · 만들기 명령과 선택 화면", title, RCT)
    t = TT(96, 230, 860, lines(LN(key, after=after)), 30, prompt=False)
    o.append(t.html())
    o += qcard(1040, 230, 784, en, ko, opts, pick)
    if extra:
        o += extra(t)
    W(sid, o, notes + REAL, sec_)


qslide("q-linter", "질문 1 · 코드 검사기는 Oxlint 그대로 둬요", "c_linter", "│", "Which linter to use?", "어떤 코드 검사기(린터)를 쓸까요?",
       [("Oxlint", "Rust로 만든 새 검사기. 빠르고, 지금 기본값이에요"), ("ESLint", "오래 써 온 표준 검사기. 규칙과 플러그인이 많아요")], "Oxlint",
       "첫 질문은 린터예요. 린터는 코드를 실행하기 전에 실수를 찾아 주는 검사기예요. 보기는 Oxlint와 ESLint 두 개예요. 처음에 Oxlint가 골라져 있으니 그대로 Enter를 눌러요. 수업도 Oxlint를 골랐어요. 둘이 어떻게 다른지는 4파트에서 같은 실수를 넣고 직접 비교해요.",
       extra=lambda t: [t.boxw(1, t.find("Oxlint"), "● Oxlint", GR, pad=4), keys(2, 1040, 860, "Enter")])
qslide("q-devtools", "질문 2 · Vite DevTools는 No로 넘어가요", "c_devtools", "Add Vite DevTools", "Add Vite DevTools?", "Vite 개발 도구를 넣을까요?",
       [("No", "넣지 않아요. 처음 배울 때는 없어도 돼요"), ("Yes", "Vite가 하는 일을 들여다보는 화면을 붙여요. 패키지 3개와 vite.config.ts 설정이 늘어요")], "No",
       "두 번째는 Vite DevTools를 넣을지예요. Vite가 내 파일을 어떻게 번역하고 묶는지 들여다보는 도구예요. Yes를 고르면 devtools 패키지 세 개가 늘고, vite.config.ts에 devtools 설정 칸이 생겨요. 실제로 Yes로 만들어서 비교해 본 결과예요. 처음 배울 때는 필요 없으니 기본값 No 그대로 Enter를 눌러요. 위에 Which linter 줄은 이미 답해서 속 빈 마름모와 Oxlint로 남았어요.",
       extra=lambda t: [t.boxw(1, t.find("● No"), "● No", GR, pad=4), keys(2, 1040, 860, "Enter")])
qslide("q-start", "질문 3 · 설치와 실행은 No를 골라 직접 쳐요", "c_start", "Install with npm", "Install with npm and start now?", "지금 npm으로 설치하고 바로 켤까요?",
       [("Yes", "npm install과 npm run dev까지 이어서 해요"), ("No", "다음에 칠 명령 세 줄을 알려 주고 끝나요")], "No",
       "마지막 질문이에요. 지금 npm으로 설치하고 바로 서버를 켤지 물어요. 이번에는 Yes가 기본으로 골라져 있어요. Yes를 고르면 npm install과 npm run dev를 이어서 해 줘서 편해요. 그런데 오늘은 두 명령이 각각 무슨 일을 하는지 보려고 No를 골라요. 이 질문은 한 줄에 Yes와 No가 나란히 있지만, 앞 질문처럼 아래 화살표 키를 누르면 No로 옮겨 가요. Yes를 고르면 어떻게 되는지는 다음 장에 같이 놓았어요.",
       extra=lambda t: [t.boxw(1, t.find("Yes /"), "● Yes", OR, pad=4), keys(2, 1040, 860, "↓"), keys(2, 1130, 860, "Enter"), tag(1290, 892, "No로 옮기고 Enter", OR, 2, 28)])

# ---- done ----
o = [sec("done")] + head("2 · 만들기 명령과 선택 화면", "Done이 나오면 my-cafe 폴더가 생겼어요", RCT)
td = TT(96, 214, 900, lines(LN("c_done", after="Install with npm")), 26, prompt=False)
o.append(td.html())
o.append(td.boxw(1, td.find("cd my-cafe"), "cd my-cafe", GR, n=3, chars=len("npm install")))
o.append(tag(td.left + 360, td.cy(td.find("npm install")), "다음에 칠 세 줄", GR, 1, 28))
o.append(td.boxw(2, td.find("Scaffolding"), "/Users/haneul/my-cafe", DIRC))
ty = TT(96, td.top + td.h + 26, 900, lines(LN("c_yes_install", after="Install with npm")[:7] + [[["…", "default", False, True]]] + LN("c_yes_install", after="Starting dev")), 20, prompt=False, attrs=rise(3))
o.append(ty.html())
o.append(p(f"position:absolute;left:96px;top:{ty.top - 2}px;width:900px;text-align:right;padding-right:80px;box-sizing:border-box;font-size:22px;font-weight:700;line-height:44px;color:#9D9D9D", "Yes를 골랐다면", rise(3)))
TREE = [("my-cafe/", INK, 0, "", None), ("public/", INK, 1, "그림 파일", "82"), ("src/", DIRC, 1, "내가 고칠 코드, App.tsx가 여기 있어요", "82"),
        (".gitignore", INK, 1, "git에 안 올릴 것 (1강)", None), (".oxlintrc.json", OXC, 1, "린터 설정", "4파트"), ("index.html", INK, 1, "첫 페이지", "82"),
        ("package.json", NPMC, 1, "부품 목록과 명령 (1강)", "다음 장"), ("README.md", INK, 1, "안내 글", None), ("tsconfig.json 외 2개", INK, 1, "TypeScript 설정", "83"),
        ("vite.config.ts", PKG, 1, "Vite 설정", "82")]
for i, (n_, c_, d, lab, ref) in enumerate(TREE):
    y = 220 + i * 70
    o.append(p(f"position:absolute;left:{1060 + d * 40}px;top:{y}px;font-family:{MONO};font-size:27px;font-weight:700;line-height:56px;color:{c_};white-space:nowrap", e(n_), rise(4) + DELAY(i * 50)))
    if lab:
        o.append(p(f"position:absolute;left:1420px;top:{y + 6}px;width:404px;font-size:22px;line-height:44px;color:{SUB};white-space:nowrap", e(lab) + (f' <span style="color:{RCT};font-weight:700">· {e(ref)}</span>' if ref else ""), rise(4) + DELAY(i * 50)))
o.append(p(f"position:absolute;left:1060px;top:930px;width:764px;font-size:24px;font-weight:700;line-height:1.4;color:{OR};word-break:keep-all", "node_modules는 아직 없어요. 부품은 npm install이 받아요.", rise(5)))
W("done", o, "No를 고르면 폴더를 만들고 Done, Now run과 함께 다음에 칠 세 줄을 알려 줘요. cd my-cafe, npm install, npm run dev예요. 위 줄의 Scaffolding은 뼈대를 세운다는 뜻이고, 홈 폴더 아래 my-cafe에 만들었다고 알려 줘요. 아래 작은 칸은 마지막 질문에 Yes를 골랐을 때예요. 설치를 이어서 하고 Starting dev server로 서버까지 켜요. 오른쪽은 만들어진 폴더예요. 파일이 열 개 남짓 생겼어요. 하나하나는 3강에서 읽고, 오늘은 package.json만 봐요. 눈여겨볼 것은 node_modules가 아직 없다는 거예요. 부품은 다음 명령 npm install이 받아요." + REAL + " 오른쪽 폴더는 ls -a로 본 실제 목록이고, tsconfig 세 개는 한 줄로 줄였어요.", None)
