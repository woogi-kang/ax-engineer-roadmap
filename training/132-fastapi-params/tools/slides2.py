# Slides of FastAPI 4강, part 5 to the cheatsheet, then the toc and deck.json. Run through gen.py after slides.py.

QN = lno("s132", '@app.get("/products")')      # 18 in the end code

# =====================================================================================================================
# Part 5: the query parameter
# =====================================================================================================================
P5 = "5. 쿼리 매개변수"

o = [sec("query_code")] + head(P5, "주소에 없는 매개변수는 쿼리에서 찾아요")
eq = ed(96, 196, 1180, "s132", QN, PATHN + 1, 32)
o.append(eq.html())
o.append(eq.under(1, 0, '"/products"', QRYC))
o.append(T(eq.left + eq.w + 24, eq.cy(0), "이 주소에는 maxPrice가 없어요", QRYC, 1, 26))
o.append(eq.boxw(1, 1, "maxPrice", QRYC))
o.append(T(eq.left + eq.w + 24, eq.cy(1), "그래서 쿼리에서 찾아요", QRYC, 1, 26))
o.append(eq.under(2, 1, "int | None", HINT))
o.append(eq.under(3, 1, "= None", HINT))
cy_ = eq.top + eq.h + 70
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{cy_}px;width:820px;height:92px;box-sizing:border-box;padding:0 26px;border-radius:14px;background:#FFFFFF;border:3px solid {HINT};display:flex;align-items:center;gap:18px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{HINT};white-space:nowrap", "int | None") + p(f"font-size:26px;color:{INK};white-space:nowrap", "정수이거나 None (1강의 X | None)") + '</div>')
o.append(f'<div{rise(3)} style="position:absolute;left:956px;top:{cy_}px;width:868px;height:92px;box-sizing:border-box;padding:0 26px;border-radius:14px;background:#FFFFFF;border:3px solid {HINT};display:flex;align-items:center;gap:18px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{HINT};white-space:nowrap", "= None") + p(f"font-size:26px;color:{INK};white-space:nowrap", "기본값이 있어서 생략해도 돼요") + '</div>')
o.append(eq.tint(4, 7, 2, PATHC, 0.16))
o.append(T(eq.left + eq.w + 24, eq.cy(7), "주소에 있는 이름은 경로에서 찾아요", PATHC, 4, 26))
o.append(why("조건이 필요할 때만 ? 뒤에 붙이면 되고, /products 주소는 바꾸지 않아도 돼요.", 5))
W("query_code", o, "상품 목록 함수에 매개변수 maxPrice를 추가했어요. 데코레이터의 주소는 3강과 같은 /products이고 중괄호가 없어요. FastAPI는 매개변수 이름이 주소에 있으면 경로에서, 없으면 물음표 뒤의 쿼리에서 값을 찾아요. 그래서 maxPrice는 쿼리에서, 아래 함수의 product_id는 경로에서 꺼내요. int | None은 1강에서 본 타입 힌트로, 정수이거나 None이라는 뜻이에요. 뒤의 = None은 파이썬 프로그래밍 9강에서 배운 기본값이고, 기본값이 있으면 요청에서 maxPrice를 생략해도 돼요. 파이썬에서는 보통 max_price처럼 적지만, 매개변수 이름이 쿼리 이름과 같아야 해서 2강의 연습 서버가 받던 maxPrice를 그대로 썼어요.")

o = [sec("query_none")] + head(P5, "쿼리를 생략하면 None, 보내면 정수가 들어와요")
en = ed(96, 196, 1728, "s132", QN, QN + 4, 34)
o.append(en.html())
o.append(en.lsp(1, 2, 2, QRYC))
o.append(en.lsp(2, 4, 1, QRYC))
o.append(lspot_off(3))
tl = cterm(96, en.top + en.h + 76, 840, "query", "curl localhost:8000/products", 22, attrs=fade(1))
trr = cterm(984, en.top + en.h + 76, 840, "query", 'curl "localhost:8000/products?maxPrice=5000"', 22, attrs=fade(2))
o.append(tl.html())
o.append(trr.html())
o.append(label(96 + 420, en.top + en.h + 40, "maxPrice = None → 4개", QRYC, 1, 26))
o.append(label(984 + 420, en.top + en.h + 40, "maxPrice = 5000 → 3개", QRYC, 2, 26))
o.append(en.boxw(3, 2, "is None", QRYC))
o.append(why("is None으로 비교하면 쿼리를 생략했을 때와 0을 보냈을 때를 구분해요.", 3))
W("query_none", o, "쿼리 없이 /products를 요청하면 maxPrice에 기본값 None이 들어가요. 그러면 if maxPrice is None이 True라서 3강과 똑같이 상품 네 개를 모두 보내요. ?maxPrice=5000을 붙이면 FastAPI가 문자열 5000을 정수로 바꿔 maxPrice에 넣고, 마지막 줄에서 5,000원 이하인 상품 세 개만 골라요. is None은 값이 None인지 확인하는 문법이에요. if not maxPrice로 적으면 0을 보냈을 때 결과가 틀려요. 파이썬 프로그래밍 6강에서 배운 것처럼 if는 0도 False로 보기 때문이에요. 실제로 if not maxPrice로 바꾸고 ?maxPrice=0을 보냈더니 상품 네 개가 모두 왔고, is None으로 적은 코드에서는 빈 목록이 왔어요. 0원 이하인 상품은 없으니 빈 목록이 맞아요.")

o = [sec("query_filter")] + head(P5, "maxPrice 이하인 상품만 새 목록에 담기")
CODEQ = code_lines("s132")[QN + 3].strip()
fsq = 40
qx = 96 + 40
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;height:96px;box-sizing:border-box;padding:0 40px;border-radius:14px;background:{ED_BG};display:flex;align-items:center">'
         + p(f"font-family:{MONO};font-size:{fsq}px;white-space:pre", py_line(CODEQ)) + '</div>')
