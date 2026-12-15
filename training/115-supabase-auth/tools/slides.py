# Slides of deck 115, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
RUN = RES["run"]
RLS = RES["rls"]
CL = RES["claims"]
NAV_A = RUN["a_add"]["nav"]          # 홈 메뉴 소개 내 주문 a@example.com 로그아웃


def dl(state, word):
    """first dev-log line of a state that contains word"""
    return next(l for l in RES["dev"][state].split("\n") if word in l)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 115</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">로그인하고<br>내 주문만 보기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">Supabase Auth로 가입과 로그인을 붙이고<br>RLS 정책 두 줄로 남의 주문을 막아요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "이메일 · 비밀번호"), ("Next 서버", "#7FA6F2", "Server Action · proxy.ts"), ("Supabase", "#B9A6F2", "Auth · orders + RLS")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#5FC6CF", 3 + k, 5, 20))
W("cover", cov, "오늘은 카페 앱에 로그인을 붙여요. 114에서 메뉴를 Supabase 표에서 읽었어요. 이번에는 이메일과 비밀번호로 가입하고 로그인하고 로그아웃하는 흐름을 만들어요. 그다음 orders 표를 만들고 RLS 정책 두 개를 달아서, 로그인한 사람이 자기 주문만 넣고 자기 주문만 보게 해요. 폼은 104와 105에서 배운 Server Action과 useActionState로 만들어요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "주문은 한 표에 모이는데, 누구 것인지 가려야 해요")
th, thh, _ = term(96, 220, 980, psql_rows(RES["psql"]["orders_all"]), 26, "psql · postgres 계정(관리자)")
o.append(th)
o.append(say(96, 220 + thh + 30, 980, "관리자 계정으로 보면 손님 둘의 주문이 한 표에 다 보여요", SUB, 26, 1, 400))
for k, (who, row, c) in enumerate([("a@example.com으로 로그인", "아메리카노 2잔", AUTH), ("b@example.com으로 로그인", "모카 1잔", AUTH)]):
    y = 240 + k * 300
    o.append(nbox(1200, y, 620, 120, who, c, None, 2 + 2 * k, fs=30))
    o.append(arrow(1510, y + 130, 1510, y + 180, c, 3 + 2 * k, 5, 16))
    o.append(chip(1330, y + 196, f"보이는 줄: {row} 하나", DATA, fade(3 + 2 * k), 26, False))
o.append(caption(880, "오늘의 목표: 같은 표에서 로그인한 사람이 자기 줄만 넣고, 자기 줄만 봐요", 6, AUTH, 30))
W("why", o, "카페 앱의 주문은 orders라는 표 하나에 모여요. 왼쪽은 관리자 계정인 postgres로 psql에 들어가서 본 실제 표예요. a@example.com의 아메리카노 2잔과 b@example.com의 모카 1잔이 한 표에 같이 있어요. 손님 화면은 달라야 해요. a로 로그인하면 아메리카노 한 줄만, b로 로그인하면 모카 한 줄만 보여야 해요. 이걸 하려면 두 가지가 필요해요. 지금 누가 쓰는지 알아내는 로그인, 그리고 그 사람 줄만 내주는 규칙이에요. 오늘 둘 다 만들어요. 이 표는 오늘 실습을 끝까지 한 뒤의 모습이에요." + TERM)

o = [sec("why2")] + head(P1, "91의 장바구니는 그 기기에만 남아요")
o.append(nbox(96, 240, 760, 300, "휴대폰 브라우저", BRW, None, None, fs=34))
o.append(chip(170, 380, 'localStorage "cart"', DATA, "", 28))
o.append(say(170, 450, 640, "아메리카노 2잔이 들어 있어요", INK, 28))
o.append(nbox(1064, 240, 760, 300, "노트북 브라우저", BRW, None, 1, fs=34))
o.append(chip(1138, 380, 'localStorage "cart"', GRAY, fade(1), 28))
o.append(say(1138, 450, 640, "비어 있어요", ERRC, 28, 1))
o.append(arrow(880, 390, 1040, 390, ERRC, 1, 5, 18, dash=True))
o.append(label(960, 340, "옮겨 가지 않아요", ERRC, 1, 24, False))
o.append(nbox(580, 640, 760, 170, "Supabase orders 표", SBC, "누구 주문인지 user_id로 적어 둬요", 2, fs=34))
o.append(arrow(476, 550, 640, 630, AUTH, 3, 5, 18))
o.append(arrow(1444, 550, 1280, 630, AUTH, 3, 5, 18))
o.append(label(420, 600, "a로 로그인", AUTH, 3, 24, False))
o.append(label(1500, 600, "a로 로그인", AUTH, 3, 24, False))
o.append(caption(870, "서버 표에 두고 로그인으로 사람을 알아보면, 어느 기기에서 열어도 같은 주문이 나와요", 4, INK, 30))
W("why2", o, "91에서는 장바구니를 localStorage의 cart에 저장했어요. 새로고침해도 남아서 좋았지만, 그 브라우저 안에만 있어요. 휴대폰에서 담은 장바구니는 노트북에서 열면 비어 있어요. 주문처럼 남아야 하는 기록은 서버 쪽 표에 둬야 해요. 그런데 표에 두면 모든 손님의 주문이 섞이니, 지금 들어온 사람이 누구인지 알아야 해요. 그래서 로그인이 필요해요. 같은 a 계정으로 로그인하면 어느 기기에서 열어도 a의 주문이 나와요.")

o = [sec("big")] + head(P1, "로그인은 세 곳을 오가요")
o.append(nbox(96, 300, 440, 170, "브라우저", BRW, "로그인 폼", None, fs=36))
o.append(nbox(740, 300, 440, 170, "Next 서버", NXS, "Server Action", 1, fs=36))
o.append(nbox(1384, 300, 440, 170, "Supabase Auth", AUTH, "auth.users", 2, fs=36))
o.append(arrow(546, 360, 730, 360, BRW, 1, 5, 18))
o.append(label(638, 322, "① 이메일·비번", BRW, 1, 22, False))
o.append(arrow(1190, 360, 1374, 360, NXS, 2, 5, 18))
o.append(label(1282, 322, "② signIn…", NXS, 2, 22))
o.append(arrow(1374, 420, 1190, 420, AUTH, 3, 5, 18))
o.append(label(1282, 460, "③ 세션(토큰)", AUTH, 3, 22, False))
o.append(arrow(730, 420, 546, 420, NXS, 4, 5, 18))
o.append(label(638, 460, "④ 쿠키에 저장", DATA, 4, 22, False))
o.append(nbox(96, 640, 440, 150, "다음 요청마다", BRW, "쿠키가 같이 가요", 5, fs=32))
o.append(nbox(740, 640, 440, 150, "proxy.ts", NXS, "쿠키 확인 · 새로 고침", 5, fs=32))
o.append(nbox(1384, 640, 440, 150, "orders 표", SBC, "RLS: 내 줄만", 6, fs=32))
o.append(arrow(546, 715, 730, 715, BRW, 5, 5, 18))
o.append(arrow(1190, 715, 1374, 715, NXS, 6, 5, 18))
o.append(label(1282, 676, "토큰을 들고", NXS, 6, 22, False))
o.append(caption(860, "로그인 결과는 쿠키에 남고, 표는 그 토큰을 보고 줄을 골라요", 7, INK, 30))
W("big", o, "오늘 만들 흐름을 한 장에 그렸어요. 위는 로그인하는 순간이에요. 브라우저가 폼으로 이메일과 비밀번호를 보내면, Next 서버의 Server Action이 Supabase Auth에 로그인을 요청해요. Auth는 확인이 되면 세션을 돌려주는데, 이 세션 안에 토큰이 들어 있어요. Next 서버는 그 세션을 쿠키에 담아 브라우저에 보내요. 아래는 그다음 요청이에요. 브라우저는 요청마다 쿠키를 같이 보내고, proxy.ts가 쿠키를 확인하고 필요하면 새로 고쳐요. 페이지가 orders 표를 읽을 때는 그 토큰을 들고 가요. 표에 달린 RLS 정책이 토큰 속 사용자 번호를 보고 그 사람 줄만 내줘요. 색은 끝까지 같아요. 브라우저는 초록, Next 서버는 파랑, Supabase는 보라, 사용자와 Auth는 청록, 데이터는 주황, 오류는 빨강이에요.")

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "패키지 둘을 깔고, 파일 셋으로 연결해요")
th, thh, _ = term(96, 210, 900, [("cmd", "npm install @supabase/supabase-js @supabase/ssr"), ("dim", "..."),
                                  ("out", f'@supabase/supabase-js {RES["versions"]["@supabase/supabase-js"]}'),
                                  ("out", f'@supabase/ssr {RES["versions"]["@supabase/ssr"]}')], 24, "next-cafe")
