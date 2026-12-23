# ---------- part 5 (errors), part 6 (real situations), wrap-up, toc and deck.json ----------
PART5 = "5 · 오류와 함정"
PART6 = "6 · 실제 상황"

# ---- outside the project ----
o = [sec("e-home")] + head(PART5, "홈 폴더에서 npm run dev를 치면 package.json을 못 찾아요", RCT)
te = TT(96, 214, 1728, [cmd("~", "npm run dev")] + lines(LN("dev_home")), 24)
o.append(te.html())
o.append(te.boxw(1, te.find("Could not read package.json"), "Could not read package.json", RED))
o.append(te.boxw(2, te.find("npm error path"), "/Users/haneul/package.json", OR))
tf = TT(96, te.top + te.h + 40, 900, [cmd("~", "cd my-cafe"), cmd("my-cafe", "npm run dev")], 26, prompt=False, attrs=rise(3))
o.append(tf.html())
o.append(tag(tf.left + tf.w + 30, tf.top + tf.h / 2, "프로젝트 폴더로 들어가서 다시 쳐요", GR, 3, 28))
W("e-home", o, "가장 흔한 실수예요. 프로젝트를 만든 뒤 cd를 깜빡하고 홈 폴더에서 npm run dev를 쳤어요. npm은 지금 폴더의 package.json을 읽어서 dev가 무엇인지 찾는데, 홈 폴더에는 package.json이 없어요. 그래서 ENOENT, 파일이 없다는 오류가 나요. path 줄을 보면 /Users/haneul/package.json을 찾았다는 게 보여요. 프롬프트 앞 폴더 이름이 my-cafe인지 보고, 아니면 cd my-cafe로 들어가요. VS Code에서 my-cafe 폴더를 열고 터미널을 열면 처음부터 그 폴더에서 시작해요." + REAL + " 로그 파일 경로는 npm 기본 캐시 폴더(~/.npm) 기준으로 적었어요." + " 마지막 줄의 로그 파일 이름은 실행할 때마다 달라요.", ("p5", "오류와 함정"))

# ---- before npm install ----
o = [sec("e-noinstall")] + head(PART5, "npm install 전에 켜면 vite를 못 찾아요", RCT)
tn2 = TT(96, 214, 1100, [cmd("my-cafe", "npm run dev")] + lines(LN("dev_noinstall")), 32, folder="my-cafe")
o.append(tn2.html())
o.append(tn2.boxw(1, tn2.find("not found"), "vite: not found", RED))
o.append(tag(tn2.left + tn2.w + 30, tn2.cy(tn2.find("not found")), "vite가 없어요", RED, 1, 30))
o.append(note(96, tn2.top + tn2.h + 30, 1100, "Mac에서는 sh: vite: command not found, Windows에서는 'vite' is not recognized as an internal or external command로 나와요. 뜻은 같아요.", GRAY, 24, rise(2)))
tf2 = TT(96, 690, 1100, [cmd("my-cafe", "npm install")] + lines(LN("install")[:1]) + [cmd("my-cafe", "npm run dev")], 28, prompt=False, attrs=rise(3))
o.append(tf2.html())
o.append(tag(tf2.left + tf2.w + 30, tf2.top + tf2.h / 2, "부품을 받고 다시 켜요", GR, 3, 28))
W("e-noinstall", o, "질문에서 No를 고르고 npm install을 건너뛴 채 npm run dev를 쳤어요. package.json의 dev 줄은 vite를 실행하라는 뜻인데, vite는 node_modules 안에 있어요. 아직 받지 않았으니 못 찾아요. 리눅스에서는 sh: 1: vite: not found, Mac에서는 sh: vite: command not found, Windows에서는 'vite' is not recognized로 시작하는 줄이 나와요. npm install을 먼저 치고 다시 켜요. git clone으로 받은 프로젝트에서도 똑같이 나요. node_modules는 git에 안 올라가기 때문이에요." + REAL + " 덱의 출력은 리눅스에서 실행한 그대로예요.")

