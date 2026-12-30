# Slides of deck 135, cover to part 4. Run through gen.py, which defines the helpers.

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 7강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">상품 CRUD와<br>REST</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">상품을 더하고, 바꾸고, 내리는<br>주소를 서버에 만들어요</p>']
COVR = [("C", "POST", "/products"), ("R", "GET", "/products/{product_id}"), ("U", "PUT", "/products/{product_id}"), ("D", "DELETE", "/products/{product_id}")]
for k, (ltr, m, path) in enumerate(COVR):
    y = 220 + k * 150
    cov.append(p(f"position:absolute;left:1130px;top:{y}px;width:90px;font-family:{MONO};font-size:84px;font-weight:900;line-height:110px;color:#F6F5F1;text-align:center", ltr, fade(2) + DELAY(k * 120)))
    cov.append(p(f"position:absolute;left:1250px;top:{y + 30}px;width:170px;padding:6px 0;border-radius:12px;background:#E79A2C;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", m, fade(2) + DELAY(k * 120 + 60)))
    cov.append(p(f"position:absolute;left:1446px;top:{y + 36}px;font-family:{MONO};font-size:26px;color:#BFC6D4;white-space:nowrap", e(path), fade(2) + DELAY(k * 120 + 60)))
W("cover", cov, "오늘은 상품을 바꾸는 API를 만들어요. 6강까지 우리 서버는 상품을 보여 주기만 했어요. 오늘은 상품을 더하고, 고치고, 내리는 주소를 서버에 붙여요. 데이터로 하는 네 가지 일, Create, Read, Update, Delete의 첫 글자를 따서 CRUD라고 불러요. 2강에서 배운 REST 규칙대로 주소는 /products와 /products/{product_id} 두 개만 쓰고, 할 일은 메서드로 나눠요. 끝에는 서버를 다시 켜면 바꾼 상품이 모두 사라지는 장면을 보고, 8강의 PostgreSQL로 넘어가요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why, the picture, CRUD
# =====================================================================================================================
P1 = "1. 왜 상품 API가 필요한가요"

o = [sec("why")] + head(P1, "상품이 바뀔 때마다 main.py를 열고 고쳐서 저장해요")
WISH = [("지우개를 새로 팔아요", GR), ("볼펜 품절을 풀어요", OR), ("가위는 내려요", RED)]
o.append(p(f"position:absolute;left:96px;top:206px;font-size:26px;font-weight:900;color:{CLI}", "관리자 부탁"))
o.append(f'<div{STAGGER(1, 140)} style="position:absolute;left:270px;top:196px;display:flex;flex-direction:row;gap:20px">'
         + "".join(p(f"padding:8px 22px;border-radius:12px;background:#FFFFFF;border:3px solid {c};font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(t)) for t, c in WISH) + '</div>')
start, ls = block("why_edit", "products = [", n=6)
ed = Ed(96, 280, 1728, ls, fname="main.py", fs=26, start=start, lang="PY", folder="shop-api")
o.append(ed.html())
i_l, i_y = ed.find("볼펜"), ed.find("지우개")
x_, y_, w_, h_ = ed.word(i_l, "False")
o.append(tint(2, x_ - 4, y_ + 3, w_ + 8, h_ - 6, OR, 0.45, dark=True))
o.append(tag(ed.end(i_l) + 30, ed.cy(i_l), "True를 False로", lt(OR), 2, 26))
o.append(ed.tint(2, i_y, 1, GR, 0.25))
o.append(tag(ed.end(i_y) + 30, ed.cy(i_y), "가위 줄을 지우고 지우개 줄로", lt(GR), 2, 26))
sv = saves("why")[0]["server"]
slines = [sv[0], "(줄인 5줄)", sv[-2], sv[-1]]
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
o.append(caption(max(ts.bottom, tc.bottom) + 18, "그런데 관리자는 main.py를 열 수 없어요", 5, CLI, 30))
W("why", o, "지금은 상품 하나를 바꾸려 해도 개발자가 main.py를 열어 고쳐야 해요. 관리자가 지우개를 새로 팔고, 볼펜 품절을 풀고, 가위는 내리고 싶대요. 지금 우리 서버에서 상품을 바꾸는 방법은 하나예요. main.py의 products 리스트를 직접 고치는 거예요. 볼펜 줄의 True를 False로 바꾸고, 가위 줄을 지우고 그 자리에 지우개 줄을 적어서 저장해요. uv run fastapi dev는 파일이 바뀐 걸 알아채고 서버를 다시 켜요. 서버 터미널의 Reloading이 그 표시예요. 다시 curl로 상품을 받아 보면 바뀌어 있어요. 동작은 하지만, 상품이 바뀔 때마다 개발자가 코드를 열어야 해요. 관리자는 코드를 만질 수 없어요. 서버 터미널은 다시 켜는 중간 줄 다섯 개를 줄였어요." + REALN + SPLITN)

# big picture
o = [sec("big")] + head(P1, "관리 화면이 요청을 보내면, 서버가 상품 리스트를 고쳐요")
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
        o.append(p(f"position:absolute;left:{ax + 400}px;top:{yy + 18}px;padding:4px 14px;border-radius:8px;border:2px solid {CLI};font-size:22px;font-weight:700;color:{CLI}", "품절 풀기"))
    if nm == "가위":
        BTN["del"] = (ax + 400, yy + 38)
        o.append(p(f"position:absolute;left:{ax + 400}px;top:{yy + 18}px;padding:4px 14px;border-radius:8px;border:2px solid {CLI};font-size:22px;font-weight:700;color:{CLI}", "내리기"))
yb = ay + 84 + 4 * 92 + 30
o.append(p(f"position:absolute;left:{ax + 24}px;top:{yb}px;width:{aw - 48}px;box-sizing:border-box;padding:12px 0;border-radius:12px;background:{CLI};text-align:center;font-size:26px;font-weight:700;color:#FFFFFF", "+ 상품 더하기 (지우개, 5200원)"))
BTN["post"] = (ax + aw - 24, yb + 28)
sx, sy, sw_, sh_ = 1280, 250, 544, 540
o.append(f'<div style="position:absolute;left:{sx}px;top:{sy}px;width:{sw_}px;height:{sh_}px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {SRV}">'
         + p(f"position:absolute;left:28px;top:20px;font-family:{MONO};font-size:30px;font-weight:700;color:{SRV}", "서버 · main.py")
         + p(f"position:absolute;left:28px;top:76px;font-family:{MONO};font-size:24px;color:{SUB}", "products = [") + '</div>')
for k, (nm, pr, so) in enumerate(ADM):
    o.append(p(f"position:absolute;left:{sx + 60}px;top:{sy + 124 + k * 62}px;font-family:{MONO};font-size:24px;color:{INK};white-space:nowrap",
               e(f"{k + 1}  {nm}  {pr}")))
o.append(p(f"position:absolute;left:{sx + 28}px;top:{sy + 124 + 4 * 62}px;font-family:{MONO};font-size:24px;color:{SUB}", "]"))
o.append(p(f"position:absolute;left:{sx + 28}px;top:{sy + 124 + 5 * 62 + 10}px;width:{sw_ - 56}px;font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all", "주소 세 개가 리스트를 고쳐요"))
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
o.append(caption(860, "오늘은 오른쪽 서버에 이 세 주소를 만들어요. 왼쪽 화면은 앞으로 붙일 고객이에요", 4, SUB, 28))
W("big", o, "관리자가 코드를 열지 않고 상품을 바꾸려면 화면이 있어야 해요. 왼쪽처럼 상품 관리 화면에서 버튼을 누르면, 화면이 서버에 요청을 보내요. 지우개 더하기는 POST /products, 볼펜 품절 풀기는 PUT /products/2, 가위 내리기는 DELETE /products/4예요. 서버는 요청을 받아 products 리스트를 고치고, 201, 200, 204로 답해요. 오늘 만드는 건 오른쪽 서버의 세 주소예요. 관리 화면은 그림으로만 그렸어요. 화면 쪽은 9강에서 React와 Next.js를 서버에 붙이며 다뤄요. 오늘은 2강처럼 curl이 관리 화면 대신 요청을 보내요. 아무나 상품을 바꾸지 못하게 막는 로그인은 13강에서 붙여요.")

# CRUD = methods = SQL
o = [sec("crud")] + head(P1, "CRUD 네 글자가 메서드, SQL과 하나씩 짝을 지어요")
cols = [("CRUD", 230), ("하는 일", 200), ("HTTP 메서드", 250), ("SQL", 230), ("우리 주소", 470), ("성공하면", 348)]
CR = [("C · Create", "만들기", "POST", "INSERT", "/products", "201 Created"),
      ("R · Read", "보기", "GET", "SELECT", "/products  /products/{product_id}", "200 OK"),
      ("U · Update", "바꾸기", "PUT", "UPDATE", "/products/{product_id}", "200 OK"),
      ("D · Delete", "지우기", "DELETE", "DELETE", "/products/{product_id}", "204 No Content")]
colors = {}
for r in range(4):
    colors[(r, 0)] = INK
    colors[(r, 2)] = REQ
    colors[(r, 5)] = RESP
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in CR], 28, 100, attrs=STAGGER(1, 110), colors=colors, mono_cols=(2, 3, 4, 5), dimrows=(1,)))
o.append(p(f"position:absolute;left:96px;top:700px;font-size:24px;color:{GRAY}", "회색 줄은 3강과 4강에서 이미 만들었어요", fade(2)))
o.append(card_note(96, 752, 1728, 120,
                   p(f"font-size:28px;font-weight:900;color:{RC};white-space:nowrap", "2강의 REST")
                   + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SRV};white-space:nowrap", "/products")
                   + p(f"font-size:26px;color:{SUB};white-space:nowrap", "모음(복수 명사)")
                   + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SRV};white-space:nowrap", "/products/{product_id}")
                   + p(f"font-size:26px;color:{SUB};white-space:nowrap", "그중 하나")
                   + p(f"font-size:26px;font-weight:700;color:{REQ};white-space:nowrap", "할 일은 메서드가 정해요"), attrs=rise(3)))
