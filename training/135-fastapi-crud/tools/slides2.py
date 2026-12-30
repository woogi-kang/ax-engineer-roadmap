# Slides of deck 135, part 5 to the end, then the order, the toc and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 5: the address table
# =====================================================================================================================
P5 = "5. 완성한 API 확인하기"

o = [sec("pattern")] + head(P5, "조회, 수정, 삭제 함수는 같은 세 줄로 시작해요")
PAT = [("def read_product(", "GET", "return product", "조회"), ("def replace_product(", "PUT", "product.update(body.model_dump())", "수정"),
       ("def delete_product(", "DELETE", "products.remove(product)", "삭제")]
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
    o.append(p(f"position:absolute;left:1440px;top:{y + 162}px;width:384px;font-family:{MONO};font-size:19px;font-weight:700;color:{GR};word-break:break-all", e(act), fade(2)))
    y = ed.top + ed.h + 16
room("pattern", y, 1000)
W("pattern", o, "6강의 read_product와 이번에 만든 replace_product, delete_product를 나란히 놓았어요. 빨간색으로 표시한 세 줄이 모두 같아요. 주소에 적힌 번호로 상품을 찾고, 없으면 404를 보내는 코드예요. 그다음 줄에서 조회는 상품을 반환하고, 수정은 update로 값을 덮어쓰고, 삭제는 리스트에서 상품을 빼요. 반복되는 세 줄은 함수 하나로 줄일 수도 있지만 이번 강의에서는 그대로 둬요.")

# /docs, redrawn from openapi.json
o = [sec("docs")] + head(P5, "/docs에서 이번에 추가한 API 세 개 확인하기")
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
            o.append(p(f"position:absolute;left:{BX + BW - 330}px;top:{yy + 10}px;font-size:22px;font-weight:700;color:{SRV};white-space:nowrap", "이번에 추가", fade(1)))
        yy += 58
o.append(caption(BY + BH + 20, "/products/{product_id} 주소 하나로 GET, PUT, DELETE를 모두 받아요", 2, SUB, 28))
room("docs", BY + BH + 70, 1040)
W("docs", o, "서버가 실행 중일 때 브라우저에서 localhost:8000/docs를 열어요. 3강에서 본 자동 문서예요. 이번에 추가한 POST /products, PUT /products/{product_id}, DELETE /products/{product_id}가 목록에 있어요. 주소 옆의 이름은 함수 이름에서 가져와서 create_product가 Create Product로 나와요. 3파트의 405 응답에서는 allow 헤더에 GET만 나왔지만, 여기에는 /products/{product_id}의 GET, PUT, DELETE가 모두 나와요. 항목을 펼쳐 Try it out을 누르면 요청도 보낼 수 있어요. 이 화면은 캡처가 아니라, 실제 서버의 openapi.json을 보고 Swagger UI와 비슷하게 그린 그림이에요.")

# =====================================================================================================================
# Part 6: errors and traps
# =====================================================================================================================
P6 = "6. 자주 나는 오류"

o = [sec("e_price")] + head(P6, "가격에 0을 넣었을 때의 422와 greater_than")
s1, l1 = block("end", "class ProductIn(BaseModel):")
ed = Ed(96, 196, 980, l1, fname="main.py", fs=34, start=s1, lang="PY", folder="shop-api")
o.append(ed.html())
o.append(ed.under(None, ed.find("price"), "Field(gt=0)", lt(MIN)))
cols = [("조건", 150), ("뜻", 230), ("쓴 곳", 300)]
GT = [("gt=0", "0 초과 (>)", "price, 7강"), ("ge=1", "1 이상 (≥)", "qty, 5강"), ("le=10", "10 이하 (≤)", "qty, 5강")]
o.append(table(1124, 196, 700, cols, [[e(c) for c in r] for r in GT], 27, 76, colors={(0, 0): MIN, (1, 0): GRAY, (2, 0): GRAY}, mono_cols=(0,), dimrows=(1, 2)))
tc = cterm(96, ed.top + ed.h + 40, 1728, "errors", 0, 24, keep=headless, attrs=fade(1))
o.append(tc.html())
o.append(tc.box(2, 1, "422 Unprocessable Content", RED))
ib = len(tc.lines) - 1
o.append(tc.box(3, ib, '"greater_than"', RED))
o.append(tc.box(3, ib, '"Input should be greater than 0"', RED))
o.append(caption(tc.bottom + 30, "loc에서 잘못된 필드를, type에서 어긋난 조건을 찾아요. 가격은 1 이상으로 보내요", 4, SUB, 28))
room("e_price", tc.bottom + 80)
W("e_price", o, "가격이 0원인 상품을 등록하면 422가 와요. ProductIn의 price에 Field(gt=0)을 적었기 때문이에요. loc에는 body의 price, type에는 greater_than, msg에는 Input should be greater than 0이 나와요. 5강에서 qty에 ge=1과 le=10을 붙인 것과 같은 방법이에요. gt=0은 0을 포함하지 않으니 0원은 막히고, 음수를 보내도 같은 422가 와요.")

