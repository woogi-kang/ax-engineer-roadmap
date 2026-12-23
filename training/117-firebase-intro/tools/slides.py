# Slides of deck 117. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
F17 = RES["files"]["f117"]


def termw(x, y, w, rows_, fs=20, title="터미널", attrs="", n=0):
    """term() whose long lines wrap at the window's width, like a real terminal."""
    n = n or int((w - 48 - mw("$ ", fs)) / round(fs * 0.6))
    out = []
    for kind, l in rows_:
        if mw(l, fs) <= n * round(fs * 0.6):
            out.append((kind, l)); continue
        cur, first = "", True
        for ch in l:
            if mw(cur + ch, fs) > n * round(fs * 0.6):
                out.append((kind if first else (kind if kind != "cmd" else "cont"), cur)); cur, first = "", False
            cur += ch
        out.append((kind if first else (kind if kind != "cmd" else "cont"), cur))
    return term(x, y, w, out, fs, title, attrs) + (out,)


def err_rows(key, n=None):
    """The SDK's error print without the node stack lines: the log line (no time stamp) and the FirebaseError lines."""
    out = []
    for l in RES["t"][key].rstrip("\n").split("\n"):
        if l.startswith(("node:internal", "    triggerUncaught", "    ^", "Node.js", "[exit", "  customData", "  toString", "}")) or not l.strip():
            continue
        out.append((kind_of(l), stamp(l)))
    return out[:n] if n else out


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F5A25D;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Firebase 1강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.3;color:#F6F5F1">Firebase<br>소개와 요금제</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">카드 등록 없이 에뮬레이터로<br>Firestore에 첫 문서를 써요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "next-cafe 화면 · 웹 SDK"), ("Firebase 프로젝트", "#F5A25D", "Firestore · Authentication"), ("에뮬레이터", "#BFC6D4", "연습은 내 컴퓨터에서")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3", dash=(k == 2)))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20, dash=(k == 1)))
W("cover", cov, "오늘은 Firebase가 무엇이고 무료 플랜으로 어디까지 쓰는지 보고, 에뮬레이터로 첫 문서를 써 봐요. Supabase 1강부터 4강까지는 같은 카페 앱에 Supabase를 붙였어요. Firebase 1강부터 4강까지는 Next.js 19강 끝 모양에서 다시 출발해 같은 일을 Firebase로 해요. Firebase는 Google이 만든 서비스라 Google 계정으로 콘솔에 들어가요. 이 과정은 카드를 등록하지 않고 무료 Spark 요금제와 내 컴퓨터의 에뮬레이터로 연습해요. 오늘 next-cafe에는 가게 소개 화면의 손님 한마디가 생겨요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "주문이 내 노트북의 파일 하나에 쌓여요")
wv = Win(96, 196, 1100, "why-orders", "localhost:3000/orders", 0, 300)
o.append(wv.html())
o.append(box(1, *wv.rect(44, 197, 872, 70), DOC, 5))
R = [("cmd", "git status --short")] + rows("why-status")
t1, h1, c1 = term(96, 196 + wv.h + 40, 1100, R, 26)
o.append(f'<div{rise(2)}>' + t1 + '</div>')
o.append(box(2, tx(96, R[1][1], "M", 26, False) - 6, c1(1) - 22, mw("M data/orders.json", 26) + 14, 44, ERRC, 4))
o.append(say(1260, 300, 564, "주문 하나가 data/orders.json을 바꿨어요", ERRC, 34, 2, 900))
o.append(say(1260, 460, 564, "손님 휴대폰, 주방 태블릿, 사장님 노트북은 각자 다른 컴퓨터예요. 이 파일은 내 노트북 안에만 있어요.", INK, 28, 3, 400))
W("why", o, "Next.js 19강 끝 모양의 카페 앱은 주문을 내 노트북의 파일에 적어요. 메뉴에서 아메리카노 두 잔을 담고 민수라는 이름으로 주문하면 주문 현황에 1번 주문이 떠요. 터미널에서 git status --short를 치면 data/orders.json 앞에 M이 붙어요. 이 파일이 바뀌었다는 표시예요. 혼자 연습할 때는 괜찮지만 손님 휴대폰과 주방 태블릿은 이 파일을 볼 수 없어요. Supabase 1강에서 같은 장면으로 Supabase를 시작했어요. 이번에는 같은 문제를 Firebase로 풀어 봐요." + TERM + " 이 장의 화면과 git 출력은 태그 f112(Next.js 19강 끝 모양)에서 받았어요. 강의 출력은 3117번 포트에서 받았고, 수업 화면은 3000번 포트예요.")

o = [sec("why2")] + head(P1, "가게 소개에 손님 한마디를 남길 곳이 없어요")
wa = Win(96, 196, 820, "why-about", "localhost:3000/about", 0, 600)
o.append(wa.html())
o.append(tag(96, 196 + wa.h + 46, "사진 아래가 끝이에요. 손님이 글을 남길 칸이 없어요", ERRC, 1, 28, lead=False))
NEED = [("모두가 같이 보는 저장소", DOC, "Firestore", "1강 · 2강 · 4강"),
        ("손님과 사장님 구분", AUTHC, "Authentication", "3강 · 4강"),
        ("메뉴 사진 올리기", GRAY, "Storage", "Blaze 요금제라 안 써요")]
for k, (need, c, prod, when) in enumerate(NEED):
    y0 = 230 + k * 230
    o.append(say(980, y0 + 42, 340, need, INK, 30, 2 + k, 900))
    o.append(arrow(1330, y0 + 64, 1400, y0 + 64, c, 2 + k, 5, 16))
    o.append(nbox(1410, y0 + 4, 414, 120, prod, c, when, 2 + k, fs=32, subfs=22, dash=(k == 2)))
W("why2", o, "같은 앱의 가게 소개 화면이에요. 가게 설명과 라떼 사진이 있지만 손님이 한마디를 남길 칸은 없어요. 남기게 하려면 모든 손님이 같이 읽고 쓰는 저장소가 있어야 해요. Next.js 19강 앱에 더 필요한 것을 Firebase 제품으로 짝지으면 이래요. 같이 보는 저장소는 Firestore예요. 오늘 손님 한마디를, 2강에서 메뉴를, 3강에서 주문을 옮겨요. 손님과 사장님을 구분하는 로그인은 Authentication이고 3강에서 붙여요. 메뉴 사진을 올리는 Storage는 2024년 9월에 발표된 변경으로 이제 유료 Blaze 요금제에서만 쓸 수 있어서 이 과정에서는 쓰지 않아요. 사진은 public/images 폴더에 둬요." + APP + " 이 화면은 태그 f112예요.")

o = [sec("big")] + head(P1, "브라우저가 웹 SDK로 Firebase 프로젝트에 바로 물어요")
o.append(nbox(96, 300, 420, 200, "브라우저", BRW, "next-cafe 화면 · 웹 SDK", fs=36))
o.append(nbox(96, 640, 420, 170, "Next 서버", NXS, "Admin SDK · 2강", 3, fs=34))
FX, FY = 960, 196
o.append(f'<div id="fbbox"{rise(1)} style="position:absolute;left:{FX}px;top:{FY}px;width:864px;height:760px;box-sizing:border-box;border-radius:20px;border:5px solid {FB};background:#FBF3EC">'
         + p(f"position:absolute;left:30px;top:22px;font-size:34px;font-weight:900;color:{FB}", "Firebase 프로젝트 (demo-next-cafe)") + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:{FX + 40}px;top:{FY + 100}px;width:250px;height:350px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {ERRC};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:12px">'
         + p(f"font-size:30px;font-weight:900;color:{ERRC}", "보안 규칙")
         + p(f"font-family:{MONO};font-size:20px;color:{INK}", "firestore.rules")
         + p(f"width:200px;font-size:22px;line-height:1.5;color:{SUB};text-align:center;word-break:keep-all", "브라우저가 보낸 읽기와 쓰기를 하나씩 검사해요") + '</div>')
o.append(nbox(FX + 330, FY + 100, 494, 170, "Firestore", DOC, "컬렉션과 문서 · 117~120", 1, fs=34, attrs=DELAY(100)))
o.append(nbox(FX + 330, FY + 300, 494, 150, "Authentication", AUTHC, "가입과 로그인 · 119", 1, fs=32, attrs=DELAY(200)))
o.append(arrow(FX + 294, FY + 185, FX + 326, FY + 185, ERRC, 2, 4, 12))
o.append(f'<div{rise(4)} style="position:absolute;left:{FX + 40}px;top:{FY + 490}px;width:784px;height:230px;box-sizing:border-box;border-radius:16px;border:4px dashed {GRAY};background:#FFFFFF;padding:22px 30px">'
         + p(f"font-size:28px;font-weight:900;color:{GRAY}", "이름만 알아 둬요")
         + p(f"margin-top:14px;font-size:24px;line-height:1.6;color:{SUB};word-break:keep-all", "Storage (파일), Hosting과 App Hosting (배포), Functions (서버 코드). Storage, App Hosting, Functions는 Blaze 요금제가 있어야 해요") + '</div>')
o.append(arrow(520, 400, FX + 34, FY + 260, BRW, 2, 5, 18))
o.append(svgpath("p-big", f"M520,400 L{FX - 60},{FY + 248}"))
o.append(dot(FX - 60, FY + 248, "addDoc", BRW, PATH(2, "p-big", 1200), 20))
o.append(arrow(520, 725, FX - 8, 725, NXS, 3, 4, 16, dash=True))
o.append(say(548, 670, 400, "2강: 규칙을 건너뛰는 서버 열쇠", NXS, 22, 3, 700))
o.append(say(96, 860, 820, "Supabase 때는 Next 서버가 pg로 표를 읽었어요(Supabase 2강). Firestore는 브라우저가 바로 읽고, 규칙이 막아요.", INK, 26, 3, 400))
W("big", o, "Firebase 콘솔에서 프로젝트를 하나 만들면 그 안에 여러 제품이 같이 있어요. 이 과정은 둘을 써요. 문서를 저장하는 Firestore와 가입과 로그인을 맡는 Authentication이에요. Storage, Hosting과 App Hosting, Functions는 이름만 알아 둬요. 그중 Storage, App Hosting, Functions는 Blaze 요금제가 있어야 해요. Supabase와 가장 다른 점은 화살표의 방향이에요. Supabase 2강에서는 Next 서버가 pg로 표를 읽고, 브라우저는 표에 닿지 못하게 막았어요. Firestore는 브라우저의 웹 SDK가 바로 문서를 읽고 써요. 그 대신 보안 규칙 파일이 요청을 하나씩 검사해서, 허락한 것만 통과시켜요. 2강에서는 Next 서버도 Admin SDK로 Firestore를 다뤄요. 프로젝트 이름의 demo-next-cafe는 오늘 에뮬레이터에서 쓰는 연습용 이름이에요." + PRICE)

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "firebase는 앱에, firebase-tools는 개발용으로 설치해요")
CMDS = [("npm install firebase", "웹 SDK. 브라우저 코드가 Firestore에 물을 때 써요", DOC), ("npm install -D firebase-tools", "firebase 명령. 에뮬레이터를 켤 때 써요", FB)]
for k, (c_, d_, col) in enumerate(CMDS):
    y0 = 210 + k * 150
    o.append(p(f"position:absolute;left:96px;top:{y0}px;padding:10px 22px;border-radius:12px;background:{TERM_BG};font-family:{MONO};font-size:28px;color:#FFFFFF;white-space:pre", "$ " + e(c_), fade(k + 1) if k else ""))
    o.append(say(96, y0 + 72, 820, d_, col, 26, k + 1 if k else None))
