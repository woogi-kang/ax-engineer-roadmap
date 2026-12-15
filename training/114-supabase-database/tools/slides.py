# Slides of deck 114, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 99와 비교", "5. RLS와 오류", "6. 실제 상황"
SQL = json.load(open(os.path.join(HERE, "pages", "sql.json")))


def errblock(dev, drop=()):
    """The dev-terminal lines from the first ⨯ through the GET line after it, as term() rows (font warnings skipped)."""
    ls = dev.rstrip("\n").split("\n")
    i = next(k for k, l in enumerate(ls) if l.startswith("⨯"))
    j = next(k for k in range(i, len(ls)) if ls[k].startswith(" GET"))
    rows = []
    for l in ls[i:j + 1]:
        if not l.strip() or any(d in l for d in drop):
            continue
        rows.append(("dim" if l.startswith(" GET") else ("err" if l.startswith("⨯") else "out"), l))
    return rows


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#B9A6F2;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 114</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">메뉴를<br>Supabase 표로</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">SQL Editor로 표를 만들고<br>Next 서버가 supabase-js로 읽어요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "localhost:3000/menu"), ("Next 서버", "#7FA6F2", "supabase.from(\"menus\")"), ("Supabase", "#B9A6F2", "Postgres · menus 표")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 메뉴를 파이썬 서버의 파일에서 Supabase의 표로 옮겨요. 99에서는 Next 서버가 파이썬 서버(92)의 menus.json을 fetch로 받아 왔어요. 113에서 Supabase 프로젝트를 만들고 주소와 키를 .env.local에 넣었어요. 오늘은 SQL Editor에서 menus 표를 만들고, Next 서버가 supabase-js로 그 표를 읽어 메뉴 화면을 그려요. 표를 지키는 RLS와 자주 나는 오류도 실제 출력으로 봐요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "파이썬 서버를 끄면 메뉴 화면이 멈춰요")
ew = ed("s99", "data/menus.ts", left=96, top=196, w=860, fs=23)
o.append(ew.html())
i_f = ew.find("await fetch")
o.append(ew.lsp(1, i_f, bar=DATC))
o.append(tag(ew.left, ew.top + ew.h + 44, "99의 끝: 메뉴는 파이썬 서버의 menus.json", SUB, 1, 26, lead=False))
OFF = errblock(G("s99_off")["dev"], drop=("at ignore-listed",))
th, thh, tcy = term(1004, 196, 820, OFF, 21, "npm run dev")
o.append(f'<div{rise(2)}>' + th + '</div>')
k_e = next(k for k, r in enumerate(OFF) if "ECONNREFUSED" in r[1])
o.append(box(3, 1004 + 30, tcy(k_e) - 18, 820 - 60, 36, ERRC, 4, 8))
o.append(caption(196 + max(thh, ew.h) + 110, "가격 하나를 바꿔도 menus.json을 고치고, 서버를 늘 켜 둬야 해요", 4, SUB, 30))
W("why", o, "99의 메뉴 화면은 파이썬 서버가 꺼지면 바로 멈춰요. 왼쪽은 99에서 끝낸 data/menus.ts예요. Next 서버가 localhost:8000의 menus.json을 fetch로 받아요. 파이썬 서버를 끄고 /menu를 열면 터미널에 fetch failed와 ECONNREFUSED가 찍혀요. 8000번에 아무도 없다는 뜻이에요. 화면은 97에서 만든 error.tsx가 맡아요. 메뉴 가격 하나를 바꾸려 해도 파일을 고쳐야 하고, 그 파일은 내 컴퓨터에만 있어요." + PRET + TERM)

o = [sec("why2")] + head(P1, "메뉴를 늘 켜져 있는 데이터베이스에 두고 싶어요")
ROWS = [("menus.json", "92", "내 컴퓨터의 파일", "파이썬 서버를 켜야 해요", "fetch(\"localhost:8000/…\")", GRAY),
        ("Docker Postgres", "34", "내 컴퓨터의 컨테이너", "docker start를 해야 해요", "SQL을 보낼 드라이버 필요", GRAY),
        ("Supabase", "113", "클라우드의 Postgres", "늘 켜져 있어요", "supabase.from(\"menus\")", SBC)]