o.append(th)
o.append(say(96, 210 + thh + 20, 900, "설치된 판: npm ls로 확인한 값이에요", GRAY, 20, None, 400))
items = [(0, "next-cafe", "open"), (1, "lib/supabase", "open"), (2, "client.ts", "file", None, fade(2)), (2, "server.ts", "file", None, ""),
         (2, "proxy.ts", "file", NXS, fade(3)), (1, "proxy.ts", "file", NXS, fade(3)), (1, ".env.local", "file")]
ex, ys, exh = explorer(1000, 210, 420, items, 26, "NEXT-CAFE")
o.append(ex)
o.append(tag(1440, ys[2], "브라우저 컴포넌트용", BRW, 2, 24))
o.append(tag(1440, ys[3], "서버(page, action)용 · 114", NXS, None, 24))
o.append(tag(1440, ys[4], "요청마다 쿠키 새로 고침", NXS, 3, 24))
o.append(tag(1440, ys[5], "Next가 부르는 자리", NXS, 3, 24))
o.append(say(96, 560, 900, "쿠키를 읽고 쓰는 방법이 자리마다 달라서 셋이에요", INK, 30, 4))
o.append(rows_table(96, 640, 900, [("자리", 260), ("쿠키를 어떻게", 640)],
                    [("브라우저", "document.cookie를 라이브러리가 알아서"), ("서버 컴포넌트", "next/headers의 cookies()"), ("proxy", "request와 response 쿠키")],
                    24, 70, 20, {(0, 0): BRW, (1, 0): NXS, (2, 0): NXS}, rise(4)))
W("min1", o, "먼저 패키지 둘을 깔아요. supabase-js는 114에서 쓴 클라이언트이고, ssr은 그 클라이언트가 쿠키에 세션을 넣고 꺼내게 해 주는 도우미예요. 파일은 공식 안내대로 셋을 둬요. lib/supabase/client.ts는 브라우저에서 도는 컴포넌트용, server.ts는 114에서 만든 서버용이에요. 오늘 새로 lib/supabase/proxy.ts와 프로젝트 맨 위 proxy.ts를 만들어요. 왜 셋이냐면 쿠키를 다루는 방법이 자리마다 달라서예요. 브라우저는 라이브러리가 알아서 하고, 서버 컴포넌트와 Server Action은 next/headers의 cookies를 쓰고, proxy는 요청과 응답에 붙은 쿠키를 직접 만져요. .env.local은 114에서 만든 그대로예요. 오늘 실습에서 client.ts는 만들어만 두고, 다음 시간에 브라우저에서 파일을 올릴 때 써요.")