# ---- folder already there ----
o = [sec("e-notempty")] + head(PART5, "같은 이름으로 또 만들면 폴더를 어떻게 할지 물어요", RCT)
tt = TT(96, 214, 1300, [cmd("~", "npm create vite@latest my-cafe -- --template react-ts")] + lines(LN("notempty", after="│")), 28, prompt=False)
o.append(tt.html())
o.append(tt.boxw(1, tt.find("Cancel operation"), "● Cancel operation", GR, pad=4))
o.append(tag(tt.left + tt.w + 24, tt.cy(tt.find("Cancel operation")), "그만두기", GR, 1, 28))
o.append(tt.boxw(2, tt.find("Remove existing"), "Remove existing files and continue", RED, pad=4))
o.append(tag(tt.left + tt.w + 24, tt.cy(tt.find("Remove existing")), "지금 파일을 지워요", RED, 2, 28))
o.append(tag(tt.left + tt.w + 24, tt.cy(tt.find("Ignore files")), "섞여요", OR, 2, 28))
o.append(caption("Enter로 Cancel을 고르고, 새 프로젝트는 다른 이름으로 만들어요.", order=3))
W("e-notempty", o, "my-cafe를 이미 만든 홈 폴더에서 같은 명령을 한 번 더 쳤어요. 폴더가 비어 있지 않다면서 어떻게 할지 물어요. 첫 보기 Cancel operation은 그만두기예요. 기본으로 골라져 있으니 Enter를 누르면 Operation cancelled가 나오고 끝나요. 두 번째 Remove existing files는 지금 폴더의 파일을 지우고 새로 만들어요. 고친 코드가 사라지니 조심해요. 세 번째 Ignore files는 있던 파일 위에 새 파일을 섞어 넣어요. 새 프로젝트는 다른 이름으로 만들어요." + REAL)

# ---- port taken ----
o = [sec("e-port")] + head(PART5, "서버를 두 개 켜면 두 번째는 5174번이 돼요", RCT)
tp1 = TT(96, 250, 820, lines(LN("dev")), 26, prompt=False, h=300)
tp2 = TT(960, 250, 864, [cmd("friend-cafe", "npm run dev")] + lines(LN("dev_port")), 26, prompt=False)
o += [tp1.html(), tp2.html()]
o.append(p(f"position:absolute;left:96px;top:200px;font-size:26px;font-weight:700;color:{GRAY}", "터미널 1 · my-cafe 서버가 켜진 채로"))
o.append(p(f"position:absolute;left:960px;top:200px;font-size:26px;font-weight:700;color:{GRAY}", "터미널 2 · 다른 프로젝트에서"))
o.append(tp2.boxw(1, tp2.find("Port 5173 is in use"), "Port 5173 is in use, trying another one...", OR))
o.append(tp2.boxw(2, tp2.find("Local"), "http://localhost:5174/", OR))
o.append(note(96, 640, 820, "브라우저의 localhost:5173은 여전히 my-cafe예요. 고쳐도 안 바뀌면 주소의 번호부터 봐요.", RED, 28, rise(3)))
o.append(note(96, 820, 1728, "같은 프로젝트에서 두 번 켜면 Found another Vite dev process for this project 오류가 나요. 먼저 켠 터미널을 찾아 써요.", SUB, 24, rise(4)))
W("e-port", o, "my-cafe 서버를 켜 둔 채로 다른 프로젝트에서 npm run dev를 쳤어요. 5173번은 이미 쓰고 있어서 Vite가 다음 번호 5174번으로 켜요. 오류는 아니지만 함정이 있어요. 브라우저에 열어 둔 5173번 탭은 여전히 처음 프로젝트예요. 새 프로젝트를 고치는데 화면이 안 바뀌면 주소의 번호부터 확인해요. 안 쓰는 서버는 Ctrl+C로 꺼 두는 게 좋아요. 같은 프로젝트에서 터미널을 하나 더 열고 또 켜면 이번에는 Vite가 막아요. 이미 이 프로젝트의 서버가 있다는 오류가 나니, 먼저 켠 터미널을 찾아서 써요." + REAL + " 두 번째 프로젝트는 my-cafe를 git clone한 폴더라 package.json 이름이 my-cafe로 찍혀요.")

# =====================================================================================================================
# part 6: real situations
# =====================================================================================================================
o = [sec("x-friend")] + head(PART6, "친구 프로젝트를 받으면 npm install부터 쳐요", RCT)
tx = TT(96, 214, 1040, [cmd("~", "git clone /Users/haneul/my-cafe friend-cafe")] + lines(LN("clone")) + [cmd("~", "cd friend-cafe"), cmd("friend-cafe", "npm install")] + lines(LN("install_friend")) + [cmd("friend-cafe", "npm run dev")], 26, prompt=False)
o.append(tx.html())
o.append(tag(tx.left + 30, tx.top + tx.h + 36, "수업에서는 GitHub 주소로 받아요 (터미널과 Git 2강, 7강)", GRAY, 1, 24, lead=False))
o.append(tx.boxw(2, tx.find("added"), ltext(LN("install_friend")[0]).split(",")[0], NPMC))
TF = [n_ for n_ in R["tree_friend"] if n_ != ".git"]
for i, n_ in enumerate(TF):
    o.append(p(f"position:absolute;left:1200px;top:{214 + i * 52}px;font-family:{MONO};font-size:25px;line-height:48px;color:{NPMC if n_ == 'package-lock.json' else GRAY};white-space:nowrap", e(n_), rise(1) + DELAY(i * 40)))
