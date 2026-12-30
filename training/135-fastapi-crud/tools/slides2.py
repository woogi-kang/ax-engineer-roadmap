# Slides of deck 135, part 5 to the end, then the order, the toc and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 5: the address table
# =====================================================================================================================
P5 = "5. 주소표 한눈에 보기"

o = [sec("pattern")] + head(P5, "읽기, 바꾸기, 지우기는 같은 세 줄로 시작해요")
PAT = [("def read_product(", "GET", "return product", "읽기"), ("def replace_product(", "PUT", "product.update(body.model_dump())", "바꾸기"),
       ("def delete_product(", "DELETE", "products.remove(product)", "지우기")]
y = 196
for k, (first, m, act, word) in enumerate(PAT):
    ed = PyEd(96, y, 1300, "end", first, fs=20)
    o.append(ed.html())
    i_f = ed.find("find_product")
    o.append(ed.tint(1, i_f, 3, RED, 0.22))
    i_a = ed.find(act)
    o.append(ed.tint(2, i_a, 1, GR, 0.25))
    o.append(p(f"position:absolute;left:1440px;top:{y + 70}px;font-family:{MONO};font-size:30px;font-weight:700;color:{REQ};white-space:nowrap", m))
    o.append(p(f"position:absolute;left:1440px;top:{y + 118}px;font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(word)))
    o.append(p(f"position:absolute;left:1440px;top:{y + 162}px;width:384px;font-family:{MONO};font-size:20px;font-weight:700;color:{GR};word-break:break-all", e(act), fade(2)))
    y = ed.top + ed.h + 16
room("pattern", y, 1000)
W("pattern", o, "6강의 read_product와 오늘 만든 replace_product, delete_product를 나란히 놓았어요. 빨간 세 줄이 똑같아요. 주소의 번호로 상품을 찾고, 없으면 404를 보내요. 다른 건 마지막에 하는 일 한 줄뿐이에요. 읽기는 돌려주고, 바꾸기는 update하고, 지우기는 리스트에서 빼요. 번호 하나로 상품을 다루는 주소는 모두 이 모양으로 시작해요. 같은 줄이 세 번 나오는 걸 줄이는 방법도 있지만 이번 강의에서는 다루지 않아요. 지금은 같은 모양이라는 것만 눈에 익혀요.")

# /docs, redrawn from openapi.json
o = [sec("docs")] + head(P5, "/docs를 열면 오늘 더한 주소 세 개가 있어요")
BX, BY, BW, BH = 96, 196, 1728, 760
o.append(f'<div style="position:absolute;left:{BX}px;top:{BY}px;width:{BW}px;height:{BH}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
         f'<div style="height:56px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
         + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
         + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043", "localhost:8000/docs")
         + '</div></div>')
OA = RES["openapi"]
o.append(p(f"position:absolute;left:{BX + 48}px;top:{BY + 80}px;font-family:Arial, sans-serif;font-size:36px;font-weight:700;color:#3B4151", e(OA["info"]["title"])))
o.append(p(f"position:absolute;left:{BX + 210}px;top:{BY + 84}px;padding:2px 10px;border-radius:40px;background:#7D8492;font-family:Arial, sans-serif;font-size:16px;font-weight:700;color:#FFFFFF", e(OA["info"]["version"])))
o.append(p(f"position:absolute;left:{BX + 280}px;top:{BY + 84}px;padding:2px 10px;border-radius:40px;background:#89BF04;font-family:Arial, sans-serif;font-size:16px;font-weight:700;color:#FFFFFF", "OAS " + e(OA["openapi"][:3])))
o.append(p(f"position:absolute;left:{BX + 48}px;top:{BY + 132}px;font-family:Arial, sans-serif;font-size:20px;color:#4990E2;text-decoration:underline", "/openapi.json"))
o.append(p(f"position:absolute;left:{BX + 48}px;top:{BY + 180}px;width:{BW - 96}px;padding-bottom:8px;border-bottom:1px solid #D8DDE7;font-family:Arial, sans-serif;font-size:26px;font-weight:700;color:#3B4151", "default"))
SWC = {"get": ("#61AFFE", "rgba(97,175,254,.1)"), "post": ("#49CC90", "rgba(73,204,144,.1)"), "put": ("#FCA130", "rgba(252,161,48,.1)"), "delete": ("#F93E3E", "rgba(249,62,62,.1)")}
yy = BY + 240
NEW = {("post", "/products"), ("put", "/products/{product_id}"), ("delete", "/products/{product_id}")}
for path, ops in OA["paths"].items():
    for m, d in ops.items():
        c, bg = SWC[m]
        rid = f"op_{m}_{len(path)}"
        o.append(f'<div id="{rid}" style="position:absolute;left:{BX + 48}px;top:{yy}px;width:{BW - 96}px;height:50px;box-sizing:border-box;border-radius:4px;border:1px solid {c};background:{bg};display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 8px">'
                 + p(f"width:90px;flex:none;padding:5px 0;border-radius:3px;background:{c};text-align:center;font-family:Arial, sans-serif;font-size:18px;font-weight:700;color:#FFFFFF", m.upper())
                 + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:#3B4151;white-space:nowrap", e(path))
                 + p(f"font-family:Arial, sans-serif;font-size:19px;color:#3B4151;white-space:nowrap", e(d.get("summary", ""))) + '</div>')
        if (m, path) in NEW:
            o.append(box(1, BX + 44, yy - 4, BW - 88, 58, SRV, 4, 8))
            o.append(p(f"position:absolute;left:{BX + BW - 330}px;top:{yy + 10}px;font-size:22px;font-weight:700;color:{SRV};white-space:nowrap", "오늘 더한 길", fade(1)))
        yy += 58
o.append(caption(BY + BH + 20, "같은 주소 /products/{product_id}에 GET, PUT, DELETE 세 길이 있어요", 2, SUB, 28))
room("docs", BY + BH + 70, 1040)
W("docs", o, "서버를 켠 채로 브라우저에서 localhost:8000/docs를 열어요. 3강에서 본 자동 문서예요. 오늘 더한 POST /products, PUT /products/{product_id}, DELETE /products/{product_id}가 제 색으로 들어와 있어요. 이름은 함수 이름에서 왔어요. create_product가 Create Product가 됐어요. 같은 주소 /products/{product_id}에 GET, PUT, DELETE 세 길이 있다는 것도 여기서 보여요. 앞의 405에서 allow 헤더가 GET만 적었던 것과 비교해 봐요. 줄을 눌러 Try it out으로 요청을 보내 볼 수도 있어요. 이 장은 브라우저 화면을 찍지 못해서, 실제 서버의 openapi.json에 있는 paths로 다시 그린 그림이에요. 색은 Swagger UI의 색이에요.")

# =====================================================================================================================
# Part 6: errors and traps
# =====================================================================================================================
P6 = "6. 자주 나는 오류"

o = [sec("e_price")] + head(P6, "price에 0을 보내면 422 greater_than이에요")
s1, l1 = block("end", "class ProductIn(BaseModel):")
ed = Ed(96, 196, 980, l1, fname="main.py", fs=34, start=s1, lang="PY", folder="shop-api")
o.append(ed.html())
o.append(ed.under(None, ed.find("price"), "Field(gt=0)", lt(MIN)))
cols = [("조건", 150), ("뜻", 230), ("이 과목에서", 300)]
GT = [("gt=0", "0보다 커요 (>)", "price, 오늘"), ("ge=1", "1 이상 (≥)", "qty, 5강"), ("le=10", "10 이하 (≤)", "qty, 5강")]
o.append(table(1124, 196, 700, cols, [[e(c) for c in r] for r in GT], 27, 76, colors={(0, 0): MIN, (1, 0): GRAY, (2, 0): GRAY}, mono_cols=(0,), dimrows=(1, 2)))
tc = cterm(96, ed.top + ed.h + 40, 1728, "errors", 0, 24, keep=headless, attrs=fade(1))
o.append(tc.html())
o.append(tc.box(2, 1, "422 Unprocessable Content", RED))
ib = len(tc.lines) - 1
o.append(tc.box(3, ib, '"greater_than"', RED))
o.append(tc.box(3, ib, '"Input should be greater than 0"', RED))
o.append(caption(tc.bottom + 30, "가격은 1원 이상으로 보내요. 오류 문장이 어느 칸(loc)의 어떤 조건(type)인지 알려 줘요", 4, SUB, 28))
room("e_price", tc.bottom + 80)
W("e_price", o, "가격 0원짜리 상품을 보내 봤어요. ProductIn의 price에 Field(gt=0)을 붙였기 때문에 422가 와요. type이 greater_than, msg가 Input should be greater than 0, loc가 body의 price예요. 어느 칸이 어떤 조건에 걸렸는지 다 적혀 있어요. 5강에서 qty에 ge=1, le=10을 붙인 것과 같은 방법이에요. ge는 같거나 크다, gt는 크다라서 gt=0은 0을 받지 않아요. 음수도 같은 422예요." + REALN + CUTN)

o = [sec("e_twice")] + head(P6, "같은 POST를 두 번 보내면 상품도 두 개예요")
tc = cterm(96, 196, 1728, "errors", [1, 2], 24)
o.append(tc.html())
o.append(tc.box(1, 1, '"id":5', MID))
o.append(tc.box(2, 3, '"id":6', RED))
o.append(tag(tc.end(3) + 30, tc.y(3), "같은 지우개가 또 생겼어요", lt(RED), 2, 26))
t2 = cterm(96, tc.bottom + 24, 1728, "errors", 3, 22, attrs=fade(3))
o.append(t2.html())
for k, (_, t) in enumerate(t2.lines):
    if "지우개" in t:
        o.append(t2.mark(3, k, '"name":"지우개"', RED, 0, 0.3))
cols = [("메서드", 220), ("같은 요청을 두 번", 760), ("2강에서", 748)]
TT = [("POST", "새 상품이 두 번 생겨요", "같은 주문 POST도 두 개였어요"), ("PUT", "두 번 다 같은 값이라 결과가 같아요", "통째로 바꾸기")]
o.append(table(96, t2.bottom + 30, 1728, cols, [[e(c) for c in r] for r in TT], 26, 70, attrs=STAGGER(4, 120), colors={(0, 0): REQ, (1, 0): REQ, (0, 1): RED}, mono_cols=(0,)))
room("e_twice", t2.bottom + 30 + 60 + 140, 1040)
W("e_twice", o, "같은 POST를 두 번 보내면 상품도 두 번 생겨요. 결과를 보여 주기 전에 몇 개가 될지 물어봐요. 관리자가 더하기 버튼을 두 번 누르면 같은 POST가 두 번 가요. 서버는 받을 때마다 새 상품을 만들어서 5번과 6번, 똑같은 지우개가 둘이 돼요. 오류는 아니에요. 서버는 시킨 대로 했어요. 2강에서 같은 주문 POST를 두 번 보냈을 때와 같아요. PUT은 같은 값으로 두 번 보내도 결과가 한 번 보낸 것과 같아요. 그래서 POST를 보내는 버튼은 요청이 끝날 때까지 다시 못 누르게 막아 둬요. 답이 끊겨 다시 보내도 한 건만 남기는 방법은 10강에서 다뤄요." + REALN + SPLITN)

o = [sec("e_404")] + head(P6, "없는 번호를 바꾸거나 지우면 404예요")
t1 = cterm(96, 196, 1728, "errors", 4, 24, keep=headless)
o.append(t1.html())
o.append(t1.box(1, 1, "404 Not Found", RED))
t2 = cterm(96, t1.bottom + 24, 1728, "errors", 5, 24, keep=headless, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(2, 1, "404 Not Found", RED))
o.append(t1.mark(3, len(t1.lines) - 1, t1.lines[-1][1], RED, 0, 0.22))
o.append(t2.mark(3, len(t2.lines) - 1, t2.lines[-1][1], RED, 0, 0.22))
o.append(tag(t2.end(len(t2.lines) - 1) + 30, t2.y(len(t2.lines) - 1), "find_product 세 줄이 같아서 문장도 같아요", lt(RED), 3, 26))
yb = t2.bottom + 40
o.append(p(f"position:absolute;left:96px;top:{yb}px;font-size:26px;font-weight:700;color:{SUB}", "2강 연습 서버와 오류 본문 키가 달라요", fade(4)))
o.append(p(f"position:absolute;left:96px;top:{yb + 50}px;font-family:{MONO};font-size:28px;color:{GRAY};white-space:nowrap", e('{"error": "…"}  2강 연습 서버'), fade(4)))
o.append(p(f"position:absolute;left:96px;top:{yb + 100}px;font-family:{MONO};font-size:28px;font-weight:700;color:{RED};white-space:nowrap", e('{"detail": "…"}  FastAPI의 HTTPException'), fade(4)))
room("e_404", yb + 150)
W("e_404", o, "9번 상품은 없어요. PUT으로 바꾸려 해도, DELETE로 지우려 해도 404 Not Found와 9번 상품은 없어요가 와요. 5파트에서 본 같은 세 줄이 둘 다에 있어서 문장까지 같아요. 2강의 연습 서버는 오류 이유를 error라는 키에 담았는데, FastAPI의 HTTPException은 detail에 담아요. 화면 쪽에서 오류 문장을 꺼낼 때 이 키 이름을 써요. 번호가 맞는지 모르겠으면 먼저 GET /products로 지금 번호를 봐요." + REALN + CUTN)

o = [sec("e_204")] + head(P6, "204에 본문을 돌려주면, 버려지거나 서버가 안 켜져요")
CW_ = 840
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:900;color:{OR}", "A · 안내 글을 return해요"))
o.append(p(f"position:absolute;left:984px;top:200px;font-size:28px;font-weight:900;color:{RED}", "B · 반환 타입 -> Product를 붙여요", fade(3)))
sa, la = block("e204a", "def delete_product")
ea = Ed(96, 254, CW_, la, fname="main.py", fs=20, start=sa, lang="PY", folder="shop-api", lh=1.7, clip=True, min_fs=20)
o.append(ea.html())
o.append(ea.tint(None, ea.find("return {"), 1, OR, 0.3))
sb, lb = block("e204b", "def delete_product")
eb = Ed(984, 254, CW_, lb, fname="main.py", fs=20, start=sb, lang="PY", folder="shop-api", lh=1.7, attrs=fade(3), clip=True, min_fs=20)
o.append(eb.html())
o.append(eb.tint(3, 0, 1, RED, 0.3))
o.append(eb.tint(3, eb.find("return product"), 1, RED, 0.3))
tb_lines = saves("e204")[1]["server"]
k_ = next(k for k, l in enumerate(tb_lines) if l.strip().startswith('File "/Users/haneul/shop-api/main.py"'))
tl = ["(위 Traceback 줄은 줄였어요)"] + tb_lines[k_:k_ + 2] + ["(아래 FastAPI 안쪽 줄도 줄였어요)", tb_lines[-1]]
tb = sterm(984, eb.top + eb.h + 24, CW_, tl, 22, attrs=fade(4))
ta = cterm(96, ea.top + ea.h + 24, CW_, "e204", 0, 22, attrs=fade(1))
e204_bottom = max(ta.bottom, tb.bottom)
ta.stretch(e204_bottom - ta.top)
tb.stretch(e204_bottom - tb.top)
o.append(ta.html())
o.append(ta.box(2, 1, "204 No Content", RESP))
o.append(note(96, ta.bottom + 12, CW_, "안내 글은 오지 않아요. 상품은 지워졌어요", OR, 24, fade(2)))
o.append(tb.html())
o.append(tb.box(4, len(tl) - 1, tl[-1], RED))
o.append(note(984, tb.bottom + 12, CW_, "저장하자마자 서버가 다시 켜지지 못해요", RED, 24, fade(4)))
room("e_204", max(ta.bottom, tb.bottom) + 60)
o.append(why("204는 본문이 없다는 약속이라, delete_product에는 return과 반환 타입을 두지 않아요.", 5))
W("e_204", o, "지운 뒤에 무언가 돌려주고 싶어질 때가 있어요. 왼쪽 A는 return으로 안내 글을 돌려줬어요. 저장하고 지워 보면 204가 오고 본문은 비어 있어요. FastAPI가 204에는 본문을 붙이지 않고 버려요. 상품은 지워졌는데 안내 글은 사라졌어요. 오른쪽 B는 반환 타입 -> Product를 붙이고 지운 상품을 돌려주게 했어요. 이번에는 저장하자마자 서버가 다시 켜지다 멈추고, 맨 아래에 AssertionError: Status code 204 must not have a response body가 찍혀요. 204와 반환 타입이 서로 맞지 않는다는 뜻이에요. 지운 상품을 꼭 보여 줘야 하면 204 대신 200으로 바꾸는 방법도 있지만, 이번 강의는 2강의 약속대로 204를 써요. 확인한 뒤에는 원래 코드로 되돌려 저장해요." + REALN + CUTN)

o = [sec("e_405")] + head(P6, "번호를 빼먹은 DELETE는 405, 주소창으로는 지울 수 없어요")
t1 = cterm(96, 196, 1728, "errors", 6, 26, keep=headless)
o.append(t1.html())
o.append(t1.under(1, 0, "localhost:8000/products", REQ))
o.append(t1.box(1, 1, "405 Method Not Allowed", RED))
o.append(tag(t1.end(0) + 30, t1.y(0), "번호가 빠졌어요", lt(RED), 1, 26))
t2 = cterm(96, t1.bottom + 30, 1728, "errors", 7, 26, keep=headless, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(3, 1, "200 OK", RESP))
o.append(tag(t2.end(len(t2.lines) - 1) + 30, t2.y(len(t2.lines) - 1), "지워지지 않고 보이기만 해요", lt(RESP), 3, 26))
o.append(card_note(96, t2.bottom + 40, 1728, 110,
                   p(f"font-size:28px;color:{INK};word-break:keep-all", f'<span style="font-weight:900;color:{CLI}">브라우저 주소창</span>은 언제나 GET이에요. DELETE는 curl -X DELETE, /docs, fetch로 보내요'), attrs=rise(4)))
room("e_405", t2.bottom + 150)
W("e_405", o, "DELETE를 /products로 보내면 405 Method Not Allowed예요. 상품 목록 전체를 지우는 길은 만들지 않았어요. 지울 상품 번호를 빼먹은 거예요. allow에는 GET만 적히지만 POST도 있어요. 3파트의 PATCH 장과 같은 까닭이에요. 두 번째는 /products/4를 브라우저 주소창에 넣은 경우예요. 주소창은 늘 GET으로 보내서, 가위를 지우지 않고 보여 주기만 해요. curl로 같은 GET을 보낸 결과가 아래예요. 지우려면 curl -X DELETE나 /docs의 Try it out, 화면에서는 2강에서 본 fetch의 method로 DELETE를 보내야 해요." + REALN + CUTN)

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 실제 상황"

o = [sec("x_admin")] + head(P7, "관리자의 부탁 세 가지를 요청 세 번으로 해요")
tc = cterm(96, 196, 1728, "admin", [0, 1, 2, 3], 22, keep=headless)
o.append(tc.html())
starts = [k for k, (kd, _) in enumerate(tc.lines) if kd == "cmd"]
LAB = ["지우개 더하기", "볼펜 품절 풀기", "가위 내리기", "확인"]
for k, i in enumerate(starts):
    n = (starts[k + 1] if k + 1 < len(starts) else len(tc.lines)) - i
    o.append(tc.lsp(k + 1, i, n))
o.append(lspot_off(5))
_, _, l0 = R("admin", 0)
_, _, l1 = R("admin", 1)
_, _, l2 = R("admin", 2)
_, _, l3 = R("admin", 3)
ts = sterm(96, tc.bottom + 24, 1728, l0 + l1 + l2 + l3, 22, attrs=fade(5))
o.append(ts.html())
room("x_admin", ts.bottom, 1040)
W("x_admin", o, "첫 장에서 관리자가 부탁한 세 가지를 이번에는 코드를 열지 않고 요청으로 해요. POST로 지우개를 더하면 5번이 생겨요. PUT으로 볼펜의 세 칸을 보내면 품절이 풀려요. DELETE로 가위 4번을 지우면 204예요. 마지막 GET /products에 스프링노트, 볼펜, 필통, 지우개가 있어요. 첫 장에서 main.py를 고쳐서 만든 목록과 같아요. 서버 터미널에는 201, 200, 204, 200이 차례로 찍혀요. 관리 화면이 생기면 버튼이 이 요청을 대신 보내요." + REALN + SPLITN + " 204 응답의 헤더 줄도 줄였어요.")

o = [sec("x_order")] + head(P7, "내린 가위를 주문하면, 6강 코드가 400으로 막아요")
so, lo = block("end", "def create_order", n=6)
ed = Ed(96, 196, 1728, lo, fname="main.py", fs=28, start=so, lang="PY", folder="shop-api")
o.append(ed.html())
tc = cterm(96, ed.top + ed.h + 24, 1728, "admin", [4, 5], 28, attrs=fade(1))
o.append(tc.html())
o.append(tc.box(1, 1, '"status":"접수"', SRV))
o.append(tag(tc.end(1) + 30, tc.y(1), "품절을 푼 볼펜은 주문돼요", lt(SRV), 1, 26))
o.append(ed.tint(2, ed.find("if product is None"), 2, RED, 0.25))
o.append(tc.box(2, 3, '"4번 상품은 없어요"', RED))
o.append(tag(tc.end(3) + 30, tc.y(3), "지운 가위는 400", lt(RED), 2, 26))
o.append(caption(tc.bottom + 30, "주문 코드는 한 줄도 고치지 않았어요. 상품 리스트만 바뀌었어요", 3))
room("x_order", tc.bottom + 80)
W("x_order", o, "상품이 바뀌면 주문도 따라 바뀌어요. 6강에서 볼펜을 주문하면 품절이라 400이었죠. 지금은 PUT으로 품절을 풀었으니 볼펜 주문이 접수돼요. 반대로 방금 내린 가위 4번을 주문하면 400과 4번 상품은 없어요가 와요. create_order는 6강 그대로예요. 주문할 때마다 find_product로 지금의 products 리스트를 보니까, 상품 API로 리스트를 바꾸면 주문도 바로 그 결과를 따라요." + REALN)

o = [sec("x_restart")] + head(P7, "서버가 다시 켜지면 지우개는 사라지고, 볼펜은 다시 품절이에요")
sv = saves("admin")[0]["server"]
ts = sterm(96, 196, 1180, [sv[0], "(줄인 5줄)", sv[-2], sv[-1]], 22, title=SERVER + " · main.py 저장")
o.append(ts.html())
o.append(ts.box(None, 0, "Reloading...", OR))
o.append(f'<div{rise(3)} style="position:absolute;left:1320px;top:196px;width:504px;height:{ts.h}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}"></div>')
o.append(keys(3, 1352, 230, "Ctrl+C", 26))
o.append(p(f"position:absolute;left:1352px;top:310px;width:440px;font-size:25px;line-height:1.45;color:{INK};word-break:keep-all", "끄고 다시 켜도 같은 네 개가 나와요", fade(3)))
tc = cterm(96, ts.bottom + 24, 1728, "admin", 6, 22, attrs=fade(1))
o.append(tc.html())
o.append(tc.mark(2, 2, '"soldOut":true', RED, 0, 0.4))
o.append(tc.mark(2, 4, '"name":"가위"', RED, 0, 0.4))
o.append(tag(tc.end(4) + 30, tc.y(4), "지우개는 없고 가위가 돌아왔어요", lt(RED), 2, 26))
yb = tc.bottom + 36
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{yb}px;width:800px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {SRV};padding:22px 30px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SRV}", "products = [ … ]  (서버 메모리)")
         + p(f"margin-top:12px;font-size:25px;line-height:1.45;color:{INK};word-break:keep-all", "다시 켜지면 main.py를 처음부터 실행해서 처음 네 개로 돌아가요") + '</div>')