o = [sec("min2")] + head(P2, "서버용 클라이언트는 요청의 쿠키로 만들어요")
es = ed("final", "lib/supabase/server.ts", left=96, top=196, w=1180, fs=18, a=4, b=27)
o.append(es.html())
o.append(es.lsp(1, es.find("cookieStore.getAll()"), bar=DATA))
o.append(tag(es.left + es.w + 24, es.cy(es.find("cookieStore.getAll()")), "들어온 쿠키를 읽어요", DATA, 1, 26))
o.append(es.tint(2, es.find("cookieStore.set("), 2, DATA))
o.append(tag(es.left + es.w + 24, es.cy(es.find("cookieStore.set(")), "새 세션을 쿠키에 써요", DATA, 2, 26))
o.append(es.tint(3, es.find("await connection()"), 1, NXS))
o.append(tag(es.left + es.w + 24, es.cy(es.find("await connection()")), "요청이 올 때 만들어요", NXS, 3, 26))
o.append(why("getAll과 setAll 두 칸만 주면, 로그인 정보를 쿠키에 넣고 빼는 일은 라이브러리가 해요", 4))
W("min2", o, "114에서 만든 server.ts예요. createServerClient에 주소와 키를 주고, 쿠키를 읽는 getAll과 쓰는 setAll 두 함수를 넘겨요. 로그인하면 라이브러리가 setAll로 세션을 쿠키에 쓰고, 다음 요청에서 getAll로 꺼내 읽어요. 서버 컴포넌트에서는 쿠키를 쓸 수 없어서 try와 catch로 감싸 두는데, 그 일은 proxy.ts가 맡아요. 오늘 한 줄을 더했어요. 7번째 줄의 await connection()이에요. 로그인 정보는 요청마다 달라서 미리 그려 둘 수 없어요. Cache Components가 켜진 프로젝트에서 이 줄이 없으면 로그인한 뒤에 오류가 나요. 그 장면은 5파트에서 봐요." + PRET)

o = [sec("min3")] + head(P2, "proxy.ts는 모든 요청 앞에서 세션을 확인해요")
ep = ed("final", "proxy.ts", left=96, top=196, w=860, fs=20)
o.append(ep.html())
o.append(ep.under(1, ep.find("export async function proxy"), "proxy", NXS))
o.append(tag(96, ep.top + ep.h + 36, "이름이 proxy.ts, 자리는 프로젝트 맨 위(app 밖)", NXS, 1, 24, lead=False))
eu = ed("final", "lib/supabase/proxy.ts", left=1000, top=196, w=824, fs=19, a=29, b=42)
o.append(sx("final", eu, rise(2)))
i_c = eu.find("getClaims()")
o.append(eu.lsp(3, i_c, bar=AUTH))
o.append(tag(1000, eu.top + eu.h + 36, "쿠키의 토큰을 확인하고, 낡았으면 새로 받아 와요", AUTH, 3, 24, lead=False))
o.append(eu.tint(4, eu.find("if (!user"), 5, ERRC, 0.18))
o.append(tag(1000, eu.top + eu.h + 80, "로그인 안 했는데 /orders면 /login으로", ERRC, 4, 24, lead=False))
o.append(why("Next 16에서 middleware.ts가 proxy.ts로 이름이 바뀌었어요. 하는 일은 같아요", 5))
W("min3", o, "왼쪽은 프로젝트 맨 위에 두는 proxy.ts예요. Next 16에서 middleware.ts가 proxy.ts로 이름이 바뀌었어요. 페이지가 그려지기 전에 모든 요청이 이 함수를 먼저 지나가요. matcher는 그림 파일 같은 정적 파일만 빼는 공식 안내의 값 그대로예요. 오른쪽은 lib/supabase/proxy.ts의 뒷부분이에요. 앞부분은 server.ts처럼 쿠키 두 칸을 주는 코드이고, 응답 쪽 쿠키에도 써 주는 점만 달라요. 핵심은 getClaims 한 줄이에요. 쿠키의 토큰이 진짜인지 확인하고, 시간이 지나 낡았으면 새 토큰을 받아 응답 쿠키에 실어 보내요. 공식 안내는 createServerClient와 getClaims 사이에 다른 코드를 넣지 말라고 해요. 마지막으로 로그인하지 않았는데 /orders로 오면 /login으로 보내요. 이 세 줄은 오늘 덧붙인 거예요." + PRET)

