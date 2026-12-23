# Slides of deck 82, parts 3 to 5, recap and toc. Run through gen.py.

# =====================================================================================================================
# Part 3: the rest of the folder
# =====================================================================================================================
P3 = "3. 나머지 폴더와 설정 파일"

# assets vs public
o = [sec("assets")] + head(P3, "그림은 src/assets에 두고 import해요. 이름 그대로 써야 하면 public", PUB)
CW3 = 560
xs3 = [96, 96 + CW3 + 40, 96 + 2 * (CW3 + 40)]
o.append(sat_label(xs3[0], 186, "어디에 두나요", SUB))
o.append(sat_label(xs3[1], 186, "코드에서 부르는 법", SUB))
o.append(sat_label(xs3[2], 186, "npm run build 뒤 dist", SUB, rise(3)))
def lane(y, h, c):
    cc = c.lstrip("#")
    return f'<div style="position:absolute;left:80px;top:{y}px;width:1760px;height:{h}px;border-radius:16px;background:rgba({int(cc[0:2], 16)},{int(cc[2:4], 16)},{int(cc[4:6], 16)},0.07)"></div>'
LA, LB = 230, 600
o.append(lane(LA, 330, APPC))
o.append(lane(LB, 330, PUB))
def mono_list(x, y, items, color, fs=26, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-family:{MONO};font-size:{fs}px;line-height:1.7;white-space:pre;color:{color}", "<br>".join(items), attrs)
o.append(mono_list(xs3[0] + 24, LA + 30, ["src/assets/", "  hero.png", "  react.svg", "  vite.svg"], APPC, 28))
o.append(mono_list(xs3[0] + 24, LB + 30, ["public/", "  favicon.svg", "  icons.svg"], PUB, 28))
o.append(mono_list(xs3[1] + 10, LA + 30, [], APPC))
o.append(p(f"position:absolute;left:{xs3[1]}px;top:{LA + 30}px;width:{CW3}px;font-family:{MONO};font-size:22px;line-height:1.8;white-space:pre;color:{INK}",
           light("import heroImg from './assets/hero.png'") + "<br><br>" + f'<span style="color:#800000">&lt;img</span> <span style="color:#E50000">src</span>=' + light("{heroImg}") + f' <span style="color:#800000">/&gt;</span>', rise(1)))
o.append(p(f"position:absolute;left:{xs3[1]}px;top:{LB + 30}px;width:{CW3}px;font-family:{MONO};font-size:22px;line-height:1.8;white-space:pre;color:{INK}",
           e('<link rel="icon" href="/favicon.svg" />') + "<br><br>" + e('<use href="/icons.svg#…" />') + "<br>" + f'<span style="font-family:{SANS};color:{SUB}">주소 /로 시작, public은 빼고 적어요</span>', rise(2)))
dist = R["dist"]
hero = next(d for d in dist if "hero" in d)
o.append(mono_list(xs3[2] + 10, LA + 30, [hero, "", "이름 뒤에 글자가 붙어요"], APPC, 24, rise(3)))
o.append(mono_list(xs3[2] + 10, LB + 30, ["dist/favicon.svg", "dist/icons.svg", "", "이름 그대로 복사돼요"], PUB, 24, rise(3)))
o.append(p(f"position:absolute;left:{xs3[2] + 10}px;top:{LA + 30 + 24 * 1.7 * 2}px;font-size:24px;color:{SUB}", " ", ""))
o.append(why("import한 그림은 Vite가 챙겨서, 파일 이름이 틀리면 저장하자마자 오류로 알려 줘요.", 4))
W("assets", o, "그림 파일을 두는 곳은 두 군데예요. 위 줄의 src/assets는 코드에서 import해서 쓰는 그림이에요. App.tsx 2줄이 hero.png를 heroImg라는 이름으로 가져오고, img의 src에 중괄호로 넣어요. 아래 줄의 public은 주소로 바로 부르는 파일이에요. index.html의 아이콘처럼 /favicon.svg라고 적고, 주소에 public은 적지 않아요. npm run build로 완성본을 만들면 차이가 보여요. assets의 그림은 이름 뒤에 글자가 붙어서 dist/assets 안에 들어가고, public의 파일은 이름 그대로 dist에 복사돼요. 정하기 어려우면 src/assets에 두고 import해요. 이름이 틀리면 Vite가 바로 오류로 알려 줘서 실수를 일찍 찾아요. favicon처럼 주소가 정해져 있어야 하는 파일만 public에 둬요." + " dist 목록은 npm run build를 실제로 실행해서 만든 폴더예요." + TPL)

# package.json scripts
pj = src("package.json")
o = [sec("package")] + head(P3, "npm run dev는 package.json scripts 칸의 vite를 실행해요", CFG)
pl0 = flines(pj)
_ddi = next(i for i, l in enumerate(pl0) if '"devDependencies"' in l)
pl = pl0[:_ddi + 1] + [f"__FOLD__도구 {len(pl0) - _ddi - 3}줄 접음"] + pl0[-2:]
ep = ed_lines("package.json", pl, 96, 190, 900, fs=25, total=len(pl0))
o.append(ep.html())
si = next(i for i, l in enumerate(pl) if '"scripts"' in l)
o.append(ep.lsp(1, si + 1, 4, MAINC))
di = next(i for i, l in enumerate(pl) if '"dependencies"' in l)
ddi = next(i for i, l in enumerate(pl) if '"devDependencies"' in l)
o.append(tag(ep.end(si + 1) + 20, ep.cy(si + 1), "npm run dev", MAINC, 1, 24, mono=True))
o.append(tag(ep.end(si + 2) + 20, ep.cy(si + 2), "npm run build", MAINC, 1, 24, mono=True))
o.append(lspot_off(2))
o.append(tint(2, ep.left + ep.gut - 8, ep.ly(di), ep.w - ep.gut, 4 * ep.fs * ep.lh, APPC, 0.18))
o.append(tag(ep.end(di) + 20, ep.cy(di), "화면에 쓰는 패키지", APPC, 2, 24))
o.append(tint(3, ep.left + ep.gut - 8, ep.ly(ddi), ep.w - ep.gut, 2 * ep.fs * ep.lh, GRAY, 0.22))
o.append(tag(ep.end(ddi) + 20, ep.cy(ddi), "만드는 동안만 쓰는 도구", GRAY, 3, 24))
dv = term_lines(R["term"]["dev"])
th, thtml = term(1060, 190, 764, dv, 21, attrs=rise(4))
o.append(thtml)
vi = next(i for i, l in enumerate(dv) if l.strip() == "> vite")
o.append(box(4, 1060 + 24 - 6, 190 + 46 + 12 + (vi + 1) * 31.5 - 2, tw("> vite", 21) + 12, 35, MAINC, 4, 8))
o.append(tag(1060, 190 + th + 40, "터미널 첫 줄에 실제로 실행한 명령이 찍혀요", MAINC, 4, 24, lead=False, w=764))
W("package", o, "1강에서 본 package.json이에요. 오늘은 scripts 칸만 자세히 봐요. npm run 뒤에 적는 이름이 여기 있어요. npm run dev를 치면 dev 칸에 적힌 vite가 실행돼요. 오른쪽 터미널 둘째 줄 > vite가 그 증거예요. build는 타입 검사(tsc -b)를 한 뒤 vite build로 완성본을 만들고, lint는 oxlint로 코드를 검사하고, preview는 만든 완성본을 미리 띄워요. 아래 dependencies는 화면에 실제로 쓰는 react와 react-dom이고, devDependencies는 만드는 동안만 쓰는 도구예요. Vite, TypeScript, oxlint가 여기 있어요." + TPL + TERMN)

# config files table
o = [sec("config")] + head(P3, "설정 파일은 각자 읽는 도구가 있고, 처음엔 그대로 둬요", CFG)
CFGS = [("vite.config.ts", "Vite", "개발 서버와 build 설정 (React 플러그인)", "포트를 바꿀 때 (5파트)"),
        ("tsconfig.json  .app  .node", "TypeScript", "타입 검사 규칙, 세 파일이 나눠 맡아요", "거의 안 고쳐요 (4강)"),
        (".oxlintrc.json", "oxlint", "npm run lint의 코드 검사 규칙", "ESLint를 고르면 eslint.config.js"),
        (".gitignore", "Git", "node_modules, dist는 GitHub에 안 올려요", "터미널과 Git 5강에서 배운 그 파일"),
        ("package-lock.json", "npm", "설치한 패키지의 정확한 버전 기록", "npm install이 고쳐요"),
        ("README.md", "사람", "프로젝트 설명서", "내 설명으로 바꿔도 돼요")]
HY = 196
heads_ = [("파일", 96, 560), ("읽는 도구", 676, 230), ("하는 일", 926, 560), ("언제 고치나요", 1506, 330)]
for t, x, w in heads_:
    o.append(p(f"position:absolute;left:{x}px;top:{HY}px;width:{w}px;font-size:24px;font-weight:700;color:{SUB}", t))
rows_html = []
for k, (f, tool, job, when) in enumerate(CFGS):
    y = HY + 50 + k * 112
    rows_html.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1730px;height:112px;border-top:2px solid {LINE}">'
                     + p(f"position:absolute;left:0;top:34px;width:560px;font-family:{MONO};font-size:28px;font-weight:700;color:{CFG};white-space:nowrap", e(f))
                     + p(f"position:absolute;left:580px;top:34px;width:230px;font-size:28px;font-weight:700;color:{INK}", e(tool))
                     + p(f"position:absolute;left:830px;top:18px;width:560px;font-size:27px;line-height:1.4;color:{INK};word-break:keep-all", e(job))
                     + p(f"position:absolute;left:1410px;top:18px;width:320px;font-size:25px;line-height:1.4;color:{SUB};word-break:keep-all", e(when)) + '</div>')