o.append(p(f"position:absolute;left:1200px;top:{214 + len(TF) * 52 + 10}px;font-family:{MONO};font-size:25px;font-weight:700;line-height:48px;color:{RED};white-space:nowrap;text-decoration:line-through", "node_modules", rise(1)))
o.append(tag(1200 + tw("node_modules", 25) + 24, 214 + len(TF) * 52 + 34, "git에 없어요", RED, 1, 24))
o.append(caption("받은 폴더에는 node_modules만 없어요. 부품은 내 컴퓨터에서 받아요.", order=3))
W("x-friend", o, "친구가 GitHub에 올린 React 프로젝트를 받았다고 해 봐요. 여기서는 내 my-cafe를 git clone해서 같은 상황을 만들었어요. 받은 폴더에는 node_modules가 없어요. .gitignore에 들어 있어서 올라가지 않았어요. 그래서 cd로 들어가 npm install을 먼저 쳐요. package-lock.json에 적힌 판 번호 그대로 받아요. 다 받으면 npm run dev로 켜요."
  + REAL + " 오른쪽 목록은 받은 폴더의 실제 파일이고(.git 제외), node_modules는 없다는 표시로 그렸어요.", ("p6", "실제 상황"))

# ---- one go ----
o = [sec("x-oneshot")] + head(PART6, "두 번째 프로젝트부터는 질문 없이 한 번에 만들어요", RCT)
to_ = TT(96, 250, 1200, [cmd("~", "npm create vite@latest admin-page -- --template react-ts --no-interactive")] + lines(LN("oneshot", after="create-vite v")), 24, prompt=False)
o.append(to_.html())
o.append(to_.under(1, 0, "--no-interactive", OR))
for i, (q_, a_) in enumerate([("Which linter", "Oxlint"), ("DevTools", "No"), ("Install and start", "No")]):
    o.append(p(f"position:absolute;left:1360px;top:{300 + i * 120}px;width:464px;font-size:26px;line-height:1.5;color:{SUB}", f'{e(q_)}<br><b style="color:{GR};font-size:32px">{a_}</b>', rise(2) + DELAY(i * 90)))
o.append(caption("질문에 Oxlint, No, No로 답한 것과 같아요. .oxlintrc.json이 생긴 것으로 Oxlint가 골라진 걸 알 수 있어요.", order=3))
W("x-oneshot", o, "질문의 뜻을 다 알고 나면 질문을 건너뛰어도 돼요. create-vite의 --help 안내에도 To create in one go라는 줄로 --no-interactive가 적혀 있어요. 관리자 페이지를 하나 더 만든다고 해 봐요. 빼기 두 개 뒤에 --no-interactive를 붙이면 질문 없이 바로 만들고 Done이 나와요. 질문에 Oxlint, No, No로 답한 것과 같아서 DevTools도 넣지 않고 설치도 하지 않아요. 직접 질문을 받으면 마지막 질문은 Yes에 놓여 있었지만, 이 옵션을 붙이면 설치하지 않고 끝나요. 만들어진 폴더에 .oxlintrc.json이 있는 것으로 확인했어요." + REAL)

# ---- daily ----
o = [sec("x-daily")] + head(PART6, "다음 날에는 npm run dev만 다시 쳐요", RCT)
DAILY = [("VS Code로 my-cafe 폴더 열기", "File > Open Folder"), ("터미널 열기", "프롬프트가 my-cafe %인지 보기"), ("npm run dev", "npm install은 다시 안 해도 돼요"),
         ("App.tsx 고치고 저장", "브라우저가 바로 바뀌어요"), ("Ctrl+C로 끄기", "끝낼 때")]
for i, (t_, s_) in enumerate(DAILY):
    y = 226 + i * 140
    o.append(f'<div{rise(1 + i)}{DIM("daily")} style="position:absolute;left:96px;top:{y}px;width:900px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + num(i + 1, RCT, 40) + '<div style="display:flex;flex-direction:column;gap:4px">'
             + p(f"font-family:{MONO if i in (2,) else SANS};font-size:32px;font-weight:700;color:{INK}", e(t_)) + p(f"font-size:24px;color:{GRAY}", e(s_)) + '</div></div>')