o.append(caption(900, "주소는 두 개 그대로 두고, 메서드 세 개를 더해요", 4))
W("crud", o, "데이터로 하는 일 네 가지가 HTTP 메서드, SQL과 하나씩 짝을 지어요. 만들기 Create, 보기 Read, 바꾸기 Update, 지우기 Delete. 첫 글자를 모아 CRUD라고 해요. 2강에서 본 짝 맞추기 표를 상품으로 다시 적었어요. 만들기는 POST, SQL 과목의 INSERT이고 성공하면 201이에요. 보기는 GET과 SELECT예요. 이 줄은 3강과 4강에서 이미 만들어서 회색으로 뒀어요. 바꾸기는 PUT과 UPDATE, 지우기는 DELETE와 DELETE예요. 주소는 2강의 REST 규칙대로 두 개만 써요. 모음은 복수 명사 /products, 그중 하나는 /products/{product_id}예요. 할 일은 주소가 아니라 메서드가 말해요. 그래서 /addProduct나 /deleteProduct 같은 주소는 만들지 않아요.")

# =====================================================================================================================
# Part 2: POST /products
# =====================================================================================================================
P2 = "2. POST로 상품 더하기"

o = [sec("models")] + head(P2, "고객이 보내는 ProductIn에는 id 칸이 없어요")
s1, l1 = block("end", "class ProductIn(BaseModel):")
s2, l2 = block("end", "class Product(BaseModel):")
o.append(p(f"position:absolute;left:96px;top:204px;font-size:30px;font-weight:900;color:{MIN}", "ProductIn · 고객이 보내는 본문"))
o.append(p(f"position:absolute;left:1004px;top:204px;font-size:30px;font-weight:900;color:{MOUT}", "Product · 서버가 돌려주는 응답", fade(3)))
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
o.append(tag(96, yb + 78, "= False: 안 보내면 판매 중으로 시작해요", MIN, 2, 30, lead=False))
o.append(e2.tint(4, e2.find("id: int"), 1, MID, 0.35))
o.append(tag(1004, yb + 20, "id: int · 번호는 서버가 붙여요", MID, 4, 30, lead=False))
room("models", yb + 100)
o.append(why("id까지 고객이 보내게 하면 두 고객이 같은 번호를 보낼 수 있어요. 번호는 서버가 정해요.", 5))
W("models", o, "상품을 더하려면 고객이 무엇을 보낼지부터 정해요. 5강에서 주문을 OrderIn으로 받고, 6강에서 Order 모양으로 돌려준 것과 같은 짝이에요. ProductIn은 고객이 본문으로 보내는 칸이에요. 이름, 가격, 품절 여부만 있고 id는 없어요. price의 Field(gt=0)는 0보다 큰 값만 받는다는 조건이에요. 5강의 ge가 같거나 크다였다면 gt는 크다예요. soldOut은 기본값 False라서 안 보내면 판매 중으로 들어가요. 오른쪽 Product는 6강에서 만든 응답 모양이에요. 여기에는 id가 있어요. 번호를 고객에게 맡기면 두 사람이 같은 번호를 보낼 수 있으니, 번호는 서버가 정해서 붙여요. 그래서 받는 모델과 돌려주는 모델을 둘로 나눠요. 오른쪽을 보여 주기 전에, 고객이 id까지 보내게 하면 무슨 일이 생길지 먼저 물어봐요.")

