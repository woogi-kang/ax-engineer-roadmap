# Slides of 풀스택 코드 구조 4강, cover to part 3. Run through gen.py, which defines the helpers.

C0, C1 = F["coupons_c0.py"], F["coupons_c1.py"]
MENUS, SKILL = F["menus.py"], F["fastapi/SKILL.md"]
WORDS = int(out("look", 1)[0].split()[0])                      # wc -w SKILL.md
REFS = FACTS["refs"]
DESC = next(l for l in SKILL if l.startswith("description:"))[13:]
SITE = ".venv/…/fastapi/.agents/skills/fastapi"

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 풀스택 코드 구조 4강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.16;color:#F6F5F1">공식 스킬로<br>함께 만들기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">남이 쓴 스킬을 읽고 고르고,<br>우리 약속과 맞춰요</p>']
for k, (t_, s_, c_) in enumerate((("FastAPI 공식 스킬", "권하는 코드 모양", "#5FD3D9"), ("Next.js 공식 스킬", "고친 뒤 확인하는 순서", "#C4B2FF"), ("우리 스킬", "규칙은 order_rules.py에", "#7EE787"))):
    cov.append(f'<div{rise(k + 1)} style="position:absolute;left:{1060 + k * 50}px;top:{268 + k * 184}px;width:640px;height:156px;border-radius:0 20px 20px 0;background:#2A3142"><div style="position:absolute;left:0;top:0;width:12px;height:156px;background:{c_}"></div>'
               + p(f"position:absolute;left:52px;top:28px;font-size:36px;font-weight:900;line-height:1.35;color:{c_};white-space:nowrap", t_) + p("position:absolute;left:52px;top:84px;font-size:28px;line-height:1.4;color:#C9D2E3;white-space:nowrap", s_) + '</div>')