pk = ed("f117", "package.json", 1000, 196, 824, 20, 10, 31)
o.append(pk.html())
o.append(pk.tint(1, pk.find('"firebase"'), 1, DOC, 0.30))
o.append(pk.tint(2, pk.find('"firebase-tools"'), 1, FB, 0.30))
R = [("cmd", "npm ls firebase firebase-tools")] + rows("npm-ls") + [("cmd", "npx firebase --version")] + rows("fb-version")
R = [(k_, l.replace("/home/claude/w/r117", "~/next-cafe")) for k_, l in R if l.strip()]
t1, h1, c1 = term(96, 540, 860, R, 22)
o.append(f'<div{rise(3)}>' + t1 + '</div>')
o.append(why("-D: firebase-tools는 내 컴퓨터에서 쓰는 도구라 배포할 앱에는 들어가지 않아요"))
W("min1", o, "next-cafe 폴더에서 패키지 두 개를 설치해요. firebase는 웹 SDK예요. 브라우저 코드가 Firestore에 문서를 쓰고 읽을 때 불러요. firebase-tools는 firebase라는 명령을 주는 도구예요. 에뮬레이터를 켜고, 나중에 콘솔 프로젝트에 규칙을 올릴 때 써요. 앱이 돌아갈 때는 필요 없어서 -D를 붙여 devDependencies에 넣어요. 오른쪽 package.json에서 두 줄이 각각 다른 칸에 들어간 것을 볼 수 있어요. 설치가 끝나면 npm ls로 버전을 확인해요. firebase 13.5.1, firebase-tools 16.0.0이에요. npx firebase --version도 16.0.0을 찍어요. firebase-tools를 전역으로 설치하는 방법도 있지만, 이 과정은 프로젝트마다 같은 버전을 쓰려고 npx로 불러요." + TERM + " 설치 명령의 출력은 옮기지 않았어요. 설치를 마친 프로젝트에서 npm ls와 --version을 실행한 결과예요.")

o = [sec("min2")] + head(P2, "에뮬레이터를 켜면 Firestore와 Auth가 내 컴퓨터에서 떠요")
fj = ed("f117", "firebase.json", 96, 196, 640, 22)
o.append(fj.html())
o.append(fj.tint(1, 5, 4, FB, 0.26))
o.append(tag(96, 196 + fj.h + 44, "포트와 켤 에뮬레이터를 적어 둔 파일이에요", FB, 1, 26, lead=False))
start = RES["emu"]["start"]
cut = next(i for i, l in enumerate(start) if l.startswith("  Other reserved"))
ER = [("cmd", "npx firebase emulators:start --project demo-next-cafe")] + debox([(kind_of(l), l) for l in start[:cut]])
t2, h2, c2, rows2 = termw(780, 196, 1044, ER, 16)
o.append(f'<div{rise(2)}>' + t2 + '</div>')
i_demo = next(i for i, (k_, l) in enumerate(rows2) if "Detected demo" in l)
o.append(tint(2, 800, c2(i_demo) - 12, 1004, 48, FB, 0.28, 4))
i_ui = next(i for i, (k_, l) in enumerate(rows2) if "View Emulator UI" in l)
o.append(box(3, 804, c2(i_ui) - 14, 560, 28, BRW, 3))
i_tab = next(i for i, (k_, l) in enumerate(rows2) if "Authentication" in l and "9099" in l)
o.append(box(4, 804, c2(i_tab) - 14, 1000, 24 * 2 + 4, BRW, 3))
o.append(say(96, 196 + fj.h + 110, 640, "demo-로 시작하는 프로젝트 ID는 콘솔에 만들지 않아도 돼요. 에뮬레이터 밖의 진짜 서비스에는 닿지 않아요.", INK, 26, 2, 400))
o.append(say(96, 196 + fj.h + 240, 1400, "firestore.rules(18쪽)를 먼저 만들고 켜요. 없으면 모든 읽기와 쓰기를 허락해요", FB, 26, 1))
o.append(why("--project demo-next-cafe: 진짜 프로젝트 없이 연습용 이름으로 켜요"))
W("min2", o, "에뮬레이터는 Firestore와 Authentication을 내 컴퓨터에서 흉내 내는 프로그램이에요. 켜는 명령은 npx firebase emulators:start --project demo-next-cafe예요. 켤 에뮬레이터와 포트는 firebase.json에 적어 두었어요. 맨 위 rules에는 보안 규칙 파일 이름을 적어요. 켜기 전에 18쪽의 firestore.rules를 먼저 만들어요. 그 파일이 없으면 에뮬레이터는 모든 읽기와 쓰기를 허락하고, 나중에 만들어도 다시 읽지 않아요. Authentication은 9099, Firestore는 8080, 화면으로 보는 Emulator UI는 4000번이에요. 프로젝트 ID를 demo-로 시작하게 주면 CLI가 데모 프로젝트로 알아봐요. 주황 줄에 적힌 대로 에뮬레이터는 데모 설정으로 돌고, 에뮬레이터가 없는 다른 서비스에 가려 하면 실패해요. 그래서 콘솔에 프로젝트를 만들지 않고, 로그인도 하지 않고 연습할 수 있어요. All emulators ready가 보이면 다 켜진 거예요. 이 터미널은 켜 둔 채로 두고, 다른 명령은 새 터미널에서 쳐요. 에뮬레이터는 Java로 돌아서 JDK가 있어야 해요. 버전 문제는 5파트에서 봐요." + TERM + " 강의 준비 컴퓨터에서만 나온 줄 세 종류는 뺐어요. 공지 문구를 받아 오지 못했다는 줄, IPv6(::1) 포트 경고, 같은 데모 ID로 다른 에뮬레이터가 떠 있다는 경고예요. 에뮬레이터 표의 테두리 선은 슬라이드 글꼴에서 폭이 달라 창 밖으로 넘쳐서 뺐어요.")

o = [sec("min3")] + head(P2, "스크립트 하나로 첫 문서를 써요")
hs = ed("f117", "scripts/hello-firestore.mjs", 96, 196, 1010, 20, 7, 20)
o.append(hs.html())
o.append(hs.lsp(1, 0, 1))
o.append(hs.lsp(2, 2, 1))
o.append(hs.lsp(3, 4, 5))
o.append(hs.lsp(4, 10, 2))
o.append(lspot_off(5))
LB = [("데모 프로젝트로 앱을 만들어요", 1), ("에뮬레이터(8080)로 보내요", 2), ("reviews 컬렉션에 문서 하나를 더해요", 3), ("컬렉션의 문서를 모두 읽어요", 4)]
R = [("cmd", "node scripts/hello-firestore.mjs")] + rows("hello-1") + [("out", "")] + [("cmd", 'node scripts/hello-firestore.mjs "아메리카노가 진해요"')] + rows("hello-2")
t3, h3, c3, rows3 = termw(1140, 196, 684, R, 18)
o.append(f'<div{rise(5)}>' + t3 + '</div>')
for k, (t_, od) in enumerate(LB):
    o.append(badge(96, 196 + hs.h + 30 + k * 62, k + 1, FB, od, 44))
    o.append(say(156, 196 + hs.h + 34 + k * 62, 940, t_, INK, 26, od, 700))
i_id = next(i for i, (k_, l) in enumerate(rows3) if l.startswith("새 문서 ID"))
sid_ = rows3[i_id][1].split(": ")[1]
xid = tx(1140, rows3[i_id][1], sid_, 18, False)
o.append(underline(5, xid, xid + mw(sid_, 18), c3(i_id) + 13, DOC, 4))
o.append(say(1140, 196 + h3 + 30, 684, "ID는 20글자이고 실행할 때마다 달라요. 같은 문서가 아래 목록에도 보여요.", INK, 26, 5, 400))
o.append(why("addDoc: 문서 ID를 정하지 않으면 Firestore가 겹치지 않는 ID를 만들어 줘요"))
W("min3", o, "Next에 넣기 전에 node 스크립트 하나로 에뮬레이터에 문서를 써 봐요. scripts/hello-firestore.mjs예요. 8번째 줄에서 projectId를 demo-next-cafe로 주고 앱을 만들어요. 데모 프로젝트라 apiKey는 아무 글자나 넣어도 돼요. 10번째 줄의 connectFirestoreEmulator가 요청을 내 컴퓨터의 8080번 포트로 보내요. 12번째 줄부터 addDoc이 reviews 컬렉션에 문서 하나를 더해요. 컬렉션을 미리 만들지 않아도 첫 문서를 쓸 때 저절로 생겨요. createdAt에는 serverTimestamp를 넣어서 시각을 Firestore가 적게 해요. 18번째 줄의 getDocs는 컬렉션의 문서를 모두 읽어 와요. 실행하면 새 문서 ID가 찍혀요. ID는 20글자이고 실행할 때마다 달라서 여러분 화면의 ID는 슬라이드와 달라요. 따옴표 안에 글을 주면 그 글로 써요. 두 번째 실행에서는 문서가 둘이 됐어요. 목록은 ID 순서라서 먼저 쓴 문서가 위에 오지 않을 수 있어요." + TERM)

o = [sec("min4")] + head(P2, "Emulator UI에서 방금 쓴 문서를 열어 봐요")
wu = Win(96, 196, 1300, "ui-reviews", "127.0.0.1:4000/firestore/default/data/reviews", 0, 560, cssw=1280)
o.append(wu.html())
o.append(box(1, *wu.rect(52, 410, 288, 50, 2), DOC, 5))
o.append(box(2, *wu.rect(654, 465, 560, 75, 2), FB, 5))
o.append(box(3, *wu.rect(1080, 236, 150, 44, 2), ERRC, 4))
RL = [("컬렉션 reviews", "문서들이 담긴 폴더 같은 칸이에요. 오늘 손님 한마디가 들어가요", DOC, 1),
      ("문서 하나의 필드", "text는 글, createdAt은 serverTimestamp가 적은 시각이에요", FB, 2),
      ("Clear all data", "연습 데이터를 한 번에 지워요. 진짜 프로젝트에는 없는 단추예요", ERRC, 3)]
for k, (a_, b_, c, od) in enumerate(RL):
    o.append(say(1440, 230 + k * 230, 384, a_, c, 28, od, 900))
    o.append(say(1440, 280 + k * 230, 384, b_, SUB, 23, od, 400))
