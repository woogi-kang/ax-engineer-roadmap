# Slides of deck 114, part 4 to the end, the toc and deck.json. Run through gen.py after slides.py.

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "getMenus의 이름과 모양은 그대로, 안만 바뀌었어요")
ea = ed("s99", "data/menus.ts", left=96, top=230, w=840, fs=20)
eb = ed("final", "data/menus.ts", a=0, b=21, left=984, top=230, w=840, fs=20)
o.append(p(f"position:absolute;left:96px;top:188px;font-size:26px;font-weight:700;color:{GRAY}", "99: 파이썬 서버에서 받기"))
o.append(p(f"position:absolute;left:984px;top:188px;font-size:26px;font-weight:700;color:{SBC}", "114: Supabase 표에서 읽기"))
o.append(ea.html())
o.append(eb.html())
o.append(ea.boxw(1, ea.find("soldOut"), "soldOut", DATC))
o.append(eb.boxw(1, eb.find("sold_out: boolean"), "sold_out", DATC))
o.append(ea.tint(2, ea.find("await fetch"), 1, GRAY, 0.30))
o.append(eb.tint(2, eb.find("createClient()"), 1, SBC, 0.25))
o.append(eb.tint(2, eb.find(".from("), 1, SBC, 0.25))
o.append(ea.tint(3, ea.find("if (!res.ok)"), 3, ERRC, 0.20))
o.append(eb.tint(3, eb.find("if (error)"), 3, ERRC, 0.20))
o.append(caption(230 + max(ea.h, eb.h) + 40, "page.tsx는 await getMenus() 그대로예요. 실패하면 던지고 error.tsx가 받는 것도 같아요", 4, INK, 28))
W("cmp1", o, "99의 getMenus와 오늘의 getMenus를 나란히 놓았어요. 함수 이름, 돌려주는 Promise<Menu[]>, 쓰는 쪽의 await getMenus()는 같아요. 다른 곳은 셋이에요. 칸 이름이 soldOut에서 표와 같은 sold_out이 됐고, fetch 대신 createClient와 from, select를 써요. 실패 확인은 res.ok 대신 error를 봐요. 둘 다 실패하면 throw하고 error.tsx가 받아요. 오늘 getMenus는 검색어를 받는 모양으로 6파트에서 한 번 더 바뀌는데, 이 장은 그 끝 모양이에요." + PRET)

o = [sec("cmp2")] + head(P4, "SQL Editor에서 쓰던 SQL을 supabase-js로 옮기면 이래요")
TB = [("하는 일", "SQL Editor", "supabase-js"),
      ("모두 읽기", "select * from menus", 'from("menus").select()'),
      ("칸 고르기", "select id, name from menus", 'select("id, name")'),
      ("같은 값", "where sold_out = false", 'eq("sold_out", false)'),
      ("글자 찾기", "where name ilike '%카%'", 'ilike("name", "%카%")'),
      ("순서와 개수", "order by price desc limit 2", 'order("price", { ascending: false }).limit(2)'),
      ("한 줄", "where id = 3", 'eq("id", 3).maybeSingle()')]