W("cover", cov, "프레임워크를 만드는 사람들이 직접 쓴 스킬을 깔아 써 보고, 우리 프로젝트의 약속과 맞추는 시간이에요. 스킬은 하네스 과목 3강에서 만들어 봤어요. 오늘은 남이 만든 것을 읽는 데서 시작해서, 지난 강의에서 정한 '규칙은 여기'를 우리 스킬로 옮기는 데까지 가요. 이 과목의 마지막 강의라서 끝에 네 강의를 한 장으로 묶어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: two voices
# =====================================================================================================================
P1 = "1. 스킬을 읽혔더니 말투가 둘이에요"
o = [sec("voices")] + head(P1, "쿠폰 기능을 맡겼더니 새 파일만 모양이 달라요")
n1, l1 = span(MENUS, "@router.get(\"/{menu_id}\")", 7)
n2, l2 = span(C1, "ConnDep", 11)
e1 = editor(96, 196, 1130, l1, "menus.py", 25, n1)
e2 = editor(96, e1.top + e1.h + 22, 1130, l2, "coupons.py", 25, n2, attrs=rise(1))
o += [e1.html(), e2.html()]
o.append(e1.boxw(2, 1, 'conn=Depends(get_conn, scope="function")', OURS))
o.append(e2.boxw(3, 0, "ConnDep", OFF)); o.append(e2.boxw(3, e2.find("conn: ConnDep"), "conn: ConnDep", OFF))
o.append(note_box(1270, 210, 554, b("우리가 쓰던 모양", OURS) + "<br>의존성을 기본값 자리에 적어요. 카페 API에 " + b(FACTS["style_counts"][0] + "번", OURS) + " 나와요", OURS, 2, 29))
o.append(note_box(1270, e2.top + 10, 554, b("새 파일의 모양", OFF) + "<br>타입 자리에 적고 이름을 붙여요. FastAPI 공식 스킬이 권하는 모양이에요", OFF, 3, 29))
o.append(note_box(1270, e2.top + 214, 554, "카페 코드에는 " + m("Annotated", OFF) + "가 없어요", OFF, 3, 29))
W("voices", o, "맞게 만든 코드인데 우리 코드와 말투가 달라요. 큰 모델을 쓰는 코딩 에이전트에게 FastAPI 공식 스킬을 읽힌 뒤 '쿠폰을 만들고 찾는 기능을 더해 줘요'라고 맡긴 기록이에요. 위가 원래 있던 menus.py, 아래가 새로 만든 coupons.py예요. 둘 다 데이터베이스 연결을 빌려 달라는 뜻이고 하는 일도 같아요. Annotated는 타입 옆에 덧붙일 말을 적는 파이썬 문법이에요. 2026년 12월 30일에 스킬을 읽힌 채로 두 번 맡겼고 두 번 다 이 모양이었어요.")

o = [sec("same")] + head(P1, "스킬 없이 만든 코드도, 읽히고 만든 코드도 테스트는 통과해요")
n3, l3 = span(C0, "def read_coupons", 4)
n4, l4 = span(C1, "def read_coupons", 3)
e1 = editor(96, 200, 760, l3, "coupons.py", 20, n3, folder="스킬 없이 만든 파일", min_fs=19)
e2 = editor(884, 200, 940, l4, "coupons.py", 20, n4, folder="스킬을 읽히고 만든 파일", min_fs=19)
o += [e1.html(), e2.html()]
yy = max(e1.top + e1.h, e2.top + e2.h) + 28
pas = [l.strip() for l in out("coupon", 0)]
for k, (x, i) in enumerate(((96, 0), (884, 1))):
    ls = out("coupon", i)
    t_ = T(x, yy, 760 if k == 0 else 940, [("cmd", cmd("coupon", i)), ("ok", ls[-1])], 26, "터미널", rise(1))
    o.append(t_.html())
yy = t_.top + t_.h + 44
o.append(note_box(96, yy, 720, b("맞고 틀림", GR) + "은 테스트가 봐요.<br>쿠폰을 만들고, 찾고, 손님을 막고, 같은 코드를 거절하는지 봤어요.", GR, 2, 31))
o.append(note_box(884, yy, 940, b("말투", OR) + "는 테스트가 못 봐요.<br>한 프로젝트에 두 가지가 섞이면, 다음 사람과 다음 에이전트는 어느 쪽을 따라야 할까요?", OR, 3, 31))
o.append(caption(yy + 220, "본보기가 둘이 됐어요. 정하지 않으면 앞으로 만드는 파일마다 달라져요", 4, size=38))
W("same", o, "둘 다 같은 테스트 네 개를 통과했어요. 왼쪽은 스킬 없이 맡긴 기록인데, 옆 파일들을 보고 우리 모양을 그대로 따랐어요. 오른쪽은 스킬을 읽힌 기록이에요. 에이전트에게는 코드만 쓰게 했고, 테스트는 세 벌을 모두 카페 API에 넣어 따로 돌렸어요. 스킬을 읽히는 순간 에이전트가 참고할 본보기가 둘이 돼요. 오늘의 질문은 스킬이 좋으냐 나쁘냐보다, 우리 약속과 부딪힐 때 누가 어떻게 정하느냐예요." + LINUX)

o = [sec("three")] + head(P1, "스킬은 세 번에 나눠 읽혀요. 앞의 것이 뒤의 것을 열어요")
total = sum(REFS.values())
ST = [("이름과 설명", "늘 들어가요", f"{len(DESC.split()) + 1}낱말", OR, 96, 470, 300), ("본문 SKILL.md", "쓸 때 들어가요", f"{WORDS}낱말", OFF, 650, 510, 440), ("참고 파일 9개", "본문이 가리킬 때만 열어요", f"{total:,}낱말", PUR, 1244, 580, 580)]
for k, (t_, s_, n_, c_, x, w_, h_) in enumerate(ST):
    y = 800 - h_
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:{y}px;width:{w_}px;height:{h_}px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:4px solid {c_};padding:28px 32px;display:flex;flex-direction:column;gap:10px">'
             + p(f"font-size:36px;font-weight:900;color:{c_}", t_) + p(f"font-size:28px;color:{SUB}", s_) + p(f"position:absolute;left:32px;bottom:30px;font-size:66px;font-weight:900;line-height:1.1;color:{INK}", n_) + '</div>')
