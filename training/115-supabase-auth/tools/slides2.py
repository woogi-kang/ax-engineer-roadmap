# Slides of deck 115, part 4 to the end, the table of contents and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "91의 장바구니와 오늘의 주문 표")
CMP = [("어디에 남나요", "그 브라우저의 localStorage", "Supabase의 orders 표"),
       ("다른 기기에서 열면", "비어 있어요", "같은 계정이면 같은 주문"),
       ("누구 것인지", "브라우저 하나 = 한 사람이라 따로 없어요", "user_id에 사용자 번호"),
       ("남이 보지 못하게", "남의 브라우저에 없으니 저절로", "RLS 정책 두 개"),
       ("필요한 것", "JSON.stringify, getItem", "로그인(쿠키), Server Action, 정책")]
o.append(rows_table(96, 210, 1728, [("", 420), ("91 · localStorage 장바구니", 640), ("115 · 로그인 + orders 표", 668)],
                    [tuple(e(x) for x in r) for r in CMP], 28, 112, 26, {**{(k, 1): BRW for k in range(5)}, **{(k, 2): SBC for k in range(5)}}, STAGGER(1, 80)))
o.append(caption(900, "잠깐 담아 두는 장바구니는 localStorage, 남아야 하는 주문은 로그인 + 표에 둬요", 2, INK, 30))
W("cmp1", o, "91의 장바구니와 오늘의 주문 표를 나란히 놓았어요. 장바구니는 그 브라우저의 localStorage에만 남아서 다른 기기에서는 비어 있어요. 대신 누구 것인지 따로 적을 필요가 없어요. 브라우저 하나가 곧 한 사람이니까요. 주문 표는 Supabase에 있어서 같은 계정으로 들어가면 어디서든 같은 주문이 보여요. 대신 모든 사람의 주문이 한 표에 모이니 user_id로 누구 것인지 적고, RLS 정책으로 남의 줄을 막아야 해요. 둘 다 쓸 데가 있어요. 결제 전의 장바구니는 localStorage로 충분하고, 주문 기록처럼 남아야 하는 것은 로그인과 표에 둬요.")

o = [sec("cmp2")] + head(P4, "버튼을 숨기는 것과 표에서 막는 것은 달라요")
o.append(nbox(96, 210, 840, 110, "화면에서만 막기", GRAY, "남의 주문 버튼을 안 그려요 · 입력 칸 min=1", None, fs=32))
o.append(say(96, 350, 840, "화면은 내 브라우저 안의 코드예요. 개발자 도구에서 요청을 직접 보내면 지나가요", INK, 28, 1, 400))
o.append(nbox(984, 210, 840, 110, "표에서 막기 (RLS · check)", SBC, "요청이 어디서 와도 같은 규칙", 2, fs=32))
o.append(code_card(984, 350, 840, [S("var", "a") + S("punc", ".") + S("fn", "from") + S("punc", "(") + S("str", '"orders"') + S("punc", ").") + S("fn", "insert") + S("punc", "({ ") + S("var", "user_id") + S("punc", ": ") + S("var", "B의번호") + S("punc", ", …})")],
                    22, rise(2), "rls_probe.mjs", "JS", "앱 밖에서 직접 보낸 요청")[0])
probe = [("a가 b 번호로 넣기", RLS["a_insert_as_b"], ERRC), ("a가 b의 줄 고치기", RLS["a_update_b_row"], DATA), ("a가 전부 지우기", RLS["a_delete_all"], DATA)]
for k, (what, r, c) in enumerate(probe):
    y = 520 + k * 100
    res_ = f'{r["status"]} · {r["error"]["code"]} 막힘' if r["error"] else f'{r["status"]} · 바뀐 줄 {len(r["data"])}개'
    o.append(say(984, y, 400, what, INK, 26, 3 + k))
    o.append(chip(1400, y - 4, res_, c, fade(3 + k), 24))