rows_ = []
for k, (a_, b_, c_) in enumerate(TB):
    hd_ = k == 0
    rows_.append(f'<div style="height:{80 if hd_ else 104}px;display:flex;flex-direction:row;align-items:center;border-{"bottom:3px solid " + INK if hd_ else "top:2px solid " + LINE}">'
                 + p(f"width:300px;font-size:{26 if hd_ else 30}px;font-weight:700;color:{SUB if hd_ else INK}", e(a_))
                 + p(f"width:640px;font-family:{SANS if hd_ else MONO};font-size:{26 if hd_ else 25}px;font-weight:700;color:{SUB if hd_ else SBC}", e(b_))
                 + p(f"flex:1;font-family:{SANS if hd_ else MONO};font-size:{26 if hd_ else 25}px;font-weight:700;color:{SUB if hd_ else NXS}", e(c_)) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px">{rows_[0]}<div{STAGGER(1, 90)}>' + "".join(rows_[1:]) + '</div></div>')
o.append(caption(200 + 80 + 6 * 104 + 50, "supabase-js가 이 줄들을 Data API 주소로 바꿔 보내고, 그 뒤에서 Postgres가 같은 SQL을 돌려요", 2, SUB, 28))
W("cmp2", o, "SQL과 supabase-js를 한 표로 비교해요. 모두 읽기는 select 별표와 select(), 칸 고르기는 select에 칸 이름을 쉼표로, where는 eq, ilike는 같은 이름, order by와 limit도 비슷한 이름이에요. 한 줄만 받을 때는 maybeSingle을 붙여요. 6파트 상세 페이지에서 써요. supabase-js는 이 함수들을 Data API 주소로 바꿔 보내고, Supabase가 Postgres에서 같은 SQL을 돌려요. 그래서 SQL Editor에서 먼저 결과를 확인하고 코드로 옮기면 실수가 줄어요.")

# =====================================================================================================================
# Part 5: RLS and errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "RLS가 꺼져 있으면 publishable 키로 누구나 메뉴를 넣어요")
ej = jsed("insert", "js_insert_off", left=96, top=196, w=860, fs=21)
o.append(ej.html())
o.append(ej.lsp(1, ej.find(".insert("), bar=ERRC))
R = js_rows("js_insert_off", "insert")
th, thh, tcy = term(96, 196 + ej.h + 24, 860, R, 18, "next-cafe")
o.append(f'<div{rise(1)}>' + th + '</div>')
sel = Q("js_insert_off", "select", after=True)["out"]
sh_, shh, _ = sqled(1004, 196, 820, SQL["select"], 19, rise(2))
o.append(sh_)
rh_, rhh = results(1004, 196 + shh + 20, 820, sel, 23, rise(2), hl=[4], hlc=ERRC, order=3)
o.append(rh_)
o.append(tag(1004, 196 + shh + 20 + rhh + 46, "누가 넣었는지 묻지 않았어요", ERRC, 3, 26, lead=False))
o.append(caption(900, "publishable 키는 브라우저 코드에도 실릴 수 있는 공개 키예요. 표를 지키는 일은 RLS가 맡아요", 4, INK, 28))
W("er1", o, "지금 menus 표는 RLS가 꺼져 있어요. SQL로 만든 표는 RLS가 꺼진 채로 만들어져요. 이 상태에서 publishable 키로 insert를 하면 바닐라라떼가 그냥 들어가요. 오른쪽 select에서 다섯째 줄이 보여요. publishable 키는 이름처럼 공개해도 되는 키라서, 나중에 브라우저 코드에 실리면 누구나 볼 수 있어요. 그러니 이 키로 무엇을 할 수 있는지는 표마다 RLS라는 규칙으로 정해요. 확인한 뒤 바닐라라떼 줄은 delete로 지웠어요." + NODE + SQLR)

o = [sec("er2")] + head(P5, "RLS를 켜면 정책이 없는 동안 아무 줄도 안 보여요")
sh_, shh, _ = sqled(96, 196, 860, SQL["rls"], 24)
o.append(sh_)
rh_, rhh = results(96, 196 + shh + 20, 860, Q("rls_on", "rls")["out"], 24)
o.append(rh_)
y2 = 196 + shh + 20 + rhh + 60
o.append(p(f"position:absolute;left:96px;top:{y2}px;font-size:26px;font-weight:700;color:{SUB}", "p3res의 try.mjs를 그대로 다시 실행", rise(1)))
R = js_rows("rls_on", "select")
th, thh, tcy = term(96, y2 + 50, 860, R, 24, "next-cafe")
o.append(f'<div{rise(1)}>' + th + '</div>')
o.append(tag(96 + 24 + tw(R[-1][1], 24) + 34, tcy(len(R) - 1), "오류 없이 빈 배열", ERRC, 2, 26))
bh, bhh = pend(1004, 196, 820, 600, "rls_empty", "localhost:3000/menu", "rls_on", attrs=rise(3))
o.append(bh)
o.append(tag(1004, 196 + 600 + 46, "카드가 하나도 없어요", ERRC, 3, 26, lead=False))
W("er2", o, "SQL Editor에서 alter table로 menus의 RLS를 켜요. RLS는 Row Level Security, 줄마다 누가 읽고 쓸 수 있는지 검사하는 기능이에요. 켜기만 하고 정책을 안 만들면 아무에게도 허락하지 않은 상태예요. 그래서 같은 select가 빈 배열을 돌려줘요. error는 null이에요. 막혔다고 알려 주지 않고, 볼 수 있는 줄이 0개라고 답해요. 메뉴 화면도 오류 없이 카드만 사라져요. 화면이 비었는데 오류가 없으면 RLS 정책부터 의심해요." + SQLR + NODE + PEND)

o = [sec("er3")] + head(P5, "읽기 정책 하나를 만들면 메뉴가 돌아와요")
sh_, shh, scy = sqled(96, 196, 940, SQL["policy"], 26)
o.append(sh_)
PL = SQL["policy"].split("\n")
for k, (needle, txt, c) in enumerate([("for select", "읽기(select)만 허락해요", SBC), ("to anon", "로그인 안 한 사람, 한 사람 모두", USRC), ("using (true)", "모든 줄을", DATC)]):
    i = next(j for j, l in enumerate(PL) if needle in l)
    o.append(tag(96 + 30 + tw(PL[i], 26) + 24, scy(i), txt, c, k + 1, 25))
rh_, rhh = results(96, 196 + shh + 20, 940, Q("policy", "policy")["out"], 24, rise(1))
o.append(rh_)
sh2, sh2h, _ = sqled(96, 196 + shh + 20 + rhh + 30, 940, SQL["policies"], 17, rise(4), title="정책 확인")
o.append(sh2)
rh2, rh2h = results(96, 196 + shh + 20 + rhh + 30 + sh2h + 16, 940, Q("policy", "policies")["out"], 20, rise(4))
o.append(rh2)
bh, bhh = pend(1084, 196, 740, 640, "policy", "localhost:3000/menu", "policy", attrs=rise(5))
o.append(bh)
W("er3", o, "create policy로 읽기 정책을 만들어요. 이름은 사람이 알아보는 설명이라 한글로 써도 돼요. for select는 읽기만 허락한다는 뜻이에요. to anon, authenticated는 누구에게 허락하는지예요. anon은 로그인하지 않은 사람, authenticated는 로그인한 사람이에요. using 뒤의 조건이 참인 줄만 보여 주는데, true라서 모든 줄이에요. 메뉴판은 누구나 봐야 하니까요. pg_policies를 select하면 정책이 잘 들어갔는지 볼 수 있어요. 새로고침하면 메뉴 네 개가 돌아와요." + SQLR + PEND)

o = [sec("er4")] + head(P5, "쓰기 정책은 없어서 insert는 막히고 update는 0줄이에요")
ea_ = jsed("insert", "policy", left=96, top=196, w=860, fs=20)
o.append(ea_.html())
R = js_rows("policy", "insert")
th, thh, tcy = term(96, 196 + ea_.h + 20, 860, R, 18, "next-cafe", tid="er4-err")
o.append(th)
k_m = next(k for k, r in enumerate(R) if "message" in r[1])
o.append(box(1, 96 + 30, tcy(k_m) - 15, 800, 30, ERRC, 4, 8))
o.append(shake(1, "er4-err"))
eu = jsed("update", "policy", left=1004, top=196, w=820, fs=20, attrs=rise(2))
o.append(eu.html())
R2 = js_rows("policy", "update")
th2, th2h, tcy2 = term(1004, 196 + eu.h + 20, 820, R2, 22, "next-cafe")
o.append(f'<div{rise(2)}>' + th2 + '</div>')
o.append(tag(1004 + 24 + tw(R2[-1][1], 22) + 34, tcy2(len(R2) - 1), "바뀐 줄 0개, 오류 없음", ERRC, 3, 25))
o.append(caption(940, "메뉴를 고치는 일은 지금은 SQL Editor에서만 해요. 로그인한 직원만 쓰게 하는 정책은 다음에 만들어요", 4, SUB, 28))
W("er4", o, "정책은 읽기 하나뿐이라 쓰기는 여전히 막혀 있어요. insert를 하면 42501 오류와 함께 새 줄이 row-level security 정책을 어긴다고 나와요. 넣으려는 줄을 검사하니 오류로 알려 줘요. update와 delete는 달라요. 고칠 수 있는 줄을 먼저 고르는데 정책이 없어 0줄이 골라지니, 오류 없이 빈 배열이 와요. 조용히 아무 일도 안 일어나는 거예요. 지금 메뉴를 바꾸는 사람은 SQL Editor를 쓰는 우리뿐이고, SQL Editor는 RLS를 거치지 않는 관리자 권한으로 돌아요." + NODE)

o = [sec("er5")] + head(P5, "표 이름이 틀리면 schema cache에서 표를 못 찾아요")
ee = ed("e_table", "data/menus.ts", a=10, b=19, left=96, top=196, w=860, fs=18)
o.append(ee.html())
o.append(ee.boxw(1, ee.find('.from("menu")'), '"menu"', ERRC))
o.append(tag(ee.left + ee.w + 24, ee.cy(ee.find('.from("menu")')), "s가 빠졌어요", ERRC, 1, 26))
bh, bhh = pend(1220, 196, 604, 420, "e_table", "localhost:3000/menu", "e_table", lines=[("메뉴를 불러오지 못했어요", "err"), "다시 시도"], attrs=rise(3))
o.append(bh)
ER = errblock(G("e_table")["dev"], drop=("digest:",))
ER = [r for r in ER if r[1] not in ("}",)]
th, thh, tcy = term(96, 196 + ee.h + 30, 1728, ER, 18, "npm run dev")
assert 196 + ee.h + 30 + thh < 1040, thh
o.append(f'<div{rise(2)}>' + th + '</div>')
o.append(box(2, 96 + 30, tcy(0) - 15, tw(ER[0][1], 18) + 20, 30, ERRC, 4, 8))
W("er5", o, "from에 넣은 표 이름이 틀리면 어떻게 되는지 봐요. menus의 s를 빼고 저장했어요. 타입 검사로는 못 잡아서 실행해야 알아요. 터미널에 우리가 붙인 메뉴를 읽지 못했어요 뒤로 Could not find the table 'public.menu' in the schema cache가 찍혀요. public.menu라는 표를 못 찾았다는 뜻이에요. 그 아래에 data/menus.ts 17번째 줄에서 던졌다고 나와요. 화면은 error.tsx가 맡아요. 이 메시지를 보면 from 안의 표 이름과 SQL Editor의 표 이름을 한 글자씩 비교해요." + PRET + TERM + " 점선 칸의 글자는 97에서 만든 error.tsx의 글자이고, 이 화면은 브라우저가 그려서 캡처로 확인해요.")

o = [sec("er6")] + head(P5, ".env.local의 이름과 코드의 이름이 다르면 클라이언트를 못 만들어요")
es = ed("e_env", "lib/supabase/server.ts", a=0, b=10, left=96, top=196, w=900, fs=21)
o.append(es.html())
i_k = es.find("SUPABASE_KEY!")
o.append(es.boxw(1, i_k, "NEXT_PUBLIC_SUPABASE_KEY", ERRC))
ev = Ed(1044, 196, 780, ["NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:…", "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_…"], fname=".env.local", fs=20, path="next-cafe", min_fs=14)
o.append(ev.html().replace('<div style="position:absolute', '<div' + rise(1) + ' style="position:absolute', 1))
o.append(ev.boxw(1, 1, "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", GR))
ER = errblock(G("e_env")["dev"], drop=("digest:",))
ER = [r for r in ER if r[1] not in ("}",)]
ER = ER[:6] + [r for r in ER if r[1].startswith(" GET")]
th, thh, tcy = term(96, 196 + es.h + 30, 1728, ER, 19, "npm run dev")
o.append(f'<div{rise(2)}>' + th + '</div>')
o.append(box(2, 96 + 30, tcy(0) - 15, tw(ER[0][1], 19) + 20, 30, ERRC, 4, 8))
o.append(why("!: 이 값은 undefined가 아니라고 TypeScript에 약속해요. 틀려도 실행 전엔 몰라요", 3))
W("er6", o, "주소나 키의 이름을 틀리면 이런 오류가 나요. server.ts에서 키를 NEXT_PUBLIC_SUPABASE_KEY로 읽었는데, .env.local에는 NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY로 적혀 있어요. 없는 이름을 읽으면 undefined가 와서, 터미널에 Your project's URL and Key are required to create a Supabase client!가 찍혀요. 주소와 키가 있어야 클라이언트를 만든다는 뜻이에요. 위치는 server.ts 7번째 줄이에요. 이름 뒤의 느낌표는 이 값이 꼭 있다고 TypeScript에 약속하는 표시라 타입 검사로는 못 잡아요. .env.local을 고친 뒤에는 npm run dev를 다시 켜야 새 값을 읽어요." + PRET + TERM + " .env.local의 값은 줄여서 보였어요.")

o = [sec("er7")] + head(P5, "where 없는 update는 SQL Editor에서 모든 줄을 바꿔요")
sh_, shh, _ = sqled(96, 196, 860, SQL["update_all"], 26)
o.append(sh_)
o.append(results(96, 196 + shh + 16, 860, Q("update_all", "update_all")["out"], 24)[0])
y2 = 196 + shh + 16 + 52 + 36 + 44 + 24
rh_, rhh = results(96, y2, 860, Q("update_all", "select")["out"], 22, rise(1), hl=[0, 1, 2, 3], hlc=ERRC, order=1)
o.append(rh_)
eu = jsed("update_all", "policy", left=1004, top=196, w=820, fs=19, attrs=rise(2))
o.append(eu.html())
R = js_rows("policy", "update_all")
th, thh, tcy = term(1004, 196 + eu.h + 16, 820, R, 19, "next-cafe")
o.append(f'<div{rise(2)}>' + th + '</div>')
k_m = next(k for k, r in enumerate(R) if "message" in r[1])
o.append(box(3, 1004 + 30, tcy(k_m) - 15, 760, 30, ERRC, 4, 8))
sh3, sh3h, _ = sqled(96, y2 + rhh + 30, 860, SQL["update_fix"], 22, rise(4), title="되돌리기")
o.append(sh3)
o.append(tag(1004, 196 + eu.h + 16 + thh + 50, "supabase-js는 where 없는 update를 막아 줘요", SBC, 3, 25, lead=False))
W("er7", o, "라떼만 품절로 바꾸려다 where를 빼먹었어요. SQL Editor에서는 그대로 실행돼서 UPDATE 4, 메뉴 네 개가 모두 품절이 돼요. 메뉴 화면을 새로고침하면 카드 넷에 모두 품절이 붙어요. 같은 일을 supabase-js에서 eq 없이 하면 21000 오류로 UPDATE requires a WHERE clause가 와요. Data API가 조건 없는 update와 delete를 막아 줘요. SQL Editor에는 이 안전장치가 없어서, update와 delete는 실행 전에 where부터 확인해요. 되돌릴 때는 아래 줄처럼 라떼만 true가 되게 다시 써요." + SQLR + NODE)

# =====================================================================================================================
# Part 6: real cases
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "모카를 품절로 바꾸면 다음 새로고침에 바로 보여요")
sh_, shh, _ = sqled(96, 196, 860, SQL["soldout_on"], 25)
o.append(sh_)
o.append(results(96, 196 + shh + 16, 860, Q("soldout", "soldout_on")["out"], 24)[0])
rh_, rhh = results(96, 196 + shh + 16 + 156, 860, Q("soldout", "select")["out"], 23, rise(1), hl=[2], hlc=DATC, order=1)
o.append(rh_)
bh, bhh = pend(1004, 196, 820, 700, "soldout", "localhost:3000/menu", "soldout", attrs=rise(2))
o.append(bh)
o.append(caption(940, "코드도 서버도 건드리지 않았어요. /menu는 요청마다 표를 읽어요", 3, INK, 30))
W("rt1", o, "매장에서 모카 원두가 떨어졌어요. SQL Editor에서 id가 3인 줄의 sold_out을 true로 바꿔요. UPDATE 1이 떠요. where id = 3이 있어서 한 줄만 바뀌었어요. 메뉴 화면을 새로고침하면 모카에 품절이 붙어요. 코드를 고치거나 서버를 다시 켤 필요가 없어요. /menu는 요청이 올 때마다 Next 서버가 표를 읽기 때문이에요. 다 보고 나서 모카는 false로 되돌렸어요." + SQLR + PEND)