o.append(f'<div{STAGGER(1)}>' + "".join(rows_html) + '</div>')
o.append(caption("이름에 config, rc가 붙은 파일은 도구의 설정 파일이에요.", 960, 2))
W("config", o, "남은 파일은 모두 어떤 도구가 읽는 설정 파일이에요. vite.config.ts는 Vite가 읽어요. 개발 서버와 build 설정이 있고, 지금은 React를 쓴다는 플러그인 한 줄이 전부예요. tsconfig 세 파일은 TypeScript가 읽는 검사 규칙이에요. tsconfig.json이 나머지 둘을 묶고, app은 src의 코드, node는 vite.config.ts를 맡아요. .oxlintrc.json은 npm run lint가 읽는 코드 검사 규칙이에요. 2강의 선택 화면에서 ESLint를 골랐다면 이 자리에 eslint.config.js가 있어요. .gitignore는 Git이 읽어요. node_modules와 dist를 GitHub에 올리지 않게 막아 둬요. package-lock.json은 npm install이 설치한 정확한 버전을 적어 두는 파일이라 손으로 고치지 않아요. README.md는 사람이 읽는 설명서예요. 처음에는 모두 그대로 두고, 고칠 일이 생기면 그 도구의 문서를 찾아봐요." + TPL)

# build
o = [sec("build")] + head(P3, "npm run build는 올릴 완성본을 dist 폴더에 만들어요", VITE)
bl = term_lines(R["term"]["build"])
bl = [l for l in bl if "rendering chunks" not in l]
th, thtml = term(96, 190, 1100, bl, 21, cmd="npm run build")
o.append(thtml)
ji = next(i for i, l in enumerate(bl) if "index-" in l and ".js" in l)
o.append(box(1, 96 + 24 - 6, 190 + 46 + 12 + (ji + 1) * 31.5 - 2, 1100 - 36, 36, VITE, 4, 8))
o.append(tag(96, 190 + th + 40, ".tsx 파일들이 JS 한 파일로 묶였어요", VITE, 1, 26, lead=False))
dx = R["distIndex"].rstrip("\n").split("\n")
dsi = next(i for i, l in enumerate(dx) if "<script" in l)
ed_ = Ed(1240, 190, 584, [l[4:] if l.startswith("    ") else l for l in dx[3:dsi + 2]], fname="index.html", fs=17, start=4, folder="dist",
         raw_html={k: htmlsyn(l[4:] if l.startswith("    ") else l) for k, l in enumerate(dx[3:dsi + 2])}, attrs=rise(2))