o.append(p(f"position:absolute;left:1080px;top:226px;width:744px;font-size:32px;font-weight:900;color:{NPMC}", "npm install을 다시 칠 때", rise(6)))
for i, s_ in enumerate(["git clone으로 처음 받았을 때", "package.json의 부품이 바뀌었을 때", "node_modules를 지웠을 때"]):
    o.append(f'<div{rise(6)}{DELAY(i * 90)} style="position:absolute;left:1080px;top:{310 + i * 90}px;width:744px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + f'<div style="width:14px;height:14px;border-radius:50%;background:{NPMC};flex:none"></div>' + p(f"font-size:28px;color:{INK}", e(s_)) + '</div>')
o.append(note(1080, 620, 744, "그 밖에는 node_modules가 그대로 남아 있어서 npm run dev만 치면 돼요.", SUB, 26, rise(7)))
W("x-daily", o, "다음 날 다시 작업할 때 순서예요. VS Code로 my-cafe 폴더를 열고 터미널을 열어요. 프롬프트 앞 이름이 my-cafe인지 봐요. npm run dev로 서버를 켜고, App.tsx를 고치며 저장해요. 끝나면 Ctrl+C로 꺼요. npm install은 매번 칠 필요가 없어요. node_modules가 그대로 남아 있으니까요. 다시 쳐야 하는 때는 세 가지예요. git clone으로 처음 받았을 때, 누군가 package.json에 부품을 더했을 때, node_modules를 지웠을 때예요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("정리", "막혔을 때 보는 표", RCT)
CD = lambda t: f'<span style="font-family:{MONO}">{e(t)}</span>'
TR = [(CD("Select a framework") + " 질문이 나와요", "-- 를 뺐어요", "Ctrl+C 뒤 -- 를 넣어 다시"),
      (CD("Could not read package.json"), "프로젝트 폴더 밖이에요", "cd my-cafe"),
      (CD("vite: not found"), "npm install을 안 했어요", "npm install"),
      (CD("Target directory ... is not empty"), "같은 이름 폴더가 있어요", "Cancel, 다른 이름"),
      (CD("Port 5173 is in use"), "다른 서버가 켜져 있어요", "주소 번호 확인, 안 쓰는 서버 끄기"),
      ("브라우저에 사이트에 연결할 수 없음", "서버가 꺼졌어요", "npm run dev")]
o.append(table(96, 200, 1728, ["이런 글이 보이면", "까닭", "이렇게"], [(a if a.startswith("<") or "질문" in a else e(a), e(b), e(c)) for a, b, c in TR], [700, 480, 548], fs=26, rowh=104, attrs=STAGGER(1)))
W("trouble", o, "막혔을 때 보는 표예요. 왼쪽 글이 보이면 가운데 까닭을 의심하고 오른쪽처럼 해요. 대부분은 지금 어느 폴더에 있는지, npm install을 했는지, 서버가 켜져 있는지 세 가지로 풀려요.", ("end", "정리"))

o = [sec("recap")] + head("정리", "명령마다 언제 치는지 정리해요", RCT)
RC = [("npm create vite@latest 이름 -- --template react-ts", "새 프로젝트를 만들 때", "프로젝트마다 한 번"),
      ("npm install", "처음, 받았을 때, 부품이 바뀌었을 때", "가끔"),
      ("npm run dev", "작업을 시작할 때", "매일"),
      ("Ctrl+C", "서버를 끌 때", "매일"),
      ("npm run lint", "올리기 전에 실수를 찾을 때", "커밋 전에")]
o.append(table(96, 210, 1728, ["명령", "언제", "얼마나 자주"], [(e(a), e(b), e(c)) for a, b, c in RC], [880, 560, 288], fs=27, rowh=104, attrs=STAGGER(1), mono=[0], colors={0: RCT}))
o.append(caption("다음 3강에서는 index.html, main.tsx, App.tsx가 어떻게 이어져 화면이 뜨는지 읽어요.", order=2))
W("recap", o, "오늘 명령을 언제 치는지로 정리해요. 프로젝트를 만들 때 npm create vite를 한 번 쳐요. 질문 셋은 Oxlint, No, No예요. 부품은 npm install로 받는데, 처음과 받은 직후, 부품이 바뀌었을 때만 쳐요. 작업할 때마다 npm run dev로 켜고 Ctrl+C로 꺼요. 커밋하기 전에는 npm run lint로 실수를 찾아요. 다음 3강에서는 오늘 만든 폴더의 파일을 열어 index.html에서 App.tsx까지 어떻게 이어지는지 읽어요.")

o = [sec("cheatsheet")] + head("한 장 요약", "Vite로 프로젝트 만들기", RCT)
o.append(p(f"position:absolute;left:96px;top:220px;font-family:{MONO};font-size:34px;font-weight:700;line-height:60px;white-space:nowrap",
           f'<span style="color:{NPMC}">npm create</span> <span style="color:{PKG}">vite@latest</span> <span style="color:{DIRC}">my-cafe</span> <span style="color:{DD}">--</span> <span style="color:{TPL}">--template react-ts</span>'))
for col, (t_, c_) in zip([0, 11, 23, 31, 34], [("만드는 도구 실행", NPMC), ("create-vite 새 판", PKG), ("폴더 이름", DIRC), ("도구에게 넘기기", DD), ("React + TS", TPL)]):
    o.append(p(f"position:absolute;left:{96 + col * 0.6 * 34:.0f}px;top:{334 if col == 31 else 290}px;font-size:24px;font-weight:700;color:{c_};white-space:nowrap", e(t_)))
for k, (q_, a_) in enumerate([("Which linter to use?", "Oxlint"), ("Add Vite DevTools?", "No"), ("Install with npm and start now?", "No")]):
    o.append(p(f"position:absolute;left:96px;top:{400 + k * 70}px;font-family:{MONO};font-size:28px;line-height:56px;color:{INK};white-space:nowrap", f'<span style="color:{GR}">◇</span>  {e(q_)}  <b style="color:{GR}">{a_}</b>'))
SEQ = [("cd my-cafe", "폴더로"), ("npm install", "부품 받기"), ("npm run dev", "켜기, localhost:5173"), ("Ctrl+C", "끄기"), ("npm run lint", "검사")]
for k, (c_, d_) in enumerate(SEQ):
    o.append(p(f"position:absolute;left:1120px;top:{400 + k * 70}px;font-family:{MONO};font-size:30px;font-weight:700;line-height:56px;color:{RCT};white-space:nowrap", e(c_)))
    o.append(p(f"position:absolute;left:1440px;top:{400 + k * 70}px;font-size:26px;line-height:56px;color:{SUB};white-space:nowrap", e(d_)))
o.append(p(f"position:absolute;left:96px;top:{400 + 3 * 70 + 40}px;width:900px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "package.json · 부품 목록과 명령<br>node_modules · 받은 부품, git에 안 올려요<br>Oxlint · 빠른 검사기, ESLint · 오래 써 온 표준"))
W("cheatsheet", o, "오늘 내용을 한 장에 모았어요. 위는 명령 한 줄의 다섯 조각, 왼쪽 아래는 질문 셋과 수업에서 고른 답, 오른쪽은 만든 뒤에 치는 명령 순서예요. 실습하다 순서가 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "왜 필요한가", "why-hand", "big"), ("Terminal", PKG, "만들기 명령과 선택 화면", "minimal", "done"),
         ("Play", NPMC, "설치하고 켜기", "pkg", "compare-uv"), ("CheckCircle", OXC, "Oxlint와 ESLint", "lint-why", "lint-config"),
         ("Bug", RED, "오류와 함정", "e-home", "e-port"), ("Star", GR, "실제 상황", "x-friend", "x-daily")]
want = ["cover", "toc", "setup", "why-hand", "big",
        "minimal", "anatomy", "dashdash", "variant", "proceed", "prompt-ui", "q-linter", "q-devtools", "q-start", "done",
        "pkg", "install", "dev", "hmr", "stop", "compare-uv",
        "lint-why", "lint-compare", "lint-table", "lint-config",
        "e-home", "e-noinstall", "e-notempty", "e-port",
        "x-friend", "x-oneshot", "x-daily",
        "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p2"] = {"description": "만들기 명령과 선택 화면", "start": "minimal"}
SECTIONS["p3"] = {"description": "설치하고 켜기", "start": "pkg"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("setup", 0)}쪽은 준비, {page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때와 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 React 코드를 브라우저에 그냥 넣으면 왜 안 되는지 보고, Vite가 맡는 자리를 그림으로 봐요. 2파트는 만들기 명령 한 줄과 질문 세 개예요. 3파트는 npm install과 npm run dev로 부품을 받고 서버를 켜요. 4파트는 린터 Oxlint와 ESLint를 같은 실수로 비교해요. 5파트는 자주 나는 오류 네 가지, 6파트는 친구 프로젝트 받기, 한 번에 만들기, 다음 날 다시 켜기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-07T15:00:00Z"}, "lists": "js", "title": "Vite로 프로젝트 만들기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