o = [sec("e_twice")] + head(P6, "같은 POST를 두 번 보내면 상품도 두 개 등록돼요")
tc = cterm(96, 196, 1728, "errors", [1, 2], 24)
o.append(tc.html())
o.append(tc.box(1, 1, '"id":5', MID))
o.append(tc.box(2, 3, '"id":6', RED))
o.append(tag(tc.end(3) + 30, tc.y(3), "지우개가 하나 더 등록됐어요", lt(RED), 2, 26))
t2 = cterm(96, tc.bottom + 24, 1728, "errors", 3, 22, attrs=fade(3))
o.append(t2.html())
for k, (_, t) in enumerate(t2.lines):
    if "지우개" in t:
        o.append(t2.mark(3, k, '"name":"지우개"', RED, 0, 0.3))
cols = [("메서드", 220), ("같은 요청을 두 번 보내면", 760), ("2강에서 본 내용", 748)]
TT = [("POST", "보낸 수만큼 새 상품이 생겨요", "같은 주문도 두 건이 됐어요"), ("PUT", "같은 값으로 덮어써서 결과가 같아요", "정보를 통째로 바꾸는 메서드")]
o.append(table(96, t2.bottom + 30, 1728, cols, [[e(c) for c in r] for r in TT], 26, 70, attrs=STAGGER(4, 120), colors={(0, 0): REQ, (1, 0): REQ, (0, 1): RED}, mono_cols=(0,)))
room("e_twice", t2.bottom + 30 + 60 + 140, 1040)
W("e_twice", o, "결과를 보여 주기 전에 상품이 몇 개가 될지 물어보세요. 관리자가 등록 버튼을 두 번 누르면 같은 POST 요청이 두 번 가요. 서버는 요청을 받을 때마다 새 상품을 만들어서 지우개가 5번과 6번으로 두 개 등록돼요. 본문과 서버 코드가 모두 정상이라 오류는 나지 않아요. 2강에서 같은 주문을 두 번 보냈을 때도 주문이 두 건 생겼어요. PUT은 같은 값으로 덮어쓰기 때문에 두 번 보내도 결과가 같아요. 화면에서는 응답이 올 때까지 등록 버튼을 다시 누르지 못하게 막아요. 응답을 받지 못해 같은 요청을 다시 보냈을 때 한 건만 남기는 방법은 10강에서 다뤄요.")

o = [sec("e_404")] + head(P6, "없는 번호를 수정하거나 삭제했을 때의 404")
t1 = cterm(96, 196, 1728, "errors", 4, 24, keep=headless)
o.append(t1.html())
o.append(t1.box(1, 1, "404 Not Found", RED))
t2 = cterm(96, t1.bottom + 24, 1728, "errors", 5, 24, keep=headless, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(2, 1, "404 Not Found", RED))
o.append(t1.mark(3, len(t1.lines) - 1, t1.lines[-1][1], RED, 0, 0.22))
o.append(t2.mark(3, len(t2.lines) - 1, t2.lines[-1][1], RED, 0, 0.22))
o.append(tag(t2.end(len(t2.lines) - 1) + 30, t2.y(len(t2.lines) - 1), "두 함수의 404 코드가 같아서 문장도 같아요", lt(RED), 3, 26))
yb = t2.bottom + 40
o.append(p(f"position:absolute;left:96px;top:{yb}px;font-size:26px;font-weight:700;color:{SUB}", "오류 본문의 키가 2강의 연습 서버와 달라요", fade(4)))
o.append(p(f"position:absolute;left:96px;top:{yb + 50}px;font-family:{MONO};font-size:28px;color:{GRAY};white-space:nowrap", e('{"error": "…"}  2강 연습 서버'), fade(4)))
o.append(p(f"position:absolute;left:96px;top:{yb + 100}px;font-family:{MONO};font-size:28px;font-weight:700;color:{RED};white-space:nowrap", e('{"detail": "…"}  FastAPI의 HTTPException'), fade(4)))
room("e_404", yb + 150)
W("e_404", o, "9번 상품은 없어요. PUT으로 수정하거나 DELETE로 삭제하려고 하면 둘 다 404 Not Found와 '9번 상품은 없어요'가 와요. 5파트에서 본 세 줄이 두 함수에 똑같이 들어 있어서 오류 문장도 같아요. 2강의 연습 서버는 오류 이유를 error 키에 담았지만 FastAPI의 HTTPException은 detail 키에 담아요. 화면에서 오류 문장을 꺼낼 때는 detail을 읽어야 해요. 번호가 맞는지 확인하려면 GET /products로 목록을 먼저 조회하세요.")