W("min4", o, "브라우저에서 127.0.0.1:4000을 열면 Emulator UI가 나와요. 위쪽 Firestore 탭에서 방금 스크립트로 쓴 문서를 볼 수 있어요. 왼쪽부터 컬렉션 목록, reviews 컬렉션의 문서 ID 목록, 고른 문서의 필드예요. 문서 하나에 text와 createdAt 필드가 있어요. createdAt은 스크립트가 시각을 보내지 않고 serverTimestamp로 비워 두었던 자리를 Firestore가 채운 거예요. 이 화면에서 문서를 고치거나 새로 더할 수도 있어요. 오른쪽 위 Clear all data는 연습 데이터를 한 번에 지워요. 실습하다 데이터가 엉키면 눌러요. 진짜 프로젝트의 콘솔에도 비슷한 Firestore 화면이 있어요." + " Emulator UI 화면은 에뮬레이터를 켜고 Chromium으로 찍었어요. 날짜 표시는 한국 시각이에요.")

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3prod")] + head(P3, "이 과정에서 쓰는 것은 Firestore와 Authentication이에요")
PR = [("Firestore", "문서 저장", "돼요 · 하루 쓰기 2만, 읽기 5만", "1강~4강", DOC),
      ("Authentication", "가입과 로그인", "돼요 · 월 사용자 5만 명", "3강, 4강", AUTHC),
      ("Hosting", "정적 사이트 배포", "돼요 · 저장 10GB", "이름만", GRAY),
      ("App Hosting", "Next.js 같은 서버 앱 배포", "안 돼요 (Blaze)", "이름만", GRAY),
      ("Functions", "서버 코드 실행", "안 돼요 (Blaze)", "이름만", GRAY),
      ("Storage", "사진 같은 파일", "안 돼요 (Blaze)", "이름만, 사진은 public/images", GRAY)]
cols = (("제품", 360), ("하는 일", 460), ("Spark (무료)", 520), ("이 과정", 388))
rr = [(f'<b style="color:{c}">{e(a)}</b>', e(b), e(c_), e(d)) for a, b, c_, d, c in PR]
colors = {(k, 2): (ERRC if "안 돼요" in r[2] else INK) for k, r in enumerate(PR)}
o.append(table(96, 196, 1728, cols, rr, 27, 98, colors=colors, attrs=STAGGER(1, 90)))
o.append(tint(2, 96, 248, 1728, 196, DOC, 0.08, 6))
o.append(caption(890, "넷은 이름만 알아 둬요. 그중 셋은 무료 Spark 요금제에서 쓸 수 없어요", 2, size=28, color=SUB))
W("p3prod", o, "Firebase에는 제품이 많아요. 이 과정은 Firestore와 Authentication 둘만 써요. Firestore는 문서를 저장하는 데이터베이스이고, 무료 Spark 요금제에서 하루 쓰기 2만 번, 읽기 5만 번까지 써요. Authentication은 가입과 로그인이고 한 달 사용자 5만 명까지 무료예요. 나머지는 이름만 알아 둬요. Hosting은 HTML 같은 정적 사이트를 올리는 곳이고, App Hosting은 Next.js처럼 서버가 도는 앱을 올리는 곳이에요. Functions는 서버 코드를 Firebase에서 실행해요. Storage는 사진 같은 파일을 두는 곳이에요. App Hosting, Functions, Storage는 Spark에서 쓸 수 없고 Blaze 요금제가 있어야 해요. 그래서 메뉴 사진은 next-cafe의 public/images 폴더에 그대로 둬요." + PRICE)

o = [sec("p3con1")] + head(P3, "진짜 프로젝트는 Firebase 콘솔에서 만들어요")
o.append(steps_card(96, 200, 1084, 690, "콘솔에서 누르는 순서", [
    (f"{ui('console.firebase.google.com')}에 Google 계정으로 로그인해요", None),
    ("새 Firebase 프로젝트를 만드는 단추를 눌러요", None),
    (f"프로젝트 이름에 {ui('next-cafe')}를 적어요", f"프로젝트 ID는 이때만 {ui('Edit')}(수정)로 바꿔요. 만든 뒤에는 바꿀 수 없어요"),
    (f"약관이 나오면 읽고 동의한 뒤 {ui('Continue')}(계속)를 눌러요", None),
    ("Gemini in Firebase와 Google Analytics는 켜지 않아도 돼요", "둘 다 선택 사항이고, 이 과정에서는 쓰지 않아요"),
    (f"{ui('Create project')}(프로젝트 만들기)를 눌러요", None)],
    ("괄호 안은 한국어 문서에 적힌 이름이에요. 콘솔의 글자와 다를 수 있어요", None), FB))
FACTS = [("요금제는 Spark 그대로 둬요", "카드를 등록하지 않아요", INK),
         ("프로젝트 ID를 확인해요", f"{ui('Settings')} > {ui('General')} 탭 위쪽에 있어요. .env.local의 PROJECT_ID에 넣어요", INK),
         ("오늘은 콘솔 없이 연습해요", "demo-next-cafe라는 이름으로 에뮬레이터를 써요", FB)]
for k, (a_, b_, c) in enumerate(FACTS):
    y0 = 226 + k * 226
    o.append(say(1240, y0, 584, a_, c, 32, k + 1, 900))
    o.append(say(1240, y0 + 56, 584, b_, SUB, 27, k + 1, 400))
W("p3con1", o, "실제로 배포할 앱은 Firebase 콘솔에 프로젝트를 만들어요. Google 계정으로 console.firebase.google.com에 로그인하고 새 프로젝트를 만드는 단추를 눌러요. 이름은 next-cafe로 적어요. 프로젝트 ID는 이름을 바탕으로 저절로 정해져요. 이름과 같을 수도 있고 뒤에 글자가 붙을 수도 있어요. ID를 직접 정하고 싶으면 이때 Edit 아이콘을 눌러 고쳐요. 프로젝트를 만든 뒤에는 바꿀 수 없어요. 약관이 나오면 읽고 동의해요. 중간에 묻는 Gemini in Firebase와 Google Analytics는 선택 사항이라 켜지 않아도 돼요. Create project를 누르면 프로젝트가 만들어지고 첫 화면이 열려요. 요금제는 처음에 Spark예요. 카드를 등록해 Blaze로 올리지 않아요. 프로젝트 ID는 Settings의 General 탭에서 다시 볼 수 있어요. 이 ID가 .env.local의 NEXT_PUBLIC_FIREBASE_PROJECT_ID에 들어가요. 오늘 수업은 콘솔 프로젝트 없이 demo-next-cafe라는 연습용 ID로 에뮬레이터에서 해요. 콘솔 프로젝트는 집에서 따라 만들어 둬요." + CONSOLE)

o = [sec("p3con2")] + head(P3, "웹 앱을 등록하면 firebaseConfig 값이 나와요")
o.append(steps_card(96, 200, 824, 720, "콘솔에서 웹 앱을 등록하는 순서", [
    (f"프로젝트 첫 화면 가운데의 {ui('Web')}(웹) 아이콘을 눌러요", f"등록한 앱이 이미 있으면 {ui('Add app')}(앱 추가)을 먼저 눌러요"),
    (f"앱 닉네임에 {ui('next-cafe')}를 적어요", "콘솔에서 나만 보는 이름이에요"),
    (f"{ui('Register app')}(앱 등록)을 눌러요", None),
    ("화면에 나온 firebaseConfig에서 네 값을 옮겨요", None)],
    (f"다시 볼 때는 {ui('Settings')} > {ui('General')} 탭의 {ui('Your apps')}에서 앱을 고르고 {ui('Config')}를 눌러요", "console.firebase.google.com/project/_/settings/general"), FB))
ex = ed("f117", ".env.example", 980, 200, 844, 21, 6, 13)
o.append(ex.html())
MAP = [("apiKey", 1), ("authDomain", 2), ("projectId", 3), ("appId", 4)]
for k, (nm, i) in enumerate(MAP):
    o.append(p(f"position:absolute;left:{ex.left + ex.w - 260}px;top:{ex.ly(i):.0f}px;width:236px;height:{ex.fs * ex.lh:.0f}px;font-family:{MONO};font-size:19px;line-height:{ex.fs * ex.lh:.0f}px;font-weight:700;color:#F5A25D;white-space:nowrap", e("← " + nm), fade(1) + DELAY(90 * k)))
o.append(ex.tint(2, 6, 1, BRW, 0.28))
o.append(say(980, 200 + ex.h + 40, 844, "콘솔의 네 값을 .env.local에 옮겨요. 콘솔에는 칸이 몇 개 더 있지만 이 과정은 이 넷만 써요.", INK, 26, 1, 400))
o.append(say(980, 200 + ex.h + 150, 844, "EMULATOR=1이면 에뮬레이터로 붙어요. 진짜 프로젝트에 붙일 때는 비워요.", BRW, 26, 2, 700))
o.append(why("NEXT_PUBLIC_: 브라우저 코드가 읽어야 하는 값이라 붙여요 (Next.js 9강에서 배운 규칙)"))
W("p3con2", o, "콘솔 프로젝트에 웹 앱을 등록하면 firebaseConfig라는 객체가 나와요. 프로젝트 첫 화면의 Web 아이콘을 누르고, 닉네임을 적고, Register app을 눌러요. 닉네임은 콘솔에서 나만 보는 이름이에요. 이 객체는 Settings의 General 탭, Your apps에서 언제든 다시 볼 수 있어요. next-cafe는 그중 apiKey, authDomain, projectId, appId 넷을 써요. 콘솔에는 칸이 몇 개 더 보이는데 이 과정에서는 쓰지 않아요. 값은 .env.local에 NEXT_PUBLIC_FIREBASE_로 시작하는 이름으로 넣어요. 오른쪽은 f117의 .env.example이에요. 팀원에게 어떤 이름이 필요한지 알려 주려고 값 없이 이름만 적었어요. 맨 아래 NEXT_PUBLIC_FIREBASE_EMULATOR는 에뮬레이터로 연습할 때만 1을 넣어요. 진짜 프로젝트에 붙일 때는 비워 둬요. Next.js 9강에서 배운 대로 브라우저 코드가 읽는 값이라 NEXT_PUBLIC_을 붙여요." + CONSOLE)

o = [sec("p3con3")] + head(P3, "Firestore 데이터베이스를 만들 때 규칙 모드를 골라요")
o.append(steps_card(96, 200, 824, 740, "콘솔에서 데이터베이스를 만드는 순서", [
    (f"메뉴에서 {ui('Databases & Storage')} > {ui('Firestore')}를 열어요", None),
    (f"{ui('Create database')}(데이터베이스 만들기)를 눌러요", f"에디션을 묻는 화면이 나오면 {ui('Standard edition')}을 골라요"),
    (f"위치를 골라요. 서울은 {ui('asia-northeast3')}이에요", "만든 뒤에는 바꿀 수 없어요"),
    (f"규칙 모드는 {ui('Production mode')}(프로덕션 모드)를 골라요", None),
    (f"{ui('Create')}(만들기)를 눌러요", None)],
    ("왼쪽 메뉴가 한국어로 보이면 공식 문서의 링크 주소로 바로 열어요", "console.firebase.google.com/project/_/firestore"), FB))
MD = [("프로덕션 모드", BRW, "Denies all reads and writes from mobile and web clients.", "브라우저의 읽기와 쓰기를 모두 막고 시작해요. 이 과정은 이쪽을 골라요"),
      ("테스트 모드", ERRC, "allows anyone to read and overwrite your data.", "누구나 읽고 덮어써요. 5파트에서 왜 위험한지 봐요")]
for k, (t_, c, q, d_) in enumerate(MD):
    y0 = 200 + k * 276
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:980px;top:{y0}px;width:844px;height:250px;box-sizing:border-box;padding:26px 32px;border-radius:16px;background:#FFFFFF;border:3px solid {c}">'
             + p(f"font-size:32px;font-weight:900;color:{c}", t_)
             + p(f"margin-top:14px;font-family:{MONO};font-size:24px;line-height:1.5;color:{INK}", e('"' + q + '"'))
             + p(f"margin-top:14px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", e(d_)) + '</div>')