# POST route
o = [sec("post_code")] + head(P2, "POST /products는 받은 상품에 번호를 붙여 리스트에 넣어요")
ed = PyEd(96, 210, 1100, "stage_post", '@app.post("/products"', fs=42, lh=1.8)
o.append(ed.html())
TG = [(0, 1, "만들기는 POST, 성공하면 201 (6강)", REQ), (1, 1, "ProductIn으로 받아 Product로 돌려줘요", MIN),
      (2, 1, "모델을 딕셔너리로 바꿔요", BODY), (3, 1, "번호는 5강 주문처럼 개수 + 1", MID), (4, 2, "리스트 끝에 붙이고 돌려줘요", SRV)]
for k, (i, n, t, c) in enumerate(TG):
    o.append(ed.lsp(k + 1, i, n))
    o.append(tag(1236, ed.cy(i) + (n - 1) * ed.fs * ed.lh / 2, e(t), c, k + 1, 29, attrs=DIM("pc")))
o.append(lspot_off(6))
o.append(caption(ed.top + ed.h + 50, "len(products) + 1은 4파트에서 다시 봐요. 지금은 잘 돌아가요", 6, SUB, 28))
room("post_code", ed.top + ed.h + 100)
W("post_code", o, "경로 함수는 다섯 줄이에요. @app.post에 status_code=201을 붙여서 만들기 성공을 201로 알려요. 6강에서 주문 POST에 붙인 것과 같아요. 매개변수 body는 ProductIn 모양으로 받고, 반환 타입은 Product예요. 받은 body는 Pydantic 모델이라 body.model_dump()로 딕셔너리로 바꿔요. 다음 장에서 무엇이 바뀌는지 찍어 봐요. 번호는 5강에서 주문 번호를 붙인 방법 그대로 len(products) + 1로 붙여요. 지금 상품이 넷이니 5번이에요. 리스트 끝에 붙이고 돌려주면 끝이에요. 이 번호 붙이기는 4파트에서 상품을 지운 뒤에 문제가 생겨서 다시 고쳐요. 코드는 2파트 중간 단계의 모양이에요.")