o = [sec("min4")] + head(P2, "가입과 로그인은 Server Action 두 개예요")
ea = ed("final", "app/login/actions.ts", left=96, top=196, w=880, fs=18, a=8, b=26)
eb = ed("final", "app/login/actions.ts", left=1004, top=196, w=820, fs=18, a=27, b=42)
o.append(ea.html())
o.append(sx("final", eb, rise(2)))
o.append(ea.boxw(1, ea.find("auth.signUp"), "auth.signUp", AUTH))
o.append(eb.boxw(2, eb.find("auth.signInWithPassword"), "auth.signInWithPassword", AUTH))
o.append(ea.tint(3, ea.find("if (error)"), 3, ERRC, 0.18))
o.append(eb.tint(3, eb.find("if (error)"), 3, ERRC, 0.18))
o.append(ea.tint(4, ea.find('redirect("/orders")'), 1, BRW, 0.2))
o.append(eb.tint(4, eb.find('redirect("/orders")'), 1, BRW, 0.2))
o.append(ea.tint(5, ea.find("if (!data.session)"), 3, GRAY, 0.2))
yb = max(ea.top + ea.h, eb.top + eb.h) + 40
o.append(tag(96, yb, "빨강: 실패하면 error.message를 돌려줘요 · 초록: 성공하면 /orders로", INK, 4, 26, lead=False))
o.append(tag(96, yb + 50, "회색: 메일 확인을 켠 프로젝트면 가입 직후 세션이 없어요 (6파트)", GRAY, 5, 24, lead=False))
o.append(why("첫 인자 prev는 useActionState가 넘겨 주는 지난 결과예요(105)", 6))
W("min4", o, "app/login/actions.ts예요. 맨 위의 use server로 이 파일의 함수는 서버에서만 돌아요. 104에서 배운 Server Action이에요. signUp은 auth.signUp을, signIn은 auth.signInWithPassword를 불러요. 둘 다 폼에서 email과 password를 꺼내 넘겨요. 실패하면 error.message를 담아 돌려주고, 화면이 그 글자를 빨갛게 보여 줘요. 성공하면 세션이 쿠키에 담기고, revalidatePath로 화면을 새로 그리게 한 뒤 /orders로 보내요. signUp에는 한 줄이 더 있어요. 가입했는데 세션이 없으면 메일 확인을 기다리는 상태라서 안내를 돌려줘요. 로컬에서는 메일 확인이 꺼져 있어 바로 로그인돼요. 첫 인자 prev는 105에서 본 대로 useActionState가 넘겨 주는 지난 결과예요. 이 파일 아래쪽에 signOut도 있는데 3파트에서 봐요." + PRET)

o = [sec("min5")] + head(P2, "폼 하나에 버튼 둘, 버튼마다 다른 action이에요")
ef = ed("final", "components/LoginForm.tsx", left=96, top=196, w=880, fs=19, a=5, b=13)
eg = ed("final", "components/LoginForm.tsx", left=1004, top=196, w=820, fs=17, a=31, b=47)
o.append(ef.html())
o.append(sx("final", eg, rise(2)))
o.append(ef.tint(1, ef.find("useActionState(signUp"), 3, AUTH, 0.2))
o.append(ef.tint(1, ef.find("useActionState(signIn"), 3, AUTH, 0.2))
o.append(eg.boxw(2, eg.find("formAction={inAction}"), "formAction={inAction}", BRW))
o.append(eg.boxw(2, eg.find("formAction={upAction}"), "formAction={upAction}", BRW))
o.append(eg.tint(3, eg.find("{message &&"), 1, ERRC, 0.22))
o.append(tag(1004, eg.top + eg.h + 40, "로그인 → signIn, 가입하기 → signUp, 돌아온 글자는 빨갛게", BRW, 3, 24, lead=False))
o.append(frame(96, ef.top + ef.h + 30, 880, 940 - (ef.top + ef.h + 30), "localhost:3000/login", "login_error", "틀린 비밀번호로 로그인한 /login",
               ["로그인", "[이메일] [비밀번호 (6자 이상)]", "[로그인] [가입하기]", f'<span style="color:{ERRC};font-weight:700">{RUN["wrong_login"]["red"][0]}</span>'], rise(4)))
o.append(why("버튼의 formAction은 그 버튼으로 보낼 때만 쓸 action이에요. 폼 하나로 두 동작을 나눠요", 5))
W("min5", o, "components/LoginForm.tsx예요. 'use client' 컴포넌트이고, page.tsx는 이 폼을 그리기만 해요. 105에서 배운 useActionState를 두 번 써요. 하나는 signUp, 하나는 signIn이에요. 각각 지금 상태, 폼에 줄 action, 보내는 중인지를 돌려줘요. 폼은 하나이고 입력 칸도 이메일과 비밀번호 둘이에요. 버튼에 formAction을 주면 그 버튼을 눌렀을 때만 그 action으로 보내요. 로그인 버튼은 signIn으로, 가입하기 버튼은 signUp으로 가요. 돌아온 message가 있으면 아래에 빨간 글자로 보여 줘요. 보내는 동안은 버튼을 눌러도 다시 가지 않게 disabled를 걸었어요." + PRET)

o = [sec("min6")] + head(P2, "가입하기를 누르면 쿠키가 생기고 /orders로 가요")
o.append(frame(96, 196, 640, 420, "localhost:3000/login", "login", "/login 빈 폼", ["로그인", "[이메일] [비밀번호 (6자 이상)]", "[로그인] [가입하기]"]))
SA = RUN["signup_a"]
rows = dev_rows(RES["dev"]["final"], lambda l: "POST /login 303" in l, 1) + dev_rows(RES["dev"]["final"], lambda l: "GET /orders" in l, 1)
th, thh, _ = term(780, 196, 1044, rows, 19, "npm run dev")
o.append(th)
o.append(say(780, 196 + thh + 16, 1044, f'POST /login → 303, location: {SA["location"]}', NXS, 24, 1))
o.append(say(780, 196 + thh + 70, 1044, "응답에 붙은 쿠키", AUTH, 24, 2))
o.append(chip(780, 196 + thh + 116, SA["cookies"][-1], AUTH, fade(2), 24))
o.append(say(780, 196 + thh + 180, 1044, f'값은 base64-로 시작하는 {CL[0]["value_len"]}글자', GRAY, 22, 2, 400))
th2, thh2, _ = term(96, 680, 1728, psql_rows(RES["psql"]["users"]), 22, "psql · auth.users")
o.append(th2.replace('<div style="position:absolute', f'<div{rise(3)} style="position:absolute', 1))
W("min6", o, "a@example.com과 secret123으로 가입하기를 눌렀어요. 터미널에는 POST /login 303이 찍혀요. 303은 다른 주소로 가라는 답이고, 가라는 곳이 /orders예요. 이 303 응답에 sb-127-auth-token이라는 쿠키가 같이 와요. 브라우저는 쿠키를 저장하고 /orders를 열어서 GET /orders가 이어 찍혀요. 이름에 code-verifier가 붙은 보조 쿠키도 몇 개 생기는데, 라이브러리가 쓰는 것이라 신경 쓰지 않아도 돼요. 이름의 127은 Supabase 주소 127.0.0.1에서 왔어요. 값은 base64-로 시작하는 긴 글자이고, 그 안에 세션이 들어 있어요. 아래는 psql로 본 auth.users 표예요. a와 b가 authenticated 역할로 들어 있어요. b는 같은 방법으로 나중에 만들었어요. confirmed가 t인 것은 로컬에서 메일 확인이 꺼져 있어서 가입과 동시에 확인된 것으로 치기 때문이에요. 테스트 계정은 로컬에만 있는 예시 주소예요." + TERM + WAIT)

