# Slides of deck 135, cover to part 4. Run through gen.py, which defines the helpers.

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 7강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">상품 CRUD와<br>REST</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">상품을 등록하고 수정하고 삭제하는<br>API를 만들어요</p>']
COVR = [("C", "POST", "/products"), ("R", "GET", "/products/{product_id}"), ("U", "PUT", "/products/{product_id}"), ("D", "DELETE", "/products/{product_id}")]
for k, (ltr, m, path) in enumerate(COVR):
    y = 220 + k * 150
    cov.append(p(f"position:absolute;left:1130px;top:{y}px;width:90px;font-family:{MONO};font-size:84px;font-weight:900;line-height:110px;color:#F6F5F1;text-align:center", ltr, fade(2) + DELAY(k * 120)))
    cov.append(p(f"position:absolute;left:1250px;top:{y + 30}px;width:170px;padding:6px 0;border-radius:12px;background:#E79A2C;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", m, fade(2) + DELAY(k * 120 + 60)))
    cov.append(p(f"position:absolute;left:1446px;top:{y + 36}px;font-family:{MONO};font-size:26px;color:#BFC6D4;white-space:nowrap", e(path), fade(2) + DELAY(k * 120 + 60)))
W("cover", cov, "6강까지 만든 서버에서는 상품을 조회만 할 수 있어요. 여기에 상품을 등록하고 수정하고 삭제하는 API를 추가해요. 데이터를 다루는 네 가지 작업인 Create, Read, Update, Delete의 첫 글자를 모아 CRUD라고 불러요. 주소는 2강의 REST 규칙에 따라 /products와 /products/{product_id} 두 개만 쓰고, 어떤 작업인지는 메서드로 구분해요. 마지막에는 서버를 다시 시작하면 바꾼 상품이 모두 사라지는 것을 확인해요. 이 문제는 8강에서 상품을 PostgreSQL에 저장해서 해결해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why, the picture, CRUD
# =====================================================================================================================
P1 = "1. 상품 API가 필요한 이유"

o = [sec("why")] + head(P1, "지금은 상품 하나를 바꿀 때도 main.py를 고쳐야 해요")
WISH = [("지우개 새로 등록", GR), ("볼펜 품절 해제", OR), ("가위 판매 종료", RED)]
o.append(p(f"position:absolute;left:96px;top:206px;font-size:26px;font-weight:900;color:{CLI}", "관리자 부탁"))
o.append(f'<div{STAGGER(1, 140)} style="position:absolute;left:270px;top:196px;display:flex;flex-direction:row;gap:20px">'
         + "".join(p(f"padding:8px 22px;border-radius:12px;background:#FFFFFF;border:3px solid {c};font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(t)) for t, c in WISH) + '</div>')
start, ls = block("why_edit", "products = [", n=6)
ed = Ed(96, 280, 1728, ls, fname="main.py", fs=26, start=start, lang="PY", folder="shop-api")
o.append(ed.html())
i_l, i_y = ed.find("볼펜"), ed.find("지우개")
x_, y_, w_, h_ = ed.word(i_l, "False")
o.append(tint(2, x_ - 4, y_ + 3, w_ + 8, h_ - 6, OR, 0.45, dark=True))
o.append(tag(ed.end(i_l) + 30, ed.cy(i_l), "True를 False로 수정", lt(OR), 2, 26))
o.append(ed.tint(2, i_y, 1, GR, 0.25))
o.append(tag(ed.end(i_y) + 30, ed.cy(i_y), "가위를 지우고 지우개를 추가", lt(GR), 2, 26))
sv = saves("why")[0]["server"]
slines = [sv[0], "(5줄 생략)", sv[-2], sv[-1]]
ts = sterm(96, ed.top + ed.h + 28, 860, slines, 20, attrs=fade(3))
cmd, out, _ = R("why", 1)
tc = Term(980, ed.top + ed.h + 28, 844, [("cmd", cmd)] + kinds(out), 19, CLIENT, fade(4))
tc = Term(980, ed.top + ed.h + 28, 844, tc.lines, fit(tc.lines, 844, 20), CLIENT, fade(4))
bot_h = max(ts.h, tc.h)
o.append(ts.stretch(bot_h).html())
o.append(ts.box(3, 0, "Reloading...", OR))
o.append(tc.stretch(bot_h).html())
o.append(tc.mark(4, tc.find("지우개"), '"name":"지우개"', GR, 0, 0.35))
room("why", max(ts.bottom, tc.bottom), 960)
o.append(caption(max(ts.bottom, tc.bottom) + 18, "관리자는 main.py를 열 수 없어서 바꿀 것이 생길 때마다 개발자에게 부탁해요", 5, CLI, 30))
W("why", o, "상품을 담당하는 관리자가 개발자에게 세 가지를 부탁했어요. 지우개를 새로 등록하고, 볼펜의 품절을 풀고, 가위는 이제 팔지 않으니 목록에서 빼 달라는 내용이에요. 지금 서버에서는 main.py의 products 리스트를 직접 고쳐야 해요. 볼펜 줄의 True를 False로 바꾸고, 가위 줄을 지운 자리에 지우개를 적어서 저장했어요. fastapi dev는 파일이 바뀐 것을 감지해서 서버를 다시 시작해요. 서버 터미널에 나온 Reloading이 그 기록이에요. curl로 목록을 다시 조회하면 세 가지가 모두 반영돼 있어요. 고친 코드는 두 줄이지만, 관리자는 코드를 열 수 없으니 가격 하나를 바꿀 때도 개발자를 거쳐야 해요. 서버 터미널에서는 다시 시작하는 과정의 다섯 줄을 생략했어요." + REALN + SPLITN)

# big picture
o = [sec("big")] + head(P1, "관리 화면에서 버튼을 누르면 서버가 상품 리스트를 고쳐요")
ax, ay, aw, ah = 96, 220, 640, 600
o.append(f'<div style="position:absolute;left:{ax}px;top:{ay}px;width:{aw}px;height:{ah}px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {CLI};overflow:hidden">'
         + f'<div style="height:64px;background:#EEF3FC;display:flex;align-items:center;padding:0 28px">' + p(f"font-size:28px;font-weight:900;color:{CLI}", "상품 관리 · 관리자 화면") + '</div></div>')
ADM = [("스프링노트", "4500", ""), ("볼펜", "5000", "품절"), ("필통", "5500", ""), ("가위", "4800", "")]
BTN = {}
for k, (nm, pr, so) in enumerate(ADM):
    yy = ay + 84 + k * 92
    o.append(f'<div style="position:absolute;left:{ax + 24}px;top:{yy}px;width:{aw - 48}px;height:76px;display:flex;flex-direction:row;align-items:center;gap:18px;border-bottom:2px solid {LINE}">'
             + p(f"width:180px;font-size:26px;color:{INK}", e(nm)) + p(f"width:90px;font-family:{MONO};font-size:24px;color:{SUB}", pr)
             + p(f"width:70px;font-size:22px;font-weight:700;color:{RED}", so) + '</div>')
    if nm == "볼펜":
        BTN["put"] = (ax + 400, yy + 38)
        o.append(p(f"position:absolute;left:{ax + 400}px;top:{yy + 18}px;padding:4px 14px;border-radius:8px;border:2px solid {CLI};font-size:22px;font-weight:700;color:{CLI}", "품절 해제"))
    if nm == "가위":
        BTN["del"] = (ax + 400, yy + 38)
        o.append(p(f"position:absolute;left:{ax + 400}px;top:{yy + 18}px;padding:4px 14px;border-radius:8px;border:2px solid {CLI};font-size:22px;font-weight:700;color:{CLI}", "삭제"))
yb = ay + 84 + 4 * 92 + 30
o.append(p(f"position:absolute;left:{ax + 24}px;top:{yb}px;width:{aw - 48}px;box-sizing:border-box;padding:12px 0;border-radius:12px;background:{CLI};text-align:center;font-size:26px;font-weight:700;color:#FFFFFF", "+ 상품 등록 (지우개, 5200원)"))
BTN["post"] = (ax + aw - 24, yb + 28)
sx, sy, sw_, sh_ = 1280, 250, 544, 540
o.append(f'<div style="position:absolute;left:{sx}px;top:{sy}px;width:{sw_}px;height:{sh_}px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {SRV}">'
         + p(f"position:absolute;left:28px;top:20px;font-family:{MONO};font-size:30px;font-weight:700;color:{SRV}", "서버 · main.py")
         + p(f"position:absolute;left:28px;top:76px;font-family:{MONO};font-size:24px;color:{SUB}", "products = [") + '</div>')
for k, (nm, pr, so) in enumerate(ADM):
    o.append(p(f"position:absolute;left:{sx + 60}px;top:{sy + 124 + k * 62}px;font-family:{MONO};font-size:24px;color:{INK};white-space:nowrap",
               e(f"{k + 1}  {nm}  {pr}")))
o.append(p(f"position:absolute;left:{sx + 28}px;top:{sy + 124 + 4 * 62}px;font-family:{MONO};font-size:24px;color:{SUB}", "]"))
o.append(p(f"position:absolute;left:{sx + 28}px;top:{sy + 124 + 5 * 62 + 10}px;width:{sw_ - 56}px;font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all", "요청을 받은 함수가 이 리스트를 고쳐요"))
REQS = [("post", "POST /products", "201", 1), ("put", "PUT /products/2", "200", 2), ("del", "DELETE /products/4", "204", 3)]
for k, (key, lab, code_, od) in enumerate(REQS):
    yy = 330 + k * 160
    o.append(arrow(ax + aw + 14, yy, sx - 14, yy, REQ, od, 5, 18, wipe=True))
    if key == "post":
        o.append(svgpath("big-post", f"M{ax + aw + 60},{yy} L{sx - 104},{yy}"))
        o.append(dot(sx - 104, yy, "지우개", REQ, PATH(od, "big-post", 1200), 20))
    o.append(label((ax + aw + sx) / 2, yy - 40, lab, REQ, od, 26))
    o.append(arrow(sx - 14, yy + 56, ax + aw + 14, yy + 56, RESP, od, 4, 16, dash=True))
    o.append(label((ax + aw + sx) / 2, yy + 56, code_, RESP, od, 24))
o.append(caption(860, "오늘은 오른쪽 서버의 API 세 개를 만들고, 관리 화면 대신 curl로 요청을 보내요", 4, SUB, 28))
W("big", o, "관리자가 코드를 열지 않고 상품을 바꾸려면 관리 화면이 있어야 해요. 화면에서 버튼을 누르면 서버로 요청이 가요. 지우개를 등록할 때는 POST /products, 볼펜의 품절을 해제할 때는 PUT /products/2, 가위를 삭제할 때는 DELETE /products/4를 보내요. 서버는 요청을 받아 products 리스트를 고치고 201, 200, 204로 응답해요. 이번에는 서버 쪽을 만들고, 관리 화면은 그림으로만 보여 줘요. 요청은 2강처럼 curl로 보내요. 브라우저 화면에서 요청을 보내는 방법은 9강에서 React와 Next.js를 연결하며 다루고, 관리자만 상품을 바꾸게 하는 로그인은 13강에서 추가해요.")

# CRUD = methods = SQL
o = [sec("crud")] + head(P1, "CRUD와 HTTP 메서드, SQL의 관계")
cols = [("CRUD", 230), ("작업", 200), ("HTTP 메서드", 250), ("SQL", 230), ("상품 API의 주소", 470), ("성공 응답", 348)]
CR = [("C · Create", "등록", "POST", "INSERT", "/products", "201 Created"),
      ("R · Read", "조회", "GET", "SELECT", "/products  /products/{product_id}", "200 OK"),
      ("U · Update", "수정", "PUT", "UPDATE", "/products/{product_id}", "200 OK"),
      ("D · Delete", "삭제", "DELETE", "DELETE", "/products/{product_id}", "204 No Content")]
colors = {}
for r in range(4):
    colors[(r, 0)] = INK
    colors[(r, 2)] = REQ
    colors[(r, 5)] = RESP
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in CR], 28, 100, attrs=STAGGER(1, 110), colors=colors, mono_cols=(2, 3, 4, 5), dimrows=(1,)))
o.append(p(f"position:absolute;left:96px;top:700px;font-size:24px;color:{GRAY}", "회색 줄은 3강과 4강에서 만든 조회 API예요", fade(2)))
o.append(card_note(96, 752, 1728, 120,
                   p(f"font-size:28px;font-weight:900;color:{RC};white-space:nowrap", "2강의 REST")
                   + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SRV};white-space:nowrap", "/products")
                   + p(f"font-size:26px;color:{SUB};white-space:nowrap", "상품 전체(복수 명사)")
                   + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SRV};white-space:nowrap", "/products/{product_id}")
                   + p(f"font-size:26px;color:{SUB};white-space:nowrap", "상품 하나")
                   + p(f"font-size:26px;font-weight:700;color:{REQ};white-space:nowrap", "작업은 메서드로 구분"), attrs=rise(3)))