o.append(say(980, 752, 844, "영어 문장은 Firestore 빠른 시작 문서의 설명이에요 (2026-12-16에 읽음)", GRAY, 24, 2, 400))
W("p3con3", o, "콘솔 왼쪽 메뉴의 Databases & Storage에서 Firestore를 열고 Create database를 누르면 위치를 고르고 규칙 모드를 골라요. 위치는 한 번 정하면 바꿀 수 없어요. 서울은 asia-northeast3이에요. 에디션을 묻는 화면이 나오면 Standard edition을 골라요. 왼쪽 메뉴가 한국어로 보이면 칸 아래의 주소로 Firestore 화면을 바로 열어요. Firestore 빠른 시작 문서가 쓰는 링크 주소예요. 한국어 문서(firebase.google.com/docs/firestore/pricing?hl=ko)에는 Databases & Storage가 데이터베이스 및 스토리지로 적혀 있어요. 프로덕션 모드는 문서에 적힌 대로 모바일과 웹 클라이언트의 읽기와 쓰기를 모두 막고 시작해요. 테스트 모드는 누구나 데이터를 읽고 덮어쓸 수 있어요. 처음에는 테스트 모드가 편해 보이지만, 주소만 알면 아무나 손님 한마디를 지우거나 이상한 글을 넣을 수 있어요. 이 과정은 프로덕션 모드로 만들고, 허락할 일을 firestore.rules에 하나씩 적어요. 테스트 모드 규칙이 어떻게 생겼고 무슨 일이 나는지는 5파트에서 에뮬레이터로 직접 봐요. 영어 문장은 Firebase 문서의 Cloud Firestore 빠른 시작 페이지를 2026-12-16에 읽고 옮겼어요." + CONSOLE)

o = [sec("p3cl1")] + head(P3, "client.ts ①: 설정 값은 비밀이 아니라 주소예요")
cl = ed("f117", "lib/firebase/client.ts", 96, 196, 1180, 22, 0, 10)
o.append(cl.html())
o.append(cl.tint(1, 4, 6, BRW, 0.18))
o.append(cl.under(2, 5, "NEXT_PUBLIC_FIREBASE_API_KEY", BRW))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{196 + cl.h + 40}px;width:1180px;box-sizing:border-box;padding:24px 32px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-family:{MONO};font-size:24px;line-height:1.5;color:{INK}", e('"API keys for Firebase services are OK to include in code or checked-in config files."'))
         + p(f"margin-top:10px;font-size:22px;color:{GRAY}", "Firebase 문서 Learn about using and managing API keys, 2026-12-14 갱신본") + '</div>')
o.append(say(1340, 230, 484, "apiKey는 어느 프로젝트인지 알려 주는 값이에요", BRW, 30, 1, 900))
o.append(say(1340, 400, 484, "데이터를 지키는 것은 보안 규칙(firestore.rules)이에요", ERRC, 30, 3, 900))
o.append(say(1340, 570, 484, "2강의 FIREBASE_PRIVATE_KEY는 진짜 비밀이라 NEXT_PUBLIC_을 붙이지 않아요", INK, 26, 3, 400))
W("p3cl1", o, "lib/firebase/client.ts는 브라우저에서 쓸 Firebase 앱을 만드는 파일이에요. 5번째 줄부터 firebaseConfig에 .env.local의 네 값을 넣어요. NEXT_PUBLIC_이 붙어서 이 값은 빌드할 때 브라우저 코드에 그대로 들어가요. 개발자 도구를 열면 누구나 볼 수 있어요. 그래도 괜찮아요. Firebase 문서에 적힌 대로 Firebase의 API 키는 코드나 저장소에 넣어도 되는 값이에요. 비밀번호가 아니라 이 요청이 어느 프로젝트로 가는지 알려 주는 주소에 가까워요. 데이터를 지키는 것은 키를 숨기는 일이 아니라 보안 규칙이에요. 규칙이 허락하지 않은 읽기와 쓰기는 키가 맞아도 막혀요. 반대로 2강에서 서버에 넣는 FIREBASE_PRIVATE_KEY는 모든 규칙을 건너뛰는 진짜 비밀이라 NEXT_PUBLIC_을 붙이지 않아요. 같은 문서는 Gemini API 키처럼 다른 Google 키는 이렇게 드러내면 안 된다고도 적어 두었어요.")

o = [sec("p3cl2")] + head(P3, "client.ts ②: 앱은 하나만, 에뮬레이터 연결은 한 번만 해요")
cl2 = ed("f117", "lib/firebase/client.ts", 96, 196, 1240, 22, 11, 21)
o.append(cl2.html())
o.append(cl2.lsp(1, 1, 1))
o.append(cl2.lsp(2, 2, 1))
o.append(cl2.lsp(3, 6, 1))
o.append(cl2.lsp(4, 7, 3))
o.append(lspot_off(5))
NOTE = [("getApps().length ? getApp() : initializeApp(...)", "이미 만든 앱이 있으면 그 앱을 써요", 1),
        ("getFirestore(app)", "그 앱의 Firestore를 꺼내요", 2),
        ('EMULATOR === "1"', ".env.local에 1이 있을 때만 에뮬레이터로 보내요", 3),
        ("g.__emulatorConnected", "파일을 다시 읽어도 한 번만 연결해요", 4)]
for k, (c_, d_, od) in enumerate(NOTE):
    y0 = 196 + cl2.h + 36 + k * 78
    o.append(p(f"position:absolute;left:96px;top:{y0}px;width:760px;font-family:{MONO};font-size:22px;font-weight:700;color:{FB};white-space:nowrap", e(c_), fade(od)))
    o.append(p(f"position:absolute;left:880px;top:{y0}px;width:944px;font-size:26px;color:{INK};word-break:keep-all", e(d_), fade(od)))
o.append(why("globalThis: 개발 서버가 파일을 다시 읽어도 남아 있는 자리예요 (Supabase 2강의 Pool과 같은 방법)"))
W("p3cl2", o, "아래쪽은 앱을 만들고 에뮬레이터에 붙이는 부분이에요. 13번째 줄은 이미 만든 Firebase 앱이 있으면 getApp으로 그 앱을 쓰고, 없을 때만 initializeApp으로 만들어요. 개발 서버는 파일을 저장할 때마다 이 파일을 다시 읽어서 앱이 여러 개 생기지 않게 막는 거예요. 14번째 줄의 getFirestore는 그 앱의 Firestore를 꺼내요. 다른 파일은 여기서 export한 db를 불러 써요. 18번째 줄은 .env.local의 NEXT_PUBLIC_FIREBASE_EMULATOR가 1일 때만 에뮬레이터로 보내요. 진짜 프로젝트에 붙일 때는 이 값을 비우면 돼요. globalThis에 표시를 남겨서 파일을 다시 읽어도 연결은 한 번만 해요. Supabase 2강에서 Pool을 globalThis에 하나만 두었던 것과 같은 방법이에요. 주소 127.0.0.1과 포트 8080은 firebase.json의 포트와 같아야 해요.")

o = [sec("p3rv1")] + head(P3, "손님 한마디 ①: addDoc으로 쓰고, 시각은 serverTimestamp로 남겨요")
rv = ed("f117", "components/Reviews.tsx", 96, 196, 860, 22, 31, 45)
o.append(rv.html())
o.append(rv.tint(1, 4, 4, DOC, 0.22))
o.append(rv.boxw(2, 6, "serverTimestamp()", FB))
o.append(rv.tint(3, 10, 2, ERRC, 0.22))
wb = Win(1000, 196, 824, "about-added", "localhost:3000/about", 600, 862)
o.append(f'<div{rise(1)}>' + wb.html() + '</div>')
o.append(box(1, *wb.rect(40, 716, 880, 42, 4), DOC, 4))
o.append(say(1000, 196 + wb.h + 30, 824, "남기기를 누르면 새 글이 맨 위에 와요", DOC, 28, 1, 900))
o.append(say(1000, 196 + wb.h + 100, 824, "시각을 브라우저가 아니라 Firestore가 적어서, 손님 휴대폰 시계가 틀려도 순서가 맞아요", INK, 25, 2, 400))
o.append(say(1000, 196 + wb.h + 220, 824, "실패하면 오류 글을 그대로 빨간 줄로 보여 줘요 (5파트)", ERRC, 25, 3, 400))
W("p3rv1", o, "components/Reviews.tsx는 가게 소개 화면 아래에 붙인 손님 한마디예요. 첫 줄에 use client가 있어서 브라우저에서 돌아요. 남기기를 누르면 submit이 불려요. 36번째 줄의 addDoc이 reviews 컬렉션에 text와 createdAt 두 필드를 가진 문서를 더해요. 스크립트에서 쓴 것과 같은 함수예요. createdAt에는 serverTimestamp를 넣어요. 브라우저의 시각 대신 Firestore가 받은 시각을 적어서, 손님 휴대폰 시계가 틀려도 순서가 맞아요. 쓰기가 끝나면 입력 칸을 비우고 목록을 다시 읽어요. 쓰기가 실패하면 catch에서 오류 글을 error에 담아 빨간 줄로 보여 줘요. 실제로 창가 자리가 따뜻해요를 남기자 목록 맨 위에 붙었어요." + APP)

o = [sec("p3rv2")] + head(P3, "손님 한마디 ②: 최근 다섯 개를 orderBy와 limit으로 읽어요")
rv2 = ed("f117", "components/Reviews.tsx", 96, 196, 1728, 22, 21, 30)
o.append(rv2.html())
FL = [("collection(db, \"reviews\")", "reviews 컬렉션에서", DOC), ("orderBy(\"createdAt\", \"desc\")", "최근 것부터", FB), ("limit(5)", "다섯 개만", FB), ("getDocs(q)", "한 번 읽어 와요", BRW)]
o.append(rv2.under(1, 1, 'collection(db, "reviews")', DOC))
o.append(rv2.under(2, 1, 'orderBy("createdAt", "desc")', FB))
o.append(rv2.under(3, 1, "limit(5)", FB))
o.append(rv2.under(4, 2, "getDocs(q)", BRW))
y_ = 196 + rv2.h + 30
for k, (c_, d_, col) in enumerate(FL):
    o.append(p(f"position:absolute;left:1040px;top:{y_ + k * 56}px;width:440px;font-family:{MONO};font-size:22px;font-weight:700;color:{col};white-space:nowrap", e(c_), fade(k + 1)))
    o.append(p(f"position:absolute;left:1500px;top:{y_ + k * 56}px;width:324px;font-size:24px;color:{INK};white-space:nowrap", e(d_), fade(k + 1)))
wc = Win(96, y_, 900, "about-before", "localhost:3000/about", 600, 830)
o.append(wc.html())
o.append(say(1040, y_ + 250, 784, "스크립트가 쓴 두 문서가 화면에 그대로 보여요. 문서 ID는 d.id로 따로 읽어 목록의 key로 써요.", INK, 25, None, 400))
W("p3rv2", o, "목록은 화면이 처음 뜰 때 load 함수가 읽어요. query는 질문을 조립해요. reviews 컬렉션에서, createdAt이 늦은 것부터, 다섯 개만 달라는 뜻이에요. getDocs가 그 질문을 한 번 보내고 결과를 받아요. 결과의 docs는 문서 배열이고, 문서마다 d.id로 ID를, d.data()로 필드를 꺼내요. 필드에는 ID가 들어 있지 않아서 따로 읽어 목록의 key로 써요. 화면을 열자 아까 hello-firestore 스크립트로 쓴 두 문서가 그대로 보였어요. 브라우저와 터미널이 같은 에뮬레이터를 보고 있어서예요. getDocs는 한 번만 읽어요. 다른 손님이 남긴 글은 새로 고쳐야 보여요. 바뀔 때마다 저절로 받는 onSnapshot은 4강에서 배워요." + APP)