o.append(arrow(576, 700, 640, 700, OR, 2, 6, 22)); o.append(arrow(1170, 700, 1234, 700, OFF, 3, 6, 22))
o.append(p(f"position:absolute;left:96px;top:196px;width:500px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "FastAPI 0.168.3에 들어 있는<br>공식 스킬을 세어 봤어요"))
o.append(caption(850, "코드를 나눈 까닭과 같아요. 규칙을 고칠 때 order_rules.py만 열듯이, 필요한 글만 열려요", 4, size=35))
W("three", o, f"스킬은 한 번에 다 들어가지 않아요. 처음에는 이름과 설명 {len(DESC.split()) + 1}낱말만 대화에 들어가요. 에이전트가 쓸 일이라고 판단하거나 우리가 이름으로 부르면 본문 {WORDS}낱말이 들어가고, 더 깊은 것은 본문이 가리킨 참고 파일을 그때 열어요. 참고 파일까지 다 합치면 본문만의 여섯 배가 넘어요. 이 스킬도 처음 나온 때에는 16KB짜리 한 파일이었는데 지금은 5KB쯤 되는 본문과 참고 파일로 나뉘었어요. 우리가 앞의 세 강의에서 코드를 나눈 까닭과 똑같아요.")

o = [sec("shapes")] + head(P1, "FastAPI는 지식을, Next.js는 일하는 순서를 담았어요")
R_ = [["담은 것", "권하는 코드 모양, 피할 옛 모양", "고친 뒤 확인하기, 옮기기, 빠르게 만들기의 순서"], ["개수", "1개", "7개"], ["있는 곳", "설치한 fastapi 패키지 안", "GitHub 레포의 skills 폴더"],
      ["버전", "패키지를 올리면 함께 바뀌어요", "깔 때의 커밋이 skills-lock.json에 적혀요"], ["깔기", m("uvx library-skills", OFF), m("npx skills add", PUR)]]
o.append(table(96, 196, 1728, [("", 260), ("FastAPI", 640), ("Next.js", 828)], R_, 31, 98, attrs=STAGGER(1, 110), colors={**{(r, 0): SUB for r in range(5)}}))
o.append(note_box(96, 812, 1728, "Next.js의 지식은 스킬이 아니라 " + m("node_modules/next/dist/docs", PUR) + "에 있어요. 개발 서버를 켜면 생기는 " + m("AGENTS.md", PUR) + "가 그 문서를 읽으라고 가리켜요.", PUR, 2, 31))
W("shapes", o, "이름은 같은 스킬인데 담은 것이 달라요. FastAPI 스킬은 '이렇게 쓰고 저렇게는 쓰지 말라'는 지식이에요. 그래서 코드를 쓸 때 열어요. Next.js 스킬은 '고친 다음에는 이 순서로 확인하라'는 일의 순서예요. 그래서 일을 할 때 열어요. Next.js의 지식은 설치한 패키지 안에 문서로 들어 있어요. 2강에서 npm run dev를 켰을 때 AGENTS.md가 저절로 생긴 것을 봤을 거예요. 남의 스킬을 만나면 지식인지 순서인지부터 가려 보세요.")

# =====================================================================================================================
# Part 2: the FastAPI skill
# =====================================================================================================================
P2 = "2. FastAPI 스킬 열어 보고 깔기"
o = [sec("already")] + head(P2, "FastAPI 스킬은 이미 내 컴퓨터에 있어요")
ls = out("look", 0)
rows = [("cmd", "ls .venv/lib/python3.15/site-packages/fastapi/.agents/skills/fastapi/*")]
rows += [("out", ".venv/…/skills/fastapi/SKILL.md"), ("out", " "), ("out", ".venv/…/skills/fastapi/references:")] + [("out", l) for l in ls[ls.index("dependencies.md"):]]
t1 = T(96, 196, 1080, rows, 25, "터미널 · cafe-layers", min_fs=20)
o.append(t1.html())
i_ = next(k for k, r in enumerate(t1.lines) if "SKILL.md" in r[1])
o.append(t1.box(1, i_, "SKILL.md", OFF))
o.append(note_box(1230, t1.ly(i_) - 20, 594, b("본문", OFF) + f"<br>{WORDS}낱말. 에이전트가 먼저 읽는 글이에요", OFF, 1, 29))
i2 = next(k for k, r in enumerate(t1.lines) if "references" in r[1])
o.append(note_box(1230, t1.ly(i2) + 60, 594, b("참고 파일", PUR) + "<br>의존성, 응답, 옛 코드 올리기처럼 주제마다 하나씩이에요", PUR, 2, 29))
o.append(note_box(1230, t1.ly(i2) + 250, 594, "Windows는 " + m(".venv/Lib/site-packages", SUB) + "로 시작해요", SUB, 2, 27))
o.append(caption(t1.top + t1.h + 40, "uv add fastapi를 할 때 함께 왔어요. 에이전트가 찾는 자리에 없었을 뿐이에요", 3, size=36))
o.append(why("패키지 안에 들어 있으면 내가 깐 버전과 설명이 늘 짝이 맞아요.", 4))
W("already", o, "새로 내려받을 것이 없어요. FastAPI는 0.133.1부터 패키지 안에 스킬을 넣어서 나와요. 우리가 쓰는 0.168.3에도 들어 있어요. 점으로 시작하는 .agents 폴더라 ls로는 잘 안 보였을 거예요. 화면은 경로가 길어서 앞부분을 점 세 개로 줄여 적었어요. 에이전트는 가상 환경 속까지 뒤지지 않으니, 정해진 자리에서 보이게 이어 줘야 해요. 그 전에 먼저 읽어요." + LINUX)

o = [sec("read")] + head(P2, "깔기 전에 사람이 먼저 읽어요. 첫 항목이 바로 그 말투예요")
def cut(s, n):
    return s if len(s) <= n else s[:n].rstrip() + "…"
a1 = next(l for l in SKILL if l.startswith("* Declare parameters")); a2 = next(l for l in SKILL if l.startswith("* Put shared logic")); a3 = next(l for l in SKILL if l.startswith("When upgrading"))
ln = lambda l: SKILL.index(l) + 1
ed = editor(96, 196, 1728, ["---", "name: fastapi", "description: Official FastAPI guidance for writing or upgrading applications, …", "---", "…", cut(a3, 104), "…", cut(a1, 104), "…", cut(a2, 104)], "SKILL.md", 25, lang="MD", folder="fastapi › .agents › skills › fastapi", min_fs=22,
            nums=[1, 2, 3, 4, None, ln(a3), None, ln(a1), None, ln(a2)])
o.append(ed.html())
o.append(ed.under(1, 2, "writing or upgrading applications", OR)); o.append(ed.under(2, 7, "Declare parameters with `typing.Annotated`", OFF)); o.append(ed.under(3, 9, "Define a reusable alias", OFF))
yy = ed.top + ed.h + 40
o.append(note_box(96, yy, 540, b("설명", OR) + "<br>FastAPI 앱을 만들거나 새 버전으로 올릴 때 열라는 말이에요", OR, 1, 28))
o.append(note_box(690, yy, 540, b("매개변수", OFF) + "<br>" + m("Annotated", OFF) + "로 적어요. 기본값 자리에는 파이썬 기본값만 둬요", OFF, 2, 28))
o.append(note_box(1284, yy, 540, b("의존성", OFF) + "<br>같이 쓰는 것에는 이름을 붙여요. 앞의 " + m("ConnDep", OFF) + "가 이 말을 따른 거예요", OFF, 3, 28))
o.append(caption(yy + 180, "이대로 깔면 새 코드는 이 모양이 돼요. 알고 까는 것과 모르고 까는 것은 달라요", 4, size=36))
W("read", o, "스킬은 마크다운 글이라 우리가 읽을 수 있어요. 맨 위 두 줄이 이름과 설명이고, 아래가 본문이에요. 본문에는 짧은 규칙이 줄줄이 적혀 있어요. 매개변수는 typing.Annotated로 적으라, 함께 쓰는 의존성에는 CurrentUserDep 같은 이름을 붙이라는 말이 있어요. 쿠폰 파일의 모양이 어디서 왔는지 여기서 알 수 있어요. 화면은 긴 줄을 점 세 개로 줄였어요. 영어가 어려우면, 공식 스킬은 에이전트에게 우리말로 옮겨 달라고 해도 좋아요. 처음 보는 사람이 올린 스킬은 에이전트에게 읽히기 전에 번역기로 먼저 봐요.")

o = [sec("safe")] + head(P2, "스킬은 에이전트의 손을 빌려 움직여요. 세 가지를 보고 깔아요")
Q3 = [["누가 썼나요?", "레포 주소가 공식 문서와 같은지 봐요", "fastapi 패키지 안, vercel/next.js"], ["무엇을 실행하라고 하나요?", "설치, 삭제, 배포 명령을 찾아요<br>" + m("allowed-tools", OR) + ", " + m("hooks", OR) + ", " + m("!`명령`", OR) + "도요", m("fastapi deploy", OR) + "<br>" + m("npm i -g agent-browser", OR)], ["무엇을 밖으로 보내나요?", "내용을 보내는 주소와 끄는 방법을 찾아요", "Next.js: 보고서를 사람이 눌러야 보내요<br>FastAPI: 배포는 코드를, OpenTelemetry는 기록을 보내요"]]
o.append(table(96, 200, 1728, [("볼 것", 420), ("이렇게 봐요", 560), ("두 공식 스킬에서 찾은 것", 748)], Q3, 30, 132, attrs=STAGGER(1, 130), colors={(r, 0): INK for r in range(3)}))
dl = next(l for l in out("add", 0) if "Done!" in l)
t1 = T(96, 724, 1728, [("warn", dl.strip())], 28, "npx skills add가 마지막에 적는 줄", fade(2))
o.append(t1.html()); o.append(t1.under(2, 0, "they run with full agent permissions", OR))
o.append(caption(900, "\"쓰기 전에 읽어요. 에이전트가 할 수 있는 일은 스킬도 할 수 있어요\"라는 말이에요", 3, size=34))
W("safe", o, "스킬은 글이지만 에이전트가 읽고 그대로 움직여요. 에이전트가 파일을 지울 수 있으면, 지우라고 적힌 스킬도 지울 수 있어요. 그래서 남의 코드를 설치할 때처럼 봐요. 두 공식 스킬에도 명령이 들어 있어요. FastAPI 스킬은 배포 명령을 소개하고, next-dev-loop는 브라우저 프로그램을 컴퓨터 전체에 까는 명령을 적으면서 먼저 사람에게 물으라고 해요. 모델이 고르지 않아도 도는 자리도 있어요. 본문의 !`명령` 줄은 모델이 글을 읽기 전에 실행되고, 맨 위의 allowed-tools는 그 도구를 묻지 않고 쓰게 열어 줘요. hooks를 적어 둔 스킬도 있어요. 모르는 사람이 올린 스킬이라면 이 자리부터 보고, 참고 파일과 함께 든 실행 파일도 열어 봐요.")

o = [sec("check")] + head(P2, "library-skills가 설치한 패키지에서 스킬을 찾아요")
ch = [l for l in out("check", 0) if l.strip()]
t1 = T(96, 196, 1728, [("cmd", cmd("check", 0))] + [("out" if "new" not in l else "ok", l) for l in ch], 25, "터미널 · cafe-layers", min_fs=20)
o.append(t1.html())
i_ = t1.find(" universal  fastapi ")
o.append(t1.box(1, i_, "fastapi       new", OFF))
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 540, m("uvx", INK) + "<br>깔지 않고 한 번 빌려 쓰는 uv 명령이에요", SUB, None, 29))
o.append(note_box(690, yy, 540, m("--check", INK) + "<br>보기만 해요. 파일을 만들지 않아요", SUB, 1, 29))
o.append(note_box(1284, yy, 540, m("new", OFF) + "<br>찾았지만 아직 안 이은 스킬이에요", OFF, 1, 29))
o.append(why("손으로 폴더를 찾아 복사하면 패키지를 올릴 때마다 다시 해야 해요.", 2))
W("check", o, "library-skills는 FastAPI를 만든 사람이 만든 도구예요. .venv와 node_modules를 훑어서 스킬이 들어 있는 패키지를 찾아 줘요. uvx로 치면 프로젝트에 아무것도 더하지 않고 한 번만 써요. 먼저 --check로 무엇이 있는지만 봐요. fastapi 말고 fastapicloud도 보이는데, FastAPI Cloud에 배포할 때 쓰는 스킬이라 오늘은 안 깔아요. 아직 0.0.23 버전이라 화면 모양은 바뀔 수 있어요." + LINUX)