o.append(card(96, 520, 840, 300, p(f"font-size:26px;line-height:1.55;color:{INK};word-break:keep-all", f'입력 칸의 <code>min=1</code>을 건너뛰고 qty 0을 보내 봤어요.<br><br><span style="font-family:{MONO};font-size:21px;color:{ERRC}">{RUN["a_add_zero"]["red"][0]}</span><br><br>막은 것은 화면이 아니라 표의 check예요'), 3, ERRC))
o.append(caption(880, "화면은 편하게, 막는 일은 표에서 해요", 6, SBC, 32))
W("cmp2", o, "화면에서만 막는 것과 표에서 막는 것을 견줘 봐요. 남의 주문을 화면에 그리지 않거나, 잔 수 입력 칸에 min=1을 두는 것은 화면에서만 막는 거예요. 화면은 내 브라우저에서 도는 코드라서, 개발자 도구에서 요청을 직접 만들어 보내면 그냥 지나가요. 왼쪽은 min=1을 건너뛰고 qty 0을 보낸 결과예요. 화면이 아니라 표의 check 조건이 막았어요. 오른쪽은 앱 밖에서 supabase-js로 a 계정으로 로그인해 직접 보낸 요청들이에요. b의 번호로 주문을 넣으면 403과 42501로 막혀요. b의 줄을 고치거나 전부 지우려 하면 에러는 없지만 바뀐 줄이 0개예요. 수정과 삭제 정책이 없으니 고칠 줄이 하나도 안 보여서 그래요. 강사는 수업에서 개발자 도구 Console로 같은 요청을 보내는 장면을 보여 줘요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "로그인 폼에서 만나는 빨간 글자")
ER = [(RUN["wrong_login"]["red"][0], "없는 계정이거나 비밀번호가 틀려요", "이메일, 비밀번호를 다시"),
      (RUN["short_pw"]["red"][0], "가입할 때 비밀번호가 5자(12345)", "6자 이상으로"),
      (RUN["signup_dup"]["red"][0], "이미 가입한 이메일로 가입하기", "로그인 버튼으로"),
      (RES["variant_out"]["confirm_on"].split("signin_unconfirmed")[1].split("'")[1], "메일 확인을 켠 프로젝트에서 확인 전에 로그인", "메일의 링크를 눌러요 (6파트)")]
rws = []
for a_, b_, c_ in ER:
    rws.append(f'<div style="height:150px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
               + p(f"width:760px;font-family:{MONO};font-size:27px;font-weight:700;color:{ERRC}", e(a_))
               + p(f"width:560px;font-size:27px;color:{SUB};word-break:keep-all", e(b_))
               + p(f"flex:1;font-size:27px;font-weight:700;color:{INK};word-break:keep-all", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:210px;width:1728px;display:flex;flex-direction:column">' + "".join(rws) + '</div>')
o.append(say(96, 840, 1728, "Invalid login credentials는 계정이 없을 때도, 비밀번호가 틀릴 때도 같은 문장이에요", GRAY, 26, 2, 400))
W("er1", o, "로그인 폼 아래에 뜨는 빨간 글자들이에요. 모두 Supabase Auth가 돌려준 error.message를 그대로 보여 준 실제 문장이에요. Invalid login credentials는 계정이 없거나 비밀번호가 틀릴 때 나요. 둘 중 무엇인지 일부러 알려 주지 않아요. 알려 주면 남이 어떤 이메일이 가입돼 있는지 알아낼 수 있으니까요. 비밀번호를 5자로 가입하면 6자 이상이어야 한다고 나와요. 이미 가입한 이메일로 가입하기를 누르면 User already registered가 나와요. 마지막 Email not confirmed는 메일 확인을 켠 프로젝트에서 링크를 누르기 전에 로그인하면 나와요. 6파트에서 다시 봐요. 문장을 한국어로 바꿔 보여 주고 싶으면 error.code로 나눠서 바꾸면 돼요.")

NOUID = re.search(r"\['(.*)'\]", RES["variant_out"]["e_no_user_id"].split("\n")[3]).group(1)
o = [sec("er2")] + head(P5, "user_id를 빼먹으면 RLS가 막아요")
en = ed("e_no_user_id", "app/orders/actions.ts", left=96, top=196, w=900, fs=21, a=11, b=20)
o.append(en.html())
o.append(en.tint(1, en.find(".insert({"), 4, ERRC, 0.16))
o.append(tag(96, en.top + en.h + 40, "user_id 줄이 없어요", ERRC, 1, 28, lead=False))
o.append(frame(1040, 196, 784, 330, "localhost:3000/orders", "e_no_user_id", "user_id를 뺀 addOrder로 주문 넣기",
               ["내 주문", "아메리카노 2잔", "[녹차 ▾] [1] [주문 넣기]", f'<span style="color:{ERRC};font-weight:700">{NOUID}</span>'], rise(2), 23))
o.append(say(96, 640, 900, "넣기 정책: user_id가 내 번호여야 해요. 비어 있으면 같지 않으니 거절해요", INK, 28, 3))
o.append(say(1040, 580, 784, f'다른 사람 번호를 넣어도 같은 문장이에요 ({RLS["a_insert_as_b"]["status"]} · {RLS["a_insert_as_b"]["error"]["code"]})', SUB, 26, 4, 400))
o.append(why("오류 문장에 policy가 보이면 표가 아니라 정책 조건부터 봐요", 5))
W("er2", o, "addOrder에서 user_id 줄을 빼먹고 주문 넣기를 눌렀어요. 폼 아래에 new row violates row-level security policy for table orders가 떠요. 새 줄이 orders 표의 정책을 어겼다는 뜻이에요. 내 주문만 넣어요 정책은 user_id가 내 번호와 같아야 넣어 줘요. user_id가 비어 있으면 같지 않으니 거절해요. 다른 사람 번호를 넣어도 똑같은 문장이 나와요. 이 문장을 보면 표가 고장 났다고 생각하지 말고, 정책 조건과 넣은 값을 견줘 봐요. 고치는 법은 3파트에서 본 대로 getClaims의 sub를 user_id에 넣는 거예요." + PRET + WAIT)

o = [sec("er3")] + head(P5, "proxy.ts를 app 안에 두면 한 시간 뒤 로그인이 풀려요")
items = [(0, "next-cafe", "open"), (1, "app", "open"), (2, "proxy.ts", "file", RED), (2, "orders", "dir"), (1, "lib", "dir")]
ex, ys, exh = explorer(96, 210, 460, items, 26, "NEXT-CAFE")
o.append(ex)
o.append(tag(580, ys[2], "여기 두면 Next가 못 찾아요", ERRC, 1, 26))
d_bad = dl("e_proxy_in_app", "POST /login")
d_ok = dl("final", "POST /login")
th, thh, _ = term(96, 520, 1728, [("dim", d_ok), ("dim", d_bad)], 21, "npm run dev · 위: 맨 위에 둔 proxy.ts, 아래: app 안의 proxy.ts")
o.append(th.replace('<div style="position:absolute', f'<div{rise(2)} style="position:absolute', 1))
pseg = d_ok[d_ok.index("proxy.ts"):d_ok.index(",", d_ok.index("proxy.ts"))]
o.append(outline(2, 96 + 24 + tw(d_ok[:d_ok.index("proxy.ts")], 21) - 5, 520 + 52 + 16 + 1, tw(pseg, 21) + 10, 30, BRW, 3, 6))
EX_OK = [l for l in RES["variant_out"]["proxy_ok"].split("\n") if l.startswith("t")]
EX_BAD = [l for l in RES["variant_out"]["e_proxy_in_app"].split("\n") if l.startswith("t")]
rr = []
for a_, b_ in zip(EX_OK, EX_BAD):
    t_ = a_.split()[0]
    ok_main = a_.split("|")[1].strip().replace("내 주문 ", "").replace(" 잔", "잔") or "(비어 있어요)"
    bad_main = b_.split("|")[1].strip().replace("내 주문 ", "").replace(" 잔", "잔") or "(주문 목록이 없어요)"
    rr.append((t_[1:] + "초", ok_main, bad_main))
o.append(rows_table(96, 520 + thh + 30, 1728, [("로그인 뒤", 240), ("맨 위의 proxy.ts", 700), ("app 안의 proxy.ts", 788)], rr, 24, 50, 20,
                    {(2, 2): ERRC, (3, 2): ERRC}, rise(3)))
o.append(card(1000, 210, 824, 260, p(f"font-family:{MONO};font-size:20px;line-height:1.5;color:{ERRC}", "<br>".join([e(l) for l in RES["dev"]["expiry_in_app"].split("\n") if "AuthApiError" in l or "code:" in l][:2])) + p(f"margin-top:10px;font-size:20px;color:{SUB}", "같은 줄이 요청마다 여러 번 찍혀요"), 4, ERRC))
W("er3", o, "proxy.ts를 app 폴더 안에 두면 어떻게 될까요. Next는 proxy.ts를 프로젝트 맨 위나 src 폴더에서만 찾아요. app 안에 두면 그냥 평범한 파일이에요. 겉으로는 잘 돌아서 더 헷갈려요. 터미널을 보면 차이가 있어요. 맨 위에 두면 요청마다 proxy.ts에 걸린 시간이 같이 찍히는데, app 안에 두면 그 칸이 없어요. 문제는 시간이 지나야 보여요. 토큰은 한 시간짜리라서, 수업에서 보이려고 로컬 설정의 jwt_expiry를 30초로 줄여 실험했어요. 맨 위의 proxy.ts는 요청마다 쿠키를 새로 고쳐서 65초 뒤에도 주문이 보여요. app 안에 두면 새로 고치는 곳이 없어서 50초부터 주문 목록이 사라지고, 터미널에는 Invalid Refresh Token: Already Used가 요청마다 여러 번 찍혀요. 여러 곳이 같은 낡은 토큰으로 동시에 새로 받으려다 부딪힌 거예요. 실제 설정에서는 한 시간 뒤에 로그인이 풀려요. proxy.ts는 꼭 맨 위에 둬요." + TERM)

o = [sec("er4")] + head(P5, "로그인하자마자 Date.now() 오류가 나면 connection()을 넣어요")
dn = RES["dev"]["e_datenow"].split("\n")
i0 = next(i for i, l in enumerate(dn) if l.startswith("Error: Route"))
rows = [("err", dn[i0])] + [("out", l) for l in dn[i0 + 2:i0 + 3]] + [("dim", "…")] + [("out", l) for l in dn[i0 + 10:i0 + 18]]
th, thh, _ = term(96, 196, 1728, rows, 18, "npm run dev · server.ts에서 await connection()을 뺐을 때")
o.append(th)
ec = ed("final", "lib/supabase/server.ts", left=96, top=196 + thh + 30, w=900, fs=21, a=0, b=8)
o.append(sx("final", ec, rise(1)))
o.append(ec.tint(1, ec.find("await connection()"), 1, BRW, 0.25))
o.append(ec.tint(1, ec.find('import { connection }'), 1, BRW, 0.25))
o.append(frame(1040, 196 + thh + 30, 784, 940 - (196 + thh + 30), "localhost:3000/menu", "e_datenow-overlay", "Date.now() 오류의 개발 오버레이", [], rise(2)))
o.append(why("로그인 정보는 요청마다 달라요. 미리 그리지 말고 요청이 올 때 그리라고 알려요", 3))
W("er4", o, "server.ts에서 await connection()을 빼 봤어요. 로그인하기 전에는 아무 일도 없어요. 로그인한 뒤 /menu를 열면 터미널과 브라우저 오버레이에 Date.now() 오류가 떠요. supabase-js는 로그인한 상태에서 토큰이 낡았는지 보려고 현재 시각을 읽어요. 95에서 켠 Cache Components는 페이지를 미리 그려 두려고 하는데, 그리는 중에 현재 시각처럼 매번 달라지는 값을 읽으면 이렇게 멈춰요. 오류가 가리키는 곳은 layout의 UserMenu예요. UserMenu 하나에만 고치면 다음에는 orders 페이지에서, 그다음에는 메뉴 페이지에서 같은 오류가 나요. 그래서 모두가 거쳐 가는 server.ts의 createClient 맨 앞에 await connection()을 넣었어요. 이 줄은 여기부터는 요청이 와야 그린다고 Next에 알려 줘요. 오류 문장이 권하는 await io()도 같은 뜻인데, 공식 문서는 connection()을 안내해요." + TERM + WAIT)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "수업용 클라우드 프로젝트는 메일 확인을 꺼요")
o.append(cloudframe(96, 210, 840, 330, "cloud_confirm_email", "Confirm email 스위치를 끈 화면", "Authentication › Sign In / Providers › Email › Confirm email"))
o.append(cloudframe(984, 210, 840, 330, "cloud_smtp", "기본 메일 서버 안내와 Custom SMTP 설정 화면", "Authentication › Emails › SMTP Settings"))
FACT = [("새로 만든 클라우드 프로젝트", "Confirm email이 켜져 있어요. 가입하면 확인 메일부터 가요"),
        ("기본 메일 서버", "한 시간에 2통, 프로젝트 팀원 주소에만 보내요"),
        ("수업에서는", "Confirm email을 꺼요. 가입하면 바로 로그인돼요"),
        ("실제 서비스라면", "Custom SMTP(메일 발송 서비스)를 연결하고 다시 켜요")]
o.append(rows_table(96, 580, 1728, [("", 480), ("", 1248)], [tuple(e(x) for x in r) for r in FACT], 26, 84, 1,
                    {(0, 0): SBC, (1, 0): SBC, (2, 0): AUTH, (3, 0): AUTH}, STAGGER(1, 80)))
W("rt1", o, "클라우드에 새로 만든 Supabase 프로젝트는 Confirm email이 켜져 있어요. 가입하면 바로 로그인되지 않고, 확인 메일의 링크를 눌러야 해요. 그런데 Supabase가 기본으로 주는 메일 서버는 한 시간에 2통만 보내고, 프로젝트 팀원으로 등록된 주소에만 보내요. 2026년 12월 14일에 Supabase 문서에서 확인한 내용이에요. 수업에서 서른 명이 가입하면 대부분 메일을 받지 못해요. 그래서 수업용 프로젝트는 Authentication의 Email 설정에서 Confirm email을 꺼요. 그러면 2파트에서 본 것처럼 가입하자마자 로그인돼요. 실제 서비스에서는 메일 발송 서비스를 Custom SMTP로 연결한 뒤 다시 켜요. 이 장의 두 화면은 클라우드 대시보드에서 따로 찍어 넣을 자리예요. 한도를 넘겼을 때 뜨는 문장도 클라우드에서 찍어서 넣을 거예요. 로컬은 메일을 Mailpit이 받아서 이 한도가 걸리지 않아요." + CLOUD)

o = [sec("rt2")] + head(P6, "메일 확인을 켜면 링크를 눌러야 로그인돼요")
CO = RES["variant_out"]["confirm_on"].split("\n")
rows = [("out", l) for l in CO if l.startswith("signup") or l.startswith("signin")]
th, thh, _ = term(96, 196, 1728, rows, 21, "로컬 · enable_confirmations = true · 가입 넷, 확인 전 로그인 하나")
o.append(th)
for k, l in enumerate(rows):
    if "Email not confirmed" in l[1]:
        o.append(tint(1, 110, 196 + 52 + 16 + k * 31.5, 1700, 31.5, ERRC, 0.2))
MAIL = RES["mail"].split("\n")
mb = [l for l in MAIL if l.strip() and not l.startswith("-") and not l.startswith("{")]
o.append(card(96, 196 + thh + 30, 1100, 340, p(f"font-size:22px;color:{GRAY}", "Mailpit에 온 메일 (localhost:57324)")
              + p(f"margin-top:10px;font-size:30px;font-weight:900;color:{INK}", e(mb[0]))
              + p(f"margin-top:6px;font-family:{MONO};font-size:20px;color:{SUB}", "From: admin@email.com")
              + p(f"margin-top:16px;font-size:24px;line-height:1.5;color:{INK}", e(mb[2]))
              + p(f"margin-top:10px;font-family:{MONO};font-size:18px;line-height:1.45;color:{BL};word-break:break-all", e(mb[3].split("( ")[1].rstrip(" )"))), 2, SBC))
o.append(say(1240, 196 + thh + 40, 584, "가입 → 메일 → 링크 → 로그인", AUTH, 30, 3))
o.append(say(1240, 196 + thh + 110, 584, "링크의 token 값은 지웠어요(…). redirect_to는 config의 site_url이에요", GRAY, 22, 3, 400))
W("rt2", o, "메일 확인을 켠 쪽도 로컬에서 따라가 봤어요. config에서 enable_confirmations를 true로 바꾸고 다시 켰어요. 가입하기를 누르면 세션이 없어서 2파트에서 넣어 둔 안내, 메일함에서 확인 링크를 눌러 주세요가 떠요. 링크를 누르기 전에 로그인하면 Email not confirmed가 나와요. 로컬 Supabase는 진짜 메일을 보내지 않고 Mailpit이라는 가짜 메일함이 받아요. 넷 다 Confirm your email address라는 제목으로 들어왔어요. 메일의 링크를 누르면 확인이 끝나고 site_url로 돌아와요. 실제 서비스에서 링크를 누른 뒤 앱 안의 특정 페이지로 돌아오게 하려면 링크를 받아 주는 route를 하나 더 만들어요. 오늘은 수업용 설정처럼 메일 확인을 끄고 진행해요." + TERM)

o = [sec("rt3")] + head(P6, "정책이 없는 수정과 삭제는 에러 없이 0줄이에요")
ZR = [("a가 b의 주문을 99잔으로", ".update({ qty: 99 }).eq(\"user_id\", B의번호)", RLS["a_update_b_row"]),
      ("a가 모든 주문을 지우기", ".delete().neq(\"id\", 0)", RLS["a_delete_all"])]
for k, (what, code_, r) in enumerate(ZR):
    y = 220 + k * 230
    o.append(say(96, y, 700, what, INK, 30, 1 + k))
    o.append(code_card(96, y + 56, 1100, [S("var", "a") + S("punc", ".") + S("fn", "from") + S("punc", "(") + S("str", '"orders"') + S("punc", ")") + e(code_).replace('"user_id"', S("str", '"user_id"')).replace('"id"', S("str", '"id"'))],
                       22, rise(1 + k), "rls_probe.mjs", "JS")[0])
    o.append(chip(1240, y + 80, f'{r["status"]} · data {json.dumps(r["data"])} · error {json.dumps(r["error"])}', DATA, fade(1 + k), 24))
o.append(card(96, 700, 1728, 200, p(f"font-size:28px;line-height:1.55;color:{INK};word-break:keep-all", "update와 delete도 먼저 select처럼 볼 수 있는 줄을 골라요. 고칠 정책이 없으니 고를 줄이 0개이고, 0줄을 고친 것은 성공이라 에러가 없어요.<br>"
                                     f'<b style="color:{AUTH}">주문 취소를 만들려면</b> for delete 정책을 하나 더 달아요'), 3, AUTH))
W("rt3", o, "수정과 삭제 정책은 일부러 만들지 않았어요. 그 상태에서 a 계정으로 b의 주문을 99잔으로 고치거나 모든 주문을 지워 봤어요. 둘 다 상태 코드 200이고 에러가 없어요. 대신 바뀐 줄이 0개예요. RLS는 update와 delete를 할 때도 먼저 볼 수 있는 줄을 고르는데, 허락한 정책이 없으니 고를 줄이 하나도 없어요. 0줄을 고친 것은 실패가 아니라서 에러도 나지 않아요. 그래서 앱에서 삭제 버튼을 만들었는데 눌러도 아무 일이 없다면 에러를 찾지 말고 정책부터 봐요. 주문 취소를 만들려면 using 조건이 같은 for delete 정책을 하나 더 달면 돼요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("Invalid login credentials", "계정이 없거나 비밀번호가 틀려요", "다시 입력, 없으면 가입하기"),
      ("User already registered", "이미 가입한 이메일", "로그인 버튼으로"),
      ("Email not confirmed", "메일 확인이 켜져 있어요", "수업용은 Confirm email 끄기"),
      ("violates row-level security policy", "user_id가 없거나 내 번호가 아니에요", "getClaims의 sub를 user_id로"),
      ("violates check constraint", "qty가 0 이하예요", "1 이상으로"),
      ("Invalid Refresh Token: Already Used", "proxy.ts가 맨 위에 없어요", "app 밖, 프로젝트 맨 위로"),
      ("unstable value `Date.now()`", "로그인 뒤 미리 그리려 했어요", "createClient에 await connection()"),
      ("getSession() … could be insecure!", "서버에서 getSession을 썼어요", "getClaims로 바꾸기")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:90px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:700px;font-family:{MONO};font-size:23px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:560px;font-size:25px;color:{SUB};word-break:keep-all", e(b_))
                 + p(f"flex:1;font-size:25px;font-weight:700;color:{INK};word-break:keep-all", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(say(96, 940, 1728, "아무 오류 없이 수정·삭제가 안 되면: 그 동작의 정책이 있는지 봐요", SUB, 26, 2, 400))
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 셋은 로그인 폼에서, 가운데 둘은 주문 넣기에서, 아래 셋은 터미널에서 만나요. 맨 아래 줄처럼 오류가 없는데 아무 일도 안 일어나는 경우가 제일 찾기 어려워요. 그때는 정책부터 봐요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("가입, 로그인, 로그아웃", "Server Action + auth 함수", "auth.signInWithPassword({ email, password })", AUTH),
       ("폼 결과를 화면에", "useActionState + formAction", "const [state, action, pending] = useActionState(signIn, …)", BRW),
       ("서버에서 지금 누구인지", "getClaims (getSession 말고)", "const { data } = await supabase.auth.getClaims();", AUTH),
       ("로그인 안 했으면 돌려보내기", "proxy.ts + page의 redirect", 'redirect("/login");', NXS),
       ("내 줄만 보고 넣기", "RLS + 정책 두 개", "using ((select auth.uid()) = user_id)", SBC),
       ("주문에 주인 적기", "user_id = claims.sub", "user_id: data?.claims?.sub", DATA)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:500px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:500px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:21px;color:{SUB};white-space:pre", e(code_) if k == 4 else light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 가입, 로그인, 로그아웃은 Server Action 안에서 supabase.auth의 함수를 불러요. 결과 글자는 useActionState로 받아 보여 주고, 버튼마다 다른 action은 formAction으로 나눠요. 서버에서 지금 누구인지 알 때는 getClaims를 써요. 로그인하지 않은 사람은 proxy.ts가 먼저, page가 한 번 더 /login으로 돌려보내요. 진짜 마지막 문은 RLS예요. 정책 두 개로 내 줄만 보고 내 줄만 넣게 해요. 주문을 넣을 때 주인은 폼이 아니라 토큰의 sub에서 꺼내요. 다음 시간에는 메뉴 사진을 Storage에 올려요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "로그인과 RLS에 쓰는 줄")
CA = [("actions.ts", 'const supabase = await createClient();\nconst { error } = await supabase.auth.signInWithPassword({\n  email: String(formData.get("email")),\n  password: String(formData.get("password")),\n});\nif (error) {\n  return { message: error.message };\n}\nredirect("/orders");'),
      ("누구인지", "const { data } = await supabase.auth.getClaims();\nconst userId = data?.claims?.sub;"),
      ("파일 자리", "proxy.ts             프로젝트 맨 위\nlib/supabase/        client · server · proxy")]
CB = [("SQL", 'alter table orders enable row level security;\ncreate policy "내 주문만 봐요" on orders\n  for select to authenticated\n  using ((select auth.uid()) = user_id);\ncreate policy "내 주문만 넣어요" on orders\n  for insert to authenticated\n  with check ((select auth.uid()) = user_id);'),
      ("하지 않기", "getSession()으로 서버에서 판단\n폼으로 user_id 받기\napp/proxy.ts")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 50 + 29 * (b_.count("\n") + 1)
        plain = a_ in ("하지 않기", "파일 자리", "SQL")
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:29px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_) if plain else light(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "로그인 (Next 쪽)", AUTH, CA, 900)
o += sheet(1060, "RLS (Supabase 쪽)", SBC, CB, 764)
W("cheatsheet", o, "로그인과 RLS에 쓰는 줄을 한 장에 모았어요. 왼쪽은 Next 쪽이에요. Server Action에서 로그인하고, 실패하면 message를 돌려주고, 성공하면 redirect해요. 서버에서 누구인지는 getClaims로 읽어요. 파일 자리도 적어 뒀어요. 오른쪽은 Supabase 쪽 SQL이에요. RLS를 켜고 정책 두 개를 달아요. 아래는 하지 말아야 할 세 가지예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", AUTH, "가장 작은 예제", "min1", "min7"), ("Search", NXS, "하나씩 보기", "p3cookie", "p3out"),
         ("Lock", SBC, "비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er4"), ("Cloud", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3cookie"}
SECTIONS["p4"] = {"description": "비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "min5", "min6", "min7",
        "p3cookie", "p3claims", "p3redirect", "p3sql", "p3roles", "p3ab", "p3add", "p3out", "cmp1", "cmp2",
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
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 주문이 한 표에 섞이는 장면과 로그인 큰 그림이에요. 2파트는 파일 셋과 Server Action으로 가입, 로그인, 머리글까지 만들어요. 3파트는 쿠키 속 정보, getClaims, /orders 돌려보내기, orders 표와 정책, 주문 넣기와 로그아웃을 하나씩 봐요. 4파트는 91의 장바구니, 화면에서 막기와 견줘요. 5파트는 자주 만나는 오류 넷이에요. 6파트는 수업용 클라우드 설정, 메일 확인, 정책 없는 수정과 삭제예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "Supabase 3: 로그인과 내 주문", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