o = [sec("e_204")] + head(P6, "204로 응답하는 함수에서 값을 반환했을 때")
CW_ = 840
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:900;color:{OR}", "A · 안내 문장을 반환해요"))
o.append(p(f"position:absolute;left:984px;top:200px;font-size:28px;font-weight:900;color:{RED}", "B · 반환 타입 -> Product를 적어요", fade(3)))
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
tl = ["(위쪽 Traceback 생략)"] + tb_lines[k_:k_ + 2] + ["(FastAPI 안쪽 줄 생략)", tb_lines[-1]]
tb = sterm(984, eb.top + eb.h + 24, CW_, tl, 22, attrs=fade(4))
ta = cterm(96, ea.top + ea.h + 24, CW_, "e204", 0, 22, attrs=fade(1))
e204_bottom = max(ta.bottom, tb.bottom)
ta.stretch(e204_bottom - ta.top)
tb.stretch(e204_bottom - tb.top)
o.append(ta.html())
o.append(ta.box(2, 1, "204 No Content", RESP))
o.append(note(96, ta.bottom + 12, CW_, "상품은 삭제됐지만 안내 문장은 오지 않아요", OR, 24, fade(2)))
o.append(tb.html())
o.append(tb.box(4, len(tl) - 1, tl[-1], RED))
o.append(note(984, tb.bottom + 12, CW_, "저장하자마자 오류가 나서 서버가 시작되지 않아요", RED, 24, fade(4)))
room("e_204", max(ta.bottom, tb.bottom) + 60)
o.append(why("204에는 본문이 없어야 해서 delete_product에 return과 반환 타입을 적지 않아요.", 5))
W("e_204", o, "왼쪽 A는 삭제한 뒤에 안내 문장을 반환해요. 요청을 보내면 상품은 삭제되고 204가 오지만 본문은 비어 있어요. 상태 코드가 204이면 FastAPI가 반환값을 응답에 넣지 않기 때문이에요. 오른쪽 B는 반환 타입 -> Product를 적고 삭제한 상품을 반환하게 했어요. 이번에는 저장하자마자 AssertionError: Status code 204 must not have a response body가 나고 서버가 시작되지 않아요. 본문이 없어야 하는 204에 응답 본문의 타입을 적었기 때문이에요. 삭제한 상품을 응답으로 보내야 한다면 상태 코드를 200으로 바꾸면 되지만, 이번 강의에서는 2강에서 배운 204를 써요. 확인한 뒤에는 원래 코드로 되돌리고 저장하세요.")

o = [sec("e_405")] + head(P6, "상품이 삭제되지 않는 요청 두 가지")
t1 = cterm(96, 196, 1728, "errors", 6, 26, keep=headless)
o.append(t1.html())
o.append(t1.under(1, 0, "localhost:8000/products", REQ))
o.append(t1.box(1, 1, "405 Method Not Allowed", RED))
o.append(tag(t1.end(0) + 30, t1.y(0), "상품 번호가 없어요", lt(RED), 1, 26))
t2 = cterm(96, t1.bottom + 30, 1728, "errors", 7, 26, keep=headless, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(3, 1, "200 OK", RESP))
o.append(tag(t2.end(len(t2.lines) - 1) + 30, t2.y(len(t2.lines) - 1), "삭제되지 않고 조회만 돼요", lt(RESP), 3, 26))
o.append(card_note(96, t2.bottom + 40, 1728, 110,
                   p(f"font-size:28px;color:{INK};word-break:keep-all", f'<span style="font-weight:900;color:{CLI}">브라우저 주소창</span>에 주소를 넣으면 GET을 보내요. DELETE는 curl이나 /docs, fetch로 보내요'), attrs=rise(4)))