o = [sec("min7")] + head(P2, "머리글은 getClaims로 지금 누구인지 읽어요")
eum = ed("final", "components/UserMenu.tsx", left=96, top=196, w=1000, fs=20)
o.append(eum.html())
o.append(eum.lsp(1, eum.find("getClaims()"), bar=AUTH))
o.append(eum.under(2, eum.find("claims?.email"), "data?.claims?.email", AUTH))
o.append(eum.tint(3, eum.find("if (!email)"), 3, BRW, 0.18))
o.append(tag(eum.left + eum.w + 24, eum.cy(eum.find("if (!email)")), "없으면 로그인 링크", BRW, 3, 24))
o.append(eum.tint(4, eum.find("<form action={signOut}"), 1, NXS, 0.2))
o.append(tag(eum.left + eum.w + 24, eum.cy(eum.find("<form action={signOut}")), "있으면 이메일과 로그아웃", NXS, 4, 24))
o.append(frame(1150, 740, 674, 210, "localhost:3000/menu", "menu_header", "로그인한 뒤 머리글", ["머리글: " + NAV_A]))
o.append(why("getClaims는 토큰이 진짜인지 확인한 뒤, 안에 든 정보(claims)를 꺼내 줘요", 5))
W("min7", o, "components/UserMenu.tsx예요. 서버 컴포넌트라 async 함수로 쓰고, server.ts의 createClient를 불러요. getClaims는 쿠키의 토큰을 확인한 뒤 그 안의 정보를 꺼내 줘요. 이 정보를 claims라고 불러요. claims의 email이 없으면 로그인 링크를, 있으면 이메일과 로그아웃 버튼을 그려요. 로그아웃 버튼은 form의 action에 signOut을 줬어요. layout.tsx의 nav 오른쪽에 Suspense로 감싸 넣었어요. 오른쪽 아래는 로그인한 뒤 서버가 보낸 머리글 글자예요. 홈, 메뉴, 소개, 내 주문 다음에 a@example.com과 로그아웃이 붙었어요." + PRET + WAIT)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3cookie")] + head(P3, "쿠키 안의 토큰을 풀면 이런 정보가 나와요")
C2 = CL[2]["claims"]
cr = [("sub", C2["sub"], "사용자 번호 (auth.users의 id)", AUTH), ("email", C2["email"], "가입한 이메일", AUTH), ("role", C2["role"], "로그인한 사람의 역할", AUTH),
      ("aud", C2["aud"], "누구에게 쓰는 토큰인지", GRAY), ("iss", C2["iss"], "토큰을 만든 곳", GRAY), ("exp − iat", str(C2["exp"] - C2["iat"]) + "초", "한 시간 쓰고 새로 받아요", DATA)]
o.append(rows_table(96, 210, 1728, [("이름", 260), ("값", 820), ("뜻", 648)], [(a, e(b), c) for a, b, c, _ in cr], 24, 84, 22,
                    {(k, 0): c for k, (_, _, _, c) in enumerate(cr)}, STAGGER(1, 80), mono_cols=(0, 1)))
o.append(outline(2, 96, 262, 1728, 86, AUTH, 4, 10))
o.append(caption(880, "RLS 정책은 이 sub를 auth.uid()로 읽어서 표의 user_id와 견줘요", 3, AUTH, 30))
W("p3cookie", o, "쿠키에 든 세션에는 토큰이 있어요. 토큰을 풀면 이런 항목이 나와요. 실제로 a@example.com으로 로그인해 getClaims가 돌려준 값이에요. sub는 사용자 번호예요. auth.users 표의 id와 같아요. email은 가입한 이메일, role은 authenticated예요. 로그인한 사람은 이 역할로 표에 들어가요. iss는 토큰을 만든 곳, 여기서는 로컬 Supabase의 auth 주소예요. exp와 iat의 차이가 3600초, 한 시간이에요. 한 시간이 지나면 proxy.ts가 새 토큰을 받아 쿠키를 바꿔요. 이 중 sub가 오늘 제일 중요해요. RLS 정책이 auth.uid()로 이 값을 읽어요.")