for k, (part, txt, c) in enumerate([("[p", "목록에 넣을 값", GRAY), ("for p in products", "하나씩 꺼내기", GRAY), ('if p["price"] <= maxPrice', "조건에 맞는 것만", QRYC)]):
    i = CODEQ.index(part)
    x1 = qx + tw(CODEQ[:i], fsq) + (tw("[", fsq) if part == "[p" else 0)
    w_ = tw(part[1:] if part == "[p" else part, fsq)
    o.append(underline(1 + (k == 2), x1, x1 + w_, 286, c if c != GRAY else "#9AA3B2", 4))
    o.append(p(f"position:absolute;left:{x1 + w_ / 2 - 160:.0f}px;top:306px;width:320px;text-align:center;font-size:24px;font-weight:700;color:{c}", txt, fade(1 + (k == 2))))
MP = [("스프링노트", 4500), ("볼펜", 5000), ("필통", 5500), ("가위", 4800)]
for k, (nm, pr) in enumerate(MP):
    ok = pr <= 5000
    x = 96 + k * 440
    col = GR if ok else GRAY
    o.append(f'<div{rise(3)}{DELAY(k * 140)} style="position:absolute;left:{x}px;top:380px;width:408px;height:230px;box-sizing:border-box;padding:22px 28px;border-radius:16px;background:{"#FFFFFF" if ok else "#ECEAE4"};border:3px solid {col};display:flex;flex-direction:column;gap:10px">'
             + p(f"font-size:30px;font-weight:900;color:{INK if ok else GRAY}", nm)
             + p(f"font-family:{MONO};font-size:28px;color:{QRYC if ok else GRAY};white-space:nowrap", f"{pr} &lt;= 5000")
             + p(f"font-size:28px;font-weight:900;color:{col}", "포함" if ok else "제외") + '</div>')
t45 = cterm(96, 660, 1728, "query", 'curl "localhost:8000/products?maxPrice=4500"', 26, attrs=fade(4))
o.append(t45.html())
o.append(t45.under(4, 0, "4500", QRYC))
o.append(T(t45.end(1) + 30, t45.y(1), "4,500원도 포함돼요. <=는 이하예요", lt(QRYC), 4, 26))
o.append(why("빈 목록을 만들고 append를 반복하는 코드 없이, 고른 목록을 바로 return해요.", 5))
W("query_filter", o, "마지막 줄은 파이썬 프로그래밍 12강에서 배운 리스트 컴프리헨션이에요. products에서 상품을 하나씩 꺼내 가격이 maxPrice 이하인 것만 새 리스트에 넣어요. maxPrice가 5000이면 4,500원 스프링노트, 5,000원 볼펜, 4,800원 가위가 들어가고 5,500원 필통은 빠져요. 볼펜은 품절이지만 가격만 비교하기 때문에 결과에 들어가요. 4500을 보내면 스프링노트 하나만 와요. <=는 작거나 같다는 뜻이라 4,500원도 조건에 맞아요. 카드는 비교 과정을 그린 그림이고 아래 터미널은 실제 응답이에요.")

o = [sec("query_req")] + head(P5, "기본값이 없는 쿼리를 빠뜨리면 422가 와요")
a = lno("required", '@app.get("/products")')
er = ed(96, 196, 1100, "required", a, a + 2, 30)
o.append(er.html())
o.append(er.under(1, 1, "maxPrice: int", RED))
o.append(T(er.left + 24, er.top + er.h + 34, "= None을 지워서 maxPrice를 꼭 보내야 해요", RED, 1, 26, lead=False))
tq = cterm(96, er.top + er.h + 80, 1100, "required", "curl -i localhost:8000/products", 24)
o.append(tq.html())
o.append(tq.box(2, 1, "422 Unprocessable Content", RED))
ib = tq.find('"type":"missing"')
o.append(tq.box(3, ib, '"type":"missing"', RED))
o.append(tq.box(3, tq.find('"query","maxPrice"'), '["query","maxPrice"]', RED))
o.append(tq.box(3, tq.find('"Field required"'), '"Field required"', RED))
cols = [("적는 방법", 290), ("쿼리를 생략하면", 294)]
RQ = [[C("maxPrice: int", INK), "422 missing"], [C("= None", HINT) + " 추가", "None이 들어가요"], [C("= 5000", HINT) + " 추가", "5000이 들어가요"]]
o.append(table(1240, 196, 584, cols, RQ, 24, 92, attrs=STAGGER(4, 120), colors={(0, 1): RED}))
o.append(note(1240, 196 + 80 + 3 * 92 + 30, 584, "기본값이 있으면 생략할 수 있고, 없으면 꼭 보내야 해요. 파이썬 프로그래밍 9강의 기본값과 규칙이 같아요.", INK, 26, fade(5)))
W("query_req", o, "maxPrice에서 기본값 = None을 지우고 저장한 다음 쿼리 없이 /products를 요청했어요. 422가 오고 type은 missing, loc은 query의 maxPrice예요. 꼭 있어야 할 maxPrice가 쿼리에서 빠졌다는 뜻이고, 보낸 값이 없어서 input은 null이에요. ?maxPrice=5000을 붙이면 상품 세 개가 와요. 기본값이 있으면 생략할 수 있고 없으면 꼭 넣어야 한다는 규칙은 파이썬 함수와 같아요. 다만 파이썬 함수에서 값을 빠뜨리면 TypeError가 나고, FastAPI에서는 요청을 보낸 쪽에 422로 알려 줘요. 표의 = 5000은 실행하지 않고 같은 규칙에 따라 적은 예예요. 확인을 마치면 = None을 다시 붙이세요.")