o.append(ed_.html())
o.append(ed_.lsp(2, dsi - 3, 1, VITE))
o.append(tag(1240, ed_.top + ed_.h + 40, "main.tsx 대신 완성된 JS를 불러요", VITE, 2, 24, lead=False, w=584))
o.append(note(1240, ed_.top + ed_.h + 100, 584, "만든 완성본은 <b>npm run preview</b>로 미리 띄워 봐요. dist는 .gitignore에 있어서 GitHub에 안 올라가요.", SUB, 24, rise(3)))
W("build", o, "npm run dev는 만드는 동안 쓰는 서버예요. 다 만든 페이지를 다른 곳에 올릴 때는 npm run build로 완성본을 만들어요. 먼저 tsc -b로 타입을 검사하고, vite build가 .tsx를 JS로 바꿔 한 파일로 묶어요. 결과는 dist 폴더에 생겨요. dist/assets의 index-로 시작하는 js 파일 하나에 React와 우리 코드가 모두 들어 있어요. dist/index.html을 열어 보면 main.tsx 대신 이 js 파일을 불러요. 이제 브라우저가 바로 읽을 수 있어서 Vite 없이도 떠요. 만든 결과는 npm run preview로 미리 볼 수 있어요. dist는 언제든 다시 만들 수 있어서 .gitignore로 GitHub에 올리지 않아요. 실제로 어디에 올리는지는 배포를 다룰 때 배워요." + TERMN + " 이름 뒤의 글자는 build할 때마다 달라질 수 있어요.")

# vs 74
o = [sec("vs")] + head("비교", "자바스크립트 8강의 js-web과 my-cafe를 나란히 놓아 봐요", GRAY)
VS = [("첫 페이지", "index.html, 목록을 적어 둠", "index.html, 빈 #root만"), ("동작", "main.js 한 파일", "main.tsx와 App.tsx"),
      ("화면 만들기", "createElement, append", "App의 JSX를 render"), ("모양", "style.css를 link로", "index.css, App.css를 import"),
      ("그림", "images/ 폴더, 경로로", "src/assets에서 import, public"), ("띄우기", "Live Preview (3000)", "npm run dev (5173)"),
      ("브라우저가 읽는 것", "우리가 쓴 파일 그대로", "Vite가 바꾼 JS")]