o = [sec("p3claims")] + head(P3, "서버에서는 getSession을 믿지 않아요")
egs = ed("e_getsession", "components/UserMenu.tsx", left=96, top=196, w=900, fs=20, a=4, b=9)
o.append(egs.html())
o.append(egs.boxw(1, egs.find("getSession()"), "getSession()", ERRC))
warn = next(l for l in RES["dev"]["e_getsession"].split("\n") if l.startswith("Using the user object"))
o.append(card(96, 196 + egs.h + 30, 900, 330, p(f"font-family:{MONO};font-size:19px;line-height:1.5;color:{ERRC};word-break:break-word", e(warn)), 2, ERRC))
o.append(say(96, 196 + egs.h + 380, 900, "터미널에 요청마다 찍히는 경고", GRAY, 22, 2, 400))
o.append(say(1060, 230, 764, "Supabase 공식 안내", SBC, 26))
o.append(card(1060, 290, 764, 220, p(f"font-size:30px;line-height:1.5;color:{INK};font-style:italic", "“<b>Never</b> trust <code>supabase.auth.getSession()</code> inside server code such as Proxy. It reads the session out of the cookie without revalidating it.”"), 3, SBC))
o.append(rows_table(1060, 560, 764, [("", 260), ("하는 일", 504)], [("getSession", "쿠키에 적힌 그대로 꺼내요"), ("getClaims", "토큰의 서명을 확인하고 꺼내요")], 26, 90, 20,
                    {(0, 0): ERRC, (1, 0): AUTH}, rise(4), mono_cols=(0,)))
o.append(why("쿠키는 브라우저가 고쳐 보낼 수 있어요. 서버는 확인한 값(getClaims)만 써요", 5))
W("p3claims", o, "UserMenu에서 getClaims 대신 getSession을 써 봤어요. 화면은 똑같이 이메일을 보여 줘요. 그런데 터미널에 요청마다 경고가 찍혀요. getSession이 돌려준 user는 쿠키에서 바로 온 값이라 진짜가 아닐 수 있으니 확인하는 함수를 쓰라는 내용이에요. 공식 안내도 Proxy 같은 서버 코드에서는 getSession을 절대 믿지 말라고 해요. 쿠키는 브라우저가 가진 값이라 누군가 고쳐서 보낼 수 있어요. getClaims는 토큰의 서명을 확인한 뒤 꺼내 주니, 서버에서 누구인지 판단할 때는 getClaims를 써요. 경고 문장은 getUser를 권하는데, getClaims도 서명을 확인하는 함수라 공식 Next.js 안내는 getClaims를 써요." + TERM)

o = [sec("p3redirect")] + head(P3, "로그인 안 하고 /orders를 열면 /login으로 가요")
CU = RES["curl_orders"].split("\n")
th, thh, _ = term(96, 210, 960, [("cmd", "curl -i http://localhost:3000/orders")] + [("err" if "307" in l else "out", l) for l in CU[:2]], 24, "터미널 · 쿠키 없이")
o.append(th)
o.append(tint(1, 96 + 14, 210 + 52 + 16 + 36, 920, 36, ERRC, 0.22))
o.append(say(96, 210 + thh + 30, 960, "307은 잠깐 다른 주소로 가라는 답이에요", INK, 28, 2))
eu2 = ed("final", "lib/supabase/proxy.ts", left=1100, top=210, w=724, fs=20, a=34, b=39)
o.append(sx("final", eu2, rise(3)))
o.append(tag(1100, eu2.top + eu2.h + 36, "proxy.ts가 page보다 먼저 보내요", NXS, 3, 24, lead=False))
eo = ed("final", "app/orders/page.tsx", left=1100, top=eu2.top + eu2.h + 90, w=724, fs=20, a=6, b=11)
o.append(sx("final", eo, rise(4)))
o.append(tag(1100, eo.top + eo.h + 36, "page에도 한 번 더 둬요", NXS, 4, 24, lead=False))
o.append(frame(96, 600, 960, 330, "localhost:3000/login", "login", "/login 빈 폼", ["로그인", "[이메일] [비밀번호 (6자 이상)]", "[로그인] [가입하기]"], rise(2)))
W("p3redirect", o, "로그인하지 않은 채 /orders를 열면 어떻게 될까요. 쿠키 없이 curl로 물어봤어요. 답은 307 Temporary Redirect이고, location이 /login이에요. 브라우저는 이 답을 받으면 바로 /login을 열어요. 이 일은 proxy.ts가 page보다 먼저 해요. 그래서 orders 페이지 코드는 아예 돌지 않아요. 그래도 page 안에서 getClaims로 한 번 더 확인하고 redirect해요. proxy의 matcher를 바꾸거나 파일을 잘못 두면 page가 그대로 열릴 수 있어서, 데이터를 읽는 자리 가까이에서 한 번 더 막아 두는 거예요. 진짜 마지막 문은 다음 장의 RLS예요." + TERM + WAIT)