o = [sec("p3rules")] + head(P3, "firestore.rules: 누구나 읽고, 1~100자 글만 새로 써요")
ru = ed("f117", "firestore.rules", 96, 196, 1150, 24)
o.append(ru.html())
o.append(ru.lsp(1, 4, 1))
o.append(ru.lsp(2, 5, 1))
o.append(ru.lsp(3, 6, 3))
o.append(lspot_off(4))
RN = [(4, "reviews 컬렉션의 모든 문서에", DOC, 1), (5, "읽기는 누구나", BRW, 2), (7, "새로 쓰기는 이 세 조건을 다 맞을 때만", FB, 3)]
for i, t_, c, od in RN:
    o.append(tag(ru.left + ru.w + 14, ru.cy(i), t_, c, od, 24, w=540))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{196 + ru.h + 40}px;width:1728px;box-sizing:border-box;padding:24px 32px;border-radius:16px;background:#FFFFFF;border:3px solid {ERRC}">'
         + p(f"font-size:30px;font-weight:900;color:{ERRC}", "적지 않은 일은 모두 막혀요")
         + p(f"margin-top:10px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "고치기(update), 지우기(delete), 다른 컬렉션 읽기와 쓰기는 이 파일에 없어서 허락되지 않아요") + '</div>')
o.append(why("request.resource.data: 새로 쓰려는 문서의 필드예요. 쓰기 전에 검사해요"))
W("p3rules", o, "브라우저가 Firestore에 바로 쓰니까 아무 글이나 들어오지 않게 막는 곳이 필요해요. firestore.rules가 그 일을 해요. 5번째 줄의 match /reviews/{id}는 reviews 컬렉션의 모든 문서에 아래 규칙을 붙여요. 6번째 줄은 읽기를 누구에게나 허락해요. 손님 한마디는 모두가 보는 글이라서요. 7번째 줄부터는 새로 쓰기 규칙이에요. request.resource.data는 브라우저가 쓰려는 문서의 필드예요. text가 글자이고, 0자보다 길고, 100자 이하일 때만 쓰기를 허락해요. 규칙에 적지 않은 일은 모두 막혀요. 그래서 남이 쓴 한마디를 고치거나 지울 수 없고, 다른 컬렉션에도 쓸 수 없어요. 에뮬레이터는 켤 때 firebase.json에 적은 이 파일을 읽고, 그 뒤로는 저장할 때마다 다시 읽어요. 켤 때 파일이 없었다면 모든 읽기와 쓰기를 허락하고, 나중에 만든 파일은 읽지 않아요. 그때는 에뮬레이터를 껐다 켜요. 진짜 프로젝트에 올리는 일은 4강에서 다뤄요.")

# =====================================================================================================================
# Part 4: comparisons
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "같은 한마디가 Supabase에서는 표 한 줄, Firestore에서는 문서 하나예요")
doc0 = RES["rest_reviews"]["documents"][0]
did = doc0["name"].split("/")[-1]
dtext = doc0["fields"]["text"]["stringValue"]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "Supabase였다면 (그림)"))
o.append(f'<div style="position:absolute;left:96px;top:250px;width:820px;border-radius:14px;overflow:hidden;border:2px solid {LINE};background:#FFFFFF">'
         + p(f"padding:14px 22px;background:#F1EEE8;font-family:{MONO};font-size:22px;font-weight:700;color:{SUB}", "reviews 표")
         + '<div style="display:flex;flex-direction:row;border-bottom:2px solid #E1DED6">' + "".join(p(f"width:{w_}px;padding:12px 22px;box-sizing:border-box;font-family:{MONO};font-size:22px;font-weight:700;color:{INK}", h_) for h_, w_ in (("id", 120), ("text", 360), ("created_at", 340))) + '</div>'
         + '<div style="display:flex;flex-direction:row">' + "".join(p(f"width:{w_}px;padding:12px 22px;box-sizing:border-box;font-family:{MONO};font-size:22px;color:{c}", v) for v, w_, c in (("1", 120, OR), (e(dtext), 360, INK), ("now()", 340, GRAY))) + '</div></div>')
o.append(p(f"position:absolute;left:1008px;top:196px;font-size:30px;font-weight:900;color:{DOC}", "Firestore (에뮬레이터에서 읽은 문서)"))
DJ = [("reviews / ", SUB), (did, DOC)]
o.append(f'<div{rise(1)} style="position:absolute;left:1008px;top:250px;width:816px;box-sizing:border-box;padding:22px 28px;border-radius:14px;background:#FFFFFF;border:3px solid {DOC}">'
         + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{SUB};white-space:nowrap", "reviews / " + f'<span style="color:{DOC}">{e(did)}</span>')
         + p(f"margin-top:12px;font-family:{MONO};font-size:24px;line-height:1.6;color:{INK};white-space:pre", e(f'text:      "{dtext}"') + "<br>" + e('createdAt: ') + f'<span style="color:{FB}">' + e(doc0["fields"]["createdAt"]["timestampValue"]) + '</span>') + '</div>')
CMP = [("어디에 담나요", "표 (열을 먼저 정해요)", "컬렉션 (첫 문서를 쓸 때 생겨요)"),
       ("하나를 부르는 이름", "줄 (row)", "문서 (document)"),
       ("ID", "1, 2, 3 (identity)", "20글자 자동 ID"),
       ("시각", "default now()", "serverTimestamp()"),
       ("묻는 방법", "SQL (select … order by …)", "SDK 함수 (query, orderBy)")]
cols = (("", 380), ("Supabase 2강, 3강", 640), ("Firestore", 708))
rr = [(f'<span style="color:{SUB};font-weight:700">{e(a)}</span>', e(b), f'<b style="color:{DOC}">{e(c)}</b>') for a, b, c in CMP]
o.append(table(96, 480, 1728, cols, rr, 26, 80, attrs=WIPE(2)))
W("cmp1", o, "같은 손님 한마디를 두 방식으로 놓아 봤어요. 왼쪽은 Supabase였다면 만들었을 reviews 표를 그린 그림이에요. 열을 먼저 정하고, 한마디 하나가 한 줄이에요. id는 1, 2, 3처럼 늘고 시각은 default now()로 채워요. 오른쪽은 에뮬레이터에서 실제로 읽은 문서예요. 컬렉션 reviews 안에 20글자 ID를 가진 문서가 있고, 필드 text와 createdAt을 가져요. Firestore는 컬렉션을 미리 만들지 않아요. 문서에 적힌 대로 컬렉션과 문서는 처음 쓸 때 저절로 생겨요. 같은 컬렉션의 문서끼리 필드가 달라도 막지 않아서, 어떤 필드를 쓸지는 코드와 규칙으로 맞춰요. 묻는 방법도 달라요. Supabase는 SQL을 썼고 Firestore는 query, orderBy 같은 SDK 함수를 이어 붙여요. 왼쪽 표는 비교를 위한 그림이고, 오른쪽 값은 에뮬레이터의 REST 주소로 읽은 실제 문서예요.")

o = [sec("cmp2")] + head(P4, "Supabase와 Firebase를 나란히 놓으면")
CM = [("데이터", "Postgres 표와 SQL", "Firestore 컬렉션과 문서"),
      ("누가 데이터에 닿나요", "Next 서버가 pg로 (Supabase 2강)", "브라우저가 웹 SDK로, 서버는 Admin SDK로 (2강)"),
      ("무엇이 지키나요", "서버 코드 (표는 RLS로 닫아 둠)", "보안 규칙 firestore.rules"),
      ("브라우저에 가는 값", "프로젝트 주소, publishable 키", "firebaseConfig (apiKey, projectId …)"),
      ("로그인", "Supabase Auth (Supabase 3강)", "Authentication (3강)"),
      ("파일", "Storage, 무료 1GB (Supabase 4강)", "Storage는 Blaze 요금제, 이 과정은 안 써요"),
      ("내 컴퓨터에서 연습", "로컬 Supabase", "Emulator Suite (Java 25 이상)")]
cols = (("", 360), ("Supabase (1강~4강)", 640), ("Firebase (1강~4강)", 728))
rr = [(f'<span style="color:{SUB};font-weight:700">{e(a)}</span>', e(b), f'<b style="color:{FB}">{e(c)}</b>') for a, b, c in CM]
o.append(table(96, 190, 1728, cols, rr, 26, 96, attrs=STAGGER(1, 90)))
o.append(tint(2, 96, 242 + 96, 1728, 192, FB, 0.10, 6))
W("cmp2", o, "Supabase 1강부터 4강까지의 Supabase와 Firebase 1강부터 4강까지의 Firebase를 나란히 놓았어요. 가장 큰 차이는 둘째와 셋째 줄이에요. Supabase 과정에서는 Next 서버가 pg로 표를 읽고, 브라우저가 표에 바로 닿지 못하게 RLS로 닫아 두었어요. 누가 무엇을 읽을지는 서버 코드가 가렸어요. Firebase는 브라우저가 웹 SDK로 Firestore에 바로 닿고, 보안 규칙이 요청마다 허락할지 정해요. 2강에서는 서버도 Admin SDK로 Firestore를 써요. 브라우저에 가는 값은 둘 다 비밀이 아니에요. 로그인은 둘 다 제품이 맡아요. 파일 저장은 Supabase는 무료 플랜에 들어 있었지만 Firebase Storage는 Blaze 요금제가 있어야 해서 이 과정에서 빼요. 연습 환경은 Supabase는 로컬 Supabase, Firebase는 Emulator Suite예요." + PRICE)

o = [sec("cmp3")] + head(P4, "Spark는 무료, Blaze는 쓴 만큼 내요")
SB = [("가격", "무료", "쓴 만큼 나중에 청구, 카드 등록"),
      ("Firestore 저장", "1 GiB", "Spark만큼은 무료, 넘으면 요금"),
      ("문서 쓰기 · 읽기 · 지우기", "하루 2만 · 5만 · 2만 번", "같은 무료량이 들어 있어요"),
      ("내보내는 데이터", "월 10 GiB", "같은 무료량이 들어 있어요"),
      ("Authentication", "월 사용자 5만 명", "같은 무료량이 들어 있어요"),
      ("Storage · Functions · App Hosting", "쓸 수 없어요", "쓸 수 있어요"),
      ("새 계정", "", "조건이 맞으면 Google Cloud 크레딧 $300")]