o.append(p(f"position:absolute;left:520px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "자바스크립트 8강 ~/js-web"))
o.append(p(f"position:absolute;left:1180px;top:196px;font-size:30px;font-weight:900;color:{APPC}", "React 3강 ~/my-cafe"))
rr = []
for k, (a_, b_, c_) in enumerate(VS):
    y = 256 + k * 96
    rr.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1730px;height:96px;border-top:2px solid {LINE};display:flex;align-items:center">'
              + p(f"width:424px;font-size:28px;font-weight:700;color:{SUB}", e(a_)) + p(f"width:660px;font-size:29px;color:{INK}", e(b_))
              + p(f"font-size:29px;font-weight:700;color:{APPC}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1)}>' + "".join(rr) + '</div>')
o.append(caption("하는 일은 같고, 파일을 나눈 방법과 띄우는 도구가 달라요.", 960, 2))
W("vs", o, "자바스크립트 8강에서 만든 js-web과 오늘의 my-cafe를 나란히 놓았어요. 첫 페이지는 둘 다 index.html이지만, my-cafe는 빈 자리만 두어요. 동작은 main.js 한 파일에서 main.tsx와 App.tsx 둘로 나뉘었어요. 화면은 createElement와 append 대신 App의 JSX를 render로 그려 넣어요. CSS는 link 대신 import로 붙이고, 그림은 import하거나 public에 둬요. 띄우는 도구도 Live Preview에서 npm run dev로 바뀌었어요. 가장 큰 차이는 마지막 줄이에요. js-web은 우리가 쓴 파일을 브라우저가 그대로 읽었고, my-cafe는 Vite가 바꾼 JS를 읽어요. 그래서 개발 서버가 꼭 켜져 있어야 해요.")

# =====================================================================================================================
# Part 4: errors and traps
# =====================================================================================================================
P4 = "4. 오류와 함정"
# text inside #root is replaced
o = [sec("einroot")] + head(P4, "index.html의 #root 안에 적은 글자는 React가 덮어써요", RED)
ir = SC["inroot"]["files"]["index.html"]["text"]
eir = ed("index.html", ir, 96, 196, 900, fs=26)
o.append(eir.html())
ri2 = next(i for i, l in enumerate(flines(ir)) if "오늘의 메뉴" in l)
o.append(eir.lsp(1, ri2 - 1, 3, RED))
b1 = Browser(1050, 196, 774, SC["inrootNojs"]["shot"], "localhost:5173 (JS 끔)", h_css=210)
b2 = Browser(1050, 196 + b1.h + 90, 774, SC["inroot"]["shot"], "localhost:5173", h_css=330, y0=y0 + 140, attrs=rise(2))
o.append(sat_label(1050, 160, "main.tsx가 돌기 전", GRAY))
o.append(b1.html())
o.append(sat_label(1050, b2.top - 36, "render가 끝난 뒤", RED, rise(2)))
o.append(b2.html())
o.append(arrow(1437, b1.top + b1.h + 14, 1437, b2.top - 44, RED, 2, 5))
o.append(tag(96, eir.top + eir.h + 50, "오류 없이 사라져요. 화면 글자는 App.tsx에 적어요", RED, 3, 28, lead=False))
W("einroot", o, "첫 번째는 오류 메시지가 없는 함정이에요. HTML과 CSS 1강부터 하던 대로 index.html의 #root 안에 h1을 적었어요. JS를 끈 브라우저에서는 오늘의 메뉴가 보여요. 그런데 JS가 켜지면 main.tsx의 render가 #root 안을 App의 내용으로 통째로 바꿔요. 그래서 우리가 적은 h1은 오류 없이 사라지고 템플릿 화면만 남아요. #root는 React가 맡은 자리라서 안을 비워 두고, 화면에 나올 글자는 App.tsx에 적어요." + SHOT + " 위 그림은 JS를 끈 Chromium, 아래 그림은 켠 Chromium의 캡처예요.")

# no export default
o = [sec("enoexport")] + head(P4, "export default를 지우면 빈 화면과 SyntaxError가 나요", RED)
ne = SC["noexport"]["files"]["App.tsx"]["text"]
ene = ed("src/App.tsx", ne, 96, 196, 820, fs=32)
o.append(ene.html())
o.append(tag(96, ene.top + ene.h + 44, "마지막 줄 export default App이 빠졌어요", RED, 1, 26, lead=False))
bn = Browser(1000, 196, 824, SC["noexport"]["shot"], "localhost:5173", h_css=180)
o.append(bn.html())
msg = next(l for l in SC["noexport"]["logs"] if l["kind"] == "pageerror")
ch, chtml = console_box(1000, bn.top + bn.h + 40, 824, [("err", f"Uncaught {msg['name']}: {msg['text']}", "")], 22, rise(1))
o.append(chtml)
cy_ = bn.top + bn.h + 40
o.append(underline(2, 1052, 1052 + tw("does not provide an export named 'default'", 22) * 0.62, cy_ + DT_TAB + 6 + 9 + 33 * 2 + 30, RED, 5))
fix = ed_lines("src/App.tsx", ["export default App;"], 96, 640, 820, fs=32, attrs=rise(3))
fix.start = 5
o.append(sat_label(96, 604, "고치기: 마지막 줄을 되살려 저장하고 새로고침(F5)해요", GR, rise(3)))
o.append(fix.html())
o.append(note(96, fix.top + fix.h + 30, 820, "main.tsx의 <b>import App from './App.tsx'</b>가 가져갈 것을 못 찾았다는 뜻이에요.", SUB, 26, rise(3)))
W("enoexport", o, "App.tsx 마지막 줄 export default App을 지우고 저장한 다음 새로고침(F5, Mac은 Cmd+R)해 봐요. 화면이 하얗게 비어요. F12의 Console에는 Uncaught SyntaxError: The requested module '/src/App.tsx' does not provide an export named 'default'가 나와요. App.tsx가 기본으로 내보내는 것이 없다는 뜻이에요. main.tsx 4줄 import App from './App.tsx'가 가져갈 것을 못 찾아서 아무것도 그리지 못했어요. 마지막 줄에 export default App을 되살려 저장하고 한 번 더 새로고침하면 돌아와요. 파일을 불러오다 멈춘 페이지는 저장만으로 다시 그려지지 않아요. 화면이 하얗게 비면 먼저 F12 Console을 여는 습관을 들여요." + SHOT + " Console 줄은 그때 Chromium이 알린 오류 문구를 그대로 옮긴 그림이에요." + PRET)

# two parents → overlay
o = [sec("etwo")] + head(P4, "return 안에 태그를 두 덩어리로 두면 Vite가 빨간 창을 띄워요", RED)
tp = flines(src("src/App.tsx"))  # placeholder
tpx = open(os.path.join(HERE, "files", "twoparents", "App.tsx")).read()
et = ed("src/App.tsx", tpx, 96, 196, 760, fs=26)
o.append(et.html())
o.append(et.lsp(1, 2, 2, RED))
o.append(tag(96, et.top + et.h + 34, "h1과 p가 나란히, 감싸는 태그가 없어요", RED, 1, 24, lead=False))
ob = Browser(900, 196, 924, "overlay.png", "localhost:5173", h_css=450, y0=20, x0=100, w_css=820, attrs=rise(2))
o.append(ob.html())
o.append(underline(3, *(lambda a, b: (a[0], b[0], a[1]))(ob.pt(166, 121), ob.pt(874, 121)), RED, 5))
o.append(ring(4, *ob.rect([212, 240, 448, 28], 10), GR, 5))
fx = ["return (", "  <>", "    <h1>우리 카페</h1>", "    <p>오늘의 메뉴</p>", "  </>", ");"]
fe = ed_lines("src/App.tsx", fx, 96, 716, 760, fs=22, attrs=rise(4))
fe.start = 2
o.append(fe.html())
o.append(sat_label(96, 680, "고치기: Help가 알려 준 대로 <> </>로 감싸요", GR, rise(4)))
W("etwo", o, "이번에는 return 안에 h1과 p를 나란히 적었어요. 저장하면 브라우저에 빨간 테두리 창이 떠요. Vite가 띄우는 오류 창이에요. 첫 줄 Adjacent JSX elements must be wrapped in an enclosing tag는 나란히 놓인 JSX를 감싸는 태그가 없다는 뜻이에요. 아래 src/App.tsx:4:5가 문제가 난 파일과 줄이고, Help 줄이 고치는 법까지 알려 줘요. JSX fragment, 곧 이름 없는 태그 <> </>로 감싸라고요. 템플릿 App.tsx가 처음부터 <>로 감싸 있던 까닭이에요. 고쳐서 저장하면 창은 저절로 닫혀요. 같은 내용이 npm run dev를 켠 터미널에도 찍혀요. 이 파일은 문법이 틀려서 Prettier도 정리하지 못하고 그대로 남아요." + " 빨간 창은 개발 서버가 켜진 페이지에서 파일을 저장했을 때 Chromium에 실제로 뜬 창을 잘라 보여 줘요.")

# id changed
o = [sec("eroot")] + head(P4, "#root의 이름을 바꾸면 Target container is not a DOM element", RED)
nr = SC["noroot"]["files"]["index.html"]["text"]
enr = ed("index.html", nr, 96, 196, 900, fs=26)
o.append(enr.html())
ai2 = next(i for i, l in enumerate(flines(nr)) if 'id="app"' in l)
o.append(enr.ringw(1, ai2, '    <div id="', "app", RED, 4))
o.append(tag(enr.end(ai2) + 24, enr.cy(ai2), "root를 app으로 바꿨어요", RED, 1, 24))
msg = next(l for l in SC["noroot"]["logs"] if l["kind"] == "pageerror")
ch, chtml = console_box(1050, 196, 774, [("err", f"Uncaught {msg['name']}: {msg['text']}", "")], 22, rise(2))
o.append(chtml)
mfix = ed_lines("src/main.tsx", ["createRoot(document.getElementById('root')!).render("], 96, enr.top + enr.h + 80, 1300, fs=26, attrs=rise(3))
mfix.start = 6
o.append(sat_label(96, mfix.top - 36, "main.tsx 6줄은 여전히 'root'를 찾아요", MAINC, rise(3)))
o.append(mfix.html())
gi2 = "createRoot(document.getElementById('root')!).render("
o.append(mfix.ringw(3, 0, gi2[:gi2.index("'root'")], "'root'", MAINC, 4))
o.append(tag(1050, 196 + ch + 50, "두 파일의 이름을 같게 맞추면 돌아와요", GR, 4, 26, lead=False, w=774))
W("eroot", o, "index.html의 id를 root에서 app으로 바꿔 봐요. 화면이 비고 Console에 Uncaught Error: Target container is not a DOM element.가 나와요. 그림을 그려 넣을 그릇이 DOM 요소가 아니라는 뜻이에요. main.tsx 6줄은 여전히 getElementById('root')로 찾고 있어요. 그런 id가 없으니 null을 받았고, render할 자리가 없어서 멈췄어요. 자바스크립트 8강에서 querySelector가 못 찾으면 null이 오던 것과 같아요. 두 파일의 이름을 같게 맞추면 돌아와요. 이름을 바꿀 일은 없으니 둘 다 root로 두면 돼요." + SHOT + " Console 줄은 그때 Chromium이 알린 오류 문구를 그대로 옮긴 그림이에요.")

# file://
o = [sec("efile")] + head(P4, "index.html을 더블클릭해서 열면 빈 화면이에요", RED)
bf = Browser(96, 196, 860, SC["file"]["shot"], "file:///Users/haneul/my-cafe/index.html", h_css=230)
o.append(bf.html())
fl = next(l for l in SC["file"]["logs"] if l["kind"] == "error")
ch, chtml = console_box(96, bf.top + bf.h + 40, 860, [("err", fl["text"], "index.html")], 21, rise(1))
o.append(chtml)
cyl = bf.top + bf.h + 40 + DT_TAB + 6 + 9
o.append(tag(96, bf.top + bf.h + 40 + ch + 40, "파일로 연 페이지는 main.tsx를 받을 수 없어요", RED, 2, 24, lead=False, w=860))
db = Browser(1050, 196, 774, SC["base"]["shot"], "localhost:5173", h_css=420, y0=y0 + 40, attrs=rise(3))
o.append(sat_label(1050, 160, "고치기: npm run dev가 알려 준 주소로 열어요", GR, rise(3)))
o.append(db.html())
o.append(box(3, 1050 - 4, 196 + 8, 774 + 8, BAR - 16, GR, 4, 18))
W("efile", o, "HTML과 CSS 1강에서 HTML 파일을 더블클릭하면 브라우저에서 열렸어요. my-cafe의 index.html을 그렇게 열면 하얀 화면만 나와요. 주소가 file://로 시작하고, Console에는 main.tsx를 가져오다 막혔다는 CORS 오류가 찍혀요. 파일로 연 페이지는 type=\"module\" 스크립트를 받을 수 없어요. 게다가 main.tsx는 Vite가 JS로 바꿔 줘야 브라우저가 읽을 수 있어요. 그래서 이 프로젝트는 꼭 npm run dev를 켜고, 터미널이 알려 준 localhost:5173 주소로 열어요." + SHOT + " Console 줄은 그때 Chromium이 알린 오류 문구를 그대로 옮긴 그림이에요.")

# npm run dev in the wrong folder
o = [sec("ewrongdir")] + head(P4, "프로젝트 밖에서 npm run dev를 치면 package.json을 못 찾아요", RED)
wl = term_lines(R["term"]["wrongdir"])
th, thtml = term(96, 196, 1730, wl, 23, prompt="haneul %")
o.append(thtml)
ei_ = next(i for i, l in enumerate(wl) if "Could not read package.json" in l)
o.append(underline(1, 96 + 24 + tw("npm error enoent ", 23), 96 + 24 + tw("npm error enoent Could not read package.json", 23), 196 + 46 + 12 + (ei_ + 2) * 34.5 - 2, RED, 5))
pi_ = next(i for i, l in enumerate(wl) if "error path" in re.sub(r"\x1b\[[0-9;]*m", "", l))
o.append(ring(2, 96 + 24 + tw("npm error path ", 23) - 10, 196 + 46 + 12 + (pi_ + 1) * 34.5 - 4, tw("/Users/haneul/package.json", 23) + 20, 42, RED, 5))
fl2 = ["cd my-cafe", "npm run dev"]
o.append(p(f"position:absolute;left:96px;top:{196 + th + 70}px;font-size:28px;font-weight:700;color:{GR}", "고치기: 프로젝트 폴더로 들어가서 다시 쳐요", rise(3)))
o.append(p(f"position:absolute;left:96px;top:{196 + th + 124}px;padding:18px 28px;border-radius:12px;background:#181818;font-family:{MONO};font-size:28px;line-height:1.6;white-space:pre;color:#FFFFFF",
           "<br>".join(f'<span style="color:#CCCCCC">{pr}</span>&#160;{e(c)}' for pr, c in [("haneul %", fl2[0]), ("my-cafe %", fl2[1])]), rise(3)))
W("ewrongdir", o, "VS Code 터미널을 새로 열면 홈 폴더에서 시작할 때가 있어요. 거기서 npm run dev를 치면 npm error가 여러 줄 나와요. 먼저 읽을 줄은 Could not read package.json이에요. path 줄을 보면 /Users/haneul/package.json을 찾았어요. 홈 폴더에는 package.json이 없으니 실행할 dev 칸도 없어요. 터미널과 Git 1강에서 배운 cd로 my-cafe에 들어가서 다시 치면 돼요. 프롬프트에 my-cafe가 보이는지 먼저 확인하는 습관을 들여요. Windows나 다른 폴더에서는 path 줄의 경로가 달라요." + TERMN)

# =====================================================================================================================
# Part 5: real situations
# =====================================================================================================================
P5 = "5. 실제 상황"
cf = SC["cafe"]["files"]
o = [sec("xcafe")] + head(P5, "템플릿을 비우고 우리 카페 첫 화면을 만들어요", GR)
ec = ed("src/App.tsx", cf["App.tsx"]["text"], 96, 186, 860, fs=24)
o.append(ec.html())
cl = flines(cf["App.tsx"]["text"])
ri3 = next(i for i, l in enumerate(cl) if "<main" in l)
ri4 = next(i for i, l in enumerate(cl) if "</main>" in l)
o.append(ec.lsp(1, ri3, ri4 - ri3 + 1, APPC))
ecs = ed("src/App.css", cf["App.css"]["text"], 1010, 600, 814, fs=20, attrs=rise(2))
o.append(ecs.html())
cb = Browser(1010, 186, 814, SC["cafe"]["shot"], "localhost:5173", h_css=340)
o.append(f'<div{rise(3)}>' + cb.html() + '</div>')
o.append(tag(1010, cb.top + cb.h + 40, "그림, 버튼, 링크를 지우고 메뉴 세 줄만", GR, 3, 26, lead=False))
o.append(note(96, ec.top + ec.h + 32, 860, "className=\"cafe\"는 App.css의 <b>.cafe</b>와 짝이에요.", SUB, 26, rise(4)))
W("xcafe", o, "배운 것을 모아 템플릿을 우리 카페 첫 화면으로 바꿔요. App.tsx는 위의 import 네 줄과 useState를 지우고, App.css만 가져와요. return 안은 main 태그 하나로 감싸고, 제목, 오늘의 메뉴, 메뉴 세 줄을 적어요. class 대신 className으로 cafe라는 이름을 붙였어요. App.css는 템플릿 내용을 지우고 .cafe의 여백과 목록 모양만 남겼어요. 저장하면 새로고침 없이 바로 바뀌어요. 가운데 정렬과 글꼴은 그대로 둔 index.css에서 왔어요. 지운 그림 파일(src/assets)은 그대로 두어도 화면에 나오지 않아요. 메뉴를 배열로 돌려 그리는 방법은 컴포넌트를 배울 때 봐요." + SHOT + PRET)

# tab title
ct = cf["index.html"]["text"]
o = [sec("xtitle")] + head(P5, "탭 이름과 언어는 index.html에서 바꿔요", GR)
ex = ed("index.html", ct, 96, 196, 900, fs=27)
o.append(ex.html())
xl = flines(ct)
li1 = next(i for i, l in enumerate(xl) if 'lang="ko"' in l)
li2 = next(i for i, l in enumerate(xl) if "<title>" in l)
o.append(ex.ringw(1, li1, '<html lang="', "ko", GR, 4))
o.append(ex.ringw(2, li2, "    <title>", "우리 카페", GR, 4))
o.append(tag(ex.end(li1) + 24, ex.cy(li1), "en을 ko로", GR, 1, 24))
o.append(tag(ex.end(li2) + 24, ex.cy(li2), "my-cafe를 우리 카페로", GR, 2, 24))
tb = Browser(1050, 196, 774, SC["cafe"]["shot"], "localhost:5173", h_css=300, tab=SC["cafe"]["title"], tid="tabb", attrs=rise(2))
o.append(tb.html())
o.append(box(2, 1050 + 110 - 4, 196 + 4, 308, 40, GR, 4, 10))
o.append(note(96, ex.top + ex.h + 40, 900, "index.html에서 고치는 곳은 head 안의 이런 줄이에요. body의 #root는 그대로 둬요.", SUB, 26, rise(3)))
W("xtitle", o, "브라우저 탭에는 아직 my-cafe라고 나와요. 탭 이름은 App.tsx가 아니라 index.html의 title에 있어요. title을 우리 카페로 바꾸고, html의 lang도 en에서 ko로 바꿔요. HTML과 CSS 1강에서 본 것처럼 lang은 이 페이지가 한국어라고 알려 주는 속성이에요. 저장하면 탭 이름이 바로 바뀌어요. index.html에서 고치는 곳은 이렇게 head 안의 줄이에요. body의 #root와 script 줄은 그대로 둬요." + SHOT + " 탭 그림의 글자는 그때 Chromium이 알려 준 document.title 값으로 그렸어요.")

# which file
o = [sec("xwhich")] + head(P5, "무엇을 바꾸고 싶은지 보면 고칠 파일이 정해져요", GR)
WH = [("제목과 메뉴 글자", "src/App.tsx", APPC), ("탭 이름, 페이지 언어", "index.html", WEB), ("페이지 전체 글꼴과 배경", "src/index.css", CSSC),
      ("로고 그림 넣기", "src/assets에 두고 import", APPC), ("개발 서버 포트를 3000으로", "vite.config.ts", CFG)]
for k, (want, f, c) in enumerate(WH):
    y = 196 + k * 104
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:1000px;height:104px;border-top:2px solid {LINE};display:flex;align-items:center">'
             + p(f"width:470px;font-size:30px;color:{INK}", e(want)) + p(f"font-family:{MONO};font-size:29px;font-weight:700;color:{c};white-space:nowrap", e(f)) + '</div>')
pv = flines(R["port"]["vite.config.ts"]["text"])
epv = ed("vite.config.ts", R["port"]["vite.config.ts"]["text"], 1150, 196, 674, fs=22, attrs=rise(2))
o.append(epv.html())
pi2 = next(i for i, l in enumerate(pv) if "port:" in l)
o.append(epv.lsp(2, pi2, 1, CFG))
plines = [l for l in term_lines(R["term"]["port"]) if "Local" in l or "VITE" in l]
th, thtml = term(1150, epv.top + epv.h + 40, 674, plines, 21, attrs=rise(3))
o.append(thtml)
lp = next(i for i, l in enumerate(plines) if "Local" in l)
o.append(box(3, 1150 + 24 - 6, epv.top + epv.h + 40 + 46 + 12 + (lp + 1) * 31.5 - 2, 640 - 24, 36, GR, 4, 8))
o.append(caption("헷갈리면 화면의 글자로 VS Code 검색(Ctrl+Shift+F, Mac Cmd+Shift+F)을 해 봐요.", 960, 4))
W("xwhich", o, "마지막은 고칠 파일 고르기예요. 화면의 글자는 App.tsx, 탭 이름과 언어는 index.html, 페이지 전체의 글꼴과 배경은 index.css예요. 로고 그림은 src/assets에 넣고 App.tsx에서 import해요. 개발 서버 포트처럼 도구의 설정은 설정 파일이에요. 오른쪽은 vite.config.ts에 server의 port를 3000으로 적고 npm run dev를 다시 친 실제 결과예요. 주소가 localhost:3000으로 바뀌었어요. 설정 파일을 고치면 서버가 다시 켜져야 반영돼요. 어느 파일인지 모르겠으면 화면에 보이는 글자로 VS Code 전체 검색을 해 봐요. 처음 장면의 Get started도 이렇게 찾으면 App.tsx가 나와요." + TERMN + PRET)

# =====================================================================================================================
# recap and cheatsheet
# =====================================================================================================================
o = [sec("recap")] + head("정리", "화면이 나오는 길과 고칠 파일", GRAY)
steps = [("index.html", WEB, "빈 자리 #root, main.tsx 부르기"), ("main.tsx", MAINC, "#root를 찾아 App을 render"), ("App.tsx", APPC, "return 안의 JSX가 화면"), ("Vite", VITE, ".tsx를 JS로 바꿔 건네기")]
for k, (n_, c, t) in enumerate(steps):
    x = 96 + k * 440
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:{x}px;top:200px;width:400px;height:200px;box-sizing:border-box;border-top:6px solid {c};padding:22px 4px">'
             + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{c}", e(n_)) + p(f"margin-top:14px;font-size:27px;line-height:1.4;color:{INK};word-break:keep-all", e(t)) + '</div>')
nxt = [(NEXT_TS, "TypeScript 기초", "main.tsx의 !, 타입 표기, 빨간 줄 오류"), (NEXT_TW, "Tailwind CSS", "App.css 대신 className으로 꾸미기"), (NEXT_COMP, "컴포넌트 나누기", "App 안을 여러 파일로, import와 export")]
o.append(p(f"position:absolute;left:96px;top:480px;font-size:30px;font-weight:900;color:{SUB}", "다음 챕터에서 이어서", rise(2)))
for k, (n_, t, d) in enumerate(nxt):
    y = 540 + k * 120
    o.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:1730px;height:120px;border-top:2px solid {LINE};display:flex;align-items:center;gap:40px">'
             + p(f"width:90px;font-size:44px;font-weight:900;color:{JSC}", n_) + p(f"width:420px;font-size:32px;font-weight:700;color:{INK}", e(t)) + p(f"font-size:28px;color:{SUB}", e(d)) + '</div>')
W("recap", o, "오늘 따라간 길을 정리해요. index.html은 빈 자리 #root를 두고 main.tsx를 불러요. main.tsx는 #root를 찾아 App을 그려 넣어요. App.tsx의 return 안에 적은 JSX가 화면이에요. 그사이에서 Vite가 .tsx를 브라우저가 읽는 JS로 바꿔 줘요. 화면 글자는 App.tsx, 탭 이름은 index.html, 모양은 CSS 파일, 설정은 설정 파일에서 고쳐요. 다음 챕터는 " + NEXT_TS + " TypeScript 기초예요. 오늘 건너뛴 main.tsx의 느낌표와 타입을 배워요. 이어서 " + NEXT_TW + "에서 Tailwind로 꾸미고, " + NEXT_COMP + "에서 App 안을 여러 컴포넌트 파일로 나눠요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "my-cafe 폴더 지도와 명령", GRAY)
CA = [("index.html", "탭 이름, lang, 빈 #root", WEB), ("src/main.tsx", "#root에 App을 render, 거의 안 고침", MAINC), ("src/App.tsx", "화면 내용(JSX), 가장 자주 고침", APPC),
      ("src/index.css", "페이지 전체 모양", CSSC), ("src/App.css", "App에서 쓸 모양", CSSC), ("src/assets/", "import해서 쓰는 그림", APPC),
      ("public/", "이름 그대로 쓰는 파일", PUB), ("vite.config.ts", "Vite 설정(포트 등)", CFG), ("package.json", "scripts, 패키지 목록", CFG), ("node_modules/", "열지 않아요", GRAY)]
CB = [("npm run dev", "개발 서버 켜기 (localhost:5173)"), ("Ctrl+C", "개발 서버 끄기"), ("npm run build", "완성본을 dist에"), ("npm run preview", "dist 미리 보기"),
      ("npm run lint", "코드 검사 (oxlint)"), ("Ctrl+U", "소스 보기, Mac Cmd+Option+U"), ("F12", "Elements, Console")]
o.append(p(f"position:absolute;left:96px;top:190px;font-size:30px;font-weight:900;color:{APPC}", "파일"))
for k, (f, d, c) in enumerate(CA):
    y = 240 + k * 70
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:900px;height:70px;display:flex;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:330px;font-family:{MONO};font-size:25px;font-weight:700;color:{c}", e(f)) + p(f"font-size:25px;color:{INK}", e(d)) + '</div>')
o.append(p(f"position:absolute;left:1080px;top:190px;font-size:30px;font-weight:900;color:{VITE}", "명령과 키"))
for k, (c_, d) in enumerate(CB):
    y = 240 + k * 70
    o.append(f'<div style="position:absolute;left:1080px;top:{y}px;width:744px;height:70px;display:flex;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:300px;font-family:{MONO};font-size:25px;font-weight:700;color:{INK}", e(c_)) + p(f"font-size:25px;color:{SUB}", e(d)) + '</div>')
W("cheatsheet", o, "오늘 본 파일과 명령을 한 장에 모았어요. 왼쪽은 파일마다 하는 일, 오른쪽은 자주 치는 명령과 키예요. 무엇을 어디서 고쳐야 할지 헷갈리면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Globe", WEB, "화면은 어디서 오나요", "why", "smallest"), ("Code", MAINC, "index.html → main.tsx → App.tsx", "index", "css"),
         ("Settings", CFG, "나머지 폴더와 설정 파일", "assets", "build"), ("Warning", RED, "오류와 함정", "einroot", "ewrongdir"), ("Star", GR, "실제 상황", "xcafe", "xwhich")]
SECTIONS["p2"] = {"description": "index.html → main.tsx → App.tsx", "start": "index"}
SECTIONS["p3"] = {"description": "나머지 폴더와 설정 파일", "start": "assets"}
SECTIONS["p4"] = {"description": "오류와 함정", "start": "einroot"}
SECTIONS["p5"] = {"description": "실제 상황", "start": "xcafe"}
want = ["cover", "toc", "why", "source", "big", "map", "smallest", "index", "main", "render", "app", "jsx", "tsx", "css",
        "assets", "package", "config", "build", "vs", "einroot", "enoexport", "etwo", "eroot", "efile", "ewrongdir",
        "xcafe", "xtitle", "xwhich", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("vs", 0)}쪽은 자바스크립트 8강과 비교, {page.get("recap", 0)}–{page.get("cheatsheet", 0)}쪽은 정리와 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 index.html이 거의 비어 있는데 화면이 어디서 오는지부터 풀어요. 2파트는 화면이 만들어지는 길인 index.html, main.tsx, App.tsx를 차례로 읽어요. 3파트는 그림 폴더, package.json, 설정 파일, build로 나머지 폴더를 정리해요. 4파트는 자주 나는 오류와 오류 없이 화면만 이상한 함정, 5파트는 우리 카페 첫 화면 만들기, 탭 이름 바꾸기, 고칠 파일 고르기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-07T06:00:00Z"}, "lists": "react", "title": "프로젝트 구조 이해하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