# POST run
o = [sec("post_run")] + head(P2, "지우개를 보내면 201과 5번 상품이 돌아와요")
t1 = cterm(96, 196, 1728, "post", 0, 26)
o.append(t1.html())
o.append(t1.under(1, 0, "-X POST", REQ))
o.append(t1.under(1, 0, "-d '{\"name\": \"지우개\", \"price\": 5200}'", BODY))
o.append(t1.box(2, 1, "201 Created", RESP))
ib = len(t1.lines) - 1
o.append(t1.mark(3, ib, '"id":5', MID, 0, 0.5))
o.append(tag(t1.end(ib) + 30, t1.y(ib), "보내지 않은 id를 서버가 붙였어요", lt(MID), 3, 26))
o.append(t1.mark(3, ib, '"soldOut":false', MIN, 0, 0.4))
t2 = cterm(96, t1.bottom + 24, 1728, "post", 1, 24, attrs=fade(4))
o.append(t2.html())
o.append(t2.mark(4, t2.find("지우개"), t2.lines[t2.find("지우개")][1].rstrip("]"), GR, 0, 0.3))
room("post_run", t2.bottom, 1040)
W("post_run", o, "curl로 지우개를 보내 봐요. 2강에서 연습 서버에 주문을 보낸 모양 그대로 -X POST, Content-Type 헤더, -d 본문이에요. 본문에는 이름과 가격만 넣었어요. 서버는 201 Created로 답하고, 본문에 id 5가 붙어 있어요. soldOut은 보내지 않았는데 ProductIn의 기본값 False가 들어갔어요. 이어서 GET /products를 부르면 다섯 번째 줄에 지우개가 있어요. 2강의 연습 서버는 201에 Location 헤더를 붙였는데, 우리 서버는 붙이지 않았어요. 본문에 id가 있으니 /products/5로 찾아가면 돼요." + REALN + SPLITN)

# peek with print
o = [sec("peek")] + head(P2, "print로 찍어 보면 모델에서 딕셔너리, 그다음 id예요")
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
o.append(why("model_dump()로 바꾸면 products 안의 다른 상품과 같은 딕셔너리 모양이 돼요.", 5))
W("peek", o, "경로 함수 안에 print를 세 개 넣고 지우개를 다시 보내 봤어요. print는 서버 터미널에 찍혀요. 첫 줄 body는 Pydantic 모델이라 name='지우개' 같은 모양으로 찍혀요. model_dump()를 지나면 중괄호와 콜론이 있는 딕셔너리가 돼요. 3강부터 products 리스트에 담아 온 상품들과 같은 모양이에요. 그다음 id를 넣으면 딕셔너리 맨 뒤에 붙어요. 그런데 고객이 받은 응답 본문은 id가 맨 앞이에요. 반환 타입 Product가 칸을 Product에 적은 순서, id, name, price, soldOut으로 다시 정리해서 보내기 때문이에요. 확인이 끝나면 print 세 줄은 지워요." + REALN)

