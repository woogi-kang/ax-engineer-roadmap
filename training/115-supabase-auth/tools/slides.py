import re
# Slides of deck 115. Run through gen.py, which defines the helpers and loads tools/out/res.json.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
T = RES["t"]
LOG = RES["logs"]
CL = RES["claims"]
HOST = "localhost:3000"


def tl(name):
    """lines of a captured text file, without empty lines at the end"""
    return T[name].rstrip("\n").split("\n")


def li(f, n):
    """index in an editor box of file line n"""
    return n - f.start


def up(html_, order):
    """give the outer div of a box a rise build"""
    return html_.replace('<div style="position:absolute', f'<div{rise(order)} style="position:absolute', 1)


def panel(x, y, w, h, title, color, order=None, sub=None):
    at = rise(order) if order else ""
    s = (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {color}">'
         + p(f"position:absolute;left:26px;top:16px;font-size:30px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"position:absolute;left:26px;top:60px;font-size:22px;color:{SUB};white-space:nowrap", sub)
    return s + '</div>'


def pill(x, y, w, text, color, order=None, fs=24, mono=True, h=56):
    at = rise(order) if order else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:12px;border:3px solid {color};background:#FFFFFF;"
             f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};line-height:{h - 6}px;text-align:center;white-space:nowrap", text, at)


def flag(x, y, text, color, order=None, size=24):
    """a small filled label (잘못된 예, 115 and the like)"""
    at = fade(order) if order else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;padding:4px 16px;border-radius:8px;background:{color};color:#FFFFFF;font-size:{size}px;font-weight:900;white-space:nowrap", e(text), at)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Supabase 3강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">로그인과<br>사용자별 데이터</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">Supabase Auth로 가입하고 로그인해요<br>주문은 서버가 pg로 내 것만 골라 와요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "쿠키에 로그인 토큰"), ("Next 서버", "#7FA6F2", "getClaims · pg"), ("Supabase", "#B9A6F2", "Auth · orders 표")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3", submono=(k == 1)))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#5FC6CF", 3 + k, 5, 20))
W("cover", cov, "오늘은 카페 앱에 로그인을 붙이고, 로그인한 사람이 자기 주문만 보게 만들어요. 2강에서 메뉴를 Supabase 표로 옮겼고 Next 서버가 pg로 읽었어요. 오늘은 supabase-js를 처음 써요. 가입, 로그인, 로그아웃만 supabase-js로 하고, 주문 표는 2강처럼 서버가 pg로 읽고 써요. 누가 주문했는지는 로그인 토큰에서 꺼내요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "주문한 사람이 둘 다 민수예요")
wa = win(96, 200, 820, "why-cart-before", HOST + "/cart", 60, 400)
wb = win(1004, 200, 820, "why-orders", HOST + "/orders", 60, 350)
o += [wa.html(), wb.html()]
o.append(outline(1, *wa.rect(36, 335, 256, 41), ERRC))
o.append(outline(2, *wb.rect(20, 214, 920, 38), ERRC))
o.append(outline(2, *wb.rect(20, 292, 920, 38), ERRC))
o.append(caption(700, "Next.js 19강의 장바구니는 이름만 받아요. 이름이 같으면 누가 주문했는지 가릴 수 없어요", 3, INK, 30))
o.append(caption(770, "오늘의 목표: 로그인한 사람으로 주문을 받고, 내 주문만 보여 줘요", 4, AUTH, 30))
W("why", o, "Next.js 19강에서 만든 장바구니를 다시 열어 봐요. 왼쪽이 /cart예요. 주문할 때 받는 건 이름 칸 하나예요. 오른쪽 주문 현황에는 1번도 민수, 2번도 민수예요. 실제로는 두 사람이 주문했는데 화면만으로는 같은 사람인지 다른 사람인지 몰라요. 이름은 누구나 아무렇게나 적을 수 있으니까요. 그래서 오늘은 로그인을 붙여요. 로그인한 사람을 주문에 적어 두면, 내가 주문한 것만 따로 보여 줄 수 있어요." + SHOT)

o = [sec("why2")] + head(P1, "주문은 프로젝트 안 파일에 쌓이고 있어요")
jl = tl("why-orders.json")[:17]
fj = Ed(96, 196, 860, jl, fname="orders.json", fs=21, path="next-cafe › data › orders.json", min_fs=16)
o.append(fj.html())
th, thh, _ = term(1010, 196, 814, [("cmd", "git status --short -- data")] + [("out", l) for l in tl("why-gitstatus.txt")], 24, "터미널 · 주문 두 번 뒤")
o.append(th)
o.append(tag(1010, 196 + thh + 40, "주문할 때마다 소스 폴더의 파일이 바뀌어요", ERRC, 1, 26, False, w=814))
o.append(nbox(1010, 560, 814, 150, "배포한 서버", NXS, "여러 대로 나뉘고, 파일을 함께 쓰지 못해요", 2, fs=30, submono=False))
o.append(nbox(1010, 760, 814, 150, "데이터베이스의 orders 표", SBC, "어느 서버에서 읽어도 같은 줄이 나와요", 3, fs=30, submono=False))
W("why2", o, "Next.js 19강의 주문은 data/orders.json 파일에 저장돼요. 왼쪽이 주문을 두 번 한 뒤의 파일이에요. 오른쪽 git status를 보면 data/orders.json이 바뀐 파일로 떠요. 주문이 소스 코드와 같은 폴더에 쌓이는 거예요. 내 컴퓨터에서는 그럭저럭 돌아가지만, Next.js 10강처럼 Vercel에 배포하면 서버가 여러 대로 나뉘어 돌고 서버 안의 파일을 손님 모두가 함께 쓰는 저장소로 쓸 수 없어요. 그래서 주문도 2강의 메뉴처럼 데이터베이스 표로 옮겨요. 표는 어느 서버에서 읽어도 같은 줄을 돌려줘요." + TERM)

o = [sec("big")] + head(P1, "로그인은 supabase-js, 주문 표는 pg예요")
o.append(panel(96, 220, 360, 560, "브라우저", BRW))
o.append(pill(126, 330, 300, "로그인 폼", BRW, None, 26, False))
o.append(pill(126, 430, 300, "쿠키", BRW, None, 26, False))
o.append(say(126, 520, 300, "sb-…-auth-token에 로그인 토큰이 들어 있어요", SUB, 22, None, 400))
o.append(panel(560, 220, 600, 560, "Next 서버", NXS, 1))
o.append(pill(590, 320, 540, "proxy.ts · 쿠키 새로 고침", NXS, 1, 24))
o.append(pill(590, 410, 540, "Server Action · signIn, placeOrder", NXS, 1, 22))
o.append(pill(590, 500, 540, "getClaims() → sub", AUTH, 2, 24))
o.append(pill(590, 640, 540, "pg Pool · DATABASE_URL", DATA, 3, 24))
o.append(panel(1434, 220, 390, 250, "Supabase Auth", AUTH, 2, "auth.users"))
o.append(pill(1464, 370, 330, "가입 · 로그인 · 토큰", AUTH, 2, 24, False))
o.append(panel(1434, 530, 390, 250, "Postgres", SBC, 3, "RLS 켬 · 정책 없음"))
o.append(pill(1464, 680, 330, "orders 표 · user_id", SBC, 3, 24, False))
o.append(arrow(466, 450, 550, 450, BRW, 1, 5, 18))
o.append(arrow(1170, 345, 1424, 345, AUTH, 2, 5, 18))
o.append(label(1297, 300, "supabase-js", AUTH, 2, 22))
o.append(label(1297, 392, "publishable 키", AUTH, 2, 21, False))
o.append(arrow(1170, 668, 1424, 668, DATA, 3, 5, 18))
o.append(label(1297, 622, "pg", DATA, 3, 22))
o.append(label(1297, 714, "DATABASE_URL", DATA, 3, 21))
o.append(caption(830, "누구인지는 Auth가 알려 주고, 그 사람 줄만 고르는 일은 서버 코드가 해요", 4, INK, 30))
W("big", o, "오늘 만들 그림이에요. 브라우저는 로그인 폼으로 이메일과 비밀번호를 보내고, 로그인이 되면 쿠키에 토큰을 받아 둬요. Next 서버에는 세 가지가 있어요. 요청마다 쿠키를 새로 고치는 proxy.ts, 폼을 받는 Server Action, 그리고 쿠키 속 토큰을 확인해 사용자 번호를 꺼내는 getClaims예요. 이 번호를 claims의 sub라고 불러요. Supabase 쪽으로는 길이 둘이에요. 가입과 로그인은 supabase-js가 publishable 키로 Auth에 부탁해요. 주문 표는 2강의 메뉴처럼 pg가 DATABASE_URL로 읽고 써요. pg로 들어가는 postgres 계정은 RLS를 건너뛰니까, 그 사람 줄만 고르는 일은 서버 코드가 where user_id로 해요. 색은 끝까지 같아요. 브라우저는 초록, Next 서버는 파랑, Supabase는 보라, 로그인과 Auth는 청록, 데이터는 주황, 오류는 빨강이에요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "supabase-js와 @supabase/ssr을 설치해요", BL)
npm = LOG["npm-install"]
rows = [("cmd", "npm install @supabase/supabase-js @supabase/ssr")] + [("warn", l) for l in npm[:2]] + [("dim", "… (eslint 플러그인끼리의 버전 경고가 이어져요)")] + [("out", l) for l in npm[-4:]]
th, thh, cy = term(96, 196, 1100, rows, 22, "터미널 · ~/next-cafe")
o.append(th)
o.append(tint(1, 112, cy(4) - 17, 1068, 33 * 4, GR, 0.22))
fp = ed("s115", "package.json", 1250, 196, 574, 22, 10, 23)
o.append(fp.html())
o.append(fp.tint(2, li(fp, 12), 2, OR))
o.append(tag(1250, fp.top + fp.h + 40, "dependencies에 두 줄이 생겨요", OR, 2, 26, False, w=574))
o.append(say(96, 196 + thh + 40, 1100, "supabase-js는 Supabase를 부르는 도구, @supabase/ssr은 로그인 정보를 쿠키에 담아 Next 서버와 주고받게 해 줘요", INK, 28, 3))
W("min1", o, "먼저 패키지 두 개를 설치해요. @supabase/supabase-js는 Supabase의 Auth나 Storage를 부르는 공식 도구예요. @supabase/ssr은 로그인 정보를 쿠키에 담아서, 브라우저와 Next 서버가 같은 로그인 상태를 보게 해 줘요. 2강까지는 pg만 썼으니 supabase-js는 오늘 처음이에요. 설치하면 npm warn 줄이 많이 나와요. eslint 플러그인끼리 버전이 맞지 않는다는 경고라 오늘 설치와는 상관없어요. added 15 packages와 found 0 vulnerabilities가 나오면 끝이에요. package.json의 dependencies에 두 줄이 생겨요. 버전은 찍은 날 기준이에요." + TERM)

o = [sec("min2")] + head(P2, ".env.local에 두 값을 더해요", BL)
RES["files"]["s115"][".env.example"] = RES["files"]["s115"][".env.example"].replace("App Frameworks", "Framework")
ex = ed("s115", ".env.example", 96, 196, 1100, 22, 6, 14)
o.append(ex.html())
o.append(ex.tint(1, li(ex, 11), 4, AUTH))
env = ["MENU_API_URL=http://localhost:8000", "NEXT_PUBLIC_SHOP_PHONE=02-123-4567", "DATABASE_URL=postgresql://postgres:***@127.0.0.1:57322/postgres",
       "NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:57321", "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_ACJW…"]
fe = Ed(96, 196 + ex.h + 30, 1100, env, fname=".env.local", fs=22, path="로컬 Supabase 값, 키는 가렸어요")
o.append(up(fe.html(), 2))
o.append(fe.tint(3, 3, 2, AUTH))
th, thh, _ = term(1250, 196, 574, [("dim", l) for l in LOG["dev-s114-env"][-1:]], 22, "next dev 터미널")
o.append(up(th, 4))
o.append(tag(1250, 196 + thh + 40, "저장하면 next dev가 다시 읽어요", NXS, 4, 26, False, w=574))
o.append(tag(1250, 560, "주소와 publishable 키는 Supabase 대시보드 Connect 창에서 복사해요", AUTH, 3, 26, False, w=574))
W("min2", o, "Next.js 9강에서 배운 대로 .env.local에 값을 넣어요. 위는 저장소에 올리는 .env.example이에요. 아래 두 줄이 오늘 더한 값이에요. NEXT_PUBLIC_SUPABASE_URL은 프로젝트 주소, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY는 publishable 키예요. 둘 다 Supabase 대시보드의 Connect 창에서 Framework 탭을 열고 Next.js와 App Router를 고르면 복사할 수 있어요. 아래 .env.local은 강사가 로컬 Supabase로 찍은 값이라 주소가 127.0.0.1이에요. 여러분은 클라우드 프로젝트의 https 주소를 넣어요. 키와 비밀번호는 가렸어요. 파일을 저장하면 next dev 터미널에 Reload env 줄이 찍히고 새 값을 읽어요. .env.example에는 진짜 값 대신 자리 표시만 적어요.")

o = [sec("min3")] + head(P2, "브라우저에 보여도 되는 키, 숨겨야 하는 키", BL)
cols = [("값", 640), ("어디에 두나", 380), ("이 값으로 할 수 있는 일", 708)]
rws = [("DATABASE_URL (2강)", "서버만, NEXT_PUBLIC_ 없음", "postgres 계정으로 모든 표를 읽고 써요"),
       ("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "브라우저에 실려도 돼요", "표 권한과 RLS가 허락한 것만 읽어요"),
       ("secret 키 (sb_secret_…)", "어디에도 넣지 않아요", "RLS를 건너뛰어요. 오늘은 쓰지 않아요")]
o.append(rows_table(96, 190, 1728, cols, rws, 25, 84, 22, {(0, 0): DATA, (1, 0): AUTH, (2, 0): ERRC}, mono_cols=(0,)))
d1 = tl("dataapi-1.txt")
rows = [("cmd", 'curl -s -i "$API/rest/v1/menus?select=*" -H "apikey: $PK" | sed -n \'1p;$p\'')] + [("out", l) for l in d1[1:3]] + \
       [("cmd", 'curl -s "$API/rest/v1/menus?select=id,name,price" -H "apikey: $SK"')] + [("out", l) for l in d1[7:11]]
th, thh, cy = term(96, 560, 1728, rows, 22, "터미널 · $PK는 publishable 키, $SK는 secret 키")
o.append(up(th, 1))
o.append(tag(1000, cy(2), "publishable 키: 빈 배열", AUTH, 2, 26))
o.append(tag(1000, cy(5), "secret 키: 네 줄이 다 와요", ERRC, 3, 26))
W("min3", o, "키가 셋이라 헷갈리기 쉬워요. 2강의 DATABASE_URL은 비밀번호가 들어 있는 연결 문자열이에요. postgres 계정으로 들어가서 모든 표를 마음대로 읽고 쓰니, NEXT_PUBLIC_을 붙이지 않고 서버에서만 읽어요. 오늘 더한 publishable 키는 이름에 NEXT_PUBLIC_이 붙어서 브라우저에 실려도 돼요. 이 키로 할 수 있는 일은 표 권한과 RLS가 허락한 것뿐이에요. 아래 첫 번째 curl이 그 증거예요. publishable 키로 menus를 달라고 하면 정책이 없으니 빈 배열이 와요. 1강에서 Grant API access 칸의 체크를 푼 프로젝트라면 표 권한부터 없어서 두 요청 모두 permission denied가 와요. 두 번째는 secret 키예요. RLS를 건너뛰어서 네 줄이 다 와요. 그래서 secret 키는 브라우저는 물론이고 어디에도 넣지 않아요. 표는 이미 서버의 pg로 읽고 있으니 secret 키가 필요한 곳이 없어요. 로컬 Supabase에서 찍었고 키는 변수로 가렸어요." + TERM)

o = [sec("min4")] + head(P2, "lib/supabase/server.ts: 서버에서 쓰는 Supabase", BL)
fs_ = ed("s115", "lib/supabase/server.ts", 96, 184, 1100, 17, 2, 30)
o.append(fs_.html())
o.append(fs_.tint(1, li(fs_, 7), 1, AUTH))
o.append(tag(1240, fs_.cy(li(fs_, 7)), "요청이 올 때 만들어요", AUTH, 1, 28))
o.append(fs_.tint(2, li(fs_, 11), 2, OR))
o.append(tag(1240, fs_.cy(li(fs_, 11)) + 12, ".env.local의 두 값", OR, 2, 28))
o.append(fs_.tint(3, li(fs_, 15), 3, NXS))
o.append(tag(1240, fs_.cy(li(fs_, 16)), "쿠키를 읽어요", NXS, 3, 28))
o.append(fs_.tint(4, li(fs_, 18), 9, NXS, 0.14))
o.append(tag(1240, fs_.cy(li(fs_, 22)), "쿠키를 써요. 서버 컴포넌트에서는 못 써서 넘겨요", NXS, 4, 26, w=580))
W("min4", o, "서버 쪽 Supabase를 만드는 함수예요. Supabase 문서의 Next.js 예제와 같은 모양이에요. createServerClient에 주소와 publishable 키를 넣고, 쿠키를 읽는 getAll과 쓰는 setAll을 알려 줘요. 로그인 정보가 쿠키에 있으니까요. 7번째 줄의 await connection()이 중요해요. 이 앱은 캐시 컴포넌트를 켜 두어서 Next가 페이지를 미리 그려 두려고 해요. 그런데 로그인 정보는 요청마다 달라요. connection()을 먼저 부르면 요청이 들어왔을 때 만들라고 Next에 알려 줘요. 이 줄을 빼면 어떻게 되는지는 5파트에서 실제 오류로 봐요. setAll의 try catch는 서버 컴포넌트에서는 쿠키를 쓸 수 없어서 넣었어요. 쿠키 새로 고침은 다음 장의 proxy가 맡아요." + PRET)

o = [sec("min5")] + head(P2, "lib/supabase/proxy.ts: 요청마다 세션을 새로 고쳐요", BL)
fa = ed("s115", "lib/supabase/proxy.ts", 96, 180, 900, 17, 3, 28)
fb = ed("s115", "lib/supabase/proxy.ts", 1020, 180, 804, 17, 28, 42)
o += [fa.html(), fb.html()]
o.append(fa.tint(1, li(fa, 13), 1, NXS))
o.append(fb.tint(1, li(fb, 32), 1, AUTH))
o.append(tag(1020, fb.top + fb.h + 40, "요청의 쿠키로 토큰을 확인하고, 곧 끝나면 새로 받아요", AUTH, 1, 26, False, w=804))
o.append(fa.tint(2, li(fa, 16), 3, OR))
o.append(tag(1020, fb.top + fb.h + 118, "setAll 앞쪽: 요청에 적어요. 이번 페이지가 새 토큰을 읽어요", OR, 2, 26, False, w=804))
o.append(fa.tint(3, li(fa, 20), 3, SBC))
o.append(tag(1020, fb.top + fb.h + 196, "setAll 뒤쪽: 응답에 적어요. 브라우저가 새 토큰을 저장해요", SBC, 3, 26, False, w=804))
o.append(fb.tint(4, li(fb, 35), 5, ERRC, 0.16))
o.append(tag(1020, fb.top + fb.h + 274, "로그인 안 했으면 /my-orders 대신 /login", ERRC, 4, 26, False, w=804))
W("min5", o, "proxy는 페이지보다 먼저 도는 코드예요. 여기서 하는 일은 두 가지예요. 첫째, 요청에 실린 쿠키로 Supabase를 만들고 getClaims를 불러요. 토큰이 곧 끝나면 이때 새 토큰을 받아요. 새 토큰을 쿠키에 적는 일은 setAll이 해요. 왼쪽 16번째 줄부터는 요청 쪽 쿠키에 적어요. 그래야 바로 뒤에 그릴 페이지가 새 토큰을 읽어요. 20번째 줄부터는 응답 쪽 쿠키에 적어요. 그래야 브라우저가 새 토큰을 저장하고 다음 요청에 실어 보내요. setAll을 비워 둬도 오류는 나지 않아서 빠뜨린 줄 모르기 쉬워요. 둘째, 로그인 안 한 사람이 /my-orders로 오면 /login으로 보내요. 31번째 줄 주석처럼 createServerClient와 getClaims 사이에는 다른 코드를 넣지 않아요. Supabase 문서가 이 순서를 지키라고 해요. 맨 위의 import 두 줄은 교안 실습 3에 있어요. 토큰이 새로 바뀌는 순간은 이 쪽의 실습 칸에서 넘겨 봐요." + PRET)
o = [sec("min6")] + head(P2, "proxy.ts는 프로젝트 맨 위에 둬요", BL)
fr = ed("s115", "proxy.ts", 96, 196, 1100, 22)
o.append(fr.html())
o.append(fr.tint(1, li(fr, 4), 3, NXS))
o.append(fr.tint(2, li(fr, 10), 1, GRAY, 0.25))
o.append(tag(96, fr.top + fr.h + 34, "그림 파일을 뺀 모든 요청에서 돌아요", GRAY, 2, 26, False))
ex_html, _, _ = explorer(1260, 196, 564, [(0, "app", "dir"), (0, "components", "dir"), (0, "lib", "open"), (1, "supabase", "open"), (2, "proxy.ts", "file"), (2, "server.ts", "file"),
                                       (0, "proxy.ts", "file", NXS), (0, "package.json", "file")], 24)
o.append(ex_html)
rows = [("cmd", f"curl -si http://{HOST}/my-orders | head -2")] + [("out", l) for l in tl("curl-myorders.txt")[:2]]
th, thh, _ = term(96, 790, 1100, rows, 22, "터미널 · 로그인하지 않고")
o.append(up(th, 3))
o.append(tag(1220, 790 + thh / 2 + 20, "페이지를 그리기 전에 돌려보내요", ERRC, 3, 26, w=600))
W("min6", o, "앞 장의 updateSession을 부르는 파일이 proxy.ts예요. 이 파일은 app 폴더 안이 아니라 프로젝트 맨 위, package.json 옆에 둬요. 오른쪽 탐색기처럼요. Next 16에서는 예전 middleware.ts의 새 이름이 proxy.ts예요. config의 matcher는 그림 파일과 _next의 정적 파일을 뺀 모든 요청이라는 뜻이에요. 로그인하지 않고 curl로 /my-orders를 부르면 307과 location: /login이 와요. proxy가 페이지를 그리기 전에 돌려보낸 거예요. 수업은 3000번 포트 기준으로 적었어요." + TERM)

o = [sec("min7")] + head(P2, "가입, 로그인, 로그아웃은 Server Action 세 개예요", BL)
fl = ed("s115", "app/login/actions.ts", 96, 184, 852, 18, 8, 26)
fr2 = ed("s115", "app/login/actions.ts", 972, 184, 852, 18, 27, 49)
o += [fl.html(), fr2.html()]
o.append(fl.tint(1, li(fl, 14), 4, AUTH))
o.append(fr2.tint(1, li(fr2, 33), 4, AUTH))
o.append(fr2.tint(1, li(fr2, 46), 1, AUTH))
o.append(fl.tint(2, li(fl, 18), 3, ERRC, 0.16))
o.append(fr2.tint(2, li(fr2, 37), 3, ERRC, 0.16))
o.append(fl.tint(3, li(fl, 21), 3, OR))
o.append(fl.tint(4, li(fl, 24), 2, NXS))
o.append(fr2.tint(4, li(fr2, 40), 2, NXS))
y = max(fl.top + fl.h, fr2.top + fr2.h) + 30
o.append(caption(y, "실패하면 Supabase가 준 메시지를 그대로 돌려주고, 성공하면 화면을 새로 그려 /my-orders로 보내요", 4, INK, 28))
W("min7", o, "Next.js 12강에서 배운 Server Action 모양 그대로예요. 첫 인자는 이전 상태, 둘째는 폼 데이터예요. 가입은 supabase.auth.signUp, 로그인은 signInWithPassword, 로그아웃은 signOut이에요. 셋 다 server.ts의 createClient로 만든 Supabase를 써요. 실패하면 error.message를 그대로 돌려줘요. 어떤 메시지가 오는지는 5파트에서 실제 화면으로 봐요. 가입했는데 세션이 없으면 메일 확인을 기다리는 중이라는 뜻이에요. 이 경우는 6파트에서 봐요. 성공하면 revalidatePath로 레이아웃을 새로 그리게 하고 /my-orders로 보내요. 위쪽 메뉴의 로그인 글자가 이메일로 바뀌어야 하니까요." + PRET)

o = [sec("min8")] + head(P2, "LoginForm: 버튼마다 다른 Action을 불러요", BL)
fx = ed("s115", "components/LoginForm.tsx", 96, 184, 1000, 18, 6, 13)
fy = ed("s115", "components/LoginForm.tsx", 96, 184 + fx.h + 20, 1000, 18, 31, 47)
o += [fx.html(), fy.html()]
o.append(fx.tint(1, li(fx, 7), 1, AUTH))
o.append(fx.tint(1, li(fx, 10), 1, NXS))
o.append(fy.tint(2, li(fy, 34), 1, NXS))
o.append(fy.tint(2, li(fy, 41), 1, AUTH))
wl = win(1130, 184, 694, "login-page", HOST + "/login", 0, 330)
o.append(wl.html())
o.append(outline(3, *wl.rect(38, 272, 80, 42), NXS))
o.append(outline(3, *wl.rect(128, 272, 100, 42), AUTH))
o.append(tag(1130, wl.y + wl.h + 40, "로그인 버튼은 signIn, 가입하기 버튼은 signUp", INK, 3, 26, False, w=694))
W("min8", o, "로그인 화면의 폼이에요. 폼 하나에 버튼이 둘이에요. useActionState를 두 번 불러서 signUp용과 signIn용을 따로 만들고, 각 버튼의 formAction에 하나씩 달아요. 그러면 어느 버튼을 눌렀는지에 따라 다른 Server Action이 돌아요. 메시지는 둘 중 내용이 있는 쪽을 보여 줘요. 오른쪽이 실제 /login 화면이에요. 위쪽 메뉴 맨 오른쪽에 로그인 링크가 보여요." + PRET + SHOT)

o = [sec("min9")] + head(P2, "a@example.com으로 가입하면 바로 로그인돼요", BL)
ws = win(96, 184, 860, "signup-a", HOST + "/my-orders", 0, 210)
o.append(ws.html())
o.append(outline(1, *ws.rect(662, 12, 292, 44), AUTH))
o.append(tag(1000, ws.pt(0, 34)[1], "위쪽 메뉴에 내 이메일", AUTH, 1, 28, False))
o.append(tag(1000, ws.pt(0, 186)[1], "proxy가 막지 않아 /my-orders가 열려요", INK, 1, 28, False, w=820))
dv = [l for l in LOG["dev-s115"] if "POST /login" in l][:1] + [l for l in LOG["dev-s115"] if "ƒ signUp" in l][:1]
th, thh, _ = term(96, 500, 1728, [("dim", dv[0]), ("out", dv[1])], 22, "next dev 터미널")
o.append(up(th, 2))
th2, thh2, cy2 = term(96, 500 + thh + 24, 1728, [("cmd", "psql \"$DB\" -c \"select id, email, created_at from auth.users\"")] + psql_rows(T["auth-users.txt"]), 22, "psql · 로컬 Supabase")
o.append(up(th2, 3))
o.append(tint(4, 112, cy2(3) - 17, 1696, 34, AUTH, 0.25))
W("min9", o, "이제 /login에서 a@example.com과 6자 이상 비밀번호를 넣고 가입하기를 눌러요. 비밀번호는 화면에 적지 않았어요. 로컬 Supabase는 메일 확인이 꺼져 있어서 가입하자마자 로그인돼요. 위쪽 메뉴의 로그인 자리에 a@example.com과 로그아웃 버튼이 생기고, /my-orders로 넘어가서 아직 주문이 없어요가 보여요. 이 화면은 다 만든 뒤에 찍었어요. 내 주문 페이지는 실습 6에서 만드니 지금은 없는 주소예요가 나와요. 주소가 /my-orders로 바뀌면 로그인된 거예요. 위쪽 메뉴의 이메일은 다음 쪽의 UserMenu까지 넣어야 보여요. 가운데는 next dev 터미널이에요. POST /login 줄 아래에 signUp이 불렸다는 줄이 찍혀요. 아래는 Supabase의 auth.users 표예요. 가입한 사람은 Supabase Auth가 이 표에 적어요. 맨 앞 id가 이 사람의 번호이고, 곧 주문 표의 user_id에 들어갈 값이에요. 클라우드에서는 대시보드의 Authentication 메뉴에서 같은 목록을 볼 수 있어요." + SHOT + TERM)

# =====================================================================================================================
# Part 3: one at a time
# =====================================================================================================================
o = [sec("p3menu")] + head(P3, "UserMenu: 위쪽 메뉴의 로그인 자리", NXS)
fu = ed("s115", "components/UserMenu.tsx", 96, 184, 1000, 20)
o.append(fu.html())
o.append(fu.tint(1, li(fu, 7), 2, AUTH))
o.append(fu.tint(2, li(fu, 10), 3, GRAY, 0.25))
o.append(fu.tint(3, li(fu, 15), 6, NXS, 0.16))
fly_ = ed("s115", "app/layout.tsx", 1130, 184, 694, 18, 36, 42)
o.append(fly_.html())
o.append(fly_.tint(4, li(fly_, 39), 3, OR))
wn = win(1130, 184 + fly_.h + 30, 694, "login-page", HOST + "/login", 0, 60)
wy = win(1130, wn.y + wn.h + 24, 694, "signup-a", HOST + "/my-orders", 0, 68)
o += [up(wn.html(), 2), up(wy.html(), 3)]
o.append(tag(1130, wy.y + wy.h + 40, "Suspense 안에서 요청 때 그려요", OR, 4, 26, False, w=694))
W("p3menu", o, "위쪽 메뉴 오른쪽에 붙는 UserMenu예요. 서버 컴포넌트라서 async로 쓰고 getClaims로 지금 로그인한 사람의 claims를 읽어요. 이메일이 없으면 로그인 링크를 보여 주고, 있으면 이메일과 로그아웃 버튼을 보여 줘요. 로그아웃 버튼은 form의 action에 signOut을 달아서 JavaScript 없이도 동작해요. 오른쪽 위는 layout.tsx에 넣은 모습이에요. UserMenu는 요청마다 다른 값을 쓰니 Suspense로 감싸요. 그 아래 두 줄은 로그인 전과 후의 실제 위쪽 메뉴예요. 메뉴 가운데 장바구니 글자는 ml-auto가 두 곳에 있어서 가운데로 밀려나 있어요." + PRET + SHOT)

o = [sec("p3cookie")] + head(P3, "로그인 정보는 쿠키 속 토큰이에요", NXS)
ck = sorted([c["name"] for c in RES["cookies"]], key=lambda s: (not s.endswith("auth-token"), len(s)))
o.append(say(96, 196, 800, "브라우저에 생긴 쿠키 (a로 로그인한 뒤)", SUB, 24))
for k, n in enumerate(ck):
    main_ = n.endswith("auth-token")
    o.append(chip(96, 246 + k * 66, e(n if len(n) < 44 else n[:40] + "…"), AUTH if main_ else GRAY, "", 24 if main_ else 20))
o.append(say(96, 540, 800, "sb-127-auth-token 값을 풀면 이런 칸이 있어요", SUB, 24, 1))
for k, n in enumerate(RES["session_keys"]):
    o.append(chip(96 + (k % 3) * 270, 594 + (k // 3) * 76, e(n), AUTH if n == "access_token" else GRAY, fade(1), 22))
cl = [("iss", f'"{CL["iss"]}"'), ("sub", f'"{CL["sub"]}"'), ("aud", f'"{CL["aud"]}"'), ("exp", str(CL["exp"])), ("email", f'"{CL["email"]}"'),
      ("role", f'"{CL["role"]}"'), ("session_id", f'"{CL["session_id"][:8]}…"'), ("is_anonymous", str(CL["is_anonymous"]).lower())]
lines = [S("punc", "{")] + [f'  {S("str", chr(34) + k_ + chr(34))}{S("punc", ": ")}{S("num" if not v.startswith(chr(34)) else "str", v)}{S("punc", ",") if i < len(cl) - 1 else ""}' for i, (k_, v) in enumerate(cl)] + [S("punc", "}")]
cc_html, cch, ccy = code_card(1000, 236, 824, lines, 20, rise(2), "access_token의 claims", "JSON", "서명 " + RES["jwt_alg"])
o.append(cc_html)
o.append(tint(3, 1016, ccy(2) - 16, 792, 32, AUTH, 0.3))
o.append(tag(1000, 236 + cch + 40, "sub가 이 사람의 번호, auth.users의 id와 같아요", AUTH, 3, 26, False, w=824))
W("p3cookie", o, "로그인하면 브라우저에 쿠키가 생겨요. 이름이 sb로 시작하고 auth-token으로 끝나는 쿠키가 로그인 정보예요. 127은 로컬 주소에서 따온 부분이라 클라우드에서는 프로젝트 이름이 들어가요. code-verifier로 끝나는 쿠키들은 로그인 과정에서 쓰는 보조 값이에요. auth-token의 값을 풀면 access_token, refresh_token, user 같은 칸이 나와요. access_token은 JWT라는 서명된 토큰이에요. 그 안의 claims를 풀어 보면 오른쪽과 같아요. sub가 사용자 번호이고 앞 장 auth.users의 id와 같아요. exp는 끝나는 시각이고, 이 토큰은 3600초 동안 써요. phone, app_metadata 같은 칸은 줄였어요. 토큰 전체와 refresh_token은 화면에 싣지 않았어요.")

o = [sec("p3claims")] + head(P3, "getClaims는 서명을 확인하고, getSession은 믿어요", NXS)
w1 = win(96, 184, 860, "forge-getsession", HOST + "/menu", 0, 150)
w2 = win(964, 184, 860, "forge-getclaims", HOST + "/menu", 0, 150)
o += [w1.html(), w2.html()]
o.append(outline(1, *w1.rect(662, 12, 292, 44), ERRC))
o.append(outline(2, *w2.rect(856, 8, 96, 42), AUTH))
f1 = ed("e_getsession", "components/UserMenu.tsx", 96, w1.y + w1.h + 24, 860, 21, 6, 8, path="getSession을 쓴 UserMenu")
f2 = ed("s115", "components/UserMenu.tsx", 964, w2.y + w2.h + 24, 860, 21, 6, 8, path="3강의 UserMenu")
o += [up(f1.html(), 1), up(f2.html(), 2)]
o.append(tag(96, f1.top + f1.h + 30, "b라고 믿어요", ERRC, 1, 26, False))
o.append(tag(964, f2.top + f2.h + 30, "서명이 안 맞아 로그인 안 한 사람으로 봐요", AUTH, 2, 26, False))
wl_ = [l for l in LOG["dev-e_getsession"] if l.startswith("Using the user object")][0]
parts = [wl_[:wl_.index("This value")].strip(), wl_[wl_.index("This value"):wl_.index("Use supabase")].strip(), wl_[wl_.index("Use supabase"):].strip()]
th, thh, _ = term(96, f1.top + f1.h + 80, 1728, [("warn", s) for s in parts], 18, "getSession을 쓴 next dev 터미널 (한 줄을 세 줄로 나눴어요)")
o.append(up(th, 3))
W("p3claims", o, "왜 getSession이 아니라 getClaims를 쓰는지 실험으로 봐요. a로 로그인해서 받은 쿠키를 꺼내, 토큰과 user 칸의 이메일만 b@example.com으로 바꿨어요. 서명은 그대로 두었으니 서명과 내용이 맞지 않는 쿠키예요. 이 쿠키를 넣고 /menu를 열었어요. 왼쪽은 UserMenu에서 getSession을 쓴 경우예요. 쿠키에 적힌 대로 b@example.com이라고 보여 줘요. 오른쪽은 3강의 getClaims예요. 토큰의 서명을 확인하고, 맞지 않으니 로그인 안 한 사람으로 보고 로그인 링크를 보여 줘요. getSession을 쓰면 터미널에 아래 경고도 찍혀요. 쿠키에서 바로 온 값이라 진짜가 아닐 수 있다는 내용이에요. 그래서 서버에서 사람을 확인할 때는 getClaims를 써요. getClaims는 키로 서명을 확인하고, 필요할 때만 Auth 서버에 물어요." + SHOT + TERM)

o = [sec("p3sql")] + head(P3, "db/orders.sql: 주문 표를 만들어요", NXS)
fq = sqled("db/orders.sql", 96, 184, 1140, 22)
o.append(fq.html())
o.append(fq.tint(1, li(fq, 4), 1, AUTH))
o.append(tag(1270, fq.cy(li(fq, 4)), "auth.users의 id를 가리켜요", AUTH, 1, 26, w=554))
o.append(fq.tint(2, li(fq, 5), 3, OR))
o.append(tag(1270, fq.cy(li(fq, 6)), "Next.js 19강의 주문과 같은 칸", OR, 2, 26))
o.append(fq.tint(3, li(fq, 13), 1, SBC))
o.append(tag(1270, fq.cy(li(fq, 13)), "RLS를 켜고 정책은 만들지 않아요", SBC, 3, 26, w=554))
th, thh, _ = term(96, fq.top + fq.h + 30, 1140, [("cmd", 'psql "$DB" -f db/orders.sql')] + [("ok", l) for l in tl("orders-sql.txt")], 22, "psql · 로컬 Supabase")
o.append(up(th, 4))
W("p3sql", o, "주문을 담을 orders 표예요. 2강의 db/menus.sql처럼 Supabase SQL Editor에 붙여 넣고 Run을 눌러요. 칸은 Next.js 19강의 주문과 거의 같아요. customer는 손님이 적은 이름, items는 담은 메뉴를 JSON 그대로 담는 jsonb, total은 합계, status는 준비 중이나 완료예요. 새로 생긴 칸은 user_id예요. auth.users의 id를 가리켜서 이 주문을 누가 했는지 적어요. 가입한 사람이 지워지면 주문은 남기고 user_id만 비워요. 마지막 줄에서 RLS를 켜요. menus처럼 정책은 만들지 않아요. 그래서 브라우저용 API로는 아무것도 읽을 수 없어요. 아래는 강사가 로컬에서 psql로 같은 파일을 실행한 결과예요.")

o = [sec("p3data")] + head(P3, "data/orders.ts: 함수 이름은 그대로, 안만 pg로 바꿔요", NXS)
da = ed("s115", "data/orders.ts", 96, 184, 860, 19, 44, 59)
db_ = ed("s115", "data/orders.ts", 980, 184, 844, 19, 62, 67)
dc = ed("s115", "data/orders.ts", 980, 184 + db_.h + 24, 844, 19, 80, 86)
o += [da.html(), db_.html(), dc.html()]
o.append(da.tint(1, li(da, 45), 1, GRAY, 0.25))
o.append(da.tint(2, li(da, 52), 1, AUTH, 0.22))
o.append(da.tint(2, li(da, 55), 2, AUTH))
o.append(db_.tint(3, li(db_, 66), 1, OR))
o.append(dc.tint(3, li(dc, 82), 4, OR))
y = max(da.top + da.h, dc.top + dc.h) + 34
o.append(caption(y, "getMyOrders는 where user_id = $1로 그 사람 줄만, addOrder는 받은 userId를 user_id 칸에 넣어요", 4, INK, 28))
W("p3data", o, "data/orders.ts는 Next.js 19강에서 JSON 파일을 읽고 쓰던 곳이에요. 함수 이름은 그대로 두고 안만 2강의 pg Pool로 바꿨어요. getOrders는 모든 주문을 읽어서 주문 현황과 관리 화면이 그대로 써요. 새로 생긴 getMyOrders는 where user_id = $1로 한 사람의 주문만 읽어요. $1 자리에 값을 따로 넘기니 2강에서 본 것처럼 SQL에 문자열을 이어 붙이지 않아요. 52번째 줄 주석이 핵심이에요. userId는 폼이 아니라 로그인 토큰의 sub에서 꺼낸 값만 넘겨요. addOrder에는 세 번째 인자 userId가 생겼어요. 기본값이 null이라 예전처럼 두 인자로 불러도 돌아가요. 그 값을 insert의 user_id 칸에 넣어요." + PRET)

o = [sec("p3crud")] + head(P3, "주문 상태 바꾸기와 지우기도 함수 이름은 그대로, SQL만 바꿔요", NXS)
fu = ed("s115", "data/orders.ts", 96, 184, 1120, 22, 89, 104)
o.append(fu.html())
o.append(fu.tint(1, li(fu, 95), 1, OR))
o.append(tag(1250, fu.cy(li(fu, 95)), "where id = $1로 그 주문만 바꾸고, returning으로 바뀐 줄을 돌려받아요", OR, 1, 26, w=574))
o.append(fu.tint(2, li(fu, 98), 1, GRAY, 0.25))
o.append(tag(1250, fu.cy(li(fu, 98)), "없는 번호면 rows가 비어서 undefined", GRAY, 2, 26, w=574))
o.append(fu.tint(3, li(fu, 102), 1, ERRC, 0.18))
o.append(tag(1250, fu.cy(li(fu, 102)), "delete도 where id = $1로 한 줄만 지워요", ERRC, 3, 26, w=574))
o.append(fu.tint(4, li(fu, 103), 1, SBC))
o.append(tag(1250, fu.cy(li(fu, 103)), "rowCount는 지운 줄 수, 0이면 false", SBC, 4, 26, w=574))
o.append(caption(fu.top + fu.h + 40, "두 함수 안만 pg로 바꿔요. 이 함수를 부르는 PATCH와 DELETE에는 조금 뒤에 사장님 확인을 넣어요", 5, INK, 28))
W("p3crud", o, "같은 data/orders.ts의 아래쪽이에요. 주문 상태를 바꾸는 updateOrderStatus와 주문을 지우는 deleteOrder도 이름과 인자는 Next.js 19강 그대로 두고 안만 pg로 바꿨어요. updateOrderStatus는 update 문에서 status를 $2로, 고를 주문을 $1로 넘겨요. where id = $1이 없으면 표의 모든 주문이 바뀌니 꼭 붙여요. returning을 붙이면 바뀐 줄을 다시 select하지 않고 바로 돌려받아요. 없는 번호면 rows가 비어서 undefined를 돌려줘요. deleteOrder는 delete 문으로 그 번호의 줄을 지우고, pg가 알려 주는 rowCount로 지운 줄이 있었는지 봐요. 0이면 false예요. Next.js 14강에서 만든 PATCH와 DELETE route는 이 두 함수의 결과가 undefined나 false일 때 404를 보내니, 그 부분은 그대로 둬요. 그런데 이 route는 누가 부르는지 보지 않아서, 지금은 로그인하지 않은 사람도 남의 주문을 바꾸고 지울 수 있어요. 세 장 뒤에서 사장님만 부르게 막아요." + PRET)

o = [sec("p3cart")] + head(P3, "주문할 때 누가 주문하는지는 서버가 꺼내요", NXS)
fc = ed("s115", "app/cart/actions.ts", 96, 184, 940, 21, 46, 60)
o.append(fc.html())
o.append(fc.tint(1, li(fc, 47), 3, AUTH))
o.append(fc.tint(2, li(fc, 50), 3, ERRC, 0.16))
o.append(fc.tint(3, li(fc, 55), 5, OR))
wc = win(1070, 184, 754, "cart-anon", HOST + "/cart", 60, 420)
o.append(up(wc.html(), 2))
o.append(outline(2, *wc.rect(14, 386, 230, 28), ERRC))
o.append(tag(1070, wc.y + wc.h + 40, "로그인하지 않고 주문하기를 누르면", ERRC, 2, 26, False, w=754))
o.append(caption(fc.top + fc.h + 40, "폼에는 이름과 메뉴만 있어요. 사용자 번호는 서버가 쿠키의 토큰에서 꺼내요", 4, INK, 28, w=940))
W("p3cart", o, "장바구니의 placeOrder예요. Next.js 11강에서 만든 Server Action에 몇 줄을 더했어요. zod 검사가 끝난 뒤 getClaims로 지금 로그인한 사람의 sub를 꺼내요. 없으면 로그인하고 주문해 주세요를 돌려줘요. 오른쪽이 로그인하지 않고 주문하기를 누른 실제 화면이에요. 이름 칸에 민수를 적었지만 주문은 들어가지 않아요. sub가 있으면 addOrder의 세 번째 인자로 넘겨요. 폼에는 이름과 메뉴만 있고, 누가 주문하는지는 폼에 없어요. 이게 오늘의 가장 중요한 규칙이에요." + PRET + SHOT)

o = [sec("p3ab")] + head(P3, "a와 b가 같은 이름으로 주문해도 서로 안 보여요", NXS)
w1 = win(96, 260, 860, "my-a", HOST + "/my-orders", 0, 215)
w2 = win(964, 260, 860, "my-b", HOST + "/my-orders", 0, 215)
o.append(say(96, 196, 860, "a로 로그인 · 아메리카노 2잔 · 이름 민수", AUTH, 28))
o.append(say(964, 196, 860, "b로 로그인 · 모카 1잔 · 이름 민수", AUTH, 28, 1))
o.append(w1.html())
o.append(up(w2.html(), 1))
o.append(outline(2, *w1.rect(20, 176, 420, 22), AUTH))
o.append(outline(2, *w2.rect(20, 176, 330, 22), AUTH))
o.append(caption(w1.y + w1.h + 50, "/my-orders는 getClaims의 sub로 getMyOrders를 불러요. 같은 페이지인데 사람마다 다른 줄이 나와요", 3, INK, 30))
o.append(caption(w1.y + w1.h + 150, "로그아웃하고 /my-orders로 가면 proxy가 /login으로 보내요", 4, SUB, 28))
W("p3ab", o, "두 계정으로 실험해요. a@example.com으로 아메리카노 2잔을 주문하고, 로그아웃한 뒤 b@example.com으로 가입해서 모카 1잔을 주문했어요. 둘 다 이름 칸에는 일부러 민수를 적었어요. 1파트에서 가릴 수 없던 바로 그 상황이에요. 이제 a의 내 주문에는 1번만, b의 내 주문에는 2번만 보여요. 페이지 코드는 하나인데, 요청마다 쿠키의 토큰이 다르니 sub도 다르고 getMyOrders가 고르는 줄도 달라요. 로그아웃하면 /login으로 가고, 그 상태로 /my-orders를 열면 proxy가 다시 /login으로 보내요." + SHOT)

o = [sec("p3all")] + head(P3, "표에는 둘 다 있고, 전부 다루는 화면과 API는 사장님만 써요", NXS)
q_ = "select o.id, u.email, o.customer, o.items, o.total from orders o left join auth.users u on u.id = o.user_id order by o.id"
th, thh, cy = term(96, 184, 1728, [("cmd", f'psql "$DB" -c "{q_}"')] + psql_rows(T["orders-join.txt"]), 19, "psql · 로컬 Supabase (postgres 계정)")
o.append(th)
o.append(tint(1, 112, cy(3) - 15, 1696, 29, AUTH, 0.22))
o.append(tint(1, 112, cy(4) - 15, 1696, 29, AUTH, 0.22))
# src/ holds the code of README step 7; it is not in tag s115
src_ = open(os.path.join(HERE, "..", "src", "lib", "auth.ts")).read().rstrip("\n").split("\n")
a_ = next(k for k, l in enumerate(src_) if l.startswith("export function isAdmin"))
fa = Ed(96, 184 + thh + 26, 940, src_[a_:], fname="auth.ts", fs=20, start=a_ + 1, path="next-cafe › lib › auth.ts", clip=True, min_fs=16)
o.append(up(fa.html(), 2))
o.append(fa.tint(2, 1, 1, AUTH))
o.append(fa.tint(3, 9, 2, ERRC, 0.18))
gu = [("cmd", "curl -s localhost:3000/api/orders"), ("err", '{"error":"로그인해 주세요"}'),
      ("cmd", "curl -s -X DELETE localhost:3000/api/orders/1"), ("err", '{"error":"로그인해 주세요"}')]
tg, tgh, cg = term(1070, fa.top, 754, gu, 21, "터미널 · 쿠키 없이 부르면 401")
o.append(up(tg, 3))
y = fa.top + tgh + 24
o.append(say(1070, y, 754, "손님 b로 로그인해도 403이에요", ERRC, 28, 4))
o.append(say(1070, y + 56, 754, "주문 API와 /admin의 Server Action 맨 앞에서 확인하고, 화면은 proxy가 돌려보내요", INK, 26, 5, 400))
W("p3all", o, "관리자 계정인 postgres로 표 전체를 보면 두 줄이 다 있어요. user_id를 auth.users와 이어 붙이면 1번은 a, 2번은 b의 주문이에요. 이름은 둘 다 민수지만 user_id로 정확히 가려져요. 그런데 모든 주문을 읽는 주문 현황과 주문 API, 메뉴를 고치는 관리 화면은 아직 아무나 쓸 수 있어요. 로그인하지 않은 curl로도 남의 주문을 읽고 지울 수 있었어요. 그래서 배포하기 전에 lib/auth.ts를 만들어요. isAdmin은 로그인한 사람의 번호가 env의 ADMIN_USER_ID와 같은지 봐요. 앞의 Boolean(userId)를 빼면 두 값이 모두 undefined일 때 통과해 버려요. denyUnlessAdmin은 로그인하지 않았으면 401, 손님이면 403을 돌려줘요. 이 확인을 주문 API의 GET, PATCH, DELETE와 관리 화면의 Server Action 세 개 맨 앞에 넣어요. Next.js 7강에서 만든 캐시 비우기 주소 /api/revalidate/menus와 /api/revalidate/notice에도 넣어요. 주문을 받는 POST는 로그인했는지 보고 sub를 user_id로 넘겨요. /admin과 /orders 화면은 proxy가 돌려보내지만, API와 Server Action은 화면 없이도 부를 수 있어서 안에서 한 번 더 확인해요. 고치는 자리는 교안 실습 7에 있어요. 위 터미널 줄은 로컬 Supabase에서, 아래 curl 줄은 로컬에서 띄운 앱에서 실제로 받은 결과이고, 터미널 창은 그림이에요.")

o = [sec("p3rls")] + head(P3, "브라우저용 API로 orders를 부르면 무엇이 올까요", NXS)
d2 = tl("dataapi-2.txt")
SED = " | sed -n '1p;$p'"
rows = [("cmd", 'curl -s -i "$API/rest/v1/orders?select=*" -H "apikey: $PK"' + SED), ("out", ""), ("out", ""), ("out", ""),
        ("cmd", 'curl -s -i "$API/rest/v1/orders?select=*" -H "apikey: $PK" \\'), ("cont", '  -H "Authorization: Bearer $TOK"' + SED), ("out", ""), ("out", ""), ("out", ""),
        ("cmd", 'curl -s -i "$API/rest/v1/orders" -H "apikey: $PK" -H "Authorization: Bearer $TOK" \\'),
        ("cont", '  -H "Content-Type: application/json" -d \'{"customer":"민수","items":[],"total":0}\'' + SED), ("out", ""), ("out", "")]
th, thh, cy = term(96, 184, 1728, rows, 20, "터미널 · $PK는 publishable 키, $TOK는 a로 로그인해 받은 토큰, sed로 첫 줄과 끝 줄만")
o.append(th)
for i, a_, b_, od in [(1, d2[1], d2[2], 1), (6, d2[4], d2[5], 2), (11, d2[7], d2[8], 3)]:
    for j, txt in enumerate((a_, b_)):
        col = TERM_COL["err"] if "403" in a_ else (TERM_COL["ok"] if j else TERM_COL["out"])
        o.append(p(f"position:absolute;left:120px;top:{cy(i + j) - 15:.0f}px;font-family:{MONO};font-size:{20 if len(txt) < 110 else 18}px;line-height:30px;white-space:pre;color:{col}", e(txt), fade(od)))
o.append(say(1400, cy(1) - 20, 420, "로그인 없이", "#8B949E", 26, 1))
o.append(say(1400, cy(6) - 20, 420, "a의 토큰을 실어도", "#8B949E", 26, 2))
o.append(say(1500, cy(11) - 20, 320, "넣으려 해도", "#8B949E", 26, 3))
o.append(caption(184 + thh + 34, "정책이 없으니 읽기도 쓰기도 막혀요. 표 권한까지 없는 프로젝트라면 세 번 모두 permission denied for table orders예요", 4, SBC, 28))
W("p3rls", o, "예측해 봐요. publishable 키로 브라우저용 API에 orders를 달라고 하면 무엇이 올까요. 이 API는 표 권한, GRANT를 준 표만 열어 줘요. 이 화면은 새 표에 권한을 저절로 주는 로컬 프로젝트에서 받았어요. 로그인 없이 부르면 200과 빈 배열이 와요. a로 로그인해서 받은 토큰을 실어도 빈 배열이에요. a의 주문이 표에 있는데도요. 주문을 넣으려고 하면 403과 row-level security policy를 어겼다는 메시지가 와요. RLS를 켜고 정책을 하나도 만들지 않았기 때문이에요. 정책이 없으면 RLS는 아무것도 허락하지 않아요. 1강에서 Grant API access 칸의 체크를 푼 프로젝트라면 표 권한부터 없어서, 세 요청 모두 permission denied for table orders 오류가 와요. 빈 배열이면 정책이 없는 것이고, permission denied면 표 권한이 없는 거예요. 어느 쪽이든 orders 표는 브라우저에서 직접 부를 수 없고, Next 서버의 pg로만 읽고 써요. 토큰은 a의 비밀번호로 Auth의 token 주소에서 받았고, 키와 토큰은 변수로 가렸어요. 응답 머리글이 길어서 sed로 상태 줄과 본문 줄만 남겼어요." + TERM)

o = [sec("p3roles")] + head(P3, "역할을 나눠요: 로그인은 Auth, 표는 서버의 pg", NXS)
o.append(panel(96, 200, 840, 330, "supabase-js + publishable 키", AUTH, None, "lib/supabase/server.ts, proxy.ts"))
for k, t_ in enumerate(["signUp · signInWithPassword · signOut", "getClaims() → claims.sub"]):
    o.append(pill(136, 320 + k * 86, 760, t_, AUTH, 1, 24))
o.append(panel(984, 200, 840, 330, "pg Pool + DATABASE_URL", DATA, None, "lib/db.ts, data/*.ts"))
for k, t_ in enumerate(["getMyOrders(userId) · where user_id = $1", "addOrder(customer, lines, userId)"]):
    o.append(pill(1024, 320 + k * 86, 760, t_, DATA, 2, 24))
o.append(arrow(936, 450, 984, 450, NXS, 3, 5, 16))
o.append(nbox(96, 580, 1728, 150, "권한 확인은 서버 코드가 해요", NXS, "postgres 계정은 RLS를 건너뛰어요. 그래서 sub로 where를 거는 쪽이 서버 코드예요", 3, fs=34, submono=False))
o.append(nbox(96, 780, 1728, 150, "브라우저용 Data API (publishable 키)", GRAY, "표 권한이나 RLS 정책이 없어서 menus도 orders도 읽지 못해요", 4, fs=30, submono=False))
W("p3roles", o, "오늘 쓴 도구를 역할로 나눠 봐요. supabase-js는 로그인에만 써요. 가입, 로그인, 로그아웃, 그리고 지금 누구인지 확인하는 getClaims예요. 표는 2강처럼 pg가 DATABASE_URL로 읽고 써요. 이 연결은 postgres 계정이라 RLS를 건너뛰어요. 그래서 누구 줄을 보여 줄지는 데이터베이스가 아니라 서버 코드가 정해요. getClaims에서 꺼낸 sub를 where user_id = $1에 넣는 거예요. 브라우저용 Data API는 RLS를 켜고 정책을 두지 않아 문을 닫아 두었어요. 표 권한까지 없는 프로젝트라면 그보다 먼저 막혀요. 4강의 사진 올리기도 같은 나눔으로 가요. Storage는 supabase-js로, 표는 pg로요.")

# =====================================================================================================================
# Part 4: comparison
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "Next.js 19강의 주문과 3강의 주문", RC)
cols = [("", 420), ("Next.js 19강 (2강 끝)", 600), ("3강", 708)]
rws = [("주문을 두는 곳", "data/orders.json 파일", "Supabase orders 표 (pg)"),
       ("누가 주문했나", "이름 칸 customer만", "user_id = getClaims의 sub"),
       ("로그인 안 하고 주문", "그대로 들어가요", "화면도 API도 받지 않아요"),
       ("내 주문만 보기", "없어요", "/my-orders · where user_id = $1"),
       ("배포한 서버에서", "파일을 함께 쓰지 못해요", "어느 서버든 같은 표를 읽어요"),
       ("주문 현황 · 관리", "누구나 열어요", "사장님만 · ADMIN_USER_ID")]
colors = {(k, 2): AUTH for k in range(6)}
colors.update({(k, 0): SUB for k in range(6)})
o.append(rows_table(96, 196, 1728, cols, rws, 28, 100, 24, colors))
W("cmp1", o, "Next.js 19강과 오늘을 한 표로 비교해요. 주문은 파일에서 표로 옮겼어요. 누가 주문했는지는 이름 칸이 아니라 user_id로 알아요. 로그인하지 않으면 장바구니 화면도 /api/orders도 주문을 받지 않아요. 로그인한 사람은 /my-orders에서 자기 주문만 봐요. 표는 데이터베이스에 있으니 배포한 서버가 몇 대든 같은 줄을 읽어요. 주문 현황과 관리 화면은 ADMIN_USER_ID에 적은 사장님만 열어요. 로그인만 확인하면 모자라요. 방금 가입한 손님도 로그인한 사람이라서, 남의 주문을 읽고 지우는 일은 사장님인지까지 봐야 해요.")

o = [sec("cmp2")] + head(P4, "user_id를 폼으로 받으면 누구든 바꿀 수 있어요", RC)
fv = ed("e_form_user_id", "app/cart/actions.ts", 96, 184, 900, 21, 45, 50, path="잘못된 예 · app/cart/actions.ts")
o.append(fv.html())
o.append(fv.tint(1, li(fv, 47), 1, ERRC, 0.3))
hid = RES["texts"]["formuid_hidden"]
hid_s = hid[:hid.index('value="') + 16] + '…">'
o.append(chip(96, fv.top + fv.h + 30, e(hid_s), ERRC, rise(2), 20))
o.append(say(96, fv.top + fv.h + 100, 900, "a로 로그인한 채, DevTools에서 이 값을 b의 id로 바꾸고 주문했어요", INK, 26, 2))
wf1 = win(1030, 184, 794, "formuid-a", HOST + "/cart", 60, 290)
wf2 = win(1030, 184 + wf1.h + 20, 794, "formuid-b", HOST + "/my-orders", 60, 240)
o.append(up(wf1.html(), 3))
o.append(up(wf2.html(), 4))
o.append(outline(4, *wf2.rect(20, 176, 330, 22), ERRC))
q2 = "select o.id, u.email, o.items from orders o join auth.users u on u.id = o.user_id order by o.id"
rows = [("cmd", f'psql "$DB" -c "{q2}"')] + psql_rows(T["orders-formuid.txt"])[:5]
th, thh, cy = term(96, max(wf2.y + wf2.h, fv.top + fv.h + 150) + 24, 1728, rows, 19, "psql · 로컬 Supabase")
o.append(up(th, 5))
o.append(tint(5, 112, cy(5) - 15, 1696, 29, ERRC, 0.3))
W("cmp2", o, "누가 주문하는지를 폼으로 받으면 어떻게 될까요. 일부러 잘못 만든 코드로 실험했어요. 장바구니 페이지가 로그인한 사람의 id를 숨은 input에 넣어 두고, placeOrder는 그 값을 formData에서 꺼내요. a로 로그인한 채 브라우저 DevTools에서 숨은 input의 값을 b의 id로 바꾸고 녹차 3잔을 주문했어요. 화면에는 4번 주문을 받았어요가 떠요. 그런데 b로 로그인해서 내 주문을 열면 b가 하지 않은 4번 녹차 3잔이 있어요. 표에서도 4번 줄의 주인은 b예요. 폼의 값은 브라우저에서 온 것이라 손님이 얼마든지 바꿀 수 있어요. 3번이 비어 있는 건 앞 실험에서 Data API로 넣으려다 막힌 시도가 번호 하나를 썼기 때문이에요." + SHOT + TERM)

o = [sec("cmp3")] + head(P4, "누구 것인지는 서명된 토큰에서 꺼내요", RC)
fv2 = ed("e_form_user_id", "app/cart/actions.ts", 96, 240, 852, 20, 45, 50, path="잘못된 예")
fg = ed("s115", "app/cart/actions.ts", 972, 240, 852, 20, 46, 52, path="3강")
o.append(flag(96, 184, "폼에서 받기", ERRC))
o.append(flag(972, 184, "토큰에서 꺼내기", AUTH))
o += [fv2.html(), fg.html()]
o.append(fv2.tint(1, li(fv2, 47), 1, ERRC, 0.3))
o.append(fg.tint(1, li(fg, 47), 3, AUTH, 0.3))
y = max(fv2.top + fv2.h, fg.top + fg.h) + 40
cols = [("", 400), ("폼에서 받기", 640), ("토큰에서 꺼내기", 688)]
rws = [("값이 오는 곳", "브라우저가 보낸 폼", "쿠키의 access_token, getClaims"),
       ("손님이 바꾸면", "바꾼 값 그대로 들어가요", "서명이 안 맞아 로그인 안 한 사람"),
       ("내 주문 읽기", "getMyOrders(폼 값)", "getMyOrders(claims.sub)")]
o.append(rows_table(96, y, 1728, cols, rws, 26, 84, 22, {(0, 1): ERRC, (1, 1): ERRC, (0, 2): AUTH, (1, 2): AUTH, (2, 2): AUTH}, attrs=rise(2)))
W("cmp3", o, "두 방법을 나란히 놓았어요. 왼쪽은 폼에서 받는 잘못된 예, 오른쪽이 3강의 코드예요. 오른쪽은 쿠키의 토큰을 getClaims로 확인해서 sub를 꺼내요. 손님이 쿠키 속 이메일이나 번호를 바꾸면 서명이 맞지 않아 getClaims가 받아 주지 않아요. 3파트에서 본 실험 그대로예요. 그래서 서버 코드에서 사용자 번호는 언제나 getClaims의 sub에서만 가져와요. 주문을 넣을 때도, 내 주문을 읽을 때도요." + PRET)

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "로그인 화면에서 실제로 본 메시지", ERRC)
for k, (sh, t_) in enumerate([("err-wrongpw", "틀린 비밀번호로 로그인"), ("err-exists", "이미 가입한 a로 또 가입"), ("err-short", "비밀번호 3자로 가입")]):
    x = 96 + k * 584
    o.append(say(x, 190, 560, t_, INK, 26, k + 1))
    wv = win(x, 240, 560, sh, HOST + "/login", 150, 380)
    o.append(up(wv.html(), k + 1))
    o.append(outline(k + 1, *wv.rect(16, 326, 388, 28), ERRC))
fz = ed("s115", "app/login/actions.ts", 96, 560, 900, 22, 17, 20)
o.append(up(fz.html(), 4))
o.append(fz.tint(4, li(fz, 19), 1, ERRC, 0.25))
o.append(say(1030, 580, 794, "메시지는 Supabase Auth가 준 영어 그대로예요. error.message를 돌려주니까요", INK, 28, 4))
o.append(say(1030, 720, 794, "한국어로 보여 주려면 메시지마다 바꿔 주는 코드를 따로 써야 해요", SUB, 26, 5, 400))
W("er1", o, "로그인 화면에서 자주 만나는 메시지 셋이에요. 모두 실제로 눌러서 나온 화면이에요. 비밀번호를 틀리면 Invalid login credentials가 나와요. 가입하지 않은 이메일로 로그인해도 같은 메시지예요. 어느 쪽이 틀렸는지 알려 주지 않는 건 남의 가입 여부를 캐지 못하게 하려는 거예요. 이미 가입한 a@example.com으로 가입하기를 누르면 User already registered가 나와요. 이때는 로그인 버튼을 누르면 돼요. 비밀번호를 6자보다 짧게 쓰면 Password should be at least 6 characters.가 나와요. 모두 Supabase Auth가 준 문장을 error.message로 그대로 보여 준 거예요." + SHOT + PRET)

o = [sec("er2")] + head(P5, "connection()을 빼면 Date.now() 오류가 나요", ERRC)
fk = ed("s115", "lib/supabase/server.ts", 96, 184, 860, 22, 4, 8)
o.append(fk.html())
o.append(fk.tint(1, li(fk, 7), 1, ERRC, 0.3))
o.append(tag(96, fk.top + fk.h + 34, "이 줄을 지우고 로그인해서 /my-orders를 열면", ERRC, 1, 26, False))
nl = LOG["dev-e_no_connection"]
i0 = next(i for i, l in enumerate(nl) if l.startswith("Error: Route"))
rows = [("err", nl[i0]), ("out", nl[i0 + 1]), ("dim", nl[i0 + 8]), ("out", nl[i0 + 11])]
th, thh, cy = term(96, 490, 1728, rows, 20, "next dev 터미널")
o.append(up(th, 2))
wk = win(1000, 184, 824, "noconn", HOST + "/my-orders", 520, 640)
o.append(up(wk.html(), 3))
o.append(outline(3, *wk.rect(16, 590, 160, 40), ERRC))
o.append(caption(490 + thh + 40, "화면은 나오지만 Next가 오류를 알려요. 로그인 정보는 요청마다 다르니 요청 때 만들라고 connection()을 먼저 불러요", 4, INK, 28))
W("er2", o, "server.ts의 await connection()을 지우면 어떻게 될까요. 로그인하고 /my-orders를 열면 화면은 멀쩡히 나와요. 그런데 next dev 터미널에 Date.now()라는 불안정한 값을 미리 그리는 중에 만났다는 오류가 찍히고, 화면 왼쪽 아래 Next 표시에 1 Issue가 떠요. 오류는 layout.tsx의 UserMenu를 가리켜요. supabase-js가 안에서 시간을 읽는데, 캐시 컴포넌트를 켠 앱은 페이지를 미리 그리려 하니 부딪힌 거예요. next build는 그대로 통과해서 개발 중에만 보여요. connection()을 먼저 불러 요청이 올 때 만들라고 알려 주면 사라져요." + PRET + TERM + SHOT)

o = [sec("er3")] + head(P5, "proxy.ts를 app 안에 두면 돌지 않아요", ERRC)
o.append(flag(96, 184, "app/proxy.ts", ERRC))
o.append(flag(972, 184, "proxy.ts (맨 위)", AUTH))
pa = [l for l in LOG["dev-e_proxy_in_app"] if l.startswith(" GET /my-orders")][0]
pb = [l for l in LOG["dev-s115"] if l.startswith(" GET /my-orders")][0]
ca = tl("curl-myorders-proxyinapp.txt")
t1, h1, _ = term(96, 240, 852, [("cmd", f"curl -si http://{HOST}/my-orders"), ("out", ca[0]), ("dim", "… 본문: http-equiv=\"refresh\" content=\"1;url=/login\"")], 20, "로그인하지 않고")
t2, h2, _ = term(972, 240, 852, [("cmd", f"curl -si http://{HOST}/my-orders"), ("out", tl("curl-myorders.txt")[0]), ("out", tl("curl-myorders.txt")[1])], 20, "로그인하지 않고")
o += [t1, up(t2, 1)]
t3, h3, cy3 = term(96, 240 + h1 + 40, 1728, [("dim", pa), ("dim", pb)], 22, "next dev 터미널 · 위는 app/proxy.ts, 아래는 맨 위 proxy.ts")
o.append(up(t3, 2))
o.append(tint(3, 112, cy3(1) - 17, 1696, 34, AUTH, 0.25))
o.append(caption(240 + h1 + 40 + h3 + 40, "맨 위에 있어야 요청마다 proxy.ts가 돌아요. 로그에 proxy.ts 시간이 찍히는지 보면 알 수 있어요", 4, INK, 30))
W("er3", o, "proxy.ts를 app 폴더 안에 넣는 실수가 많아요. 그러면 Next가 proxy로 알아보지 않아요. 왼쪽은 app/proxy.ts로 옮긴 경우예요. 로그인하지 않고 /my-orders를 부르면 307이 아니라 200이 와요. 페이지 안의 redirect가 meta refresh로 /login에 보내긴 하지만, 페이지가 먼저 돌아간 뒤예요. 오른쪽 맨 위 proxy.ts는 페이지를 그리기 전에 307로 보내요. next dev 터미널을 보면 차이가 더 잘 보여요. proxy가 돌면 줄마다 proxy.ts 시간이 찍히고, app 안에 두면 그 칸이 없어요. 오류 메시지는 따로 나오지 않아서 이 칸으로 알아채야 해요." + TERM)

o = [sec("er4")] + head(P5, "두 값을 빼먹으면 모든 페이지가 500이에요", ERRC)
nv = LOG["dev-noenv"]
i0 = next(i for i, l in enumerate(nv) if l.startswith("⨯"))
rows = [("err", nv[i0]), ("out", nv[i0 + 1]), ("dim", nv[i0 + 3]), ("dim", nv[i0 + 4]), ("out", nv[i0 + 7]), ("out", nv[i0 + 9]), ("out", nv[i0 + 10])]
th, thh, cy = term(96, 184, 1728, rows, 22, "next dev 터미널 · .env.local에서 NEXT_PUBLIC_SUPABASE 두 줄을 지웠을 때")
o.append(th)
t2, h2, _ = term(96, 184 + thh + 30, 1728, [("cmd", f"curl -s -o /dev/null -w \"%{{http_code}}\\n\" http://{HOST}/menu"), ("err", tl("curl-noenv.txt")[0])], 22, "터미널")
o.append(up(t2, 1))
o.append(say(96, 184 + thh + 30 + h2 + 40, 1728, "proxy가 모든 요청에서 Supabase를 만드니, 로그인과 상관없는 /menu도 500이에요", INK, 30, 2))
o.append(say(96, 184 + thh + 30 + h2 + 110, 1728, "이름 오타도 같아요. 두 이름을 .env.example에서 복사해 와요", SUB, 28, 3, 400))
W("er4", o, ".env.local에서 두 값을 빼먹거나 이름을 틀리면 이 오류가 나요. Supabase를 만들려면 주소와 키가 필요하다는 메시지예요. 위치는 lib/supabase/proxy.ts의 createServerClient예요. proxy는 그림 파일을 뺀 모든 요청에서 도니까 로그인과 상관없는 /menu도 500이 돼요. 값을 넣고 저장하면 next dev가 Reload env 줄과 함께 다시 읽어서 고쳐져요. 이름이 길어서 오타가 나기 쉬우니 .env.example에서 복사해 와요. 배포한 Vercel에서 이 값을 빼먹어도 같은 일이 생겨요." + TERM)

# =====================================================================================================================
# Part 6: real world
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "메일 확인을 켜면 가입 뒤에 한 단계가 더 있어요", GR)
for k, (sh, t_) in enumerate([("confirm-signup", "① 가입하기"), ("confirm-early", "② 링크를 누르기 전에 로그인하면")]):
    x = 96 + k * 884
    o.append(say(x, 184, 844, t_, INK, 26, k + 1))
    wv = win(x, 230, 844, sh, HOST + "/login", 150, 352)
    o.append(up(wv.html(), k + 1))
    o.append(outline(k + 1, *wv.rect(20, 330, 280 if k == 0 else 200, 18), AUTH if k == 0 else ERRC))
wm = win(96, 570, 844, "confirm-mail", "127.0.0.1:54324 (Mailpit)", 60, 330)
o.append(say(96, 524, 844, "③ 메일의 링크를 누르고", INK, 26, 3))
o.append(up(wm.html(), 3))
wd = win(980, 570, 844, "confirm-after", HOST + "/my-orders", 0, 210)
o.append(say(980, 524, 844, "④ 다시 로그인하면 들어가요", INK, 26, 4))
o.append(up(wd.html(), 4))
W("rt1", o, "Supabase에는 가입한 사람이 메일의 링크를 눌러야 로그인할 수 있게 하는 설정이 있어요. Confirm email이에요. 로컬에서 이 설정을 켜고 c@example.com으로 흐름을 찍었어요. 가입하기를 누르면 세션이 없어서 우리 코드가 메일함에서 확인 링크를 눌러 주세요를 보여 줘요. 링크를 누르기 전에 로그인하면 Email not confirmed가 나와요. 로컬 Supabase는 보낸 메일을 Mailpit이라는 메일함에 모아 둬요. 거기서 Confirm your email address 메일의 링크를 누른 뒤 다시 로그인하면 /my-orders로 들어가요. Mailpit 주소는 로컬 기본 포트로 적었어요." + SHOT)

o = [sec("rt2")] + head(P6, "클라우드에서는 Confirm email 설정을 먼저 봐요", GR)
o.append(cloudframe(96, 184, 1000, 560, "cloud_confirm_email", "Authentication의 Sign In / Providers에서 Email을 펼친 화면. Confirm email 스위치가 보이게 찍어요.", "Supabase 대시보드 › Authentication › Sign In / Providers › Email › Confirm email"))
for k, (a_, b_) in enumerate([("기본 메일 발송", "한 시간에 2통까지예요"), ("받을 수 있는 주소", "프로젝트 팀원의 주소만"), ("다른 주소로 가입하면", "Email address not authorized.")]):
    y = 200 + k * 160
    o.append(say(1140, y, 684, a_, SUB, 24, k + 1))
    o.append(say(1140, y + 40, 684, e(b_), ERRC if k == 2 else INK, 30, k + 1))
o.append(say(1140, 700, 684, "Supabase 문서 · Auth의 SMTP 안내", GRAY, 20, 4, 400))
o.append(caption(790, "수업에서는 Confirm email을 끄고 a@example.com, b@example.com으로 가입해요. 실제 서비스는 메일 서비스를 따로 연결해요", 4, INK, 28))
W("rt2", o, "클라우드 프로젝트에서는 Confirm email이 켜진 채로 시작해요. 로컬과 다른 점이에요. 켜진 채로 수업을 하면 막혀요. Supabase가 기본으로 보내 주는 메일은 한 시간에 2통까지이고, 프로젝트 팀원으로 등록된 주소에만 보내요. 그 밖의 주소로 가입하면 Email address not authorized. 오류가 나요. 숫자는 요금제와 상관없이 같고, 예고 없이 바뀔 수 있다고 문서에 적혀 있어요. 그래서 수업에서는 Authentication 메뉴에서 Confirm email을 끄고, 예시 주소로 가입해요. 그러면 우리 코드처럼 가입하자마자 로그인돼요. 실제 서비스에서는 메일 발송 서비스를 따로 연결하고 다시 켜요. 왼쪽은 대시보드 화면을 다시 그린 그림이에요. Confirm email 스위치를 끈 모습이에요. 문서 내용은 supabase.com/docs/guides/auth/auth-smtp를 2026년 12월에 본 기준이에요.")

o = [sec("rt3")] + head(P6, "사장님 확인을 넣은 뒤에 Vercel에 배포해요", GR)
o.append(cloudframe(96, 184, 1000, 560, "vercel_env_supabase", "Settings의 Environment Variables에 NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY, DATABASE_URL, ADMIN_USER_ID를 넣은 화면. 값은 가려서 찍어요.", "Vercel › 프로젝트 › Settings › Environment Variables"))
KS = f'<span style="font-family:{SANS};font-size:22px">'
for k, (t_, c) in enumerate([("NEXT_PUBLIC_SUPABASE_URL", AUTH), ("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", AUTH), ("DATABASE_URL", DATA), ("ADMIN_USER_ID", NXS), (f"secret {KS}키는 넣지 않아요</span>", ERRC)]):
    o.append(chip(1140, 194 + k * 82, t_, c, fade(k + 1), 21))
o.append(say(1140, 620, 684, "네 값은 운영용 Supabase 프로젝트에서 복사해 Production에 넣어요. 넣은 뒤 Redeploy해요", INK, 26, 6))
o.append(caption(790, "배포한 주소의 /api/orders를 쿠키 없는 curl로 불러서 401이 오면 막힌 거예요", 7, INK, 30))
W("rt3", o, "배포는 사장님 확인을 넣고, 쿠키 없는 curl에 401이 오는 것까지 본 뒤에 해요. 그 전에 배포하면 주소를 아는 누구나 메뉴와 주문을 지울 수 있어요. Next.js 10강에서 한 것처럼 Vercel 프로젝트의 Settings, Environment Variables에 NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY, DATABASE_URL, ADMIN_USER_ID를 넣어요. 값은 .env.local에서 복사하지 않아요. 지금 쓰는 프로젝트에는 연습 계정과 주문이 있어서, 2강에서 말한 대로 운영용 Supabase 프로젝트를 따로 만들고 db/menus.sql과 db/orders.sql을 다시 실행한 뒤 그 프로젝트의 값을 Production에 넣어요. Preview에는 연습용 값을 넣어요. 사장님도 배포한 사이트에서 새로 가입하고, 운영용 프로젝트에서 조회한 id를 ADMIN_USER_ID에 넣어요. DATABASE_URL과 ADMIN_USER_ID는 서버만 읽어요. ADMIN_USER_ID를 빼먹으면 사장님도 관리 화면에 못 들어가요. secret 키는 어디에도 넣지 않아요. NEXT_PUBLIC_으로 시작하는 값은 빌드할 때 코드에 들어가니, 값을 넣은 뒤에는 Redeploy를 눌러 다시 빌드해요. NEXT_PUBLIC_ 두 값을 빼먹으면 5파트에서 본 것처럼 모든 페이지가 500이에요. 배포한 주소에서 가입해 내 주문이 열리는지 보고, 그 주소의 /api/orders를 쿠키 없는 curl로 불러 401이 오는지도 봐요. Confirm email을 켜서 쓴다면 Authentication의 URL Configuration에서 Site URL도 배포 주소로 바꿔야 메일 링크가 그 주소로 와요. 왼쪽은 Vercel 화면을 다시 그린 그림이고 값은 예시예요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("정리", "막힐 때 보는 표", RC)
cols = [("이렇게 보이면", 820), ("까닭", 440), ("이렇게 해요", 468)]
rws = [("Your project's URL and Key are required…", "두 값이 없거나 이름이 틀림", ".env.example에서 이름을 복사"),
       ("Invalid login credentials", "비밀번호가 틀렸거나 가입 전", "가입부터, 또는 비밀번호 확인"),
       ("User already registered", "이미 가입한 이메일", "로그인 버튼을 눌러요"),
       ("Password should be at least 6 characters.", "비밀번호가 6자보다 짧음", "6자 이상"),
       ("Email not confirmed", "Confirm email이 켜져 있음", "메일 링크, 수업에서는 끄기"),
       ("Email address not authorized.", "기본 메일은 팀원 주소만", "Confirm email 끄기"),
       ("unstable value `Date.now()` while prerendering", "server.ts의 connection() 빠짐", "await connection() 먼저"),
       ("dev 로그에 proxy.ts 시간이 없음", "proxy.ts가 app 안에 있음", "프로젝트 맨 위로")]
o.append(rows_table(96, 184, 1728, cols, rws, 21, 82, 21, {(k, 0): ERRC for k in range(8)}, mono_cols=(0,)))
W("trouble", o, "막힐 때 보는 표예요. 왼쪽 글자는 모두 오늘 실제로 본 메시지예요. Email address not authorized.만 클라우드의 기본 메일 설정에서 나는 메시지로, Supabase 문서에서 옮겼어요. 대부분은 메시지를 그대로 검색하면 이 표의 한 줄로 이어져요. 남의 주문이 보인다면 서버 코드에서 user_id를 폼이나 주소에서 받고 있지 않은지 먼저 봐요.")

o = [sec("recap")] + head("정리", "오늘 배운 것", RC)
items = [("Key", AUTH, "supabase-js와 @supabase/ssr을 설치하고 주소와 publishable 키를 .env.local에 넣었어요. secret 키는 쓰지 않아요"),
         ("Code", NXS, "server.ts는 await connection() 뒤에 만들고, 맨 위 proxy.ts가 요청마다 세션을 새로 고쳐요"),
         ("Lock", AUTH, "가입, 로그인, 로그아웃은 Server Action이고, 누구인지와 사장님인지는 getClaims의 sub로 확인해요"),
         ("Database", DATA, "orders 표는 서버의 pg로 읽고 써요. user_id는 폼이 아니라 토큰에서 꺼내요"),
         ("Verified", SBC, "RLS는 켜고 정책은 두지 않아요. publishable 키로는 표를 못 읽어서 서버만 다뤄요")]
for k, (ic, c, t_) in enumerate(items):
    y = 200 + k * 150
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;display:flex;flex-direction:row;align-items:center;gap:34px;border-bottom:2px solid {LINE}">'
             f'<x-icon name="{ic}" style="width:56px;height:56px;flex:none;color:{c}"></x-icon>'
             + p(f"flex:1;font-size:32px;line-height:1.4;color:{INK};word-break:keep-all", e(t_)) + '</div>')
W("recap", o, "오늘 배운 것을 다섯 줄로 모았어요. 패키지 두 개와 env 두 값으로 시작했어요. 서버용 Supabase와 proxy로 쿠키 속 로그인 정보를 다뤘어요. 로그인 화면은 Server Action 세 개였어요. 주문 표는 pg로 다루고, 누가 주문했는지는 언제나 getClaims의 sub에서 꺼냈어요. 그 번호가 ADMIN_USER_ID와 같은 사장님만 관리 화면과 주문 API를 써요. RLS는 켜 두되 정책은 두지 않아서 브라우저용 API로는 아무것도 읽을 수 없어요. 다음 4강에서는 같은 나눔으로 메뉴 사진을 Storage에 올려요.")

o = [sec("cheatsheet")] + head("정리", "한 장 요약", RC)
CA = [("설치", "npm install @supabase/supabase-js @supabase/ssr"),
      (".env.local", "NEXT_PUBLIC_SUPABASE_URL=…\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=…\nADMIN_USER_ID=…"),
      ("서버에서", "const supabase = await createClient();\nconst { data } = await supabase.auth.getClaims();\nconst userId = data?.claims?.sub;"),
      ("Action", "await supabase.auth.signUp({ email, password });\nawait supabase.auth.signInWithPassword({ email, password });\nawait supabase.auth.signOut();")]
CB = [("내 주문", "select … from orders\nwhere user_id = $1 order by id desc"),
      ("표", "user_id uuid references auth.users (id)\nalter table orders enable row level security;"),
      ("파일 자리", "proxy.ts  (프로젝트 맨 위)\nlib/supabase/server.ts\nlib/supabase/proxy.ts"),
      ("하지 않기", "user_id를 폼에서 받기\ngetSession으로 사람 확인하기\nsecret 키를 env에 넣기")]


def kmix(t_):
    return re.sub(r"([가-힣][가-힣 ]*[가-힣]|[가-힣])", lambda m: f'<span style="font-family:{SANS};font-size:19px">{m.group(1)}</span>', e(t_))


def sheet(x, title, col, rows_, w):
    out = [p(f"position:absolute;left:{x}px;top:184px;font-size:28px;font-weight:900;color:{col}", e(title))]
    y = 236
    for a_, b_ in rows_:
        n = b_.count("\n") + 1
        hh = 28 + n * 31
        plain = a_ in ("하지 않기", "파일 자리", ".env.local", "설치", "내 주문", "표")
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", kmix(b_) if plain else light(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "로그인", AUTH, CA, 1020)
o += sheet(1170, "주문 표", DATA, CB, 654)
W("cheatsheet", o, "오늘 쓴 줄을 한 장에 모았어요. 왼쪽은 설치와 env, 서버에서 사람을 확인하는 세 줄, 그리고 Server Action 안의 세 함수예요. 오른쪽은 주문 표 쪽이에요. 내 주문을 읽는 SQL, 표를 만들 때의 user_id 칸과 RLS, 파일 자리, 그리고 하지 말아야 할 세 가지예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", BL, "가장 작은 예제", "min1", "min9"), ("Search", NXS, "하나씩 보기", "p3menu", "p3roles"),
         ("Clock", RC, "Next.js 19강과 비교", "cmp1", "cmp3"), ("Warning", RED, "오류와 함정", "er1", "er4"), ("Star", GR, "실제 상황", "rt1", "rt3")]
for key, d_, st in [("intro", "들어가기", "cover"), ("p1", "왜 필요한가", "why"), ("p2", "가장 작은 예제", "min1"), ("p3", "하나씩 보기", "p3menu"), ("p4", "Next.js 19강과 비교", "cmp1"),
                    ("p5", "오류와 함정", "er1"), ("p6", "실제 상황", "rt1"), ("wrap", "정리", "trouble")]:
    SECTIONS[key] = {"description": d_, "start": st}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "min5", "min6", "min7", "min8", "min9",
        "p3menu", "p3cookie", "p3claims", "p3sql", "p3data", "p3crud", "p3cart", "p3ab", "p3all", "p3rls", "p3roles", "cmp1", "cmp2", "cmp3",
        "er1", "er2", "er3", "er4", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때 보는 표, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 이름만 받던 Next.js 19강의 주문에서 출발해 오늘의 큰 그림을 봐요. 2파트는 설치, env, 서버용 Supabase, proxy, 로그인 화면까지 가장 작은 로그인을 만들어요. 3파트는 위쪽 메뉴, 쿠키 속 토큰, getClaims, 주문 표와 pg, 두 계정 실험, RLS를 하나씩 봐요. 4파트는 Next.js 19강과 비교하고, user_id를 폼으로 받으면 생기는 일을 실험해요. 5파트는 실제로 본 오류 넷이고, 6파트는 메일 확인과 배포예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T06:00:00Z"}, "lists": "js", "title": "로그인과 사용자별 데이터", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