o = [sec("query_abc")] + head(P5, "?maxPrice=abc: 2강 서버는 400, 우리 서버는 422")
r2a = R2["scenes"]["read"][6]
rows2 = [("cmd", r2a["cmd"])] + kinds(clean(r2a["out"]).rstrip("\n"))
t2_ = Term(96, 196, 1728, rows2, fit(rows2, 1728, 23), "터미널 · 2강 연습 서버(shop_server.py)")
o.append(t2_.html())
o.append(t2_.box(1, 1, "400 Bad Request", OR))
o.append(T(t2_.end(len(rows2) - 1) + 30, t2_.y(len(rows2) - 1), "서버 코드에 직접 적은 오류 문장", lt(OR), 1, 24))
tq = cterm(96, t2_.top + t2_.h + 30, 1728, "query", 'curl -i "localhost:8000/products?maxPrice=abc"', 23, attrs=fade(2))
o.append(tq.html())
o.append(tq.box(2, 1, "422 Unprocessable Content", RED))
il = tq.find('"loc":["query","maxPrice"]')
o.append(tq.box(3, il, '"loc":["query","maxPrice"]', RED))
o.append(T(tq.end(il) + 30, tq.y(il), "query: 쿼리에서 꺼낸 값", lt(RED), 3, 24))
W("query_abc", o, "2강의 연습 서버에 ?maxPrice=abc를 보내면 400 Bad Request와 함께 maxPrice는 숫자로 적어 주세요라는 문장이 왔어요. 연습 서버에는 숫자로 바꾸는 코드와 오류 문장이 직접 적혀 있어요. 우리 서버에는 그런 코드가 없지만 FastAPI가 int | None이라는 타입 힌트를 보고 422로 응답했어요. 4파트에서는 loc의 첫 번째 값이 path였고 이번에는 query예요. 이 값을 보면 경로와 쿼리 가운데 어느 쪽을 고쳐야 하는지 알 수 있어요. 위 터미널은 2강 슬라이드를 만들 때 실행한 결과예요.")

# =====================================================================================================================
# Part 6: path or query, and /docs
# =====================================================================================================================
P6 = "6. 경로와 쿼리 구분하기"

o = [sec("pvq")] + head(P6, "하나를 가리키면 경로, 목록을 거르면 쿼리")
cols = [("", 300), ("경로 매개변수", 714), ("쿼리 매개변수", 714)]
PQ = [("주소", C("/products/3", PATHC), C("/products?maxPrice=5000", QRYC)),
      ("데코레이터", C('"/products/{product_id}"', PATHC), C('"/products"', QRYC) + " (maxPrice는 적지 않아요)"),
      ("함수", C("product_id: int", PATHC), C("maxPrice: int | None = None", QRYC)),
      ("생략하면", "목록 주소가 되어 다른 함수가 처리해요", "기본값이 들어가요. 기본값이 없으면 422가 와요"),
      ("쓰는 때", "하나를 가리킬 때 (3번 상품, 7번 주문)", "목록을 거르거나 정렬할 때 (5,000원 이하)")]
o.append(table(96, 200, 1728, cols, [list(r) for r in PQ], 27, 108, attrs=STAGGER(1, 110)))
o.append(caption(880, "2강의 REST 주소와 같은 규칙이에요. 주문 하나는 /orders/7, 목록의 조건은 ? 뒤에 적어요", 2, SUB, 28))
W("pvq", o, "경로 매개변수는 데코레이터의 주소에 중괄호로 이름을 적고, 3번 상품이나 7번 주문처럼 하나를 가리킬 때 써요. 2강에서 주문 하나의 주소를 /orders/7로 정한 것과 같아요. 쿼리 매개변수는 함수에만 적고, 목록을 거르거나 정렬하는 조건에 써요. 기본값이 있는 쿼리는 생략해도 함수가 실행돼요. 반면 /products/3에서 3을 빼면 상품 목록의 주소가 되어 read_products 함수가 처리해요.")

# /docs, reconstructed from openapi.json
o = [sec("docs")] + head(P6, "/docs에 매개변수 입력란이 생겼어요")
API = RES["openapi"]
pm = API["paths"]["/products"]["get"]["parameters"][0]
pp = API["paths"]["/products/{product_id}"]["get"]["parameters"][0]
SW_BLUE, SW_BG = "#61AFFE", "#EBF3FB"


