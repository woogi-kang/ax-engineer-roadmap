# Slides of deck 114, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
URL_ADMIN, URL_MENU = "localhost:3000/admin", "localhost:3000/menu"
DBURL_LOCAL = "postgresql://postgres:pos•••••@127.0.0.1:54322/postgres"
DBURL_CLOUD = "postgresql://postgres.[PROJECT-REF]:비밀번호@[POOLER-HOST]:6543/postgres"


def mono(s, color=None, size=None):
    st = f"font-family:{MONO};white-space:nowrap;" + (f"color:{color};" if color else "") + (f"font-size:{size}px;" if size else "")
    return f'<span style="{st}">{e(s)}</span>'


def tline(x, cy, text, fs, pre=""):
    """(x, w) of `text` inside a terminal line whose text starts at x and already holds `pre` before it."""
    return x + tw(pre, fs), tw(text, fs)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#B9A6F2;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Supabase 2강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">데이터베이스<br>사용하기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">menus.json을 Postgres 표로 옮기고<br>Next 서버가 pg로 직접 읽어요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "/menu · /admin"), ("Next 서버", "#7FA6F2", "lib/db.ts · Pool"), ("Supabase Postgres", "#B9A6F2", "menus 표")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
cov.append(p(f"position:absolute;left:{CX + 290}px;top:{170 + 260 + 180}px;font-family:{MONO};font-size:24px;font-weight:700;color:#E79A2C", "DATABASE_URL", fade(4)))
W("cover", cov, "오늘은 Next.js 19강까지 menus.json 파일에 적던 메뉴를 Supabase의 Postgres 표로 옮겨요. Next 서버가 pg라는 패키지로 데이터베이스에 직접 붙어서 메뉴를 읽고, 추가하고, 품절을 바꿔요. 연결 정보는 DATABASE_URL이라는 이름으로 .env.local에 넣어요. 페이지 코드는 하나도 바꾸지 않고 data/menus.ts의 속만 바꾸는 것이 오늘의 목표예요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "Next.js 19강의 관리 화면은 새 메뉴를 내 컴퓨터의 파일에 적어요")
h_, bh, pt = bshot(96, 196, 620, "s112-admin-add.png", (0, 0, 560, 600), URL_ADMIN)
o.append(h_)
x0, y0 = pt(36, 530)
x1, y1 = pt(524, 576)
o.append(box(1, x0, y0, x1 - x0, y1 - y0, DATC, 5, 10))
TL = [("cmd", "git status --short"), ("warn", " M data/menus.json"), ("cmd", "tail -8 data/menus.json")] + rows_of(rd("s112-menus-tail.txt"))
th, tth, tcy = term(780, 196, 1044, TL, 22, title="터미널 · next-cafe")
o.append(th)
o.append(tint(2, 780 + 20, tcy(1) - 16, 300, 32, DATC, 0.30))
ux, uw = tline(780 + 24, 0, "바닐라라떼", 22, '    "name": "')
o.append(underline(3, ux, ux + uw, tcy(5) + 16, DATC, 5))
o.append(note(780, 196 + tth + 40, 1044, '관리 화면에서 추가한 <b>바닐라라떼</b>는 이 노트북의 <span style="font-family:' + MONO + f';color:{DATC}">data/menus.json</span>에만 들어가요. git도 이 파일이 바뀌었다고 알려요.', INK, 30, rise(3)))
W("why", o, "Next.js 19강에서 만든 /admin 화면에서 바닐라라떼를 6000원으로 추가했어요. 화면 위에 바닐라라떼 메뉴를 추가했어요라는 문구가 뜨고 목록 맨 아래에 다섯째 줄이 생겼어요. 이 메뉴는 어디에 저장됐을까요. 터미널에서 git status --short를 치면 data/menus.json이 바뀌었다고 나와요. tail로 파일 끝을 보면 id 5번 바닐라라떼가 들어 있어요. Next.js 19강의 addMenu는 이 파일을 읽고 새 메뉴를 붙여 파일 전체를 다시 써요. 내 노트북 하나에서 연습할 때는 이걸로 충분했어요." + SHOT + TERM + " git status에는 강의 준비용 폴더 두 줄도 나왔는데 빼고 옮겼어요.")

o = [sec("why2")] + head(P1, "배포하면 서버마다 자기 파일을 따로 가져요")
o.append(p(f"position:absolute;left:96px;top:212px;font-size:32px;font-weight:900;color:{ERRC}", "파일에 저장할 때"))
o.append(p(f"position:absolute;left:1040px;top:212px;font-size:32px;font-weight:900;color:{SBC}", "DB 표에 저장할 때", fade(1)))
o.append(f'<div style="position:absolute;left:958px;top:220px;width:4px;height:600px;background:{LINE}"></div>')
L1 = [("사장님", 330, "바닐라라떼 추가"), ("손님", 590, "메뉴 보기")]
for who, y, act in L1:
    o.append(p(f"position:absolute;left:96px;top:{y + 30}px;font-size:30px;font-weight:700;color:{BRW}", who))
    o.append(p(f"position:absolute;left:96px;top:{y + 76}px;font-size:22px;color:{SUB}", act))
    o.append(arrow(286, y + 70, 396, y + 70, BRW, None, 5, 16))
o.append(nbox(400, 300, 480, 150, "서버 A", NXS, "menus.json · 5개", fs=32))
o.append(nbox(400, 560, 480, 150, "서버 B", NXS, "menus.json · 4개", fs=32))
o.append(p(f"position:absolute;left:400px;top:730px;width:480px;font-size:26px;font-weight:700;color:{ERRC};word-break:keep-all", "B로 간 손님에게는 바닐라라떼가 없어요"))
o.append(f'<div{fade(1)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">'
         + nbox(1040, 300, 320, 150, "서버 A", NXS, None, fs=32) + nbox(1040, 560, 320, 150, "서버 B", NXS, None, fs=32) + '</div>')
o.append(nbox(1480, 400, 344, 210, "Postgres", SBC, "menus 표 · 5개", 2, fs=34))
o.append(arrow(1360, 375, 1476, 470, DATC, 2, 5, 18))
o.append(arrow(1360, 635, 1476, 545, DATC, 2, 5, 18))
o.append(p(f"position:absolute;left:1040px;top:730px;width:784px;font-size:26px;font-weight:700;color:{GR};word-break:keep-all", "어느 서버로 가도 같은 다섯 줄을 읽어요", fade(3)))
o.append(caption(860, "메뉴를 여러 서버가 같이 읽고 쓰려면 파일이 아니라 한곳의 데이터베이스에 둬요", 4))
W("why2", o, "Next.js 10강에서 배포해 봤듯이 실제 서비스는 내 노트북이 아니라 배포한 서버에서 돌아요. 그런데 서버는 하나가 아닐 수 있어요. Vercel 같은 곳은 요청이 많으면 서버를 여러 개 띄우고, 다시 배포하면 저장소에 있던 파일로 새로 시작해요. 배포 환경에 따라서는 파일 쓰기가 아예 막혀 있기도 해요. 서버 A에서 사장님이 바닐라라떼를 추가해도 서버 B의 menus.json은 그대로라서, B로 간 손님은 메뉴 네 개만 봐요. 오른쪽처럼 메뉴를 한곳의 데이터베이스 표에 두면 어느 서버로 가도 같은 다섯 줄을 읽어요. 1강에서 만든 Supabase 프로젝트의 Postgres를 그 자리로 써요.")

o = [sec("big")] + head(P1, "오늘 만들 길: Next 서버가 pg로 Postgres에 직접 물어요")
o.append(nbox(96, 430, 300, 170, "브라우저", BRW, "/menu · /admin", fs=34))
o.append(arrow(396, 515, 500, 515, BRW, None, 5, 18))
o.append(f'<div style="position:absolute;left:504px;top:250px;width:520px;height:530px;box-sizing:border-box;border-radius:20px;border:5px solid {NXS};background:#EEF3FC">'
         + p(f"position:absolute;left:30px;top:20px;font-size:32px;font-weight:900;color:{NXS}", "Next 서버") + '</div>')
INNER = [("app/menu/page.tsx", "getMenus() 그대로", INK), ("data/menus.ts", "함수 속만 SQL로", DATC), ("lib/db.ts", "Pool 하나 · server-only", NXS)]
for k, (f_, s_, c) in enumerate(INNER):
    o.append(f'<div{rise(1)}{DELAY(110 * k)} style="position:absolute;left:534px;top:{330 + k * 140}px;width:460px;height:112px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {c};padding:14px 24px">'
             + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{c}", e(f_)) + p(f"font-size:22px;color:{SUB};margin-top:4px", e(s_)) + '</div>')
o.append(f'<div style="position:absolute;left:1260px;top:220px;width:564px;height:620px;box-sizing:border-box;border-radius:20px;border:5px solid {SBC};background:#F4F1FB">'
         + p(f"position:absolute;left:30px;top:20px;font-size:32px;font-weight:900;color:{SBC}", "Supabase") + '</div>')
o.append(nbox(1290, 300, 504, 230, "Postgres", SBC, "menus 표 · RLS 켜짐, 정책 없음", fs=34, tid="pg"))
o.append(nbox(1290, 640, 504, 160, "Data API", GRAY, "/rest/v1/menus", 4, fs=30))
o.append(arrow(1030, 620, 1286, 440, DATC, 2, 6, 20))
o.append(label(1160, 614, "DATABASE_URL", DATC, 2, 22))
o.append(svgpath("p-big", "M1036,614 L1270,450"))
o.append(dot(1270, 450, "SQL", DATC, PATH(3, "p-big", 1400), 20))
o.append(f'<svg{fade(4)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{GRAY}" stroke-width="4" stroke-dasharray="12 10" stroke-linecap="round">'
         f'<path d="M246,600 L246,880 L1542,880 L1542,804"/><path d="M1528,822 L1542,804 L1556,822"/><path d="M1542,640 L1542,536"/></g></svg>')
o.append(label(700, 880, "publishable 키로 직접", GRAY, 4, 22, mono=False))
o.append(p(f"position:absolute;left:1316px;top:570px;width:204px;text-align:right;font-size:22px;font-weight:700;color:{ERRC};white-space:nowrap", "표를 못 읽어요", fade(4)))
o.append(caption(912, "오늘은 회색 점선 길을 쓰지 않아요. 표는 서버의 pg로만 읽고 써요", 5, SUB, 28))
W("big", o, "오늘 만들 길을 먼저 봐요. 브라우저가 /menu나 /admin을 요청하면 Next 서버의 페이지가 getMenus를 불러요. 페이지는 그대로이고, data/menus.ts의 함수 속만 SQL로 바꿔요. 그 함수는 lib/db.ts가 만든 Pool 하나를 빌려 Supabase의 Postgres에 직접 물어요. 어디로 붙을지는 DATABASE_URL이라는 연결 문자열이 알려 줘요. Supabase에는 Data API라는 길도 있어요. 브라우저가 publishable 키로 표를 바로 읽는 길인데, 오늘은 menus 표에 RLS를 켜고 정책을 만들지 않아서 이 길로는 메뉴를 한 줄도 읽지 못해요. 표를 읽고 쓰는 일은 모두 서버의 pg가 맡고, 누가 무엇을 할 수 있는지도 서버 코드가 정해요. supabase-js는 3강 Auth와 4강 Storage에서 써요.")

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "SQL Editor에 db/menus.sql을 붙여 넣고 Run을 눌러요")
h_, bh, pt = bshot(96, 196, 1150, "studio-sql.png", (305, 48, 1135, 547))
o.append(h_)
x0, y0 = pt(362, 337)
x1, y1 = pt(722, 358)
o.append(box(1, x0, y0, x1 - x0, y1 - y0, DATC, 5, 8))
o.append(tag(x1 + 14, (y0 + y1) / 2, "RLS를 켜요", DATC, 1, 26))
x0, y0 = pt(322, 556)
x1, y1 = pt(538, 578)
o.append(box(2, x0, y0, x1 - x0, y1 - y0, GR, 5, 8))
STP = [("SQL Editor", "왼쪽 메뉴에서 새 쿼리를 열어요"), ("붙여 넣기", "db/menus.sql 내용을 그대로"), ("Run", "Ctrl+Enter도 같아요")]
for k, (a_, b_) in enumerate(STP):
    yy = 210 + k * 112
    o.append(badge(1290, yy, k + 1, SBC))
    o.append(p(f"position:absolute;left:1362px;top:{yy - 2}px;font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(a_)))
    o.append(p(f"position:absolute;left:1362px;top:{yy + 42}px;font-size:24px;color:{SUB};white-space:nowrap", e(b_)))
o.append(keys(2, 1362, 560, "Control+Enter", 26))
th, tth, tcy = term(1290, 660, 534, [("cmd", "psql -f db/menus.sql")] + rows_of(rd("psql-menus-sql.txt"), "ok"), 22, title="같은 파일을 psql로")
o.append(f'<div{rise(3)}>{th}</div>')
o.append(note(96, 196 + bh + 26, 1150, "결과 칸의 <b>Success. No rows returned</b>는 표를 만들고 네 줄을 넣었다는 뜻이에요. 돌려줄 줄이 없을 뿐이에요.", SUB, 26, fade(2)))
o.append(why("만드는 SQL을 db/menus.sql로 남겨 두면 클라우드에서도 그대로 다시 만들어요"))
W("min1", o, "1강에서 만든 Supabase 프로젝트를 열고 왼쪽 메뉴에서 SQL Editor를 눌러요. 새 쿼리 칸에 next-cafe의 db/menus.sql 내용을 그대로 붙여 넣고 Run을 누르거나 Ctrl+Enter를 쳐요. create table로 menus 표를 만들어요. id는 integer generated always as identity라서 번호를 DB가 하나씩 매겨요. price에는 0보다 커야 한다는 check를 걸었어요. 품절 열 이름은 SQL 관례대로 밑줄을 쓴 sold_out이에요. 12번째 줄이 오늘의 핵심인 alter table menus enable row level security예요. RLS를 켜고 정책은 만들지 않아요. 마지막 insert로 메뉴 네 줄을 넣어요. 결과 칸의 Success. No rows returned는 돌려줄 줄이 없다는 뜻이고 실패가 아니에요. 오른쪽 아래는 같은 파일을 psql로 실행했을 때 Postgres가 돌려준 태그예요. 주석의 anon 키는 1강에서 본 publishable 키의 예전 이름이에요." + STUDIO + TERM)

o = [sec("min2")] + head(P2, "표가 생겼어요. RLS는 켜져 있고 정책은 하나도 없어요")
h_, bh, pt = bshot(96, 196, 1728, "studio-table.png", (305, 48, 1135, 264))
o.append(h_)
x0, y0 = pt(860, 137)
x1, y1 = pt(980, 311)
o.append(box(1, x0, y0, x1 - x0, y1 - y0, DATC, 5, 8))
x0, y0 = pt(1028, 102)
x1, y1 = pt(1156, 129)
o.append(ring(3, x0, y0, x1 - x0, y1 - y0, ERRC, 6))
q1, q2 = rd("psql-rls.txt").strip().split("\n\n")
r1, rh1 = results(96, 660, 840, q1, 24, title="pg_class · menus 표의 RLS", attrs=rise(2))
r2, rh2 = results(984, 660, 840, q2, 24, title="pg_policies · menus 표의 정책 수", attrs=rise(2))
o += [r1, r2]
o.append(caption(660 + rh1 + 30, "relrowsecurity가 t(켜짐)이고 정책은 0개예요. 그래서 위에 Add RLS policy 버튼이 보여요", 3, SUB, 28))
W("min2", o, "왼쪽 메뉴의 Table Editor에서 menus를 누르면 방금 넣은 네 줄이 보여요. id는 1부터 4까지 DB가 매겼고, 라떼의 sold_out만 TRUE예요. created_at에는 넣은 시각이 저절로 들어갔어요. 위쪽의 Add RLS policy 버튼은 이 표에 RLS가 켜져 있는데 정책이 하나도 없다는 신호예요. 아래 두 칸은 Postgres에 직접 물어본 결과예요. pg_class의 relrowsecurity가 t이고, pg_policies에서 menus 표의 정책 수를 세면 0이에요. 정책이 없으면 Data API로 들어온 요청은 아무 줄도 보지 못해요. 이 덕분에 publishable 키가 브라우저에 보여도 메뉴 표를 바로 읽거나 고치지 못해요. 우리는 이 버튼을 누르지 않아요." + STUDIO + DRAWN)

o = [sec("min3")] + head(P2, "pg와 server-only를 설치하고, 타입은 개발용으로 따로 받아요")
npm1 = rd("npm-install-pg.clean.txt").rstrip("\n").split("\n")
npm2 = rd("npm-install-types.clean.txt").rstrip("\n").split("\n")
nw1 = sum(1 for l in npm1 if l.startswith("npm warn"))
nw2 = sum(1 for l in npm2 if l.startswith("npm warn"))
TL = ([("cmd", "npm install pg server-only"), ("warn", npm1[0]), ("dim", f"  (npm warn {nw1 - 1}줄 더, eslint 쪽 경고예요)")]
      + [("ok" if "found 0" in l else "out", l) for l in npm1 if not l.startswith("npm warn")]
      + [("cmd", "npm install -D @types/pg"), ("dim", f"  (같은 npm warn {nw2}줄)")]
      + [("ok" if "found 0" in l else "out", l) for l in npm2 if not l.startswith("npm warn")][:1])
th, tth, tcy = term(96, 196, 1040, TL, 22, title="터미널 · next-cafe")
o.append(th)
o.append(tint(1, 96 + 20, tcy(3) - 16, 670, 32, GR, 0.25))
o.append(tint(2, 96 + 20, tcy(len(TL) - 1) - 16, 670, 32, GR, 0.25))
pj = code("s114_package.json", 10, 33)
E = ed(pj, 1180, 196, 644, 20, "package.json", start=11, lang="{}")
o.append(E.html())
o.append(E.tint(1, E.find('"pg"'), 1, DATC, 0.30))
o.append(E.tint(1, E.find('"server-only"'), 1, DATC, 0.30))
o.append(E.tint(2, E.find('"@types/pg"'), 1, DATC, 0.30))
o.append(tag(E.end(E.find('"pg"')) + 14, E.cy(E.find('"pg"')), "dependencies", DATC, 1, 22))
o.append(tag(E.end(E.find('"@types/pg"')) + 14, E.cy(E.find('"@types/pg"')), "devDependencies", DATC, 2, 22))
PK = [("pg", "Node에서 Postgres에 붙는 드라이버"), ("server-only", "서버 전용 파일이라는 표시"), ("@types/pg", "pg의 타입 정보, -D라서 개발용")]
o.append(f'<div{STAGGER(3, 120)} style="position:absolute;left:96px;top:{196 + tth + 34}px;width:1040px;display:flex;flex-direction:column;gap:14px">'
         + "".join(f'<div style="display:flex;flex-direction:row;align-items:baseline;gap:22px">' + p(f"width:200px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{DATC}", e(a_)) + p(f"font-size:26px;color:{INK}", e(b_)) + '</div>' for a_, b_ in PK) + '</div>')
o.append(why("@types/pg는 실행에 필요 없고 VS Code와 tsc가 타입을 알게 해 줘요"))
W("min3", o, "next-cafe 터미널에서 npm install pg server-only를 쳐요. pg는 Node에서 Postgres에 붙는 드라이버예요. Docker와 데이터베이스 6강에서 psql로 붙었던 일을 코드에서 해 줘요. server-only는 이 파일을 서버에서만 쓴다고 표시하는 작은 패키지예요. 클라이언트 컴포넌트가 이 표시가 있는 파일을 불러오면 빌드가 멈춰요. 이건 5파트에서 직접 봐요. 설치할 때 npm warn ERESOLVE 줄이 여러 줄 나오는데 eslint 패키지끼리의 버전 경고라서 오늘 설치와는 상관없어요. added 15 packages와 found 0 vulnerabilities가 보이면 잘 깔린 거예요. pg는 타입 정보를 따로 받아야 해서 npm install -D @types/pg를 한 번 더 쳐요. -D를 붙이면 package.json의 devDependencies에 들어가요. 실행할 때는 필요 없고 VS Code와 tsc가 pool.query의 모양을 알게 해 줘요." + TERM + " 회색 괄호 줄은 길어서 줄인 자리를 표시한 거예요. npm 11.21.3으로 받은 출력이에요.")

o = [sec("min4")] + head(P2, "연결 문자열을 DATABASE_URL이라는 이름으로 .env.local에 넣어요")
CONN = ["postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@[POOLER-HOST]:6543/postgres"]
th, tth, tcy = term(96, 196, 940, [("out", CONN[0])], 18, title="대시보드 Connect 창 · Transaction pooler")
o.append(th)
uline = 0
ENV = ["MENU_API_URL=http://localhost:8000", "NEXT_PUBLIC_SHOP_PHONE=02-123-4567", "", "# Supabase 데이터베이스 (서버에서만 읽어요)", "DATABASE_URL=" + DBURL_CLOUD]
eh, ehh, ecy = envbox(96, 196 + tth + 70, 940, ENV, 17, attrs=rise(1))
o.append(eh)
o.append(arrow(560, tcy(uline) + 22, 560, 196 + tth + 66, DATC, 1, 5, 18))
o.append(tint(1, 96 + 60, ecy(4) - 17, 860, 34, DATC, 0.22))
DEV = [("cmd", "npm run dev")] + rows_of(loc("\n".join(rd("dev-s112.log").split("\n")[:4])), "out", [("Environments", "ok")]) + [("dim", "  (/admin을 열어 둔 채 .env.local을 저장해요)"), ("warn", "  Reload env: .env.local"), ("ok", "✓ Compiled in 72ms")]
dh, dhh, dcy = term(1076, 196, 748, DEV, 20, title="npm run dev")
o.append(dh)
o.append(tint(2, 1076 + 20, dcy(6) - 16, 340, 32, DATC, 0.30))
o.append(note(1076, 196 + dhh + 30, 748, "dev 서버를 켠 채로 저장하면 <b>Reload env</b> 줄이 뜨고 새 값을 읽어요.", INK, 28, rise(2)))
o.append(note(1076, 196 + dhh + 150, 748, "이미 만든 연결 묶음은 옛 값을 계속 써요. 값을 <b>바꿨다면</b> dev를 껐다 켜요. 5파트에서 봐요.", SUB, 26, rise(3)))
o.append(why("DATABASE_URL에는 NEXT_PUBLIC_을 붙이지 않아요. 브라우저로 보내지 않을 값이에요"))
W("min4", o, "pg가 어디로 붙을지는 연결 문자열 하나로 알려 줘요. postgresql://사용자:비밀번호@주소:포트/데이터베이스 모양이에요. 1강에서 만든 프로젝트의 대시보드에서 위쪽 Connect를 누르고 Transaction pooler 문자열을 복사해요. 포트가 6543인 문자열이에요. 이 값을 Next.js 9강에서 만든 .env.local 맨 아래에 DATABASE_URL이라는 이름으로 넣어요. YOUR-PASSWORD 자리는 대괄호까지 지우고 1강에서 적어 둔 데이터베이스 비밀번호로 바꿔요. 비밀번호에 @, :, / 같은 글자가 있으면 퍼센트 인코딩해요. 주석에 적은 대로 이 값은 서버에서만 읽어요. 비밀번호가 들어 있어서 NEXT_PUBLIC_을 붙이면 안 돼요. Connect 창의 실제 화면과 문자열의 칸은 28쪽에서 하나씩 봐요. npm run dev를 켠 채로 .env.local을 저장하면 Reload env: .env.local 줄이 뜨고 Next가 파일을 다시 읽어요. 처음 넣을 때는 이걸로 충분해요. 그런데 이미 만든 연결 묶음은 처음 값을 그대로 들고 있어서, 값을 바꿨다면 Ctrl+C로 끄고 다시 켜요." + TERM + " 왼쪽 문자열은 Supabase 문서(Connect to your database)의 모양이에요. dev 서버 로그는 로컬 Supabase로 받은 출력이고, 포트를 기본값 3000으로 바꿔 적었어요.")

o = [sec("min5")] + head(P2, "Next에 넣기 전에 node 스크립트 하나로 표를 읽어 봐요")
E = ed(rd("try.mjs").rstrip("\n").split("\n"), 96, 196, 1728, 22, "try.mjs")
o.append(E.html())
o.append(E.lsp(1, 2))
o.append(E.lsp(2, 4))
TL = [("cmd", "node --env-file=.env.local try.mjs")] + rows_of(rd("try1.txt"))
th, tth, tcy = term(96, 196 + E.h + 28, 1728, TL, 21, title="터미널 · next-cafe")
o.append(th)
o.append(lspot_off(3))
o.append(tint(3, 96 + 20, tcy(1) - 15, 60, 30, GR, 0.35))
o.append(tag(170, tcy(1), "rowCount: 줄 수", GR, 3, 24))
o.append(tint(4, 96 + 20, tcy(3) - 15, 920, 30, DATC, 0.25))
o.append(tag(1040, tcy(3), "열 이름 그대로 sold_out", DATC, 4, 24))
o.append(why("--env-file=.env.local은 Node가 이 파일 값을 process.env에 넣게 해요"))
W("min5", o, "Next에 넣기 전에 연결이 되는지 작은 스크립트로 먼저 봐요. next-cafe 맨 위에 try.mjs를 만들어요. 3번째 줄에서 pg의 Pool을 만들고 connectionString으로 process.env.DATABASE_URL을 줘요. 5번째 줄의 pool.query가 SQL을 보내고 결과를 기다려요. 결과의 rowCount는 줄 수이고 rows는 줄마다 객체 하나인 배열이에요. 마지막 pool.end는 연결을 닫아서 스크립트가 끝나게 해요. node는 Next와 달리 .env.local을 저절로 읽지 않아서 --env-file=.env.local을 붙여 실행해요. 4가 찍히고 네 줄이 나왔어요. 객체의 키는 SQL의 열 이름 그대로라서 sold_out이에요. 이 점이 잠시 뒤에 문제가 돼요. try.mjs는 19쪽과 27쪽에서 한 번씩 더 실행하니 이 강의를 마칠 때 지워요." + TERM)

o = [sec("min6")] + head(P2, "lib/db.ts: 서버 전용 Pool을 하나만 만들어 나눠 써요")
E = ed(code("s114_lib_db.ts"), 96, 196, 1120, 24, "db.ts", path="next-cafe › lib › db.ts")
o.append(E.html())
TAGS = [(0, 1, "서버 전용 표시예요. 클라이언트에서 부르면 빌드가 멈춰요"), (5, 3, "값이 없으면 바로 알려 줘요"),
        (11, 3, "Pool이 이미 있으면 그걸 쓰고 없을 때만 만들어요"), (15, 3, "dev에서만 globalThis에 걸어 둬요")]
for k, (i, n, t) in enumerate(TAGS):
    o.append(E.lsp(k + 1, i, n))
    o.append(note(1260, E.cy(i + (n - 1) / 2) - 36, 564, e(t), INK, 26, fade(k + 1)))
o.append(E.under(3, 13, "max: 5", DATC))
o.append(why("Pool은 연결 몇 개를 열어 두고 요청마다 빌려줘요. 매번 새로 붙으면 느려요"))
W("min6", o, "이제 Next에서 쓸 연결 파일을 lib/db.ts로 만들어요. 첫 줄 import server-only는 이 파일이 서버 전용이라는 표시예요. 2번째 줄에서 pg의 Pool을 가져와요. Pool은 데이터베이스 연결 몇 개를 열어 두고 요청이 올 때마다 빌려주는 연결 묶음이에요. 요청마다 새로 접속하면 매번 인증을 거쳐서 느려요. 6번째 줄은 DATABASE_URL이 없을 때 무엇을 고칠지 알려 주는 오류를 던져요. 14번째 줄이 Pool을 만드는 곳이에요. max: 5는 한 번에 열 연결을 다섯 개까지로 묶어요. dev 서버는 파일을 고칠 때마다 이 파일을 다시 실행하는데, 그때마다 Pool을 새로 만들면 연결이 쌓여요. 그래서 만든 Pool을 globalThis라는 전역 객체에 걸어 두고 다음에는 그걸 다시 써요. 배포한 서버는 파일을 다시 읽지 않아서 이 일을 dev에서만 해요. 3파트에서 Pool 개수를 직접 세 봐요." + CODE)

o = [sec("min7")] + head(P2, "getMenus만 SQL로 바꿨더니, 품절인 라떼에 주문 버튼이 보여요")
E = ed(code("../menus-first.ts", 21, 31), 96, 196, 1000, 23, "menus.ts", path="next-cafe › data › menus.ts", start=22)
o.append(E.html())
o.append(E.boxw(1, 5, "pool.query<Menu>", ERRC))
th, tth, tcy = term(96, 196 + E.h + 28, 1000, [("cmd", "npx tsc --noEmit"), ("dim", "(아무것도 찍히지 않아요)")], 22, title="터미널 · next-cafe")
o.append(f'<div{rise(2)}>{th}</div>')
h_, bh, pt = bshot(1150, 196, 674, "first-menu.png", (0, 980, 560, 350), URL_MENU)
o.append(h_)
x0, y0 = pt(52, 1256)
x1, y1 = pt(212, 1308)
o.append(ring(3, x0, y0, x1 - x0, y1 - y0, ERRC, 6))
o.append(f'<div{rise(4)} style="position:absolute;left:1150px;top:{196 + bh + 34}px;width:674px;display:flex;flex-direction:column;gap:16px">'
         + p(f"font-size:26px;color:{INK}", f'DB가 준 키 {mono("sold_out: true", DATC)}')
         + p(f"font-size:26px;color:{INK}", f'화면이 읽는 키 {mono("menu.soldOut", NXS)} 는 {mono("undefined", ERRC)}') + '</div>')
o.append(why("pool.query&lt;Menu&gt;는 타입을 붙여 줄 뿐, 열 이름이 맞는지는 보지 않아요"))
W("min7", o, "data/menus.ts에서 getMenus의 마지막 줄만 바꿔 봤어요. 화면은 파일의 가운데부터예요. 맨 위에서 pool과 cacheLife, cacheTag를 가져오는 줄까지 든 전체 코드는 README 실습 5에 있어요. menus.json을 읽던 자리에 pool.query로 select를 보내고, pool.query 옆에 <Menu>를 붙여 rows를 Menu 배열로 돌려줘요. tsc --noEmit은 아무 오류도 내지 않아요. 그런데 /menu를 열면 라떼가 품절인데도 주문 버튼이 보여요. try.mjs에서 봤듯이 DB가 주는 키는 sold_out이에요. 화면은 menu.soldOut을 읽는데 그런 키는 없어서 undefined가 되고, 품절이 아닌 것으로 보여요. pool.query<Menu>의 <Menu>는 TypeScript에게 이렇게 믿으라고 알려 줄 뿐이고, 실제 열 이름을 확인하지 않아요. 그래서 타입 검사는 통과하고 화면만 틀려요. 이런 잘못은 실제 화면을 열어 봐야 찾을 수 있어요." + SHOT + TERM)

o = [sec("min8")] + head(P2, "toMenu 한 곳에서 sold_out을 soldOut으로 옮겨 담아요")
E = ed(code("s114_data_menus.ts", 12, 30), 96, 196, 900, 22, "menus.ts", path="next-cafe › data › menus.ts", start=13)
o.append(E.html())
o.append(E.lsp(1, 1, 7))
o.append(E.lsp(2, 9, 9))
o.append(E.boxw(2, E.find("soldOut: row.sold_out"), "row.sold_out", DATC))
DIFF = [(" ", "  const { rows } = await pool.query<MenuRow>("), ("-", "  return rows;"), ("+", "  return rows.map(toMenu);")]
dl = []
for k, (m_, t) in enumerate(DIFF):
    bg = {"-": "rgba(248,81,73,0.22)", "+": "rgba(63,185,80,0.22)", " ": "transparent"}[m_]
    col = {"-": "#FFA198", "+": "#7EE787", " ": SY["punc"]}[m_]
    dl.append(f'<div style="height:40px;display:flex;align-items:center;background:{bg};padding-left:18px;font-family:{MONO};font-size:22px;white-space:pre;color:{col}">{e(m_ + " " + t)}</div>')
o.append(f'<div{rise(3)} style="position:absolute;left:1040px;top:196px;width:784px;box-sizing:border-box;padding:18px 0;background:{ED_BG};border-radius:16px">'
         + p(f"padding:0 18px 10px;font-family:{SANS};font-size:20px;color:#8B949E", "getMenus의 바뀐 줄") + "".join(dl) + '</div>')
for k, (f_, lab, c) in enumerate([("first-menu.png", "고치기 전", ERRC), ("final-menu.png", "고친 뒤", GR)]):
    xx = 1040 + k * 412
    h_, bh, pt = bshot(xx, 460, 372, f_, (40, 1170, 260, 150))
    o.append(f'<div{rise(4)}{DELAY(150 * k)}>' + h_ + p(f"position:absolute;left:{xx}px;top:{460 + bh + 14}px;font-size:24px;font-weight:700;color:{c}", lab) + '</div>')
o.append(why("DB 이름과 앱 이름이 다를 때는 바꾸는 곳을 toMenu 하나로 모아요"))
W("min8", o, "DB에서 온 한 줄과 앱에서 쓰는 Menu를 따로 적어요. MenuRow는 DB가 실제로 주는 모양이라 sold_out이에요. toMenu는 MenuRow 하나를 받아 Menu로 옮겨 담는 함수예요. soldOut 자리에 row.sold_out을 넣는 줄이 핵심이에요. getMenus는 pool.query<MenuRow>로 받고 rows.map(toMenu)로 돌려줘요. 이제 SQL의 이름이 바뀌어도 고칠 곳은 MenuRow와 toMenu 두 군데뿐이에요. /menu를 새로고침하면 라떼 옆에 품절 표시가 붙고 주문 버튼 대신 오늘은 품절이에요가 보여요. SQL에서 select sold_out as \"soldOut\"처럼 별칭을 붙이는 방법도 있지만, 따옴표를 빠뜨리기 쉬워서 이 과정은 toMenu로 옮겨 담아요." + CODE + SHOT)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3add")] + head(P3, "addMenu: insert의 값은 $1, $2 자리로 따로 보내요")
E = ed(code("s114_data_menus.ts", 42, 49), 96, 196, 1728, 22, "menus.ts", path="next-cafe › data › menus.ts", start=43)
o.append(E.html())
o.append(E.boxw(1, 2, "($1, $2)", DATC))
o.append(E.boxw(1, 3, "[name, price]", DATC))
o.append(E.under(2, 2, "returning id, name, price, sold_out, image", NXS))
h_, bh, pt = bshot(96, 196 + E.h + 32, 600, "final-admin-add.png", (0, 262, 560, 330), URL_ADMIN)
o.append(h_)
x0, y0 = pt(36, 530)
x1, y1 = pt(524, 576)
o.append(box(3, x0, y0, x1 - x0, y1 - y0, DATC, 5, 10))
r_, rh_ = results(760, 196 + E.h + 32, 1064, rd("psql-after-add.txt"), 22, hl=[4], order=3, rowh=40, title="select id, name, price, sold_out from menus order by id")
o.append(r_)
o.append(why("값을 SQL 글자와 따로 보내면 따옴표가 섞인 이름도 안전하게 들어가요"))
W("p3add", o, "addMenu는 insert into menus (name, price) values ($1, $2)를 보내요. $1과 $2는 값이 들어갈 자리이고, 실제 값은 두 번째 인자 배열 [name, price]로 따로 보내요. pg는 SQL 글자와 값을 Postgres에 나눠서 넘겨서, 이름에 따옴표가 있어도 SQL이 깨지지 않아요. id는 쓰지 않아요. 표를 만들 때 identity로 정해 둬서 DB가 다음 번호를 매겨요. returning은 넣은 줄을 바로 돌려받는 SQL이에요. 그래서 다시 select하지 않아도 toMenu(rows[0])로 새 메뉴를 돌려줄 수 있어요. Next.js 19강과 같은 /admin에서 바닐라라떼를 6000원으로 추가했더니 같은 문구가 뜨고, 오른쪽 결과처럼 표에 5번 줄이 생겼어요. 이번에는 menus.json이 아니라 Supabase의 표에 들어갔어요." + CODE + SHOT + DRAWN)

o = [sec("p3toggle")] + head(P3, "toggleMenuSoldOut: update 한 문장으로 품절을 뒤집어요")
E = ed(code("s114_data_menus.ts", 50, 60), 96, 196, 1728, 22, "menus.ts", path="next-cafe › data › menus.ts", start=51)
o.append(E.html())
o.append(E.boxw(1, 2, "set sold_out = not sold_out", DATC))
o.append(E.boxw(1, 2, "where id = $1", NXS))
o.append(E.lsp(2, 5, 3))
o.append(tag(E.end(5) + 20, E.cy(5), "없는 id면 0줄이 와요", ERRC, 2, 24))
o.append(lspot_off(3))
h_, bh, pt = bshot(96, 196 + E.h + 26, 560, "final-admin-toggle.png", (0, 282, 560, 266), URL_ADMIN)
o.append(h_)
x0, y0 = pt(36, 389)
x1, y1 = pt(524, 433)
o.append(box(3, x0, y0, x1 - x0, y1 - y0, DATC, 5, 10))
r_, rh_ = results(720, 196 + E.h + 26, 1104, rd("psql-after-toggle.txt"), 20, hl=[2], order=3, rowh=36, title="select id, name, price, sold_out from menus order by id")
o.append(r_)
o.append(why("not sold_out은 지금 값을 뒤집어요. 읽고 다시 쓰는 일을 DB가 한 번에 해요"))
W("p3toggle", o, "Next.js 19강의 toggleMenuSoldOut은 파일을 읽고, find로 메뉴를 찾고, soldOut을 뒤집고, 파일 전체를 다시 썼어요. 이제는 update menus set sold_out = not sold_out where id = $1 한 문장이에요. not sold_out은 지금 값의 반대라서 false는 true로, true는 false로 바뀌어요. where id = $1이 바꿀 줄을 하나로 좁혀요. where가 없으면 모든 메뉴가 뒤집혀요. returning으로 바뀐 줄을 받는데, 그런 id가 없으면 rows가 빈 배열이라 없는 메뉴예요라는 오류를 던져요. Next.js 19강의 if (!menu)와 같은 일을 해요. /admin에서 모카의 판매 중을 눌렀더니 품절로 바뀌었고, 표에서도 3번 모카의 sold_out이 t가 됐어요." + CODE + SHOT + DRAWN)

o = [sec("p3pages")] + head(P3, "바뀐 파일은 데이터 쪽뿐이고 페이지는 하나도 그대로예요")
DS = [l[:60] for l in rd("diff-stat.txt").rstrip("\n").split("\n")]
TL = [("cmd", "git diff --stat s112 s114-move")] + [("out", l) for l in DS]
th, tth, tcy = term(96, 196, 1000, TL, 24, title="터미널 · next-cafe")
o.append(th)
for k, l in enumerate(DS):
    if any(s in l for s in ("data/menus.ts", "lib/db.ts", "db/menus.sql")):
        o.append(tint(1, 96 + 20, tcy(k + 1) - 18, 330, 36, DATC, 0.28))
    if "menus.json" in l:
        o.append(tint(2, 96 + 20, tcy(k + 1) - 18, 330, 36, ERRC, 0.22))
o.append(tag(96 + 24 + tw(DS[1], 24) + 20, tcy(2), "지웠어요", ERRC, 2, 24))
EXP = [(0, "app", "open", None), (1, "menu/page.tsx", "tsx", None), (1, "menu/[id]/page.tsx", "tsx", None), (1, "admin/page.tsx", "tsx", None),
       (1, "admin/actions.ts", "tsx", None), (1, "api/menus/route.ts", "tsx", None), (0, "components", "open", None), (1, "KioskBoard.tsx", "tsx", None)]
xh, ys, xhh = explorer(1160, 196, 664, EXP, 24, title="바뀌지 않은 파일", tid="untouched")
o.append(f'<div{rise(3)}>{xh}</div>')
o.append(note(1160, 196 + xhh + 30, 664, f'모두 {mono("getMenus", NXS)}, {mono("addMenu", NXS)}, {mono("toggleMenuSoldOut", NXS)}를 이름 그대로 불러요.', INK, 26, rise(3)))
o.append(caption(196 + tth + 40, "함수 이름과 돌려주는 Menu 모양을 지켰더니, 저장하는 곳이 바뀐 것을 부르는 쪽은 몰라요", 4, INK, 30, 96, 1000))
W("p3pages", o, "Next.js 19강과 2강을 git diff --stat으로 비교했어요. s112와 s114-move는 강의 저장소에만 있는 태그라서 내 폴더에서는 없는 이름이라는 오류가 나요. 내가 바꾼 파일은 git status --short로 봐요. 바뀐 파일은 .env.example, data/menus.ts, 새로 만든 db/menus.sql과 lib/db.ts, 그리고 설치 때문에 바뀐 package.json과 package-lock.json이에요. data/menus.json은 이제 쓰지 않아서 지웠어요. app 아래 파일은 목록에 하나도 없어요. /menu 페이지, 메뉴 상세, /admin 화면과 서버 액션, /api/menus Route Handler, 키오스크 화면 모두 getMenus, addMenu, toggleMenuSoldOut을 예전 이름 그대로 불러요. 함수 이름과 돌려주는 Menu 모양을 지켰기 때문에, 데이터가 파일에서 데이터베이스로 옮겨 간 것을 부르는 쪽은 알 필요가 없어요. 데이터를 다루는 코드를 data 폴더에 모아 둔 덕분이에요. 주문은 이번 강의에서 그대로 JSON 파일에 둬요." + TERM + " package-lock.json 줄의 + 표시는 길어서 잘라 옮겼어요.")

o = [sec("p3del")] + head(P3, "메뉴 지우기: deleteMenu는 delete 한 문장, 버튼은 form 하나예요")
E = ed(code("s114_data_menus.ts", 61, 69), 96, 196, 1000, 22, "menus.ts", path="next-cafe › data › menus.ts", start=62)
o.append(E.html())
o.append(E.boxw(1, 1, "where id = $1", ERRC))
o.append(E.boxw(2, 1, "rowCount", NXS))
o.append(E.lsp(2, 4, 3))
o.append(lspot_off(3))
A = ed(code("s114_app_admin_actions.ts", 54, 58), 96, 196 + E.h + 24, 1000, 22, "actions.ts", path="next-cafe › app › admin › actions.ts", start=55)
o.append(f'<div{rise(3)}>{A.html()}</div>')
o.append(A.tint(3, 1, 2, DATC))
P = ed(code("s114_app_admin_page.tsx", 35, 38), 96, A.top + A.h + 24, 1000, 22, "page.tsx", path="next-cafe › app › admin › page.tsx", start=36)
o.append(f'<div{rise(3)}>{P.html()}</div>')
o.append(P.boxw(3, 0, "removeMenu.bind(null, m.id)", NXS))
h_, bh, pt = bshot(1130, 196, 694, "final-admin-del-after.png", (0, 282, 560, 266), URL_ADMIN, attrs=rise(4))
o.append(h_)
r_, rh_ = results(1130, 196 + bh + 24, 694, rd("psql-after-delete.txt"), 20, order=4, rowh=36, title="select id, name, price, sold_out from menus order by id")
o.append(r_)
o.append(why("where가 지울 줄을 하나로 좁히고, rowCount로 정말 지웠는지 확인해요"))
o.append(note(1130, 910, 694, "아직 누구나 누를 수 있는 버튼이에요. 3강에서 사장님 확인을 넣기 전에는 배포하지 않아요", ERRC, 26, rise(5)))
W("p3del", o, "옮기기를 마쳤으니 Next.js 19강에 없던 일을 하나 더해 봐요. 메뉴 지우기예요. data/menus.ts에 deleteMenu를 더하고 delete from menus where id = $1 한 문장을 보내요. where id = $1이 지울 줄을 하나로 좁혀요. where를 빠뜨리면 표의 메뉴가 모두 지워지니 이 부분을 꼭 확인해요. delete는 돌려받을 줄이 없어서 rowCount를 봐요. rowCount는 지운 줄 수예요. 0이면 그런 id가 없다는 뜻이라 toggleMenuSoldOut처럼 없는 메뉴예요 오류를 던져요. 서버 액션 removeMenu는 deleteMenu를 부른 뒤 updateTag로 메뉴 캐시를 버려요. /admin에서는 메뉴 줄마다 form을 두고 action에 removeMenu.bind(null, m.id)를 넣었어요. bind는 그 줄의 id를 첫 인자로 미리 묶어 둬요. 서버 컴포넌트 안의 폼이라 클라이언트 컴포넌트를 새로 만들지 않아도 돼요. 바닐라라떼의 삭제를 눌렀더니 목록에서 사라졌고, 표에도 네 줄만 남았어요. 조심할 점이 있어요. /admin은 로그인을 확인하지 않아서 이 버튼은 화면을 연 사람이면 누구나 눌러요. 내 컴퓨터에서만 켜는 지금은 괜찮지만, 이대로 배포하면 주소를 아는 누구나 메뉴를 지워요. 3강에서 사장님 확인을 넣기 전에는 배포하지 않아요. 앞 장의 git diff는 옮기기만 한 s114-move 태그와 비교한 것이고, 이 삭제 코드는 그 뒤에 더했어요." + CODE + SHOT + DRAWN)

o = [sec("p3global")] + head(P3, "globalThis에 두면 파일을 저장해도 Pool이 늘지 않아요")
NG = rd("dev-noglobal.log").rstrip("\n").split("\n")
GL = rd("dev-global.log").rstrip("\n").split("\n")
cut_ng = NG[NG.index("✓ Compiled in 21ms"):NG.index("✓ Compiled in 21ms") + 8]
cut_gl = GL[GL.index("✓ Compiled in 17ms"):GL.index("✓ Compiled in 17ms") + 8]
for k, (lines_, n_, lab, c, x) in enumerate([(cut_ng, NG.count("새 Pool을 만들어요"), "globalThis 없이", ERRC, 96), (cut_gl, GL.count("새 Pool을 만들어요"), "globalThis에 둘 때", GR, 984)]):
    o.append(p(f"position:absolute;left:{x}px;top:206px;font-size:32px;font-weight:900;color:{c}", e(lab), fade(k + 1) if k else ""))
    rows_ = [("warn" if "Pool" in l else ("dim" if l.startswith(" ") else "out"), l) for l in lines_]
    rows_ += [("cmd", 'grep -c "새 Pool을 만들어요" dev.log'), ("ok" if k else "err", str(n_))]
    th, tth, tcy = term(x, 266, 840, rows_, 18, title="npm run dev · lib/db.ts 저장 4번")
    o.append(f'<div{rise(k + 1)}>{th}</div>' if k else th)
    o.append(p(f"position:absolute;left:{x}px;top:{266 + tth + 44}px;font-size:120px;font-weight:900;line-height:1.1;color:{c}", str(n_), COUNT(k + 1, 1000)))
    o.append(p(f"position:absolute;left:{x + 24 + 72 * len(str(n_))}px;top:{266 + tth + 86}px;font-size:28px;font-weight:700;color:{SUB};white-space:nowrap", "번 새로 만들었어요", fade(k + 1) if k else ""))
W("p3global", o, "lib/db.ts의 globalThis가 정말 필요한지 세 봤어요. Pool을 만드는 자리에 새 Pool을 만들어요라는 console.log를 잠깐 넣고, dev 서버를 켠 채 lib/db.ts를 네 번 저장하면서 그때마다 /admin에서 품절 버튼을 눌렀어요. globalThis 없이 매번 new Pool을 하면 저장할 때마다 Pool이 두 개씩 새로 생겨서 모두 10번이 찍혔어요. 옛 Pool은 버려진 채 남아요. 쉬는 연결은 잠시 뒤 닫히지만, 접속 수가 적은 무료 플랜에서는 쌓이는 연결이 부담이 될 수 있어요. globalThis에 걸어 둔 코드로 같은 순서를 반복하면 처음의 2번 뒤로 늘지 않았어요. 하나가 아니라 2번인 까닭은 dev 서버가 이 파일을 스레드 두 곳에서 한 번씩 불러오기 때문이에요. globalThis는 스레드마다 따로 있어서 Pool도 스레드마다 하나씩이에요. 실험이 끝나면 console.log는 지워요." + TERM + " 두 로그는 같은 순서로 받은 실제 출력이고, 터미널에는 저장 한 번 뒤의 부분만 옮겼어요.")

o = [sec("p3rls")] + head(P3, "같은 표를 두 길로 물어봤어요: Data API는 [], pg는 4줄")
o.append(p(f"position:absolute;left:96px;top:206px;font-size:30px;font-weight:900;color:{GRAY}", "브라우저용 길 · publishable 키"))
CU = [("cmd", "curl -s -w '\\nHTTP %{http_code}\\n' \\"), ("out", '  "$URL/rest/v1/menus?select=id,name,price" \\'), ("out", '  -H "apikey: $KEY"')] + rows_of(rd("dataapi-publishable.txt"), "out", [("[]", "err")])
th, tth, tcy = term(96, 262, 840, CU, 19, title="터미널")
o.append(th)
o.append(tint(1, 96 + 20, tcy(3) - 15, 60, 30, ERRC, 0.35))
o.append(p(f"position:absolute;left:984px;top:206px;font-size:30px;font-weight:900;color:{DATC}", "서버의 길 · DATABASE_URL", fade(2)))
TL = [("cmd", "node --env-file=.env.local try.mjs")] + rows_of(rd("try1.txt"))
th2, tth2, tcy2 = term(984, 262, 840, TL, 19, title="터미널")
o.append(f'<div{rise(2)}>{th2}</div>')
o.append(tint(2, 984 + 20, tcy2(1) - 15, 40, 30, GR, 0.35))
o.append(note(96, 262 + tth + 40, 840, "RLS가 켜져 있고 정책이 없으니 <b>보여 줄 줄이 0개</b>예요. 오류가 아니라 HTTP 200에 빈 배열이에요.", INK, 28, rise(3)))
o.append(note(96, 262 + tth + 190, 840, "1강에서 체크를 풀어 <b>표 권한부터 없는</b> 프로젝트라면 42501 permission denied for table menus 오류가 와요.", SUB, 26, rise(3)))
o.append(note(984, 262 + tth2 + 40, 840, "pg는 <b>postgres 역할</b>로 붙어서 RLS를 건너뛰어요. 그래서 누가 무엇을 할 수 있는지는 서버 코드가 지켜요.", INK, 28, rise(4)))
W("p3rls", o, "RLS를 켜고 정책을 만들지 않은 효과를 직접 봐요. 왼쪽은 Supabase의 Data API에 publishable 키를 붙여 menus를 물은 결과예요. 1강에서 본 /rest/v1 주소예요. 응답은 HTTP 200에 빈 배열이에요. 표가 없거나 키가 틀린 것이 아니라, RLS가 이 요청에게 보여 줄 줄을 하나도 허락하지 않은 거예요. 이 화면은 새 표에 권한을 저절로 주는 로컬 프로젝트에서 받았어요. 1강에서 Grant API access 칸의 체크를 푼 프로젝트라면 표 권한부터 없어서 42501, permission denied for table menus 오류가 와요. 어느 쪽이든 브라우저는 menus를 읽지 못해요. 오른쪽은 같은 표를 pg로 물은 try.mjs이고 네 줄이 다 와요. DATABASE_URL의 사용자는 postgres 역할이고, 표를 만든 주인이라 RLS를 건너뛰어요. 그래서 이 과정은 표를 읽고 쓰는 일을 모두 서버의 pg로 하고, 권한 검사는 서버 코드에 둬요. publishable 키가 브라우저에 보여도 menus 표는 이 길로 열리지 않아요." + TERM + " URL에는 프로젝트 주소를, KEY에는 publishable 키를 넣어 두었어요.")