room("e_405", t2.bottom + 150)
W("e_405", o, "첫 번째는 상품 번호를 빠뜨리고 /products로 DELETE를 보낸 경우예요. 상품 전체를 삭제하는 함수는 만들지 않아서 405 Method Not Allowed가 와요. /products에는 POST도 있지만, 앞에서 PATCH를 보냈을 때와 같은 이유로 allow 헤더에는 GET만 나와요. 두 번째는 /products/4에 GET을 보낸 결과예요. 브라우저 주소창에 이 주소를 넣으면 GET 요청이 가기 때문에, 가위가 삭제되지 않고 조회만 돼요. 삭제하려면 curl -X DELETE나 /docs의 Try it out을 쓰고, 화면에서는 2강에서 본 fetch의 method에 DELETE를 적어요.")

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 상품 관리에 적용하기"

o = [sec("x_admin")] + head(P7, "관리자가 부탁한 세 가지를 요청으로 처리하기")
tc = cterm(96, 196, 1728, "admin", [0, 1, 2, 3], 22, keep=headless)
o.append(tc.html())
starts = [k for k, (kd, _) in enumerate(tc.lines) if kd == "cmd"]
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
W("x_admin", o, "3쪽에서 관리자가 부탁한 세 가지를 이번에는 요청으로 처리해요. POST로 지우개를 등록하면 5번이 되고, PUT으로 볼펜의 세 필드를 보내면 품절이 해제돼요. DELETE로 4번 가위를 삭제하면 204가 와요. 마지막으로 목록을 조회하면 스프링노트, 볼펜, 필통, 지우개가 있어요. main.py를 고쳐서 만든 3쪽의 목록과 같지만, 이번에는 코드를 고치거나 서버를 다시 시작하지 않았어요. 서버 터미널에는 201, 200, 204, 200이 차례로 남아요. 관리 화면을 만들면 버튼을 눌렀을 때 이 요청들을 보내면 돼요.")

o = [sec("x_order")] + head(P7, "삭제한 가위를 주문하면 400이 와요")
so, lo = block("end", "def create_order", n=6)
ed = Ed(96, 196, 1728, lo, fname="main.py", fs=28, start=so, lang="PY", folder="shop-api")
o.append(ed.html())
tc = cterm(96, ed.top + ed.h + 24, 1728, "admin", [4, 5], 28, attrs=fade(1))
o.append(tc.html())
o.append(tc.box(1, 1, '"status":"접수"', SRV))
o.append(tag(tc.end(1) + 30, tc.y(1), "품절을 해제한 볼펜은 주문돼요", lt(SRV), 1, 26))
o.append(ed.tint(2, ed.find("if product is None"), 2, RED, 0.25))
o.append(tc.box(2, 3, '"4번 상품은 없어요"', RED))
o.append(tag(tc.end(3) + 30, tc.y(3), "삭제한 가위는 400", lt(RED), 2, 26))
o.append(caption(tc.bottom + 30, "create_order는 6강 코드 그대로예요. 주문을 받을 때마다 products에서 상품을 찾아요", 3))
room("x_order", tc.bottom + 80)
W("x_order", o, "6강에서는 볼펜이 품절이라 주문하면 400이 왔어요. 앞에서 PUT으로 품절을 해제했으니 이제 볼펜 주문이 접수돼요. 반대로 삭제한 4번 가위를 주문하면 400과 '4번 상품은 없어요'가 와요. create_order는 6강에서 만든 코드 그대로예요. 주문을 받을 때마다 find_product로 products에서 상품을 찾기 때문에, 상품 API로 바꾼 내용이 다음 주문부터 바로 적용돼요.")