o = [sec("rt2")] + head(P6, "상세 페이지는 getMenu로 한 줄만 읽어요")
eg = ed("final", "data/menus.ts", a=21, b=35, left=96, top=196, w=900, fs=20)
o.append(eg.html())
i_q = eg.find(".eq(")
o.append(eg.under(1, i_q, '.eq("id", id)', DATC))
o.append(eg.under(1, i_q + 1, ".maybeSingle()", SBC))
ed_ = ed("final", "app/menu/[id]/page.tsx", a=10, b=17, left=96, top=196 + eg.h + 24, w=900, fs=20, attrs=rise(2))
o.append(ed_.html())
o.append(ed_.tint(2, ed_.find("if (!menu)"), 3, ERRC, 0.20))
R = js_rows("js_filters", "single")
th, thh, tcy = term(1044, 196, 780, R, 22, "eq(\"id\", 99).maybeSingle()")
o.append(f'<div{rise(1)}>' + th + '</div>')
o.append(tag(1044, 196 + thh + 40, "없으면 data도 error도 null", SBC, 1, 25, lead=False))
bh, bhh = pend(1044, 196 + thh + 90, 780, 420, "detail_3", "localhost:3000/menu/3", "detail", "/menu/3", attrs=rise(3))
o.append(bh)
o.append(tag(1044, 196 + thh + 90 + 420 + 40, "/menu/99는 not-found.tsx가 맡아요 (detail_99.png)", ERRC, 4, 24, lead=False))
W("rt2", o, "상세 페이지는 메뉴 하나만 필요해요. 99에서는 getMenus로 전부 받은 뒤 find로 골랐어요. 이제는 표에 바로 물어요. getMenu는 eq로 id가 같은 줄을 고르고 maybeSingle로 배열 대신 한 줄을 받아요. 없는 id면 data가 null이고 error도 null이에요. 그래서 page에서 menu가 없으면 96에서 배운 notFound()를 불러 not-found.tsx를 보여 줘요. 다음 메뉴 링크도 getMenu(menu.id + 1)로 읽어요. /menu/3은 모카 5500원과 다음: 녹차 링크가 나와요." + PRET + NODE + PEND)