# no model_dump: 500
o = [sec("nodump")] + head(P2, "model_dump() 없이 body에 바로 id를 넣으면 500이에요")
s0, ls = block("nodump", "def create_product", n=3)
ed = Ed(96, 196, 1728, ls, fname="main.py", fs=28, start=s0, lang="PY", folder="shop-api")
o.append(ed.html())
o.append(ed.tint(None, 1, 1, RED, 0.3))
o.append(tag(ed.end(1) + 30, ed.cy(1), "model_dump()를 빼먹었어요", lt(RED), None, 26))
tc = cterm(96, ed.top + ed.h + 24, 1728, "nodump", 0, 24, keep=headless, tid="nd_term")
o.append(tc.html())
o.append(tc.box(1, 1, "500 Internal Server Error", RED))
o.append(shake(1, "nd_term"))
_, _, slog = R("nodump", 0)
k_ = next(k for k, l in enumerate(slog) if l.strip().startswith('File "/Users/haneul/shop-api/main.py"'))
tail = ["(위 Traceback 줄은 줄였어요)"] + slog[k_:]
ts = sterm(96, tc.bottom + 24, 1728, tail, 22, attrs=fade(2))
o.append(ts.html())
o.append(ts.box(3, len(tail) - 1, "TypeError: 'ProductIn' object does not support item assignment", RED))
room("nodump", ts.bottom)
o.append(why("모델은 딕셔너리가 아니라서 [\"id\"]로 새 칸을 넣을 수 없어요. 그래서 먼저 바꿔요.", 4))
W("nodump", o, "model_dump()를 빼고 body에 바로 id를 넣으면 500이 나요. new = body로 모델을 그대로 받으면, 다음 줄의 new[\"id\"] = ...에서 멈춰요. 고객은 500 Internal Server Error를 받아요. 2강에서 본 것처럼 5로 시작하면 서버 쪽 문제예요. 서버 터미널에는 Traceback이 길게 찍히는데, 맨 아래 두 줄이 우리 파일이에요. main.py 71번째 줄, TypeError: 'ProductIn' object does not support item assignment. 모델에는 대괄호로 칸을 넣을 수 없다는 뜻이에요. 파이썬 프로그래밍 4강의 딕셔너리는 product[\"id\"] = 5처럼 새 칸을 바로 넣을 수 있어요. 그래서 딕셔너리로 바꾼 뒤에 id를 넣어요. 응답 헤더와 Traceback의 FastAPI 안쪽 줄은 줄였어요." + REALN)

# client-sent id is dropped
o = [sec("extra_id")] + head(P2, "고객이 id를 보내도, ProductIn에 없는 칸은 버려져요")
tc = cterm(96, 240, 1728, "peek", 1, 28)
tc.stretch(tc.h + 50)
o.append(tc.html())
o.append(tc.box(1, 0, '"id": 99', RED))
o.append(label(tc.xs(0, tc.lines[0][1][:tc.lines[0][1].index('"id": 99')]) + tw('"id": 99', tc.fs) / 2, tc.top - 26, "고객이 정한 번호", RED, 1, 26, mono=False))
_, _, slog = R("peek", 1)
pr = [l for l in slog if l.startswith(("body:", "dict:"))] + [l for l in slog if "▕" in l]
ts = sterm(96, tc.bottom + 30, 1728, pr, 32, attrs=fade(2))
ts.stretch(ts.h + 50)
o.append(ts.html())
o.append(ts.mark(2, 0, pr[0][6:], MIN, 0, 0.35))
o.append(tag(ts.end(0) + 30, ts.y(0), "id가 없어요", lt(MIN), 2, 26))
o.append(tc.box(3, 1, '"id":6', MID))
o.append(tag(tc.end(1) + 30, tc.y(1), "서버가 붙인 6번", lt(MID), 3, 26))
o.append(caption(ts.bottom + 40, "번호는 고객이 아니라 서버가 정해요. ProductIn이 그 약속을 지켜 줘요", 4))
room("extra_id", ts.bottom + 90)
W("extra_id", o, "앞 장의 서버에 마스킹테이프를 보내면서 본문에 id 99를 같이 넣어 봤어요. 오류는 나지 않아요. 서버 터미널의 body 줄을 보면 id 칸이 아예 없어요. Pydantic은 ProductIn에 적힌 칸만 꺼내고, 적지 않은 칸은 조용히 버려요. 그래서 서버는 자기 방법대로 6번을 붙였어요. 고객이 번호를 마음대로 정할 수 없게 막는 일을 ProductIn이 해 준 셈이에요. 서버 코드는 print를 넣어 둔 앞 장의 코드예요." + REALN)

# =====================================================================================================================
# Part 3: PUT
# =====================================================================================================================
P3 = "3. PUT으로 통째로 바꾸기"

o = [sec("put_code")] + head(P3, "PUT은 찾은 상품의 칸을 보낸 값으로 모두 덮어써요")
ed = PyEd(96, 200, 1190, "stage_put", '@app.put("/products/{product_id}")', fs=24, lh=2.5)
o.append(ed.html())
i_f, i_u = ed.find("find_product"), ed.find("product.update")
o.append(ed.lsp(1, i_f, 3))
o.append(tag(96, ed.top + ed.h + 36, "find_product와 404는 6강의 read_product와 같아요", RED, 1, 26, lead=False))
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