hd = (f'<div style="height:70px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
      + p(f"width:420px;font-size:26px;font-weight:700;color:{SUB}", "어디에 두나") + p(f"width:400px;font-size:26px;font-weight:700;color:{SUB}", "있는 곳")
      + p(f"width:420px;font-size:26px;font-weight:700;color:{SUB}", "켜 두기") + p(f"flex:1;font-size:26px;font-weight:700;color:{SUB}", "Next에서 읽기") + '</div>')
rows_ = []
for nm, ch, where, on, how, c in ROWS:
    rows_.append(f'<div style="height:150px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                 + f'<div style="width:420px">' + p(f"font-size:38px;font-weight:900;color:{c}", e(nm)) + p(f"font-size:22px;color:{GRAY}", f"{ch}에서 배웠어요") + '</div>'
                 + p(f"width:400px;font-size:30px;color:{INK}", e(where)) + p(f"width:420px;font-size:30px;font-weight:700;color:{SBC if c == SBC else INK}", e(on))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{DATC if c == SBC else SUB}", e(how)) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:230px;width:1728px">{hd}<div{STAGGER(1, 120)} style="display:flex;flex-direction:column">' + "".join(rows_) + '</div></div>')
o.append(box(2, 90, 230 + 70 + 2 * 150 + 4, 1740, 142, SBC, 5, 14))
o.append(caption(830, "Supabase는 Postgres 데이터베이스에 바로 부를 수 있는 주소(Data API)를 붙여 줘요", 3, SUB, 30))
W("why2", o, "메뉴를 둘 곳을 셋 비교해요. 92의 menus.json은 파일이라 파이썬 서버를 켜야 읽혀요. 34에서 만든 Docker Postgres는 진짜 데이터베이스지만 내 컴퓨터에서만 돌고, Next에서 쓰려면 SQL을 보내는 드라이버를 따로 붙여야 해요. 113에서 만든 Supabase는 클라우드에 있는 Postgres라서 늘 켜져 있어요. 그리고 표마다 Data API라는 주소를 자동으로 만들어 줘서, Next는 supabase-js로 그 주소를 불러 표를 읽어요. 36~43에서 배운 SQL을 그대로 써요.")

# big picture
o = [sec("big")] + head(P1, "Next 서버가 Supabase에 묻고, 메뉴가 든 HTML을 보내요")
NY, NH, NW = 360, 200, 440
nodes = [(96, "브라우저", "localhost:3000/menu", BRW), (740, "Next 서버", "data/menus.ts", NXS)]
for x, t_, s_, c in nodes:
    o.append(nbox(x, NY, NW, NH, t_, c, s_, None, fs=36))
# Supabase: Data API in front of Postgres
SBX, SBW = 1384, 440
o.append(f'<div style="position:absolute;left:{SBX}px;top:{NY - 70}px;width:{SBW}px;height:{NH + 300}px;box-sizing:border-box;border:4px solid {SBC};border-radius:18px;background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:{SBX + 28}px;top:{NY - 54}px;font-size:34px;font-weight:900;color:{SBC}", "Supabase"))
o.append(nbox(SBX + 30, NY + 10, SBW - 60, 120, "Data API", SBC, "RLS로 검사", None, fs=30, fill="#F3EFFC"))
o.append(nbox(SBX + 30, NY + 200, SBW - 60, 120, "Postgres", SBC, "menus 표", None, fs=30, fill="#F3EFFC"))
o.append(arrow(SBX + SBW // 2, NY + 138, SBX + SBW // 2, NY + 192, SBC, None, 4, 16))
A1, A2 = NY + 60, NY + 140
o.append(arrow(96 + NW + 8, A1, 740 - 8, A1, BRW, 1, 5, 20))
o.append(arrow(740 + NW + 8, A1, SBX + 22, A1, NXS, 2, 5, 20))
o.append(arrow(SBX + 22, A2, 740 + NW + 8, A2, DATC, 3, 5, 20, dash=True))
o.append(arrow(740 - 8, A2, 96 + NW + 8, A2, NXS, 4, 5, 20, dash=True))
for x, y, t, c, od in [(96 + NW + 102, A1 - 34, "① GET /menu", BRW, 1), (740 + NW + 102, A1 - 34, "② select()", NXS, 2), (740 + NW + 102, A2 + 36, "③ 메뉴 4줄", DATC, 3), (96 + NW + 102, A2 + 36, "④ HTML", NXS, 4)]:
    o.append(label(x, y, t, c, od, 22))
o.append(svgpath("big-p2", f"M{740 + NW + 60},{A1} L{SBX - 40},{A1}"))
o.append(svgpath("big-p3", f"M{SBX - 30},{A2} L{740 + NW + 70},{A2}"))
o.append(dot(SBX - 40, A1, "요청", NXS, PATH(2, "big-p2", 1100), 18))
o.append(dot(740 + NW + 70, A2, "JSON", DATC, PATH(3, "big-p3", 1100), 18))
o.append(p(f"position:absolute;left:740px;top:{NY + NH + 36}px;width:{NW}px;text-align:center;font-family:{MONO};font-size:22px;line-height:1.6;color:{NXS}", ".env.local<br>URL + publishable 키", fade(2)))
o.append(caption(900, "브라우저는 Supabase를 직접 부르지 않아요. 99처럼 Next 서버가 받아 와요", 5, SUB, 28))
W("big", o, "오늘의 큰 그림이에요. 첫째, 브라우저가 Next 서버에 /menu를 달라고 해요. 둘째, Next 서버가 .env.local의 주소와 publishable 키로 Supabase의 Data API에 menus 표를 달라고 해요. Data API는 RLS라는 규칙으로 읽어도 되는지 보고 Postgres에서 줄을 꺼내요. 셋째, 메뉴 네 줄이 JSON으로 돌아와요. 넷째, Next 서버가 메뉴를 넣어 다 그린 HTML을 브라우저에 보내요. 99에서 파이썬 서버 자리에 Supabase가 들어간 그림이에요. RLS는 5파트에서 직접 켜 봐요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "SQL Editor에서 menus 표를 만들어요")
sh_, shh, scy = sqled(96, 196, 1100, SQL["create"], 27)
o.append(sh_)
CL = SQL["create"].split("\n")
for k, (needle, txt, c) in enumerate([("id bigint", "번호는 Postgres가 1, 2, 3…으로 매겨요", SBC), ("sold_out", "안 적으면 false", DATC), ("created_at", "넣은 시각이 자동으로 들어가요", GRAY)]):
    i = next(j for j, l in enumerate(CL) if needle in l)
    o.append(tag(1230, scy(i), txt, c, k + 1, 26))
rh_, rhh = results(96, 196 + shh + 36, 1100, Q("db_create", "create")["out"], 26, rise(4))
o.append(rh_)
o.append(why("generated always as identity: 번호를 직접 넣지 않고 Postgres에 맡겨요", 4))
W("min1", o, "Supabase 대시보드 왼쪽의 SQL Editor를 열고 menus 표를 만들어요. 36과 37에서 배운 create table 그대로예요. id는 generated always as identity라서 번호를 우리가 넣지 않고 Postgres가 1, 2, 3으로 매겨요. sold_out은 품절 여부이고 기본값이 false예요. created_at은 넣은 시각이 자동으로 들어가요. Run을 누르면 아래 결과 칸에 CREATE TABLE이 떠요. 칸 이름은 99의 soldOut 대신 데이터베이스에서 흔히 쓰는 sold_out으로 지어요. 이 차이는 3파트에서 다시 만나요." + SQLR)

o = [sec("min2")] + head(P2, "메뉴 네 개를 넣고 select로 확인해요")
sh_, shh, scy = sqled(96, 196, 820, SQL["insert"], 25)
o.append(sh_)
o.append(results(96, 196 + shh + 30, 820, Q("db_create", "insert")["out"], 24)[0])
sh2, sh2h, _ = sqled(1004, 196, 820, SQL["select"], 23, rise(1))
o.append(sh2)
rh_, rhh = results(1004, 196 + sh2h + 30, 820, Q("db_create", "select")["out"], 25, rise(1), hl=[1], hlc=ERRC, order=2)
o.append(rh_)
o.append(tag(1004, 196 + sh2h + 30 + rhh + 50, "라떼만 sold_out이 t(true)예요", ERRC, 2, 28, lead=False))
W("min2", o, "표에 메뉴 네 개를 넣어요. 42에서 배운 insert into를 한 번에 네 줄 넣는 모양이에요. id와 created_at은 적지 않아도 돼요. 결과는 INSERT 0 4로, 네 줄이 들어갔다는 뜻이에요. 오른쪽처럼 select로 바로 확인해요. id가 1부터 4까지 매겨졌고, 라떼만 품절이에요. Postgres는 true와 false를 t와 f로 보여 줘요. 이제 이 표를 Next에서 읽어요." + SQLR)

o = [sec("min3")] + head(P2, "Next에서 Supabase를 부를 패키지 두 개를 설치해요")
inst = RES["install"].rstrip("\n").split("\n")
nwarn = sum(1 for l in inst if l.startswith("npm warn"))
tail_ = [l for l in inst if not l.startswith("npm warn")]
TL = [("cmd", "npm install @supabase/supabase-js @supabase/ssr"), ("dim", f"npm warn … (ESLint 버전 경고 {nwarn}줄)")] + [("ok" if l.startswith("added") else "out", l) for l in tail_ if l.strip()]
th, thh, tcy = term(96, 196, 1100, TL, 24, "next-cafe")
o.append(th)
k_a = next(k for k, r in enumerate(TL) if r[1].startswith("added"))
o.append(underline(1, 96 + 24 + tw("", 24), 96 + 24 + tw(TL[k_a][1], 24), tcy(k_a) + 18, GR, 5))
PK = [("@supabase/supabase-js", RES["supabaseJs"], "표를 읽고 쓰는 함수 (from, select, eq …)"), ("@supabase/ssr", RES["ssr"], "Next 서버에서 쓰는 클라이언트 (쿠키 연결)")]
for k, (nm, v, d_) in enumerate(PK):
    yy = 196 + thh + 60 + k * 150
    o.append(p(f"position:absolute;left:96px;top:{yy}px;font-family:{MONO};font-size:34px;font-weight:700;color:{SBC}", e(nm), rise(2 + k)))
    o.append(p(f"position:absolute;left:96px;top:{yy + 54}px;font-size:28px;color:{SUB}", e(f"{v} · {d_}"), rise(2 + k)))
ENVL = ["NEXT_PUBLIC_SUPABASE_URL=https://…supabase.co", "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_…"]
o.append(p(f"position:absolute;left:1260px;top:196px;font-size:28px;font-weight:700;color:{SUB}", "113에서 넣어 둔 .env.local"))
ev = Ed(1260, 246, 564, ENVL, fname=".env.local", fs=18, path="next-cafe", min_fs=13)
o.append(ev.html())
o.append(note(1260, 246 + ev.h + 26, 564, "값은 각자 프로젝트의 주소와 키예요. 이 두 이름을 3분 뒤 코드에서 그대로 불러요", SUB, 24))
W("min3", o, "Next에서 Supabase를 부르려면 패키지 두 개가 필요해요. supabase-js는 from, select, eq처럼 표를 읽고 쓰는 함수를 줘요. ssr은 Next 서버에서 쓸 클라이언트를 만들어 주고, 로그인할 때 쓰는 쿠키를 Next와 이어 줘요. 80에서 배운 npm install로 둘을 한 번에 넣어요. 위쪽 npm warn 줄은 ESLint 버전 경고라 이번 설치와 상관없어서 줄였어요. 오른쪽은 113에서 만든 .env.local이에요. 주소와 publishable 키, 이 두 이름을 다음 장 코드에서 그대로 불러요. 설치 출력은 실제로 친 결과에서 경고 줄만 줄였어요.")

o = [sec("min4")] + head(P2, "lib/supabase/server.ts: Next 서버에서 쓸 Supabase 클라이언트예요")
es = ed("server", "lib/supabase/server.ts", left=96, top=180, w=1180, fs=19)
o.append(es.html())
i_c = es.find("createServerClient(")
i_u = es.find("SUPABASE_URL")
i_k = es.find("PUBLISHABLE_KEY")
i_g = es.find("cookies: {")
i_t = es.find("} catch")
o.append(es.lsp(1, i_c, bar=SBC))
o.append(tag(1310, es.cy(i_c), "Supabase를 부르는 객체를 만들어요", SBC, 1, 26))
o.append(es.lsp(2, i_u, 2, bar=DATC))
o.append(tag(1310, es.cy(i_u) + 16, ".env.local의 두 값", DATC, 2, 26))
o.append(es.lsp(3, i_g, i_t - i_g + 4, bar=USRC))
o.append(tag(1310, es.cy(i_g + 4), "쿠키 연결: 로그인에서 써요", USRC, 3, 26))
o.append(tag(1310, es.cy(i_g + 4) + 48, "지금은 공식 문서 모양 그대로", SUB, 3, 24, lead=False))
o.append(lspot_off(4))
o.append(tag(1310, es.cy(es.find("export async function")), "부를 때마다 await createClient()", NXS, 4, 26))
W("min4", o, "lib 폴더에 supabase 폴더를 만들고 server.ts를 넣어요. Supabase 문서의 Next.js 안내에 있는 모양을 그대로 옮긴 거예요. createServerClient가 Supabase를 부르는 객체를 만들어요. 첫째와 둘째 값은 .env.local에서 읽어요. 이름이 한 글자라도 다르면 5파트에서 보는 오류가 나요. 뒤의 cookies 부분은 로그인한 사용자를 알아보는 쿠키를 Next와 잇는 코드예요. 지금 단계에서는 쓰지 않지만, 로그인을 붙일 때 이 파일을 그대로 써서 미리 넣어 둬요. catch는 Server Component에서 쿠키를 바꾸려다 나는 오류를 넘기는 자리예요. cookies()가 await라서 createClient도 async 함수이고, 쓰는 쪽은 await createClient()로 불러요." + PRET)

o = [sec("min5")] + head(P2, "page.tsx에서 select() 한 줄로 표를 읽어요")
em = ed("min", left=96, top=196, w=1100, fs=21, a=2, b=22, squig={})
i_s = em.find(".select()")
i_m = em.find("menus.map")
it = tsc_items("min")[0]
em.squig = {i_m: "menus"}
o.append(em.html())
o.append(em.lsp(1, i_s - 1, 2, bar=SBC))
o.append(tag(1230, em.cy(i_s), "from(표 이름).select()", SBC, 1, 28))
o.append(em.tint(2, i_m, 1, ERRC, 0.18))
o.append(hover(1230, em.ly(i_m) - 20, 594, it[4], "ts(" + it[3][2:] + ")", 2))
o.append(note(1230, em.ly(i_m) + 130, 594, "표를 못 읽으면 menus는 null이에요. TypeScript가 그 경우를 짚어요", SUB, 26, fade(3)))
o.append(why("const { data: menus }: 받은 data를 menus라는 이름으로 꺼내요", 3))
W("min5", o, "가장 작게 써 봐요. createClient로 클라이언트를 만들고, from에 표 이름을, select에 아무것도 안 넣으면 모든 칸을 읽어요. 돌아온 객체에서 data를 꺼내 menus라는 이름을 붙여요. 71에서 배운 구조 분해에 이름 바꾸기를 더한 모양이에요. 저장하면 menus.map 아래 빨간 밑줄이 생겨요. 표를 읽지 못하면 data가 null이라서, null에 map을 부를 수 있다고 TypeScript가 알려 줘요. 표를 잘 읽는 지금은 화면도 나오지만, 실패를 다루는 줄이 필요해요." + PRET + TSC)

o = [sec("min6")] + head(P2, "error를 먼저 확인하면 밑줄이 사라지고 메뉴가 떠요")
em = ed("min_err", left=96, top=196, w=1000, fs=19, a=2, b=26)
i_e = em.find("if (error)")
o.append(em.html())
o.append(em.tint(1, i_e, 3, ERRC, 0.20))
o.append(tag(em.left + em.w - 330, em.cy(i_e + 1), "실패하면 error.tsx로", ERRC, 1, 24))
bh, bhh = pend(1140, 196, 684, 600, "min", "localhost:3000/menu", "min_err", attrs=rise(2))
o.append(bh)
dl = dev_rows(G("min_err")["dev"], keep=lambda l: "GET /menu" in l)
th, thh, _ = term(1140, 196 + 600 + 30, 684, [("dim", dl[0][1].strip())], 17, "npm run dev")
o.append(f'<div{rise(3)}>' + th + '</div>')
W("min6", o, "error가 있으면 throw로 던져요. 97에서 만든 error.tsx가 그 오류를 받아 메뉴를 불러오지 못했어요를 보여 줘요. throw 아래에서는 error가 없으니 data가 배열이라는 것을 TypeScript도 알아서 빨간 밑줄이 사라져요. 브라우저에서 /menu를 열면 Supabase 표의 메뉴 네 개가 99와 같은 카드로 떠요. 터미널에는 GET /menu 200이 찍혀요. 파이썬 서버는 이제 켜지 않아도 돼요." + PRET + PEND + TERM)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3res")] + head(P3, "결과는 늘 data와 error 두 칸으로 와요")
ej = jsed("select", "js_select_off", left=96, top=196, w=860, fs=22)
o.append(ej.html())
o.append(note(96, ej.top + ej.h + 24, 860, "try.mjs: 프로젝트 폴더에서 연습용으로 만든 파일이에요", GRAY, 22))
R1 = js_rows("js_select_off", "select")
th, thh, tcy = term(1004, 196, 820, R1, 19, "next-cafe")
o.append(f'<div{rise(1)}>' + th + '</div>')
o.append(tag(1004 + 24 + tw(R1[-1][1], 19) + 20, tcy(len(R1) - 1), "error: null", GR, 1, 24))
R2 = js_rows("js_filters", "wrong_col")
th2, th2h, tcy2 = term(1004, 196 + thh + 30, 820, R2, 19, "select(\"id, name, prize\")")
o.append(f'<div{rise(2)}>' + th2 + '</div>')
k_m = next(k for k, r in enumerate(R2) if "message" in r[1])
o.append(box(3, 1004 + 30, tcy2(k_m) - 16, 780, 32, ERRC, 4, 8))
o.append(tag(1004, 196 + thh + 30 + th2h + 40, "칸 이름을 틀리면 data는 null, 이유는 error.message에", ERRC, 3, 24, lead=False))
o.append(why("node --env-file=.env.local: .env.local의 값을 읽고 실행해요", 3))
W("p3res", o, "supabase-js의 결과는 언제나 data와 error 두 칸이에요. 하나씩 보려고 프로젝트 폴더에 try.mjs를 만들고 Node로 바로 실행해요. --env-file=.env.local을 붙이면 Next처럼 .env.local의 값을 process.env로 읽어요. 위 터미널은 잘 읽었을 때예요. data에 메뉴 배열이, error에 null이 와요. 아래는 price를 prize로 틀렸을 때예요. data는 null이고, error에 오류 코드와 이유가 와요. hint에 혹시 price였냐는 말까지 있어요. 그래서 코드에서는 error부터 확인해요." + NODE)


def filt(sid, title, sql_key, js_key, js_word, sql_word, notes, why_=None):
    o = [sec(sid)] + head(P3, title)
    sh_, shh, scy = sqled(96, 196, 820, SQL[sql_key], 24, title="SQL Editor")
    o.append(sh_)
    rh_, rhh = results(96, 196 + shh + 24, 820, Q("js_filters", sql_key)["out"], 24)
    o.append(rh_)
    ej = jsed(js_key, "js_filters", left=1004, top=196, w=820, fs=21, attrs=rise(1))
    o.append(ej.html())
    R = js_rows("js_filters", js_key)
    th, thh, tcy = term(1004, 196 + ej.h + 24, 820, R, 18, "next-cafe")
    o.append(f'<div{rise(1)}>' + th + '</div>')
    i_w = ej.find(js_word)
    x, y, w_, h_ = ej.word(i_w, js_word)
    o.append(box(2, x - 4, y + 2, w_ + 8, h_ - 4, DATC, 4, 8))
    li = next(j for j, l in enumerate(SQL[sql_key].split("\n")) if sql_word in l)
    sx = 96 + 30 + tw(SQL[sql_key].split("\n")[li][:SQL[sql_key].split("\n")[li].index(sql_word)], 24)
    o.append(box(2, sx - 4, scy(li) - 18, tw(sql_word, 24) + 8, 36, DATC, 4, 8))
    o.append(link(3, sx + tw(sql_word, 24) / 2, scy(li) + 22, x + w_ / 2, y + h_ - 2, DATC, 4))
    if why_:
        o.append(why(why_, 3))
    W(sid, o, notes + SQLR + NODE)


filt("p3eq", "eq는 SQL의 where 칸 = 값이에요", "where", "eq", '.eq("sold_out", false)', "where sold_out = false",
     "왼쪽은 SQL Editor, 오른쪽은 supabase-js예요. 품절이 아닌 메뉴만 고르려면 SQL에서는 where sold_out = false를 써요. supabase-js에서는 eq에 칸 이름과 값을 넣어요. eq는 equal, 같다는 뜻이에요. 결과는 양쪽 다 아메리카노, 모카, 녹차 세 개예요. select에 name, price만 적어서 두 칸만 왔어요.",
     'eq("칸", 값): 칸이 값과 같은 줄만 남겨요')
filt("p3order", "order와 limit은 SQL의 order by, limit이에요", "order", "order", '{ ascending: false }', "desc",
     "비싼 메뉴 두 개만 보고 싶어요. SQL은 order by price desc limit 2예요. supabase-js는 order에 칸 이름을 넣고, 큰 값부터면 ascending을 false로 줘요. 아무것도 안 주면 작은 값부터예요. limit은 SQL과 같은 이름이에요. 둘 다 모카 5500원, 라떼 5000원이 와요.",
     "ascending: false는 desc, 안 적으면 asc(작은 값부터)예요")
filt("p3ilike", "ilike는 이름에 글자가 들어 있는지 찾아요", "ilike", "ilike", '"%카%"', "'%카%'",
     "이름에 카가 들어간 메뉴를 찾아요. SQL에서는 ilike와 퍼센트 기호를 써요. 퍼센트는 아무 글자나 몇 개든이라는 뜻이라서, %카%는 앞뒤에 무엇이 있든 카가 들어 있으면 맞아요. ilike의 i는 대소문자를 가리지 않는다는 뜻이에요. supabase-js도 같은 이름 ilike에 같은 글자를 넣어요. 아메리카노와 모카가 나와요. 6파트에서 검색칸에 이 줄을 써요.",
     "%: 아무 글자나 0개 이상, ilike는 대소문자를 가리지 않아요")

o = [sec("p3getm")] + head(P3, "표를 읽는 코드는 data/menus.ts의 getMenus로 모아요")
eg = ed("p3ok", "data/menus.ts", left=96, top=196, w=1060, fs=23)
o.append(eg.html())
i_t = eg.find("sold_out: boolean")
i_s = eg.find(".select(")
i_o = eg.find(".order(")
i_e = eg.find("if (error)")
o.append(eg.boxw(1, i_t, "sold_out", DATC))
o.append(tag(1190, eg.cy(i_t), "표의 칸 이름과 같아요", DATC, 1, 26))
o.append(eg.under(2, i_s, '"id, name, price, sold_out"', SBC))
o.append(tag(1190, eg.cy(i_s), "필요한 칸만 골라요", SBC, 2, 26))
o.append(eg.under(3, i_o, '"id"', SBC))
o.append(tag(1190, eg.cy(i_o), "id 순서로", SBC, 3, 26))
o.append(eg.tint(4, i_e, 3, ERRC, 0.18))
o.append(tag(1190, eg.cy(i_e + 1), "error.tsx가 받아요", ERRC, 4, 26))
W("p3getm", o, "99에서 getMenus를 data/menus.ts에 모아 /menu와 /menu/[id]가 같이 썼어요. 이번에도 같은 자리에 같은 이름으로 둬요. 안의 내용만 fetch에서 supabase로 바뀌어요. Menu 타입의 칸 이름은 표와 같은 sold_out이에요. select에는 화면에 필요한 네 칸만 적고, order로 id 순서를 정해요. order를 빼면 Postgres는 순서를 약속하지 않아요. error가 있으면 메뉴를 읽지 못했어요라는 말을 붙여 던져요. 그러면 터미널에서 어디서 난 오류인지 바로 알아봐요." + PRET)

o = [sec("p3sold")] + head(P3, "칸 이름을 sold_out으로 바꾸면 TypeScript가 고칠 곳을 알려 줘요")
TI = tsc_items("getm")
rows_ = []
for f_, ln, col, code, msg in TI:
    rows_.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;gap:18px;padding:20px 26px;border-bottom:1px solid #2B2B2B">'
                 + '<span style="flex:none;width:26px;height:26px;margin-top:6px;border-radius:50%;background:#F14C4C;color:#1E1E1E;font-size:18px;font-weight:900;line-height:26px;text-align:center">✕</span>'
                 + '<div style="flex:1">' + p(f"font-family:{MONO};font-size:24px;line-height:1.45;color:#CCCCCC", e(msg)) + p(f"margin-top:6px;font-family:{MONO};font-size:21px;color:#8B949E", e(f"{f_}  [{ln}, {col}]  ts({code[2:]})")) + '</div></div>')
PROB = (f'<div{STAGGER(1, 150)} style="position:absolute;left:96px;top:250px;width:1728px;background:#1E1E1E;border-radius:16px;overflow:hidden">'
        + f'<div style="height:54px;background:#181818;display:flex;align-items:center;gap:30px;padding:0 26px">'
        + p(f"font-family:{SANS};font-size:20px;color:#FFFFFF;border-bottom:2px solid #0078D4;line-height:50px", f"문제 {len(TI)}") + p(f"font-family:{SANS};font-size:20px;color:#8B949E", "출력") + p(f"font-family:{SANS};font-size:20px;color:#8B949E", "터미널") + '</div>'
        + "".join(rows_) + '</div>')
o.append(p(f"position:absolute;left:96px;top:196px;font-size:26px;color:{SUB}", "page.tsx를 getMenus()로 바꾸고 저장한 뒤 VS Code 아래 문제 칸"))
o.append(PROB)
o.append(caption(250 + 54 + len(TI) * 132 + 60, "Did you mean 'sold_out'? 세 곳의 m.soldOut을 m.sold_out으로 바꿔요. MenuCard의 soldOut 이름은 그대로 둬요", 2, INK, 30))
W("p3sold", o, "Menu 타입의 칸 이름을 sold_out으로 바꾸면 soldOut을 쓰던 곳이 모두 빨개져요. VS Code 아래 문제 칸을 열면 세 군데가 나와요. route.ts, 상세 페이지, 메뉴 페이지예요. 메시지 끝의 Did you mean 'sold_out'?이 고칠 이름까지 알려 줘요. 세 곳의 m.soldOut을 m.sold_out으로 바꿔요. MenuCard는 98에서 만든 props 이름 soldOut을 그대로 두고, 넘기는 값만 soldOut={m.sold_out}으로 바꿔요. 이렇게 TypeScript가 이름이 바뀐 자리를 빠짐없이 찾아 줘요." + TSC)

o = [sec("p3ok")] + head(P3, "고치고 나면 /menu와 /api/menus가 표에서 읽어요")
bh, bhh = pend(96, 196, 860, 760, "p3ok", "localhost:3000/menu", "p3ok", "/menu")
o.append(bh)
api = G("p3ok", "/api/menus")["html"]
items = json.loads(api)
apl = ["["] + ["  " + json.dumps(m, ensure_ascii=False) + ("," if k < len(items) - 1 else "") for k, m in enumerate(items)] + ["]"]
o.append(p(f"position:absolute;left:1004px;top:196px;font-size:28px;font-weight:700;color:{SUB}", "localhost:3000/api/menus", rise(1)))
ap = card(1004, 250, 820, 70 + 40 * len(apl), "".join(p(f"font-family:{MONO};font-size:19px;line-height:40px;color:{DATC};white-space:pre", e(l)) for l in apl), 1)
o.append(ap)
o.append(note(1004, 250 + 70 + 40 * len(apl) + 30, 820, "route.ts의 filter((m) => !m.sold_out)로 품절인 라떼가 빠져요", SUB, 26, fade(2)))
W("p3ok", o, "세 곳을 고치면 문제 칸이 비고 화면이 다시 나와요. 메뉴 화면은 6장 전과 같지만 이번에는 getMenus 함수를 거쳐요. 99에서 만든 키오스크용 /api/menus도 같은 getMenus를 쓰니 따로 고칠 게 없어요. 품절을 거르는 filter의 칸 이름만 바꿨고, 라떼가 빠진 세 개가 JSON으로 와요." + PEND + " JSON은 그때 /api/menus가 실제로 돌려준 값이에요.")