o = [sec("install")] + head(P2, "필요한 것 하나만 골라서 이어요")
ins = [l for l in out("install", 0) if "Installed" in l or "Tip" in l]
t1 = T(96, 196, 1728, [("cmd", cmd("install", 0)), ("dim", "(찾은 스킬 표는 줄였어요)")] + [("ok", l.strip()) for l in ins if l.strip().startswith("Installed")], 28, "터미널 · cafe-layers")
o.append(t1.html())
yy = t1.top + t1.h + 46
OPT = [[m("--skill fastapi", OFF), "이 스킬 하나만 이어요. 안 적으면 어느 것을 깔지 물어요"], [m("--claude", OR), "Claude Code가 보는 " + m(".claude/skills", OR) + "에도 이어요"], [m("--yes", SUB), "확인 질문에 모두 예라고 답해요. 앞에서 읽어 봤으니 붙여요"]]
o.append(table(96, yy, 1728, [("옵션", 420), ("하는 일", 1308)], OPT, 31, 92, attrs=STAGGER(1, 120)))
o.append(why("설명 한 줄은 늘 대화에 들어가니, 안 쓰는 스킬까지 깔면 그만큼 자리를 차지해요.", 2))
W("install", o, "스킬을 두 자리에 이어 줬어요. .agents/skills는 여러 에이전트가 함께 쓰는 자리이고, .claude/skills는 Claude Code가 보는 자리예요. Claude Code 2.1.358에서 확인하니 .agents/skills에만 둔 스킬은 목록에 뜨지 않았어요. --claude를 빼먹으면 깔고도 못 써요. Codex처럼 다른 도구는 .agents/skills를 봐요. 가운데의 표는 줄였어요. 앞 장의 두 개에 typer 스킬이 더해져 나와요. FastAPI가 쓰는 다른 패키지까지 훑어서예요." + LINUX)

