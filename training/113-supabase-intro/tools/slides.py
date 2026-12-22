# Slides of deck 113. Run through gen.py, which defines the helpers.
def mw(s, fs):
    """Width of monospace text: JetBrains Mono advances 0.6 em, which Chromium rounds to whole pixels; Hangul about one em."""
    return sum(fs if '가' <= ch <= '힣' else round(fs * 0.6) for ch in s)


def pic(x, y, w, name, crop, what="", kind="studio"):
    """A capture cropped to crop (image px) and scaled to w. Returns (html, h, X, Y): X and Y map image px to slide px."""
    html_, h = shot(x, y, w, 0, name, what, kind, crop=crop)
    s = w / (crop[2] - crop[0])
    return html_, h, (lambda ix: x + (ix - crop[0]) * s), (lambda iy: y + (iy - crop[1]) * s)


def pbox(X, Y, x0, y0, x1, y1, pad=6):
    """Slide box (x, y, w, h) around an image-px rectangle of a capture."""
    return X(x0) - pad, Y(y0) - pad, X(x1) - X(x0) + 2 * pad, Y(y1) - Y(y0) + 2 * pad


def tx(term_x, s, sub, fs, cmd=True):
    """x where the substring sub starts in a term() row whose text is s."""
    return term_x + 24 + (mw("$ ", fs) if cmd else 0) + mw(s[:s.index(sub)], fs)


P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Supabase 1강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">Supabase 소개</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">Next.js 19강의 카페 앱에 같이 쓰는 저장소,<br>로그인, 사진을 붙일 곳을 만들어요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "손님 휴대폰, 주방 화면"), ("Next 서버", "#7FA6F2", "next-cafe (Next.js 19강)"), ("Supabase", "#B9A6F2", "Postgres · Auth · Storage")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 Supabase가 무엇이고 왜 쓰는지 알아보고, next-cafe에 이을 Supabase 프로젝트를 하나 만들어 둘러봐요. Next.js 19강까지 next-cafe는 메뉴와 주문을 data 폴더의 JSON 파일에 적었어요. 손님 휴대폰, 주방 화면, 사장님 노트북이 같은 주문을 보려면 모두가 닿는 저장소가 있어야 하고, 로그인과 사진 저장도 필요해요. Supabase는 그 서버 쪽을 프로젝트 하나로 빌려줘요. 오늘은 코드를 바꾸지 않아요. 2강부터 이 프로젝트에 next-cafe를 하나씩 이어요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "주문이 내 노트북의 파일 하나에 쌓여요")
h_, hh, X, Y = pic(96, 196, 1728, "app-orders", (0, 0, 2880, 580))
o.append(h_)
o.append(box(1, *pbox(X, Y, 80, 400, 2800, 530, 4), DATA, 5))
R = T("status_order")
t1, h1, c1 = term(96, 600, 1040, R, 22)
o.append(f'<div{rise(2)}>' + t1 + '</div>')
i_m = [r[1].strip() for r in R].index("modified:   data/orders.json")
o.append(box(2, tx(96, R[i_m][1], "modified", 22, False) - 8, c1(i_m) - 19, mw("modified:   data/orders.json", 22) + 16, 38, ERRC, 4))
o.append(p(f"position:absolute;left:1200px;top:640px;width:624px;font-size:30px;line-height:1.45;font-weight:900;color:{ERRC};word-break:keep-all", "주문 하나가 data/orders.json을 바꿨어요", fade(2)))
o.append(note(1200, 760, 624, "손님 휴대폰, 주방 태블릿, 사장님 노트북은 각자 다른 컴퓨터예요. 이 파일은 내 노트북 안에만 있어요.", INK, 28, fade(3)))
W("why", o, "Next.js 19강 끝 모양의 next-cafe를 켜고 메뉴에서 아메리카노 두 잔을 담아 하늘이라는 이름으로 주문했어요. 주문 현황 화면에 1번 주문이 떠요. 터미널에서 git status를 치면 data/orders.json이 바뀌었다고 나와요. 주문이 내 노트북의 파일 하나에 적힌 거예요. 혼자 연습할 때는 괜찮지만 진짜 가게에서는 손님 휴대폰, 주방 태블릿, 사장님 노트북이 같은 주문을 봐야 해요. 각자 다른 컴퓨터라서 이 파일을 볼 수 없어요. Vercel에 올려도 서버가 요청마다 새로 뜨기 때문에 파일에 적은 주문을 믿을 수 없어요. 모두가 닿는 곳에 저장소가 있어야 해요." + TERM + APP + " 수업 화면은 3000번 포트지만 강의 출력은 3113번 포트에서 받았어요.")

o = [sec("why2")] + head(P1, "관리 화면은 누구나 열고, 새 메뉴 사진은 모두 같아요")
h_, hh, X, Y = pic(96, 200, 820, "app-admin", (0, 0, 1500, 960))
o.append(h_)
o.append(ring(1, *pbox(X, Y, 596, 30, 684, 92, 2), ERRC, 5))
o.append(tag(980, 480, "로그인 없이 누구나 /admin을 열어요", ERRC, 1, 28, lead=False))
R = T("grep_newjpg")
t1, h1, c1 = term(916, 200, 908, R, 17)
o.append(f'<div{rise(2)}>' + t1 + '</div>')
xs = tx(916, R[1][1], '"/images/new.jpg"', 17, False)
o.append(underline(2, xs, xs + mw('"/images/new.jpg"', 17), c1(1) + 14, DATA, 5))
o.append(tag(980, 380, "메뉴를 더하면 사진은 늘 /images/new.jpg예요", DATA, 2, 28, lead=False))
NEED = [("같이 보는 저장소", DATA, "메뉴와 주문 · 2강, 3강"), ("로그인", AUTHC, "손님과 사장님 구분 · 3강"), ("사진 저장", DATA, "메뉴 사진, 영수증 · 4강")]
for k, (t, c, sub) in enumerate(NEED):
    o.append(nbox(96 + k * 594, 800, 540, 130, t, c, sub, 3, fs=32, attrs=DELAY(120 * k)))
W("why2", o, "같은 앱의 가게 관리 화면이에요. 위쪽 메뉴의 관리를 누르면 로그인 없이 누구나 메뉴를 더하고 품절을 바꿀 수 있어요. 메뉴를 더하는 코드를 grep으로 찾아보면 사진 주소가 /images/new.jpg 하나로 박혀 있어요. 사진을 올릴 곳이 없어서 새 메뉴는 모두 같은 그림이에요. 그래서 카페 앱에 더 필요한 것은 세 가지예요. 여러 사람이 같이 보는 메뉴와 주문 저장소, 손님과 사장님을 구분하는 로그인, 메뉴 사진과 영수증을 둘 파일 저장소예요. 2강에서 메뉴를, 3강에서 로그인과 주문을, 4강에서 사진을 붙여요." + TERM + APP)

o = [sec("big")] + head(P1, "Supabase 프로젝트 하나에 넷이 같이 들어 있어요")
o.append(nbox(96, 440, 300, 170, "브라우저", BRW, "손님 화면", fs=34))
o.append(arrow(400, 525, 474, 525, BRW, None, 5, 16))
o.append(nbox(480, 440, 380, 170, "Next 서버", NXS, "next-cafe", fs=34))
SX, SY0 = 1040, 200
o.append(f'<div id="sbbox"{rise(1)} style="position:absolute;left:{SX}px;top:{SY0}px;width:784px;height:720px;box-sizing:border-box;border-radius:20px;border:5px solid {SUPA};background:#F4F1FB">'
         + p(f"position:absolute;left:30px;top:22px;font-size:34px;font-weight:900;color:{SUPA}", "Supabase 프로젝트") + '</div>')
INNER = [("Postgres", DATA, "pg · DATABASE_URL · 2강"), ("Auth", AUTHC, "supabase-js · 3강"), ("Storage", DATA, "supabase-js · 4강")]
for k, (t, c, sub) in enumerate(INNER):
    o.append(nbox(SX + 30, SY0 + 100 + k * 190, 390, 160, t, c, sub, 2, fs=32, subfs=22, attrs=DELAY(140 * k)))
    o.append(arrow(864, 525, SX + 24, SY0 + 180 + k * 190, c, 2, 4, 16))
o.append(f'<div{rise(3)} style="position:absolute;left:{SX + 450}px;top:{SY0 + 100}px;width:304px;height:540px;box-sizing:border-box;border-radius:16px;border:4px dashed {GRAY};background:#FFFFFF;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:14px">'
         + p(f"font-size:32px;font-weight:900;color:{GRAY}", "Data API")
         + p(f"width:260px;font-size:22px;line-height:1.5;color:{SUB};text-align:center;word-break:keep-all", "표마다 주소가 생겨요")
         + p(f"width:260px;font-size:22px;line-height:1.5;font-weight:700;color:{ERRC};text-align:center;word-break:keep-all", "이 과정은<br>RLS로 닫아 둬요") + '</div>')
