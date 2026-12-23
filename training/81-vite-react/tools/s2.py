# ---------- part 3 (install and run), part 4 (Oxlint and ESLint) ----------
PART3 = "3 · 설치하고 켜기"
PART4 = "4 · Oxlint와 ESLint"

# ---- package.json ----
o = [sec("pkg")] + head(PART3, "package.json은 부품 목록과 명령 이름표예요", RCT)
PK = R["pkg"].rstrip("\n").split("\n")
ep = Ed(96, 206, 800, PK, fname="package.json", fs=19, lh=1.42, folder="my-cafe")
o.append(ep.html())
LX = 96 + 800 + 40
ix = lambda s_: next(i for i, l in enumerate(PK) if s_ in l)
i_s, i_d, i_v = ix('"scripts"'), ix('"dependencies"'), ix('"devDependencies"')
o.append(ep.lsp(1, i_s, 5, bar=PKG))
o.append(p(f"position:absolute;left:{LX}px;top:{ep.ly(i_s) - 6:.0f}px;width:880px;font-size:30px;font-weight:900;color:{PKG}", "scripts · npm run 이름으로 부르는 명령 (1강)", fade(1)))
o.append(p(f"position:absolute;left:{LX}px;top:{ep.ly(i_s) + 50:.0f}px;width:880px;font-family:{MONO};font-size:24px;line-height:1.6;color:{INK};white-space:pre",
           e("npm run dev   → vite      개발 서버 켜기\nnpm run lint  → oxlint    코드 검사"), fade(1)))