o = [sec("link")] + head(P2, "복사본이 아니라 바로 가기라서 패키지와 함께 바뀌어요")
t1 = T(96, 196, 1728, [("cmd", cmd("install", 1)), ("out", out("install", 1)[0])], 27, "터미널 · cafe-layers")
o.append(t1.html())
yy = 440
o.append(box3(96, yy, 560, 170, ".claude/skills/fastapi", "바로 가기(심볼릭 링크)", OR, 1, 33))
o.append(arrow(676, yy + 85, 876, yy + 85, OR, 1, 7, 26, dash=True))
o.append(box3(896, yy, 928, 170, "fastapi 패키지 안의 스킬", ".venv 속 진짜 파일", OFF, 1, 33))
mw = [x.split() for x in FACTS["mcp_words"]]
o.append(p(f"position:absolute;left:896px;top:{yy + 210}px;width:928px;font-size:29px;font-weight:700;color:{INK}", "스킬 글에 새 기능 " + m("app.mcp", OFF) + "가 몇 번 나올까요?", fade(2)))
for k, (v_, n_) in enumerate(mw):
    o.append(f'<div{rise(2)} style="position:absolute;left:{896 + k * 474}px;top:{yy + 270}px;width:454px;height:130px;box-sizing:border-box;border-radius:16px;background:{"#EEF1F6" if k == 0 else "#E2F3F4"};display:flex;flex-direction:row;align-items:center;justify-content:space-between;padding:0 32px">'
             + p(f"font-family:{MONO};font-size:29px;font-weight:700;color:{SUB if k == 0 else OFF}", v_) + p(f"font-size:54px;font-weight:900;color:{SUB if k == 0 else OFF}", n_ + "번") + '</div>')