def sw_op(y, path, summary, params, order, open_=True):
    rows = []
    hh = 56
    head_ = (f'<div style="height:{hh}px;display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 18px;border-bottom:{"2px solid " + SW_BLUE if open_ else "none"}">'
             + p(f"width:96px;height:40px;border-radius:6px;background:{SW_BLUE};text-align:center;font-family:{SANS};font-size:22px;line-height:40px;font-weight:700;color:#FFFFFF", "GET")
             + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:#3B4151;white-space:nowrap", e(path)) + p(f"font-family:{SANS};font-size:22px;color:#3B4151", e(summary)) + '</div>')
    body = ""
    h = hh
    if open_:
        body += (f'<div style="height:44px;display:flex;align-items:center;padding:0 22px;background:#FFFFFFCC;border-bottom:1px solid #D9DEE5">'
                 + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:#3B4151", "Parameters") + '</div>')
        body += (f'<div style="height:38px;display:flex;flex-direction:row;align-items:center;padding:0 22px;border-bottom:1px solid #D9DEE5">'
                 + p(f"width:340px;font-family:{SANS};font-size:19px;font-weight:700;color:#3B4151", "Name") + p(f"font-family:{SANS};font-size:19px;font-weight:700;color:#3B4151", "Description") + '</div>')
        for nm, req, typ, where in params:
            body += (f'<div style="height:108px;display:flex;flex-direction:row;align-items:center;padding:0 22px">'
                     + f'<div style="width:340px;display:flex;flex-direction:column;gap:2px">'
                     + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:#3B4151;white-space:nowrap", e(nm) + (f'<span style="color:#F93E3E"> *</span><span style="font-size:16px;color:#F93E3E"> required</span>' if req else ""))
                     + p(f"font-family:{MONO};font-size:19px;color:#3B4151;white-space:nowrap", e(typ))
                     + p(f"font-family:{MONO};font-size:19px;font-style:italic;color:#909090;white-space:nowrap", e(f"({where})")) + '</div>'
                     + p(f"height:40px;width:300px;box-sizing:border-box;border:1px solid #D9DEE5;border-radius:4px;background:#FFFFFF;font-family:{SANS};font-size:19px;line-height:38px;padding-left:12px;color:#B0B0B0", e(nm)) + '</div>')
        h = hh + 44 + 38 + 108 * len(params)
    return (f'<div{rise(order) if order else ""} style="position:absolute;left:136px;top:{y}px;width:1648px;height:{h}px;box-sizing:border-box;border:2px solid {SW_BLUE};border-radius:8px;background:{SW_BG};overflow:hidden">'
            + head_ + body + '</div>'), h


typ_m = "{0} | ({0} | {1})".format(*(x["type"] for x in pm["schema"]["anyOf"]))      # what Swagger UI prints for int | None
typ_p = pp["schema"]["type"]
y0 = 196 + 56 + 92
br = [f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:754px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
      f'<div style="height:56px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
      + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
      + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043", "localhost:8000/docs") + '</div>'
      + f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 40px">'
      + p(f"font-family:{SANS};font-size:40px;font-weight:700;color:#3B4151", e(API["info"]["title"]))
      + p(f"padding:2px 10px;border-radius:30px;background:#7D8492;font-family:{SANS};font-size:17px;color:#FFFFFF", e(API["info"]["version"]))
      + p(f"padding:2px 10px;border-radius:30px;background:#89BF04;font-family:{SANS};font-size:17px;color:#FFFFFF", "OAS " + e(API["openapi"][:3])) + '</div></div>']
o += br
h1_, hA = sw_op(y0, "/", "Home", [], None, False)
o.append(h1_)
op2, hB = sw_op(y0 + hA + 14, "/products", "Read Products", [(pm["name"], pm["required"], typ_m, pm["in"])], 1)
o.append(op2)
op3, hC = sw_op(y0 + hA + 14 + hB + 14, "/products/{product_id}", "Read Product", [(pp["name"], pp["required"], typ_p, pp["in"])], 2)
o.append(op3)
ybB = y0 + hA + 14 + 56 + 44 + 38
ybC = y0 + hA + 14 + hB + 14 + 56 + 44 + 38
o.append(T(860, ybB + 54, "(query): 쿼리로 받고, 별표가 없어서 비워도 돼요", QRYC, 1, 26))
o.append(T(860, ybC + 54, "(path): 경로로 받고, * required라서 꼭 입력해요", PATHC, 2, 26))
o.append(p(f"position:absolute;left:96px;top:970px;width:1728px;font-size:24px;color:{GRAY}", "실제 /openapi.json의 parameters를 Swagger UI 모양으로 다시 그린 그림이에요", fade(3)))
W("docs", o, "매개변수를 추가한 뒤 3강에서 본 /docs를 새로 고치면 입력란이 생겨요. GET /products에는 maxPrice 입력란이 있고 아래에 (query)라고 적혀 있어요. 별표가 없으니 비워 둬도 돼요. GET /products/{product_id}의 product_id에는 (path)와 빨간 별표, required가 붙어 있어서 꼭 입력해야 해요. 타입 힌트 int는 integer로 표시돼요. Try it out을 누르면 값을 입력해서 요청을 보낼 수 있어요. maxPrice의 integer | (integer | null)은 Swagger UI가 int | None을 표시하는 방식이고, 정수이거나 값이 없다는 뜻이에요. 서버가 보낸 /openapi.json의 내용으로 다시 그린 그림이라 실제 화면과 글꼴, 간격이 조금 달라요.")

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================
P7 = "7. 자주 나는 오류와 함정"

o = [sec("e_name")] + head(P7, "{id}와 product_id, 이름이 다르면 422가 와요")
a = lno("mismatch", '@app.get("/products/{id}")')
em = ed(96, 196, 1100, "mismatch", a, a + 1, 34)
o.append(em.html())
o.append(em.boxw(1, 0, "{id}", RED))
o.append(em.boxw(1, 1, "product_id", RED))
o.append(T(em.end(0) + 30, em.cy(0), "이름이 달라요", lt(RED), 1, 28))
tm = cterm(96, em.top + em.h + 36, 1100, "mismatch", "curl -i localhost:8000/products/3", 26)
o.append(tm.html())
o.append(tm.box(2, 1, "422 Unprocessable Content", RED))
il = tm.find('"loc":["query","product_id"]')
o.append(tm.box(2, il, '"loc":["query","product_id"]', RED))
pmm = RES["openapi_mismatch"]["paths"]["/products/{id}"]["get"]["parameters"][0]
o.append(f'<div{rise(3)} style="position:absolute;left:1240px;top:196px;width:584px;box-sizing:border-box;padding:22px 26px;border-radius:16px;background:#FFFFFF;border:3px solid {RED};display:flex;flex-direction:column;gap:8px">'
         + p(f"font-size:24px;font-weight:700;color:{SUB}", "openapi.json에 적힌 product_id")
         + "".join(p(f"font-family:{MONO};font-size:26px;color:{RED if k == 'in' else INK};white-space:nowrap", e(f'"{k}": {json.dumps(pmm[k])}')) for k in ("name", "in", "required")) + '</div>')
tf = cterm(1240, 470, 584, "mismatch", "curl localhost:8000/products/3", 22, "터미널 · 이름을 맞춘 뒤", fade(4), nth=1, min_fs=17)
o.append(tf.html())
o.append(p(f"position:absolute;left:1240px;top:{470 + tf.h + 20}px;width:584px;font-size:26px;line-height:1.5;font-weight:700;color:{GR}", "{product_id}로 고치면 필통이 와요", fade(4)))
W("e_name", o, "데코레이터에는 {id}, 매개변수에는 product_id로 이름을 다르게 적었어요. 서버는 오류 없이 시작되지만 /products/3을 요청하면 422가 와요. loc을 보면 query의 product_id가 빠졌다고 나와요. 주소에 product_id라는 이름이 없으니 FastAPI가 쿼리 매개변수로 보고 ?product_id=를 찾은 거예요. 경로에서 꺼낸 3은 받을 매개변수가 없어서 쓰이지 않았어요. openapi.json에도 product_id의 위치가 query로 적혀 있고, 실제로 ?product_id=3을 붙이면 필통이 와요. 데코레이터를 {product_id}로 고치면 경로의 3을 그대로 받아요. 경로 매개변수를 적었는데 loc에 query가 나오면 두 이름이 같은지 확인하세요.")

o = [sec("e_case")] + head(P7, "소문자 maxprice로 보내면 조건이 무시돼요")
tl = cterm(96, 196, 840, "query", 'curl "localhost:8000/products?maxprice=5000"', 26, "터미널 · 소문자 maxprice")
trr = cterm(984, 196, 840, "query", 'curl "localhost:8000/products?maxPrice=5000"', 26, "터미널 · 대문자 P maxPrice", fade(3))
o.append(tl.html())
o.append(trr.html())
o.append(tl.box(1, 0, "maxprice", RED))
o.append(tl.mark(2, tl.find("필통"), '"name":"필통"', RED, 0, 0.35))
o.append(T(96, max(tl.top + tl.h, trr.top + trr.h) + 40, "상태 코드는 200이에요. 모르는 이름 maxprice는 무시하고, maxPrice에는 기본값 None이 들어가요", RED, 2, 26, lead=False))
o.append(trr.box(3, 0, "maxPrice", GR))
ts = sterm(96, max(tl.top + tl.h, trr.top + trr.h) + 100, 1728, step("query", 'curl "localhost:8000/products?maxprice=5000"')["server"] + step("query", 'curl "localhost:8000/products?maxPrice=5000"')["server"], 28, attrs=fade(4))
o.append(ts.html())
W("e_case", o, "쿼리 이름을 소문자 maxprice로 보냈더니 5,000원 이하만 와야 하는데 5,500원 필통까지 네 개가 모두 왔어요. 쿼리 이름은 대소문자를 구분해요. FastAPI는 함수가 받지 않는 maxprice를 무시하고, maxPrice는 오지 않았다고 보고 기본값 None을 넣어요. 그래서 상태 코드도 200이에요. 오른쪽처럼 P를 대문자로 적으면 세 개만 와요. 조건을 붙였는데 목록이 줄지 않으면 쿼리 이름의 철자와 대소문자를 먼저 확인하세요.")

o = [sec("e_slash")] + head(P7, "주소 끝에 /를 붙이면 307이 와요")
t1 = cterm(96, 196, 1728, "query", "curl localhost:8000/products/", 26)
t1.lines.append(("dim", "(출력 없음)"))
t1.h = int(52 + 16 + len(t1.lines) * t1.fs * t1.lh + 18)
o.append(t1.html())
t2 = cterm(96, t1.top + t1.h + 26, 1728, "query", "curl -i localhost:8000/products/", 26, attrs=fade(1))
o.append(t2.html())
o.append(t2.box(1, 1, "307 Temporary Redirect", OR))
o.append(t2.box(2, t2.find("location"), "location: http://localhost:8000/products", OR))
o.append(T(t2.end(t2.find("location")) + 30, t2.y(t2.find("location")), "끝에 /가 없는 주소로 다시 요청하라는 뜻이에요", lt(OR), 2, 26))
t3 = cterm(96, t2.top + t2.h + 26, 1728, "query", "curl -L localhost:8000/products/", 22, attrs=fade(3))
o.append(t3.html())
o.append(t3.under(3, 0, "-L", GR))
o.append(T(t3.xs(0, t3.lines[0][1]) + 40, t3.y(0), "-L: location의 주소로 다시 요청해요", lt(GR), 3, 24))
o.append(why("데코레이터에 적은 주소 그대로 요청하면, 307을 거치지 않고 한 번에 응답을 받아요.", 4))
W("e_slash", o, "끝에 슬래시를 붙여 /products/를 요청하면 아무것도 출력되지 않아요. -i를 붙여 보면 307 Temporary Redirect예요. 2강에서 본 3xx처럼 다른 주소로 다시 요청하라는 뜻이고, location 헤더에 끝의 슬래시를 뺀 /products가 적혀 있어요. curl은 그 주소로 다시 요청하지 않아서 출력이 비어 있어요. -L을 붙이면 location의 주소로 다시 요청해서 목록을 받아요. 브라우저와 fetch는 자동으로 다시 요청하지만 요청을 두 번 보내게 되니, 처음부터 데코레이터에 적은 주소로 요청하세요.")

o = [sec("e_zsh")] + head(P7, "zsh에서는 ?가 든 주소를 큰따옴표로 감싸요")
ZR = SC["zsh"]["rows"]
zrows = [("cmd", ZR[0]["cmd"]), ("err", ZR[0]["out"]), ("cmd", ZR[1]["cmd"])] + out_rows(ZR[1]["out"], 1728, 32)
tz = Term(96, 196, 1728, zrows, fit(zrows, 1728, 32), "터미널 · Mac(zsh)")
o.append(tz.html())
o.append(tz.box(1, 1, "zsh: no matches found", RED))
o.append(T(tz.end(1) + 30, tz.y(1), "zsh가 curl을 실행하지 않았어요", lt(RED), 1, 24))
o.append(tz.under(2, 2, '"localhost:8000/products?maxPrice=5000"', GR))
ts = sterm(96, tz.top + tz.h + 40, 1728, SC["zsh"]["server"], 32, attrs=fade(3))
o.append(ts.html())
o.append(T(96, ts.top + ts.h + 40, "서버에는 큰따옴표로 감싼 요청만 도착했어요", GR, 3, 26, lead=False))
W("e_zsh", o, "2강에서 본 오류가 우리 서버에 요청할 때도 나와요. Mac의 기본 셸인 zsh는 물음표를 파일 이름을 찾는 패턴으로 해석해요. 따옴표 없이 입력하면 맞는 파일이 없어서 no matches found를 출력하고 curl은 실행하지 않아요. 그래서 서버 터미널에는 첫 번째 명령의 기록이 없어요. 주소를 큰따옴표로 감싸면 요청이 서버까지 도착해요. Windows의 Git Bash에서는 따옴표가 없어도 되지만, Mac을 쓰는 팀원도 같은 명령을 쓸 수 있게 감싸서 적어요. 터미널 화면은 zsh 5.9에서 실행한 결과예요.")

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실무 예제"

o = [sec("x_cheap")] + head(P8, "2강의 curl 명령으로 5,000원 이하 상품 받기")
r5 = R2["scenes"]["read"][5]
rows2 = [("cmd", r5["cmd"])] + kinds(clean(r5["out"]).rstrip("\n"))
t2_ = Term(96, 196, 1728, rows2, fit(rows2, 1728, 28), "터미널 · 2강 연습 서버(shop_server.py)")
o.append(t2_.html())
tq = cterm(96, t2_.top + t2_.h + 30, 1728, "query", 'curl "localhost:8000/products?maxPrice=5000"', 28, "터미널 · 4강 우리 서버(FastAPI)", fade(1))
o.append(tq.html())
for k, nm in enumerate(("스프링노트", "볼펜", "가위")):
    o.append(t2_.mark(2, t2_.find(nm), nm, SRV, 0, 0.3))
    o.append(tq.mark(2, tq.find(nm), nm, SRV, 0, 0.3))
o.append(T(96, tq.top + tq.h + 40, "상품 세 개가 똑같이 와요. 연습 서버는 상품마다 줄을 바꾸고, FastAPI는 한 줄로 보내요", INK, 3, 26, lead=False))
W("x_cheap", o, "쇼핑몰 앱에서 5,000원 이하 상품만 모아 보여 줄 때 쓰는 요청이에요. 2강에서 연습 서버에 보낸 curl 명령을 한 글자도 바꾸지 않고 우리 서버에 보냈어요. 주소와 쿼리 이름이 같아서 스프링노트, 볼펜, 가위가 똑같이 와요. 연습 서버는 읽기 쉽게 상품마다 줄을 바꿔 보내고 FastAPI는 공백 없이 한 줄로 보내지만, JSON으로 읽으면 같은 값이에요. 위 터미널은 2강 슬라이드를 만들 때 실행한 결과예요.")

o = [sec("x_one")] + head(P8, "2강의 요청 다섯 개를 두 서버에 보낸 결과")


def status_of(out):
    m = re.search(r"HTTP/1\.1 (\d{3})", clean(out))
    return m.group(1) if m else None


def log_status(lines):
    for l in lines:
        m = re.search(r'" (\d{3})', l)
        if m:
            return m.group(1)


R2R = R2["scenes"]["read"]
ours = {r["cmd"]: r for r in SC["query"] if "cmd" in r}
CMP = [("curl localhost:8000/products", R2R[0], ours["curl localhost:8000/products"], "상품 4개", "상품 4개", "같아요", GR),
       ('curl "localhost:8000/products?maxPrice=5000"', R2R[5], ours['curl "localhost:8000/products?maxPrice=5000"'], "상품 3개", "상품 3개", "같아요", GR),
       ("curl -i localhost:8000/products/2", R2R[2], ours["curl -i localhost:8000/products/2"], "볼펜", "볼펜", "같아요", GR),
       ("curl -i localhost:8000/products/9", R2R[4], ours["curl -i localhost:8000/products/9"], '"error"', '"message"', "6강에서 404로", RED),
       ('curl -i "localhost:8000/products?maxPrice=abc"', R2R[6], ours['curl -i "localhost:8000/products?maxPrice=abc"'], '"error"', '"detail"', "상태 코드와 본문이 달라요", OR)]
cols = [("보낸 curl", 700), ("2강 연습 서버", 340), ("4강 우리 서버", 340), ("비교", 348)]
rows_, colors = [], {}
for r, (c_, a_, b_, da, db, verdict, vc) in enumerate(CMP):
    sa = status_of(a_["out"]) or log_status(a_["server"])
    sb = status_of(b_["out"]) or log_status(b_["server"])
    rows_.append([e(c_), f"{sa} · {e(da)}", f"{sb} · {e(db)}", e(verdict)])
    colors[(r, 3)] = vc
    if sa != sb:
        colors[(r, 2)] = vc
o.append(table(96, 200, 1728, cols, rows_, 24, 104, attrs=STAGGER(1, 120), colors=colors, mono_cols=(0,)))
o.append(caption(860, "주문(/orders)은 5강에서 만들고, 없는 상품의 404는 6강에서 고쳐요", 2, SUB, 28))
W("x_one", o, "2강에서 연습 서버에 보낸 상품 요청 다섯 개를 우리 서버에도 보내고 결과를 비교했어요. 전체 목록, 5,000원 이하, 2번 볼펜은 상태 코드와 내용이 모두 같아요. 없는 9번에는 연습 서버가 404, 우리 서버가 200으로 응답하고, 이 차이는 6강에서 고쳐요. abc를 보냈을 때는 연습 서버가 400과 error, 우리 서버가 422와 detail로 응답해요. FastAPI가 정한 형식이라 바꾸지 않고 그대로 써요. 표의 상태 코드는 두 서버의 응답과 서버 기록에서 옮겼어요. 2강에서 쓴 주문 주소 /orders는 5강부터 만들어요.")

o = [sec("x_mix")] + head(P8, "목록에서 고른 상품을 번호로 조회하기")
rows = []
for c_ in ['curl "localhost:8000/products?maxPrice=5000"', "curl localhost:8000/products/4", 'curl "localhost:8000/products/3?maxPrice=5000"']:
    c2, out_, _ = cmdout("query", c_)
    rows += [("cmd", c2)] + out_rows(out_, 1728, 32)
tx = Term(96, 196, 1728, rows, fit(rows, 1728, 32), "요청을 보내는 터미널")
o.append(tx.html())
i4 = tx.find("curl localhost:8000/products/4")
o.append(tx.under(1, i4, "/4", PATHC))
o.append(tx.mark(1, i4 + 1, '"name":"가위"', SRV, 0, 0.3))
o.append(T(tx.end(i4) + 30, tx.y(i4), "목록에서 고른 4번 상품", lt(PATHC), 1, 24))
i3 = tx.find("products/3?maxPrice")
o.append(tx.under(2, i3, "?maxPrice=5000", QRYC))
o.append(tx.box(3, i3 + 1, '"price":5500', RED))
o.append(T(tx.end(i3 + 1) + 30, tx.y(i3 + 1), "5,500원인데도 와요", lt(RED), 3, 24))
o.append(caption(tx.top + tx.h + 36, "read_product에는 maxPrice 매개변수가 없어서 이 쿼리는 무시돼요", 4, size=28))
o.append(note(96, tx.top + tx.h + 96, 1728, "상품 하나를 조회할 때도 조건이 필요하면 read_product 함수에 매개변수를 추가해요.", None, 26, fade(4)))
W("x_mix", o, "고객이 5,000원 이하 목록에서 가위를 누르면, 앱은 4번 상품 하나를 다시 요청해서 상세 화면에 보여 줘요. 목록을 거를 때는 쿼리를, 상품 하나를 가리킬 때는 경로를 썼어요. 마지막 명령에서는 일부러 /products/3에 ?maxPrice=5000을 붙였는데 5,500원 필통이 그대로 왔어요. 이 주소를 처리하는 read_product 함수에는 maxPrice 매개변수가 없어서 FastAPI가 쿼리를 무시했기 때문이에요. 7파트에서 소문자 maxprice가 무시된 것과 같은 이유예요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "막힐 때 보는 표")
cols = [("보이는 것", 760), ("원인", 520), ("해결", 448)]
TRB = [('{"detail":"Not Found"}', "요청한 주소를 받는 함수가 없어요", "데코레이터의 주소와 비교해요"),
       ('있는 번호인데 "…번 상품은 없어요"', "타입 힌트가 없어서 문자열로 비교해요", "product_id: int를 붙여요"),
       ('422 · "loc":["path","product_id"]', "경로에 든 값이 정수가 아니에요", "주소에 정수를 적어요"),
       ('422 · "loc":["query","maxPrice"]', "쿼리 값이 정수가 아니거나 빠졌어요", "값을 고치거나 = None을 붙여요"),
       ('422 · "loc":["query","product_id"]', "{id}와 product_id로 이름이 달라요", "두 이름을 똑같이 맞춰요"),
       ("조건을 보냈는데 상품이 모두 와요", "쿼리 이름의 대소문자가 달라요", "maxPrice로 고쳐요"),
       ("아무것도 출력되지 않아요 (307)", "주소 끝에 /를 붙였어요", "/products로 요청해요"),
       ("zsh: no matches found", "zsh가 ?를 파일 이름 패턴으로 읽어요", "주소를 큰따옴표로 감싸요")]
o.append(table(96, 192, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 86, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "이번 강의에서 만난 오류를 모은 표예요. 422가 오면 detail의 loc부터 확인하세요. 첫 번째 값이 path면 경로에, query면 쿼리에 문제가 있어요. 상태 코드는 200인데 결과가 틀리는 경우도 있어요. 타입 힌트가 없으면 있는 상품도 없다고 나오고, 쿼리 이름의 대소문자가 다르면 조건이 무시돼요. 이때는 함수 첫 줄에서 값과 type()을 출력해 보거나 쿼리 이름의 철자를 확인하세요.")

o = [sec("recap")] + head(PW, "하려는 일에 맞는 문법 고르기")
RCP = [("상품 하나를 조회하기", "경로 매개변수", '@app.get("/products/{product_id}")', PATHC),
       ("목록을 조건으로 거르기", "쿼리 매개변수", "def read_products(maxPrice: int | None = None):", QRYC),
       ("문자열을 숫자로 받기", "타입 힌트", "product_id: int", HINT),
       ("쿼리를 생략할 수 있게 하기", "기본값", "= None", HINT),
       ("422가 온 원인 찾기", "422의 detail", '"loc": ["query", "maxPrice"]', RED)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:420px;flex:none;font-size:28px;color:{INK}", e(when)) + p(f"width:340px;flex:none;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:700px;width:1728px;box-sizing:border-box;padding:28px 36px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:column;gap:14px">'
         + f'<div style="display:flex;flex-direction:row;gap:28px">' + p(f"width:120px;flex:none;font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 5강") + p(f"font-size:28px;line-height:1.45;color:{INK}", "요청 본문에 담긴 주문을 POST /orders로 받고, Pydantic의 BaseModel로 검사해요.") + '</div>'
         + f'<div style="display:flex;flex-direction:row;gap:28px">' + p(f"width:120px;flex:none;font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "남은 문제") + p(f"font-size:28px;line-height:1.45;color:{INK}", "없는 9번을 요청해도 200이 와요. 6강에서 404로 고쳐요.") + '</div></div>')
W("recap", o, "상품 하나를 가리킬 때는 경로 매개변수, 목록을 조건으로 거를 때는 쿼리 매개변수를 써요. 타입 힌트를 붙이면 FastAPI가 문자열을 숫자로 바꾸고, 바꿀 수 없으면 422로 응답해요. 쿼리 매개변수에 기본값이 있으면 생략할 수 있고, 없으면 꼭 보내야 해요. 5강에서는 2강에서 curl -d로 보낸 주문 JSON을 우리 서버에서 받아요. 없는 상품에 200으로 응답하는 문제는 6강에서 고쳐요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "4강 끝 코드: main.py의 아래쪽 두 함수")
ec = ed(96, 196, 1240, "s132", QN, PATHN + 5, 30)
o.append(ec.html())
o.append(ec.tint(None, 1, 1, QRYC, 0.18))
o.append(ec.tint(None, 7, 2, PATHC, 0.18))
SIDE = [(1, "쿼리 매개변수, 생략 가능", QRYC), (4, "maxPrice 이하만 골라요", QRYC), (7, "경로 매개변수, 필수", PATHC), (12, "상품이 없어도 200, 6강에서 고쳐요", RED)]
for i, txt, c in SIDE:
    o.append(T(ec.left + ec.w + 24, ec.cy(i), txt, c, None, 24))
o.append(p(f"position:absolute;left:96px;top:{ec.top + ec.h + 30}px;width:1728px;font-size:24px;line-height:1.5;color:{SUB}", "1~17줄(import, app, products, home)은 3강과 같아요. 실행: uv run fastapi dev"))
W("cheatsheet", o, "main.py의 아래쪽 두 함수예요. 1줄부터 17줄까지는 3강과 같아요. read_products에는 쿼리 매개변수 maxPrice를 추가했고, read_product는 경로 매개변수로 상품 하나를 찾는 새 함수예요. 5강은 이 코드에서 시작해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "매개변수가 필요한 이유", "why", "big"), ("Link", PATHC, "경로 매개변수", "path_code", "path_none"),
         ("Code", HINT, "타입 힌트가 하는 일", "hint_trap", "hint_cmp"), ("Activity", RED, "422 응답 읽기", "e422", "who422"),
         ("Search", QRYC, "쿼리 매개변수", "query_code", "query_abc"), ("Settings", SRV, "경로와 쿼리 구분하기", "pvq", "docs"),
         ("Warning", RED, "자주 나는 오류와 함정", "e_name", "e_zsh"), ("Star", TEAL, "실무 예제", "x_cheap", "x_mix")]
want = ["cover", "toc", "why", "why2", "big", "path_code", "path_in", "path_loop", "path_none", "hint_trap", "hint_why", "hint_int", "hint_cmp",
        "e422", "detail", "who422", "query_code", "query_none", "query_filter", "query_req", "query_abc", "pvq", "docs",
        "e_name", "e_case", "e_slash", "e_zsh", "x_cheap", "x_one", "x_mix", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
SECTIONS.clear()
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:124px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때 보는 표, 정리, 끝 코드예요. 3강에서 완성한 ~/shop-api/main.py에 이어서 적어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("상품 하나를 조회하려고 번호마다 함수를 만들었다가 막히는 장면에서 시작해요. 그다음 경로 매개변수로 함수를 하나로 줄이고, 타입 힌트를 뺐을 때 생기는 문제와 422 응답을 읽는 방법을 확인해요. 5파트에서는 쿼리 매개변수를 추가하고, 6파트에서는 경로와 쿼리를 언제 쓰는지 비교하고 /docs를 다시 열어요. 7파트에는 자주 나는 오류가, 8파트에는 2강의 curl 명령을 우리 서버에 보낸 결과가 있어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "경로와 쿼리 매개변수", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