o.append(caption(900, "주소 두 개는 그대로 쓰고 메서드 세 개를 추가해요", 4))
W("crud", o, "데이터를 다루는 네 가지 작업은 HTTP 메서드, SQL 문과 하나씩 대응돼요. 2강에서 본 표를 상품에 맞춰 다시 적었어요. 등록은 POST와 SQL의 INSERT이고, 성공하면 201을 보내요. 조회는 GET과 SELECT예요. 3강과 4강에서 이미 만들어서 회색으로 표시했어요. 수정은 PUT과 UPDATE이고, 삭제는 HTTP 메서드와 SQL 모두 DELETE예요. 주소는 2강의 REST 규칙에 따라 상품 전체를 가리키는 /products와 상품 하나를 가리키는 /products/{product_id}만 써요. /addProduct나 /deleteProduct처럼 작업을 적은 주소는 만들지 않아요.")

# =====================================================================================================================
# Part 2: POST /products
# =====================================================================================================================
P2 = "2. POST로 상품 등록하기"

o = [sec("models")] + head(P2, "요청을 받는 ProductIn에는 id가 없어요")
s1, l1 = block("end", "class ProductIn(BaseModel):")
s2, l2 = block("end", "class Product(BaseModel):")
o.append(p(f"position:absolute;left:96px;top:204px;font-size:30px;font-weight:900;color:{MIN}", "ProductIn · 요청 본문"))
o.append(p(f"position:absolute;left:1004px;top:204px;font-size:30px;font-weight:900;color:{MOUT}", "Product · 응답 본문", fade(3)))
e1 = Ed(96, 262, 820, l1, fname="main.py", fs=40, start=s1, lang="PY", folder="shop-api", lh=1.75)
e2 = Ed(1004, 262, 820, l2, fname="main.py", fs=40, start=s2, lang="PY", folder="shop-api", lh=1.75, attrs=fade(3))
o.append(e1.html())
o.append(e2.html())
o.append(outline(None, 92, 258, 828, e1.h + 8, MIN, 4, 18))
o.append(outline(3, 1000, 258, 828, e2.h + 8, MOUT, 4, 18))
i_p, i_s = e1.find("price"), e1.find("soldOut")
o.append(e1.under(1, i_p, "Field(gt=0)", lt(MIN)))
o.append(e1.under(2, i_s, "= False", lt(MIN)))
yb = max(e1.top + e1.h, e2.top + e2.h) + 40
o.append(tag(96, yb + 20, "gt=0: 0보다 커야 해요 (greater than)", MIN, 1, 30, lead=False))
o.append(tag(96, yb + 78, "= False: 보내지 않으면 판매 중으로 등록돼요", MIN, 2, 30, lead=False))
o.append(e2.tint(4, e2.find("id: int"), 1, MID, 0.35))
o.append(tag(1004, yb + 20, "id: int · 서버에서 정한 상품 번호", MID, 4, 30, lead=False))
room("models", yb + 100)
o.append(why("보내는 쪽에서 번호를 정하면 두 사람이 같은 번호를 쓸 수 있어서 서버에서 정해요.", 5))
W("models", o, "상품을 등록하려면 어떤 값을 받을지부터 정해야 해요. 5강에서 주문을 OrderIn으로 받고 6강에서 Order로 응답한 것처럼, 상품도 모델을 두 개로 나눠요. ProductIn은 요청 본문의 모양이에요. 이름과 가격, 품절 여부를 받고 id는 받지 않아요. price에 붙인 Field(gt=0)는 0보다 큰 값만 받는 조건이에요. 5강에서 쓴 ge는 이상, gt는 초과를 뜻해요. soldOut은 기본값이 False라서 보내지 않으면 판매 중인 상품으로 등록돼요. 오른쪽 Product는 6강에서 만든 응답 모델이고 id가 들어 있어요. 보내는 쪽에서 번호를 정하면 두 사람이 같은 번호를 보낼 수 있어서, 번호는 서버에서 정해요. 오른쪽을 보여 주기 전에, 요청에 id까지 넣게 하면 어떤 문제가 생길지 먼저 물어보세요.")