bx, bh = dict_box(200, "product (products 안의 2번)", [("id", "2"), ("name", "\"볼펜\""), ("price", "5000"), ("soldOut", "False")], SRV, ids={"soldOut": "upd_v"})
o.append(bx)
nx, nh = dict_box(200 + bh + 70, "body.model_dump()", [("name", "\"볼펜\""), ("price", "5000"), ("soldOut", "False")], MIN, fade(3))
o.append(nx)
o.append(arrow(DX + DW / 2, 200 + bh + 64, DX + DW / 2, 200 + bh + 8, MIN, 3, 5, 16))
o.append(p(f"position:absolute;left:{DX + DW / 2 + 20}px;top:{200 + bh + 18}px;font-family:{MONO};font-size:22px;font-weight:700;color:{MIN};white-space:nowrap", "update", fade(3)))
o.append(text(4, "upd_v", "False"))
o.append(tag(DX, 200 + bh + 70 + nh + 40, "같은 키는 새 값으로, id는 그대로예요", SRV, 4, 26, lead=False))
room("put_code", 200 + bh + 70 + nh + 70)
o.append(why("update는 딕셔너리에 다른 딕셔너리의 칸을 한 번에 넣어요. 같은 키는 덮어써요.", 5))
W("put_code", o, "PUT 경로 함수예요. 주소의 product_id로 상품을 찾고, 없으면 404를 보내는 세 줄은 6강의 read_product와 똑같아요. 찾았으면 product.update(body.model_dump())로 칸을 덮어써요. update는 딕셔너리 메서드예요. 괄호 안 딕셔너리의 칸을 하나씩 넣는데, 같은 키가 있으면 새 값으로 바꿔요. 오른쪽 그림에서 2번 상품의 soldOut이 True에서 False로 바뀌고, body에 없는 id는 그대로예요. product는 products 리스트 안에 있는 바로 그 딕셔너리라서, 리스트를 따로 고칠 필요가 없어요. 파이썬 프로그래밍 9강에서 함수에 넘긴 딕셔너리를 고치면 원본이 바뀐 것과 같아요. 코드는 3파트 단계의 모양이에요.")

# PUT run
o = [sec("put_run")] + head(P3, "볼펜 품절을 풀려면 세 칸을 모두 보내요")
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
o.append(tag(t3.end(1) + 30, t3.y(1), "품절이 풀렸어요", lt(GR), 4, 26))
room("put_run", t3.bottom)
o.append(caption(t3.bottom + 20, "바꾸지 않을 이름과 가격도 같이 보내요", 5, SUB, 28))
W("put_run", o, "먼저 2번 볼펜을 보면 soldOut이 true예요. PUT으로 바꿀 때는 주소에 번호 2를 넣고, 본문에는 ProductIn의 세 칸을 모두 보내요. 바꾸려는 건 soldOut 하나지만, 이름과 가격도 지금 값 그대로 적어요. PUT은 2강에서 본 대로 통째로 바꾸는 메서드라서요. 200 OK와 바뀐 상품이 와요. 다시 GET으로 보면 soldOut이 false예요." + REALN + CUTN)

# PUT missing fields
o = [sec("put_missing")] + head(P3, "PUT에 이름이나 가격을 빼먹으면 422 missing이에요")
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
cols = [("", 260), ("보낸 칸만 받나요?", 520), ("빠진 칸은", 520), ("이번 강의", 428)]
PP = [("PUT", "아니요, 모든 칸", "422, 기본값이 있으면 그 값", "만들어요"), ("PATCH", "네, 보낸 칸만", "그대로 둬요", "만들지 않아요")]
o.append(table(96, y0, 1728, cols, [[e(c) for c in r] for r in PP], 28, 84, attrs=STAGGER(4, 120), colors={(0, 0): REQ, (1, 0): REQ}, mono_cols=(0,)))
room("put_missing", y0 + 60 + 2 * 84)
W("put_missing", o, "soldOut 하나만 보내 봤어요. 422 Unprocessable Content가 와요. 4강에서 본 422처럼 FastAPI가 본문을 ProductIn에 맞춰 보다가 막은 거예요. detail 목록에 두 줄이 있어요. type이 missing이고 loc가 body의 name, body의 price예요. 이름과 가격 칸이 빠졌다는 뜻이에요. soldOut은 기본값이 있어서 빠져도 422가 아니에요. 대신 False가 들어가요. 품절인 볼펜의 가격만 바꾸려고 이름과 가격만 보내면 200이 오고 품절까지 풀려요. 그래서 PUT에는 세 칸을 모두 보내요. 2강에서 PUT은 통째로, PATCH는 일부만 바꾼다고 했어요. 연습 서버는 PUT에서 빠진 칸을 400으로 막았는데, FastAPI는 같은 일을 422로 해요. 일부만 바꾸는 PATCH는 이번 강의에서 만들지 않아요." + REALN + SPLITN)