o = [sec("rt3")] + head(P6, "검색칸은 주소의 ?q=로 서버에 검색어를 보내요")
ep = ed("final", left=96, top=196, w=960, fs=19, a=4, b=20)
o.append(ep.html())
o.append(ep.lsp(1, ep.find("searchParams"), bar=BRW))
o.append(ep.lsp(2, ep.find("<form"), 7, bar=BRW))
o.append(lspot_off(3))
em = ed("final", "data/menus.ts", a=9, b=15, left=96, top=196 + ep.h + 24, w=960, fs=19, attrs=rise(3))
o.append(em.html())
o.append(em.under(3, em.find(".ilike("), '.ilike("name", `%${keyword}%`)', DATC))
bh, bhh = pend(1104, 196, 720, 620, "final_q", "localhost:3000/menu?q=카", "final", "/menu?q=%EC%B9%B4", attrs=rise(4))
o.append(bh)
o.append(tag(1104, 196 + 620 + 46, "카를 치고 Enter: 아메리카노, 모카", BRW, 4, 24, lead=False))
W("rt3", o, "99에서는 MenuSearch라는 'use client' 컴포넌트가 받은 메뉴를 브라우저에서 걸렀어요. 이번에는 검색을 표에 맡겨요. input을 form으로 감싸고 name을 q로 주면, Enter를 칠 때 브라우저가 /menu?q=카로 이동해요. 58에서 배운 GET 폼 그대로예요. page는 searchParams에서 q를 꺼내 getMenus(q)에 넘기고, getMenus는 검색어가 있을 때만 ilike를 붙여요. 3파트에서 본 그 줄이에요. 메뉴가 수백 개가 돼도 브라우저는 고른 결과만 받아요. MenuSearch.tsx는 더 쓰지 않아서 지웠어요. 검색어가 주소에 남아서 그 주소를 친구에게 보내도 같은 결과가 나와요." + PRET + PEND)