# POST route
o = [sec("post_code")] + head(P2, "POST /products: 번호를 붙여 리스트에 추가하기")
ed = PyEd(96, 210, 1100, "stage_post", '@app.post("/products"', fs=42, lh=1.8)
o.append(ed.html())
TG = [(0, 1, "등록은 POST, 성공하면 201 (6강)", REQ), (1, 1, "ProductIn으로 받고 Product로 응답", MIN),
      (2, 1, "모델을 딕셔너리로 변환", BODY), (3, 1, "번호는 5강의 주문처럼 개수 + 1", MID), (4, 2, "리스트에 추가하고 반환", SRV)]
for k, (i, n, t, c) in enumerate(TG):
    o.append(ed.lsp(k + 1, i, n))
    o.append(tag(1236, ed.cy(i) + (n - 1) * ed.fs * ed.lh / 2, e(t), c, k + 1, 29, attrs=DIM("pc")))
o.append(lspot_off(6))
o.append(caption(ed.top + ed.h + 50, "len(products) + 1에서 생기는 문제는 4파트에서 고쳐요", 6, SUB, 28))
room("post_code", ed.top + ed.h + 100)
W("post_code", o, "@app.post에 status_code=201을 적어서 등록에 성공하면 201을 보내요. 6강에서 주문 POST를 고친 것과 같은 방법이에요. 매개변수 body의 타입은 ProductIn, 반환 타입은 Product예요. body는 Pydantic 모델이라서 body.model_dump()를 호출해 딕셔너리로 변환해요. 변환하기 전과 후의 모양은 9쪽에서 출력해 봐요. 번호는 5강의 주문 번호처럼 len(products) + 1로 붙여요. 지금 상품이 네 개니까 5번이 돼요. 마지막으로 리스트에 추가하고 반환해요. 번호를 이렇게 붙이면 상품을 삭제한 뒤에 같은 번호가 또 나와서 4파트에서 고쳐요. 슬라이드의 코드는 고치기 전 단계예요.")