o = [sec("x_restart")] + head(P7, "서버를 다시 시작하면 상품 목록이 처음으로 돌아가요")
sv = saves("admin")[0]["server"]
ts = sterm(96, 196, 1180, [sv[0], "(5줄 생략)", sv[-2], sv[-1]], 22, title=SERVER + " · main.py 저장")
o.append(ts.html())
o.append(ts.box(None, 0, "Reloading...", OR))
o.append(f'<div{rise(3)} style="position:absolute;left:1320px;top:196px;width:504px;height:{ts.h}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}"></div>')
o.append(keys(3, 1352, 230, "Ctrl+C", 26))
o.append(p(f"position:absolute;left:1352px;top:310px;width:440px;font-size:25px;line-height:1.45;color:{INK};word-break:keep-all", "종료한 뒤 다시 실행해도 처음 상품 네 개만 나와요", fade(3)))
tc = cterm(96, ts.bottom + 24, 1728, "admin", 6, 22, attrs=fade(1))
o.append(tc.html())
o.append(tc.mark(2, 2, '"soldOut":true', RED, 0, 0.4))
o.append(tc.mark(2, 4, '"name":"가위"', RED, 0, 0.4))
o.append(tag(tc.end(4) + 30, tc.y(4), "지우개가 없고 가위가 다시 있어요", lt(RED), 2, 26))
yb = tc.bottom + 36
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{yb}px;width:800px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {SRV};padding:22px 30px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SRV}", "products = [ … ]  (서버 메모리)")
         + p(f"margin-top:12px;font-size:25px;line-height:1.45;color:{INK};word-break:keep-all", "서버를 다시 시작하면 main.py를 처음부터 실행해서 코드에 적힌 네 개만 남아요") + '</div>')
o.append(arrow(910, yb + 85, 1010, yb + 85, SRV, 4, 5, 18))
o.append(f'<div{rise(4)} style="position:absolute;left:1024px;top:{yb}px;width:800px;height:170px;box-sizing:border-box;border-radius:16px;background:#F0F7F2;border:3px dashed {SRV};padding:22px 30px">'
         + p(f"font-size:28px;font-weight:900;color:{SRV}", "8강 · PostgreSQL 테이블에 저장")
         + p(f"margin-top:12px;font-size:25px;line-height:1.45;color:{INK};word-break:keep-all", "Docker와 데이터베이스 7강에서 만든 my-pg의 shop_demo에 저장해서, 다시 시작해도 상품이 남아요") + '</div>')
room("x_restart", yb + 170, 1000)
W("x_restart", o, "상품을 바꾼 상태에서 main.py를 다시 저장했어요. fastapi dev가 서버를 다시 시작한 뒤 목록을 조회하면 지우개는 없고, 가위가 다시 있고, 볼펜은 품절로 나와요. products 리스트는 실행 중인 서버의 메모리에만 있어요. 서버를 다시 시작하면 main.py를 처음부터 실행하기 때문에 코드에 적힌 상품 네 개로 돌아가요. Ctrl+C로 종료한 뒤 uv run fastapi dev로 다시 실행해도 결과가 같아요. 이대로 쓰면 개발자가 코드를 고칠 때마다 관리자가 바꾼 내용이 사라져요. 8강에서는 Docker와 데이터베이스 7강에서 만든 my-pg 컨테이너의 shop_demo 데이터베이스에 상품을 저장해요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "오류와 해결 방법")
cols = [("메시지", 878), ("원인", 440), ("해결", 410)]
TRB = [("422 missing (PUT)", "PUT 본문에 name이나 price가 없어요", "세 필드를 모두 보내요"),
       ("422 greater_than", "price가 0 이하예요", "1 이상으로 보내요"),
       ("404 \"9번 상품은 없어요\"", "없는 번호를 수정하거나 삭제했어요", "GET /products로 번호를 확인해요"),
       ("405 Method Not Allowed", "PATCH나 번호 없는 DELETE를 보냈어요", "/docs에서 주소와 메서드를 확인해요"),
       ("500 + 'ProductIn' object does not support item assignment", "모델에 [\"id\"]로 값을 넣었어요", "body.model_dump()로 먼저 바꿔요"),
       ("AssertionError: Status code 204 must not have a response body", "204를 보내는 함수에 반환 타입을 적었어요", "-> Product와 return을 지워요"),
       ("id가 같은 상품이 두 개예요", "len(products) + 1로 번호를 붙였어요", "next_product_id()로 바꿔요"),
       ("서버를 다시 시작하니 상품이 처음으로 돌아갔어요", "상품이 서버 메모리에만 있어요", "8강에서 PostgreSQL에 저장해요")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 86, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "422는 본문이 ProductIn과 맞지 않을 때, 404는 상품 번호가 없을 때, 405는 그 주소에 없는 메서드를 보냈을 때 나와요. 500과 AssertionError는 서버 코드를 고쳐야 해결돼요. 아래 두 줄은 오류 메시지가 나오지 않으니, 목록을 조회해 상품과 번호를 직접 확인해야 해요.")

o = [sec("recap")] + head(PW, "완성한 상품 API 다섯 개")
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
         + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "8강에서는 상품을 PostgreSQL 테이블에 저장해서 서버를 다시 시작해도 남게 해요.")
         + p(f"font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", "관리자만 상품을 바꾸게 하는 로그인은 13강에서 추가해요.") + '</div></div>')