# PATCH not built
o = [sec("patch_405")] + head(P3, "PATCH는 아직 없어서 405가 와요")
tc = cterm(96, 196, 1728, "put", 4, 28)
o.append(tc.html())
o.append(tc.under(1, 0, "-X PATCH", REQ))
o.append(tc.box(2, 1, "405 Method Not Allowed", RED))
ia = tc.find("allow:")
o.append(tc.box(3, ia, "allow: GET", HDR))
o.append(tag(tc.end(ia) + 40, tc.y(ia), "이 주소의 첫 번째 길(GET)이 답해서 GET만 적혀요", lt(HDR), 3, 26))
_, _, slog = R("put", 4)
ts = sterm(96, tc.bottom + 24, 1728, slog, 26, attrs=fade(4))
o.append(ts.html())
o.append(card_note(96, ts.bottom + 36, 1728, 110,
                   p(f"font-size:28px;color:{INK};word-break:keep-all", f'<span style="font-family:{MONO};font-size:30px;font-weight:700;color:{REQ}">PUT</span>도 이 주소에 있어요. 모두 보려면 5파트의 /docs를 봐요'), attrs=rise(5)))
room("patch_405", ts.bottom + 146)
W("patch_405", o, "PATCH로 soldOut 하나만 보내 봤어요. 405 Method Not Allowed예요. 이 주소에는 PATCH 길을 만들지 않았으니까요. 2강의 연습 서버처럼 allow 헤더가 붙는데, 적힌 것은 GET 하나예요. 이 주소에는 GET과 PUT이 있는데, FastAPI는 메서드마다 길을 따로 등록하고, 주소가 맞은 첫 번째 길인 GET이 405를 대신 답해서 그래요. 그래서 allow만 보고 이 주소에 GET만 있다고 믿으면 안 돼요. 다음 파트의 /docs가 정확해요. 일부만 바꾸는 기능은 이번 강의에서 만들지 않으니, 볼펜처럼 한 칸만 바꿀 때도 PUT으로 세 칸을 보내요." + REALN)

# =====================================================================================================================
# Part 4: DELETE and the product number
# =====================================================================================================================
P4 = "4. DELETE로 내리기"

o = [sec("delete_code")] + head(P4, "DELETE는 찾은 상품을 리스트에서 빼고 204로 끝내요")
ed = PyEd(96, 210, 1728, "lenid", '@app.delete("/products/{product_id}"', fs=34, lh=2.3)
o.append(ed.html())
TG = [(0, "status_code=204", "지웠고, 돌려줄 본문은 없어요 (2강)", RESP, 1),
      (1, "def delete_product(product_id: int):", "돌려줄 모양이 없어서 반환 타입도 없어요", MOUT, 2),
      (5, "products.remove(product)", "리스트에서 그 상품을 빼요", SRV, 3)]
for i, needle, t, c, od in TG:
    o.append(ed.under(od, i, needle, lt(c)))
    o.append(tag(ed.end(i) + 40, ed.cy(i), e(t), lt(c), od, 28))
o.append(tag(96, ed.top + ed.h + 40, "return이 없으면 함수는 None으로 끝나고, FastAPI는 본문 없이 204를 보내요", SUB, 4, 26, lead=False))
room("delete_code", ed.top + ed.h + 80)
o.append(why("지운 뒤에는 돌려줄 상품이 없어서 204(본문 없음)로 답해요.", 5))
W("delete_code", o, "지우는 경로 함수예요. @app.delete에 status_code=204를 붙여요. 2강에서 DELETE가 성공하면 204 No Content, 지웠고 돌려줄 본문은 없다는 뜻이었어요. 돌려줄 게 없으니 반환 타입 -> Product도 적지 않아요. 찾고 없으면 404를 보내는 세 줄은 앞의 PUT과 같아요. 찾았으면 products.remove(product)로 리스트에서 빼요. 파이썬 프로그래밍 2강의 리스트 remove예요. 함수 끝에 return이 없어서 None으로 끝나고, FastAPI는 204에 본문 없이 답해요. 반환 타입을 적으면 어떻게 되는지는 6파트에서 돌려 봐요.")

# DELETE run
o = [sec("delete_run")] + head(P4, "지우면 204, 같은 번호를 또 지우면 404예요")
t1 = cterm(96, 196, 840, "delete", 0, 24)
o.append(t1.html())
o.append(t1.box(1, 1, "204 No Content", RESP))
o.append(note(96, t1.bottom + 12, 840, "빈 줄 아래 본문이 없어요. content-length 줄도 없어요", RESP, 24, fade(1)))
t2 = cterm(984, 196, 840, "delete", 1, 24, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(2, 1, "404 Not Found", RED))
o.append(t2.mark(2, len(t2.lines) - 1, t2.lines[-1][1], RED, 0, 0.25))
t3 = cterm(96, max(t1.bottom, t2.bottom) + 80, 1728, "delete", 2, 26, attrs=fade(3))
o.append(t3.html())
o.append(tag(t3.end(len(t3.lines) - 1) + 30, t3.y(len(t3.lines) - 1), "가위가 빠지고 셋이 남았어요", lt(SRV), 3, 26))
room("delete_run", t3.bottom, 1040)
W("delete_run", o, "가위, 4번을 지워요. curl -i로 보면 204 No Content이고, 헤더 아래 빈 줄 뒤에 아무것도 없어요. 본문이 없으니 content-length 줄도 없어요. content-type 줄은 붙어 있지만 내용은 비어 있어요. 같은 요청을 한 번 더 보내면 이미 없는 상품이라서 404와 4번 상품은 없어요가 와요. 2강에서 같은 DELETE를 두 번 보냈을 때와 같아요. 상품 목록을 다시 보면 세 개가 남았어요." + REALN + SPLITN)