cols = (("firebase.google.com/pricing · 2026-12-17", 640), ("Spark", 500), ("Blaze", 588))
rr = [(f'<span style="font-weight:700">{e(a)}</span>', e(b), e(c)) for a, b, c in SB]
colors = {(5, 1): ERRC, (0, 1): BRW}
weights = {(5, 1): 900, (0, 1): 900}
o.append(table(96, 190, 1728, cols, rr, 26, 88, colors=colors, weights=weights, head_fs=24, attrs=WIPE(1)))
o.append(tint(2, 96, 242 + 88 * 5, 1728, 88, ERRC, 0.10, 6))
o.append(caption(910, "이 과정은 카드를 등록하지 않고 Spark와 에뮬레이터로 끝까지 가요", 2, size=30, color=FB))
W("cmp3", o, "Firebase 요금제는 둘이에요. Spark는 무료이고 한도가 있어요. Firestore는 저장 1GiB, 하루에 문서 쓰기 2만 번, 읽기 5만 번, 지우기 2만 번, 한 달에 내보내는 데이터 10GiB까지예요. Authentication은 한 달 사용자 5만 명까지예요. 연습 앱에는 넉넉해요. Blaze는 쓴 만큼 나중에 청구하는 요금제라 카드를 등록해야 해요. Spark의 무료량은 Blaze에도 그대로 들어 있고, 넘은 만큼만 내요. 새 계정은 조건이 맞으면 Google Cloud 크레딧 300달러를 받을 수 있어요. 빨간 줄이 중요해요. Storage, Functions, App Hosting은 Spark에서 쓸 수 없어요. 이 과정은 카드를 등록하지 않고 Spark와 에뮬레이터로 끝까지 가요. 에뮬레이터에서 쓰는 요청은 요금에 들어가지 않아요." + PRICE)

o = [sec("cmp4")] + head(P4, "Storage는 이제 Blaze 요금제에서만 써요")
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;box-sizing:border-box;padding:30px 40px;border-radius:16px;background:#FFFFFF;border-left:10px solid {FB}">'
         + p(f"font-family:{MONO};font-size:28px;line-height:1.5;color:{INK}", e('"Cloud Storage for Firebase (even default buckets) now requires projects to be on the pay-as-you-go Blaze pricing plan."'))
         + p(f"margin-top:14px;font-size:22px;color:{GRAY}", "Firebase 문서 FAQs about changes to Cloud Storage for Firebase announced in September 2024, 2026-12-17에 읽음") + '</div>')
FQ = [("Spark 프로젝트", "기본 버킷을 만들 수 없고, 버킷 API는 402나 403 오류를 돌려줘요", ERRC),
      ("새 기본 버킷 이름", "PROJECT_ID.firebasestorage.app", FB),
      ("Blaze에서도", "무료 사용량은 그대로 있어요. 그래도 카드를 등록해야 해요", SUB)]
for k, (a_, b_, c) in enumerate(FQ):
    y0 = 470 + k * 110
    o.append(p(f"position:absolute;left:96px;top:{y0}px;width:420px;font-size:28px;font-weight:900;color:{c}", e(a_), fade(1) + DELAY(100 * k)))
    o.append(p(f"position:absolute;left:540px;top:{y0}px;width:1284px;font-family:{MONO if k == 1 else SANS};font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", e(b_), fade(1) + DELAY(100 * k)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:820px;width:1728px;box-sizing:border-box;padding:24px 34px;border-radius:16px;background:#EEF7F1;border:3px solid {BRW}">'
         + p(f"font-size:30px;font-weight:900;color:{BRW}", "그래서 이 과정은")
         + p(f"margin-top:8px;font-size:26px;color:{INK};word-break:keep-all", "메뉴 사진을 public/images에 두고 고르게 해요(4강). Supabase 4강처럼 사진을 올리는 일은 하지 않아요.") + '</div>')
W("cmp4", o, "Supabase에서는 Supabase 4강에서 메뉴 사진을 Storage에 올렸어요. Firebase에도 Storage가 있지만 2024년 9월에 발표된 변경으로 이제 Blaze 요금제에서만 쓸 수 있어요. 언제부터 적용됐는지는 문서에 날짜가 따로 없어서 발표 시점만 말해요. 위 영어 문장이 Firebase 자주 묻는 질문에 적힌 내용이에요. 기본 버킷도 마찬가지예요. Spark 프로젝트는 기본 버킷을 만들 수 없고, 있던 버킷도 접근이 막혀서 API가 402나 403 오류를 돌려줘요. 새로 만드는 기본 버킷 이름은 프로젝트 ID 뒤에 firebasestorage.app이 붙는 모양이에요. Blaze에도 무료 사용량은 있지만 카드를 등록해야 해요. 이 과정은 카드를 등록하지 않기로 해서 Storage를 쓰지 않아요. 메뉴 사진은 public/images 폴더에 넣고, 4강에서 관리 화면이 그중 하나를 고르게 해요.")

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "Java가 25보다 낮으면 에뮬레이터가 켜지지 않아요")
R = ([("cmd", "java -version")] + rows("java21-version") + [("cmd", "npx firebase emulators:start --project demo-next-cafe")]
     + [(k_, l) for k_, l in rows("java21") if l.strip()] + [("out", "")] + [("dim", "# JDK 25를 설치하고 새 터미널을 연 뒤")] + [("cmd", "java -version")] + rows("java-version"))
t1, h1, c1, rows1 = termw(96, 196, 1728, R, 22)
o.append(t1)
i_err = next(i for i, (k_, l) in enumerate(rows1) if l.startswith("Error:"))
o.append(tint(1, 112, c1(i_err) - 16, 1696, 66, ERRC, 0.25, 4))
xs = tx(96, rows1[1][1], "21.0.13.1", 22, False)
o.append(box(1, xs - 6, c1(1) - 18, mw("21.0.13.1", 22) + 12, 36, ERRC, 4))
xs = tx(96, rows1[-1][1], "25.0.5.1", 22, False)
o.append(box(2, xs - 6, c1(len(rows1) - 1) - 18, mw("25.0.5.1", 22) + 12, 36, BRW, 4))
o.append(say(96, 196 + h1 + 40, 1728, 'Firebase 문서의 설치 안내도 JDK 25 이상이라고 적어요(2026-12-18 갱신본).', INK, 27, 2, 400))
for k, (os_, cmd_) in enumerate([("macOS", "brew install --cask temurin@25"), ("Windows", "winget install --id EclipseAdoptium.Temurin.25.JDK -e")]):
    y0 = 728 + k * 58
    o.append(p(f"position:absolute;left:96px;top:{y0}px;width:180px;font-size:26px;font-weight:900;color:{BRW}", e(os_), fade(2)))
    o.append(p(f"position:absolute;left:290px;top:{y0}px;width:1500px;font-family:{MONO};font-size:26px;color:{INK}", e(cmd_), fade(2)))
W("er1", o, "에뮬레이터는 Java로 돌아요. 그래서 컴퓨터에 JDK가 있어야 해요. Java 21이 깔린 컴퓨터에서 에뮬레이터를 켜면 바로 꺼지면서 firebase-tools no longer supports Java version before 25라는 오류가 나와요. firebase-tools 16은 Java 25 이상만 받는다는 뜻이에요. JDK 25 이상을 설치하고 터미널을 새로 연 뒤 java -version으로 버전을 확인해요. 그러고 나서 같은 명령을 다시 치면 켜져요. 설치 명령은 macOS가 brew install --cask temurin@25, Windows가 winget install --id EclipseAdoptium.Temurin.25.JDK -e예요. 패키지 이름은 2026-12-22에 Homebrew와 winget 공개 목록에서 확인했어요. 수업 전에 각자 java -version을 쳐서 25 이상인지 먼저 확인해 두면 좋아요." + TERM + " Java 21과 25가 같이 깔린 강의 준비 컴퓨터에서 JAVA_HOME만 바꿔 실행했어요.")

o = [sec("er2")] + head(P5, "101자를 남기면 규칙이 막아요: PERMISSION_DENIED")
we = Win(96, 196, 1000, "about-101", "localhost:3000/about", 610, 760)
o.append(we.html())
o.append(box(1, *we.rect(40, 704, 330, 24, 6), ERRC, 4))
ru2 = ed("f117", "firestore.rules", 96, 196 + we.h + 40, 1000, 22, 4, 10)
o.append(f'<div{rise(2)}>' + ru2.html() + '</div>')
o.append(ru2.tint(2, 2, 3, ERRC, 0.24))
E101 = err_rows("hello-101")
i0 = next(i for i, (k_, l) in enumerate(E101) if l.startswith("[FirebaseError"))
R = [("cmd", 'node scripts/hello-firestore.mjs "가가가…(101자)"')] + E101[i0:i0 + 3]
t2, h2, c2, rows2 = termw(1150, 196, 674, R, 18)
o.append(f'<div{rise(3)}>' + t2 + '</div>')
o.append(say(1150, 196 + h2 + 40, 674, "@ L7은 firestore.rules의 7번째 줄이에요. 그 줄에서 시작하는 allow create가 거짓(false)이 됐어요.", INK, 26, 2, 400))
o.append(say(1150, 196 + h2 + 200, 674, "화면에서도 막으려면 input에 maxLength={100}을 더해요. 그래도 규칙은 꼭 둬요.", BRW, 26, 3, 400))
W("er2", o, "가를 101자 적어서 남기기를 누르면 입력 칸 아래에 PERMISSION_DENIED: false for 'create' @ L7이 떠요. 규칙이 쓰기를 거절했다는 뜻이에요. @ L7은 firestore.rules의 7번째 줄을 가리켜요. 7번째 줄에서 시작하는 allow create의 조건이 거짓이 됐어요. 세 조건 가운데 100자 이하라는 9번째 줄을 넘었기 때문이에요. 터미널의 스크립트로 101자를 보내도 같은 오류가 나요. 규칙은 브라우저든 스크립트든 모든 요청을 똑같이 검사해요. 화면에서도 미리 막고 싶으면 input에 maxLength를 100으로 주면 돼요. 그래도 화면 코드는 누구나 바꿀 수 있어서 규칙은 꼭 둬야 해요." + APP + TERM + " 스크립트 명령의 101자는 줄였어요.")

o = [sec("er3")] + head(P5, "테스트 모드 규칙은 누구에게나 열려 있다가, 날짜가 지나면 닫혀요")
op = ed("e_test_open", "firestore.rules", 96, 196, 860, 19, path="next-cafe › firestore.rules (테스트 모드)")
o.append(op.html())
o.append(op.tint(1, 4, 2, ERRC, 0.24))
R = [("cmd", 'node scripts/hello-firestore.mjs "가가가…(101자)"')] + rows("hello-101-open")[:1]
t3, h3, c3, rows3 = termw(96, 196 + op.h + 24, 860, R, 19)
o.append(f'<div{rise(1)}>' + t3 + '</div>')
o.append(say(96, 196 + op.h + h3 + 50, 860, "누구나, 어느 컬렉션에나, 몇 글자든 써요", ERRC, 30, 1, 900))
ex2 = ed("e_test_expired", "firestore.rules", 1000, 196, 824, 19, path="날짜가 지난 경우")
o.append(f'<div{rise(2)}>' + ex2.html() + '</div>')
o.append(ex2.boxw(2, 5, "timestamp.date(2026, 12, 1)", ERRC))
wx = Win(1000, 196 + ex2.h + 24, 824, "about-expired", "localhost:3000/about", 610, 740)
o.append(f'<div{rise(2)}>' + wx.html() + '</div>')
o.append(box(2, *wx.rect(40, 704, 160, 22, 6), ERRC, 4))
o.append(say(1000, 196 + ex2.h + wx.h + 50, 824, "목록조차 못 읽어요 (list)", ERRC, 30, 2, 900))
o.append(why("match /{document=**}: 모든 컬렉션의 모든 문서에 같은 규칙을 붙여요"))
W("er3", o, "콘솔에서 테스트 모드를 고르면 정해진 날짜 전까지 누구나 모든 문서를 읽고 쓰는 규칙이 들어가요. 에뮬레이터에서 같은 모양의 규칙으로 바꿔 봤어요. 왼쪽처럼 날짜가 아직 안 지났으면 101자 글도 그냥 들어가요. 글자 수뿐 아니라 어느 컬렉션이든, 누가 보내든 막지 않아요. Firebase 문서도 테스트 모드는 누구나 데이터를 읽고 덮어쓴다고 적어 두었어요. 오른쪽처럼 날짜가 지나면 반대로 모든 요청이 막혀요. 가게 소개 화면이 목록을 읽지 못하고 false for 'list' @ L6을 보여 줘요. 6번째 줄 규칙이 목록 읽기를 거절했다는 뜻이에요. 앱이 어느 날 갑자기 안 되는 흔한 까닭이에요. 테스트 모드로 시작했다면 날짜를 늘리지 말고, 손님 한마디처럼 허락할 일을 컬렉션마다 적은 규칙으로 바꿔요." + TERM + APP + " 두 규칙 파일은 콘솔의 테스트 모드 규칙과 같은 모양으로 강의용으로 쓴 것이고(tools/variants), 날짜만 2027년 1월 16일과 2026년 12월 1일로 정했어요. 콘솔이 넣는 날짜와 주석 글은 만드는 날마다 달라요.")