o.append(note_box(96, yy + 214, 740, b("버전이 맞아요", OFF) + "<br>0.168.3을 쓰는 우리에게 0.169.0에서 나온 기능을 쓰라고 하지 않아요", OFF, 2, 30))
o.append(note_box(96, yy + 394, 740, "Windows에서 바로 가기를 못 만들면 " + m("--copy", OR) + "로 복사해요", OR, 3, 27))
W("link", o, "깔린 것은 바로 가기예요. readlink는 바로 가기가 어디를 가리키는지 보여 주는 명령이에요. 그래서 uv로 FastAPI를 올리면 스킬도 그 버전의 것으로 바뀌어요. app.mcp는 FastAPI 앱을 MCP 서버로 여는 기능인데 0.169.0에서 나왔어요. 0.168.3의 스킬에는 그 말이 한 번도 없고, 0.170.4의 스킬에는 네 번 나와요. 인터넷에서 최신 글을 읽은 에이전트가 우리 버전에 없는 기능을 쓰는 일을 줄여 줘요. Windows는 설정에 따라 바로 가기를 못 만들 수 있어요. 직접 돌려 보지는 못했고, 도구 설명에 --copy 옵션이 있어요.")

# =====================================================================================================================
# Part 3: what calling it changed
# =====================================================================================================================
P3 = "3. 불러 쓰면 무엇이 달라지나"
o = [sec("call")] + head(P3, "이름으로 부르면 본문까지 대화에 들어가요")
IN0, IN1 = SMALL["runs"][0]["input_tokens"], SMALL["runs"][1]["input_tokens"]
Q_ = "FastAPI로 메뉴 이름을 찾는 GET /menus/search 함수를 써 주세요. 쿼리 q는 없어도 되는 값이고, 있으면 한 글자 이상이어야 해요."
qa, qb = Q_.split(" 쿼리 ")
rows = [("cmd", "claude -p \"/fastapi " + qa), ("out", "    쿼리 " + qb), ("out", "    파일은 고치지 말고 코드만 답해 주세요.\" \\"), ("out", "    --model qwen3-4b-32k --tools Skill")]
t1 = T(96, 196, 1728, rows, 26, "터미널 · cafe-layers")
o.append(t1.html()); o.append(t1.box(1, 0, "/fastapi", OFF))
yy = t1.top + t1.h + 56
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:30px;font-weight:700;color:{INK}", "모델에게 들어간 양", fade(2)))
for k, (t_, v_, c_) in enumerate((("부르지 않고 물었을 때", IN0, "#9AA3B2"), ("/fastapi로 불렀을 때", IN1, OFF))):
    y = yy + 64 + k * 112
    o.append(p(f"position:absolute;left:96px;top:{y + 18}px;width:420px;font-size:30px;font-weight:700;color:{INK}", t_, fade(2)))
    o.append(f'<div{WIPE(2)} style="position:absolute;left:520px;top:{y}px;width:{v_ * 0.19:.0f}px;height:84px;border-radius:12px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{520 + v_ * 0.19 + 20:.0f}px;top:{y + 14}px;font-size:36px;font-weight:900;color:{INK if k == 0 else OFF};white-space:nowrap", f"{v_:,}토큰", fade(2)))
o.append(note_box(96, yy + 320, 1728, "늘어난 " + b(f"{IN1 - IN0:,}토큰", OFF) + "이 SKILL.md 본문이에요. 대화형으로 켠 Claude Code에서는 " + m("/fastapi", OFF) + "만 치고 이어서 부탁하면 돼요.", OFF, 3, 31))
W("call", o, f"부르기 전과 뒤에 모델에게 간 양을 견줘 본 거예요. 하네스 과목에서 한 것처럼 Claude Code를 Ollama의 로컬 모델에 이어 돌렸고, API 키는 쓰지 않았어요. 스킬을 깔아만 두고 물었을 때는 모델이 스스로 열지 않았어요. 이름을 불러 주니 본문이 들어가서 입력이 {IN1 - IN0:,}토큰 늘었어요. 그러니까 읽히는 데까지는 됐어요. 다음 장에서 정말 따랐는지 봐요. 명령은 화면에 맞춰 줄을 나눴어요.")

o = [sec("small")] + head(P3, "작은 모델은 세 번 다 읽고도 따르지 않았어요")
SM = [["1번째", m("q: Optional[str] = Query(None, min_length=1)", RED), "옛 모양"], ["2번째", m("q: str = Query(None, min_length=1)", RED), "옛 모양"], ["3번째", m("q: str = Query(None, min_length=1)", RED), "옛 모양"], ["스킬이 권한 것", m("q: Annotated[str | None, Query(min_length=1)] = None", OFF), "본문에 있던 예"]]
o.append(table(96, 200, 1728, [("", 280), ("모델이 쓴 매개변수", 1148), ("", 300)], SM, 30, 100, attrs=STAGGER(1, 140), colors={(3, 0): OFF, (3, 2): OFF, (0, 2): RED, (1, 2): RED, (2, 2): RED}))
o.append(note_box(96, 720, 820, b("본문은 들어갔어요", OFF) + "<br>토큰이 그만큼 늘었으니 못 읽은 게 아니에요. 배운 버릇이 읽은 글보다 셌어요", OFF, 2, 30))
o.append(note_box(1004, 720, 820, b("그래서 결과를 봐요", GR) + "<br>스킬을 깔았다는 것과 스킬대로 됐다는 것은 달라요. 확인은 테스트와 사람이 해요", GR, 3, 30))
W("small", o, "여러분 컴퓨터에서 도는 작은 모델(매개변수 40억 개)의 기록이에요. 스킬 본문에 거의 똑같은 예가 적혀 있었는데도 세 번 모두 오래된 모양으로 답했어요. 작은 모델은 학습할 때 많이 본 모양으로 돌아가려는 힘이 커요. 스킬이 소용없다는 뜻은 아니에요. 모델이 작으면 글로 부탁하는 것만으로는 모자란다는 뜻이에요. 세 번뿐이라 여러분이 돌리면 다른 답이 나올 수도 있어요. 2026년 12월 30일 기록이고, 코드 옆의 타입과 매개변수만 옮겼어요.")

o = [sec("big")] + head(P3, "큰 모델은 따랐지만, 스킬이 없어도 잘한 일이 있어요")
BG = [["쿠폰 기능 더하기", "스킬 없이 1번", b("우리 모양", OURS), "옆 파일들을 보고 맞췄어요"], ["", "스킬을 읽히고 2번", b("공식 모양", OFF), "2번 다 새 파일만 달라졌어요"],
      ["앱을 MCP 서버로 열기", "스킬 없이 2번", b("새 기능 app.mcp()", OFF), "패키지 속 스킬을 스스로 찾아 읽었어요"], ["", "스킬을 깔고 2번", b("새 기능 app.mcp()", OFF), "같은 답이에요"]]
o.append(table(96, 200, 1728, [("맡긴 일", 420), ("조건", 350), ("나온 모양", 400), ("눈에 띈 것", 558)], BG, 30, 112, attrs=STAGGER(1, 130)))
o.append(note_box(96, 800, 1728, "스킬은 모르던 것을 알려 줄 때 힘을 내요. 이미 아는 것, 스스로 찾을 수 있는 것에서는 차이가 없었고, " + b("우리 약속과 다른 것까지 따르게", OR) + " 만들기도 했어요.", OR, 2, 32))
W("big", o, "큰 모델을 쓰는 코딩 에이전트에게 두 가지 일을 맡긴 기록이에요. 쿠폰은 앞에서 본 장면이에요. 둘째는 카페 앱을 MCP 서버로 열어 달라는 부탁이었어요. 이 기능은 며칠 전에 나와서 모델이 배운 적이 없을 거라고 봤어요. 그런데 스킬을 안 깔아 준 두 번도 설치된 패키지를 뒤져 그 안의 스킬을 찾아 읽었어요. MCP 실험은 0.170.4로 했어요. 횟수가 한두 번씩이라 경향으로만 봐 주세요.")

o = [sec("vercel")] + head(P3, "깔아만 둔 스킬은 절반 넘게 열리지도 않았어요")
BV = [("문서 없이", 53, "#9AA3B2"), ("스킬을 깔기만", 53, "#9AA3B2"), ("스킬 + 쓰라고 적기", 79, OFF), ("AGENTS.md에 문서 목록", 100, GR)]
for k, (t_, v_, c_) in enumerate(BV):
    y = 214 + k * 118
    o.append(p(f"position:absolute;left:96px;top:{y + 18}px;width:440px;font-size:32px;font-weight:700;color:{INK};white-space:nowrap", t_))
    o.append(f'<div{WIPE(1)}{DELAY(k * 120)} style="position:absolute;left:560px;top:{y}px;width:{v_ * 11:.0f}px;height:86px;border-radius:12px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{560 + v_ * 11 + 20:.0f}px;top:{y + 12}px;font-size:42px;font-weight:900;color:{c_ if k > 1 else INK};white-space:nowrap", f"{v_}%", fade(1)))
o.append(note_box(96, 712, 820, b("이렇게 읽어요", OFF) + "<br>스킬만 깔았을 때 56%는 열지도 않았어요. 꼭 쓸 스킬은 이름으로 부르거나, 쓰라고 적어 둬요", OFF, 2, 29))
o.append(note_box(1004, 712, 820, b("조심해서 봐요", OR) + "<br>Next.js를 만드는 회사가 2026년 1월에 직접 쟀고, 모델이 아직 모르던 기능만 골랐어요", OR, 3, 29))
o.append(p(f"position:absolute;left:96px;top:922px;width:1728px;font-size:24px;color:{SUB}", "막대는 과제를 통과한 비율이에요. 출처: Vercel 블로그 “AGENTS.md outperforms skills in our agent evals”"))
W("vercel", o, "Vercel이 직접 잰 결과예요. 새로 나온 Next.js 기능을 쓰는 과제를 풀게 했더니, 스킬을 깔아 두기만 한 것은 아무것도 안 준 것과 같았어요. 절반 넘게 스킬을 열어 보지도 않았기 때문이에요. AGENTS.md에 쓰라고 적으니 79%가 됐고, 문서 목록을 AGENTS.md에 바로 둔 쪽은 모두 통과했어요. 회사가 스스로 잰 것이고 과제를 골라서 했으니 숫자보다 방향을 봐요. 우리 4B 모델도 스스로는 스킬을 열지 않았어요. 2026년 12월 30일에 읽은 글이에요.")
