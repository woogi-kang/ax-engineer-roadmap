# Slides of deck 113. Run through gen.py, which defines the helpers.
def mw(s, fs):
    """Width of monospace text (JetBrains Mono advance is 0.6 em)."""
    return len(s) * fs * 0.6


P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 113</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">왜<br>Supabase인가</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">로그인, 주문 저장, 사진 올리기를<br>서버를 짓지 않고 붙일 곳을 만들어요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "손님이 보는 화면"), ("Next 서버", "#7FA6F2", "next-cafe · .env.local"), ("Supabase", "#B9A6F2", "Postgres · Auth · Storage")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 Supabase가 무엇이고 왜 쓰는지 알아보고, next-cafe에 이을 Supabase 프로젝트를 하나 만들어요. 99까지 next-cafe는 파이썬 서버의 menus.json을 읽어 메뉴를 보여 줬어요. 손님이 가입하고 로그인하고, 주문을 저장하고, 사장님이 메뉴 사진을 올리려면 서버 쪽에 만들 것이 많아요. Supabase는 그 서버 쪽을 한 프로젝트로 빌려줘요. 오늘은 코드를 바꾸지 않고, 프로젝트 주소와 키를 .env.local에 넣는 데까지 해요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "카페 앱에 로그인과 주문 저장을 붙이려면 무엇이 필요할까요")
o.append(nbox(96, 200, 520, 120, "next-cafe (99)", NXS, "메뉴는 파이썬 서버의 menus.json", fs=32))
o.append(p(f"position:absolute;left:660px;top:236px;font-size:30px;font-weight:700;color:{SUB}", "여기에 붙이고 싶은 것 세 가지"))
WISH = [("회원가입과 로그인", AUTHC, ["비밀번호를 안전하게 저장", "로그인 유지 (세션)", "가입 확인 메일"]),
        ("주문 저장", DATA, ["DB 서버 (34의 Postgres)", "주문을 받는 API (92처럼)"]),
        ("메뉴 사진 올리기", DATA, ["파일을 둘 서버", "사진 주소 관리"])]
for k, (wish, c, parts) in enumerate(WISH):
    y0 = 384 + k * 168
    grp = [chip(96, y0, e(wish), c, fs=30, mono=False)]
    grp.append(arrow(470, y0 + 32, 560, y0 + 32, GRAY, None, 4, 14))
    x = 590
    for j, part in enumerate(parts):
        grp.append(p(f"position:absolute;left:{x:.0f}px;top:{y0 + 4}px;padding:6px 16px;border-radius:10px;background:#FFFFFF;border:2px solid {LINE};font-size:26px;color:{INK};white-space:nowrap", e(part)))
        x += tw(part, 26) + 30 + 24
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">' + "".join(grp) + '</div>')
o.append(caption(890, f'그리고 이 서버들을 <span style="color:{ERRC}">24시간 켜 둘 컴퓨터</span>와 백업도 필요해요', 4))
W("why", o, "next-cafe는 지금 메뉴를 보여 주기만 해요. 손님이 가입하고 로그인하려면 비밀번호를 안전하게 저장하고, 로그인한 상태를 기억하고, 가입 확인 메일을 보내야 해요. 주문을 저장하려면 34에서 Docker로 켰던 Postgres 같은 DB 서버와, 92의 파이썬 서버처럼 주문을 받아 DB에 넣는 API가 있어야 해요. 메뉴 사진을 올리려면 파일을 둘 서버와 그 주소를 관리하는 코드가 필요해요. 그리고 이 서버들은 내 노트북을 덮어도 계속 켜져 있어야 하고, 데이터가 날아가지 않게 백업도 해야 해요. 하나하나는 배운 것이지만, 다 만들고 지키려면 카페 앱보다 일이 더 커져요.")

o = [sec("big")] + head(P1, "Supabase는 그 서버 쪽을 프로젝트 하나로 빌려줘요")
o.append(nbox(96, 440, 330, 190, "브라우저", BRW, "손님 화면", fs=34))
o.append(nbox(560, 440, 420, 190, "Next 서버", NXS, "next-cafe · .env.local", fs=34))
o.append(arrow(426, 535, 556, 535, BRW, None, 5, 18))
SX, SY0 = 1170, 220
o.append(f'<div id="sbbox"{rise(1)} style="position:absolute;left:{SX}px;top:{SY0}px;width:654px;height:640px;box-sizing:border-box;border-radius:20px;border:5px solid {SUPA};background:#F4F1FB">'
         + p(f"position:absolute;left:30px;top:22px;font-size:34px;font-weight:900;color:{SUPA}", "Supabase 프로젝트") + '</div>')