# POST run
o = [sec("post_run")] + head(P2, "지우개를 등록하면 201과 5번 상품이 와요")
t1 = cterm(96, 196, 1728, "post", 0, 26)
o.append(t1.html())
o.append(t1.under(1, 0, "-X POST", REQ))
o.append(t1.under(1, 0, "-d '{\"name\": \"지우개\", \"price\": 5200}'", BODY))
o.append(t1.box(2, 1, "201 Created", RESP))
ib = len(t1.lines) - 1
o.append(t1.mark(3, ib, '"id":5', MID, 0, 0.5))
o.append(tag(t1.end(ib) + 30, t1.y(ib), "id는 서버에서 붙였어요", lt(MID), 3, 26))
o.append(t1.mark(3, ib, '"soldOut":false', MIN, 0, 0.4))
t2 = cterm(96, t1.bottom + 24, 1728, "post", 1, 24, attrs=fade(4))
o.append(t2.html())
o.append(t2.mark(4, t2.find("지우개"), t2.lines[t2.find("지우개")][1].rstrip("]"), GR, 0, 0.3))
room("post_run", t2.bottom, 1040)
W("post_run", o, "curl로 지우개를 등록해요. 2강에서 연습 서버에 주문을 보낼 때처럼 -X POST와 Content-Type 헤더, -d 본문을 적어요. 본문에는 이름과 가격만 넣었어요. 응답은 201 Created이고 본문에 id 5가 있어요. 보내지 않은 soldOut에는 ProductIn의 기본값인 False가 들어갔어요. 이어서 GET /products를 보내면 목록 맨 끝에 지우개가 있어요. 2강의 연습 서버는 201에 Location 헤더도 붙였지만 우리 서버는 붙이지 않아요. 새 상품을 조회하려면 본문의 id를 보고 /products/5로 요청하면 돼요.")

# peek with print
o = [sec("peek")] + head(P2, "model_dump() 전과 후를 print로 출력하기")
ed = PyEd(96, 196, 1100, "peek", '@app.post("/products"', fs=26)
o.append(ed.html())
_, _, slog = R("peek", 0)
pr = [l for l in slog if l.startswith(("body:", "dict:", "id 붙인"))]
ts = sterm(96, ed.top + ed.h + 30, 1728, pr, 26, attrs=fade(1))
o.append(ts.html())
for k, (needle, c) in enumerate([("body:", MIN), ("dict:", BODY), ("id 붙인", MID)]):
    ci = ed.find('print("' + needle)
    for x_, y_ in ((ed.end(ci) + 24, ed.cy(ci)), (ts.end(k) + 24, ts.y(k))):   # the same number on the print line and on its output
        o.append(p(f"position:absolute;left:{x_:.0f}px;top:{y_ - 17:.0f}px;width:34px;height:34px;border-radius:50%;background:{lt(c)};text-align:center;font-size:22px;line-height:34px;font-weight:900;color:{INK}", str(k + 1), fade(k + 1)))
o.append(ts.mark(1, 0, pr[0][6:], MIN, 0, 0.35))
o.append(ts.mark(2, 1, pr[1][6:], BODY, 0, 0.35))
o.append(ts.box(3, 2, "'id': 5", MID))
cmd, out, _ = R("peek", 0)
body = out.split("\n")[-1]
o.append(p(f"position:absolute;left:96px;top:{ts.bottom + 24:.0f}px;font-size:28px;font-weight:700;color:{INK};white-space:nowrap", "응답 본문에서는 id가 맨 앞이에요", fade(4)))
o.append(p(f"position:absolute;left:600px;top:{ts.bottom + 22:.0f}px;font-family:{MONO};font-size:26px;font-weight:700;color:{MOUT};white-space:nowrap", e(body), fade(4)))
room("peek", ts.bottom + 70)
o.append(why("products의 상품이 모두 딕셔너리라서 새 상품도 딕셔너리로 바꿔 추가해요.", 5))
W("peek", o, "경로 함수에 print를 세 줄 넣고 지우개를 다시 보냈어요. print의 출력은 서버 터미널에 나와요. 1번 body는 Pydantic 모델이라서 name='지우개'처럼 필드 이름과 값이 등호로 이어져요. 2번은 model_dump()로 변환한 딕셔너리이고, products 리스트에 있는 다른 상품과 모양이 같아요. 3번에서 id를 넣으면 딕셔너리 맨 뒤에 추가돼요. 그런데 응답 본문에서는 id가 맨 앞에 있어요. FastAPI가 반환값을 Product에 적은 필드 순서인 id, name, price, soldOut으로 정리해서 보내기 때문이에요. 확인이 끝나면 print 세 줄은 지워요.")