o.append(svgpath("p-big", "M864,525 L1000,427"))
o.append(dot(1000, 427, "SQL", DATA, PATH(4, "p-big", 1200), 20))
o.append(caption(950, "next-cafe는 셋을 써요. 표는 서버에서 pg로 읽고, 로그인과 사진은 supabase-js로 다뤄요", 4, size=28))
W("big", o, "Supabase에서 프로젝트를 하나 만들면 그 안에 네 가지가 같이 켜져요. SQL 1강부터 9강까지 배운 Postgres 데이터베이스, 가입과 로그인을 맡는 Auth, 사진 같은 파일을 두는 Storage, 그리고 표마다 주소가 저절로 생기는 Data API예요. next-cafe는 이 가운데 셋을 써요. 2강에서는 Next 서버가 pg 패키지로 Postgres에 바로 붙어요. 이때 DATABASE_URL이라는 연결 문자열이 필요해요. 3강의 로그인과 4강의 사진은 supabase-js가 프로젝트 주소와 publishable 키로 다뤄요. Data API는 켜져 있지만 표마다 RLS를 켜고 정책을 두지 않아서, 브라우저에서 표를 바로 읽지 못하게 막아 둬요. 표를 읽고 쓰는 일은 모두 서버 코드가 맡아요.")

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "supabase.com에서 next-cafe 프로젝트를 만들어요")
STEPS = [("Start your project", "supabase.com에서 GitHub 계정으로 가입해요"),
         ("New project", "프로젝트 이름은 next-cafe로 적어요"),
         ("Region", "손님과 가까운 서울 근처 지역을 골라요"),
         ("Database password", "Generate로 만들고 따로 적어 둬요"),
         ("Data access", "Grant API access to new tables automatically의 체크를 풀어요")]