o = [sec("p3sql")] + head(P3, "orders 표를 만들고, RLS를 켜고, 정책 두 개를 달아요")
eq = sqled("115_orders.sql", left=96, top=196, w=1160, fs=22, title="orders.sql")
o.append(eq.html())
o.append(eq.under(1, eq.find("user_id uuid"), "user_id", DATA))
o.append(tag(eq.left + eq.w + 24, eq.cy(eq.find("user_id uuid")), "누구 주문인지", DATA, 1, 24))
o.append(eq.tint(2, eq.find("enable row level security"), 1, SBC, 0.25))
o.append(tag(eq.left + eq.w + 24, eq.cy(eq.find("enable row level security")), "켜면 정책이 없는 일은 다 막혀요", SBC, 2, 24, w=540))
o.append(eq.tint(3, eq.find('"내 주문만 봐요"'), 3, AUTH, 0.22))
o.append(tag(eq.left + eq.w + 24, eq.cy(eq.find('"내 주문만 봐요"') + 1), "읽기: 내 번호 = user_id인 줄만", AUTH, 3, 24, w=540))
o.append(eq.tint(4, eq.find('"내 주문만 넣어요"'), 3, AUTH, 0.22))
o.append(tag(eq.left + eq.w + 24, eq.cy(eq.find('"내 주문만 넣어요"') + 1), "넣기: user_id가 내 번호인 줄만", AUTH, 4, 24, w=540))
o.append(why("using은 읽을 줄을 고르고, with check는 새로 넣을 줄을 검사해요", 5))
W("p3sql", o, "Supabase의 SQL Editor에서 이 SQL을 돌렸어요. orders 표에는 user_id가 있어요. auth.users의 id를 가리키고, 사용자가 지워지면 그 주문도 같이 지워져요. qty는 0보다 커야 해요. 그다음 줄이 핵심이에요. enable row level security로 RLS를 켜면, 정책으로 허락하지 않은 일은 다 막혀요. 정책은 두 개예요. 내 주문만 봐요는 select 정책이에요. 로그인한 사람에게만 적용되고, using 조건이 참인 줄만 보여 줘요. 조건은 auth.uid(), 곧 토큰의 sub가 그 줄의 user_id와 같은가예요. 내 주문만 넣어요는 insert 정책이에요. with check 조건을 통과한 새 줄만 들어가요. auth.uid()를 select로 감싼 것은 공식 안내가 권하는 모양이에요. 줄마다 다시 계산하지 않아서 빨라요. 수정과 삭제 정책은 일부러 만들지 않았어요. 6파트에서 그 결과를 봐요.")

o = [sec("p3roles")] + head(P3, "로그인 안 한 사람이 orders를 읽으면 몇 줄이 나올까요?")
o.append(say(96, 210, 1728, "예상해 봐요: 에러가 날까요, 빈 목록일까요, 두 줄이 다 나올까요?", SUB, 30, None, 400))
an = RLS["anon_select"]
ai = RLS["anon_insert"]
rows = [("select", "anon (로그인 안 함)", f'{an["status"]} · [] (0줄, 에러 없음)', "정책이 없으니 보이는 줄이 없어요"),
        ("insert", "anon (로그인 안 함)", f'{ai["status"]} · {ai["error"]["code"]}', "넣기 정책이 없으니 막혀요"),
        ("select", "authenticated (a)", f'{RLS["a_select"]["status"]} · {len(RLS["a_select"]["data"])}줄', "내 주문만 봐요"),
        ("insert", "authenticated (a)", "200 · 1줄 들어감", "user_id가 내 번호일 때만")]
o.append(rows_table(96, 300, 1728, [("동작", 200), ("역할", 480), ("실제 결과", 520), ("까닭", 528)], [tuple(e(x) for x in r) for r in rows], 26, 96, 22,
                    {(0, 2): DATA, (1, 2): ERRC, (2, 2): AUTH, (3, 2): AUTH, (0, 1): GRAY, (1, 1): GRAY, (2, 1): AUTH, (3, 1): AUTH}, rise(1), mono_cols=(0, 2)))
o.append(outline(1, 96, 352, 1728, 96, DATA, 4, 10))
o.append(card(96, 800, 1728, 140, p(f"font-family:{MONO};font-size:22px;line-height:1.5;color:{ERRC}", e(ai["error"]["message"])), 2, ERRC))
W("p3roles", o, "먼저 예상해 봐요. 로그인하지 않은 사람이 orders 표를 select하면 몇 줄이 나올까요. 답은 0줄이에요. 에러도 나지 않아요. 상태 코드 200에 빈 목록이 와요. 로그인 안 한 사람의 역할은 anon이고, anon에게 select를 허락한 정책이 없으니 보이는 줄이 하나도 없어요. RLS는 읽기를 막을 때 에러 대신 빈 결과를 줘요. 넣기는 달라요. anon이 insert하면 401과 코드 42501, 그리고 아래 빨간 문장이 와요. 로그인한 a는 authenticated 역할이라 두 정책이 적용돼요. 자기 줄 하나를 읽고, user_id가 자기 번호인 줄을 넣을 수 있어요. 이 결과는 tools/rls_probe.mjs로 supabase-js에서 직접 요청해 받은 실제 값이에요.")

o = [sec("p3ab")] + head(P3, "같은 표, 누가 읽느냐에 따라 다른 줄이 나와요")
nm = {1: "아메리카노", 3: "모카"}
for k, (who, key, c) in enumerate([("a@example.com", "a_select", AUTH), ("b@example.com", "b_select", AUTH)]):
    x = 96 + k * 600
    o.append(nbox(x, 220, 560, 110, who, c, "authenticated", 1 + k, fs=28))
    rr = RLS[key]["data"]
    o.append(rows_table(x, 370, 560, [("id", 100), ("menu_id", 180), ("qty", 120)], [(str(r["id"]), str(r["menu_id"]), str(r["qty"])) for r in rr], 26, 70, 20, None, rise(1 + k), mono_cols=(0, 1, 2)))
    o.append(say(x, 520, 560, f'{len(rr)}줄 · {nm[rr[0]["menu_id"]]} {rr[0]["qty"]}잔', DATA, 28, 1 + k))