o = [sec("rt4")] + head(P6, "키오스크의 /api/menus도 같은 getMenus로 표를 읽어요")
er_ = ed("final", "app/api/menus/route.ts", left=96, top=196, w=900, fs=26)
o.append(er_.html())
o.append(er_.under(1, er_.find("getMenus()"), "getMenus()", NXS))
o.append(er_.under(2, er_.find("sold_out"), "!m.sold_out", DATC))
api = G("final", "/api/menus")["html"]
items = json.loads(api)
apl = ["["] + ["  " + json.dumps(m, ensure_ascii=False) + ("," if k < len(items) - 1 else "") for k, m in enumerate(items)] + ["]"]
o.append(p(f"position:absolute;left:96px;top:{196 + er_.h + 50}px;font-size:28px;font-weight:700;color:{SUB}", "localhost:3000/api/menus", rise(3)))
o.append(card(96, 196 + er_.h + 100, 1180, 60 + 42 * len(apl), "".join(p(f"font-family:{MONO};font-size:22px;line-height:42px;color:{DATC};white-space:pre", e(l)) for l in apl), 3))
o.append(note(1320, 196, 504, "브라우저가 Supabase를 직접 부르지 않고 Next 주소 하나만 알아요. 키오스크 화면 코드는 99 그대로예요", SUB, 28, rise(4)))
W("rt4", o, "99에서 만든 키오스크용 Route Handler예요. GET 안에서 getMenus를 부르고 품절이 아닌 메뉴만 JSON으로 돌려줘요. getMenus가 Supabase를 읽으니 이 주소도 자동으로 표의 메뉴를 내줘요. 바꾼 곳은 칸 이름 sold_out 하나예요. 키오스크 화면은 여전히 fetch(\"/api/menus\")로 물어서, 브라우저 코드는 Supabase의 주소도 키도 몰라요. 메뉴 데이터가 어디 있든 Next 서버 한 곳에서 맡는 구조가 99부터 같아요." + PRET + " JSON은 그때 /api/menus가 실제로 돌려준 값이에요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("에러 없이 [] (화면이 빔)", "RLS를 켰는데 읽기 정책이 없어요", "create policy … for select"),
      ("42501 · violates row-level security", "쓰기 정책이 없어요", "SQL Editor에서 고치기"),
      ("PGRST205 · Could not find the table", "from 안의 표 이름이 틀렸어요", "SQL Editor의 표 이름과 비교"),
      ("42703 · column … does not exist", "select 안의 칸 이름이 틀렸어요", "hint의 Perhaps you meant 확인"),
      ("URL and Key are required", ".env.local 이름이 달라요", "이름을 맞추고 npm run dev 다시"),
      ("21000 · UPDATE requires a WHERE clause", "update에 조건이 없어요", ".eq(\"id\", …) 붙이기"),
      ("Did you mean 'sold_out'?", "타입의 칸 이름이 바뀌었어요", "m.sold_out으로 바꾸기")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:720px;font-family:{MONO};font-size:23px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:540px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 맨 위 줄이 가장 헷갈려요. 오류가 없는데 화면이 비면 RLS 정책부터 봐요. 나머지는 5파트와 3파트에서 직접 낸 오류예요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("표를 만들고 데이터를 넣어요", "SQL Editor", "create table … / insert into …", SBC),
       ("Next 서버에서 Supabase를 불러요", "lib/supabase/server.ts", "const supabase = await createClient();", NXS),
       ("표를 읽어요", "from().select()", 'supabase.from("menus").select("id, name")', SBC),
       ("실패를 알려요", "error 확인 후 throw", "if (error) { throw new Error(error.message); }", ERRC),
       ("누가 읽고 쓰는지 정해요", "RLS + create policy", "alter table menus enable row level security;", USRC),
       ("고르고 찾고 줄 세워요", "eq, ilike, order, maybeSingle", 'eq("id", 3).maybeSingle()', DATC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:580px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:500px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:21px;color:{SUB};white-space:pre", light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(note(96, 200 + 6 * 116 + 40, 1728, "Menu 타입은 오늘 손으로 적었어요. supabase gen types라는 명령으로 표에서 타입을 뽑는 방법도 있어요", GRAY, 24))
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 표를 만들고 데이터를 넣는 일은 SQL Editor에서 해요. Next 서버에서는 lib/supabase/server.ts의 createClient로 클라이언트를 만들어요. 표는 from과 select로 읽고, error가 있으면 throw해서 error.tsx에 맡겨요. 표마다 RLS를 켜고 정책으로 누가 읽고 쓰는지 정해요. 고르기는 eq, 글자 찾기는 ilike, 순서는 order, 한 줄은 maybeSingle이에요. Menu 타입은 손으로 적었는데, supabase gen types라는 명령으로 표에서 타입을 뽑을 수도 있어요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "Supabase 표를 Next에서 읽을 때 쓰는 줄")
CA = [("SQL", "create table menus (…);\nalter table menus enable row level security;\ncreate policy \"누구나 메뉴를 읽어요\"\non menus for select\nto anon, authenticated\nusing (true);"),
      ("설치", "npm install @supabase/supabase-js @supabase/ssr")]
CB = [("data/menus.ts", 'const supabase = await createClient();\nconst { data, error } = await supabase\n  .from("menus")\n  .select("id, name, price, sold_out")\n  .order("id");\nif (error) {\n  throw new Error(error.message);\n}'),
      ("하지 않기", "RLS 끈 채로 두기\nupdate menus set … (where 없음)\n.env.local 이름과 다른 이름")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 60 + 31 * (b_.count("\n") + 1)
        code = a_ not in ("하지 않기", "SQL", "설치")
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:170px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", light(b_) if code else e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "Supabase에서", SBC, CA, 860)
o += sheet(1020, "Next 서버에서", NXS, CB, 804)
W("cheatsheet", o, "Supabase 표를 Next에서 읽을 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 SQL Editor에서 할 일과 설치 명령이에요. 오른쪽은 data/menus.ts의 읽기 모양과 하지 말아야 할 세 가지예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", SBC, "가장 작은 예제", "min1", "min6"), ("Search", NXS, "하나씩 보기", "p3res", "p3ok"),
         ("Clock", GRAY, "99와 비교", "cmp1", "cmp2"), ("Warning", RED, "RLS와 오류", "er1", "er7"), ("Star", BRW, "실제 상황", "rt1", "rt4")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3res"}
SECTIONS["p4"] = {"description": "99와 비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "RLS와 오류", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "min5", "min6", "p3res", "p3eq", "p3order", "p3ilike", "p3getm",
        "p3sold", "p3ok", "cmp1", "cmp2", "er1", "er2", "er3", "er4", "er5", "er6", "er7", "rt1", "rt2", "rt3", "rt4", "trouble", "recap", "cheatsheet"]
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 파이썬 서버를 끄면 멈추는 99의 메뉴 화면과 큰 그림이에요. 2파트는 SQL Editor에서 표를 만들고 page.tsx에서 select 한 줄로 읽어요. 3파트는 data와 error, eq, order, ilike를 SQL과 나란히 보고 getMenus로 모아요. 4파트는 99와 비교해요. 5파트는 RLS를 직접 켜 보고 자주 나는 오류를 내 봐요. 6파트는 품절 바꾸기, 상세 페이지, 검색칸, 키오스크 주소예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "Supabase 2: 데이터베이스", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
print("pending shots:", sorted(set(PEND_LIST)))