o.append(arrow(910, yb + 85, 1010, yb + 85, SRV, 4, 5, 18))
o.append(f'<div{rise(4)} style="position:absolute;left:1024px;top:{yb}px;width:800px;height:170px;box-sizing:border-box;border-radius:16px;background:#F0F7F2;border:3px dashed {SRV};padding:22px 30px">'
         + p(f"font-size:28px;font-weight:900;color:{SRV}", "8강 · PostgreSQL 표에 저장")
         + p(f"margin-top:12px;font-size:25px;line-height:1.45;color:{INK};word-break:keep-all", "Docker와 데이터베이스 7강의 my-pg, shop_demo에 상품을 넣어 다시 켜도 남겨요") + '</div>')
room("x_restart", yb + 170, 1000)
W("x_restart", o, "앞 장까지 바꾼 상품을 그대로 두고, main.py를 다시 저장했어요. 다음 강의를 위해 코드를 고치다 보면 늘 생기는 일이에요. fastapi dev가 서버를 다시 켜요. 그리고 상품을 보면 지우개는 없고, 가위가 돌아왔고, 볼펜은 다시 품절이에요. products 리스트는 서버 프로그램의 메모리에만 있어서, 서버가 다시 켜지면 main.py를 처음부터 실행해 처음 네 개로 돌아가요. Ctrl+C로 끄고 uv run fastapi dev로 다시 켜도 똑같이 처음 목록이 나와요. 실제로 끄고 켠 결과도 같은 네 개였어요. 관리자가 아침에 바꾼 상품이 서버를 고칠 때마다 사라지면 안 되겠죠. 8강에서는 Docker와 데이터베이스 7강의 my-pg 컨테이너와 shop_demo 데이터베이스에 상품을 저장해서, 서버를 다시 켜도 남게 해요." + REALN + SPLITN)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "막힐 때 보는 표")
cols = [("메시지", 878), ("원인", 440), ("해결", 410)]
TRB = [("422 missing (PUT)", "PUT 본문에 name이나 price가 없어요", "세 칸을 모두 보내요"),
       ("422 greater_than", "price가 0 이하예요", "1원 이상으로 보내요"),
       ("404 \"9번 상품은 없어요\"", "없는 번호를 바꾸거나 지웠어요", "GET /products로 번호를 봐요"),
       ("405 Method Not Allowed", "PATCH나 번호 없는 DELETE예요", "/docs에서 주소와 메서드를 봐요"),
       ("500 + 'ProductIn' object does not support item assignment", "모델에 [\"id\"]로 칸을 넣었어요", "body.model_dump() 먼저"),
       ("AssertionError: Status code 204 must not have a response body", "204 경로에 반환 타입을 붙였어요", "-> Product와 return을 빼요"),
       ("id가 같은 상품이 둘이에요", "len(products) + 1로 번호를 붙였어요", "next_product_id()로 바꿔요"),
       ("다시 켜니 상품이 처음으로 돌아갔어요", "상품이 메모리 리스트에만 있어요", "8강에서 PostgreSQL에 저장해요")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 86, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만난 오류와 함정을 한 표에 모았어요. 422는 보낸 본문이 ProductIn과 맞지 않을 때, 404는 번호가 없을 때, 405는 그 주소에 없는 메서드일 때예요. 500과 AssertionError는 서버 코드를 고쳐야 하는 경우예요. 아래 두 줄은 오류 없이 결과만 이상한 경우라서 더 찾기 어려워요.")

o = [sec("recap")] + head(PW, "상품 API 다섯 길을 한 표로 정리해요")
cols = [("메서드", 220), ("주소", 420), ("성공", 300), ("실패", 300), ("함수", 488)]
RCP = [("GET", "/products", "200", "422", "read_products"),
       ("GET", "/products/{product_id}", "200", "404 · 422", "read_product"),
       ("POST", "/products", "201", "422", "create_product"),
       ("PUT", "/products/{product_id}", "200", "404 · 422", "replace_product"),
       ("DELETE", "/products/{product_id}", "204", "404 · 422", "delete_product")]
colors = {}
for r in range(5):
    colors[(r, 0)] = REQ
    colors[(r, 2)] = RESP
    colors[(r, 3)] = RED
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in RCP], 28, 86, attrs=STAGGER(1, 90), colors=colors, mono_cols=(0, 1, 2, 3, 4), dimrows=(0, 1)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + f'<div style="display:flex;flex-direction:column;gap:10px">'
         + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "8강에서는 상품을 PostgreSQL 표에 저장해서 서버를 다시 켜도 남게 해요.")
         + p(f"font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", "관리자만 상품을 고치게 막는 로그인은 13강에서 붙여요.") + '</div></div>')