o = [sec("er4")] + head(P5, "에뮬레이터를 안 켰으면 화면은 조용히 비어 있어요")
wn = Win(96, 196, 860, "about-noemu", "localhost:3000/about", 610, 760)
o.append(wn.html())
o.append(box(1, *wn.rect(40, 700, 880, 50, 4), ERRC, 4))
o.append(tag(96, 196 + wn.h + 40, "목록이 비어 있고 오류 글도 없어요", ERRC, 1, 28, lead=False))
cons = RES["texts"]["console_about-noemu"]
CR = [("error", c.split(": ", 1)[1], "") for c in cons if c.startswith("error:") and "TUNNEL" not in c]
CR = [(k_, stamp(t_).split("\n")[0], s_) for k_, t_, s_ in CR][:3]
o.append(console(1000, 196, 824, CR, 19, rise(2)))
R = [("cmd", "node scripts/hello-firestore.mjs")] + [(k_, stamp(l).split(" Resolution note")[0]) for k_, l in rows("hello-noemu")[:1]] + [("dim", "(같은 줄이 20초 동안 7번 찍히고 끝나지 않아요)")]
t4, h4, c4, rows4 = termw(96, 560, 1728, R, 19, n=145)  # 19px 글꼴은 한 글자가 11.4px이라 145자까지 들어가요
o.append(f'<div{rise(3)}>' + t4 + '</div>')
xs = tx(96, rows4[1][1], "ECONNREFUSED 127.0.0.1:8080", 19, False) if "ECONNREFUSED" in rows4[1][1] else None
if xs:
    o.append(underline(3, xs, xs + mw("ECONNREFUSED 127.0.0.1:8080", 19), c4(1) + 13, ERRC, 4))
o.append(say(96, 560 + h4 + 30, 1728, "에뮬레이터 터미널에 All emulators ready가 떠 있는지 먼저 봐요. 개발자 도구의 Console에 Could not reach가 보이면 에뮬레이터가 꺼진 거예요.", BRW, 26, 4, 700))
W("er4", o, "에뮬레이터 터미널을 닫았거나 켜는 것을 잊은 채 개발 서버만 켜면 어떻게 될까요. 가게 소개 화면은 오류 없이 손님 한마디 목록만 비어 있어요. 12초를 기다려도 그대로예요. 웹 SDK는 연결이 안 되면 바로 실패하지 않고 오프라인으로 보고 계속 다시 시도하기 때문이에요. 원인은 개발자 도구의 Console에 있어요. 8080번 포트에 연결이 거부됐고, Could not reach Cloud Firestore backend라는 오류가 찍혀요. 터미널의 스크립트도 ECONNREFUSED 127.0.0.1:8080을 찍으며 다시 시도만 하고 끝나지 않아요. 이럴 때는 Ctrl+C로 멈추고, 에뮬레이터 터미널에 All emulators ready가 떠 있는지 먼저 봐요." + APP + TERM + " 스크립트는 timeout 20으로 20초 뒤에 멈췄어요. Console에서는 오류 줄만 옮겼고, 강의 준비 컴퓨터의 네트워크 때문에 사진 한 장을 못 받은 오류 줄은 뺐어요.")

o = [sec("er5")] + head(P5, "처음 요청을 보낸 뒤에 다른 주소로 다시 연결하면 오류가 나요")
tw_ = ed("e_twice", "scripts/hello-twice.mjs", 96, 196, 1100, 20, 8, 23, path="tools/variants/e_twice › scripts › hello-twice.mjs")
o.append(tw_.html())
o.append(tw_.tint(1, 1, 1, BRW, 0.24))
o.append(tw_.tint(2, 9, 2, BRW, 0.24))
o.append(tw_.tint(3, 12, 2, ERRC, 0.26))
R = [("cmd", "node scripts/hello-twice.mjs")] + err_rows("twice")
R = [(k_, l) for k_, l in R if "Host has been set" not in l]
t5, h5, c5, rows5 = termw(96, 196 + tw_.h + 24, 1728, R, 19, n=145)
o.append(f'<div{rise(2)}>' + t5 + '</div>')
i_fe = next(i for i, (k_, l) in enumerate(rows5) if l.startswith("[FirebaseError"))
o.append(tint(3, 112, c5(i_fe) - 14, 1696, 28 * 2 + 2, ERRC, 0.25, 4))
o.append(say(1240, 230, 584, "같은 주소로 한 번 더는 그냥 지나가요", BRW, 28, 2, 900))
o.append(say(1240, 330, 584, "localhost와 127.0.0.1은 같은 컴퓨터지만 SDK에는 다른 주소예요", ERRC, 28, 3, 900))
o.append(say(1240, 470, 584, "그래서 연결은 client.ts 한 곳에서만 해요", INK, 26, 3, 400))
W("er5", o, "에뮬레이터 연결은 Firestore에 첫 요청을 보내기 전에 해야 해요. 강의용으로 만든 hello-twice.mjs로 확인했어요. 10번째 줄에서 127.0.0.1로 연결하고 문서를 하나 썼어요. 그다음 같은 주소로 한 번 더 연결하면 SDK가 그냥 넘어가요. 13.5.1 버전은 설정이 같으면 아무 일도 하지 않아요. 그런데 다른 파일에서 localhost로 다시 연결하면 Firestore has already been started라는 오류가 나요. localhost와 127.0.0.1은 같은 컴퓨터를 가리키지만 SDK는 다른 설정으로 봐요. 이미 요청을 보낸 뒤라 설정을 바꿀 수 없다는 뜻이에요. 그래서 에뮬레이터 연결은 lib/firebase/client.ts 한 곳에서만 하고, 다른 파일은 거기서 export한 db를 불러 써요." + TERM + " 바꾼 파일은 tools/variants/e_twice에 있어요. SDK가 먼저 찍는 Host has been set 경고 줄은 뺐어요.")

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "매일 쓰는 순서: .env.local 한 줄과 터미널 두 개")
ENV = [f'<span style="color:#6A9955">{e("# 에뮬레이터 연습용 값이에요")}</span>'] + [env_line(*l.split("=", 1)) for l in RES["env_local_public"]]
cc, ch, cy = code_card(96, 196, 980, ENV, 22, "", title=".env.local", lang="ENV", path="next-cafe")
o.append(cc)
o.append(tint(1, 106, cy(5) - 17, 960, 34, BRW, 0.26, 4))
st = RES["emu"]["start"]
a_ = next(i for i, l in enumerate(st) if l.startswith("┌"))
R1 = [("cmd", "npx firebase emulators:start --project demo-next-cafe"), ("dim", "…")] + debox([("ok" if "ready" in l else "out", l) for l in st[a_:a_ + 4]])
t1, h1, c1 = term(96, 196 + ch + 30, 980, R1, 18, "터미널 1 · 에뮬레이터")
o.append(f'<div{rise(2)}>' + t1 + '</div>')
R2 = [("cmd", "npm run dev")] + [("ok" if l.startswith("✓") else "out", l) for l in RES["logs"]["dev-f117"][:4]]
t2, h2, c2 = term(1120, 196 + ch + 30, 704, R2, 18, "터미널 2 · 개발 서버")
o.append(f'<div{rise(3)}>' + t2 + '</div>')
STP = [("1", "에뮬레이터를 먼저 켜요", FB), ("2", "개발 서버를 켜요", NXS), ("3", "끌 때는 둘 다 Ctrl+C", GRAY)]
for k, (n, t_, c) in enumerate(STP):
    o.append(badge(1120, 220 + k * 96, n, c, 1 + k, 46))
    o.append(say(1186, 222 + k * 96, 640, t_, c, 28, 1 + k, 900))
W("rt1", o, "에뮬레이터로 연습하는 날의 순서예요. .env.local에는 연습용 값이 들어 있어요. 데모 프로젝트라 apiKey와 appId는 아무 글자나 넣어도 되고, projectId는 에뮬레이터를 켤 때 준 demo-next-cafe와 같아야 해요. 맨 아래 NEXT_PUBLIC_FIREBASE_EMULATOR=1이 있어야 client.ts가 에뮬레이터로 붙어요. 터미널을 두 개 열어요. 첫 번째 터미널에서 에뮬레이터를 켜고 All emulators ready를 기다려요. 두 번째 터미널에서 npm run dev로 개발 서버를 켜요. Environments 줄에 .env.local이 보이면 값을 읽은 거예요. 순서를 바꿔도 되지만 에뮬레이터가 늦게 뜨면 첫 화면의 목록이 비어 있을 수 있어요. 끝낼 때는 두 터미널 모두 Ctrl+C로 꺼요." + TERM + " .env.local은 Git에 올리지 않는 파일이라 강의 준비 컴퓨터의 파일에서 Firebase 줄만 옮겼어요. 개발 서버 출력의 포트는 3000으로 바꿔 적었어요. 에뮬레이터 표의 테두리 선은 뺐어요.")

o = [sec("rt2")] + head(P6, "에뮬레이터는 끄면 데이터가 사라져요. --export-on-exit로 남겨요")
R = ([("dim", "# 그냥 껐다 켠 뒤")] + [("cmd", "node scripts/hello-firestore.mjs")] + rows("hello-again"))
t1, h1, c1 = term(96, 196, 820, R, 20, "다시 켠 에뮬레이터")
o.append(t1)
o.append(say(96, 196 + h1 + 24, 820, "아까 쓴 문서는 없고 방금 쓴 하나만 있어요", ERRC, 28, None, 900))
kp1 = RES["emu"]["keep1"]
ex_l = [l for l in kp1 if "export" in l.lower() and ("Automatically" in l or "Export complete" in l)][:2]
kp2 = RES["emu"]["keep2"]
im_l = [l for l in kp2 if "Importing data" in l][:1]
R = ([("cmd", "npx firebase emulators:start --project demo-next-cafe --export-on-exit=./emulator-data"), ("dim", "… (Ctrl+C)")]
     + [(kind_of(l), l.replace("/home/claude/w/r117", "~/next-cafe")) for l in ex_l]
     + [("cmd", "npx firebase emulators:start --project demo-next-cafe --import=./emulator-data --export-on-exit")]
     + [(kind_of(l), l.replace("/home/claude/w/r117", "~/next-cafe")) for l in im_l]
     + [("cmd", 'node scripts/hello-firestore.mjs "아메리카노가 진해요"')] + rows("hello-keep2"))