# no model_dump: 500
o = [sec("nodump")] + head(P2, "model_dump()를 빠뜨리면 500이 나요")
s0, ls = block("nodump", "def create_product", n=3)
ed = Ed(96, 196, 1728, ls, fname="main.py", fs=28, start=s0, lang="PY", folder="shop-api")
o.append(ed.html())
o.append(ed.tint(None, 1, 1, RED, 0.3))
o.append(tag(ed.end(1) + 30, ed.cy(1), "model_dump()를 빠뜨렸어요", lt(RED), None, 26))
tc = cterm(96, ed.top + ed.h + 24, 1728, "nodump", 0, 24, keep=headless, tid="nd_term")
o.append(tc.html())
o.append(tc.box(1, 1, "500 Internal Server Error", RED))
o.append(shake(1, "nd_term"))
_, _, slog = R("nodump", 0)
k_ = next(k for k, l in enumerate(slog) if l.strip().startswith('File "/Users/haneul/shop-api/main.py"'))
tail = ["(위쪽 Traceback 생략)"] + slog[k_:]
ts = sterm(96, tc.bottom + 24, 1728, tail, 22, attrs=fade(2))
o.append(ts.html())
o.append(ts.box(3, len(tail) - 1, "TypeError: 'ProductIn' object does not support item assignment", RED))
room("nodump", ts.bottom)
o.append(why("Pydantic 모델에는 [\"id\"]로 값을 넣을 수 없어서 딕셔너리로 먼저 바꿔요.", 4))
W("nodump", o, "new = body.model_dump() 대신 new = body로 적으면 다음 줄의 new[\"id\"]에 값을 넣다가 실행이 멈춰요. 요청을 보낸 쪽은 500 Internal Server Error를 받아요. 2강에서 본 것처럼 5로 시작하는 상태 코드는 서버 쪽 오류예요. 원인은 서버 터미널에 나온 긴 Traceback의 맨 아래에서 찾아요. main.py의 71번째 줄에서 TypeError: 'ProductIn' object does not support item assignment가 났어요. ProductIn 모델에는 대괄호로 값을 넣을 수 없다는 뜻이에요. 파이썬 프로그래밍 4강에서 배운 딕셔너리에는 대괄호로 새 키를 넣을 수 있으니, 딕셔너리로 변환한 다음에 id를 넣어요. Traceback에서 FastAPI 안쪽 줄은 생략했어요." + CUTN)

# client-sent id is dropped
o = [sec("extra_id")] + head(P2, "요청에 id를 넣어도 ProductIn에 없는 필드는 버려져요")
tc = cterm(96, 240, 1728, "peek", 1, 28)
tc.stretch(tc.h + 50)
o.append(tc.html())
o.append(tc.box(1, 0, '"id": 99', RED))
o.append(label(tc.xs(0, tc.lines[0][1][:tc.lines[0][1].index('"id": 99')]) + tw('"id": 99', tc.fs) / 2, tc.top - 26, "요청에 넣은 번호", RED, 1, 26, mono=False))
_, _, slog = R("peek", 1)
pr = [l for l in slog if l.startswith(("body:", "dict:"))] + [l for l in slog if "▕" in l]
ts = sterm(96, tc.bottom + 30, 1728, pr, 32, attrs=fade(2))
ts.stretch(ts.h + 50)
o.append(ts.html())
o.append(ts.mark(2, 0, pr[0][6:], MIN, 0, 0.35))
o.append(tag(ts.end(0) + 30, ts.y(0), "id는 빠졌어요", lt(MIN), 2, 26))
o.append(tc.box(3, 1, '"id":6', MID))
o.append(tag(tc.end(1) + 30, tc.y(1), "서버에서 정한 6번", lt(MID), 3, 26))
o.append(caption(ts.bottom + 40, "본문에 어떤 번호를 넣어도 서버에서 정한 번호로 등록돼요", 4))
room("extra_id", ts.bottom + 90)
W("extra_id", o, "앞 장의 서버에 마스킹테이프를 등록하면서 본문에 id 99를 함께 넣었어요. 오류 없이 등록되고 번호는 6이에요. 서버 터미널에 출력된 body에도 id가 없어요. Pydantic은 ProductIn에 적은 필드만 읽고 나머지는 알리지 않고 버려요. 그래서 요청에 어떤 번호를 넣더라도 상품 번호는 서버에서 정한 값이 돼요. 서버 코드에는 앞 장에서 넣은 print가 그대로 있어요.")

# =====================================================================================================================
# Part 3: PUT
# =====================================================================================================================
P3 = "3. PUT으로 상품 수정하기"

o = [sec("put_code")] + head(P3, "PUT은 상품 정보를 보낸 값으로 모두 덮어써요")
ed = PyEd(96, 200, 1190, "stage_put", '@app.put("/products/{product_id}")', fs=24, lh=2.5)
o.append(ed.html())
i_f, i_u = ed.find("find_product"), ed.find("product.update")
o.append(ed.lsp(1, i_f, 3))
o.append(tag(96, ed.top + ed.h + 36, "상품을 찾고 없으면 404를 보내는 코드는 6강의 read_product와 같아요", RED, 1, 26, lead=False))
o.append(ed.lsp(2, i_u))
o.append(ed.under(2, i_u, "product.update(body.model_dump())", lt(SRV)))
o.append(lspot_off(5))
# the dict before and after
DX, DW = 1324, 500