W("recap", o, "오늘까지 상품 주소는 다섯 길이에요. 회색 두 줄은 3강과 4강에서 만들고 6강에서 다듬은 보기 길이고, 아래 세 줄이 오늘 더한 길이에요. 만들기는 POST /products에 201, 바꾸기는 PUT /products/{product_id}에 200, 지우기는 DELETE /products/{product_id}에 204예요. 번호가 없으면 404, 본문이 ProductIn과 맞지 않으면 422예요. GET과 DELETE의 422는 4강처럼 maxPrice나 product_id 자리에 글자를 보냈을 때예요. 다음 강의에서는 이 상품을 PostgreSQL 표에 저장해서 서버를 다시 켜도 남게 해요. 아무나 상품을 바꾸지 못하게 하는 로그인은 13강에서 붙여요.")

o = [sec("code_sum", bg="#FFFFFF")] + head("한 장 요약", "오늘 main.py에 더한 코드")
e1 = PyEd(96, 196, 720, "end", "class ProductIn(BaseModel):", fs=24)
o.append(e1.html())
e2 = PyEd(96, e1.top + e1.h + 24, 720, "end", "def next_product_id() -> int:", fs=24)
o.append(e2.html())
s0 = next(k for k, l in enumerate(code_of("end")) if l.startswith('@app.post("/products"')) + 1
s1_ = next(k for k, l in enumerate(code_of("end")) if l.startswith('@app.get("/orders")'))
e3 = Ed(864, 196, 960, code_of("end")[s0 - 1:s1_ - 2], fname="main.py", fs=19, start=s0, lang="PY", folder="shop-api")
o.append(e3.html())
room("code_sum", max(e2.top + e2.h, e3.top + e3.h), 1040)
o.append(tag(96, e2.top + e2.h + 40, "ProductIn: 고객이 보내는 칸", MIN, None, 24, lead=False))
o.append(tag(96, e2.top + e2.h + 80, "next_product_id: 가장 큰 번호 + 1", MID, None, 24, lead=False))
W("code_sum", o, "오늘 main.py에 더한 코드를 한 장에 모았어요. 왼쪽 위는 고객이 보내는 ProductIn, 그 아래는 번호를 정하는 next_product_id예요. 오른쪽은 오늘 만든 세 경로 함수예요. POST는 model_dump로 딕셔너리를 만들어 번호를 붙이고, PUT은 찾은 상품을 update로 덮어쓰고, DELETE는 리스트에서 빼고 204로 끝내요. 이 코드가 오늘의 끝 모양이고, 8강은 여기서 시작해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "왜 상품 API가 필요한가요", "why", "crud"), ("PaperPlane", REQ, "POST로 상품 더하기", "models", "extra_id"),
         ("Settings", OR, "PUT으로 통째로 바꾸기", "put_code", "patch_405"), ("Activity", RED, "DELETE로 내리기", "delete_code", "next_id"),
         ("Link", SRV, "주소표 한눈에 보기", "pattern", "docs"), ("Warning", RED, "자주 나는 오류", "e_price", "e_405"),
         ("Star", TEAL, "실제 상황", "x_admin", "x_restart")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "big", "crud", "models", "post_code", "post_run", "peek", "nodump", "extra_id",
        "put_code", "put_run", "put_missing", "patch_405", "delete_code", "delete_run", "dup", "next_id", "pattern", "docs",
        "e_price", "e_twice", "e_404", "e_204", "e_405", "x_admin", "x_order", "x_restart", "trouble", "recap", "code_sum"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:120px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:980px;top:{210 + 3 * 150 + 30}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("code_sum", 0)}쪽은 막힐 때 보는 표, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 관리자 부탁대로 main.py를 직접 고치는 장면에서 시작해서, CRUD와 메서드의 짝을 봐요. 2파트는 ProductIn과 POST /products로 상품을 더해요. 3파트는 PUT으로 통째로 바꾸고, PATCH가 아직 없다는 것도 봐요. 4파트는 DELETE로 내리고, 지운 뒤 번호가 겹치는 문제를 고쳐요. 5파트는 세 경로 함수의 같은 모양과 /docs를 봐요. 6파트는 자주 나는 오류, 7파트는 관리자의 하루와 서버를 다시 켜는 장면이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "상품 CRUD와 REST", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