# number clash with len(products) + 1
o = [sec("dup")] + head(P4, "len(products) + 1로 번호를 붙이면, 지운 뒤에 번호가 겹쳐요")
STEPS = [("처음", [1, 2, 3, 4], None, "개수 4"),
         ("POST 지우개", [1, 2, 3, 4, 5], 5, "4 + 1 = 5번"),
         ("DELETE /products/4", [1, 2, 3, 5], None, "개수가 다시 4"),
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
o.append(caption(yb + 30, "5번을 찾으면 앞의 지우개만 나와요. 마스킹테이프는 번호로 찾을 수 없어요", 5))
room("dup", yb + 120)
W("dup", o, "len(products) + 1은 상품을 지운 뒤에 번호를 겹치게 해요. 넘기기 전에 마스킹테이프가 몇 번을 받을지 먼저 물어봐요. 처음 상품은 넷이에요. 지우개를 더하면 개수 4에 1을 더해 5번이 돼요. 가위 4번을 지우면 상품이 다시 넷이에요. 이제 마스킹테이프를 더하면 len(products) + 1이 또 5라서, 5번이 둘이 돼요. 오른쪽은 실제로 이 순서대로 보낸 결과예요. 목록에 id 5가 두 번 있어요. /products/5를 부르면 find_product는 앞에서부터 처음 만난 5번, 지우개를 돌려줘요. 마스킹테이프는 번호로 찾지도, 바꾸지도, 지우지도 못해요. 5강의 주문 번호도 같은 방법이지만, 주문은 지우는 주소가 없어서 겹치지 않아요." + REALN + SPLITN)

# next_product_id
o = [sec("next_id")] + head(P4, "가장 큰 번호에 1을 더하면, 지워도 겹치지 않아요")
ed = PyEd(96, 196, 960, "end", "def next_product_id() -> int:", fs=36)
o.append(ed.html())
# a trace of the loop for products [1, 2, 3, 5]
o.append(p(f"position:absolute;left:1120px;top:200px;font-size:26px;font-weight:700;color:{SUB}", "products의 id가 1, 2, 3, 5일 때"))
TR = [("1", "1"), ("2", "2"), ("3", "3"), ("5", "5")]
o.append(p(f"position:absolute;left:1120px;top:254px;width:240px;font-family:{MONO};font-size:24px;font-weight:700;color:{SUB}", 'm["id"]'))
o.append(p(f"position:absolute;left:1400px;top:254px;width:240px;font-family:{MONO};font-size:24px;font-weight:700;color:{MID}", "biggest"))
i_for, i_if = ed.find("for m in products"), ed.find("if m[")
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
tc = Term(96, max(ed.top + ed.h + 80, 670), 1728, [("cmd", cmd), ("out", out)], 24, "터미널 · 고객 (고쳐서 저장한 뒤 같은 순서로)", fade(5))
tc = Term(96, tc.top, 1728, tc.lines, fit(tc.lines, 1728, 24), tc.title, fade(5)).stretch(170)
o.append(tc.html())
o.append(tc.box(5, 1, '"id":6', MID))
o.append(note(96, ed.top + ed.h + 16, 960, 'create_product 안은 new["id"] = next_product_id()로 바꿔요', SUB, 24, fade(5)))
room("next_id", tc.bottom)
o.append(why("가장 큰 번호보다 1 큰 번호는 지금 있는 상품 중에 없어요.", 6))
W("next_id", o, "번호는 상품 개수가 아니라 지금 있는 가장 큰 번호로 정해요. next_product_id는 biggest를 0에서 시작해서 products를 하나씩 보며, 더 큰 id를 만나면 biggest를 바꿔요. 파이썬 프로그래밍 7강에서 반복문으로 최댓값을 쌓던 모양이에요. id가 1, 2, 3, 5면 biggest는 5가 되고, 1을 더한 6을 돌려줘요. create_product 안의 len(products) + 1을 next_product_id()로 바꿔 저장하고, 앞 장과 같은 순서로 다시 보냈어요. 마스킹테이프가 6번을 받아요. 겹치지 않는 건 지금 있는 상품끼리예요. 가장 큰 5번을 지우고 더하면 새 상품이 다시 5번을 받아요. 상품이 하나도 없을 때도 반복을 한 번도 돌지 않고 1을 돌려줘서 안전해요. max()로 줄여 쓸 수도 있지만, 빈 리스트에서는 오류가 나서 이번에는 반복문으로 적었어요. 이 함수와 바꾼 한 줄까지 넣으면 오늘의 끝 코드예요." + REALN)