def dict_box(y, title, rows, color, attrs="", ids=None):
    ids = ids or {}
    h = 60 + len(rows) * 54 + 16
    s = (f'<div{attrs} style="position:absolute;left:{DX}px;top:{y}px;width:{DW}px;height:{h}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {color}">'
         + p(f"position:absolute;left:22px;top:12px;font-size:22px;font-weight:700;color:{color};white-space:nowrap", e(title)))
    for k, (kk, vv) in enumerate(rows):
        vid = f' id="{ids[kk]}"' if kk in ids else ""
        s += (p(f"position:absolute;left:22px;top:{60 + k * 54}px;font-family:{MONO};font-size:28px;color:{SUB};white-space:nowrap", e(f'"{kk}":'))
              + p(f"position:absolute;left:214px;top:{60 + k * 54}px;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(vv), vid + (' data-start="True"' if kk in ids else "")))
    return s + '</div>', h


bx, bh = dict_box(200, "product (products의 2번 상품)", [("id", "2"), ("name", "\"볼펜\""), ("price", "5000"), ("soldOut", "False")], SRV, ids={"soldOut": "upd_v"})
o.append(bx)
nx, nh = dict_box(200 + bh + 70, "body.model_dump()", [("name", "\"볼펜\""), ("price", "5000"), ("soldOut", "False")], MIN, fade(3))
o.append(nx)
o.append(arrow(DX + DW / 2, 200 + bh + 64, DX + DW / 2, 200 + bh + 8, MIN, 3, 5, 16))
o.append(p(f"position:absolute;left:{DX + DW / 2 + 20}px;top:{200 + bh + 18}px;font-family:{MONO};font-size:22px;font-weight:700;color:{MIN};white-space:nowrap", "update", fade(3)))
o.append(text(4, "upd_v", "False"))
o.append(tag(DX, 200 + bh + 70 + nh + 40, "같은 키는 새 값으로, id는 그대로예요", SRV, 4, 26, lead=False))
room("put_code", 200 + bh + 70 + nh + 70)
o.append(why("update를 쓰면 필드마다 값을 따로 넣지 않고 한 번에 덮어써요.", 5))
W("put_code", o, "주소의 product_id로 상품을 찾고, 없으면 404를 보내는 세 줄은 6강의 read_product와 같아요. 상품이 있으면 product.update(body.model_dump())로 값을 덮어써요. update는 괄호에 넣은 딕셔너리의 키와 값을 모두 넣는 딕셔너리 메서드예요. 키가 이미 있으면 새 값으로 바꿔요. 오른쪽 그림에서 2번 상품의 soldOut이 True에서 False로 바뀌고, body에 없는 id는 그대로 남아요. find_product가 반환한 product는 products 리스트에 들어 있는 바로 그 딕셔너리예요. 그래서 product만 고쳐도 상품 목록이 바뀌어요. 파이썬 프로그래밍 9강에서 함수에 넘긴 딕셔너리를 고쳤을 때 원본이 바뀐 것과 같은 이유예요.")

# PUT run
o = [sec("put_run")] + head(P3, "볼펜의 품절만 해제할 때도 세 필드를 모두 보내요")
t1 = cterm(96, 196, 1728, "put", 0, 28)
o.append(t1.html())
o.append(t1.mark(None, 1, '"soldOut":true', RED, 0, 0.35))
t2 = cterm(96, t1.bottom + 24, 1728, "put", 1, 26, keep=headless, attrs=fade(1))
o.append(t2.html())
o.append(t2.under(1, 0, "-X PUT", REQ))
o.append(t2.under(2, 0, "-d '{\"name\": \"볼펜\", \"price\": 5000, \"soldOut\": false}'", BODY))
o.append(t2.box(3, 1, "200 OK", RESP))
t3 = cterm(96, t2.bottom + 24, 1728, "put", 2, 28, attrs=fade(4))
o.append(t3.html())
o.append(t3.mark(4, 1, '"soldOut":false', GR, 0, 0.45))
o.append(tag(t3.end(1) + 30, t3.y(1), "품절이 해제됐어요", lt(GR), 4, 26))
room("put_run", t3.bottom)
o.append(caption(t3.bottom + 20, "바꾸지 않을 이름과 가격도 지금 값 그대로 보내요", 5, SUB, 28))
W("put_run", o, "수정하기 전에 2번 볼펜을 조회하면 soldOut이 true예요. PUT은 2강에서 배운 대로 정보를 통째로 바꾸는 메서드예요. 그래서 soldOut만 바꾸더라도 이름과 가격까지 ProductIn의 세 필드를 모두 보내요. 응답은 200 OK이고 본문에 바뀐 상품이 들어 있어요. 다시 조회하면 soldOut이 false로 나와요." + CUTN)

# PUT missing fields
o = [sec("put_missing")] + head(P3, "이름과 가격이 빠진 PUT에는 422가 와요")
tc = cterm(96, 196, 1728, "put", 3, 24)
o.append(tc.html())
o.append(tc.under(1, 0, "-d '{\"soldOut\": false}'", BODY))
o.append(tc.box(2, 1, "422 Unprocessable Content", RED))
ib = tc.find('"missing"')
o.append(tc.box(3, ib, '"missing"', RED))
o.append(tc.box(3, ib, '"name"', RED))
o.append(tc.box(3, ib + 1, '"missing"', RED, nth=0))
o.append(tc.box(3, ib + 1, '"price"', RED))
y0 = tc.bottom + 40
cols = [("", 260), ("본문에 넣는 값", 520), ("빠진 필드", 520), ("이번 강의", 428)]
PP = [("PUT", "모든 필드", "기본값이 없으면 422, 있으면 기본값", "만들어요"), ("PATCH", "바꿀 필드만", "지금 값 유지", "만들지 않아요")]
o.append(table(96, y0, 1728, cols, [[e(c) for c in r] for r in PP], 28, 84, attrs=STAGGER(4, 120), colors={(0, 0): REQ, (1, 0): REQ}, mono_cols=(0,)))
room("put_missing", y0 + 60 + 2 * 84)
W("put_missing", o, "soldOut 하나만 보내면 422 Unprocessable Content가 와요. FastAPI가 본문을 ProductIn에 맞춰 검사하다가 막은 거예요. detail에 항목이 두 개 있고, type은 둘 다 missing, loc는 각각 body의 name과 price예요. 꼭 보내야 하는 필드 두 개가 빠졌다는 뜻이에요. soldOut은 기본값이 있어서 빠져도 422가 나지 않고 False가 들어가요. 품절인 볼펜의 가격을 바꾸려고 이름과 가격만 보내면 200을 받지만 품절도 함께 해제돼요. 그래서 PUT에는 세 필드를 모두 보내야 해요. 2강의 연습 서버는 PUT에서 필드가 빠지면 400을 보냈고, FastAPI는 422를 보내요. 일부 필드만 바꾸는 메서드는 PATCH인데 이번 강의에서는 만들지 않아요.")

# PATCH not built
o = [sec("patch_405")] + head(P3, "만들지 않은 PATCH를 보내면 405가 와요")
tc = cterm(96, 196, 1728, "put", 4, 28)
o.append(tc.html())
o.append(tc.under(1, 0, "-X PATCH", REQ))
o.append(tc.box(2, 1, "405 Method Not Allowed", RED))
ia = tc.find("allow:")
o.append(tc.box(3, ia, "allow: GET", HDR))
o.append(tag(tc.end(ia) + 40, tc.y(ia), "이 주소에 가장 먼저 등록한 GET만 나와요", lt(HDR), 3, 26))
_, _, slog = R("put", 4)
ts = sterm(96, tc.bottom + 24, 1728, slog, 26, attrs=fade(4))
o.append(ts.html())
o.append(card_note(96, ts.bottom + 36, 1728, 110,
                   p(f"font-size:28px;color:{INK};word-break:keep-all", f'<span style="font-family:{MONO};font-size:30px;font-weight:700;color:{REQ}">PUT</span>도 이 주소에 있어요. 쓸 수 있는 메서드는 5파트의 /docs에서 확인하세요'), attrs=rise(5)))
room("patch_405", ts.bottom + 146)
W("patch_405", o, "이 주소에는 PATCH를 처리할 함수가 없어서 405 Method Not Allowed가 와요. allow 헤더는 이 주소에서 쓸 수 있는 메서드를 알려 주는데, PUT도 만들었지만 GET만 나왔어요. FastAPI에서는 메서드마다 경로를 따로 등록하고, 주소가 가장 먼저 맞은 GET 경로에서 405 응답을 만들기 때문이에요. allow 헤더만 보고 이 주소에 GET만 있다고 판단하면 안 되고, 5파트에서 볼 /docs를 확인해야 해요. PATCH를 만들지 않았으니 필드 하나만 바꿀 때도 PUT으로 세 필드를 보내요.")

# =====================================================================================================================
# Part 4: DELETE and the product number
# =====================================================================================================================
P4 = "4. DELETE로 상품 삭제하기"

o = [sec("delete_code")] + head(P4, "DELETE는 상품을 삭제하고 본문 없이 204를 보내요")
ed = PyEd(96, 210, 1728, "lenid", '@app.delete("/products/{product_id}"', fs=34, lh=2.3)
o.append(ed.html())
TG = [(0, "status_code=204", "성공했고 본문은 없어요 (2강)", RESP, 1),
      (1, "def delete_product(product_id: int):", "본문이 없으니 반환 타입도 적지 않아요", MOUT, 2),
      (5, "products.remove(product)", "찾은 상품을 리스트에서 삭제", SRV, 3)]
for i, needle, t, c, od in TG:
    o.append(ed.under(od, i, needle, lt(c)))
    o.append(tag(ed.end(i) + 40, ed.cy(i), e(t), lt(c), od, 28))
o.append(tag(96, ed.top + ed.h + 40, "return이 없는 함수는 None을 반환하고, FastAPI는 본문 없이 204를 보내요", SUB, 4, 26, lead=False))
room("delete_code", ed.top + ed.h + 80)
o.append(why("삭제한 뒤에는 보낼 상품이 없어서 본문이 없는 204로 응답해요.", 5))
W("delete_code", o, "@app.delete에 status_code=204를 적어요. 2강에서 본 204 No Content는 요청에 성공했고 응답 본문은 없다는 뜻이에요. 본문이 없으니 반환 타입 -> Product도 적지 않아요. 상품을 찾고 없으면 404를 보내는 세 줄은 PUT과 같아요. 상품이 있으면 파이썬 프로그래밍 2강에서 배운 remove로 리스트에서 삭제해요. 함수에 return이 없어서 None을 반환하고, FastAPI는 본문 없이 204를 보내요. 여기에 반환 타입을 적었을 때 나는 오류는 6파트에서 확인해요.")

# DELETE run
o = [sec("delete_run")] + head(P4, "처음 삭제하면 204, 한 번 더 삭제하면 404")
t1 = cterm(96, 196, 840, "delete", 0, 24)
o.append(t1.html())
o.append(t1.box(1, 1, "204 No Content", RESP))
o.append(note(96, t1.bottom + 12, 840, "헤더 아래에 본문이 없고 content-length 헤더도 없어요", RESP, 24, fade(1)))
t2 = cterm(984, 196, 840, "delete", 1, 24, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(2, 1, "404 Not Found", RED))
o.append(t2.mark(2, len(t2.lines) - 1, t2.lines[-1][1], RED, 0, 0.25))
t3 = cterm(96, max(t1.bottom, t2.bottom) + 80, 1728, "delete", 2, 26, attrs=fade(3))
o.append(t3.html())
o.append(tag(t3.end(len(t3.lines) - 1) + 30, t3.y(len(t3.lines) - 1), "가위를 뺀 세 개가 남았어요", lt(SRV), 3, 26))
room("delete_run", t3.bottom, 1040)
W("delete_run", o, "4번 가위를 삭제해요. curl -i로 응답을 보면 204 No Content이고 헤더 아래에 본문이 없어요. 본문이 없으니 길이를 알리는 content-length 헤더도 없어요. content-type 헤더는 본문이 없어도 붙어 있어요. 같은 요청을 한 번 더 보내면 4번이 이미 없어서 404와 '4번 상품은 없어요'가 와요. 2강에서 DELETE를 두 번 보냈을 때와 같은 결과예요. 목록을 조회하면 상품 세 개가 남아 있어요.")

# number clash with len(products) + 1
o = [sec("dup")] + head(P4, "len(products) + 1은 삭제한 뒤에 같은 번호를 또 만들어요")
STEPS = [("처음", [1, 2, 3, 4], None, "상품 4개"),
         ("POST 지우개", [1, 2, 3, 4, 5], 5, "4 + 1 = 5번"),
         ("DELETE /products/4", [1, 2, 3, 5], None, "다시 4개"),
         ("POST 마스킹테이프", [1, 2, 3, 5, 5], 5, "4 + 1 = 또 5번")]
for k, (lab, ids, new, cnt) in enumerate(STEPS):
    yy = 210 + k * 146
    at = rise(k + 1) + DIM("dup") if k else ""
    chips = "".join(p(f"width:64px;height:64px;border-radius:12px;box-sizing:border-box;border:3px solid {RED if (k == 3 and i_ == 5) else (MID if i_ == new and k == 1 else LINE)};background:#FFFFFF;text-align:center;line-height:58px;font-family:{MONO};font-size:30px;font-weight:700;color:{RED if (k == 3 and i_ == 5) else INK}", str(i_)) for i_ in ids)
    o.append(f'<div{at} style="position:absolute;left:96px;top:{yy}px;width:860px;height:96px;display:flex;flex-direction:row;align-items:center;gap:14px">'
             + p(f"width:250px;flex:none;font-family:{MONO};font-size:24px;font-weight:700;color:{REQ if k else SUB};white-space:nowrap", e(lab))
             + chips + p(f"margin-left:16px;font-size:24px;font-weight:700;color:{RED if k == 3 else SUB};white-space:nowrap", e(cnt)) + '</div>')
tc = cterm(1000, 196, 824, "dup", 3, 22, attrs=fade(5))
tc.stretch(tc.h * 1.22)
o.append(tc.html())
for k, (_, t) in enumerate(tc.lines):
    if '"id":5' in t:
        o.append(tc.box(5, k, '"id":5', RED))
t2 = cterm(1000, tc.bottom + 24, 824, "dup", 4, 22, attrs=fade(5))
t2.stretch(210 + 3 * 146 + 96 - t2.top)
o.append(t2.html())
o.append(t2.mark(5, 1, '"지우개"', RED, 0, 0.3))
yb = max(t2.bottom, 210 + 3 * 146 + 96)
o.append(caption(yb + 30, "5번을 조회하면 지우개만 나와서 마스킹테이프는 번호로 조회할 수 없어요", 5))
room("dup", yb + 120)
W("dup", o, "결과를 보여 주기 전에 마스킹테이프가 몇 번을 받을지 먼저 물어보세요. 처음에는 상품이 네 개예요. 지우개를 등록하면 4에 1을 더해 5번이 돼요. 4번 가위를 삭제하면 상품이 다시 네 개가 되고, 이어서 등록한 마스킹테이프도 4에 1을 더한 5번을 받아요. 오른쪽은 같은 순서로 요청을 보낸 결과예요. 목록에 5번 상품이 두 개 있어요. /products/5를 조회하면 find_product가 앞에서부터 찾다가 먼저 나온 지우개를 반환해요. 마스킹테이프는 번호로 조회하거나 수정할 수 없고, 5번을 삭제하면 지우개가 삭제돼요. 5강의 주문 번호도 같은 방법으로 붙이지만, 주문은 삭제하는 API가 없어서 번호가 겹치지 않아요.")

# next_product_id
o = [sec("next_id")] + head(P4, "가장 큰 번호에 1을 더해서 새 번호 만들기")
ed = PyEd(96, 196, 960, "end", "def next_product_id() -> int:", fs=36)
o.append(ed.html())
# a trace of the loop for products [1, 2, 3, 5]
o.append(p(f"position:absolute;left:1120px;top:200px;font-size:26px;font-weight:700;color:{SUB}", "products의 id가 1, 2, 3, 5일 때"))
TR = [("1", "1"), ("2", "2"), ("3", "3"), ("5", "5")]
o.append(p(f"position:absolute;left:1120px;top:254px;width:240px;font-family:{MONO};font-size:24px;font-weight:700;color:{SUB}", 'p["id"]'))
o.append(p(f"position:absolute;left:1400px;top:254px;width:240px;font-family:{MONO};font-size:24px;font-weight:700;color:{MID}", "biggest"))
i_for, i_if = ed.find("for p in products"), ed.find("if p[")
for k, (a, b) in enumerate(TR):
    yy = 304 + k * 72
    o.append(run(k + 1, ed.left + 8, ed.ly(i_for), ed.w - 16, ed.fs * ed.lh * 3))
    o.append(p(f"position:absolute;left:1120px;top:{yy}px;font-family:{MONO};font-size:30px;color:{INK}", a, fade(k + 1)))
    o.append(p(f"position:absolute;left:1400px;top:{yy}px;font-family:{MONO};font-size:30px;font-weight:700;color:{MID}", b, fade(k + 1)))
o.append(run_off(5))
i_r = ed.find("return biggest")
o.append(ed.under(5, i_r, "biggest + 1", lt(MID)))
o.append(p(f"position:absolute;left:1120px;top:{304 + 4 * 72 + 8}px;font-family:{MONO};font-size:32px;font-weight:700;color:{MID};white-space:nowrap", "return 5 + 1 → 6", fade(5)))
s0, ls = block("end", "    new[\"id\"] = next_product_id()", n=1)
cmd, out, _ = R("dup", 7)
tc = Term(96, max(ed.top + ed.h + 80, 670), 1728, [("cmd", cmd), ("out", out)], 24, "요청을 보내는 터미널 (코드를 고친 뒤 같은 순서로)", fade(5))
tc = Term(96, tc.top, 1728, tc.lines, fit(tc.lines, 1728, 24), tc.title, fade(5)).stretch(170)
o.append(tc.html())
o.append(tc.box(5, 1, '"id":6', MID))
o.append(note(96, ed.top + ed.h + 16, 960, 'create_product에서는 new["id"] = next_product_id()로 고쳐요', SUB, 24, fade(5)))
room("next_id", tc.bottom)
o.append(why("가장 큰 번호에 1을 더하면 지금 있는 상품의 번호와 겹치지 않아요.", 6))
W("next_id", o, "이번에는 지금 있는 번호 가운데 가장 큰 값에 1을 더해서 새 번호를 정해요. next_product_id는 biggest를 0으로 두고 products를 하나씩 확인하면서 더 큰 id가 나올 때마다 biggest를 바꿔요. 파이썬 프로그래밍 7강에서 반복문으로 최댓값을 구한 방법이에요. id가 1, 2, 3, 5라면 biggest는 5가 되고 함수는 6을 반환해요. create_product의 len(products) + 1을 next_product_id()로 고치고 앞 장과 같은 순서로 요청을 보내면 마스킹테이프가 6번을 받아요. 삭제한 번호를 따로 저장하지는 않아서, 번호가 가장 큰 상품을 삭제하고 새로 등록하면 그 번호가 다시 나와요. 상품이 하나도 없으면 반복문이 실행되지 않고 1을 반환해요. max()를 쓰면 더 짧지만 빈 리스트에서 오류가 나서 반복문으로 적었어요. 여기까지 고치면 이번 강의의 완성 코드예요.")