W("recap", o, "상품 API는 모두 다섯 개예요. 회색으로 표시한 조회 두 개는 3강과 4강에서 만들고 6강에서 고쳤어요. 이번에는 등록, 수정, 삭제를 추가했고 성공하면 각각 201, 200, 204를 보내요. 없는 상품 번호에는 404, ProductIn과 맞지 않는 본문에는 422를 보내요. 본문이 없는 GET과 DELETE에서는 maxPrice나 product_id 자리에 글자를 넣었을 때 422가 와요. 4강에서 본 것과 같아요. 8강에서는 상품을 PostgreSQL 테이블에 저장해서 서버를 다시 시작해도 남게 하고, 관리자만 상품을 바꾸게 하는 로그인은 13강에서 추가해요.")

o = [sec("code_sum", bg="#FFFFFF")] + head("한 장 요약", "이번 강의에서 main.py에 추가한 코드")
e1 = PyEd(96, 196, 720, "end", "class ProductIn(BaseModel):", fs=24)
o.append(e1.html())
e2 = PyEd(96, e1.top + e1.h + 24, 720, "end", "def next_product_id() -> int:", fs=24)
o.append(e2.html())
s0 = next(k for k, l in enumerate(code_of("end")) if l.startswith('@app.post("/products"')) + 1
s1_ = next(k for k, l in enumerate(code_of("end")) if l.startswith('@app.get("/orders")'))
e3 = Ed(864, 196, 960, code_of("end")[s0 - 1:s1_ - 2], fname="main.py", fs=19, start=s0, lang="PY", folder="shop-api")
o.append(e3.html())
room("code_sum", max(e2.top + e2.h, e3.top + e3.h), 1040)
o.append(tag(96, e2.top + e2.h + 40, "ProductIn: 요청 본문의 필드", MIN, None, 24, lead=False))
o.append(tag(96, e2.top + e2.h + 80, "next_product_id: 가장 큰 번호 + 1", MID, None, 24, lead=False))
W("code_sum", o, "왼쪽 위는 요청 본문을 받는 ProductIn, 아래는 새 번호를 정하는 next_product_id예요. 오른쪽에는 세 경로 함수가 있어요. POST는 model_dump로 만든 딕셔너리에 번호를 붙여 리스트에 추가하고, PUT은 찾은 상품을 update로 덮어쓰고, DELETE는 상품을 삭제하고 204를 보내요. 8강은 이 코드에서 시작해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "상품 API가 필요한 이유", "why", "crud"), ("PaperPlane", REQ, "POST로 상품 등록하기", "models", "extra_id"),
         ("Settings", OR, "PUT으로 상품 수정하기", "put_code", "patch_405"), ("Activity", RED, "DELETE로 상품 삭제하기", "delete_code", "next_id"),
         ("Link", SRV, "완성한 API 확인하기", "pattern", "docs"), ("Warning", RED, "자주 나는 오류", "e_price", "e_405"),
         ("Star", TEAL, "상품 관리에 적용하기", "x_admin", "x_restart")]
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
t.append(f'<p style="position:absolute;left:980px;top:{210 + 3 * 150 + 30}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("code_sum", 0)}쪽에는 오류와 해결 방법, 완성한 API, 추가한 코드가 있어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 관리자의 부탁을 받아 main.py를 직접 고쳐 보고, CRUD와 HTTP 메서드의 관계를 정리해요. 2파트에서는 ProductIn 모델과 POST /products를 만들어요. 3파트에서는 PUT으로 상품을 수정하고, 만들지 않은 PATCH를 보냈을 때의 응답도 확인해요. 4파트에서는 DELETE로 상품을 삭제하고, 삭제한 뒤에 번호가 겹치는 문제를 고쳐요. 5파트에서는 조회, 수정, 삭제 함수에 똑같이 들어가는 코드와 /docs를 확인하고, 6파트에서는 자주 나는 오류를 다뤄요. 7파트에서는 1파트의 부탁을 API로 다시 처리한 다음, 서버를 다시 시작했을 때 상품이 남는지 확인해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "상품 CRUD와 REST", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