for k, (a_, b_) in enumerate(STEPS):
    y0 = 212 + k * 146
    o.append(badge(96, y0, k + 1, SUPA, k + 1 if k else None))
    o.append(p(f"position:absolute;left:176px;top:{y0 - 2}px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(a_), fade(k + 1) if k else ""))
    o.append(p(f"position:absolute;left:176px;top:{y0 + 48}px;width:640px;font-size:26px;line-height:1.45;color:{SUB};word-break:keep-all", e(b_), fade(k + 1) if k else ""))
h_, hh = shot(900, 200, 924, 700, "cloud-new-project", "New project 화면: 이름 next-cafe, 데이터베이스 비밀번호, 지역을 고르는 칸", "cloud")
o.append(h_)
o.append(outline(5, 1408, 678, 300, 56, SUPA, 4, 8))
o.append(why("데이터베이스 비밀번호는 2강의 DATABASE_URL에 들어가요. 만들 때 따로 적어 둬요"))
W("min1", o, "supabase.com에 들어가 Start your project를 눌러요. GitHub 계정으로 가입하면 따로 비밀번호를 만들 필요가 없어요. New project를 누르고 이름을 next-cafe로 적어요. 지역은 손님과 가까운 곳을 고르는데, 우리는 서울 근처를 골라요. 데이터베이스 비밀번호는 Generate로 만들고 비밀번호 관리 앱이나 메모에 따로 적어 둬요. 2강에서 next-cafe 서버가 데이터베이스에 붙을 때 이 비밀번호를 연결 문자열에 넣어요. Create new project를 누르고 잠시 기다리면 프로젝트 화면이 열려요. 무료로 켜 둘 수 있는 프로젝트는 2개까지예요. 멈춰 둔 프로젝트는 세지 않아요. Data access 칸에서는 Grant API access to new tables automatically의 체크를 풀어요. 켜 두면 새 표를 만들 때마다 Data API로 읽고 쓸 권한이 저절로 붙어요. 이 과정은 표를 서버에서 pg로만 읽어서 필요 없고, 화면에도 끄기를 권한다고 적혀 있어요. 켜 둔 채 만든 프로젝트를 이미 쓰고 있어도 괜찮아요. 2강에서 표마다 RLS를 켜서 막아요. 오른쪽은 체크를 풀기 전의 클라우드 New project 화면이고(2026-12-15), 조직 이름은 가렸어요.")

o = [sec("min2")] + head(P2, "프로젝트를 열면 왼쪽 막대에 메뉴가 모여 있어요")
h_, hh, XS, YS = pic(96, 230, 110, "studio-home", (0, 100, 96, 566))
o.append(h_)
SIDE = [(144, "Home", "프로젝트 첫 화면", GRAY), (216, "Table Editor", "표를 엑셀처럼 봐요", DATA), (288, "SQL Editor", "SQL을 적고 돌려요", DATA),
        (386, "Database", "표, 역할, 설정", GRAY), (458, "Authentication", "가입한 사람들", AUTHC), (530, "Storage", "파일과 버킷", DATA)]
labs = []
for iy, name, sub, c in SIDE:
    y_ = YS(iy)
    labs.append(f'<div style="position:absolute;left:0;top:{y_ - 252:.0f}px;display:flex;flex-direction:row;align-items:baseline;gap:14px;white-space:nowrap">'
                + p(f"font-size:28px;font-weight:900;color:{c}", e(name)) + p(f"font-size:22px;color:{SUB}", e(sub)) + '</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:236px;top:230px;width:456px;height:560px">' + "".join(labs) + '</div>')
h_, hh, X, Y = pic(700, 230, 1124, "studio-home", (0, 0, 2880, 820))
o.append(h_)
o.append(ring(2, *pbox(X, Y, 432, 18, 610, 76, 2), SUPA, 5))
o.append(tag(700, 230 + hh + 50, "맨 위 Connect: 연결 문자열과 키가 여기 있어요", SUPA, 2, 28, lead=False))
o.append(box(3, *pbox(X, Y, 176, 530, 2800, 790, 4), SUPA, 4))
o.append(tag(700, 230 + hh + 110, "Get connected 칸은 같은 창으로 가는 바로가기예요", SUB, 3, 26, lead=False))
W("min2", o, "프로젝트가 열리면 왼쪽에 아이콘 막대가 있어요. 위에서부터 홈, Table Editor, SQL Editor, Database, Authentication, Storage 순서예요. Table Editor와 SQL Editor는 데이터베이스를 다루는 화면이고, Authentication은 가입한 사람들, Storage는 파일을 보는 곳이에요. 오늘은 이 화면들을 하나씩 열어 봐요. 화면 맨 위에는 Connect 단추가 있어요. next-cafe에 넣을 연결 문자열과 키는 이 창에서 찾아요. 홈의 Get connected 칸도 같은 창으로 가는 바로가기예요." + STUDIO)

o = [sec("min3")] + head(P2, "SQL Editor에서 첫 SQL을 돌려 봐요")
h_, hh, X, Y = pic(96, 200, 1300, "studio-sql-editor", (0, 0, 2880, 1300))
o.append(h_)
o.append(ring(1, *pbox(X, Y, 736, 276, 1236, 322, 4), BL, 5))
o.append(box(2, *pbox(X, Y, 612, 1136, 1808, 1262, 4), BRW, 5))
o.append(box(3, *pbox(X, Y, 2168, 210, 2398, 260, 4), DATA, 4))
RX = 1450
o.append(p(f"position:absolute;left:{RX}px;top:250px;width:374px;font-size:30px;font-weight:900;color:{BL}", "적고 Run을 눌러요", fade(1)))
o.append(note(RX, 300, 374, "SQL 1~8강에서 psql로 하던 일을 브라우저에서 해요", SUB, 24, fade(1)))
o.append(p(f"position:absolute;left:{RX}px;top:470px;width:374px;font-size:30px;font-weight:900;color:{DATA}", "Role postgres", fade(3)))
o.append(note(RX, 520, 374, "모든 표를 다루는 관리자 역할로 돌아요. 2강의 pg도 이 역할로 붙어요", SUB, 24, fade(3)))
o.append(p(f"position:absolute;left:{RX}px;top:690px;width:374px;font-size:30px;font-weight:900;color:{BRW}", "결과 한 줄", fade(2)))
o.append(note(RX, 740, 374, "postgres, PostgreSQL 17.12", SUB, 24, fade(2)))
o.append(why("select current_user, version(); 지금 붙은 역할 이름과 Postgres 버전을 물어요"))
W("min3", o, "왼쪽 막대에서 SQL Editor를 열고 select current_user, version(); 한 줄을 적은 뒤 Run을 눌러요. 아래 결과 칸에 한 줄이 나와요. current_user는 postgres이고, version은 PostgreSQL 17로 시작해요. 이 프로젝트의 데이터베이스가 SQL 9강까지 쓴 것과 같은 Postgres라는 뜻이에요. 위쪽의 Role postgres는 이 화면이 관리자 역할로 SQL을 돌린다는 표시예요. 2강에서 next-cafe 서버가 pg로 붙을 때도 같은 postgres 역할이라서, 표를 읽고 쓸 수 있는 사람을 서버 코드가 직접 가려야 해요. 클라우드 프로젝트는 버전 숫자가 다를 수 있어요." + STUDIO)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3table")] + head(P3, "Table Editor: 표를 엑셀처럼 보고 고쳐요")
h_, hh, X, Y = pic(96, 200, 1728, "studio-table-editor", (0, 0, 2880, 880))
o.append(h_)
o.append(box(1, *pbox(X, Y, 130, 462, 576, 600, 4), DATA, 5))
o.append(ring(2, *pbox(X, Y, 128, 296, 576, 346, 2), BL, 5))
o.append(tag(96, 790, "지금은 public에 표가 하나도 없어요", DATA, 1, 30, lead=False))
o.append(tag(96, 860, "2강에서 SQL Editor로 menus 표를 만들면 여기에 보여요", BL, 2, 30, lead=False))
W("p3table", o, "Table Editor는 표를 엑셀처럼 보고 칸을 눌러 고치는 화면이에요. 왼쪽 위의 schema public은 우리가 만들 표가 들어가는 칸이에요. 지금은 표가 하나도 없어서 No tables or views라고 나와요. New table로 표를 만들 수도 있지만, 이 과정은 SQL Editor에 CREATE TABLE을 붙여 넣는 방법을 써요. SQL 파일로 남겨 두면 다시 만들기 쉬워요. 2강에서 menus 표를 만들면 이 목록에 menus가 생기고, 눌러 보면 메뉴 네 줄이 보여요." + STUDIO)

o = [sec("p3auth")] + head(P3, "Authentication: 가입한 사람이 Users에 쌓여요")
h_, hh, X, Y = pic(96, 200, 1728, "studio-auth-users", (0, 0, 2880, 640))
o.append(h_)
o.append(ring(1, *pbox(X, Y, 1350, 450, 2140, 606, 2), AUTHC, 5))
R = T("curl_auth")
t1, h1, c1 = term(96, 640, 1728, R, 22)
o.append(f'<div{rise(2)}>' + t1 + '</div>')
xs = tx(96, R[1][1], '"GoTrue"', 22, False)
o.append(underline(2, xs, xs + mw('"GoTrue"', 22), c1(1) + 16, AUTHC, 5))
o.append(tag(96, 640 + h1 + 50, "Auth 서버가 프로젝트 주소의 /auth/v1에서 기다려요", AUTHC, 2, 28, lead=False))
o.append(tag(96, 640 + h1 + 110, "3강에서 a@example.com으로 가입하면 이 표에 한 줄이 생겨요", INK, 3, 28, lead=False))
W("p3auth", o, "로그인을 직접 만들면 비밀번호를 그대로 저장하지 않게 바꿔 두는 일, 로그인한 상태를 기억하는 일, 가입 확인 메일을 보내는 일을 모두 짜야 해요. Supabase의 Authentication이 이 일을 맡아요. 가입한 사람은 Users 화면에 한 줄씩 쌓이는데, 지금은 아무도 없어요. 아래 터미널은 프로젝트 주소의 /auth/v1/health에 물어본 결과예요. GoTrue라는 Auth 서버가 대답했어요. 3강에서 a@example.com 같은 예시 주소로 가입해 보면 이 표에 한 줄이 생기고, 주문 표에 그 사람의 아이디를 적어 내 주문만 보이게 해요." + TERM + LOCAL + STUDIO)

o = [sec("p3storage")] + head(P3, "Storage: 파일을 버킷에 담아요")
h_, hh, X, Y = pic(96, 200, 1728, "studio-storage", (0, 0, 2880, 880))
o.append(h_)
o.append(ring(1, *pbox(X, Y, 1636, 758, 1856, 812, 2), DATA, 5))
o.append(tag(X(1900), Y(785), "New bucket으로 버킷을 만들어요 (4강)", DATA, 1, 28))
BK = [("menu-images", "공개", "메뉴 사진. 주소만 알면 누구나 봐요", BRW), ("receipts", "비공개", "영수증. 올린 본인만 봐요", ERRC)]
for k, (n, kind, d, c) in enumerate(BK):
    x0 = 96 + k * 888
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{x0}px;top:{200 + hh + 40}px;width:840px;height:150px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:3px solid {c}">'
             + f'<div style="display:flex;flex-direction:row;align-items:baseline;gap:14px">' + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", n)
             + p(f"font-size:24px;font-weight:900;color:{c}", kind) + '</div>'
             + p(f"margin-top:12px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", e(d)) + '</div>')
o.append(caption(200 + hh + 230, "무료 플랜은 모두 합쳐 1GB, 파일 하나는 50MB까지예요", 4, color=SUB, size=26))
W("p3storage", o, "Storage는 사진 같은 파일을 두는 곳이에요. 파일은 버킷이라는 큰 폴더에 담아요. 지금은 버킷이 없어서 Create a file bucket 안내와 New bucket 단추만 보여요. 4강에서 버킷 두 개를 만들어요. menu-images는 공개 버킷이라 주소만 알면 누구나 사진을 봐요. 메뉴 카드에 띄울 사진에 맞아요. receipts는 비공개 버킷이라 올린 본인만 볼 수 있게 정책을 붙여요. 무료 플랜은 모두 합쳐 1GB, 파일 하나는 50MB까지예요. 메뉴 사진 몇 장에는 충분해요." + STUDIO + PRICE)

o = [sec("p3api")] + head(P3, "Data API: 표마다 주소가 생겨요")
R = T("curl_menus")
t1, h1, c1 = term(96, 200, 1728, R, 23)
o.append(t1)
cmd = R[0][1]
SEG = [("$URL", "프로젝트 주소", NXS), ("/rest/v1/", "Data API", SUPA), ("menus", "표 이름", DATA), ("$KEY", "publishable 키", BRW)]
cx = 96
for k, (sg, lab, c) in enumerate(SEG):
    x0 = tx(96, cmd, sg if sg != "menus" else "menus\"", 23)
    o.append(underline(1, x0, x0 + mw(sg, 23), c1(0) + 15, c, 5))
    w_ = mw(sg, 22) + tw(lab, 22) + 70
    o.append(f'<div{fade(1)}{DELAY(100 * k)} style="position:absolute;left:{cx:.0f}px;top:{200 + h1 + 30}px;padding:6px 16px;border-radius:10px;background:#FFFFFF;border:3px solid {c};white-space:nowrap;display:flex;flex-direction:row;gap:12px;align-items:baseline">'
             + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{c}", e(sg)) + p(f"font-size:22px;color:{INK}", e(lab)) + '</div>')
    cx += w_ + 24
xe = tx(96, R[1][1], '"PGRST205"', 23, False)
o.append(underline(2, xe, xe + mw('"PGRST205"', 23), c1(1) + 15, ERRC, 5))
xe2 = tx(96, R[1][1], "Could not find", 23, False)
o.append(underline(2, xe2, xe2 + mw("Could not find the table 'public.menus'", 23), c1(1) + 15, ERRC, 5))
o.append(tag(96, 200 + h1 + 130, "아직 menus 표가 없어요. 주소와 키는 통했어요", ERRC, 2, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:540px;font-size:26px;font-weight:700;color:{SUB}", "2강에서 menus 표를 만들고 RLS를 켠 뒤 같은 주소에 물으면 (표 권한이 있는 프로젝트)", fade(3)))
R2 = T("curl_pub")
t2, h2, c2 = term(96, 590, 1240, R2, 23)
o.append(f'<div{rise(3)}>' + t2 + '</div>')
o.append(box(3, 112, c2(1) - 20, mw("[]", 23) + 24, 40, BRW, 4))
o.append(note(1380, 610, 444, "빈 목록이에요. 권한은 있지만 정책이 없어서 보여 줄 줄이 없어요", INK, 26, fade(3)))
o.append(tag(96, 795, "표 권한(GRANT)부터 없으면 42501 permission denied for table menus 오류가 와요", ERRC, 4, 28, lead=False))
o.append(caption(850, "둘 다 정상이에요. 이 과정은 표를 Data API로 읽지 않고 서버에서 pg로 읽어요 (2강)", 5, size=28))
o.append(why("/rest/v1/표이름: 프로젝트 주소 뒤에 붙이면 그 표를 읽는 주소가 돼요"))
W("p3api", o, "Supabase에는 표마다 읽고 쓰는 주소가 있어요. 이것을 Data API라고 해요. 주소는 프로젝트 주소 뒤에 /rest/v1/과 표 이름을 붙인 모양이고, apikey 헤더에 키를 실어 보내요. curl로 menus 주소에 물어보면 PGRST205, menus 표를 찾지 못했다는 JSON이 와요. 아직 표가 없으니 맞는 대답이고, 주소와 키는 통했다는 뜻이에요. 아래는 2강에서 할 일을 미리 해 본 결과예요. Data API로 표를 읽으려면 먼저 그 역할에 표 권한, 곧 GRANT가 있어야 하고, 그다음 RLS 정책이 보여 줄 줄을 골라요. 화면은 새 표에 권한을 저절로 주는 로컬 프로젝트에서 받은 출력이라, RLS를 켜고 정책을 하나도 두지 않으니 빈 목록이 와요. 앞에서 Grant API access 칸의 체크를 푼 프로젝트라면 권한부터 없어서 42501, permission denied for table menus 오류가 와요. 어느 쪽이든 브라우저는 표를 읽지 못해요. 이 과정은 브라우저가 표를 바로 읽지 않게 이렇게 막아 두고, 표는 서버 코드가 pg로 읽어요. 이 장의 curl은 따라 치지 않아도 돼요." + TERM + LOCAL)

o = [sec("p3connect")] + head(P3, "Connect 창: 붙이는 방법이 탭으로 나뉘어요")
h_, hh, X, Y = pic(96, 196, 710, "studio-connect-framework", (1440, 0, 2880, 1560))
o.append(h_)
o.append(box(1, *pbox(X, Y, 1506, 248, 1770, 468, 2), NXS, 4))
o.append(box(1, *pbox(X, Y, 2140, 1440, 2816, 1520, 4), NXS, 4))
o.append(box(2, *pbox(X, Y, 2030, 248, 2294, 468, 2), DATA, 4))
CR = [("Framework · 3강", NXS, "Next.js를 고르면 .env.local에 넣을 두 줄이 나와요. 프로젝트 주소와 publishable 키예요. 설치 명령도 3강에서 따라 쳐요"),
      ("Direct · 2강", DATA, "Postgres에 바로 붙는 연결 문자열이에요. 클라우드에서는 여기서 Transaction pooler를 골라 DATABASE_URL에 넣어요"),
      ("Server · ORM · MCP", GRAY, "이 과정에서는 쓰지 않아요")]
for k, (t, c, d) in enumerate(CR):
    y0 = 240 + k * 230
    o.append(p(f"position:absolute;left:880px;top:{y0}px;font-size:32px;font-weight:900;color:{c}", e(t), fade(k + 1)))
    o.append(note(880, y0 + 56, 944, e(d), INK, 26, fade(k + 1)))
W("p3connect", o, "프로젝트 화면 맨 위의 Connect를 누르면 오른쪽에 창이 열려요. 위쪽 탭이 붙이는 방법을 나눠요. Framework 탭에서 Next.js와 App Router를 고르면 .env.local에 넣을 두 줄이 나와요. 프로젝트 주소와 publishable 키예요. 3강에서 supabase-js로 로그인을 붙일 때 이 두 값을 써요. Direct 탭은 Postgres에 바로 붙는 연결 문자열을 보여 줘요. 2강에서 next-cafe 서버가 pg로 붙을 때 이 문자열을 DATABASE_URL에 넣어요. 클라우드 프로젝트에서는 이 탭에서 Direct, Session pooler, Transaction pooler 중 하나를 고를 수 있는데, 우리는 Transaction pooler를 골라요. Server, ORM, MCP 탭은 이 과정에서 쓰지 않아요. 로컬 Studio에는 pooler를 고르는 칸이 없어서 그 화면은 클라우드에서 따로 찍어야 해요." + STUDIO)

o = [sec("p3url")] + head(P3, "연결 문자열 하나에 다섯 칸이 들어 있어요")
URLP = [("postgresql://", "#8B949E", None), ("postgres.[PROJECT-REF]", "#7EE787", ("사용자", BRW, 0)), (":", "#8B949E", None),
        ("[YOUR-DATABASE-PASSWORD]", "#FF7B72", ("비밀번호", ERRC, 1)), ("@", "#8B949E", None),
        ("aws-[INDEX]-[REGION].pooler.supabase.com", "#79C0FF", ("주소 (host)", BL, 0)), (":", "#8B949E", None),
        ("6543", "#E3B341", ("포트", OR, 1)), ("/", "#8B949E", None), ("postgres", "#D2A8FF", ("DB 이름", PUR, 0))]
FS = 23
o.append(f'<div style="position:absolute;left:96px;top:210px;width:1728px;height:100px;border-radius:16px;background:{TERM_BG}"></div>')
xx = 96 + 40
spans, labs = [], []
for k, (sg, col, lab) in enumerate(URLP):
    spans.append(f'<span style="color:{col}">{e(sg)}</span>')
    if lab:
        cxm = xx + mw(sg, FS) / 2
        ly = 350 if lab[2] == 0 else 420
        labs.append(f'<p{fade(1)}{DELAY(90 * k)} style="position:absolute;left:{cxm:.0f}px;top:{ly}px;transform:translateX(-50%);font-size:26px;font-weight:900;color:{lab[1]};white-space:nowrap">{e(lab[0])}</p>')
        labs.append(underline(1, xx, xx + mw(sg, FS), 292, col, 4))
    xx += mw(sg, FS)
o.append(f'<p style="position:absolute;left:136px;top:244px;font-family:{MONO};font-size:{FS}px;white-space:pre;color:#C9D1D9">' + "".join(spans) + '</p>')
o += labs
o.append(p(f"position:absolute;left:96px;top:540px;font-size:28px;font-weight:700;color:{SUB}", "SQL 9강에서 psycopg에 넘긴 DSN도 같은 다섯 칸이었어요", fade(2)))
DSN = [("host", "localhost", BL), ("port", "5432", OR), ("dbname", "shop_demo", PUR), ("user", "postgres", BRW), ("password", "••••", ERRC)]
dsn = " ".join(f'<span{MARK(3)} style="color:{c};font-weight:700">{k}</span>=<span>{e(v)}</span>' for k, v, c in DSN)
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:600px;width:1728px;height:96px;box-sizing:border-box;padding:0 40px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;align-items:center">'
         + f'<p style="font-family:{MONO};font-size:26px;color:{INK};white-space:pre">DSN = "{dsn}"</p></div>')
o.append(caption(760, "Connect 창의 문자열을 복사해 비밀번호 자리만 내 비밀번호로 바꿔요", 4, size=30))
o.append(why("postgresql://사용자:비밀번호@주소:포트/DB이름: 데이터베이스에 붙는 정보를 한 줄에 담는 모양이에요"))
W("p3url", o, "Connect 창에서 고를 Transaction pooler 문자열을 칸으로 나눠 봤어요. postgresql:// 뒤에 사용자 이름, 콜론, 비밀번호, @ 뒤에 서버 주소, 콜론 뒤에 포트, 슬래시 뒤에 데이터베이스 이름이 와요. 사용자 이름은 postgres 뒤에 점과 프로젝트 아이디가 붙은 모양이에요. 주소는 지역마다 다른 pooler 주소이고, 포트는 6543이에요. SQL 9강에서 psycopg.connect에 넘긴 DSN도 host, port, dbname, user, password 다섯 칸이었어요. 모양만 한 줄 주소로 바뀌었어요. 대괄호 자리는 프로젝트마다 다른 값이라 Connect 창에서 그대로 복사하고, 비밀번호 자리만 프로젝트를 만들 때 적어 둔 비밀번호로 바꿔요. 이 모양은 Supabase 문서(2026-12-14)의 Transaction pooler 예시를 옮긴 거예요. SQL 9강의 비밀번호 칸은 가렸어요.")

o = [sec("p3keys")] + head(P3, "API Keys: 키는 두 종류이고 둘 곳이 달라요")
h_, hh, X, Y = pic(96, 200, 1000, "studio-api-keys", (680, 640, 2100, 1600))
o.append(h_)
o.append(box(1, *pbox(X, Y, 1172, 940, 1852, 992, 4), BRW, 4))
o.append(box(2, *pbox(X, Y, 1172, 1490, 1852, 1542, 4), ERRC, 4))
KY = [("publishable", BRW, "sb_publishable_로 시작해요", "브라우저에 보여도 돼요. 3강에서 NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY로 넣어요", 230),
      ("secret", ERRC, "sb_secret_로 시작해요", "모든 규칙을 건너뛰어요. 서버 전용이고 이 과정에서는 쓰지 않아요", 600)]
for k, (t, c, a_, b_, y0) in enumerate(KY):
    o.append(p(f"position:absolute;left:1160px;top:{y0}px;font-family:{MONO};font-size:38px;font-weight:700;color:{c}", t, fade(k + 1)))
    o.append(p(f"position:absolute;left:1160px;top:{y0 + 64}px;font-family:{MONO};font-size:22px;color:{SUB}", e(a_), fade(k + 1)))
    o.append(note(1160, y0 + 110, 664, e(b_), INK, 26, fade(k + 1)))
o.append(why("NEXT_PUBLIC_이 붙은 값은 브라우저로 가요. secret 키에는 절대 붙이지 않아요"))
W("p3keys", o, "왼쪽 막대 아래의 설정에서 API Keys를 열면 키가 두 종류 보여요. publishable 키는 sb_publishable_로 시작해요. 화면 설명대로 표마다 RLS를 켜 두면 브라우저에 보여도 되는 키예요. 3강에서 NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY라는 이름으로 넣어 로그인에 써요. secret 키는 sb_secret_로 시작하고 모든 규칙을 건너뛰어요. 서버, 함수, 작업 프로그램처럼 뒤쪽에서만 쓰는 키예요. next-cafe는 표를 pg로 읽기 때문에 secret 키가 필요 없어서 이 과정에서는 복사하지 않아요. 예전에 만든 프로젝트에는 anon 키와 service_role 키가 보일 수 있는데, 화면에도 적힌 것처럼 각각 publishable 키와 secret 키 자리의 예전 이름이에요. 로컬 Studio는 키를 CLI가 관리해서 클라우드와 안내 문구가 조금 달라요." + STUDIO)

o = [sec("p3map")] + head(P3, "어느 값을 언제 쓰는지 정리해요")
MP = [("DATABASE_URL", "Connect > Transaction pooler", "2강", "서버만, NEXT_PUBLIC_ 없이", DATA),
      ("NEXT_PUBLIC_SUPABASE_URL", "Connect > Framework", "3강", "브라우저에도 가요", NXS),
      ("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "Connect > Framework", "3강", "브라우저에도 가요", NXS),
      ("secret 키 (sb_secret_…)", "Settings > API Keys", "안 써요", "어디에도 넣지 않아요", ERRC)]
rows_ = [f'<div style="height:56px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center">'
         + "".join(p(f"width:{w_}px;font-size:24px;font-weight:700;color:{GRAY}", h_) for h_, w_ in (("이름", 640), ("어디서 복사해요", 470), ("언제", 160), ("어디에 둬요", 458))) + '</div>']
for name, src, when, where, c in MP:
    rows_.append(f'<div style="height:96px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:640px;font-family:{MONO};font-size:24px;font-weight:700;color:{c}", e(name))
                 + p(f"width:470px;font-size:26px;color:{INK}", e(src))
                 + p(f"width:160px;font-size:28px;font-weight:900;color:{c}", e(when))
                 + p(f"width:458px;font-size:26px;color:{SUB}", e(where)) + '</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:190px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
cm = lambda t: f'<span style="color:#6A9955">{e(t)}</span>'
EX = [cm("# 메뉴 서버 주소 (서버에서만 읽어요)"), env_line("MENU_API_URL", "http://localhost:8000"), "", cm("# 가게 전화번호 (브라우저에도 보여요)"), env_line("NEXT_PUBLIC_SHOP_PHONE", "02-123-4567")]
cc, ch, cy = code_card(96, 660, 960, EX, 20, rise(2), title=".env.example", path="next-cafe (112)")
o.append(cc)
o.append(note(1110, 690, 714, "Next.js 19강의 next-cafe에는 Next.js 9강에서 만든 .env.local과 .env.example이 이미 있어요.", INK, 28, fade(2)))
o.append(note(1110, 800, 714, "Next.js 9강에서 배운 대로 2강과 3강에서 이 아래에 줄을 더해요. 오늘은 넣지 않아요.", NXS, 28, fade(3)))
W("p3map", o, "오늘 본 값을 언제 쓰는지 정리해요. DATABASE_URL은 Connect 창의 Transaction pooler 문자열이에요. 2강에서 next-cafe 서버가 pg로 붙을 때 써요. 비밀번호가 들어 있어서 NEXT_PUBLIC_을 붙이지 않고 서버에만 둬요. NEXT_PUBLIC_SUPABASE_URL과 NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY는 Framework 탭의 두 줄이에요. 3강에서 로그인을 붙일 때 써요. 브라우저에 보여도 되는 값이라 NEXT_PUBLIC_이 붙어요. secret 키는 이 과정에서 쓰지 않아요. 값을 넣는 곳은 Next.js 9강에서 만든 .env.local이고, 팀원에게 이름을 알려 주는 .env.example에도 같은 이름을 값 없이 더해요. Next.js 9강에서 배운 그대로라 오늘은 넣지 않고, 2강과 3강에서 넣어요. 아래 .env.example은 Next.js 19강 끝 모양의 실제 파일이에요.")

# =====================================================================================================================
# Part 4: comparisons
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "Next.js 19강의 JSON 파일과 Supabase 표")
R = T("cat_orders")
t1, h1, c1 = term(96, 200, 620, R, 17)
o.append(t1)
CMP = [("저장하는 곳", "data/orders.json 파일", "orders 표 (Postgres)"),
       ("누가 보나요", "내 노트북만", "연결 문자열을 가진 서버 어디서나"),
       ("여럿이 동시에", "파일을 통째로 다시 써요", "한 줄씩 넣고 고쳐요"),
       ("누가 주문했나", "이름 칸 하나 (customer)", "로그인한 사람 아이디 (user_id)"),
       ("함수 이름", "getOrders, addOrder", "그대로예요. 속만 SQL로 바뀌어요")]
rows_ = [f'<div style="height:64px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center">' + p("width:230px", "")
         + p(f"width:400px;font-size:28px;font-weight:900;color:{GRAY}", "Next.js 19강 (지금)") + p(f"flex:1;font-size:28px;font-weight:900;color:{SUPA}", "2강, 3강 (Supabase)") + '</div>']
for k, (a_, b_, c_) in enumerate(CMP):
    rows_.append(f'<div style="height:100px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:230px;font-size:26px;font-weight:700;color:{SUB}", e(a_))
                 + p(f"width:400px;font-size:26px;color:{INK};word-break:keep-all", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{SUPA};word-break:keep-all", e(c_)) + '</div>')
o.append(f'<div{WIPE(1)} style="position:absolute;left:770px;top:200px;width:1054px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(tint(2, 770, 200 + 64 + 400, 1054, 100, SUPA, 0.10, 8))
o.append(caption(820, "화면 코드가 부르는 함수 이름은 그대로 두고, data 폴더 안만 바꿔요", 2, size=28))
W("cmp1", o, "Next.js 19강의 주문은 data/orders.json 파일에 이렇게 적혀요. 주문 하나가 손님 이름, 담은 메뉴, 합계, 상태를 가진 JSON 객체예요. 3강에서는 같은 내용이 Postgres의 orders 표 한 줄이 돼요. 파일은 내 노트북에만 있지만 표는 연결 문자열을 가진 서버라면 어디서나 읽어요. Vercel에 올린 서버도 같은 주문을 봐요. 파일은 바뀔 때마다 통째로 다시 쓰지만 표는 한 줄씩 넣고 고쳐서, 여러 손님이 동시에 주문해도 서로 덮어쓰지 않아요. 지금은 주문한 사람을 이름 칸으로만 알지만, 로그인을 붙이면 그 사람의 아이디를 user_id 칸에 적어 내 주문만 골라 볼 수 있어요. getOrders, addOrder 같은 함수 이름은 그대로 두고 함수 속만 SQL로 바꿔요. 그래서 화면 쪽 코드는 거의 그대로예요." + TERM)

o = [sec("cmp2")] + head(P4, "연결 문자열 세 가지: 어디서 붙느냐로 골라요")
CS = [("Direct", "db.[PROJECT-REF].supabase.co", "5432", "IPv6만", "IPv6가 되는 오래 켜 둔 서버", GRAY),
      ("Session pooler", "aws-[INDEX]-[REGION].pooler.supabase.com", "5432", "IPv4", "IPv6가 안 되는 오래 켜 둔 서버", GRAY),
      ("Transaction pooler", "aws-[INDEX]-[REGION].pooler.supabase.com", "6543", "IPv4", "Vercel 같은 서버리스, 이 과정 (2강)", DATA)]
rows_ = [f'<div style="height:56px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center">'
         + "".join(p(f"width:{w_}px;font-size:24px;font-weight:700;color:{GRAY}", h_) for h_, w_ in (("이름", 290), ("주소 (host)", 560), ("포트", 120), ("인터넷 주소", 200), ("쓰는 곳", 558))) + '</div>']
for name, host, port, ip, use, c in CS:
    hot = c == DATA
    rows_.append(f'<div style="height:110px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:290px;font-size:28px;font-weight:900;color:{c if hot else INK}", e(name))
                 + p(f"width:560px;font-family:{MONO};font-size:19px;color:{INK}", e(host))
                 + p(f"width:120px;font-family:{MONO};font-size:28px;font-weight:700;color:{c if hot else INK}", port)
                 + p(f"width:200px;font-size:26px;color:{ERRC if ip == 'IPv6만' else INK};font-weight:{900 if ip == 'IPv6만' else 400}", ip)
                 + p(f"width:558px;font-size:25px;color:{c if hot else SUB};font-weight:{700 if hot else 400};word-break:keep-all", e(use)) + '</div>')
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:96px;top:190px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(box(2, 90, 190 + 56 + 220 + 4, 1740, 104, DATA, 5))
h_, hh = shot(96, 610, 860, 330, "cloud-connect-pooler", "클라우드 Connect 창: Direct, Session pooler, Transaction pooler를 고르는 칸", "cloud", crop=(16, 262, 840, 522))
o.append(h_)
o.append(note(1010, 630, 814, "사용자 이름도 달라요. Direct는 postgres이고, pooler 둘은 postgres 뒤에 점과 프로젝트 아이디가 붙어요.", INK, 26, fade(3)))
o.append(note(1010, 760, 814, "포트 하나 차이라 복사할 때 6543인지 꼭 봐요.", DATA, 26, fade(3)))
o.append(why("Vercel 서버는 요청마다 켜졌다 꺼져요. 그래서 연결을 나눠 쓰는 Transaction pooler를 써요"))
W("cmp2", o, "Connect 창의 연결 문자열은 세 가지예요. Direct는 데이터베이스에 바로 붙는 문자열인데 무료 플랜에서는 IPv6로만 붙어요. Session pooler와 Transaction pooler는 지역마다 있는 공유 pooler를 거쳐 IPv4로 붙어요. 둘은 주소가 같고 포트만 달라요. Session은 5432, Transaction은 6543이에요. Session pooler는 한 번 붙으면 그 연결을 계속 쓰는 오래 켜 둔 서버에 맞고, Transaction pooler는 요청 하나가 끝나면 연결을 돌려주는 방식이라 Vercel처럼 요청마다 잠깐 켜지는 서버에 맞아요. next-cafe는 Vercel에 올리니 Transaction pooler를 DATABASE_URL에 넣어요. Transaction 방식은 prepared statement를 지원하지 않아요. 2강에서 쓰는 pg는 쿼리에 이름을 붙이지 않으면 prepared statement를 만들지 않아서 그대로 써요. 표의 주소와 포트는 Supabase 문서(2026-12-14)에서 옮겼어요. 왼쪽 아래는 클라우드 Connect 창의 Connection Method 칸이에요.")

o = [sec("cmp3")] + head(P4, "같은 menus 표에 두 키로 물어보면")
o.append(p(f"position:absolute;left:96px;top:196px;font-family:{MONO};font-size:30px;font-weight:700;color:{BRW}", "publishable 키"))
o.append(p(f"position:absolute;left:984px;top:196px;font-family:{MONO};font-size:30px;font-weight:700;color:{ERRC}", "secret 키", fade(2)))
R1 = T("curl_pub")
t1, h1, c1 = term(96, 250, 860, R1, 18)
o.append(t1)
R2 = T("curl_secret")
t2, h2, c2 = term(984, 250, 840, R2, 18)
o.append(f'<div{rise(2)}>' + t2 + '</div>')
o.append(p(f"position:absolute;left:96px;top:560px;font-size:72px;font-weight:900;color:{BRW}", "0줄", fade(1)))
o.append(p(f"position:absolute;left:984px;top:560px;font-size:72px;font-weight:900;color:{ERRC}", "4줄", COUNT(2, 900)))
o.append(note(96, 680, 820, "표 권한은 있고 RLS 정책이 하나도 없어요. 그래서 publishable 키에는 보여 줄 줄이 없어요.", INK, 27, fade(1)))
o.append(note(984, 680, 840, "secret 키는 RLS를 건너뛰어요. 그래서 서버 밖에 두면 안 돼요.", INK, 27, fade(2)))
o.append(note(96, 810, 1728, "두 키 모두 표 권한이 있는 프로젝트에서 받은 화면이에요. 표 권한이 없으면 두 키 모두 42501 오류가 와요.", SUB, 27, fade(3)))
o.append(caption(890, "2강의 next-cafe는 두 키 모두 쓰지 않고, 서버에서 pg로 읽어요", 4, size=30))
W("cmp3", o, "두 키의 차이를 같은 표로 봐요. 2강에서 만들 menus 표를 미리 만들어 두고 같은 주소에 두 키로 물어봤어요. 이 프로젝트는 새 표의 권한을 두 키의 역할에 저절로 줘요. 표에는 RLS를 켜고 정책을 하나도 두지 않았어요. publishable 키로 물으면 빈 목록이 와요. 정책이 없으면 아무 줄도 보여 주지 않기 때문이에요. secret 키로 물으면 메뉴 네 줄이 다 와요. secret 키는 RLS를 건너뛰는 키라서 브라우저나 GitHub에 절대 두면 안 돼요. RLS는 건너뛰어도 표 권한은 건너뛰지 못해요. 표 권한이 없는 프로젝트라면 두 키 모두 42501 오류를 받아요. next-cafe는 둘 다 쓰지 않고 서버가 pg로 postgres 역할로 읽어요. 그래서 누가 무엇을 읽고 쓸지는 서버 코드에서 직접 가려요. 이 장은 미리 보기라 따라 치지 않아도 돼요." + TERM + LOCAL + " secret 키 줄의 SECRET에는 그 프로젝트의 secret 키를 넣었고, 확인한 뒤 표를 지웠어요.")

o = [sec("cmp4")] + head(P4, "무료 플랜으로 이 과정 끝까지 가요")
FP = [("가격", "$0", "월 $25부터"),
      ("프로젝트", "켜 둔 것 2개까지", "첫 프로젝트 포함, 더 만들면 월 $10부터"),
      ("일시 중지", "1주일 동안 안 쓰면 멈춰요", "멈추지 않아요"),
      ("월간 사용자 (MAU)", "50,000명", "100,000명"),
      ("데이터베이스", "500MB", "디스크 8GB"),
      ("파일 저장", "1GB, 파일 하나 50MB", "100GB"),
      ("내보내는 데이터", "5GB", "250GB"),
      ("백업", "없어요", "매일, 7일 보관")]
rows_ = [f'<div style="height:60px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center">'
         + p(f"width:400px;font-size:24px;color:{GRAY}", "2026-12-23 확인")
         + p(f"width:620px;font-size:28px;font-weight:900;color:{SUPA}", "Free")
         + p(f"flex:1;font-size:28px;font-weight:900;color:{GRAY}", "Pro") + '</div>']
for k, (a_, b_, c_) in enumerate(FP):
    hot = k in (1, 2)
    rows_.append(f'<div style="height:84px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:400px;font-size:27px;font-weight:700;color:{INK}", e(a_))
                 + p(f"width:620px;font-size:27px;font-weight:{900 if hot else 400};color:{ERRC if hot else INK}", e(b_))
                 + p(f"flex:1;font-size:25px;color:{SUB}", e(c_)) + '</div>')
o.append(f'<div{WIPE(1)} style="position:absolute;left:96px;top:190px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(tint(2, 96, 190 + 60 + 84, 1728, 168, ERRC, 0.10, 8))
o.append(caption(940, "켜 둔 연습 프로젝트는 2개까지예요. 1주일 넘게 쉬면 Resume project로 다시 켜요", 2, size=28))
W("cmp4", o, "supabase.com/pricing의 Free와 Pro를 나란히 놓았어요. Free는 돈이 들지 않고, 한 달 사용자 5만 명, 데이터베이스 500MB, 파일 1GB까지 써요. next-cafe 같은 연습 앱이나 사이드 프로젝트에는 넉넉해요. 기억할 것은 빨간 두 줄이에요. 무료로 켜 둘 수 있는 프로젝트는 2개까지이고, 1주일 동안 요청이 없으면 일시 중지돼요. 멈춘 프로젝트는 대시보드에서 다시 켤 수 있어요. 무료 플랜에는 자동 백업이 없어서 중요한 데이터는 SQL로 내려받아 두는 습관이 좋아요. 이 표에 없는 Edge Functions 호출 50만 번, Realtime 동시 접속 200개, 로그 1일 보관도 무료 한도예요." + PRICE)

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "무료 프로젝트는 1주일 쉬면 멈춰요")
h_, hh = shot(96, 196, 860, 400, "cloud-paused", "일시 중지된 프로젝트 화면과 다시 켜는 Resume project 단추", "cloud", crop=(178, 144, 818, 440))
o.append(h_)
h2_, hh2 = shot(96, 196 + hh + 24, 860, 260, "cloud-pause-settings", "Settings > General의 Project availability: Restart project와 Pause project", "cloud",
                fade(1), crop=(637, 214, 1366, 451))
o.append(h2_)
RX = 1160
ER3 = [("멈춘 프로젝트", "1주일 동안 요청이 없으면 일시 중지돼요. 데이터는 남아 있어요", ERRC),
       ("다시 켜기", "멈춘 화면의 Resume project를 누르고 기다려요. 화면에 적힌 날짜가 지나면 다시 켤 수 없고 백업만 내려받아요", BRW),
       ("새 프로젝트가 안 만들어지면", "켜 둔 무료 프로젝트는 2개까지예요. 안 쓰는 것은 Pause project로 멈춰요. 지우면 데이터도 사라져요", DATA),
       ("백업 습관", "무료 플랜은 백업이 없어요. 중요한 표는 SQL로 내려받아 둬요", SUPA)]
for k, (a_, b_, c) in enumerate(ER3):
    o.append(p(f"position:absolute;left:{RX}px;top:{206 + k * 170}px;font-size:29px;font-weight:900;color:{c}", e(a_), fade(k + 1) if k else ""))
    o.append(note(RX, 252 + k * 170, 664, e(b_), SUB, 25, fade(k + 1) if k else ""))
W("er1", o, "무료 프로젝트는 1주일 동안 요청이 하나도 없으면 일시 중지돼요. 지워지는 것은 아니고 데이터는 그대로 있어요. 1강을 듣고 2강까지 1주일 넘게 쉬었다면 next-cafe가 데이터베이스에 붙지 않을 수 있어요. 그럴 때는 먼저 대시보드를 열어 봐요. 위 화면처럼 프로젝트가 멈췄다고 나오면 Resume project를 누르고 잠시 기다려요. 화면에 적힌 날짜까지는 언제든 다시 켤 수 있고, 그 날짜가 지나면 다시 켤 수 없고 백업만 내려받을 수 있어요. 아래 화면은 Settings의 General이에요. Pause project로 안 쓰는 프로젝트를 직접 멈출 수도 있어요. 무료로 켜 둘 수 있는 프로젝트는 2개까지이고, 멈춘 프로젝트는 세지 않아요. 새 프로젝트가 안 만들어지면 안 쓰는 프로젝트를 Pause project로 멈춰 자리를 비워요. 지우면 표와 데이터도 같이 사라져요. 무료 플랜에는 자동 백업이 없어서 중요한 표는 SQL로 내려받아 두는 습관을 들여요." + PRICE)

o = [sec("er2")] + head(P5, "비밀번호 자리를 그대로 두거나 특수문자를 그냥 넣으면")
R = T("url_placeholder") + [("out", "")] + T("url_at") + [("out", "")] + T("url_enc")
t1, h1, c1 = term(96, 196, 1728, R, 19)
o.append(t1)
x0 = tx(96, R[0][1], "[YOUR-DATABASE-PASSWORD]", 19)
o.append(underline(1, x0, x0 + mw("[YOUR-DATABASE-PASSWORD]", 19), c1(0) + 13, ERRC, 4))
x0 = tx(96, R[1][1], "password authentication failed", 19, False)
o.append(underline(1, x0, x0 + mw("password authentication failed", 19), c1(1) + 13, ERRC, 4))
x0 = tx(96, R[3][1], "ab@cd", 19)
o.append(box(2, x0 - 4, c1(3) - 16, mw("ab@cd", 19) + 8, 32, ERRC, 4))
x0 = tx(96, R[4][1], '"cd@127.0.0.1"', 19, False)
o.append(underline(2, x0, x0 + mw('"cd@127.0.0.1"', 19), c1(4) + 13, ERRC, 4))
x0 = tx(96, R[6][1], "%40", 19)
o.append(box(3, x0 - 4, c1(6) - 16, mw("%40", 19) + 8, 32, BRW, 4))
LST = [("비밀번호 자리를 그대로 두면", "비밀번호가 틀렸다고 해요. 대괄호까지 지우고 내 비밀번호를 넣어요", ERRC, 1),
       ("@가 든 비밀번호를 그대로 넣으면", "@ 뒤를 서버 주소로 읽어요. cd@127.0.0.1이라는 주소를 찾다 실패해요", ERRC, 2),
       ("@를 %40으로 바꾸면", "주소를 제대로 읽고 비밀번호를 확인해요. 여기서는 예시 비밀번호라 틀렸다고 나와요", BRW, 3)]
for k, (a_, b_, c, od) in enumerate(LST):
    y0 = 560 + k * 130
    o.append(p(f"position:absolute;left:96px;top:{y0}px;font-size:28px;font-weight:900;color:{c}", e(a_), fade(od)))
    o.append(note(96, y0 + 46, 980, e(b_), INK, 25, fade(od)))
h_, hh, X, Y = pic(1150, 570, 674, "studio-connect-direct", (2080, 880, 2816, 1100))
o.append(f'<div{rise(3)}>' + h_ + '</div>')
o.append(note(1150, 570 + hh + 24, 674, "Connect 창도 특수문자는 percent-encode 하라고 알려 줘요", SUB, 24, fade(3)))
o.append(note(1150, 570 + hh + 80, 674, "맥에서는 Name or service not known 자리에 nodename nor servname provided, or not known이 나와요", SUB, 24, fade(3)))
o.append(why("%40은 @를 주소 안에 글자로 넣는 방법이에요. #은 %23, /는 %2F예요"))
W("er2", o, "연결 문자열을 복사한 뒤 자주 하는 실수 두 가지를 내 컴퓨터의 데이터베이스로 재현했어요. 첫째, 비밀번호 자리의 [YOUR-DATABASE-PASSWORD]를 그대로 두면 그 글자를 비밀번호로 보내서 password authentication failed가 나와요. 대괄호까지 지우고 프로젝트를 만들 때 적어 둔 비밀번호를 넣어요. 둘째, 비밀번호에 @ 같은 특수문자가 있으면 문자열이 어디서 끝나는지 헷갈려요. ab@cd를 그대로 넣었더니 첫 @ 뒤의 cd@127.0.0.1을 서버 주소로 읽다가 실패했어요. 화면은 리눅스에서 받은 문장이고, 맥에서는 뒷부분이 nodename nor servname provided, or not known으로 나와요. @를 %40으로 바꾸면 주소를 제대로 읽어요. 마지막 줄의 비밀번호는 예시라 틀렸다고 나왔지만, 이번에는 주소를 제대로 찾았다는 뜻이에요. 비밀번호를 잊었다면 대시보드의 데이터베이스 설정에서 새 비밀번호를 만들어요. 그러면 DATABASE_URL도 새 비밀번호로 바꿔야 해요. Generate로 만든 비밀번호는 특수문자가 없어서 이 문제를 피하기 쉬워요." + TERM + " psql은 수업 컴퓨터에 띄운 로컬 Supabase의 데이터베이스(55322번 포트)에 붙였어요." + STUDIO)

o = [sec("er3")] + head(P5, "Direct 문자열은 IPv6로만 붙어요")
o.append(nbox(96, 300, 460, 150, "내 노트북", NXS, "IPv4만 되는 곳이 많아요", fs=32))
o.append(nbox(96, 580, 460, 150, "Vercel 서버", NXS, "IPv4", fs=32))
o.append(nbox(1200, 300, 624, 150, "Direct · 5432", GRAY, "db.[PROJECT-REF].supabase.co · IPv6", fs=32, subfs=21))
o.append(nbox(1200, 580, 624, 150, "Transaction pooler · 6543", DATA, "aws-[INDEX]-[REGION].pooler.supabase.com", fs=30, subfs=21))
o.append(arrow(560, 375, 1194, 375, ERRC, 1, 5, 18, dash=True))
o.append(chip(780, 330, "막혀요", ERRC, fade(1), fs=24, mono=False))
o.append(arrow(560, 400, 1194, 630, BRW, 2, 5, 18))
o.append(arrow(560, 655, 1194, 655, BRW, 2, 5, 18))
o.append(chip(820, 670, "붙어요", BRW, fade(2), fs=24, mono=False))
o.append(caption(820, "그래서 이 과정은 IPv4로 붙는 Transaction pooler를 DATABASE_URL에 넣어요", 3, size=30))
o.append(note(96, 890, 1728, "Direct를 IPv4로 쓰려면 유료 추가 기능이 필요해요. pooler는 모든 플랜에서 IPv4예요.", SUB, 26, fade(3)))
W("er3", o, "Direct 문자열을 DATABASE_URL에 넣으면 붙지 않을 때가 많아요. 무료 플랜의 Direct 주소는 IPv6로만 열려 있는데, 집이나 학원의 인터넷, 그리고 Vercel 같은 서버는 IPv4만 되는 경우가 많기 때문이에요. 이때는 주소를 찾지 못했다거나 연결할 수 없다는 오류가 나요. 공유 pooler는 모든 플랜에서 IPv4로 열려 있어서 어디서나 붙어요. 그래서 이 과정은 Transaction pooler 문자열을 써요. Direct를 IPv4로 쓰려면 유료 IPv4 추가 기능이 필요하고, Pro 플랜부터는 전용 pooler도 있어요. 이 내용은 Supabase 문서(2026-12-14)의 Connect to your database 안내를 따랐어요.")

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "next-cafe에 붙일 순서: 1강에서 4강까지")
RM = [("1강", "오늘", "프로젝트를 만들고 둘러봐요", "코드는 그대로\n(태그 s112)", SUPA),
      ("2강", "Database", "menus 표를 만들고 pg로 읽어요", "db/menus.sql\nlib/db.ts\nDATABASE_URL", DATA),
      ("3강", "Auth", "가입, 로그인, 내 주문", "lib/supabase/server.ts\ndb/orders.sql", AUTHC),
      ("4강", "Storage", "메뉴 사진과 영수증", "menu-images\nreceipts", DATA)]
for k, (n, t, d, f, c) in enumerate(RM):
    x = 96 + k * 440
    o.append(f'<div{rise(k + 1) if k else ""} style="position:absolute;left:{x}px;top:250px;width:400px;height:540px;box-sizing:border-box;padding:30px;border-radius:18px;background:{"#F4F1FB" if k == 0 else "#FFFFFF"};border:{4 if k == 0 else 2}px solid {c if k == 0 else LINE}">'
             + p(f"font-size:60px;font-weight:900;color:{c}", n)
             + p(f"margin-top:4px;font-size:34px;font-weight:900;color:{INK}", e(t))
             + p(f"margin-top:22px;font-size:27px;line-height:1.5;color:{SUB};word-break:keep-all", e(d))
             + p(f"position:absolute;left:30px;bottom:30px;font-family:{MONO};font-size:21px;line-height:1.6;color:{c};white-space:pre", e(f)) + '</div>')
    if k < 3:
        o.append(arrow(x + 404, 520, x + 436, 520, GRAY, k + 2 if k else None, 4, 12))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:24px;font-weight:700;color:{SUPA}", "지금 여기"))
o.append(caption(850, "오늘은 npm 패키지를 설치하지 않았고 코드도 바꾸지 않았어요", 4, size=30))
W("rt1", o, "next-cafe에 Supabase를 붙이는 순서예요. 오늘 1강에서는 프로젝트를 만들고 대시보드를 둘러봤어요. 코드는 Next.js 19강 끝 모양 그대로예요. 2강에서는 SQL Editor로 menus 표를 만들고, pg 패키지와 lib/db.ts로 next-cafe 서버가 메뉴를 표에서 읽게 해요. 이때 DATABASE_URL을 .env.local에 넣어요. 3강에서는 supabase-js로 가입과 로그인을 붙이고, 주문을 orders 표에 로그인한 사람의 아이디와 함께 적어요. 4강에서는 Storage에 menu-images와 receipts 버킷을 만들어 메뉴 사진과 영수증을 올려요.")

o = [sec("rt2")] + head(P6, "주말에 만드는 사이드 프로젝트에 잘 맞는 까닭 네 가지")
RS = [("Database", "SQL을 그대로 써요", "SQL 1강~9강에서 배운 SELECT, JOIN이 그대로 돌아가요. 새 문법을 배울 필요가 없어요", DATA),
      ("Code", "서버를 따로 짓지 않아요", "데이터베이스, 로그인, 파일 저장소가 프로젝트 하나에 같이 켜져요", SUPA),
      ("Star", "무료로 끝까지 해 봐요", "사용자 5만 명, 데이터베이스 500MB까지 무료예요 (2026-12-23)", BRW),
      ("Archive", "나중에 옮길 수 있어요", "오픈 소스이고 속은 Postgres라 SQL로 내려받아 다른 곳으로 옮겨요", AUTHC)]
cards_ = []
for k, (ic, t, d, c) in enumerate(RS):
    cards_.append(f'<div style="height:330px;box-sizing:border-box;padding:34px 36px;border-radius:18px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:column;gap:16px">'
                  f'<div style="display:flex;flex-direction:row;align-items:center;gap:18px"><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
                  + p(f"font-size:36px;font-weight:900;color:{c}", e(t)) + '</div>'
                  + p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", e(d)) + '</div>')
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:96px;top:200px;width:1728px;display:grid;grid-template-columns:849px 849px;gap:30px">' + "".join(cards_) + '</div>')
o.append(caption(920, "혼자 만들어 보는 동안에는 서버보다 앱에 시간을 써요", 2, size=30))
W("rt2", o, "Supabase가 사이드 프로젝트에 잘 맞는 까닭을 네 가지로 정리해요. 첫째, 이미 배운 SQL을 그대로 써요. 둘째, 서버를 따로 짓지 않아요. 데이터베이스, 로그인, 파일 저장소가 프로젝트 하나에 같이 켜져서, 주말 이틀을 서버 만드는 데 쓰지 않아도 돼요. 셋째, 무료 플랜으로 끝까지 해 볼 수 있어요. 넷째, 나중에 옮길 수 있어요. Supabase는 오픈 소스이고 속은 Postgres라서, 데이터를 SQL로 내려받아 직접 띄운 Postgres로 옮길 수 있어요. next-cafe도 표를 pg로 읽기 때문에 DATABASE_URL만 바꾸면 다른 Postgres로 옮기기 쉬워요." + PRICE)

o = [sec("rt3")] + head(P6, "2강 전에 챙길 것")
CK = [("next-cafe 프로젝트를 만들었어요", "무료로 켜 두는 것은 2개까지", SUPA),
      ("데이터베이스 비밀번호를 따로 적어 두었어요", "DATABASE_URL의 비밀번호 자리에 넣어요", ERRC),
      ("Connect 창에서 Transaction pooler 문자열을 찾았어요", "포트가 6543인 문자열", DATA),
      ("SQL Editor에서 select 한 줄을 돌려 봤어요", "Role postgres로 돌아요", BL),
      ("1주일 넘게 쉬었다면 Resume project로 다시 켰어요", "무료 프로젝트는 쉬면 멈춰요", GRAY)]
rows_ = []
for t, d, c in CK:
    rows_.append(f'<div style="height:128px;display:flex;flex-direction:row;align-items:center;gap:28px;border-top:2px solid {LINE}">'
                 f'<x-icon name="CheckCircle" style="width:52px;height:52px;flex:none;color:{c}"></x-icon>'
                 + p(f"width:1000px;font-size:32px;font-weight:700;color:{INK}", e(t))
                 + p(f"flex:1;font-size:25px;color:{SUB}", e(d)) + '</div>')
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("rt3", o, "2강을 시작하기 전에 다섯 가지를 확인해요. next-cafe 프로젝트가 있고, 데이터베이스 비밀번호를 적어 두었고, Connect 창에서 포트가 6543인 Transaction pooler 문자열을 찾을 수 있으면 돼요. SQL Editor에서 select 한 줄을 돌려 보면 프로젝트가 살아 있는지도 같이 확인돼요. 1주일 넘게 쉬었다면 프로젝트가 멈췄을 수 있으니 Resume project로 다시 켜 두어요. 연결 문자열은 비밀번호가 들어 있으니 메신저나 GitHub에 올리지 않아요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이런 장면이 보이면 여기를 봐요")
TR = [("새 프로젝트가 만들어지지 않아요", "켜 둔 무료 프로젝트가 2개예요", "안 쓰는 것을 Pause project로 멈춰요"),
      ("프로젝트가 멈춰 있어요", "무료 프로젝트를 1주일 안 썼어요", "멈춘 화면에서 Resume project"),
      ("PGRST205 Could not find the table", "아직 그 표가 없어요", "2강에서 표를 만들어요"),
      ("42501 permission denied for table menus", "표 권한(GRANT)이 없어요", "정상이에요. 표는 pg로 읽어요"),
      ("publishable 키로 물었더니 []", "권한은 있고 RLS 정책이 없어요", "정상이에요. 표는 pg로 읽어요"),
      ("password authentication failed", "비밀번호 자리를 안 바꿨거나 틀렸어요", "적어 둔 비밀번호를 넣어요"),
      ("could not translate host name", "비밀번호의 특수문자를 그대로 넣었어요", "@는 %40처럼 바꿔요"),
      ("Direct 문자열로 붙지 않아요", "내 네트워크가 IPv4만 돼요", "Transaction pooler를 써요")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:96px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:640px;font-size:26px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:560px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽에서 지금 보이는 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 둘은 프로젝트를 만들고 다시 열 때, 가운데 셋은 Data API를 물어볼 때, 아래 셋은 2강에서 DATABASE_URL로 붙을 때 만나는 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("같이 보는 저장소, 로그인, 사진이 필요해요", "Supabase 프로젝트", "Postgres · Auth · Storage", SUPA),
       ("SQL을 돌려 봐요", "SQL Editor", "select current_user, version();", DATA),
       ("next-cafe 서버가 DB에 붙어요", "Transaction pooler", "DATABASE_URL · 6543 · 2강", DATA),
       ("로그인과 사진을 붙여요", "프로젝트 주소 + publishable 키", "NEXT_PUBLIC_SUPABASE_… · 3강", NXS),
       ("모든 규칙을 건너뛰는 키", "secret 키", "이 과정에서는 쓰지 않아요", ERRC),
       ("오랜만에 왔더니 안 붙어요", "Resume project", "1주일 쉬면 멈춰요", GRAY)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:500px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:22px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 여럿이 같이 보는 저장소, 로그인, 사진이 필요하면 Supabase 프로젝트를 만들어요. SQL은 SQL Editor에서 돌려요. next-cafe 서버가 데이터베이스에 붙을 때는 Transaction pooler 문자열을 DATABASE_URL에 넣고, 로그인과 사진은 프로젝트 주소와 publishable 키로 다뤄요. secret 키는 이 과정에서 쓰지 않아요. 오랜만에 왔더니 붙지 않으면 프로젝트가 멈췄는지 보고 Resume project를 눌러요. 다음 2강에서는 menus 표를 만들고 next-cafe가 표에서 메뉴를 읽게 해요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "Supabase 프로젝트에서 챙길 것")
CA = [("DATABASE_URL", "postgresql://postgres.[PROJECT-REF]:\n  [YOUR-DATABASE-PASSWORD]@\n  aws-[INDEX]-[REGION].pooler.supabase.com\n  :6543/postgres"),
      ("3강의 두 줄", "NEXT_PUBLIC_SUPABASE_URL=https://[PROJECT-REF].supabase.co\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_…"),
      ("특수문자", "@ 는 %40   # 은 %23   / 는 %2F"),
      ("확인 SQL", "select current_user, version();")]
CB = [("무료 플랜", "켜 둔 프로젝트 2개 · 1주일 안 쓰면 멈춤\nDB 500MB · 파일 1GB(하나 50MB)\n월간 사용자 5만 명 · 백업 없음"),
      ("키", "publishable  브라우저에 보여도 돼요\nsecret       서버 전용, 이 과정은 안 써요"),
      ("연결 문자열", "Direct       5432 · IPv6\nSession      5432 · IPv4\nTransaction  6543 · IPv4"),
      ("다음", "2강 Database · 3강 Auth · 4강 Storage")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 50 + 30 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;box-sizing:border-box;padding:0 12px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:190px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:30px;color:{INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "연결 값", SUPA, CA, 1000)
o += sheet(1150, "기억할 것", DATA, CB, 674)
W("cheatsheet", o, "오늘 본 것을 한 장에 모았어요. 왼쪽은 2강에서 넣을 DATABASE_URL의 모양, 3강에서 넣을 두 줄, 특수문자를 바꾸는 법, 프로젝트가 살아 있는지 보는 SQL이에요. 오른쪽은 무료 플랜에서 기억할 한도, 두 키의 차이, 연결 문자열 세 가지, 다음 강의 순서예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요." + PRICE)

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", SUPA, "가장 작은 예제", "min1", "min3"), ("Search", DATA, "하나씩 보기", "p3table", "p3map"),
         ("Clock", NXS, "비교", "cmp1", "cmp4"), ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3table"}
SECTIONS["p4"] = {"description": "비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "p3table", "p3auth", "p3storage", "p3api", "p3connect", "p3url", "p3keys", "p3map",
        "cmp1", "cmp2", "cmp3", "cmp4", "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 Next.js 19강 끝 모양의 카페 앱에 무엇이 더 필요한지와 Supabase 프로젝트의 큰 그림이에요. 2파트는 프로젝트를 만들고 대시보드를 열어 SQL 한 줄을 돌려요. 3파트는 Table Editor, Authentication, Storage, Data API, Connect 창, API Keys를 하나씩 보고 어느 값을 언제 쓰는지 정리해요. 4파트는 JSON 파일과 표, 연결 문자열 세 가지, 두 키, 무료와 유료 플랜을 비교하고, 5파트는 일시 중지, 비밀번호 자리와 특수문자, IPv6 함정이에요. 6파트는 1강부터 4강까지의 순서, 사이드 프로젝트에 맞는 까닭, 2강 전에 챙길 것이에요. 끝에는 막힐 때 보는 표, 정리, 한 장 요약이 있어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "Supabase 소개", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
for name, what, kind in PENDING:
    print("pending shot:", name, "·", kind, "·", what)