o.append(ep.lsp(2, i_d, 4, bar=NPMC))
o.append(p(f"position:absolute;left:{LX}px;top:{ep.ly(i_d) - 6:.0f}px;width:880px;font-size:30px;font-weight:900;color:{NPMC}", "dependencies · 화면을 그리는 부품", fade(2)))
o.append(p(f"position:absolute;left:{LX}px;top:{ep.ly(i_d) + 46:.0f}px;width:880px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "react와 react-dom은 완성된 사이트에도 같이 들어가요", fade(2)))
o.append(ep.lsp(3, i_v, 9, bar=GR))
o.append(p(f"position:absolute;left:{LX}px;top:{ep.ly(i_v) + 30:.0f}px;width:880px;font-size:30px;font-weight:900;color:{GR}", "devDependencies · 만들 때만 쓰는 도구", fade(3)))
o.append(p(f"position:absolute;left:{LX}px;top:{ep.ly(i_v) + 84:.0f}px;width:880px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "번역기 vite, 타입 검사기 typescript, 실수 검사기 oxlint, 타입 정보 @types. 사이트를 다 만들면 손님 브라우저에는 가지 않아요", fade(3)))
o.append(lspot_off(4))
o.append(p(f"position:absolute;left:{LX}px;top:{ep.ly(i_v) + 230:.0f}px;width:880px;font-size:24px;line-height:1.5;color:{GRAY};word-break:keep-all", "^19.3.1은 19.x 안에서 새 판을 받아도 된다는 표시예요", fade(4)))
W("pkg", o, "만들어진 package.json을 열어 봐요. 1강에서 본 파일과 같은 모양이에요. scripts에는 npm run 뒤에 칠 이름이 있어요. dev를 치면 vite가, lint를 치면 oxlint가 실행돼요. build와 preview는 완성본을 만들 때 쓰고 3강에서 봐요. dependencies에는 react와 react-dom이 있어요. 화면을 그리는 부품이라 완성된 사이트에도 같이 들어가요. devDependencies는 만들 때만 쓰는 도구예요. 번역기 vite, 타입 검사기 typescript, 실수 검사기 oxlint, 타입 정보를 담은 @types가 있어요. 코드를 자바스크립트로 번역하는 일은 vite가 하고, typescript는 타입이 맞는지만 검사해요. 1강에서 npm install -D로 넣는다고 이름만 봤던 칸이에요. 숫자 앞 꺾쇠는 그 큰 번호 안에서 새 판을 받아도 된다는 뜻이에요." + " 파일은 create-vite가 만든 그대로예요.")

# ---- npm install ----
o = [sec("install")] + head(PART3, "npm install이 목록대로 부품을 받아 node_modules에 넣어요", RCT)
ti = TT(96, 214, 980, [cmd("~", "cd my-cafe"), cmd("my-cafe", "npm install")] + lines(LN("install")), 28, folder="my-cafe")
o.append(ti.html())
o.append(ti.boxw(1, ti.find("added"), "added 28 packages", NPMC))
o.append(p(f"position:absolute;left:96px;top:{ti.top + ti.h + 40}px;font-size:120px;font-weight:900;line-height:1;color:{NPMC}", "28", COUNT(1)))
o.append(p(f"position:absolute;left:290px;top:{ti.top + ti.h + 60}px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", f"개 패키지, {R['nm_size']}B", fade(1)))
o.append(p(f"position:absolute;left:290px;top:{ti.top + ti.h + 108}px;font-size:24px;color:{GRAY}", "package.json에 적은 9개가 쓰는 부품까지 같이 받아요", fade(1)))
T1 = R["tree1"]
for i, n_ in enumerate(T1):
    y = 214 + i * 54
    new = n_ in ("node_modules", "package-lock.json")
    c_ = NPMC if new else GRAY
    at = (rise(2) + DELAY(0 if n_ == "node_modules" else 150)) if new else ""
    o.append(p(f"position:absolute;left:1160px;top:{y}px;font-family:{MONO};font-size:27px;font-weight:{700 if new else 400};line-height:50px;color:{c_};white-space:nowrap", e(n_ + ("/" if n_ in ("node_modules", "public", "src") else "")), at))
    if new:
        o.append(tag(1160 + tw(n_ + "/", 27) + 24, y + 25, "받은 부품" if n_ == "node_modules" else "받은 판 번호 기록", NPMC, 2, 24))
o.append(whybox("package.json에 적힌 부품을 한 번에 받아서, 하나씩 설치하지 않아도 돼요", 3))
W("install", o, "cd로 my-cafe에 들어가서 npm install을 쳐요. VS Code에서 File, Open Folder로 my-cafe를 열고 터미널을 새로 열었다면 처음부터 이 폴더라서 cd는 안 쳐도 돼요. package.json의 dependencies와 devDependencies를 읽고 모두 내려받아요. 적힌 건 9개인데 added 28 packages라고 나와요. 9개가 쓰는 부품까지 같이 받아서 그래요. 몇 초면 끝나요. 오른쪽 폴더를 보면 node_modules와 package-lock.json이 새로 생겼어요. node_modules에 받은 부품이 들어 있고, package-lock.json에는 실제로 받은 정확한 판 번호가 적혀요. 1강에서 봤듯이 node_modules는 .gitignore에 있어서 git에 올라가지 않아요. funding 줄은 후원 안내이고, found 0 vulnerabilities는 알려진 보안 문제가 없다는 뜻이에요. 터미널마다 몇 초 걸렸는지는 다를 수 있어요." + REAL + " 크기는 du -sh node_modules로 잰 값이에요.")

# ---- npm run dev ----
o = [sec("dev")] + head(PART3, "npm run dev가 서버를 켜고 주소를 알려 줘요", RCT)
o.append(p(f"position:absolute;left:96px;top:206px;font-family:{MONO};font-size:26px;font-weight:700;line-height:44px;color:{INK}", f'<span style="color:{GRAY}">my-cafe %</span> npm run dev', ""))
o.append(p(f"position:absolute;left:96px;top:248px;font-size:22px;line-height:40px;color:{GRAY}", "치면 터미널 화면이 지워지고 이렇게 남아요"))
tdv = TT(96, 300, 860, lines(LN("dev")), 30, prompt=False, h=330)
o.append(tdv.html())
o.append(tdv.boxw(1, tdv.find("Local"), "http://localhost:5173/", OR))
o.append(tag(96, tdv.top + tdv.h + 40, "localhost는 내 컴퓨터, 5173은 포트(Docker와 데이터베이스 3강)", OR, 1, 26, lead=False))
o.append(cursor(2, tdv.col(tdv.find("Local"), "http") + 160, tdv.cy(tdv.find("Local"))))
o.append(tag(96, tdv.top + tdv.h + 92, "Mac Cmd, Windows Ctrl을 누른 채 주소를 클릭하면 브라우저가 열려요", INK, 2, 26, lead=False))
o.append(cursor_off(3))
o.append(browser(1000, 214, 824, "localhost:5173", "vite.png", attrs=rise(3)))
o.append(tdv.boxw(4, tdv.find("press h"), "press h + enter", GRAY))
o.append(tag(96, tdv.top + tdv.h + 144, "h를 치고 Enter를 누르면 단축키 안내가 나와요", GRAY, 4, 24, lead=False))
o.append(whybox("서버가 켜져 있는 동안 저장할 때마다 번역과 화면 바꾸기를 대신 해 줘요", 5))
W("dev", o, "npm run dev를 치면 package.json의 dev 줄, 그러니까 vite가 실행돼요. 터미널이 지워지고 VITE 글자와 함께 ready가 떠요. Local 줄의 주소가 내 컴퓨터에서 이 프로젝트를 여는 주소예요. localhost는 내 컴퓨터라는 뜻이고 5173은 Vite가 기다리는 번호예요. Docker와 데이터베이스 3강에서 본 포트예요. Mac은 Cmd, Windows는 Ctrl을 누른 채 주소를 클릭하면 브라우저가 열려요. 주소창에 직접 쳐도 돼요. 서버가 켜져 있는 동안 터미널은 서버가 쓰고 있어요. 다른 명령을 치려면 터미널을 하나 더 열어요. HTML과 CSS 1강의 Live Preview처럼 내 컴퓨터에서만 보는 서버예요." + REAL + SHOT)

# ---- hmr ----
o = [sec("hmr")] + head(PART3, "App.tsx를 고쳐 저장하면 새로고침 없이 바로 바뀌어요", RCT)
APP = R.get("app_lines") or ["        <div>", "          <h1>Get started</h1>", "          <p>"]
H1_NEW = '          <h1><span ' + MARK(1)[1:] + ' style="background:rgba(178,106,0,0.35);border-radius:4px">우리 카페</span></h1>'
eh = Ed(96, 214, 800, ["        <div>", "          <h1>우리 카페</h1>", "          <p>"], fname="App.tsx", fs=26, start=18, folder="my-cafe",
        raw_html={1: jsyn("          <h1>").replace("</span>", "</span>", 1) + f'<span{MARK(1)} style="background:rgba(178,106,0,0.35);border-radius:4px;color:{JS["punc"]}">우리 카페</span>' + jsyn("</h1>")})
o.append(eh.html())
o.append(tag(eh.left, eh.top + eh.h + 36, "Get started를 우리 카페로 바꾸고 저장 (Mac Cmd+S, Windows Ctrl+S)", OR, 1, 24, lead=False))
th = TT(96, 560, 800, lines(LN("dev_hmr")), 24, prompt=False, attrs=rise(2), h=140)
o.append(th.html())
o.append(th.boxw(2, 0, "hmr update /src/App.tsx", GR))
o.append(tag(96, th.top + th.h + 36, "Vite가 바뀐 파일 하나만 다시 보냈어요", GR, 2, 24, lead=False))
CW = 864
o.append(browser(960, 214, CW, "localhost:5173", "", img_h=int(CW * 760 / 1200)))
o.append(compare("cmp-hmr", 961, 214 + 59, CW - 2, int(CW * 760 / 1200) - 2,
                 f'<img src="{img64("count.png")}" style="display:block;width:{CW - 2}px;height:{int(CW * 760 / 1200) - 2}px">',
                 f'<img src="{img64("hmr.png")}" style="display:block;width:{CW - 2}px;height:{int(CW * 760 / 1200) - 2}px">', start=50))
o.append(note(960, 214 + 59 + int(CW * 760 / 1200) + 24, CW, "가운데 막대를 끌어 저장 전과 후를 비교해요. 눌러 둔 Count is 3이 그대로라 새로고침이 아니에요.", SUB, 24, rise(3)))
W("hmr", o, "서버를 켜 둔 채로 App.tsx를 열고 h1의 Get started를 우리 카페로 바꿔 저장해요. 브라우저를 새로고침하지 않아도 제목이 바로 바뀌어요. 터미널에는 hmr update 줄이 찍혀요. HMR은 바뀐 부분만 바꿔 끼운다는 뜻이에요. 오른쪽 화면은 끌어서 비교하는 장이에요. 왼쪽이 저장 전, 오른쪽이 저장 후예요. 저장 전에 Count 버튼을 세 번 눌러 두었는데 저장한 뒤에도 3이에요. 페이지를 새로 연 게 아니라 바뀐 곳만 갈아 끼웠다는 증거예요. HTML과 CSS 1강에서 Live Preview가 저장하면 다시 그려 주던 것과 비슷하지만, Vite는 번역까지 해서 보내요." + REAL + SHOT + " 저장 전과 후 그림은 같은 창 하나에서 찍었고, 그동안 페이지를 새로 연 횟수는 0번이었어요.")

# ---- stop ----
o = [sec("stop")] + head(PART3, "Ctrl+C로 서버를 끄면 브라우저도 연결이 끊겨요", RCT)
ts_ = TT(96, 214, 900, lines(LN("dev_stop", after="h")), 30, folder="my-cafe")
o.append(ts_.html())
o.append(ts_.boxw(1, ts_.find("^C"), "^C", RED))
o.append(keys(1, 1060, 260, "Ctrl+C"))
o.append(tag(1060, 360, "Mac도 control+C예요. q + Enter도 같아요", RED, 1, 26, lead=False))
o.append(f'<div{rise(2)} style="position:absolute;left:1060px;top:450px;width:764px;height:400px;background:#FFFFFF;border:1px solid #DAD7CF;border-radius:14px;overflow:hidden">'
         + f'<div style="height:52px;background:#F1F0EC;border-bottom:1px solid #E1DED6;display:flex;align-items:center;padding:0 20px">' + p(f"font-family:{MONO};font-size:20px;color:{SUB}", "localhost:5173") + '</div>'
         + p(f"position:absolute;left:56px;top:110px;font-size:36px;font-weight:700;color:{INK}", "사이트에 연결할 수 없음")
         + p(f"position:absolute;left:56px;top:176px;font-size:24px;color:{SUB}", "<b>localhost</b>에서 연결을 거부했습니다.")
         + p(f"position:absolute;left:56px;top:300px;font-family:{MONO};font-size:20px;color:{GRAY}", "ERR_CONNECTION_REFUSED") + '</div>')
o.append(tag(1060, 900, "다시 켜려면 npm run dev", GR, 3, 28, lead=False))
W("stop", o, "서버를 끄는 법이에요. 서버를 켠 터미널을 누르고 Ctrl과 C를 같이 눌러요. Mac도 Cmd가 아니라 control과 C예요. 파이썬 프로그래밍 7강과 자바스크립트 3강에서 무한 반복을 멈출 때와 같은 키예요. 터미널에 ^C가 찍히고 프롬프트가 다시 나오면 꺼진 거예요. h를 눌러 본 단축키 안내에 있던 q 더하기 Enter로도 꺼져요. 서버가 꺼지면 브라우저를 새로고침했을 때 사이트에 연결할 수 없음이 떠요. 5173번에서 기다리는 서버가 없어서예요. 다시 보려면 npm run dev를 쳐요. VS Code를 껐다 켜도 서버는 꺼져 있어요." + REAL + " 브라우저 오류 화면은 그린 그림이고, ERR_CONNECTION_REFUSED는 서버를 끈 뒤 Playwright Chromium으로 접속했을 때 받은 실제 오류 이름이에요.")

# ---- compare with uv (09) ----
o = [sec("compare-uv")] + head(PART3, "터미널과 Git 10강의 uv와 하는 일이 짝지어져요", RCT)
ROWS_U = [("프로젝트 만들기", "uv init", "npm create vite@latest …"), ("부품 목록", "pyproject.toml", "package.json"),
          ("받은 판 번호 기록", "uv.lock", "package-lock.json"), ("부품이 들어가는 곳 (git에 안 올려요)", "<code>.venv</code>", "node_modules"),
          ("목록대로 받기", "uv sync", "npm install"), ("실행하기", "uv run main.py", "npm run dev")]
o.append(table(96, 230, 1728, ["하는 일", "파이썬 (09 uv)", "React (오늘 npm)"], [(e(a), f"<code>{e(b)}</code>" if not b.startswith("<") else b, e(c)) for a, b, c in ROWS_U],
               [560, 520, 648], fs=30, rowh=96, attrs=STAGGER(1), mono=[2], colors={2: RCT, ("h", 2): RCT}))
o.append(caption("이름은 달라도 순서는 같아요. 만들고, 목록대로 받고, 실행해요.", order=2))
W("compare-uv", o, "터미널과 Git 10강에서 uv로 파이썬 프로젝트를 만든 것과 나란히 놓아 봐요. uv init이 npm create vite예요. 부품 목록 pyproject.toml이 package.json이고, 판 번호 기록 uv.lock이 package-lock.json이에요. 부품이 들어가는 .venv 폴더가 node_modules예요. 둘 다 git에 올리지 않고 받은 사람이 다시 만들어요. uv sync가 npm install이고, uv run이 npm run이에요. 언어는 달라도 만들고, 목록대로 받고, 실행하는 순서는 같아요.")

# =====================================================================================================================
# part 4: Oxlint and ESLint
# =====================================================================================================================
o = [sec("lint-why")] + head(PART4, "린터는 실행하기 전에 코드 실수를 찾아 줘요", RCT)
el = Ed(96, 214, 820, ["function App() {", "  const price = 4500", "  const [count, setCount] = useState(0)"], fname="App.tsx", fs=26, start=7, folder="my-cafe")
o.append(el.html())
o.append(el.ringw(1, 1, "  const ", "price", OR))
o.append(tag(96, el.top + el.h + 40, "만들고 한 번도 안 쓴 변수예요. 화면은 그대로 잘 떠요", OR, 1, 26, lead=False))
tl_ = TT(960, 214, 864, [cmd("my-cafe", "npm run lint")] + lines(LN("lint_ox")), 22, folder="my-cafe", minfs=19)
o.append(tl_.html())
o.append(tl_.boxw(2, tl_.find("src/App.tsx:8:9"), "src/App.tsx:8:9", OXC))
o.append(tl_.boxw(3, tl_.find("──┬──"), "──┬──", OR))
o.append(tag(96, el.top + el.h + 110, "npm run lint → 8번 줄 9번째 칸을 짚어 줘요", OXC, 2, 26, lead=False))
o.append(tag(96, el.top + el.h + 170, "help 줄에 고치는 법: 지우거나 쓰기", GRAY, 3, 24, lead=False))
o.append(whybox("실행해서는 안 보이는 실수를 화면을 열어 보기 전에 미리 알려 줘서, 쌓이기 전에 고쳐요", 4))
W("lint-why", o, "린터가 무엇을 하는지 봐요. App 함수 안에 price 변수를 만들고 한 번도 안 썼어요. 오류가 아니라서 화면은 그대로 잘 떠요. 하지만 쓰지 않는 변수는 지우는 걸 깜빡했거나 이름을 잘못 쓴 흔적일 때가 많아요. npm run lint를 치면 package.json의 lint 줄, oxlint가 실행돼요. src/App.tsx 8번 줄 9번째 칸에 price를 만들고 안 썼다고 짚어 줘요. 아래 help 줄에는 지우라는 고치는 법도 있어요. 경고 표시라서 지워도 되고, 나중에 쓸 거면 그대로 둬도 돼요." + REAL + " 노란 경고 색은 터미널마다 달라서 그림에는 기본 색으로 그렸어요.", ("p4", "Oxlint와 ESLint"))

# ---- same mistake, two linters ----
o = [sec("lint-compare")] + head(PART4, "같은 실수를 Oxlint와 ESLint가 둘 다 찾아요", RCT)
ta = TT(96, 290, 864, [cmd("my-cafe", "npm run lint")] + lines(LN("lint_ox")), 22, folder="my-cafe", minfs=18)
tb = TT(1000, 290, 824, [cmd("lint-es", "npm run lint")] + lines(LN("lint_es")), 22, folder="lint-es", minfs=18)
o += [ta.html(), tb.html()]
o.append(chip(96, 212, f"Oxlint · {R['time_ox']}초", OXC, 30, fade(1), fill=True))
o.append(chip(1000, 212, f"ESLint · {R['time_es']}초", ESC, 30, fade(1), fill=True))
o.append(ta.boxw(2, ta.find("8:9"), "8:9", OR, pad=4))
o.append(tb.boxw(2, tb.find("8:9"), "8:9", OR, pad=4))
o.append(ta.under(3, ta.find("no-unused-vars"), "no-unused-vars", OR))
o.append(tb.under(3, tb.find("no-unused-vars"), "no-unused-vars", OR))
o.append(caption("찾은 자리와 규칙 이름이 같아요. Oxlint는 경고로, ESLint는 오류로 알려요.", order=4))
W("lint-compare", o, "같은 App.tsx를 ESLint로 만든 프로젝트에도 넣고 둘 다 돌려 봤어요. 둘 다 8번 줄 9번째 칸의 price를 짚어요. 규칙 이름도 no-unused-vars로 같아요. Oxlint가 ESLint 규칙을 그대로 옮겨 와서 그래요. 다른 점은 둘이에요. Oxlint는 경고, ESLint는 오류로 알려요. 그리고 Oxlint는 코드 주변 줄까지 그려서 보여 줘요. 위 초는 각 검사기를 다섯 번 돌려 가장 빨랐던 시간이에요. 파일이 세 개뿐인 작은 프로젝트라 둘 다 1초 안이지만, 파일이 많아지면 차이가 더 벌어져요." + REAL + " 초는 node_modules/.bin의 oxlint와 eslint를 다섯 번씩 실행해 잰 가장 짧은 시간이에요.")

# ---- comparison table ----
o = [sec("lint-table")] + head(PART4, "새 프로젝트는 Oxlint, 팀이 ESLint를 쓰면 ESLint", RCT)
ROWS_L = [("만든 언어", "Rust", "JavaScript"),
          ("이 프로젝트 검사 시간", f"{R['time_ox']}초", f"{R['time_es']}초"),
          ("npm install로 받는 패키지", ltext(LN("install")[0]).split(",")[0].replace("added ", "") , ltext(LN("install_es")[0]).split(",")[0].replace("added ", "")),
          ("규칙", "885개 넘게, ESLint 규칙을 옮겨 와요", "기본 규칙에 플러그인으로 더해요"),
          ("설정 파일", ".oxlintrc.json", "eslint.config.js"),
          ("이럴 때 골라요", "새로 시작하는 프로젝트", "팀이 이미 쓰거나, 꼭 필요한 플러그인이 있을 때")]
o.append(table(96, 220, 1728, ["", "Oxlint", "ESLint"], [(e(a), e(b), e(c)) for a, b, c in ROWS_L], [480, 620, 628], fs=28, rowh=104,
               attrs=STAGGER(1), colors={1: OXC, 2: ESC, ("h", 1): OXC, ("h", 2): ESC}))
o.append(caption("둘 다 같은 일을 해요. 수업은 기본값 Oxlint를 써요.", order=2))
W("lint-table", o, "둘을 표로 정리해요. Oxlint는 Rust라는 빠른 언어로 만들었고, ESLint는 자바스크립트로 만들었어요. 우리 프로젝트에서 잰 시간도 Oxlint가 훨씬 짧아요. Oxlint 공식 문서는 50배에서 100배 빠르다고 소개해요. ESLint를 고르면 받는 패키지도 많아져요. 규칙은 Oxlint에 885개 넘게 들어 있고 대부분 ESLint 규칙을 옮겨 온 거예요. ESLint는 오래 써 온 만큼 회사와 오픈 소스에서 쓰는 플러그인이 많아요. Oxlint도 ESLint 플러그인을 쓰는 기능을 시험 중이에요. 새로 시작하면 기본값 Oxlint로 충분하고, 팀이 이미 ESLint를 쓰거나 Oxlint에 없는 플러그인이 꼭 필요하면 ESLint를 골라요."
  + " 규칙 수와 50~100배는 oxc.rs의 Oxlint 문서(2026-12 확인)에서 옮겼어요. 시간과 패키지 수는 이 덱을 만들 때 실제로 잰 값이에요.")

# ---- config files ----
o = [sec("lint-config")] + head(PART4, "설정 파일은 처음 만든 그대로 두고 써요", RCT)
OXR = R["oxlintrc"].rstrip("\n").split("\n")
ESR = R["eslint_config"].rstrip("\n").split("\n")
eo = Ed(96, 214, 1000, OXR, fname=".oxlintrc.json", fs=19, folder="my-cafe")
ee = Ed(1136, 214, 688, ESR, fname="eslint.config.js", fs=17, lh=1.4, folder="lint-es")
o += [eo.html(), ee.html()]
o.append(eo.lsp(1, 2, 1, bar=OXC))
o.append(tag(96, eo.top + eo.h + 36, "plugins: react, typescript 규칙을 켜요", OXC, 1, 26, lead=False))
o.append(lspot_off(2))
o.append(tag(96, eo.top + eo.h + 96, "Oxlint는 JSON, ESLint는 자바스크립트 파일이에요", INK, 2, 26, lead=False))
o.append(tag(96, eo.top + eo.h + 156, "규칙을 바꿀 일이 생길 때만 열어요", GRAY, 2, 24, lead=False))
W("lint-config", o, "린터를 고르면 설정 파일도 달라져요. Oxlint는 .oxlintrc.json이라는 JSON 파일이에요. 자바스크립트 7강에서 배운 JSON 모양이라 읽기 쉬워요. plugins 줄이 React와 TypeScript용 규칙을 켜요. ESLint는 eslint.config.js라는 자바스크립트 파일이에요. 위에서 여러 도구를 불러와서 아래에서 합쳐요. 둘 다 create-vite가 쓸 만하게 만들어 둔 거라, 처음에는 열지 않고 그대로 써요. 규칙을 끄거나 켤 일이 생길 때 여는 파일이에요." + " 두 파일은 create-vite가 만든 그대로예요.")