INNER = [("Postgres DB", DATA, "36~44의 SQL 그대로"), ("자동 API", SUPA, "표마다 주소가 생겨요"), ("Auth", AUTHC, "가입과 로그인"), ("Storage", DATA, "사진 같은 파일")]
for k, (t, c, sub) in enumerate(INNER):
    o.append(nbox(SX + 30 + (k % 2) * 302, SY0 + 100 + (k // 2) * 250, 284, 220, t, c, sub, 1, fs=32, subfs=21, attrs=DELAY(120 * k)))
o.append(arrow(980, 535, 1166, 535, DATA, 2, 6, 20))
o.append(chip(990, 450, "URL + 키", DATA, fade(2), fs=26))
o.append(svgpath("p-big", "M985,600 L1160,600"))
o.append(dot(1160, 600, "요청", DATA, PATH(3, "p-big", 1200), 20))
o.append(caption(900, "next-cafe는 프로젝트 주소(URL)와 키, 두 값만 알면 Supabase에 물을 수 있어요", 4))
W("big", o, "Supabase에서 프로젝트를 하나 만들면 그 안에 네 가지가 같이 켜져요. 36~44에서 배운 Postgres 데이터베이스, 표를 만들면 그 표를 읽고 쓰는 주소가 저절로 생기는 API, 가입과 로그인을 맡는 Auth, 사진 같은 파일을 두는 Storage예요. next-cafe의 Next 서버는 프로젝트 주소(URL)와 키, 이 두 값만 알면 Supabase에 메뉴를 달라고 하거나 주문을 저장할 수 있어요. 그래서 오늘 할 일은 프로젝트를 만들고 이 두 값을 next-cafe에 넣어 두는 것이에요. 실제로 메뉴를 받아 오는 코드는 114에서 써요.")

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "supabase.com에서 next-cafe 프로젝트를 만들어요")
STEPS = [("Start your project", "GitHub 계정으로 가입하고 들어가요"),
         ("New project", "이름은 next-cafe, 지역은 가까운 곳(서울)"),
         ("Database Password", "Generate로 만들고 따로 적어 둬요"),
         ("Create new project", "잠시 기다리면 프로젝트 화면이 열려요")]
for k, (a_, b_) in enumerate(STEPS):
    y0 = 220 + k * 170
    o.append(badge(96, y0, k + 1, SUPA, k + 1 if k else None))
    o.append(p(f"position:absolute;left:176px;top:{y0 - 2}px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(a_), fade(k + 1) if k else ""))
    o.append(p(f"position:absolute;left:176px;top:{y0 + 48}px;width:640px;font-size:26px;line-height:1.45;color:{SUB};word-break:keep-all", e(b_), fade(k + 1) if k else ""))
h_, hh = shot(900, 200, 924, 700, "cloud-new-project", "New project 화면: 이름 next-cafe, 비밀번호, 지역을 고르는 칸", "cloud")
o.append(h_)
o.append(why("데이터베이스 비밀번호는 나중에 다시 보여 주지 않아서 만들 때 적어 둬요"))
W("min1", o, "supabase.com에 들어가 Start your project를 눌러요. GitHub 계정으로 가입하면 따로 비밀번호를 만들 필요가 없어요. New project를 누르고 이름을 next-cafe로 적어요. 지역은 손님과 가까운 곳을 고르는데, 우리는 서울을 골라요. 데이터베이스 비밀번호는 Generate로 만들고 비밀번호 관리 앱이나 메모에 따로 적어 둬요. 이 비밀번호는 나중에 SQL 도구로 직접 붙을 때 쓰는데, 대시보드가 다시 보여 주지 않아요. Create new project를 누르고 잠시 기다리면 프로젝트 화면이 열려요. 가입과 프로젝트 만들기는 각자 계정에서 하는 일이라 이 덱에는 화면 캡처 자리만 두었어요." + PEND)

o = [sec("min2")] + head(P2, "프로젝트 주소와 키를 next-cafe의 .env.local에 붙여 넣어요")
h_, hh = shot(96, 200, 800, 560, "cloud-connect", "프로젝트 위쪽 Connect 창: Next.js용 .env.local 두 줄과 복사 버튼", "cloud")
o.append(h_)
o.append(note(96, 790, 800, "프로젝트 화면 위쪽의 <b>Connect</b>를 눌러 Next.js 안내에 나온 두 줄을 복사해요", INK, 28))
ENV = [env_line("NEXT_PUBLIC_SUPABASE_URL", "https://프로젝트ID.supabase.co"), env_line("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "sb_publishable_…")]
cc, ch, cy = code_card(960, 200, 864, ENV, 22, rise(1), path="next-cafe")
o.append(cc)
o.append(tag(1000, cy(1) + 62, "프로젝트 주소", NXS, 2, 26, lead=False))
o.append(tag(1300, cy(1) + 62, "브라우저에 보여도 되는 키 (publishable)", SUPA, 2, 26, lead=False))
EXP = [(0, "next-cafe", "open", None), (1, "app", "dir", None), (1, "components", "dir", None), (1, "data", "dir", None),
       (1, ".env.local", "file", SUPA, rise(3)), (1, ".gitignore", "file", None), (1, "package.json", "file", None)]
ex, ys, eh = explorer(960, 500, 420, EXP, 24, title="탐색기")
o.append(ex)
o.append(tag(1400, ys[4], "package.json과 같은 높이에 만들어요", SUPA, 3, 26))
o.append(why("NEXT_PUBLIC_으로 시작하는 이름이라야 브라우저로 가는 코드에서도 읽을 수 있어요"))
W("min2", o, "프로젝트 화면 위쪽에 있는 Connect를 누르면 앱 종류별로 붙이는 법이 나와요. Next.js를 고르면 .env.local에 넣을 두 줄이 보여요. 첫 줄은 프로젝트 주소이고, 둘째 줄은 publishable 키예요. publishable 키는 브라우저에 보여도 되도록 만든 키라서 이름이 NEXT_PUBLIC_으로 시작해요. VS Code에서 next-cafe 맨 위, package.json과 같은 높이에 .env.local 파일을 만들고 두 줄을 붙여 넣어요. 오른쪽 위 코드는 수강생이 붙여 넣을 모양이고, 프로젝트 ID와 키 값은 프로젝트마다 달라서 자리만 적었어요. 이 값을 쓰는 코드는 114에서 써요. 오늘은 넣어 두기만 해요." + PEND)

o = [sec("min3")] + head(P2, "git status로 .env.local이 커밋에 들어가지 않는지 봐요")
ls_rows = [("cmd", "ls -a")] + [("out", l) for l in STEP["ls_env"]["out"].split("\n")]
t1, h1, c1 = term(96, 200, 520, ls_rows, 20)
o.append(t1)
i_env = [r[1] for r in ls_rows].index(".env.local")
o.append(outline(1, 112, c1(i_env) - 17, mw(".env.local", 20) + 16, 34, SUPA, 4, 8))
o.append(tag(250, c1(i_env), "점으로 시작해 Finder에서는 숨어요", SUPA, 1, 22))
R = T("status_after", kind=lambda l: "ok" if "nothing to commit" in l else None) + [("out", "")] + T("check_ignore")
t2, h2, c2 = term(700, 200, 1124, R, 24)
o.append(t2)
o.append(underline(2, 724, 724 + mw("nothing to commit, working tree clean", 24), c2(2) + 16, BRW, 5))
o.append(tag(700, 200 + h2 + 50, "새 파일이 생겼는데도 커밋할 것이 없다고 해요", BRW, 2, 28, lead=False))
o.append(box(3, 718, c2(5) - 20, mw(".gitignore:34:.env*", 24) + 12, 40, SUPA, 4, 8))
o.append(tag(700, 200 + h2 + 110, ".gitignore 34번째 줄의 .env*가 이 파일을 막고 있어요", SUPA, 3, 28, lead=False))
o.append(why("git check-ignore -v 파일: 그 파일을 .gitignore의 몇 번째 줄이 막는지 알려 줘요"))
W("min3", o, "VS Code 터미널에서 ls -a를 치면 점으로 시작하는 숨은 파일까지 보여요. .env.local이 보이면 잘 만든 거예요. 이제 git status를 쳐요. 새 파일을 만들었는데도 nothing to commit, working tree clean이라고 나와요. git이 이 파일을 아예 모른 척하고 있다는 뜻이에요. 이유는 git check-ignore -v로 볼 수 있어요. create-next-app이 만든 .gitignore 34번째 줄의 .env*가 .env로 시작하는 모든 파일을 막고 있어요. 그래서 키를 넣은 파일이 GitHub에 올라가지 않아요. 여기서 git status에 .env.local이 보이면 5파트를 봐요. 강의 화면은 99까지 만든 파일을 커밋해 둔 상태에서 친 결과예요." + TERM)

o = [sec("min4")] + head(P2, "npm run dev가 .env.local을 읽었다고 알려 줘요")
R = dev_rows("dev_env")
t1, h1, c1 = term(96, 220, 1100, R, 26)
o.append(t1)
i_e = [r[1] for r in R].index("- Environments: .env.local")
o.append(outline(1, 112, c1(i_e) - 22, 520, 44, SUPA, 4, 8))
o.append(tag(1240, c1(i_e), "이 줄이 보이면 두 값을 읽었어요", SUPA, 1, 30, lead=False, attrs=""))
o.append(arrow(1236, c1(i_e), 650, c1(i_e), SUPA, 1, 4, 16))
o.append(note(1240, c1(i_e) + 50, 584, "값은 화면에 나오지 않아요. 값을 쓰는 코드는 114에서 써요", SUB, 26, fade(2)))
o.append(caption(220 + h1 + 50, ".env.local을 고친 뒤에는 Ctrl+C로 끄고 npm run dev를 다시 쳐요", 3))
W("min4", o, "npm run dev를 다시 켜면 Local 줄 아래에 Environments: .env.local 줄이 하나 더 나와요. Next.js가 .env.local을 찾아 두 값을 읽었다는 뜻이에요. 값 자체는 화면에 찍지 않아요. .env.local은 개발 서버를 켤 때 읽는 파일이라, 값을 바꿨다면 Ctrl+C로 끄고 다시 켜는 편이 확실해요. 수강생 화면에는 Local 아래에 Network 줄도 있어요. 강의용 출력은 다른 프로그램이 3000번을 쓰지 않게 따로 떼어 낸 환경에서 받아서 그 줄이 빠졌어요." + TERM)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3menu")] + head(P3, "Supabase가 내놓은 기능 중 이 과정에서 쓰는 것은 세 가지예요")
CROP = (0, 62, 560, 482)
S_ = 880 / (CROP[2] - CROP[0])
img, ih = shot(96, 200, 880, 660, "product-menu", "supabase.com Product 메뉴", "cloud", crop=CROP)
o.append(img)


def mrect(x0, y0, x1, y1):
    return 96 + x0 * S_, 200 + (y0 - CROP[1]) * S_, (x1 - x0) * S_, (y1 - y0) * S_


ITEMS = {"Database": (8, 98, 266, 146), "Authentication": (8, 154, 266, 202), "Storage": (8, 208, 266, 272),
         "Edge Functions": (8, 278, 266, 342), "Compute": (8, 348, 266, 410), "Realtime": (8, 418, 266, 480),
         "Vector": (276, 98, 540, 146), "Cron": (276, 152, 540, 216), "Queues": (276, 222, 540, 286)}
for k, n in enumerate(["Database", "Authentication", "Storage"]):
    o.append(outline(1, *mrect(*ITEMS[n]), "#B9A6F2", 4, 10))
for n in ["Edge Functions", "Realtime", "Vector", "Cron"]:
    o.append(outline(2, *mrect(*ITEMS[n]), "#9AA3B5", 3, 10, dash=True))
for n in ["Compute", "Queues"]:
    o.append(outline(3, *mrect(*ITEMS[n]), "#6A7180", 3, 10, dash=True))
GX = 1050
o.append(p(f"position:absolute;left:{GX}px;top:210px;font-size:30px;font-weight:900;color:{SUPA}", "114~116에서 직접 써요", fade(1)))
for k, (n, ch_, c) in enumerate([("Database", "114", DATA), ("Authentication", "115", AUTHC), ("Storage", "116", DATA)]):
    o.append(p(f"position:absolute;left:{GX}px;top:{268 + k * 56}px;font-family:{MONO};font-size:28px;font-weight:700;color:{c}", f"{ch_}  {n}", fade(1)))
o.append(p(f"position:absolute;left:{GX}px;top:470px;font-size:30px;font-weight:900;color:{SUB}", "쓰임만 알아 둬요", fade(2)))
o.append(p(f"position:absolute;left:{GX}px;top:526px;width:770px;font-family:{MONO};font-size:26px;line-height:1.6;color:{SUB}", "Edge Functions · Realtime · Vector · Cron", fade(2)))
o.append(p(f"position:absolute;left:{GX}px;top:620px;font-size:30px;font-weight:900;color:{GRAY}", "이름만 들어 둬요", fade(3)))
o.append(p(f"position:absolute;left:{GX}px;top:676px;font-family:{MONO};font-size:26px;color:{GRAY}", "Queues · Compute", fade(3)))
o.append(note(GX, 780, 770, "Features는 기능이 아니라 모든 기능을 모아 둔 페이지 링크예요", GRAY, 24, fade(3)))
W("p3menu", o, "supabase.com 위쪽의 Product 메뉴를 열면 기능이 아홉 개 보여요. 왼쪽 FEATURES 줄의 Database, Authentication, Storage가 이 과정에서 직접 써 볼 세 가지예요. 114에서 Database, 115에서 Authentication, 116에서 Storage를 next-cafe에 붙여요. Edge Functions, Realtime, Vector, Cron은 어떤 때 쓰는지만 알아 둬요. Queues와 Compute는 이름만 들어 둬요. Compute는 메뉴에도 PRIVATE ALPHA라고 붙어 있어서 아직 누구나 쓰는 기능이 아니에요. 맨 아래 Features는 전체 기능 페이지로 가는 링크예요." + MENU)

o = [sec("p3db")] + head(P3, "Database: 34에서 Docker로 켰던 Postgres를 그대로 줘요")
h_, hh = shot(96, 200, 1060, 640, "studio-table-editor", "Table Editor: 표를 엑셀처럼 보는 화면", "studio")
o.append(h_)
RX = 1230
o.append(chip(RX, 210, "Postgres", DATA, fs=30))
o.append(note(RX, 280, 594, "36~44에서 배운 SELECT, JOIN, 트랜잭션이 그대로 돌아가요", INK, 28, fade(1)))
o.append(p(f"position:absolute;left:{RX}px;top:430px;font-size:28px;font-weight:900;color:{SUPA}", "Table Editor", fade(2)))
o.append(note(RX, 476, 594, "표를 엑셀처럼 보고 칸을 눌러 고쳐요", SUB, 26, fade(2)))
o.append(p(f"position:absolute;left:{RX}px;top:580px;font-size:28px;font-weight:900;color:{SUPA}", "SQL Editor", fade(3)))
o.append(note(RX, 626, 594, "36의 SQL 문장을 그대로 적고 Run을 눌러요", SUB, 26, fade(3)))
o.append(card(RX, 720, 594, 120, p(f"font-family:{MONO};font-size:28px;line-height:1.45;color:{INK}", light("select * from menus;")), 3))
o.append(caption(890, "docker run도, 늘 켜 둘 컴퓨터도 필요 없어요. 표 만들기는 114에서 해요", 4))
W("p3db", o, "Database 메뉴의 데이터베이스는 34에서 docker run으로 켰던 Postgres와 같은 프로그램이에요. 그래서 36부터 44까지 배운 SELECT, JOIN, 트랜잭션이 그대로 돌아가요. 대시보드에서는 두 가지 화면으로 다뤄요. Table Editor는 표를 엑셀처럼 보고 칸을 눌러 고치는 화면이고, SQL Editor는 SQL 문장을 적고 Run을 누르는 화면이에요. 34와 다른 점은 컴퓨터를 켜 둘 필요가 없다는 것이에요. 데이터베이스는 Supabase 쪽에서 늘 켜져 있어요. menus 표를 만들고 메뉴 네 줄을 넣는 일은 114에서 해요. 오른쪽 아래 SQL은 114에서 칠 모양이에요." + PEND)

o = [sec("p3api")] + head(P3, "표마다 주소가 생겨요: 자동 API")
R = [("cmd", "source .env.local")] + T("curl_menus", kind=lambda l: "err")
t1, h1, c1 = term(96, 200, 1728, R, 22)
o.append(t1)
ux = 96 + 24 + 13.2 * 2
url = STEP["curl_menus"]["cmd"]
a0 = url.index("$NEXT"); a1 = url.index("/rest")
b0 = url.index("menus")
o.append(underline(1, ux + 13.2 * a0, ux + 13.2 * a1, c1(1) + 16, NXS, 5))
o.append(underline(1, ux + 13.2 * a1, ux + 13.2 * b0, c1(1) + 16, SUPA, 5))
o.append(underline(1, ux + 13.2 * b0, ux + 13.2 * (b0 + 5), c1(1) + 16, DATA, 5))
o.append(p(f"position:absolute;left:{ux + 13.2 * a0:.0f}px;top:{200 + h1 + 24}px;font-size:26px;font-weight:700;color:{NXS}", "프로젝트 주소", fade(1)))
o.append(p(f"position:absolute;left:{ux + 13.2 * a1 - 10:.0f}px;top:{200 + h1 + 24}px;font-size:26px;font-weight:700;color:{SUPA}", "자동 API 길", fade(1)))
o.append(p(f"position:absolute;left:{ux + 13.2 * b0 - 10:.0f}px;top:{200 + h1 + 64}px;font-size:26px;font-weight:700;color:{DATA}", "표 이름", fade(1)))
o.append(box(2, 112, c1(2) - 18, 1680, 38, ERRC, 4, 8))
o.append(caption(560, f'<span style="color:{ERRC}">PGRST205</span>: public.menus 표를 찾지 못했어요. 아직 표를 만들지 않았으니 맞는 답이에요', 2, size=30))
o.append(caption(660, "114에서 menus 표를 만들면 같은 주소가 메뉴 네 줄을 JSON으로 돌려줘요", 3, color=DATA, size=30))
o.append(why("source .env.local: 파일에 적힌 두 값을 지금 터미널의 변수로 읽어 와요"))
W("p3api", o, "Supabase는 표를 만들면 그 표를 읽고 쓰는 주소를 저절로 만들어 줘요. 주소는 프로젝트 주소 뒤에 /rest/v1/과 표 이름을 붙인 모양이에요. 92에서 파이썬 서버로 menus.json을 내주던 일을 서버 코드 없이 하는 셈이에요. 터미널에서 source .env.local로 두 값을 변수로 읽고 curl로 menus 주소를 불러 봤어요. 아직 menus 표가 없어서 PGRST205, 표를 찾지 못했다는 JSON이 와요. 주소와 키는 맞았다는 뜻이기도 해요. 114에서 표를 만들면 같은 주소가 메뉴 네 줄을 돌려줘요. 이 장의 curl은 따라 치지 않아도 돼요." + TERM + LOCAL + " source 줄은 bash와 zsh에서 같은 뜻인 . ./.env.local로 실행했어요.")

o = [sec("p3auth")] + head(P3, "Authentication: 가입과 로그인을 맡아요")
h_, hh = shot(96, 200, 1060, 540, "studio-auth-users", "Authentication의 Users 화면: 가입한 사람 목록", "studio")
o.append(h_)
RX = 1230
o.append(p(f"position:absolute;left:{RX}px;top:210px;font-size:30px;font-weight:900;color:{AUTHC}", "Supabase가 대신 해요"))
AU = ["비밀번호를 그대로 두지 않고 안전하게 저장", "로그인한 상태를 기억 (세션)", "가입 확인 메일 보내기", "GitHub, Google 계정으로 로그인"]
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:{RX}px;top:270px;width:594px;display:flex;flex-direction:column;gap:18px">'
         + "".join(p(f"font-size:27px;line-height:1.4;color:{INK};padding-left:22px;border-left:5px solid {AUTHC};word-break:keep-all", e(a)) for a in AU) + '</div>')
R = T("curl_auth", kind=lambda l: "ok")
t1, h1, c1 = term(96, 780, 1728, R, 20)
o.append(t1)
o.append(tag(1060, 780 + h1 + 32, "GoTrue: Supabase Auth 서버의 이름이에요", AUTHC, 2, 26, lead=False))
W("p3auth", o, "로그인을 직접 만들면 비밀번호를 그대로 저장하지 않게 바꿔 두는 일, 로그인한 상태를 기억하는 일, 가입 확인 메일을 보내는 일을 모두 짜야 해요. Supabase의 Authentication이 이 일을 맡아요. GitHub나 Google 계정으로 로그인하게 하는 것도 설정으로 켜요. 가입한 사람은 Users 화면에 쌓여요. 아래 터미널은 같은 프로젝트 주소의 /auth/v1/health에 물어본 결과예요. GoTrue라는 Auth 서버가 대답했어요. 가입과 로그인 화면은 115에서 만들어요." + TERM + LOCAL + PEND)

o = [sec("p3storage")] + head(P3, "Storage: 메뉴 사진 같은 파일을 버킷에 둬요")
h_, hh = shot(96, 200, 1060, 640, "studio-storage", "Storage 화면: 버킷 목록과 올린 파일", "studio")
o.append(h_)
RX = 1230
ST_ = [("버킷", "파일을 담는 큰 폴더예요", SUPA), ("공개 버킷", "주소만 알면 누구나 봐요. 메뉴 사진", BRW), ("비공개 버킷", "허락한 사람만 봐요. 주문 영수증", ERRC), ("무료 플랜", "모두 합쳐 1GB, 파일 하나 50MB까지", DATA)]
for k, (a_, b_, c) in enumerate(ST_):
    o.append(p(f"position:absolute;left:{RX}px;top:{210 + k * 150}px;font-size:30px;font-weight:900;color:{c}", e(a_), fade(k + 1) if k else ""))
    o.append(note(RX, 258 + k * 150, 594, e(b_), SUB, 26, fade(k + 1) if k else ""))
o.append(caption(890, "사진을 올리고 메뉴 카드에 띄우는 일은 116에서 해요", 4))
W("p3storage", o, "Storage는 사진 같은 파일을 두는 곳이에요. 파일은 버킷이라는 큰 폴더에 담아요. 버킷은 공개와 비공개로 나눠요. 메뉴 사진처럼 누구나 봐도 되는 파일은 공개 버킷에 두고 주소로 바로 띄워요. 주문 영수증처럼 본인만 봐야 하는 파일은 비공개 버킷에 두고 허락한 사람만 받게 해요. 무료 플랜은 모두 합쳐 1GB, 파일 하나는 50MB까지예요. 메뉴 사진 몇 장에는 충분해요. 사진을 올려 메뉴 카드에 띄우는 일은 116에서 해요." + PRICE + PEND)

o = [sec("p3etc")] + head(P3, "나머지 여섯은 언제 쓰는지만 알아 둬요")
ETC = [("Edge Functions", "Deploy code globally on the edge", "내 서버 코드 조각을 Supabase에서 돌려요", "결제가 끝났다는 알림을 받아 주문 표에 적기", "소개만"),
       ("Realtime", "Synchronize and broadcast events", "표가 바뀌면 열린 화면에 바로 알려요", "새 주문이 들어오면 주방 화면에 바로 뜨기", "소개만"),
       ("Vector", "AI toolkit to manage embeddings", "문장을 숫자 목록(임베딩)으로 저장하고 비슷한 것을 찾아요", "메뉴 설명으로 '달지 않은 음료' 찾기 (RAG 과정)", "소개만"),
       ("Cron", "Schedule and manage recurring Jobs", "정해진 시각마다 일을 시켜요", "매일 밤 품절 표시 되돌리기", "소개만"),
       ("Queues", "Durable Message Queues", "할 일을 줄 세워 하나씩 처리해요", "", "이름만"),
       ("Compute", "Sandboxes and backend services", "메뉴에 PRIVATE ALPHA로 붙어 있어요", "", "이름만")]
cards_ = []
for k, (n, en, ko, ex_, lv) in enumerate(ETC):
    x, y = 96 + (k % 3) * 586, 200 + (k // 3) * 360
    c = SUPA if lv == "소개만" else GRAY
    inner = (p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(n))
             + p(f"margin-top:6px;font-family:{MONO};font-size:18px;color:{GRAY}", e(en))
             + p(f"margin-top:18px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", e(ko))
             + (p(f"margin-top:14px;font-size:23px;line-height:1.45;color:{DATA};word-break:keep-all", "예: " + e(ex_)) if ex_ else "")
             + p(f"position:absolute;right:24px;top:24px;padding:2px 12px;border-radius:8px;background:{'#EDE8F8' if lv == '소개만' else '#ECEDF0'};font-size:20px;font-weight:700;color:{c}", lv))
    cards_.append(f'<div style="position:relative;left:0;top:0;width:556px;height:330px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">{inner}</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:200px;width:1728px;display:grid;grid-template-columns:556px 556px 556px;column-gap:30px;row-gap:30px">' + "".join(cards_) + '</div>')
W("p3etc", o, "나머지 기능은 언제 쓰는지만 알아 둬요. Edge Functions는 내 서버 코드 조각을 Supabase에서 돌리는 기능이에요. 결제 회사가 보내는 알림을 받아 주문 표에 적는 일에 써요. Realtime은 표가 바뀌면 열려 있는 화면에 바로 알려 줘서, 새 주문이 주방 화면에 새로고침 없이 뜨게 해요. Vector는 문장을 숫자 목록인 임베딩으로 저장하고 뜻이 비슷한 것을 찾는 기능이에요. 이 과정의 RAG 수업과 이어져요. Cron은 정해진 시각마다 일을 시켜요. Queues는 할 일을 줄 세워 하나씩 처리하는 기능이고, Compute는 메뉴에 PRIVATE ALPHA라고 붙어 있어 이름만 알아 둬요. 카드 위의 영어 한 줄은 Product 메뉴에 적힌 설명이에요.")

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "직접 만들 때와 Supabase를 쓸 때")
CM = [("데이터베이스", "Docker로 Postgres를 켜고 관리해요 (34)", "프로젝트를 만들면 Postgres가 켜져 있어요"),
      ("데이터 주소 (API)", "파이썬 서버 코드를 직접 짜요 (92)", "표마다 /rest/v1/표이름 주소가 생겨요"),
      ("로그인", "비밀번호 저장, 세션, 메일을 직접 짜요", "Authentication이 맡아요"),
      ("파일", "파일 서버와 저장 공간을 마련해요", "Storage 버킷에 올려요"),
      ("켜 두기", "내 컴퓨터나 빌린 서버를 늘 켜 둬요", "늘 켜져 있어요 (무료는 1주 쉬면 멈춰요)"),
      ("비용", "서버를 빌리는 돈이 매달 나가요", "무료 플랜으로 시작해요")]
rows_ = [f'<div style="height:64px;display:flex;flex-direction:row;align-items:center">'
         + p(f"width:340px;font-size:24px;font-weight:700;color:{GRAY}", "")
         + p(f"width:690px;font-size:26px;font-weight:900;color:{GRAY}", "직접 만들기")
         + p(f"flex:1;font-size:26px;font-weight:900;color:{SUPA}", "Supabase") + '</div>']
for a_, b_, c_ in CM:
    rows_.append(f'<div style="height:108px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:340px;font-size:28px;font-weight:700;color:{INK}", e(a_))
                 + p(f"width:690px;font-size:27px;color:{SUB};word-break:keep-all", e(b_))
                 + p(f"flex:1;font-size:27px;font-weight:700;color:{SUPA};word-break:keep-all", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("cmp1", o, "직접 만들 때와 비교해 봐요. 데이터베이스는 34처럼 Docker로 켜고 관리하는 대신 프로젝트를 만들면 이미 켜져 있어요. 데이터 주소는 92처럼 서버 코드를 짜는 대신 표마다 저절로 생겨요. 로그인과 파일도 Authentication과 Storage가 맡아요. 가장 큰 차이는 켜 두기예요. 직접 만들면 내 컴퓨터나 빌린 서버를 늘 켜 두고 관리해야 하는데, Supabase는 늘 켜져 있어요. 다만 무료 프로젝트는 1주일 동안 쓰지 않으면 멈춰요. 이건 5파트에서 다시 봐요.")

o = [sec("cmp2")] + head(P4, "publishable 키와 secret 키는 둘 곳이 달라요")
KR = [("생김새", "sb_publishable_…", "sb_secret_…"),
      ("넣는 곳", ".env.local, NEXT_PUBLIC_을 붙여서", "서버 코드에서만, NEXT_PUBLIC_ 없이"),
      ("브라우저에 보여도", "괜찮아요", "절대 안 돼요"),
      ("지켜 주는 것", "표마다 정한 규칙을 따라요 (RLS, 114)", "모든 규칙을 건너뛰어요"),
      ("이 강의에서", "Connect 창에서 복사해 넣었어요", "복사하지 않아요")]
for side, (title, c, x) in enumerate([("publishable 키", BRW, 96), ("secret 키", ERRC, 984)]):
    inner = p(f"font-size:36px;font-weight:900;color:{c}", title)
    for k, row in enumerate(KR):
        inner += (f'<div style="margin-top:{22 if k == 0 else 0}px;height:118px;display:flex;flex-direction:column;justify-content:center;border-top:2px solid {LINE}">'
                  + p(f"font-size:22px;font-weight:700;color:{GRAY}", e(row[0]))
                  + p(f"margin-top:6px;font-family:{MONO if k == 0 else SANS};font-size:28px;font-weight:{700 if k in (0, 2) else 400};color:{c if k in (0, 2) else INK};word-break:keep-all", e(row[1 + side])) + '</div>')
    o.append(card(x, 196, 840, 740, inner, side + 1 if side else None, c))
o.append(why("NEXT_PUBLIC_이 붙은 값은 브라우저로 가는 코드에 그대로 들어가요"))
W("cmp2", o, "Supabase 키는 두 종류예요. publishable 키는 sb_publishable_로 시작하고, 브라우저에 보여도 되도록 만든 키예요. 이 키로 들어온 요청은 표마다 정한 규칙을 따라요. 이 규칙을 RLS라고 부르는데 114에서 직접 켜요. secret 키는 sb_secret_로 시작하고, 모든 규칙을 건너뛰어요. 그래서 서버 코드에서만 쓰고 NEXT_PUBLIC_을 붙이면 안 돼요. NEXT_PUBLIC_이 붙은 값은 브라우저로 가는 코드에 그대로 들어가서 누구나 볼 수 있어요. 오늘은 publishable 키만 넣었고 secret 키는 복사하지 않아요. 예전에 만든 프로젝트에는 anon 키와 service_role 키가 보일 수 있는데, 각각 publishable 키와 secret 키 자리의 예전 이름이에요.")

o = [sec("cmp3")] + head(P4, "무료 플랜으로 이 과정 끝까지 가요")
FP = [("가격", "$0", "월 $25부터"),
      ("프로젝트", "2개까지", "첫 프로젝트 포함, 더 만들면 월 $10부터"),
      ("일시 중지", "1주일 동안 안 쓰면 멈춰요", "멈추지 않아요"),
      ("월간 사용자 (MAU)", "50,000명", "100,000명"),
      ("데이터베이스", "500MB", "디스크 8GB"),
      ("파일 저장", "1GB, 파일 하나 50MB", "100GB"),
      ("내보내는 데이터", "5GB", "250GB"),
      ("백업", "없어요", "매일, 7일 보관")]
rows_ = [f'<div style="height:60px;display:flex;flex-direction:row;align-items:center">'
         + p(f"width:400px;font-size:24px;color:{GRAY}", "supabase.com/pricing · 2026-12-14")
         + p(f"width:620px;font-size:28px;font-weight:900;color:{SUPA}", "Free")
         + p(f"flex:1;font-size:28px;font-weight:900;color:{GRAY}", "Pro") + '</div>']
for k, (a_, b_, c_) in enumerate(FP):
    hot = k in (1, 2)
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:400px;font-size:27px;font-weight:700;color:{INK}", e(a_))
                 + p(f"width:620px;font-size:27px;font-weight:{900 if hot else 400};color:{ERRC if hot else INK}", e(b_))
                 + p(f"flex:1;font-size:25px;color:{SUB}", e(c_)) + '</div>')
o.append(f'<div{WIPE(1)} style="position:absolute;left:96px;top:190px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(tint(2, 96, 190 + 60 + 84, 1728, 168, ERRC, 0.10, 8))
o.append(caption(940, "연습 프로젝트는 2개까지예요. 1주일 넘게 쉬면 Restore로 다시 켜요", 2, size=28))
W("cmp3", o, "supabase.com/pricing의 Free와 Pro를 나란히 놓았어요. Free는 돈이 들지 않고, 한 달 사용자 5만 명, 데이터베이스 500MB, 파일 1GB까지 써요. next-cafe 같은 연습 앱이나 사이드 프로젝트에는 넉넉해요. 기억할 것은 빨간 두 줄이에요. 무료 프로젝트는 2개까지만 만들 수 있고, 1주일 동안 요청이 없으면 일시 중지돼요. 멈춘 프로젝트는 대시보드에서 다시 켤 수 있어요. 무료 플랜에는 자동 백업이 없어서 중요한 데이터는 SQL로 내려받아 두는 습관이 좋아요. 이 표에 없는 Edge Functions 호출 50만 번, Realtime 동시 접속 200개, 로그 1일 보관도 무료 한도예요." + PRICE)

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "파일 이름의 점이 빠지면 Next도 git도 모른 척해요")
R1 = T("err_nodot_status", kind=lambda l: "err" if l.strip() == "env.local" else None)
t1, h1, c1 = term(96, 200, 1000, R1, 20, tid="t-nodot")
o.append(t1)
i_n = [r[1].strip() for r in R1].index("env.local")
o.append(box(1, 114 + mw(" " * 8, 20), c1(i_n) - 17, mw("env.local", 20) + 12, 34, ERRC, 4, 8))
o.append(tag(160 + mw(" " * 17, 20), c1(i_n), "점이 없어서 .env*에 걸리지 않아요", ERRC, 1, 24))
R2 = dev_rows("err_nodot_dev")
t2, h2, c2 = term(1140, 200, 684, R2, 20)
o.append(t2)
o.append(outline(2, 1158, c2(2) - 17, mw(R2[2][1], 20) + 16, 34, ERRC, 3, 8, dash=True))
o.append(tag(1150, 200 + h2 + 34, "Local 아래에 Environments 줄이 없어요", ERRC, 2, 26, lead=False))
o.append(caption(820, "이름을 고쳐요", 3, size=30))
o.append(chip(330, 816, "mv env.local .env.local", BRW, rise(3), fs=28))
o.append(note(96, 890, 1600, "VS Code 탐색기에서 이름을 바꿔도 돼요. 고친 뒤 git status에서 env.local이 사라지면 맞아요", SUB, 26, fade(3)))
W("er1", o, "자주 하는 실수는 파일 이름 앞의 점을 빠뜨리는 거예요. env.local은 .env로 시작하지 않아서 .gitignore의 .env* 줄에 걸리지 않아요. 그래서 git status의 Untracked files에 나타나요. 이대로 git add . 을 치면 키가 든 파일이 커밋돼요. Next.js도 이 파일을 읽지 않아서 npm run dev에 Environments 줄이 나오지 않아요. mv env.local .env.local로 이름을 고치거나 VS Code 탐색기에서 바꿔요. 다시 git status를 쳐서 env.local이 목록에서 사라지면 맞아요. 두 출력 모두 실제로 점을 뺀 파일을 만들어 받은 결과예요." + TERM)

o = [sec("er2")] + head(P5, ".gitignore에서 .env* 줄을 지우면 키가 커밋 목록에 올라와요")
R = T("err_noignore_status", kind=lambda l: "err" if l.strip() in (".env.local", "modified:   .gitignore") else None)
t1, h1, c1 = term(96, 200, 1040, R, 22, tid="t-noig")
o.append(t1)
i_m = [r[1].strip() for r in R].index(".env.local")
o.append(box(1, 114 + mw(" " * 8, 22), c1(i_m) - 18, mw(".env.local", 22) + 12, 36, ERRC, 4, 8))
o.append(shake(1, "t-noig"))
GI = [f'<span style="color:{SY["com"]}">{e(l)}</span>' if l.startswith("#") else f'<span style="color:{SY["str"]}">{e(l)}</span>' for l in ["# env files (can opt-in for committing if needed)", ".env*"]]
cc, ch, cy = code_card(1200, 200, 624, GI, 18, rise(2), title=".gitignore", lang="GIT")
o.append(cc)
o.append(tag(1200, 200 + ch + 40, "33, 34번째 줄이 있어야 해요", BRW, 2, 26, lead=False))
o.append(chip(1200, 200 + ch + 100, "git restore .gitignore", BRW, rise(3), fs=26))
o.append(note(1200, 200 + ch + 180, 624, "지운 줄을 커밋 전 모양으로 되돌려요", SUB, 26, fade(3)))
o.append(caption(880, f'이미 GitHub에 올렸다면 <span style="color:{ERRC}">대시보드에서 키를 새로 만들고</span> 옛 키는 지워요', 4, size=30))
W("er2", o, "누군가 .gitignore를 정리하다 .env* 줄을 지우면 git status에 .env.local이 Untracked files로 나와요. .gitignore가 바뀌었다는 줄도 같이 보여요. 이 상태로 git add . 을 치면 키가 커밋돼요. git restore .gitignore로 지운 줄을 되돌리고, 다시 git status를 쳐서 .env.local이 사라지는지 봐요. 이미 GitHub에 올렸다면 커밋을 지워도 기록이 남을 수 있어요. publishable 키는 보여도 되는 키지만, secret 키를 올렸다면 대시보드에서 새 키를 만들고 옛 키를 지워야 해요. 왼쪽 출력은 실제로 .env* 줄을 지운 복사본에서 받은 결과예요." + TERM)

o = [sec("er3")] + head(P5, "무료 프로젝트는 1주일 쉬면 멈춰요")
h_, hh = shot(96, 200, 1000, 620, "cloud-paused", "일시 중지된 프로젝트 화면과 다시 켜는 버튼", "cloud")
o.append(h_)
RX = 1160
ER3 = [("멈춘 프로젝트", "1주일 동안 요청이 없으면 일시 중지돼요. 데이터는 남아 있어요", ERRC),
       ("다시 켜기", "프로젝트 화면의 Restore를 누르고 기다려요", BRW),
       ("새 프로젝트가 안 만들어지면", "무료는 2개까지예요. 안 쓰는 연습 프로젝트를 지워요", DATA),
       ("백업 습관", "무료 플랜은 백업이 없어요. 중요한 표는 SQL로 내려받아 둬요", SUPA)]
for k, (a_, b_, c) in enumerate(ER3):
    o.append(p(f"position:absolute;left:{RX}px;top:{206 + k * 170}px;font-size:29px;font-weight:900;color:{c}", e(a_), fade(k + 1) if k else ""))
    o.append(note(RX, 252 + k * 170, 664, e(b_), SUB, 25, fade(k + 1) if k else ""))
W("er3", o, "무료 프로젝트는 1주일 동안 요청이 하나도 없으면 일시 중지돼요. 지워지는 것은 아니고 데이터는 그대로 있어요. 오랜만에 실습하러 왔는데 next-cafe가 Supabase에 닿지 않으면 먼저 대시보드를 열어 봐요. 프로젝트 화면의 Restore를 누르고 잠시 기다리면 다시 켜져요. 무료 계정은 프로젝트를 2개까지 만들 수 있어요. 새 프로젝트가 안 만들어지면 안 쓰는 연습 프로젝트를 지워 자리를 비워요. 무료 플랜에는 자동 백업이 없어서 중요한 표는 SQL로 내려받아 두는 습관을 들여요. 내려받는 법은 114에서 봐요." + PRICE + PEND)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "주말에 만드는 사이드 프로젝트에 잘 맞는 까닭 네 가지")
RS = [("Database", "SQL을 그대로 써요", "36~44에서 배운 SELECT, JOIN이 그대로 돌아가요. 새 문법을 배울 필요가 없어요", DATA),
      ("Code", "서버 코드 없이 시작해요", "표를 만들면 주소가 생기고, Auth를 켜면 로그인이 생겨요", SUPA),
      ("Star", "무료로 끝까지 해 봐요", "사용자 5만 명, 데이터베이스 500MB까지 무료예요 (2026-12-14)", BRW),
      ("Archive", "나중에 옮길 수 있어요", "오픈 소스이고 속은 Postgres라 SQL로 내려받아 다른 곳으로 옮겨요", AUTHC)]
cards_ = []
for k, (ic, t, d, c) in enumerate(RS):
    cards_.append(f'<div style="height:330px;box-sizing:border-box;padding:34px 36px;border-radius:18px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:column;gap:16px">'
                  f'<div style="display:flex;flex-direction:row;align-items:center;gap:18px"><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
                  + p(f"font-size:36px;font-weight:900;color:{c}", e(t)) + '</div>'
                  + p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", e(d)) + '</div>')
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:96px;top:200px;width:1728px;display:grid;grid-template-columns:849px 849px;gap:30px">' + "".join(cards_) + '</div>')
o.append(caption(920, "혼자 만들어 보는 동안에는 서버보다 앱에 시간을 써요", 2, size=30))
W("rt1", o, "Supabase가 사이드 프로젝트에 잘 맞는 까닭을 네 가지로 정리해요. 첫째, 이미 배운 SQL을 그대로 써요. 둘째, 서버 코드 없이 시작해요. 표를 만들면 주소가 생기고 Auth를 켜면 로그인이 생겨서, 주말 이틀을 서버 만드는 데 쓰지 않아도 돼요. 셋째, 무료 플랜으로 끝까지 해 볼 수 있어요. 넷째, 나중에 옮길 수 있어요. Supabase는 오픈 소스이고 속은 Postgres라서, 데이터를 SQL로 내려받아 직접 띄운 Postgres로 옮길 수 있어요. 한 회사의 방식에 묶이지 않는다는 뜻이에요." + PRICE)

o = [sec("rt2")] + head(P6, "next-cafe에 붙일 순서: 113에서 116까지")
RM = [("113", "오늘", "Supabase 프로젝트와 .env.local", ".env.local", SUPA),
      ("114", "Database", "menus 표를 만들고 menus.json 대신 Supabase에서 받아요", "lib/supabase/server.ts", DATA),
      ("115", "Auth", "손님이 가입하고 로그인해요", "가입, 로그인 화면", AUTHC),
      ("116", "Storage", "사장님이 메뉴 사진을 올려요", "메뉴 카드의 사진", DATA)]
for k, (n, t, d, f, c) in enumerate(RM):
    x = 96 + k * 440
    o.append(f'<div{rise(k + 1) if k else ""} style="position:absolute;left:{x}px;top:250px;width:400px;height:520px;box-sizing:border-box;padding:30px;border-radius:18px;background:{"#F4F1FB" if k == 0 else "#FFFFFF"};border:{4 if k == 0 else 2}px solid {c if k == 0 else LINE}">'
             + p(f"font-size:60px;font-weight:900;color:{c}", n)
             + p(f"margin-top:4px;font-size:34px;font-weight:900;color:{INK}", e(t))
             + p(f"margin-top:22px;font-size:27px;line-height:1.5;color:{SUB};word-break:keep-all", e(d))
             + p(f"position:absolute;left:30px;bottom:30px;font-family:{MONO};font-size:21px;color:{c}", e(f)) + '</div>')
    if k < 3:
        o.append(arrow(x + 404, 510, x + 436, 510, GRAY, k + 2 if k else None, 4, 12))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:24px;font-weight:700;color:{SUPA}", "지금 여기"))
o.append(caption(830, "오늘은 npm 패키지를 하나도 설치하지 않았어요. 연결 코드는 114에서 써요", 4, size=30))
W("rt2", o, "next-cafe에 Supabase를 붙이는 순서예요. 오늘 113에서는 프로젝트를 만들고 .env.local에 두 값을 넣었어요. 114에서는 menus 표를 만들고, 파이썬 서버의 menus.json 대신 Supabase에서 메뉴를 받아요. 이때 Supabase 패키지를 설치하고 lib/supabase/server.ts라는 연결 파일을 만들어요. 115에서는 손님이 가입하고 로그인하게 하고, 116에서는 사장님이 메뉴 사진을 올려 메뉴 카드에 띄워요. 오늘은 패키지를 하나도 설치하지 않았고 코드도 바꾸지 않았어요.")

o = [sec("rt3")] + head(P6, "팀원에게는 값 대신 이름만 담은 .env.example을 올려요")
R1 = T("ex_status", kind=lambda l: "ok" if "nothing" in l else None) + [("out", "")] + T("ex_check")
t1, h1, c1 = term(96, 200, 860, R1, 22)
o.append(t1)
o.append(box(1, 114, c1(5) - 18, mw(".gitignore:34:.env*", 22) + 10, 36, ERRC, 4, 8))
o.append(tag(96, 200 + h1 + 40, ".env*가 .env.example까지 막아서 올라가지 않아요", ERRC, 1, 26, lead=False))
R2 = T("ex_tail", kind=lambda l: "ok" if l.startswith("!") else None) + [("out", "")] + T("ex_status2", kind=lambda l: "ok" if l.strip() == ".env.example" else None)
t2, h2, c2 = term(1000, 200, 824, R2, 18)
o.append(f'<div{rise(2)}>' + t2 + '</div>')
o.append(box(3, 1018, c2(3) - 15, mw("!.env.example", 18) + 10, 30, BRW, 4, 8))
ex_i = [r[1].strip() for r in R2].index(".env.example")
o.append(box(3, 1018 + mw("        ", 18), c2(ex_i) - 15, mw(".env.example", 18) + 10, 30, BRW, 4, 8))
EX = [env_line("NEXT_PUBLIC_SUPABASE_URL", ""), env_line("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "")]
cc, ch, cy = code_card(96, 200 + h1 + 110, 860, EX, 22, rise(3), title=".env.example", path="값은 비워 둬요")
o.append(cc)
o.append(why("!.env.example: 위 줄이 막은 파일 가운데 이 파일만 다시 꺼내요"))
W("rt3", o, "팀으로 만들면 .env.local은 커밋하지 않으니, 어떤 이름의 값이 필요한지 팀원에게 알려 줄 방법이 있어야 해요. 흔히 값을 비운 .env.example을 만들어 올려요. 그런데 .env.example을 만들어도 git status가 깨끗해요. git check-ignore -v로 보면 34번째 줄의 .env*가 이 파일까지 막고 있어요. .gitignore 맨 끝에 !.env.example 한 줄을 더하면 이 파일만 다시 꺼내져서 Untracked files에 나타나요. 이제 git add로 올리면 돼요. 값은 메신저 같은 다른 길로 따로 전하고, 팀원은 .env.example을 복사해 .env.local을 만들고 값을 채워요." + TERM)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이런 장면이 보이면 여기를 봐요")
TR = [("git status에 .env.local이 보여요", ".gitignore에서 .env* 줄이 빠졌어요", "git restore .gitignore"),
      ("git status에 env.local이 보여요", "이름 앞의 점이 빠졌어요", "mv env.local .env.local"),
      ("npm run dev에 Environments 줄이 없어요", "파일 이름이나 자리가 달라요", "package.json 옆의 .env.local"),
      ("PGRST205 Could not find the table", "아직 그 표가 없어요", "114에서 표를 만들어요"),
      ("프로젝트가 멈춰 있어요", "무료 프로젝트를 1주일 안 썼어요", "대시보드에서 Restore"),
      ("새 프로젝트가 안 만들어져요", "무료 프로젝트 2개를 다 썼어요", "연습 프로젝트를 지워요"),
      (".env.example이 git status에 안 보여요", ".env*가 같이 막아요", "!.env.example 줄을 더해요")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:700px;font-size:26px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:540px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽에서 지금 보이는 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 셋은 2파트와 5파트에서, 가운데는 3파트에서, 아래 셋은 4파트부터 6파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("로그인, 저장, 사진이 필요해요", "Supabase 프로젝트", "supabase.com → New project", SUPA),
       ("next-cafe와 이어요", ".env.local 두 줄", "NEXT_PUBLIC_SUPABASE_URL=…", NXS),
       ("키가 커밋되지 않는지 봐요", "git status", "git check-ignore -v .env.local", BRW),
       ("값을 읽었는지 봐요", "npm run dev", "- Environments: .env.local", NXS),
       ("브라우저에 둬도 되는 키", "publishable 키", "sb_publishable_…", BRW),
       ("서버에만 두는 키", "secret 키", "sb_secret_… (오늘은 쓰지 않아요)", ERRC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:560px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:460px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 로그인, 주문 저장, 사진 올리기가 필요하면 Supabase 프로젝트를 만들어요. next-cafe와는 .env.local의 두 줄로 이어요. 키가 커밋되지 않는지는 git status와 git check-ignore -v로 봐요. 값을 읽었는지는 npm run dev의 Environments 줄로 봐요. 브라우저에 둬도 되는 키는 publishable 키이고, 모든 규칙을 건너뛰는 secret 키는 서버에만 둬요. 다음 114에서는 menus 표를 만들고 next-cafe가 Supabase에서 메뉴를 받게 해요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "Supabase 프로젝트를 이을 때 쓰는 것")
CA = [(".env.local", "NEXT_PUBLIC_SUPABASE_URL=https://프로젝트ID.supabase.co\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_…"),
      ("확인", "git status                       목록에 없어야 해요\ngit check-ignore -v .env.local   .gitignore:34:.env*\nnpm run dev                      - Environments: .env.local"),
      ("팀과 나누기", ".gitignore 끝에  !.env.example\n.env.example에는 이름만, 값은 비워요")]
CB = [("무료 플랜", "프로젝트 2개 · 1주일 안 쓰면 멈춤\nDB 500MB · 파일 1GB(하나 50MB)\n월간 사용자 5만 명 · 백업 없음"),
      ("키", "publishable  브라우저에 보여도 돼요\nsecret       서버에만, NEXT_PUBLIC_ 금지"),
      ("다음", "114 Database · 115 Auth · 116 Storage")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 60 + 31 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:170px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:31px;color:{INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "잇고 확인하기", SUPA, CA, 1000)
o += sheet(1150, "기억할 것", DATA, CB, 674)
W("cheatsheet", o, "오늘 쓴 것을 한 장에 모았어요. 왼쪽은 .env.local 두 줄과 확인하는 명령 세 개, 팀과 나누는 .env.example이에요. 오른쪽은 무료 플랜에서 기억할 한도, 두 키의 차이, 다음 강의 순서예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요." + PRICE)

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", SUPA, "가장 작은 예제", "min1", "min4"), ("Search", DATA, "하나씩 보기", "p3menu", "p3etc"),
         ("Clock", NXS, "비교", "cmp1", "cmp3"), ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3menu"}
SECTIONS["p4"] = {"description": "비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "big", "min1", "min2", "min3", "min4", "p3menu", "p3db", "p3api", "p3auth", "p3storage", "p3etc",
        "cmp1", "cmp2", "cmp3", "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 카페 앱에 로그인과 주문 저장을 붙일 때 만들 것들과 Supabase가 그 자리를 맡는 큰 그림이에요. 2파트는 프로젝트를 만들고 .env.local에 두 값을 넣은 뒤 git status와 npm run dev로 확인해요. 3파트는 Product 메뉴의 기능을 하나씩 봐요. 4파트는 직접 만들기, 두 키, 무료와 유료 플랜을 비교하고, 5파트는 자주 하는 실수 셋이에요. 6파트는 사이드 프로젝트에 맞는 까닭, 114~116 순서, 팀과 값 나누기예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "Supabase 1: 왜 Supabase인가", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
for name, what, kind in PENDING:
    print("pending shot:", name, "·", kind, "·", what)