t2, h2, c2, rows2 = termw(960, 196, 864, R, 17, "데이터를 남기는 에뮬레이터", rise(1))
o.append(t2)
o.append(tint(2, 976, c2(len(rows2) - 2) - 13, 832, 52, BRW, 0.24, 4))
o.append(say(960, 196 + h2 + 24, 864, "다음에 켤 때 그 폴더를 읽어서 문서가 둘이에요", BRW, 28, 2, 900))
R3 = [("cmd", "git status --short")] + rows("keep-status")
t3, h3, c3 = term(96, 196 + h1 + 110, 820, R3, 22)
o.append(f'<div{rise(3)}>' + t3 + '</div>')
o.append(say(96, 196 + h1 + 110 + h3 + 24, 820, "연습 데이터 폴더라 .gitignore에 emulator-data/를 더해요", INK, 26, 3, 400))
o.append(why("--export-on-exit: Ctrl+C로 끌 때 데이터를 폴더에 써 두고, --import로 다시 읽어요"))
W("rt2", o, "에뮬레이터는 데이터를 메모리에만 들고 있어요. Ctrl+C로 껐다 다시 켜고 스크립트를 돌리면 아까 쓴 문서는 사라지고 방금 쓴 하나만 남아요. 수업 중에 쓴 데이터를 다음 날에도 쓰고 싶으면 켤 때 --export-on-exit를 붙여요. Ctrl+C로 끌 때 데이터를 emulator-data 폴더에 써 둬요. 다음에는 --import로 그 폴더를 읽고, --export-on-exit도 같이 붙여서 끌 때 다시 저장해요. 오른쪽 아래처럼 전날 문서와 새 문서가 함께 보여요. 이 폴더는 연습 데이터라 git status에 새 폴더로 보여요. .gitignore에 emulator-data/를 한 줄 더해 올리지 않게 해요. 이 두 옵션은 npx firebase emulators:start --help에도 나와요." + TERM + " 폴더 경로의 강의 준비 컴퓨터 위치는 ~/next-cafe로 바꿔 적었어요. 중간 출력은 줄였어요.")

o = [sec("rt3")] + head(P6, "next-cafe에 붙일 순서: 1강에서 4강까지")
RM = [("1강", "오늘", "에뮬레이터와 손님 한마디", "lib/firebase/client.ts\nfirestore.rules", FB),
      ("2강", "Firestore", "메뉴를 Firestore로 옮겨요", "firebase-admin\nlib/firebase/admin.ts", DOC),
      ("3강", "Auth", "가입, 로그인, 내 주문", "세션 쿠키\n/my-orders", AUTHC),
      ("4강", "실시간", "주문 현황이 저절로 바뀌어요", "onSnapshot\n관리자 표시", BRW)]
for k, (n, t_, d, f, c) in enumerate(RM):
    x = 96 + k * 440
    o.append(f'<div{rise(k + 1) if k else ""} style="position:absolute;left:{x}px;top:250px;width:400px;height:540px;box-sizing:border-box;padding:30px;border-radius:18px;background:{"#FBF3EC" if k == 0 else "#FFFFFF"};border:{4 if k == 0 else 2}px solid {c if k == 0 else LINE}">'
             + p(f"font-size:60px;font-weight:900;color:{c}", n)
             + p(f"margin-top:4px;font-size:34px;font-weight:900;color:{INK}", e(t_))
             + p(f"margin-top:22px;font-size:27px;line-height:1.5;color:{SUB};word-break:keep-all", e(d))
             + p(f"position:absolute;left:30px;bottom:30px;font-family:{MONO};font-size:21px;line-height:1.6;color:{c};white-space:pre", e(f)) + '</div>')
    if k < 3:
        o.append(arrow(x + 404, 520, x + 436, 520, GRAY, k + 2 if k else None, 4, 12))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:24px;font-weight:700;color:{FB}", "지금 여기"))
o.append(caption(850, "메뉴 사진은 끝까지 public/images에 두고, 카드는 등록하지 않아요", 4, size=30, color=SUB))
W("rt3", o, "next-cafe에 Firebase를 붙이는 순서예요. 오늘 1강에서는 웹 SDK와 에뮬레이터를 준비하고, 가게 소개에 손님 한마디를 붙였어요. 2강에서는 서버에서 쓰는 firebase-admin과 lib/firebase/admin.ts를 만들고 메뉴를 Firestore로 옮겨요. 3강에서는 Authentication으로 가입과 로그인을 붙이고, 세션 쿠키로 서버가 누가 로그인했는지 알게 해서 내 주문만 보여 줘요. 4강에서는 onSnapshot으로 주문 현황이 새로 고침 없이 바뀌게 하고, 관리자 표시를 붙여 관리 화면을 사장님만 열게 해요. 메뉴 사진은 끝까지 public/images에 둬요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이런 장면이 보이면 여기를 봐요")
TR = [("no longer supports Java version before 25", "JDK가 25보다 낮아요", "JDK 25 이상, 새 터미널"),
      ("목록이 비어 있고 오류도 없어요", "에뮬레이터가 꺼져 있어요", "All emulators ready 확인"),
      ("PERMISSION_DENIED … 'create' @ L7", "규칙의 조건을 넘었어요", "글자 수, 필드 이름 확인"),
      ("false for 'list' @ L6", "테스트 모드 날짜가 지났어요", "컬렉션마다 규칙을 적어요"),
      ("Firestore has already been started", "다른 주소로 다시 연결했어요", "client.ts 한 곳에서만"),
      ("다시 켰더니 데이터가 없어요", "에뮬레이터는 메모리에만 둬요", "--export-on-exit, --import")]
rows_ = []
for a_, b_, c_ in TR:
    rows_.append(f'<div style="height:116px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-family:{MONO if a_[0].isascii() else SANS};font-size:{22 if a_[0].isascii() else 26}px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:520px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽에서 지금 보이는 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 둘은 에뮬레이터를 켤 때, 가운데 둘은 규칙에 막힐 때, 아래 둘은 연결과 데이터에 관한 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("모두가 같이 보는 데이터를 둬요", "Firestore", "컬렉션 · 문서 · addDoc · getDocs", DOC),
       ("내 컴퓨터에서 연습해요", "Emulator Suite", "emulators:start --project demo-…", FB),
       ("브라우저에 프로젝트를 알려 줘요", "firebaseConfig", "NEXT_PUBLIC_FIREBASE_… (비밀 아님)", BRW),
       ("누가 무엇을 쓸지 정해요", "보안 규칙", "firestore.rules · allow read, create", ERRC),
       ("카드 없이 끝까지 가요", "Spark 요금제", "Storage · Functions · App Hosting 빼고", GRAY),
       ("데이터를 다음 날에도 써요", "--export-on-exit", "--import=./emulator-data", FB)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:116px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:460px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{SANS if re.search('[가-힣]', code_) else MONO};font-size:{25 if re.search('[가-힣]', code_) else 22}px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 모두가 같이 보는 데이터는 Firestore의 컬렉션과 문서에 두고, addDoc으로 쓰고 getDocs로 읽어요. 연습은 demo-로 시작하는 프로젝트 ID로 에뮬레이터에서 해요. 브라우저에 프로젝트를 알려 주는 firebaseConfig는 비밀이 아니고, 누가 무엇을 쓸지는 보안 규칙이 정해요. 카드 없이 Spark 요금제로 끝까지 가고, Storage, Functions, App Hosting은 쓰지 않아요. 에뮬레이터 데이터를 다음 날에도 쓰려면 --export-on-exit와 --import를 붙여요. 다음 2강에서는 메뉴를 Firestore로 옮기고, 서버에서 Admin SDK를 써요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "Firebase 연습에서 챙길 것")
CA = [("설치", "npm install firebase\nnpm install -D firebase-tools"),
      ("에뮬레이터", "npx firebase emulators:start \\\n  --project demo-next-cafe"),
      ("첫 문서", "node scripts/hello-firestore.mjs"),
      (".env.local", "NEXT_PUBLIC_FIREBASE_API_KEY=…\nNEXT_PUBLIC_FIREBASE_PROJECT_ID=…\nNEXT_PUBLIC_FIREBASE_EMULATOR=1"),
      ("남기기", "--export-on-exit=./emulator-data\n--import=./emulator-data")]
CB = [("포트", "Firestore 8080 · Auth 9099\nEmulator UI 4000"),
      ("Java", "JDK 25 이상 (java -version)"),
      ("Spark", "Firestore 1 GiB · 하루 쓰기 2만, 읽기 5만\nAuth 월 5만 명 · Storage 안 돼요"),
      ("규칙", "적지 않은 일은 모두 막혀요\n테스트 모드는 날짜가 지나면 닫혀요"),
      ("다음", "2강 Firestore · 3강 Auth · 4강 실시간")]


def sheet(x, title, color, rows__, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for a_, b_ in rows__:
        hh = 50 + 30 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:170px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{SANS if re.search('[가-힣]', b_) else MONO};font-size:{22 if re.search('[가-힣]', b_) else 19}px;line-height:30px;color:{INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "명령과 값", FB, CA, 900)
o += sheet(1060, "기억할 것", DOC, CB, 764)
W("cheatsheet", o, "오늘 본 것을 한 장에 모았어요. 왼쪽은 설치 명령, 에뮬레이터 켜기, 첫 문서를 쓰는 스크립트, .env.local의 Firebase 줄, 데이터를 남기는 옵션이에요. 오른쪽은 포트, Java 버전, Spark 요금제의 한도, 규칙에서 기억할 두 가지, 다음 강의 순서예요. 실습하다 명령이 기억나지 않으면 이 장을 열어 봐요." + PRICE)

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", FB, "가장 작은 예제", "min1", "min4"), ("Search", DOC, "하나씩 보기", "p3prod", "p3rules"),
         ("Clock", NXS, "비교", "cmp1", "cmp4"), ("Warning", RED, "오류와 함정", "er1", "er5"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3prod"}
SECTIONS["p4"] = {"description": "비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "p3prod", "p3con1", "p3con2", "p3con3", "p3cl1", "p3cl2", "p3rv1", "p3rv2", "p3rules",
        "cmp1", "cmp2", "cmp3", "cmp4", "er1", "er2", "er3", "er4", "er5", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
PAGE = {sid: i + 1 for i, sid in enumerate(ORDER)}
page = PAGE
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.3;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 Next.js 19강 끝 모양의 카페 앱에 무엇이 더 필요한지와 Firebase 프로젝트의 큰 그림이에요. 2파트는 패키지를 설치하고 에뮬레이터를 켜서 스크립트로 첫 문서를 써요. 3파트는 이 과정에서 쓰는 제품, 콘솔에서 할 일, client.ts, 손님 한마디 컴포넌트, firestore.rules를 하나씩 봐요. 4파트는 표와 문서, Supabase와 Firebase, Spark와 Blaze, Storage를 비교하고, 5파트는 Java 버전, 규칙에 막히는 쓰기, 테스트 모드, 꺼진 에뮬레이터, 두 번 연결하기예요. 6파트는 매일 쓰는 순서, 에뮬레이터 데이터 남기기, 4강까지의 순서예요. 끝에는 막힐 때 보는 표, 정리, 한 장 요약이 있어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T07:00:00Z"}, "lists": "js", "title": "Firebase 소개와 요금제", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