o.append(nbox(1296, 220, 528, 110, "postgres (관리자)", SBC, "RLS를 건너뛰어요", 3, fs=28))
th, thh, _ = term(1296, 370, 528, psql_rows(RES["psql"]["orders_all"]), 18, "psql")
o.append(th.replace('<div style="position:absolute', f'<div{rise(3)} style="position:absolute', 1))
o.append(say(96, 640, 1728, "id가 1 다음 3인 것은 실패한 넣기(qty 0)가 번호 2를 쓰고 끝났기 때문이에요", GRAY, 24, 4, 400))
o.append(frame(96, 720, 860, 250, "localhost:3000/orders", "orders_a", "a로 로그인한 /orders", ["내 주문", "아메리카노 2잔"], rise(5), 26))
o.append(frame(964, 720, 860, 250, "localhost:3000/orders", "orders_b", "b로 로그인한 /orders", ["내 주문", "모카 1잔"], rise(5), 26))
W("p3ab", o, "같은 orders 표를 세 사람이 읽었어요. a로 로그인해 select하면 id 1, 아메리카노 2잔 한 줄만 와요. b로 로그인하면 id 3, 모카 1잔 한 줄만 와요. 코드는 똑같이 select만 했어요. where를 쓰지 않았는데도 정책이 알아서 걸러요. 오른쪽은 관리자인 postgres로 본 표예요. 관리자는 RLS를 건너뛰니 두 줄이 다 보여요. 대시보드의 Table Editor도 관리자 권한이라 다 보여요. 그래서 대시보드에서 보이는 것과 앱에서 보이는 것이 다를 수 있어요. 번호가 1 다음 3인 까닭은 중간에 qty 0으로 넣다 실패한 요청이 2번을 쓰고 끝나서예요. 아래 두 창은 브라우저에서 본 /orders 자리예요." + WAIT)

o = [sec("p3add")] + head(P3, "주문 넣기는 user_id를 토큰에서 꺼내 넣어요")
ead = ed("final", "app/orders/actions.ts", left=96, top=196, w=1040, fs=21, a=7, b=26)
o.append(ead.html())
o.append(ead.lsp(1, ead.find("claims?.sub"), bar=AUTH))
o.append(tag(ead.left + ead.w + 24, ead.cy(ead.find("claims?.sub")), "토큰의 sub = 내 번호", AUTH, 1, 26))
o.append(ead.under(2, ead.find("user_id: userId"), "user_id: userId", DATA))
o.append(tag(ead.left + ead.w + 24, ead.cy(ead.find("user_id: userId")), "정책이 이 값을 검사해요", DATA, 2, 26))
o.append(ead.tint(3, ead.find('revalidatePath("/orders")'), 1, BRW, 0.2))
o.append(tag(ead.left + ead.w + 24, ead.cy(ead.find('revalidatePath("/orders")')), "목록을 새로 그려요", BRW, 3, 26))
o.append(frame(1180, 196, 644, 240, "localhost:3000/orders", "orders_a", "a로 로그인한 /orders", ["내 주문", "아메리카노 2잔", "[아메리카노 ▾] [2] [주문 넣기]"], rise(4), 24))
o.append(why("사용자가 보낸 칸이 아니라 서버가 확인한 토큰에서 user_id를 꺼내요", 5))
W("p3add", o, "app/orders/actions.ts의 addOrder예요. OrderForm 컴포넌트가 useActionState로 이 action을 써요. 먼저 getClaims로 토큰을 확인하고 sub를 꺼내요. 이 값이 내 사용자 번호예요. insert할 때 user_id에 이 값을 넣어요. 폼에 user_id 칸을 두고 브라우저가 보내게 하지 않는 것이 중요해요. 브라우저가 보낸 값은 바꿔 보낼 수 있어요. 메뉴 번호와 잔 수만 폼에서 받고, 누구 주문인지는 서버가 확인한 토큰에서 꺼내요. 혹시 다른 번호를 넣으려 해도 내 주문만 넣어요 정책이 막아요. 성공하면 revalidatePath로 /orders를 새로 그려서 방금 넣은 주문이 목록에 나와요." + PRET + WAIT)

o = [sec("p3out")] + head(P3, "로그아웃하면 쿠키가 비고, /orders는 다시 막혀요")
eso = ed("final", "app/login/actions.ts", left=96, top=196, w=860, fs=22, a=43, b=49)
o.append(eso.html())
o.append(eso.boxw(1, eso.find("auth.signOut()"), "auth.signOut()", AUTH))
seq = [("로그아웃 버튼", f'POST /menu → {RUN["a_signout"]["status"]}, location: {RUN["a_signout"]["location"]}', NXS),
       ("쿠키", "sb-127-auth-token이 지워져요 (남은 쿠키 0개)" if not RUN["a_signout"]["cookies"] else str(RUN["a_signout"]["cookies"]), AUTH),
       ("다시 /orders", f'{RUN["a_after_signout_orders"]["status"]} → {RUN["a_after_signout_orders"]["location"]}', ERRC),
       ("a로 다시 로그인", f'{RUN["a_signin_again"]["status"]} → /orders · ' + RUN["a_orders_again"]["main"].replace("내 주문 ", "").replace(" 잔", "잔"), DATA)]
for k, (a_, b_, c) in enumerate(seq):
    y = 530 + k * 110
    o.append(badge(96, y, k + 1, c, 2 + k))
    o.append(say(170, y + 4, 300, a_, c, 28, 2 + k))
    o.append(say(480, y + 6, 1344, e(b_), INK, 26, 2 + k, 400, ""))
W("p3out", o, "로그아웃은 actions.ts 맨 아래의 signOut이에요. auth.signOut을 부르면 세션이 끝나고 쿠키가 지워져요. 그다음 /login으로 보내요. 메뉴 화면에서 로그아웃을 눌러 실제로 따라가 봤어요. POST /menu에 303이 오고 location은 /login이에요. 응답 뒤 남은 쿠키는 없어요. 이 상태로 /orders를 열면 다시 307로 /login에 가요. a로 다시 로그인하면 아까 넣은 아메리카노 2잔이 그대로 있어요. 주문은 브라우저가 아니라 표에 남았으니까요.")
